<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page RISC-V Instruction Decoding · fetched 2026-11-19 -->

# RISC-V Instruction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/generic/isa.hh](src/arch/generic/isa.hh)
- [src/arch/riscv/RiscvISA.py](src/arch/riscv/RiscvISA.py)
- [src/arch/riscv/faults.cc](src/arch/riscv/faults.cc)
- [src/arch/riscv/faults.hh](src/arch/riscv/faults.hh)
- [src/arch/riscv/insts/SConscript](src/arch/riscv/insts/SConscript)
- [src/arch/riscv/insts/standard.cc](src/arch/riscv/insts/standard.cc)
- [src/arch/riscv/insts/standard.hh](src/arch/riscv/insts/standard.hh)
- [src/arch/riscv/insts/unknown.hh](src/arch/riscv/insts/unknown.hh)
- [src/arch/riscv/insts/vector.cc](src/arch/riscv/insts/vector.cc)
- [src/arch/riscv/insts/vector.hh](src/arch/riscv/insts/vector.hh)
- [src/arch/riscv/interrupts.cc](src/arch/riscv/interrupts.cc)
- [src/arch/riscv/interrupts.hh](src/arch/riscv/interrupts.hh)
- [src/arch/riscv/isa.cc](src/arch/riscv/isa.cc)
- [src/arch/riscv/isa.hh](src/arch/riscv/isa.hh)
- [src/arch/riscv/isa/bitfields.isa](src/arch/riscv/isa/bitfields.isa)
- [src/arch/riscv/isa/decoder.isa](src/arch/riscv/isa/decoder.isa)
- [src/arch/riscv/isa/formats/amo.isa](src/arch/riscv/isa/formats/amo.isa)
- [src/arch/riscv/isa/formats/basic.isa](src/arch/riscv/isa/formats/basic.isa)
- [src/arch/riscv/isa/formats/compressed.isa](src/arch/riscv/isa/formats/compressed.isa)
- [src/arch/riscv/isa/formats/formats.isa](src/arch/riscv/isa/formats/formats.isa)
- [src/arch/riscv/isa/formats/fp.isa](src/arch/riscv/isa/formats/fp.isa)
- [src/arch/riscv/isa/formats/mem.isa](src/arch/riscv/isa/formats/mem.isa)
- [src/arch/riscv/isa/formats/standard.isa](src/arch/riscv/isa/formats/standard.isa)
- [src/arch/riscv/isa/formats/unknown.isa](src/arch/riscv/isa/formats/unknown.isa)
- [src/arch/riscv/isa/formats/vector_arith.isa](src/arch/riscv/isa/formats/vector_arith.isa)
- [src/arch/riscv/isa/formats/vector_conf.isa](src/arch/riscv/isa/formats/vector_conf.isa)
- [src/arch/riscv/isa/formats/vector_mem.isa](src/arch/riscv/isa/formats/vector_mem.isa)
- [src/arch/riscv/isa/includes.isa](src/arch/riscv/isa/includes.isa)
- [src/arch/riscv/isa/operands.isa](src/arch/riscv/isa/operands.isa)
- [src/arch/riscv/isa/templates/vector_arith.isa](src/arch/riscv/isa/templates/vector_arith.isa)
- [src/arch/riscv/isa/templates/vector_mem.isa](src/arch/riscv/isa/templates/vector_mem.isa)
- [src/arch/riscv/regs/misc.hh](src/arch/riscv/regs/misc.hh)
- [src/arch/riscv/types.hh](src/arch/riscv/types.hh)
- [src/arch/riscv/utility.hh](src/arch/riscv/utility.hh)

</details>



## Purpose and Scope

This page documents RISC-V instruction decoding in gem5, covering how the simulator parses and interprets RISC-V instruction encodings. Topics include the ISA decoder structure, instruction format templates (R, I, S, U, J, B types), compressed (16-bit) instruction support, and Control and Status Register (CSR) access instructions. For information about RISC-V vector extension decoding and micro-operation decomposition, see [RISC-V Vector Extension and Features](#6.3.2). For general RISC-V ISA state management and CSR implementation, see [RISC-V Architecture](#6.3).

---

## Decoding Pipeline Overview

The RISC-V instruction decoder transforms raw instruction encodings into executable `StaticInst` objects. The process begins with an `ExtMachInst` (extended machine instruction) that contains the raw 32-bit instruction word plus additional context like VTYPE and VL for vector instructions.

```mermaid
graph TD
    FetchedInst["Fetched Instruction<br/>(32-bit or 16-bit word)"]
    ExtMachInst["ExtMachInst (src/arch/riscv/types.hh)<br/>Raw bits + context"]
    Decoder["decoder.isa (src/arch/riscv/isa/decoder.isa)<br/>Hierarchical decode tree"]
    Bitfields["Bitfield Extraction<br/>QUADRANT, OPCODE5, FUNCT3, etc."]
    FormatMatch["Format Template Match<br/>ROp, IOp, BOp, etc."]
    Constructor["C++ Constructor<br/>Generated from .isa"]
    StaticInst["StaticInst Object (src/cpu/static_inst.hh)<br/>Ready to execute"]
    
    FetchedInst --> ExtMachInst
    ExtMachInst --> Decoder
    Decoder --> Bitfields
    Bitfields --> FormatMatch
    FormatMatch --> Constructor
    Constructor --> StaticInst
    
    Bitfields -.->|"QUADRANT=0x3"| Standard32["32-bit Instructions"]
    Bitfields -.->|"QUADRANT=0x0,0x1,0x2"| Compressed16["16-bit Compressed"]
```

**Decoder Flow from Bits to Executable Instruction**

The decoder operates as a hierarchical decision tree defined in [src/arch/riscv/isa/decoder.isa](). The `decode` keyword creates nested switch statements in the generated C++ code, with each level examining specific bitfields to narrow down the instruction type.

Sources: [src/arch/riscv/isa/decoder.isa:43-173]()

---

## Instruction Format Bitfields

RISC-V instructions use multiple standard encoding formats, each with specific bitfield layouts. The `ExtMachInst` type in gem5 provides accessor methods for all standard bitfields.

### Standard 32-bit Instruction Formats

| Format | Purpose | Key Bitfields | Example Instructions |
|--------|---------|---------------|---------------------|
| **R-type** | Register-register ops | `opcode[6:0]`, `rd[11:7]`, `funct3[14:12]`, `rs1[19:15]`, `rs2[24:20]`, `funct7[31:25]` | `add`, `sub`, `mul` |
| **I-type** | Immediate ops & loads | `opcode[6:0]`, `rd[11:7]`, `funct3[14:12]`, `rs1[19:15]`, `imm[31:20]` | `addi`, `lw`, `jalr` |
| **S-type** | Stores | `opcode[6:0]`, `funct3[14:12]`, `rs1[19:15]`, `rs2[24:20]`, `imm[31:25,11:7]` | `sw`, `sb`, `sd` |
| **B-type** | Branches | `opcode[6:0]`, `funct3[14:12]`, `rs1[19:15]`, `rs2[24:20]`, `imm[31,7,30:25,11:8]` | `beq`, `bne`, `blt` |
| **U-type** | Upper immediate | `opcode[6:0]`, `rd[11:7]`, `imm[31:12]` | `lui`, `auipc` |
| **J-type** | Jumps | `opcode[6:0]`, `rd[11:7]`, `imm[31,19:12,20,30:21]` | `jal` |

### Compressed (16-bit) Instruction Formats

Compressed instructions (RVC extension) use only 16 bits and have their own format encodings:

| Format | Bitfield Layout | Purpose |
|--------|-----------------|---------|
| **CR** | `funct4[15:12]`, `rd/rs1[11:7]`, `rs2[6:2]`, `op[1:0]` | Register operations |
| **CI** | `funct3[15:13]`, `imm[12]`, `rd/rs1[11:7]`, `imm[6:2]`, `op[1:0]` | Immediate operations |
| **CSS** | `funct3[15:13]`, `imm[12:7]`, `rs2[6:2]`, `op[1:0]` | Stack-relative stores |
| **CIW** | `funct3[15:13]`, `imm[12:5]`, `rd'[4:2]`, `op[1:0]` | Wide immediate |
| **CL/CS** | `funct3[15:13]`, `imm[12:10]`, `rs1'[9:7]`, `imm[6:5]`, `rd'/rs2'[4:2]`, `op[1:0]` | Loads/stores |
| **CB** | `funct3[15:13]`, `offset[12:10]`, `rs1'[9:7]`, `offset[6:2]`, `op[1:0]` | Branches |
| **CJ** | `funct3[15:13]`, `target[12:2]`, `op[1:0]` | Jumps |

The `QUADRANT` bitfield (bits [1:0]) distinguishes compressed instructions (0x0, 0x1, 0x2) from standard 32-bit instructions (0x3).

Sources: [src/arch/riscv/isa/bitfields.isa](), [src/arch/riscv/types.hh]()

---

## Decoder Structure and Hierarchy

The main decoder is implemented in [src/arch/riscv/isa/decoder.isa]() as a hierarchical tree of `decode` blocks. Each block examines specific bitfields and dispatches to nested decode levels or instruction format instantiations.

```mermaid
graph TD
    Root["decode QUADRANT"]
    Q0["0x0: Compressed<br/>Quadrant 0"]
    Q1["0x1: Compressed<br/>Quadrant 1"]
    Q2["0x2: Compressed<br/>Quadrant 2"]
    Q3["0x3: Standard 32-bit"]
    
    Root --> Q0
    Root --> Q1
    Root --> Q2
    Root --> Q3
    
    Q0 --> C_ADDI4SPN["decode COPCODE<br/>0x0: c_addi4spn"]
    Q0 --> C_FLD["0x1: c_fld/c_lw"]
    Q0 --> C_SD["0x5-0x7: Stores"]
    
    Q1 --> C_ADDI["decode COPCODE<br/>0x0: c_addi"]
    Q1 --> C_LI["0x2: c_li"]
    Q1 --> C_BRANCH["0x6-0x7: c_beqz/c_bnez"]
    
    Q2 --> C_SLLI["decode COPCODE<br/>0x0: c_slli"]
    Q2 --> C_LWSP["0x2: c_lwsp"]
    Q2 --> C_JR["0x4: c_jr/c_jalr/c_add"]
    
    Q3 --> OPCODE5["decode OPCODE5"]
    OPCODE5 --> OP_LOAD["0x00: Load<br/>decode FUNCT3"]
    OPCODE5 --> OP_IMM["0x04: OP-IMM<br/>decode FUNCT3"]
    OPCODE5 --> OP_REG["0x0C: OP<br/>decode FUNCT3,FUNCT7"]
    OPCODE5 --> OP_BRANCH["0x18: Branch<br/>decode FUNCT3"]
    OPCODE5 --> OP_SYSTEM["0x1C: System<br/>decode FUNCT3"]
    
    OP_LOAD --> LB["0x0: lb"]
    OP_LOAD --> LW["0x2: lw"]
    
    OP_IMM --> ADDI["0x0: addi"]
    OP_IMM --> SLTI["0x2: slti"]
    
    OP_REG --> ADD_SUB["0x0: add/sub<br/>based on FUNCT7"]
    OP_REG --> MUL["0x0,0x01: mul"]
    
    OP_SYSTEM --> ECALL["0x0: ecall/ebreak"]
    OP_SYSTEM --> CSRRW["0x1: csrrw"]
```

**Hierarchical Decoder Tree Structure**

The decoder uses the following key bitfields for hierarchical dispatch:

- **QUADRANT** [1:0]: Selects compressed vs standard encoding [src/arch/riscv/isa/decoder.isa:43]()
- **OPCODE5** [6:2]: Major opcode category for 32-bit instructions
- **FUNCT3** [14:12]: Function selector within opcode
- **FUNCT7** [31:25]: Additional function bits for R-type
- **COPCODE** [15:13]: Compressed instruction opcode [src/arch/riscv/isa/decoder.isa:44]()

Sources: [src/arch/riscv/isa/decoder.isa:43-173](), [src/arch/riscv/isa/bitfields.isa]()

---

## Instruction Format Templates

Format templates in [src/arch/riscv/isa/formats/standard.isa]() define how instructions are instantiated as C++ classes. Each format specifies:

1.  **Declare template**: C++ class declaration (e.g., `ImmDeclare`) [src/arch/riscv/isa/formats/standard.isa:36-52]()
2.  **Constructor template**: Initialization code (e.g., `ImmConstructor`) [src/arch/riscv/isa/formats/standard.isa:54-62]()
3.  **Execute template**: Execution logic (e.g., `ImmExecute`) [src/arch/riscv/isa/formats/standard.isa:64-88]()
4.  **Disassembly template**: String generation

### Standard Format Classes

```mermaid
graph LR
    subgraph "Format Template System (standard.isa)"
        ROp["ROp<br/>Register-Register"]
        IOp["IOp<br/>Immediate"]
        BOp["BOp<br/>Branch"]
        UOp["UOp<br/>Upper Immediate"]
        JOp["JOp<br/>Jump"]
        SystemOp["SystemOp<br/>System Instructions"]
        CSROp["CSROp<br/>CSR Operations"]
    end
    
    subgraph "Base Classes (static_inst.hh)"
        RegOp["RegOp<br/>Base for register ops"]
        ImmOp["ImmOp<T><br/>Base for immediate ops"]
        SystemOpBase["SystemOp<br/>Base for system ops"]
    end
    
    subgraph "Generated Instruction Classes"
        AddInst["Add instruction"]
        AddiInst["Addi instruction"]
        BeqInst["Beq instruction"]
        CsrrwInst["Csrrw instruction"]
    end
    
    ROp -.-> RegOp
    IOp -.-> ImmOp
    BOp -.-> ImmOp
    SystemOp -.-> SystemOpBase
    CSROp -.-> SystemOpBase
    
    RegOp --> AddInst
    ImmOp --> AddiInst
    ImmOp --> BeqInst
    SystemOpBase --> CsrrwInst
```

**Format Template Hierarchy and Generated Classes**

### Example: ROp Format Template

The `ROp` (Register Operation) format generates C++ classes for R-type instructions. The templates generate the boilerplate required for the instruction to interface with the `ExecContext` [src/arch/riscv/isa/formats/standard.isa:450-556]().

### Example: CSROp Format Template

CSR operations have special handling for privilege checks and read/write conditions. The `CSRExecute` template includes:
- CSR address validation and name lookup.
- Privilege mode checking (`lowestAllowedMode`).
- Hypervisor CSR remapping for virtualized access via `swapToVirtCSR` [src/arch/riscv/isa.cc:221-230]().
- Read-only CSR enforcement (bits [11:10] == 0x3).

Sources: [src/arch/riscv/isa/formats/standard.isa:325-556](), [src/arch/riscv/isa.cc:221-230]()

---

## Compressed Instruction Decoding

Compressed instructions (C extension) are 16-bit encodings that map to equivalent 32-bit instructions. The decoder identifies them via `QUADRANT` values 0x0, 0x1, and 0x2 [src/arch/riscv/isa/decoder.isa:43-173]().

### Compressed Instruction Categories

```mermaid
graph TD
    subgraph "Quadrant 0: Stack and Memory"
        Q0["QUADRANT 0x0"]
        Q0 --> ADDI4SPN["c_addi4spn<br/>Add immediate to SP"]
        Q0 --> FLD["c_fld/c_lw<br/>Loads"]
        Q0 --> FSD["c_fsd/c_sw<br/>Stores"]
    end
    
    subgraph "Quadrant 1: Control Flow and ALU"
        Q1["QUADRANT 0x1"]
        Q1 --> ADDI["c_addi/c_li<br/>Immediate ops"]
        Q1 --> JAL["c_jal/c_j<br/>Jumps"]
        Q1 --> BEQZ["c_beqz/c_bnez<br/>Branches"]
        Q1 --> ALU["c_sub/c_and/c_or<br/>ALU ops"]
    end
    
    subgraph "Quadrant 2: Register Moves and Returns"
        Q2["QUADRANT 0x2"]
        Q2 --> SLLI["c_slli<br/>Shift left"]
        Q2 --> LWSP["c_lwsp/c_ldsp<br/>Stack loads"]
        Q2 --> MV["c_mv/c_add<br/>Register moves"]
        Q2 --> JR["c_jr/c_jalr<br/>Register jumps"]
        Q2 --> SWSP["c_swsp/c_sdsp<br/>Stack stores"]
    end
```

**Compressed Instruction Organization by Quadrant**

The decoder supports standard compressed instructions as well as Zcd/Zcmp extensions. For instance, `c_addi4spn` checks for an immediate of 0 and returns an `IllegalInstFault` if detected [src/arch/riscv/isa/decoder.isa:51-53](). The `_enableZcd` flag in `RiscvISA::ISA` [src/arch/riscv/isa.hh:120]() controls the availability of Zcd extensions.

Sources: [src/arch/riscv/isa/decoder.isa:43-173](), [src/arch/riscv/isa/formats/compressed.isa](), [src/arch/riscv/isa.hh:120]()

---

## CSR Access Instructions

Control and Status Register (CSR) instructions require special decoding logic due to privilege checking, CSR address mapping, and virtualization support.

### CSR Instruction Types

| Instruction | Format | Operation |
|-------------|--------|-----------|
| **csrrw** | `csrrw rd, csr, rs1` | Read CSR to rd, write rs1 to CSR |
| **csrrs** | `csrrs rd, csr, rs1` | Read CSR to rd, set bits from rs1 |
| **csrrc** | `csrrc rd, csr, rs1` | Read CSR to rd, clear bits from rs1 |
| **csrrwi** | `csrrwi rd, csr, uimm` | Read CSR to rd, write immediate |
| **csrrsi** | `csrrsi rd, csr, uimm` | Read CSR to rd, set bits from immediate |
| **csrrci** | `csrrci rd, csr, uimm` | Read CSR to rd, clear bits from immediate |

### CSR Decoding Pipeline

```mermaid
graph TD
    CSRInst["CSR Instruction<br/>bits[14:12]=FUNCT3"]
    ExtractCSR["Extract CSR address<br/>bits[31:20]"]
    LookupMeta["CSRData.find(csr)<br/>(src/arch/riscv/regs/misc.hh)"]
    CheckExists["CSR exists?"]
    CheckPriv["Check privilege<br/>lowestAllowedMode"]
    CheckVirt["Virtualization?<br/>Remap to VS* CSRs"]
    Execute["Call ISA::readCSR<br/>or ISA::setMiscReg"]
    
    CSRInst --> ExtractCSR
    ExtractCSR --> LookupMeta
    LookupMeta --> CheckExists
    CheckExists -->|No| IllegalInst["IllegalInstFault"]
    CheckExists -->|Yes| CheckPriv
    CheckPriv -->|Denied| PrivFault["IllegalInstFault"]
    CheckPriv -->|Allowed| CheckVirt
    CheckVirt -->|Yes| Remap["swapToVirtCSR()"]
    CheckVirt -->|No| Execute
    Remap --> Execute
```

**CSR Instruction Validation and Execution Flow**

### Virtualization Remapping

When the V-bit (virtualization) is set and software accesses supervisor CSRs, the access is transparently remapped to virtualized CSRs via `swapToVirtCSR` [src/arch/riscv/isa.cc:221-230]().

### Special CSR Handling

Some CSRs have custom read/write behavior:
- **HPM Counters**: Read access involves `hpmCounterEnabled` [src/arch/riscv/isa.hh:83]() to verify if the counter is enabled in the current mode.
- **STATUS**: The `STATUS` register tracks dirty state for FPU and VPU via `updateFPUStatus` [src/arch/riscv/isa/decoder.isa:62]() and `updateVPUStatus` [src/arch/riscv/isa/templates/vector_mem.isa:158]().
- **VTYPE**: The `checked_vtype` function [src/arch/riscv/insts/vector.hh:102]() performs checks on the `vtype` register for validity, panicking if `vill` is set or `vsew`/`vlmul` values are unsupported.

Sources: [src/arch/riscv/isa/formats/standard.isa:325-448](), [src/arch/riscv/isa.cc:221-230](), [src/arch/riscv/regs/misc.hh:720-1061](), [src/arch/riscv/isa.hh:83](), [src/arch/riscv/isa/decoder.isa:62](), [src/arch/riscv/isa/templates/vector_mem.isa:158](), [src/arch/riscv/insts/vector.hh:102]()

---

## Code Generation Process

The ISA description files (`.isa`) are processed by the gem5 ISA parser to generate C++ code. This involves expanding format templates into instruction class definitions and generating the hierarchical switch-case logic for the decoder.

### ISA Parser Workflow

```mermaid
graph LR
    subgraph "ISA Description Files"
        DecoderISA["decoder.isa<br/>Decoder tree"]
        FormatsISA["formats/*.isa<br/>Format templates"]
        BitfieldsISA["bitfields.isa<br/>Field extractors"]
    end
    
    subgraph "ISA Parser"
        Parse["Parse .isa files"]
        ExpandFormats["Expand format templates"]
        GenDecoder["Generate decoder switch tree"]
    end
    
    subgraph "Generated C++ Code"
        DecoderCC["decoder.cc<br/>Decode function"]
        InstCC["inst_*.cc<br/>Instruction implementations"]
    end
    
    DecoderISA --> Parse
    FormatsISA --> Parse
    BitfieldsISA --> Parse
    
    Parse --> ExpandFormats
    ExpandFormats --> GenDecoder
    
    GenDecoder --> DecoderCC
    ExpandFormats --> InstCC
```

**ISA Parser Code Generation Flow**

Sources: [src/arch/riscv/isa/decoder.isa:1-39](), [src/arch/riscv/isa/formats/standard.isa:36-556](), [src/arch/riscv/isa/bitfields.isa]()

---

