<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.cpp](Main.cpp)
- [RTTI.cpp](RTTI.cpp)
- [Vftable.cpp](Vftable.cpp)

</details>



This document provides a technical overview of the IDA ClassInformer plugin's core system architecture and the interaction between its major components. It covers the plugin lifecycle, data processing pipeline, RTTI analysis engine, storage mechanisms, and the relationship between different analysis subsystems.

For information about building and compiling the plugin, see [Build System and Dependencies](#5.1). For details about the user interface components, see [User Interface](#4).

## Plugin Lifecycle and Control Flow

The ClassInformer plugin follows IDA Pro's standard plugin architecture with three main entry points that manage the plugin's lifecycle:

```mermaid
flowchart TD
    IDA["IDA Pro"] --> init["init()"]
    init --> term["term()"]
    init --> run["run()"]
    
    init --> InitCheck{"Platform Check"}
    InitCheck -->|"metapc"| KeepPlugin["PLUGIN_KEEP"]
    InitCheck -->|"other"| SkipPlugin["PLUGIN_SKIP"]
    
    run --> ConfigDialog["Configuration Dialog"]
    ConfigDialog --> ProcessingPipeline["Processing Pipeline"]
    ProcessingPipeline --> ResultsChooser["Results Chooser"]
    
    term --> Cleanup["Resource Cleanup"]
    term --> AudioStop["OggPlay::endPlay()"]
```

**Plugin Lifecycle Management**

Sources: [Main.cpp:96-106](), [Main.cpp:110-130](), [Main.cpp:352-521]()

The plugin implements IDA's standard lifecycle through three key functions:
- `init()` - Validates the target platform (x86/x64 only) and performs module handle setup
- `run()` - Main processing entry point that orchestrates the entire analysis pipeline  
- `term()` - Cleanup function that handles resource deallocation and audio system shutdown

## Data Processing Pipeline

The core processing pipeline follows a multi-stage approach that systematically analyzes different aspects of the target binary:

```mermaid
flowchart TD
    Start["Plugin Activation"] --> StorageCheck{"Existing Storage?"}
    StorageCheck -->|"Yes"| UseExisting["Use Cached Results"]
    StorageCheck -->|"No"| NewAnalysis["New Analysis"]
    
    NewAnalysis --> SegmentCache["cacheSegments()"]
    SegmentCache --> StaticTables["processStaticTables()"]
    StaticTables --> RTTIGather["gatherRttiDataSet()"]
    
    RTTIGather --> FindCOLs["findCols()"]
    FindCOLs --> FindVftables["findVftables()"]
    FindVftables --> ProcessResults["Process & Store Results"]
    
    ProcessResults --> ResultsDisplay["Display Results Chooser"]
    UseExisting --> ResultsDisplay
```

**Processing Pipeline Components**

Sources: [Main.cpp:416-506](), [Main.cpp:581-613](), [Main.cpp:917-964]()

The pipeline consists of several distinct phases:
1. **Segment Caching** - `cacheSegments()` builds a fast lookup table of code and data segments
2. **Static Table Processing** - `processStaticTables()` identifies C/C++ constructor and destructor tables  
3. **RTTI Data Gathering** - `gatherRttiDataSet()` orchestrates the main RTTI analysis phases
4. **COL Discovery** - `findCols()` scans segments for Complete Object Locators
5. **VFTable Analysis** - `findVftables()` identifies and processes virtual function tables

## RTTI Analysis Engine Architecture

The RTTI analysis system is built around Microsoft Visual C++ RTTI structures and follows a hierarchical validation approach:

```mermaid
graph TD
    subgraph "RTTI Structure Hierarchy"
        COL["_RTTICompleteObjectLocator"]
        TD["type_info (TypeDescriptor)"]
        CHD["_RTTIClassHierarchyDescriptor"]
        BCD["_RTTIBaseClassDescriptor"]
        PMD["PMD (Displacement Data)"]
    end
    
    subgraph "Validation Functions"
        COLValid["_RTTICompleteObjectLocator::isValid()"]
        TDValid["type_info::isValid()"]
        CHDValid["_RTTIClassHierarchyDescriptor::isValid()"]
        BCDValid["_RTTIBaseClassDescriptor::isValid()"]
    end
    
    subgraph "Structure Placement"
        TryStruct["tryStructRTTI()"]
        PlaceTD["type_info::tryStruct()"]
        PlaceCHD["_RTTIClassHierarchyDescriptor::tryStruct()"]
        PlaceBCD["_RTTIBaseClassDescriptor::tryStruct()"]
    end
    
    COL --> TD
    COL --> CHD
    CHD --> BCD
    BCD --> TD
    BCD --> PMD
    
    COLValid --> TDValid
    COLValid --> CHDValid
    CHDValid --> BCDValid
    BCDValid --> TDValid
    
    TryStruct --> PlaceTD
    TryStruct --> PlaceCHD
    TryStruct --> PlaceBCD
```

**RTTI Structure Management**

Sources: [RTTI.cpp:734-802](), [RTTI.cpp:901-934](), [RTTI.cpp:1069-1132](), [RTTI.cpp:387-592]()

The RTTI engine provides:
- **Structure Validation** - Each RTTI type has an `isValid()` method that performs integrity checks
- **Automatic Structure Placement** - `tryStruct()` functions place IDA structures at validated addresses
- **Name Generation** - Structures are automatically named using Microsoft's mangling conventions
- **Cross-Reference Handling** - The system maintains address sets (`colSet`, `bcdSet`, etc.) to avoid duplicate processing

## Virtual Function Table Analysis

The VFTable analysis works in conjunction with the RTTI system to identify and process virtual function tables:

```mermaid
flowchart LR
    subgraph "VFTable Detection"
        VFTScan["scanSeg4Vftables()"]
        COLPtr["COL Pointer Detection"]
        VFTValidate["vftable::getTableInfo()"]
    end
    
    subgraph "VFTable Processing"
        ProcessVFT["RTTI::processVftable()"]
        HierarchyBuild["Build Class Hierarchy"]
        NameGeneration["Generate Names"]
    end
    
    subgraph "Integration"
        RTTIData["RTTI Structure Data"]
        TableEntry["addTableEntry()"]
        ResultsStorage["NetNode Storage"]
    end
    
    VFTScan --> COLPtr
    COLPtr --> VFTValidate
    VFTValidate --> ProcessVFT
    
    ProcessVFT --> HierarchyBuild
    HierarchyBuild --> NameGeneration
    NameGeneration --> TableEntry
    
    RTTIData --> ProcessVFT
    TableEntry --> ResultsStorage
```

**VFTable Processing System**

Sources: [Main.cpp:1479-1537](), [Main.cpp:1539-1576](), [Vftable.cpp:11-107](), [RTTI.cpp:1429-1722]()

The VFTable analysis provides:
- **Table Identification** - `vftable::getTableInfo()` validates and measures virtual function tables
- **COL Association** - VFTables are linked to their associated Complete Object Locators
- **Method Counting** - Automatic detection of virtual function table boundaries
- **Hierarchy Construction** - Integration with RTTI data to build complete class hierarchies

## Data Storage and Persistence System

The plugin uses IDA's netnode system for persistent storage of analysis results:

```mermaid
graph TD
    subgraph "NetNode Structure"
        NN["netnode NETNODE_NAME"]
        DataTag["NN_DATA_TAG"]
        TableTag["NN_TABLE_TAG"]
    end
    
    subgraph "Data Storage"
        Version["NIDX_VERSION"]
        Count["NIDX_COUNT"]
        Entries["TBLENTRY structures"]
    end
    
    subgraph "Storage Operations"
        GetEntry["getTableEntry()"]
        SetEntry["setTableEntry()"]
        AddEntry["addTableEntry()"]
    end
    
    NN --> DataTag
    NN --> TableTag
    DataTag --> Version
    DataTag --> Count
    TableTag --> Entries
    
    GetEntry --> Entries
    SetEntry --> Entries
    AddEntry --> Entries
```

**Storage Architecture**

Sources: [Main.cpp:13-36](), [Main.cpp:134-151](), [Main.cpp:152-169](), [Main.cpp:390-395]()

The storage system provides:
- **Persistent Storage** - Results survive IDA session restarts using netnode `$ClassInformer_node`
- **Versioning** - Storage format versioning prevents compatibility issues (`DB_FORMAT_VERSION`)
- **Efficient Access** - Direct indexing into table entries with `TBLENTRY` structures
- **Metadata Management** - Tracks entry count and format version in dedicated indices

## Analysis Result Integration

The system integrates all analysis results into a unified data structure for presentation:

```mermaid
graph TD
    subgraph "Result Collection"
        VFTResults["VFTable Analysis Results"]
        RTTIData["RTTI Structure Information"]  
        HierarchyInfo["Class Hierarchy Data"]
    end
    
    subgraph "TBLENTRY Structure"
        VFTAddr["ea_t vft"]
        MethodCount["WORD methods"]
        Flags["WORD flags"]
        Description["char str[]"]
    end
    
    subgraph "Result Presentation"
        ChooserWindow["rtti_chooser"]
        TableDisplay["Results Table"]
        Navigation["IDA Navigation"]
    end
    
    VFTResults --> VFTAddr
    RTTIData --> Flags
    HierarchyInfo --> Description
    
    VFTAddr --> ChooserWindow
    MethodCount --> ChooserWindow
    Flags --> ChooserWindow
    Description --> ChooserWindow
    
    ChooserWindow --> TableDisplay
    TableDisplay --> Navigation
```

**Result Integration System**

Sources: [Main.cpp:25-36](), [Main.cpp:152-169](), [Main.cpp:185-296](), [RTTI.cpp:1684-1698]()

The integration system provides:
- **Unified Storage** - All analysis results are stored in `TBLENTRY` structures within the netnode
- **Rich Metadata** - Each entry includes VFTable address, method count, inheritance flags, and hierarchy description
- **Interactive Navigation** - Results are presented in a sortable, searchable chooser window with direct IDA navigation
- **Flag System** - Inheritance attributes (`CHD_MULTINH`, `CHD_VIRTINH`, `IS_TOP_LEVEL`) provide classification

## Cross-System Communication

The plugin's subsystems communicate through a well-defined set of global data structures and function interfaces:

```mermaid
graph LR
    subgraph "Global State"
        ColSet["eaSet colSet"]
        VftSet["eaSet vftSet"] 
        SuperSet["eaSet superSet"]
        SegmentCache["segmentCache"]
    end
    
    subgraph "Main Controller"
        RunFunc["run()"]
        ProcessStatic["processStaticTables()"]
        GatherRTTI["gatherRttiDataSet()"]
    end
    
    subgraph "RTTI Engine"
        RTTIProcess["RTTI::processVftable()"]
        StructPlace["tryStructRTTI()"]
        KnownGather["gatherKnownRttiData()"]
    end
    
    subgraph "VFTable Engine"  
        VFTAnalyze["vftable::getTableInfo()"]
        VFTScan["scanSeg4Vftables()"]
    end
    
    RunFunc --> ProcessStatic
    RunFunc --> GatherRTTI
    GatherRTTI --> KnownGather
    GatherRTTI --> VFTScan
    
    VFTScan --> RTTIProcess
    RTTIProcess --> VFTAnalyze
    RTTIProcess --> StructPlace
    
    ColSet -.-> VFTScan
    VftSet -.-> RTTIProcess  
    SuperSet -.-> KnownGather
    SegmentCache -.-> VFTScan
```

**Inter-System Communication**

Sources: [Main.cpp:48-63](), [RTTI.cpp:44-53](), [Main.cpp:581-613](), [RTTI.cpp:1729-1795]()

The communication architecture provides:
- **Shared Address Sets** - Global `eaSet` collections track discovered structures across all subsystems
- **Segment Caching** - Centralized `segmentCache` provides fast address-to-segment lookups
- **Function Interfaces** - Well-defined function signatures enable clean separation between analysis engines
- **State Management** - Global options (`g_optionPlaceStructs`, `g_optionProcessStatic`) coordinate behavior across systems

---

