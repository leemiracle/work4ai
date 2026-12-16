# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)
- [README.md](README.md)
- [logo/128X128.png](logo/128X128.png)
- [main.cpp](main.cpp)
- [pe_sieve.cpp](pe_sieve.cpp)

</details>



PE-sieve is an open-source tool designed to detect malicious code and suspicious modifications in running Windows processes. It identifies and can extract potentially malicious implants for further analysis, focusing on in-memory malware detection.

## Key Functionality

PE-sieve scans a single target process, detecting various types of code injections and modifications including:

- Replaced/injected PE modules
- Shellcodes in memory
- Inline hooks
- Import Address Table (IAT) hooks
- Process Hollowing artifacts
- Process Doppelgänging artifacts
- Reflective DLL Injection traces
- Other in-memory patches

The tool can generate detailed reports and dump suspicious elements for forensic analysis.

Sources: [README.md:20-22](), [pe_sieve.cpp:275-287]()

## System Form Factors

PE-sieve is implemented in three form factors:

| Form Factor | Description | Usage Scenario |
|-------------|-------------|----------------|
| Command-line EXE | Standalone executable | Direct use for manual investigation |
| DLL Library | API for integration | Embedding in other security tools |
| Engine for other tools | Core scanning capability | Powers tools like HollowsHunter and MalUnpack |

For information on using PE-sieve in other projects via its API, see [API Reference](#9).

Sources: [README.md:24-42](), [CMakeLists.txt:4-6]()

## Architecture Overview

PE-sieve implements a modular architecture where the main `scan_and_dump` function orchestrates multiple specialized scanners through the `ProcessScanner` class:

### Overall System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        EXE["main.exe<br/>Command Line Tool"]
        DLL["pe-sieve.dll<br/>API Interface"]
    end
    
    subgraph "Core Engine"
        API["pesieve::scan_and_dump<br/>Main API Function"]
        PS["ProcessScanner<br/>Orchestrator"]
    end
    
    subgraph "Specialized Scanners"
        TS["ThreadScanner<br/>Call Stack Analysis"]
        AS["ArtefactScanner<br/>PE Detection"]
        WS["WorkingSetScanner<br/>Memory Region Analysis"]
        CS["CodeScanner<br/>Hook Detection"]
        IS["IATScanner<br/>Import Table Analysis"]
        MS["MappingScanner<br/>File Mapping Validation"]
    end
    
    subgraph "Post-Processing"
        RD["ResultsDumper<br/>File Output"]
        PR["PeReconstructor<br/>PE Repair"]
        IR["ImpReconstructor<br/>Import Recovery"]
    end
    
    subgraph "Utilities & Support"
        PM["PatternMatcher<br/>Signature Detection"]
        PC["PathConverter<br/>Path Normalization"]
        MC["ModulesCache<br/>Performance Optimization"]
        WE["WorkingSetEnum<br/>Memory Enumeration"]
    end
    
    EXE --> API
    DLL --> API
    API --> PS
    
    PS --> TS
    PS --> AS
    PS --> WS
    PS --> CS
    PS --> IS
    PS --> MS
    
    PS --> RD
    RD --> PR
    RD --> IR
    
    TS --> PM
    AS --> PM
    WS --> PM
    CS --> MC
    WS --> WE
```

Sources: [main.cpp:48-100](), [pe_sieve.cpp:198-272](), [CMakeLists.txt:67-84]()

## Scanning Workflow

PE-sieve follows a comprehensive data flow pipeline from command line input to final output generation:

### Data Flow and Processing Pipeline

```mermaid
graph TD
    subgraph "Input Phase"
        CLI["Command Line Args"]
        CONFIG["Parameter Parsing<br/>PEsieveParams::parse"]
        PROC["Process Selection<br/>open_process"]
    end
    
    subgraph "Acquisition Phase"
        OPEN["Process Opening<br/>OpenProcess API"]
        ENUM["Module Enumeration<br/>ModulesCache"]
        MEM["Memory Reading<br/>ModuleData/RemoteModuleData"]
    end
    
    subgraph "Analysis Phase"
        COMPARE["Original vs Memory<br/>CodeScanner"]
        PATTERN["Pattern Matching<br/>PatternMatcher"]
        HEURISTIC["Heuristic Analysis<br/>StatsAnalyzer"]
        VALIDATE["Structure Validation<br/>HeadersScanner"]
    end
    
    subgraph "Reporting Phase"
        AGGREGATE["Result Aggregation<br/>ProcessScanReport"]
        FILTER["Result Filtering<br/>t_results_filter"]
        FORMAT["Output Formatting<br/>report_formatter"]
    end
    
    subgraph "Output Phase"
        JSON["JSON Reports<br/>dumpJsonReport"]
        DUMP["Binary Dumps<br/>dumpDetectedModules"]
        RECON["Reconstructed PEs<br/>PeReconstructor"]
        TAGS["Tag Files<br/>ResultsDumper"]
    end
    
    CLI --> CONFIG
    CONFIG --> PROC
    PROC --> OPEN
    OPEN --> ENUM
    ENUM --> MEM
    
    MEM --> COMPARE
    MEM --> PATTERN
    MEM --> HEURISTIC
    MEM --> VALIDATE
    
    COMPARE --> AGGREGATE
    PATTERN --> AGGREGATE
    HEURISTIC --> AGGREGATE
    VALIDATE --> AGGREGATE
    
    AGGREGATE --> FILTER
    FILTER --> FORMAT
    
    FORMAT --> JSON
    FORMAT --> DUMP
    FORMAT --> RECON
    FORMAT --> TAGS
```

Sources: [main.cpp:48-99](), [pe_sieve.cpp:198-272](), [params_info/pe_sieve_params_info.cpp:60-63]()

## Core Components

PE-sieve's architecture consists of several key subsystems that work together to provide comprehensive memory scanning:

### Memory Access and Data Management

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `ModuleData` | [scanners/module_data.cpp:75-99]() | Represents original PE files loaded from disk |
| `RemoteModuleData` | [scanners/module_data.cpp:99-125]() | Represents PE modules as they exist in target process memory |
| `MemPageData` | [scanners/mempage_data.cpp:78-101]() | Manages individual memory pages for analysis |
| `ModulesCache` | [scanners/module_cache.cpp:76-98]() | Caches module information for performance optimization |

### Scanning Orchestration

| Component | Key Functions | Responsibility |
|-----------|--------------|----------------|
| `ProcessScanner` | `scanRemote()`, `scanModules()` | Coordinates all scanning operations |
| `Scanner` base class | Abstract `scanRemote()` method | Defines common scanner interface |
| `ProcessFeatureScanner` | `scanRemote()` for process-wide features | Base for non-module scanners |

### Output and Reconstruction

| Component | Main Methods | Output Types |
|-----------|-------------|-------------|
| `ResultsDumper` | `dumpDetectedModules()`, `dumpJsonReport()` | Suspicious module binaries, JSON reports |
| `PeReconstructor` | `reconstruct()`, `rebuildPe()` | Reconstructed PE files from memory |
| `ImpReconstructor` | `rebuildImportTable()` | Recovered import tables |

For more details on the scanning system, see [Scanner System](#3).

Sources: [scanners/scanner.cpp:5-14](), [postprocessors/results_dumper.cpp:132-134](), [postprocessors/pe_reconstructor.cpp:122-136]()

## Detection Capabilities

PE-sieve employs multiple specialized scanners that map to different malware injection techniques. Each scanner is designed to detect specific attack vectors:

### Detection Techniques Matrix

```mermaid
graph LR
    subgraph "Malware Techniques"
        PH["Process Hollowing"]
        PD["Process Doppelgänging"] 
        RDI["Reflective DLL Injection"]
        IH["Inline Hooks"]
        IAT["IAT Hooks"]
        SC["Shellcode Injection"]
        MM["Manual Mapping"]
    end
    
    subgraph "Detection Methods"
        HS["HeadersScanner<br/>PE Structure Analysis"]
        CS["CodeScanner<br/>Byte-level Comparison"]
        IS["IATScanner<br/>Import Validation"]
        TS["ThreadScanner<br/>Call Stack Analysis"]
        WS["WorkingSetScanner<br/>Memory Pattern Matching"]
        AS["ArtefactScanner<br/>PE Fragment Detection"]
        MS["MappingScanner<br/>File Path Validation"]
    end
    
    PH --> HS
    PH --> AS
    PD --> HS
    PD --> MS
    RDI --> AS
    RDI --> WS
    IH --> CS
    IH --> TS
    IAT --> IS
    SC --> WS
    SC --> TS
    MM --> AS
    MM --> MS
```

### Scanner Implementation Details

Each scanner implements the abstract `ModuleScanner` interface or inherits from `ProcessFeatureScanner`:

| Scanner Class | Primary Detection Method | Key Functions |
|---------------|-------------------------|---------------|
| `HeadersScanner` | PE header verification | `scanRemote()`, header integrity checks |
| `CodeScanner` | Code section comparison | `scanRemote()`, patch detection |
| `IATScanner` | Import table validation | `scanRemote()`, hook detection in IAT |
| `MappingScanner` | File mapping analysis | `scanRemote()`, path validation |
| `ThreadScanner` | Thread context analysis | `scanRemote()`, call stack inspection |
| `WorkingSetScanner` | Memory pattern matching | `scanRemote()`, statistical analysis |
| `ArtefactScanner` | PE fragment detection | `scanRemote()`, partial PE identification |

For detailed information about each scanner, see [Scanner System](#3) and its subpages.

Sources: [scanners/headers_scanner.cpp:68-70](), [scanners/code_scanner.cpp:67-71](), [scanners/iat_scanner.cpp:72-74](), [scanners/thread_scanner.cpp:83-84]()

## Command Line Usage

PE-sieve is primarily used through its command-line interface. The basic syntax is:

```
pe-sieve.exe [options] /pid <target_process_id>
```

For full information on the available command line options and examples, see [Command Line Usage](#10).

Sources: [main.cpp:48-63]()

## Integration with Other Tools

PE-sieve was designed to be easily integrated with other security tools and serves as the scanning engine for:

- **HollowsHunter**: System-wide scanner that can check all running processes
- **MalUnpack**: Tool for quick unpacking of malware samples

PE-sieve can be integrated into custom security solutions via its DLL API. See [API Reference](#9) for details.

Sources: [README.md:36-42]()

## Post-Processing Capabilities

After detection, PE-sieve can perform several post-processing actions:

| Feature | Description |
|---------|-------------|
| JSON Reporting | Generates structured reports of findings |
| Suspicious Module Dumping | Extracts detected malicious modules |
| PE Reconstruction | Rebuilds complete PE files from memory |
| Import Reconstruction | Recovers import tables for analysis |
| Minidump Creation | Creates process minidumps for deeper analysis |

For more information on how PE-sieve processes detected modules, see [Post-Processing](#6).

Sources: [pe_sieve.cpp:117-178](), [CMakeLists.txt:110-137]()

## Technology and Dependencies

PE-sieve relies on a few key technologies and libraries:

- **libPEConv**: Core library for PE file analysis and manipulation
- **ParamKit**: Parameter parsing library
- **SigFinder**: Signature detection library

The tool is designed to work on Windows platforms and supports both 32-bit and 64-bit processes.

Sources: [README.md:26](), [CMakeLists.txt:38-54]()

---

# Page: Architecture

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

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/pe_sieve_types.h](include/pe_sieve_types.h)
- [main.cpp](main.cpp)
- [pe_sieve.cpp](pe_sieve.cpp)
- [scanners/scanner.cpp](scanners/scanner.cpp)

</details>



## Purpose and Scope

The Core Engine is the central orchestration system of PE-sieve that coordinates the entire process scanning pipeline. It manages process access, coordinates specialized scanners, handles process reflection, and aggregates scan results into comprehensive reports. The Core Engine serves as the main entry point for both the standalone executable and the DLL API.

For information about the specific scanning techniques and algorithms, see [Scanner System](#3). For details about memory access and data management, see [Memory Access System](#4). For post-processing of scan results, see [Post-Processing](#6).

## Main API Entry Point

The primary interface to the Core Engine is the `pesieve::scan_and_dump()` function, which provides a unified API for process scanning and result dumping. This function handles the complete scanning workflow from process access to final output generation.

### Core API Flow

```mermaid
graph TD
    API["pesieve::scan_and_dump()"]
    PRIVILEGE["set_debug_privilege()"]
    PATTERNS["g_Matcher.loadPatternFile()"]
    OPEN["open_process()"]
    REFL["make_process_reflection()"]
    SCANNER["ProcessScanner"]
    SCAN["scanner.scanRemote()"]
    DUMP["make_dump()"]
    REPORT["ReportEx"]
    
    API --> PRIVILEGE
    API --> PATTERNS
    API --> OPEN
    API --> REFL
    API --> SCANNER
    SCANNER --> SCAN
    SCAN --> DUMP
    DUMP --> REPORT
    
    API --> REPORT
```

Sources: [pe_sieve.cpp:198-272]()

### Key Responsibilities

| Function | Purpose | Location |
|----------|---------|----------|
| `scan_and_dump()` | Main API entry point, orchestrates complete scanning workflow | [pe_sieve.cpp:198-272]() |
| `open_process()` | Process access management with privilege escalation fallback | [pe_sieve.cpp:65-116]() |
| `make_process_reflection()` | Creates process reflection for enhanced memory access | [utils/process_reflection.cpp]() |
| `make_dump()` | Coordinates result dumping and output generation | [pe_sieve.cpp:118-178]() |

Sources: [pe_sieve.cpp:198-272](), [pe_sieve.cpp:65-116](), [pe_sieve.cpp:118-178]()

## ProcessScanner Orchestration

The `ProcessScanner` class serves as the central orchestrator that coordinates all specialized scanning activities. It manages the scanning workflow, handles different scanning modes, and aggregates results from multiple scanner types.

### ProcessScanner Architecture

```mermaid
graph TB
    subgraph "ProcessScanner Initialization"
        PROC_HANDLE["processHandle"]
        REFLECTION["isReflection"]
        ARGS["t_params args"]
        SYMBOLS["symbols.InitSymbols()"]
    end
    
    subgraph "Scanning Coordination"
        SCAN_REMOTE["scanRemote()"]
        SCAN_MODULES["scanModules()"]
        SCAN_WORKINGSET["scanWorkingSet()"]
        SCAN_IATS["scanModulesIATs()"]
        SCAN_THREADS["scanThreads()"]
    end
    
    subgraph "Specialized Scanners"
        HEADERS["HeadersScanner"]
        CODE["CodeScanner"]
        IAT["IATScanner"]
        WORKINGSET["WorkingSetScanner"]
        MAPPING["MappingScanner"]
        THREAD["ThreadScanner"]
    end
    
    subgraph "Post-Processing"
        HOOK_RESOLVE["resolveHooksTargets()"]
        DOTNET_FILTER["filterDotNetReport()"]
        REPORT["ProcessScanReport"]
    end
    
    SCAN_REMOTE --> SCAN_MODULES
    SCAN_REMOTE --> SCAN_WORKINGSET
    SCAN_REMOTE --> SCAN_IATS
    SCAN_REMOTE --> SCAN_THREADS
    
    SCAN_MODULES --> HEADERS
    SCAN_MODULES --> CODE
    SCAN_MODULES --> MAPPING
    SCAN_WORKINGSET --> WORKINGSET
    SCAN_IATS --> IAT
    SCAN_THREADS --> THREAD
    
    SCAN_REMOTE --> HOOK_RESOLVE
    HOOK_RESOLVE --> DOTNET_FILTER
    DOTNET_FILTER --> REPORT
```

Sources: [scanners/scanner.cpp:82-90](), [scanners/scanner.cpp:230-296]()

### Core Scanning Methods

The `ProcessScanner` implements several key scanning methods that coordinate different aspects of the analysis:

| Method | Purpose | Scanner Types Used |
|--------|---------|-------------------|
| `scanModules()` | Scans all loaded PE modules in the process | `HeadersScanner`, `CodeScanner`, `MappingScanner` |
| `scanWorkingSet()` | Analyzes memory regions for shellcode and PE artifacts | `WorkingSetScanner` |
| `scanModulesIATs()` | Examines Import Address Tables for hooks | `IATScanner` |
| `scanThreads()` | Analyzes thread call stacks for suspicious code | `ThreadScanner` |

Sources: [scanners/scanner.cpp:350-436](), [scanners/scanner.cpp:298-339](), [scanners/scanner.cpp:438-482](), [scanners/scanner.cpp:484-534]()

## Process Access Management

The Core Engine implements sophisticated process access management to handle various security contexts and process types. This includes privilege escalation, compatibility checking, and fallback access strategies.

### Process Access Flow

```mermaid
graph TD
    START["Process Access Request"]
    DEBUG_PRIV["set_debug_privilege()"]
    CALC_ACCESS["Calculate Required Access"]
    REFLECTION_CHECK{"args.make_reflection?"}
    BASIC_ACCESS["SYNCHRONIZE | PROCESS_VM_READ | PROCESS_QUERY_INFORMATION"]
    REFL_ACCESS["Basic + reflection_access | PROCESS_VM_OPERATION"]
    
    OPEN_FULL["OpenProcess(full_access)"]
    OPEN_FALLBACK1["OpenProcess(reflection_access1)"]
    OPEN_FALLBACK2["OpenProcess(basic_access)"]
    
    COMPAT_CHECK["is_scanner_compatible()"]
    SUCCESS["Process Handle Ready"]
    ERROR_HANDLE["Handle Error Cases"]
    
    START --> DEBUG_PRIV
    DEBUG_PRIV --> CALC_ACCESS
    CALC_ACCESS --> REFLECTION_CHECK
    REFLECTION_CHECK -->|Yes| REFL_ACCESS
    REFLECTION_CHECK -->|No| BASIC_ACCESS
    
    REFL_ACCESS --> OPEN_FULL
    BASIC_ACCESS --> OPEN_FULL
    
    OPEN_FULL -->|Success| COMPAT_CHECK
    OPEN_FULL -->|Fail| OPEN_FALLBACK1
    OPEN_FALLBACK1 -->|Success| COMPAT_CHECK
    OPEN_FALLBACK1 -->|Fail| OPEN_FALLBACK2
    OPEN_FALLBACK2 -->|Success| COMPAT_CHECK
    OPEN_FALLBACK2 -->|Fail| ERROR_HANDLE
    
    COMPAT_CHECK --> SUCCESS
```

Sources: [pe_sieve.cpp:65-116](), [pe_sieve.cpp:50-62](), [utils/process_privilege.cpp]()

### Error Handling and Diagnostics

The Core Engine provides comprehensive error handling and diagnostic information for process access failures:

```cpp
// Key error handling patterns from open_process()
if (last_err == ERROR_ACCESS_DENIED) {
    check_access_denied(processID);  // Provides detailed access diagnostics
    throw std::runtime_error("Could not open the process: Access Denied");
}
```

Sources: [pe_sieve.cpp:97-106](), [pe_sieve.cpp:28-48]()

## Scanning Pipeline Coordination

The Core Engine orchestrates a multi-phase scanning pipeline that processes different aspects of the target process systematically. Each phase can operate independently and handle errors gracefully.

### Multi-Phase Scanning Pipeline

```mermaid
graph TD
    INIT["ProcessScanner Initialization"]
    PHASE1["Phase 1: Module Scanning"]
    PHASE2["Phase 2: Working Set Analysis"]
    PHASE3["Phase 3: IAT Hook Detection"]
    PHASE4["Phase 4: Thread Analysis"]
    POSTPROC["Post-Processing"]
    REPORT["Final Report Generation"]
    
    subgraph "Error Handling"
        TRY_CATCH["try-catch blocks per phase"]
        ERROR_COLLECT["errorsStr accumulation"]
        PARTIAL_SUCCESS["Allow partial scan success"]
    end
    
    INIT --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    PHASE4 --> POSTPROC
    POSTPROC --> REPORT
    
    PHASE1 --> TRY_CATCH
    PHASE2 --> TRY_CATCH
    PHASE3 --> TRY_CATCH
    PHASE4 --> TRY_CATCH
    TRY_CATCH --> ERROR_COLLECT
    ERROR_COLLECT --> PARTIAL_SUCCESS
```

Sources: [scanners/scanner.cpp:244-296]()

### Exception Handling Strategy

The Core Engine implements a robust exception handling strategy that allows partial scan completion:

```cpp
// Example from scanRemote() showing exception handling per phase
try {
    modulesScanned = scanModules(*pReport);
} catch (std::exception &e) {
    modulesScanned = 0;
    errorsStr << e.what();
}

// Only throw error if ALL scans failed
if (!modulesScanned && !iatsScanned && !regionsScanned && !threadsScanned) {
    throw std::runtime_error(errorsStr.str());
}
```

Sources: [scanners/scanner.cpp:246-289]()

## Integration with Specialized Scanners

The Core Engine maintains a clean separation between orchestration logic and specialized scanning functionality. It provides a consistent interface for all scanner types while allowing each to implement domain-specific detection logic.

### Scanner Integration Pattern

| Scanner Type | Integration Method | Data Dependencies |
|--------------|-------------------|-------------------|
| `HeadersScanner` | `scanForHollows()` | `ModuleData`, `RemoteModuleData` |
| `CodeScanner` | `scanForHooks()` | Original and remote module data |
| `IATScanner` | `scanForIATHooks()` | `ExportsMapper`, module info |
| `WorkingSetScanner` | Direct instantiation in `scanWorkingSet()` | Memory region enumeration |
| `ThreadScanner` | Direct instantiation in `scanThreads()` | Thread enumeration, symbols |

Sources: [scanners/scanner.cpp:92-122](), [scanners/scanner.cpp:148-162](), [scanners/scanner.cpp:124-146]()

### Report Aggregation

The Core Engine aggregates results from all specialized scanners into a unified `ProcessScanReport`:

```mermaid
graph LR
    subgraph "Scanner Reports"
        HEADERS_RPT["HeadersScanReport"]
        CODE_RPT["CodeScanReport"]
        IAT_RPT["IATScanReport"]
        WS_RPT["WorkingSetScanReport"]
        THREAD_RPT["ThreadScanReport"]
        MAPPING_RPT["MappingScanReport"]
    end
    
    subgraph "Aggregation"
        PROCESS_RPT["ProcessScanReport"]
        APPEND["appendReport()"]
        CATEGORIZE["reportsByType categorization"]
    end
    
    HEADERS_RPT --> APPEND
    CODE_RPT --> APPEND
    IAT_RPT --> APPEND
    WS_RPT --> APPEND
    THREAD_RPT --> APPEND
    MAPPING_RPT --> APPEND
    
    APPEND --> PROCESS_RPT
    PROCESS_RPT --> CATEGORIZE
```

Sources: [scanners/scanner.cpp:120](), [scanners/scanner.cpp:144](), [scanners/scanner.cpp:160](), [scanners/scanner.cpp:332](), [scanners/scanner.cpp:527]()

---

# Page: Scanning Workflow

# Scanning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/pe_sieve_types.h](include/pe_sieve_types.h)
- [main.cpp](main.cpp)
- [pe_sieve.cpp](pe_sieve.cpp)
- [scanners/scanner.cpp](scanners/scanner.cpp)

</details>



This document describes the step-by-step execution flow of PE-sieve's scanning process, from initial process access through result aggregation. It covers the orchestration logic that coordinates between different specialized scanners and how scan results are collected and processed.

For details about the ProcessScanner class and its internal architecture, see [Core Engine](#2.1). For information about individual scanner implementations, see [Scanner System](#3). For result processing and output generation, see [Reporting System](#5) and [Post-Processing](#6).

## Overview

The scanning workflow begins with the main API function `pesieve::scan_and_dump()` and proceeds through several phases: process access, reflection setup, module enumeration, specialized scanning, and result aggregation. The `ProcessScanner` class serves as the central orchestrator that coordinates all scanning activities.

## Main Scan Entry Point

The scanning process starts with the `scan_and_dump` function, which handles process access, optional reflection setup, and coordinates the overall scan operation.

**Main Scan Flow**
```mermaid
graph TD
    START["scan_and_dump()"] --> PRIV["set_debug_privilege()"]
    PRIV --> PATTERNS["Load Pattern Files"]
    PATTERNS --> OPEN["open_process()"]
    OPEN --> REFL{"Reflection Requested?"}
    REFL -->|Yes| CREATE_REFL["make_process_reflection()"]
    REFL -->|No| DIRECT["Use Original Process"]
    CREATE_REFL --> SCANNER["ProcessScanner()"]
    DIRECT --> SCANNER
    SCANNER --> SCAN["scanRemote()"]
    SCAN --> DUMP["make_dump()"]
    DUMP --> CLEANUP["Cleanup Handles"]
    CLEANUP --> RETURN["Return ReportEx"]
    
    OPEN --> ERROR{"Access Denied?"}
    ERROR -->|Yes| THROW["Throw Exception"]
    ERROR -->|No| CONTINUE["Continue"]
    CONTINUE --> REFL
```
Sources: [pe_sieve.cpp:198-272](), [pe_sieve.cpp:65-116]()

## Process Scanner Orchestration

The `ProcessScanner::scanRemote()` method coordinates all scanning phases. Each phase can be independently enabled or disabled based on configuration parameters.

**ProcessScanner Workflow**
```mermaid
graph TD
    INIT["scanRemote() Initialize"] --> DEP["Check DEP Status"]
    DEP --> REPORT["Create ProcessScanReport"]
    REPORT --> PATH["Get Main Image Path"]
    PATH --> MODULES["scanModules()"]
    MODULES --> WORKSET["scanWorkingSet()"]
    WORKSET --> IAT_CHECK{"IAT Scanning Enabled?"}
    IAT_CHECK -->|Yes| IAT["scanModulesIATs()"]
    IAT_CHECK -->|No| THREAD_CHECK{"Thread Scanning Enabled?"}
    IAT --> THREAD_CHECK
    THREAD_CHECK -->|Yes| THREADS["scanThreads()"]
    THREAD_CHECK -->|No| POST_PROCESS["Post-Processing"]
    THREADS --> POST_PROCESS
    POST_PROCESS --> HOOKS["resolveHooksTargets()"]
    HOOKS --> DOTNET["filterDotNetReport()"]
    DOTNET --> COMPLETE["Return ProcessScanReport"]
    
    MODULES --> MOD_ERROR{"Exception?"}
    WORKSET --> WS_ERROR{"Exception?"}
    IAT --> IAT_ERROR{"Exception?"}
    THREADS --> THR_ERROR{"Exception?"}
    
    MOD_ERROR -->|Yes| CHECK_OTHERS["Check Other Scans"]
    WS_ERROR -->|Yes| CHECK_OTHERS
    IAT_ERROR -->|Yes| CHECK_OTHERS
    THR_ERROR -->|Yes| CHECK_OTHERS
    
    CHECK_OTHERS --> ALL_FAILED{"All Scans Failed?"}
    ALL_FAILED -->|Yes| THROW_ERROR["Throw Runtime Error"]
    ALL_FAILED -->|No| POST_PROCESS
```
Sources: [scanners/scanner.cpp:230-296]()

## Module Scanning Phase

The module scanning phase enumerates all loaded modules and performs multiple types of analysis on each one.

**Module Scanning Details**
```mermaid
graph TD
    START_MOD["scanModules() Start"] --> ENUM["enum_modules()"]
    ENUM --> EXPORTS["Create ExportsMapper"]
    EXPORTS --> LOOP["For Each Module"]
    LOOP --> LOAD_MOD["ModuleData()"]
    LOAD_MOD --> MAPPING["scanForMappingMismatch()"]
    MAPPING --> LOAD_ORIG["loadOriginal()"]
    LOAD_ORIG --> DOTNET_CHECK["isDotNet()"]
    DOTNET_CHECK --> IGNORE_CHECK["Check Ignore List"]
    IGNORE_CHECK -->|Ignored| SKIP["Skip Module"]
    IGNORE_CHECK -->|Not Ignored| REMOTE["RemoteModuleData()"]
    REMOTE --> HOLLOW["scanForHollows()"]
    HOLLOW --> EXPORTS_ADD["Add to ExportsMapper"]
    EXPORTS_ADD --> HOOKS_CHECK{"Hooks Enabled?"}
    HOOKS_CHECK -->|Yes| HOOK_SCAN["scanForHooks()"]
    HOOKS_CHECK -->|No| NEXT["Next Module"]
    HOOK_SCAN --> NEXT
    SKIP --> NEXT
    NEXT --> MORE{"More Modules?"}
    MORE -->|Yes| LOOP
    MORE -->|No| COMPLETE["Complete"]
    
    LOAD_ORIG --> FAIL_LOAD{"Load Failed?"}
    FAIL_LOAD -->|Yes| UNREACHABLE["UnreachableModuleReport"]
    UNREACHABLE --> NEXT
    
    REMOTE --> INIT_FAIL{"Init Failed?"}
    INIT_FAIL -->|Yes| MALFORMED["MalformedHeaderReport"]
    MALFORMED --> NEXT
```
Sources: [scanners/scanner.cpp:350-436]()

## Scanning Phase Coordination

Different scanning phases operate on different aspects of the process memory and can run conditionally based on configuration.

| Scanning Phase | Condition | Primary Function | Target |
|----------------|-----------|------------------|---------|
| Module Scanning | Always | `scanModules()` | Loaded PE modules |
| Working Set Scanning | Always | `scanWorkingSet()` | Memory regions |
| IAT Scanning | `args.iat != PE_IATS_NONE` | `scanModulesIATs()` | Import Address Tables |
| Thread Scanning | `args.threads == true` | `scanThreads()` | Thread call stacks |

Sources: [scanners/scanner.cpp:244-284]()

## Working Set Scanner Flow

The working set scanner analyzes memory regions that are not part of loaded modules, looking for shellcode and PE artifacts.

**Working Set Scanning Process**
```mermaid
graph TD
    WS_START["scanWorkingSet() Start"] --> COUNT["count_workingset_entries()"]
    COUNT --> ENUM_WS["enum_workingset()"]
    ENUM_WS --> WS_LOOP["For Each Memory Region"]
    WS_LOOP --> WS_SCANNER["WorkingSetScanner()"]
    WS_SCANNER --> WS_SCAN["scanRemote()"]
    WS_SCAN --> WS_CHECK["Check is_listed_module"]
    WS_CHECK --> WS_KNOWN{"Known Module?"}
    WS_KNOWN -->|Yes| WS_NOT_SUSP["Set Not Suspicious"]
    WS_KNOWN -->|No| WS_APPEND["Append Report"]
    WS_NOT_SUSP --> WS_APPEND
    WS_APPEND --> WS_MORE{"More Regions?"}
    WS_MORE -->|Yes| WS_LOOP
    WS_MORE -->|No| WS_COMPLETE["Complete"]
    
    COUNT --> WS_FAIL{"Count Failed?"}
    WS_FAIL -->|Yes| WS_THROW["Throw Exception"]
```
Sources: [scanners/scanner.cpp:298-339]()

## Thread and IAT Scanning

Thread scanning analyzes call stacks for suspicious code execution, while IAT scanning detects import table hooks.

**Conditional Scanning Flow**
```mermaid
graph TD
    CHECK_IAT["Check args.iat"] --> IAT_ENABLED{"IAT Enabled?"}
    IAT_ENABLED -->|Yes| IAT_MODULES["Enumerate Modules"]
    IAT_ENABLED -->|No| CHECK_THREADS["Check args.threads"]
    
    IAT_MODULES --> IAT_LOOP["For Each Module"]
    IAT_LOOP --> IAT_IGNORE["Check Ignore List"]
    IAT_IGNORE --> IAT_SCAN["scanForIATHooks()"]
    IAT_SCAN --> IAT_MORE{"More Modules?"}
    IAT_MORE -->|Yes| IAT_LOOP
    IAT_MORE -->|No| CHECK_THREADS
    
    CHECK_THREADS --> THR_ENABLED{"Threads Enabled?"}
    THR_ENABLED -->|Yes| THR_SYMBOLS["Check Symbols"]
    THR_ENABLED -->|No| POST_PROC["Post Processing"]
    
    THR_SYMBOLS --> THR_FETCH["fetch_threads_info()"]
    THR_FETCH --> THR_DETAILS["query_threads_details()"]
    THR_DETAILS --> THR_LOOP["For Each Thread"]
    THR_LOOP --> THR_SCANNER["ThreadScanner()"]
    THR_SCANNER --> THR_SCAN["scanRemote()"]
    THR_SCAN --> THR_MORE{"More Threads?"}
    THR_MORE -->|Yes| THR_LOOP
    THR_MORE -->|No| POST_PROC
```
Sources: [scanners/scanner.cpp:438-482](), [scanners/scanner.cpp:484-534]()

## Post-Processing and Result Finalization

After all scanning phases complete, the results undergo post-processing including hook target resolution and .NET-specific filtering.

**Post-Processing Workflow**
```mermaid
graph TD
    POST_START["Post-Processing Start"] --> RESOLVE["resolveHooksTargets()"]
    RESOLVE --> DOTNET_FILTER["filterDotNetReport()"]
    DOTNET_FILTER --> MANAGED_CHECK{"Is Managed Process?"}
    MANAGED_CHECK -->|Yes| POLICY_CHECK["Check dotnet_policy"]
    MANAGED_CHECK -->|No| FINALIZE["Finalize Report"]
    
    POLICY_CHECK --> SKIP_MAPPING{"Skip Mapping?"}
    SKIP_MAPPING -->|Yes| SET_MAPPING["Set Mapping Not Suspicious"]
    SKIP_MAPPING -->|No| SKIP_HOOKS{"Skip Hooks?"}
    SET_MAPPING --> SKIP_HOOKS
    
    SKIP_HOOKS -->|Yes| SET_HOOKS["Set Hooks Not Suspicious"]
    SKIP_HOOKS -->|No| SKIP_SHC{"Skip Shellcode?"}
    SET_HOOKS --> SKIP_SHC
    
    SKIP_SHC -->|Yes| SET_SHC["Set Shellcode Not Suspicious"]
    SKIP_SHC -->|No| FINALIZE
    SET_SHC --> FINALIZE
    
    FINALIZE --> RETURN_REPORT["Return ProcessScanReport"]
```
Sources: [scanners/scanner.cpp:291-295](), [scanners/scanner.cpp:193-228]()

## Error Handling and Recovery

The scanning workflow includes comprehensive error handling to ensure partial results are preserved even when individual scanning phases fail.

**Error Handling Strategy**
```mermaid
graph TD
    SCAN_PHASE["Scanning Phase"] --> TRY_CATCH["Try-Catch Block"]
    TRY_CATCH --> SUCCESS{"Success?"}
    SUCCESS -->|Yes| CONTINUE["Continue to Next Phase"]
    SUCCESS -->|No| CATCH["Catch Exception"]
    
    CATCH --> LOG_ERROR["Log Error Message"]
    LOG_ERROR --> SET_COUNTER["Set Counter to 0"]
    SET_COUNTER --> CHECK_ALL{"All Phases Failed?"}
    
    CHECK_ALL -->|Yes| THROW_RUNTIME["Throw Runtime Error"]
    CHECK_ALL -->|No| CONTINUE_POST["Continue Post-Processing"]
    
    CONTINUE --> NEXT_PHASE["Next Scanning Phase"]
    CONTINUE_POST --> POST_PROCESS["Post-Processing"]
    
    THROW_RUNTIME --> ERROR_REPORT["Create ErrorReport"]
    ERROR_REPORT --> DUMP_ERROR["Dump Error Report"]
```
Sources: [scanners/scanner.cpp:246-289]()

The scanning workflow ensures robust operation by allowing individual scanner failures while preserving successful scan results. The modular design enables selective scanning based on configuration parameters while maintaining comprehensive coverage of potential malware indicators.

---

# Page: Scanner System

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

# Page: Thread Scanner

# Thread Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_sieve_ver_short.h](pe_sieve_ver_short.h)
- [scanners/thread_scanner.cpp](scanners/thread_scanner.cpp)
- [scanners/thread_scanner.h](scanners/thread_scanner.h)
- [utils/process_symbols.h](utils/process_symbols.h)

</details>



## Purpose and Scope

The Thread Scanner is a specialized component of PE-sieve that analyzes thread execution state and call stacks to detect code injection techniques such as shellcode injection, thread hijacking, and other malicious thread manipulations. It examines thread contexts, stack frames, and return address integrity to identify suspicious execution patterns that may indicate the presence of injected code.

For information about other scanning mechanisms, see [Scanner System](#3). For details on memory region analysis, see [Working Set Scanner](#3.3).

## Architecture Overview

The Thread Scanner operates by capturing thread execution context, walking call stacks, and analyzing return addresses for anomalies. It integrates with the symbol resolution system to correlate addresses with known functions and detect execution outside of legitimate modules.

**Thread Scanner Architecture**
```mermaid
graph TB
    subgraph "Input Data"
        TI["thread_info<br/>Thread Metadata"]
        MI["ModulesInfo<br/>Loaded Modules"]
        EM["ExportsMapper<br/>Export Resolution"]
        SM["ProcessSymbolsManager<br/>Debug Symbols"]
    end
    
    subgraph "Core Scanner"
        TS["ThreadScanner<br/>Main Scanner Class"]
        SR["scanRemote()<br/>Entry Point"]
    end
    
    subgraph "Context Analysis"
        FTC["fetchThreadCtxDetails()<br/>Get Thread Context"]
        FCS["fillCallStackInfo()<br/>Stack Walking"]
        ACS["analyzeCallStackInfo()<br/>Stack Analysis"]
    end
    
    subgraph "Detection Logic"
        CRA["checkReturnAddrIntegrity()<br/>Return Address Validation"]
        RSA["reportSuspiciousAddr()<br/>Suspicious Address Analysis"]
        FAS["fillAreaStats()<br/>Entropy Calculation"]
    end
    
    subgraph "Output"
        TSR["ThreadScanReport<br/>Scan Results"]
        IND["ThSusIndicator<br/>Threat Indicators"]
    end
    
    TI --> TS
    MI --> TS
    EM --> TS
    SM --> TS
    
    TS --> SR
    SR --> FTC
    FTC --> FCS
    FCS --> ACS
    
    ACS --> CRA
    ACS --> RSA
    RSA --> FAS
    
    CRA --> TSR
    RSA --> TSR
    FAS --> TSR
    TSR --> IND
```

Sources: [scanners/thread_scanner.h:1-304](), [scanners/thread_scanner.cpp:1-836]()

## Core Components

### ThreadScanner Class

The `ThreadScanner` class is the main scanning engine that extends `ProcessFeatureScanner`. It orchestrates the thread analysis process and maintains references to supporting components.

**ThreadScanner Class Structure**
```mermaid
graph LR
    subgraph "ThreadScanner Components"
        TS["ThreadScanner"]
        TI["thread_info<br/>Thread Information"]
        MI["ModulesInfo<br/>Module Information"]
        EM["ExportsMapper<br/>Export Resolution"]
        PSM["ProcessSymbolsManager<br/>Symbol Resolution"]
    end
    
    subgraph "Key Methods"
        SR["scanRemote()<br/>Main Entry Point"]
        SRTC["scanRemoteThreadCtx()<br/>Context Analysis"]
        FTCD["fetchThreadCtxDetails()<br/>Context Retrieval"]
        FCSI["fillCallStackInfo()<br/>Stack Walking"]
    end
    
    TS --> TI
    TS --> MI
    TS --> EM
    TS --> PSM
    
    TS --> SR
    SR --> SRTC
    SRTC --> FTCD
    FTCD --> FCSI
```

Sources: [scanners/thread_scanner.h:260-301](), [scanners/thread_scanner.cpp:788-835]()

### Thread Context Details

The `ctx_details` structure captures essential thread execution context information used throughout the analysis process.

| Field | Type | Purpose |
|-------|------|---------|
| `is64b` | bool | Architecture indicator (64-bit vs 32-bit) |
| `rip` | ULONGLONG | Instruction pointer |
| `rsp` | ULONGLONG | Stack pointer |
| `rbp` | ULONGLONG | Base pointer |
| `callStack` | vector<ULONGLONG> | Call stack addresses |
| `ret_on_stack` | ULONGLONG | Return address on stack |
| `is_ret_as_syscall` | bool | Return address integrity flag |
| `is_managed` | bool | .NET managed code indicator |

Sources: [scanners/thread_scanner.h:39-67]()

### Suspicious Indicators

The system defines specific threat indicators through the `ThSusIndicator` enumeration:

| Indicator | Description |
|-----------|-------------|
| `THI_SUS_START` | Suspicious thread start address |
| `THI_SUS_IP` | Suspicious instruction pointer |
| `THI_SUS_RET` | Suspicious return address |
| `THI_SUS_CALLSTACK_SHC` | Shellcode detected in call stack |
| `THI_SUS_CALLS_INTEGRITY` | Call integrity violation |
| `THI_SUS_CALLSTACK_CORRUPT` | Corrupted call stack |

Sources: [scanners/thread_scanner.h:14-37]()

## Scanning Workflow

The thread scanning process follows a systematic approach to analyze thread execution state and detect anomalies.

**Thread Scanning Workflow**
```mermaid
graph TD
    subgraph "Initialization"
        START["scanRemote()"]
        CHECK["Current Thread Check"]
        INIT["initReport()"]
    end
    
    subgraph "Basic Analysis"
        START_ADDR["Check Start Address"]
        SHOULD_SCAN["should_scan_context()"]
        OPEN_THREAD["OpenThread()"]
    end
    
    subgraph "Context Analysis"
        GET_CTX["fetchThreadCtxDetails()"]
        FILL_STACK["fillCallStackInfo()"]
        ANALYZE_STACK["analyzeCallStackInfo()"]
    end
    
    subgraph "Detailed Checks"
        CHECK_IP["Check Instruction Pointer"]
        CHECK_CANDIDATES["Check Shellcode Candidates"]
        CHECK_RETURN["Check Return Address"]
        CHECK_INTEGRITY["checkReturnAddrIntegrity()"]
    end
    
    subgraph "Finalization"
        FILTER_NET["filterDotNet()"]
        RESOLVE_SYMBOLS["reportResolvedCallstack()"]
        GENERATE_REPORT["ThreadScanReport"]
    end
    
    START --> CHECK
    CHECK --> INIT
    INIT --> START_ADDR
    START_ADDR --> SHOULD_SCAN
    SHOULD_SCAN --> OPEN_THREAD
    
    OPEN_THREAD --> GET_CTX
    GET_CTX --> FILL_STACK
    FILL_STACK --> ANALYZE_STACK
    
    ANALYZE_STACK --> CHECK_IP
    CHECK_IP --> CHECK_CANDIDATES
    CHECK_CANDIDATES --> CHECK_RETURN
    CHECK_RETURN --> CHECK_INTEGRITY
    
    CHECK_INTEGRITY --> FILTER_NET
    FILTER_NET --> RESOLVE_SYMBOLS
    RESOLVE_SYMBOLS --> GENERATE_REPORT
```

Sources: [scanners/thread_scanner.cpp:788-835](), [scanners/thread_scanner.cpp:660-748]()

## Detection Mechanisms

### Call Stack Analysis

The scanner performs detailed call stack analysis using the `enum_stack_thread` function, which uses Windows debugging APIs to walk the stack and collect return addresses.

**Call Stack Walking Process**
```mermaid
graph LR
    subgraph "Stack Walking"
        ESThread["enum_stack_thread()"]
        SW64["StackWalk64()<br/>64-bit Walking"]
        SW32["StackWalk()<br/>32-bit Walking"]
    end
    
    subgraph "Analysis"
        ASI["analyzeCallStackInfo()"]
        ACS["_analyzeCallStack()"]
        SHC["Shellcode Detection"]
        DOT_NET["Managed Code Detection"]
    end
    
    subgraph "Context Details"
        CD["ctx_details"]
        CS["callStack vector"]
        RET["ret_on_stack"]
    end
    
    ESThread --> SW64
    ESThread --> SW32
    SW64 --> CD
    SW32 --> CD
    
    CD --> CS
    CD --> RET
    CS --> ASI
    ASI --> ACS
    ACS --> SHC
    ACS --> DOT_NET
```

Sources: [scanners/thread_scanner.cpp:71-118](), [scanners/thread_scanner.cpp:306-359](), [scanners/thread_scanner.cpp:382-413]()

### Return Address Integrity Checking

The `checkReturnAddrIntegrity` function validates that the last function called matches the last system call, detecting potential call stack manipulation.

Key validation logic includes:
- Syscall to function name correlation using `SyscallTable`
- Special handling for callback returns (`NtCallbackReturn`)
- Wait reason-specific validation rules
- Cross-reference with exports mapper for low-level function resolution

Sources: [scanners/thread_scanner.cpp:179-304]()

### Suspicious Address Detection

The `reportSuspiciousAddr` function analyzes memory regions containing suspicious addresses:

1. **Memory Query**: Uses `VirtualQueryEx` to get memory region information
2. **Entropy Analysis**: Calculates entropy using `AreaStatsCalculator` 
3. **Code Detection**: Determines if region contains executable code
4. **Threshold Filtering**: Applies entropy threshold (`ENTROPY_TRESHOLD = 3.0`) to filter low-entropy regions

Sources: [scanners/thread_scanner.cpp:617-639](), [scanners/thread_scanner.cpp:603-615]()

## Symbol Resolution Integration

The Thread Scanner integrates with multiple symbol resolution mechanisms to provide context for detected addresses.

**Symbol Resolution Hierarchy**
```mermaid
graph TD
    subgraph "Address Resolution"
        ADDR["Suspicious Address"]
        RESOLVE["resolveAddrToString()"]
    end
    
    subgraph "Resolution Sources"
        PSM["ProcessSymbolsManager<br/>Debug Symbols"]
        LLNR["resolveLowLevelFuncName()<br/>Export-based Resolution"]
        MOD["Module Information"]
    end
    
    subgraph "Priority Logic"
        CHOOSE["choosePreferredFunctionName()"]
        SYSCALL_CHECK["SyscallTable::isSyscallFunc()"]
        FINAL_NAME["Final Function Name"]
    end
    
    ADDR --> RESOLVE
    RESOLVE --> PSM
    RESOLVE --> LLNR
    RESOLVE --> MOD
    
    PSM --> CHOOSE
    LLNR --> CHOOSE
    CHOOSE --> SYSCALL_CHECK
    SYSCALL_CHECK --> FINAL_NAME
```

Sources: [scanners/thread_scanner.cpp:528-566](), [scanners/thread_scanner.cpp:479-526](), [scanners/thread_scanner.cpp:160-177]()

## Report Generation

### ThreadScanReport Structure

The `ThreadScanReport` class extends `ModuleScanReport` and provides comprehensive thread analysis results with detailed JSON serialization capabilities.

Key report components:
- **Thread Information**: State, wait reason, wait time
- **Context Details**: Register values, call stack, return addresses  
- **Indicators**: Set of suspicious behavior flags
- **Module Information**: Details about suspicious memory regions
- **Statistics**: Entropy and code analysis results
- **Symbol Resolution**: Address-to-symbol mappings

Sources: [scanners/thread_scanner.h:69-258]()

### JSON Output Format

The report supports different detail levels through the `t_json_level` parameter:

- **Basic**: Core threat indicators and thread state
- **Detailed**: Full call stack, symbol resolution, and integrity checks
- **Debug**: Extended diagnostic information

Key JSON sections include:
- `thread_info`: Thread state and execution context
- `indicators`: Array of threat indicators  
- `callstack`: Stack frame details with symbol resolution
- `module`: Memory region information for suspicious addresses

Sources: [scanners/thread_scanner.h:90-238]()

---

# Page: Artefact Scanner

# Artefact Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/artefact_scanner.cpp](scanners/artefact_scanner.cpp)
- [scanners/artefact_scanner.h](scanners/artefact_scanner.h)

</details>



## Purpose and Scope

The Artefact Scanner detects partial or complete PE (Portable Executable) structures in process memory that are not associated with legitimately loaded modules. This component is essential for identifying injected code, process hollowing, reflective DLL loading, and other malware techniques that leave PE fragments scattered in memory regions. For comprehensive memory analysis that includes legitimate modules, see [Working Set Scanner](#3.3). For detection of code modifications in legitimate modules, see [Code Scanner](#3.4).

## Architecture Overview

The Artefact Scanner operates through a multi-stage detection process that reconstructs PE structures from memory fragments and validates their authenticity.

### Core Components

```mermaid
graph TD
    AS["ArtefactScanner"] --> AMS["ArtefactsMapping"]
    AS --> PA["PeArtefacts"]
    AS --> ASR["ArtefactScanReport"]
    
    AMS --> DOS["IMAGE_DOS_HEADER*"]
    AMS --> NT["IMAGE_FILE_HEADER*"]
    AMS --> SEC["IMAGE_SECTION_HEADER*"]
    
    PA --> BaseCalc["PE Base Calculation"]
    PA --> SizeCalc["Image Size Calculation"]
    
    ASR --> WSR["WorkingSetScanReport"]
    ASR --> PA
    
    AS --> MPD["MemPageData"]
    AS --> PFS["ProcessFeatureScanner"]
```

**ArtefactScanner Class Hierarchy**
Sources: [scanners/artefact_scanner.h:157-177]()

The `ArtefactScanner` class extends `ProcessFeatureScanner` and serves as the main orchestrator for PE artifact detection. It maintains references to memory page data and process details, coordinating the search for PE structures across memory regions.

### Data Structures

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `PeArtefacts` | Represents detected PE fragments | `peBaseOffset`, `ntFileHdrsOffset`, `secHdrsOffset`, `calculatedImgSize` |
| `ArtefactsMapping` | Internal mapping of found structures | `dos_hdr`, `nt_file_hdr`, `sec_hdr`, `pe_image_base` |
| `ArtefactScanReport` | Final scan results | `artefacts`, `has_shellcode`, `protection` |

Sources: [scanners/artefact_scanner.h:22-114](), [scanners/artefact_scanner.h:178-236](), [scanners/artefact_scanner.h:116-154]()

## Detection Workflow

The scanner follows a systematic approach to locate and validate PE structures in memory:

```mermaid
graph TD
    Start["scanRemote()"] --> LoadMem["Load Memory Page"]
    LoadMem --> SearchArts["findArtefacts()"]
    
    SearchArts --> SearchMZ["Search MZ Header"]
    SearchArts --> SearchNT["Search NT Header"]
    SearchArts --> SearchSec["Search Section Headers"]
    
    SearchMZ --> ValidateMZ["Validate DOS Header"]
    SearchNT --> ValidateNT["Validate NT File Header"]
    SearchSec --> ValidateSec["Validate Section Headers"]
    
    ValidateMZ --> CalcBase["calcPeBase()"]
    ValidateNT --> CalcBase
    ValidateSec --> CalcBase
    
    CalcBase --> CalcSize["calcImageSize()"]
    CalcSize --> GenArts["generateArtefacts()"]
    
    GenArts --> CheckShell["hasShellcode()"]
    CheckShell --> Report["ArtefactScanReport"]
```

**Main Detection Process**
Sources: [scanners/artefact_scanner.cpp:876-903](), [scanners/artefact_scanner.cpp:734-834]()

### Multi-Stage Search Process

The scanner performs multiple passes through memory, each with increasing specificity:

1. **Initial MZ Search**: Looks for complete MZ-PE headers using `findMzPe()`
2. **NT Header Search**: Searches for NT File Headers using `findNtFileHdr()`
3. **Section Header Search**: Locates section tables using `findSecByPatterns()`
4. **Cross-Validation**: Validates relationships between found structures
5. **Base Calculation**: Determines the original PE image base address

Sources: [scanners/artefact_scanner.cpp:742-833]()

## Pattern Matching System

The scanner uses sophisticated pattern matching to identify PE structures:

### MZ Header Detection

```mermaid
graph LR
    Search["Memory Search"] --> MZSig["MZ Signature<br/>0x4D5A"]
    MZSig --> Stub["DOS Stub Patterns"]
    Stub --> Validate["Validate DOS Header"]
    Validate --> Base["Calculate PE Base"]
```

**DOS Header Pattern Detection**
Sources: [scanners/artefact_scanner.cpp:254-296]()

The scanner searches for both direct MZ signatures and characteristic DOS stub patterns. Two common stub patterns are used:
- Pattern 1: `0x0E, 0x1F, 0xBA, 0x0E, 0x00, 0xB4, 0x09, 0xCD, 0x21, 0xB8, 0x01, 0x4C, 0xCD, 0x21`
- Pattern 2: `0xBA, 0x10, 0x00, 0x0E, 0x1F, 0xB4, 0x09, 0xCD, 0x21, 0xB8, 0x01, 0x4C, 0xCD, 0x21`

### NT File Header Detection

The scanner searches for architecture-specific machine type patterns:

| Architecture | Machine Type | Characteristics |
|-------------|--------------|-----------------|
| x86 | `IMAGE_FILE_MACHINE_I386` (0x014c) | `IMAGE_FILE_32BIT_MACHINE` |
| x64 | `IMAGE_FILE_MACHINE_AMD64` (0x8664) | `IMAGE_FILE_LARGE_ADDRESS_AWARE` |

Sources: [scanners/artefact_scanner.cpp:497-557]()

### Section Header Detection

Section headers are identified through:
- Direct section name patterns (e.g., ".text")
- Characteristic field patterns for executable sections
- Validation of section characteristics flags

Sources: [scanners/artefact_scanner.cpp:374-426]()

## Validation and Reconstruction

### Structure Validation

The scanner performs extensive validation to ensure detected structures are legitimate:

```mermaid
graph TD
    Validate["Structure Validation"] --> HdrAlign["validate_hdrs_alignment()"]
    Validate --> SecValid["is_valid_section()"]
    Validate --> FileValid["is_valid_file_hdr()"]
    
    HdrAlign --> CalcOffset["calc_sec_hdrs_offset()"]
    SecValid --> CheckChar["Check Characteristics"]
    FileValid --> CheckMachine["Check Machine Type"]
    
    CalcOffset --> AlignCheck["Alignment Verification"]
    CheckChar --> MemAccess["Memory Access Rights"]
    CheckMachine --> OptHdrSize["Optional Header Size"]
```

**Validation Process**
Sources: [scanners/artefact_scanner.cpp:52-65](), [scanners/artefact_scanner.cpp:102-123](), [scanners/artefact_scanner.cpp:454-495]()

### PE Base Address Calculation

The scanner uses multiple methods to determine the original PE base address:

1. **MZ Offset Method**: Calculates base from MZ header location
2. **Pattern-Based Method**: Uses DOS stub patterns to locate PE start
3. **Page Alignment Method**: Assumes page-aligned PE placement

Sources: [scanners/artefact_scanner.cpp:150-174]()

### Image Size Calculation

The `calcImgSize()` function reconstructs the full PE image size by:
- Enumerating all valid section headers
- Determining the highest section RVA
- Calculating the size of the final section
- Validating memory region accessibility

Sources: [scanners/artefact_scanner.cpp:176-226]()

## Integration Points

### Memory Page Integration

The scanner integrates closely with the memory management system:

```mermaid
graph LR
    MPD["MemPageData"] --> AS["ArtefactScanner"]
    AS --> Scan["scanRemote()"]
    Scan --> PrevPage["findInPrevPages()"]
    PrevPage --> Extended["Extended Search"]
    Extended --> Report["ArtefactScanReport"]
```

**Memory Page Processing**
Sources: [scanners/artefact_scanner.cpp:836-860]()

### Process Scanner Integration

The Artefact Scanner is called by the main `ProcessScanner` for memory regions that:
- Are not associated with loaded modules
- Have executable permissions
- Show signs of containing code or PE structures

### Reporting System Integration

Results are packaged into `ArtefactScanReport` objects that include:
- Complete PE artifact information
- Shellcode detection results
- Memory protection details
- Calculated image boundaries

Sources: [scanners/artefact_scanner.h:116-154]()

## Advanced Features

### Multi-Page Search

When artifacts are not found in the current memory page, the scanner performs backward searches through previous memory pages within the same allocation base. This handles cases where PE headers are separated from their sections across page boundaries.

Sources: [scanners/artefact_scanner.cpp:836-860]()

### Shellcode Detection

The scanner can detect when PE artifacts coexist with shellcode by:
- Comparing total region size with calculated PE image size
- Checking if PE base offset indicates additional code before the PE
- Flagging regions that contain both PE structures and extra executable content

Sources: [scanners/artefact_scanner.cpp:862-874]()

### Architecture Detection

The scanner automatically detects PE architecture (32-bit vs 64-bit) from:
- NT File Header machine type
- Process architecture when headers are incomplete
- Optional header size validation

Sources: [scanners/artefact_scanner.cpp:721-730]()

---

# Page: Working Set Scanner

# Working Set Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/workingset_scanner.cpp](scanners/workingset_scanner.cpp)
- [scanners/workingset_scanner.h](scanners/workingset_scanner.h)

</details>



## Purpose and Scope

The Working Set Scanner is responsible for detecting code implants and suspicious content within process memory regions that are not part of legitimate loaded modules. It analyzes memory pages in the process working set to identify shellcode, obfuscated content, and PE artifacts that may indicate malicious injection techniques such as process hollowing or reflective DLL loading.

For detection of hooks within legitimate modules, see [Hook Detection](#3.5). For PE artifact detection specifically, see [Artefact Scanner](#3.2).

## System Overview

The Working Set Scanner operates as part of PE-sieve's modular scanner architecture, focusing on memory regions that fall outside the scope of traditional module scanning. It combines multiple detection techniques including pattern matching, statistical analysis, and PE structure detection to identify suspicious code implants.

### Core Components

```mermaid
graph TB
    WS["WorkingSetScanner"] --> SR["scanRemote()"]
    SR --> IV["Memory Page Validation"]
    SR --> EX["isExecutable()"]
    SR --> SEA["scanExecutableArea()"]
    
    SEA --> AS["ArtefactScanner"]
    SEA --> CAC["checkAreaContent()"]
    
    CAC --> PM["Pattern Matching"]
    CAC --> SA["Statistical Analysis"]
    CAC --> OD["Obfuscation Detection"]
    
    AS --> WSR["WorkingSetScanReport"]
    CAC --> WSR
    
    WSR --> TG["generateTags()"]
    WSR --> JSON["JSON Output"]
```

Sources: [scanners/workingset_scanner.h:147-175](), [scanners/workingset_scanner.cpp:307-368]()

## Memory Region Analysis

The scanner processes memory regions through a structured validation and analysis pipeline:

### Memory Page Validation

The scanner first validates that memory pages meet criteria for analysis:

| Validation Step | Purpose | Implementation |
|----------------|---------|----------------|
| Page Info Fill | Ensure memory region is accessible | `MemPageData::fillInfo()` |
| Alloc Base Check | Verify memory region consistency | Compare with `memRegion.alloc_base` |
| Size Verification | Confirm region size matches expectations | Compare calculated vs expected size |
| Executable Check | Determine if page warrants scanning | `isExecutable()` method |

The `isExecutable()` method determines scanning eligibility based on page protection attributes and data scanning mode configuration:

```mermaid
graph TD
    IE["isExecutable()"] --> UE["util::is_executable()"]
    IE --> IPE["isPotentiallyExecutable()"]
    
    IPE --> DSM["Check t_data_scan_mode"]
    IPE --> DEP["DEP Status Check"]
    IPE --> MAN["Managed Process Check"]
    IPE --> ACC["Page Access Rights"]
    
    DSM --> PDS1["PE_DATA_SCAN_NO_DEP"]
    DSM --> PDS2["PE_DATA_SCAN_DOTNET"]
    DSM --> PDS3["PE_DATA_SCAN_INACCESSIBLE"]
```

Sources: [scanners/workingset_scanner.cpp:161-200](), [scanners/workingset_scanner.cpp:318-336]()

## Detection Mechanisms

### Pattern Matching Detection

The scanner utilizes the global `PatternMatcher` (`g_Matcher`) to identify known code signatures:

```mermaid
graph LR
    GM["g_Matcher"] --> FAP["findAllPatterns()"]
    FAP --> AM["allMatched vector"]
    GM --> FC["filterCustom()"]
    FC --> CM["custom_matched vector"]
    
    AM --> WSR["WorkingSetScanReport"]
    CM --> WSR
    CM --> GT["generateTags()"]
```

The pattern matching process operates on loaded memory data and supports different shellcode detection modes:

| Mode | Constant | Behavior |
|------|----------|----------|
| Patterns Only | `SHELLC_PATTERNS` | Uses only signature matching |
| Statistics Only | `SHELLC_STATS` | Uses only statistical analysis |
| Patterns OR Stats | `SHELLC_PATTERNS_OR_STATS` | Either method triggers detection |
| Patterns AND Stats | `SHELLC_PATTERNS_AND_STATS` | Both methods must agree |

Sources: [scanners/workingset_scanner.cpp:86-103](), [scanners/workingset_scanner.cpp:19-28]()

### Statistical Analysis

When `CALC_PAGE_STATS` is enabled, the scanner performs statistical analysis of memory content:

```mermaid
graph TD
    SA["Statistical Analysis"] --> MSS["MultiStatsSettings"]
    SA --> ASC["AreaStatsCalculator"]
    
    MSS --> CS["fillCodeStrings()"]
    ASC --> FILL["calc.fill()"]
    
    FILL --> RMS["RuleMatchersSet"]
    RMS --> CODE["RULE_CODE matcher"]
    RMS --> OBF["RULE_OBFUSCATED matcher"]
    RMS --> ENC["RULE_ENCRYPTED matcher"]
    
    CODE --> CI["Code Identification"]
    OBF --> OI["Obfuscation Detection"]
    ENC --> ED["Encryption Detection"]
```

The statistical analysis examines byte patterns, entropy, and string characteristics to identify code-like content and obfuscation techniques.

Sources: [scanners/workingset_scanner.cpp:104-139](), [scanners/workingset_scanner.h:17-21]()

### PE Artifact Detection

For memory regions that aren't already scanned as modules, the scanner delegates to `ArtefactScanner`:

```mermaid
graph TB
    SEA["scanExecutableArea()"] --> ISM["isScannedAsModule()"]
    SEA --> AS["ArtefactScanner"]
    
    ISM --> MT["mapping_type == MEM_IMAGE"]
    ISM --> HM["processReport.hasModule()"]
    
    AS --> SR["scanRemote()"]
    SR --> PEA["PE Artifacts Found"]
    
    PEA --> WSR1["WorkingSetScanReport (PE)"]
    SEA --> WSR2["WorkingSetScanReport (Shellcode)"]
```

Sources: [scanners/workingset_scanner.cpp:202-241](), [scanners/workingset_scanner.cpp:243-252]()

## Image Mapping Handling

The scanner includes special handling for `MEM_IMAGE` type mappings that may represent detached or unmapped modules:

### Detached Module Scanning

```mermaid
graph TD
    SI["scanImg()"] --> LMN["loadMappedName()"]
    SI --> RMD["RemoteModuleData"]
    SI --> MD["ModuleData"]
    
    RMD --> II["isInitialized()"]
    MD --> LO["loadOriginal()"]
    
    II --> SFH["scanForHollows()"]
    LO --> SFH
    SFH --> SFH2["scanForHooks()"]
    
    SFH --> SS1["SCAN_SUSPICIOUS"]
    SFH --> SE["SCAN_ERROR"]
    SFH2 --> SS2["SCAN_SUSPICIOUS"]
```

This process handles modules that may have been unmapped from the PEB but still exist in memory, often indicating process hollowing or similar techniques.

Sources: [scanners/workingset_scanner.cpp:254-305]()

## Report Generation

### WorkingSetScanReport Structure

The `WorkingSetScanReport` class extends `ModuleScanReport` with working set-specific information:

| Field | Type | Purpose |
|-------|------|---------|
| `is_executable` | bool | Page has executable characteristics |
| `is_listed_module` | bool | Region belongs to a known module |
| `has_pe` | bool | Contains PE artifacts |
| `has_shellcode` | bool | Contains shellcode patterns |
| `protection` | DWORD | Memory protection flags |
| `mapping_type` | DWORD | Memory mapping type |
| `custom_matched` | vector | Custom pattern matches |
| `data_cache` | ByteBuffer | Cached memory content for suspicious regions |

### Tag File Generation

The scanner can generate tag files containing pattern match locations:

```mermaid
graph LR
    GT["generateTags()"] --> CM["custom_matched"]
    GT --> PR["patch_report file"]
    
    CM --> MTT["match_to_tag()"]
    MTT --> WO["Write Offset"]
    MTT --> WN["Write Name"]
    MTT --> WS["Write Size"]
```

Tag files use semicolon-delimited format: `offset;pattern_name;size`

Sources: [scanners/workingset_scanner.cpp:46-65](), [scanners/workingset_scanner.h:28-143]()

## Configuration Integration

The Working Set Scanner respects various configuration parameters from `t_params`:

| Parameter | Effect |
|-----------|--------|
| `shellcode` | Controls shellcode detection mode |
| `obfuscated` | Enables obfuscation detection |
| `data` | Controls data scanning scope |
| `no_hooks` | Disables hook scanning in detached modules |
| `quiet` | Suppresses diagnostic output |
| `use_cache` | Enables module caching |

The scanner adapts its behavior based on process characteristics such as DEP status and managed (.NET) process detection.

Sources: [scanners/workingset_scanner.cpp:176-200](), [scanners/workingset_scanner.cpp:295-303]()

---

# Page: Code Scanner

# Code Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/code_scanner.cpp](scanners/code_scanner.cpp)
- [scanners/code_scanner.h](scanners/code_scanner.h)

</details>



The Code Scanner is a specialized component within PE-sieve's scanner system responsible for detecting code modifications, patches, and hooks by comparing original PE modules from disk with their in-memory counterparts. It performs byte-level analysis of executable sections to identify unauthorized code changes that may indicate malware injection or process manipulation.

For information about detecting hooks specifically in Import Address Tables, see [IAT Scanner](#3.6). For broader hook detection strategies, see [Hook Detection](#3.5).

## Purpose and Scope

The `CodeScanner` class detects:
- Inline hooks and code patches
- Process unpacking activities  
- Code injection modifications
- Export table manipulations
- Load configuration tampering

It operates by loading the original module from disk, reading the in-memory version from the target process, and performing detailed byte-by-byte comparisons of executable sections.

## Architecture Overview

```mermaid
graph TB
    subgraph "Input Data"
        MD[ModuleData<br/>"Original from disk"]
        RMD[RemoteModuleData<br/>"In-memory version"]
        PROC[Process Handle]
    end
    
    subgraph "CodeScanner Components"
        CS[CodeScanner<br/>"Main scanner class"]
        CSR[CodeScanReport<br/>"Results container"]
    end
    
    subgraph "Section Processing"
        CES[collectExecutableSections<br/>"Identifies scannable sections"]
        PS[PeSection<br/>"Section wrapper"]
    end
    
    subgraph "Analysis Engine"
        SS[scanSection<br/>"Section comparison"]
        CP[collectPatches<br/>"Patch identification"]
        PA[PatchAnalyzer<br/>"Hook analysis"]
    end
    
    subgraph "Preprocessing"
        CI[clearIAT<br/>"Remove IAT differences"]
        CE[clearExports<br/>"Remove export differences"]  
        CLC[clearLoadConfig<br/>"Remove guard differences"]
    end
    
    subgraph "Output"
        PL[PatchList<br/>"Detected modifications"]
        TAGS[generateTags<br/>"TAG file output"]
    end
    
    MD --> CS
    RMD --> CS
    PROC --> CS
    
    CS --> CES
    CES --> PS
    PS --> SS
    
    SS --> CI
    SS --> CE
    SS --> CLC
    SS --> CP
    
    CP --> PA
    PA --> PL
    PL --> CSR
    CSR --> TAGS
    
    style CS fill:#e1f5fe
    style SS fill:#fff3e0
    style PL fill:#e8f5e8
```

**Sources:** [scanners/code_scanner.h:107-143](), [scanners/code_scanner.cpp:339-393]()

## Core Scanning Process

The `CodeScanner::scanRemote()` method orchestrates the entire scanning process through several distinct phases:

```mermaid
graph TD
    subgraph "Initialization Phase"
        INIT[Initialize Scanner<br/>"Check moduleData/remoteModData"]
        REPORT[Create CodeScanReport<br/>"Allocate result container"]
    end
    
    subgraph "Section Collection"
        COLLECT[collectExecutableSections<br/>"Find executable sections"]
        FILTER[Filter Sections<br/>"IMAGE_SCN_MEM_EXECUTE check"]
        CODE_CHECK[is_code check<br/>"Verify contains code"]
    end
    
    subgraph "Base Address Handling"
        LOAD_BASE[Get Load Base<br/>"moduleHandle address"]
        HDR_BASE[Get Header Base<br/>"PE header ImageBase"]
        COMPARE_BASES[Compare Bases<br/>"Check for relocation"]
    end
    
    subgraph "Scanning Execution"
        SCAN1[scanUsingBase<br/>"Scan with load base"]
        SCAN2[scanUsingBase<br/>"Scan with header base"]
        CHOOSE[Choose Best Result<br/>"Minimize false positives"]
    end
    
    subgraph "Post-Processing"
        POST[postProcessScan<br/>"Check hooked exports"]
        CLEANUP[freeExecutableSections<br/>"Release memory"]
    end
    
    INIT --> REPORT
    REPORT --> COLLECT
    COLLECT --> FILTER
    FILTER --> CODE_CHECK
    
    CODE_CHECK --> LOAD_BASE
    LOAD_BASE --> HDR_BASE
    HDR_BASE --> COMPARE_BASES
    
    COMPARE_BASES --> SCAN1
    SCAN1 --> SCAN2
    SCAN2 --> CHOOSE
    
    CHOOSE --> POST
    POST --> CLEANUP
    
    style SCAN1 fill:#fff3e0
    style SCAN2 fill:#fff3e0
    style POST fill:#e8f5e8
```

**Sources:** [scanners/code_scanner.cpp:339-393](), [scanners/code_scanner.cpp:298-337]()

## Section Analysis and Filtering

Before performing byte-level comparisons, the scanner applies several preprocessing steps to eliminate legitimate differences that would otherwise generate false positives:

### Executable Section Collection

The `collectExecutableSections()` method identifies sections suitable for scanning:

| Selection Criteria | Purpose |
|-------------------|---------|
| `IMAGE_SCN_MEM_EXECUTE` flag | Standard executable marking |
| Entry point section | Always scanned regardless of flags |
| `is_code()` validation | Confirms section contains executable code |
| `isSectionExecutable()` check | Cross-validates with memory protection |

### Preprocessing Operations

```mermaid
graph LR
    subgraph "Original Section"
        ORIG[PeSection<br/>"From disk"]
    end
    
    subgraph "Remote Section"  
        REM[PeSection<br/>"From memory"]
    end
    
    subgraph "Cleaning Operations"
        IAT[clearIAT<br/>"Zero IAT entries"]
        EXP[clearExports<br/>"Zero export addresses"] 
        GUARD[clearLoadConfig<br/>"Clear guard pointers"]
    end
    
    subgraph "Comparison"
        MEMCMP[memcmp<br/>"Byte comparison"]
        RESULT[Section Status<br/>"NOT_MODIFIED/PATCHED/UNPACKED"]
    end
    
    ORIG --> IAT
    REM --> IAT
    IAT --> EXP
    EXP --> GUARD
    GUARD --> MEMCMP
    MEMCMP --> RESULT
    
    style IAT fill:#fff3e0
    style EXP fill:#fff3e0  
    style GUARD fill:#fff3e0
```

**Sources:** [scanners/code_scanner.cpp:179-233](), [scanners/code_scanner.cpp:31-127]()

## Patch Detection and Analysis

The `collectPatches()` method performs detailed analysis of detected differences:

### Patch Collection Algorithm

```mermaid
graph TD
    subgraph "Byte-by-Byte Analysis"
        START[Start Comparison<br/>"i = 0"]
        CHECK[Compare Bytes<br/>"orig_code[i] vs patched_code[i]"]
        SAME[Bytes Match<br/>"Close current patch"]
        DIFF[Bytes Differ<br/>"Continue/start patch"]
    end
    
    subgraph "Patch Management"
        OPEN[Open New Patch<br/>"PatchList::Patch creation"]
        ANALYZE[Analyze Hook<br/>"PatchAnalyzer::analyzeHook"]
        CLOSE[Close Patch<br/>"setEnd() call"]
    end
    
    subgraph "Hook Analysis"
        HOOK_SIZE[Get Hook Size<br/>"Parsed instruction size"]
        SKIP[Skip Parsed Bytes<br/>"i += parsed_size"]
        OTHER[Analyze Other<br/>"Non-hook modifications"]
    end
    
    START --> CHECK
    CHECK --> SAME
    CHECK --> DIFF
    
    SAME --> CLOSE
    DIFF --> OPEN
    OPEN --> ANALYZE
    ANALYZE --> HOOK_SIZE
    HOOK_SIZE --> SKIP
    HOOK_SIZE --> OTHER
    
    SKIP --> CHECK
    OTHER --> CHECK
    CLOSE --> CHECK
    
    style ANALYZE fill:#fff3e0
    style HOOK_SIZE fill:#e8f5e8
```

### Section Status Classification

| Status | Condition | Description |
|--------|-----------|-------------|
| `SECTION_NOT_MODIFIED` | `memcmp() == 0` | No differences detected |
| `SECTION_PATCHED` | `patchesList.size() > 0` | Code modifications found |
| `SECTION_UNPACKED` | Padding differences | Likely unpacking activity |
| `SECTION_SCAN_ERR` | Processing failure | Unable to complete scan |

**Sources:** [scanners/code_scanner.cpp:129-165](), [scanners/code_scanner.h:16-21]()

## Report Generation and Output

The `CodeScanReport` class aggregates scan results and provides multiple output formats:

### Report Structure

```mermaid
graph TB
    subgraph "Core Report Data"
        CSR[CodeScanReport]
        STR[sectionToResult<br/>"Map<DWORD, t_section_status>"]
        PL[patchesList<br/>"PatchList collection"]
        BASE[relocBase<br/>"Optimal base address"]
    end
    
    subgraph "Metrics"
        SCANNED[scannedCount<br/>"Successfully analyzed"]
        INACC[inaccessibleCount<br/>"Failed sections"] 
        UNPACKED[unpackedCount<br/>"Unpacking indicators"]
        PATCHES[patchCount<br/>"Total modifications"]
    end
    
    subgraph "Output Formats"
        JSON[toJSON<br/>"Structured report"]
        TAGS[generateTags<br/>"TAG file format"]
    end
    
    CSR --> STR
    CSR --> PL
    CSR --> BASE
    
    STR --> SCANNED
    STR --> INACC
    STR --> UNPACKED
    PL --> PATCHES
    
    SCANNED --> JSON
    INACC --> JSON
    UNPACKED --> JSON
    PATCHES --> JSON
    
    PL --> TAGS
    
    style CSR fill:#e1f5fe
    style JSON fill:#e8f5e8
    style TAGS fill:#e8f5e8
```

### Configuration Options

The scanner behavior can be customized through configuration flags:

| Option | Method | Purpose |
|--------|--------|---------|
| `isScanData` | `setScanData()` | Include data sections in scan |
| `isScanInaccessible` | `setScanInaccessible()` | Attempt to scan protected sections |

**Sources:** [scanners/code_scanner.h:12-103](), [scanners/code_scanner.cpp:13-28]()

## Integration with Analysis Systems

The Code Scanner integrates with other PE-sieve components for comprehensive analysis:

### Post-Processing Integration

The `postProcessScan()` method enhances patch analysis by:
- Creating local exports mapping via `peconv::ExportsMapper`
- Checking patches against known export addresses
- Identifying hooked API functions through `PatchList::checkForHookedExports()`

### Scanner Ecosystem Integration

```mermaid
graph LR
    subgraph "Related Scanners"
        CS[CodeScanner<br/>"Code modifications"]
        HS[HeaderScanner<br/>"PE structure"]
        TS[ThreadScanner<br/>"Call stacks"] 
        IS[IATScanner<br/>"Import hooks"]
    end
    
    subgraph "Shared Components"
        PA[PatchAnalyzer<br/>"Hook analysis"]
        PL[PatchList<br/>"Modification tracking"]
        MD[ModuleData<br/>"Original PE"]
        RMD[RemoteModuleData<br/>"Memory PE"]
    end
    
    CS --> PA
    CS --> PL
    TS --> PA
    IS --> PL
    
    CS --> MD
    CS --> RMD
    HS --> MD
    HS --> RMD
    
    style CS fill:#e1f5fe
    style PA fill:#fff3e0
    style PL fill:#e8f5e8
```

**Sources:** [scanners/code_scanner.cpp:395-405](), [scanners/patch_analyzer.h](), [scanners/patch_list.h]()

---

# Page: Hook Detection

# Hook Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/module_scanner.h](scanners/module_scanner.h)
- [scanners/patch_analyzer.cpp](scanners/patch_analyzer.cpp)
- [scanners/patch_analyzer.h](scanners/patch_analyzer.h)
- [scanners/patch_list.cpp](scanners/patch_list.cpp)
- [scanners/patch_list.h](scanners/patch_list.h)
- [scanners/pe_section.h](scanners/pe_section.h)

</details>



Hook Detection is a specialized analysis component within PE-sieve that examines code patches to identify and classify inline hooks and address replacements. When the Code Scanner detects differences between original and in-memory code, the hook detection system analyzes these patches to determine if they represent hooking techniques and extracts the target addresses where execution is redirected.

The hook detection system is primarily implemented through the `PatchAnalyzer` class, which uses instruction parsing and pattern recognition to identify common hooking patterns and extract hook target information. For IAT-specific hooks, see the [IAT Scanner](#3.6). For broader code modification detection, see the [Code Scanner](#3.4).

## Hook Detection Architecture

The hook detection system is centered around the `PatchAnalyzer` class, which analyzes code patches identified by the Code Scanner to determine if they represent hooks and extract hook target information. The system distinguishes between different types of hooks and code modifications:

1. **Inline hooks** - Direct code modifications that redirect execution flow
2. **Address replacements** - Modification of relocated address fields
3. **Other modifications** - Breakpoints, padding changes, and unidentified patches

### Hook Detection Components

```mermaid
classDiagram
    class PatchAnalyzer {
        -ModuleData moduleData
        -DWORD sectionRVA  
        -PBYTE patchedCode
        -size_t codeSize
        -bool isModule64bit
        -set~DWORD~ relocs
        +analyzeHook(Patch) size_t
        +analyzeOther(Patch) size_t
        -_analyzeHook(Patch, BYTE*, ULONGLONG) size_t
        -_analyzeRelocated(Patch, BYTE*) size_t
        -parseJmp(Patch, BYTE*, ULONGLONG) size_t
        -parseShortJmp(Patch, BYTE*, ULONGLONG) size_t
        -parseJmpViaAddr(Patch, BYTE*, ULONGLONG) size_t
        -parseMovJmp(Patch, BYTE*, bool) size_t
        -parsePushRet(Patch, BYTE*) size_t
        -is64Modifier(BYTE) bool
        -isLongModifier(BYTE) bool
        +getJmpDestAddr~T~(ULONGLONG, int, T) ULONGLONG
    }
    
    class Patch {
        +DWORD startRva
        +DWORD endRva
        +HMODULE moduleBase
        +t_patch_type type
        +bool isDirect
        +ULONGLONG hookTargetVA
        +ULONGLONG hookTargetModule
        +string hookTargetModName
        +string hooked_func
        +bool isTargetSuspicious
        +BYTE paddingVal
        +setHookTarget(ULONGLONG, bool, t_patch_type)
        +setHookTargetInfo(ULONGLONG, bool, string) bool
        +getHookTargetVA() ULONGLONG
        +resolveHookedExport(ExportsMapper) bool
    }
    
    class PatchList {
        +vector~Patch*~ patches
        +insert(Patch*)
        +size() size_t
        +checkForHookedExports(ExportsMapper) size_t
        +toJSON(stringstream, size_t, bool) bool
        +toTAGs(ofstream, char) size_t
        +deletePatches()
    }
    
    class HookOpcodes {
        <<enumeration>>
        OP_SHORTJMP 0xEB
        OP_JMP 0xE9
        OP_CALL_DWORD 0xE8
        OP_PUSH_DWORD 0x68
        OP_JMP_VIA_ADDR_B1 0xFF
        OP_JMP_VIA_ADDR_B2 0x25
    }
    
    class PatchTypes {
        <<enumeration>>
        PATCH_UNKNOWN
        HOOK_INLINE
        HOOK_ADDR_REPLACEMENT
        PATCH_PADDING
        PATCH_BREAKPOINT
    }
    
    PatchAnalyzer ..> Patch : analyzes
    PatchAnalyzer ..> HookOpcodes : uses
    Patch ..> PatchTypes : classified_as
    PatchList *-- Patch
```

Sources: [scanners/patch_analyzer.h:9-58](), [scanners/patch_list.h:20-148](), [scanners/patch_analyzer.h:13-20]()

## Hook Detection Process

The hook detection system analyzes code patches identified by the Code Scanner to classify them as hooks and extract hook target information:

### Primary Hook Analysis Workflow

```mermaid
flowchart TD
    Start(["analyzeHook(Patch)"]) --> CheckRelocated["_analyzeRelocated()"]
    CheckRelocated --> IsRelocated{"Patch RVA in\nRelocation Table?"}
    
    IsRelocated -->|Yes| AnalyzeReloc["Extract Address from\nRelocated Field"]
    IsRelocated -->|No| ValidatePtr["Validate Patch Pointer\n(min 3 bytes)"]
    
    AnalyzeReloc --> SetAddrReplacement["Set Type:\nHOOK_ADDR_REPLACEMENT"]
    SetAddrReplacement --> ReturnSize1["Return Field Size"]
    
    ValidatePtr --> CallAnalyzeHook["_analyzeHook()"]
    CallAnalyzeHook --> CheckResult{"Hook Pattern\nFound?"}
    
    CheckResult -->|Yes| SetInlineHook["Set Type:\nHOOK_INLINE"]
    CheckResult -->|No| TryOffset["Try Parsing at\nOffset -1"]
    
    TryOffset --> OffsetResult{"Hook Pattern\nFound at Offset?"}
    OffsetResult -->|Yes| AdjustSize["Adjust Size\n(subtract 1)"]
    OffsetResult -->|No| NoHook["No Hook Pattern\nIdentified"]
    
    SetInlineHook --> ReturnSize2["Return Hook Size"]
    AdjustSize --> ReturnSize2
    NoHook --> ReturnZero["Return 0"]
    ReturnSize1 --> End([End])
    ReturnSize2 --> End
    ReturnZero --> End
```

Sources: [scanners/patch_analyzer.cpp:221-246]()

### Hook Pattern Recognition

The `_analyzeHook` method identifies specific instruction patterns that indicate hooks:

```mermaid
flowchart TD
    Start(["_analyzeHook(patch_ptr)"]) --> ReadOpcode["Read First Opcode\nByte"]
    
    ReadOpcode --> CheckJmp{"Opcode == 0xE9\n(JMP) or 0xE8\n(CALL)?"}
    CheckJmp -->|Yes| ParseJmp["parseJmp()\nE9/E8 + 4-byte displacement"]
    
    CheckJmp -->|No| CheckShortJmp{"Opcode == 0xEB\n(Short JMP)?"}
    CheckShortJmp -->|Yes| ParseShortJmp["parseShortJmp()\nEB + 1-byte displacement"]
    
    CheckShortJmp -->|No| CheckPush{"Opcode == 0x68\n(PUSH DWORD)?"}
    CheckPush -->|Yes| ParsePushRet["parsePushRet()\n68 + address + C3"]
    
    CheckPush -->|No| CheckIndirect{"Opcode == 0xFF\nand next == 0x25?"}
    CheckIndirect -->|Yes| ParseJmpVia["parseJmpViaAddr()\nFF 25 + address"]
    
    CheckIndirect -->|No| Check64Modifier{"64-bit Modifier\n(0x40-0x4F)?"}
    Check64Modifier -->|Yes| HandleModifier["Process 64-bit Modifier\nAdvance to Next Byte"]
    Check64Modifier -->|No| CheckMov{"Opcode 0xB8-0xBF\n(MOV reg, imm)?"}
    
    HandleModifier --> CheckMovAfter{"Modified Opcode\n0xB8-0xBF?"}
    CheckMovAfter -->|Yes| ParseMovJmp64["parseMovJmp()\nwith 64-bit addressing"]
    CheckMovAfter -->|No| NotRecognized["Pattern Not\nRecognized"]
    
    CheckMov -->|Yes| ParseMovJmp32["parseMovJmp()\nwith 32-bit addressing"]
    CheckMov -->|No| NotRecognized
    
    ParseJmp --> ReturnSize["Return Instruction\nSize"]
    ParseShortJmp --> ReturnSize
    ParsePushRet --> ReturnSize
    ParseJmpVia --> ReturnSize
    ParseMovJmp64 --> ReturnSize
    ParseMovJmp32 --> ReturnSize
    NotRecognized --> ReturnZero["Return 0"]
    
    ReturnSize --> End([End])
    ReturnZero --> End
```

Sources: [scanners/patch_analyzer.cpp:149-177]()

## Hook Pattern Implementations

### Direct Jump/Call Instructions

The `parseJmp` method handles standard relative jumps and calls:

```mermaid
flowchart LR
    subgraph "Original Code"
        OrigInstr["mov eax, ebx\nadd eax, 1\nret"]
    end
    
    subgraph "Hooked Code"  
        HookInstr["jmp 0x12345678\nnop\nnop"]
    end
    
    subgraph "Hook Target"
        TargetCode["push eax\ncall original+5\npop eax\nret"]
    end
    
    OrigInstr -- "Gets replaced by" --> HookInstr
    HookInstr -- "Jumps to" --> TargetCode
```

Implementation details:
- Validates 5-byte instruction length
- Extracts 4-byte displacement from instruction
- Calculates target address using `getJmpDestAddr` template
- Handles both 32-bit and 64-bit addressing

Sources: [scanners/patch_analyzer.cpp:26-37]()

### Short Jump Instructions  

The `parseShortJmp` method handles 8-bit relative jumps:

- Uses 2-byte instruction format (`EB` + displacement)
- Limited to ±127 byte range
- Common in tight hooking scenarios

Sources: [scanners/patch_analyzer.cpp:13-24]()

### Indirect Jump Instructions

The `parseJmpViaAddr` method handles indirect jumps through memory addresses:

- Pattern: `FF 25` + 4-byte address
- In 32-bit: jumps to address stored at given location
- In 64-bit: RIP-relative addressing to target location

Sources: [scanners/patch_analyzer.cpp:39-52]()

### MOV+JMP Sequences

The `parseMovJmp` method detects register-based hooking:

```mermaid
flowchart TD
    Start["MOV+JMP Pattern\nDetection"] --> ParseMov["Parse MOV instruction\n(0xB8-0xBF)"]
    ParseMov --> Extract64Mod["Handle 64-bit Modifier\nif present"]
    Extract64Mod --> ExtractReg1["Extract destination\nregister ID"]
    ExtractReg1 --> FindJmp["Locate following\nJMP/CALL instruction"]
    FindJmp --> Handle64Mod2["Handle 64-bit Modifier\non JMP if present"]
    Handle64Mod2 --> ValidateJmp{"JMP reg (0xFF 0xE0-0xEF)\nor CALL reg (0xFF 0xD0-0xDF)?"}
    ValidateJmp -->|Yes| ExtractReg2["Extract source\nregister ID"]
    ValidateJmp -->|No| PatternFailed["Pattern Match\nFailed"]
    ExtractReg2 --> CompareRegs{"Register IDs\nMatch?"}
    CompareRegs -->|Yes| ExtractAddr["Extract address\nfrom MOV operand"]
    CompareRegs -->|No| RegMismatch["Register Mismatch\nError"]
    ExtractAddr --> SetTarget["Set Hook Target\nAddress"]
    SetTarget --> ReturnSize["Return Total\nInstruction Size"]
    
    PatternFailed --> ReturnZero["Return 0"]
    RegMismatch --> ReturnZero
    ReturnSize --> End([End])
    ReturnZero --> End
```

This pattern is commonly used to hook functions when direct jumps would be too conspicuous or when the target is too far for relative addressing.

Sources: [scanners/patch_analyzer.cpp:54-113]()

### PUSH+RET Sequences

The `parsePushRet` method identifies the push-return hooking technique:

- Pattern: `68` (PUSH) + 4-byte address + `C3` (RET)
- Simulates a function call by pushing target address and returning to it
- Total instruction size: 6 bytes

Sources: [scanners/patch_analyzer.cpp:115-129]()

## Hook Detection Capabilities

The hook detection system can identify and classify various types of code modifications:

| Hook Type | Pattern | Implementation | Target Extraction |
|-----------|---------|----------------|-------------------|
| Direct Jump | `E9 XX XX XX XX` | `parseJmp()` | RIP + displacement + 5 |
| Direct Call | `E8 XX XX XX XX` | `parseJmp()` | RIP + displacement + 5 |
| Short Jump | `EB XX` | `parseShortJmp()` | RIP + displacement + 2 |
| Indirect Jump | `FF 25 XX XX XX XX` | `parseJmpViaAddr()` | Address at specified location |
| MOV+JMP | `B8-BF XX XX XX XX FF E0-EF` | `parseMovJmp()` | Immediate value in MOV |
| MOV+CALL | `B8-BF XX XX XX XX FF D0-DF` | `parseMovJmp()` | Immediate value in MOV |
| PUSH+RET | `68 XX XX XX XX C3` | `parsePushRet()` | Pushed immediate value |
| Address Replacement | Any relocated field | `_analyzeRelocated()` | Direct address value |

### Non-Hook Modifications

The `analyzeOther` method classifies non-hook patches:

| Modification Type | Pattern | Detection |
|-------------------|---------|-----------|
| Padding | Repeated byte values | Same byte across entire patch |
| Breakpoint | `CC` (INT3) | Single 0xCC byte or padding of 0xCC |
| Unknown | Various | Any unrecognized modification |

Sources: [scanners/patch_analyzer.h:13-20](), [scanners/patch_list.h:11-18](), [scanners/patch_analyzer.cpp:194-219]()

## Hook Target Resolution

After identifying a hook pattern and extracting the target address, the system performs target analysis to understand where the hook redirects execution:

### Target Address Calculation

Different hook types use different addressing methods:

```mermaid
flowchart TD
    HookType["Hook Type\nIdentified"] --> IsRelative{"Relative\nAddressing?"}
    
    IsRelative -->|Yes| CalcRelative["Calculate Target:\ngetJmpDestAddr()"]
    IsRelative -->|No| DirectAddr["Use Direct Address\nfrom Instruction"]
    
    CalcRelative --> Formula["Target = CurrentVA +\nInstructionLength +\nDisplacement"]
    DirectAddr --> ValidateAddr["Validate Address\nRange"]
    Formula --> ValidateAddr
    
    ValidateAddr --> SetTarget["patch.setHookTarget()\nwith calculated address"]
    SetTarget --> MarkDirect["Mark as Direct Hook\n(isDirect = true)"]
    MarkDirect --> End([Target Extracted])
    
    subgraph "Special Cases"
        IndirectJmp["Indirect Jump (FF 25)"]
        IndirectJmp --> ReadMemory["Read target address\nfrom memory location"]
        ReadMemory --> MarkIndirect["Mark as Indirect Hook\n(isDirect = false)"]
        MarkIndirect --> End
    end
```

### Target Module Resolution

The broader PE-sieve system resolves hook targets to determine legitimacy:

```mermaid
flowchart LR
    subgraph "Hook Detection"
        Patch["Identified Hook\nPatch"]
        TargetVA["Hook Target\nVirtual Address"]
    end
    
    subgraph "Module Resolution"
        ModuleEnum["Enumerate Loaded\nModules"]
        FindModule["Find Module\nContaining Target"]
        ModuleInfo["Extract Module\nBase + Name"]
    end
    
    subgraph "Legitimacy Analysis"
        SuspiciousCheck["Check if Target\nModule is Suspicious"]
        ExportCheck["resolveHookedExport()\nFind Function Name"]
        Classification["Classify Hook\nLegitimacy"]
    end
    
    Patch --> TargetVA
    TargetVA --> ModuleEnum
    ModuleEnum --> FindModule
    FindModule --> ModuleInfo
    ModuleInfo --> SuspiciousCheck
    ModuleInfo --> ExportCheck
    SuspiciousCheck --> Classification
    ExportCheck --> Classification
```

### Export Function Resolution

The `resolveHookedExport` method attempts to identify if a hook targets a known exported function:

- Uses `peconv::ExportsMapper` to find exports by virtual address
- Updates `Patch.hooked_func` with the function name if found
- Helps distinguish between hooks targeting legitimate APIs vs. unknown code

Sources: [scanners/patch_list.cpp:124-133](), [scanners/patch_list.h:69-78](), [scanners/patch_analyzer.cpp:5-11]()

## Reporting

The `CodeScanReport` class stores all findings from the code scanning process, including:

1. A map of scanned sections and their status
2. A list of detected patches with detailed information
3. Statistics about modified, unpacked, and inaccessible sections
4. Base address information for proper relocation analysis

The report can be serialized to JSON or TAG format for further analysis or display.

Sources: [scanners/code_scanner.h:13-103](), [scanners/code_scanner.cpp:13-28]()

## Integration with PE-sieve

The Code Scanner is invoked by the `ProcessScanner` component during a full system scan:

```mermaid
sequenceDiagram
    participant User as "User/API"
    participant PE as "PE-sieve Core"
    participant PS as "ProcessScanner"
    participant CS as "CodeScanner"
    participant PA as "PatchAnalyzer"
    participant Report as "Results & Reports"
    
    User->>PE: Scan process
    PE->>PS: scanRemote()
    
    PS->>PS: scanModules()
    
    loop For each module
        PS->>CS: Create CodeScanner
        CS->>CS: scanRemote()
        CS->>CS: collectExecutableSections()
        
        loop For each section
            CS->>CS: scanSection()
            CS->>CS: collectPatches()
            CS->>PA: analyzeHook()
            PA-->>CS: Hook information
        end
        
        CS->>CS: postProcessScan()
        CS-->>PS: CodeScanReport
    end
    
    PS->>PS: resolveHooksTargets()
    PS-->>PE: ProcessScanReport
    PE-->>User: Results
```

The results from the Code Scanner are combined with findings from other scanners (like the [IAT Scanner](#3.5), [Thread Scanner](#3.1), and others) to create a comprehensive view of potential threats in the scanned process.

Sources: [scanners/code_scanner.cpp:339-393]()

## Performance Considerations

The Code Scanner includes optimizations to reduce false positives and improve performance:

1. **Clearing legitimate differences**: Import tables, export addresses, and load configuration data are cleared before comparison to avoid flagging expected differences.

2. **Alternative base checking**: If many patches are detected, the scanner tries an alternative base address to determine if the differences might be due to wrong relocation assumptions.

3. **Focused scanning**: By default, only executable sections are scanned, though data sections can be included with the appropriate settings.

4. **Optimized hook analysis**: The hook analysis uses targeted pattern matching rather than full disassembly to quickly identify common hooking techniques.

Sources: [scanners/code_scanner.cpp:54-127](), [scanners/code_scanner.cpp:365-385]()

## Configuration Options

The Code Scanner can be configured with the following options:

| Option | Description | Method |
|--------|-------------|--------|
| Scan data sections | Enable scanning of data sections with execute permissions | `setScanData(bool)` |
| Scan inaccessible sections | Try to scan sections that might be inaccessible | `setScanInaccessible(bool)` |

These options can be used to adjust the thoroughness of scanning based on performance requirements and analysis goals.

Sources: [scanners/code_scanner.h:118-119]()

---

# Page: IAT Scanner

# IAT Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/iat_scanner.cpp](scanners/iat_scanner.cpp)
- [scanners/iat_scanner.h](scanners/iat_scanner.h)

</details>



The IAT Scanner detects Import Address Table (IAT) hooks by comparing the original import table from PE files on disk with the actual function pointers in memory. This component identifies when malware has modified import table entries to redirect API calls to malicious code, a common technique used in API hooking attacks.

For information about other hook detection mechanisms, see [Hook Detection](#3.5). For details about code modification detection more broadly, see [Code Scanner](#3.4).

## Overview

IAT hooking is a technique where malware modifies the Import Address Table of a loaded module to redirect API calls through malicious code. The `IATScanner` class detects this by:

1. Reading the original import table from the PE file on disk
2. Comparing it with the current IAT values in the target process memory  
3. Identifying discrepancies that indicate potential hooks
4. Filtering results to reduce false positives from legitimate system redirections

```mermaid
graph TD
    subgraph "Input Data"
        ORIG["ModuleData<br/>(Original PE from disk)"]
        REMOTE["RemoteModuleData<br/>(PE in memory)"]
        EXPORTS["ExportsMapper<br/>(System exports database)"]
    end
    
    subgraph "IAT Scanner Core"
        SCANNER["IATScanner"]
        COMPARE["scanByOriginalTable()"]
        VALIDATE["isValidFuncFilled()"]
    end
    
    subgraph "Analysis Process"
        LIST["listAllImports()"]
        THUNK["get_thunk_at_rva()"]
        FILTER["filterResults()"]
    end
    
    subgraph "Output"
        REPORT["IATScanReport"]
        HOOKS["notCovered<br/>(Hook locations)"]
        JSON["JSON output"]
    end
    
    ORIG --> SCANNER
    REMOTE --> SCANNER
    EXPORTS --> SCANNER
    
    SCANNER --> COMPARE
    COMPARE --> LIST
    COMPARE --> THUNK
    COMPARE --> VALIDATE
    
    VALIDATE --> FILTER
    FILTER --> REPORT
    REPORT --> HOOKS
    REPORT --> JSON
```

Sources: [scanners/iat_scanner.h:61-102](), [scanners/iat_scanner.cpp:189-276]()

## Core Components

### IATScanner Class

The `IATScanner` class inherits from `ModuleScanner` and implements the core IAT hook detection logic.

| Component | Type | Purpose |
|-----------|------|---------|
| `exportsMap` | `peconv::ExportsMapper` | Maps function addresses to export information |
| `modulesInfo` | `ModulesInfo` | Information about loaded modules in target process |
| `hooksFilter` | `t_iat_scan_mode` | Filtering mode for scan results |
| `m_system32Path_str` | `std::string` | System32 directory path for filtering |
| `m_sysWow64Path_str` | `std::string` | SysWoW64 directory path for filtering |

**Key Methods:**
- `scanRemote()` - Main scanning entry point
- `scanByOriginalTable()` - Core comparison logic  
- `isValidFuncFilled()` - Validates import redirections
- `filterResults()` - Applies result filtering

Sources: [scanners/iat_scanner.h:62-102](), [scanners/iat_scanner.cpp:279-320]()

### IATScanReport Class

The `IATScanReport` class extends `ModuleScanReport` to store and format IAT scan results.

```mermaid
graph TD
    subgraph "IATScanReport Data"
        STORED["storedFunc<br/>peconv::ImportsCollection"]
        COVERED["notCovered<br/>peconv::ImpsNotCovered"] 
        STATUS["status<br/>t_scan_status"]
    end
    
    subgraph "Output Methods"
        JSON_OUT["toJSON()"]
        LIST_OUT["generateList()"]
        HOOKS_JSON["hooksToJSON()"]
    end
    
    subgraph "Formatting Helpers"
        FORMAT_FUNC["formatHookedFuncName()"]
        FORMAT_TARGET["formatTargetName()"]
    end
    
    STORED --> JSON_OUT
    COVERED --> JSON_OUT
    STATUS --> JSON_OUT
    
    JSON_OUT --> HOOKS_JSON
    LIST_OUT --> FORMAT_FUNC
    LIST_OUT --> FORMAT_TARGET
    
    COVERED --> LIST_OUT
```

**Key Data Members:**
- `storedFunc` - Original import functions from disk
- `notCovered` - Import thunks that appear to be hooked  
- Hook count and detailed hook information

Sources: [scanners/iat_scanner.h:11-57](), [scanners/iat_scanner.cpp:11-151]()

## Scanning Workflow

The IAT scanning process follows a systematic approach to identify import table modifications:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "IATScanner" 
    participant M as "ModuleData"
    participant R as "RemoteModuleData"
    participant E as "ExportsMapper"
    
    C->>S: scanRemote()
    S->>M: loadOriginal()
    S->>R: loadFullImage()
    S->>S: listAllImports()
    
    loop "For each import thunk"
        S->>R: get_thunk_at_rva()
        S->>E: find_exports_by_va()
        S->>S: isValidFuncFilled()
        alt "Hook detected"
            S->>S: Add to notCovered
        end
    end
    
    S->>S: filterResults()
    S->>C: Return IATScanReport
```

### Step-by-Step Process

1. **Initialization** - Load original PE from disk and remote PE from memory
2. **Import Collection** - Extract all import table entries from original file
3. **Thunk Comparison** - For each import thunk:
   - Read current value from memory
   - Look up expected export information
   - Validate if current value matches expected function
4. **Hook Detection** - Flag mismatches as potential hooks
5. **Result Filtering** - Apply filtering based on system directories
6. **Report Generation** - Create structured report with hook details

Sources: [scanners/iat_scanner.cpp:189-320]()

## Import Table Analysis

The scanner performs detailed analysis of import table structures:

### Thunk Retrieval

The `get_thunk_at_rva()` template function safely reads import thunk values from memory:

```mermaid
graph LR
    subgraph "32-bit Process"
        THUNK32["DWORD thunk value"]
        RVA32["32-bit RVA"]
    end
    
    subgraph "64-bit Process"  
        THUNK64["ULONGLONG thunk value"]
        RVA64["64-bit RVA"]
    end
    
    subgraph "Validation"
        PTR_CHECK["peconv::validate_ptr()"]
        BOUNDS["Buffer bounds check"]
    end
    
    RVA32 --> PTR_CHECK
    RVA64 --> PTR_CHECK
    PTR_CHECK --> BOUNDS
    BOUNDS --> THUNK32
    BOUNDS --> THUNK64
```

### Function Validation Logic

The `isValidFuncFilled()` method determines if an import redirection is legitimate:

| Validation Check | Criteria | Action |
|------------------|----------|---------|
| Function Name Match | Same API function name | Continue validation |
| DLL Name Match | Same source DLL | Accept as valid |
| System Directory | Target in System32/SysWoW64 | Accept as valid redirection |
| Unknown Module | No matching export found | Flag as suspicious |

Sources: [scanners/iat_scanner.cpp:154-187](), [scanners/iat_scanner.cpp:168-186]()

## Result Filtering

The IAT Scanner implements sophisticated filtering to reduce false positives:

### Filter Modes

```mermaid
graph TD
    subgraph "Filter Types"
        UNFILTERED["PE_IATS_UNFILTERED<br/>Report all hooks"]
        SYS_FILTERED["PE_IATS_CLEAN_SYS_FILTERED<br/>Filter system DLL hooks"]
        CUSTOM["Other filter modes"]
    end
    
    subgraph "System Directory Detection"
        SYSTEM32["System32 path check"]
        SYSWOW64["SysWoW64 path check"]
        PATH_NORM["Path normalization"]
    end
    
    subgraph "Module Analysis"
        MOD_INFO["ModulesInfo lookup"]
        SUSPICIOUS["isSuspicious() check"]
        ALLOC_BASE["fetch_alloc_base()"]
    end
    
    SYS_FILTERED --> SYSTEM32
    SYS_FILTERED --> SYSWOW64
    SYSTEM32 --> PATH_NORM
    SYSWOW64 --> PATH_NORM
    
    SYS_FILTERED --> MOD_INFO
    MOD_INFO --> SUSPICIOUS
    MOD_INFO --> ALLOC_BASE
```

### Filtering Logic

The `filterResults()` method applies filtering based on:

1. **System Directory Check** - Excludes hooks targeting system DLLs
2. **Module Suspicion Level** - Includes hooks to suspicious modules  
3. **Address Validation** - Verifies hook target addresses are valid
4. **Path Normalization** - Compares normalized file paths

Sources: [scanners/iat_scanner.cpp:347-381](), [scanners/iat_scanner.cpp:323-345]()

## Report Generation

### JSON Output Format

The IAT scan results are formatted as structured JSON:

```json
{
  "iat_scan": {
    "module": "0x7ff8a1b0000",
    "status": 1,
    "hooks": 3,
    "hooks_list": [
      {
        "thunk_rva": "0x2050",  
        "func_name": "kernel32.CreateFileW",
        "target_va": "0x7ff8b2c4120"
      }
    ]
  }
}
```

### File Output

The scanner can generate detailed hook lists in delimited format for external analysis:

| Field | Format | Description |
|-------|--------|-------------|
| Thunk RVA | Hexadecimal | Relative Virtual Address of hooked import |
| Function Name | `[dll.function]->` | Original import function name |
| Target Address | Hexadecimal | Current hook target address |
| Module Info | `[base+offset:export:suspicious]` | Target module details |

Sources: [scanners/iat_scanner.cpp:11-48](), [scanners/iat_scanner.cpp:92-141]()

## Integration Points

The IAT Scanner integrates with several system components:

```mermaid
graph TB
    subgraph "Data Sources"
        MD["ModuleData<br/>(Original PE)"]
        RMD["RemoteModuleData<br/>(Memory PE)"]  
        EM["ExportsMapper<br/>(Export database)"]
        MI["ModulesInfo<br/>(Loaded modules)"]
    end
    
    subgraph "IAT Scanner"
        SCANNER["IATScanner"]
        REPORT["IATScanReport"]
    end
    
    subgraph "Output Consumers"
        PS["ProcessScanner<br/>(Orchestrator)"]
        RD["ResultsDumper<br/>(File output)"]
        JSON_R["JSON reporting"]
    end
    
    MD --> SCANNER
    RMD --> SCANNER
    EM --> SCANNER
    MI --> SCANNER
    
    SCANNER --> REPORT
    REPORT --> PS
    REPORT --> RD
    REPORT --> JSON_R
```

**Key Integration Points:**
- **ProcessScanner** - Orchestrates IAT scans as part of comprehensive process analysis
- **ExportsMapper** - Provides system export information for validation  
- **ModulesInfo** - Supplies information about loaded modules for filtering
- **ResultsDumper** - Handles output generation and file dumping

Sources: [scanners/iat_scanner.h:62-78](), [scanners/iat_scanner.cpp:279-320]()

---

# Page: Mapping Scanner

# Mapping Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/mapping_scanner.cpp](scanners/mapping_scanner.cpp)
- [scanners/mapping_scanner.h](scanners/mapping_scanner.h)
- [scanners/module_scan_report.h](scanners/module_scan_report.h)

</details>



## Purpose and Scope

The Mapping Scanner detects inconsistencies between a module's expected file path and its actual mapped file path in memory. This scanner specifically targets process doppelgänging techniques and other malware evasion methods where attackers load modules from different file paths than expected. 

For information about other scanning techniques used to detect malware, see the broader [Scanner System](#3) documentation. For details about file path normalization and conversion utilities used by this scanner, see [Path Conversion](#8.1).

## Core Functionality

The `MappingScanner` class validates file mapping consistency by comparing the module's registered file path against the actual mapped file path retrieved from the process memory manager. When these paths differ, it indicates potential process manipulation techniques commonly used by malware.

**Detection Capabilities:**
- Process doppelgänging detection
- File path spoofing identification  
- WoW64 path redirection handling
- Mapped file validation

## Scanner Architecture

```mermaid
graph TD
    PFS["ProcessFeatureScanner"] --> MS["MappingScanner"]
    MD["ModuleData"] --> MS
    MS --> MSR["MappingScanReport"]
    MSR --> SR["ModuleScanReport"]
    
    MS --> |"scanRemote()"| DETECT["Detection Logic"]
    DETECT --> |"getMappedName()"| RMD["RemoteModuleData"]
    DETECT --> |"path comparison"| PATHUTIL["path_util functions"]
    DETECT --> |"WoW64 handling"| PATHCONV["PathConverter"]
    
    DETECT --> RESULT{"Paths Match?"}
    RESULT --> |"Yes"| CLEAN["SCAN_NOT_SUSPICIOUS"]
    RESULT --> |"No"| SUSP["SCAN_SUSPICIOUS"]
```

Sources: [scanners/mapping_scanner.h:49-59](), [scanners/mapping_scanner.cpp:8-53]()

## Detection Workflow

The mapping scanner follows a systematic validation process to identify file mapping inconsistencies:

```mermaid
graph TD
    START["scanRemote()"] --> GETMAPPED["Get mapped name via RemoteModuleData::getMappedName()"]
    GETMAPPED --> GETMODULE["Get module name from moduleData.szModName"]
    GETMODULE --> COMPARE["Case-insensitive path comparison"]
    
    COMPARE --> MATCH{"Paths match?"}
    MATCH --> |"Yes"| CLEAN["Set SCAN_NOT_SUSPICIOUS"]
    MATCH --> |"No"| WOW64["Check WoW64 path conversion"]
    
    WOW64 --> CONVERT["convert_to_wow64_path()"]
    CONVERT --> RECOMPARE["Compare with converted path"]
    RECOMPARE --> WOW64MATCH{"WoW64 paths match?"}
    
    WOW64MATCH --> |"Yes"| SWITCH["moduleData.switchToWow64Path()"]
    WOW64MATCH --> |"No"| TRYLOAD["Try moduleData.loadOriginal()"]
    
    SWITCH --> CLEAN
    TRYLOAD --> LOADED{"Load successful?"}
    LOADED --> |"Yes"| LOADMETA["Load module metadata"]
    LOADED --> |"No"| TRYALT["Try moduleData.switchToMappedPath()"]
    
    TRYALT --> ALTLOAD["moduleData.loadOriginal()"]
    ALTLOAD --> ALTLOADED{"Alt load successful?"}
    ALTLOADED --> |"Yes"| LOADMETA
    ALTLOADED --> |"No"| SUSPICIOUS["Set SCAN_SUSPICIOUS"]
    
    LOADMETA --> SETMETA["Set isDotNetModule, origBase"]
    SETMETA --> SUSPICIOUS
    
    CLEAN --> RETURN["Return MappingScanReport"]
    SUSPICIOUS --> RETURN
```

Sources: [scanners/mapping_scanner.cpp:8-53]()

## Implementation Details

### MappingScanner Class

The `MappingScanner` inherits from `ProcessFeatureScanner` and operates on a single `ModuleData` reference:

| Component | Purpose |
|-----------|---------|
| `processHandle` | Handle to target process for memory queries |
| `moduleData` | Reference to module being validated |
| `scanRemote()` | Main detection method returning `MappingScanReport*` |

### MappingScanReport Structure

The scan results are encapsulated in `MappingScanReport` which extends `ModuleScanReport`:

```mermaid
graph TD
    ESR["ElementScanReport"] --> MSR["ModuleScanReport"]
    MSR --> MAPSR["MappingScanReport"]
    
    MAPSR --> |"contains"| MODFILE["moduleFile: Expected path"]
    MAPSR --> |"contains"| MAPFILE["mappedFile: Actual mapped path"] 
    MAPSR --> |"contains"| STATUS["status: SCAN_NOT_SUSPICIOUS | SCAN_SUSPICIOUS"]
    
    MAPSR --> |"toJSON()"| JSON["JSON output with mapping_scan field"]
```

Sources: [scanners/mapping_scanner.h:12-45](), [scanners/module_scan_report.h:55-120]()

### Path Comparison Logic

The scanner implements a multi-stage path validation process:

1. **Case-insensitive comparison** using `to_lowercase()` utility function
2. **WoW64 path handling** through `convert_to_wow64_path()` for 32-bit processes on 64-bit systems  
3. **Fallback loading** attempts using both original and mapped file paths
4. **Metadata extraction** for .NET detection and original base address retrieval

## Integration Points

### ModuleData Integration

The scanner operates closely with the `ModuleData` class methods:

| Method | Purpose |
|--------|---------|
| `loadOriginal()` | Attempt to load original PE file from disk |
| `switchToWow64Path()` | Update module path to WoW64 equivalent |
| `switchToMappedPath()` | Fallback to using mapped file path |
| `isDotNet()` | Detect .NET module characteristics |
| `getHdrImageBase()` | Extract original image base address |

### RemoteModuleData Integration  

The scanner leverages `RemoteModuleData::getMappedName()` to retrieve the actual mapped file path from the process memory manager, which serves as the ground truth for comparison against the expected module path.

Sources: [scanners/mapping_scanner.cpp:12](), [scanners/mapping_scanner.cpp:35-50]()

## Detection Scenarios

The Mapping Scanner effectively identifies several malware techniques:

| Technique | Detection Method |
|-----------|------------------|
| **Process Doppelgänging** | Mapped file path differs from registered module path |
| **File Path Spoofing** | Module claims legitimate path but maps from different location |
| **WoW64 Redirection** | Handles legitimate path differences in 32-bit processes |
| **Manual Module Loading** | Detects modules loaded without proper path registration |

The scanner provides robust validation while accounting for legitimate Windows path redirection mechanisms, ensuring accurate detection with minimal false positives.

Sources: [scanners/mapping_scanner.cpp:14-29](), [scanners/mapping_scanner.h:48]()

---

# Page: Memory Access System

# Memory Access System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/module_data.cpp](scanners/module_data.cpp)
- [scanners/module_data.h](scanners/module_data.h)
- [scanners/scanner.h](scanners/scanner.h)

</details>



## Purpose and Scope

The Memory Access System is responsible for acquiring and managing process memory data within PE-sieve. This system provides the foundation for all scanning operations by handling the retrieval of both original PE files from disk and their corresponding in-memory representations from target processes. The system manages process handles, module enumeration, memory reading operations, and data caching to enable efficient comparison-based detection.

For detailed information about the specific data structures used to represent modules, see [Module Data Management](#4.1). For memory region enumeration utilities, see [Working Set Enumeration](#4.2).

## Architecture Overview

The Memory Access System operates on a dual-source model where each loaded module is represented by two complementary data structures: the original file from disk and the in-memory representation from the target process.

### Core Memory Access Architecture

```mermaid
graph TB
    subgraph "Target Process"
        TProc["Target Process"]
        TMods["Loaded Modules"]
        TMemory["Process Memory"]
    end
    
    subgraph "Disk System"
        DiskFiles["Original PE Files"]
        FSCache["File System"]
    end
    
    subgraph "Memory Access Layer"
        ProcessHandle["Process Handle"]
        ModData["ModuleData"]
        RemoteModData["RemoteModuleData"]
        ModCache["ModulesCache"]
    end
    
    subgraph "Scanner Integration"
        ProcScanner["ProcessScanner"]
        ModScanner["Module Scanners"]
    end
    
    TProc --> ProcessHandle
    TMods --> RemoteModData
    TMemory --> RemoteModData
    
    DiskFiles --> ModData
    FSCache --> ModCache
    ModCache --> ModData
    
    ProcessHandle --> ModData
    ProcessHandle --> RemoteModData
    
    ModData --> ProcScanner
    RemoteModData --> ProcScanner
    ProcScanner --> ModScanner
    
    ModData -.-> ModScanner
    RemoteModData -.-> ModScanner
```

Sources: [scanners/module_data.h:14-224](), [scanners/module_data.cpp:1-435](), [scanners/scanner.h:15-58]()

## Core Components

### ModuleData Class

The `ModuleData` class handles loading and managing original PE files from disk. It provides the baseline reference for comparison during scanning operations.

| Function | Purpose |
|----------|---------|
| `loadOriginal()` | Loads PE file from disk with WOW64 fallback |
| `loadModuleName()` | Retrieves module file path |
| `relocateToBase()` | Adjusts module to target base address |
| `loadRelocatedFields()` | Extracts relocation table entries |
| `loadImportThunks()` | Collects import address table thunks |

### RemoteModuleData Class

The `RemoteModuleData` class buffers data from modules loaded in the target process memory into local memory for analysis.

| Function | Purpose |
|----------|---------|
| `loadHeader()` | Reads PE header from remote process |
| `loadFullImage()` | Loads complete module from remote memory |
| `isSectionExecutable()` | Validates section protection attributes |
| `calcImgSize()` | Calculates actual module size in memory |

Sources: [scanners/module_data.h:15-117](), [scanners/module_data.h:120-224]()

## Memory Access Workflow

The system follows a structured approach to acquire and prepare memory data for scanning operations.

### Module Data Acquisition Flow

```mermaid
graph TD
    subgraph "Initialization Phase"
        StartScan["scanRemote()"]
        GetHandle["Process Handle"]
        EnumMods["Module Enumeration"]
    end
    
    subgraph "Disk Data Loading"
        CreateModData["new ModuleData()"]
        LoadModName["loadModuleName()"]
        LoadOrig["loadOriginal()"]
        CheckWow64["autoswichIfWow64Mapping()"]
        CacheCheck["ModulesCache::loadCached()"]
    end
    
    subgraph "Remote Data Loading"
        CreateRemoteData["new RemoteModuleData()"]
        LoadHdr["loadHeader()"]
        InitCheck["init()"]
        LoadFull["loadFullImage()"]
    end
    
    subgraph "Data Preparation"
        RelocateBase["relocateToBase()"]
        LoadRelocs["loadRelocatedFields()"]
        LoadImports["loadImportThunks()"]
        ValidateSections["isSectionExecutable()"]
    end
    
    StartScan --> GetHandle
    GetHandle --> EnumMods
    EnumMods --> CreateModData
    EnumMods --> CreateRemoteData
    
    CreateModData --> LoadModName
    LoadModName --> LoadOrig
    LoadOrig --> CheckWow64
    LoadOrig --> CacheCheck
    
    CreateRemoteData --> InitCheck
    InitCheck --> LoadHdr
    LoadHdr --> LoadFull
    
    LoadOrig --> RelocateBase
    RelocateBase --> LoadRelocs
    LoadRelocs --> LoadImports
    LoadFull --> ValidateSections
```

Sources: [scanners/module_data.cpp:16-28](), [scanners/module_data.cpp:30-70](), [scanners/module_data.cpp:298-342](), [scanners/scanner.h:34-38]()

## Process Handle Management

The system maintains process handles with appropriate access rights for memory operations. Both `ModuleData` and `RemoteModuleData` classes store references to the target process handle.

### Handle Access Patterns

```mermaid
graph LR
    subgraph "Process Access"
        ProcHandle["HANDLE processHandle"]
        TargetProc["Target Process"]
    end
    
    subgraph "Memory Operations"
        ReadHeader["peconv::read_remote_pe_header()"]
        ReadFull["peconv::read_remote_pe()"]
        QueryMem["VirtualQueryEx()"]
        GetModName["GetModuleFileNameExA()"]
        GetMapName["GetMappedFileNameA()"]
    end
    
    subgraph "WOW64 Handling"
        CheckWow64["is_process_wow64()"]
        DisableRedir["wow64_disable_fs_redirection()"]
        RevertRedir["wow64_revert_fs_redirection()"]
    end
    
    ProcHandle --> ReadHeader
    ProcHandle --> ReadFull
    ProcHandle --> QueryMem
    ProcHandle --> GetModName
    ProcHandle --> GetMapName
    ProcHandle --> CheckWow64
    
    TargetProc --> ProcHandle
    
    CheckWow64 --> DisableRedir
    DisableRedir --> RevertRedir
```

Sources: [scanners/module_data.cpp:255-280](), [scanners/module_data.cpp:336-341](), [scanners/module_data.cpp:192-201](), [scanners/module_data.cpp:49-64]()

## Integration with Scanner System

The Memory Access System provides the data foundation for all specialized scanners in PE-sieve. Each scanner receives both original and remote module data for comparison-based analysis.

### Scanner Data Flow

```mermaid
graph TB
    subgraph "Memory Access System"
        ModuleDataObj["ModuleData instance"]
        RemoteModDataObj["RemoteModuleData instance"]
    end
    
    subgraph "Process Scanner Orchestration"
        ProcScan["ProcessScanner::scanRemote()"]
        ScanMods["scanModules()"]
        ScanIATs["scanModulesIATs()"]
        ScanThreads["scanThreads()"]
    end
    
    subgraph "Specialized Scanners"
        HollowScan["scanForHollows()"]
        HookScan["scanForHooks()"]
        IATScan["scanForIATHooks()"]
        MappingScan["scanForMappingMismatch()"]
    end
    
    ModuleDataObj --> ProcScan
    RemoteModDataObj --> ProcScan
    
    ProcScan --> ScanMods
    ProcScan --> ScanIATs
    ProcScan --> ScanThreads
    
    ScanMods --> HollowScan
    ScanMods --> HookScan
    ScanIATs --> IATScan
    ScanMods --> MappingScan
    
    ModuleDataObj --> HollowScan
    RemoteModDataObj --> HollowScan
    ModuleDataObj --> HookScan
    RemoteModDataObj --> HookScan
    ModuleDataObj --> IATScan
    RemoteModDataObj --> IATScan
```

Sources: [scanners/scanner.h:36-38](), [scanners/scanner.h:41-46](), [scanners/module_data.h:98-99](), [scanners/module_data.h:212-214]()

## Caching and Performance Optimization

The system includes a global `ModulesCache` instance to avoid repeated disk I/O operations when the same modules are encountered across multiple scans.

### Cache Architecture

| Component | Purpose |
|-----------|---------|
| `pesieve::ModulesCache cache` | Global cache instance |
| `cache.loadCached()` | Retrieves cached module data |
| `useCache` flag | Controls per-module caching behavior |

The cache is particularly beneficial when scanning multiple processes that load common system libraries, reducing overall scan time and I/O overhead.

Sources: [scanners/module_data.cpp:14](), [scanners/module_data.cpp:55-56](), [scanners/module_data.cpp:221-222](), [scanners/module_data.h:114]()

---

# Page: Module Data Management

# Module Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/module_data.cpp](scanners/module_data.cpp)
- [scanners/module_data.h](scanners/module_data.h)
- [scanners/scanner.h](scanners/scanner.h)

</details>



This document covers the module data management system in PE-sieve, which provides the foundational layer for accessing and comparing PE modules both from disk (original) and from process memory (remote). The system consists of two primary classes that handle different aspects of module data access and a caching mechanism for performance optimization.

For information about memory region enumeration and working set analysis, see [Working Set Enumeration](#4.2). For details about the scanning workflow that uses these data management classes, see [Scanning Workflow](#2.2).

## System Overview

The module data management system provides a dual-access approach to PE modules, allowing scanners to compare original files from disk against their in-memory counterparts to detect modifications, injections, and other malicious activities.

### Core Components Architecture

```mermaid
graph TD
    subgraph "External Process"
        RP["Remote Process Memory"]
        RMOD["Remote Module"]
    end
    
    subgraph "File System"
        DF["Disk Files"]
        OMOD["Original Module"]
    end
    
    subgraph "PE-sieve Module Data Management"
        MD["ModuleData"]
        RMD["RemoteModuleData"]
        MC["ModulesCache"]
        
        subgraph "ModuleData Responsibilities"
            LO["loadOriginal()"]
            LMN["loadModuleName()"]
            RTB["relocateToBase()"]
            LRL["loadRelocatedFields()"]
            LIT["loadImportThunks()"]
        end
        
        subgraph "RemoteModuleData Responsibilities"
            LH["loadHeader()"]
            LFI["loadFullImage()"]
            GMN["getModuleName()"]
            GRSV["getRemoteSectionVa()"]
            ISE["isSectionExecutable()"]
        end
    end
    
    subgraph "Consumers"
        CS["CodeScanner"]
        HS["HeaderScanner"]
        IS["IATScanner"]
        AS["ArtefactScanner"]
    end
    
    DF --> MD
    RP --> RMD
    MD --> MC
    MD --> CS
    MD --> HS
    MD --> IS
    RMD --> CS
    RMD --> HS
    RMD --> AS
    
    style MD fill:#e1f5fe
    style RMD fill:#fff3e0
    style MC fill:#f3e5f5
```

Sources: [scanners/module_data.h:15-117](), [scanners/module_data.h:120-224](), [scanners/module_data.cpp:14]()

## ModuleData Class

The `ModuleData` class manages access to original PE modules from the file system, corresponding to modules found in the target process memory. It handles path resolution, caching, relocation, and various PE structure parsing operations.

### Key Properties and Methods

| Property/Method | Purpose | Implementation Location |
|----------------|---------|------------------------|
| `original_module` | Buffer containing the loaded PE from disk | [scanners/module_data.h:103]() |
| `original_size` | Size of the loaded PE buffer | [scanners/module_data.h:104]() |
| `szModName[MAX_PATH]` | Module file path | [scanners/module_data.h:100]() |
| `loadOriginal()` | Main entry point for loading PE from disk | [scanners/module_data.cpp:30-39]() |
| `relocateToBase()` | Relocates PE to specified base address | [scanners/module_data.cpp:148-166]() |
| `loadRelocatedFields()` | Extracts relocation table entries | [scanners/module_data.cpp:73-111]() |
| `loadImportThunks()` | Extracts import thunk RVAs | [scanners/module_data.cpp:113-130]() |

### Loading Process Flow

```mermaid
graph TD
    CTOR["ModuleData Constructor"]
    LMN["loadModuleName()"]
    LO["loadOriginal()"]
    FSREDIR["Filesystem Redirection Handling"]
    CACHE["Cache Check"]
    LOAD["peconv::load_pe_module()"]
    WOW64["WoW64 Path Conversion"]
    DOTNET["isDotNetManagedCode()"]
    
    CTOR --> LMN
    LMN --> LO
    LO --> FSREDIR
    FSREDIR --> CACHE
    CACHE --> LOAD
    LOAD --> WOW64
    WOW64 --> DOTNET
    
    CACHE --> |"Cache Hit"| CACHED["cache.loadCached()"]
    CACHED --> DOTNET
    
    LOAD --> |"Load Failed"| RETRY["Retry without FS redirection"]
    RETRY --> CACHE
    
    style LO fill:#e1f5fe
    style CACHE fill:#f3e5f5
```

Sources: [scanners/module_data.cpp:16-39](), [scanners/module_data.cpp:41-70](), [scanners/module_data.cpp:235-251]()

### Path Resolution and WoW64 Handling

The system handles complex Windows path scenarios including WoW64 redirection and mapped file names:

- **Automatic WoW64 Detection**: [scanners/module_data.cpp:169-188]() - `autoswichIfWow64Mapping()` compares module names with mapped names and switches to WoW64 paths when needed
- **Filesystem Redirection**: [scanners/module_data.cpp:49-64]() - Temporarily disables WoW64 filesystem redirection during loading
- **Path Switching**: [scanners/module_data.cpp:203-213]() - `switchToMappedPath()` updates module path to use mapped file name

## RemoteModuleData Class

The `RemoteModuleData` class manages access to PE modules loaded in the target process memory, providing both header-only and full-image access modes for performance optimization.

### Memory Access Modes

| Mode | Buffer | Purpose | Loading Method |
|------|---------|---------|----------------|
| Header-only | `headerBuffer[MAX_HEADER_SIZE]` | Fast PE header analysis | `loadHeader()` |
| Full Image | `imgBuffer` | Complete module analysis | `loadFullImage()` |

### Section Analysis Capabilities

```mermaid
graph TD
    RMD["RemoteModuleData"]
    
    subgraph "Section Analysis"
        ISE["isSectionExecutable()"]
        HSE["hasExecutableSection()"]
        GRSV["getRemoteSectionVa()"]
        ISN["isSectionEntry()"]
    end
    
    subgraph "Memory Query"
        VQE["VirtualQueryEx()"]
        MBI["MEMORY_BASIC_INFORMATION"]
    end
    
    subgraph "Section Properties"
        EXEC["Executable Sections"]
        DATA["Data Sections"]
        INACC["Inaccessible Sections"]
        ENTRY["Entry Point Section"]
    end
    
    RMD --> ISE
    RMD --> HSE
    RMD --> GRSV
    RMD --> ISN
    
    ISE --> VQE
    VQE --> MBI
    MBI --> EXEC
    MBI --> DATA
    MBI --> INACC
    
    ISN --> ENTRY
    
    style ISE fill:#e1f5fe
    style VQE fill:#fff3e0
```

Sources: [scanners/module_data.cpp:376-414](), [scanners/module_data.cpp:416-425](), [scanners/module_data.cpp:344-353](), [scanners/module_data.cpp:355-374]()

### Image Loading Strategy

The class implements a two-stage loading approach with size calculation fallback:

1. **Primary Load**: [scanners/module_data.cpp:327-330]() - Uses header-defined image size
2. **Fallback Load**: [scanners/module_data.cpp:332-333]() - Uses calculated size via `calcImgSize()` if primary fails
3. **Size Calculation**: [scanners/module_data.cpp:428-433]() - Delegates to `ArtefactScanner::calcImgSize()`

## Module Caching System

The global `ModulesCache cache` object provides performance optimization by avoiding repeated disk I/O operations for frequently accessed modules.

### Cache Integration

```mermaid
graph LR
    subgraph "Module Loading Decision"
        UC["useCache flag"]
        CACHE_LOAD["cache.loadCached()"]
        DIRECT_LOAD["peconv::load_pe_module()"]
    end
    
    subgraph "Cache Benefits"
        PERF["Performance Improvement"]
        IO["Reduced Disk I/O"]
        MEM["Memory Reuse"]
    end
    
    UC --> |"true"| CACHE_LOAD
    UC --> |"false"| DIRECT_LOAD
    
    CACHE_LOAD --> PERF
    CACHE_LOAD --> IO
    CACHE_LOAD --> MEM
    
    style CACHE_LOAD fill:#f3e5f5
```

Sources: [scanners/module_data.cpp:14](), [scanners/module_data.cpp:55-56](), [scanners/module_data.cpp:221-222]()

For detailed information about the caching implementation, see [Module Caching](#8.2).

## Data Flow and Integration

The module data management system serves as the foundation for all PE analysis operations in PE-sieve:

### Scanner Integration Pattern

```mermaid
graph TD
    subgraph "Process Scanner"
        PS["ProcessScanner::scanModules()"]
    end
    
    subgraph "Module Data Creation"
        MD_CTOR["ModuleData Constructor"]
        RMD_CTOR["RemoteModuleData Constructor"]
        LOAD_ORIG["loadOriginal()"]
        LOAD_HDR["loadHeader()"]
    end
    
    subgraph "Specialized Scanners"
        CODE["scanForHooks()"]
        HOLLOW["scanForHollows()"]
        IAT["scanForIATHooks()"]
    end
    
    subgraph "Data Access"
        ORIG_BUF["original_module buffer"]
        HDR_BUF["headerBuffer"]
        IMG_BUF["imgBuffer"]
    end
    
    PS --> MD_CTOR
    PS --> RMD_CTOR
    MD_CTOR --> LOAD_ORIG
    RMD_CTOR --> LOAD_HDR
    
    LOAD_ORIG --> ORIG_BUF
    LOAD_HDR --> HDR_BUF
    
    ORIG_BUF --> CODE
    ORIG_BUF --> HOLLOW
    ORIG_BUF --> IAT
    HDR_BUF --> CODE
    HDR_BUF --> HOLLOW
    IMG_BUF --> CODE
    
    style MD_CTOR fill:#e1f5fe
    style RMD_CTOR fill:#fff3e0
    style ORIG_BUF fill:#e8f5e8
```

Sources: [scanners/scanner.h:36-38](), [scanners/module_data.h:18-33](), [scanners/module_data.h:126-133]()

The system ensures that scanners have consistent access to both original and in-memory module data, enabling accurate detection of modifications, hooks, and injection techniques across the entire PE-sieve scanning pipeline.

---

# Page: Working Set Enumeration

# Working Set Enumeration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/workingset_enum.cpp](utils/workingset_enum.cpp)
- [utils/workingset_enum.h](utils/workingset_enum.h)

</details>



## Purpose and Scope

The Working Set Enumeration system provides low-level utilities for discovering and analyzing memory regions within a target process's working set. This system serves as the foundation for memory-based malware detection by systematically enumerating committed memory regions and providing structured access to memory layout information.

This documentation covers the enumeration utilities and data structures. For information about how these enumerated regions are analyzed for malicious content, see [Working Set Scanner](#3.3). For broader memory access patterns, see [Memory Access System](#4).

## Core Components

The working set enumeration system consists of two primary functions and a supporting data structure:

| Component | Purpose | Location |
|-----------|---------|----------|
| `enum_workingset` | Enumerates all committed memory regions in a process | [utils/workingset_enum.cpp:64-83]() |
| `count_workingset_entries` | Counts total working set entries using Windows API | [utils/workingset_enum.cpp:85-108]() |
| `mem_region_info` | Data structure representing a memory region | [utils/workingset_enum.h:17-59]() |
| `get_next_commited_region` | Helper function to find next committed memory region | [utils/workingset_enum.cpp:17-59]() |

## Memory Region Enumeration Process

### Enumeration Algorithm Flow

```mermaid
graph TD
    Start["enum_workingset()"] --> Clear["region_bases.clear()"]
    Clear --> InitVA["next_va = 0"]
    InitVA --> Loop{"get_next_commited_region()"}
    
    Loop --> |"Found Region"| Extract["Extract BaseAddress, RegionSize"]
    Extract --> CreateInfo["mem_region_info curr_info"]
    CreateInfo --> CheckDup{"region already exists?"}
    CheckDup --> |"Yes"| Break["break (prevent infinite loop)"]
    CheckDup --> |"No"| Insert["region_bases.insert(curr_info)"]
    Insert --> UpdateVA["next_va = base + RegionSize"]
    UpdateVA --> Loop
    
    Loop --> |"No More Regions"| Return["return region_bases.size()"]
    Break --> Return
    
    subgraph "get_next_commited_region() Details"
        StartVA["start_va"] --> Query["VirtualQueryEx()"]
        Query --> CheckState{"State & MEM_COMMIT?"}
        CheckState --> |"Not Committed"| Skip["start_va += RegionSize"]
        CheckState --> |"Committed"| Found["return true"]
        Skip --> CheckMask{"start_va < mask?"}
        CheckMask --> |"Yes"| Query
        CheckMask --> |"No"| NotFound["return false"]
    end
```

Sources: [utils/workingset_enum.cpp:64-83](), [utils/workingset_enum.cpp:17-59]()

### Memory Query Process

The `get_next_commited_region` function implements a robust memory scanning algorithm that handles various Windows memory management edge cases:

```mermaid
graph TD
    Start["get_next_commited_region(processHandle, start_va)"] --> Loop{"start_va < mask"}
    Loop --> |"Yes"| Query["VirtualQueryEx(processHandle, start_va, &page_info)"]
    Query --> CheckResult{"Query successful?"}
    
    CheckResult --> |"ERROR_INVALID_PARAMETER"| EndScan["No more memory to read"]
    CheckResult --> |"ERROR_ACCESS_DENIED"| AccessError["Log access denied error"]
    CheckResult --> |"Other Error"| Skip["Log warning, start_va += PAGE_SIZE"]
    CheckResult --> |"Success"| CheckState{"State & MEM_FREE or !MEM_COMMIT?"}
    
    CheckState --> |"Free/Not Committed"| CheckSize{"RegionSize != 0?"}
    CheckSize --> |"Yes"| SkipRegion["start_va += RegionSize"]
    CheckSize --> |"No"| SkipPage["start_va += PAGE_SIZE"]
    
    CheckState --> |"Committed"| CheckCommitSize{"RegionSize == 0?"}
    CheckCommitSize --> |"Yes"| SkipPage
    CheckCommitSize --> |"No"| Found["return true"]
    
    SkipRegion --> Loop
    SkipPage --> Loop
    Skip --> Loop
    
    Loop --> |"No"| NotFound["return false"]
    AccessError --> NotFound
    EndScan --> NotFound
```

Sources: [utils/workingset_enum.cpp:17-59]()

## Working Set Analysis

### Platform-Specific Address Space Handling

The system handles both 32-bit and 64-bit address spaces through conditional compilation:

```mermaid
graph LR
    Arch{"Architecture"} --> |"64-bit"| Mask64["mask = ULONGLONG(-1)"]
    Arch --> |"32-bit"| Mask32["mask = DWORD(-1)"]
    
    Mask64 --> Enum["enum_workingset()"]
    Mask32 --> Enum
    
    Enum --> Query["VirtualQueryEx() loop"]
    Query --> Check["start_va < mask"]
```

Sources: [utils/workingset_enum.cpp:8-12]()

### Windows API Integration

The `count_workingset_entries` function provides an alternative enumeration method using the Windows Process Status API:

```mermaid
graph TD
    Start["count_workingset_entries(processHandle)"] --> Alloc["Allocate PSAPI_WORKING_SET_INFORMATION buffer"]
    Alloc --> Query["QueryWorkingSet(processHandle, buffer, buffer_size)"]
    Query --> CheckResult{"Result"}
    
    CheckResult --> |"FALSE & ERROR_BAD_LENGTH"| Normal["Normal: buffer too small"]
    CheckResult --> |"TRUE"| Success["Extract NumberOfEntries"]
    CheckResult --> |"Other Error"| Fail["return 0"]
    
    Normal --> Success
    Success --> Free["free(buffer)"]
    Free --> Return["return number_of_entries"]
    Fail --> FreeError["free(buffer)"]
    FreeError --> Return
```

Sources: [utils/workingset_enum.cpp:85-108]()

## Data Structures

### mem_region_info Structure

The `mem_region_info` structure encapsulates memory region metadata with comparison capabilities for efficient storage in containers:

```mermaid
classDiagram
    class mem_region_info {
        +ULONGLONG alloc_base
        +ULONGLONG base
        +size_t size
        +mem_region_info()
        +mem_region_info(ULONGLONG _alloc_base, ULONGLONG _base, size_t _size)
        +mem_region_info(const mem_region_info& other)
        +bool operator<(const mem_region_info& rhs)
        +void print()
    }
    
    class std_set["std::set<mem_region_info>"] {
        +insert()
        +find()
        +clear()
        +size()
    }
    
    mem_region_info --> std_set : "stored in"
```

### Field Descriptions

| Field | Type | Purpose |
|-------|------|---------|
| `alloc_base` | `ULONGLONG` | Base address of the allocation containing this region |
| `base` | `ULONGLONG` | Starting address of this specific memory region |
| `size` | `size_t` | Size of the memory region in bytes |

The comparison operator enables efficient deduplication by sorting regions by their base address.

Sources: [utils/workingset_enum.h:17-59]()

## Integration with PE-sieve

### Usage in Memory Scanning

The working set enumeration functions integrate with PE-sieve's broader memory analysis system:

```mermaid
graph TB
    ProcessScanner["ProcessScanner"] --> WorkingSetScanner["WorkingSetScanner"]
    WorkingSetScanner --> EnumWorkingSet["pesieve::util::enum_workingset()"]
    
    EnumWorkingSet --> RegionSet["std::set<mem_region_info>"]
    RegionSet --> Analysis["Pattern Analysis"]
    Analysis --> ShellcodeDetection["Shellcode Detection"]
    
    subgraph "Memory Region Processing"
        RegionSet --> Filter["Filter Executable Regions"]
        Filter --> Read["Read Memory Content"]
        Read --> Analyze["Statistical Analysis"]
    end
    
    ShellcodeDetection --> ScanReport["ModuleScanReport"]
```

### Error Handling and Robustness

The enumeration system implements comprehensive error handling for production malware analysis environments:

| Error Condition | Handling Strategy | Code Location |
|-----------------|-------------------|---------------|
| `ERROR_INVALID_PARAMETER` | Stop enumeration (end of address space) | [utils/workingset_enum.cpp:27-33]() |
| `ERROR_ACCESS_DENIED` | Log error and stop enumeration | [utils/workingset_enum.cpp:34-37]() |
| Other query errors | Log warning and skip to next page | [utils/workingset_enum.cpp:38-43]() |
| Infinite loop detection | Break on duplicate region insertion | [utils/workingset_enum.cpp:76-79]() |

Sources: [utils/workingset_enum.cpp:17-83](), [utils/workingset_enum.h:1-65]()

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/mapping_scanner.cpp](scanners/mapping_scanner.cpp)
- [scanners/mapping_scanner.h](scanners/mapping_scanner.h)
- [scanners/module_scan_report.h](scanners/module_scan_report.h)
- [scanners/scan_report.cpp](scanners/scan_report.cpp)
- [scanners/scan_report.h](scanners/scan_report.h)

</details>



The Reporting System aggregates and presents scan results from all PE-sieve scanners in a structured format. It collects individual module scan reports, classifies them by type, generates statistical summaries, and outputs structured JSON reports with configurable filtering.

For information about the individual scanners that generate these reports, see the Scanner System ([3](#3)). For details on how reports are processed and dumped to files, see Post-Processing ([6](#6)).

## Report Architecture

The reporting system uses a hierarchical structure where individual scanner results are aggregated into process-level reports.

### Report Class Hierarchy

```mermaid
graph TD
    ElementScanReport["ElementScanReport<br/>Base report class"]
    ModuleScanReport["ModuleScanReport<br/>Module-level reports"]
    ProcessScanReport["ProcessScanReport<br/>Process-level aggregator"]
    
    ElementScanReport --> ModuleScanReport
    ModuleScanReport --> HeadersScanReport["HeadersScanReport"]
    ModuleScanReport --> CodeScanReport["CodeScanReport"]
    ModuleScanReport --> IATScanReport["IATScanReport"]
    ModuleScanReport --> WorkingSetScanReport["WorkingSetScanReport"]
    ModuleScanReport --> ArtefactScanReport["ArtefactScanReport"]
    ModuleScanReport --> ThreadScanReport["ThreadScanReport"]
    ModuleScanReport --> MappingScanReport["MappingScanReport"]
    ModuleScanReport --> UnreachableModuleReport["UnreachableModuleReport"]
    ModuleScanReport --> SkippedModuleReport["SkippedModuleReport"]
    
    ProcessScanReport --> ModuleScanReport
```

Sources: [scanners/module_scan_report.h:25-182](), [scanners/scan_report.h:18-136](), [scanners/mapping_scanner.h:12-45]()

## Report Types and Classification

The system categorizes reports using the `t_report_type` enumeration to organize results by scanner type.

### Report Type Mapping

| Report Type | Enum Value | Scanner | Purpose |
|-------------|------------|---------|---------|
| Headers Scan | `REPORT_HEADERS_SCAN` | HeadersScanner | PE header validation |
| Code Scan | `REPORT_CODE_SCAN` | CodeScanner | Code modification detection |
| IAT Scan | `REPORT_IAT_SCAN` | IATScanner | Import table hook detection |
| Memory Page Scan | `REPORT_MEMPAGE_SCAN` | WorkingSetScanner | Shellcode detection |
| Artefact Scan | `REPORT_ARTEFACT_SCAN` | ArtefactScanner | PE fragment detection |
| Thread Scan | `REPORT_THREADS_SCAN` | ThreadScanner | Call stack analysis |
| Mapping Scan | `REPORT_MAPPING_SCAN` | MappingScanner | File mapping validation |
| Unreachable Scan | `REPORT_UNREACHABLE_SCAN` | - | Inaccessible modules |
| Skipped Scan | `REPORT_SKIPPED_SCAN` | - | Intentionally skipped modules |

The `getReportType()` function dynamically determines report types using `dynamic_cast` operations on report objects.

Sources: [scanners/scan_report.h:21-32](), [scanners/scan_report.cpp:53-86]()

## ProcessScanReport Structure

The `ProcessScanReport` class serves as the central aggregator that collects and organizes all module-level scan results.

### Core Components

```mermaid
graph TB
    ProcessScanReport["ProcessScanReport<br/>Main aggregator"]
    
    subgraph "Data Storage"
        moduleReports["moduleReports<br/>vector&lt;ModuleScanReport*&gt;"]
        reportsByType["reportsByType<br/>set&lt;ModuleScanReport*&gt;[REPORT_TYPES_COUNT]"]
        modulesInfo["modulesInfo<br/>ModulesInfo"]
    end
    
    subgraph "Metadata"
        pid["pid<br/>Process ID"]
        is64bit["is64bit<br/>Architecture flag"]
        isManaged["isManaged<br/>.NET detection"]
        usedParams["usedParams<br/>Scan configuration"]
    end
    
    ProcessScanReport --> moduleReports
    ProcessScanReport --> reportsByType
    ProcessScanReport --> modulesInfo
    ProcessScanReport --> pid
    ProcessScanReport --> is64bit
    ProcessScanReport --> isManaged
    ProcessScanReport --> usedParams
```

Sources: [scanners/scan_report.h:36-136]()

### Report Aggregation Process

```mermaid
graph TD
    Scanner["Individual Scanner"]
    ModuleReport["ModuleScanReport"]
    ProcessReport["ProcessScanReport"]
    
    Scanner --> ModuleReport
    ModuleReport --> appendReport["appendReport()"]
    appendReport --> moduleReports["Add to moduleReports vector"]
    appendReport --> appendToType["appendToType()"]
    appendToType --> reportsByType["Categorize by type"]
    appendReport --> modulesInfo["Update ModulesInfo"]
    
    moduleReports --> ProcessReport
    reportsByType --> ProcessReport
    modulesInfo --> ProcessReport
```

The `appendReport()` method handles the integration of individual scan results:
- Adds reports to the main collection
- Categorizes them by scanner type
- Updates error counters
- Maintains module information for cross-referencing

Sources: [scanners/scan_report.h:48-60](), [scanners/scan_report.cpp:104-113]()

## Summary Generation

The `generateSummary()` method produces statistical summaries of scan results using the `t_report` structure.

### Summary Statistics

```mermaid
graph LR
    subgraph "Input Data"
        reportsByType["reportsByType arrays"]
        moduleReports["moduleReports vector"]
    end
    
    subgraph "Counting Functions"
        countSuspiciousPerType["countSuspiciousPerType()"]
        countResultsPerType["countResultsPerType()"]
        countHdrsReplaced["countHdrsReplaced()"]
    end
    
    subgraph "Summary Fields"
        scanned["scanned<br/>Total modules"]
        suspicious["suspicious<br/>Detected threats"]
        patched["patched<br/>Code modifications"]
        replaced["replaced<br/>Header replacements"]
        iat_hooked["iat_hooked<br/>IAT hooks"]
        implanted["implanted<br/>Injected code/PE"]
    end
    
    reportsByType --> countSuspiciousPerType
    reportsByType --> countResultsPerType
    reportsByType --> countHdrsReplaced
    
    countSuspiciousPerType --> patched
    countSuspiciousPerType --> iat_hooked
    countHdrsReplaced --> replaced
    moduleReports --> suspicious
```

The summary calculation logic aggregates counts from different report types:
- `patched` = suspicious code scan reports
- `iat_hooked` = suspicious IAT scan reports  
- `implanted_shc` = suspicious memory page + thread scan reports
- `implanted_pe` = suspicious artefact scan reports
- `replaced` = headers scan reports with replacement detection

Sources: [scanners/scan_report.cpp:152-183]()

## JSON Output Format

The reporting system generates structured JSON output through the `toJSON()` method with configurable detail levels.

### JSON Structure

```json
{
  "pid": 1234,
  "is_64_bit": 1,
  "is_managed": 0,
  "main_image_path": "C:\\path\\to\\process.exe",
  "used_reflection": 0,
  "scanner_version": "0.3.9",
  "scanned": {
    "total": 45,
    "skipped": 2,
    "modified": {
      "total": 3,
      "patched": 1,
      "iat_hooked": 1,
      "replaced": 0,
      "hdr_modified": 1,
      "implanted_pe": 0,
      "implanted_shc": 0,
      "unreachable_file": 0,
      "other": 0
    },
    "errors": 0
  },
  "scans": [
    {
      "headers_scan": {
        "module": "400000",
        "status": 1
      }
    }
  ]
}
```

### JSON Detail Levels

The `t_json_level` parameter controls output verbosity:
- `JSON_BASIC` - Essential information only
- `JSON_DETAILED` - Additional technical details
- `JSON_DETAILS_WITH_STATS` - Full statistics and metrics

Sources: [scanners/scan_report.cpp:212-271]()

## Result Filtering

The filtering system uses `t_results_filter` flags to control which results are included in output.

### Filter Types

```mermaid
graph TD
    t_results_filter["t_results_filter"]
    
    SHOW_ALL["SHOW_ALL<br/>All results"]
    SHOW_SUSPICIOUS["SHOW_SUSPICIOUS<br/>Detected threats only"]
    SHOW_NOT_SUSPICIOUS["SHOW_NOT_SUSPICIOUS<br/>Clean results only"]
    SHOW_ERRORS["SHOW_ERRORS<br/>Scan errors only"]
    
    t_results_filter --> SHOW_ALL
    t_results_filter --> SHOW_SUSPICIOUS
    t_results_filter --> SHOW_NOT_SUSPICIOUS
    t_results_filter --> SHOW_ERRORS
```

The `is_shown_type()` function determines result visibility based on scan status and filter flags. This enables focused reporting on specific result categories.

Sources: [scanners/scan_report.cpp:19-36](), [scanners/scan_report.cpp:185-210]()

## Module Information Management

The `ModulesInfo` component within `ProcessScanReport` maintains cross-references between scanned modules for dependency analysis and validation.

Key functions include:
- `hasModule()` - Check if module exists at address
- `hasModuleContaining()` - Find modules containing specific memory ranges  
- `getModuleContaining()` - Retrieve module information for memory addresses
- `isModuleReplaced()` - Detect module replacement based on header analysis

This enables the reporting system to provide context about module relationships and detect complex injection techniques that span multiple modules.

Sources: [scanners/scan_report.h:67-88](), [scanners/scan_report.cpp:115-130]()

---

# Page: Post-Processing

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postprocessors/results_dumper.cpp](postprocessors/results_dumper.cpp)
- [postprocessors/results_dumper.h](postprocessors/results_dumper.h)

</details>



The Post-Processing system handles the output generation and file creation phase of PE-sieve operations. After the scanner system completes its analysis and identifies suspicious modules or processes, the post-processing components take these scan results and create various output artifacts including dumped binaries, reconstructed PE files, JSON reports, and supplementary metadata files.

This document covers the overall post-processing architecture and workflow. For detailed information about specific components, see [Results Dumper](#6.1), [PE Reconstruction](#6.2), and [Import Reconstruction](#6.3).

## System Overview

The post-processing system is primarily orchestrated by the `ResultsDumper` class, which coordinates between multiple specialized reconstruction and output generation components. The system processes `ProcessScanReport` objects containing detected suspicious modules and converts them into concrete file outputs organized in a structured directory hierarchy.

```mermaid
graph TD
    subgraph "Input"
        PSR["ProcessScanReport"]
        MSR["ModuleScanReport[]"]
        EM["ExportsMapper"]
    end
    
    subgraph "Core Orchestration"
        RD["ResultsDumper"]
    end
    
    subgraph "Specialized Processors"
        PR["PeReconstructor"]
        IR["ImpReconstructor"] 
        PB["PeBuffer"]
    end
    
    subgraph "Output Generation"
        JSON["JSON Reports"]
        BIN["Binary Dumps"]
        TAG["Tag Files"]
        META["Metadata Files"]
    end
    
    subgraph "Directory Structure"
        BD["Base Directory"]
        PD["Process Directory"]
        FILES["Output Files"]
    end
    
    PSR --> RD
    MSR --> RD
    EM --> RD
    
    RD --> PR
    RD --> IR
    RD --> PB
    
    RD --> JSON
    RD --> BIN
    RD --> TAG
    RD --> META
    
    JSON --> BD
    BIN --> PD
    TAG --> PD
    META --> PD
    
    BD --> FILES
    PD --> FILES
```

Sources: [postprocessors/results_dumper.cpp:1-491](), [postprocessors/results_dumper.h:1-86]()

## Processing Workflow

The post-processing workflow follows a structured sequence that transforms scan results into organized file outputs:

```mermaid
graph TD
    subgraph "Phase 1: Initialization"
        INIT["ResultsDumper Initialization"]
        DIR["Directory Creation"]
    end
    
    subgraph "Phase 2: Module Processing"
        ITER["Iterate Suspicious Modules"]
        CHECK["Check Dump Status"]
        LOAD["Load Module Data"]
    end
    
    subgraph "Phase 3: Reconstruction"
        DETECT["Detect Module Type"]
        ARTREC["Artefact Reconstruction"]
        PEREC["PE Reconstruction"]
        IMPREC["Import Reconstruction"]
    end
    
    subgraph "Phase 4: Output Generation"
        DUMP["Binary Dump"]
        REBASE["Rebase Operations"]
        TAGS["Generate Tag Files"]
        REPORTS["Generate Reports"]
    end
    
    subgraph "Phase 5: Report Creation"
        MODREP["Module Reports"]
        PROCREP["Process Reports"]
        JSON["JSON Output"]
    end
    
    INIT --> DIR
    DIR --> ITER
    ITER --> CHECK
    CHECK --> LOAD
    LOAD --> DETECT
    
    DETECT --> ARTREC
    ARTREC --> PEREC
    PEREC --> IMPREC
    
    IMPREC --> DUMP
    DUMP --> REBASE
    REBASE --> TAGS
    TAGS --> REPORTS
    
    REPORTS --> MODREP
    MODREP --> PROCREP
    PROCREP --> JSON
```

Sources: [postprocessors/results_dumper.cpp:204-241](), [postprocessors/results_dumper.cpp:262-430]()

## Core Components

### ResultsDumper Class

The `ResultsDumper` class serves as the primary orchestrator for all post-processing operations. It manages the overall workflow and coordinates between specialized reconstruction components.

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `dumpDetectedModules()` | Main entry point for dumping suspicious modules | `ProcessScanReport`, dump mode, import reconstruction mode |
| `dumpModule()` | Processes individual module dumps | Module report, exports mapping, reconstruction settings |
| `dumpJsonReport()` | Generates JSON format reports | Report filters, detail levels |

### Module Data Handling

The system processes different types of module data depending on the scan results:

```mermaid
graph LR
    subgraph "Module Types"
        ASR["ArtefactScanReport"]
        WSR["WorkingSetScanReport"] 
        CSR["CodeScanReport"]
        ISR["IATScanReport"]
        MSR["ModuleScanReport"]
    end
    
    subgraph "Data Sources"
        CACHE["Cached Data"]
        MEMORY["Process Memory"]
        ARTEFACTS["PE Artefacts"]
    end
    
    subgraph "Processing Logic"
        FILLBUF["fillModuleCopy()"]
        RECONST["PE Reconstruction"]
        IMPFIX["Import Fixing"]
    end
    
    ASR --> ARTEFACTS
    WSR --> CACHE
    CSR --> MEMORY
    ISR --> MEMORY
    MSR --> MEMORY
    
    CACHE --> FILLBUF
    MEMORY --> FILLBUF
    ARTEFACTS --> RECONST
    
    FILLBUF --> IMPFIX
    RECONST --> IMPFIX
```

Sources: [postprocessors/results_dumper.cpp:244-260](), [postprocessors/results_dumper.cpp:284-307]()

## Output File Types

The post-processing system generates multiple types of output files, each serving specific analysis purposes:

| File Type | Extension | Purpose | Generated By |
|-----------|-----------|---------|--------------|
| Binary Dumps | `.dll`, `.exe`, `.shc` | Reconstructed executable modules | `PeBuffer.dumpPeToFile()` |
| JSON Reports | `.json` | Structured scan results | `dumpJsonReport()` methods |
| Import Lists | `.imports.txt` | Recovered import tables | `ImpReconstructor` |
| Hook Tags | `.tag` | Code modification markers | `CodeScanReport.generateTags()` |
| Pattern Tags | `.pattern.tag` | Shellcode pattern markers | `WorkingSetScanReport.generateTags()` |
| IAT Hook Lists | `.iat_hooks.txt` | Import address table hooks | `IATScanReport.generateList()` |
| Not Fixed Imports | `.not_fixed_imports.txt` | Unrecoverable imports | `IATScanReport.saveNotRecovered()` |

## Directory Organization

Post-processing creates a structured directory hierarchy to organize outputs:

```mermaid
graph TD
    subgraph "Directory Structure"
        BASE["Base Directory"]
        PROC["process_[PID]"]
        FILES["Output Files"]
    end
    
    subgraph "File Naming Convention"
        MODBASE["[ModuleBase].[ModuleName].[ext]"]
        REPORTS["scan_report.json<br/>dump_report.json<br/>error_report.json"]
        TAGS["[ModuleBase].[ModuleName].[ext].tag<br/>[ModuleBase].[ModuleName].[ext].imports.txt"]
    end
    
    BASE --> PROC
    PROC --> FILES
    FILES --> MODBASE
    FILES --> REPORTS
    FILES --> TAGS
```

Sources: [postprocessors/results_dumper.cpp:433-453](), [postprocessors/results_dumper.cpp:455-490]()

## Reconstruction Modes

The system supports different reconstruction and dumping modes to handle various types of corrupted or modified PE files:

### Dump Modes
- `PE_DUMP_VIRTUAL`: Dump as loaded in memory (default for corrupted PEs)
- `PE_DUMP_UNMAP`: Dump with sections unmapped to raw layout
- `PE_DUMP_REALIGN`: Dump with sections realigned to file offsets

### Import Reconstruction Modes
- `PE_IMPREC_NONE`: No import reconstruction
- `PE_IMPREC_AUTO`: Automatic import recovery
- Various filtering levels for import recovery accuracy

Sources: [postprocessors/results_dumper.cpp:71-87](), [postprocessors/results_dumper.cpp:325-365]()

## Integration Points

The post-processing system integrates with other PE-sieve components through well-defined interfaces:

- **Scanner System**: Receives `ProcessScanReport` and specialized scan reports
- **Memory Access System**: Uses module data structures and memory reading capabilities  
- **Reporting System**: Generates structured reports for external consumption
- **Utility Functions**: Uses path conversion and directory creation utilities

The post-processing pipeline represents the final stage of PE-sieve operations, transforming detection results into actionable artifacts for malware analysis and incident response.

---

# Page: Results Dumper

# Results Dumper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postprocessors/results_dumper.cpp](postprocessors/results_dumper.cpp)
- [postprocessors/results_dumper.h](postprocessors/results_dumper.h)

</details>



The Results Dumper is responsible for persisting scan results and suspicious artifacts to the filesystem. It handles the output generation phase of PE-sieve's scanning pipeline, converting in-memory scan reports into structured file outputs including JSON reports, dumped PE modules, reconstructed executables, and supplementary analysis files.

For information about the PE reconstruction process used during dumping, see [PE Reconstruction](#6.2). For details about import table recovery, see [Import Reconstruction](#6.3).

## Core Functionality

The `ResultsDumper` class serves as the primary interface for all output operations in PE-sieve. It orchestrates the creation of dump directories, handles multiple output formats, and manages the complex process of extracting and reconstructing suspicious modules from process memory.

### Main Operations

| Operation | Purpose | Output Files |
|-----------|---------|--------------|
| `dumpJsonReport()` | Generate structured scan reports | `scan_report.json`, `dump_report.json`, `error_report.json` |
| `dumpDetectedModules()` | Extract suspicious modules from memory | `.dll`, `.exe`, `.shc` files with metadata |
| Module reconstruction | Repair corrupted PE structures | Reconstructed PE files with fixed headers |
| Import recovery | Restore import tables | `.imports.txt`, `.not_fixed_imports.txt` |
| Tag generation | Create analysis metadata | `.tag`, `.pattern.tag`, `.iat_hooks.txt` files |

The dumper supports multiple dump modes controlled by the `t_dump_mode` parameter, including virtual memory dumps, unmapped sections, and realigned PE files.

Sources: [postprocessors/results_dumper.h:1-85](), [postprocessors/results_dumper.cpp:20-491]()

## Dumping Workflow

The Results Dumper follows a structured workflow when processing scan results, handling different types of detected artifacts with specialized processing logic.

```mermaid
flowchart TD
    Start["`ProcessScanReport received`"]
    CreateDir["`makeDirName(pid)`<br/>Create output directory"]
    
    FilterMods["`Filter SUSPICIOUS modules`"]
    CheckDup["`Check if module already dumped`"]
    
    DumpMod["`dumpModule()`"]
    
    subgraph ModuleProcessing ["`Module Processing`"]
        CheckType["`Check report type`"]
        ArtefactPath["`ArtefactScanReport`<br/>PE reconstruction"]
        StandardPath["`Standard module`<br/>Memory copy"]
        
        PeRecon["`PeReconstructor.reconstruct()`"]
        FillBuf["`fillModuleCopy()`"]
        
        CheckType --> ArtefactPath
        CheckType --> StandardPath
        ArtefactPath --> PeRecon
        StandardPath --> FillBuf
        PeRecon --> FillBuf
    end
    
    subgraph OutputGeneration ["`Output Generation`"]
        ImpRecon["`ImpReconstructor.rebuildImportTable()`"]
        DumpPE["`PeBuffer.dumpPeToFile()`"]
        GenTags["`Generate tag files`"]
        
        ImpRecon --> DumpPE
        DumpPE --> GenTags
    end
    
    CreateReport["`ModuleDumpReport`<br/>Record results"]
    
    Start --> CreateDir
    CreateDir --> FilterMods
    FilterMods --> CheckDup
    CheckDup --> DumpMod
    DumpMod --> ModuleProcessing
    ModuleProcessing --> OutputGeneration
    OutputGeneration --> CreateReport
    
    CheckDup -->|"`Already dumped`"| FilterMods
    FilterMods -->|"`No more modules`"| End["`ProcessDumpReport`"]
    CreateReport --> FilterMods
```

The workflow handles different module types through specialized processing paths. `ArtefactScanReport` modules undergo PE reconstruction using the `PeReconstructor` class, while standard modules are copied directly from process memory using `fillModuleCopy()`.

Sources: [postprocessors/results_dumper.cpp:204-241](), [postprocessors/results_dumper.cpp:262-431]()

## Module Dumping Process

The `dumpModule()` function implements the core logic for extracting and processing individual suspicious modules. It handles various module types and applies appropriate reconstruction techniques.

```mermaid
flowchart TD
    ModInput["`ModuleScanReport* mod`"]
    CheckType{"`Check report type`"}
    
    subgraph ArtefactProcessing ["`Artefact Processing`"]
        ArtefactRep["`ArtefactScanReport`"]
        GetExt["`get_payload_ext()`<br/>Determine file extension"]
        HasPE{"`has_pe flag`"}
        PERecon["`PeReconstructor`<br/>Reconstruct PE structure"]
        MarkCorrupt["`Mark as corrupt_*.ext`"]
        
        ArtefactRep --> GetExt
        GetExt --> HasPE
        HasPE -->|"`Yes`"| PERecon
        PERecon -->|"`Failed`"| MarkCorrupt
    end
    
    subgraph BufferFilling ["`Buffer Management`"]
        PeBuf["`PeBuffer module_buf`"]
        FillCache["`Fill from cache`<br/>WorkingSetScanReport.data_cache"]
        FillRemote["`Fill from remote memory`<br/>readRemote()"]
        
        PeBuf --> FillCache
        FillCache -->|"`Failed`"| FillRemote
    end
    
    subgraph ImportReconstruction ["`Import Processing`"]
        ImpRecon["`ImpReconstructor`"]
        RebuildIAT["`rebuildImportTable()`"]
        CheckMode{"`imprec_mode`"}
        SaveImports["`printFoundIATs()`<br/>*.imports.txt"]
        SaveNotRec["`saveNotRecovered()`<br/>*.not_fixed_imports.txt"]
        
        ImpRecon --> RebuildIAT
        RebuildIAT --> CheckMode
        CheckMode --> SaveImports
        CheckMode --> SaveNotRec
    end
    
    subgraph OutputGeneration ["`File Output`"]
        DumpPE["`dumpPeToFile()`"]
        DumpRaw["`dumpToFile()`<br/>Fallback for failed PE dumps"]
        GenTags["`generateTags()`<br/>Analysis metadata"]
        
        DumpPE -->|"`Failed`"| DumpRaw
        DumpPE --> GenTags
        DumpRaw --> GenTags
    end
    
    ModInput --> CheckType
    CheckType --> ArtefactProcessing
    CheckType --> BufferFilling
    BufferFilling --> ImportReconstruction
    ImportReconstruction --> OutputGeneration
    
    OutputGeneration --> ModDumpRep["`ModuleDumpReport`<br/>Result tracking"]
```

The process handles multiple failure scenarios gracefully. If PE reconstruction fails, modules are marked as corrupted but still dumped. If structured PE dumping fails, the system falls back to raw binary dumps.

Sources: [postprocessors/results_dumper.cpp:262-431](), [postprocessors/results_dumper.cpp:244-260]()

## Output Directory Structure

The Results Dumper creates a structured directory hierarchy to organize scan outputs. The directory structure follows a predictable pattern based on process IDs and timestamps.

### Directory Naming Convention

```mermaid
graph TD
    BaseDir["`baseDir`<br/>User-specified or empty"]
    ProcDir["`process_{PID}`<br/>Generated by makeDirName()"]
    
    subgraph OutputFiles ["`Output Files`"]
        JsonFiles["`JSON Reports`<br/>scan_report.json<br/>dump_report.json<br/>error_report.json"]
        ModFiles["`Module Dumps`<br/>{base_addr}.{module_name}.{ext}"`]
        TagFiles["`Analysis Tags`<br/>*.tag<br/>*.pattern.tag<br/>*.iat_hooks.txt"`]
        ImpFiles["`Import Data`<br/>*.imports.txt<br/>*.not_fixed_imports.txt"`]
    end
    
    BaseDir --> ProcDir
    ProcDir --> OutputFiles
```

### File Naming Patterns

| File Type | Naming Pattern | Example |
|-----------|----------------|---------|
| Module Dumps | `{base_addr}.{module_name}.{ext}` | `7FF12340000.kernel32.dll` |
| Shellcode | `{base_addr}.shc` | `12340000.shc` |
| Corrupted PE | `{base_addr}.corrupt_{ext}` | `12340000.corrupt_dll` |
| Import Lists | `{dump_file}.imports.txt` | `7FF12340000.kernel32.dll.imports.txt` |
| Hook Tags | `{dump_file}.tag` | `7FF12340000.kernel32.dll.tag` |
| Pattern Tags | `{dump_file}.pattern.tag` | `12340000.shc.pattern.tag` |

The `makeModuleDumpPath()` function constructs these paths by combining the base address in hexadecimal format with the original module name when available.

Sources: [postprocessors/results_dumper.cpp:455-467](), [postprocessors/results_dumper.cpp:469-482](), [postprocessors/results_dumper.cpp:484-490]()

## Integration with Analysis Components

The Results Dumper integrates with multiple analysis and reconstruction components to produce comprehensive output artifacts.

```mermaid
graph TD
    subgraph ScanReports ["`Scan Report Types`"]
        ModScan["`ModuleScanReport`<br/>Base scan data"]
        ArtScan["`ArtefactScanReport`<br/>PE fragments"]
        CodeScan["`CodeScanReport`<br/>Hook detection"]
        WSScan["`WorkingSetScanReport`<br/>Shellcode patterns"]
        IATScan["`IATScanReport`<br/>Import hooks"]
    end
    
    subgraph ResultsDumper ["`ResultsDumper Core`"]
        DumpMod["`dumpModule()`"]
        FillBuf["`fillModuleCopy()`"]
        MakePath["`makeModuleDumpPath()`"]
    end
    
    subgraph Reconstructors ["`Reconstruction Components`"]
        PERecon["`PeReconstructor`<br/>PE header repair"]
        ImpRecon["`ImpReconstructor`<br/>Import table rebuild"]
        PEBuf["`PeBuffer`<br/>Memory management"]
    end
    
    subgraph OutputHandlers ["`Output Generation`"]
        TagGen["`generateTags()`<br/>Analysis metadata"]
        ImpList["`printFoundIATs()`<br/>Import listings"]
        NotRec["`saveNotRecovered()`<br/>Unfixed imports"]
        DumpPE["`dumpPeToFile()`<br/>PE file output"]
    end
    
    ModScan --> DumpMod
    ArtScan --> DumpMod
    CodeScan --> TagGen
    WSScan --> TagGen
    IATScan --> ImpList
    
    DumpMod --> PERecon
    DumpMod --> ImpRecon
    DumpMod --> PEBuf
    
    PERecon --> DumpPE
    ImpRecon --> ImpList
    ImpRecon --> NotRec
    
    FillBuf --> PEBuf
    MakePath --> DumpPE
```

### Component Interactions

The Results Dumper acts as a coordinator between various analysis components:

- **ArtefactScanReport** integration enables PE reconstruction through `PeReconstructor` for fragmented or injected code
- **WorkingSetScanReport** provides cached memory data to optimize dumping performance  
- **CodeScanReport** generates hook analysis tags identifying modified code regions
- **IATScanReport** produces import hook listings for compromised import tables
- **ImpReconstructor** attempts to rebuild corrupted import address tables using export mappings

Each scan report type contributes specialized output files that complement the main module dump, providing comprehensive analysis artifacts for further investigation.

Sources: [postprocessors/results_dumper.cpp:285-303](), [postprocessors/results_dumper.cpp:400-429](), [postprocessors/results_dumper.cpp:325-327]()

## Error Handling and Fallback Mechanisms

The Results Dumper implements robust error handling to ensure maximum data recovery even when standard processing fails.

### Fallback Strategy

When PE reconstruction or structured dumping fails, the system employs a cascading fallback approach:

1. **Primary**: Structured PE dump with import reconstruction
2. **Secondary**: Raw PE dump without import processing  
3. **Tertiary**: Binary memory dump as shellcode (`.shc`)

The `dumpModule()` function tracks the actual dump mode used in the `ModuleDumpReport.mode_info` field, allowing users to understand what processing succeeded.

### Corruption Handling

Corrupted PE files are handled specially:
- Files are prefixed with `corrupt_` in the filename
- The `ModuleDumpReport.is_corrupt_pe` flag is set
- Reconstruction attempts are logged but don't prevent fallback dumping
- Raw memory contents are preserved for manual analysis

Sources: [postprocessors/results_dumper.cpp:347-384](), [postprocessors/results_dumper.cpp:294-302]()

---

# Page: PE Reconstruction

# PE Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postprocessors/pe_reconstructor.cpp](postprocessors/pe_reconstructor.cpp)
- [postprocessors/pe_reconstructor.h](postprocessors/pe_reconstructor.h)

</details>



## Purpose and Scope

The PE Reconstruction system repairs corrupted or incomplete Portable Executable (PE) files found in process memory during malware analysis. When malware uses techniques like process hollowing, reflective DLL injection, or manual PE mapping, the original PE structure may be damaged or incomplete. The `PeReconstructor` class rebuilds these structures to create valid PE files that can be analyzed or executed.

This documentation covers the reconstruction of PE headers, section headers, and related structures. For information about import table reconstruction, see [Import Reconstruction](#6.3). For details about the scanning process that identifies PE artifacts, see [Artefact Scanner](#3.2).

## System Overview

The PE reconstruction system operates on PE artifacts identified during memory scanning. It takes fragmented or corrupted PE structures and rebuilds them into valid PE files by reconstructing headers, fixing section properties, and adjusting memory layouts.

### Core Components

| Component | Purpose | File Location |
|----------|---------|---------------|
| `PeReconstructor` | Main reconstruction orchestrator | postprocessors/pe_reconstructor.h |
| `PeArtefacts` | Container for identified PE fragments | scanners/artefact_scanner.h |
| `PeBuffer` | Memory buffer management | postprocessors/pe_buffer.h |
| `overwrite_opt_hdr` template | Optional header reconstruction | postprocessors/pe_reconstructor.h |

## Class Relationships

```mermaid
classDiagram
    class PeReconstructor {
        +PeArtefacts origArtefacts
        +PeArtefacts artefacts
        +PeBuffer peBuffer
        +reconstruct() bool
        +reconstructFileHdr() bool
        +reconstructPeHdr() bool
        +fixSectionsVirtualSize(HANDLE) bool
        +fixSectionsCharacteristics(HANDLE) bool
        +shiftPeHeader() size_t
    }
    
    class PeArtefacts {
        +ULONGLONG ntFileHdrsOffset
        +ULONGLONG secHdrsOffset
        +size_t secCount
        +bool is64bit
        +size_t calculatedImgSize
        +hasNtHdrs() bool
        +hasSectionHdrs() bool
        +peImageBase() ULONGLONG
    }
    
    class PeBuffer {
        +BYTE* vBuf
        +size_t vBufSize
        +HANDLE processHndl
        +readRemote(ULONGLONG, size_t) bool
        +isValidPe() bool
    }
    
    PeReconstructor --> PeArtefacts : "uses"
    PeReconstructor --> PeBuffer : "modifies"
    PeArtefacts --> PeBuffer : "guides reconstruction"
```

Sources: [postprocessors/pe_reconstructor.h:45-66](), [postprocessors/pe_reconstructor.cpp:75-107]()

## Reconstruction Workflow

The reconstruction process follows a systematic approach to rebuild PE structures:

```mermaid
flowchart TD
    START["PeReconstructor::reconstruct()"] --> COPY["Copy origArtefacts to artefacts"]
    COPY --> READ["PeBuffer::readRemote()"]
    READ --> SHIFT["shiftPeHeader()"]
    SHIFT --> CHECK_SHIFT{"Header shifted?"}
    CHECK_SHIFT -->|Yes| LOG_SHIFT["Log shift size"]
    CHECK_SHIFT -->|No| FILE_HDR
    LOG_SHIFT --> FILE_HDR["reconstructFileHdr()"]
    
    FILE_HDR --> CHECK_FILE{"File header valid?"}
    CHECK_FILE -->|Yes| PE_HDR["reconstructPeHdr()"]
    CHECK_FILE -->|No| FAIL["Return false"]
    
    PE_HDR --> CHECK_PE{"PE header valid?"}
    CHECK_PE -->|No| FAIL
    CHECK_PE -->|Yes| RAW_CHECK{"Is PE in raw format?"}
    
    RAW_CHECK -->|Yes| VALIDATE
    RAW_CHECK -->|No| FIX_SIZE["fixSectionsVirtualSize()"]
    
    FIX_SIZE --> FIX_CHAR["fixSectionsCharacteristics()"]
    FIX_CHAR --> BASE_CANDIDATE["find_base_candidate()"]
    BASE_CANDIDATE --> UPDATE_BASE["update_image_base()"]
    UPDATE_BASE --> VALIDATE["PeBuffer::isValidPe()"]
    
    VALIDATE --> SUCCESS["Return true"]
    FAIL --> END["End"]
    SUCCESS --> END
```

Sources: [postprocessors/pe_reconstructor.cpp:75-107]()

## Header Reconstruction Process

### PE Header Shifting

When PE headers are misaligned in memory, the reconstruction system can shift them to proper positions:

```mermaid
flowchart TD
    SHIFT_START["shiftPeHeader()"] --> CHECK_ARTEFACTS{"artefacts.hasNtHdrs()?"}
    CHECK_ARTEFACTS -->|No| RETURN_ZERO["Return 0"]
    CHECK_ARTEFACTS -->|Yes| CALC_OFFSET["Calculate NT offset"]
    
    CALC_OFFSET --> CHECK_OFFSET{"Offset valid?"}
    CHECK_OFFSET -->|No| RETURN_ZERO
    CHECK_OFFSET -->|Yes| CHECK_SECTIONS{"artefacts.hasSectionHdrs()?"}
    
    CHECK_SECTIONS -->|No| RETURN_ZERO
    CHECK_SECTIONS -->|Yes| CALC_SHIFT["Calculate shift_size"]
    
    CALC_SHIFT --> CHECK_PADDING{"Check padding space"}
    CHECK_PADDING -->|No space| RETURN_ZERO
    CHECK_PADDING -->|Space available| VALIDATE_PTRS["Validate pointers"]
    
    VALIDATE_PTRS --> CREATE_DOS["Create DOS_HEADER template"]
    CREATE_DOS --> MEMMOVE["memmove() headers"]
    MEMMOVE --> WRITE_DOS["Write DOS header"]
    WRITE_DOS --> WRITE_PE["Write PE signature"]
    WRITE_PE --> SHIFT_ARTEFACTS["shift_artefacts()"]
    SHIFT_ARTEFACTS --> RETURN_SHIFT["Return shift_size"]
```

Sources: [postprocessors/pe_reconstructor.cpp:18-73]()

### File Header Reconstruction

The `reconstructFileHdr` method rebuilds the `IMAGE_FILE_HEADER` structure:

| Field | Reconstruction Logic |
|-------|---------------------|
| `Machine` | Set to `IMAGE_FILE_MACHINE_AMD64` or `IMAGE_FILE_MACHINE_I386` based on `artefacts.is64bit` |
| `NumberOfSections` | Set from `artefacts.secCount` |
| `SizeOfOptionalHeader` | Calculated from section header offset |
| `NumberOfSymbols` | Set to 0 |
| `PointerToSymbolTable` | Set to 0 |

Sources: [postprocessors/pe_reconstructor.cpp:228-270]()

### Optional Header Reconstruction

The `overwrite_opt_hdr` template function reconstructs optional headers with default values:

| Field | Default Value | Logic |
|-------|---------------|-------|
| `Magic` | `IMAGE_NT_OPTIONAL_HDR64_MAGIC` or `IMAGE_NT_OPTIONAL_HDR32_MAGIC` | Based on architecture |
| `SectionAlignment` | `PAGE_SIZE (0x1000)` | If originally 0 |
| `FileAlignment` | `0x200` | If originally 0 |
| `SizeOfHeaders` | `0x400` | If originally 0 |
| `SizeOfImage` | `artefacts.calculatedImgSize` | If smaller than calculated |

Sources: [postprocessors/pe_reconstructor.h:13-43]()

## Section Reconstruction

### Virtual Size Correction

The `fixSectionsVirtualSize` method corrects section sizes by:

1. **Memory Region Validation**: Uses `peconv::fetch_region_size()` to determine actual committed memory size
2. **Size Adjustment**: Reduces `VirtualSize` if it exceeds actual committed memory
3. **Overlap Resolution**: Trims overlapping sections by adjusting previous section size
4. **Count Validation**: Updates `NumberOfSections` in file header to reflect valid sections

```mermaid
sequenceDiagram
    participant FR as fixSectionsVirtualSize
    participant PH as ProcessHandle
    participant SEC as Section Headers
    participant FH as File Header
    
    FR->>SEC: Iterate through sections
    loop For each section
        FR->>PH: fetch_region_size(section_va)
        PH-->>FR: real_sec_size
        FR->>SEC: Compare with VirtualSize
        alt VirtualSize > real_sec_size
            FR->>SEC: Set VirtualSize = real_sec_size
        end
        FR->>FR: Check overlap with previous
        alt Overlap detected
            FR->>SEC: Trim previous section
        end
    end
    FR->>FH: Update NumberOfSections
```

Sources: [postprocessors/pe_reconstructor.cpp:109-189]()

### Section Characteristics Filtering

The `fixSectionsCharacteristics` method ensures section characteristics contain only valid flags:

```cpp
const DWORD sec_all_flags = IMAGE_SCN_TYPE_NO_PAD
    | IMAGE_SCN_CNT_CODE | IMAGE_SCN_CNT_INITIALIZED_DATA 
    | IMAGE_SCN_CNT_UNINITIALIZED_DATA | IMAGE_SCN_LNK_NRELOC_OVFL 
    | IMAGE_SCN_MEM_DISCARDABLE | IMAGE_SCN_MEM_NOT_CACHED
    | IMAGE_SCN_MEM_NOT_PAGED | IMAGE_SCN_MEM_SHARED 
    | IMAGE_SCN_MEM_EXECUTE | IMAGE_SCN_MEM_READ | IMAGE_SCN_MEM_WRITE
    | IMAGE_SCN_NO_DEFER_SPEC_EXC | IMAGE_SCN_GPREL;
```

Sources: [postprocessors/pe_reconstructor.cpp:191-226]()

## Integration with Scanning System

The reconstruction process integrates with the broader PE-sieve architecture:

```mermaid
flowchart LR
    SCANNER["ArtefactScanner"] --> ARTEFACTS["PeArtefacts"]
    ARTEFACTS --> RECONSTRUCTOR["PeReconstructor"]
    BUFFER["PeBuffer"] --> RECONSTRUCTOR
    RECONSTRUCTOR --> DUMPER["ResultsDumper"]
    
    RECONSTRUCTOR -.-> PECONV["libpeconv functions"]
    RECONSTRUCTOR -.-> WORKINGSET["WorkingSetEnum"]
```

The `PeReconstructor` receives `PeArtefacts` from the scanning phase and uses them to guide the reconstruction process. The reconstructed PE is then passed to the dumping system for file output.

Sources: [postprocessors/pe_reconstructor.cpp:1-318](), [postprocessors/pe_reconstructor.h:1-69]()

---

# Page: Import Reconstruction

# Import Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postprocessors/imp_rec/imp_reconstructor.cpp](postprocessors/imp_rec/imp_reconstructor.cpp)
- [postprocessors/imp_rec/imp_reconstructor.h](postprocessors/imp_rec/imp_reconstructor.h)

</details>



Import Reconstruction is a post-processing component within PE-sieve responsible for rebuilding or fixing the Import Address Table (IAT) and Import Directory in potentially compromised or corrupted PE files. This functionality is crucial for analyzing and recovering executable files that have had their import tables tampered with or removed, which is a common anti-analysis technique used by malware.

For information about reconstructing the full PE file, see [PE Reconstruction](#6.1).

## Overview and Purpose

When malware manipulates the Import Address Table or Import Directory of a PE file, standard analysis tools may fail to properly process the file. The Import Reconstruction system provides mechanisms to:

1. Detect and validate existing Import Tables
2. Fix corrupted Import Directories
3. Reconstruct Import Tables from scratch using identified IAT blocks
4. Support various reconstruction modes based on the level of corruption

```mermaid
flowchart TD
    subgraph "Import Reconstruction Process"
        Start["Begin Import Reconstruction"] --> Validate["Validate Existing Import Table"]
        Validate --> Decision{"Valid Import Table?"}
        Decision -->|"Yes"| Skip["Skip Reconstruction"]
        Decision -->|"No"| Hunt["Hunt for Import Table"]
        Hunt --> Found{"Import Table Found?"}
        Found -->|"Yes"| Fix["Fix Import Directory"]
        Found -->|"No"| Collect["Collect IAT Blocks"]
        Collect --> Coverage["Find IATs Coverage"]
        Coverage --> Construct["Construct Import Table"]
        Construct --> Append["Append Import Table to PE"]
        Fix --> End["End Reconstruction"]
        Skip --> End
        Append --> End
    end
```

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:152-198](), [postprocessors/imp_rec/imp_reconstructor.h:156-198]()

## Core Components

The Import Reconstruction system consists of several key components that work together to analyze and rebuild import information.

```mermaid
classDiagram
    class "ImpReconstructor" {
        +rebuildImportTable()
        +collectIATs()
        +findImportTable()
        +findIATsCoverage()
        +constructImportTable()
        +appendImportTable()
    }
    
    class "ImportTableBuffer" {
        +allocDesciptors()
        +allocNamesSpace()
        +allocDllsSpace()
        +setTableInPe()
    }
    
    class "IATBlock" {
        +countThunks()
        +isValid()
        +makeCoverage()
    }
    
    class "IATThunksSeries" {
        +sizeOfNamesSpace()
        +fillNamesSpace()
        +getDllName()
    }
    
    "ImpReconstructor" --> "ImportTableBuffer" : creates
    "ImpReconstructor" --> "IATBlock" : manages
    "IATBlock" --> "IATThunksSeries" : contains
    "PeBuffer" <-- "ImpReconstructor" : modifies
```

Sources: [postprocessors/imp_rec/imp_reconstructor.h:15-154](), [postprocessors/imp_rec/imp_reconstructor.h:156-252]()

### ImpReconstructor

The `ImpReconstructor` class is the central component that orchestrates the entire import reconstruction process. It analyzes the PE buffer, finds IAT blocks, and rebuilds the import table.

Key methods include:
- `rebuildImportTable`: Main entry point for import reconstruction
- `collectIATs`: Finds all IAT blocks in the PE buffer
- `findImportTable`: Locates an existing import table
- `constructImportTable`: Creates a new import table based on found IATs
- `appendImportTable`: Adds the reconstructed import table to the PE buffer

Sources: [postprocessors/imp_rec/imp_reconstructor.h:156-252](), [postprocessors/imp_rec/imp_reconstructor.cpp:152-198]()

### ImportTableBuffer

The `ImportTableBuffer` class handles the creation and management of the buffer that will contain the reconstructed import table. It allocates space for descriptors, function names, and DLL names.

Key methods include:
- `allocDesciptors`: Allocates space for import descriptors
- `allocNamesSpace`: Allocates space for function names
- `allocDllsSpace`: Allocates space for DLL names
- `setTableInPe`: Copies the constructed import table into the PE buffer

Sources: [postprocessors/imp_rec/imp_reconstructor.h:15-154](), [postprocessors/imp_rec/imp_reconstructor.cpp:28-36]()

## Reconstruction Process

The import reconstruction process follows a systematic approach to analyze and rebuild the import table.

```mermaid
sequenceDiagram
    participant User as "Client Application"
    participant ImpRec as "ImpReconstructor"
    participant IAT as "IAT Detection"
    participant Buffer as "ImportTableBuffer"
    participant PE as "PE Buffer"
    
    User->>ImpRec: rebuildImportTable(exportsMap, mode)
    Note over ImpRec: Check if reconstruction needed
    ImpRec->>IAT: collectIATs(exportsMap)
    IAT-->>ImpRec: Found IAT blocks
    
    alt Import Table Already Valid
        ImpRec->>ImpRec: isDefaultImportValid()
        ImpRec-->>User: IMP_ALREADY_OK
    else Import Table Fixable
        ImpRec->>ImpRec: findImportTable(exportsMap)
        ImpRec-->>User: IMP_DIR_FIXED
    else Needs Reconstruction
        ImpRec->>ImpRec: findIATsCoverage(exportsMap, filter)
        ImpRec->>Buffer: constructImportTable()
        Buffer-->>ImpRec: New import table buffer
        ImpRec->>PE: appendImportTable(buffer)
        ImpRec-->>User: IMP_RECREATED_FILTER0/1/2
    end
```

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:152-198](), [postprocessors/imp_rec/imp_reconstructor.cpp:83-150]()

## Reconstruction Modes

PE-sieve supports several import reconstruction modes, each suitable for different scenarios:

| Mode | Constant | Description |
|------|----------|-------------|
| None | `PE_IMPREC_NONE` | No import reconstruction |
| Auto | `PE_IMPREC_AUTO` | Automatically select the best method |
| Unerase | `PE_IMPREC_UNERASE` | Try to find original import table |
| Rebuild (basic) | `PE_IMPREC_REBUILD0` | Rebuild with strict filtering |
| Rebuild (extended) | `PE_IMPREC_REBUILD1` | Rebuild with moderate filtering |
| Rebuild (aggressive) | `PE_IMPREC_REBUILD2` | Rebuild with minimal filtering |

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:83-110]()

### Filtering Mechanisms

The reconstruction process uses different filtering mechanisms to determine which IAT blocks should be included in the reconstructed import table:

1. **Filter 0 (IMP_REC0)**: Only includes IAT blocks that are either in the main PE or are terminated
2. **Filter 1 (IMP_REC1)**: Includes blocks from Filter 0 plus unterminated IATs with at least minimum threshold of thunks
3. **Filter 2 (IMP_REC2)**: Includes all IAT blocks with minimal filtering

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:456-487]()

## Finding and Collecting IATs

The first step in import reconstruction is to find and collect all IAT blocks in the PE buffer. This is done by scanning the PE buffer for patterns that match IAT structures.

```mermaid
flowchart TB
    Start["collectIATs()"] --> Search["Search for IAT blocks"]
    Search --> FindIAT["findIAT(exportsMap, offset)"]
    FindIAT --> FindIATBlock["findIATBlock(exportsMap, offset)"]
    FindIATBlock --> CreateBlock["Create IATBlock instance"]
    CreateBlock --> CheckMain{"Is in main IAT?"}
    CheckMain -->|"Yes"| MarkMain["Mark as main IAT"]
    CheckMain -->|"No"| Continue["Continue"]
    MarkMain --> Continue
    Continue --> Append["Append to foundIATs map"]
    Append --> NextOffset["Move to next offset"]
    NextOffset --> EndSearch{"Completed?"}
    EndSearch -->|"No"| Search
    EndSearch -->|"Yes"| End["Return count"]
```

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:360-389](), [postprocessors/imp_rec/imp_reconstructor.cpp:334-358]()

## Constructing the Import Table

Once the IAT blocks have been collected and coverage determined, the system constructs a new import table using the `ImportTableBuffer` class.

The construction process involves:

1. Allocating space for import descriptors
2. Calculating space needed for function names
3. Allocating and filling the names space
4. Allocating and filling the DLL names space
5. Setting up proper RVAs (Relative Virtual Addresses) for all elements

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:489-583]()

## Appending the Import Table

The final step is to append the constructed import table to the PE buffer. This involves:

1. Resizing the PE buffer to accommodate the new import table
2. Resizing the last section to include the import table
3. Setting the import table in the PE buffer
4. Updating the PE header to point to the new import table

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:585-597]()

## Result Interpretation

The import reconstruction process can have several outcomes, represented by the `t_imprec_res` enumeration:

| Result | Value | Description |
|--------|-------|-------------|
| `IMP_NOT_FOUND` | -3 | No import information found |
| `IMP_RECOVERY_ERROR` | -2 | Error occurred during reconstruction |
| `IMP_RECOVERY_NOT_APPLICABLE` | -1 | Reconstruction not applicable (e.g., for shellcode) |
| `IMP_RECOVERY_SKIPPED` | 0 | Reconstruction skipped |
| `IMP_ALREADY_OK` | 1 | Import table already valid |
| `IMP_DIR_FIXED` | 2 | Import directory fixed |
| `IMP_FIXED` | 3 | Import table fixed |
| `IMP_RECREATED_FILTER0` | 4 | Import table recreated with filter 0 |
| `IMP_RECREATED_FILTER1` | 5 | Import table recreated with filter 1 |
| `IMP_RECREATED_FILTER2` | 6 | Import table recreated with filter 2 |

Sources: [postprocessors/imp_rec/imp_reconstructor.h:186-197]()

## Integration with PE-sieve

Import Reconstruction is a post-processing component that is called after the scanning process detects suspicious modules. It helps in creating more accurate dumps of these modules by rebuilding their import information.

```mermaid
flowchart LR
    subgraph "PE-sieve Workflow"
        Scan["Process Scanning"] --> Detect["Suspicious Module Detection"]
        Detect --> Dump["Module Dumping"]
        Dump --> PERec["PE Reconstruction"]
        PERec --> ImpRec["Import Reconstruction"]
        ImpRec --> Report["Report Generation"]
    end
```

In the larger PE-sieve architecture, Import Reconstruction works closely with the PE Reconstruction component to produce usable PE files from detected suspicious modules. While PE Reconstruction handles the overall PE structure, Import Reconstruction specifically deals with rebuilding the import information.

Sources: [postprocessors/imp_rec/imp_reconstructor.cpp:152-198]()

---

# Page: Detection Techniques

# Detection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/artefacts_util.cpp](utils/artefacts_util.cpp)
- [utils/artefacts_util.h](utils/artefacts_util.h)

</details>



## Purpose and Scope

This document covers the various detection methods and algorithms employed by PE-sieve to identify malicious code injection, process hollowing, shellcode, and other anomalies in running processes. The detection techniques serve as the foundation for all scanner components and provide the core analytical capabilities that enable PE-sieve to distinguish between legitimate code and malicious modifications.

For information about how these techniques are applied within specific scanner implementations, see [Scanner System](#3). For details about the pattern matching subsystem specifically, see [Pattern Matching](#7.1).

## Detection Architecture Overview

PE-sieve employs a multi-layered detection approach that combines signature-based pattern matching, statistical analysis, and heuristic techniques to identify various forms of code injection and process manipulation.

### Detection Method Classification

```mermaid
graph TD
    subgraph "Detection Categories"
        PM["Pattern-Based Detection"]
        SA["Statistical Analysis"]
        HA["Heuristic Analysis"]
        MA["Memory Analysis"]
    end
    
    subgraph "Pattern-Based Techniques"
        HC["Hardcoded Patterns"]
        CS["Custom Signatures"]
        CP["Code Prologue Detection"]
    end
    
    subgraph "Statistical Techniques"
        EP["Entropy Analysis"]
        PD["Padding Detection"]
        FR["Frequency Analysis"]
    end
    
    subgraph "Heuristic Techniques"
        MP["Memory Protection Analysis"]
        SA_TECH["Structure Analysis"]
        BH["Behavioral Heuristics"]
    end
    
    subgraph "Memory Analysis"
        WS["Working Set Analysis"]
        TS["Thread Stack Analysis"]
        MM["Memory Mapping Validation"]
    end
    
    PM --> HC
    PM --> CS
    PM --> CP
    
    SA --> EP
    SA --> PD
    SA --> FR
    
    HA --> MP
    HA --> SA_TECH
    HA --> BH
    
    MA --> WS
    MA --> TS
    MA --> MM
```

Sources: [utils/artefacts_util.cpp:1-211](), [utils/artefacts_util.h:1-61]()

## Pattern-Based Detection System

The core pattern detection system uses the `PatternMatcher` class to implement signature-based detection of code patterns and shellcode characteristics.

### Hardcoded Pattern Detection

PE-sieve maintains built-in pattern databases for both 32-bit and 64-bit code recognition, focusing primarily on function prologue patterns that are commonly found in executable code.

```mermaid
graph LR
    subgraph "Pattern Initialization"
        P32["`init_32_patterns()`"]
        P64["`init_64_patterns()`"]
        PM["`PatternMatcher`"]
    end
    
    subgraph "Pattern Storage"
        RN["`sig_finder::Node rootN`"]
        HP["`HardcodedPatterns set`"]
        MTX["`g_HardcodedPatternsMutex`"]
    end
    
    subgraph "Detection Functions"
        C32["`is_32bit_code()`"]
        C64["`is_64bit_code()`"]
        CC["`is_code()`"]
    end
    
    subgraph "Search Process"
        STP["`search_till_pattern()`"]
        FFM["`find_first_match()`"]
        FAM["`find_all_matches()`"]
    end
    
    P32 --> RN
    P64 --> RN
    PM --> RN
    RN --> HP
    HP --> MTX
    
    C32 --> STP
    C64 --> STP
    CC --> STP
    
    STP --> FFM
    PM --> FAM
```

The pattern detection workflow involves:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `is_32bit_code()` | Detect 32-bit code patterns | Offset of first match or `PATTERN_NOT_FOUND` |
| `is_64bit_code()` | Detect 64-bit code patterns | Offset of first match or `PATTERN_NOT_FOUND` |
| `is_code()` | Detect any code patterns | Boolean indicating code presence |

Sources: [utils/artefacts_util.cpp:75-107](), [utils/artefacts_util.h:17-30]()

### Custom Signature Loading

The `PatternMatcher` class supports loading external signature files to extend detection capabilities beyond hardcoded patterns.

```mermaid
graph TD
    subgraph "Signature Loading Process"
        LPF["`loadPatternFile(filename)`"]
        LFF["`Signature::loadFromFile()`"]
        AP["`mainMatcher.addPatterns()`"]
    end
    
    subgraph "Pattern Matching Execution"
        FAP["`findAllPatterns()`"]
        SFM["`sig_finder::find_all_matches()`"]
        FC["`filterCustom()`"]
    end
    
    subgraph "Thread Safety"
        MMM["`mainMatcherMutex`"]
        HPMM["`g_HardcodedPatternsMutex`"]
    end
    
    LPF --> LFF
    LFF --> AP
    AP --> MMM
    
    FAP --> SFM
    SFM --> FC
    FC --> HPMM
```

The signature system distinguishes between hardcoded patterns and custom patterns using checksum-based filtering in the `filterCustom()` method.

Sources: [utils/artefacts_util.cpp:145-210](), [utils/artefacts_util.h:41-57]()

## Memory Protection Analysis

PE-sieve analyzes memory region properties to identify suspicious memory allocations and protection settings that may indicate code injection.

### Protection State Detection

```mermaid
graph LR
    subgraph "Memory Protection Functions"
        IE["`is_executable()`"]
        IR["`is_readable()`"]
        INI["`is_normal_inaccessible()`"]
    end
    
    subgraph "Protection Flags"
        PERW["`PAGE_EXECUTE_READWRITE`"]
        PER["`PAGE_EXECUTE_READ`"]
        PE["`PAGE_EXECUTE`"]
        PEWC["`PAGE_EXECUTE_WRITECOPY`"]
        PRW["`PAGE_READWRITE`"]
        PRO["`PAGE_READONLY`"]
        PNA["`PAGE_NOACCESS`"]
    end
    
    subgraph "Mapping Types"
        MI["`MEM_IMAGE`"]
        MM["`MEM_MAPPED`"]
        MP["`MEM_PRIVATE`"]
        MC["`MEM_COMMIT`"]
    end
    
    IE --> PERW
    IE --> PER
    IE --> PE
    IE --> PEWC
    
    IR --> PRW
    IR --> PRO
    
    INI --> PNA
    INI --> MI
    INI --> MM
    INI --> MP
    INI --> MC
```

The memory analysis functions evaluate:

| Function | Checks | Purpose |
|----------|--------|---------|
| `is_executable()` | Execute permissions | Identify executable memory regions |
| `is_readable()` | Read permissions | Identify readable memory regions |
| `is_normal_inaccessible()` | Access restrictions | Detect abnormal memory protection |

Sources: [utils/artefacts_util.cpp:109-140](), [utils/artefacts_util.h:32-36]()

## Statistical Analysis Methods

PE-sieve employs statistical techniques to distinguish between legitimate code and injected shellcode or malicious payloads.

### Padding and Entropy Analysis

The detection system uses padding detection to filter out empty or uninitialized memory regions before applying pattern matching algorithms.

```mermaid
graph TD
    subgraph "Statistical Checks"
        PD["`peconv::is_padding()`"]
        CD["`is_code()`"]
        PM["`PatternMatcher::findAllPatterns()`"]
    end
    
    subgraph "Analysis Flow"
        BD["Buffer Data"]
        PC["Padding Check"]
        EA["Entropy Analysis"]
        PM_CHECK["Pattern Matching"]
        RESULT["Detection Result"]
    end
    
    BD --> PC
    PC --> PD
    PD --> EA
    EA --> PM_CHECK
    PM_CHECK --> CD
    PM_CHECK --> PM
    CD --> RESULT
    PM --> RESULT
```

The statistical analysis prevents false positives by excluding:
- Zero-filled padding regions
- Uninitialized memory blocks
- Empty allocation spaces

Sources: [utils/artefacts_util.cpp:96-98](), [utils/artefacts_util.cpp:187-189]()

## Integration with Scanner Components

The detection techniques are integrated throughout the scanner system to provide comprehensive malware detection capabilities.

### Scanner-Detection Technique Mapping

```mermaid
graph TB
    subgraph "Scanner Components"
        WS_SCANNER["`WorkingSetScanner`"]
        AS_SCANNER["`ArtefactScanner`"]
        TS_SCANNER["`ThreadScanner`"]
        CS_SCANNER["`CodeScanner`"]
    end
    
    subgraph "Detection Techniques"
        PM_DT["`PatternMatcher`"]
        MPA["`Memory Protection Analysis`"]
        SA_DT["`Statistical Analysis`"]
        PP["`Pattern Processing`"]
    end
    
    subgraph "Utility Functions"
        IC["`is_code()`"]
        IE_FUNC["`is_executable()`"]
        FP["`find_pattern()`"]
        ISC32["`is_32bit_code()`"]
        ISC64["`is_64bit_code()`"]
    end
    
    WS_SCANNER --> PM_DT
    WS_SCANNER --> SA_DT
    AS_SCANNER --> PM_DT
    AS_SCANNER --> PP
    TS_SCANNER --> MPA
    CS_SCANNER --> FP
    
    PM_DT --> IC
    PM_DT --> ISC32
    PM_DT --> ISC64
    MPA --> IE_FUNC
    PP --> FP
```

Each scanner component leverages specific detection techniques:

| Scanner | Detection Techniques Used |
|---------|---------------------------|
| `WorkingSetScanner` | Pattern matching, statistical analysis |
| `ArtefactScanner` | Pattern detection, code analysis |
| `ThreadScanner` | Memory protection analysis, pattern matching |
| `CodeScanner` | Direct pattern searching, byte comparison |

Sources: [utils/artefacts_util.cpp:10-19](), [utils/artefacts_util.h:10-36]()

## Thread Safety and Performance

The detection system implements thread-safe access to shared pattern databases and maintains performance through static initialization and caching.

### Synchronization Mechanisms

```mermaid
graph LR
    subgraph "Mutex Protection"
        MMM_SYNC["`mainMatcherMutex`"]
        HPM_SYNC["`g_HardcodedPatternsMutex`"]
        ML["`MutexLocker guard`"]
    end
    
    subgraph "Static Initialization"
        SI["`static bool isLoaded`"]
        SRN["`static sig_finder::Node rootN`"]
        SHP["`static HardcodedPatterns`"]
    end
    
    subgraph "Performance Optimization"
        OL["One-time Loading"]
        CI["Cached Initialization"]
        SP["Shared Patterns"]
    end
    
    MMM_SYNC --> ML
    HPM_SYNC --> ML
    ML --> SI
    
    SI --> SRN
    SRN --> SHP
    SHP --> OL
    OL --> CI
    CI --> SP
```

The thread safety model ensures:
- Single initialization of pattern databases
- Protected access to shared matcher instances
- Concurrent read access to compiled patterns
- Atomic updates to pattern collections

Sources: [utils/artefacts_util.cpp:23-24](), [utils/artefacts_util.cpp:147-148](), [utils/artefacts_util.cpp:172-173]()

---

# Page: Pattern Matching

# Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/artefacts_util.cpp](utils/artefacts_util.cpp)
- [utils/artefacts_util.h](utils/artefacts_util.h)

</details>



This document covers PE-sieve's pattern matching system, which provides signature-based detection capabilities for identifying code patterns, shellcode, and malicious artifacts in process memory. The pattern matching system serves as the foundation for code classification and shellcode detection across multiple scanner components.

For information about how pattern matching integrates with specific detection workflows, see [Working Set Scanner](#3.3) and [Artefact Scanner](#3.2).

## Core Pattern Matching Architecture

The pattern matching system in PE-sieve is built around the `PatternMatcher` class and integrates with the external `sig_finder` library to provide efficient multi-pattern searching capabilities. The system supports both hardcoded patterns for common shellcode prologs and custom user-defined patterns loaded from files.

```mermaid
graph TD
    subgraph "Pattern Sources"
        HP["Hardcoded Patterns<br/>patterns32/patterns64"]
        CF["Custom Pattern Files<br/>.sig files"]
    end
    
    subgraph "Core Components"
        PM["PatternMatcher<br/>Main Controller"]
        SFN["sig_finder::Node<br/>Pattern Tree"]
        SIG["Signature<br/>Pattern Definition"]
    end
    
    subgraph "Detection Functions"
        FP["find_pattern()<br/>Basic Pattern Search"]
        IC32["is_32bit_code()<br/>32-bit Code Detection"]
        IC64["is_64bit_code()<br/>64-bit Code Detection"]
        IC["is_code()<br/>Generic Code Detection"]
    end
    
    subgraph "Memory Analysis"
        MB["Memory Buffer"]
        MATCHES["Pattern Matches<br/>sig_finder::Match"]
    end
    
    HP --> SIG
    CF --> SIG
    SIG --> SFN
    SFN --> PM
    
    PM --> FP
    PM --> IC32
    PM --> IC64
    PM --> IC
    
    MB --> FP
    MB --> IC32
    MB --> IC64
    MB --> IC
    
    FP --> MATCHES
    IC32 --> MATCHES
    IC64 --> MATCHES
    IC --> MATCHES
```

Sources: [utils/artefacts_util.h:41-57](), [utils/artefacts_util.cpp:145-210]()

## PatternMatcher Class Implementation

The `PatternMatcher` class provides the primary interface for pattern-based detection operations. It maintains a `sig_finder::Node` tree structure for efficient pattern matching and implements thread-safe access through mutex protection.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `isReady()` | Checks if patterns are loaded | `bool` |
| `loadPatternFile()` | Loads custom patterns from file | `size_t` |
| `initShellcodePatterns()` | Initializes hardcoded patterns | `bool` |
| `findAllPatterns()` | Finds all pattern matches | `size_t` |
| `filterCustom()` | Filters hardcoded vs custom matches | `size_t` |

```mermaid
graph LR
    subgraph "PatternMatcher Internal Structure"
        MM["mainMatcher<br/>sig_finder::Node"]
        MMM["mainMatcherMutex<br/>Mutex Protection"]
        HP_SET["HardcodedPatterns<br/>std::set<DWORD>"]
    end
    
    subgraph "Thread Safety"
        ML["MutexLocker<br/>RAII Guard"]
        GM["g_HardcodedPatternsMutex<br/>Global Mutex"]
    end
    
    subgraph "Pattern Operations"
        LOAD["loadPatternFile()<br/>Load from .sig"]
        INIT["initShellcodePatterns()<br/>Load Hardcoded"]
        FIND["findAllPatterns()<br/>Search Memory"]
        FILTER["filterCustom()<br/>Separate Results"]
    end
    
    MM --> LOAD
    MM --> INIT
    MM --> FIND
    MMM --> ML
    GM --> ML
    HP_SET --> FILTER
```

Sources: [utils/artefacts_util.h:41-57](), [utils/artefacts_util.cpp:145-180]()

## Hardcoded Pattern System

PE-sieve includes built-in patterns for detecting common shellcode prologs in both 32-bit and 64-bit architectures. These patterns are defined in `code_patterns.h` and automatically loaded through initialization functions.

### Pattern Initialization Process

The hardcoded pattern system uses static `sig_finder::Node` instances that are lazily initialized on first use. The patterns are loaded once per architecture and tracked in a global `HardcodedPatterns` set for later filtering.

```mermaid
graph TD
    subgraph "Pattern Arrays"
        P32["patterns32[]<br/>32-bit Shellcode Patterns"]
        P64["patterns64[]<br/>64-bit Shellcode Patterns"]
    end
    
    subgraph "Initialization Functions"
        I32["init_32_patterns()<br/>Load 32-bit Patterns"]
        I64["init_64_patterns()<br/>Load 64-bit Patterns"]
    end
    
    subgraph "Static Pattern Nodes"
        SN32["Static Node<br/>32-bit Matcher"]
        SN64["Static Node<br/>64-bit Matcher"]
        SNC["Static Node<br/>Combined Matcher"]
    end
    
    subgraph "Detection Functions"
        IS32["is_32bit_code()"]
        IS64["is_64bit_code()"]
        ISC["is_code()"]
    end
    
    P32 --> I32
    P64 --> I64
    I32 --> SN32
    I64 --> SN64
    I32 --> SNC
    I64 --> SNC
    
    SN32 --> IS32
    SN64 --> IS64
    SNC --> ISC
```

Sources: [utils/artefacts_util.cpp:26-62](), [utils/artefacts_util.cpp:75-107]()

### Code Detection Functions

The system provides three main code detection functions that utilize the hardcoded patterns:

- **`is_32bit_code()`**: Searches for 32-bit code patterns using a static `sig_finder::Node`
- **`is_64bit_code()`**: Searches for 64-bit code patterns using a separate static node  
- **`is_code()`**: Combined detection using both 32-bit and 64-bit patterns

Each function returns either the offset of the first match or `PATTERN_NOT_FOUND` (-1).

Sources: [utils/artefacts_util.cpp:75-107]()

## Custom Pattern Loading

The `PatternMatcher` supports loading custom signature patterns from external files using the `sig_finder` library's `Signature::loadFromFile()` functionality. This enables users to extend detection capabilities with domain-specific patterns.

### Pattern File Processing

```mermaid
graph LR
    subgraph "Input"
        PFILE["Pattern File<br/>.sig format"]
    end
    
    subgraph "Loading Process"
        LFF["Signature::loadFromFile()<br/>Parse Signatures"]
        SVEC["std::vector<Signature*><br/>Loaded Signatures"]
        AP["addPatterns()<br/>Add to Node Tree"]
    end
    
    subgraph "Memory Management"
        DEL["Delete Signatures<br/>Cleanup"]
    end
    
    subgraph "Result"
        ADDED["Pattern Count<br/>size_t added"]
    end
    
    PFILE --> LFF
    LFF --> SVEC
    SVEC --> AP
    SVEC --> DEL
    AP --> ADDED
```

The loading process is protected by the `mainMatcherMutex` and can only be performed once per `PatternMatcher` instance to prevent duplicate pattern loading.

Sources: [utils/artefacts_util.cpp:151-168]()

## Pattern Matching Operations

### Basic Pattern Search

The `find_pattern()` function provides a fundamental pattern matching capability using simple `memcmp()` operations. It supports optional iteration limits for performance optimization.

```mermaid
graph LR
    subgraph "Input Parameters"
        BUF["buffer<br/>BYTE* Memory"]
        BSIZE["buf_size<br/>size_t Buffer Size"]
        PAT["pattern_buf<br/>BYTE* Pattern"]
        PSIZE["pattern_size<br/>size_t Pattern Size"]
        MAXITER["max_iter<br/>Optional Limit"]
    end
    
    subgraph "Search Process"
        LOOP["Iteration Loop<br/>memcmp() per position"]
        CHECK["Boundary Check<br/>i + pattern_size < buf_size"]
        LIMIT["Iteration Limit<br/>i > max_iter"]
    end
    
    subgraph "Result"
        FOUND["Pattern Found<br/>buffer + offset"]
        NOTFOUND["Pattern Not Found<br/>nullptr"]
    end
    
    BUF --> LOOP
    BSIZE --> CHECK
    PAT --> LOOP
    PSIZE --> CHECK
    MAXITER --> LIMIT
    
    LOOP --> CHECK
    CHECK --> LIMIT
    LIMIT --> FOUND
    LIMIT --> NOTFOUND
```

Sources: [utils/artefacts_util.cpp:10-19]()

### Advanced Pattern Matching

The `findAllPatterns()` method leverages the `sig_finder` library for efficient multi-pattern searching, returning all matches found in the specified memory buffer.

| Operation | Function | Purpose |
|-----------|----------|---------|
| Pre-filtering | `peconv::is_padding()` | Skip padding-only buffers |
| Pattern Search | `sig_finder::find_all_matches()` | Find all pattern matches |
| Result Filtering | `filterCustom()` | Separate hardcoded vs custom matches |

Sources: [utils/artefacts_util.cpp:182-210]()

## Integration with Scanner System

The pattern matching system integrates with multiple scanner components throughout PE-sieve:

- **Working Set Scanner**: Uses `is_code()` for shellcode detection in memory regions
- **Artefact Scanner**: Employs pattern matching for PE fragment identification  
- **Thread Scanner**: Utilizes code pattern detection for call stack analysis

The `PatternMatcher` class serves as a centralized service that can be shared across scanner instances, providing consistent pattern-based detection capabilities throughout the scanning workflow.

Sources: [utils/artefacts_util.cpp:1-211](), [utils/artefacts_util.h:1-61]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/module_cache.cpp](scanners/module_cache.cpp)
- [scanners/module_cache.h](scanners/module_cache.h)
- [utils/custom_mutex.h](utils/custom_mutex.h)
- [utils/path_converter.cpp](utils/path_converter.cpp)
- [utils/path_converter.h](utils/path_converter.h)

</details>



PE-sieve contains several specialized utility modules that provide common functionality used throughout the codebase. These utilities handle low-level operations such as pattern matching in memory, path conversion, and memory analysis. They serve as foundational components that support the higher-level scanner systems and core functionality.

## Memory Analysis Utilities

The memory analysis utilities provide functionality for examining, analyzing, and characterizing data in memory.

### Pattern Finding

The pattern finding utilities provide mechanisms to search for specific byte patterns in memory regions.

```mermaid
flowchart LR
    A["find_pattern()"] --> B["Buffer Scanning"]
    B --> C["Pattern Matching"]
    D["PatternMatcher Class"] --> E["Pattern Management"]
    E --> F["loadPatternFile()"]
    E --> G["initShellcodePatterns()"]
    E --> H["findAllPatterns()"]
    H --> C
```

The `find_pattern` function provides a simple memory scanning capability:

- `find_pattern` - Scans a buffer searching for a pattern, returning a pointer to the first match or null if not found [utils/artefacts_util.cpp:10-19]()
- Usage parameters:
  - `buffer` - The buffer to scan
  - `buf_size` - Size of the buffer
  - `pattern_buf` - Pattern to search for
  - `pattern_size` - Size of the pattern
  - `max_iter` - Maximum iterations (0 for full scan)

The `PatternMatcher` class provides a more sophisticated pattern matching system:

- Uses the `sig_finder` namespace for pattern management
- Methods include:
  - `loadPatternFile` - Loads patterns from a file [utils/artefacts_util.cpp:151-168]()
  - `initShellcodePatterns` - Initializes hardcoded shellcode patterns [utils/artefacts_util.cpp:170-180]()
  - `findAllPatterns` - Finds all pattern matches in memory [utils/artefacts_util.cpp:182-192]()
  - `filterCustom` - Filters out non-custom patterns from matches [utils/artefacts_util.cpp:194-210]()

Sources: [utils/artefacts_util.cpp:10-19](), [utils/artefacts_util.cpp:145-210](), [utils/artefacts_util.h:9-16](), [utils/artefacts_util.h:40-57]()

### Code Detection

The code detection utilities determine whether memory regions contain executable code and identify the architecture.

```mermaid
flowchart TD
    A["Memory Region"] --> B["is_code()"]
    B --> C["is_32bit_code()"]
    B --> D["is_64bit_code()"]
    C --> E["search_till_pattern()"]
    D --> E
    E --> F["sig_finder::find_first_match()"]
    C --> G["32-bit Pattern DB"]
    D --> H["64-bit Pattern DB"]
```

- `is_32bit_code` - Checks if memory contains 32-bit code patterns [utils/artefacts_util.cpp:75-82]()
- `is_64bit_code` - Checks if memory contains 64-bit code patterns [utils/artefacts_util.cpp:84-91]()
- `is_code` - General check if memory contains code patterns (32 or 64 bit) [utils/artefacts_util.cpp:93-107]()

These functions use static pattern nodes that are initialized with architecture-specific patterns:
- `init_32_patterns` - Initializes 32-bit code patterns [utils/artefacts_util.cpp:26-43]()
- `init_64_patterns` - Initializes 64-bit code patterns [utils/artefacts_util.cpp:45-62]()

Sources: [utils/artefacts_util.cpp:75-107](), [utils/artefacts_util.cpp:26-62](), [utils/artefacts_util.h:17-30]()

### Memory Permission Analysis

Functions for analyzing and characterizing memory based on its protection flags:

```mermaid
flowchart LR
    A["Memory Region"] --> B["Protection Analysis"]
    B --> C["is_executable()"]
    B --> D["is_readable()"]
    B --> E["is_normal_inaccessible()"]
    C --> F["PAGE_EXECUTE flags"]
    D --> G["PAGE_READ flags"]
    E --> H["PAGE_NOACCESS + validity checks"]
```

- `is_executable` - Determines if memory has executable permissions [utils/artefacts_util.cpp:109-116]()
- `is_readable` - Determines if memory has read permissions [utils/artefacts_util.cpp:118-123]()
- `is_normal_inaccessible` - Checks if memory is legitimately inaccessible [utils/artefacts_util.cpp:125-140]()

Sources: [utils/artefacts_util.cpp:109-140](), [utils/artefacts_util.h:32-36]()

## Path Conversion Utilities

PE-sieve includes a set of utilities for path manipulation and conversion between different Windows path formats. These functions allow for normalization of paths across different representations.

### Windows Path Normalization

```mermaid
flowchart TD
    A["Windows Path"] --> B["Path Format Conversion"]
    B --> C["convert_to_wow64_path()"]
    B --> D["convert_to_win32_path()"]
    B --> E["device_path_to_win32_path()"]
    B --> F["expand_path()"]
    
    C --> G["System32 to SysWOW64"]
    D --> H["\SystemRoot to C:\Windows"]
    E --> I["\Device\HarddiskVolumeX to Drive Letter"]
    F --> J["Path Expansion & Normalization"]
    
    I --> K["remap_to_drive_letter()"]
    J --> L["relative_to_absolute_path()"]
```

Key path conversion functions:

- `convert_to_wow64_path` - Converts System32 paths to their SysWOW64 equivalents [utils/path_converter.cpp:195-204]()
- `convert_to_win32_path` - Converts paths like `\SystemRoot\...` to `C:\Windows\...` [utils/path_converter.cpp:206-226]()
- `device_path_to_win32_path` - Converts device paths (`\Device\HarddiskVolume2\...`) to drive letters (`C:\...`) [utils/path_converter.cpp:228-238]()
- `expand_path` - Comprehensive function that normalizes paths, combining multiple conversion methods [utils/path_converter.cpp:252-272]()

Sources: [utils/path_converter.cpp:195-226](), [utils/path_converter.cpp:228-272](), [utils/path_converter.h:9-18]()

### Path Manipulation Helpers

Helper functions used internally by the path conversion utilities:

- `is_relative` - Checks if a path is relative [utils/path_converter.cpp:95-109]()
- `is_disk_relative` - Checks if a path is relative to a disk (e.g., "C:") [utils/path_converter.cpp:111-126]()
- `remap_to_drive_letter` - Maps device paths to drive letters [utils/path_converter.cpp:128-171]()
- `relative_to_absolute_path` - Converts relative paths to absolute [utils/path_converter.cpp:173-183]()
- `replace_char` - Utility to replace characters in strings [utils/path_converter.cpp:185-191]()
- NT API wrappers:
  - `nt_create_file` - Creates a file handle using NT API [utils/path_converter.cpp:39-71]()
  - `nt_retrieve_file_path` - Retrieves a file path from a handle [utils/path_converter.cpp:73-93]()

Sources: [utils/path_converter.cpp:39-191]()

## Thread Safety

PE-sieve implements thread safety in its utility functions through mutex mechanisms:

```mermaid
flowchart TD
    A["Thread Safety Mechanisms"] --> B["Mutex Implementation"]
    B --> C["g_HardcodedPatternsMutex"]
    B --> D["mainMatcherMutex"]
    
    C --> E["Protects HardcodedPatterns"]
    D --> F["Protects mainMatcher"]
    
    G["init_32_patterns()"] --> C
    H["init_64_patterns()"] --> C
    I["PatternMatcher methods"] --> D
```

The utility functions use mutex mechanisms to ensure thread safety:

- `g_HardcodedPatternsMutex` - Protects access to `HardcodedPatterns` set [utils/artefacts_util.cpp:24]()
- `mainMatcherMutex` - Used in `PatternMatcher` class to protect access to pattern matching data [utils/artefacts_util.h:56]()
- The `MutexLocker` class is used for RAII-style mutex locking:
  - Used in `init_32_patterns` and `init_64_patterns` [utils/artefacts_util.cpp:28](), [utils/artefacts_util.cpp:47]()
  - Used in `PatternMatcher` methods to protect access to shared data [utils/artefacts_util.cpp:153](), [utils/artefacts_util.cpp:172](), [utils/artefacts_util.cpp:196]()

Sources: [utils/artefacts_util.cpp:23-24](), [utils/artefacts_util.cpp:28](), [utils/artefacts_util.cpp:47](), [utils/artefacts_util.cpp:153](), [utils/artefacts_util.cpp:172](), [utils/artefacts_util.cpp:196](), [utils/artefacts_util.h:56]()

## Integration with Overall Architecture

The utility functions are foundational components in PE-sieve's architecture, supporting various scanner modules and core functionality:

```mermaid
flowchart TD
    A["PE-sieve Architecture"] --> B["Scanner System"]
    A --> C["Utility Functions"]
    
    C --> D["Memory Analysis"]
    C --> E["Path Conversion"]
    
    D --> F["Pattern Finding"]
    D --> G["Code Detection"]
    D --> H["Memory Permission Analysis"]
    
    E --> I["Path Normalization"]
    E --> J["Path Manipulation"]
    
    B --> K["WorkingSetScanner"]
    B --> L["ArtefactScanner"]
    B --> M["CodeScanner"]
    
    K --> D
    L --> D
    M --> D
    
    N["Results Processing"] --> E
```

The utility functions are used extensively throughout PE-sieve:

1. **Memory Analysis Utilities**
   - Used by the [Scanner System](#3) for analyzing process memory
   - `WorkingSetScanner` uses `is_executable` to identify executable memory regions
   - `ArtefactScanner` uses pattern matching to identify PE file artefacts
   - `CodeScanner` uses code detection to analyze code regions

2. **Path Conversion Utilities**
   - Used for normalizing file paths in reports and module loading
   - Enables proper identification of loaded modules by converting different path formats
   - Supports the [Reporting System](#5) by providing consistent path representations

The utility functions provide a foundation that allows the higher-level components to focus on their specific tasks without reimplementing common functionality.

Sources: Based on overall architecture analysis

---

# Page: Path Conversion

# Path Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/path_converter.cpp](utils/path_converter.cpp)
- [utils/path_converter.h](utils/path_converter.h)

</details>



## Purpose and Scope

The Path Conversion system provides utilities for normalizing and converting between different Windows path formats used throughout PE-sieve. This system handles the complexities of Windows path representation, including device paths, WoW64 redirection, and various internal Windows path formats that need to be converted to user-friendly Win32 paths for reporting and file operations.

This documentation covers path normalization utilities only. For information about file system scanning operations, see [Working Set Enumeration](#4.2). For module file handling, see [Module Data Management](#4.1).

## Overview

Windows uses multiple internal path formats that applications encounter when analyzing processes and modules. The Path Conversion system in PE-sieve standardizes these paths for consistent processing and user-readable output.

### Path Format Types Handled

| Path Type | Example | Purpose |
|-----------|---------|---------|
| Device Path | `\Device\HarddiskVolume2\Windows\System32\kernel32.dll` | Internal Windows device reference |
| System Root Path | `\SystemRoot\System32\kernel32.dll` | Windows system directory reference |
| Long Path | `\\?\C:\Very\Long\Path\That\Exceeds\MAX_PATH\file.dll` | Extended length path support |
| Relative Path | `.\subfolder\module.dll` | Current directory relative |
| Win32 Path | `C:\Windows\System32\kernel32.dll` | Standard user-visible format |

### Path Conversion Pipeline

```mermaid
graph TD
    INPUT["Input Path<br/>(Various Formats)"]
    
    DEVICE_CHECK{"Is Device Path?"}
    DEVICE_CONVERT["device_path_to_win32_path()"]
    
    WIN32_CHECK{"Is Win32 Format?"}
    WIN32_CONVERT["convert_to_win32_path()"]
    
    RELATIVE_CHECK{"Is Relative?"}
    RELATIVE_CONVERT["relative_to_absolute_path()"]
    
    NORMALIZE["Path Normalization<br/>• Replace separators<br/>• Strip long path prefix<br/>• Canonicalize"]
    
    EXPAND["expand_path()"]
    OUTPUT["Normalized Win32 Path"]
    
    INPUT --> EXPAND
    EXPAND --> DEVICE_CHECK
    DEVICE_CHECK -->|Yes| DEVICE_CONVERT
    DEVICE_CHECK -->|No| WIN32_CHECK
    WIN32_CHECK -->|No| WIN32_CONVERT
    WIN32_CHECK -->|Yes| RELATIVE_CHECK
    WIN32_CONVERT --> RELATIVE_CHECK
    DEVICE_CONVERT --> RELATIVE_CHECK
    RELATIVE_CHECK -->|Yes| RELATIVE_CONVERT
    RELATIVE_CHECK -->|No| NORMALIZE
    RELATIVE_CONVERT --> NORMALIZE
    NORMALIZE --> OUTPUT
```

*Sources: [utils/path_converter.cpp:252-272](), [utils/path_converter.h:18]()*

## Core Conversion Functions

The path conversion system is implemented through several specialized functions in the `pesieve::util` namespace.

### Main Entry Point

The `expand_path()` function serves as the primary interface for path normalization:

```mermaid
graph LR
    EXPAND["expand_path()"]
    DEVICE_NORM["device_path_to_win32_path()"]
    DEVICE_CHECK["is_device_path()"]
    REL_ABS["relative_to_absolute_path()"]
    LONG_PATH["GetLongPathNameA()"]
    STRIP["strip_prefix()"]
    
    EXPAND --> DEVICE_NORM
    EXPAND --> DEVICE_CHECK
    EXPAND --> REL_ABS
    EXPAND --> LONG_PATH
    EXPAND --> STRIP
    
    DEVICE_NORM --> REMAP["remap_to_drive_letter()"]
    REL_ABS --> CANON["PathCanonicalizeA()"]
```

*Sources: [utils/path_converter.cpp:252-272]()*

### Device Path Resolution

Device paths are resolved through a mapping process that queries the Windows drive letter mappings:

```mermaid
graph TD
    DEVICE_PATH["\\Device\\HarddiskVolume2\\..."]
    GET_DRIVES["GetLogicalDrives()"]
    ITERATE["Iterate Drive Letters<br/>A: through Z:"]
    QUERY["QueryDosDeviceA()"]
    MATCH["Path Prefix Match"]
    REPLACE["Replace Device Path<br/>with Drive Letter"]
    WIN32_PATH["C:\\..."]
    
    DEVICE_PATH --> GET_DRIVES
    GET_DRIVES --> ITERATE
    ITERATE --> QUERY
    QUERY --> MATCH
    MATCH -->|Found| REPLACE
    MATCH -->|Not Found| ITERATE
    REPLACE --> WIN32_PATH
```

*Sources: [utils/path_converter.cpp:128-171](), [utils/path_converter.cpp:228-238]()*

## WoW64 Path Handling

The system provides specialized handling for WoW64 path redirection, which is critical for analyzing 32-bit processes on 64-bit Windows systems.

### System Path Initialization

Global system paths are initialized once and cached for performance:

| Global Variable | Purpose | Initialization |
|----------------|---------|----------------|
| `g_System32Path` | 64-bit system directory | `%SystemRoot%\system32` |
| `g_Syswow64Path` | 32-bit system directory | `%SystemRoot%\SysWoW64` |

### WoW64 Conversion Process

```mermaid
graph LR
    INPUT_PATH["C:\\Windows\\System32\\module.dll"]
    INIT_PATHS["init_syspaths()"]
    CHECK_SUBPATH["get_subpath_ptr()"]
    REPLACE_PATH["Replace System32<br/>with SysWoW64"]
    OUTPUT_PATH["C:\\Windows\\SysWoW64\\module.dll"]
    
    INPUT_PATH --> INIT_PATHS
    INIT_PATHS --> CHECK_SUBPATH
    CHECK_SUBPATH -->|Match| REPLACE_PATH
    CHECK_SUBPATH -->|No Match| FAIL["Return false"]
    REPLACE_PATH --> OUTPUT_PATH
```

*Sources: [utils/path_converter.cpp:195-204](), [utils/path_converter.cpp:27-37]()*

## Device Path Resolution Details

The device path resolution system handles the complex mapping between Windows internal device paths and user-visible drive letters.

### Drive Letter Mapping Algorithm

```mermaid
graph TD
    START["device_path_to_win32_path()"]
    GET_MASK["GetLogicalDrives()<br/>Returns bitmask"]
    LOOP_START["For each bit in mask"]
    CALC_LETTER["Calculate drive letter<br/>'A' + bit_position"]
    QUERY_DOS["QueryDosDeviceA()<br/>Get device mappings"]
    TOKENIZE["strtok_s() with ';'<br/>Parse multiple mappings"]
    COMPARE["Compare input path<br/>with device mapping"]
    MATCH_FOUND{"Path starts with<br/>device mapping?"}
    REPLACE["Substring replacement<br/>Device path → Drive letter"]
    NEXT_TOKEN["Next token"]
    NEXT_DRIVE["Next drive letter"]
    RETURN_ORIGINAL["Return original path"]
    SUCCESS["Return converted path"]
    
    START --> GET_MASK
    GET_MASK --> LOOP_START
    LOOP_START --> CALC_LETTER
    CALC_LETTER --> QUERY_DOS
    QUERY_DOS --> TOKENIZE
    TOKENIZE --> COMPARE
    COMPARE --> MATCH_FOUND
    MATCH_FOUND -->|Yes| REPLACE
    MATCH_FOUND -->|No| NEXT_TOKEN
    REPLACE --> SUCCESS
    NEXT_TOKEN -->|More tokens| COMPARE
    NEXT_TOKEN -->|No more tokens| NEXT_DRIVE
    NEXT_DRIVE -->|More drives| CALC_LETTER
    NEXT_DRIVE -->|No more drives| RETURN_ORIGINAL
```

*Sources: [utils/path_converter.cpp:128-171]()*

### Native API File Operations

For paths that cannot be resolved through standard Win32 APIs, the system uses NT native APIs:

```mermaid
graph LR
    NT_CREATE["nt_create_file()"]
    UNICODE_STR["RtlInitUnicodeString()"]
    OBJ_ATTRS["InitializeObjectAttributes()"]
    NT_CREATE_FILE["NtCreateFile()"]
    NT_QUERY["nt_retrieve_file_path()"]
    QUERY_INFO["ZwQueryInformationFile()"]
    CONVERT_UTF8["wstring_convert<br/>UTF-16 to UTF-8"]
    ADD_DRIVE["Prepend system drive"]
    
    NT_CREATE --> UNICODE_STR
    UNICODE_STR --> OBJ_ATTRS
    OBJ_ATTRS --> NT_CREATE_FILE
    NT_CREATE_FILE --> NT_QUERY
    NT_QUERY --> QUERY_INFO
    QUERY_INFO --> CONVERT_UTF8
    CONVERT_UTF8 --> ADD_DRIVE
```

*Sources: [utils/path_converter.cpp:39-71](), [utils/path_converter.cpp:73-93]()*

## Path Validation and Classification

The system includes several utility functions for path classification and validation:

### Path Type Detection

```mermaid
graph TD
    PATH_INPUT["Input Path"]
    
    REL_CHECK["is_relative()"]
    DISK_REL_CHECK["is_disk_relative()"]
    DEVICE_CHECK["is_device_path()"]
    
    PATH_INPUT --> REL_CHECK
    PATH_INPUT --> DISK_REL_CHECK  
    PATH_INPUT --> DEVICE_CHECK
    
    REL_CHECK -->|"Length < 2"| RELATIVE["Relative Path"]
    REL_CHECK -->|"path[1] == ':'"| ABSOLUTE["Absolute Path"]
    REL_CHECK -->|"Starts with '\\\\'"| UNC["UNC Path"]
    
    DISK_REL_CHECK -->|"[A-Za-z]:"| DRIVE_LETTER["Drive Letter Path"]
    
    DEVICE_CHECK -->|"Starts with '\\Device\\'"| DEVICE_PATH["Device Path"]
```

*Sources: [utils/path_converter.cpp:95-109](), [utils/path_converter.cpp:111-126](), [utils/path_converter.cpp:240-250]()*

## Integration with PE-sieve Components

The Path Conversion system is used throughout PE-sieve for consistent path handling:

### Usage Patterns

| Component | Usage | Function Called |
|-----------|-------|-----------------|
| Module Scanning | Normalize module paths for comparison | `expand_path()` |
| Report Generation | Convert paths for user display | `device_path_to_win32_path()` |
| File Dumping | Ensure valid file paths | `expand_path()` |
| WoW64 Analysis | Handle 32-bit process paths | `convert_to_wow64_path()` |

### Constants and Configuration

The system uses several important constants defined in the implementation:

- `LONG_PATH_PREFIX`: `"\\\\?\\"` - Windows long path prefix
- `GLOBALROOT_NAME`: `"GLOBALROOT"` - Global namespace identifier  
- `MAX_PATH`: Standard Windows path length limit

*Sources: [utils/path_converter.cpp:18-19](), [utils/path_converter.cpp:21-22]()*

---

# Page: Module Caching

# Module Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/module_cache.cpp](scanners/module_cache.cpp)
- [scanners/module_cache.h](scanners/module_cache.h)
- [utils/custom_mutex.h](utils/custom_mutex.h)

</details>



This document covers the module caching system implemented in PE-sieve for performance optimization. The cache reduces redundant file I/O operations by storing frequently accessed PE modules in memory and providing fast retrieval for subsequent requests.

The module cache is primarily used by scanners that need to repeatedly load the same PE files from disk for comparison with in-memory versions. For information about how scanners use cached modules during analysis, see [Scanner System](#3).

## Architecture Overview

The module caching system consists of two main components: the `CachedModule` storage structure and the `ModulesCache` management class. The system implements a least-recently-used (LRU) eviction policy with intelligent memory monitoring.

```mermaid
graph TB
    subgraph "ModulesCache Class"
        LoadCached["loadCached()"]
        GetMapped["getMappedCached()"]
        PrepareSpace["prepareCacheSpace()"]
        DeleteLRU["_deleteLeastRecent()"]
        IsAvailable["isCacheAvailable()"]
    end
    
    subgraph "Storage Maps"
        CachedModules["cachedModules<br/>map<string, CachedModule*>"]
        UsageCounter["usageBeforeCounter<br/>map<string, size_t>"]
    end
    
    subgraph "CachedModule Structure"
        ModuleData["moduleData<br/>BYTE*"]
        ModuleSize["moduleSize<br/>size_t"]
        LastUsage["lastUsage<br/>DWORD"]
        MapFromCached["mapFromCached()"]
    end
    
    subgraph "Thread Safety"
        CacheMutex["cacheMutex<br/>util::Mutex"]
        MutexLocker["util::MutexLocker"]
    end
    
    LoadCached --> GetMapped
    LoadCached --> UsageCounter
    LoadCached --> PrepareSpace
    GetMapped --> CachedModules
    GetMapped --> LastUsage
    PrepareSpace --> DeleteLRU
    PrepareSpace --> IsAvailable
    DeleteLRU --> CachedModules
    
    CachedModules --> ModuleData
    CachedModules --> ModuleSize
    CachedModules --> LastUsage
    
    LoadCached --> CacheMutex
    GetMapped --> MutexLocker
    PrepareSpace --> MutexLocker
```

Sources: [scanners/module_cache.h:8-169](), [scanners/module_cache.cpp:1-112](), [utils/custom_mutex.h:1-54]()

## Cache Entry Structure

Each cached module is represented by a `CachedModule` object that stores the raw PE data along with usage metadata.

| Field | Type | Purpose |
|-------|------|---------|
| `moduleData` | `BYTE*` | Raw PE file data allocated with `peconv::alloc_unaligned()` |
| `moduleSize` | `size_t` | Size of the cached module data in bytes |
| `lastUsage` | `DWORD` | Timestamp from `GetTickCount()` when module was last accessed |

The `CachedModule` constructor creates a deep copy of the module data to ensure the cache remains valid even if the original data is freed. The `mapFromCached()` method converts the raw cached data into a properly mapped PE module using `peconv::load_pe_module()`.

Sources: [scanners/module_cache.h:10-49]()

## Caching Strategy

The cache implements a usage-based admission policy with a minimum usage threshold defined by `MinUsageCntr` (set to 2). Modules are only added to the cache after they have been requested at least this many times, preventing one-time requests from polluting the cache.

```mermaid
flowchart TD
    Request["Module Request<br/>loadCached(szModName)"]
    CheckCache["Check cachedModules<br/>getMappedCached()"]
    Found{"Module in Cache?"}
    UpdateUsage["Update lastUsage<br/>GetTickCount()"]
    ReturnCached["Return Mapped Module"]
    
    LoadFile["Load from Disk<br/>peconv::load_file()"]
    CheckCounter["Check usageBeforeCounter"]
    IncrementCounter["Increment Usage Counter"]
    CheckThreshold{"Counter >= MinUsageCntr?"}
    CheckMemory["Check Memory<br/>isCacheAvailable()"]
    MemoryOK{"Memory Available?"}
    
    CreateCached["new CachedModule()"]
    AddToCache["Add to cachedModules"]
    PrepareSpace["prepareCacheSpace()"]
    MapModule["peconv::load_pe_module()"]
    ReturnMapped["Return Mapped Module"]
    
    Request --> CheckCache
    CheckCache --> Found
    Found -->|Yes| UpdateUsage
    UpdateUsage --> ReturnCached
    
    Found -->|No| LoadFile
    LoadFile --> CheckCounter
    CheckCounter --> IncrementCounter
    IncrementCounter --> CheckThreshold
    CheckThreshold -->|Yes| CheckMemory
    CheckMemory --> MemoryOK
    MemoryOK -->|Yes| CreateCached
    CreateCached --> AddToCache
    
    CheckThreshold -->|No| MapModule
    MemoryOK -->|No| MapModule
    AddToCache --> PrepareSpace
    PrepareSpace --> MapModule
    MapModule --> ReturnMapped
```

Sources: [scanners/module_cache.cpp:4-50](), [scanners/module_cache.h:56]()

## Memory Management

The cache implements sophisticated memory monitoring to prevent excessive memory consumption. The `isCacheAvailable()` method evaluates multiple memory metrics before allowing new cache entries:

### Memory Assessment Criteria

The system checks several conditions to determine if caching is appropriate:

1. **Working Set Limits**: Uses `GetProcessWorkingSetSizeEx()` to check if hard working set limits are disabled
2. **Global Memory Status**: Evaluates available virtual memory and overall memory load via `GlobalMemoryStatusEx()`
3. **Process Memory Counters**: Monitors current and peak working set sizes using `GetProcessMemoryInfo()`

### Eviction Policy

When memory becomes constrained, the `_deleteLeastRecent()` method removes the cache entry with the oldest `lastUsage` timestamp. The eviction process:

1. Iterates through all cached modules to find the least recently used
2. Resets the usage counter for the evicted module to 0
3. Deallocates the `CachedModule` object and removes it from the cache map
4. Continues until sufficient memory is available

Sources: [scanners/module_cache.cpp:52-111](), [scanners/module_cache.h:90-137]()

## Thread Safety

The cache implements thread-safe operations using a custom mutex implementation. All cache operations that modify shared state are protected by `util::MutexLocker` RAII guards.

### Protected Operations

- Cache lookups in `getMappedCached()`
- Usage counter updates in `loadCached()`
- Cache space preparation in `prepareCacheSpace()`
- Cache deletion in `deleteCache()`

The `util::Mutex` class wraps Windows Critical Sections, while `util::MutexLocker` provides automatic lock/unlock semantics.

Sources: [scanners/module_cache.h:75-76](), [scanners/module_cache.h:92](), [scanners/module_cache.h:141](), [utils/custom_mutex.h:8-50]()

## Usage Integration

The module cache is designed to be a drop-in replacement for direct file loading operations. Instead of calling `peconv::load_file()` directly, scanners use `ModulesCache::loadCached()` which handles both cache retrieval and population transparently.

### Typical Usage Pattern

```mermaid
sequenceDiagram
    participant Scanner
    participant ModulesCache
    participant FileSystem
    participant PEConv
    
    Scanner->>ModulesCache: loadCached(moduleName)
    ModulesCache->>ModulesCache: getMappedCached()
    
    alt Module in Cache
        ModulesCache->>ModulesCache: Update lastUsage
        ModulesCache->>PEConv: mapFromCached()
        PEConv-->>ModulesCache: Mapped PE
        ModulesCache-->>Scanner: Cached Module
    else Module Not Cached
        ModulesCache->>FileSystem: peconv::load_file()
        FileSystem-->>ModulesCache: Raw PE Data
        ModulesCache->>ModulesCache: Check usage counter
        ModulesCache->>ModulesCache: Evaluate memory availability
        
        alt Should Cache
            ModulesCache->>ModulesCache: new CachedModule()
            ModulesCache->>ModulesCache: Add to cachedModules
            ModulesCache->>ModulesCache: prepareCacheSpace()
        end
        
        ModulesCache->>PEConv: load_pe_module()
        PEConv-->>ModulesCache: Mapped PE
        ModulesCache-->>Scanner: Fresh Module
    end
```

The cache transparently handles the complexity of memory management, usage tracking, and eviction while providing a simple interface that mimics direct file loading.

Sources: [scanners/module_cache.cpp:4-50]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dll_main.cpp](dll_main.cpp)
- [include/pe_sieve_api.h](include/pe_sieve_api.h)
- [include/pe_sieve_return_codes.h](include/pe_sieve_return_codes.h)
- [main.def](main.def)
- [pe_sieve.h](pe_sieve.h)
- [pe_sieve_api.cpp](pe_sieve_api.cpp)
- [pe_sieve_report.h](pe_sieve_report.h)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the PE-sieve API, which enables developers to integrate PE-sieve's malware detection capabilities into their own applications. The API allows programmatic access to all PE-sieve scanning functionality without requiring command-line interaction.

For information about using PE-sieve from the command line, see [Command Line Usage](#10).

## API Overview

PE-sieve provides two API layers: a C-style DLL API for maximum compatibility and an internal C++ API for static linking scenarios.

### DLL API Architecture

```mermaid
flowchart TD
    Client["Client Application"] -->|"PESieve_scan()"| CAPI["C API Layer"]
    Client -->|"PESieve_scan_ex()"| CAPI
    CAPI -->|"pesieve::scan_and_dump()"| CPP_API["C++ API Layer"]
    CPP_API -->|"ReportEx*"| CAPI
    CAPI -->|"PEsieve_report"| Client
    
    subgraph "pe-sieve.dll"
        CAPI
        CPP_API
        PS["ProcessScanner"]
        Dumper["ResultsDumper"]
    end
    
    CPP_API --> PS
    PS --> Dumper
    Dumper --> CPP_API
```

### API Function Mapping

| C API Function | Internal C++ Function | Purpose |
|----------------|----------------------|---------|
| `PESieve_scan()` | `pesieve::scan_and_dump()` | Basic scan with summary report |
| `PESieve_scan_ex()` | `pesieve::scan_and_dump()` + `report_to_json()` | Extended scan with JSON output |
| `PESieve_help()` | `pesieve::info()` | Display version and help information |

Sources: [include/pe_sieve_api.h:1-52](), [pe_sieve_api.cpp:1-82](), [pe_sieve.h:19-32]()

## Library Integration

### Header Files

To use the PE-sieve API in your C/C++ project, include the main API header file:

```cpp
#include <pe_sieve_api.h>
```

### Linking

Link your application with the PE-sieve import library (`pe-sieve.lib`) or dynamically load the DLL (`pe-sieve.dll`) at runtime.

### DLL Exports

```mermaid
classDiagram
    class "PE-sieve DLL" {
        PESieve_version
        PESieve_help()
        PESieve_scan()
        PESieve_scan_ex()
    }
```

Sources: [main.def:1-6](), [include/pe_sieve_api.h:28-48]()

## API Data Types

### PEsieve_params (t_params)

This structure defines the parameters for a PE-sieve scan:

| Parameter | Type | Description |
|-----------|------|-------------|
| pid | DWORD | Process ID to scan |
| modules_filter | DWORD | Filter defining which modules to scan |
| imprec_mode | DWORD | Import reconstruction mode |
| out_filter | DWORD | Filter defining what to include in the output |
| quiet | BYTE | Suppress non-critical output |
| json_output | BYTE | Generate JSON output |
| minidump | BYTE | Create a minidump of the process |
| shellcode | BYTE | Detect shellcode |
| data | BYTE | Scan non-executable pages |
| dot_net_policy | DWORD | .NET handling policy |
| iat | BYTE | Scan for IAT hooks |
| threads | BYTE | If enabled, detect hooks in threads' start address and in return addresses on the stack |
| hooks | BYTE | Detect inline hooks |
| obfuscated | BYTE | If enabled, the scan attempts to unpack obfuscated PEs |
| reflection | BYTE | Create a process reflection rather than scanning directly |
| reflexive_scan | BYTE | If enabled, scan also the PE-sieve process (avoid infinite recursion) |
| no_chips | BYTE | Don't scan files with digital signatures |
| dump_mode | DWORD | Mode for dumping detected modules |
| results_filter | DWORD | Filter for results |
| json_lvl | DWORD | Details level of the JSON output |

Sources: [include/pe_sieve_api.h:35-42]()

### PEsieve_report (t_report)

This structure contains the scan results summary:

| Field | Type | Description |
|-------|------|-------------|
| pid | DWORD | Process ID that was scanned |
| is_managed | BOOL | If TRUE, the process is a .NET process |
| is_64bit | BOOL | If TRUE, the process is 64-bit |
| hdr_mod | DWORD | Count of modules with modified headers |
| implanted | DWORD | Count of implanted PE modules |
| detached | DWORD | Count of detected shellcode modules |
| hooked | DWORD | Count of modules with detected hooks |
| iat_hooked | DWORD | Count of modules with IAT hooks |
| unreachable | DWORD | Count of unreachable files |
| suspicious | DWORD | Count of suspicious (but not detected as malicious) modules |
| replaced | DWORD | Count of replaced modules |
| hdr_deprecated | DWORD | Count of modules with deprecated fields |
| other | DWORD | Count of other suspicious elements |
| skipped | DWORD | Count of modules that were skipped during the scan |
| errors | DWORD | Count of errors that occurred during the scan |

Sources: [include/pe_sieve_api.h:35-42]()

### PEsieve_rtype (t_report_type)

Enum defining the report type format:

| Value | Description |
|-------|-------------|
| REPORT_NONE | No additional report |
| REPORT_SUSPICIOUS | Report only suspicious findings |
| REPORT_SCANNED | Report all scanned modules |
| REPORT_ALL | Report everything, including system information |

Sources: [include/pe_sieve_api.h:35-42]()

## API Functions

### PESieve_version

```cpp
extern const DWORD PESIEVE_API PESieve_version;
```

A constant DWORD containing the PE-sieve version in DWORD form. Version components are packed as:

```
MAKELONG(MAKEWORD(PESIEVE_PATCH_VERSION, PESIEVE_MICRO_VERSION), 
         MAKEWORD(PESIEVE_MINOR_VERSION, PESIEVE_MAJOR_VERSION))
```

Sources: [include/pe_sieve_api.h:29](), [pe_sieve_api.cpp:82]()

### PESieve_help

```cpp
void PESIEVE_API_FUNC PESieve_help(void);
```

Displays a MessageBox with information about PE-sieve. This function prints the information to standard output and then displays it in a MessageBox.

Sources: [include/pe_sieve_api.h:32](), [pe_sieve_api.cpp:74-80]()

### PESieve_scan

```cpp
PEsieve_report PESIEVE_API_FUNC PESieve_scan(IN const PEsieve_params &args);
```

Performs a PE-sieve scan using the provided parameters and returns a scan report summary.

**Parameters:**
- `args`: A structure of type `PEsieve_params` containing the scan configuration.

**Returns:**
- A structure of type `PEsieve_report` containing the scan summary.

Sources: [include/pe_sieve_api.h:45](), [pe_sieve_api.cpp:69-72]()

### PESieve_scan_ex

```cpp
PEsieve_report PESIEVE_API_FUNC PESieve_scan_ex(
    IN const PEsieve_params &args, 
    IN const PEsieve_rtype rtype, 
    OUT char* json_buf, 
    IN size_t json_buf_size, 
    OUT size_t *buf_needed_size
);
```

Extended version of `PESieve_scan` that can also generate a detailed JSON report.

**Parameters:**
- `args`: A structure of type `PEsieve_params` containing the scan configuration.
- `rtype`: The report type, determining what data to include in the JSON report.
- `json_buf`: A buffer to store the JSON report (can be NULL if no JSON report is needed).
- `json_buf_size`: The size of the buffer provided for the JSON report.
- `buf_needed_size`: A pointer to a variable that will receive the actual size needed for the complete JSON report.

**Returns:**
- A structure of type `PEsieve_report` containing the scan summary.

**Implementation Details:**
The function performs input validation using `IsBadReadPtr()` and `IsBadWritePtr()`, calls the internal `pesieve::scan_and_dump()` function, and optionally formats the results as JSON using the `print_report()` helper function.

Sources: [include/pe_sieve_api.h:48](), [pe_sieve_api.cpp:30-67]()

## Internal C++ API

For applications that can link statically with PE-sieve, the internal C++ API provides direct access to the scanning engine without DLL overhead.

### Core Function: pesieve::scan_and_dump

```cpp
namespace pesieve {
    ReportEx* scan_and_dump(IN const pesieve::t_params args);
    std::string info();
}
```

This function is the core entry point that both the DLL API and command-line executable use internally. It returns a `ReportEx*` pointer containing detailed scan and dump results.

### Internal Scanning Process

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant PESieve_scan_ex as "PESieve_scan_ex()"
    participant scan_and_dump as "pesieve::scan_and_dump()"
    participant ProcessScanner as "ProcessScanner"
    participant Reporter as "print_report()"
    
    Client->>PESieve_scan_ex: "Call with t_params"
    PESieve_scan_ex->>PESieve_scan_ex: "IsBadReadPtr() validation"
    PESieve_scan_ex->>scan_and_dump: "Forward t_params"
    scan_and_dump->>ProcessScanner: "Initialize with args"
    ProcessScanner->>ProcessScanner: "Scan modules/working set/IATs/threads"
    ProcessScanner->>scan_and_dump: "Return ReportEx*"
    
    alt JSON report requested
        scan_and_dump->>Reporter: "report_to_json()"
        Reporter->>PESieve_scan_ex: "Return formatted JSON"
    end
    
    scan_and_dump->>PESieve_scan_ex: "ReportEx* with results"
    PESieve_scan_ex->>PESieve_scan_ex: "generateSummary()"
    PESieve_scan_ex->>Client: "Return t_report summary"
```

### Static Linking Benefits

- **No DLL Dependencies**: Embed PE-sieve directly into your application
- **Full Type Access**: Use internal types like `ReportEx`, `ProcessScanReport` directly
- **Performance**: Eliminate DLL call overhead
- **Advanced Integration**: Access intermediate scan results and customize processing

Sources: [pe_sieve_api.cpp:30-67](), [pe_sieve.h:26-31](), [pe_sieve_report.h:29-46]()

## Error Handling

The PE-sieve API communicates errors through the report structure. If the scan fails, the `errors` field in the returned `PEsieve_report` structure will be set to a non-zero value.

Common error cases:
- Invalid process ID
- Insufficient access rights to the target process
- Memory allocation failures
- I/O errors when dumping modules

### Return Codes (for PE-sieve.exe)

When using the command-line executable, the following return codes are used:

| Code | Name | Description |
|------|------|-------------|
| -1 | PESIEVE_ERROR | The scan has failed |
| 0 | PESIEVE_INFO | PE-sieve was deployed in info mode (displaying help) |
| 1 | PESIEVE_NOT_DETECTED | Scan successful, no suspicious indicators detected |
| 2 | PESIEVE_DETECTED | Scan successful, suspicious indicators detected |

Sources: [include/pe_sieve_return_codes.h:1-14]()

## Report Structure Hierarchy

### Internal Report Structure (C++)

```mermaid
classDiagram
    class ReportEx {
        +ProcessScanReport* scan_report
        +ProcessDumpReport* dump_report
        +ErrorReport* error_report
        +~ReportEx()
    }
    
    class ProcessScanReport {
        +vector~ModuleScanReport*~ moduleReports
        +t_report generateSummary()
    }
    
    class ProcessDumpReport {
        +vector~ModuleDumpReport*~ dumpedModules
    }
    
    class ErrorReport {
        +DWORD pid
        +string message
        +ErrorReport(DWORD _pid, string &_message)
    }
    
    ReportEx *-- ProcessScanReport
    ReportEx *-- ProcessDumpReport
    ReportEx *-- ErrorReport
```

### API Report Conversion

The internal `ReportEx` structure is converted to the API-compatible `PEsieve_report` (which is a typedef for `t_report`) through the `generateSummary()` method:

```mermaid
flowchart LR
    ReportEx["ReportEx*<br/>(Internal)"] -->|"scan_report->generateSummary()"| t_report["t_report<br/>(API Compatible)"]
    t_report -->|"typedef"| PEsieve_report["PEsieve_report<br/>(Exported Type)"]
```

The conversion process extracts summary statistics from the detailed scan results and populates the standardized report structure returned to API consumers.

Sources: [pe_sieve_report.h:16-46](), [pe_sieve_api.cpp:44-46]()

## Usage Examples

### Basic Scan Example

```cpp
#include <windows.h>
#include <pe_sieve_api.h>
#include <stdio.h>

int main()
{
    // Initialize parameters with default values
    PEsieve_params params = { 0 };
    
    // Set the process ID to scan
    params.pid = 1234;  // Replace with the actual PID
    
    // Enable detection of hooks and shellcode
    params.hooks = 1;
    params.shellcode = 1;
    
    // Set dump mode to dump all suspicious modules
    params.dump_mode = 1;
    
    // Perform the scan
    PEsieve_report report = PESieve_scan(params);
    
    // Process the results
    if (report.errors > 0) {
        printf("Scan failed with %d errors\n", report.errors);
        return 1;
    }
    
    printf("Scan results for process %d:\n", report.pid);
    printf("- Hooked modules: %d\n", report.hooked);
    printf("- Shellcode modules: %d\n", report.detached);
    printf("- Replaced modules: %d\n", report.replaced);
    printf("- Total suspicious: %d\n", 
           report.hooked + report.implanted + report.detached + 
           report.replaced + report.hdr_mod);
    
    return 0;
}
```

### Extended Scan with JSON Report

```cpp
#include <windows.h>
#include <pe_sieve_api.h>
#include <stdio.h>

int main()
{
    // Initialize parameters
    PEsieve_params params = { 0 };
    params.pid = 1234;  // Replace with the actual PID
    params.json_output = 1;
    
    // First call to determine needed buffer size
    size_t json_size = 0;
    PEsieve_report report = PESieve_scan_ex(
        params, 
        REPORT_SUSPICIOUS,  // Report only suspicious findings
        NULL,               // No buffer yet
        0,                  // Buffer size is 0
        &json_size          // Will receive the needed size
    );
    
    if (report.errors > 0) {
        printf("Scan failed with %d errors\n", report.errors);
        return 1;
    }
    
    // Allocate buffer of proper size
    char* json_buffer = (char*)malloc(json_size + 1);
    if (!json_buffer) {
        printf("Memory allocation failed\n");
        return 1;
    }
    
    // Second call to get the actual JSON data
    report = PESieve_scan_ex(
        params,
        REPORT_SUSPICIOUS,
        json_buffer,
        json_size + 1,
        NULL
    );
    
    // Process the JSON report
    printf("JSON Report:\n%s\n", json_buffer);
    
    // Clean up
    free(json_buffer);
    
    return 0;
}
```

## Integration Best Practices

1. **Error Handling**: Always check the `errors` field in the returned report to verify the scan completed successfully.

2. **Buffer Management**: When using `PESieve_scan_ex` to obtain a JSON report:
   - First call with a NULL buffer to determine the required size
   - Allocate sufficient memory
   - Call again with the allocated buffer

3. **Process Access**: Ensure your application has sufficient privileges to access the target process. PE-sieve requires:
   - `PROCESS_VM_READ` - To read the process memory
   - `PROCESS_QUERY_INFORMATION` - To query process information

4. **Asynchronous Operation**: For GUI applications, consider running PE-sieve scans in a separate thread to avoid blocking the UI.

5. **Version Checking**: Before using the PE-sieve API, verify the version to ensure compatibility:
   ```cpp
   if ((PESieve_version & 0xFFFF0000) != (DESIRED_VERSION & 0xFFFF0000)) {
       // Version mismatch, handle accordingly
   }
   ```

Sources: [pe_sieve_api.cpp:30-67](), [include/pe_sieve_api.h:29-48]()

---

# Page: Command Line Usage

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [params.h](params.h)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)
- [pe_sieve.cpp](pe_sieve.cpp)

</details>



This document covers the command line interface of PE-sieve when built as an executable (`pe-sieve.exe`). It provides comprehensive documentation of all available parameters, their usage patterns, and configuration options for process scanning and output generation.

For information about the programmatic API interface, see [API Reference](#9). For details about the parameter parsing system implementation, see [Parameter System](#10.1).

## Overview

The PE-sieve command line tool provides a comprehensive interface for scanning Windows processes to detect various types of malware implants including process hollowing, reflective DLL injection, inline hooks, and shellcode injections. The tool accepts a process ID as the primary target and offers extensive configuration options for scan behavior, output filtering, and result formatting.

## Basic Syntax

```
pe-sieve.exe /pid <process_id> [options]
```

The only required parameter is the process ID (`/pid`). All other parameters are optional and modify the scanning behavior or output format.

## Parameter Categories

The command line parameters are organized into logical groups that control different aspects of the scanning process:

```mermaid
graph TB
    subgraph "Required"
        PID["/pid <process_id>"]
    end
    
    subgraph "Scanner Settings"
        QUIET["/quiet"]
        REFL["/refl"]
    end
    
    subgraph "Scan Exclusions"
        DNET["/dnet <policy>"]
        MIGNORE["/mignore <modules>"]
    end
    
    subgraph "Scan Options"
        DATA["/data <mode>"]
        IAT["/iat <mode>"]
        SHELLC["/shellc <mode>"]
        OBFUSC["/obfusc <mode>"]
        THREADS["/threads"]
        PATTERN["/pattern <file>"]
    end
    
    subgraph "Dump Options"
        MINIDMP["/minidmp"]
        IMP["/imp <mode>"]
        DMODE["/dmode <mode>"]
        REBASE["/rebase"]
    end
    
    subgraph "Output Options"
        DIR["/dir <path>"]
        JSON["/json"]
        JLVL["/jlvl <level>"]
        OFILTER["/ofilter <filter>"]
        REPORT["/report <filter>"]
    end
    
    PID --> QUIET
    PID --> REFL
    PID --> DNET
    PID --> MIGNORE
    PID --> DATA
    PID --> IAT
    PID --> SHELLC
    PID --> OBFUSC
    PID --> THREADS
    PID --> PATTERN
    PID --> MINIDMP
    PID --> IMP
    PID --> DMODE
    PID --> REBASE
    PID --> DIR
    PID --> JSON
    PID --> JLVL
    PID --> OFILTER
    PID --> REPORT
```

Sources: [params.h:12-35](), [params.h:216-248]()

### Required Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `/pid <process_id>` | Specifies the target process ID to scan | `/pid 1234` |

### Scanner Settings

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `/quiet` | Suppress console output during scan, show only summary | false | `/quiet` |
| `/refl` | Create process reflection before scanning (enables access to inaccessible pages) | false | `/refl` |

Sources: [params.h:111-112](), [params.h:161-165]()

### Scan Options

#### Shellcode Detection

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/shellc <mode>` | `N` (none), `P` (patterns), `S` (stats), `A` (patterns or stats), `B` (patterns and stats) | Configure shellcode detection method |

#### Data Scanning

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/data <mode>` | Various modes for scanning non-executable pages | Controls whether non-executable memory regions are scanned |

Available data scan modes:
- `PE_DATA_NO_SCAN`: Skip non-executable pages
- `PE_DATA_SCAN_DOTNET`: Scan non-executable pages in .NET processes only
- `PE_DATA_SCAN_NO_DEP`: Scan when DEP is disabled
- `PE_DATA_SCAN_ALWAYS`: Always scan non-executable pages
- `PE_DATA_SCAN_INACCESSIBLE`: Include inaccessible pages (requires reflection mode)
- `PE_DATA_SCAN_INACCESSIBLE_ONLY`: Scan only inaccessible pages

#### IAT Hook Detection

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/iat <mode>` | Hook detection filtering options | Controls Import Address Table hook scanning |

#### Additional Detection Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `/threads` | Enable thread callstack scanning for shellcode detection | `/threads` |
| `/obfusc <mode>` | Detect obfuscated/encrypted content | `/obfusc S` |
| `/pattern <file>` | Load custom shellcode patterns from SIG format file | `/pattern custom.sig` |

Sources: [params.h:131-143](), [params.h:145-159](), [params.h:189-198]()

### Output and Dump Options

#### Output Control

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/ofilter <filter>` | `OUT_FULL`, `OUT_NO_DUMPS`, `OUT_NO_DIR` | Control what files are written to disk |
| `/report <filter>` | `S` (suspicious), `SE` (suspicious+errors), `L` (all) | Control what results are included in reports |
| `/json` | - | Output results in JSON format instead of text |
| `/jlvl <level>` | Detail level for JSON output | Controls JSON verbosity |
| `/dir <path>` | Output directory path | Specify custom output directory |

#### Dump Configuration

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/dmode <mode>` | `A` (auto), `V` (virtual), `U` (unmapped), `R` (realigned) | PE dump format mode |
| `/imp <mode>` | Import reconstruction options | Control how Import Address Tables are rebuilt |
| `/rebase` | - | Rebase dumped modules to original base addresses |
| `/minidmp` | - | Create process minidump when suspicious content found |

Sources: [params.h:77-85](), [params.h:200-209](), [params.h:128-129]()

## Command Line Processing Flow

```mermaid
graph TD
    START["main()"] --> PARSE["PEsieveParams::parse()"]
    PARSE --> FILL["fillStruct(args)"]
    FILL --> CHECK_REFL["Check inaccessible scan mode"]
    CHECK_REFL --> AUTO_REFL["Auto-enable reflection if needed"]
    AUTO_REFL --> PRINT_INFO["Print scan configuration"]
    PRINT_INFO --> SCAN["pesieve::scan_and_dump(args)"]
    SCAN --> PRINT_REPORT["print_report()"]
    PRINT_REPORT --> CLEANUP["free_params()"]
    CLEANUP --> RETURN["Return exit code"]
    
    style PARSE fill:#e1f5fe
    style SCAN fill:#f3e5f5
    style PRINT_REPORT fill:#e8f5e8
```

Sources: [main.cpp:48-100](), [params.h:270-297]()

## Parameter Processing Implementation

The command line parsing is implemented using the paramkit library through the `PEsieveParams` class:

```mermaid
graph LR
    subgraph "Parameter Definition"
        PESIEVE_PARAMS["PEsieveParams"]
        INT_PARAM["IntParam"]
        ENUM_PARAM["EnumParam"] 
        BOOL_PARAM["BoolParam"]
        STRING_PARAM["StringParam"]
    end
    
    subgraph "Parsing Process"
        PARSE_METHOD["parse(argc, argv)"]
        FILL_STRUCT["fillStruct(t_params)"]
    end
    
    subgraph "Internal Structure"
        T_PARAMS["t_params"]
        PARAM_STRING["PARAM_STRING"]
    end
    
    PESIEVE_PARAMS --> INT_PARAM
    PESIEVE_PARAMS --> ENUM_PARAM
    PESIEVE_PARAMS --> BOOL_PARAM
    PESIEVE_PARAMS --> STRING_PARAM
    
    PARSE_METHOD --> FILL_STRUCT
    FILL_STRUCT --> T_PARAMS
    FILL_STRUCT --> PARAM_STRING
```

Sources: [params.h:58-320](), [main.cpp:53-63]()

## Common Usage Examples

### Basic Process Scan
```bash
pe-sieve.exe /pid 1234
```

### Comprehensive Malware Detection
```bash
pe-sieve.exe /pid 1234 /shellc A /threads /iat 3 /data 4 /refl
```

### Silent Scan with JSON Output
```bash
pe-sieve.exe /pid 1234 /quiet /json /dir C:\analysis
```

### Custom Pattern Detection
```bash
pe-sieve.exe /pid 1234 /shellc P /pattern custom_patterns.sig
```

### Memory Dump with Reconstruction
```bash
pe-sieve.exe /pid 1234 /dmode U /imp A /rebase /minidmp
```

## Automatic Configuration Logic

PE-sieve includes automatic configuration adjustments for certain parameter combinations:

```mermaid
graph TD
    CHECK_DATA["Check data scan mode"] --> IS_INACCESSIBLE{"Mode includes inaccessible pages?"}
    IS_INACCESSIBLE -->|Yes| CHECK_REFLECTION{"Reflection enabled?"}
    IS_INACCESSIBLE -->|No| CONTINUE["Continue normal flow"]
    CHECK_REFLECTION -->|No| AUTO_ENABLE["Auto-enable reflection mode"]
    CHECK_REFLECTION -->|Yes| CONTINUE
    AUTO_ENABLE --> WARN["Print warning message"]
    WARN --> CONTINUE
```

Sources: [main.cpp:65-73]()

## Return Codes

The executable returns specific exit codes to indicate scan results:

| Code | Constant | Description |
|------|----------|-------------|
| 0 | `PESIEVE_NOT_DETECTED` | No suspicious content found |
| 1 | `PESIEVE_DETECTED` | Suspicious content detected |
| 2 | `PESIEVE_ERROR` | Error occurred during scanning |
| 3 | `PESIEVE_INFO` | Information/help displayed |

Sources: [main.cpp:82-99]()

## Integration with Build System

The executable is built conditionally based on CMake configuration:

```mermaid
graph TD
    CMAKE_CONFIG["CMake Configuration"] --> CHECK_LIB_MODE{"Library mode?"}
    CHECK_LIB_MODE -->|PESIEVE_AS_DLL or PESIEVE_AS_STATIC_LIB| BUILD_LIB["Build as library"]
    CHECK_LIB_MODE -->|Neither| BUILD_EXE["Build as executable"]
    BUILD_EXE --> ADD_PARAMKIT["Link with paramkit"]
    BUILD_EXE --> ADD_MAIN["Include main.cpp"]
    BUILD_LIB --> SKIP_PARAMKIT["Skip paramkit dependency"]
```

Sources: [CMakeLists.txt:270-325]()

Sources: [main.cpp:1-101](), [params.h:58-320](), [pe_sieve.cpp:198-272](), [params_info/pe_sieve_params_info.cpp:1-240](), [CMakeLists.txt:270-325]()

---

# Page: Parameter System

# Parameter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [params.h](params.h)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)

</details>



## Purpose and Scope

The Parameter System in PE-sieve provides a structured framework for defining, parsing, and processing command-line arguments. It enables users to configure scan settings, control output formats, and customize detection behavior. This page documents the architecture and implementation of the parameter handling system in PE-sieve.

The Parameter System is responsible for:
- Defining available command-line parameters and their valid values
- Parsing user-provided command-line arguments
- Converting parameter values into internal configuration settings
- Organizing parameters into logical groups
- Providing help information and parameter descriptions

For information on how to use specific command-line options, see [Command Line Usage](#10).

## Parameter System Architecture

The PE-sieve Parameter System uses the [paramkit](https://github.com/hasherezade/paramkit) library for parameter handling, building upon it to create a specialized parameter management system for malware scanning operations.

```mermaid
classDiagram
    class Params {
        <<paramkit>>
        +addParam()
        +getParam()
        +parse()
    }
    
    class PEsieveParams {
        -parameters: map
        -paramGroups: vector
        +PEsieveParams(version)
        +fillStruct(t_params)
        +printBanner()
    }
    
    class ParamGroup {
        <<paramkit>>
        -name: string
        -params: vector
    }
    
    class Parameter {
        <<paramkit, abstract>>
        -id: string
        -required: bool
        +isSet(): bool
        +toString(): string
    }
    
    class IntParam
    class BoolParam
    class EnumParam
    class StringParam
    class StringListParam
    
    Params <|-- PEsieveParams
    Params *-- Parameter
    Params *-- ParamGroup
    Parameter <|-- IntParam
    Parameter <|-- BoolParam
    Parameter <|-- EnumParam
    Parameter <|-- StringParam
    Parameter <|-- StringListParam
    ParamGroup o-- Parameter
```

Sources: [params.h:58-320]()

### Core Components

1. **PEsieveParams** - The main class responsible for managing all PE-sieve parameters. It inherits from paramkit's `Params` class and customizes it for PE-sieve's specific needs.

2. **Parameter Types** - Several parameter types are used to handle different kinds of input:
   - `IntParam` - For numeric values (e.g., process ID)
   - `BoolParam` - For boolean flags (e.g., enable/disable features)
   - `EnumParam` - For parameters with predefined values (e.g., scan modes)
   - `StringParam` - For text input (e.g., directory paths)
   - `StringListParam` - For lists of strings (e.g., modules to ignore)

3. **Parameter Groups** - Parameters are organized into logical groups to improve organization and help documentation:
   - Scanner settings
   - Scan exclusions
   - Scan options
   - Dump options
   - Output options

## Parameter Workflow

The following diagram illustrates how parameters flow through the system from user input to execution:

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> Parse["PEsieveParams.parse()"]
    Parse --> Validate["Parameter Validation"]
    Validate -->|"Valid"| Fill["fillStruct(t_params)"]
    Validate -->|"Invalid"| Error["Display Help/Error"]
    Fill --> ScanEngine["PE-sieve Scanning Engine"]
    ScanEngine --> Results["Scan Results"]
```

Sources: [params.h:251-297]()

1. **Input** - User provides command-line arguments
2. **Parsing** - Arguments are parsed by the `PEsieveParams` class
3. **Validation** - Parameters are checked for validity (required parameters, value ranges, etc.)
4. **Conversion** - Valid parameters are converted to the internal `t_params` structure using the `fillStruct` method
5. **Execution** - The scan engine uses the parameter values to guide its behavior
6. **Output** - Results are formatted and presented according to output parameters

## Parameter Categories

PE-sieve organizes parameters into logical groups to make them easier to understand and document:

```mermaid
graph TD
    Params["PE-sieve Parameters"] --> ScanSettings["1. scanner settings"]
    Params --> ScanExclusions["2. scan exclusions"]
    Params --> ScanOptions["3. scan options"]
    Params --> DumpOptions["4. dump options"]
    Params --> OutputOptions["5. output options"]
    
    ScanSettings --> PARAM_QUIET["quiet"]
    ScanSettings --> PARAM_REFLECTION["refl"]
    
    ScanExclusions --> PARAM_DOTNET_POLICY["dnet"]
    ScanExclusions --> PARAM_MODULES_IGNORE["mignore"]
    
    ScanOptions --> PARAM_DATA["data"]
    ScanOptions --> PARAM_IAT["iat"]
    ScanOptions --> PARAM_SHELLCODE["shellc"]
    ScanOptions --> PARAM_OBFUSCATED["obfusc"]
    ScanOptions --> PARAM_THREADS["threads"]
    
    DumpOptions --> PARAM_MINIDUMP["minidmp"]
    DumpOptions --> PARAM_IMP_REC["imp"]
    DumpOptions --> PARAM_DUMP_MODE["dmode"]
    DumpOptions --> PARAM_REBASE["rebase"]
    
    OutputOptions --> PARAM_DIR["dir"]
    OutputOptions --> PARAM_JSON["json"]
    OutputOptions --> PARAM_JSON_LVL["jlvl"]
    OutputOptions --> PARAM_OUT_FILTER["ofilter"]
    OutputOptions --> PARAM_RESULTS_FILTER["report"]
```

Sources: [params.h:216-248]()

### Parameter Group Definitions

The parameter groups are defined in the `PEsieveParams` constructor:

- **Scanner Settings** (Group 1) - Basic scanner configuration options
  - `quiet` - Suppresses output during scanning
  - `refl` - Enables process reflection mode

- **Scan Exclusions** (Group 2) - Options to exclude certain elements from scanning
  - `dnet` - Policy for handling .NET processes
  - `mignore` - List of modules to ignore during scanning

- **Scan Options** (Group 3) - Options controlling what and how to scan
  - `data` - Controls scanning of non-executable memory
  - `iat` - IAT scanning mode
  - `shellc` - Shellcode detection mode
  - `obfusc` - Obfuscation detection mode
  - `threads` - Thread scanning mode

- **Dump Options** (Group 4) - Options controlling how detected items are dumped
  - `minidmp` - Creates a minidump of suspicious processes
  - `imp` - Import table reconstruction mode
  - `dmode` - PE dumping mode
  - `rebase` - Whether to rebase dumped modules

- **Output Options** (Group 5) - Options controlling output formatting and location
  - `dir` - Output directory
  - `json` - Enables JSON output
  - `jlvl` - JSON detail level
  - `ofilter` - Output filtering options
  - `report` - Results filtering options

## Parameter Definition and Registration

Parameters are defined and registered in the `PEsieveParams` constructor. Each parameter is created with its type, ID, and whether it's required. Additional information such as descriptions and valid values is also provided.

### EnumParam Examples

EnumParams represent parameters with predefined values. Each possible value is registered with a human-readable description.

For example, the import reconstruction mode parameter (`imp`):

```mermaid
graph TD
    EnumParam["imp parameter\n(EnumParam)"] --> None["PE_IMPREC_NONE\n'none: do not recover imports'"]
    EnumParam --> Auto["PE_IMPREC_AUTO\n'try to autodetect the most suitable mode'"]
    EnumParam --> Unerase["PE_IMPREC_UNERASE\n'unerase damaged ImportTable parts'"]
    EnumParam --> Rebuild0["PE_IMPREC_REBUILD0\n'build from scratch (restrictive)'"]
    EnumParam --> Rebuild1["PE_IMPREC_REBUILD1\n'build from scratch (moderate)'"]
    EnumParam --> Rebuild2["PE_IMPREC_REBUILD2\n'build from scratch (aggressive)'"]
```

Sources: [params.h:67-75](), [params_info/pe_sieve_params_info.cpp:76-113]()

### Parameter Documentation

Each parameter is documented with detailed descriptions provided through the `setInfo` method. For complex parameters, additional details are provided in a second descriptive string.

## Parameter Translations

The Parameter System includes a comprehensive set of translation functions that convert internal enum values to human-readable descriptions and short identifiers. These functions are used both for generating help text and for serializing parameter values.

The translation functions are defined in `pe_sieve_params_info.cpp` and declared in `pe_sieve_params_info.h`.

### Translation Function Types

1. **Mode/Enum Description Functions** - Convert internal enum values to descriptive strings
   - Example: `translate_dump_mode`, `translate_shellc_mode`

2. **ID Functions** - Convert internal enum values to short identifiers for compact representation
   - Example: `dump_mode_to_id`, `shellc_mode_mode_to_id`

Example of translation for dump modes:

| Internal Value | Short ID | Description |
|----------------|----------|-------------|
| PE_DUMP_AUTO | A | autodetect (default) |
| PE_DUMP_VIRTUAL | V | virtual (as is in the memory, no unmapping) |
| PE_DUMP_UNMAP | U | unmapped (converted to raw using sections' raw headers) |
| PE_DUMP_REALIGN | R | realigned raw (converted raw format to be the same as virtual) |

Sources: [params_info/pe_sieve_params_info.cpp:7-35]()

## Parameter Processing

The parameter processing flow involves several steps to convert user input into usable configuration:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant PEsieveParams
    participant Translation as "Translation Functions"
    participant ScanEngine as "PE-sieve Scan Engine"
    
    User->>CLI: Provide arguments
    CLI->>PEsieveParams: Parse arguments
    PEsieveParams->>PEsieveParams: Validate parameters
    PEsieveParams->>Translation: Translate parameter values
    PEsieveParams->>PEsieveParams: Fill t_params struct
    PEsieveParams->>ScanEngine: Pass t_params
    ScanEngine->>User: Output results based on parameters
```

Sources: [params.h:251-297]()

### Parameter Parsing Methods

The parameter parsing mechanism utilizes these key methods:

1. **Constructor** - Defines all available parameters and their properties
2. **`fillStringParam`** - Populates `PARAM_STRING` structures for string parameters
3. **`fillStruct`** - Copies parameter values into the `t_params` structure used by the scanning engine

The `copyVal` template function (from paramkit) is used for most parameter types, while string parameters require special handling via the `fillStringParam` method.

## Integration with the Scanning Engine

The Parameter System connects to the scanning engine through the `t_params` structure, which holds all configuration settings needed for the scan process. This structure is populated by the `fillStruct` method and then passed to the PE-sieve API.

Parameters directly influence scanning behavior such as:
- Which scanning modules are enabled
- How suspicious items are detected
- What is included in output reports
- How detected malware is dumped

The clean separation between parameter handling and scanning logic allows the parameter system to evolve independently of the core scanning functionality.

Sources: [params.h:270-297]()

## Banner Presentation

The Parameter System also includes functionality to display a banner with logo and version information. This is implemented in the `printBanner` method, which uses ANSI color codes to create an eye-catching display.

Sources: [params.h:299-318]()