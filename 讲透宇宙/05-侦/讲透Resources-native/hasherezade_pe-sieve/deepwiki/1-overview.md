<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 1 Overview · fetched 2026-11-16 -->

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

