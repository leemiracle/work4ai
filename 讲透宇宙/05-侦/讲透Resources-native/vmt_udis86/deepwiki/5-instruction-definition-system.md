<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 5 Instruction Definition System · fetched 2026-11-16 -->

# Instruction Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/x86/optable.xml](docs/x86/optable.xml)
- [scripts/ud_itab.py](scripts/ud_itab.py)
- [scripts/ud_opcode.py](scripts/ud_opcode.py)
- [tests/oprgen.py](tests/oprgen.py)

</details>



The Instruction Definition System is the core mechanism by which udis86 manages the complexity of the x86 instruction set. This system transforms human-readable XML instruction definitions into efficient C lookup tables used by the disassembler at runtime. The system handles the full complexity of x86 instructions including multiple operand forms, prefixes, addressing modes, and processor feature requirements.

For information about the runtime instruction decoding process that uses these tables, see [Instruction Decoding](#4.2). For details about the generated lookup table code, see [Code Generation Pipeline](#5.2).

## Overview

The instruction definition system operates through a build-time transformation pipeline that converts structured XML instruction definitions into optimized C code. This approach separates the complexity of x86 instruction encoding from the runtime disassembler, allowing for comprehensive instruction set coverage while maintaining performance.

## Data Flow Architecture

```mermaid
flowchart TD
    XML["docs/x86/optable.xml<br/>Human-readable definitions"]
    OPCODE["scripts/ud_opcode.py<br/>UdOpcodeTables parser"]
    ITAB["scripts/ud_itab.py<br/>C code generator"]
    OPRGEN["tests/oprgen.py<br/>Test generator"]
    
    ITAB_C["libudis86/itab.c<br/>Lookup tables"]
    ITAB_H["libudis86/itab.h<br/>Type definitions"]
    TESTS["tests/asm/<br/>Generated tests"]
    
    DECODE["libudis86/decode.c<br/>Runtime decoder"]
    
    XML --> OPCODE
    OPCODE --> ITAB
    OPCODE --> OPRGEN
    
    ITAB --> ITAB_C
    ITAB --> ITAB_H
    OPRGEN --> TESTS
    
    ITAB_C --> DECODE
    ITAB_H --> DECODE
```

**Sources:** [docs/x86/optable.xml:1-100](), [scripts/ud_opcode.py:306-331](), [scripts/ud_itab.py:368-379]()

## XML Instruction Format

The `optable.xml` file defines x86 instructions using a structured XML schema. Each instruction consists of a mnemonic and one or more definitions that specify different encoding variants.

### Basic Instruction Structure

```mermaid
graph TD
    INST["&lt;instruction&gt;"]
    MNEM["&lt;mnemonic&gt;<br/>Instruction name"]
    DEF1["&lt;def&gt;<br/>Encoding variant 1"]
    DEF2["&lt;def&gt;<br/>Encoding variant 2"]
    
    PFX["&lt;pfx&gt;<br/>Valid prefixes"]
    OPC["&lt;opc&gt;<br/>Opcode sequence"]
    OPR["&lt;opr&gt;<br/>Operand types"]
    CPUID["&lt;cpuid&gt;<br/>Feature flags"]
    MODE["&lt;mode&gt;<br/>Mode restrictions"]
    
    INST --> MNEM
    INST --> DEF1
    INST --> DEF2
    
    DEF1 --> PFX
    DEF1 --> OPC
    DEF1 --> OPR
    DEF1 --> CPUID
    DEF1 --> MODE
```

**Sources:** [docs/x86/optable.xml:104-186](), [docs/x86/optable.xml:5-102]()

### Instruction Definition Elements

| Element | Purpose | Example |
|---------|---------|---------|
| `<pfx>` | Valid prefixes | `aso rexr rexx rexb` |
| `<opc>` | Opcode bytes and extensions | `0f 58`, `/sse=66 0f c2` |
| `<opr>` | Operand specifications | `Eb Gb`, `V H W Ib` |
| `<cpuid>` | Required CPU features | `sse2 avx` |
| `<mode>` | Mode-specific behavior | `inv64`, `def64` |

### Opcode Extensions

The system supports complex opcode matching through extensions that specify additional decode constraints:

```mermaid
graph LR
    BASIC["Basic Opcode<br/>0f 58"]
    SSE["/sse=66<br/>SSE prefix"]
    REG["/reg=2<br/>ModR/M reg field"]
    MOD["/mod=!11<br/>ModR/M mod field"]
    MODE["/m=!64<br/>CPU mode"]
    
    BASIC --> SSE
    BASIC --> REG  
    BASIC --> MOD
    BASIC --> MODE
```

**Sources:** [docs/x86/optable.xml:36-50](), [scripts/ud_opcode.py:119-149]()

## Processing Pipeline

The Python processing pipeline consists of two main components that transform XML definitions into C code.

### UdOpcodeTables Parser

The `ud_opcode.py` script implements the core parsing logic through several key classes:

```mermaid
classDiagram
    class UdInsnDef {
        +mnemonic: str
        +prefixes: list
        +opcodes: list
        +operands: list
        +cpuid: list
        +lookupPrefix(pfx)
    }
    
    class UdOpcodeTable {
        +typ: str
        +entries: dict
        +size(): int
        +add(opc, obj)
        +lookup(opc)
        +entryAt(index)
    }
    
    class UdOpcodeTables {
        +root: UdOpcodeTable
        +tables: list
        +insns: list
        +addInsnDef(insnDef)
        +mkTrie(opcodes, obj)
        +map(tbl, opcodes, obj)
    }
    
    UdOpcodeTables --> UdOpcodeTable
    UdOpcodeTable --> UdInsnDef
```

**Sources:** [scripts/ud_opcode.py:35-74](), [scripts/ud_opcode.py:76-252](), [scripts/ud_opcode.py:254-575]()

### Table Construction Process

The parser builds a trie structure where each path from root to leaf represents a complete instruction encoding:

```mermaid
flowchart TD
    ROOT["Root Table<br/>256 entries<br/>indexed by opcode"]
    
    SSE_TBL["/sse Table<br/>4 entries<br/>none, f2, f3, 66"]
    REG_TBL["/reg Table<br/>8 entries<br/>ModR/M reg field"]
    MODE_TBL["/m Table<br/>2 entries<br/>!64, 64"]
    
    INSN["UdInsnDef<br/>add eax, ebx"]
    
    ROOT -->|"0x81"| SSE_TBL
    SSE_TBL -->|"none"| REG_TBL  
    REG_TBL -->|"0"| MODE_TBL
    MODE_TBL -->|"any"| INSN
```

**Sources:** [scripts/ud_opcode.py:268-304](), [scripts/ud_opcode.py:375-414]()

### AVX Instruction Processing

The system handles AVX instructions through automatic promotion of SSE definitions:

```mermaid
flowchart LR
    SSE_DEF["SSE Definition<br/>/sse=66 0f 58<br/>addpd xmm1, xmm2"]
    
    SSE_INSN["SSE Instruction<br/>addpd"]
    AVX_INSN["AVX Instruction<br/>vaddpd"]
    
    SSE_DEF --> SSE_INSN
    SSE_DEF --> AVX_INSN
    
    SSE_INSN --> SSE_OPCODES["Legacy opcodes<br/>66 0f 58"]
    AVX_INSN --> AVX_OPCODES["VEX opcodes<br/>c4 /vex=66_0f 58"]
```

**Sources:** [scripts/ud_opcode.py:475-532](), [docs/x86/optable.xml:69-101]()

## Code Generation

The `ud_itab.py` script generates C lookup tables from the parsed instruction definitions.

### Generated File Structure

```mermaid
graph TD
    ITAB_H["itab.h"]
    ITAB_C["itab.c"] 
    
    ENUM_TBL["enum ud_table_type<br/>Table type constants"]
    ENUM_MNE["enum ud_mnemonic_code<br/>Mnemonic constants"]
    
    TBL_ARRAYS["Opcode Tables<br/>uint16_t arrays"]
    TBL_INDEX["Table Index<br/>ud_lookup_table_list"]
    INSN_ARRAY["Instruction Table<br/>ud_itab entries"]
    MNE_ARRAY["Mnemonic Strings<br/>ud_mnemonics_str"]
    
    ITAB_H --> ENUM_TBL
    ITAB_H --> ENUM_MNE
    
    ITAB_C --> TBL_ARRAYS
    ITAB_C --> TBL_INDEX
    ITAB_C --> INSN_ARRAY
    ITAB_C --> MNE_ARRAY
```

**Sources:** [scripts/ud_itab.py:301-331](), [scripts/ud_itab.py:333-363]()

### Operand Encoding

The system maps XML operand specifications to C constants through the `OperandDict`:

| XML Operand | C Operation | C Size | Description |
|-------------|-------------|---------|-------------|
| `Eb` | `OP_E` | `SZ_B` | ModR/M byte register/memory |
| `Gv` | `OP_G` | `SZ_V` | ModR/M general register |
| `Ib` | `OP_I` | `SZ_B` | Immediate byte |
| `V` | `OP_V` | `SZ_DQ` | VEX register operand |
| `H` | `OP_H` | `SZ_X` | VEX H field register |

**Sources:** [scripts/ud_itab.py:32-176]()

### Runtime Table Structure

The generated tables create a hierarchical lookup structure used by the decoder:

```mermaid
flowchart TD
    ROOT_TBL["ud_itab__0[]<br/>Root opcode table"]
    GRP_TBL["ud_itab__N[]<br/>Group table"]
    INSN_ENTRY["ud_itab[M]<br/>Instruction entry"]
    
    LOOKUP["ud_lookup_table_list[]<br/>Table metadata"]
    
    ROOT_TBL -->|"GROUP(N)"| GRP_TBL
    GRP_TBL -->|"M"| INSN_ENTRY
    
    LOOKUP --> ROOT_TBL
    LOOKUP --> GRP_TBL
    
    INSN_ENTRY --> MNEMONIC["UD_Iadd"]
    INSN_ENTRY --> OPERANDS["O_Ev, O_Gv"]
    INSN_ENTRY --> PREFIXES["P_aso | P_rexr"]
```

**Sources:** [scripts/ud_itab.py:221-241](), [scripts/ud_itab.py:262-285]()

## Test Generation Integration

The instruction definitions drive comprehensive test generation through `oprgen.py`:

```mermaid
flowchart LR
    XML_DEFS["XML Instruction<br/>Definitions"]
    TEST_GEN["UdTestGenerator<br/>oprgen.py"]
    ASM_TESTS["Generated Assembly<br/>tests/asm/"]
    
    YASM["YASM Assembler"]
    BINARY["Binary Output"]
    UDCLI["udcli Disassembler"]
    VALIDATION["Test Validation"]
    
    XML_DEFS --> TEST_GEN
    TEST_GEN --> ASM_TESTS
    ASM_TESTS --> YASM
    YASM --> BINARY
    BINARY --> UDCLI
    UDCLI --> VALIDATION
```

**Sources:** [tests/oprgen.py:51-67](), [tests/oprgen.py:941-998]()

The instruction definition system provides the foundation for udis86's comprehensive x86 disassembly capabilities, transforming the complexity of the x86 instruction set into efficient runtime lookup structures while maintaining accuracy and completeness across all supported processor features.

---

