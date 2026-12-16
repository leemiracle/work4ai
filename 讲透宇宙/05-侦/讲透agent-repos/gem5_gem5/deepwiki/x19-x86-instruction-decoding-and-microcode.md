<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page x86 Instruction Decoding and Microcode · fetched 2026-11-19 -->

# x86 Instruction Decoding and Microcode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/decoder.cc](src/arch/arm/decoder.cc)
- [src/arch/arm/decoder.hh](src/arch/arm/decoder.hh)
- [src/arch/generic/decoder.hh](src/arch/generic/decoder.hh)
- [src/arch/mips/decoder.hh](src/arch/mips/decoder.hh)
- [src/arch/mips/pagetable.hh](src/arch/mips/pagetable.hh)
- [src/arch/mips/types.hh](src/arch/mips/types.hh)
- [src/arch/power/decoder.hh](src/arch/power/decoder.hh)
- [src/arch/riscv/decoder.cc](src/arch/riscv/decoder.cc)
- [src/arch/riscv/decoder.hh](src/arch/riscv/decoder.hh)
- [src/arch/sparc/decoder.hh](src/arch/sparc/decoder.hh)
- [src/arch/sparc/pagetable.hh](src/arch/sparc/pagetable.hh)
- [src/arch/sparc/types.hh](src/arch/sparc/types.hh)
- [src/arch/x86/decoder.cc](src/arch/x86/decoder.cc)
- [src/arch/x86/decoder.hh](src/arch/x86/decoder.hh)
- [src/arch/x86/decoder_tables.cc](src/arch/x86/decoder_tables.cc)
- [src/arch/x86/insts/decode_fault.hh](src/arch/x86/insts/decode_fault.hh)
- [src/arch/x86/insts/microldstop.hh](src/arch/x86/insts/microldstop.hh)
- [src/arch/x86/insts/microop_args.hh](src/arch/x86/insts/microop_args.hh)
- [src/arch/x86/isa/bitfields.isa](src/arch/x86/isa/bitfields.isa)
- [src/arch/x86/isa/decoder/decoder.isa](src/arch/x86/isa/decoder/decoder.isa)
- [src/arch/x86/isa/decoder/one_byte_opcodes.isa](src/arch/x86/isa/decoder/one_byte_opcodes.isa)
- [src/arch/x86/isa/decoder/two_byte_opcodes.isa](src/arch/x86/isa/decoder/two_byte_opcodes.isa)
- [src/arch/x86/isa/formats/cond.isa](src/arch/x86/isa/formats/cond.isa)
- [src/arch/x86/isa/formats/formats.isa](src/arch/x86/isa/formats/formats.isa)
- [src/arch/x86/isa/formats/multi.isa](src/arch/x86/isa/formats/multi.isa)
- [src/arch/x86/isa/formats/nop.isa](src/arch/x86/isa/formats/nop.isa)
- [src/arch/x86/isa/formats/string.isa](src/arch/x86/isa/formats/string.isa)
- [src/arch/x86/isa/includes.isa](src/arch/x86/isa/includes.isa)
- [src/arch/x86/isa/insts/general_purpose/compare_and_test/bit_scan.py](src/arch/x86/isa/insts/general_purpose/compare_and_test/bit_scan.py)
- [src/arch/x86/isa/insts/general_purpose/string/move_string.py](src/arch/x86/isa/insts/general_purpose/string/move_string.py)
- [src/arch/x86/isa/insts/general_purpose/string/store_string.py](src/arch/x86/isa/insts/general_purpose/string/store_string.py)
- [src/arch/x86/isa/insts/simd128/floating_point/data_reordering/unpack_and_interleave.py](src/arch/x86/isa/insts/simd128/floating_point/data_reordering/unpack_and_interleave.py)
- [src/arch/x86/isa/insts/simd128/integer/data_reordering/unpack_and_interleave.py](src/arch/x86/isa/insts/simd128/integer/data_reordering/unpack_and_interleave.py)
- [src/arch/x86/isa/insts/simd128/integer/data_transfer/move.py](src/arch/x86/isa/insts/simd128/integer/data_transfer/move.py)
- [src/arch/x86/isa/insts/simd64/integer/data_reordering/unpack_and_interleave.py](src/arch/x86/isa/insts/simd64/integer/data_reordering/unpack_and_interleave.py)
- [src/arch/x86/isa/insts/simd64/integer/data_transfer/move.py](src/arch/x86/isa/insts/simd64/integer/data_transfer/move.py)
- [src/arch/x86/isa/macroop.isa](src/arch/x86/isa/macroop.isa)
- [src/arch/x86/isa/main.isa](src/arch/x86/isa/main.isa)
- [src/arch/x86/isa/microasm.isa](src/arch/x86/isa/microasm.isa)
- [src/arch/x86/isa/microops/base.isa](src/arch/x86/isa/microops/base.isa)
- [src/arch/x86/isa/microops/debug.isa](src/arch/x86/isa/microops/debug.isa)
- [src/arch/x86/isa/microops/fpop.isa](src/arch/x86/isa/microops/fpop.isa)
- [src/arch/x86/isa/microops/ldstop.isa](src/arch/x86/isa/microops/ldstop.isa)
- [src/arch/x86/isa/microops/limmop.isa](src/arch/x86/isa/microops/limmop.isa)
- [src/arch/x86/isa/microops/mediaop.isa](src/arch/x86/isa/microops/mediaop.isa)
- [src/arch/x86/isa/microops/microops.isa](src/arch/x86/isa/microops/microops.isa)
- [src/arch/x86/isa/microops/regop.isa](src/arch/x86/isa/microops/regop.isa)
- [src/arch/x86/isa/microops/seqop.isa](src/arch/x86/isa/microops/seqop.isa)
- [src/arch/x86/isa/microops/specop.isa](src/arch/x86/isa/microops/specop.isa)
- [src/arch/x86/isa/operands.isa](src/arch/x86/isa/operands.isa)
- [src/arch/x86/isa/specialize.isa](src/arch/x86/isa/specialize.isa)
- [src/arch/x86/pagetable.cc](src/arch/x86/pagetable.cc)
- [src/arch/x86/pagetable.hh](src/arch/x86/pagetable.hh)
- [src/arch/x86/regs/misc.hh](src/arch/x86/regs/misc.hh)
- [src/arch/x86/types.cc](src/arch/x86/types.cc)
- [src/arch/x86/types.hh](src/arch/x86/types.hh)
- [src/arch/x86/x86_traits.hh](src/arch/x86/x86_traits.hh)
- [src/mem/multi_level_page_table.hh](src/mem/multi_level_page_table.hh)
- [src/mem/page_table.cc](src/mem/page_table.cc)
- [src/mem/page_table.hh](src/mem/page_table.hh)

</details>



## Purpose and Scope

This document describes how gem5's x86 ISA implementation decodes instruction bytes into macro-ops and subsequently translates complex instructions into sequences of micro-ops. It covers the hierarchical opcode decoding structure, the microcode generation system, and instruction specialization mechanisms that adapt generic instruction templates to specific operand types.

For information about the execution of individual micro-ops (RegOp, LdStOp, MediaOp, etc.), see [x86 Micro-operations and Operands](#6.2.2). For broader x86 ISA support including faults and system registers, see [x86 Architecture](#6.2).

## x86 Decoding Architecture Overview

gem5's x86 decoder implements a two-stage process:

1. **Opcode Decoding**: Instruction bytes are parsed through a hierarchical decode tree that matches opcode values to instruction formats.
2. **Micro-op Translation**: Complex x86 instructions (macro-ops) are decomposed into sequences of simpler micro-ops that can execute in the CPU pipeline.

The decoder is primarily specified in ISA description files (`.isa`) that are processed by gem5's ISA parser during build time to generate C++ code.

**Decoding Flow Diagram**

```mermaid
graph TD
    InstrBytes["Instruction Bytes"] --> OpcodeDecode["Opcode Decode Tree"]
    OpcodeDecode --> OneByteTable["One-Byte Opcodes<br/>(0x00-0xFF)"]
    OpcodeDecode --> TwoByteTable["Two-Byte Opcodes<br/>(0x0F 0x00-0xFF)"]
    
    OneByteTable --> MacroopCreation["Macroop Creation"]
    TwoByteTable --> MacroopCreation
    
    MacroopCreation --> SimpleMacroop["Simple Macro-op<br/>(Single Micro-op)"]
    MacroopCreation --> ComplexMacroop["Complex Macro-op<br/>(Multiple Micro-ops)"]
    
    SimpleMacroop --> SpecializationEngine["Instruction Specialization"]
    ComplexMacroop --> MicrocodeROM["Microcode ROM Lookup"]
    
    MicrocodeROM --> MicroopSequence["Micro-op Sequence"]
    SpecializationEngine --> SpecializedInst["Specialized Instruction"]
    
    MicroopSequence --> CPUPipeline["CPU Pipeline"]
    SpecializedInst --> CPUPipeline
```

Sources: [src/arch/x86/isa/decoder/one_byte_opcodes.isa:1-659](), [src/arch/x86/isa/decoder/two_byte_opcodes.isa:1-1055](), [src/arch/x86/isa/macroop.isa:1-230]()

## Opcode Decoding Structure

### Hierarchical Decode Tree

The x86 opcode space is organized hierarchically using nested `decode` blocks that match bit fields from the instruction encoding. The primary division is between one-byte and two-byte opcodes.

**Opcode Decode Tree Structure**

```mermaid
graph TD
    Root["X86ISA::OneByteOpcode"] --> TopBits["OPCODE_OP_TOP5<br/>(bits 7:3)"]
    TopBits --> BottomBits["OPCODE_OP_BOTTOM3<br/>(bits 2:0)"]
    
    BottomBits --> ModRM["ModRM Byte Decode"]
    ModRM --> ModRMReg["MODRM_REG<br/>(bits 5:3)"]
    ModRM --> ModRMMod["MODRM_MOD<br/>(bits 7:6)"]
    ModRM --> ModRMRM["MODRM_RM<br/>(bits 2:0)"]
    
    BottomBits --> PrefixCheck["Prefix Decode<br/>LEGACY_DECODEVAL"]
    PrefixCheck --> NoPrefix["No prefix (0x0)"]
    PrefixCheck --> OpSize["0x66 operand size"]
    PrefixCheck --> RepE["0xF3 repe"]
    PrefixCheck --> RepNE["0xF2 repne"]
    
    TwoByteRoot["X86ISA::TwoByteOpcode"] --> TwoByteTop["OPCODE_OP_TOP5"]
    TwoByteTop --> TwoByteBottom["OPCODE_OP_BOTTOM3"]
    TwoByteBottom --> TwoByteModRM["ModRM Decode"]
```

Sources: [src/arch/x86/isa/decoder/one_byte_opcodes.isa:41-659](), [src/arch/x86/isa/decoder/two_byte_opcodes.isa:44-151](), [src/arch/x86/types.hh:180-183]()

### One-Byte Opcode Decoding

One-byte opcodes (0x00-0xFF) form the base x86 instruction set. The decoder uses a two-level hierarchy based on `OPCODE_OP_TOP5` (bits 7:3) and `OPCODE_OP_BOTTOM3` (bits 2:0).

**Example One-Byte Decode Pattern**

| OPCODE_OP_TOP5 | OPCODE_OP_BOTTOM3 | Instruction Family |
|----------------|-------------------|-------------------|
| 0x00 | 0x0-0x5 | ADD (various forms) |
| 0x00 | 0x6 | PUSH ES (segment) |
| 0x01 | 0x0-0x5 | OR (various forms) |
| 0x08 | 0x0-0x7 | INC (register) in non-64bit mode |
| 0x0A | 0x0-0x7 | PUSH (register) |

The decode tree at [src/arch/x86/isa/decoder/one_byte_opcodes.isa:41-659]() shows the complete structure:

```
'X86ISA::OneByteOpcode': decode OPCODE_OP_TOP5 {
    0x00: decode OPCODE_OP_BOTTOM3 {
        0x6: decode MODE_SUBMODE { ... }
        default: MultiInst::ADD(...)
    }
    0x10: decode OPCODE_OP_BOTTOM3 {
        0x0: decode MODRM_REG { ... }  // Group 1
        ...
    }
    ...
}
```

Sources: [src/arch/x86/isa/decoder/one_byte_opcodes.isa:41-659]()

### Two-Byte Opcode Decoding

Two-byte opcodes begin with 0x0F and contain extended instructions including SIMD operations, system instructions, and conditional operations. The structure mirrors one-byte opcodes but with additional prefix-based specialization.

Key two-byte opcode ranges:

| Opcode Range | Instruction Family |
|--------------|-------------------|
| 0x0F 0x00-0x01 | System instructions (LGDT, LIDT, SGDT, SIDT, etc.) |
| 0x0F 0x10-0x1F | SSE/SSE2 data movement |
| 0x0F 0x40-0x4F | CMOVcc (conditional moves) |
| 0x0F 0x80-0x8F | Jcc (conditional jumps, near) |
| 0x0F 0x90-0x9F | SETcc (conditional set) |
| 0x0F 0xB0-0xBF | Bit manipulation (BT, BTS, BTR, BTC) |

Sources: [src/arch/x86/isa/decoder/two_byte_opcodes.isa:44-151]()

### ModRM Byte Decoding

Many x86 instructions use a ModR/M byte following the opcode to specify operands. The decoder extracts three fields:

- `MODRM_REG` (bits 5:3): Register operand or opcode extension.
- `MODRM_MOD` (bits 7:6): Addressing mode.
- `MODRM_RM` (bits 2:0): Register or memory operand.

Example from [src/arch/x86/isa/decoder/two_byte_opcodes.isa:48-63]():

```
0x00: decode MODRM_REG {
    0x0: sldt_Mw_or_Rv();
    0x1: str_Mw_or_Rv();
    0x2: decode MODE_SUBMODE {
        0x0: Cpl0Inst::LLDT_64(Ew);
        default: Cpl0Inst::LLDT(Ew);
    }
    ...
}
```

Sources: [src/arch/x86/isa/decoder/two_byte_opcodes.isa:44-151](), [src/arch/x86/types.hh:90-94]()

## Macro-ops and Micro-ops

### Macroop Framework

Complex x86 instructions are represented as `Macroop` objects that contain sequences of micro-ops. The `MacroopBase` provides the interface for fetching micro-ops during execution.

**Macroop Class Structure**

```mermaid
classDiagram
    class MacroopBase {
        +numMicroops: uint32_t
        +microops: StaticInstPtr[]
        +EmulEnv env
        +fetchMicroop(microPC)
    }
    
    class Macroop {
        +Macroop(mnem, machInst, numMicroops, env)
        +execute() panic
    }
    
    class X86MicroopBase {
        +flags: uint64_t
        +execute(xc, traceData)
    }
    
    class RegOp {
        +srcRegs: operands
        +destRegs: operands
        +dataSize: uint8_t
    }
    
    class LdStOp {
        +memFlags: FlagsType
        +dataSize: uint8_t
        +addressSize: uint8_t
    }
    
    MacroopBase <|-- Macroop
    X86MicroopBase <|-- RegOp
    X86MicroopBase <|-- LdStOp
```

Sources: [src/arch/x86/isa/macroop.isa:1-100](), [src/arch/x86/isa/microops/regop.isa:71-98](), [src/arch/x86/isa/microops/ldstop.isa:229-250]()

### Microcode ROM

The microcode ROM stores pre-assembled micro-op sequences for complex instructions. During the build process, the microassembler processes microcode definitions from Python files.

**Microcode ROM Lookup Process**

```mermaid
graph LR
    MacroopCall["Macroop Reference<br/>in Decoder"] --> RomLookup["ROM Label Lookup"]
    RomLookup --> RomMicroPC["ROM Micro-PC"]
    RomMicroPC --> FetchMicroop["fetchMicroop()"]
    
    FetchMicroop --> MicroopArray["Microcode Array"]
    MicroopArray --> Microop1["Micro-op 1"]
    MicroopArray --> Microop2["Micro-op 2"]
    MicroopArray --> MicroopN["Micro-op N"]
```

Sources: [src/arch/x86/isa/microasm.isa:50-247](), [src/arch/x86/decoder.hh:75]()

### Microassembler Symbols

The microassembler defines symbols that map to register indices and constants. Key symbol categories:

**Register Symbol Examples**

| Symbol | Expansion | Description |
|--------|-----------|-------------|
| `t0`-`t15` | `gpRegIdx("intRegMicro(0)")` | Temporary integer registers |
| `rax`, `rbx`, etc. | `gpRegIdx("int_reg::Rax")` | Architectural registers |
| `ufp0`-`ufp7` | `fpRegIdx("float_reg::microfp(0)")` | Temporary floating-point registers |
| `cs`, `ds`, etc. | `segRegIdx("segment_idx::Cs")` | Segment registers |

Sources: [src/arch/x86/isa/microasm.isa:59-150]()

## Instruction Specialization

Instruction specialization adapts generic instruction templates to specific operand types, generating optimized code for each combination.

### Specialization Engine

The `specializeInst()` function processes operand type strings (e.g., "Ev", "Gv") to generate specialized instruction variants.

**Operand Type Parsing**

```mermaid
graph TD
    OpTypeString["Operand Type String<br/>'Ev' 'Gv' 'Ib'"] --> Parser["OpType.parser"]
    Parser --> ParsedComponents["Parsed Components"]
    
    ParsedComponents --> Tag["tag: E, G, I, etc."]
    ParsedComponents --> Size["size: b, v, z, etc."]
    ParsedComponents --> Reg["reg: A, B, C, etc."]
    ParsedComponents --> Seg["seg: C, D, E, etc."]
    
    Tag --> OperandCategory["Operand Category"]
    Size --> SizeSpecialization["env.setSize()"]
```

Sources: [src/arch/x86/isa/specialize.isa:106-170]()

### Common Operand Type Codes

| Code | Meaning | Example |
|------|---------|---------|
| `E` | ModR/M R/M field (register or memory) | `Ev` - word/dword/qword register or memory |
| `G` | ModR/M reg field (register) | `Gv` - word/dword/qword register |
| `I` | Immediate value | `Ib` - byte immediate |
| `M` | Memory only (ModR/M mod != 3) | `Mq` - quadword memory |
| `R` | Register only (ModR/M mod == 3) | `Rv` - word/dword/qword register |

Sources: [src/arch/x86/isa/specialize.isa:106-170]()

### RIP-Relative Addressing Specialization

The `doRipRelativeDecode()` function handles x86-64's RIP-relative addressing mode, creating specialized versions of memory-referencing instructions when the ModRM byte indicates a RIP-relative displacement in 64-bit mode.

Sources: [src/arch/x86/isa/specialize.isa:67-94]()

## Code Generation Pipeline

### ISA Parser Processing

The ISA parser processes `.isa` files during the build to generate C++ decoder code.

**Build-Time Code Generation Flow**

```mermaid
graph TD
    ISAFiles[".isa Files"] --> ISAParser["ISA Parser<br/>(Python)"]
    
    ISAParser --> HeaderGen["header_output<br/>Class declarations"]
    ISAParser --> DecoderGen["decoder_output<br/>Constructor definitions"]
    ISAParser --> ExecGen["exec_output<br/>Execute method definitions"]
    
    HeaderGen --> GeneratedH["src/arch/x86/insts/microregop.hh"]
    DecoderGen --> GeneratedCC["src/arch/x86/decoder.cc"]
    ExecGen --> GeneratedCC
```

Sources: [src/arch/x86/isa/microops/regop.isa:172-188](), [src/arch/x86/isa/microops/mediaop.isa:72-120](), [src/arch/x86/isa/includes.isa:49-136]()

### Template System

Micro-op definitions use templates that generate multiple C++ classes.

**RegOp Templates**

| Template | Purpose | Output |
|----------|---------|--------|
| `MicroRegOpDeclare` | Class declaration | `header_output` |
| `MicroRegOpExecute` | Execute method | `exec_output` |
| `MicroRegOpBranchDeclare` | Branch variant declaration | `header_output` |

Sources: [src/arch/x86/isa/microops/regop.isa:42-100](), [src/arch/x86/isa/microops/ldstop.isa:48-253]()

### Operand Type System

Operands are defined using Python classes that map to C++ types and accessors.

| Operand | Type | Accessor |
|---------|------|----------|
| `SrcReg1` | `IntReg` | `xc->getRegOperand(...)` |
| `DestReg` | `IntReg` | `xc->setRegOperand(...)` |
| `Mem` | Memory | `readMemAtomic` / `writeMemAtomic` |

Sources: [src/arch/x86/isa/operands.isa:57-162](), [src/arch/x86/isa/microops/ldstop.isa:93-120]()

---

