<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 9 DLL Export Interface · fetched 2026-11-16 -->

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

