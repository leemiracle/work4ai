<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 6 Import Address Table Management · fetched 2026-11-16 -->

# Import Address Table Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/IATReferenceScan.cpp](Scylla/IATReferenceScan.cpp)
- [Scylla/IATReferenceScan.h](Scylla/IATReferenceScan.h)
- [Scylla/IATSearch.cpp](Scylla/IATSearch.cpp)
- [Scylla/IATSearch.h](Scylla/IATSearch.h)
- [Scylla/ImportsHandling.cpp](Scylla/ImportsHandling.cpp)
- [Scylla/ImportsHandling.h](Scylla/ImportsHandling.h)

</details>



## Purpose and Scope

This document covers Scylla's core functionality for discovering, analyzing, and reconstructing Import Address Tables (IATs) in target processes. The IAT management system encompasses IAT location discovery, import tree manipulation, reference scanning, and import table rebuilding operations.

For information about the broader process analysis framework, see [Process Analysis](#5). For details about PE file manipulation and rebuilding, see [PE File Operations](#7).

## System Architecture

The IAT management system consists of three primary components that work together to provide comprehensive import analysis and reconstruction capabilities:

```mermaid
graph TB
    subgraph "IAT Management System"
        IH["ImportsHandling<br/>Import Tree Management"]
        IAS["IATSearch<br/>IAT Discovery"]
        IARS["IATReferenceScan<br/>Reference Analysis"]
    end
    
    subgraph "Data Structures"
        IMT["ImportModuleThunk<br/>Module Container"]
        IT["ImportThunk<br/>Individual Import"]
        IATR["IATReference<br/>Code Reference"]
    end
    
    subgraph "UI Components"
        MTV["CMultiSelectTreeViewCtrl<br/>Import Tree Display"]
        ICO["TreeIcons<br/>Visual Status"]
    end
    
    subgraph "External Dependencies"
        PAH["ProcessAccessHelp<br/>Memory Access"]
        AR["ApiReader<br/>API Resolution"]
        PP["PeParser<br/>File Parsing"]
    end
    
    IAS --> IH
    IARS --> IH
    IH --> MTV
    IH --> IMT
    IMT --> IT
    IARS --> IATR
    
    IAS --> PAH
    IARS --> PAH
    IH --> AR
    IARS --> PP
    
    style IH fill:#f9f9f9
    style IAS fill:#e1f5fe
    style IARS fill:#f3e5f5
```

**IAT Management Component Architecture**

Sources: [Scylla/ImportsHandling.h:16-113](), [Scylla/IATSearch.h:6-34](), [Scylla/IATReferenceScan.h:29-109]()

## Core Data Structures

The IAT management system uses hierarchical data structures to represent import information:

| Structure | Purpose | Key Fields | Location |
|-----------|---------|------------|----------|
| `ImportModuleThunk` | Container for module imports | `moduleName`, `firstThunk`, `thunkList` | [Scylla/ImportsHandling.h]() |
| `ImportThunk` | Individual import entry | `name`, `ordinal`, `va`, `rva`, `valid`, `suspect` | [Scylla/ImportsHandling.h]() |
| `IATReference` | Code reference to IAT | `addressVA`, `targetPointer`, `type`, `instructionSize` | [Scylla/IATReferenceScan.h:18-26]() |

```mermaid
graph TB
    subgraph "Import Tree Structure"
        ML["moduleList<br/>map&lt;DWORD_PTR, ImportModuleThunk&gt;"]
        IMT["ImportModuleThunk"]
        TL["thunkList<br/>map&lt;DWORD_PTR, ImportThunk&gt;"]
        IT["ImportThunk"]
    end
    
    subgraph "Tree View Mapping"
        ID["itemData<br/>hash_map&lt;HTREEITEM, TreeItemData&gt;"]
        TID["TreeItemData"]
        HTI["HTREEITEM<br/>Tree Node Handle"]
    end
    
    subgraph "Reference Tracking"
        IRL["iatReferenceList<br/>vector&lt;IATReference&gt;"]
        IDIL["iatDirectImportList<br/>vector&lt;IATReference&gt;"]
        IATR["IATReference"]
    end
    
    ML --> IMT
    IMT --> TL
    TL --> IT
    
    HTI --> ID
    ID --> TID
    TID --> IMT
    TID --> IT
    
    IRL --> IATR
    IDIL --> IATR
```

**Import Data Structure Relationships**

Sources: [Scylla/ImportsHandling.h:19-20](), [Scylla/ImportsHandling.h:59-67](), [Scylla/IATReferenceScan.h:87-88]()

## IAT Discovery Process

The `IATSearch` class provides two primary methods for locating Import Address Tables in target processes:

### Basic IAT Discovery

The basic search algorithm follows a step-by-step approach to locate IAT entries:

```mermaid
flowchart TD
    START["searchImportAddressTableInProcess()"]
    FIND_API["findAPIAddressInIAT()<br/>Locate API Reference"]
    DECOMP["decomposeMemory()<br/>Disassemble Instructions"]
    FIND_PTR["findIATPointer()<br/>Extract IAT Pointer"]
    VALID["isIATPointerValid()<br/>Validate Pointer"]
    FIND_SIZE["findIATStartAndSize()<br/>Determine Boundaries"]
    
    START --> FIND_API
    FIND_API --> DECOMP
    DECOMP --> FIND_PTR
    FIND_PTR --> VALID
    VALID --> FIND_SIZE
    
    VALID -->|Invalid| DECOMP
    FIND_SIZE --> END["Return IAT Info"]
```

**Basic IAT Discovery Flow**

Sources: [Scylla/IATSearch.cpp:8-34](), [Scylla/IATSearch.cpp:105-146](), [Scylla/IATSearch.cpp:179-219]()

### Advanced IAT Discovery

The advanced discovery method performs comprehensive executable memory analysis:

```mermaid
flowchart TD
    ADV_START["findIATAdvanced()"]
    FIND_EXEC["findExecutableMemoryPagesByStartAddress()<br/>Locate Executable Regions"]
    READ_MEM["readMemoryFromProcess()<br/>Read Memory Pages"]
    DECOMP_LOOP["decomposeMemory() Loop<br/>Analyze Instructions"]
    FIND_PTRS["findIATPointers()<br/>Collect All Pointers"]
    FILTER["filterIATPointersList()<br/>Remove Invalid Entries"]
    CALC_SIZE["Calculate IAT Bounds"]
    
    ADV_START --> FIND_EXEC
    FIND_EXEC --> READ_MEM
    READ_MEM --> DECOMP_LOOP
    DECOMP_LOOP --> FIND_PTRS
    FIND_PTRS --> FILTER
    FILTER --> CALC_SIZE
    CALC_SIZE --> ADV_END["Return Filtered IAT"]
```

**Advanced IAT Discovery Flow**

Sources: [Scylla/IATSearch.cpp:36-103](), [Scylla/IATSearch.cpp:404-447](), [Scylla/IATSearch.cpp:449-532]()

## Import Tree Management

The `ImportsHandling` class manages the hierarchical display and manipulation of import data through a tree view interface:

### Tree Operations

| Operation | Method | Purpose |
|-----------|--------|---------|
| Display | `displayAllImports()` | Populate tree view from module list |
| Clear | `clearAllImports()` | Remove all imports from display |
| Select | `selectImports(invalid, suspect)` | Select problematic imports |
| Cut | `cutImport()`, `cutModule()` | Remove imports/modules |
| Invalidate | `invalidateImport()`, `invalidateModule()` | Mark as invalid |

```mermaid
graph LR
    subgraph "Tree View Operations"
        DISPLAY["displayAllImports()"]
        UPDATE["updateImportInTreeView()"]
        ADD_DLL["addDllToTreeView()"]
        ADD_API["addApiToTreeView()"]
    end
    
    subgraph "Tree Icons"
        CHECK["iconCheck<br/>Valid Import"]
        WARN["iconWarning<br/>Suspect Import"]
        ERR["iconError<br/>Invalid Import"]
    end
    
    subgraph "Item Management"
        GET_MOD["getModuleThunk()"]
        GET_IMP["getImportThunk()"]
        SET_DATA["setItemData()"]
    end
    
    DISPLAY --> ADD_DLL
    DISPLAY --> ADD_API
    ADD_DLL --> UPDATE
    ADD_API --> UPDATE
    
    UPDATE --> CHECK
    UPDATE --> WARN
    UPDATE --> ERR
    
    ADD_DLL --> SET_DATA
    ADD_API --> SET_DATA
    SET_DATA --> GET_MOD
    SET_DATA --> GET_IMP
```

**Import Tree Management Operations**

Sources: [Scylla/ImportsHandling.cpp:229-261](), [Scylla/ImportsHandling.cpp:271-301](), [Scylla/ImportsHandling.cpp:418-452]()

### Import Validation and Status

The system maintains import status through validation flags and visual indicators:

```mermaid
graph TB
    subgraph "Import Status"
        VALID["valid: bool<br/>API Resolution Success"]
        SUSPECT["suspect: bool<br/>Questionable Import"]
        INVALID["invalid: bool<br/>Failed Resolution"]
    end
    
    subgraph "Visual Indicators"
        CHECK_ICON["Check Icon<br/>Valid Import"]
        WARN_ICON["Warning Icon<br/>Suspect Import"]
        ERR_ICON["Error Icon<br/>Invalid Import"]
    end
    
    subgraph "Count Tracking"
        TOTAL["m_thunkCount<br/>Total Imports"]
        INV_COUNT["m_invalidThunkCount<br/>Invalid Count"]
        SUSP_COUNT["m_suspectThunkCount<br/>Suspect Count"]
    end
    
    VALID --> CHECK_ICON
    SUSPECT --> WARN_ICON
    INVALID --> ERR_ICON
    
    VALID --> TOTAL
    INVALID --> INV_COUNT
    SUSPECT --> SUSP_COUNT
```

**Import Status and Validation System**

Sources: [Scylla/ImportsHandling.cpp:128-156](), [Scylla/ImportsHandling.cpp:454-483](), [Scylla/ImportsHandling.h:25-27]()

## Reference Scanning and Analysis

The `IATReferenceScan` class performs comprehensive analysis of IAT usage throughout the target process, identifying both normal and direct import references:

### Reference Types

```mermaid
graph TB
    subgraph "Normal IAT References"
        PTR_CALL["IAT_REFERENCE_PTR_CALL<br/>call [iat_entry]"]
        PTR_JMP["IAT_REFERENCE_PTR_JMP<br/>jmp [iat_entry]"]
    end
    
    subgraph "Direct Import References"
        DIR_CALL["IAT_REFERENCE_DIRECT_CALL<br/>call api_address"]
        DIR_JMP["IAT_REFERENCE_DIRECT_JMP<br/>jmp api_address"]
        DIR_MOV["IAT_REFERENCE_DIRECT_MOV<br/>mov reg, api_address"]
        DIR_PUSH["IAT_REFERENCE_DIRECT_PUSH<br/>push api_address"]
        DIR_LEA["IAT_REFERENCE_DIRECT_LEA<br/>lea reg, [api_address]"]
    end
    
    subgraph "Reference Structure"
        ADDR_VA["addressVA<br/>Reference Location"]
        TARGET_PTR["targetPointer<br/>IAT Entry"]
        TARGET_ADDR["targetAddressInIat<br/>API Address"]
        SIZE["instructionSize<br/>Instruction Length"]
    end
    
    PTR_CALL --> ADDR_VA
    PTR_JMP --> ADDR_VA
    DIR_CALL --> TARGET_PTR
    DIR_MOV --> TARGET_ADDR
    DIR_PUSH --> SIZE
```

**IAT Reference Types and Structure**

Sources: [Scylla/IATReferenceScan.h:8-26](), [Scylla/IATReferenceScan.cpp:214-272](), [Scylla/IATReferenceScan.cpp:456-530]()

### Scanning Workflow

The reference scanning process analyzes executable memory pages to identify IAT usage patterns:

```mermaid
flowchart TD
    SCAN_START["startScan(imageBase, imageSize, iatAddress, iatSize)"]
    QUERY_MEM["VirtualQueryEx()<br/>Query Memory Regions"]
    CHECK_EXEC["isPageExecutable()<br/>Filter Executable Pages"]
    SCAN_PAGE["scanMemoryPage()<br/>Read and Analyze"]
    DECOMPOSE["distorm_decompose()<br/>Disassemble Instructions"]
    ANALYZE["analyzeInstruction()<br/>Check for References"]
    
    subgraph "Reference Detection"
        NORMAL["findNormalIatReference()<br/>IAT Pointer References"]
        DIRECT["findDirectIatReference*()<br/>Direct API References"]
    end
    
    SCAN_START --> QUERY_MEM
    QUERY_MEM --> CHECK_EXEC
    CHECK_EXEC --> SCAN_PAGE
    SCAN_PAGE --> DECOMPOSE
    DECOMPOSE --> ANALYZE
    
    ANALYZE --> NORMAL
    ANALYZE --> DIRECT
    
    NORMAL --> END_SCAN["Store References"]
    DIRECT --> END_SCAN
```

**Reference Scanning Workflow**

Sources: [Scylla/IATReferenceScan.cpp:49-97](), [Scylla/IATReferenceScan.cpp:128-184](), [Scylla/IATReferenceScan.cpp:186-203]()

## IAT Reconstruction Workflow

The complete IAT management workflow integrates discovery, analysis, and reconstruction:

```mermaid
flowchart TD
    START["IAT Management Start"]
    
    subgraph "Discovery Phase"
        SEARCH["IATSearch::searchImportAddressTableInProcess()"]
        VALIDATE["Validate IAT Boundaries"]
    end
    
    subgraph "Analysis Phase"
        RESOLVE["ApiReader::resolveImports()"]
        BUILD_TREE["ImportsHandling::displayAllImports()"]
        SCAN_REFS["IATReferenceScan::startScan()"]
    end
    
    subgraph "Reconstruction Phase"
        PATCH_REFS["patchNewIat()"]
        REBUILD["ImportRebuilder::rebuildImportTable()"]
        WRITE_PE["Write Fixed PE File"]
    end
    
    START --> SEARCH
    SEARCH --> VALIDATE
    VALIDATE --> RESOLVE
    RESOLVE --> BUILD_TREE
    BUILD_TREE --> SCAN_REFS
    SCAN_REFS --> PATCH_REFS
    PATCH_REFS --> REBUILD
    REBUILD --> WRITE_PE
    
    BUILD_TREE -->|User Editing| BUILD_TREE
```

**Complete IAT Management Workflow**

Sources: [Scylla/IATSearch.cpp:8-34](), [Scylla/ImportsHandling.cpp:229-261](), [Scylla/IATReferenceScan.cpp:375-410]()

The IAT management system provides comprehensive functionality for discovering, analyzing, and reconstructing import tables, forming the core of Scylla's import reconstruction capabilities. The modular design allows for flexible import analysis workflows while maintaining clear separation of concerns between discovery, tree management, and reference analysis components.

---

