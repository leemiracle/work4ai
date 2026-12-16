<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Global Declarations Tests · fetched 2026-11-16 -->

# Global Declarations Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/global_decls/irix-o2-allglobals-out.c](tests/end_to_end/global_decls/irix-o2-allglobals-out.c)
- [tests/end_to_end/global_decls/irix-o2-allglobals.s](tests/end_to_end/global_decls/irix-o2-allglobals.s)
- [tests/end_to_end/global_decls/irix-o2-noemitglobals.s](tests/end_to_end/global_decls/irix-o2-noemitglobals.s)
- [tests/end_to_end/global_decls/irix-o2-out.c](tests/end_to_end/global_decls/irix-o2-out.c)
- [tests/end_to_end/global_decls/irix-o2.s](tests/end_to_end/global_decls/irix-o2.s)
- [tests/end_to_end/global_decls/orig.c](tests/end_to_end/global_decls/orig.c)

</details>



This document describes the end-to-end tests that validate m2c's handling of global and static variable declarations during decompilation. These tests ensure that m2c correctly identifies, types, and emits declarations for global variables, static variables, extern symbols, and read-only data from assembly input.

For information about other end-to-end test categories, see [End-to-End Tests](#5.2). For details on how these tests are executed, see [Test Orchestration](#5.1).

## Purpose and Scope

Global declaration tests verify m2c's ability to:
- Parse global symbols from assembly `.data`, `.rodata`, and `.bss` sections
- Infer correct types for global variables from their usage patterns
- Distinguish between `static`, `extern`, and const-qualified globals
- Handle complex initializers including nested arrays and struct literals
- Control global emission behavior via the `--globals` command-line flag
- Properly emit only referenced globals (default) or all globals (with `--globals=all`)

These tests are located in [tests/end_to_end/global_decls/]() and consist of assembly input files with corresponding expected C output files.

Sources: [tests/end_to_end/global_decls/orig.c:1-45](), [tests/end_to_end/global_decls/irix-o2-out.c:1-20]()

## Test Structure

The global declarations test suite follows the standard end-to-end test structure with multiple variations to test different emission modes:

```mermaid
graph TB
    OrigC["orig.c<br/>Original C source"]
    AsmInput["irix-o2.s<br/>MIPS assembly input"]
    
    subgraph "Test Variations"
        Default["irix-o2-out.c<br/>Default: used globals only"]
        AllGlobals["irix-o2-allglobals-out.c<br/>--globals=all flag"]
        AllGlobalsAsm["irix-o2-allglobals.s<br/>Assembly with all data"]
        NoEmit["irix-o2-noemitglobals.s<br/>No global emission test"]
    end
    
    AsmInput --> Default
    AllGlobalsAsm --> AllGlobals
    
    OrigC -."compiled to".-> AsmInput
    OrigC -."compiled to".-> AllGlobalsAsm
```

**Test File Mapping**

| File | Purpose |
|------|---------|
| `orig.c` | Reference C source showing intended global declarations |
| `irix-o2.s` | Assembly input with various global symbols in `.data`, `.rodata`, `.bss` |
| `irix-o2-out.c` | Expected output in default mode (only used globals emitted) |
| `irix-o2-allglobals.s` | Assembly with complete data section (includes unused symbols) |
| `irix-o2-allglobals-out.c` | Expected output with `--globals=all` flag |
| `irix-o2-noemitglobals.s` | Assembly for testing without global emission |

Sources: [tests/end_to_end/global_decls/]()

## Global Variable Categories

The test exercises m2c's handling of several global variable categories found in assembly sections:

```mermaid
graph LR
    subgraph "Assembly Sections"
        Data[".data<br/>Initialized data"]
        Rodata[".rodata<br/>Read-only data"]
        Bss[".bss<br/>Uninitialized data"]
    end
    
    subgraph "Variable Types"
        Static["static variables<br/>Internal linkage"]
        Extern["extern variables<br/>External linkage"]
        Const["const variables<br/>Read-only"]
    end
    
    subgraph "Initialization"
        Init["Initialized<br/>With values"]
        Uninit["Uninitialized<br/>Zero-filled"]
        Complex["Complex initializers<br/>Structs, arrays"]
    end
    
    Data --> Static
    Data --> Init
    Data --> Complex
    Rodata --> Const
    Bss --> Uninit
    Bss --> Static
```

### Static Variables in .data Section

The test includes initialized static variables with various types:

- **Scalar**: `static_int` (s32)
- **Pointer**: `static_A_ptr` (struct A *)
- **Array**: `static_array` (s32[3] with initializer)
- **Struct**: `static_A` (complex struct with nested arrays)

Sources: [tests/end_to_end/global_decls/irix-o2.s:54-75](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:8-29]()

### Const Variables in .rodata Section

Read-only data is placed in the `.rodata` section and marked with `/* const */` comment:

- `static_ro_array`: Array of const s32 values
- `unused_static_ro_array`: Unused const array (only emitted with `--globals=all`)

Sources: [tests/end_to_end/global_decls/irix-o2.s:47-52](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:33-34]()

### Uninitialized Variables in .bss Section

BSS section variables are zero-initialized and declared without explicit initializers:

- `static_int`: Actually lives in BSS despite being used
- `static_bss_array`: Uninitialized s32[3]
- `static_bss_A`: Uninitialized struct A

Sources: [tests/end_to_end/global_decls/irix-o2.s:77-86](), [tests/end_to_end/global_decls/irix-o2-out.c:8-10]()

### Extern Declarations

External symbols referenced but not defined in the current translation unit:

- `extern_fn`: External function taking struct A pointer
- `extern_float`: External f32 variable

These are marked with `/* extern */` comment in the output.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:5-7]()

## Complex Initializer Handling

One key aspect tested is m2c's ability to reconstruct complex struct initializers:

```mermaid
graph TD
    Assembly["Assembly data:<br/>.byte, .word, .float directives"]
    TypeInfo["Type information:<br/>struct A definition"]
    
    Assembly --> Parser["Parse data section<br/>Extract byte sequences"]
    TypeInfo --> Parser
    
    Parser --> Reconstruct["Reconstruct initializers<br/>Match to struct layout"]
    
    Reconstruct --> Simple["Simple fields:<br/>scalar values"]
    Reconstruct --> Arrays["Array initializers:<br/>{ 1, 2, 3, 4, 5 }"]
    Reconstruct --> Nested["Nested 3D arrays:<br/>{ { {}, {} }, { {}, {} } }"]
    Reconstruct --> Pointers["Pointer initializers:<br/>NULL, &static_int"]
```

The `static_A` variable demonstrates complex initialization:

| Field | Type | Assembly Representation |
|-------|------|------------------------|
| `value` | char | `.byte 1` + `.space 3` (padding) |
| `array` | int[5] | `.word 0x01, 0x02, 0x03, 0x04, 0x05` |
| `array_3d` | float[2][3][4] | 24 consecutive `.float` directives |
| `pointer_array` | int*[2] | `.word 0, static_int` (addresses) |
| `self_pointer` | struct A* | `.word static_bss_A` (address) |

Sources: [tests/end_to_end/global_decls/irix-o2.s:55-66](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:8-25]()

## Global Emission Modes

The test validates different global emission behaviors controlled by the `--globals` flag:

```mermaid
graph TB
    subgraph "Assembly Input"
        UsedGlobals["Used globals:<br/>static_int, static_A, static_array"]
        UnusedGlobals["Unused globals:<br/>unused_static_array, unused_static_string"]
    end
    
    subgraph "Default Mode"
        EmitUsed["Emit only used:<br/>Variables referenced in function"]
        SkipUnused["Skip unused:<br/>Variables not referenced"]
    end
    
    subgraph "--globals=all Mode"
        EmitAll["Emit all globals:<br/>All symbols from .data/.rodata/.bss"]
        IncludeUnused["Include unused:<br/>Complete data section reconstruction"]
    end
    
    UsedGlobals --> EmitUsed
    UnusedGlobals --> SkipUnused
    
    UsedGlobals --> EmitAll
    UnusedGlobals --> IncludeUnused
    
    EmitUsed --> DefaultOut["irix-o2-out.c:<br/>Minimal declarations"]
    EmitAll --> AllOut["irix-o2-allglobals-out.c:<br/>Complete declarations"]
```

### Default Mode (Used Globals Only)

In default mode, m2c emits declarations only for global variables that are referenced within the decompiled function:

**Emitted in default mode:**
- `extern_fn`, `static_fn` (called in function)
- `extern_float` (modified in function)
- `static_int` (read and written)
- `static_A`, `static_A_ptr` (passed to functions)
- `static_array`, `static_ro_array`, `static_bss_array` (array operations)
- `static_bss_A` (referenced through pointer)

**Omitted in default mode:**
- `unused_static_array` (never referenced)
- `unused_static_string` (never referenced)
- `unused_static_ro_array` (never referenced)

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:5-19]()

### All Globals Mode (--globals=all)

With the `--globals=all` flag, m2c emits declarations for all symbols found in the assembly data sections, including those not referenced in the current function. This is useful for reconstructing complete data sections in decompilation projects.

**Additionally emitted with --globals=all:**
- `unused_static_array`: s16[3] array
- `unused_static_string`: s8[4] string literal
- `unused_static_ro_array`: const u32[3] array

The output includes complete initializers for all variables, preserving the exact data layout from the assembly.

Sources: [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:28-34]()

## Type Inference for Globals

The test validates m2c's ability to infer correct types for global variables based on their usage:

```mermaid
graph LR
    Usage["Variable usage<br/>in assembly"]
    DataLayout["Data section layout<br/>.word, .byte sizes"]
    Context["Context types<br/>struct A definition"]
    
    Usage --> Inference["Type inference"]
    DataLayout --> Inference
    Context --> Inference
    
    Inference --> ScalarType["Scalar types:<br/>s32, f32, s16, s8"]
    Inference --> ArrayType["Array types:<br/>s32[3], f32[2][3][4]"]
    Inference --> StructType["Struct types:<br/>struct A"]
    Inference --> PtrType["Pointer types:<br/>struct A *, s32 *"]
    Inference --> Qualifier["Type qualifiers:<br/>const, extern"]
```

### Type Inference Examples

| Symbol | Assembly Evidence | Inferred Type | Rationale |
|--------|------------------|---------------|-----------|
| `static_int` | `.space 4` in .bss, used in arithmetic | `s32` | 4-byte signed integer in BSS |
| `extern_float` | Used with `lwc1`/`mul.s` | `f32` | Single-precision float operations |
| `static_array` | `.word 2, 4, 6` | `s32[3]` | Three 4-byte words |
| `static_ro_array` | In .rodata section | `s32[3] /* const */` | Read-only data |
| `unused_static_array` | `.half -8, 10, 12` | `s16[3]` | Three 2-byte halfwords |
| `unused_static_string` | `.asciz "abc"` | `s8[4]` | Null-terminated string |
| `static_A_ptr` | `.word static_A` | `struct A *` | Pointer to struct A |

Sources: [tests/end_to_end/global_decls/irix-o2.s:47-86](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:7-34]()

## Declaration Comment Annotations

m2c adds comment annotations to global declarations to indicate their linkage and storage properties:

```mermaid
graph TD
    GlobalDecl["Global Declaration"]
    
    GlobalDecl --> CheckLinkage{"Linkage type?"}
    
    CheckLinkage -->|"External reference"| Extern["Add /* extern */ comment"]
    CheckLinkage -->|"Static function"| Static["Add /* static */ comment"]
    CheckLinkage -->|"Internal definition"| NoComment1["No linkage comment"]
    
    GlobalDecl --> CheckQualifier{"Type qualifier?"}
    
    CheckQualifier -->|"In .rodata section"| Const["Add /* const */ comment"]
    CheckQualifier -->|"No special qualifier"| NoComment2["No qualifier comment"]
```

**Comment Examples:**

```c
M2C_UNK extern_fn(struct A *);                      /* extern */
M2C_UNK static_fn(struct A *);                      /* static */
extern f32 extern_float;
s32 static_ro_array[3] = { 7, 8, -9 };              /* const */
```

These comments help users understand the original linkage and storage semantics of the variables.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:5-10](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:5-34]()

## Test Function Behavior

The `test` function in the assembly demonstrates typical global variable usage patterns that m2c must handle:

```mermaid
graph TD
    test["test() function"]
    
    test --> StaticMod["Modify static_int:<br/>multiply by 0x1C8"]
    test --> ExternMod["Modify extern_float:<br/>multiply by 456.0f"]
    test --> StaticCall["Call static_fn:<br/>with &static_A"]
    test --> ExternCall["Call extern_fn:<br/>with static_A_ptr"]
    test --> ArrayOp["Array operation:<br/>static_bss_array[0] = static_array[0] + static_ro_array[0]"]
    test --> Return["Return static_int"]
    
    StaticMod -.references.-> static_int
    ExternMod -.references.-> extern_float
    StaticCall -.references.-> static_A
    StaticCall -.references.-> static_fn
    ExternCall -.references.-> static_A_ptr
    ExternCall -.references.-> extern_fn
    ArrayOp -.references.-> static_array
    ArrayOp -.references.-> static_ro_array
    ArrayOp -.references.-> static_bss_array
```

This function exercises:
- Static variable modification
- Extern variable modification
- Calls to static and extern functions
- Passing addresses of static structs
- Array element access and operations
- Multiple global references in a single function

Sources: [tests/end_to_end/global_decls/irix-o2.s:9-46](), [tests/end_to_end/global_decls/orig.c:37-44]()

## Assembly Section Layout

The test assembly file demonstrates proper handling of different assembly sections:

| Section | Address Range | Contents |
|---------|---------------|----------|
| `.text` | 0x004000B8-0x0040014C | Function code (`static_fn`, `test`) |
| `.rodata` | 0x00400150+ | Const arrays (`static_ro_array`, `unused_static_ro_array`) |
| `.data` | 0x00400160+ | Initialized globals (`static_A`, `static_A_ptr`, arrays) |
| `.bss` | 0x00400194+ | Uninitialized globals (`static_int`, `static_bss_array`, `static_bss_A`) |

m2c must correctly identify which section each symbol belongs to and infer appropriate qualifiers (`const` for .rodata) and initialization status (explicit initializers for .data, no initializers for .bss).

Sources: [tests/end_to_end/global_decls/irix-o2.s:1-86]()

## Expected Output Structure

The decompiled output follows a consistent structure:

1. **Stack struct definition** (if function uses stack)
2. **Forward declarations** (functions with unknown return types)
3. **Extern declarations** (external variables and functions)
4. **Static/global declarations** (internal variables, with or without initializers)
5. **Function definition** (the decompiled function body)

```c
struct _m2c_stack_test {
    /* 0x00 */ char pad0[0x18];
};

M2C_UNK extern_fn(struct A *);                      /* extern */
M2C_UNK static_fn(struct A *);                      /* static */
extern f32 extern_float;
s32 static_int;
// ... more declarations ...

s32 test(void) {
    // function body
}
```

This structure ensures that all symbols are properly declared before use, matching C language requirements.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:1-20]()

## Test Validation

The test validates that:

1. **Symbol detection**: All referenced globals are identified from assembly
2. **Type accuracy**: Inferred types match original C declarations
3. **Linkage correctness**: `static` vs `extern` distinction is preserved
4. **Qualifier preservation**: `const` qualifier appears for .rodata symbols
5. **Initialization accuracy**: Complex initializers are reconstructed correctly
6. **Emission control**: `--globals` flag correctly filters output
7. **Declaration order**: Variables declared in valid C order (no use-before-declaration)

The test framework compares the actual m2c output against expected output files using line-by-line diff comparison.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:1-20](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:1-44]()

---

