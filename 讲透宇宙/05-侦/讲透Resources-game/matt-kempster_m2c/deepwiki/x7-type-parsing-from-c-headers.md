<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Type Parsing from C Headers · fetched 2026-11-16 -->

# Type Parsing from C Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/c_types.py](m2c/c_types.py)
- [m2c_pycparser/c_lexer.py](m2c_pycparser/c_lexer.py)
- [m2c_pycparser/c_parser.py](m2c_pycparser/c_parser.py)
- [m2c_pycparser/plyparser.py](m2c_pycparser/plyparser.py)
- [tests/end_to_end/array-access/irix-g.s](tests/end_to_end/array-access/irix-g.s)
- [tests/end_to_end/array-access/irix-o2.s](tests/end_to_end/array-access/irix-o2.s)
- [tests/end_to_end/array-access/orig.c](tests/end_to_end/array-access/orig.c)
- [tests/end_to_end/complicated_context/irix-o2-typemap-out.c](tests/end_to_end/complicated_context/irix-o2-typemap-out.c)
- [tests/end_to_end/complicated_context/orig.c](tests/end_to_end/complicated_context/orig.c)

</details>



## Purpose and Scope

This page documents how m2c parses C header files to extract type information using the pycparser library. This type information is stored in a `TypeMap` data structure and used throughout the decompilation process for type inference and code generation.

For information about how types are internally represented and unified during decompilation, see [Type Inference and Unification](#3.3.2). For the overall type system architecture, see [Type System](#3.3).

## Overview

m2c supports optional "context files" (C headers) that provide type information to guide the decompilation process. When context files are provided via `--context`, m2c parses them to extract:

- Type definitions (`typedef`)
- Struct and union layouts with field offsets
- Function signatures
- Enum definitions and values
- Global variable types

This type information is crucial for producing accurate decompiled output, especially for struct field accesses, function calls, and pointer types. Without context, m2c must infer all types from assembly alone, which is more error-prone.

The parsing process uses pycparser, a pure-Python C parser, to build an Abstract Syntax Tree (AST) of the C code. m2c then traverses this AST to populate a `TypeMap` with all relevant type information.

**Sources:** [m2c/c_types.py:1-32]()

## TypeMap Data Structure

The `TypeMap` class is the central data structure that stores all parsed type information. It maintains separate dictionaries for different categories of declarations:

```mermaid
classDiagram
    class TypeMap {
        +Dict~str,CType~ typedefs
        +Dict~str,CType~ var_types
        +Set~str~ vars_with_initializers
        +Dict~str,Function~ functions
        +Dict~Union[str,StructUnion],Struct~ structs
        +Dict~Union[str,StructUnion],TypeDecl~ struct_typedefs
        +Dict~Union[str,ca.Enum],Enum~ enums
        +Dict~str,int~ enum_values
        +CParserScope cparser_scope
        +str source_hash
    }
    
    class Function {
        +CType type
        +Optional~CType~ ret_type
        +Optional~List[Param]~ params
        +bool is_variadic
    }
    
    class Struct {
        +CType type
        +Dict~int,List[StructField]~ fields
        +Dict~int,List[BitField]~ bitfields
        +bool has_bitfields
        +int size
        +int align
    }
    
    class Enum {
        +Optional~str~ tag
        +Dict~int,str~ names
    }
    
    TypeMap --> Function
    TypeMap --> Struct
    TypeMap --> Enum
```

**Key fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `typedefs` | `Dict[str, CType]` | Maps typedef names to their underlying C types |
| `var_types` | `Dict[str, CType]` | Maps global variable names to their types |
| `functions` | `Dict[str, Function]` | Maps function names to their parsed signatures |
| `structs` | `Dict[Union[str, StructUnion], Struct]` | Maps struct/union names (or AST nodes) to their layouts |
| `enums` | `Dict[Union[str, ca.Enum], Enum]` | Maps enum names to their definitions |
| `enum_values` | `Dict[str, int]` | Maps individual enum constant names to their integer values |
| `cparser_scope` | `CParserScope` | Parser state for tracking typedef names across multiple files |

**Sources:** [m2c/c_types.py:94-111](), [m2c/c_types.py:39-92]()

## Build Process Flow

The `build_typemap()` function is the main entry point for parsing context files. It processes one or more header files sequentially, accumulating type information:

```mermaid
flowchart TD
    Start["build_typemap(source_paths)"] --> Loop["For each source_path"]
    Loop --> ReadFile["Read source file (UTF-8)"]
    ReadFile --> Hash["Compute SHA-256 hash"]
    Hash --> CheckCache{"Cache exists\nand valid?"}
    
    CheckCache -->|Yes| UseCache["Load TypeMap from cache"]
    UseCache --> NextFile
    
    CheckCache -->|No| Preprocess["Pre-process source"]
    Preprocess --> AddTypedefs["add_builtin_typedefs()"]
    AddTypedefs --> StripComments["strip_comments()"]
    StripComments --> ProcessIfdef["process_ifdef()"]
    ProcessIfdef --> StripMacros["strip_macro_defs()"]
    
    StripMacros --> ParseC["parse_c(source, scope)"]
    ParseC --> UpdateScope["Update cparser_scope"]
    UpdateScope --> ExtractTop["Extract top-level declarations"]
    ExtractTop --> VisitAST["Visitor.visit(ast)"]
    VisitAST --> SaveCache["Save TypeMap to cache"]
    
    SaveCache --> NextFile["Continue to next file"]
    NextFile --> Loop
    Loop --> Return["Return TypeMap"]
```

The caching mechanism stores pre-parsed `TypeMap` objects as pickled files with a `.m2c` extension. The cache is invalidated if:
- The source file content changes
- The `TypeMap.VERSION` constant changes
- The parent TypeMap (from previous files) changes

**Sources:** [m2c/c_types.py:712-813]()

## Pre-processing Pipeline

Before parsing with pycparser, the source code undergoes several pre-processing steps. This is necessary because m2c does not run a full C preprocessor for security, performance, and portability reasons:

```mermaid
flowchart LR
    Raw["Raw C Source"] --> AddBuiltin["add_builtin_typedefs()"]
    AddBuiltin --> Strip1["strip_comments()"]
    Strip1 --> Strip2["process_ifdef()"]
    Strip2 --> Strip3["strip_macro_defs()"]
    Strip3 --> Ready["Ready for pycparser"]
    
    AddBuiltin -.-> BuiltinNote["Adds u8, s32, f64, etc."]
    Strip1 -.-> CommentsNote["Removes // and /* */ comments"]
    Strip2 -.-> IfdefNote["Keeps #ifdef M2C blocks"]
    Strip3 -.-> MacrosNote["Strips #define directives"]
```

### Built-in Typedefs

m2c automatically adds common typedefs that it uses in output:

```
typedef unsigned char u8;
typedef char s8;
typedef unsigned short u16;
typedef short s16;
typedef unsigned int u32;
typedef int s32;
typedef unsigned long long u64;
typedef long long s64;
typedef float f32;
typedef double f64;
```

**Sources:** [m2c/c_types.py:616-632]()

### Comment Stripping

Comments are stripped using a regex that preserves string literals but removes both `//` and `/* */` style comments, replacing them with equivalent whitespace to preserve line numbers:

**Sources:** [m2c/c_types.py:635-648]()

### Ifdef Processing

The `process_ifdef()` function recognizes special `#ifdef M2C` blocks, keeping their content while discarding the `#else` branch. This allows context files to have dual purposes:

```c
#ifdef M2C
    // Types used by m2c
    typedef struct MyStruct MyStruct;
#else
    // Real definitions for compilation
    #include "mystruct.h"
#endif
```

**Sources:** [m2c/c_types.py:651-660]()

### Macro Definition Stripping

All `#define` directives are stripped since m2c doesn't perform macro expansion. Only the macro definitions themselves are removed; any usage of macros is left intact (and will cause a parse error if the macro is needed):

**Sources:** [m2c/c_types.py:663-681]()

## Parsing with pycparser

The `parse_c()` function wraps pycparser's `CParser` to maintain parser state across multiple files:

```mermaid
flowchart TD
    Start["parse_c(source, initial_scope)"] --> CreateParser["Create CParser instance"]
    CreateParser --> InitScope["Initialize _scope_stack with initial_scope"]
    InitScope --> Parse["cparser.parse(source)"]
    
    Parse -->|Success| ReturnAST["Return (AST, updated_scope)"]
    Parse -->|ParseError| FormatError["Format error message with line/column"]
    FormatError --> Raise["Raise DecompFailure"]
```

The `_scope_stack` is crucial for proper typedef handling. It tracks which identifiers are typedefs versus regular variables in each scope. This state must be preserved when parsing multiple files sequentially because typedefs from one file affect parsing of the next:

```c
// File 1: defines MyType
typedef int MyType;

// File 2: uses MyType
MyType global_var;  // Parser needs to know MyType is a typedef
```

**Sources:** [m2c/c_types.py:684-709](), [m2c_pycparser/c_parser.py:117-150]()

## Type Extraction via Visitor Pattern

After parsing produces an AST, m2c extracts type information using a two-pass approach:

### First Pass: Top-Level Items

The first pass processes top-level declarations to populate `typedefs` and `functions`:

| Item Type | Action |
|-----------|--------|
| `ca.Typedef` | Add to `typedefs` dict; if typedef of struct/union, add to `struct_typedefs` |
| `ca.FuncDef` | Parse function definition and add to `functions` dict |
| `ca.Decl` with `FuncDecl` | Parse function declaration and add to `functions` dict |

**Sources:** [m2c/c_types.py:757-776]()

### Second Pass: AST Visitor

The second pass uses a `Visitor` class (NodeVisitor pattern from pycparser) to recursively traverse the entire AST:

```mermaid
classDiagram
    class Visitor {
        +visit_Struct(struct)
        +visit_Union(union)
        +visit_Decl(decl)
        +visit_Enum(enum)
        +visit_FuncDef(fn)
    }
    
    note for Visitor "Inherits from ca.NodeVisitor\nAutomatic recursive traversal"
```

The visitor methods:

- `visit_Struct()` / `visit_Union()`: Call `parse_struct()` to compute struct layout
- `visit_Decl()`: Add variable types to `var_types` dict, tracking initializers
- `visit_Enum()`: Call `parse_enum()` to compute enum values
- `visit_FuncDef()`: Add function types to `var_types` dict

**Sources:** [m2c/c_types.py:778-802]()

## Struct and Enum Parsing

### Struct Layout Computation

The `parse_struct()` function computes complete struct layouts including field offsets, sizes, alignment, and bitfield handling:

```mermaid
flowchart TD
    Start["parse_struct(struct, typemap)"] --> Check{"struct.decls\nexists?"}
    Check -->|No| Error["Raise UndefinedStructError"]
    Check -->|Yes| DoIt["do_parse_struct()"]
    
    DoIt --> IterFields["For each field declaration"]
    IterFields --> CheckType{"Field type?"}
    
    CheckType -->|Bitfield| HandleBit["Compute bit offset\nCheck alignment boundary"]
    CheckType -->|Anonymous struct/union| Flatten["Flatten fields into parent"]
    CheckType -->|Regular field| AlignField["Align offset to field alignment\nAdd to fields dict"]
    
    HandleBit --> NextField
    Flatten --> NextField
    AlignField --> NextField
    NextField --> IterFields
    
    IterFields --> ComputeSize["Compute total size\nAlign to struct alignment"]
    ComputeSize --> Return["Return Struct object"]
```

**Key features:**

- **Field alignment**: Each field is aligned to its natural alignment (e.g., `int` fields aligned to 4 bytes)
- **Bitfield packing**: Bitfields are packed high-to-low within each byte, respecting alignment boundaries
- **Anonymous members**: Anonymous structs/unions have their fields flattened into the parent
- **Union handling**: All union fields start at offset 0; size is maximum of all members

**Example from test:**

```c
struct SomeStruct {
    Int int_field;           // offset 0x0
    float float_field;       // offset 0x4
    void *pointer_field;     // offset 0x8
    union SomeUnion data_field;  // offset 0x10
    // ... more fields
};
```

Results in:

```
SomeStruct: size 0x330, align 8
  0x0: int_field (Int)
  0x4: float_field (float)
  0x8: pointer_field (void *)
  0x10: data_field (union SomeUnion)
```

**Sources:** [m2c/c_types.py:439-452](), [m2c/c_types.py:484-613](), [tests/end_to_end/complicated_context/irix-o2-typemap-out.c:13-82]()

### Enum Value Computation

The `parse_enum()` function evaluates enum constant values, supporting complex constant expressions:

```mermaid
flowchart TD
    Start["parse_enum(enum, typemap)"] --> CreateEnum["Create Enum object"]
    CreateEnum --> InitValue["next_value = 0"]
    InitValue --> IterEnum["For each enumerator"]
    
    IterEnum --> HasInit{"Has initializer?"}
    HasInit -->|Yes| ParseConst["parse_constant_int(init)"]
    HasInit -->|No| UseNext["value = next_value"]
    
    ParseConst --> SetValue["Set value"]
    UseNext --> SetValue
    SetValue --> Increment["next_value = value + 1"]
    Increment --> Record["enum_values[name] = value\nenum.names[value] = name"]
    Record --> IterEnum
    
    IterEnum --> Done["Store in typemap.enums"]
```

**Sources:** [m2c/c_types.py:400-424]()

## Constant Expression Evaluation

The `parse_constant_int()` function evaluates compile-time constant expressions, which is necessary for:

- Array dimensions: `char arr[BUFFER_SIZE * 2]`
- Enum values: `THIRD_ELEM = SECOND_ELEM * 3`
- Bitfield widths: `int field : FIELD_WIDTH`

**Supported operations:**

| Category | Operators |
|----------|-----------|
| Arithmetic | `+`, `-`, `*`, `/`, `%` |
| Bitwise | `&`, `\|`, `^`, `~`, `<<`, `>>` |
| Logical | `&&`, `\|\|`, `!` |
| Comparison | `<`, `<=`, `>`, `>=`, `==`, `!=` |
| Other | Ternary `?:`, sizeof, _Alignof, casts |

**Special handling:**

- **Short-circuit evaluation**: `0 && (1/0)` evaluates to 0 without error
- **Division/modulo**: Implements C's "toward zero" rounding
- **Casts**: Wraps values to the target type's range
- **Enum references**: Looks up values in `typemap.enum_values`

**Example from test:**

```c
enum SomeEnum {
    FIRST_ELEM,              // 0
    SECOND_ELEM = 2,         // 2
    THIRD_ELEM = SECOND_ELEM * 3,  // 6
    FOURTH_ELEM,             // 7
};

struct SomeStruct {
    char array_arithmetic_6[SECOND_ELEM];      // [2]
    char array_arithmetic_10[16 + 5 / 2];      // [18]
    char array_arithmetic_18[16 + (0 && (1/0))]; // [16]
    char array_arithmetic_36[16 + sizeof(s32)]; // [20]
};
```

**Sources:** [m2c/c_types.py:310-397](), [tests/end_to_end/complicated_context/orig.c:16-96]()

## Caching Mechanism

To avoid re-parsing large header files on every invocation, m2c caches parsed `TypeMap` objects:

```mermaid
flowchart TD
    Start["Process source file"] --> ComputeHash["Compute hash:\n- TypeMap.VERSION\n- Parent hash\n- Source content"]
    ComputeHash --> CachePath["cache_path = source_path + '.m2c'"]
    CachePath --> CheckFile{"Cache file\nexists?"}
    
    CheckFile -->|No| ParseNew["Parse and build TypeMap"]
    CheckFile -->|Yes| LoadCache["Load pickled TypeMap"]
    LoadCache --> CheckHash{"Hash\nmatches?"}
    
    CheckHash -->|No| ParseNew
    CheckHash -->|Yes| UseCache["Use cached TypeMap"]
    
    ParseNew --> SaveNew["Pickle TypeMap to cache file"]
    SaveNew --> Continue
    UseCache --> Continue["Continue processing"]
```

**Cache invalidation:**

The cache is invalidated when:
1. **Source content changes**: Any modification to the header file
2. **Version changes**: `TypeMap.VERSION` is incremented when the TypeMap structure changes
3. **Parent changes**: If parsing multiple files, a change in an earlier file invalidates later caches

**Cache location:**

For a context file `ctx.c`, the cache is stored at `ctx.c.m2c` in the same directory.

**Security note:**

Unpickling is potentially dangerous (can execute arbitrary code). The cache should only be enabled in trusted environments. The web interface disables caching.

**Sources:** [m2c/c_types.py:728-811]()

## Integration with Decompilation

Once built, the `TypeMap` is passed to the decompilation pipeline where it serves multiple purposes:

- **Stack frame analysis**: Variable types inform stack slot interpretation
- **Register allocation**: Function parameter types guide register usage analysis  
- **Struct field access**: Field offsets and types enable accurate pointer arithmetic decompilation
- **Function calls**: Parameter and return types improve call site decompilation
- **Type inference**: Known types serve as constraints for the type unification algorithm (see [Type Inference and Unification](#3.3.2))

**Sources:** [m2c/c_types.py:1-4]()

---

