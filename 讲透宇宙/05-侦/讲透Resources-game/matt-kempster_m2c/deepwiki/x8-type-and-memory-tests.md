<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Type and Memory Tests · fetched 2026-11-16 -->

# Type and Memory Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/array-access/irix-g.s](tests/end_to_end/array-access/irix-g.s)
- [tests/end_to_end/array-access/irix-o2.s](tests/end_to_end/array-access/irix-o2.s)
- [tests/end_to_end/array-access/orig.c](tests/end_to_end/array-access/orig.c)
- [tests/end_to_end/arrays/irix-g-out.c](tests/end_to_end/arrays/irix-g-out.c)
- [tests/end_to_end/arrays/irix-o2-out.c](tests/end_to_end/arrays/irix-o2-out.c)
- [tests/end_to_end/complicated_context/irix-o2-typemap-out.c](tests/end_to_end/complicated_context/irix-o2-typemap-out.c)
- [tests/end_to_end/complicated_context/orig.c](tests/end_to_end/complicated_context/orig.c)
- [tests/end_to_end/function-pointer/irix-g-out.c](tests/end_to_end/function-pointer/irix-g-out.c)
- [tests/end_to_end/large-struct-offset/irix-g-out.c](tests/end_to_end/large-struct-offset/irix-g-out.c)
- [tests/end_to_end/large-struct-offset/irix-o2-out.c](tests/end_to_end/large-struct-offset/irix-o2-out.c)
- [tests/end_to_end/load-types/irix-g-out.c](tests/end_to_end/load-types/irix-g-out.c)
- [tests/end_to_end/load-types/irix-o2-out.c](tests/end_to_end/load-types/irix-o2-out.c)
- [tests/end_to_end/lwl/irix-g-out.c](tests/end_to_end/lwl/irix-g-out.c)
- [tests/end_to_end/lwl/irix-o2-out.c](tests/end_to_end/lwl/irix-o2-out.c)
- [tests/end_to_end/premature_returns_none/irix-g-out.c](tests/end_to_end/premature_returns_none/irix-g-out.c)

</details>



## Purpose and Scope

This page documents the end-to-end tests that validate m2c's handling of type casting, struct field access, array operations, and memory alignment. These tests ensure that the decompiler correctly infers types from assembly, respects memory layouts, and generates properly typed C code.

For information about control flow tests (loops, switches, conditionals), see [5.2.1](#5.2.1). For floating-point specific tests, see [5.2.3](#5.2.3). For arithmetic and bitwise operation tests, see [5.2.4](#5.2.4).

## Overview of Type and Memory Testing

Type and memory tests validate m2c's ability to:
- Parse complex C type definitions from context files
- Infer struct field accesses from assembly offsets
- Handle aligned and unaligned memory operations
- Correctly represent array indexing patterns
- Preserve type information through pointer arithmetic
- Generate proper cast expressions

```mermaid
graph TB
    subgraph "Test Categories"
        TypeParsing["Complex Type Parsing<br/>complicated_context/"]
        MemAccess["Memory Access<br/>lwl/, load-types/"]
        ArrayOps["Array Operations<br/>arrays/, array-access/"]
        LargeOffsets["Large Offsets<br/>large-struct-offset/"]
        FuncPtrs["Function Pointers<br/>function-pointer/"]
    end
    
    subgraph "Validation Targets"
        TypeInference["Type Inference<br/>c_types.py + types.py"]
        StructAccess["Struct Field Resolution<br/>Type.get_field()"]
        MemoryOps["Memory Operation Types<br/>translate.py"]
        ArrayIndex["Array Indexing<br/>Expression evaluation"]
    end
    
    TypeParsing --> TypeInference
    TypeParsing --> StructAccess
    MemAccess --> MemoryOps
    MemAccess --> TypeInference
    ArrayOps --> ArrayIndex
    ArrayOps --> StructAccess
    LargeOffsets --> StructAccess
    FuncPtrs --> TypeInference
    
    style TypeParsing fill:#f9f9f9
    style MemAccess fill:#f9f9f9
    style ArrayOps fill:#f9f9f9
```

**Sources:** [tests/end_to_end/complicated_context/](), [tests/end_to_end/lwl/](), [tests/end_to_end/arrays/](), [tests/end_to_end/load-types/]()

## Complex Type Parsing Tests

The `complicated_context` test validates m2c's ability to parse and represent complex C type definitions from context files. This test exercises the `build_typemap()` function in `c_types.py` and validates the internal type representation in `types.py`.

### Type Categories Tested

| Category | Examples | Test File Location |
|----------|----------|-------------------|
| Basic types | `int`, `float`, `long long` | [tests/end_to_end/complicated_context/orig.c:1-2]() |
| Typedefs | `typedef int Int;` | [tests/end_to_end/complicated_context/orig.c:13-14]() |
| Structs | Nested, anonymous, forward declarations | [tests/end_to_end/complicated_context/orig.c:33-107]() |
| Unions | Named and anonymous | [tests/end_to_end/complicated_context/orig.c:8-11,49-52]() |
| Enums | Named and anonymous | [tests/end_to_end/complicated_context/orig.c:16-23,40-42]() |
| Bitfields | Various bit widths | [tests/end_to_end/complicated_context/orig.c:25-31]() |
| Arrays | Multi-dimensional, with arithmetic | [tests/end_to_end/complicated_context/orig.c:56-106]() |
| Function pointers | Parameter and return types | [tests/end_to_end/complicated_context/orig.c:6,119]() |

### Array Size Arithmetic Validation

The `complicated_context` test includes extensive validation of constant expression evaluation in array sizes, testing operators like:
- Arithmetic: `+`, `-`, `*`, `/`, `%`
- Bitwise: `<<`, `>>`, `&`, `|`, `^`, `~`
- Logical: `&&`, `||`, `!`
- Comparison: `<`, `>`, `<=`, `>=`, `==`, `!=`
- Ternary: `condition ? true_val : false_val`
- Special: `sizeof`, `_Alignof`, casts

```mermaid
graph LR
    subgraph "Array Size Expressions"
        ArithExpr["char array_arithmetic_10[16 + 5 / 2]"]
        BitwiseExpr["char array_arithmetic_30[16 + (5 ^ 3)]"]
        LogicalExpr["char array_arithmetic_20[16 + (1 && 1)]"]
        SizeofExpr["char array_arithmetic_36[16 + sizeof(s32)]"]
    end
    
    subgraph "pycparser Processing"
        ParseAST["Parse C AST"]
        EvalExpr["Evaluate constant expr"]
        ComputeSize["Compute array size"]
    end
    
    ArithExpr --> ParseAST
    BitwiseExpr --> ParseAST
    LogicalExpr --> ParseAST
    SizeofExpr --> ParseAST
    ParseAST --> EvalExpr
    EvalExpr --> ComputeSize
    
    subgraph "Expected Output"
        Out1["0x77: size 18"]
        Out2["0x1d3: size 22"]
        Out3["0x128: size 17"]
        Out4["0x247: size 20"]
    end
    
    ComputeSize --> Out1
    ComputeSize --> Out2
    ComputeSize --> Out3
    ComputeSize --> Out4
```

**Sources:** [tests/end_to_end/complicated_context/orig.c:56-96](), [tests/end_to_end/complicated_context/irix-o2-typemap-out.c:30-69]()

### Struct Layout Validation

The test validates that m2c correctly computes struct layouts including:
- Field alignment requirements
- Anonymous struct/union members
- Nested struct arrays
- Bitfield packing

Example from the expected output showing field offsets:

```
SomeStruct: size 0x330, align 8
  0x0: int_field (Int)
  0x4: float_field (float)
  0x8: pointer_field (void *)
  0x10: data_field (union SomeUnion)
  0x18: enum_field (enum SomeEnum)
  ...
  0x2e5: char_array (char [2])
  0x2e8: int_array (int [2])
  0x2f0: sub_array (struct {...} [2])
  0x310: multidim_array (int [2][3])
```

**Sources:** [tests/end_to_end/complicated_context/irix-o2-typemap-out.c:18-83]()

## Unaligned Memory Access Tests

The `lwl` test validates m2c's handling of unaligned memory operations, which occur when MIPS `lwl`/`lwr` instructions (load word left/right) or similar unaligned access patterns are used.

### Unaligned Access Patterns

```mermaid
graph TB
    subgraph "Assembly Patterns"
        LWL["lwl instruction<br/>Load partial word"]
        LWR["lwr instruction<br/>Load remaining bytes"]
        Combined["Combined lwl+lwr<br/>Full unaligned load"]
    end
    
    subgraph "Decompiled Output"
        UnalignedCast["(unaligned s32) expr"]
        PartialCast["(first N bytes) expr"]
        RegularCast["(s32) expr"]
    end
    
    subgraph "Type System"
        UnalignedType["Type with<br/>unaligned flag"]
        PartialType["Type with<br/>partial_bytes count"]
    end
    
    LWL --> PartialCast
    LWR --> RegularCast
    Combined --> UnalignedCast
    
    UnalignedCast --> UnalignedType
    PartialCast --> PartialType
```

**Sources:** [tests/end_to_end/lwl/irix-g-out.c:13-19](), [tests/end_to_end/lwl/irix-o2-out.c:13-19]()

### Test Case Examples

The test demonstrates three types of unaligned operations:

1. **Partial byte copy**: `sp18.unk4 = (first 3 bytes) D_400150.unk4;`
   - Only 3 bytes are copied instead of full word
   - Generated from `lwl` without corresponding `lwr`

2. **Unaligned load/store**: `D_410161 = (unaligned s32) D_410169;`
   - Full 4-byte value but from unaligned address
   - Generated from `lwl`+`lwr` combination

3. **Unaligned struct field access**: `D_410170.unk0 = (unaligned s32) D_410160.unk0;`
   - Struct field accessed without proper alignment
   - Indicates struct itself may be misaligned or packed

**Sources:** [tests/end_to_end/lwl/irix-g-out.c:10-20]()

## Load Type Tests

The `load-types` test validates that m2c correctly preserves type information when loading values of different sizes and signedness from memory.

### Type-Preserving Loads

| Load Size | Signed Type | Unsigned Type | Expected Cast |
|-----------|-------------|---------------|---------------|
| 1 byte | `s8` | `u8` | `(s32)` or `(u32)` |
| 2 bytes | `s16` | `u16` | `(s32)` or `(u32)` |
| 4 bytes | `s32` | `u32` | No cast needed |

```mermaid
graph LR
    subgraph "Source Variables"
        D_410110["D_410110 (s8)"]
        D_410111["D_410111 (u8)"]
        D_410112["D_410112 (s16)"]
        D_410114["D_410114 (u16)"]
        D_410118["D_410118 (s32)"]
    end
    
    subgraph "Load Instructions"
        LB["lb (load byte)"]
        LBU["lbu (load byte unsigned)"]
        LH["lh (load halfword)"]
        LHU["lhu (load halfword unsigned)"]
        LW["lw (load word)"]
    end
    
    subgraph "Target Fields"
        Target["D_410120.unk0-14<br/>(s32 fields)"]
    end
    
    D_410110 --> LB
    D_410111 --> LBU
    D_410112 --> LH
    D_410114 --> LHU
    D_410118 --> LW
    
    LB --> Target
    LBU --> Target
    LH --> Target
    LHU --> Target
    LW --> Target
```

The test ensures that signed loads use sign extension (generated as `(s32) source`) while unsigned loads use zero extension.

**Sources:** [tests/end_to_end/load-types/irix-o2-out.c:9-16](), [tests/end_to_end/load-types/irix-g-out.c:9-16]()

## Array Access Tests

The `arrays` and `array-access` tests validate m2c's ability to recognize and decompile various array access patterns, including pointer arithmetic, multidimensional arrays, and array-of-structs access.

### Array Access Pattern Recognition

```mermaid
graph TB
    subgraph "Assembly Patterns"
        ScaleIndex["Scaled index<br/>sll + addu"]
        DirectOffset["Direct offset<br/>constant + base"]
        ComplexCalc["Complex calculation<br/>multiple operations"]
    end
    
    subgraph "Decompiled Forms"
        ArraySub["array[index]"]
        StructArray["array[index].field"]
        MultiDim["array[i][j]"]
        PtrArith["*(ptr + offset)"]
        Ampersand["&array[index]"]
    end
    
    subgraph "Type Information"
        ElemType["Element type"]
        ElemSize["Element size"]
        FieldOffset["Field offset"]
    end
    
    ScaleIndex --> ArraySub
    ScaleIndex --> StructArray
    DirectOffset --> ArraySub
    ComplexCalc --> MultiDim
    
    ArraySub --> ElemType
    StructArray --> FieldOffset
    MultiDim --> ElemSize
    
    style ArraySub fill:#f9f9f9
    style StructArray fill:#f9f9f9
    style MultiDim fill:#f9f9f9
```

**Sources:** [tests/end_to_end/array-access/orig.c:14-22](), [tests/end_to_end/array-access/irix-g.s:6-38]()

### Test Cases

The `array-access` test validates:

1. **Simple array access**: `a->array[b]`
   - Assembly: `sll $t6, $a1, 2` (scale by 4 for int*)
   - Assembly: `addu $t7, $a0, $t6` (add to base)
   - Assembly: `lw $t8, 4($t7)` (load with offset)

2. **Array element address**: `&a->array[b]`
   - Similar scaling but final value is address, not contents
   - Decompiled as `addiu` result without dereference

3. **Struct array field access**: `a->array2[b].x`
   - Assembly: `sll $t5, $a1, 3` (scale by 8 for struct size)
   - Assembly: `lw $t4, 0x30($t3)` (add field offset)

4. **Multi-level array indexing**: `a[b].y`
   - Assembly: `sll $t8, $a1, 7` (scale by 128 for full struct)
   - Assembly: `lw $t0, 0x7c($t9)` (access field y)

5. **Constant array access**: `a->array2[3].x`
   - Compiler optimizes to direct offset: `lw $t1, 0x48($a0)`
   - m2c preserves the optimization

**Sources:** [tests/end_to_end/array-access/orig.c:14-22](), [tests/end_to_end/array-access/irix-o2.s:6-28]()

## Large Struct Offset Tests

The `large-struct-offset` test validates that m2c correctly handles struct field accesses with very large offsets (greater than 16-bit immediate range).

### Large Offset Handling

When struct offsets exceed 16-bit signed immediate values (~32KB), MIPS compilers use `lui`/`ori` or `addiu` chains to build the offset:

```mermaid
graph LR
    subgraph "Assembly Pattern"
        LUI["lui $at, hi(offset)"]
        ADDU["addu $at, $at, base"]
        LW["lw reg, lo(offset)($at)"]
    end
    
    subgraph "Type System"
        FieldLookup["Type.get_field(0x12348)"]
        FieldPath["Return field path"]
    end
    
    subgraph "Decompiled Output"
        FieldAccess["arg0->unk12348"]
        PtrArith["arg0 + 0x12348"]
    end
    
    LUI --> ADDU
    ADDU --> LW
    LW --> FieldLookup
    FieldLookup --> FieldPath
    FieldPath --> FieldAccess
    FieldPath --> PtrArith
```

The test ensures that:
- Offsets like `0x12348` (74568 bytes) are correctly computed
- Field access is generated as `arg0->unk12348` when no context is available
- Pointer arithmetic `arg0 + 0x12348` is correctly represented

**Sources:** [tests/end_to_end/large-struct-offset/irix-g-out.c:3-6](), [tests/end_to_end/large-struct-offset/irix-o2-out.c:3-6]()

## Function Pointer Tests

The `function-pointer` test validates m2c's ability to infer and preserve function pointer types.

```mermaid
graph TB
    subgraph "Assembly Pattern"
        LoadFunc["Load function address"]
        CallIndirect["jalr (indirect call)"]
        SaveRA["Save/restore $ra"]
    end
    
    subgraph "Type Inference"
        InferSig["Infer function signature<br/>from arguments/return"]
        CreateType["Create function pointer type"]
    end
    
    subgraph "Decompiled Form"
        FuncPtr["s32 (*arg0)(s32)"]
        Call["arg0(arg1)"]
    end
    
    CallIndirect --> InferSig
    LoadFunc --> InferSig
    InferSig --> CreateType
    CreateType --> FuncPtr
    FuncPtr --> Call
```

The test validates that:
- Function pointer parameters are correctly typed: `s32 (*arg0)(s32)`
- Indirect calls through function pointers are decompiled: `arg0(arg1)`
- Return types are preserved: `return arg0(arg1) + 1;`

**Sources:** [tests/end_to_end/function-pointer/irix-g-out.c:1-3]()

## Test Structure and Validation

### Test File Organization

Each type/memory test typically consists of:

| File Type | Purpose | Example |
|-----------|---------|---------|
| `orig.c` | Original C source with type definitions | [tests/end_to_end/complicated_context/orig.c]() |
| `*.s` | Assembly generated by target compiler | [tests/end_to_end/array-access/irix-g.s]() |
| `*-out.c` | Expected decompiled output | [tests/end_to_end/lwl/irix-o2-out.c]() |
| `*-typemap-out.c` | Expected type map dump (if applicable) | [tests/end_to_end/complicated_context/irix-o2-typemap-out.c]() |

### Validation Points

Type and memory tests validate:

1. **Type parsing accuracy**: All type definitions from context files are correctly parsed and stored in the `TypeMap`

2. **Struct field resolution**: Given an offset, `Type.get_field()` returns the correct field path

3. **Type casting preservation**: Necessary casts (sign extension, alignment, partial access) are included in output

4. **Array indexing patterns**: Various array access patterns are recognized and decompiled to idiomatic C

5. **Memory alignment**: Unaligned access is explicitly marked with casts like `(unaligned s32)`

6. **Pointer arithmetic**: Offset calculations are converted to proper array subscripts or pointer arithmetic

7. **Function pointer types**: Indirect calls preserve parameter and return types

**Sources:** [tests/end_to_end/complicated_context/](), [tests/end_to_end/lwl/](), [tests/end_to_end/array-access/]()

## Key Implementation Details

### Type System Components

The type and memory tests exercise these key components:

| Component | File | Responsibility |
|-----------|------|----------------|
| `build_typemap()` | [m2c/c_types.py]() | Parse C headers, build `TypeMap` |
| `TypePool` | [m2c/types.py]() | Manage struct definitions |
| `Type.get_field()` | [m2c/types.py]() | Resolve offset to field path |
| `Type.unify()` | [m2c/types.py]() | Type unification algorithm |
| `handle_load()` | [m2c/translate.py]() | Generate typed load expressions |
| `handle_store()` | [m2c/translate.py]() | Generate typed store expressions |

### Type Inference Flow

```mermaid
graph TD
    ParseContext["Parse context.c<br/>build_typemap()"]
    ParseAsm["Parse assembly<br/>Instructions"]
    CreateGraph["Build flow graph<br/>Basic blocks"]
    
    InitTypes["Initialize types<br/>Registers, stack"]
    TranslateInstr["Translate instructions<br/>to IR"]
    InferTypes["Infer types<br/>Type.unify()"]
    
    ResolveFields["Resolve field accesses<br/>Type.get_field()"]
    GenCode["Generate C code<br/>with casts"]
    
    ParseContext --> InitTypes
    ParseAsm --> CreateGraph
    CreateGraph --> InitTypes
    InitTypes --> TranslateInstr
    TranslateInstr --> InferTypes
    InferTypes --> ResolveFields
    ResolveFields --> GenCode
    
    style ParseContext fill:#f9f9f9
    style InferTypes fill:#f9f9f9
    style ResolveFields fill:#f9f9f9
```

**Sources:** [m2c/c_types.py](), [m2c/types.py](), [m2c/translate.py]()

---

