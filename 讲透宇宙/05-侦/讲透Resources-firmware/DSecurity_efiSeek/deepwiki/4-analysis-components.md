<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 4 Analysis Components · fetched 2026-11-16 -->

# Analysis Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/FuncParamForwarding.java](src/main/java/efiSeek/FuncParamForwarding.java)
- [src/main/java/efiSeek/Guid.java](src/main/java/efiSeek/Guid.java)
- [src/main/java/efiSeek/VarnodeConverter.java](src/main/java/efiSeek/VarnodeConverter.java)

</details>



This page documents the three specialized helper classes that perform low-level analysis tasks within efiSeek. These components are instantiated and used by the core `EfiSeek` class (see [EfiSeek - Analysis Engine](#3.2)) to perform parameter tracing, Pcode interpretation, and GUID manipulation.

The three analysis components are:
- **`FuncParamForwarding`** - Traces function parameters through call graphs to propagate type information
- **`VarnodeConverter`** - Converts Ghidra's Pcode Varnodes into structured variable representations
- **`Guid`** - Represents and manipulates 128-bit UEFI GUIDs

For information about how these components integrate into the overall analysis pipeline, see [Analysis Pipeline](#2.1). For details on the core analysis engine that uses these components, see [EfiSeek - Analysis Engine](#3.2).

## Component Architecture

The following diagram shows how these analysis components fit within the efiSeek class hierarchy and their dependencies:

```mermaid
graph TB
    subgraph "Ghidra Framework Classes"
        FlatAPI["FlatProgramAPI"]
        DecompInt["DecompInterface"]
        Program["Program"]
        Varnode["Varnode"]
    end
    
    subgraph "efiSeek Core"
        EfiSeek["EfiSeek"]
    end
    
    subgraph "Analysis Components"
        FuncParam["FuncParamForwarding"]
        VarnodeConv["VarnodeConverter"]
        GuidClass["Guid"]
    end
    
    EfiSeek -->|"creates and uses"| FuncParam
    EfiSeek -->|"creates and uses"| VarnodeConv
    EfiSeek -->|"identifies"| GuidClass
    
    FuncParam -->|"uses"| DecompInt
    FuncParam -->|"extends functionality of"| FlatAPI
    
    VarnodeConv -->|"uses"| FlatAPI
    VarnodeConv -->|"interprets"| Varnode
    
    FuncParam -->|"uses"| VarnodeConv
    
    Program -->|"passed to"| FuncParam
    Program -->|"passed to"| VarnodeConv
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-52](), [src/main/java/efiSeek/VarnodeConverter.java:31-43](), [src/main/java/efiSeek/Guid.java:19-33]()

## Component Responsibilities

The table below summarizes the primary responsibilities of each analysis component:

| Component | Primary Purpose | Key Methods | Used By |
|-----------|----------------|-------------|---------|
| `FuncParamForwarding` | Traces parameters through call graphs, propagates type information | `forward()`, `forwarding()`, `findGlobalEfiPointers()` | `EfiSeek.forwardSystemTable()` |
| `VarnodeConverter` | Converts Pcode Varnodes to variable representations | `newVarnode()`, `isGlobal()`, `isLocal()`, `isRef()` | `EfiSeek.defineUefiFunctions()`, `FuncParamForwarding` |
| `Guid` | Represents and manipulates 128-bit GUIDs | `toString()`, `toRaw()`, constructors | `EfiSeek.findGuids()` |

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:54-65](), [src/main/java/efiSeek/VarnodeConverter.java:45-54](), [src/main/java/efiSeek/Guid.java:65-101]()

## Analysis Component Data Flow

This diagram illustrates the data flow through the analysis components during UEFI firmware analysis:

```mermaid
flowchart TB
    subgraph "Input Data"
        RawBytes["Raw GUID Bytes<br/>(16 bytes)"]
        PcodeVarnode["Pcode Varnode<br/>(from decompilation)"]
        EntryFunc["Entry Point Function<br/>(with SystemTable param)"]
    end
    
    subgraph "Component Processing"
        GuidConst["Guid Constructor<br/>Guid(byte[])"]
        GuidParse["Parse and Store<br/>data1, data2, data3, data4"]
        
        VarnodeNew["VarnodeConverter.newVarnode()"]
        VarParse["parsingVarnode()"]
        VarClassify["Classify:<br/>TYPE_REGISTER<br/>TYPE_STACK<br/>TYPE_CONSTANT<br/>TYPE_RAM"]
        
        ForwardStart["FuncParamForwarding.forward()"]
        DecompFunc["Decompile Function"]
        TraceParam["Trace Parameter Usage"]
        RecursiveForward["Recursively Forward<br/>to Called Functions"]
    end
    
    subgraph "Output Results"
        GuidString["GUID String<br/>(formatted)"]
        VarResult["Variable Result:<br/>- finalVar<br/>- addr<br/>- offset[]<br/>- deref"]
        UpdatedFuncs["Updated Function<br/>Signatures with<br/>Propagated Types"]
        GlobalLabels["Global Variable Labels<br/>(gST_, gBS_, gRS_)"]
    end
    
    RawBytes --> GuidConst
    GuidConst --> GuidParse
    GuidParse --> GuidString
    
    PcodeVarnode --> VarnodeNew
    VarnodeNew --> VarParse
    VarParse --> VarClassify
    VarClassify --> VarResult
    
    EntryFunc --> ForwardStart
    ForwardStart --> DecompFunc
    DecompFunc --> TraceParam
    TraceParam --> RecursiveForward
    RecursiveForward --> UpdatedFuncs
    RecursiveForward --> GlobalLabels
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-52](), [src/main/java/efiSeek/VarnodeConverter.java:45-98](), [src/main/java/efiSeek/FuncParamForwarding.java:54-262]()

## FuncParamForwarding Class

### Overview

The `FuncParamForwarding` class traces function parameters through the call graph, enabling type information and variable names to propagate from entry points to deeply nested function calls. This is critical for UEFI analysis because the `EFI_SYSTEM_TABLE` pointer passed to the driver entry point must be tracked as it flows through the codebase.

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-52]()

### Class Structure

```mermaid
classDiagram
    class FuncParamForwarding {
        -FlatProgramAPI flatProgramAPI
        -DecompInterface decomp
        -HashSet~String~ functions
        -int nameCount
        +FuncParamForwarding(Program prog)
        +forward(Function, int, String, DataType)
        +forward(Function, int)
        -forwarding(Function, int, String, DataType)
        -checkEqualsNames(String, Parameter[])
        -getFunction(Varnode)
        -findVarnode(Varnode[], Varnode)
        -findGlobalEfiPointers(Function)
    }
    
    class FlatProgramAPI {
        <<Ghidra>>
    }
    
    class DecompInterface {
        <<Ghidra>>
        +decompileFunction()
    }
    
    FuncParamForwarding --> FlatProgramAPI
    FuncParamForwarding --> DecompInterface
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:43-262]()

### Key Methods

#### forward() - Public Entry Points

The class provides two public `forward()` methods that initiate parameter tracing:

| Signature | Purpose | Line Reference |
|-----------|---------|----------------|
| `forward(Function startFunc, int paramNumber, String name, DataType type)` | Forward a parameter with explicit name and type | [54-58]() |
| `forward(Function startFunc, int paramNumber)` | Forward a parameter using existing information from the function | [60-65]() |

Both methods initialize the `DecompInterface`, call the private `forwarding()` method, and clean up resources.

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:54-65]()

#### forwarding() - Recursive Parameter Propagation

The core algorithm is implemented in the private `forwarding()` method [76-190]():

```mermaid
flowchart TB
    Start["forwarding(startFunc, paramNumber, name, type)"]
    Decompile["Decompile Function<br/>Get HighFunction"]
    GetParam["Get Parameter at<br/>paramNumber"]
    UpdateSig{{"name != null &&<br/>type != null?"}}
    UseExisting["Use existing<br/>param name/type"]
    UpdateFunc["Update Function<br/>Signature with<br/>new parameter"]
    
    IteratePcode["Iterate Pcode Operations"]
    FindUsage{{"Pcode uses<br/>parameter?"}}
    
    CheckOp{{"Operation Type"}}
    
    CallOp["CALL:<br/>Get called function"]
    FindParam["Find parameter<br/>position in call"]
    RecurseCall["Recursively call<br/>forwarding() on<br/>called function"]
    
    CastOp["CAST:<br/>Follow cast chain<br/>to CALL"]
    
    FindGlobal["findGlobalEfiPointers()<br/>Identify global vars<br/>with UEFI types"]
    
    End["Return"]
    
    Start --> Decompile
    Decompile --> GetParam
    GetParam --> UpdateSig
    UpdateSig -->|Yes| UpdateFunc
    UpdateSig -->|No| UseExisting
    UpdateFunc --> IteratePcode
    UseExisting --> IteratePcode
    
    IteratePcode --> FindUsage
    FindUsage -->|Yes| CheckOp
    FindUsage -->|No| IteratePcode
    
    CheckOp -->|CALL| CallOp
    CheckOp -->|CAST| CastOp
    
    CallOp --> FindParam
    FindParam --> RecurseCall
    RecurseCall --> IteratePcode
    
    CastOp --> RecurseCall
    
    IteratePcode --> FindGlobal
    FindGlobal --> End
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:76-190]()

#### findGlobalEfiPointers() - Global Variable Detection

After tracing parameters, the `findGlobalEfiPointers()` method [208-262]() identifies global variables that store UEFI runtime pointers:

**Detected UEFI Types:**
- `EFI_SYSTEM_TABLE *` → labeled as `gST_N`
- `EFI_BOOT_SERVICES *` → labeled as `gBS_N`
- `EFI_RUNTIME_SERVICES *` → labeled as `gRS_N`
- `EFI_HANDLE` → labeled as `gImageHandle_N`

Where `N` is an incrementing counter (`nameCount`).

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:208-262]()

### Algorithm Details

The parameter forwarding algorithm uses a recursive approach with cycle detection:

1. **Decompilation**: Each function is decompiled to obtain its `HighFunction` representation [77]()
2. **Parameter Extraction**: The target parameter is retrieved from the function prototype [88]()
3. **Signature Update**: If name and type are provided, the function signature is updated [99-114]()
4. **Pcode Iteration**: All Pcode operations are scanned for parameter usage [120-138]()
5. **Call Detection**: When a CALL or CAST operation uses the parameter, the algorithm recurses [146-186]()
6. **Cycle Prevention**: The `functions` HashSet prevents infinite recursion [47, 151-153]()
7. **Global Detection**: After tracing, global UEFI pointers are identified and labeled [189]()

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:76-262]()

## VarnodeConverter Class

### Overview

The `VarnodeConverter` class interprets Ghidra's Pcode Varnodes, which represent intermediate values during program execution. It converts these low-level representations into structured information about variables, memory addresses, and data flow.

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:31-43]()

### Class Structure

```mermaid
classDiagram
    class VarnodeConverter {
        -Address addr
        -Variable finalVar
        -Long constVar
        -ArrayList~Long~ offset
        -Boolean deref
        -HashMap~Variable,Long~ mulOffset
        -FlatProgramAPI flatProgramAPI
        +VarnodeConverter(Program prog)
        +newVarnode(Varnode inVar)
        +isGlobal() boolean
        +isLocal() boolean
        +isRef() boolean
        +gettOffset() ArrayList~Long~
        +getVariable() Variable
        +getGlobalAddress() Address
        -parsingVarnode(Varnode inVar)
        -findVar(Varnode inVar) Variable
        -findStackVar(Varnode, int) Variable
        -checkUnique(PcodeOp) boolean
        -cast(PcodeOp)
        -load(PcodeOp)
        -ptrSub(PcodeOp)
        -intAdd(PcodeOp)
        -intMult(PcodeOp)
        -ptrAdd(PcodeOp)
    }
    
    class FlatProgramAPI {
        <<Ghidra>>
    }
    
    class Varnode {
        <<Ghidra>>
    }
    
    class PcodeOp {
        <<Ghidra>>
    }
    
    VarnodeConverter --> FlatProgramAPI
    VarnodeConverter --> Varnode : interprets
    VarnodeConverter --> PcodeOp : processes
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:31-290]()

### State Variables

The `VarnodeConverter` maintains several state variables that capture the result of Varnode analysis:

| Variable | Type | Purpose |
|----------|------|---------|
| `addr` | `Address` | Global memory address (if variable is in RAM) |
| `finalVar` | `Variable` | Local or register variable reference |
| `constVar` | `Long` | Constant value (if Varnode is constant) |
| `offset` | `ArrayList<Long>` | Accumulated offsets from base address |
| `deref` | `Boolean` | Whether variable is dereferenced (loaded from memory) |
| `mulOffset` | `HashMap<Variable,Long>` | Variables with multiplication offsets |

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:32-37]()

### Analysis Workflow

```mermaid
flowchart TB
    NewVarnode["newVarnode(Varnode)<br/>Reset state variables"]
    ParsingStart["parsingVarnode(Varnode)"]
    
    CheckSpace{{"Varnode Space Type"}}
    
    Register["TYPE_REGISTER:<br/>Find register variable"]
    Stack["TYPE_STACK:<br/>Find stack variable"]
    Constant["TYPE_CONSTANT:<br/>Store constant value"]
    RAM["TYPE_RAM:<br/>Store address"]
    
    GetPcodeDef["Get Varnode.getDef()<br/>(PcodeOp definition)"]
    
    CheckMnemonic{{"PcodeOp Mnemonic"}}
    
    HandleCast["cast():<br/>Follow through cast"]
    HandleLoad["load():<br/>Dereference memory"]
    HandlePtrSub["ptrSub():<br/>Pointer + offset"]
    HandleIntAdd["intAdd():<br/>Integer addition"]
    HandleIntMult["intMult():<br/>Integer multiplication"]
    HandlePtrAdd["ptrAdd():<br/>Pointer arithmetic"]
    
    Recurse["Recursively process<br/>input Varnodes"]
    
    Result["Result stored in:<br/>addr/finalVar/constVar<br/>+ offset/deref"]
    
    NewVarnode --> ParsingStart
    ParsingStart --> CheckSpace
    
    CheckSpace -->|Register| Register
    CheckSpace -->|Stack| Stack
    CheckSpace -->|Constant| Constant
    CheckSpace -->|RAM| RAM
    CheckSpace -->|Other| GetPcodeDef
    
    Register --> Result
    Stack --> Result
    Constant --> Result
    RAM --> Result
    
    GetPcodeDef --> CheckMnemonic
    
    CheckMnemonic -->|CAST| HandleCast
    CheckMnemonic -->|LOAD| HandleLoad
    CheckMnemonic -->|PTRSUB| HandlePtrSub
    CheckMnemonic -->|INT_ADD| HandleIntAdd
    CheckMnemonic -->|INT_MULT| HandleIntMult
    CheckMnemonic -->|PTRADD| HandlePtrAdd
    
    HandleCast --> Recurse
    HandleLoad --> Recurse
    HandlePtrSub --> Recurse
    HandleIntAdd --> Recurse
    HandleIntMult --> Recurse
    HandlePtrAdd --> Recurse
    
    Recurse --> Result
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:45-98]()

### Pcode Operation Handlers

The `VarnodeConverter` implements handlers for different Pcode operations:

#### Address Space Classification

The first step in parsing a Varnode is determining its address space [58-73]():

```mermaid
graph LR
    Varnode["Varnode"]
    
    Register["TYPE_REGISTER<br/>→ findVar()<br/>→ set finalVar"]
    Stack["TYPE_STACK<br/>→ findVar()<br/>→ set finalVar"]
    Constant["TYPE_CONSTANT<br/>→ set constVar"]
    RAM["TYPE_RAM<br/>→ set addr"]
    PcodeDef["Other<br/>→ getDef()<br/>→ process PcodeOp"]
    
    Varnode --> Register
    Varnode --> Stack
    Varnode --> Constant
    Varnode --> RAM
    Varnode --> PcodeDef
```

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:56-73]()

#### CAST Operation

Handles type casts by following through to the underlying Varnode [144-149]():

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:144-149]()

#### LOAD Operation

Handles memory dereferences, setting the `deref` flag [151-163]():
- If the loaded address is in RAM, stores the address and sets `deref = true`
- Otherwise, stores the variable being dereferenced

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:151-163]()

#### PTRSUB Operation

Handles pointer arithmetic with structure offsets [165-191]():
- Special case: Stack pointer (offset 0x20) indicates stack variable lookup
- Register variables: Store variable and offset
- Constant base: Compute absolute address
- RAM base: Store address and offset

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:165-191]()

#### INT_ADD Operation

Handles integer addition for address calculations [193-216]():
- Similar logic to PTRSUB
- Accumulates offsets in the `offset` list

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:193-216]()

#### INT_MULT Operation

Handles integer multiplication for array indexing [218-229]():
- Stores variable multiplication factors in `mulOffset` map

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:218-229]()

#### PTRADD Operation

Handles pointer arithmetic with array indexing [231-258]():
- Takes three inputs: base, index, element size
- Computes offset as `index * element_size`
- Classifies result based on base address space

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:231-258]()

### Query Methods

After processing a Varnode with `newVarnode()`, the following query methods determine the result type:

| Method | Returns | Condition |
|--------|---------|-----------|
| `isGlobal()` | `boolean` | True if `addr != null && finalVar == null` |
| `isLocal()` | `boolean` | True if `finalVar != null && addr == null` |
| `isRef()` | `boolean` | True if `deref == true` |
| `getGlobalAddress()` | `Address` | Returns `addr` (or null) |
| `getVariable()` | `Variable` | Returns `finalVar` (or null) |
| `gettOffset()` | `ArrayList<Long>` | Returns accumulated offsets |

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:260-290]()

## Guid Class

### Overview

The `Guid` class provides a Java representation of 128-bit UEFI GUIDs (Globally Unique Identifiers). It handles conversion between different GUID formats and ensures proper byte ordering for UEFI structures.

**Sources:** [src/main/java/efiSeek/Guid.java:19-102]()

### GUID Structure

UEFI GUIDs follow the RFC 4122 structure with specific byte ordering:

```mermaid
graph TB
    subgraph "GUID Memory Layout (16 bytes)"
        Data1["data1<br/>(4 bytes)<br/>Little-endian int"]
        Data2["data2<br/>(2 bytes)<br/>Little-endian short"]
        Data3["data3<br/>(2 bytes)<br/>Little-endian short"]
        Data4["data4<br/>(8 bytes)<br/>Big-endian byte array"]
    end
    
    subgraph "String Format"
        Format["XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX<br/>(36 characters with dashes)"]
    end
    
    Data1 --> Format
    Data2 --> Format
    Data3 --> Format
    Data4 --> Format
```

**Sources:** [src/main/java/efiSeek/Guid.java:20-23]()

### Class Structure

```mermaid
classDiagram
    class Guid {
        -int data1
        -short data2
        -short data3
        -byte[8] data4
        +Guid(byte[16] raw_guid)
        +Guid(String guid)
        -asBytes(String s) byte[]
        +toString() String
        +toRaw() byte[]
    }
```

**Sources:** [src/main/java/efiSeek/Guid.java:19-102]()

### Constructors

#### Binary Constructor

The `Guid(byte[] raw_guid)` constructor [25-33]() parses a 16-byte array with little-endian encoding:

**Byte Layout:**
- Bytes 0-3: `data1` (little-endian 32-bit integer)
- Bytes 4-5: `data2` (little-endian 16-bit short)
- Bytes 6-7: `data3` (little-endian 16-bit short)
- Bytes 8-15: `data4` (8-byte big-endian array)

**Example:**
```
Input bytes:  [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, ...]
data1:        0x04030201 (little-endian)
data2:        0x0605 (little-endian)
data3:        0x0807 (little-endian)
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-33]()

#### String Constructor

The `Guid(String guid)` constructor [35-52]() parses a hyphenated GUID string:

**Process:**
1. Split string by hyphens into 5 parts
2. Convert each hex string part to bytes using `asBytes()`
3. Reassemble into 16-byte array
4. Parse with reversed byte order (string format uses big-endian)

**Example:**
```
Input:  "12345678-9ABC-DEF0-1234-567890ABCDEF"
Parts:  ["12345678", "9ABC", "DEF0", "1234", "567890ABCDEF"]
```

**Sources:** [src/main/java/efiSeek/Guid.java:35-52]()

### Conversion Methods

#### toString() - GUID to String

The `toString()` method [65-90]() converts the internal representation to a formatted string:

**Algorithm:**
1. Allocate ByteBuffers for each field and convert to big-endian bytes
2. Copy all bytes into a 16-byte array
3. Convert each byte to hex, inserting hyphens at positions 4, 6, 8, and 10
4. Handle zero-padding for bytes with leading zeros

**Output Format:** `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`

**Sources:** [src/main/java/efiSeek/Guid.java:65-90]()

#### toRaw() - GUID to Bytes

The `toRaw()` method [92-101]() converts to a 16-byte array suitable for memory writes:

**Algorithm:**
1. Reverse bytes of `data1` using `Integer.reverseBytes()`
2. Reverse bytes of `data2` using `Short.reverseBytes()`
3. Reverse bytes of `data3` using `Short.reverseBytes()`
4. Copy `data4` directly (already in correct order)

This produces little-endian output matching UEFI memory layout.

**Sources:** [src/main/java/efiSeek/Guid.java:92-101]()

### Usage Example

The `Guid` class is used by `EfiSeek` during GUID discovery:

```mermaid
sequenceDiagram
    participant EfiSeek
    participant Memory as "Firmware Memory"
    participant Guid
    participant Database as "GUID Database"
    
    EfiSeek->>Memory: Read 16 bytes at address
    Memory-->>EfiSeek: byte[16] rawGuid
    
    EfiSeek->>Guid: new Guid(rawGuid)
    Guid->>Guid: Parse data1, data2, data3, data4
    Guid-->>EfiSeek: Guid instance
    
    EfiSeek->>Guid: toString()
    Guid-->>EfiSeek: "XXXXXXXX-XXXX-XXXX-..."
    
    EfiSeek->>Database: Lookup GUID string
    Database-->>EfiSeek: Protocol name (or null)
```

**Sources:** [src/main/java/efiSeek/Guid.java:25-90]()

## Component Integration

### How EfiSeek Uses These Components

The following table summarizes how the `EfiSeek` class integrates these analysis components:

| EfiSeek Method | Component Used | Purpose |
|----------------|----------------|---------|
| `forwardSystemTable()` | `FuncParamForwarding` | Propagate SystemTable pointer from entry point through call graph |
| `defineUefiFunctions()` | `VarnodeConverter` | Interpret Pcode operations to identify UEFI API calls and extract parameters |
| `findGuids()` | `Guid` | Parse binary GUIDs from memory, convert to strings for database lookup |

**Sources:** Referenced in core analysis engine documentation (see [EfiSeek - Analysis Engine](#3.2))

### Dependency Relationships

```mermaid
graph TB
    subgraph "External to efiSeek"
        Ghidra["Ghidra APIs:<br/>FlatProgramAPI<br/>DecompInterface<br/>Varnode<br/>PcodeOp"]
    end
    
    subgraph "efiSeek Analysis Components"
        FP["FuncParamForwarding"]
        VC["VarnodeConverter"]
        G["Guid"]
    end
    
    subgraph "efiSeek Core"
        ES["EfiSeek"]
    end
    
    Ghidra -->|"provides APIs"| FP
    Ghidra -->|"provides APIs"| VC
    
    FP -->|"uses for Pcode analysis"| VC
    
    ES -->|"instantiates and uses"| FP
    ES -->|"instantiates and uses"| VC
    ES -->|"instantiates for GUID parsing"| G
```

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:45-46](), [src/main/java/efiSeek/VarnodeConverter.java:39](), [src/main/java/efiSeek/Guid.java:19-23]()

## Performance Considerations

### Recursive Call Limits

`FuncParamForwarding` implements cycle detection to prevent infinite recursion:
- The `functions` HashSet [47]() tracks visited function names
- Before recursing, the algorithm checks if the function name is already in the set [151-153]()
- This prevents cycles in the call graph from causing stack overflow

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:47, 151-153]()

### Decompilation Caching

Both `FuncParamForwarding` and `VarnodeConverter` rely on Ghidra's `DecompInterface`:
- Decompilation is expensive (120-second timeout specified at [77]())
- Results are cached by Ghidra's decompiler
- The `DecompInterface` is opened once and reused for all function decompilations [55, 62]()

**Sources:** [src/main/java/efiSeek/FuncParamForwarding.java:46, 55, 62, 77]()

### State Management

`VarnodeConverter` resets all state variables on each `newVarnode()` call [45-52]():
- Prevents state pollution between analyses
- Ensures each Varnode is analyzed independently
- The instance can be reused for multiple Varnode conversions

**Sources:** [src/main/java/efiSeek/VarnodeConverter.java:45-52]()

---

