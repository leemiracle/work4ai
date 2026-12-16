<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · extra page SMI Handler Detection · fetched 2026-11-16 -->

# SMI Handler Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

This document describes how efiSeek identifies System Management Interrupt (SMI) handlers within UEFI firmware modules. SMI handlers are critical security-sensitive code paths that execute in System Management Mode (SMM), the most privileged CPU execution mode. efiSeek employs a dual-strategy approach combining memory pattern scanning and Pcode-based call analysis to detect three categories of SMI handlers: hardware SMI, software SMI, and child SMI handlers.

For information about how discovered protocols are analyzed, see [Protocol Analysis](#3.2.2). For details on the metadata storage format used to persist detection results, see [Metadata Storage System](#2.2).

## SMI Handler Categories

efiSeek categorizes SMI handlers into three distinct types based on their triggering mechanism and protocol interfaces:

| Handler Type | Description | Detection Mechanism | Storage Object |
|--------------|-------------|---------------------|----------------|
| **Hardware SMI** | Triggered by hardware events (GPIO, power button, periodic timers, USB, I/O trap, etc.) | GUID pattern matching + REGISTER2 function calls | `hwSmi` JSONObject |
| **Software SMI** | Triggered by software via `SW_DISPATCH2_PROTOCOL` | GUID pattern matching + `EFI_SMM_SW_REGISTER2` calls | `swSmi` JSONObject |
| **Child SMI** | Registered via parent SMI handler using `INTERRUPT_REGISTER` | `EFI_SMM_INTERRUPT_REGISTER` call analysis | `childSmi` JSONObject |

Sources: [src/main/java/efiSeek/EfiSeek.java:67-69]()

## Detection Strategy Overview

```mermaid
flowchart TB
    subgraph "Detection Phase 1: GUID Scanning"
        MemScan["Memory Scan<br/>findGuids()"]
        GuidDB["GUID Database<br/>guids-db.ini"]
        GuidMatch{"Known SMI<br/>Protocol GUID?"}
        
        MemScan --> GuidMatch
        GuidDB --> GuidMatch
        GuidMatch -->|Match| SetFlag["Set Handler Flag<br/>hwSmi.put()<br/>swSmi.put()"]
    end
    
    subgraph "Detection Phase 2: Registration Call Analysis"
        Decompile["Decompile Functions<br/>defineUefiFunctions()"]
        PcodeIter["Iterate Pcode Ops<br/>CALLIND matching"]
        MatchType{"Match Call Type"}
        
        Decompile --> PcodeIter
        PcodeIter --> MatchType
        
        MatchType -->|"REGISTER2 variants"| Reg2["Reg2()<br/>Extract handler address<br/>Define function signature"]
        MatchType -->|"EFI_SMM_INTERRUPT_REGISTER"| ChildReg["childIterReg()<br/>Extract handler + GUID"]
    end
    
    subgraph "Result Storage"
        Reg2 --> Store["Store to JSON<br/>hwSmi/swSmi/childSmi"]
        ChildReg --> Store
        SetFlag --> Store
        Store --> MetaBlock["metaBlock<br/>Persistent Storage"]
    end
    
    style MemScan fill:#f9f9f9
    style Decompile fill:#f9f9f9
    style Store fill:#fff9e6
```

**Diagram: Two-Phase SMI Handler Detection Pipeline**

The detection process operates in two complementary phases:

1. **Phase 1 (GUID Scanning)**: Scans the entire memory image for 16-byte GUID patterns matching known SMI protocol identifiers, setting presence flags for each detected handler type.

2. **Phase 2 (Registration Analysis)**: Decompiles functions to identify calls to SMI handler registration functions, extracting the actual handler entry point addresses and associating them with handler types.

This dual approach ensures comprehensive coverage: GUID scanning identifies which SMI protocols the module uses, while call analysis locates the specific handler functions registered at runtime.

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## GUID-Based Detection

### findGuids() Method

The `findGuids()` method implements the first detection phase by scanning memory for known GUID patterns:

```mermaid
graph TB
    Start["Start Address<br/>mem.getMinAddress()"]
    End["End Address<br/>mem.getMaxAddress()"]
    
    Start --> Loop["Iterate 4-byte aligned<br/>addresses"]
    Loop --> Read["Read 16 bytes<br/>Construct Guid object"]
    Read --> Check{"GUID in<br/>guids HashMap?"}
    
    Check -->|No| Loop
    Check -->|Yes| Switch{"Identify<br/>Protocol Type"}
    
    Switch -->|"EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"| HW1["hwSmi.put('gpiHandler', true)"]
    Switch -->|"EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID"| HW2["hwSmi.put('ichnHandler', true)"]
    Switch -->|"EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID"| HW3["hwSmi.put('ioTrapHandler', true)"]
    Switch -->|"EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID"| HW4["hwSmi.put('periodicTimerHandler', true)"]
    Switch -->|"EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID"| HW5["hwSmi.put('pwrButtonHandler', true)"]
    Switch -->|"EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID"| HW6["hwSmi.put('sxHandler', true)"]
    Switch -->|"EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID"| HW7["hwSmi.put('usbHandler', true)"]
    Switch -->|"EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID"| HW8["hwSmi.put('standbyButtonHandler', true)"]
    Switch -->|"EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"| SW["swSmi.put('swSmiHandler', true)"]
    Switch -->|"PCH_* variants"| HWPCH["hwSmi.put(pchHandler, true)"]
    
    HW1 --> Define["defineData()<br/>Create EFI_GUID structure"]
    HW2 --> Define
    HW3 --> Define
    HW4 --> Define
    HW5 --> Define
    HW6 --> Define
    HW7 --> Define
    HW8 --> Define
    SW --> Define
    HWPCH --> Define
    
    Define --> Loop
    Loop --> Complete["Scan Complete"]
```

**Diagram: GUID Scanning Algorithm Flow**

Sources: [src/main/java/efiSeek/EfiSeek.java:134-214]()

### Supported Hardware SMI Protocol GUIDs

The following table lists all hardware SMI protocols detected through GUID scanning:

| GUID Name | Handler Key | Purpose |
|-----------|-------------|---------|
| `EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID` | `gpiHandler` | General Purpose I/O interrupts |
| `EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID` | `ichnHandler` | ICH (I/O Controller Hub) events |
| `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` | `ioTrapHandler` | I/O port access trapping |
| `EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID` | `periodicTimerHandler` | Periodic timer events |
| `EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID` | `pwrButtonHandler` | Power button press events |
| `EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID` | `sxHandler` | ACPI S-state transitions |
| `EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID` | `usbHandler` | USB controller events |
| `EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID` | `standbyButtonHandler` | Standby button events |
| `PCH_TCO_SMI_DISPATCH_PROTOCOL_GUID` | `pchTcoHandler` | Platform Controller Hub TCO |
| `PCH_PCIE_SMI_DISPATCH_PROTOCOL_GUID` | `pchPcieHandler` | PCIe events |
| `PCH_ACPI_SMI_DISPATCH_PROTOCOL_GUID` | `pchAcpiHandler` | ACPI events |
| `PCH_GPIO_UNLOCK_SMI_DISPATCH_PROTOCOL_GUID` | `pchGpioUnlockHandler` | GPIO unlock events |
| `PCH_SMI_DISPATCH_PROTOCOL_GUID` | `pchHandler` | Generic PCH events |
| `PCH_ESPI_SMI_DISPATCH_PROTOCOL_GUID` | `pchEspiHandler` | eSPI interface events |
| `EFI_ACPI_EN_DISPATCH_PROTOCOL_GUID` | `acpiEnHandler` | ACPI enable dispatch |
| `EFI_ACPI_DIS_DISPATCH_PROTOCOL_GUID` | `acpiDisHandler` | ACPI disable dispatch |

Sources: [src/main/java/efiSeek/EfiSeek.java:152-199]()

### Software SMI GUID

Software SMI handlers are identified by the single GUID:

| GUID Name | Handler Key | Purpose |
|-----------|-------------|---------|
| `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` | `swSmiHandler` | Software-triggered SMI via SW SMI port |

Sources: [src/main/java/efiSeek/EfiSeek.java:200-202]()

## Registration Call Detection

### Reg2() - Hardware and Software SMI Registration

The `Reg2()` method analyzes `CALLIND` Pcode operations to identify SMI handler registration calls and extract handler function addresses:

```mermaid
flowchart TB
    Entry["Reg2(PcodeOpAST pCode)"]
    Entry --> GetType["Extract call type<br/>pCode.getInput(0).getHigh()<br/>.getDataType().getName()"]
    
    GetType --> Switch{"Match<br/>Function Type"}
    
    Switch -->|"EFI_SMM_POWER_BUTTON_REGISTER2"| SetPwr["funcName = 'pwrButtonHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_SX_REGISTER2"| SetSx["funcName = 'sxHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_SW_REGISTER2"| SetSw["funcName = 'swSmiHandler'<br/>root = swSmi"]
    Switch -->|"EFI_SMM_PERIODIC_TIMER_REGISTER2"| SetPT["funcName = 'periodicTimerHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_USB_REGISTER2"| SetUsb["funcName = 'usbHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_IO_TRAP_DISPATCH2_REGISTER"| SetIO["funcName = 'ioTrapHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_GPI_REGISTER2"| SetGpi["funcName = 'gpiHandler'<br/>root = hwSmi"]
    Switch -->|"EFI_SMM_STANDBY_BUTTON_REGISTER2"| SetStby["funcName = 'standbyButtonHandler'<br/>root = hwSmi"]
    
    SetPwr --> Check["checkFuncParams()<br/>Validate signature"]
    SetSx --> Check
    SetSw --> Check
    SetPT --> Check
    SetUsb --> Check
    SetIO --> Check
    SetGpi --> Check
    SetStby --> Check
    
    Check --> Extract["varnodeConverter.newVarnode()<br/>Extract handler parameter<br/>pCode.getInput(2)"]
    
    Extract --> IsGlobal{"isGlobal()?"}
    IsGlobal -->|Yes| GetAddr["funcAddress = getGlobalAddress()"]
    IsGlobal -->|No| Skip["Skip: cannot resolve"]
    
    GetAddr --> IsRef{"isRef()?"}
    IsRef -->|Yes| Deref["funcAddress = readAddr(address)"]
    IsRef -->|No| Direct["Use address directly"]
    
    Deref --> CreateFunc["createFunctionFormDifinition()<br/>Apply EFI_SMM_HANDLER_ENTRY_POINT2<br/>signature"]
    Direct --> CreateFunc
    
    CreateFunc --> Store["Store to JSON<br/>root.put(pCodeOffset, {<br/>  'function offset': funcOffset,<br/>  'function name': funcName<br/>})"]
    
    Skip --> End["Return"]
    Store --> End
```

**Diagram: Reg2() Handler Registration Analysis**

The `Reg2()` method performs the following steps:

1. **Type Identification**: Examines the data type of the called function pointer to determine which SMI registration function is being invoked (lines 363-401)

2. **Parameter Validation**: Calls `checkFuncParams()` to ensure the call signature matches the expected function definition, attempting signature override recovery if mismatched (line 403)

3. **Handler Extraction**: Uses `VarnodeConverter` to extract the handler function address from the second parameter (line 409)

4. **Function Definition**: Creates a function at the extracted address with the `EFI_SMM_HANDLER_ENTRY_POINT2` signature (line 417)

5. **Metadata Storage**: Records the handler's offset, name, and location in the appropriate JSON object (`hwSmi` or `swSmi`) (lines 424-434)

Sources: [src/main/java/efiSeek/EfiSeek.java:353-435]()

### Registration Function Types

The `Reg2()` method handles the following registration function types:

| Function Type | Handler Category | Target Storage |
|---------------|------------------|----------------|
| `EFI_SMM_POWER_BUTTON_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_SX_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_SW_REGISTER2` | Software SMI | `swSmi` |
| `EFI_SMM_PERIODIC_TIMER_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_USB_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_IO_TRAP_DISPATCH2_REGISTER` | Hardware SMI | `hwSmi` |
| `EFI_SMM_GPI_REGISTER2` | Hardware SMI | `hwSmi` |
| `EFI_SMM_STANDBY_BUTTON_REGISTER2` | Hardware SMI | `hwSmi` |

Sources: [src/main/java/efiSeek/EfiSeek.java:363-401]()

### childIterReg() - Child SMI Registration

Child SMI handlers are registered through a different mechanism using the `EFI_SMM_INTERRUPT_REGISTER` function:

```mermaid
flowchart TB
    Entry["childIterReg(PcodeOpAST pCode)"]
    Entry --> Validate["checkFuncParams()<br/>Validate EFI_SMM_INTERRUPT_REGISTER<br/>signature (3 parameters)"]
    
    Validate --> ExtractHandler["varnodeConverter.newVarnode()<br/>Extract handler from input(1)"]
    
    ExtractHandler --> IsGlobal{"isGlobal()?"}
    
    IsGlobal -->|Yes| GetAddr["funcAddress = getGlobalAddress()"]
    IsGlobal -->|No| NoAddr["funcAddress = null"]
    
    GetAddr --> CreateFunc["createFunctionFormDifinition()<br/>Apply EFI_SMM_HANDLER_ENTRY_POINT2<br/>funcName = 'ChildSmiHandler' + nameCount"]
    
    CreateFunc --> ExtractGuid["defineGuid(pCode.getInput(2))<br/>Extract and define GUID parameter"]
    NoAddr --> ExtractGuid
    
    ExtractGuid --> LookupName{"GUID in<br/>guids DB?"}
    
    LookupName -->|Yes| GetName["name = guidNameToProtocolName()<br/>strGuid = guid.toString()"]
    LookupName -->|No| UnknownName["name = ''<br/>strGuid = 'FFFFFFFF-...'"]
    
    GetName --> BuildJSON["Build JSONObject:<br/>{<br/>  'guid': strGuid,<br/>  'name': name,<br/>  'function offset': funcOffset,<br/>  'function name': funcName<br/>}"]
    UnknownName --> BuildJSON
    
    BuildJSON --> Store["childSmi.put(pCodeOffset, iter)"]
    Store --> End["Return"]
```

**Diagram: Child SMI Handler Detection Flow**

The `childIterReg()` method implements a three-step process:

1. **Handler Extraction**: Retrieves the handler function pointer from the first parameter of the `EFI_SMM_INTERRUPT_REGISTER` call (lines 444-457)

2. **GUID Analysis**: Extracts and analyzes the GUID parameter to identify which parent protocol this child handler is associated with (lines 458-467)

3. **Metadata Construction**: Creates a comprehensive JSON record including the handler address, name, associated GUID, and protocol name if known (lines 469-482)

Unlike hardware and software SMI handlers that are identified through specific protocol GUIDs, child SMI handlers can be associated with arbitrary parent protocols, making GUID extraction critical for understanding handler relationships.

Sources: [src/main/java/efiSeek/EfiSeek.java:437-483]()

## Integration with Analysis Pipeline

The SMI handler detection system is invoked as part of the main analysis pipeline:

```mermaid
sequenceDiagram
    participant Analyzer as EfiSeekAnalyzer
    participant EfiSeek as EfiSeek
    participant findGuids as findGuids()
    participant defineUefi as defineUefiFunctions()
    participant Reg2 as Reg2()
    participant ChildReg as childIterReg()
    participant Meta as createMeta()/saveMeta()
    
    Analyzer->>EfiSeek: Instantiate
    EfiSeek->>EfiSeek: parseGuidsBase()
    EfiSeek->>EfiSeek: getMeta()
    
    Analyzer->>findGuids: Execute GUID scanning
    findGuids->>findGuids: Scan memory for GUIDs
    findGuids->>findGuids: Set hwSmi/swSmi flags
    findGuids-->>EfiSeek: Detection flags set
    
    Analyzer->>defineUefi: Execute function analysis
    defineUefi->>defineUefi: Decompile functions
    defineUefi->>defineUefi: Find CALLIND operations
    
    defineUefi->>Reg2: Process REGISTER2 calls
    Reg2->>Reg2: Extract handler addresses
    Reg2->>Reg2: Define handler functions
    Reg2-->>defineUefi: Store to hwSmi/swSmi
    
    defineUefi->>ChildReg: Process INTERRUPT_REGISTER
    ChildReg->>ChildReg: Extract handler + GUID
    ChildReg->>ChildReg: Define handler functions
    ChildReg-->>defineUefi: Store to childSmi
    
    defineUefi->>Meta: createMeta()
    Meta->>Meta: Consolidate JSON objects
    Meta->>Meta: saveMeta()
    Meta-->>Analyzer: Analysis complete
```

**Diagram: SMI Detection Sequence in Analysis Pipeline**

The detection process follows this sequence:

1. **Initialization**: `EfiSeek` constructor loads the GUID database from `guids-db.ini` and attempts to restore previous metadata from `metaBlock` (lines 76-106)

2. **GUID Scanning**: `findGuids()` is called early in the analysis to identify SMI protocol GUIDs present in the binary (line 134)

3. **Function Analysis**: `defineUefiFunctions()` decompiles all functions and identifies CALLIND operations matching known UEFI function types (line 592)

4. **Handler Registration Detection**: When registration calls are found, either `Reg2()` or `childIterReg()` is invoked based on the function type (lines 660-680)

5. **Metadata Consolidation**: `createMeta()` combines all detection results into a hierarchical JSON structure (lines 693-703)

6. **Persistence**: `saveMeta()` serializes the results to the `metaBlock` memory block for later retrieval (lines 727-737)

Sources: [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:592-691](), [src/main/java/efiSeek/EfiSeek.java:693-737]()

## Metadata Storage Format

Detection results are stored in three separate JSONObject instances before consolidation:

### JSON Structure

```json
{
  "interrupts": {
    "hwSmi": {
      "<pcode_offset>": {
        "function offset": "<handler_offset>",
        "function name": "<handler_name>"
      }
    },
    "swSmi": {
      "<pcode_offset>": {
        "function offset": "<handler_offset>",
        "function name": "<handler_name>"
      }
    },
    "child": {
      "<pcode_offset>": {
        "guid": "<guid_string>",
        "name": "<protocol_name>",
        "function offset": "<handler_offset>",
        "function name": "<handler_name>"
      }
    }
  }
}
```

### Storage Objects

| Object Name | Type | Purpose | Populated By |
|-------------|------|---------|--------------|
| `hwSmi` | JSONObject | Hardware SMI handler entries | `findGuids()`, `Reg2()` |
| `swSmi` | JSONObject | Software SMI handler entries | `findGuids()`, `Reg2()` |
| `childSmi` | JSONObject | Child SMI handler entries | `childIterReg()` |
| `interrupts` | JSONObject | Container for all three types | `createMeta()` |

The `createMeta()` method consolidates these objects into the `interrupts` hierarchy, which is then added to the top-level `meta` object for serialization to `metaBlock`.

Sources: [src/main/java/efiSeek/EfiSeek.java:67-69](), [src/main/java/efiSeek/EfiSeek.java:693-703]()

## Handler Function Signature

All detected SMI handler functions are assigned the `EFI_SMM_HANDLER_ENTRY_POINT2` function signature:

```c
EFI_STATUS EFI_SMM_HANDLER_ENTRY_POINT2(
    IN EFI_HANDLE DispatchHandle,
    IN CONST VOID *Context OPTIONAL,
    IN OUT VOID *CommBuffer OPTIONAL,
    IN OUT UINTN *CommBufferSize OPTIONAL
);
```

This signature is retrieved from the Behemotx32/64.gdt type archive and applied to handler functions via `createFunctionFormDifinition()`:

- For hardware/software SMI: [src/main/java/efiSeek/EfiSeek.java:355-356]()
- For child SMI: [src/main/java/efiSeek/EfiSeek.java:446-447]()

Applying this signature enables the decompiler to properly interpret handler parameters and improve code readability during subsequent analysis.

Sources: [src/main/java/efiSeek/EfiSeek.java:355-356](), [src/main/java/efiSeek/EfiSeek.java:446-447](), [src/main/java/efiSeek/EfiSeek.java:417](), [src/main/java/efiSeek/EfiSeek.java:454]()

---

