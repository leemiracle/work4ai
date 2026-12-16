<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [extra/CHANGES.txt](extra/CHANGES.txt)
- [extra/ImportAll.hx](extra/ImportAll.hx)
- [extra/all.hxml](extra/all.hxml)
- [extra/doc.hxml](extra/doc.hxml)
- [extra/images/Readme.png](extra/images/Readme.png)
- [extra/release-checklist.txt](extra/release-checklist.txt)
- [src-json/define.json](src-json/define.json)
- [src/codegen/dump.ml](src/codegen/dump.ml)
- [src/compiler/args.ml](src/compiler/args.ml)
- [src/compiler/compiler.ml](src/compiler/compiler.ml)
- [src/compiler/generate.ml](src/compiler/generate.ml)
- [src/compiler/haxe.ml](src/compiler/haxe.ml)
- [src/compiler/server/server.ml](src/compiler/server/server.ml)
- [src/compiler/server/serverCompilationContext.ml](src/compiler/server/serverCompilationContext.ml)
- [src/context/common.ml](src/context/common.ml)
- [src/context/parallel.ml](src/context/parallel.ml)
- [src/core/define.ml](src/core/define.ml)
- [src/core/globals.ml](src/core/globals.ml)
- [src/core/meta.ml](src/core/meta.ml)
- [src/generators/gctx.ml](src/generators/gctx.ml)
- [src/generators/genphp7.ml](src/generators/genphp7.ml)
- [src/prebuild.ml](src/prebuild.ml)
- [std/eval/vm/Context.hx](std/eval/vm/Context.hx)
- [std/haxe/display/Display.hx](std/haxe/display/Display.hx)
- [std/js/Syntax.hx](std/js/Syntax.hx)
- [std/php/Generator.hx](std/php/Generator.hx)
- [std/php/Syntax.hx](std/php/Syntax.hx)
- [std/php/Syntax.macro.hx](std/php/Syntax.macro.hx)
- [tests/display/src/cases/Issue8712.hx](tests/display/src/cases/Issue8712.hx)
- [tests/unit/.vscode/settings.json](tests/unit/.vscode/settings.json)
- [tests/unit/README.md](tests/unit/README.md)
- [tests/unit/compile-jvm-only.hxml](tests/unit/compile-jvm-only.hxml)
- [tests/unit/compile-jvm.hxml](tests/unit/compile-jvm.hxml)
- [tests/unit/src/unit/TestPhp.hx](tests/unit/src/unit/TestPhp.hx)
- [tests/unit/src/unit/TestSyntaxModule.hx](tests/unit/src/unit/TestSyntaxModule.hx)
- [tests/unit/src/unit/issues/Issue12539.hx](tests/unit/src/unit/issues/Issue12539.hx)
- [tests/unit/src/unit/issues/Issue7590.hx](tests/unit/src/unit/issues/Issue7590.hx)
- [tests/unit/src/unit/issues/Issue8053.hx](tests/unit/src/unit/issues/Issue8053.hx)
- [tests/unit/src/unit/issues/Issue9737.hx](tests/unit/src/unit/issues/Issue9737.hx)
- [tests/unit/src/unit/issues/Issue9836.hx](tests/unit/src/unit/issues/Issue9836.hx)

</details>



The Haxe Compiler is a high-performance, multi-target tool that transforms Haxe source code into various target languages and bytecodes. It is written in OCaml and features a sophisticated type system, a compile-time macro engine, and an optimization pipeline.

## Purpose and Scope

This page introduces the high-level architecture and execution flow of the compiler. It serves as an entry point to more specialized documentation:

- For the internal structure and pipeline stages, see [Architecture](#1.1).
- For instructions on setting up the OCaml environment and compiling the compiler, see [Build System](#1.2).

## High-Level Architecture

The Haxe compiler follows a multi-stage pipeline. It transitions from raw source text to a syntactic Abstract Syntax Tree (AST), then to a semantically rich Typed AST (TAST), and finally to target-specific output.

```mermaid
flowchart TD
    subgraph "Frontend"
        Source["Haxe Source Code"] --> Parser["Parser (Grammar/Lexer)"]
        Parser --> AST["Ast.expr (Syntactic AST)"]
    end

    subgraph "Middle-end (Type System)"
        AST --> Typer["Typer (Typecore/Typeload)"]
        Typer <--> Macros["Macro System (Eval Interpreter)"]
        Typer --> TAST["Type.texpr (Typed AST)"]
    end

    subgraph "Backend"
        TAST --> Filters["Filters/Optimization (Dce/Analyzer)"]
        Filters --> CodeGen["Code Generation (src/generators)"]
        
        CodeGen --> JS["JavaScript (genjs.ml)"]
        CodeGen --> CPP["C++ (gencpp)"]
        CodeGen --> JVM["JVM Bytecode (genjvm.ml)"]
        CodeGen --> HL["HashLink (genhl.ml)"]
        CodeGen --> Others["PHP/Python/Lua"]
    end
```
Sources: [src/context/common.ml:128-160](), [src/compiler/compiler.ml:73-158](), [README.md:14-31]()

## Key Concepts

### The Compiler Context (`Common.context`)
The `context` object is the central state holder for a compilation unit. It stores compiler flags (`defines`), class paths, loaded modules, and the current compilation stage.

- **Stages**: The compiler progresses through defined stages in the `compiler_stage` enum, such as `CInitialized`, `CTypingDone`, and `CGenerationDone` [src/context/common.ml:128-144]().
- **Callbacks**: Subsystems can register hooks via the `compiler_callbacks` class to run at specific points, such as `add_after_typing` or `add_after_generation` [src/context/common.ml:55-88]().
- **Defines**: Conditional compilation flags are managed through the `define` type, allowing for platform-specific logic and feature toggles [src/core/define.ml:4-7]().

### The Type System
Haxe uses a strong static type system. The `Typer` transforms the syntactic `Ast.expr` into a `Type.texpr`.
- **Modules**: Code is organized into modules (`module_def`), which contain one or more types (`module_type`) [src/context/common.ml:167-189]().
- **Platforms**: The compiler adjusts its behavior based on the `platform` variant (e.g., `Js`, `Cpp`, `Jvm`, `Hl`, `Eval`) [src/core/globals.ml:41-53]().

### Compilation Pipeline
The main entry point in `haxe.ml` coordinates the process, whether running as a standalone command or via a persistent compilation server [src/compiler/haxe.ml:129-139]().

| Phase | Description | Key Entities |
| :--- | :--- | :--- |
| **Initialization** | Parsing CLI arguments and setting up the `context`. | `Args.parse_args` [src/compiler/haxe.ml:119](), `Setup.initialize_target` [src/compiler/compiler.ml:73]() |
| **Typing** | Resolving types, checking inheritance, and expression typing. | `TyperEntry.create` [src/compiler/compiler.ml:175](), `Typecore`, `Typeload` |
| **Macros** | Executing Haxe code at compile time via the `eval` interpreter. | `eval` [src/core/globals.ml:52](), `MacroContext` |
| **Optimization** | Dead Code Elimination (DCE) and tree transformations. | `CDceStart` [src/context/common.ml:139](), `CAnalyzerStart` [src/context/common.ml:135]() |
| **Generation** | Emitting the final source code or bytecode. | `CGenerationStart` [src/context/common.ml:159](), `genphp7.ml` [src/generators/genphp7.ml:1]() |

Sources: [src/compiler/compiler.ml:73-177](), [src/context/common.ml:128-144](), [src/compiler/haxe.ml:82-139]()

## Target Support

Haxe supports a wide array of targets, each handled by a specific generator.

```mermaid
graph LR
    TAST["Type.texpr (Typed AST)"] --> G_JS["genjs.ml"]
    TAST --> G_PHP["genphp7.ml"]
    TAST --> G_CPP["gencpp (External)"]
    TAST --> G_JVM["genjvm.ml"]
    TAST --> G_HL["genhl.ml"]
    TAST --> G_EVAL["eval (Interpreter)"]
    
    G_JS --> "JavaScript (ES5/ES6)"
    G_PHP --> "PHP 7.0+"
    G_JVM --> "JVM Bytecode"
    G_HL --> "HashLink Bytecode/.c"
    G_EVAL --> "Macro Execution/Interp"
```
Sources: [src/compiler/compiler.ml:85-158](), [src/generators/genphp7.ml:1-10](), [README.md:20-31](), [src/core/globals.ml:41-53]()

## Server Mode and IDE Services
To provide fast feedback for IDEs, the compiler can run as a persistent background process using `--wait` [src/compiler/haxe.ml:144-150](). It maintains a `server_cache` to store parsed files and typed modules, allowing for incremental compilation. It also provides JSON-RPC services for completion and diagnostics [extra/CHANGES.txt:63-65]().

Sources: [src/compiler/haxe.ml:143-158](), [src/compiler/compiler.ml:15-21](), [src/context/common.ml:34-53]()

---

For more details, see the child pages:
- [Architecture](#1.1) — Detailed breakdown of the compilation phases and the `Common.context`.
- [Build System](#1.2) — How to compile the compiler from source and manage dependencies.

---

