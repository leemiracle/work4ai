<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · extra page Instruction Decoding Engine · fetched 2026-11-16 -->

# Instruction Decoding Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm/bdx86_decoder.c](bddisasm/bdx86_decoder.c)
- [bddisasm/include/bdx86_mnemonics.h](bddisasm/include/bdx86_mnemonics.h)
- [bddisasm/include/bdx86_table_evex.h](bddisasm/include/bdx86_table_evex.h)
- [bddisasm/include/bdx86_table_root.h](bddisasm/include/bdx86_table_root.h)
- [bddisasm/include/bdx86_table_vex.h](bddisasm/include/bdx86_table_vex.h)
- [bddisasm/include/bdx86_table_xop.h](bddisasm/include/bdx86_table_xop.h)
- [bddisasm/include/bdx86_tabledefs.h](bddisasm/include/bdx86_tabledefs.h)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This page covers the core table-driven instruction decoder within the bddisasm library. The instruction decoding engine is responsible for parsing raw x86/x64 instruction bytes and producing structured `INSTRUX` data containing detailed information about each decoded instruction.

For information about instruction formatting and text output, see [Instruction Formatting](#2.1.2). For the complete API reference including all decode functions, see [Core API Reference](#2.1.3).

## Overview

The bddisasm instruction decoding engine uses a table-driven approach to decode x86/x64 instructions. The decoder processes instruction bytes sequentially, using hierarchical lookup tables to identify instructions and extract operand information. The engine supports all major x86 instruction encodings including Legacy, VEX, EVEX, XOP, and REX2 prefixes.

### Decoding Pipeline

```mermaid
flowgraph TD
    input["Raw Instruction Bytes"]
    context["ND_CONTEXT"]
    fetch_prefix["NdFetchPrefixes()"]
    fetch_opcode["NdFetchOpcodes()"]
    fetch_modrm["NdFetchModrmSibDisplacement()"]
    fetch_imm["NdFetchImmediates()"]
    table_lookup["Table Lookup System"]
    instrux["INSTRUX Structure"]
    
    input --> fetch_prefix
    context --> fetch_prefix
    fetch_prefix --> fetch_opcode
    fetch_opcode --> table_lookup
    table_lookup --> fetch_modrm
    fetch_modrm --> fetch_imm
    fetch_imm --> instrux
```

Sources: [bddisasm/bdx86_decoder.c:583-752](), [bddisasm/bdx86_decoder.c:756-801](), [bddisasm/bdx86_decoder.c:934-1014]()

## Core Data Structures

### INSTRUX and INSTRUX_MINI

The decoder produces two types of output structures:

- **`INSTRUX`**: Full ~480-byte structure containing complete instruction information
- **`INSTRUX_MINI`**: Compact 64-byte structure with core instruction data only

```mermaid
classDiagram
    class INSTRUX {
        +Length: UINT8
        +OpOffset: UINT8
        +PrimaryOpCode: UINT8
        +HasModRm: BOOL
        +HasSib: BOOL
        +HasDisp: BOOL
        +ModRm: ModRm
        +Sib: Sib
        +Displacement: UINT64
        +Operands[]: ND_OPERAND
        +Instruction: UINT16
        +Category: UINT8
        +IsaSet: UINT8
    }
    
    class INSTRUX_MINI {
        +Length: UINT8
        +OpOffset: UINT8
        +PrimaryOpCode: UINT8
        +HasModRm: BOOL
        +HasSib: BOOL
        +HasDisp: BOOL
        +Instruction: UINT16
        +Category: UINT8
    }
    
    class ND_INTERNAL_CONTEXT {
        +Context: ND_CONTEXT*
        +Idbe: ND_IDBE*
        +Instrux: INSTRUX_MINI*
    }
```

Sources: [bddisasm/bdx86_decoder.c:57-63]()

### Instruction Database Entry (ND_IDBE)

The `ND_IDBE` structure contains pre-computed instruction metadata used during decoding:

```mermaid
classDiagram
    class ND_IDBE {
        +Instruction: UINT16
        +Category: UINT8
        +IsaSet: UINT8
        +Mnemonic: UINT16
        +ValidPrefixes: UINT16
        +ValidModes: UINT32
        +OpsCount: UINT8
        +TupleType: UINT8
        +ExcType: UINT8
        +TestedFlags: UINT32
        +ModifiedFlags: UINT32
        +Operands[10]: UINT64
    }
```

Sources: [bddisasm/include/bdx86_tabledefs.h:420-459]()

## Table-Driven Lookup System

The decoder uses a hierarchical table system to identify instructions. Tables are organized by encoding type and use various instruction fields as indices.

### Table Hierarchy

```mermaid
flowchart TD
    root["Root Table (gLegacyMap_opcode)"]
    vex["VEX Tables"]
    evex["EVEX Tables"] 
    xop["XOP Tables"]
    
    root --> opcode["Opcode Lookup"]
    opcode --> modrm_reg["ModR/M.reg Tables"]
    opcode --> modrm_mod["ModR/M.mod Tables"]
    opcode --> prefix["Mandatory Prefix Tables"]
    
    vex --> vex_m["VEX.mmmmm Tables"]
    vex_m --> vex_pp["VEX.pp Tables"]
    vex_pp --> vex_l["VEX.L Tables"]
    vex_l --> vex_w["VEX.W Tables"]
    
    evex --> evex_m["EVEX.mmmmm Tables"]
    evex_m --> evex_pp["EVEX.pp Tables"]
    evex_pp --> evex_l["EVEX.L'L Tables"]
    evex_l --> evex_w["EVEX.W Tables"]
    
    xop --> xop_m["XOP.mmmmm Tables"]
```

Sources: [bddisasm/bdx86_decoder.c:44-54](), [bddisasm/include/bdx86_tabledefs.h:13-180]()

### Table Types

The decoder uses different table types for various instruction encoding fields:

| Table Type | Purpose | Size | Index Field |
|------------|---------|------|-------------|
| `ND_ILUT_OPCODE` | Opcode lookup | 256 | Primary opcode byte |
| `ND_ILUT_MODRM_REG` | ModR/M.reg field | 8 | ModR/M.reg (bits 3-5) |
| `ND_ILUT_MODRM_MOD` | ModR/M.mod field | 2 | ModR/M.mod (bits 6-7) |
| `ND_ILUT_MAN_PREFIX` | Mandatory prefixes | 4 | 66h, F3h, F2h prefixes |
| `ND_ILUT_EX_M` | Extension map field | 32 | VEX/EVEX/XOP.mmmmm |
| `ND_ILUT_EX_PP` | Extension prefix | 4 | VEX/EVEX/XOP.pp |

Sources: [bddisasm/include/bdx86_tabledefs.h:233-253]()

## Decoding Process

### Prefix Processing

The decoder first processes instruction prefixes using `NdFetchPrefixes()`:

```mermaid
sequenceDiagram
    participant D as Decoder
    participant PM as gPrefixesMap
    participant F as Fetch Functions
    
    D->>PM: Check prefix byte
    alt Legacy Prefix
        D->>D: Set prefix flags
    else REX Prefix
        D->>D: Set REX fields
    else VEX/EVEX/XOP
        D->>F: NdFetchVex2/3()
        D->>F: NdFetchEvex()
        D->>F: NdFetchXop()
    else REX2 Prefix
        D->>F: NdFetchRex2()
    end
```

Sources: [bddisasm/bdx86_decoder.c:583-752]()

### Opcode and Table Lookup

After processing prefixes, the decoder extracts opcodes and performs table lookup:

1. **Primary Opcode**: First opcode byte
2. **Escape Opcodes**: 0x0F, 0x38, 0x3A sequences for extended opcodes
3. **Table Navigation**: Use instruction fields to traverse lookup tables
4. **Instruction Identification**: Reach final `ND_TABLE_INSTRUCTION` node

```mermaid
flowchart LR
    start["Start"] --> opcode1["Primary Opcode"]
    opcode1 --> escape{"Escape Opcode?"}
    escape -->|"0x0F"| opcode2["Secondary Opcode"]
    escape -->|"No"| lookup["Table Lookup"]
    opcode2 --> escape2{"0x38/0x3A?"}
    escape2 -->|"Yes"| opcode3["Tertiary Opcode"]
    escape2 -->|"No"| lookup
    opcode3 --> lookup
    lookup --> instruction["ND_TABLE_INSTRUCTION"]
```

Sources: [bddisasm/bdx86_decoder.c:756-801]()

### ModR/M, SIB, and Displacement Processing

The `NdFetchModrmSibDisplacement()` function handles addressing mode processing:

```mermaid
flowchart TD
    check_modrm["Check ModR/M Required"]
    fetch_modrm["NdFetchModrm()"]
    check_sib["ModR/M.rm == 4 && mod != 3?"]
    fetch_sib["NdFetchSib()"]
    check_disp["Displacement Required?"]
    fetch_disp["NdFetchDisplacement()"]
    complete["Complete"]
    
    check_modrm -->|"Required"| fetch_modrm
    check_modrm -->|"Not Required"| complete
    fetch_modrm --> check_sib
    check_sib -->|"Yes"| fetch_sib
    check_sib -->|"No"| check_disp
    fetch_sib --> check_disp
    check_disp -->|"Required"| fetch_disp
    check_disp -->|"Not Required"| complete
    fetch_disp --> complete
```

Sources: [bddisasm/bdx86_decoder.c:934-1014]()

## API Entry Points

The decoder provides multiple API entry points with different complexity levels:

### Main Decode Functions

| Function | Description | Use Case |
|----------|-------------|----------|
| `NdDecodeEx()` | Basic decode with buffer size | Standard decoding |
| `NdDecodeWithContext()` | Full-featured decode | Advanced configuration |
| `NdDecodeMini()` | Minimal decode output | Performance-critical code |
| `NdDecodeWithContextMini()` | Mini decode with context | Advanced + performance |

### Legacy Compatibility Functions

| Function | Description | Limitation |
|----------|-------------|------------|
| `NdDecode()` | No buffer size check | Unsafe, deprecated |
| `NdDecodeEx2()` | With preferred vendor | Limited configuration |

Sources: [README.md:183-189](), [README.md:194-205]()

### Context Initialization

The `ND_CONTEXT` structure must be initialized before use:

```c
ND_CONTEXT ctx;
NdInitContext(&ctx);
ctx.DefCode = ND_CODE_64;    // 64-bit mode
ctx.DefData = ND_DATA_64;    // 64-bit data
ctx.VendMode = ND_VEND_ANY;  // Any vendor
ctx.FeatMode = ND_FEAT_ALL;  // All features
```

Sources: [README.md:304-320]()

## Performance Characteristics

The instruction decoder is optimized for high performance:

- **Speed**: Less than 300 CPU clocks per instruction on Intel Core i7-8650U
- **Memory**: Zero dynamic memory allocation
- **Thread Safety**: Fully thread-safe by design
- **Size**: Minimal memory footprint with pre-computed tables

Sources: [README.md:16-21](), [docs/source/index.rst:54-69]()

---

