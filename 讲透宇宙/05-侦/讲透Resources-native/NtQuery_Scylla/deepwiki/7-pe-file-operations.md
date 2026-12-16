<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 7 PE File Operations · fetched 2026-11-16 -->

# PE File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ImportRebuilder.cpp](Scylla/ImportRebuilder.cpp)
- [Scylla/ImportRebuilder.h](Scylla/ImportRebuilder.h)
- [Scylla/MainGui.cpp](Scylla/MainGui.cpp)
- [Scylla/PeParser.cpp](Scylla/PeParser.cpp)
- [Scylla/PeParser.h](Scylla/PeParser.h)

</details>



This document covers Scylla's PE (Portable Executable) file manipulation capabilities, including parsing PE headers and sections, dumping process memory to disk, and reconstructing import tables. These operations form the core functionality that enables Scylla to extract and repair executable files from memory.

For information about IAT discovery and analysis that precedes PE reconstruction, see [Import Address Table Management](#6). For details about the GUI interfaces that trigger these operations, see [Main Interface](#4.1).

## PE File Parsing System

The `PeParser` class provides comprehensive PE file manipulation capabilities, supporting both reading from disk files and extracting from process memory. It handles both 32-bit and 64-bit PE formats and manages the complete PE structure including headers, sections, and overlays.

```mermaid
graph TB
    subgraph "PE File Sources"
        FH["File Handle<br/>CreateFile()"]
        PM["Process Memory<br/>ReadProcessMemory()"]
    end
    
    subgraph "PeParser Core"
        PP["PeParser<br/>Main Controller"]
        DH["DOS Header<br/>pDosHeader"]
        NH32["NT Header 32<br/>pNTHeader32"]
        NH64["NT Header 64<br/>pNTHeader64"]
        SH["Section Headers<br/>listPeSection"]
    end
    
    subgraph "Memory Management"
        HM["Header Memory<br/>headerMemory"]
        SD["Section Data<br/>PeFileSection.data"]
        OV["Overlay Data<br/>overlayData"]
    end
    
    subgraph "Operations"
        RP["readPeHeaderFromFile()<br/>readPeHeaderFromProcess()"]
        RS["readPeSectionsFromFile()<br/>readPeSectionsFromProcess()"]
        SP["savePeFileToDisk()"]
        DP["dumpProcess()"]
    end
    
    FH --> RP
    PM --> RP
    RP --> DH
    RP --> NH32
    RP --> NH64
    
    DH --> HM
    NH32 --> HM
    NH64 --> HM
    
    RS --> SD
    RS --> SH
    
    PP --> RP
    PP --> RS
    PP --> SP
    PP --> DP
    
    DP --> SP
    SP --> OV
```

**Sources:** [Scylla/PeParser.h:23-143](), [Scylla/PeParser.cpp:10-55]()

### PE Header Processing

The parser initializes by reading PE headers with adaptive sizing to handle malformed files. It starts with an initial read size and expands if necessary based on the actual PE structure discovered.

```mermaid
flowchart TD
    START["Start PE Parsing"]
    IRS["getInitialHeaderReadSize()<br/>~0x500 bytes"]
    READ["Read Initial Headers"]
    VAL["isValidPeFile()<br/>Check DOS/NT signatures"]
    CALC["calcCorrectPeHeaderSize()<br/>Calculate actual size needed"]
    REREAD["Re-read with correct size"]
    PARSE["getDosAndNtHeader()<br/>Parse structures"]
    
    START --> IRS
    IRS --> READ
    READ --> VAL
    VAL -->|Valid| CALC
    VAL -->|Invalid| END["Return false"]
    CALC -->|Size OK| PARSE
    CALC -->|Need more| REREAD
    REREAD --> PARSE
    PARSE --> END
```

**Sources:** [Scylla/PeParser.cpp:198-287](), [Scylla/PeParser.cpp:418-453]()

### Section Management

The parser maintains a vector of `PeFileSection` objects that encapsulate both the section header and the actual section data. Smart reading algorithms detect the actual end of sections by scanning backwards from the end to find non-null data.

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `PeFileSection` | Section container | `sectionHeader`, `data`, `dataSize`, `normalSize` |
| `getSectionHeaders()` | Header extraction | Populates `listPeSection` vector |
| `readSectionFrom()` | Smart data reading | Detects actual vs. declared section sizes |
| `convertRVAToOffsetVector()` | Address translation | Maps virtual addresses to file offsets |

**Sources:** [Scylla/PeParser.h:7-21](), [Scylla/PeParser.cpp:345-363](), [Scylla/PeParser.cpp:540-644]()

## Memory Dumping Operations

Scylla provides multiple dumping modes through the main GUI, each targeting different scenarios for extracting executables from memory. The operations integrate `PeParser` with process access capabilities to create reconstructed PE files.

### Process Dumping Workflow

```mermaid
sequenceDiagram
    participant GUI as "MainGui"
    participant PA as "ProcessAccessHelp"
    participant PP as "PeParser"
    participant FS as "File System"
    
    GUI->>GUI: "dumpActionHandler()"
    GUI->>GUI: "checkSuspendProcess()"
    
    alt "Use PE header from disk"
        GUI->>PP: "new PeParser(filename, true)"
    else "Use PE header from memory"
        GUI->>PP: "new PeParser(moduleBase, true)"
    end
    
    PP->>PA: "readMemoryPartlyFromProcess()"
    PP->>PP: "readPeSectionsFromProcess()"
    PP->>PP: "setDefaultFileAlignment()"
    PP->>PP: "alignAllSectionHeaders()"
    PP->>PP: "fixPeHeader()"
    PP->>FS: "savePeFileToDisk()"
    
    GUI->>GUI: "Log success/failure"
```

**Sources:** [Scylla/MainGui.cpp:1212-1286](), [Scylla/PeParser.cpp:1097-1139]()

### Selective Section Dumping

The `dumpSectionActionHandler()` provides fine-grained control over which sections to include in the dump, allowing users to exclude damaged or unnecessary sections.

**Sources:** [Scylla/MainGui.cpp:1147-1210]()

## Import Table Rebuilding

The `ImportRebuilder` class extends `PeParser` to reconstruct import tables, creating new import sections with properly formatted import descriptors and thunk data. This process is essential for creating functional executables from unpacked code.

### Import Rebuilding Architecture

```mermaid
graph TB
    subgraph "Input Data"
        ML["Module List<br/>map<DWORD_PTR, ImportModuleThunk>"]
        IAT["Original IAT<br/>Import Address Table"]
        OFT["Optional OFT<br/>Original First Thunk"]
    end
    
    subgraph "ImportRebuilder"
        IR["ImportRebuilder<br/>extends PeParser"]
        CIS["createNewImportSection()"]
        FIS["fillImportSection()"]
        CS["calculateImportSizes()"]
    end
    
    subgraph "New Import Section Layout"
        JT["Jump Table<br/>(optional)"]
        NIAT["New IAT<br/>(optional)"]
        OFTA["OFT Array<br/>(optional)"]
        ID["Import Descriptors<br/>IMAGE_IMPORT_DESCRIPTOR[]"]
        IN["Import Names<br/>Module + API names"]
    end
    
    subgraph "Output Operations"
        PATCH["Patch References<br/>patchFileForNewIatLocation()"]
        SAVE["Save PE File<br/>savePeFileToDisk()"]
    end
    
    ML --> CS
    IAT --> CS
    CS --> CIS
    CIS --> FIS
    
    FIS --> JT
    FIS --> NIAT
    FIS --> OFTA
    FIS --> ID
    FIS --> IN
    
    JT --> PATCH
    NIAT --> PATCH
    PATCH --> SAVE
```

**Sources:** [Scylla/ImportRebuilder.h:9-74](), [Scylla/ImportRebuilder.cpp:18-54]()

### Import Section Construction

The rebuilder calculates required space for all import components and creates a new section with a configurable name (default ".SCY"). The section layout is carefully organized to maintain proper alignment and accessibility.

```mermaid
flowchart LR
    subgraph "Size Calculation"
        CALC["calculateImportSizes()"]
        MOD["Module name lengths"]
        API["API name lengths + hints"]
        DESC["Import descriptor count"]
        THUNK["Thunk array sizes"]
    end
    
    subgraph "Section Creation"
        SECT["addNewLastSection()"]
        NAME["Section name (.SCY)"]
        SIZE["Total calculated size"]
        PERMS["RWX permissions"]
    end
    
    subgraph "Data Population"
        FILL["fillImportSection()"]
        WNAME["Write module names"]
        WAPI["Write API names/hints"]
        WDESC["Write import descriptors"]
        WTHUNK["Write thunk arrays"]
    end
    
    CALC --> MOD
    CALC --> API
    CALC --> DESC
    CALC --> THUNK
    
    MOD --> SECT
    API --> SECT
    DESC --> SECT
    THUNK --> SECT
    
    SECT --> NAME
    SECT --> SIZE
    SECT --> PERMS
    
    NAME --> FILL
    SIZE --> FILL
    PERMS --> FILL
    
    FILL --> WNAME
    FILL --> WAPI
    FILL --> WDESC
    FILL --> WTHUNK
```

**Sources:** [Scylla/ImportRebuilder.cpp:316-360](), [Scylla/ImportRebuilder.cpp:162-276]()

## PE File Reconstruction Features

### Header Fixing and Alignment

The reconstruction process includes comprehensive PE header repair to ensure the resulting file is valid and loadable. This includes updating data directories, section alignments, and size calculations.

| Operation | Function | Purpose |
|-----------|----------|---------|
| Data Directory Cleanup | `fixPeHeader()` | Removes bound imports, zeros invalid entries |
| Section Alignment | `alignAllSectionHeaders()` | Ensures proper file/section alignment |
| Size Calculation | `getSectionHeaderBasedSizeOfImage()` | Updates `SizeOfImage` field |
| Checksum Update | `updatePeHeaderChecksum()` | Optional PE checksum generation |

**Sources:** [Scylla/PeParser.cpp:949-1005](), [Scylla/PeParser.cpp:1061-1095]()

### Advanced Features

The system supports several advanced reconstruction scenarios:

- **OFT Support**: Original First Thunk arrays for better compatibility with some loaders
- **New IAT Relocation**: Moving the IAT to the new import section with automatic reference patching  
- **Direct Import Jump Tables**: Support for direct import calls through jump table intermediaries
- **Overlay Preservation**: Maintaining data appended after the last section

**Sources:** [Scylla/ImportRebuilder.cpp:435-485](), [Scylla/PeParser.cpp:1160-1206]()

## Integration with Main Interface

The PE operations integrate seamlessly with the main GUI through action handlers that manage file dialogs, process suspension, and user feedback. Each operation provides comprehensive logging and error handling.

### Main GUI Integration Points

```mermaid
graph LR
    subgraph "User Actions"
        DUMP["Dump Process"]
        DUMPSEC["Dump Section"]
        DUMPMEM["Dump Memory"]
        REBUILD["PE Rebuild"]
        FIX["Fix Dump"]
    end
    
    subgraph "Action Handlers"
        DAH["dumpActionHandler()"]
        DSAH["dumpSectionActionHandler()"]
        DMAH["dumpMemoryActionHandler()"]
        PRAH["peRebuildActionHandler()"]
        DFAH["dumpFixActionHandler()"]
    end
    
    subgraph "PE Operations"
        PP["PeParser"]
        IR["ImportRebuilder"]
        PAH["ProcessAccessHelp"]
    end
    
    DUMP --> DAH
    DUMPSEC --> DSAH
    DUMPMEM --> DMAH
    REBUILD --> PRAH
    FIX --> DFAH
    
    DAH --> PP
    DSAH --> PP
    DMAH --> PAH
    PRAH --> PP
    DFAH --> IR
```

**Sources:** [Scylla/MainGui.cpp:286-309](), [Scylla/MainGui.cpp:1124-1397]()

---

