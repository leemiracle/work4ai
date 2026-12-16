<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 3 Scanning System · fetched 2026-11-16 -->

# Scanning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cheat Engine/CEFuncProc.pas](Cheat Engine/CEFuncProc.pas)
- [Cheat Engine/LuaCaller.pas](Cheat Engine/LuaCaller.pas)
- [Cheat Engine/LuaHandler.pas](Cheat Engine/LuaHandler.pas)
- [Cheat Engine/MainUnit.lfm](Cheat Engine/MainUnit.lfm)
- [Cheat Engine/MainUnit.pas](Cheat Engine/MainUnit.pas)
- [Cheat Engine/MainUnit2.pas](Cheat Engine/MainUnit2.pas)
- [Cheat Engine/PointerscannerSettingsFrm.lfm](Cheat Engine/PointerscannerSettingsFrm.lfm)
- [Cheat Engine/PointerscannerSettingsFrm.pas](Cheat Engine/PointerscannerSettingsFrm.pas)
- [Cheat Engine/PointerscanresultReader.pas](Cheat Engine/PointerscanresultReader.pas)
- [Cheat Engine/bin/main.lua](Cheat Engine/bin/main.lua)
- [Cheat Engine/cheatengine.lpi](Cheat Engine/cheatengine.lpi)
- [Cheat Engine/cheatengine.lpr](Cheat Engine/cheatengine.lpr)
- [Cheat Engine/formsettingsunit.lfm](Cheat Engine/formsettingsunit.lfm)
- [Cheat Engine/formsettingsunit.lrt](Cheat Engine/formsettingsunit.lrt)
- [Cheat Engine/formsettingsunit.pas](Cheat Engine/formsettingsunit.pas)
- [Cheat Engine/frmRescanPointerUnit.lfm](Cheat Engine/frmRescanPointerUnit.lfm)
- [Cheat Engine/frmRescanPointerUnit.lrt](Cheat Engine/frmRescanPointerUnit.lrt)
- [Cheat Engine/frmRescanPointerUnit.pas](Cheat Engine/frmRescanPointerUnit.pas)
- [Cheat Engine/memscan.pas](Cheat Engine/memscan.pas)
- [Cheat Engine/pointerscancontroller.pas](Cheat Engine/pointerscancontroller.pas)
- [Cheat Engine/pointerscannerfrm.lfm](Cheat Engine/pointerscannerfrm.lfm)
- [Cheat Engine/pointerscannerfrm.pas](Cheat Engine/pointerscannerfrm.pas)
- [Cheat Engine/pointerscanworker.pas](Cheat Engine/pointerscanworker.pas)
- [Cheat Engine/pointervaluelist.pas](Cheat Engine/pointervaluelist.pas)

</details>



The Scanning System is Cheat Engine's core functionality for searching and analyzing target process memory. It provides both basic memory value scanning and advanced pointer chain discovery capabilities. The system encompasses memory scanning operations, pointer scanning, result management, and user interface integration.

For information about memory record management after scanning, see [Memory System](#2). For debugging and breakpoint functionality, see [Debugging System](#4).

## Architecture Overview

The scanning system is built around a multi-threaded architecture with separate controllers, worker threads, and result handlers. The system supports both immediate value scanning and complex pointer chain analysis.

### Core Scanning Architecture

```mermaid
graph TB
    UI["TMainForm UI Controls"] --> ScanController["TScanController"]
    ScanController --> MemScan["TMemScan"]
    ScanController --> ScanThreads["TScanner[]<br/>Worker Threads"]
    
    MemScan --> GroupData["TGroupData<br/>Scan Parameters"]
    MemScan --> ScanWriter["Tscanfilewriter<br/>Result Storage"]
    
    ScanThreads --> TargetMemory["Target Process Memory"]
    ScanThreads --> ResultBuffer["Result Buffers"]
    ScanWriter --> ScanFiles["Scan Result Files"]
    
    FoundList["Foundlist3<br/>TListView"] --> ResultDisplay["Result Display"]
    ScanFiles --> FoundList
    
    LuaEngine["Lua Integration"] --> ScanController
    LuaEngine --> CustomScans["Custom Lua Scans"]
```

**Core Scanning Components**
- `TMemScan`: Primary scanning coordinator class
- `TScanController`: Manages scanning workflow and threading
- `TScanner`: Individual worker threads performing memory reads
- `TGroupData`: Handles compound scan parameter processing
- `Tscanfilewriter`: Manages result file I/O operations

Sources: [Cheat Engine/memscan.pas:55-127](), [Cheat Engine/MainUnit.pas:290-577]()

### Pointer Scanning Architecture  

```mermaid
graph TB
    PSForm["TfrmPointerScanner"] --> PSController["TPointerscanController"]
    PSController --> PSWorkers["TPointerscanWorker[]<br/>Worker Threads"]
    PSController --> PointerMap["TPointerListHandler<br/>Memory Map"]
    
    PSWorkers --> PathQueue["TMainPathQueue<br/>Path Queue"]
    PSWorkers --> ResultWriter["Result File Writer"]
    
    PSController --> NetworkLayer["Network Distribution"]
    NetworkLayer --> RemoteNodes["Remote Scanner Nodes"]
    
    PSResultReader["TPointerscanresultReader"] --> PSResults["Pointer Results Display"]
    ResultWriter --> PSResultReader
    
    RescanSystem["TRescanWorker[]"] --> PSResultReader
    RescanSystem --> ValueVerification["Value Verification"]
```

**Pointer Scanning Components**
- `TPointerscanController`: Coordinates distributed pointer scanning
- `TPointerscanWorker`: Processes pointer path evaluation  
- `TPointerListHandler`: Manages pointer value mappings
- `TPointerscanresultReader`: Reads and displays pointer scan results

Sources: [Cheat Engine/pointerscancontroller.pas:70-225](), [Cheat Engine/pointerscannerfrm.pas:169-365]()

## Memory Scanning Subsystem

The memory scanning subsystem performs value searches across target process memory regions. It supports multiple data types, scan modes, and filtering options.

### Scan Types and Processing

```mermaid
graph LR
    ScanType["Scan Type Selection"] --> ExactValue["Exact Value"]
    ScanType --> ValueRange["Value Between"]
    ScanType --> Changed["Changed/Unchanged"]
    ScanType --> Increased["Increased/Decreased"]
    ScanType --> CustomLua["Lua Formula"]
    
    ExactValue --> TypeProcess["Data Type Processing"]
    ValueRange --> TypeProcess
    Changed --> TypeProcess
    Increased --> TypeProcess
    CustomLua --> TypeProcess
    
    TypeProcess --> ByteScan["ByteScan()"]
    TypeProcess --> WordScan["WordScan()"]  
    TypeProcess --> DWordScan["DWordScan()"]
    TypeProcess --> FloatScan["SingleScan()"]
    TypeProcess --> StringScan["StringScan()"]
    TypeProcess --> CustomScan["CustomScan()"]
```

The `TGroupData` class handles scan parameter processing and provides specialized scanning methods for different data types:

- `ByteScan()`, `WordScan()`, `DWordScan()`, `QWordScan()`: Integer value scanning
- `SingleScan()`, `DoubleScan()`: Floating-point value scanning  
- `StringScan()`, `WideStringScan()`: Text-based scanning
- `CustomScan()`: User-defined custom type scanning

Sources: [Cheat Engine/memscan.pas:93-114](), [Cheat Engine/MainUnit.pas:626-688]()

### Memory Region Filtering

The scanning system applies memory region filters to optimize scan performance and accuracy:

| Filter Type | Purpose | Implementation |
|------------|---------|----------------|
| Writable | Scan only writable memory regions | `cbWritable` checkbox |
| Executable | Include/exclude executable regions | `cbExecutable` checkbox |  
| Fast Scan | Alignment-based optimization | `cbFastScan` with alignment |
| Present Memory | Active working set only | `cbPresentMemoryOnly` |

Sources: [Cheat Engine/MainUnit.lfm:318-387](), [Cheat Engine/memscan.pas:46-47]()

## Pointer Scanning Subsystem

Pointer scanning discovers chains of memory pointers that lead to target addresses. This enables finding stable access paths to dynamic memory locations.

### Pointer Path Discovery

```mermaid
graph TB
    StaticBase["Static Base Addresses"] --> PointerMap["Pointer Value Map"]
    PointerMap --> PathGeneration["Path Generation"]
    
    PathGeneration --> Level1["Level 1 Paths"]
    Level1 --> Level2["Level 2 Paths"]  
    Level2 --> LevelN["Level N Paths"]
    
    LevelN --> PathValidation["Path Validation"]
    PathValidation --> TargetMatch["Target Address Match"]
    
    TargetMatch --> ResultStorage["Pointer Result Storage"]
    ResultStorage --> RescanVerification["Rescan Verification"]
```

The pointer scanning process involves:

1. **Static Analysis**: `TPointerListHandler` maps all pointer values in memory
2. **Path Generation**: `TPointerscanWorker` generates pointer chains of increasing depth
3. **Validation**: Each path is tested to verify it reaches the target address
4. **Storage**: Valid paths are stored via `TPointerscanresultReader`

Sources: [Cheat Engine/pointerscancontroller.pas:261-380](), [Cheat Engine/pointervaluelist.pas:1-25]()

### Distributed Scanning

The pointer scanner supports distributed scanning across multiple machines:

```mermaid
graph TB
    ParentNode["Parent Scanner Node"] --> ChildNodes["Child Scanner Nodes"]
    ParentNode --> PathDistribution["Path Distribution"]
    
    ChildNodes --> WorkerThreads["Local Worker Threads"] 
    WorkerThreads --> PathProcessing["Path Processing"]
    PathProcessing --> ResultUpload["Result Upload"]
    
    ResultUpload --> ParentNode
    ParentNode --> ResultAggregation["Result Aggregation"]
```

Network coordination is handled by `TPointerscanConnector` and `TScanDataUploader`/`TScanResultDownloader` classes.

Sources: [Cheat Engine/pointerscancontroller.pas:47-66](), [Cheat Engine/PointerscannerSettingsFrm.pas:1-18]()

## UI Integration

The scanning system integrates with Cheat Engine's main interface through dedicated UI controls and forms.

### Main Form Scan Controls

The primary scanning interface is embedded in `TMainForm`:

| Control | Purpose | Implementation |
|---------|---------|----------------|
| `btnNewScan` | Initiate first scan | Calls `doNewScan()` |
| `btnNextScan` | Perform next scan | Calls `NextScan()` |
| `ScanType` | Select scan operation | ComboBox with scan types |
| `VarType` | Choose data type | ComboBox with variable types |
| `scanvalue` | Enter target value | Edit field with validation |
| `Foundlist3` | Display results | ListView with virtual mode |

Sources: [Cheat Engine/MainUnit.pas:264-369](), [Cheat Engine/MainUnit.lfm:264-369]()

### Pointer Scanner Form

`TfrmPointerScanner` provides the dedicated pointer scanning interface with options for:

- Multi-level pointer depth configuration
- Network distributed scanning setup  
- Pointer path filtering and validation
- Result analysis and rescanning

Sources: [Cheat Engine/pointerscannerfrm.pas:169-365](), [Cheat Engine/pointerscannerfrm.lfm:1-50]()

## Lua Integration

The scanning system exposes extensive Lua APIs for automation and custom scanning logic.

### Lua Scan APIs

```mermaid
graph LR
    LuaScript["Lua Scripts"] --> MemScanAPI["memscan Object"]
    LuaScript --> FoundListAPI["foundlist Object"]
    
    MemScanAPI --> CreateScan["createMemScan()"]
    MemScanAPI --> FirstScan["firstScan()"] 
    MemScanAPI --> NextScan["nextScan()"]
    
    FoundListAPI --> GetAddress["getAddress()"]
    FoundListAPI --> GetValue["getValue()"]
    FoundListAPI --> GetCount["getCount()"]
```

Key Lua scanning functions include:
- `createMemScan()`: Create new memory scan instance
- `firstScan()`, `nextScan()`: Execute scanning operations
- Custom formula scanning with `cbLuaFormula` enabled
- Result access through foundlist object methods

Sources: [Cheat Engine/LuaHandler.pas:110-137](), [Cheat Engine/MainUnit.pas:580-583]()

## Result Management

The scanning system manages large result sets efficiently through file-based storage and virtual display mechanisms.

### Result Storage Format

```mermaid
graph TB
    ScanResults["Scan Results"] --> AddressFile["Address File<br/>.tmp"]
    ScanResults --> MemoryFile["Memory File<br/>.tmp"]
    
    AddressFile --> AddressBuffer["Address Buffer"]
    MemoryFile --> MemoryBuffer["Memory Buffer"]  
    
    FoundList["Foundlist3"] --> VirtualMode["Virtual Mode Display"]
    VirtualMode --> BufferAccess["Buffer Access"]
    
    SavedScans["Saved Scans"] --> SavedScanHandler["TSavedScanHandler"]
    SavedScanHandler --> ComparisonData["Comparison Data"]
```

The system uses:
- **File Buffers**: Temporary files store addresses and values
- **Virtual Display**: `Foundlist3` uses virtual mode for large result sets  
- **Saved Scans**: `TSavedScanHandler` manages scan comparison data
- **Compression**: Optional compression for result files

Sources: [Cheat Engine/memscan.pas:128-162](), [Cheat Engine/savedscanhandler.pas:1-25]()

---

