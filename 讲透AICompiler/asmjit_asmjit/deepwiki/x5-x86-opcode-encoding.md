<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page X86 Opcode Encoding · fetched 2026-11-17 -->

# X86 Opcode Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmjit/x86/x86assembler.cpp](asmjit/x86/x86assembler.cpp)
- [db/x86.js](db/x86.js)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



## Purpose and Scope

This document describes how x86 instruction opcodes are encoded, normalized, and indexed within AsmJit's table generation system. It covers the opcode format structure, the distinction between main and alternate opcode tables, the normalization process that prepares opcodes for efficient lookup, and the deduplication mechanisms that minimize table size.

For information about the broader table generation pipeline, see [X86 Table Generation System](4.1.2). For details on instruction signatures and operand encoding, see [X86 Instruction Signatures](4.1.4).

## Opcode Format Overview

X86 opcodes in AsmJit are represented as structured strings with a prefix indicating the encoding type followed by comma-separated components in parentheses. Each instruction has two opcode entries: a primary opcode (`opcode0`) and a secondary opcode (`opcode1`).

### Encoding Type Prefixes

```mermaid
graph TB
    subgraph "Opcode Encoding Types"
        O["O(...)<br/>Legacy/SSE encoding"]
        V["V(...)<br/>VEX/XOP encoding"]
        E["E(...)<br/>EVEX/AVX-512 encoding"]
        FPU["O_FPU(...)<br/>x87 FPU encoding"]
    end
    
    subgraph "Component Structure"
        C1["PP/MM prefix bytes<br/>(2+4 hex digits)"]
        C2["Opcode byte<br/>(2 hex digits)"]
        C3["ModR/M info<br/>(o field)"]
        C4["VEX.L<br/>(0/1/2/_/x)"]
        C5["VEX.W<br/>(0/1/_/x)"]
        C6["EVEX.W<br/>(0/1/_/x)"]
        C7["CDTT/EN<br/>(compression/extension)"]
        C8["TupleType/ModRM<br/>(EVEX metadata)"]
    end
    
    O --> C1
    V --> C1
    E --> C1
    FPU --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 --> C8
```

**Sources:** [tools/tablegen-x86.js:9208-9243]()

## Opcode Component Breakdown

Each opcode string contains up to 9 components after the encoding prefix. These components map directly to how the `Assembler` will eventually emit bytes.

| Component | Index | Description | Example Values |
|-----------|-------|-------------|----------------|
| PP/MM | 1 | Prefix bytes (PP) and opcode map (MM) | `000F38`, `66000F` |
| Opcode | 2 | Main opcode byte | `00`, `8B`, `C7` |
| O | 3 | ModR/M.reg field or `r` for ModR/M.rm | `0`-`7`, `r`, `_` |
| L | 4 | VEX.L vector length | `0` (128), `1` (256), `2` (512), `_`, `x` |
| W | 5 | VEX.W bit | `0`, `1`, `_`, `x` |
| EW | 6 | EVEX.W bit | `0`, `1`, `_`, `x` |
| EN | 7 | CDTT/compression displacement | `None`, `ByLL`, `2`, `3`, `4` |
| TT | 8 | Tuple type or ModR/M info | `FV`, `T1S`, `128`, `ModRM` |

The special values `_`, `I`, and `x` indicate "don't care" conditions and are normalized to `0` during processing. The `Assembler` uses these fields to construct `VEX`, `EVEX`, and `REX` prefixes at runtime [asmjit/x86/x86assembler.cpp:31-81]().

**Sources:** [tools/tablegen-x86.js:9212-9243](), [asmjit/x86/x86assembler.cpp:31-81]()

## Main Opcode Table

The main opcode table stores normalized opcode templates with the opcode byte extracted. Each instruction's opcode is normalized and deduplicated to create a compact lookup table.

### Main Opcode Indexing Process

```mermaid
graph LR
    subgraph "Input"
        I1["Original Opcode<br/>O(000F38,8B,0,0,0,0,0,0)"]
        I2["Original Opcode<br/>V(66000F,50,_,0,0,_,_,_)"]
    end
    
    subgraph "Processing"
        P1["splitOpcodeToComponents()"]
        P2["normalizeOpcodeComponents()"]
        P3["Extract opcode byte"]
        P4["Replace with 00"]
        P5["joinOpcodeComponents()"]
    end
    
    subgraph "Output"
        O1["Opcode Byte: 8B"]
        O2["Template: O(000F38,00,0,0,0,0,0,0)"]
        O3["Index in main_opcode_table"]
    end
    
    I1 --> P1
    I2 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> O2
    P3 --> O1
    O2 --> O3
```

The `indexMainOpcode()` function performs this transformation:

1. **Split**: Parse opcode string into prefix and components.
2. **Normalize**: Convert contextual values (`_`, `I`, `x`) to `0`.
3. **Extract**: Remove opcode byte from component array.
4. **Template**: Replace opcode byte position with `00`.
5. **Index**: Add to `mainOpcodeTable` with deduplication using `IndexedArray`.

**Sources:** [tools/tablegen-x86.js:9245-9268]()

### Opcode Byte Extraction

Different encoding types have different opcode byte locations:

```javascript
// O_FPU format: opcode is at positions 2-3 of component[2]
// Example: O_FPU(00,D900,0,_,_,_,_,_)
//          Byte = "00", remainder = "D9"
opcodeByte = components[2].substr(2, 2);
components[2] = components[2].substr(0, 2) + "00";

// O/V/E format: opcode is entire component[2]
// Example: V(66000F,50,_,0,0,_,_,_)
//          Byte = "50"
opcodeByte = components[2];
components[2] = "00";
```

Each instruction stores both:
- `mainOpcodeValue`: The extracted opcode byte (e.g., `"8B"`).
- `mainOpcodeIndex`: Index into `InstDB::main_opcode_table[]`.

**Sources:** [tools/tablegen-x86.js:9252-9265]()

## Alternate Opcode Table

The alternate opcode table stores secondary opcodes for instructions with multiple encoding forms. Unlike the main table, alternate opcodes are not normalized—they store the complete opcode with all components intact.

### Alternate Opcode Structure

```mermaid
graph TB
    subgraph "Instruction Instance"
        INST["Instruction: 'add'"]
        OP0["opcode0 (Primary)<br/>O(000000,00,0,0,0,0,0,0)"]
        OP1["opcode1 (Alternate)<br/>O(000000,80,0,0,0,0,0,0)"]
    end
    
    subgraph "Table Indexing"
        MAIN["main_opcode_table[idx]<br/>Normalized, byte extracted"]
        ALT["alt_opcode_table[idx]<br/>Complete, not normalized"]
    end
    
    subgraph "Special Cases"
        ZERO["opcode1 == '0'<br/>No alternate form"]
        NOOP["alt_opcode_table[0]<br/>= O(000000,00,0,0,0,0,0,0)"]
    end
    
    INST --> OP0
    INST --> OP1
    
    OP0 --> MAIN
    OP1 --> ALT
    
    OP1 -.if zero.-> ZERO
    ZERO --> NOOP
```

The `indexAltOpcode()` function handles alternate opcodes:

1. **Check for zero**: If `opcode === "0"`, use the no-op template.
2. **Normalize**: Apply component normalization but keep opcode byte.
3. **Join**: Reconstruct the complete opcode string.
4. **Index**: Add to `altOpcodeTable` with deduplication.

**Sources:** [tools/tablegen-x86.js:9270-9276]()

## CDTT Simplification

CDTT (Compressed Displacement Tuple Type) values in EVEX encodings are simplified to reduce table size while maintaining essential information for the assembler. This is particularly relevant for `EVEX` broadcast and rounding control [asmjit/x86/x86assembler.cpp:77-79]().

### CDTT Mapping Table

```mermaid
graph LR
    subgraph "Original CDTT Values"
        FV["FV<br/>Full Vector"]
        HV["HV<br/>Half Vector"]
        QV["QV<br/>Quarter Vector"]
        FVM["FVM<br/>Full Vector Mem"]
        HVM["HVM<br/>Half Vector Mem"]
        QVM["QVM<br/>Quarter Vector Mem"]
        OVM["OVM<br/>Eighth Vector Mem"]
        T1S["T1S<br/>Tuple1 Scalar"]
        T1F["T1F<br/>Tuple1 Fixed"]
        T2["T2/T4/T8<br/>Tuple N"]
    end
    
    subgraph "Simplified Values"
        BYLL["ByLL<br/>(determined by VEX.L)"]
        NONE["None<br/>(no compression)"]
    end
    
    FV --> BYLL
    HV --> BYLL
    QV --> BYLL
    FVM --> BYLL
    HVM --> BYLL
    QVM --> BYLL
    OVM --> BYLL
    
    T1S --> NONE
    T1F --> NONE
    T2 --> NONE
```

The simplification only applies to VEX (`V`) and EVEX (`E`) prefixed opcodes and occurs during normalization.

**Sources:** [tools/tablegen-x86.js:9188-9206](), [tools/tablegen-x86.js:9226-9233]()

## Normalization Algorithm

The `normalizeOpcodeComponents()` function standardizes opcode components for efficient comparison and deduplication.

### Normalization Steps

```mermaid
flowchart TD
    START["Input: Opcode Components Array"]
    
    LOOP1["For each component (1-N)"]
    TRIM["Trim whitespace"]
    CHECK1{"Component is<br/>'_', 'I', or 'x'?"}
    ZERO["Replace with '0'"]
    KEEP["Keep as-is"]
    
    CHECK2{"Prefix is 'V' or 'E'?"}
    CHECK3{"Has CDTT field<br/>(index 8)?"}
    SIMPLIFY["Apply cdttSimplification"]
    
    END["Output: Normalized Components"]
    
    START --> LOOP1
    LOOP1 --> TRIM
    TRIM --> CHECK1
    CHECK1 -->|Yes| ZERO
    CHECK1 -->|No| KEEP
    ZERO --> LOOP1
    KEEP --> LOOP1
    
    LOOP1 -->|Done| CHECK2
    CHECK2 -->|Yes| CHECK3
    CHECK2 -->|No| END
    CHECK3 -->|Yes| SIMPLIFY
    CHECK3 -->|No| END
    SIMPLIFY --> END
```

**Sources:** [tools/tablegen-x86.js:9218-9235]()

## Instruction Opcode Mapping

Each instruction in the `InstDB::_inst_info_table[]` stores indices to both opcode tables along with the extracted opcode byte.

### Instruction Record Structure

```mermaid
graph TB
    subgraph "InstDB Entry for 'add'"
        NAME["enum: Add"]
        ENC["encoding: X86M_R"]
        OP0["opcode0:<br/>O(000000,00,0,0,0,0,0,0)"]
        OP1["opcode1:<br/>O(000000,80,0,0,0,0,0,0)"]
        
        BYTE["mainOpcodeValue: '00'"]
        MAIN["mainOpcodeIndex: 5"]
        ALT["altOpcodeIndex: 12"]
        COMMON["commonInfoIndex: 8"]
        ADDL["additionalInfoIndex: 3"]
    end
    
    subgraph "Generated Tables"
        MT["main_opcode_table[5]<br/>O(000000,00,0,0,0,0,0,0)"]
        AT["alt_opcode_table[12]<br/>O(000000,80,0,0,0,0,0,0)"]
    end
    
    MAIN --> MT
    ALT --> AT
    
    BYTE -.used during<br/>encoding.-> MT
```

The mapping occurs in the `run()` method of `AltOpcodeTable` where instructions are iterated and their opcode strings are passed to the indexing functions.

**Sources:** [tools/tablegen-x86.js:9278-9283]()

## Opcode Table Generation

The final opcode tables are emitted as C++ arrays in `x86instdb.cpp`.

### Table Output Format

```mermaid
graph LR
    subgraph "Generation Process"
        GEN["AltOpcodeTable.run()"]
        MAIN_IDX["mainOpcodeTable<br/>IndexedArray"]
        ALT_IDX["altOpcodeTable<br/>IndexedArray"]
    end
    
    subgraph "C++ Output"
        MAIN_CPP["InstDB::main_opcode_table[]<br/>const uint32_t[]"]
        ALT_CPP["InstDB::alt_opcode_table[]<br/>const uint32_t[]"]
    end
    
    subgraph "Injection Points"
        MAIN_INJ["//{{{{MainOpcodeTable}}}}"]
        ALT_INJ["//{{{{AltOpcodeTable}}}}"]
    end
    
    GEN --> MAIN_IDX
    GEN --> ALT_IDX
    
    MAIN_IDX --> MAIN_CPP
    ALT_IDX --> ALT_CPP
    
    MAIN_CPP --> MAIN_INJ
    ALT_CPP --> ALT_INJ
```

Example output:
```cpp
const uint32_t InstDB::main_opcode_table[] = {
  O(000000,00,0,0,0,0,0,0   ),
  O(000F38,00,0,0,0,0,0,0   ),
  V(66000F,00,0,0,0,0,0,None),
  E(66000F,00,0,0,0,0,0,ByLL)
};
```

**Sources:** [tools/tablegen-x86.js:9288-9295]()

## Deduplication Strategy

The `IndexedArray` class automatically deduplicates opcode entries by maintaining a lookup map. When `addIndexed()` is called, it checks if the normalized string exists and returns the existing index or creates a new one.

This deduplication significantly reduces table size. For example, the common no-op template `O(000000,00,0,0,0,0,0,0)` is shared by hundreds of instruction forms.

**Sources:** [tools/tablegen-x86.js:9245-9283]()

---

