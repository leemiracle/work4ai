<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)
- [src/main/java/efiSeek/EfiUtils.java](src/main/java/efiSeek/EfiUtils.java)

</details>



This document describes the high-level architecture of efiSeek, focusing on how its components interact within the Ghidra extension framework. It covers the three-layer system design (Integration Layer, Core Engine, and Support Infrastructure), the relationships between major classes, and how data flows through the analysis pipeline.

For detailed information about the sequential stages of analysis execution, see [Analysis Pipeline](#2.1). For information about how results are persisted and retrieved, see [Metadata Storage System](#2.2).

## System Layers

efiSeek is organized into three architectural layers that separate concerns and enable modularity:

### Integration Layer

The `EfiSeekAnalyzer` class serves as the plugin entry point, extending Ghidra's `AbstractAnalyzer` framework. It validates that the loaded binary is a UEFI firmware module by checking the PE subsystem code (must be 10-13), detects the target architecture (x86 or x64), and orchestrates the analysis sequence.

**Key Responsibilities:**
- PE format validation via `canAnalyze()` method
- Architecture detection from NT header machine type
- Image base relocation to `0x80000000`
- GDT archive selection (`Behemotx32.gdt` or `Behemotx64.gdt`)
- Delegation to core analysis engine

### Core Engine

The `EfiSeek` class, extending `EfiUtils`, contains the primary UEFI-specific analysis logic. It performs GUID discovery, protocol identification, SMI handler detection, and consolidates findings into structured metadata.

**Key Responsibilities:**
- Scanning memory for 16-byte GUID patterns
- Identifying UEFI API calls via Pcode analysis
- Detecting and categorizing SMI handlers (hardware, software, child)
- Tracking system table forwarding
- Creating and persisting JSON metadata in the `metaBlock`

### Support Infrastructure

Specialized helper classes provide reusable analysis primitives:

| Class | Purpose | Location |
|-------|---------|----------|
| `EfiUtils` | Base class providing Ghidra API abstractions | [src/main/java/efiSeek/EfiUtils.java]() |
| `FuncParamForwarding` | Parameter tracking through call graph | See [Parameter Tracking](#4.1) |
| `VarnodeConverter` | Pcode varnode interpretation | See [Pcode Analysis](#4.2) |
| `Guid` | GUID representation and conversion | See [GUID Representation](#4.3) |

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-139](), [src/main/java/efiSeek/EfiSeek.java:54-106](), [src/main/java/efiSeek/EfiUtils.java:46]()

## Component Interaction

The following diagram shows how the major classes interact during analysis, using actual class and method names from the codebase:

```mermaid
graph TB
    subgraph Ghidra["Ghidra Framework"]
        AbstractAnalyzer["AbstractAnalyzer"]
        FlatProgramAPI["FlatProgramAPI"]
        Program["Program"]
        DecompInterface["DecompInterface"]
    end
    
    subgraph IntegrationLayer["Integration Layer"]
        EfiSeekAnalyzer["EfiSeekAnalyzer<br/>canAnalyze()<br/>added()"]
    end
    
    subgraph CoreEngine["Core Engine"]
        EfiUtils["EfiUtils<br/>defineData()<br/>defineVar()<br/>createFunctionFormDifinition()"]
        EfiSeek["EfiSeek<br/>findGuids()<br/>defineUefiFunctions()<br/>forwardSystemTable()<br/>updateMemBlockPermission()"]
    end
    
    subgraph AnalysisComponents["Analysis Components"]
        FuncParamForwarding["FuncParamForwarding<br/>forward()"]
        VarnodeConverter["VarnodeConverter<br/>newVarnode()<br/>isGlobal()<br/>isLocal()"]
        Guid["Guid<br/>toString()<br/>toRaw()"]
    end
    
    subgraph DataResources["Data Resources"]
        GDT["Behemotx32.gdt<br/>Behemotx64.gdt"]
        GuidDB["guids-db.ini"]
        MetaBlock["metaBlock<br/>Memory Block"]
    end
    
    AbstractAnalyzer --> EfiSeekAnalyzer
    FlatProgramAPI --> EfiUtils
    EfiUtils --> EfiSeek
    
    EfiSeekAnalyzer -->|"instantiates"| EfiSeek
    EfiSeekAnalyzer -->|"loads"| GDT
    
    EfiSeek -->|"uses"| VarnodeConverter
    EfiSeek -->|"creates"| FuncParamForwarding
    EfiSeek -->|"identifies"| Guid
    EfiSeek -->|"parses"| GuidDB
    EfiSeek -->|"reads/writes"| MetaBlock
    
    FuncParamForwarding -->|"uses"| DecompInterface
    FuncParamForwarding -->|"uses"| EfiUtils
    
    Program -->|"analyzed by"| EfiSeekAnalyzer
```

**Analysis Flow:**

1. Ghidra invokes `EfiSeekAnalyzer.canAnalyze()` to validate PE format and subsystem code
2. If valid, `EfiSeekAnalyzer.added()` instantiates `EfiSeek` with selected GDT file
3. `EfiSeek` loads UEFI type definitions and GUID database during construction
4. Sequential analysis methods execute: `updateMemBlockPermission()`, `findGuids()`, `forwardSystemTable()`, `defineUefiFunctions()`
5. Analysis results are consolidated into JSON and stored in `metaBlock` memory block

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138](), [src/main/java/efiSeek/EfiSeek.java:76-106]()

## Class Architecture

The inheritance hierarchy and composition relationships define the structural organization:

```mermaid
classDiagram
    class AbstractAnalyzer {
        <<Ghidra Framework>>
        +canAnalyze() boolean
        +added() boolean
    }
    
    class FlatProgramAPI {
        <<Ghidra Framework>>
        +createData()
        +createLabel()
        +getFunctionAt()
    }
    
    class EfiSeekAnalyzer {
        -String gdtFileName
        -NTHeader ntHeader
        +canAnalyze() boolean
        +added() boolean
    }
    
    class EfiUtils {
        <<abstract>>
        +defineData()
        +defineVar()
        +createFunctionFormDifinition()
        +getEntryPoint()
        +readAddr()
    }
    
    class EfiSeek {
        -Memory mem
        -HashMap~String,String~ guids
        -JSONObject meta
        -VarnodeConverter varnodeConverter
        +findGuids()
        +defineUefiFunctions()
        +forwardSystemTable()
        +updateMemBlockPermission()
        -locateProtocol()
        -installProtocol()
        -Reg2()
        -childIterReg()
        -createMeta()
        -saveMeta()
        -getMeta()
    }
    
    class FuncParamForwarding {
        -DecompInterface decomp
        -HashSet~String~ functions
        +forward()
    }
    
    class VarnodeConverter {
        -Address addr
        -Variable finalVar
        -ArrayList~Long~ offset
        +newVarnode()
        +isGlobal()
        +isLocal()
        +isRef()
    }
    
    class Guid {
        -int data1
        -short data2
        -short data3
        -byte[] data4
        +Guid(byte[])
        +Guid(String)
        +toString()
        +toRaw()
    }
    
    AbstractAnalyzer <|-- EfiSeekAnalyzer
    FlatProgramAPI <|-- EfiUtils
    EfiUtils <|-- EfiSeek
    
    EfiSeekAnalyzer --> EfiSeek : creates
    EfiSeek --> VarnodeConverter : uses
    EfiSeek --> FuncParamForwarding : creates
    EfiSeek --> Guid : identifies
    FuncParamForwarding --> EfiUtils : inherits from
```

**Design Patterns:**

- **Template Method**: `EfiSeekAnalyzer.added()` defines the analysis sequence skeleton, delegating specialized operations to `EfiSeek`
- **Strategy**: Analysis components (`VarnodeConverter`, `FuncParamForwarding`) provide interchangeable algorithms for specific tasks
- **Facade**: `EfiUtils` simplifies Ghidra's complex API into domain-specific operations

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-50](), [src/main/java/efiSeek/EfiUtils.java:46](), [src/main/java/efiSeek/EfiSeek.java:54-72]()

## Data Flow and Analysis Pipeline

Data flows through efiSeek in distinct phases, from binary input to annotated Ghidra program and persistent metadata:

```mermaid
flowchart LR
    subgraph Input
        PE["PE Binary"]
        GDT_Files["GDT Archives"]
        GUID_DB["guids-db.ini"]
    end
    
    subgraph Validation
        canAnalyze["EfiSeekAnalyzer<br/>canAnalyze()"]
        PECheck{"PE Subsystem<br/>10-13?"}
    end
    
    subgraph Initialization
        added["EfiSeekAnalyzer<br/>added()"]
        SetImageBase["Set Image Base<br/>0x80000000"]
        LoadGDT["Load UEFI Types"]
        ParseGUIDs["Parse GUID DB"]
    end
    
    subgraph CoreAnalysis["Core Analysis Methods"]
        UpdatePerms["updateMemBlockPermission()"]
        FindGUIDs["findGuids()"]
        ForwardST["forwardSystemTable()"]
        DefineUEFI["defineUefiFunctions()"]
    end
    
    subgraph Output
        Annotations["Ghidra Annotations<br/>Functions, Data, Labels"]
        MetaJSON["JSON Metadata"]
        MetaBlock_Out["metaBlock<br/>Memory Block"]
    end
    
    PE --> canAnalyze
    canAnalyze --> PECheck
    PECheck -->|Valid| added
    PECheck -->|Invalid| Reject[Rejected]
    
    added --> SetImageBase
    SetImageBase --> LoadGDT
    GDT_Files --> LoadGDT
    LoadGDT --> ParseGUIDs
    GUID_DB --> ParseGUIDs
    
    ParseGUIDs --> UpdatePerms
    UpdatePerms --> FindGUIDs
    FindGUIDs --> ForwardST
    ForwardST --> DefineUEFI
    
    DefineUEFI --> Annotations
    DefineUEFI --> MetaJSON
    MetaJSON --> MetaBlock_Out
```

**Phase Descriptions:**

| Phase | Methods | Purpose |
|-------|---------|---------|
| Validation | `canAnalyze()` [EfiSeekAnalyzer.java:58-89]() | Filters non-UEFI binaries |
| Initialization | `added()` [EfiSeekAnalyzer.java:97-138]() | Configures architecture-specific settings |
| Memory Setup | `updateMemBlockPermission()` [EfiSeek.java:749-759]() | Enables write permissions for all blocks |
| GUID Scanning | `findGuids()` [EfiSeek.java:134-214]() | Identifies protocol GUIDs and SMI types |
| Parameter Tracking | `forwardSystemTable()` [EfiSeek.java:739-747]() | Propagates SystemTable pointer |
| Function Analysis | `defineUefiFunctions()` [EfiSeek.java:592-691]() | Decompiles functions, matches API patterns |
| Metadata Storage | `createMeta()`, `saveMeta()` [EfiSeek.java:693-737]() | Persists results to `metaBlock` |

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138](), [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## UEFI Construct Detection Strategy

efiSeek employs multiple detection techniques to identify UEFI constructs within firmware binaries:

```mermaid
graph TB
    subgraph MemoryScan["Memory Scanning"]
        FindGUIDs["findGuids()<br/>Scan for 16-byte patterns"]
        GUIDMatch{"Match against<br/>guids-db.ini?"}
    end
    
    subgraph PcodeAnalysis["Pcode Analysis"]
        DefineUEFI["defineUefiFunctions()<br/>Decompile all functions"]
        FindCALLIND["Find CALLIND opcodes"]
        MatchType{"Match function<br/>pointer type?"}
    end
    
    subgraph ConstructHandlers["Construct Handlers"]
        LocateProto["locateProtocol()<br/>LOCATE_PROTOCOL"]
        InstallProto["installProtocol()<br/>INSTALL_PROTOCOL_INTERFACE"]
        Reg2["Reg2()<br/>Hardware/Software SMI"]
        ChildReg["childIterReg()<br/>INTERRUPT_REGISTER"]
        RegNotify["regProtocolNotify()<br/>REGISTER_PROTOCOL_NOTIFY"]
    end
    
    subgraph Results
        SMICategory["SMI Categorization<br/>hwSmi, swSmi, childSmi"]
        ProtocolMeta["Protocol Metadata<br/>locateProtocol, installProtocol"]
        FuncAnnotations["Function Signatures<br/>Data Type Definitions"]
    end
    
    FindGUIDs --> GUIDMatch
    GUIDMatch -->|Yes| SMICategory
    GUIDMatch -->|No| Skip1[Skip]
    
    DefineUEFI --> FindCALLIND
    FindCALLIND --> MatchType
    
    MatchType -->|"EFI_LOCATE_PROTOCOL"| LocateProto
    MatchType -->|"EFI_INSTALL_PROTOCOL_INTERFACE"| InstallProto
    MatchType -->|"*_REGISTER2"| Reg2
    MatchType -->|"EFI_SMM_INTERRUPT_REGISTER"| ChildReg
    MatchType -->|"EFI_REGISTER_PROTOCOL_NOTIFY"| RegNotify
    
    LocateProto --> ProtocolMeta
    InstallProto --> ProtocolMeta
    Reg2 --> SMICategory
    ChildReg --> SMICategory
    RegNotify --> FuncAnnotations
    
    ProtocolMeta --> FuncAnnotations
    SMICategory --> FuncAnnotations
```

**Detection Methods:**

1. **Pattern Matching**: `findGuids()` scans memory in 4-byte increments, reading 16-byte sequences and comparing against the parsed GUID database [EfiSeek.java:134-214]()

2. **Type-Based Matching**: `defineUefiFunctions()` decompiles all functions, iterates through Pcode operations to find `CALLIND` opcodes, and checks if the function pointer's data type name matches known UEFI API patterns [EfiSeek.java:592-691]()

3. **Parameter Analysis**: Once an API call is identified, specialized handlers (`locateProtocol()`, `installProtocol()`, `Reg2()`, etc.) use `VarnodeConverter` to interpret parameters and extract semantic information

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:592-691](), [src/main/java/efiSeek/EfiSeek.java:247-290](), [src/main/java/efiSeek/EfiSeek.java:353-435]()

## Integration with Ghidra Framework

efiSeek integrates tightly with Ghidra's extension points and APIs:

**Extension Points:**

| Ghidra API | efiSeek Usage | Implementation |
|------------|---------------|----------------|
| `AbstractAnalyzer` | Plugin registration and lifecycle | `EfiSeekAnalyzer` extends this class [EfiSeekAnalyzer.java:41]() |
| `FlatProgramAPI` | Program manipulation helpers | `EfiUtils` extends this class [EfiUtils.java:46]() |
| `DecompInterface` | Function decompilation | Used in `defineUefiFunctions()` [EfiSeek.java:594]() |
| `HighFunction` | Pcode IR access | Accessed via `DecompileResults` [EfiSeek.java:606]() |
| `DataTypeManager` | Type definition management | Loads GDT archives [EfiSeek.java:84-90]() |
| `MemoryBlock` | Custom memory regions | `metaBlock` storage [EfiSeek.java:706-737]() |

**Analysis Registration:**

efiSeek registers as a `BYTE_ANALYZER` type analyzer [EfiSeekAnalyzer.java:48-49](), meaning it analyzes raw byte content rather than higher-level constructs. The `getDefaultEnablement()` method returns `true`, making the analyzer run automatically on all applicable programs [EfiSeekAnalyzer.java:53-55]().

**Program Modification:**

All program modifications occur through Ghidra's transaction system. `EfiUtils` provides convenience methods that handle transaction management implicitly:
- `defineData()` creates typed data definitions [EfiUtils.java:48-83]()
- `defineVar()` sets variable names and types [EfiUtils.java:85-90]()
- `createFunctionFormDifinition()` creates or updates function signatures [EfiUtils.java:134-165]()

Sources: [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-55](), [src/main/java/efiSeek/EfiUtils.java:46-165](), [src/main/java/efiSeek/EfiSeek.java:84-90](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## Metadata Persistence Architecture

Analysis results are stored in a custom memory block for persistence and automation:

```mermaid
flowchart TB
    subgraph AnalysisPhase["Analysis Phase"]
        LocateProtoJSON["locateProtocol<br/>JSONObject"]
        InstallProtoJSON["installProtocol<br/>JSONObject"]
        InterruptsJSON["interrupts<br/>JSONObject"]
        ChildSmiJSON["childSmi<br/>JSONObject"]
        SwSmiJSON["swSmi<br/>JSONObject"]
        HwSmiJSON["hwSmi<br/>JSONObject"]
    end
    
    subgraph Consolidation["createMeta()"]
        MetaJSON["meta<br/>JSONObject"]
    end
    
    subgraph Persistence["saveMeta()"]
        MetaBlock["metaBlock<br/>Memory Block<br/>Address: 0x0<br/>Overlay"]
    end
    
    subgraph Retrieval["getMeta()"]
        ReadBlock["Read metaBlock bytes"]
        ParseJSON["Parse JSON string"]
        PopulateObjects["Populate member variables"]
    end
    
    LocateProtoJSON --> MetaJSON
    InstallProtoJSON --> MetaJSON
    InterruptsJSON --> MetaJSON
    
    ChildSmiJSON --> InterruptsJSON
    SwSmiJSON --> InterruptsJSON
    HwSmiJSON --> InterruptsJSON
    
    MetaJSON --> MetaBlock
    
    MetaBlock --> ReadBlock
    ReadBlock --> ParseJSON
    ParseJSON --> PopulateObjects
```

**Metadata Lifecycle:**

1. **Accumulation**: During analysis, methods like `locateProtocol()` and `Reg2()` populate individual `JSONObject` instances with discoveries [EfiSeek.java:285-289](), [EfiSeek.java:424-434]()

2. **Consolidation**: `createMeta()` merges all JSON objects into a hierarchical structure [EfiSeek.java:693-703]()

3. **Serialization**: `saveMeta()` converts the JSON to a byte array and creates an overlay memory block named "metaBlock" at address `0x0` [EfiSeek.java:727-737]()

4. **Deserialization**: On subsequent runs, `getMeta()` checks for existing `metaBlock`, reads its bytes, and reconstructs the JSON objects [EfiSeek.java:705-725]()

This design enables incremental analysis (results persist across Ghidra sessions) and headless automation (scripts can read metadata without re-analyzing).

Sources: [src/main/java/efiSeek/EfiSeek.java:63-69](), [src/main/java/efiSeek/EfiSeek.java:693-737]()

---

