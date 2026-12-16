<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page X86 Read/Write Information · fetched 2026-11-17 -->

# X86 Read/Write Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/x86.js](db/x86.js)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



## Purpose and Scope

This page describes the **Read/Write (RW) Information System** for x86 instructions, which analyzes and categorizes how instructions access their operands. The system generates compile-time tables that describe:

- Which operands are read, written, or both (read-modify-write).
- The bit ranges within operands that are accessed.
- Physical register dependencies and implicit operands.
- Relationships between register and memory operand sizes.

This information is critical for register allocation, instruction validation, and optimization analysis. The RW analysis is performed during the table generation phase by `tablegen-x86.js` and produces C++ lookup tables consumed by the x86 backend.

Sources: [tools/tablegen-x86.js:1910-2578]()

## System Architecture

The RW information system consists of multiple interconnected components that work together to analyze instruction operand behavior and generate optimized lookup tables.

### Component Overview

The following diagram bridges the high-level analysis concepts to the specific JavaScript entities in the table generation system.

Title: RW Information Generation Flow
```mermaid
graph TB
    subgraph "Input Data"
        DBINSTS["dbInsts array<br/>(from asmdb.x86.ISA)"]
        INSTDEF["Instruction definition<br/>(name, operands, encoding)"]
    end
    
    subgraph "InstRWInfoTable Task"
        RWINFO["rwInfo()<br/>Categorize access patterns"]
        RMINFO["rmInfo()<br/>Analyze reg/mem relationships"]
        OPINFO["Per-operand analysis<br/>(access, width, index)"]
    end
    
    subgraph "Categorization Logic"
        RWCAT["RW Categories<br/>Generic, Imul, Mov, etc."]
        RMCAT["RM Categories<br/>Fixed, Half, Quarter, etc."]
    end
    
    subgraph "C++ Index Tables"
        IDXA["rw_info_index_a_table<br/>(2-operand insts)"]
        IDXB["rw_info_index_b_table<br/>(other insts)"]
    end
    
    subgraph "C++ Data Tables"
        RWTA["rw_info_a_table<br/>RWInfo structs"]
        RWTB["rw_info_b_table<br/>RWInfo structs"]
        OPT["rw_info_op_table<br/>RWInfoOp structs"]
        RMT["rw_info_rm_table<br/>RWInfoRm structs"]
    end
    
    DBINSTS --> RWINFO
    INSTDEF --> RWINFO
    DBINSTS --> RMINFO
    
    RWINFO --> RWCAT
    RMINFO --> RMCAT
    
    RWINFO --> OPINFO
    
    RWCAT --> RWTA
    RWCAT --> RWTB
    RMCAT --> RMT
    OPINFO --> OPT
    
    RWTA --> IDXA
    RWTB --> IDXB
    
    RMT --> RWTA
    RMT --> RWTB
    OPT --> RWTA
    OPT --> RWTB
```

Sources: [tools/tablegen-x86.js:1910-2099](), [tools/tablegen-x86.js:2132-2311]()

### Dual-Index Strategy

The system maintains two parallel sets of tables to handle instructions with 2 operands separately from other operand counts. This separation improves analysis accuracy and reduces special-case handling.

Title: Dual-Index Processing Strategy
```mermaid
graph LR
    subgraph "Instruction Processing"
        INST["Instruction"]
        FILTER2["Filter 2-operand forms"]
        FILTERX["Filter other forms"]
    end
    
    subgraph "Path A: 2 Operands"
        RWA["rwInfo(o2Insts)"]
        RMA["rmInfo(o2Insts)"]
        IDXA["rw_info_index_a_table"]
        TABLEA["rw_info_a_table"]
    end
    
    subgraph "Path B: Other Operands"
        RWB["rwInfo(oxInsts)"]
        RMB["rmInfo(oxInsts)"]
        IDXB["rw_info_index_b_table"]
        TABLEB["rw_info_b_table"]
    end
    
    INST --> FILTER2
    INST --> FILTERX
    
    FILTER2 --> RWA
    FILTER2 --> RMA
    RWA --> TABLEA
    RMA --> TABLEA
    TABLEA --> IDXA
    
    FILTERX --> RWB
    FILTERX --> RMB
    RWB --> TABLEB
    RMB --> TABLEB
    TABLEB --> IDXB
```

Sources: [tools/tablegen-x86.js:1999-2076]()

## RW Categories

The system categorizes instructions into distinct classes based on their operand access patterns. Each category represents a common pattern that can be handled efficiently at runtime.

### Generic Categories

| Category | Description | Example Instructions |
|----------|-------------|---------------------|
| `Generic` | Standard access patterns where operands follow straightforward read/write rules. | Most arithmetic and logical instructions. |
| `GenericEx` | Extended generic pattern with complex operand interactions. | `vpternlogd`, `vpternlogq`. |

**Generic category** is assigned when all operands across all instruction forms follow consistent access patterns that can be described with simple read/write/modify flags and bit ranges.

Sources: [tools/tablegen-x86.js:2153-2242]()

### Special Instruction Categories

The following categories handle instructions with unique operand semantics that don't fit generic patterns:

| Category | Instructions | Rationale |
|----------|-------------|-----------|
| `Imul` | `imul` | Variable operand count with different semantics per form. |
| `Mov` | `mov` | Special handling for segment registers and control registers affecting flags. |
| `Movabs` | `movabs` | 64-bit immediate absolute addressing. |
| `Movh64` | `movhpd`, `movhps` | High 64-bit half operations. |
| `Punpcklxx` | `punpcklbw`, `punpckldq`, `punpcklwd` | Interleaved unpack operations. |
| `Vmaskmov` | `vmaskmovpd`, `vmaskmovps`, `vpmaskmovd`, `vpmaskmovq` | Conditional masked moves. |
| `Vmovddup` | `vmovddup` | Duplicate and move pattern. |
| `Vmovmskpd` | `vmovmskpd` | Extract packed double mask. |
| `Vmovmskps` | `vmovmskps` | Extract packed single mask. |

Sources: [tools/tablegen-x86.js:1922-1938](), [tools/tablegen-x86.js:2285-2287]()

### Vector Move Categories

These categories describe instructions that move partial data with specific width ratios between source and destination:

Title: Vector Move Ratio Categories
```mermaid
graph TB
    subgraph "Vmov1_8: Dest is 1/8 of Src"
        V18_1["128-bit → 16-bit"]
        V18_2["256-bit → 32-bit"]
        V18_3["512-bit → 64-bit"]
    end
    
    subgraph "Vmov1_4: Dest is 1/4 of Src"
        V14_1["128-bit → 32-bit"]
        V14_2["256-bit → 64-bit"]
        V14_3["512-bit → 128-bit"]
    end
    
    subgraph "Vmov1_2: Dest is 1/2 of Src"
        V12_1["128-bit → 64-bit"]
        V12_2["256-bit → 128-bit"]
        V12_3["512-bit → 256-bit"]
    end
    
    subgraph "Vmov2_1: Dest is 2x Src"
        V21_1["64-bit → 128-bit"]
        V21_2["128-bit → 256-bit"]
        V21_3["256-bit → 512-bit"]
    end
    
    subgraph "Vmov4_1: Dest is 4x Src"
        V41_1["32-bit → 128-bit"]
        V41_2["64-bit → 256-bit"]
        V41_3["128-bit → 512-bit"]
    end
    
    subgraph "Vmov8_1: Dest is 8x Src"
        V81_1["16-bit → 128-bit"]
        V81_2["32-bit → 256-bit"]
        V81_3["64-bit → 512-bit"]
    end
```

These categories are detected by pattern-matching against predefined operand width configurations in `rwCategoryByData`.

Sources: [tools/tablegen-x86.js:1940-1973](), [tools/tablegen-x86.js:2295-2299]()

## Operand Access Descriptors

Each operand in an instruction is described by an `RWInfoOp` structure that captures fine-grained access semantics.

### Access Patterns

Title: RWInfoOp Metadata Structure
```mermaid
graph LR
    subgraph "Access Types"
        R["Read ('R')<br/>Operand value is read"]
        W["Write ('W')<br/>Operand value is written"]
        X["Read-Write ('X')<br/>Value is read then modified"]
    end
    
    subgraph "Bit Range Info"
        INDEX["rwxIndex<br/>Starting bit position"]
        WIDTH["rwxWidth<br/>Number of bits accessed"]
    end
    
    subgraph "Special Flags"
        ZEXT["ZExt<br/>Zero-extend upper bits"]
        CONSEC["Consecutive<br/>Uses consecutive registers"]
        REGPHY["RegPhysId<br/>Fixed physical register"]
        MEMPHY["MemPhysId<br/>Fixed memory segment"]
    end
    
    R --> INDEX
    W --> INDEX
    X --> INDEX
    INDEX --> WIDTH
    
    WIDTH --> ZEXT
    WIDTH --> CONSEC
    WIDTH --> REGPHY
    WIDTH --> MEMPHY
```

### Byte Mask Encoding

The system uses 64-bit byte masks to represent which bytes of an operand are accessed. This allows efficient runtime queries about partial register usage.

**Algorithm** (`byteMaskFromBitRanges`):
1. Initialize 64-byte array to zeros.
2. For each bit range [start, end]:
   - Mark bytes containing any accessed bits as 1.
   - Byte position = bit_position / 8.
3. Pack 64 bytes into 16 hex digits (4 bits per digit).

Example: Accessing bits 0-15 (2 bytes) produces mask `0x0000000000000003`.

Sources: [tools/tablegen-x86.js:2101-2127](), [tools/tablegen-x86.js:2026-2048]()

### Operand Flags

| Flag | Meaning | Example |
|------|---------|---------|
| `Read` | Operand is read. | Source in `add eax, ebx`. |
| `Write` | Operand is overwritten. | Destination in `mov eax, 5`. |
| `RW` | Read-modify-write. | Destination in `add eax, ebx`. |
| `ZExt` | Zero-extends to full width. | 32-bit ops in x64 mode. |
| `Consecutive` | Requires consecutive regs. | Multi-reg operations. |
| `RegPhysId` | Fixed physical register. | `al` in `in al, dx`. |
| `MemPhysId` | Fixed memory location. | `[ds:esi]` in `lods`. |
| `MemBaseRW` | Memory base is modified. | String operations. |
| `MemBasePostModify` | Base register post-incremented. | `movs`, `cmps`. |
| `MemBaseWrite` | Base register is written. | `bndstx`. |
| `MemIndexWrite` | Index register is written. | `bndstx`. |
| `Unique` | Must be different from other operands. | Complex multiply-add. |

Sources: [tools/tablegen-x86.js:2025-2050](), [tools/tablegen-x86.js:2313-2329]()

## Register/Memory Relationships

The RM Info system analyzes the relationship between register and memory forms of instructions, particularly focusing on operand size consistency.

### RM Categories

Title: RM Category Decision Logic
```mermaid
graph TB
    START["Analyze instruction forms"]
    
    FIXED{"Has fixed<br/>memory size?"}
    CONSIST{"Reg and mem<br/>sizes match?"}
    REPLACE{"Can replace<br/>reg with mem?"}
    RATIO{"What is<br/>mem:reg ratio?"}
    
    START --> FIXED
    FIXED -->|Yes| CAT_FIXED["Category: Fixed"]
    FIXED -->|No| CONSIST
    
    CONSIST -->|Yes| CAT_CONSIST["Category: Consistent"]
    CONSIST -->|No| REPLACE
    
    REPLACE -->|No| CAT_NONE["Category: None"]
    REPLACE -->|Yes| RATIO
    
    RATIO -->|"1:1"| CAT_FIXED
    RATIO -->|"1:2"| CAT_HALF["Category: Half"]
    RATIO -->|"1:4"| CAT_QUARTER["Category: Quarter"]
    RATIO -->|"1:8"| CAT_EIGHTH["Category: Eighth"]
    RATIO -->|Other| CAT_SPECIAL["Category: InstructionName"]
```

Sources: [tools/tablegen-x86.js:2334-2354](), [tools/tablegen-x86.js:2356-2399]()

### Category Definitions

| Category | Memory Size | Register Size | Examples |
|----------|-------------|---------------|----------|
| `None` | N/A | N/A | No memory operand or irregular pattern. |
| `Fixed` | Fixed value | Any | Instructions with explicit memory size. |
| `Consistent` | Same as reg | Same as reg | Most ALU operations (`add`, `sub`, `xor`). |
| `Half` | reg / 2 | reg | `cvtps2pd` (32-bit mem → 64-bit reg). |
| `Quarter` | reg / 4 | reg | Narrow vector loads. |
| `Eighth` | reg / 8 | reg | Scalar vector loads. |

**Fixed memory size** is determined when all instruction forms have the same explicit memory operand size regardless of register sizes. For example, `movlps` always uses 64-bit memory.

Sources: [tools/tablegen-x86.js:2438-2456](), [tools/tablegen-x86.js:2356-2399]()

### Replaceability Analysis

The system determines which register operands can be replaced with memory operands based on consistency across instruction forms.

**Algorithm** (`rmReplaceableIndexes`):
1. For each instruction form with memory operands:
   - Extract memory operand bit positions (mi).
   - Extract register operand bit positions (ri) excluding those that can be memory.
2. Check if another form exists with registers at both ri and mi positions.
3. If all memory forms have matching register forms, mark those positions as replaceable.
4. Return bitmask of replaceable operand positions.

Example: `add eax, ebx` and `add eax, [mem]` exist → operand 1 is replaceable (mask = 0x02).

Sources: [tools/tablegen-x86.js:2401-2436]()

### Memory Ambiguity Detection

Some instructions have ambiguous memory forms where the operand size cannot be determined without additional context. The system flags these cases for special handling.

**Ambiguity detection** (`rmIsAmbiguous`):
- Build signature map of instruction forms using memory placeholder "m".
- If multiple forms map to same signature, memory size is ambiguous.
- Computed separately for X86 and X64 architectures (2-bit result).
- Special cases excluded: `call`, `movq` (marked as NOT_MEM_AMBIGUOUS).

Example: `mov [mem], 5` is ambiguous (could be byte, word, dword, or qword) → requires explicit size.

Sources: [tools/tablegen-x86.js:2477-2541](), [tools/tablegen-x86.js:1906-1908]()

## Data Structure Layout

The generated tables use a compact, cache-friendly layout optimized for runtime lookups.

### Table Hierarchy

Title: C++ Data Table Relationships
```mermaid
graph TB
    subgraph "Instruction Lookup"
        INSTID["Instruction ID"]
        OPCOUNT{"Operand<br/>count == 2?"}
    end
    
    subgraph "Index Tables (1 byte each)"
        IDXA["rw_info_index_a_table<br/>[instId]"]
        IDXB["rw_info_index_b_table<br/>[instId]"]
    end
    
    subgraph "RWInfo Tables (8 bytes each)"
        RWIA["rw_info_a_table<br/>[index]"]
        RWIB["rw_info_b_table<br/>[index]"]
    end
    
    subgraph "Supporting Tables"
        RMTBL["rw_info_rm_table<br/>RWInfoRm (4 bytes)"]
        OPTBL["rw_info_op_table<br/>RWInfoOp (24 bytes)"]
    end
    
    INSTID --> OPCOUNT
    OPCOUNT -->|Yes| IDXA
    OPCOUNT -->|No| IDXB
    
    IDXA --> RWIA
    IDXB --> RWIB
    
    RWIA --> RMTBL
    RWIA --> OPTBL
    RWIB --> RMTBL
    RWIB --> OPTBL
```

Sources: [tools/tablegen-x86.js:2078-2089](), [tools/tablegen-x86.js:1914-1920]()

### RWInfo Structure

Each `RWInfo` entry contains:

```cpp
struct RWInfo {
  uint8_t  category;         // RW category (Generic, Imul, etc.)
  uint8_t  rmInfoIndex;      // Index into rw_info_rm_table
  uint8_t  opInfoIndexes[6]; // Indices into rw_info_op_table (up to 6 operands)
};
```

The structure size is 8 bytes, providing efficient cache-line usage when accessed sequentially.

Sources: [tools/tablegen-x86.js:2065-2070]()

### RWInfoOp Structure

Each operand descriptor contains:

```cpp
struct RWInfoOp {
  uint64_t readByteMask;           // Byte mask of read bits (8 bytes)
  uint64_t writeByteMask;          // Byte mask of written bits (8 bytes)
  uint8_t  physId;                 // Physical register ID or 0xFF if none
  uint8_t  consecutiveLeadCount;   // Number of consecutive registers
  uint8_t  reserved[2];            // Padding for alignment
  uint32_t flags;                  // OpRWFlags
};
```

Total size: 24 bytes per operand descriptor.

Sources: [tools/tablegen-x86.js:2040-2048](), [tools/tablegen-x86.js:1987-1994]()

### RWInfoRm Structure

Register/Memory relationship descriptor:

```cpp
struct RWInfoRm {
  uint8_t  category;        // RM category (Fixed, Half, Quarter, etc.)
  uint8_t  rmIndexes;       // Bitmask of replaceable operand positions
  uint8_t  memFixedSize;    // Fixed memory size in bytes, or 0
  uint8_t  flags;           // Additional flags (ambiguous, etc.)
  uint32_t memExtension;    // CPU feature required for memory form
};
```

Total size: 8 bytes, but only 4 are used in the table (optimized away unused fields).

Sources: [tools/tablegen-x86.js:2052-2063](), [tools/tablegen-x86.js:1981-1985]()

## Code Generation Process

The table generation process is orchestrated by the `InstRWInfoTable` task within the larger X86TableGen pipeline.

### Generation Pipeline

Title: InstRWInfoTable.run() Pipeline
```mermaid
graph TB
    subgraph "Input Processing"
        PARSE["Parse x86instdb.cpp<br/>Extract instruction definitions"]
        QUERY["Query asmdb.x86.ISA<br/>Get all instruction forms"]
    end
    
    subgraph "InstRWInfoTable Processing"
        INIT["Initialize IndexedArrays<br/>Add default entries"]
        LOOP["For each instruction"]
        SPLIT["Split into 2-op and other"]
        ANALYZE["Analyze RW patterns (rwInfo)<br/>Analyze RM relationships (rmInfo)"]
        INDEX["Add to indexed tables<br/>Deduplicate entries"]
    end
    
    subgraph "Output Generation"
        FORMAT["Format C++ code<br/>With macros and comments"]
        INJECT["Inject into source files<br/>x86instdb.cpp"]
    end
    
    PARSE --> QUERY
    QUERY --> INIT
    INIT --> LOOP
    LOOP --> SPLIT
    SPLIT --> ANALYZE
    ANALYZE --> INDEX
    INDEX --> LOOP
    LOOP -->|Done| FORMAT
    FORMAT --> INJECT
```

Sources: [tools/tablegen-x86.js:1976-2098]()

### Analysis Flow for Each Instruction

The `rwInfo` method implements a multi-stage decision process:

1. **Special case lookup**: Check `rwCategoryByName` for hardcoded patterns.
2. **Generic analysis**: Try to fit into `Generic` category (7 passes with different step values).
3. **Pattern matching**: Try each pattern in `rwCategoryByData`.
4. **Failure handling**: Log unmatched patterns for developer review.

**Step parameter** in generic analysis:
- `-1`: Analyze all operands together.
- `0-5`: Focus analysis on specific operand position.
- Allows progressively more specific matching.

Sources: [tools/tablegen-x86.js:2285-2310]()

### Deduplication Strategy

The system uses `IndexedArray` to automatically deduplicate identical entries. This deduplication reduces table size significantly, as many instructions share identical RW patterns (e.g., all commutative arithmetic operations).

Sources: [tools/tablegen-x86.js:1917-1920](), [tools/tablegen-x86.js:1996-1997]()

## Special Cases and Edge Cases

The RW analysis system includes numerous special cases to handle x86's architectural quirks and irregular instruction patterns.

### Fixed Register Handling

Certain instructions use fixed physical registers that must be handled specially. The `fixedRegOf` function maps register names to their physical indices (0-7 for GPRs, etc.). When a fixed register is detected, the `RegPhysId` flag is set and the physical ID is stored.

Sources: [tools/tablegen-x86.js:395-434](), [tools/tablegen-x86.js:2211-2217]()

### String Instructions

String instructions modify their base registers implicitly and require special flag handling:

| Instruction | Operand 0 | Operand 1 | Special Flags |
|-------------|-----------|-----------|---------------|
| `cmps` | `[ds:rsi/esi/si]` | `[es:rdi/edi/di]` | Both: `MemBaseRW`, `MemBasePostModify` |
| `movs` | `[es:rdi/edi/di]` | `[ds:rsi/esi/si]` | Both: `MemBaseRW`, `MemBasePostModify` |
| `lods` | `al/ax/eax/rax` | `[ds:rsi/esi/si]` | Op1: `MemBaseRW`, `MemBasePostModify` |
| `stos` | `[es:rdi/edi/di]` | `al/ax/eax/rax` | Op0: `MemBaseRW`, `MemBasePostModify` |
| `scas` | `al/ax/eax/rax` | `[es:rdi/edi/di]` | Op1: `MemBaseRW`, `MemBasePostModify` |

These flags inform the register allocator that the base registers are both read and written, and that the write happens after the memory access (post-modify).

Sources: [tools/tablegen-x86.js:2313-2329]()

### Memory Extension Features

Some instruction memory forms require CPU features not required by their register forms. The system tracks these extension requirements in `RWInfoRm.memExtension` and `memExtensionIfRMI` fields.

**Example**: AVX2 `vpslld xmm, xmm, xmm` vs AVX-512 `vpslld xmm, xmm, [mem]`
- Register form: Requires AVX2.
- Memory form: Requires AVX512_F.

Sources: [tools/tablegen-x86.js:2543-2577]()

### Unique Operand Requirements

Some complex instructions require operands to use different registers. These instructions set the `Unique` flag on the destination operand, informing the register allocator that it cannot reuse source register assignments.

Sources: [tools/tablegen-x86.js:2185-2195]()

### MOV Special Handling

The `mov` instruction requires extensive special-case handling, including segment registers, control registers affecting flags, 64-bit absolute addressing (`movabs`), and zero-extension of 32-bit results in x64 mode.

Sources: [tools/tablegen-x86.js:1628-1629](), [tools/tablegen-x86.js:1785-1818](), [tools/tablegen-x86.js:1849-1858]()

## Runtime Usage

The generated tables are used throughout the x86 backend for instruction validation, optimization, and register allocation.

### Lookup Sequence

At runtime, the instruction analyzer performs this sequence:

1. Get instruction ID.
2. Determine operand count.
3. Select appropriate index table (`rw_info_index_a_table` or `rw_info_index_b_table`).
4. Load `RWInfo` entry.
5. For each operand:
   - Load `RWInfoOp` from `rw_info_op_table`.
   - Check read/write byte masks.
   - Apply flags and physical register constraints.
6. Load `RWInfoRm` for register/memory analysis.

Sources: [tools/tablegen-x86.js:2078-2089]()

### Integration with Register Allocator

The RW information directly feeds into the register allocation pass:

- **Read masks** determine liveness at instruction start.
- **Write masks** determine liveness at instruction end.
- **Consecutive flags** reserve adjacent physical registers.
- **Fixed register constraints** block allocator from using those registers.
- **Zero-extend flags** allow dead-code elimination of upper bits.

Sources: [tools/tablegen-x86.js:2197-2203]()

---

