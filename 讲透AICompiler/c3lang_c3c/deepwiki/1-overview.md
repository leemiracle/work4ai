<!-- source: DeepWiki mcp.deepwiki.com · repo c3lang/c3c · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [releasenotes.md](releasenotes.md)
- [src/compiler/compiler.h](src/compiler/compiler.h)
- [src/compiler/compiler_internal.h](src/compiler/compiler_internal.h)
- [src/compiler/copying.c](src/compiler/copying.c)
- [src/compiler/enums.h](src/compiler/enums.h)
- [src/compiler/expr.c](src/compiler/expr.c)
- [src/compiler/llvm_codegen_expr.c](src/compiler/llvm_codegen_expr.c)
- [src/compiler/parse_expr.c](src/compiler/parse_expr.c)
- [src/compiler/parse_global.c](src/compiler/parse_global.c)
- [src/compiler/parse_stmt.c](src/compiler/parse_stmt.c)
- [src/compiler/sema_casts.c](src/compiler/sema_casts.c)
- [src/compiler/sema_decls.c](src/compiler/sema_decls.c)
- [src/compiler/sema_expr.c](src/compiler/sema_expr.c)
- [src/compiler/sema_liveness.c](src/compiler/sema_liveness.c)
- [src/compiler/sema_stmts.c](src/compiler/sema_stmts.c)
- [src/compiler/tokens.c](src/compiler/tokens.c)
- [src/main.c](src/main.c)
- [src/utils/file_utils.c](src/utils/file_utils.c)
- [src/utils/lib.h](src/utils/lib.h)
- [src/utils/stringutils.c](src/utils/stringutils.c)
- [src/version.h](src/version.h)

</details>



The C3 Compiler (`c3c`) is the reference implementation for the C3 programming language, a modern systems programming language designed to build upon the syntax and semantics of C while introducing higher-level conveniences like generics, modules, and semantic macros [README.md:4-43](). The current compiler version is `0.8.5` [src/version.h:1-2]().

The `c3c` compiler transforms C3 source code into machine code through a multi-stage compilation process. It is designed for high performance and full C ABI compatibility, allowing seamless integration with existing C projects [README.md:25-28](). The compiler supports multiple target platforms including Windows, macOS, Linux, OpenBSD, NetBSD [README.md:163-178](), and automated CI workflows [.github/workflows/main.yml:1-50]().

Sources: [README.md:1-43](), [src/version.h:1-2](), [.github/workflows/main.yml:1-50]()

## Architecture Overview

The compiler is written in C and follows a frontend/backend split. It primarily utilizes LLVM for optimization and machine code generation [CMakeLists.txt]().

### Compiler Pipeline

The following diagram illustrates the high-level flow from the entry point in `main.c` through the core compilation stages:

```mermaid
flowchart TD
    Main["main"] --> Init["compiler_init"]
    Init --> ParseOpts["parse_arguments"]
    ParseOpts --> CommandSwitch{build_options}
    
    CommandSwitch -- "COMMAND_COMPILE" --> CompileTarget["compile_target"]
    CommandSwitch -- "COMMAND_UNIT_TEST" --> UnitTest["compiler_tests"]
    
    subgraph "Compilation Subsystem"
        CompileTarget --> Lexer["compiler_lex"]
        Lexer --> Parser["parse_expr / parse_stmt"]
        Parser --> Sema["SemaContext"]
        Sema --> LLVMGen["llvm_codegen"]
    end
    
    LLVMGen --> Linker["linker_link"]
    Linker --> Binary["Executable / Library"]
```

The `compiler_init` function sets up the initial compiler state, including memory arenas for AST, expressions, declarations, and type information [src/compiler/compiler_internal.h:112](). The lexer performs lexical analysis, the parser constructs AST nodes [src/compiler/parse_global.c:45-87](), semantic analysis uses `SemaContext` [src/compiler/sema_expr.c:5](), and LLVM code generation produces LLVM IR [src/compiler/llvm_codegen_expr.c:67-73]().

Sources: [src/compiler/compiler_internal.h:112](), [src/compiler/parse_global.c:45-87](), [src/compiler/sema_expr.c:5](), [src/compiler/llvm_codegen_expr.c:67-73]()

For a deeper dive into the internal pipeline stages, see [Architecture](#1.1).

### Compiler State and Execution

The execution starts by initializing global memory and symbol tables before dispatching specific build commands [src/compiler/enums.h:53-60](). The compiler uses a `BuildOptions` structure to manage configuration settings [src/compiler/enums.h](). The global `CompilerState` struct holds the overall compilation state, including memory arenas (`Vmem`) for AST, expressions, declarations, and type metadata [src/compiler/compiler_internal.h]().

Sources: [src/compiler/enums.h:53-60](), [src/compiler/compiler_internal.h]()

## Build and Infrastructure

The `c3c` project uses CMake as its primary build system [CMakeLists.txt](). 

### Continuous Integration
The compiler is continuously tested across multiple environments using GitHub Actions:
*   **Windows**: MSVC and MSYS2 environments [.github/workflows/main.yml:48-118]().
*   **Linux/macOS**: Native and cross-compilation target validation [.github/workflows/main.yml:1-50]().

Sources: [.github/workflows/main.yml:1-118]()

For detailed instructions on setting up the environment and building the compiler from source, see [Building from Source](#1.2).

## Project Layout

The codebase is organized into several key directories:

*   `src/`: The core compiler source code.
    *   `src/compiler/`: Lexer, parser (`parse_global.c`, `parse_expr.c`), semantic analyzer (`sema_expr.c`, `sema_decls.c`, `sema_casts.c`), and code generators (`llvm_codegen_expr.c`).
    *   `src/build/`: Logic for project management and build targets.
    *   `src/utils/`: General purpose library code used by the compiler.
*   `lib/std/`: The C3 standard library modules.
*   `resources/`: Examples, installer scripts, and test fragments.

Sources: [src/compiler/parse_global.c:1-30](), [src/compiler/sema_expr.c:1-25](), [src/compiler/llvm_codegen_expr.c:1-15]()

---

## Child Pages

For more detailed information, refer to the child pages:
- [Architecture](#1.1) — High-level architecture, compilation pipeline, and major subsystems.
- [Building from Source](#1.2) — CMake configuration, dependencies, Docker builds, and Nix flake support.
- [Examples and Sample Projects](#1.3) — Tour of `resources/` including raylib, emscripten, rosettacode samples, and `project.json` schema.

Sources: [README.md:1-172]()

---

