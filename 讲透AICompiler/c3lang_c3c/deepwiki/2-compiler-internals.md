<!-- source: DeepWiki mcp.deepwiki.com · repo c3lang/c3c · page 2 Compiler Internals · fetched 2026-11-17 -->

# Compiler Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/compiler/llvm_codegen_expr.c](src/compiler/llvm_codegen_expr.c)
- [src/compiler/parse_expr.c](src/compiler/parse_expr.c)
- [src/compiler/parse_global.c](src/compiler/parse_global.c)
- [src/compiler/parse_stmt.c](src/compiler/parse_stmt.c)
- [src/compiler/sema_casts.c](src/compiler/sema_casts.c)
- [src/compiler/sema_decls.c](src/compiler/sema_decls.c)
- [src/compiler/sema_expr.c](src/compiler/sema_expr.c)
- [src/compiler/sema_liveness.c](src/compiler/sema_liveness.c)
- [src/compiler/sema_stmts.c](src/compiler/sema_stmts.c)
- [src/compiler/target.c](src/compiler/target.c)
- [src/compiler/target.h](src/compiler/target.h)
- [src/compiler/tokens.c](src/compiler/tokens.c)
- [src/version.h](src/version.h)

</details>



Overview of the internal components and processes of the C3 compiler (`c3c`). The compiler is a high-performance tool written in C that transforms C3 source code into executable binaries, primarily using LLVM as a backend. It is designed around a multi-pass architecture that emphasizes efficient memory management through arenas and robust semantic validation. The current version of the compiler is `0.8.5` [src/version.h:1]().

This page serves as a high-level parent guide. For deep technical details, refer to the child pages covering parsing, semantic analysis, code generation, the type system, ABI compatibility, diagnostics, and the compiler driver.

## Compilation Pipeline

The compilation process is managed by `CompilerState` [src/compiler/compiler.c:21]() and proceeds through several distinct phases. The entry point for initialization is `compiler_init` [src/compiler/compiler.c:48](), which sets up global contexts and memory arenas.

```mermaid
flowchart TD
    SourceCode["SourceCode (.c3, .c3t, .c3i)"] --> Lexer["lexer_next_token()"]
    Lexer --> Parser["parse_unit()"]
    Parser --> AST["AST / Expr / Decl Arenas"]

    subgraph "SemanticAnalysis (sema_passes.c)"
        AST --> Sema["sema_analyse()"]
        Sema --> Pass1["Module/Import Discovery"]
        Pass1 --> Pass2["Global Symbol Registration"]
        Pass2 --> Pass3["Type/Function Resolution"]
        Pass3 --> Pass4["Body Analysis & Type Checking"]
    end

    Pass4 --> Backend["Backend Selection"]

    subgraph "CodeGeneration"
        Backend --> LLVM["llvm_codegen()"]
        Backend --> TB["tilde_codegen()"]
        Backend --> CBackend["C Backend (via LLVM)"]
    end

    LLVM --> ObjectFiles["ObjectFiles (.o / .obj)"]
    TB --> ObjectFiles
    CBackend --> ObjectFiles

    ObjectFiles --> Linker["assemble_link_arguments()"]
    Linker --> Executable["Binary Output"]
```
Sources: [src/compiler/compiler.c:48-142](), [src/compiler/linker.c:21-52](), [src/version.h:1]()

Each stage transforms the program representation:
1.  **Lexing**: Performed via `lexer_next_token` [src/compiler/compiler.c:133](), converting files into token streams.
2.  **Parsing**: Recursive-descent parsing builds the AST, utilizing `ast_arena`, `expr_arena`, and `decl_arena` [src/compiler/compiler.c:90-95](). For details, see [Parsing and Lexical Analysis](#2.1).
3.  **Semantic Analysis**: A multi-pass process that validates types, resolves names, and evaluates constants. For details, see [Semantic Analysis](#2.2).
4.  **Code Generation**: Translates the AST into target-specific IR. While LLVM is the primary backend [src/compiler/compiler.c:157](), a Tilde (TB) backend is also supported [src/compiler/compiler.c:169](). For details, see [LLVM Code Generation](#2.3).
5.  **Linking**: The `linker.c` component assembles arguments for system linkers or `lld` to produce the final output [src/compiler/linker.c:22]().

Sources: [src/compiler/compiler.c:48-142](), [src/compiler/linker.c:21-52](), [src/version.h:1]()

## Core Data Structures and Memory

The compiler uses a data-oriented approach to memory, utilizing `Vmem` arenas to minimize allocation overhead and improve cache locality.

### Memory Arenas
The compiler initializes several specialized arenas in `compiler_init` [src/compiler/compiler.c:90-99]():
*   `ast_arena`: Stores statement nodes (`Ast`).
*   `expr_arena`: Stores expression nodes (`Expr`).
*   `decl_arena`: Stores declaration nodes (`Decl`).
*   `type_info_arena`: Stores type information metadata.
*   `sourceloc_arena`: Stores source location mapping.

### Global State Mapping
The `GlobalContext` [src/compiler/compiler.c:75]() maintains the state of the entire compilation unit, including modules and symbol tables.

```mermaid
classDiagram
    class CompilerState {
        +GlobalContext context
        +BuildOptions build
        +Platform platform
        +Vmem ast_arena
        +Vmem expr_arena
        +Vmem decl_arena
        +Vmem type_info_arena
        +Vmem sourceloc_arena
    }

    class GlobalContext {
        +HashTable modules
        +DeclTable symbols
        +PathTable path_symbols
        +Module* core_module
        +int errors_found
        +uint32_t generic_id_counter
    }

    class Module {
        +const char* name
        +DeclTable symbols
        +CompilationUnit** units
        +Decl** generic_sections
    }

    CompilerState "1" *-- "1" GlobalContext : contains
    GlobalContext "1" *-- "many" Module : tracks
    Module "1" *-- "many" DeclTable : maps symbols
    Module "1" *-- "many" Decl : generic_sections
```
Sources: [src/compiler/compiler.c:21-27](), [src/compiler/compiler.c:75-86](), [src/compiler/compiler.c:90-99](), [src/compiler/compiler_internal.h:187]()

---

## Subsystem Overview and Child Pages

- ### 2.1 Parsing and Lexical Analysis
  Describes the parsing process, token recognition, and AST construction. Covers the lexer, recursive-descent parser, grammar specification, and the `parser_internal.h` interface. For details, see [Parsing and Lexical Analysis](#2.1).
  Sources: [src/compiler/parse_global.c:1-45]()

- ### 2.2 Semantic Analysis
  Explains how the compiler performs type checking, symbol resolution, name resolution, initializer analysis, constant evaluation, and enforces language rules. Covers the multi-pass pipeline and `SemaContext`. For details, see [Semantic Analysis](#2.2).
  Sources: [src/compiler/sema_expr.c:1-30](), [src/compiler/sema_decls.c:1-51]()

- ### 2.3 LLVM Code Generation
  Describes how the compiler translates the AST into LLVM IR for further compilation. Covers `GenContext`, `BEValue`, statement/expression lowering, module emission, store/load, builtins, and the C backend alternative. For details, see [LLVM Code Generation](#2.3).
  Sources: [src/compiler/llvm_codegen_expr.c:67-82]()

- ### 2.4 Type System
  Details the implementation of the type system, including built-in types, canonical types, type caching, structural equivalence, type promotion rules, and LLVM type mapping. For details, see [Type System](#2.4).
  Sources: [src/compiler/sema_casts.c:110-124]()

- ### 2.5 C ABI Compatibility
  Explains how the compiler ensures compatibility with the C Application Binary Interface across different platforms (x86-64, AArch64, RISC-V, Win64, x86, WASM). Covers `ABIArgInfo`, calling conventions, and inline assembly. For details, see [C ABI Compatibility](#2.5).
  Sources: [src/compiler/enums.h:212-257]()

- ### 2.6 Compiler Driver, Build Targets and Linking
  Describes the `c3c` driver: CLI option parsing, `project.json` handling, `.c3l` library resolution, target/platform configuration, linker invocation, project creation, and output modes (headers, docgen, JSON output). For details, see [Compiler Driver, Build Targets and Linking](#2.6).
  Sources: [src/build/build_options.c:50-110]()

- ### 2.7 Diagnostics and Compiler Utilities
  Covers error/warning reporting in `diagnostics.c` plus the `src/utils` support layer: arena allocators, virtual memory, string/scratch buffers, file utilities, task queue, MSVC/SDK discovery, and unzipping. For details, see [Diagnostics and Compiler Utilities](#2.7).
  Sources: [src/compiler/compiler_internal.h:64-76]()

---

