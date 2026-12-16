<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · extra page Protocol Analysis · fetched 2026-11-16 -->

# Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

This document describes how efiSeek detects and analyzes UEFI protocol-related API calls within firmware binaries. Protocol analysis focuses on identifying three primary UEFI Boot Services operations: `LOCATE_PROTOCOL`, `INSTALL_PROTOCOL_INTERFACE`, and `REGISTER_PROTOCOL_NOTIFY`. These operations are critical for understanding how firmware modules discover, publish, and monitor UEFI protocols.

For information about the overall analysis engine architecture, see [EfiSeek - Analysis Engine](#3.2). For details on how GUIDs are discovered in memory, see [GUID Discovery and Categorization](#3.2.1). For information about SMI handler registration, see [SMI Handler Detection](#3.2.3).

## Overview

Protocol analysis operates by decompiling UEFI firmware functions into Pcode intermediate representation, then matching indirect call (`CALLIND`) operations against known UEFI API function signatures. When a match is found, efiSeek extracts the call parameters, resolves GUIDs to protocol names, applies appropriate data types, and records the findings in JSON metadata.

### Protocol Detection Pipeline

```mermaid
flowchart TB
    FuncList["uefiFuncList array<br/>[EFI_LOCATE_PROTOCOL,<br/>EFI_INSTALL_PROTOCOL_INTERFACE,<br/>EFI_SMM_REGISTER_PROTOCOL_NOTIFY,<br/>...]"]
    Decompile["Decompile Functions<br/>DecompInterface"]
    ExtractPcode["Extract PcodeOpAST<br/>operations"]
    FilterCallInd["Filter CALLIND<br/>operations"]
    MatchSig["Match function signature<br/>against uefiFuncList"]
    RouteHandler{"Route to handler"}
    
    LocateHandler["locateProtocol()"]
    InstallHandler["installProtocol()"]
    NotifyHandler["regProtocolNotify()"]
    
    ExtractParams["Extract parameters<br/>using VarnodeConverter"]
    ResolveGuid["Resolve GUID to<br/>protocol name"]
    ApplyTypes["Apply data types<br/>from GDT archive"]
    StoreMeta["Store in JSON metadata"]
    
    FuncList --> Decompile
    Decompile --> ExtractPcode
    ExtractPcode --> FilterCallInd
    FilterCallInd --> MatchSig
    MatchSig --> RouteHandler
    
    RouteHandler -->|"EFI_LOCATE_PROTOCOL"| LocateHandler
    RouteHandler -->|"EFI_INSTALL_PROTOCOL_INTERFACE"| InstallHandler
    RouteHandler -->|"EFI_SMM_REGISTER_PROTOCOL_NOTIFY"| NotifyHandler
    
    LocateHandler --> ExtractParams
    InstallHandler --> ExtractParams
    NotifyHandler --> ExtractParams
    
    ExtractParams --> ResolveGuid
    ResolveGuid --> ApplyTypes
    ApplyTypes --> StoreMeta
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:592-691]()

The `defineUefiFunctions()` method orchestrates protocol detection by iterating through all functions in the program, decompiling each one, and searching for indirect call operations that match known UEFI API signatures.

### Function Signature Matching

```mermaid
flowchart LR
    PcodeOp["PcodeOpAST<br/>CALLIND operation"]
    Input0["pCode.getInput(0)"]
    HighVar["getHigh()"]
    DataType["getDataType()"]
    TypeName["getName()"]
    Compare{"Compare against<br/>uefiFuncList"}
    Dispatch["Dispatch to<br/>appropriate handler"]
    
    PcodeOp --> Input0
    Input0 --> HighVar
    HighVar --> DataType
    DataType --> TypeName
    TypeName --> Compare
    Compare -->|"Match found"| Dispatch
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:613-630]()

Each indirect call contains a function pointer as its first input (index 0). The high-level data type name of this pointer indicates which UEFI API is being invoked, enabling signature-based dispatch to specialized handler methods.

## LOCATE_PROTOCOL Analysis

The `locateProtocol()` method processes calls to the UEFI Boot Services function `EFI_LOCATE_PROTOCOL`, which firmware uses to discover and obtain interfaces to already-installed protocols.

### Function Signature

```
EFI_STATUS EFIAPI LocateProtocol(
  IN  EFI_GUID  *Protocol,
  IN  VOID      *Registration OPTIONAL,
  OUT VOID      **Interface
);
```

### Analysis Workflow

```mermaid
flowchart TB
    CallInd["CALLIND PcodeOpAST<br/>EFI_LOCATE_PROTOCOL type"]
    ValidateParams["checkFuncParams()<br/>Expects 3 parameters"]
    ExtractGuid["Extract GUID parameter<br/>pCode.getInput(1)"]
    DefineGuid["defineGuid()<br/>Read 16-byte GUID from memory"]
    LookupName["Lookup in guids HashMap<br/>Resolve to protocol name"]
    DetermineType["Determine interface type<br/>from GDT archive"]
    ExtractInterface["Extract interface parameter<br/>pCode.getInput(3)"]
    ConvertVarnode["VarnodeConverter.newVarnode()"]
    CheckLocation{"Global or<br/>Local variable?"}
    DefineGlobal["defineData()<br/>Create global variable"]
    DefineLocal["defineVar()<br/>Create local variable"]
    StoreMeta["Store in locateProtocol<br/>JSONObject"]
    
    CallInd --> ValidateParams
    ValidateParams --> ExtractGuid
    ExtractGuid --> DefineGuid
    DefineGuid --> LookupName
    LookupName --> DetermineType
    DetermineType --> ExtractInterface
    ExtractInterface --> ConvertVarnode
    ConvertVarnode --> CheckLocation
    CheckLocation -->|"isGlobal()"| DefineGlobal
    CheckLocation -->|"isLocal()"| DefineLocal
    DefineGlobal --> StoreMeta
    DefineLocal --> StoreMeta
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:247-290]()

### Parameter Extraction Details

| Parameter Index | Purpose | Processing Method |
|-----------------|---------|-------------------|
| Input 1 | Protocol GUID | Extracted via `defineGuid()`, resolved to protocol name via `guids` HashMap |
| Input 3 | Output interface pointer | Converted to structured representation via `VarnodeConverter`, typed based on protocol |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:254-273]()

### Type Resolution Process

When a GUID is successfully resolved to a known protocol name:

1. **Extract protocol name:** `guidNameToProtocolName()` strips the `_GUID` suffix from the database entry
2. **Lookup type definition:** Search GDT archive for `"/behemot.h/" + protocolName + " *"`
3. **Apply type:** Use resolved type for the output interface parameter
4. **Fallback:** If type lookup fails, default to `INT64 *`

**Sources:** [src/main/java/efiSeek/EfiSeek.java:242-244](), [src/main/java/efiSeek/EfiSeek.java:261-272]()

### Variable Definition

The output interface parameter is analyzed to determine its storage location:

```mermaid
flowchart LR
    Varnode["Varnode from<br/>pCode.getInput(3)"]
    Convert["VarnodeConverter<br/>newVarnode()"]
    CheckGlobal{"isGlobal()"}
    CheckLocal{"isLocal()"}
    GlobalAddr["getGlobalAddress()"]
    LocalVar["getVariable()"]
    DefineData["defineData()<br/>Address, Type, Name"]
    DefineVar["defineVar()<br/>Variable, Type, Name"]
    
    Varnode --> Convert
    Convert --> CheckGlobal
    CheckGlobal -->|"true"| GlobalAddr
    GlobalAddr --> DefineData
    CheckGlobal -->|"false"| CheckLocal
    CheckLocal -->|"true"| LocalVar
    LocalVar --> DefineVar
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:273-281]()

### Metadata Storage

Each detected `LOCATE_PROTOCOL` call is recorded in the `locateProtocol` JSONObject with the following structure:

```json
{
  "<pcode_offset>": {
    "name": "protocol_name",
    "function name": "containing_function_name",
    "guid": "XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
  }
}
```

The key is the Pcode operation's offset from the image base, enabling precise source location tracking.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:282-289]()

## INSTALL_PROTOCOL_INTERFACE Analysis

The `installProtocol()` method processes calls to `EFI_INSTALL_PROTOCOL_INTERFACE`, which firmware uses to publish protocol interfaces for other modules to discover.

### Function Signature

```
EFI_STATUS EFIAPI InstallProtocolInterface(
  IN OUT EFI_HANDLE     *Handle,
  IN     EFI_GUID       *Protocol,
  IN     EFI_INTERFACE_TYPE  InterfaceType,
  IN     VOID           *Interface
);
```

### Analysis Workflow

```mermaid
flowchart TB
    CallInd["CALLIND PcodeOpAST<br/>EFI_INSTALL_PROTOCOL_INTERFACE"]
    ValidateParams["checkFuncParams()<br/>Expects 4 parameters"]
    
    ExtractHandle["Extract Handle parameter<br/>pCode.getInput(1)"]
    ConvertHandle["VarnodeConverter.newVarnode()"]
    DefineHandle["Define as EFI_HANDLE *"]
    
    ExtractGuid["Extract GUID parameter<br/>pCode.getInput(2)"]
    DefineGuidVar["defineGuid()<br/>Read and label GUID"]
    ResolveProto["Resolve to protocol name"]
    
    ExtractInterface["Extract Interface parameter<br/>pCode.getInput(4)"]
    ConvertInterface["VarnodeConverter.newVarnode()"]
    LookupType["Lookup protocol structure<br/>in GDT archive"]
    DefineInterface["Define interface variable"]
    
    StoreMeta["Store in installProtocol<br/>JSONObject"]
    
    CallInd --> ValidateParams
    ValidateParams --> ExtractHandle
    ExtractHandle --> ConvertHandle
    ConvertHandle --> DefineHandle
    
    ValidateParams --> ExtractGuid
    ExtractGuid --> DefineGuidVar
    DefineGuidVar --> ResolveProto
    
    ValidateParams --> ExtractInterface
    ExtractInterface --> ConvertInterface
    ConvertInterface --> LookupType
    LookupType --> DefineInterface
    
    DefineHandle --> StoreMeta
    ResolveProto --> StoreMeta
    DefineInterface --> StoreMeta
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:292-351]()

### Parameter Processing

| Parameter Index | Purpose | Processing Method |
|-----------------|---------|-------------------|
| Input 1 | Handle pointer (output) | Typed as `EFI_HANDLE *`, named with `Handle` prefix |
| Input 2 | Protocol GUID | Extracted via `defineGuid()`, resolved to protocol name |
| Input 4 | Interface structure | Typed based on protocol, attempts to resolve protocol-specific structure |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:299-341]()

### Interface Type Resolution

For the interface parameter, efiSeek attempts to resolve the protocol-specific structure:

1. **For global variables:** Lookup `"/behemot.h/" + interfaceName` (without pointer modifier)
2. **If type found:** Apply the structure definition
3. **If not found:** Fallback to `INT64 *` for global, `INT64 *` for local
4. **Define variable:** Create appropriately-typed global data or local variable

This differs from `LOCATE_PROTOCOL` because `INSTALL_PROTOCOL_INTERFACE` receives a pointer to the structure itself, not a pointer-to-pointer.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:327-341]()

### Metadata Storage

```json
{
  "<pcode_offset>": {
    "name": "protocol_name",
    "function name": "containing_function_name",
    "guid": "XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
  }
}
```

Stored in the `installProtocol` JSONObject with the same structure as `locateProtocol`, enabling downstream analysis to distinguish between protocol discovery and publication.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:343-350]()

## REGISTER_PROTOCOL_NOTIFY Analysis

The `regProtocolNotify()` method processes calls to `EFI_REGISTER_PROTOCOL_NOTIFY` and `EFI_SMM_REGISTER_PROTOCOL_NOTIFY`, which register callback functions to be invoked when specific protocols are installed.

### Function Signature

```
EFI_STATUS EFIAPI RegisterProtocolNotify(
  IN  EFI_GUID  *Protocol,
  IN  EFI_EVENT Event,
  OUT VOID      **Registration
);
```

### Analysis Workflow

```mermaid
flowchart TB
    CallInd["CALLIND PcodeOpAST<br/>EFI_REGISTER_PROTOCOL_NOTIFY type"]
    ValidateParams["checkFuncParams()<br/>Expects 3 parameters"]
    ExtractGuid["Extract GUID parameter<br/>pCode.getInput(1)"]
    DefineGuid["defineGuid()<br/>Read and label GUID"]
    ExtractCallback["Extract callback parameter<br/>pCode.getInput(2)"]
    ConvertCallback["VarnodeConverter.newVarnode()"]
    CheckGlobal{"isGlobal()?"}
    CreateFunc["createFunctionFormDifinition()<br/>Type: EFI_SMM_NOTIFY_FN"]
    NameFunc["Name: notify_<guid_prefix>"]
    
    CallInd --> ValidateParams
    ValidateParams --> ExtractGuid
    ExtractGuid --> DefineGuid
    ValidateParams --> ExtractCallback
    ExtractCallback --> ConvertCallback
    ConvertCallback --> CheckGlobal
    CheckGlobal -->|"true"| CreateFunc
    CreateFunc --> NameFunc
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:485-506]()

Unlike `LOCATE_PROTOCOL` and `INSTALL_PROTOCOL_INTERFACE`, notify callbacks do not have associated metadata storage. The analysis focuses on correctly typing the callback function pointer and creating a function definition at the callback address.

### Callback Function Definition

When a global callback address is detected:

1. **Extract address:** Use `VarnodeConverter.getGlobalAddress()`
2. **Apply signature:** Load `EFI_SMM_NOTIFY_FN` from GDT archive
3. **Create function:** Call `createFunctionFormDifinition()` at the callback address
4. **Name function:** Use `"notify_"` prefix followed by first 8 characters of GUID

**Sources:** [src/main/java/efiSeek/EfiSeek.java:500-503]()

## Parameter Validation and Recovery

All protocol analysis methods use `checkFuncParams()` to validate that indirect calls have the correct number of parameters according to their function signatures.

### Validation Process

```mermaid
flowchart TB
    PcodeOp["PcodeOpAST CALLIND"]
    GetFunc["getFunctionBefore()<br/>Find containing function"]
    LoadSig["Load FunctionSignature<br/>from GDT archive"]
    CountExpected["Expected params:<br/>fdef.getArguments().length"]
    CountActual["Actual params:<br/>pCode.getNumInputs() - 1"]
    Compare{"Counts match?"}
    Return["Return pCode"]
    Override["Override function signature<br/>HighFunctionDBUtil.writeOverride()"]
    Redecompile["updateCallIndPcode()<br/>Redecompile function"]
    CheckAgain{"Counts match now?"}
    ReturnNew["Return updated pCode"]
    ReturnNull["Return null"]
    
    PcodeOp --> GetFunc
    GetFunc --> LoadSig
    LoadSig --> CountExpected
    PcodeOp --> CountActual
    CountExpected --> Compare
    CountActual --> Compare
    Compare -->|"Yes"| Return
    Compare -->|"No"| Override
    Override --> Redecompile
    Redecompile --> CheckAgain
    CheckAgain -->|"Yes"| ReturnNew
    CheckAgain -->|"No"| ReturnNull
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:508-551]()

### Recovery Mechanism

When parameter count mismatches occur (typically due to incomplete or incorrect initial decompilation), efiSeek attempts recovery:

1. **Override signature:** Write the correct function signature to the Ghidra database at the call site using `HighFunctionDBUtil.writeOverride()`
2. **Redecompile:** Call `updateCallIndPcode()` to decompile the function again
3. **Extract updated Pcode:** Retrieve the `CALLIND` operation at the same address from the new high function
4. **Revalidate:** Check parameter count again
5. **Result:** Return updated Pcode if successful, null if recovery failed

**Sources:** [src/main/java/efiSeek/EfiSeek.java:532-550](), [src/main/java/efiSeek/EfiSeek.java:553-568]()

This recovery mechanism is critical because indirect calls through protocol function pointers often lack complete type information during initial analysis, leading to incorrect parameter inference.

## VarnodeConverter Integration

All protocol analysis methods rely on `VarnodeConverter` to transform low-level Pcode Varnodes into structured representations that identify variable locations and types.

### Varnode Analysis Pattern

```mermaid
flowchart LR
    Varnode["Pcode Varnode<br/>parameter operand"]
    NewVarnode["varnodeConverter<br/>.newVarnode(varnode)"]
    CheckType{"Variable type?"}
    Global["isGlobal() = true<br/>getGlobalAddress()"]
    Local["isLocal() = true<br/>getVariable()"]
    Ref["isRef() = true<br/>Reference type"]
    ApplyGlobal["defineData() at address"]
    ApplyLocal["defineVar() to variable"]
    
    Varnode --> NewVarnode
    NewVarnode --> CheckType
    CheckType --> Global
    CheckType --> Local
    CheckType --> Ref
    Global --> ApplyGlobal
    Local --> ApplyLocal
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:230-239](), [src/main/java/efiSeek/EfiSeek.java:273-281](), [src/main/java/efiSeek/EfiSeek.java:299-309](), [src/main/java/efiSeek/EfiSeek.java:327-341]()

For detailed information on how `VarnodeConverter` interprets Pcode operands, see [VarnodeConverter - Pcode Analysis](#4.2).

## GUID Definition and Resolution

The `defineGuid()` helper method is used by all protocol analysis functions to extract, label, and type GUID parameters.

### GUID Processing Flow

```mermaid
flowchart TB
    GuidVarnode["Varnode pointing to GUID"]
    Convert["VarnodeConverter.newVarnode()"]
    CheckGlobal{"isGlobal()?"}
    CheckLocal{"isLocal()?"}
    ReadBytes["Read 16 bytes from<br/>global address"]
    CreateGuid["new Guid(rawGuid)"]
    GetLabel["getLabel(guidAddr)<br/>Check existing label"]
    DefineData["defineData()<br/>Type: EFI_GUID<br/>Name: existing or unknown"]
    DefineVar["defineVar()<br/>Type: EFI_GUID<br/>Name: Guid<nameCount>"]
    ReturnGuid["Return Guid object"]
    
    GuidVarnode --> Convert
    Convert --> CheckGlobal
    CheckGlobal -->|"true"| ReadBytes
    ReadBytes --> CreateGuid
    CreateGuid --> GetLabel
    GetLabel --> DefineData
    DefineData --> ReturnGuid
    
    CheckGlobal -->|"false"| CheckLocal
    CheckLocal -->|"true"| DefineVar
    DefineVar --> ReturnGuid
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:570-590]()

The method returns a `Guid` object representing the extracted GUID, which calling methods then use to look up protocol names in the `guids` HashMap. For local variables, the GUID value cannot be determined statically, but the variable is still typed as `EFI_GUID`.

## Metadata Consolidation

All protocol analysis results are stored in separate JSONObjects during analysis, then consolidated by `createMeta()` into a hierarchical structure.

### JSON Metadata Structure

```mermaid
graph TB
    meta["meta<br/>JSONObject"]
    locateProto["locate protocol<br/>JSONObject"]
    installProto["install protocol<br/>JSONObject"]
    interrupts["interrupts<br/>JSONObject"]
    
    locateEntry["&lt;offset&gt;:<br/>{name, function name, guid}"]
    installEntry["&lt;offset&gt;:<br/>{name, function name, guid}"]
    
    meta --> locateProto
    meta --> installProto
    meta --> interrupts
    
    locateProto --> locateEntry
    installProto --> installEntry
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:693-703]()

### Storage Lifecycle

| Phase | Method | Description |
|-------|--------|-------------|
| **Accumulation** | Individual handler methods | Each protocol call adds an entry to `locateProtocol` or `installProtocol` JSONObject |
| **Consolidation** | `createMeta()` | Merges discrete JSONObjects into hierarchical `meta` structure |
| **Persistence** | `saveMeta()` | Serializes `meta.toString()` to `metaBlock` memory block at address 0x0 |
| **Retrieval** | `getMeta()` | Deserializes metaBlock contents back into working JSONObjects |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:688-691](), [src/main/java/efiSeek/EfiSeek.java:705-725](), [src/main/java/efiSeek/EfiSeek.java:727-737]()

For comprehensive information on the metadata storage system, see [Metadata Storage System](#2.2).

## Function Orchestration

The `defineUefiFunctions()` method coordinates all protocol analysis by implementing a two-level iteration strategy.

### Orchestration Architecture

```mermaid
flowchart TB
    Start["defineUefiFunctions()"]
    Init["Initialize DecompInterface<br/>Build function list"]
    OuterLoop["For each UEFI function type<br/>in uefiFuncList"]
    InnerLoop["For each function<br/>in program"]
    Decompile["Decompile function<br/>Get HighFunction"]
    IterPcode["Iterate PcodeOpAST operations"]
    FilterCallInd{"PcodeOp is<br/>CALLIND?"}
    MatchType{"Type matches<br/>current UEFI func?"}
    AddToSet["Add to callInd HashSet"]
    RemoveFunc["Remove function from list<br/>if no CALLINDs remain"]
    ProcessSet["Process callInd HashSet"]
    Dispatch["Dispatch to handler<br/>based on type"]
    Complete["createMeta()<br/>saveMeta()"]
    
    Start --> Init
    Init --> OuterLoop
    OuterLoop --> InnerLoop
    InnerLoop --> Decompile
    Decompile --> IterPcode
    IterPcode --> FilterCallInd
    FilterCallInd -->|"Yes"| MatchType
    FilterCallInd -->|"No"| IterPcode
    MatchType -->|"Yes"| AddToSet
    MatchType -->|"No"| IterPcode
    AddToSet --> IterPcode
    IterPcode -->|"Done"| RemoveFunc
    RemoveFunc --> InnerLoop
    InnerLoop -->|"Done"| ProcessSet
    ProcessSet --> Dispatch
    Dispatch --> ProcessSet
    ProcessSet -->|"Done"| OuterLoop
    OuterLoop -->|"Done"| Complete
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:592-691]()

### Optimization Strategy

The function list (`funcWithCallInd`) is pruned during iteration: functions with zero `CALLIND` operations are removed from the list, reducing redundant decompilation in subsequent iterations. Functions containing at least one `CALLIND` have their `DecompileResults` cached in the `decompileFunction` HashMap.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:632-645]()

### Dispatch Logic

```mermaid
flowchart TB
    PcodeType["pCode.getInput(0)<br/>.getHigh()<br/>.getDataType()<br/>.getName()"]
    Switch{"Switch on type name"}
    
    Locate["EFI_LOCATE_PROTOCOL"]
    Install["EFI_INSTALL_PROTOCOL_INTERFACE"]
    Notify["EFI_SMM_REGISTER_PROTOCOL_NOTIFY"]
    
    LocateHandler["locateProtocol(pCode)"]
    InstallHandler["installProtocol(pCode)"]
    NotifyHandler["regProtocolNotify(pCode)"]
    
    PcodeType --> Switch
    Switch --> Locate
    Switch --> Install
    Switch --> Notify
    
    Locate --> LocateHandler
    Install --> InstallHandler
    Notify --> NotifyHandler
```

**Sources:** [src/main/java/efiSeek/EfiSeek.java:647-685]()

The dispatch logic examines the data type name of the function pointer operand and routes to the appropriate handler. Additional cases handle SMI-related registration functions, which are covered in [SMI Handler Detection](#3.2.3).

---

