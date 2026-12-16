<!-- source: DeepWiki mcp.deepwiki.com · repo c3lang/c3c · page 6 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/builtin.c3](lib/std/core/builtin.c3)
- [releasenotes.md](releasenotes.md)
- [src/build/build.h](src/build/build.h)
- [src/build/build_internal.h](src/build/build_internal.h)
- [src/build/build_options.c](src/build/build_options.c)
- [src/build/builder.c](src/build/builder.c)
- [src/build/common_build.c](src/build/common_build.c)
- [src/build/libraries.c](src/build/libraries.c)
- [src/build/project.c](src/build/project.c)
- [src/build/project.h](src/build/project.h)
- [src/build/project_manipulation.c](src/build/project_manipulation.c)
- [src/compiler/compiler.c](src/compiler/compiler.c)
- [src/compiler/compiler_internal.h](src/compiler/compiler_internal.h)
- [src/compiler/copying.c](src/compiler/copying.c)
- [src/compiler/enums.h](src/compiler/enums.h)
- [src/compiler/expr.c](src/compiler/expr.c)
- [src/compiler/linker.c](src/compiler/linker.c)
- [src/compiler/llvm_codegen.c](src/compiler/llvm_codegen.c)
- [src/compiler/llvm_codegen_builtins.c](src/compiler/llvm_codegen_builtins.c)
- [src/compiler/llvm_codegen_expr.c](src/compiler/llvm_codegen_expr.c)
- [src/compiler/llvm_codegen_function.c](src/compiler/llvm_codegen_function.c)
- [src/compiler/llvm_codegen_internal.h](src/compiler/llvm_codegen_internal.h)
- [src/compiler/llvm_codegen_stmt.c](src/compiler/llvm_codegen_stmt.c)
- [src/compiler/parse_expr.c](src/compiler/parse_expr.c)
- [src/compiler/parse_global.c](src/compiler/parse_global.c)
- [src/compiler/parse_stmt.c](src/compiler/parse_stmt.c)
- [src/compiler/sema_builtins.c](src/compiler/sema_builtins.c)
- [src/compiler/sema_casts.c](src/compiler/sema_casts.c)
- [src/compiler/sema_decls.c](src/compiler/sema_decls.c)
- [src/compiler/sema_expr.c](src/compiler/sema_expr.c)
- [src/compiler/sema_liveness.c](src/compiler/sema_liveness.c)
- [src/compiler/sema_stmts.c](src/compiler/sema_stmts.c)
- [src/compiler/symtab.c](src/compiler/symtab.c)
- [src/compiler/target.c](src/compiler/target.c)
- [src/compiler/target.h](src/compiler/target.h)
- [src/compiler/tokens.c](src/compiler/tokens.c)
- [src/version.h](src/version.h)
- [test/test_suite/arrays/slice_negative.c3t](test/test_suite/arrays/slice_negative.c3t)
- [test/test_suite/builtins/exacts.c3t](test/test_suite/builtins/exacts.c3t)
- [test/test_suite/builtins/overflows.c3t](test/test_suite/builtins/overflows.c3t)
- [test/test_suite/builtins/reverse_builtin.c3t](test/test_suite/builtins/reverse_builtin.c3t)
- [test/test_suite/slices/slice_checks.c3t](test/test_suite/slices/slice_checks.c3t)
- [test/test_suite/slices/slice_comparison.c3t](test/test_suite/slices/slice_comparison.c3t)
- [test/test_suite/slices/slice_conv_byte.c3t](test/test_suite/slices/slice_conv_byte.c3t)
- [test/test_suite/slices/slice_negative_len.c3](test/test_suite/slices/slice_negative_len.c3)
- [test/test_suite/slices/slice_offset.c3t](test/test_suite/slices/slice_offset.c3t)
- [test/test_suite/slices/slice_offset_neg_end.c3t](test/test_suite/slices/slice_offset_neg_end.c3t)
- [test/test_suite/slices/slice_offset_neg_start.c3t](test/test_suite/slices/slice_offset_neg_start.c3t)
- [test/test_suite/slices/slice_optional.c3t](test/test_suite/slices/slice_optional.c3t)
- [test/unit/stdlib/core/builtintests.c3](test/unit/stdlib/core/builtintests.c3)
- [test/unit/stdlib/net/url_encoding.c3](test/unit/stdlib/net/url_encoding.c3)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the `c3c` compiler codebase. It serves as a reference for onboarding engineers to bridge the gap between language features and their internal implementation details.

## Core Compiler Concepts

### AST (Abstract Syntax Tree)
The hierarchical representation of the source code after parsing. In `c3c`, the AST is composed of nodes representing statements (`Ast`), expressions (`Expr`), and declarations (`Decl`).
*   **Structs**: `Ast_` [src/compiler/compiler_internal.h:96](), `Expr_` [src/compiler/compiler_internal.h:99](), `Decl_` [src/compiler/compiler_internal.h:97]().
*   **Storage**: Nodes are typically stored in arrays and referenced by IDs like `ExprId` or `DeclId` [src/compiler/compiler_internal.h:109-110](). AST nodes are allocated from dedicated virtual memory arenas [src/compiler/compiler.c:90-99]().

### Semantic Analysis (Sema)
The phase where the compiler enforces type rules, resolves symbols, and performs constant folding. This is implemented across multiple "passes" and utilizes a `SemaContext` to track state.
*   **Context**: `SemaContext` [src/compiler/compiler_internal.h:113]().
*   **Logic**: Distributed across `sema_expr.c`, `sema_decls.c`, and `sema_stmts.c`.
*   **Resolution**: Expressions use a `resolve_status` (e.g., `RESOLVE_NOT_DONE`, `RESOLVE_RUNNING`, `RESOLVE_DONE`) to handle recursive resolution [src/compiler/sema_expr.c:13-26]().

### GenContext
The primary state container for the LLVM Backend. It holds references to the LLVM module, the current function being generated, and the LLVM builder.
*   **Struct**: `GenContext` [src/compiler/llvm_codegen_internal.h:100-120]().
*   **Functions**: `gencontext_init` [src/compiler/llvm_codegen.c:57]() and `gencontext_destroy` [src/compiler/llvm_codegen.c:79]().

### BEValue (Backend Value)
A wrapper used during code generation to track whether an LLVM value represents an "rvalue" (a loaded value) or an "lvalue" (a memory address/pointer).
*   **Usage**: Heavily used in `llvm_emit_expr` to determine if a `load` instruction is required [src/compiler/llvm_codegen_expr.c:69-72]().
*   **Transformation**: `llvm_value_rvalue` is used to ensure a value is loaded from its address [src/compiler/llvm_codegen_expr.c:71]().

Sources:
[src/compiler/compiler.c:90-99]()
[src/compiler/compiler_internal.h:96]()
[src/compiler/compiler_internal.h:97]()
[src/compiler/compiler_internal.h:99]()
[src/compiler/compiler_internal.h:109-110]()
[src/compiler/compiler_internal.h:113]()
[src/compiler/llvm_codegen.c:57]()
[src/compiler/llvm_codegen.c:79]()
[src/compiler/llvm_codegen_expr.c:69-72]()
[src/compiler/llvm_codegen_expr.c:71]()
[src/compiler/llvm_codegen_internal.h:100-120]()
[src/compiler/sema_expr.c:13-26]()

## Language-Specific Jargon

### Bitstruct
A C3-specific data structure that allows fine-grained control over bit-level layout, often used for hardware registers or network protocols.
*   **Analysis**: `sema_analyse_bitstruct` [src/compiler/sema_decls.c:27]().
*   **Codegen**: `llvm_emit_initialize_reference_bitstruct` [src/compiler/llvm_codegen_expr.c:24]().

### Fault
C3's mechanism for error handling, representing a set of error codes (similar to an enum) that can be returned via optional types.
*   **Internal Type**: `type_fault` [src/compiler/llvm_codegen.c:98]().
*   **Property**: `.description` (formerly `.nameof`) [releasenotes.md:91]() - Note: The release notes mention `FooFn::params` no longer returning `ReflectedParam` but a reflected reference, allowing `get_tag`/`tags`/`has_tag` [releasenotes.md:19](). This is related to reflection on types, not directly `fault` descriptions. The `.description` property is a general attribute for declarations.

### Optional Type (`!`)
A type that may either contain a value or a `fault`. Internally, these are often handled as structs or tagged unions depending on the target ABI.
*   **Codegen**: `llvm_emit_optional` [src/compiler/llvm_codegen_expr.c:20]().
*   **Logic**: `IS_OPTIONAL(expr)` macro is frequently used to check if an expression results in an optional [src/compiler/sema_stmts.c:143]().

### Any Type
A runtime-reflective type that can hold a pointer to any value along with its type information (`typeid`).
*   **Codegen**: `llvm_emit_any_pointer` [src/compiler/llvm_codegen_expr.c:40]().
*   **Conversion**: `llvm_emit_type_from_any` extracts the type information from an `any` value [src/compiler/llvm_codegen_expr.c:36]().

Sources:
[releasenotes.md:19]()
[releasenotes.md:91]()
[src/compiler/llvm_codegen.c:98]()
[src/compiler/llvm_codegen_expr.c:20]()
[src/compiler/llvm_codegen_expr.c:24]()
[src/compiler/llvm_codegen_expr.c:36]()
[src/compiler/llvm_codegen_expr.c:40]()
[src/compiler/sema_decls.c:27]()
[src/compiler/sema_stmts.c:143]()

## Data Flow Diagrams

### From Source to LLVM IR
The following diagram illustrates how a C3 construct (like a function) moves from a string of text into an LLVM IR entity.

**Compilation Entity Flow**
```mermaid
graph TD
    subgraph "Frontend (Parsing)"
        A["lexer.c"] -->|"Tokens"| B["parse_global.c"]
        B -->|"parse_func_definition"| C["Decl (Function)"]
    end

    subgraph "Middle-end (Sema)"
        C --> D["sema_decls.c"]
        D -->|"sema_analyse_func"| E["Validated Decl"]
        E --> F["sema_stmts.c"]
        F -->|"sema_analyse_statement_inner"| G["Typed AST"]
    end

    subgraph "Backend (LLVM)"
        G --> H["llvm_codegen_function.c"]
        H -->|"llvm_emit_func"| I["LLVMValueRef (Function)"]
        I --> J["LLVM IR"]
    end
```
Sources: [src/compiler/parse_global.c:17](), [src/compiler/sema_decls.c:7](), [src/compiler/sema_stmts.c:51](), [src/compiler/llvm_codegen_function.c:1]().

### Expression Resolution Flow
This diagram maps the natural language concept of "Evaluating an Expression" to the specific internal functions that handle it.

**Expression Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Space"
        Input["x + y"]
    end

    subgraph "Code Entity Space"
        Input --> P["parse_expr()"]
        P -->|"BinaryOp"| S["sema_expr_analyse_binary()"]
        S -->|"Type Check"| C["cast_implicit()"]
        C -->|"Codegen"| G["llvm_emit_binary()"]
    end
```
Sources: [src/compiler/parse_expr.c:173](), [src/compiler/sema_expr.c:57](), [src/compiler/sema_casts.c:48](), [src/compiler/llvm_codegen_expr.c:41]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Context | Pointer |
| :--- | :--- | :--- | :--- |
| **CT** | Compile-Time | Functions or variables evaluated during compilation. | `TOKEN_CT_IF` [src/compiler/parse_global.c:65]() |
| **Sema** | Semantic Analysis | The stage of type checking and symbol resolution. | `SemaContext` [src/compiler/compiler_internal.h:113]() |
| **Codegen** | Code Generation | Translating AST to LLVM IR or C code. | `llvm_codegen.c` [src/compiler/llvm_codegen.c:1]() |
| **Xtor** | Constructor/Destructor | Functions that run at program start/end. | `llvm_emit_xtor` [src/compiler/llvm_codegen.c:107]() |
| **ABI** | Application Binary Interface | Rules for function calls and data layout. | `ABI` enum [src/compiler/target.h:100-109]() |
| **SZ** | Size | The signed integer type used for sizes/indices. | `ArrayIndex` [src/compiler/compiler_internal.h:18]() |

Sources:
[src/compiler/compiler_internal.h:18]()
[src/compiler/compiler_internal.h:113]()
[src/compiler/llvm_codegen.c:1]()
[src/compiler/llvm_codegen.c:107]()
[src/compiler/parse_global.c:65]()
[src/compiler/target.h:100-109]()

---

## ABI and Calling Conventions
C3 supports multiple ABIs to ensure compatibility with C. The implementation is architecture-specific.
*   **Direct**: Argument passed directly in a register [src/compiler/target.h:102]().
*   **Indirect**: Argument passed via a pointer (usually for large structs) [src/compiler/target.h:106]().
*   **Coerce**: Forcing a type into a different LLVM type (e.g., a struct into an `i64`) to match C's register usage [src/compiler/target.h:104]().

Sources: [src/compiler/target.h:100-109]().