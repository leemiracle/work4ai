<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 6 Post-Processing · fetched 2026-11-16 -->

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

