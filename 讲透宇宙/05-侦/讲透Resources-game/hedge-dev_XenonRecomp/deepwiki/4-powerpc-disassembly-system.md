<!-- source: DeepWiki mcp.deepwiki.com · repo hedge-dev/XenonRecomp · page 4 PowerPC Disassembly System · fetched 2026-11-16 -->

# PowerPC Disassembly System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [thirdparty/disasm/ppc-dis.c](thirdparty/disasm/ppc-dis.c)
- [thirdparty/disasm/ppc-inst.h](thirdparty/disasm/ppc-inst.h)

</details>



## Purpose and Scope

The PowerPC Disassembly System provides comprehensive instruction decoding capabilities for PowerPC architecture binaries within the XenonRecomp project. This system serves as a critical component in the recompilation pipeline, translating raw PowerPC instruction bytes into structured, analyzable data that the core recompiler can process and convert to target code.

The system handles the complete PowerPC instruction set including standard PowerPC instructions, AltiVec/VMX extensions, SPE (Signal Processing Engine) instructions, and Xbox 360-specific VMX128 extensions. For information about how this disassembly integrates with the broader recompilation process, see [Core Recompilation Engine](#3). For details about the generic disassembly interface, see [Generic Disassembly Interface](#4.1). For PowerPC-specific instruction format handling, see [PowerPC Instruction Decoding](#4.2).

## System Architecture

The PowerPC disassembly system follows a layered architecture that separates generic disassembly interfaces from PowerPC-specific implementation details.

```mermaid
graph TB
    subgraph "Recompiler Integration"
        RECOMP["XenonRecomp<br/>recompiler.cpp"]
        INSTLOOP["Instruction Loop<br/>Disassemble & Process"]
    end
    
    subgraph "PowerPC Disassembly Interface"
        PPCINTERFACE["ppc::Disassemble()<br/>Entry Point"]
        DISASM_INFO["disassemble_info<br/>Callback Structure"]
    end
    
    subgraph "PowerPC Implementation"
        PPC_DIS["print_insn_powerpc()<br/>thirdparty/disasm/ppc-dis.c"]
        OPCODE_TABLE["powerpc_opcodes[]<br/>Instruction Table"]
        OPERAND_TABLE["powerpc_operands[]<br/>Operand Definitions"]
    end
    
    subgraph "Instruction Data"
        PPC_INST_H["PPC_INST_*<br/>thirdparty/disasm/ppc-inst.h"]
        OPCODE_STRUCT["powerpc_opcode<br/>Instruction Format"]
        OPERAND_STRUCT["powerpc_operand<br/>Field Definitions"]
    end
    
    RECOMP --> INSTLOOP
    INSTLOOP --> PPCINTERFACE
    PPCINTERFACE --> DISASM_INFO
    DISASM_INFO --> PPC_DIS
    PPC_DIS --> OPCODE_TABLE
    PPC_DIS --> OPERAND_TABLE
    OPCODE_TABLE --> OPCODE_STRUCT
    OPERAND_TABLE --> OPERAND_STRUCT
    PPC_INST_H --> OPCODE_TABLE
```

**Sources:** [thirdparty/disasm/ppc-dis.c:1-100](), [thirdparty/disasm/ppc-inst.h:1-50]()

## Core Data Structures

The system is built around several key data structures that define instruction formats and operand handling.

### PowerPC Opcode Structure

```mermaid
graph LR
    subgraph "powerpc_opcode Structure"
        NAME["name<br/>Instruction Mnemonic"]
        OPCODE["opcode<br/>Binary Pattern"]
        MASK["mask<br/>Significant Bits"]
        FLAGS["flags<br/>Architecture Support"]
        OPERANDS["operands<br/>Operand Indices"]
    end
    
    subgraph "Supporting Tables"
        OPC_TABLE["powerpc_opcodes[]<br/>Complete Instruction Set"]
        OPERAND_TABLE["powerpc_operands[]<br/>Operand Definitions"]
        INST_CONSTANTS["PPC_INST_*<br/>Instruction IDs"]
    end
    
    NAME --> OPC_TABLE
    OPCODE --> OPC_TABLE
    MASK --> OPC_TABLE
    FLAGS --> OPC_TABLE
    OPERANDS --> OPERAND_TABLE
    INST_CONSTANTS --> OPC_TABLE
```

**Sources:** [thirdparty/disasm/ppc-dis.c:47-53](), [thirdparty/disasm/ppc-inst.h:1-1849]()

### PowerPC Operand System

The operand system defines how instruction fields are extracted and interpreted:

| Operand Type | Description | Examples |
|--------------|-------------|----------|
| `PPC_OPERAND_GPR` | General Purpose Register | `r0`, `r31` |
| `PPC_OPERAND_FPR` | Floating Point Register | `f0`, `f31` |
| `PPC_OPERAND_VR` | Vector Register | `v0`, `v31` |
| `PPC_OPERAND_CR` | Condition Register Field | `cr0`, `cr7` |
| `PPC_OPERAND_SIGNED` | Signed Immediate | Branch displacements |
| `PPC_OPERAND_RELATIVE` | PC-Relative Address | Branch targets |

**Sources:** [thirdparty/disasm/ppc-dis.c:150-198](), [thirdparty/disasm/ppc-dis.c:206-295]()

## Instruction Decoding Process

The instruction decoding follows a systematic approach to transform binary instruction words into structured information.

```mermaid
graph TD
    START["Raw Instruction Word<br/>(32-bit)"] --> LOOKUP["Opcode Table Lookup<br/>powerpc_opcodes[]"]
    LOOKUP --> MATCH{"Opcode Match<br/>(insn & mask) == opcode"}
    MATCH -->|No| NEXT["Try Next Entry"]
    NEXT --> LOOKUP
    MATCH -->|Yes| EXTRACT["Extract Operands<br/>Using operand definitions"]
    
    EXTRACT --> CHECKFLAGS{"Architecture Flags<br/>Compatible?"}
    CHECKFLAGS -->|No| NEXT
    CHECKFLAGS -->|Yes| DECODE["Decode Each Operand"]
    
    DECODE --> REGCHECK["Register Field<br/>Extraction"]
    DECODE --> IMMCHECK["Immediate Value<br/>Processing"]
    DECODE --> ADDRCHECK["Address Calculation<br/>Relative/Absolute"]
    
    REGCHECK --> FORMAT["Format Output"]
    IMMCHECK --> FORMAT
    ADDRCHECK --> FORMAT
    FORMAT --> RESULT["Formatted Instruction<br/>String"]
```

**Sources:** [thirdparty/disasm/ppc-dis.c:2850-3000]()

## Architecture Support Flags

The system supports multiple PowerPC variants through architecture flags:

```mermaid
graph LR
    subgraph "Architecture Variants"
        PPC_BASIC["PPC_OPCODE_PPC<br/>Standard PowerPC"]
        PPC_64["PPC_OPCODE_64<br/>64-bit Extensions"]
        PPC_ALTIVEC["PPC_OPCODE_ALTIVEC<br/>Vector Extensions"]
        PPC_VMX128["PPC_OPCODE_VMX_128<br/>Xbox 360 Extensions"]
        PPC_SPE["PPC_OPCODE_SPE<br/>Signal Processing"]
        PPC_POWER4["PPC_OPCODE_POWER4<br/>Power4 Specific"]
    end
    
    subgraph "Instruction Selection"
        OPCODE_ENTRY["powerpc_opcode.flags"]
        DIALECT["Dialect Parameter"]
        FILTER["Instruction Filtering"]
    end
    
    PPC_BASIC --> OPCODE_ENTRY
    PPC_64 --> OPCODE_ENTRY
    PPC_ALTIVEC --> OPCODE_ENTRY
    PPC_VMX128 --> OPCODE_ENTRY
    PPC_SPE --> OPCODE_ENTRY
    PPC_POWER4 --> OPCODE_ENTRY
    
    OPCODE_ENTRY --> FILTER
    DIALECT --> FILTER
    FILTER --> RESULT["Applicable Instructions"]
```

**Sources:** [thirdparty/disasm/ppc-dis.c:56-147]()

## Operand Extraction Functions

The system includes specialized functions for complex operand formats:

| Function | Purpose | Usage |
|----------|---------|-------|
| `insert_spr()` / `extract_spr()` | Special Purpose Register encoding | SPR numbers with bit flipping |
| `insert_fxm()` / `extract_fxm()` | Condition Register mask handling | `mtcrf` / `mfcr` instructions |
| `insert_bdm()` / `extract_bdm()` | Branch prediction hints | Negative branch prediction |
| `insert_sh6()` / `extract_sh6()` | 6-bit shift amounts | 64-bit rotate/shift operations |
| `insert_mb6()` / `extract_mb6()` | 6-bit mask boundaries | 64-bit rotate/mask operations |

**Sources:** [thirdparty/disasm/ppc-dis.c:355-399](), [thirdparty/disasm/ppc-dis.c:515-605]()

## Integration with Recompiler

The PowerPC disassembly system integrates directly with the recompilation pipeline:

```mermaid
graph TB
    subgraph "Recompilation Flow"
        FUNCTION["Function Analysis<br/>Function Discovery"]
        INSTADDR["Instruction Address<br/>Current PC"]
        RAWBYTES["Raw Instruction Bytes<br/>From XEX Image"]
    end
    
    subgraph "Disassembly Interface"
        DISASM_CALL["ppc::Disassemble()"]
        DISASM_INFO_STRUCT["disassemble_info<br/>Configuration"]
        PRINT_FUNC["print_insn_powerpc()"]
    end
    
    subgraph "Instruction Processing"
        DECODED_INST["Decoded Instruction"]
        OPERAND_VALUES["Extracted Operands"]
        INST_TYPE["Instruction Type"]
    end
    
    subgraph "Code Generation"
        SWITCH_GEN["Instruction Switch<br/>Generation"]
        CPP_CODE["C++ Code Output"]
    end
    
    FUNCTION --> INSTADDR
    INSTADDR --> RAWBYTES
    RAWBYTES --> DISASM_CALL
    DISASM_CALL --> DISASM_INFO_STRUCT
    DISASM_INFO_STRUCT --> PRINT_FUNC
    PRINT_FUNC --> DECODED_INST
    DECODED_INST --> OPERAND_VALUES
    DECODED_INST --> INST_TYPE
    OPERAND_VALUES --> SWITCH_GEN
    INST_TYPE --> SWITCH_GEN
    SWITCH_GEN --> CPP_CODE
```

**Sources:** [thirdparty/disasm/ppc-dis.c:2700-2900]()

## Instruction Categories

The system handles numerous instruction categories defined in the constant definitions:

### Vector Instructions (AltiVec/VMX)
- Standard VMX: `PPC_INST_VADDFP`, `PPC_INST_VMULFP`, `PPC_INST_VPERM`
- Xbox 360 VMX128: `PPC_INST_VADDFP128`, `PPC_INST_VPERM128`, `PPC_INST_LVX128`

### SPE (Signal Processing Engine)
- Arithmetic: `PPC_INST_EVADDW`, `PPC_INST_EVMULW`, `PPC_INST_EVDIVWS`
- Load/Store: `PPC_INST_EVLDD`, `PPC_INST_EVSTDD`, `PPC_INST_EVLDW`

### Standard PowerPC
- Integer: `PPC_INST_ADD`, `PPC_INST_SUBF`, `PPC_INST_MULLI`
- Floating Point: `PPC_INST_FADD`, `PPC_INST_FMUL`, `PPC_INST_FDIV`
- Branch: `PPC_INST_B`, `PPC_INST_BC`, `PPC_INST_BLR`

**Sources:** [thirdparty/disasm/ppc-inst.h:120-336](), [thirdparty/disasm/ppc-inst.h:560-695]()

## Error Handling and Validation

The disassembler includes comprehensive validation for instruction operands:

```mermaid
graph TD
    OPERAND["Operand Extraction"] --> VALIDATE["Validation Check"]
    VALIDATE --> REGRANGE{"Register Range<br/>Valid?"}
    VALIDATE --> IMMRANGE{"Immediate Range<br/>Valid?"}
    VALIDATE --> ARCHCOMPAT{"Architecture<br/>Compatible?"}
    
    REGRANGE -->|Invalid| ERROR["Mark Invalid<br/>*invalid = 1"]
    IMMRANGE -->|Invalid| ERROR
    ARCHCOMPAT -->|Invalid| ERROR
    
    REGRANGE -->|Valid| FORMAT["Format Operand"]
    IMMRANGE -->|Valid| FORMAT
    ARCHCOMPAT -->|Valid| FORMAT
    
    ERROR --> OUTPUT["Output with Warning"]
    FORMAT --> OUTPUT
```

**Sources:** [thirdparty/disasm/ppc-dis.c:916-1155](), [thirdparty/disasm/ppc-dis.c:1234-1258]()

---

