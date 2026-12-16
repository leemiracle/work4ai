<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page C Backend · fetched 2026-11-17 -->

# C Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/zig/AstGen.zig](lib/std/zig/AstGen.zig)
- [lib/std/zig/AstRlAnnotate.zig](lib/std/zig/AstRlAnnotate.zig)
- [lib/std/zig/BuiltinFn.zig](lib/std/zig/BuiltinFn.zig)
- [lib/std/zig/Zir.zig](lib/std/zig/Zir.zig)
- [src/Air.zig](src/Air.zig)
- [src/Compilation.zig](src/Compilation.zig)
- [src/InternPool.zig](src/InternPool.zig)
- [src/Sema.zig](src/Sema.zig)
- [src/Type.zig](src/Type.zig)
- [src/Value.zig](src/Value.zig)
- [src/Zcu.zig](src/Zcu.zig)
- [src/Zcu/PerThread.zig](src/Zcu/PerThread.zig)
- [src/codegen.zig](src/codegen.zig)
- [src/codegen/c.zig](src/codegen/c.zig)
- [src/codegen/c/Type.zig](src/codegen/c/Type.zig)
- [src/codegen/llvm.zig](src/codegen/llvm.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)
- [src/print_value.zig](src/print_value.zig)
- [src/print_zir.zig](src/print_zir.zig)
- [src/register_manager.zig](src/register_manager.zig)
- [test/behavior.zig](test/behavior.zig)
- [test/behavior/x86_64.zig](test/behavior/x86_64.zig)
- [test/behavior/x86_64/build.zig](test/behavior/x86_64/build.zig)
- [test/behavior/x86_64/math.zig](test/behavior/x86_64/math.zig)

</details>



## Purpose and Scope

The C Backend transforms Zig's AIR (Analyzed Intermediate Representation) into C source code. Unlike native backends that emit machine code directly, the C backend generates human-readable C99 code that can be compiled with any standard C compiler (gcc, clang, MSVC, etc.). This provides maximum portability, enabling Zig to target any platform with a C compiler, at the cost of some optimization opportunities.

The C backend is selected via the `-ofmt=c` flag or when targeting platforms without a native backend. The generated C code is then compiled by `link.File.C` using the host system's C compiler to produce the final binary or object file.

For information about other backends, see page 2.6.1 (LLVM Backend) and 2.6.2 (Self-Hosted Backends). For the linking phase, see page 2.7.

Sources: [src/codegen/c.zig:1-76](), [src/codegen.zig:136-167]()

## Architecture Overview

The C backend converts AIR instructions into C source code through a multi-stage process. The entry point is `codegen.generateFunction` (in [src/codegen.zig:136-167]()), which dispatches to the C backend's `generate` function. The output is stored in a `Mir` struct containing C code strings rather than machine instructions.

```mermaid
graph TB
    AIR["AIR<br/>Typed Instructions"]
    
    GenFunc["codegen.generateFunction()<br/>src/codegen.zig"]
    
    Legalize["legalizeFeatures()<br/>src/codegen/c.zig:26-43<br/>Expands packed structs,<br/>safe ops, etc"]
    
    CBackend["C Backend generate()<br/>Internal to codegen/c.zig"]
    
    Mir["codegen.c.Mir<br/>code_header: []u8<br/>code: []u8<br/>fwd_decl: []u8<br/>ctype_pool<br/>lazy_fns"]
    
    LinkC["link.File.C<br/>Assembles full .c file"]
    
    CCompiler["System C Compiler<br/>gcc/clang/msvc/etc"]
    
    Output["Object file or Binary"]

    AIR --> GenFunc
    GenFunc --> Legalize
    GenFunc --> CBackend
    CBackend --> Mir
    Mir --> LinkC
    LinkC --> CCompiler
    CCompiler --> Output
```

**C Backend Flow**: The backend operates in stages, with `legalizeFeatures` determining which AIR operations need expansion, and `generate` producing C code stored in `Mir`.

Key differences from native backends:
- **MIR is C code strings**, not machine instructions
- **No direct assembly output** - always goes through a C compiler
- **Requires legalization** of operations C cannot directly express (packed structs, safe arithmetic)
- **UAVs tracked separately** - unnamed aggregate values need global declarations

Sources: [src/codegen.zig:136-167](), [src/codegen/c.zig:26-76]()

## MIR Structure

The C backend's MIR (Machine Intermediate Representation) is fundamentally different from native backends. Instead of machine instructions, it contains generated C source code strings.

```mermaid
graph LR
    Mir["codegen/c.zig::Mir"]
    UAVs["uavs<br/>AutoArrayHashMap"]
    CodeHeader["code_header: []u8<br/>Function Header Code"]
    Code["code: []u8<br/>Function Body Code"]
    FwdDecl["fwd_decl: []u8<br/>Forward Declarations"]
    CTypePool["ctype_pool<br/>CType.Pool"]
    LazyFns["lazy_fns<br/>LazyFnMap"]

    Mir --> UAVs
    Mir --> CodeHeader
    Mir --> Code
    Mir --> FwdDecl
    Mir --> CTypePool
    Mir --> LazyFns

    UAVs -.contains.-> UAVEntry["InternPool.Index → Alignment"]
    LazyFns -.contains.-> LazyFnEntry["LazyFnKey → LazyFnValue"]
```

**Mir Structure**: The C backend's MIR is a collection of C code strings and metadata rather than machine instructions.

Sources: [src/codegen/c.zig:46-74]()

### Key Components

| Field | Type | Purpose |
|-------|------|---------|
| `uavs` | `AutoArrayHashMap` | Tracks unnamed aggregate values (UAVs) used in the function with their alignments |
| `code_header` | `[]u8` | C code for function header (variable declarations, etc.) |
| `code` | `[]u8` | C code for function body |
| `fwd_decl` | `[]u8` | Forward declarations needed for this function |
| `ctype_pool` | `CType.Pool` | String pool for C type names |
| `lazy_fns` | `LazyFnMap` | Maps lazy function keys to generated function names |

Sources: [src/codegen/c.zig:52-74]()

## Type System (CType)

The C backend maintains its own type representation (`CType`) to map Zig types to C types. This system handles the impedance mismatch between Zig's rich type system and C's more limited types.

```mermaid
graph TB
    CType["codegen/c/Type.zig::CType"]
    Index["index: CType.Index"]
    
    Primitives["Primitive Types"]
    Void["void"]
    Bool["bool / _Bool"]
    Int8["int8_t / uint8_t"]
    Int16["int16_t / uint16_t"]
    Int32["int32_t / uint32_t"]
    Int64["int64_t / uint64_t"]
    Int128["zig_i128 / zig_u128"]
    Float["float / double"]
    CustomFloat["zig_f16 / zig_f80 / zig_f128"]
    
    Pool["CType.Pool<br/>Complex Types"]
    Array["Array"]
    Pointer["Pointer"]
    Struct["Struct"]
    Union["Union"]
    Function["Function"]
    
    CType --> Index
    Index --> Primitives
    Index --> Pool
    
    Primitives --> Void
    Primitives --> Bool
    Primitives --> Int8
    Primitives --> Int16
    Primitives --> Int32
    Primitives --> Int64
    Primitives --> Int128
    Primitives --> Float
    Primitives --> CustomFloat
    
    Pool --> Array
    Pool --> Pointer
    Pool --> Struct
    Pool --> Union
    Pool --> Function
```

**CType Representation**: The C backend maps Zig types to C types using an index-based system with primitive types and a pool for complex types.

Sources: [src/codegen/c/Type.zig:1-127]()

### CType Index System

The `CType.Index` enum provides direct access to common primitive types:

```
// Primitive type indices (direct mapping)
.void, .bool, ._Bool
.int8_t, .uint8_t, .int16_t, .uint16_t
.int32_t, .uint32_t, .int64_t, .uint64_t
.zig_i128, .zig_u128
.intptr_t, .uintptr_t
.zig_f16, .zig_f32, .zig_f64, .zig_f80, .zig_f128

// Complex types are stored in CType.Pool
// and accessed via indices >= first_pool_index
```

Sources: [src/codegen/c/Type.zig:1-45]()

### Type Mapping Examples

| Zig Type | C Type | Notes |
|----------|--------|-------|
| `void` | `void` | Direct mapping |
| `bool` | `bool` or `_Bool` | Depends on C standard |
| `i8` | `int8_t` | From `<stdint.h>` |
| `u64` | `uint64_t` | From `<stdint.h>` |
| `i128` | `zig_i128` | Custom typedef |
| `f16` | `zig_f16` | Custom implementation |
| `usize` | `uintptr_t` | Platform-dependent |
| `[N]T` | C array | Via pool |
| `*T` | `T*` | Via pool |

Sources: [src/codegen/c/Type.zig:3-45]()

## Value Representation (CValue)

The `CValue` union represents different ways values can be expressed in generated C code. This abstraction allows the backend to handle various scenarios like locals, constants, and argument references uniformly.

```mermaid
graph TB
    CValue["codegen/c.zig::CValue"]
    
    None["none<br/>No value"]
    NewLocal["new_local<br/>LocalIndex"]
    Local["local<br/>LocalIndex"]
    LocalRef["local_ref<br/>LocalIndex"]
    Constant["constant<br/>Value"]
    Arg["arg<br/>usize"]
    ArgArray["arg_array<br/>usize"]
    Field["field<br/>usize"]
    Nav["nav<br/>Nav.Index"]
    NavRef["nav_ref<br/>Nav.Index"]
    Undef["undef<br/>Type"]
    Identifier["identifier<br/>[]const u8"]
    PayloadId["payload_identifier<br/>[]const u8"]
    CtypePoolString["ctype_pool_string<br/>CType.Pool.String"]
    
    CValue --> None
    CValue --> NewLocal
    CValue --> Local
    CValue --> LocalRef
    CValue --> Constant
    CValue --> Arg
    CValue --> ArgArray
    CValue --> Field
    CValue --> Nav
    CValue --> NavRef
    CValue --> Undef
    CValue --> Identifier
    CValue --> PayloadId
    CValue --> CtypePoolString
```

**CValue Variants**: Different ways to represent values in generated C code, from simple locals to complex identifiers.

Sources: [src/codegen/c.zig:80-159]()

### CValue Variants

| Variant | Description | Example in C Code |
|---------|-------------|-------------------|
| `none` | No value (unreachable) | N/A |
| `new_local` / `local` | Reference to a local variable | `t0`, `t1` |
| `local_ref` | Address of a local | `&t0` |
| `constant` | Compile-time constant | `42`, `3.14` |
| `arg` | Function parameter | `a0`, `a1` |
| `arg_array` | Array field of parameter | `a0.array` |
| `nav` | Named value (by value) | `my_global` |
| `nav_ref` | Named value (by reference) | `&my_global` |
| `undef` | Undefined value | `0xaa` pattern |
| `identifier` | Raw identifier | Custom names |
| `ctype_pool_string` | Pooled string identifier | Mangled names |

Sources: [src/codegen/c.zig:80-159]()

## Internal Code Generation State

The C backend maintains several data structures during code generation to track the mapping from AIR to C code. These are internal implementation details not exposed in the `Mir` output.

```mermaid
graph TB
    Internal["Internal Generation State<br/>(Not in final Mir)"]
    
    ValueMap["value_map<br/>Air.Inst.Ref → CValue<br/>Tracks how to reference values"]
    
    Locals["locals tracking<br/>Allocated C local variables<br/>e.g. t0, t1, t2"]
    
    FreeLocalsMap["free_locals_map<br/>Pools of reusable locals<br/>by type"]
    
    Writers["Code Writers<br/>Accumulate C code strings"]
    
    CodeHeader["code_header writer<br/>Variable declarations"]
    
    Code["code writer<br/>Function body"]
    
    FwdDecl["fwd_decl writer<br/>Forward declarations"]
    
    Internal --> ValueMap
    Internal --> Locals
    Internal --> FreeLocalsMap
    Internal --> Writers
    
    Writers --> CodeHeader
    Writers --> Code
    Writers --> FwdDecl
    
    Output["Final Mir<br/>Contains only strings<br/>+ UAVs + lazy_fns"]
    
    Writers --> Output
```

**Internal State**: During generation, the backend maintains mapping tables and code writers. Only the final strings and metadata appear in `Mir`.

These internal structures enable:
- **Value Resolution**: `value_map` tracks how each AIR instruction result can be referenced in C code (as a local, constant, argument, etc.)
- **Local Reuse**: `free_locals_map` allows reusing C local variables when their liveness ends, reducing the number of locals in generated code
- **Incremental Building**: Separate writers for different sections allow code to be accumulated and later assembled in the correct order

The `CValue` union (described in the next section) is the key type used in `value_map` to represent different ways of referencing values in C.

Sources: [src/codegen/c.zig:80-159]()

### Code Generation Process

The C backend processes AIR instructions sequentially to build up C code strings. The process involves:

1. **Initialization**: Set up code writers and value mapping
2. **Instruction Processing**: Walk AIR instructions in order
3. **Value Resolution**: Map AIR references to C expressions (`CValue`)
4. **Code Emission**: Write C statements to code buffers
5. **Local Management**: Allocate and free C local variables based on liveness

```mermaid
sequenceDiagram
    participant CG as "codegen.zig"
    participant Gen as "generate() in c.zig"
    participant State as "Internal State"
    participant Writer as "Code Writers"
    
    CG->>Gen: Call with AIR + Liveness
    Gen->>State: Initialize value_map<br/>Initialize locals tracking
    
    loop Each AIR Instruction
        State->>State: resolveInst() operands<br/>to CValue
        State->>Writer: Write C statement<br/>to code buffer
        State->>State: Update value_map<br/>with result CValue
        
        opt Liveness ends
            State->>State: Free local variables<br/>for reuse
        end
    end
    
    State->>Writer: Emit local declarations<br/>to code_header
    Gen->>CG: Return Mir with<br/>all code strings
```

**Sequential Processing**: The backend walks AIR instructions linearly, accumulating C code in string buffers.

Key data structures during generation:
- `value_map`: Maps `Air.Inst.Ref` to `CValue` to track how to reference each AIR value
- `locals`: Tracks allocated C local variables (e.g., `t0`, `t1`)
- `free_locals_map`: Maintains pools of reusable locals by type
- Code writers: Separate buffers for headers, body, and forward declarations

Sources: [src/codegen.zig:136-167](), [src/codegen/c.zig:52-74]()

### Local Variable Management

The C backend implements a sophisticated local variable allocation strategy:

1. **Allocation**: `allocLocal()` and `allocAlignedLocal()` allocate new locals or reuse freed ones
2. **Freeing**: Locals are freed based on liveness analysis
3. **Reuse**: `free_locals_map` tracks available locals by type for reuse
4. **Persistent**: Some locals in `allocs` are never freed (e.g., result pointers)

```
Example local reuse:
  t0 allocated for i32      # First use
  ... use t0 ...
  t0 freed                  # Liveness ends
  t0 allocated for i32      # Reused for same type
```

Sources: [src/codegen/c.zig:484-520]()

## Code Generation Strategies

### Legalization

The C backend requires certain AIR features to be expanded into simpler forms since C lacks direct equivalents:

```c
// legalized features from legalizeFeatures()
.expand_intcast_safe           // Safe int casts with overflow checks
.expand_int_from_float_safe    // Float to int with range checks  
.expand_add_safe               // Addition with overflow checks
.expand_sub_safe               // Subtraction with overflow checks
.expand_mul_safe               // Multiplication with overflow checks
.expand_packed_load            // Packed struct loads
.expand_packed_store           // Packed struct stores
.expand_packed_struct_field_val // Packed struct field access
.expand_packed_aggregate_init  // Packed aggregate initialization
```

These expansions transform complex operations into sequences of simpler operations that C can express.

Sources: [src/codegen/c.zig:26-43]()

### Assignment Strategies

The C backend uses an `Assignment` helper to handle complex C type rules:

```mermaid
graph LR
    Assignment["Assignment"]
    
    Simple["Simple:<br/>lhs = rhs;"]
    Memcpy["memcpy:<br/>memcpy(&lhs, &rhs, size);"]
    Aggregate["Aggregate:<br/>lhs = (Type)rhs;"]
    
    Assignment --> Simple
    Assignment --> Memcpy  
    Assignment --> Aggregate
    
    Simple -.for.-> Primitives["Primitives"]
    Memcpy -.for.-> LargeStruct["Large Structs"]
    Aggregate -.for.-> Arrays["Arrays/Unions"]
```

**Assignment Strategies**: Different C assignment approaches based on type complexity.

Sources: [src/codegen/c.zig:672-687]()

## Object and DeclGen

The `Object` struct represents the overall compilation unit being generated, while `DeclGen` handles declaration-level code generation.

```mermaid
graph TB
    Object["codegen/c.zig::Object"]
    DG["DeclGen<br/>Declaration Generator"]
    
    CodeHeader["code_header: Writer<br/>Variable Declarations"]
    Code["code: Writer<br/>Function Bodies"]
    FwdDecl["fwd_decl: Writer<br/>Forward Declarations"]
    CTypePool["ctype_pool: CType.Pool<br/>Type Pool"]
    LazyFns["lazy_fns: LazyFnMap<br/>Helper Functions"]
    UAVs["uavs: HashMap<br/>Unnamed Agg Values"]
    AlignedUAVs["aligned_uavs: HashMap<br/>Aligned UAVs"]
    
    Object --> DG
    DG --> CodeHeader
    DG --> Code
    DG --> FwdDecl
    DG --> CTypePool
    DG --> LazyFns
    Object --> UAVs
    Object --> AlignedUAVs
```

**Object Structure**: Manages the overall C code generation state including multiple output streams.

Sources: [src/codegen/c.zig:423-447]()

### Output Structure

Generated C code is organized into several sections:

| Section | Content | Purpose |
|---------|---------|---------|
| Forward Declarations | `fwd_decl` | Function prototypes, type declarations |
| Code Header | `code_header` | Local variable declarations |
| Code Body | `code` | Function implementation code |
| UAV Declarations | Separate | Global unnamed aggregate values |
| Lazy Functions | Separate | Helper functions (tag_name, etc.) |

Sources: [src/codegen/c.zig:52-74]()

## Lazy Functions

The C backend generates helper functions on-demand for certain operations. These are tracked in `LazyFnMap` and generated during the `flush()` phase.

```mermaid
graph TB
    LazyFnKey["LazyFnKey"]
    
    TagName["tag_name<br/>InternPool.Index"]
    NeverTail["never_tail<br/>Nav.Index"]
    NeverInline["never_inline<br/>Nav.Index"]
    
    LazyFnValue["LazyFnValue"]
    FnName["fn_name: CType.Pool.String"]
    
    LazyFnKey --> TagName
    LazyFnKey --> NeverTail
    LazyFnKey --> NeverInline
    
    LazyFnMap["LazyFnMap<br/>Key → Value"]
    LazyFnMap --> LazyFnKey
    LazyFnMap --> LazyFnValue
    
    LazyFnValue --> FnName
```

**Lazy Function Generation**: Helper functions are generated on-demand and tracked by key.

Example lazy function:
```c
// Generated for @tagName on an enum
const char *zig_tag_name_MyEnum__123(uint32_t tag) {
    switch (tag) {
        case 0: return "variant1";
        case 1: return "variant2";
        // ...
    }
}
```

Sources: [src/codegen/c.zig:168-177](), [src/codegen/c.zig:622-652]()

## Integration with Linker

The C backend's `Mir` output is passed to the linker, which is responsible for assembling complete C source files and invoking the system C compiler. The linker receives `Mir` structures from each compiled function and combines them into a cohesive compilation unit.

```mermaid
graph TB
    GenFunc["generateFunction()<br/>codegen.zig:136-167<br/>Called per function"]
    
    AnyMir["codegen.AnyMir<br/>Union type<br/>.c field contains Mir"]
    
    Mir["Mir from codegen/c.zig<br/>uavs: AutoArrayHashMap<br/>code_header: []u8<br/>code: []u8<br/>fwd_decl: []u8<br/>ctype_pool: CType.Pool<br/>lazy_fns: LazyFnMap"]
    
    Linker["Link layer<br/>Collects all Mir"]
    
    Merge["Merge step<br/>Combine UAVs<br/>Combine lazy_fns<br/>Merge ctype_pools"]
    
    Assemble["Assemble .c file<br/>Headers<br/>Declarations<br/>Functions"]
    
    Invoke["Invoke C compiler<br/>gcc/clang/msvc<br/>With appropriate flags"]
    
    Output["Object file or binary"]
    
    GenFunc --> AnyMir
    AnyMir --> Mir
    Mir --> Linker
    Linker --> Merge
    Merge --> Assemble
    Assemble --> Invoke
    Invoke --> Output
```

**Linker Integration**: Each function's `Mir` is collected by the linker, which merges state and assembles the final C code.

The linker performs these tasks:
1. **Collection**: Gather `Mir` from all compiled functions
2. **Merging**: Combine UAVs (unnamed aggregate values), lazy functions, and type pools from all functions
3. **Assembly**: Generate complete C source with proper headers, forward declarations, and implementations
4. **Compilation**: Invoke the system C compiler with target-appropriate flags
5. **Caching**: Handle incremental compilation by tracking which functions have changed

The `Mir.uavs` field is particularly important: it tracks unnamed aggregate values (like large struct or array literals) that need to be declared as global constants in the generated C code. The linker deduplicates these across functions.

Sources: [src/codegen.zig:136-167](), [src/codegen/c.zig:52-74](), [src/link.zig:1-100]()

## Identifier Mangling

C has more restrictive identifier rules than Zig, so the C backend implements name mangling:

```c
// Reserved identifier handling
// Zig: if        → C: zig_e_if
// Zig: _MyType   → C: zig_e__MyType
// Zig: __builtin → C: zig_e___builtin

// Character escaping
// Zig: my.field  → C: my_field
// Zig: 123start  → C: _31_32_33start (hex encoding)
// Zig: special!  → C: special_21
```

The mangling system ensures:
1. No conflicts with C keywords
2. No conflicts with reserved prefixes (`_`, `__`)
3. Valid C identifiers for all Zig names
4. Consistent escaping for special characters

Sources: [src/codegen/c.zig:219-418]()

### Identifier Functions

| Function | Purpose | Example |
|----------|---------|---------|
| `formatIdentSolo()` | Mangle with reserved check | `if` → `zig_e_if` |
| `formatIdentUnsolo()` | Mangle without reserved check | `field` → `field` |
| `isMangledIdent()` | Check if mangling needed | Returns true for `if` |
| `isReservedIdent()` | Check C reserved names | Returns true for `_Bool` |

Sources: [src/codegen/c.zig:336-418]()

## Example Generation

Here's a simplified view of how a Zig function becomes C code:

```
Zig Source:
  pub fn add(a: i32, b: i32) i32 {
      return a + b;
  }

AIR (simplified):
  %0 = arg 0  # parameter a
  %1 = arg 1  # parameter b  
  %2 = add %0, %1
  %3 = ret %2

Generated C:
  int32_t add(int32_t a0, int32_t a1) {
      int32_t t0;
      t0 = (a0 + a1);
      return t0;
  }
```

The process:
1. `Function` struct created with `air` and `liveness`
2. Each AIR instruction processed sequentially
3. Operands resolved via `resolveInst()` to `CValue`
4. C statements written via `Writer`
5. Result stored in `value_map` for future references
6. Locals allocated/freed based on liveness

Sources: [src/codegen/c.zig:423-520]()

## Error Handling

The C backend's error handling strategy:

```mermaid
graph TB
    Error["Error Types"]
    
    OOM["OutOfMemory<br/>Allocation failure"]
    AnalysisFail["AnalysisFail<br/>Semantic error"]
    CodegenFail["CodegenFail<br/>Cannot generate C"]
    
    Error --> OOM
    Error --> AnalysisFail
    Error --> CodegenFail
    
    Fail["fail() method"]
    FailMsg["Error message to Zcu"]
    CompileError["Compile error reported"]
    
    CodegenFail --> Fail
    Fail --> FailMsg
    FailMsg --> CompileError
```

**Error Handling**: Errors during C generation are reported back through the compilation unit.

When code generation fails:
1. `fail()` method called with error message
2. Error stored in `Zcu.failed_codegen`
3. `error.CodegenFail` returned up the stack
4. Compilation continues to collect more errors
5. All errors reported to user at end

Sources: [src/codegen/c.zig:76](), [src/codegen/c.zig:590-592]()

## Limitations and Considerations

The C backend has specific limitations compared to native backends:

| Limitation | Reason | Impact |
|------------|--------|--------|
| No inline assembly | C cannot express raw assembly | Some intrinsics unavailable |
| Limited SIMD | C vector extensions vary | Falls back to scalar ops |
| Pointer provenance | C undefined behavior rules | Some optimizations illegal |
| Type punning | Strict aliasing rules | Requires unions/memcpy |
| Packed structs | C has different rules | Requires bit manipulation |
| Atomics | Limited in older C | May need compiler intrinsics |

Despite these limitations, the C backend provides:
- **Maximum portability**: Any platform with a C compiler
- **Debugging**: C code is human-readable
- **Tooling**: Standard C tools work
- **Compatibility**: Easy to interface with C libraries

Sources: [src/codegen/c.zig:26-43]()

---

