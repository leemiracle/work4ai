<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/wabt · page 6 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/common.h](include/wabt/common.h)
- [include/wabt/interp/interp-inl.h](include/wabt/interp/interp-inl.h)
- [src/binary.cc](src/binary.cc)
- [test/binary/linking-section.txt](test/binary/linking-section.txt)
- [test/binary/relocs.txt](test/binary/relocs.txt)
- [test/dump/basic.txt](test/dump/basic.txt)
- [test/dump/callimport.txt](test/dump/callimport.txt)
- [test/dump/callindirect.txt](test/dump/callindirect.txt)
- [test/dump/dedupe-sig.txt](test/dump/dedupe-sig.txt)
- [test/dump/export-multi.txt](test/dump/export-multi.txt)
- [test/dump/extended-names.txt](test/dump/extended-names.txt)
- [test/dump/func-exported.txt](test/dump/func-exported.txt)
- [test/dump/import.txt](test/dump/import.txt)
- [test/dump/no-canonicalize.txt](test/dump/no-canonicalize.txt)
- [test/dump/relocations-all-features.txt](test/dump/relocations-all-features.txt)
- [test/dump/relocations-block-types.txt](test/dump/relocations-block-types.txt)
- [test/dump/relocations.txt](test/dump/relocations.txt)
- [test/dump/simd-basic.txt](test/dump/simd-basic.txt)
- [test/dump/simd-binary.txt](test/dump/simd-binary.txt)
- [test/dump/simd-bitselect.txt](test/dump/simd-bitselect.txt)
- [test/dump/simd-compare.txt](test/dump/simd-compare.txt)
- [test/dump/simd-lane.txt](test/dump/simd-lane.txt)
- [test/dump/simd-load-store.txt](test/dump/simd-load-store.txt)
- [test/dump/simd-shift.txt](test/dump/simd-shift.txt)
- [test/dump/simd-splat.txt](test/dump/simd-splat.txt)
- [test/dump/simd-unary.txt](test/dump/simd-unary.txt)
- [test/dump/symbol-tables-all-features.txt](test/dump/symbol-tables-all-features.txt)
- [test/dump/symbol-tables.txt](test/dump/symbol-tables.txt)
- [test/dump/table.txt](test/dump/table.txt)

</details>



This page covers advanced features of the WebAssembly Binary Toolkit (WABT) that extend beyond basic WebAssembly functionality. These topics are essential for developers working with complex WebAssembly modules, linking separate modules, optimizing performance with SIMD, or requiring a deeper understanding of WebAssembly's memory model and tables. For core architecture details, please refer to the [Core System Architecture](#2) page.

## Memory and Tables

WebAssembly provides two main storage mechanisms: linear memory and tables. Both have distinct purposes and characteristics that are important to understand for advanced usage.

### Memory Model

WebAssembly memory is a contiguous, byte-addressable array that can be accessed via load and store operations. Memory is allocated in units called pages (typically 64KB each), as defined in WABT:

```mermaid
graph TD
    subgraph "WebAssembly Memory"
        Memory["Linear Memory"] --> Pages["Pages (64KB each)"]
        Pages --> Load["Load Operations (i32.load, i64.load, etc.)"]
        Pages --> Store["Store Operations (i32.store, i64.store, etc.)"]
    end
    
    subgraph "Memory Limits"
        Limits["Limits struct"] --> Initial["initial: minimum size"]
        Limits --> Maximum["max: maximum size (optional)"]
        Limits --> IsShared["is_shared: shared memory flag"]
        Limits --> Is64["is_64: 64-bit memory flag"]
    end
```

The default page size in WABT is defined as:

```
// 64k
#define WABT_DEFAULT_PAGE_SIZE 0x10000
```

Memory can be declared in WebAssembly modules with minimum and optional maximum sizes:

```
(memory 1)       ;; 1 page (64KB) minimum
(memory 1 2)     ;; 1 page minimum, 2 pages maximum
```

Sources: `include/wabt/common.h:47-48`, `test/dump/basic.txt:5-6`

### Tables

Tables store references (currently only function references) that can be accessed indirectly via indices. This enables dynamic dispatch similar to function pointers in C.

```mermaid
graph TD
    subgraph "WebAssembly Table"
        Table["Table"] --> Elements["Elements (References)"]
        Elements --> FuncRef["funcref: Function Reference"]
        Table --> TableOps["Table Operations"]
        TableOps --> CallIndirect["call_indirect: Call function by index"]
        TableOps --> TableGet["table.get: Get reference"]
        TableOps --> TableSet["table.set: Set reference"]
    end
    
    subgraph "Element Segments"
        ElemSegment["Element Segment"] --> TableIndex["table: Table index"]
        ElemSegment --> Offset["offset: Starting index"]
        ElemSegment --> FuncIndices["functions: Function indices"]
    end
```

Tables are declared and initialized with element segments:

```
(table 6 6 funcref)           ;; Table with 6 elements (min and max)
(elem (i32.const 0) 1 1)       ;; Initialize elements 0 and 1
(elem (i32.const 2) 0 0 1 2)   ;; Initialize elements 2, 3, 4, 5
```

Tables are accessed using the `call_indirect` instruction, which takes an index into the table and a function type:

```
(call_indirect (type $t) (i32.const 0))  ;; Call function at index 0
```

Sources: `test/dump/table.txt:4-12`, `test/dump/callindirect.txt:3-9`

## SIMD Support

WABT provides full support for WebAssembly's SIMD (Single Instruction, Multiple Data) extension, which enables data parallelism through vector operations.

### Vector Types

SIMD operations in WebAssembly use 128-bit vectors (v128) that can be interpreted in different ways:

```mermaid
graph TD
    subgraph "SIMD Vector Types"
        V128["v128 (128-bit vector)"] --> I8x16["i8x16: 16 lanes of 8-bit integers"]
        V128 --> I16x8["i16x8: 8 lanes of 16-bit integers"]
        V128 --> I32x4["i32x4: 4 lanes of 32-bit integers"]
        V128 --> I64x2["i64x2: 2 lanes of 64-bit integers"]
        V128 --> F32x4["f32x4: 4 lanes of 32-bit floats"]
        V128 --> F64x2["f64x2: 2 lanes of 64-bit doubles"]
    end
```

The v128 type is defined in WABT as:

```c
struct v128 {
  uint8_t v[16];  // 16 bytes = 128 bits
};
```

Sources: `include/wabt/common.h:106-159`

### SIMD Operations

WABT supports numerous SIMD operations across the different vector types:

| Category | Example Instructions | Description |
|----------|---------------------|-------------|
| Arithmetic | `i8x16.add`, `f32x4.mul` | Addition, subtraction, multiplication |
| Comparison | `i16x8.eq`, `f64x2.lt` | Equality, less than, greater than |
| Bitwise | `v128.and`, `v128.not` | Logical operations on vectors |
| Lane Access | `i8x16.extract_lane_s`, `f32x4.replace_lane` | Read or write individual lanes |
| Memory | `v128.load`, `v128.store` | Load/store entire vectors |
| Conversions | `i16x8.extend_low_i8x16_s`, `f32x4.convert_i32x4_s` | Convert between types |
| Shuffles | `i8x16.swizzle`, `i8x16.shuffle` | Rearrange lanes |

Example SIMD operation from the codebase:

```
(func (export "i32x4_add_0") (result v128)
  v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004
  v128.const i32x4 0x00000001 0x00000002 0x00000003 0x00000004
  i32x4.add)
```

This function adds two vectors element-wise, resulting in a new vector.

Sources: `test/dump/simd-binary.txt:16-20`, `test/dump/simd-lane.txt`, `test/dump/simd-unary.txt`

## Linking and Symbol Tables

WebAssembly modules can be linked together to form larger applications. WABT provides rich support for linking through relocations, symbol tables, and special sections.

### Symbol Tables

Symbol tables provide names for entities like functions, globals, memories, and tables:

```mermaid
graph LR
    subgraph "Symbol Table"
        Symbol["Symbol Entry"] --> SymType["Symbol Type"]
        Symbol --> SymFlags["Flags (binding, visibility)"]
        Symbol --> SymName["Name"]
        Symbol --> SymIndex["Index"]
        
        SymType --> FuncSym["Function"]
        SymType --> DataSym["Data"]
        SymType --> GlobalSym["Global"]
        SymType --> SectionSym["Section"]
        SymType --> TagSym["Tag"]
        SymType --> TableSym["Table"]
        
        SymFlags --> Binding["Binding (global, weak, local)"]
        SymFlags --> Visibility["Visibility (default, hidden)"]
        SymFlags --> Exported["Exported flag"]
        SymFlags --> Undefined["Undefined flag"]
    end
```

Example symbol table from the codebase:

```
- symbol table [count=6]
  - 0: F <env.b> func=0 [ undefined binding=global vis=default ]
  - 1: F <a> func=1 [ exported no_strip binding=global vis=hidden ]
  - 2: F <> func=2 [ binding=local vis=hidden ]
  - 3: F <b> func=3 [ binding=global vis=default ]
  - 4: T <env.timport> table=0 [ undefined binding=global vis=default ]
  - 5: T <t> table=1 [ binding=global vis=default ]
```

Sources: `test/dump/symbol-tables.txt:42-47`, `include/wabt/common.h:326-364`

### Relocations

Relocations specify places in the binary that need to be updated when linking:

```mermaid
graph TD
    subgraph "Relocation Types"
        Reloc["Relocation Entry"] --> Type["Type (what to patch)"]
        Reloc --> Offset["Offset (where to patch)"]
        Reloc --> Index["Index (symbol index)"]
        Reloc --> Addend["Addend (optional offset)"]
        
        Type --> FuncIndex["FuncIndexLEB: Function index"]
        Type --> TypeIndex["TypeIndexLEB: Type index"]
        Type --> TableIndex["TableIndexSLEB: Table index"]
        Type --> MemAddr["MemoryAddressLEB: Memory address"]
        Type --> GlobalIndex["GlobalIndexLEB: Global index"]
    end
```

Example relocations:

```
- relocations for section: 7 (Code) [5]
  - R_WASM_GLOBAL_INDEX_LEB offset=0x000004 symbol=4 <g>
  - R_WASM_FUNCTION_INDEX_LEB offset=0x00000a symbol=2 <f>
  - R_WASM_FUNCTION_INDEX_LEB offset=0x000010 symbol=0 <__extern.foo>
  - R_WASM_TYPE_INDEX_LEB offset=0x00001b type=2
  - R_WASM_TABLE_NUMBER_LEB offset=0x000020 symbol=3 <>
```

Sources: `test/dump/relocations.txt:67-72`, `include/wabt/common.h:269-301`

### Linking Section

The linking section is a custom section that contains metadata for linking, including:

1. **Segment info**: Alignment and flags for data segments
2. **Init functions**: Functions to call during module initialization
3. **Symbol table**: As described above
4. **Comdat info**: Identifies sections that should be included only once when linking

Example linking section from the codebase:

```
section("linking") {
  metadata_version[2]

  section(LINKING_SEGMENT_INFO) { ... }
  section(LINKING_INIT_FUNCTIONS) { ... }
  section(LINKING_SYMBOL_TABLE) { ... }
  section(LINKING_COMDAT_INFO) { ... }
}
```

Sources: `test/binary/linking-section.txt:50-131`, `include/wabt/common.h:312-317`

## WebAssembly Instruction Reference

WebAssembly has a rich instruction set, with several advanced features worth highlighting.

### Instruction Categories

```mermaid
graph TD
    subgraph "WebAssembly Instruction Categories"
        Instr["Instructions"] --> Control["Control Flow (block, loop, if)"]
        Instr --> Calls["Function Calls (call, call_indirect)"]
        Instr --> Param["Parametric (drop, select)"]
        Instr --> Vars["Variables (local.*, global.*)"]
        Instr --> Memory["Memory (*.load, *.store)"]
        Instr --> Numeric["Numeric (const, arithmetic, etc.)"]
        Instr --> SIMD["SIMD (vector operations)"]
        Instr --> Exception["Exception Handling (try, catch)"]
    end
```

Sources: `test/dump/basic.txt`, `test/dump/callindirect.txt`, `test/dump/extended-names.txt`

### Advanced Control Flow

WebAssembly supports structured control flow with blocks, loops, and conditionals:

```
(block $label    ;; A block with label $label
  ...
  (br $label)    ;; Branch to end of block
)

(loop $label     ;; A loop with label $label
  ...
  (br $label)    ;; Branch to beginning of loop
)

(if (result i32) ;; Conditional with result type
  (local.get 0)  ;; Condition
  (then          ;; True branch
    i32.const 1)
  (else          ;; False branch
    i32.const 0))
```

Type indices can be used in block types, and relocations can update these indices during linking:

```
- R_WASM_TYPE_INDEX_LEB offset=0x000006 type=1
```

Sources: `test/dump/relocations-block-types.txt:41-50`

### Exception Handling

WebAssembly supports exceptions through tags and try/catch blocks:

```
(tag $mytag1 (param i64))     ;; Exception tag with i64 parameter
(tag $mytag2 (param i32))     ;; Exception tag with i32 parameter

(func
  i32.const 0
  throw $mytag2               ;; Throw exception with tag $mytag2
  ...
)

(try
  (do ...)
  (catch $mytag2              ;; Catch exception with tag $mytag2
    ...))
```

Sources: `test/dump/extended-names.txt:9-15`

### Importing and Exporting

Modules can import from and export to the host environment:

```
(import "env" "func" (func (param i32) (result i32)))  ;; Import function
(import "env" "memory" (memory 1))                     ;; Import memory
(import "env" "table" (table 1 funcref))               ;; Import table

(export "func" (func $f))                              ;; Export function
(export "memory" (memory 0))                           ;; Export memory
(export "table" (table 0))                             ;; Export table
```

Sources: `test/dump/import.txt:4-9`, `test/dump/func-exported.txt:3-5`

### Multi-value Results

WebAssembly supports functions and blocks that return multiple values:

```
(func $multivalue_block (param i32) (result i32 i32)
  (if (result i32 i32)
      (local.get 0)
      (then
          i32.const 0
          i32.const 1)
      (else
          i32.const 2
          i32.const 3)))
```

Sources: `test/dump/relocations-block-types.txt:5-13`

## Summary

This page covered advanced WebAssembly features supported by WABT. Understanding these topics is crucial for developers working with complex WebAssembly applications, especially those that require performance optimization, module linking, or interaction with host environments.

For more information on specific components, refer to the [Core System Architecture](#2), [Command-Line Tools](#3), and other sections of this documentation.

Sources: `include/wabt/common.h`, `test/dump/`, `test/binary/`

---

