<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 6 Data Resources · fetched 2026-11-16 -->

# Data Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Behemotx32.gdt](data/Behemotx32.gdt)
- [data/Behemotx64.gdt](data/Behemotx64.gdt)
- [data/guids-db.ini](data/guids-db.ini)

</details>



## Purpose and Scope

This page documents the external data files that provide UEFI domain knowledge to efiSeek's analysis engine. These resources enable the analyzer to interpret raw binary data as meaningful UEFI constructs by supplying:

- **Type definitions**: Structure layouts for UEFI data types
- **Protocol mappings**: GUID-to-name associations for protocol identification

For information about how these resources are consumed during analysis, see [Analysis Pipeline](#2.1). For details on GUID identification and protocol detection algorithms, see [UEFI Construct Identification System](#3.2).

## Overview

efiSeek's semantic analysis capabilities depend on two categories of data resources:

| Resource Type | Files | Purpose |
|---------------|-------|---------|
| **Type Definition Archives** | `Behemotx32.gdt`, `Behemotx64.gdt` | Provide Ghidra Data Type definitions for UEFI structures |
| **GUID Database** | `guids-db.ini` | Map 128-bit protocol GUIDs to human-readable names and categories |

These resources transform generic binary analysis into UEFI-aware reverse engineering by enabling:
- Proper data structure interpretation in memory
- Human-readable protocol names instead of raw GUID bytes
- Automatic SMI handler type categorization
- Typed function parameters and local variables

**Sources**: High-level architecture Diagram 1, [data/Behemotx32.gdt]()

## Resource Loading Pipeline

The following diagram illustrates how data resources are selected and loaded during analyzer initialization:

**Resource Selection and Loading Flow**

```mermaid
flowchart TB
    subgraph Input["Analysis Inputs"]
        Binary["UEFI PE Binary"]
        GDT32["data/Behemotx32.gdt"]
        GDT64["data/Behemotx64.gdt"]
        GuidDB["data/guids-db.ini"]
    end
    
    subgraph Detection["Architecture Detection"]
        ReadPE["Read PE Header"]
        ArchCheck{"Machine Type?"}
    end
    
    subgraph Loading["Resource Loading"]
        SelectGDT["Select Architecture-Specific GDT"]
        LoadGDT["Load GDT into DataTypeManager"]
        ParseGuid["Parse GUID Database into HashMap"]
    end
    
    subgraph Analysis["Analysis Usage"]
        TypeOps["Structure Typing Operations<br/>defineData, defineVar"]
        GuidOps["GUID Matching Operations<br/>findGuids, categorization"]
    end
    
    Binary --> ReadPE
    ReadPE --> ArchCheck
    
    ArchCheck -->|"IMAGE_FILE_MACHINE_AMD64"| GDT64
    ArchCheck -->|"IMAGE_FILE_MACHINE_I386"| GDT32
    
    GDT64 --> SelectGDT
    GDT32 --> SelectGDT
    SelectGDT --> LoadGDT
    
    GuidDB --> ParseGuid
    
    LoadGDT --> TypeOps
    ParseGuid --> GuidOps
```

**Sources**: [EfiSeekAnalyzer](), [EfiSeek](), High-level architecture Diagram 2

## GDT Type Definition Archives

### Purpose and File Locations

Ghidra Data Type (GDT) archives provide pre-compiled UEFI structure definitions that enable semantic memory interpretation. efiSeek includes two architecture-specific archives in the `data/` directory:

| File Path | Architecture | Target Platform | Pointer Size |
|-----------|--------------|-----------------|--------------|
| `data/Behemotx32.gdt` | I386 (x86) | 32-bit UEFI | 4 bytes |
| `data/Behemotx64.gdt` | AMD64 (x86-64) | 64-bit UEFI | 8 bytes |

The analyzer automatically selects the appropriate archive based on the PE binary's machine type field.

**Sources**: [data/Behemotx32.gdt](), [EfiSeekAnalyzer]()

### Architecture Selection Logic

**Architecture-Based GDT Selection**

```mermaid
flowchart LR
    PEFile["UEFI PE Binary"] --> ReadMachine["Read PE Header<br/>Machine Field"]
    
    ReadMachine --> CheckType{"Machine Type?"}
    
    CheckType -->|"0x8664<br/>(AMD64)"| SetAMD64["gdtFileName =<br/>'Behemotx64.gdt'"]
    CheckType -->|"0x14C<br/>(I386)"| SetI386["gdtFileName =<br/>'Behemotx32.gdt'"]
    
    SetAMD64 --> LoadArchive["Load GDT Archive<br/>into DataTypeManager"]
    SetI386 --> LoadArchive
    
    LoadArchive --> Available["Type Definitions<br/>Available for Analysis"]
```

The selection occurs in `EfiSeekAnalyzer.added()` during analyzer initialization, before any analysis operations begin.

**Sources**: [EfiSeekAnalyzer](), High-level architecture Diagram 2

### Type Definition Categories

GDT archives contain comprehensive UEFI structure definitions organized by subsystem:

| Category | Representative Types | Usage in Analysis |
|----------|---------------------|-------------------|
| **System Tables** | `EFI_SYSTEM_TABLE`, `EFI_BOOT_SERVICES`, `EFI_RUNTIME_SERVICES` | Typing SystemTable pointers passed to entry points |
| **Protocol Interfaces** | `EFI_LOADED_IMAGE_PROTOCOL`, `EFI_DEVICE_PATH_PROTOCOL`, `EFI_SMM_SW_DISPATCH2_PROTOCOL` | Typing protocol interface pointers from `LOCATE_PROTOCOL` calls |
| **SMI Handlers** | `EFI_SMM_GPI_DISPATCH2_PROTOCOL`, `EFI_SMM_USB_DISPATCH2_PROTOCOL` | Identifying and categorizing SMI handler registration |
| **Fundamental Types** | `EFI_GUID`, `EFI_STATUS`, `EFI_HANDLE`, `EFI_PHYSICAL_ADDRESS` | Basic UEFI data type interpretation |
| **Service Functions** | Function pointer typedefs for Boot Services and Runtime Services | Typing indirect calls through service tables |

**Sources**: High-level architecture Diagram 4

### Type Application in Analysis

**Type Definition Usage Flow**

```mermaid
flowchart TB
    subgraph Loaded["Loaded Type Definitions"]
        SysTable["EFI_SYSTEM_TABLE"]
        BootSvc["EFI_BOOT_SERVICES"]
        Protocol["Protocol Interface Types"]
        Handler["SMI Handler Types"]
    end
    
    subgraph Operations["EfiUtils Operations"]
        DefineData["defineData<br/>Apply structure to memory address"]
        DefineVar["defineVar<br/>Type function variables"]
        CreateFunc["createFunctionFromDefinition<br/>Apply function signatures"]
    end
    
    subgraph Results["Typed Results"]
        TypedMem["Typed Memory Regions<br/>e.g., EFI_SYSTEM_TABLE @ 0x80001000"]
        TypedVars["Typed Local Variables<br/>e.g., local_10: EFI_HANDLE"]
        TypedParams["Typed Function Parameters<br/>e.g., param_1: EFI_SYSTEM_TABLE*"]
    end
    
    SysTable --> DefineData
    BootSvc --> DefineVar
    Protocol --> CreateFunc
    Handler --> DefineData
    
    DefineData --> TypedMem
    DefineVar --> TypedVars
    CreateFunc --> TypedParams
```

**Sources**: [EfiUtils](), [EfiSeek.defineUefiFunctions]()

### Loading Process

The GDT loading sequence occurs during `EfiSeekAnalyzer.added()`:

1. **PE Validation**: Verify subsystem type is 10-13 (UEFI subsystems)
2. **Architecture Detection**: Read PE header to identify machine type (AMD64 vs I386)
3. **GDT Selection**: Set `gdtFileName` field to `"Behemotx32.gdt"` or `"Behemotx64.gdt"`
4. **Archive Import**: Call Ghidra's `DataTypeManager` to open and import the selected archive
5. **Availability**: All type definitions become queryable and applicable via `DataTypeManager.getDataType()`

**Sources**: [EfiSeekAnalyzer](), High-level architecture Diagram 2

### Type Definition Impact Examples

Concrete examples of how GDT definitions transform analysis output:

| Analysis Scenario | Without GDT Types | With GDT Types |
|-------------------|-------------------|----------------|
| SystemTable parameter | `param_1: undefined8` | `param_1: EFI_SYSTEM_TABLE*` |
| Memory structure | `byte[120] @ 0x80001000` | `EFI_SYSTEM_TABLE SystemTable @ 0x80001000` |
| Protocol interface pointer | `DAT_80002000: undefined8` | `SwDispatch: EFI_SMM_SW_DISPATCH2_PROTOCOL*` |
| Boot Services call | `(*param_1[0x18])()` | `SystemTable->BootServices->LocateProtocol()` |
| Local variable | `local_20: undefined8` | `local_20: EFI_HANDLE` |

These typed representations enable analysts to understand code intent without consulting UEFI specifications.

**Sources**: [EfiUtils.defineData](), [EfiUtils.defineVar](), [EfiUtils.createFunctionFromDefinition]()

## GUID Database

### Purpose and Format

The `guids-db.ini` file maps 128-bit UEFI protocol GUIDs to human-readable metadata. This database enables:

- Protocol identification during binary scanning
- Automatic SMI handler type categorization (Hardware/Software/Child)
- Descriptive labeling of protocol references in disassembly

The file uses INI-style formatting with GUID strings as section headers.

**Sources**: [EfiSeek](), High-level architecture Diagram 1

### File Structure

**INI Format Schema**:

```
[GUID_STRING]
name = PROTOCOL_NAME
description = Protocol description text
type = Category (HwSmi | SwSmi | Child | Protocol)
```

**Illustrative Examples** (structure reference):

```
[290CB0A0-6E54-4B7E-A73A-9935ED0DA842]
name = EFI_SMM_SW_DISPATCH2_PROTOCOL
description = Software SMI dispatch protocol
type = SwSmi

[7300C4A1-43F2-4017-A51B-C81A7F40585B]
name = EFI_SMM_GPI_DISPATCH2_PROTOCOL
description = General Purpose Input SMI dispatch
type = HwSmi

[B65694CC-09E3-4C3B-B5CD-05F4F4D6A4D7]
name = EFI_SMM_SX_DISPATCH2_PROTOCOL
description = Sx sleep state SMI dispatch
type = HwSmi
```

**Sources**: [EfiSeek.findGuids](), High-level architecture Diagram 4

### GUID Representation

**GUID Structure Layout**

```mermaid
graph TB
    subgraph GUID["128-bit GUID Structure (16 bytes)"]
        Data1["data1: 4 bytes<br/>(uint32)"]
        Data2["data2: 2 bytes<br/>(uint16)"]
        Data3["data3: 2 bytes<br/>(uint16)"]
        Data4["data4: 8 bytes<br/>(byte array)"]
    end
    
    subgraph Memory["Memory Representation"]
        Bytes["XX XX XX XX XX XX XX XX<br/>XX XX XX XX XX XX XX XX"]
    end
    
    subgraph String["String Representation"]
        Format["XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"]
    end
    
    Memory --> Data1
    Memory --> Data2
    Memory --> Data3
    Memory --> Data4
    
    Data1 --> Format
    Data2 --> Format
    Data3 --> Format
    Data4 --> Format
```

The `Guid` class handles conversion between byte arrays and string representations for database lookups.

**Sources**: [Guid](), [EfiSeek.findGuids]()

### Scanning and Matching Process

**GUID Discovery and Database Lookup Flow**

```mermaid
flowchart TB
    subgraph Scanning["Memory Scanning"]
        Binary["Firmware Binary<br/>Memory Image"]
        Search["Scan for 16-byte<br/>GUID Patterns"]
    end
    
    subgraph Parsing["GUID Parsing"]
        ExtractBytes["Extract GUID Bytes<br/>from Memory"]
        CreateGuid["Instantiate Guid Object<br/>Parse data1-data4 fields"]
        ToString["Convert to String<br/>Format: XXXXXXXX-XXXX-XXXX..."]
    end
    
    subgraph Database["Database Lookup"]
        HashMap["guids HashMap<br/>&lt;String, String&gt;"]
        Lookup{"GUID String<br/>in HashMap?"}
    end
    
    subgraph Categorization["Result Categorization"]
        GetName["Extract Protocol Name"]
        CheckType{"Analyze Type Field"}
        
        HwSmi["Hardware SMI<br/>interrupts.hwSmi"]
        SwSmi["Software SMI<br/>interrupts.swSmi"]
        Child["Child Interrupt<br/>interrupts.child"]
        Std["Standard Protocol<br/>locateProtocol/installProtocol"]
    end
    
    Binary --> Search
    Search --> ExtractBytes
    ExtractBytes --> CreateGuid
    CreateGuid --> ToString
    
    ToString --> Lookup
    HashMap --> Lookup
    
    Lookup -->|"Match Found"| GetName
    Lookup -->|"No Match"| UnknownGUID["Unknown GUID<br/>Display raw hex"]
    
    GetName --> CheckType
    
    CheckType -->|"GPI_DISPATCH, USB_DISPATCH, etc."| HwSmi
    CheckType -->|"SW_DISPATCH2"| SwSmi
    CheckType -->|"INTERRUPT_REGISTER"| Child
    CheckType -->|"Other"| Std
```

**Sources**: [EfiSeek.findGuids](), [Guid](), High-level architecture Diagram 4

### Database Loading

The GUID database is loaded during `EfiSeek` object construction:

1. **File Reading**: Read `data/guids-db.ini` from extension resources
2. **INI Parsing**: Parse sections and key-value pairs
3. **HashMap Construction**: Build `HashMap<String, String>` where:
   - Key: GUID string (e.g., `"290CB0A0-6E54-4B7E-A73A-9935ED0DA842"`)
   - Value: Protocol name (e.g., `"EFI_SMM_SW_DISPATCH2_PROTOCOL"`)
4. **Analysis Usage**: HashMap queried during `findGuids()` memory scan

**Sources**: [EfiSeek]()

### SMI Handler Type Categorization

The database enables automatic SMI handler categorization based on protocol name patterns:

**SMI Type Classification Rules**

| SMI Category | Protocol Name Contains | Metadata Field | Example Protocols |
|--------------|------------------------|----------------|-------------------|
| **Hardware SMI** | `GPI_DISPATCH`, `ICHN_DISPATCH`, `IO_TRAP_DISPATCH`, `PERIODIC_TIMER_DISPATCH`, `POWER_BUTTON_DISPATCH`, `S5_SLEEP_DISPATCH`, `SX_DISPATCH`, `USB_DISPATCH` | `interrupts.hwSmi` | GPI, USB, Power Button handlers |
| **Software SMI** | `SW_DISPATCH2` | `interrupts.swSmi` | Software-triggered SMIs |
| **Child Interrupt** | `INTERRUPT_REGISTER` | `interrupts.child` | Child SMI registrations |
| **Standard Protocol** | Other patterns | `locateProtocol`, `installProtocol` | Non-SMI protocols |

This categorization feeds the metadata storage system and enables the `TransferEfiFilesToProject` script to sort modules by SMI type.

**Sources**: [EfiSeek.findGuids](), [TransferEfiFilesToProject](), High-level architecture Diagram 4

### Protocol Identification Points

GUID database lookups occur at multiple analysis stages:

**GUID Lookup Integration Points**

```mermaid
flowchart TB
    subgraph Discovery["GUID Discovery Methods"]
        MemScan["Memory Scanning<br/>findGuids method<br/>Scans for 16-byte patterns"]
        LocateAPI["LOCATE_PROTOCOL Analysis<br/>Pcode pattern matching<br/>Extracts GUID parameter"]
        InstallAPI["INSTALL_PROTOCOL Analysis<br/>Pcode pattern matching<br/>Extracts GUID parameter"]
    end
    
    subgraph Database["GUID Database"]
        HashMap["HashMap&lt;String, String&gt;<br/>guids field"]
        Lookup["Lookup Protocol Name<br/>by GUID string"]
    end
    
    subgraph Output["Analysis Output"]
        Labels["Apply Labels<br/>Set protocol names<br/>at memory addresses"]
        
        LocateMeta["locateProtocol JSON<br/>Store GUID-address pairs"]
        InstallMeta["installProtocol JSON<br/>Store GUID-address pairs"]
        InterruptMeta["interrupts JSON<br/>Categorize by SMI type"]
    end
    
    MemScan --> Lookup
    LocateAPI --> Lookup
    InstallAPI --> Lookup
    
    HashMap --> Lookup
    
    Lookup --> Labels
    Lookup --> LocateMeta
    Lookup --> InstallMeta
    Lookup --> InterruptMeta
```

**Sources**: [EfiSeek.findGuids](), [EfiSeek.defineUefiFunctions](), High-level architecture Diagrams 4 and 5

## Resource File Packaging

### Directory Structure

Data resources are packaged within the efiSeek Ghidra extension directory:

```
efiSeek/
├── data/
│   ├── Behemotx32.gdt       # I386 UEFI type definitions
│   ├── Behemotx64.gdt       # AMD64 UEFI type definitions
│   └── guids-db.ini         # GUID-to-protocol mapping database
├── ghidra_scripts/
│   └── TransferEfiFilesToProject.java
└── src/
    └── main/java/efiseek/
        ├── EfiSeekAnalyzer.java
        ├── EfiSeek.java
        ├── EfiUtils.java
        └── ...
```

**Sources**: Project structure

### Resource Access Patterns

| Resource Type | Access Method | Component | Phase |
|---------------|---------------|-----------|-------|
| GDT Archives | `Program.getDataTypeManager().openDataTypeArchive(gdtFileName)` | `EfiSeekAnalyzer` | Initialization (`added()`) |
| GUID Database | Read from extension resources via classpath | `EfiSeek` | Constructor |

**Sources**: [EfiSeekAnalyzer](), [EfiSeek]()

## Integration with Analysis Pipeline

### Type Definition Application Flow

**GDT Types in Analysis Pipeline**

```mermaid
flowchart TB
    subgraph Init["Initialization Phase"]
        LoadGDT["Load GDT Archive<br/>EfiSeekAnalyzer.added"]
        TypesAvailable["DataTypeManager<br/>contains UEFI types"]
    end
    
    subgraph Setup["Setup Phase"]
        SetBase["Set Image Base<br/>0x80000000"]
        UpdatePerms["Update Memory<br/>Block Permissions"]
    end
    
    subgraph Analysis["Analysis Phases"]
        SysTableFwd["System Table Forwarding<br/>Type: EFI_SYSTEM_TABLE*<br/>FuncParamForwarding"]
        
        DefineFunc["Define UEFI Functions<br/>Type protocol parameters<br/>EfiSeek.defineUefiFunctions"]
        
        DefineStruct["Define Structures<br/>Type memory regions<br/>EfiUtils.defineData"]
    end
    
    subgraph Output["Typed Output"]
        TypedProg["Ghidra Program<br/>with UEFI types applied"]
    end
    
    LoadGDT --> TypesAvailable
    TypesAvailable --> SetBase
    SetBase --> UpdatePerms
    UpdatePerms --> SysTableFwd
    SysTableFwd --> DefineFunc
    DefineFunc --> DefineStruct
    DefineStruct --> TypedProg
```

**Sources**: [EfiSeekAnalyzer](), [EfiSeek](), [FuncParamForwarding](), High-level architecture Diagram 2

### GUID Database Application Flow

**GUID Database in Analysis Pipeline**

```mermaid
flowchart TB
    subgraph Init["Initialization Phase"]
        ParseDB["Parse guids-db.ini<br/>EfiSeek constructor"]
        BuildHashMap["Build HashMap<br/>&lt;String, String&gt;"]
    end
    
    subgraph Scanning["GUID Scanning Phase"]
        MemScan["Scan Memory<br/>16-byte patterns<br/>EfiSeek.findGuids"]
        Lookup["Lookup in HashMap<br/>Match GUID strings"]
        Categorize["Categorize by<br/>protocol name pattern"]
    end
    
    subgraph Metadata["Metadata Generation"]
        BuildJSON["Build JSON Objects<br/>locateProtocol, installProtocol<br/>interrupts.hwSmi/swSmi/child"]
        CreateMeta["Consolidate to<br/>meta JSON object<br/>EfiSeek.createMeta"]
    end
    
    subgraph Storage["Persistent Storage"]
        SerializeMeta["Serialize JSON<br/>to metaBlock<br/>Memory block @ 0x0"]
    end
    
    ParseDB --> BuildHashMap
    BuildHashMap --> MemScan
    MemScan --> Lookup
    Lookup --> Categorize
    Categorize --> BuildJSON
    BuildJSON --> CreateMeta
    CreateMeta --> SerializeMeta
```

**Sources**: [EfiSeek.findGuids](), [EfiSeek.createMeta](), High-level architecture Diagrams 4 and 5

## Data Resource Dependencies

### Analysis Capability Matrix

The following table shows which efiSeek analysis capabilities require each data resource:

| Analysis Capability | Requires GDT | Requires GUID DB | Primary Code Reference |
|---------------------|--------------|------------------|------------------------|
| Memory structure typing | ✓ | - | `EfiUtils.defineData()` |
| Function parameter typing | ✓ | - | `EfiUtils.defineVar()` |
| Function signature definition | ✓ | - | `EfiUtils.createFunctionFromDefinition()` |
| GUID pattern identification | - | ✓ | `EfiSeek.findGuids()` |
| Protocol name resolution | - | ✓ | `EfiSeek.findGuids()` via HashMap lookup |
| SMI handler categorization | - | ✓ | `EfiSeek.findGuids()` pattern matching |
| System table forwarding | ✓ | - | `FuncParamForwarding.forward()` |
| Protocol API call detection | ✓ | ✓ | `EfiSeek.defineUefiFunctions()` |
| Module organization by SMI type | - | ✓ | `TransferEfiFilesToProject.run()` |

**Sources**: [EfiUtils](), [EfiSeek](), [FuncParamForwarding](), [TransferEfiFilesToProject]()

### Missing Resource Handling

Impact of missing or corrupted data resources:

| Resource State | Analysis Impact | Fallback Behavior |
|----------------|-----------------|-------------------|
| GDT file missing | **Degraded**: No type information applied | Analysis continues with `undefined` types; memory shown as byte arrays |
| GDT file corrupted | **Failure**: DataTypeManager import fails | Analyzer may abort or proceed without types (implementation-dependent) |
| GUID DB missing | **Degraded**: No protocol name resolution | GUIDs displayed in raw hexadecimal format; SMI categorization fails |
| GUID DB corrupted | **Degraded**: Partial name resolution | Only successfully parsed entries available; unparsed GUIDs shown as hex |

**Sources**: [EfiSeekAnalyzer.canAnalyze](), [EfiSeek]()

## Extending Data Resources

### Adding New Type Definitions

To extend GDT archives with additional UEFI structure definitions:

1. **Open Archive**: Load `data/Behemotx32.gdt` or `data/Behemotx64.gdt` in Ghidra's Data Type Manager window
2. **Add Structures**: Create new structure definitions via Ghidra GUI or import from C header files
3. **Save Archive**: Export modified archive, overwriting original GDT file
4. **Rebuild Extension**: Run Gradle build to package updated GDT into extension
5. **Distribution**: New types automatically available in future analyses using the updated extension

**Important**: Maintain separate 32-bit and 64-bit definitions, as pointer sizes differ.

**Sources**: Ghidra Data Type Manager documentation

### Adding New GUID Mappings

To extend the GUID database with additional protocol definitions:

1. **Locate GUID Value**: Identify the 128-bit GUID from UEFI specification or vendor documentation
2. **Format as String**: Convert to standard format `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`
3. **Edit Database**: Add new INI section to `data/guids-db.ini`:
   ```
   [NEW-GUID-VALUE-HERE]
   name = PROTOCOL_NAME
   description = Protocol description
   type = Protocol | HwSmi | SwSmi | Child
   ```
4. **Rebuild Extension**: Package updated database into extension
5. **Verification**: Test with firmware containing the new GUID to verify recognition

**SMI Type Classification**: Set `type` field appropriately:
- Use `HwSmi` for hardware SMI dispatch protocols (GPI, USB, Power Button, etc.)
- Use `SwSmi` for software SMI dispatch protocols (SW_DISPATCH2)
- Use `Child` for child interrupt registration protocols (INTERRUPT_REGISTER)
- Use `Protocol` for standard non-SMI protocols

**Sources**: [EfiSeek.findGuids](), High-level architecture Diagram 4

### Database Schema Extensions

To add additional metadata fields to GUID entries:

1. Modify `data/guids-db.ini` format to include new keys
2. Update `EfiSeek` constructor to parse new fields
3. Extend metadata JSON structure to store new fields
4. Update consumers (e.g., `TransferEfiFilesToProject`) to use new metadata

This requires code modifications beyond simple data file updates.

**Sources**: [EfiSeek](), [TransferEfiFilesToProject]()

## Summary

Data resources form the knowledge layer that enables efiSeek's UEFI-aware analysis capabilities:

- **GDT Type Archives** (`Behemotx32.gdt`, `Behemotx64.gdt`): Provide architecture-specific UEFI structure definitions that enable semantic interpretation of memory and function parameters
- **GUID Database** (`guids-db.ini`): Maps 128-bit protocol GUIDs to human-readable names and enables automatic SMI handler categorization

These resources are automatically loaded during analyzer initialization and permeate all analysis phases. Without them, efiSeek would operate as a generic PE analyzer without UEFI domain knowledge. For details on how these resources enable specific analysis capabilities, see:

- [Analysis Pipeline](#2.1) - Overview of analysis stages
- [UEFI Construct Identification System](#3.2) - GUID discovery and protocol detection
- [System Table Forwarding](#4.1) - Type-based parameter tracing
- [SMI Module Sorting](#5.1) - Metadata-driven firmware organization

**Sources**: High-level architecture Diagrams 1-5, [EfiSeekAnalyzer](), [EfiSeek](), [FuncParamForwarding](), [TransferEfiFilesToProject]()

---

