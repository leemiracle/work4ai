<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 4 Memory Access System · fetched 2026-11-16 -->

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

