<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · extra page Core API Reference · fetched 2026-11-16 -->

# Core API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bindings/pybddisasm/setup.py](bindings/pybddisasm/setup.py)
- [docs/source/index.rst](docs/source/index.rst)
- [inc/bddisasm.h](inc/bddisasm.h)
- [inc/bddisasm_version.h](inc/bddisasm_version.h)
- [inc/bdx86_core.h](inc/bdx86_core.h)

</details>



This document provides comprehensive reference documentation for the core bddisasm decoding APIs and data structures. It covers the primary functions for decoding x86/x64 instructions, the main data structures used to represent decoded instructions, and essential utility functions for working with instruction data.

For information about instruction formatting and text output, see [Instruction Formatting](#2.1.2). For details about the underlying decoding engine implementation, see [Instruction Decoding Engine](#2.1.1).

## API Overview

The bddisasm core API is organized around two main paradigms: the legacy full-featured API and the new minimal API introduced in version 3.0. Both APIs decode x86/x64 instructions but with different performance and memory characteristics.

### Core Decoding Functions

```mermaid
graph TB
    subgraph "Legacy API"
        NdDecode["NdDecode<br/>(Basic)"]
        NdDecodeEx["NdDecodeEx<br/>(With Buffer Size)"]
        NdDecodeEx2["NdDecodeEx2<br/>(With Vendor Preference)"]
        NdDecodeWithContext["NdDecodeWithContext<br/>(Full Context)"]
    end
    
    subgraph "Minimal API (v3.0+)"
        NdDecodeMini["NdDecodeMini<br/>(Basic Minimal)"]
        NdDecodeWithContextMini["NdDecodeWithContextMini<br/>(Context Minimal)"]
    end
    
    subgraph "Output Structures"
        INSTRUX["INSTRUX<br/>(~480 bytes)<br/>Full instruction data"]
        INSTRUX_MINI["INSTRUX_MINI<br/>(64 bytes)<br/>Core instruction data"]
    end
    
    subgraph "Context & Configuration"
        ND_CONTEXT["ND_CONTEXT<br/>Decode parameters"]
        NdInitContext["NdInitContext<br/>Context initializer"]
    end
    
    NdDecode --> INSTRUX
    NdDecodeEx --> INSTRUX
    NdDecodeEx2 --> INSTRUX
    NdDecodeWithContext --> INSTRUX
    
    NdDecodeMini --> INSTRUX_MINI
    NdDecodeWithContextMini --> INSTRUX_MINI
    
    NdDecodeWithContext --> ND_CONTEXT
    NdDecodeWithContextMini --> ND_CONTEXT
    NdInitContext --> ND_CONTEXT
```

**Sources**: [inc/bdx86_core.h:183-205](), [README.md:183-205]()

### API Function Signatures

The core decoding functions provide different levels of control and flexibility:

| Function | Parameters | Use Case |
|----------|------------|----------|
| `NdDecode` | `INSTRUX*, uint8_t*, uint8_t, uint8_t` | Simple decoding without buffer bounds |
| `NdDecodeEx` | `INSTRUX*, uint8_t*, size_t, uint8_t, uint8_t` | Decoding with buffer size protection |
| `NdDecodeEx2` | `INSTRUX*, uint8_t*, size_t, uint8_t, uint8_t, uint8_t, uint8_t` | Decoding with vendor preference |
| `NdDecodeWithContext` | `INSTRUX*, uint8_t*, size_t, ND_CONTEXT*` | Full-featured decoding with context |
| `NdDecodeMini` | `INSTRUX_MINI*, uint8_t*, size_t, uint8_t` | Minimal decoding for performance |
| `NdDecodeWithContextMini` | `INSTRUX_MINI*, uint8_t*, size_t, ND_CONTEXT*` | Minimal decoding with context |

**Sources**: [README.md:183-205]()

## Core Data Structures

### INSTRUX Structure

The `INSTRUX` structure is the primary output of the legacy decoding API, containing comprehensive information about a decoded instruction.

```mermaid
graph TD
    subgraph "INSTRUX Structure (~480 bytes)"
        Basic["Basic Info<br/>- Length<br/>- Instruction<br/>- Category<br/>- Mnemonic"]
        
        Operands["Operands Array<br/>- OperandsCount<br/>- ExpOperandsCount<br/>- Operands[10]"]
        
        Encoding["Encoding Info<br/>- HasModrm<br/>- HasSib<br/>- HasDisp<br/>- Prefixes"]
        
        Modes["Mode Info<br/>- OpMode<br/>- AddrMode<br/>- DefCode/Data/Stack"]
        
        Flags["Flags Access<br/>- FlagsAccess<br/>- RflAccess<br/>- Tested/Modified/etc"]
        
        Meta["Metadata<br/>- ValidModes<br/>- ValidPrefixes<br/>- CpuidFlag<br/>- ExceptionType"]
    end
    
    subgraph "ND_OPERAND Structure"
        OpType["Type<br/>- ND_OP_REG<br/>- ND_OP_MEM<br/>- ND_OP_IMM<br/>- ND_OP_OFFS"]
        
        OpInfo["Info Union<br/>- Register<br/>- Memory<br/>- Immediate<br/>- RelativeOffset"]
        
        OpAccess["Access<br/>- Read/Write<br/>- Conditional<br/>- Prefetch"]
    end
    
    Operands --> OpType
    Operands --> OpInfo
    Operands --> OpAccess
```

**Sources**: [inc/bdx86_core.h:1100-1400](), [README.md:124-127]()

### INSTRUX_MINI Structure  

The `INSTRUX_MINI` structure provides essential instruction information in a compact 64-byte format for performance-critical applications.

```mermaid
graph TD
    subgraph "INSTRUX_MINI Structure (64 bytes)"
        MiniBasic["Core Fields<br/>- Length<br/>- Instruction<br/>- Category<br/>- OperandsCount"]
        
        MiniEncoding["Encoding Essentials<br/>- HasModrm<br/>- HasSib<br/>- HasDisp<br/>- OpMode/AddrMode"]
        
        MiniAccess["Access Summary<br/>- MemoryAccess<br/>- RipAccess<br/>- StackAccess"]
    end
    
    subgraph "Metadata APIs"
        GetOperandMini["NdGetOperandMini<br/>Decode specific operand"]
        GetValidModesMini["NdGetValidModesMini<br/>Get valid CPU modes"]
        GetStackAccessMini["NdGetStackAccessMini<br/>Get stack access type"]
        GetMoreMini["... other APIs<br/>in bdx86_api_mini.h"]
    end
    
    MiniBasic --> GetOperandMini
    MiniBasic --> GetValidModesMini  
    MiniBasic --> GetStackAccessMini
    MiniBasic --> GetMoreMini
```

**Sources**: [README.md:196-205](), [CHANGELOG.md:11-16]()

### ND_CONTEXT Structure

The `ND_CONTEXT` structure controls decoding behavior and must be initialized before use with context-aware APIs.

```mermaid
graph LR
    subgraph "ND_CONTEXT Configuration"
        DefCode["DefCode<br/>ND_CODE_16/32/64"]
        DefData["DefData<br/>ND_DATA_16/32/64"] 
        DefStack["DefStack<br/>ND_STACK_16/32/64"]
        VendMode["VendMode<br/>ND_VEND_ANY/INTEL/AMD"]
        FeatMode["FeatMode<br/>ND_FEAT_ALL/NONE/specific"]
    end
    
    subgraph "Initialization"
        NdInitContext["NdInitContext(&ctx)<br/>Initialize context"]
        SetParams["Set parameters<br/>DefCode, DefData, etc."]
        UseContext["Use with decode APIs<br/>NdDecodeWithContext"]
    end
    
    NdInitContext --> SetParams
    SetParams --> UseContext
    DefCode --> SetParams
    DefData --> SetParams
    DefStack --> SetParams
    VendMode --> SetParams
    FeatMode --> SetParams
```

**Sources**: [README.md:305-321](), [inc/bdx86_core.h:33-52]()

## Decoding Constants and Modes

### Code, Data, and Stack Modes

The decoding APIs require specification of the execution context through mode constants:

| Mode Type | Constants | Description |
|-----------|-----------|-------------|
| **Code Mode** | `ND_CODE_16`, `ND_CODE_32`, `ND_CODE_64` | 16-bit, 32-bit, or 64-bit code execution mode |
| **Data Mode** | `ND_DATA_16`, `ND_DATA_32`, `ND_DATA_64` | Default data operand size |
| **Stack Mode** | `ND_STACK_16`, `ND_STACK_32`, `ND_STACK_64` | Stack address size |

**Sources**: [inc/bdx86_core.h:55-73]()

### Vendor and Feature Modes

```mermaid
graph TB
    subgraph "Vendor Preferences"
        VEND_ANY["ND_VEND_ANY<br/>Generic decode"]
        VEND_INTEL["ND_VEND_INTEL<br/>Prefer Intel encodings"]
        VEND_AMD["ND_VEND_AMD<br/>Prefer AMD encodings"]
    end
    
    subgraph "Feature Modes"
        FEAT_ALL["ND_FEAT_ALL<br/>All features enabled"]
        FEAT_NONE["ND_FEAT_NONE<br/>No features enabled"]
        FEAT_SPECIFIC["Specific Features<br/>ND_FEAT_MPX<br/>ND_FEAT_CET<br/>ND_FEAT_APX<br/>etc."]
    end
    
    subgraph "Usage Impact"
        ConflictResolution["Conflict Resolution<br/>Handles ambiguous encodings"]
        WideNOPSpace["Wide NOP Space<br/>0F 1A/1B instruction handling"]
    end
    
    VEND_ANY --> ConflictResolution
    VEND_INTEL --> ConflictResolution
    VEND_AMD --> ConflictResolution
    
    FEAT_ALL --> WideNOPSpace
    FEAT_NONE --> WideNOPSpace
    FEAT_SPECIFIC --> WideNOPSpace
```

**Sources**: [inc/bdx86_core.h:28-52](), [README.md:190-191]()

## Status Codes and Error Handling

All decoding functions return an `NDSTATUS` value indicating success or failure:

```mermaid
graph TD
    subgraph "Status Checking"
        CallAPI["Call decode API<br/>status = NdDecodeEx(...)"]
        CheckStatus["ND_SUCCESS(status)"]
        HandleSuccess["Process INSTRUX<br/>Access instruction data"]
        HandleError["Handle error<br/>Invalid instruction<br/>Buffer too small<br/>etc."]
    end
    
    subgraph "Common Status Values"
        ND_STATUS_SUCCESS["ND_STATUS_SUCCESS<br/>Decode successful"]
        ND_STATUS_INVALID["ND_STATUS_INVALID_*<br/>Invalid instruction"]
        ND_STATUS_BUFFER["ND_STATUS_BUFFER_TOO_SMALL<br/>Need more bytes"]
    end
    
    CallAPI --> CheckStatus
    CheckStatus -->|True| HandleSuccess
    CheckStatus -->|False| HandleError
    
    ND_STATUS_SUCCESS --> HandleSuccess
    ND_STATUS_INVALID --> HandleError
    ND_STATUS_BUFFER --> HandleError
```

**Sources**: [README.md:240-245](), [inc/bddisasm_status.h]()

## Operand Access and Analysis

### Operand Type System

The API provides a rich type system for analyzing instruction operands:

```mermaid
graph TB
    subgraph "Operand Types (ND_OPERAND_TYPE)"
        ND_OP_REG["ND_OP_REG<br/>Register operand"]
        ND_OP_MEM["ND_OP_MEM<br/>Memory operand"]
        ND_OP_IMM["ND_OP_IMM<br/>Immediate operand"]
        ND_OP_OFFS["ND_OP_OFFS<br/>Relative offset"]
        ND_OP_ADDR["ND_OP_ADDR<br/>Absolute address"]
        ND_OP_CONST["ND_OP_CONST<br/>Implicit constant"]
    end
    
    subgraph "Register Analysis"
        ND_IS_OP_REG["ND_IS_OP_REG(op,type,size,reg)<br/>Check specific register"]
        RegTypes["Register Types<br/>ND_REG_GPR<br/>ND_REG_SSE<br/>ND_REG_CR<br/>etc."]
    end
    
    subgraph "Memory Analysis"
        MemoryInfo["Memory Info<br/>HasBase/Index/Disp<br/>Segment<br/>Scale"]
        IsStack["IsStack<br/>Stack access indicator"]
        VSIB["VSIB Info<br/>Vector addressing"]
    end
    
    ND_OP_REG --> ND_IS_OP_REG
    ND_OP_REG --> RegTypes
    ND_OP_MEM --> MemoryInfo
    ND_OP_MEM --> IsStack
    ND_OP_MEM --> VSIB
```

**Sources**: [inc/bdx86_core.h:472-485](), [inc/bdx86_core.h:446-463](), [README.md:260-289]()

### Access Pattern Analysis

```mermaid
graph LR
    subgraph "Access Flags"
        ND_ACCESS_READ["ND_ACCESS_READ<br/>Operand is read"]
        ND_ACCESS_WRITE["ND_ACCESS_WRITE<br/>Operand is written"]
        ND_ACCESS_COND_READ["ND_ACCESS_COND_READ<br/>Conditional read"]
        ND_ACCESS_COND_WRITE["ND_ACCESS_COND_WRITE<br/>Conditional write"]
    end
    
    subgraph "Combined Masks"
        ND_ACCESS_ANY_READ["ND_ACCESS_ANY_READ<br/>Any read access"]
        ND_ACCESS_ANY_WRITE["ND_ACCESS_ANY_WRITE<br/>Any write access"]
    end
    
    subgraph "Usage Examples"
        CheckMemRead["if (ix.MemoryAccess & ND_ACCESS_ANY_READ)"]
        CheckRegWrite["if (operand.Access & ND_ACCESS_WRITE)"]
        CheckBranch["if (ix.RipAccess & ND_ACCESS_ANY_WRITE)"]
    end
    
    ND_ACCESS_READ --> ND_ACCESS_ANY_READ
    ND_ACCESS_COND_READ --> ND_ACCESS_ANY_READ
    ND_ACCESS_WRITE --> ND_ACCESS_ANY_WRITE
    ND_ACCESS_COND_WRITE --> ND_ACCESS_ANY_WRITE
    
    ND_ACCESS_ANY_READ --> CheckMemRead
    ND_ACCESS_WRITE --> CheckRegWrite
    ND_ACCESS_ANY_WRITE --> CheckBranch
```

**Sources**: [inc/bdx86_core.h:260-267](), [README.md:253-257]()

## Helper Macros and Utilities

### Instruction Property Macros

The API provides numerous helper macros for quick instruction analysis:

```mermaid
graph TB
    subgraph "Instruction Attributes"
        ND_HAS_MODRM["ND_HAS_MODRM(ix)<br/>Has ModR/M byte"]
        ND_HAS_VSIB["ND_HAS_VSIB(ix)<br/>Uses VSIB addressing"]  
        ND_HAS_VECTOR["ND_HAS_VECTOR(ix)<br/>Vector instruction"]
        ND_HAS_CONDITION["ND_HAS_CONDITION(ix)<br/>Conditional instruction"]
    end
    
    subgraph "Prefix Support"
        ND_LOCK_SUPPORT["ND_LOCK_SUPPORT(ix)<br/>Accepts LOCK prefix"]
        ND_REP_SUPPORT["ND_REP_SUPPORT(ix)<br/>Accepts REP prefix"]
        ND_HLE_SUPPORT["ND_HLE_SUPPORT(ix)<br/>Supports HLE"]
    end
    
    subgraph "EVEX Decorators"
        ND_MASK_SUPPORT["ND_MASK_SUPPORT(ix)<br/>Supports masking"]
        ND_ZERO_SUPPORT["ND_ZERO_SUPPORT(ix)<br/>Supports zeroing"]
        ND_BROADCAST_SUPPORT["ND_BROADCAST_SUPPORT(ix)<br/>Supports broadcast"]
    end
    
    subgraph "Implementation"
        FlagBits["Bitfield checks against<br/>ix->Attributes<br/>ix->ValidPrefixes<br/>ix->ValidDecorators"]
    end
    
    ND_HAS_MODRM --> FlagBits
    ND_HAS_VSIB --> FlagBits
    ND_LOCK_SUPPORT --> FlagBits
    ND_MASK_SUPPORT --> FlagBits
```

**Sources**: [inc/bdx86_core.h:396-429]()

### Data Manipulation Macros

```mermaid
graph LR  
    subgraph "Sign Extension"
        ND_SIGN_EX_8["ND_SIGN_EX_8(x)<br/>8-bit to 64-bit"]
        ND_SIGN_EX_16["ND_SIGN_EX_16(x)<br/>16-bit to 64-bit"] 
        ND_SIGN_EX_32["ND_SIGN_EX_32(x)<br/>32-bit to 64-bit"]
        ND_SIGN_EX["ND_SIGN_EX(sz,x)<br/>Generic extension"]
    end
    
    subgraph "Data Access"
        ND_FETCH_8["ND_FETCH_8(b)<br/>Read 8-bit value"]
        ND_FETCH_16["ND_FETCH_16(b)<br/>Read 16-bit value"]
        ND_FETCH_32["ND_FETCH_32(b)<br/>Read 32-bit value"]
        ND_FETCH_64["ND_FETCH_64(b)<br/>Read 64-bit value"]
    end
    
    subgraph "Bit Operations"
        ND_GET_BIT["ND_GET_BIT(bit,x)<br/>Extract specific bit"]
        ND_MSB["ND_MSB(sz,x)<br/>Most significant bit"]
        ND_TRIM["ND_TRIM(sz,x)<br/>Trim to size"]
    end
```

**Sources**: [inc/bdx86_core.h:360-391]()

## Practical Usage Examples

### Basic Decoding Pattern

```c
INSTRUX ix;
uint8_t code[] = { 0x48, 0x8B, 0x48, 0x28 };
NDSTATUS status = NdDecodeEx(&ix, code, sizeof(code), ND_CODE_64, ND_DATA_64);

if (!ND_SUCCESS(status)) {
    // Handle decode error
    return;
}

// Access instruction properties
if (ix.Instruction == ND_INS_MOV) {
    // This is a MOV instruction
}

if (ix.MemoryAccess & ND_ACCESS_ANY_READ) {
    // Instruction reads memory
}
```

### Context-Based Decoding

```c
ND_CONTEXT ctx;
INSTRUX ix;

// Initialize once
NdInitContext(&ctx);
ctx.DefCode = ND_CODE_64;
ctx.DefData = ND_DATA_64;
ctx.DefStack = ND_STACK_64;
ctx.VendMode = ND_VEND_ANY;
ctx.FeatMode = ND_FEAT_ALL;

// Reuse context for multiple decodes
NDSTATUS status = NdDecodeWithContext(&ix, code, sizeof(code), &ctx);
```

### Minimal API Usage

```c
INSTRUX_MINI ix;
ND_OPERAND op;

// Decode with minimal structure
NDSTATUS status = NdDecodeMini(&ix, code, sizeof(code), ND_CODE_64);

// Get specific operand when needed
status = NdGetOperandMini(&ix, 0, &op);

// Access metadata through API
uint32_t validModes = NdGetValidModesMini(&ix);
```

**Sources**: [README.md:211-350]()

---

