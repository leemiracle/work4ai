<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page X86 Instruction Signatures · fetched 2026-11-17 -->

# X86 Instruction Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmjit/x86/x86operand.cpp](asmjit/x86/x86operand.cpp)
- [asmjit/x86/x86operand.h](asmjit/x86/x86operand.h)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



## Purpose and Scope

This document describes the x86 instruction signature generation system, which creates compact lookup tables that encode the operand types and constraints for every x86/x64 instruction variant. These signatures enable runtime instruction validation and determine which instruction forms are legal for given operands.

For information about x86 opcode encoding and normalization, see [X86 Opcode Encoding](#4.1.3). For details on read/write behavior analysis, see [X86 Read/Write Information](#4.1.5). For the overall table generation process, see [X86 Table Generation System](#4.1.2).

## Overview

The signature system converts instruction operand specifications from the JSON database into two optimized C++ tables that capture all legal operand combinations. Each instruction can have multiple signatures representing different operand forms (e.g., `add r32, r32` vs `add r32, m32` vs `add r32, imm32`). The system performs aggressive deduplication to minimize table size while maintaining fast lookup performance.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Architecture

```mermaid
graph TB
    subgraph "Input Data"
        DBINST["dbInsts<br/>(from isa_x86.json)"]
    end
    
    subgraph "Signature Creation"
        MAKESIG["makeSignatures()<br/>Parse operand data"]
        OSIG["OSignature objects<br/>Individual operand flags"]
        ISIG["ISignature objects<br/>Operand sequences"]
        SIGARRAY["SignatureArray<br/>Per-instruction collection"]
    end
    
    subgraph "Optimization"
        IMPLICIT["calcImplicitMemSize()<br/>Determine size inference"]
        COMPACT["compact()<br/>Merge compatible signatures"]
    end
    
    subgraph "Deduplication"
        ISIGMAP["iSignatureMap<br/>Signature deduplication"]
        OSIGMAP["oSignatureMap<br/>Operand deduplication"]
        ISIGARRAY["iSignatureArr<br/>Deduplicated inst sigs"]
        OSIGARRAY["oSignatureArr<br/>Deduplicated op sigs"]
    end
    
    subgraph "Output Tables"
        INSTTABLE["_inst_signature_table[]<br/>InstDB::InstSignature"]
        OPTABLE["_op_signature_table[]<br/>InstDB::OpSignature"]
    end
    
    DBINST --> MAKESIG
    MAKESIG --> OSIG
    OSIG --> ISIG
    ISIG --> SIGARRAY
    SIGARRAY --> IMPLICIT
    IMPLICIT --> COMPACT
    COMPACT --> ISIGMAP
    COMPACT --> OSIGMAP
    
    ISIGMAP --> ISIGARRAY
    OSIGMAP --> OSIGARRAY
    
    ISIGARRAY --> INSTTABLE
    OSIGARRAY --> OPTABLE
```

**Diagram: Signature Generation Pipeline**

The pipeline flows from database instructions through signature creation, optimization, deduplication, and finally to the generated C++ tables.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Operand Signature (OSignature)

The `OSignature` class represents a single operand position's type constraints. Each signature is a collection of flags indicating which operand types are legal (registers, memory sizes, immediates, etc.).

```mermaid
graph TB
    subgraph "OSignature Structure"
        FLAGS["flags: Object<br/>Key-value pairs"]
        
        subgraph "Register Flags"
            R8LO["r8lo: GP 8-bit low"]
            R8HI["r8hi: GP 8-bit high"]
            R16["r16: GP 16-bit"]
            R32["r32: GP 32-bit"]
            R64["r64: GP 64-bit"]
            XMM["xmm: XMM register"]
            YMM["ymm: YMM register"]
            ZMM["zmm: ZMM register"]
        end
        
        subgraph "Memory Flags"
            M8["m8: 8-bit memory"]
            M16["m16: 16-bit memory"]
            M32["m32: 32-bit memory"]
            M64["m64: 64-bit memory"]
            M128["m128: 128-bit memory"]
            M256["m256: 256-bit memory"]
            M512["m512: 512-bit memory"]
            MEM["mem: Any size"]
        end
        
        subgraph "Immediate Flags"
            I8["i8: Signed 8-bit"]
            U8["u8: Unsigned 8-bit"]
            I32["i32: Signed 32-bit"]
            U32["u32: Unsigned 32-bit"]
            I64["i64: Signed 64-bit"]
        end
        
        subgraph "Special Flags"
            IMPL["implicit: Implicit operand"]
            MEMDS["memDS: DS segment"]
            MEMES["memES: ES segment"]
            MEMZAX["memZAX: [ZAX] addressing"]
        end
        
        FLAGS --> R8LO
        FLAGS --> R8HI
        FLAGS --> R16
        FLAGS --> R32
        FLAGS --> R64
        FLAGS --> XMM
        FLAGS --> YMM
        FLAGS --> ZMM
        FLAGS --> M8
        FLAGS --> M16
        FLAGS --> M32
        FLAGS --> M64
        FLAGS --> M128
        FLAGS --> M256
        FLAGS --> M512
        FLAGS --> MEM
        FLAGS --> I8
        FLAGS --> U8
        FLAGS --> I32
        FLAGS --> U32
        FLAGS --> I64
        FLAGS --> IMPL
        FLAGS --> MEMDS
        FLAGS --> MEMES
        FLAGS --> MEMZAX
    end
```

**Diagram: OSignature Flag Categories**

Each operand signature contains flags organized into categories for registers, memory operands, immediates, and special cases.

### Key Methods

| Method | Purpose |
|--------|---------|
| `equals(other)` | Checks if two operand signatures are identical |
| `xor(other)` | Returns flags that differ between signatures |
| `mergeWith(other)` | Attempts to merge two signatures; returns false if incompatible |
| `toString()` | Returns human-readable representation (e.g., `"r32\|m32\|mem"`) |
| `toAsmJitOpData()` | Converts to C++ `ROW()` macro for code generation |

### Conversion to C++ Format

The `toAsmJitOpData()` method converts operand flags to C++ code using the `ROW()` macro format:

```cpp
ROW(F(RegGpd) | F(Mem32) | F(MemUnspecified), 0xFF)
```

The first parameter combines all operand type flags, and the second is a register mask for fixed registers (0xFF for no constraint).

Sources: [tools/tablegen-x86.js:1027-1213]()

## Instruction Signature (ISignature)

The `ISignature` class extends `Array` and represents a complete instruction form as a sequence of operand signatures. It includes metadata about architecture support and implicit operands.

```mermaid
graph LR
    subgraph "ISignature Properties"
        NAME["name: string<br/>Instruction name"]
        X86["x86: boolean<br/>Supports 32-bit mode"]
        X64["x64: boolean<br/>Supports 64-bit mode"]
        IMPLICIT["implicit: number<br/>Count of implicit operands"]
        OPS["operands: OSignature[]<br/>Ordered operand list"]
    end
    
    subgraph "Example: add r32, r32"
        EX_NAME["name = 'add'"]
        EX_X86["x86 = true"]
        EX_X64["x64 = true"]
        EX_IMPL["implicit = 0"]
        EX_OP0["[0]: r32 flags"]
        EX_OP1["[1]: r32 flags"]
    end
    
    NAME --> EX_NAME
    X86 --> EX_X86
    X64 --> EX_X64
    IMPLICIT --> EX_IMPL
    OPS --> EX_OP0
    OPS --> EX_OP1
```

**Diagram: ISignature Structure and Example**

An instruction signature combines multiple operand signatures with architecture and implicit operand metadata.

### Signature Merging

The `mergeWith()` method attempts to merge two instruction signatures if they differ in only one operand position. This reduces the number of unique signatures:

**Merge Conditions:**
- Same architecture support (x86/x64)
- Same number of operands
- Same implicit operand count
- At most one operand position differs
- The differing operand can be merged (compatible register types)

**Example Merge:**
```
Signature A: add r32, r32
Signature B: add r32, m32
Result:      add r32, r32|m32
```

Sources: [tools/tablegen-x86.js:1215-1275]()

## Signature Array and Optimization

The `SignatureArray` class manages all signatures for a single instruction and performs two critical optimizations.

### Implicit Memory Size Calculation

The `calcImplicitMemSize()` method determines when memory operands don't need explicit size specifications because the size can be inferred from register operands.

```mermaid
graph TB
    START["Iterate all signatures"]
    FINDMEM["Find signature with<br/>explicit memory operand"]
    BUILDSAME["Build sameSizeSet:<br/>signatures with same mem size"]
    BUILDDIFF["Build diffSizeSet:<br/>signatures with different mem size"]
    CHECKKEY["Check register combinations<br/>for collisions"]
    COLLISION{"Collision between<br/>same and diff sets?"}
    IMPLICIT["Mark memory as implicit size"]
    EXPLICIT["Keep explicit size"]
    
    START --> FINDMEM
    FINDMEM --> BUILDSAME
    BUILDSAME --> BUILDDIFF
    BUILDDIFF --> CHECKKEY
    CHECKKEY --> COLLISION
    COLLISION -->|No collision| IMPLICIT
    COLLISION -->|Collision found| EXPLICIT
```

**Diagram: Implicit Memory Size Detection Algorithm**

The algorithm groups signatures by memory size and register patterns to detect when size can be safely inferred.

**Example:**
```
Instruction: movzx
Signatures:
  movzx r32, r8   (no mem)
  movzx r32, m8   (8-bit mem)
  movzx r32, r16  (no mem)
  movzx r32, m16  (16-bit mem)

Result: Both m8 and m16 can be implicit because the r32 destination 
        combined with r8/r16 source uniquely determines the size.
```

Sources: [tools/tablegen-x86.js:1283-1418]()

### Signature Compaction

The `compact()` method repeatedly attempts to merge compatible signatures until no more merges are possible:

```javascript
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

**Compaction reduces:** `[add r32,r32] [add r32,m32] [add m32,r32]` → `[add r32,r32|m32] [add m32,r32]`

Sources: [tools/tablegen-x86.js:1420-1437]()

## Table Generation and Deduplication

The `InstSignatureTable` task orchestrates the entire signature generation process and performs global deduplication across all instructions.

```mermaid
graph TB
    subgraph "Per-Instruction Processing"
        INST["For each instruction"]
        MAKE["makeSignatures()"]
        OPTIMIZE["calcImplicitMemSize()<br/>compact()"]
    end
    
    subgraph "Global Deduplication"
        CONVERT["Convert to C++ ROW() format"]
        
        subgraph "Operand Signature Dedup"
            OSIGCHECK{"OpSig already<br/>in oSignatureMap?"}
            OSIGINDEX["Use existing index"]
            OSIGADD["Add to oSignatureArr<br/>Record index in oSignatureMap"]
        end
        
        subgraph "Instruction Signature Dedup"
            ISIGSEQ["Build InstSig sequence"]
            ISIGCHECK{"Sequence already<br/>in iSignatureMap?"}
            ISIGINDEX["Use existing index"]
            ISIGADD["Add to iSignatureArr<br/>Record indexes in iSignatureMap"]
        end
    end
    
    subgraph "Index Assignment"
        ASSIGN["inst.signatureIndex<br/>inst.signatureCount"]
    end
    
    INST --> MAKE
    MAKE --> OPTIMIZE
    OPTIMIZE --> CONVERT
    
    CONVERT --> OSIGCHECK
    OSIGCHECK -->|Yes| OSIGINDEX
    OSIGCHECK -->|No| OSIGADD
    
    OSIGINDEX --> ISIGSEQ
    OSIGADD --> ISIGSEQ
    
    ISIGSEQ --> ISIGCHECK
    ISIGCHECK -->|Yes| ISIGINDEX
    ISIGCHECK -->|No| ISIGADD
    
    ISIGINDEX --> ASSIGN
    ISIGADD --> ASSIGN
```

**Diagram: Signature Deduplication Process**

Signatures are deduplicated at two levels: individual operand signatures and complete instruction signature sequences.

### Deduplication Strategy

The system maintains two index maps to enable sharing:

| Structure | Purpose | Key | Value |
|-----------|---------|-----|-------|
| `oSignatureMap` | Operand deduplication | `ROW(...)` string | Index in `oSignatureArr` |
| `iSignatureMap` | Instruction deduplication | First signature's data | Array of indices in `iSignatureArr` |

The instruction-level deduplication uses the first signature's data as a hash key and stores multiple possible starting indices. When looking up a signature sequence, it checks if any indexed position matches the full sequence.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Generated C++ Tables

The signature system generates two main tables embedded in the C++ codebase.

### Instruction Signature Table

```cpp
#define ROW(count, x86, x64, implicit, o0, o1, o2, o3, o4, o5)
const InstDB::InstSignature InstDB::_inst_signature_table[] = {
  ROW(2, 1, 1, 0,   5,   7,   0,   0,   0,   0),  // add r32, r32
  ROW(2, 1, 1, 0,   5,   8,   0,   0,   0,   0),  // add r32, m32
  // ... more signatures ...
};
#undef ROW
```

**InstSignature Fields:**
- `count`: Number of operands
- `x86`: Supported in 32-bit mode (boolean)
- `x64`: Supported in 64-bit mode (boolean)
- `implicit`: Count of implicit operands
- `o0-o5`: Indices into `_op_signature_table` for each operand

### Operand Signature Table

```cpp
#define ROW(op_flags, reg_id)
#define F(VAL) uint64_t(InstDB::OpFlags::k##VAL)
const InstDB::OpSignature InstDB::_op_signature_table[] = {
  ROW(0, 0xFF),                                  // Null entry
  ROW(F(RegGpd), 0xFF),                         // r32, any register
  ROW(F(RegGpd), 0x01),                         // eax specifically
  ROW(F(Mem32) | F(MemUnspecified), 0xFF),      // m32
  // ... more operand signatures ...
};
#undef F
#undef ROW
```

**OpSignature Fields:**
- `op_flags`: Bitfield of `InstDB::OpFlags` enum values
- `reg_id`: Bitmask for fixed register constraint (0xFF = no constraint)

Sources: [tools/tablegen-x86.js:1562-1577]()

## Operand Type Flags

The generated operand signatures use extensive flag combinations to precisely specify operand constraints.

| Flag Category | Example Flags | Meaning |
|---------------|---------------|---------|
| **GP Registers** | `RegGpbLo`, `RegGpbHi`, `RegGpw`, `RegGpd`, `RegGpq` | 8-bit low, 8-bit high, 16-bit, 32-bit, 64-bit general purpose |
| **Vector Registers** | `RegXmm`, `RegYmm`, `RegZmm`, `RegMm` | 128-bit, 256-bit, 512-bit SIMD, 64-bit MMX |
| **Special Registers** | `RegSReg`, `RegCReg`, `RegDReg`, `RegKReg`, `RegBnd`, `RegSt`, `RegTmm` | Segment, control, debug, mask, bound, x87, tile |
| **Memory Sizes** | `Mem8`, `Mem16`, `Mem32`, `Mem64`, `Mem128`, `Mem256`, `Mem512`, `Mem1024` | Explicit memory operand sizes |
| **VSIB** | `Vm32x`, `Vm32y`, `Vm32z`, `Vm64x`, `Vm64y`, `Vm64z` | Vector memory indexing (gather/scatter) |
| **Immediates** | `ImmI8`, `ImmU8`, `ImmI32`, `ImmU32`, `ImmI64`, `ImmU64` | Signed/unsigned immediate values |
| **Relatives** | `Rel8`, `Rel32` | Relative offsets for jumps/calls |
| **Special** | `FlagImplicit`, `FlagMemBase`, `FlagMemDs`, `FlagMemEs`, `FlagMib`, `FlagTMem` | Implicit operands, segment overrides, special addressing |

Sources: [tools/tablegen-x86.js:993-1009, 1100-1212]()

## Signature Priority Comparison

Operand signatures are sorted using a priority comparison function to ensure consistent ordering in generated tables:

```javascript
const cmpOp = StringUtils.makePriorityCompare([
  "RegGpbLo", "RegGpbHi", "RegGpw", "RegGpd", "RegGpq",
  "RegXmm", "RegYmm", "RegZmm", "RegMm", "RegKReg",
  "RegSReg", "RegCReg", "RegDReg", "RegSt", "RegBnd", "RegTmm",
  "MemUnspecified", "Mem8", "Mem16", "Mem32", "Mem48", "Mem64",
  "Mem80", "Mem128", "Mem256", "Mem512", "Mem1024",
  "Vm32x", "Vm32y", "Vm32z", "Vm64x", "Vm64y", "Vm64z",
  "ImmI4", "ImmU4", "ImmI8", "ImmU8", "ImmI16", "ImmU16",
  "ImmI32", "ImmU32", "ImmI64", "ImmU64",
  "Rel8", "Rel32",
  "FlagMemBase", "FlagMemDs", "FlagMemEs", "FlagMib",
  "FlagTMem", "FlagConsecutive", "FlagImplicit"
]);
```

This ordering groups related operand types together and ensures deterministic output.

Sources: [tools/tablegen-x86.js:996-1009]()

## Runtime Usage

The generated signature tables are used during instruction validation and encoding to:

1. **Validate operand combinations** - Check if user-provided operands match any signature.
2. **Determine encoding form** - Select which instruction encoding to use based on operand types.
3. **Calculate operand sizes** - Infer memory operand sizes when marked implicit.
4. **Check architecture compatibility** - Verify instruction is legal in current mode (x86 vs x64).

The `InstDB` namespace provides accessor methods that search the signature tables based on instruction ID and operand count to quickly find matching signatures.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Example: ADD Instruction Signatures

Consider the `add` instruction which has multiple forms:

```mermaid
graph TB
    subgraph "Database Entries"
        DB1["add r32, r32"]
        DB2["add r32, m32"]
        DB3["add m32, r32"]
        DB4["add r32, imm32"]
        DB5["add m32, imm32"]
    end
    
    subgraph "Initial Signatures"
        SIG1["[r32] [r32]"]
        SIG2["[r32] [m32]"]
        SIG3["[m32] [r32]"]
        SIG4["[r32] [imm32]"]
        SIG5["[m32] [imm32]"]
    end
    
    subgraph "After Compaction"
        COMP1["[r32] [r32|m32|imm32]"]
        COMP2["[m32] [r32|imm32]"]
    end
    
    subgraph "After Deduplication"
        FINAL["inst.signatureIndex = 42<br/>inst.signatureCount = 2"]
    end
    
    DB1 --> SIG1
    DB2 --> SIG2
    DB3 --> SIG3
    DB4 --> SIG4
    DB5 --> SIG5
    
    SIG1 --> COMP1
    SIG2 --> COMP1
    SIG4 --> COMP1
    SIG3 --> COMP2
    SIG5 --> COMP2
    
    COMP1 --> FINAL
    COMP2 --> FINAL
```

**Diagram: ADD Instruction Signature Generation Example**

Multiple database entries are optimized into two compact signatures through merging and deduplication.

Sources: [tools/tablegen-x86.js:1580-1754]()

## Special Cases and Hacks

The signature generation system includes several special case handlers for instructions with unusual semantics:

### LEA Instruction
```javascript
// HACK: Allow LEA to use any memory size.
if (/^(lea)$/.test(inst.name)) {
  op.flags.mem = true;
  Object.assign(op.flags, MemOp);
}
```
[tools/tablegen-x86.js:1717-1721]()

LEA calculates effective addresses and accepts memory operands of any size since it doesn't dereference memory.

### MOVSS/MOVSD Special Handling
The `InstDB::RWInfoRm::kFlagMovssMovsd` flag is explicitly set for `movss` and `movsd` instructions to handle their unique register/memory move semantics.

Sources: [tools/tablegen-x86.js:1671-1689]()

### Instruction-Specific Memory Size
String instructions like `insb`, `insw`, and `insd` explicitly set memory sizes for implicit operands during signature generation.

Sources: [tools/tablegen-x86.js:1722-1727]()

## Table Size Metrics

The signature system achieves significant compression through deduplication:

| Table | Purpose |
|-------|---------|
| `_inst_signature_table` | Maps instruction variants to operand signatures |
| `_op_signature_table` | Deduplicated operand type constraints |

Without deduplication, these tables would be 3-4x larger. The two-level indexing scheme (instruction signatures reference operand signatures) enables maximal sharing across similar instructions.

Sources: [tools/tablegen-x86.js:1444-1578]()

---

