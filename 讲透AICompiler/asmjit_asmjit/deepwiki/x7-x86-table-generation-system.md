<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page X86 Table Generation System · fetched 2026-11-17 -->

# X86 Table Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/generator-commons.js](tools/generator-commons.js)
- [tools/generator-cxx.js](tools/generator-cxx.js)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)
- [tools/tablegen.js](tools/tablegen.js)

</details>



## Purpose and Scope

The X86 Table Generation System is a Node.js-based code generation tool that converts the x86 instruction database from JSON format into optimized C++ lookup tables. The system reads instruction definitions from `db/isa_x86.json` and produces deduplicated C++ tables that are injected into the AsmJit x86 backend source files. This enables efficient instruction encoding, validation, and analysis at runtime.

The system is primarily implemented in `tools/tablegen-x86.js`, which leverages common utilities from `tools/tablegen.js`, `tools/generator-commons.js`, and `tools/generator-cxx.js`.

**Sources:** [tools/tablegen-x86.js:1-50](), [tools/tablegen.js:1-32]()

---

## System Architecture

The table generation system operates as a multi-stage pipeline where each stage produces one or more C++ tables from the instruction database.

### System Data Flow and Code Entities

This diagram illustrates how the Node.js generator classes interact with the file system and internal data structures.

```mermaid
graph TB
    subgraph "Input Sources"
        JSON["db/isa_x86.json<br/>(Instruction Data)"]
        CPP_IN["asmjit/x86/x86instdb.cpp<br/>(Source Template)"]
    end
    
    subgraph "Generator Engine [tools/tablegen-x86.js]"
        ISA["asmdb.x86.ISA<br/>(Internal DB)"]
        TG["X86TableGen<br/>(Main Orchestrator)"]
        FILTER["Filter Class<br/>(Instruction Selection)"]
        GEN_UTILS["GenUtils Class<br/>(Metadata Extraction)"]
    end
    
    subgraph "Table Generators [tools/tablegen.js]"
        IND["InstructionNameData<br/>(String Packing)"]
    end
    
    subgraph "Output Files"
        GLOB["asmjit/x86/x86globals.h"]
        DB_CPP["asmjit/x86/x86instdb.cpp"]
        DB_H["asmjit/x86/x86instdb.h"]
    end
    
    JSON -->|"readJSON()"| ISA
    CPP_IN -->|"load()"| TG
    ISA --> TG
    TG --> FILTER
    TG --> GEN_UTILS
    TG --> IND
    
    TG -->|"inject()"| GLOB
    TG -->|"inject()"| DB_CPP
    TG -->|"inject()"| DB_H
```

**Sources:** [tools/tablegen-x86.js:33-50](), [tools/tablegen-x86.js:449-794](), [tools/tablegen.js:47-55]()

---

## Input and Output Files

### Input Files

| File | Purpose |
|------|---------|
| `db/isa_x86.json` | Source instruction database containing all x86/x64 instruction definitions, operands, encodings, and CPU features. |
| `asmjit/x86/x86instdb.cpp` | Existing C++ file containing instruction table; parsed to determine current structure. |

### Output Tables

The generator produces the following C++ tables injected into the source files:

| Table | Type | Purpose |
|-------|------|---------|
| `InstDB::_nameData` | `char[]` | Packed instruction name strings. |
| `InstDB::main_opcode_table[]` | `uint32_t[]` | Normalized opcodes with opcode byte extracted. |
| `InstDB::alt_opcode_table[]` | `uint32_t[]` | Alternate instruction encodings. |
| `InstDB::_inst_signature_table[]` | `InstSignature[]` | Instruction operand signatures. |
| `InstDB::_op_signature_table[]` | `OpSignature[]` | Individual operand specifications. |
| `InstDB::additional_info_table[]` | `AdditionalInfo[]` | CPU features and flag read/write info. |
| `InstDB::rw_info_a_table[]` | `RWInfo[]` | Read/write analysis for 2-operand instructions. |
| `InstDB::rw_info_b_table[]` | `RWInfo[]` | Read/write analysis for other instructions. |
| `InstDB::_inst_common_info_table[]` | `CommonInfo[]` | Common instruction metadata. |

**Sources:** [tools/tablegen-x86.js:28-33](), [tools/tablegen-x86.js:779-784](), [tools/tablegen.js:202-238]()

---

## Main Generator Class: X86TableGen

The `X86TableGen` class (extending `core.TableGen`) coordinates the entire generation process. It utilizes `GenUtils` to extract properties from instructions and `Filter` to handle architectural variants.

### X86TableGen Lifecycle

```mermaid
graph LR
    subgraph "X86TableGen Execution"
        LOAD["load()<br/>Read asmjit/x86 files"]
        PARSE["parse()<br/>Extract existing INST() records"]
        QUERY["query(name)<br/>Fetch from x86isa"]
        TASK["Task Pipeline<br/>Run NameTable, SigTable, etc."]
        INJECT["inject()<br/>Replace markers in C++"]
        SAVE["save()<br/>Write to disk"]
    end
    
    LOAD --> PARSE
    PARSE --> QUERY
    QUERY --> TASK
    TASK --> INJECT
    INJECT --> SAVE
```

**Sources:** [tools/tablegen-x86.js:449-794](), [tools/tablegen-x86.js:460-465]()

---

## Instruction Name Packing

Instruction names are processed by the `InstructionNameData` class to minimize the memory footprint of the instruction database.

### Packing Strategies

The system uses two primary strategies for storing instruction names:
1.  **Small Names**: Names up to 6 characters consisting of `[a-z0-4]` are encoded into a 32-bit integer using 5 bits per character.
2.  **Large Names**: Longer names are stored in a string table. The system attempts to deduplicate strings by finding common prefixes and suffixes.

```javascript
// tools/tablegen.js:69-77
if (/^[a-z0-4]{0,6}$/.test(name) && !alt) {
  let index = 0;
  for (let i = 0; i < name.length; i++) {
    index |= charTo5Bit(name[i]) << (i * 5);
  }
  this.primaryTable.push(index | (1 << 31)); // Mark as packed
}
```

**Sources:** [tools/tablegen.js:38-93](), [tools/tablegen.js:193-200]()

---

## Opcode Table Generation

### Opcode Normalization

The `AltOpcodeTable` task normalizes opcodes by extracting the actual opcode byte into a separate field and storing only the encoding metadata (Prefixes, VEX/EVEX flags) in the table. This enables deduplication across instructions with different opcode bytes but identical encoding characteristics.

### CDTT Simplification

The system simplifies EVEX tuple types (`EN` and `TT` fields) for more efficient storage:

| Original Tuple Type | Simplified Representation |
|---------------------|---------------------------|
| `FV`, `HV`, `QV`, `FVM` | `ByLL` |
| `T1S`, `T1F` | `None` |

**Sources:** [tools/tablegen-x86.js:868-987](), [tools/tablegen-x86.js:879-897]()

---

## Instruction Signature Generation

### Signature System Overview

The `InstSignatureTable` generates operand signatures that describe valid operand combinations (e.g., `r32, m32`). These are used for validation and instruction selection.

### Signature Compaction

The `compact()` method merges compatible signatures to reduce table size. Two signatures can merge if they differ in exactly one operand position and the operands at that position can be combined (e.g., merging `r32` and `m32` into a single entry that accepts both).

```javascript
// tools/tablegen-x86.js:1440-1460
compact() {
  let didSomething = true;
  while (didSomething) {
    didSomething = false;
    for (let i = 0; i < this.length; i++) {
      let row = this[i];
      let j = i + 1;
      while (j < this.length) {
        if (row.mergeWith(this[j])) {
          this.splice(j, 1);
          didSomething = true;
          continue;
        }
        j++;
      }
    }
  }
}
```

**Sources:** [tools/tablegen-x86.js:990-1754](), [tools/tablegen-x86.js:1440-1460]()

---

## Read/Write Information Generation

The system generates detailed tables describing how instructions read and write operands and CPU flags.

### RW Flags and Analysis

The system tracks specific register behaviors such as zero-extension (`ZExt`) and consecutive register requirements (`Consecutive`). It also tracks EFLAGS modifications:

| Flag Access | Description |
|-------------|-------------|
| `R` | Flag is read. |
| `W` | Flag is written (defined). |
| `X` | Flag is read and then written. |
| `0` / `1` | Flag is cleared or set to a constant value. |
| `U` | Flag becomes undefined. |

**Sources:** [tools/tablegen-x86.js:1906-2578](), [tools/tablegen-x86.js:1800-1850]()

---

## VEX/EVEX Compatibility Analysis

The system analyzes whether VEX and EVEX variants of an instruction are compatible for automatic transformation. This is managed by `GenUtils.assignVexEvexCompatibilityFlags`.

### VEX to EVEX Mapping

Some instructions have different names between VEX and EVEX encodings. The `VexToEvexMap` provides the necessary translation:

```javascript
// tools/tablegen-x86.js:89-106
const VexToEvexMap = {
  "vbroadcastf128": "vbroadcastf32x4",
  "vmovdqa": "vmovdqa32",
  "vpand": "vpandd",
  "vroundpd": "vrndscalepd"
  // ...
};
```

**Sources:** [tools/tablegen-x86.js:89-106](), [tools/tablegen-x86.js:149-200]()

---

## Deduplication Strategy

The table generation system employs extensive deduplication to minimize binary size:

1.  **IndexedArray**: A specialized array class that returns an existing index if an identical item is already present.
2.  **Signature Sequence Deduplication**: The system searches for existing subsequences of signatures to reuse within the `InstSignatureTable`.
3.  **Opcode Normalization**: By zeroing out the main opcode byte, many different instructions can share the same encoding metadata entry.

**Sources:** [tools/tablegen-x86.js:1469-1510](), [tools/tablegen-x86.js:868-880]()

---

