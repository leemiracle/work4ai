# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-json/define.json](src-json/define.json)
- [src/codegen/dump.ml](src/codegen/dump.ml)
- [src/compiler/args.ml](src/compiler/args.ml)
- [src/compiler/compiler.ml](src/compiler/compiler.ml)
- [src/compiler/generate.ml](src/compiler/generate.ml)
- [src/compiler/haxe.ml](src/compiler/haxe.ml)
- [src/compiler/server/server.ml](src/compiler/server/server.ml)
- [src/compiler/server/serverCompilationContext.ml](src/compiler/server/serverCompilationContext.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/common.ml](src/context/common.ml)
- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/context/parallel.ml](src/context/parallel.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/define.ml](src/core/define.ml)
- [src/core/meta.ml](src/core/meta.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/generators/gctx.ml](src/generators/gctx.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [src/prebuild.ml](src/prebuild.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [std/haxe/display/Display.hx](std/haxe/display/Display.hx)
- [tests/display/src/cases/Issue8712.hx](tests/display/src/cases/Issue8712.hx)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)

</details>



This document describes the high-level architecture of the Haxe compiler, detailing the lifecycle of a compilation request, the internal representation of code, and the central state management.

## Compilation Pipeline

The Haxe compiler operates as a multi-stage pipeline. The transition between stages is managed by the `compiler_stage` type, which tracks progress from initial context creation to final code generation.

### Pipeline Overview Diagram

```mermaid
flowchart TD
    subgraph "Frontend (Syntax)"
        A["Parser (ParserEntry.parse_string)"] -->|"Ast.expr (AST)"| B["Macro System (Eval/Interp)"]
    end

    subgraph "Middle-end (Typing)"
        B -->|"Typer (TyperEntry.create)"| C["Type Checking & Inference"]
        C -->|"Type.texpr (Typed AST)"| D["Optimization (Analyzer.apply)"]
    end

    subgraph "Backend (Generation)"
        D --> E["Filters (Filters.run)"]
        E --> F["DCE (Dce.run)"]
        F --> G["Code Generation (gen*.ml)"]
    end

    Common["Common.context"] -.-> A & C & D & G
```

Sources: [src/context/common.ml:128-144](), [src/compiler/compiler.ml:175-176](), [src/typing/typerEntry.ml:1-10]()

### Compilation Stages
The compiler moves through explicit stages defined in `common.ml`:
1.  **`CCreated` / `CInitialized`**: Context is created and initialized from CLI arguments [src/context/common.ml:129-130]().
2.  **`CInitMacrosStart` / `Done`**: Initialization macros (passed via `--macro`) are executed. At this point, the compilation signature is locked [src/context/common.ml:131-132]().
3.  **`CTypingDone`**: The Typer has finished processing all modules. `com.types` and `com.modules` are fully populated [src/context/common.ml:133]().
4.  **`CFilteringStart` / `Done`**: Target-specific transformations and tree-shaking occur [src/context/common.ml:134-141]().
5.  **`CGenerationStart` / `Done`**: The typed and filtered AST is passed to the specific backend (e.g., `genjs.ml`, `gencpp.ml`) [src/context/common.ml:142-143]().

## The Central Context (`Common.context`)

The `Common.context` object (referred to as `com`) is the primary state container. It is complemented by the `typer` context (`ctx`), which handles the active typing state.

### Key Data Structures

| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| **Global Context** | `Common.context` | Holds defines, class paths, and the module lookup table [src/context/common.ml:237-317](). |
| **Typer Context** | `Typecore.typer` | Contains the active module (`typer_module`), class (`typer_class`), and field (`typer_field`) being typed [src/context/typecore.ml:159-174](). |
| **Module LUT** | `Common.module_lut` | A lookup table managing `module_def` and mapping types to modules [src/context/common.ml:167-205](). |
| **Callbacks** | `Common.compiler_callbacks` | Registration points for macro hooks like `after_typing` or `on_generate` [src/context/common.ml:55-106](). |

Sources: [src/context/common.ml:55-205](), [src/context/typecore.ml:159-174]()

## Data Flow: From AST to TAST

The compiler maintains a strict distinction between the **AST** (Abstract Syntax Tree) and the **TAST** (Typed Abstract Syntax Tree).

### 1. Parsing (AST)
The parser processes source files into `Ast.expr`. This representation is purely syntactic. The `ParserEntry` module handles the entry points for parsing strings or files [src/typing/macroContext.ml:172-182]().

### 2. Typing (TAST)
The Typer (`typer.ml`) converts `Ast.expr` into `Type.texpr`.
- **Module Loading**: `TypeloadModule` creates the module structure and types before fields are processed [src/typing/typeloadModule.ml:62-75]().
- **Field Initialization**: `TypeloadFields` handles the building of class fields, checking modifiers, and generating constructors for `@:structInit` [src/typing/typeloadFields.ml:174-191]().
- **Expression Typing**: `type_ident_raise` and related functions resolve identifiers to typed nodes like `TLocal`, `TField`, or `TTypeExpr` [src/typing/typer.ml:204-215]().

### 3. Optimization and Analysis
The Analyzer transforms the TAST into a graph of `BasicBlock` entities for optimization [src/optimization/analyzer.ml:47-58]().
- **SSA Conversion**: The `Ssa` module renames variables to ensure Single Static Assignment property [src/optimization/analyzer.ml:142-155]().
- **DataFlow**: A framework for propagation optimizations (e.g., constant folding) [src/optimization/analyzer.ml:213-220]().

Sources: [src/typing/typer.ml:204-225](), [src/optimization/analyzer.ml:46-184](), [src/typing/typeloadModule.ml:62-100]()

## Macro Architecture

Macros execute Haxe code at compile-time using the `Eval` interpreter. They interact with the compiler through the `MacroApi`.

### Macro Execution Flow

```mermaid
sequenceDiagram
    participant T as Typecore.typer
    participant MC as MacroContext
    participant API as MacroApi.compiler_api
    participant E as Eval (Interpreter)
    
    T->>MC: do_macro (path, args)
    MC->>E: Interp.call_stack
    E->>API: get_com() / get_type()
    API-->>E: return Common.context data
    E->>MC: Return result
    MC->>T: MSuccess (Ast.expr)
```

The `MacroApi` provides functions to manipulate the compiler state, such as `define_type`, `type_expr`, and `on_generate` [src/macro/macroApi.ml:23-75]().

Sources: [src/typing/macroContext.ml:28-34](), [src/typing/macroContext.ml:98-160](), [src/macro/macroApi.ml:23-75]()

## Server and Display Services

In persistent mode (`--wait`), the compiler uses a `compilation_server` to cache modules and speed up subsequent requests.

- **Module Caching**: The `module_lut` in `Common.context` stores typed modules. The server invalidates these based on file system changes [src/context/common.ml:167-185]().
- **Display Services**: Specialized typing modes (managed in `Typecore.macro_mode`) provide metadata for IDEs, such as field completion or type information [src/context/typecore.ml:43-48]().
- **Diagnostics**: Errors are collected and can be emitted as JSON-RPC messages during the `RMDiagnostics` report mode [src/compiler/compiler.ml:15-20]().

Sources: [src/compiler/compiler.ml:22-38](), [src/context/common.ml:167-190](), [src/context/typecore.ml:43-48]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [README.md](README.md)
- [WinSetup.ps1](WinSetup.ps1)
- [extra/BUILDING.md](extra/BUILDING.md)
- [extra/ImportAll.hx](extra/ImportAll.hx)
- [extra/all.hxml](extra/all.hxml)
- [extra/choco/haxe.nuspec](extra/choco/haxe.nuspec)
- [extra/doc.hxml](extra/doc.hxml)
- [extra/images/Readme.png](extra/images/Readme.png)
- [extra/installer.nsi](extra/installer.nsi)
- [extra/mac-installer/scripts/haxe-postinstall.sh](extra/mac-installer/scripts/haxe-postinstall.sh)
- [extra/mac-installer/scripts/haxe-preinstall.sh](extra/mac-installer/scripts/haxe-preinstall.sh)
- [extra/mac-installer/scripts/install.sh](extra/mac-installer/scripts/install.sh)
- [extra/mac-installer/scripts/neko-postinstall.sh](extra/mac-installer/scripts/neko-postinstall.sh)
- [extra/mac-installer/scripts/neko-preinstall.sh](extra/mac-installer/scripts/neko-preinstall.sh)
- [extra/release-checklist.txt](extra/release-checklist.txt)
- [haxe.opam](haxe.opam)
- [src/dune](src/dune)
- [std/eval/luv/FsEvent.hx](std/eval/luv/FsEvent.hx)
- [std/eval/luv/Resource.hx](std/eval/luv/Resource.hx)
- [tests/RunCi.hx](tests/RunCi.hx)
- [tests/runci/Deployment.hx](tests/runci/Deployment.hx)
- [tests/unit/.vscode/settings.json](tests/unit/.vscode/settings.json)
- [tests/unit/README.md](tests/unit/README.md)
- [tests/unit/compile-jvm-only.hxml](tests/unit/compile-jvm-only.hxml)
- [tests/unit/compile-jvm.hxml](tests/unit/compile-jvm.hxml)
- [tests/unit/compile-lua.hxml](tests/unit/compile-lua.hxml)
- [tests/unit/src/RunSauceLabs.hx](tests/unit/src/RunSauceLabs.hx)
- [tests/unit/src/unit/Test.hx](tests/unit/src/unit/Test.hx)
- [tests/unit/src/unit/TestNaN.hx](tests/unit/src/unit/TestNaN.hx)
- [tests/unit/src/unit/issues/Issue12539.hx](tests/unit/src/unit/issues/Issue12539.hx)
- [tests/unit/src/unit/issues/Issue9737.hx](tests/unit/src/unit/issues/Issue9737.hx)
- [tests/unit/src/unit/issues/Issue9836.hx](tests/unit/src/unit/issues/Issue9836.hx)

</details>



This page explains how to build the Haxe compiler from source code and describes the inner workings of the Haxe build system. This document focuses on the build infrastructure itself rather than the compiler internals. For information about the compiler architecture, see [Architecture](#1.1).

## Overview

The Haxe compiler is primarily written in OCaml and uses a combination of OCaml's `dune` build system along with `make`-based orchestration to create a cross-platform build process. The build system handles compiling the Haxe compiler, its standard library, and auxiliary tools like `haxelib`.

### Build System Component Interaction

The following diagram illustrates how the various build tools and source entities interact to produce the final distribution.

```mermaid
flowchart TB
    subgraph "Haxe Build System"
        direction TB
        Makefile["Makefile / Makefile.win"] -- "triggers" --> Dune["dune (OCaml Build)"]
        Makefile -- "builds" --> Haxelib["extra/haxelib_src (Haxelib Tool)"]
        Dune -- "builds" --> HaxeExe["src/haxe.ml (Compiler Binary)"]
        Makefile -- "packages" --> Packages["Distribution Packages (out/)"]
        Prebuild["src/prebuild.ml"] -- "generates" --> Generated["libs.sexp"]
        Generated -- "included in" --> HaxeExe
        HaxeExe -- "packaged in" --> Packages
        Haxelib -- "packaged in" --> Packages
        StdLib["std/ (Standard Library)"] -- "packaged in" --> Packages
    end
```

Sources: [Makefile:1-32](), [Makefile.win:1-10](), [src/dune:1-57]()

## Build Dependencies

### Required Dependencies

To build Haxe from source, the environment must satisfy specific language and library requirements.

| Dependency | Purpose | Notes |
|------------|---------|-------|
| OCaml | Compiler implementation language | Version 5.0 or higher [haxe.opam:22-22]() |
| opam | OCaml package manager | Used for dependency resolution [haxe.opam:1-1]() |
| dune | OCaml build system | Version 3.17 or higher [haxe.opam:24-24]() |
| Neko | Tool bootstrapping | Required for building `haxelib` [haxe.opam:33-33]() |
| make | Build orchestration | `Makefile` (Unix) or `Makefile.win` (Windows) [Makefile:1-1]() |
| C compiler | Native components | GCC, Clang, or MSVC [Makefile.win:29-31]() |
| Native Libs | PCRE2, zlib, mbedTLS | Core compiler features [haxe.opam:31-32]() |

Sources: [haxe.opam:21-41](), [Makefile:136-142]()

### OCaml Package Dependencies

The Haxe compiler depends on several OCaml libraries for parsing, utility functions, and system interaction. Key libraries include:
- `sedlex`: Lexer generation for `lexer.ml` [src/dune:30-30]()
- `ppx_parser`: Parser generation for `grammar.ml` [src/dune:31-31]()
- `xml-light`: XML processing [haxe.opam:26-26]()
- `luv`: Libuv bindings for asynchronous I/O [haxe.opam:34-34]()
- `domainslib`: Multicore support (requires OCaml 5+) [haxe.opam:37-37]()

Sources: [haxe.opam:21-41](), [src/dune:18-34]()

## Build Pipeline

The build process is orchestrated by `make` and `dune`.

```mermaid
flowchart LR
    A["opam install --deps-only"] --> B["make prebuild"]
    B --> C["dune build src/haxe.exe"]
    C --> D["make haxelib"]
    D --> E["RunCi.hx (Tests)"]
    E --> F["make package_bin"]

    subgraph "Execution Context"
        B -- "Generates libs.sexp" --> C
        C -- "Used to compile haxelib" --> D
    end
```

Sources: [Makefile:66-71](), [Makefile.win:53-57](), [Makefile:145-146]()

### 1. Code Generation (Prebuild)
The `prebuild` executable is a standalone OCaml tool used to generate library link parameters based on the current platform and configuration. It specifically generates `libs.sexp` which is then included in the final `haxe` executable linking phase.

Sources: [src/dune:36-46](), [Makefile:27-27]()

### 2. Main Compilation
The compiler is built using `dune`. The `Makefile` wraps this call to ensure the profile is set to `release` and the resulting binary is moved to the root directory.

```bash
dune build --profile release src/haxe.exe
cp -f _build/default/src/haxe.exe ./haxe
```

Sources: [Makefile:68-70](), [src/dune:48-57]()

### 3. Haxelib Bootstrapping
`haxelib` is the Haxe library manager. It is written in Haxe and requires a functional `haxe` compiler to build itself.
1. The compiler built in step 2 is used to compile `extra/haxelib_src/client.hxml`. [Makefile:106-107]()
2. `nekotools boot` is used to create the executable wrapper around the resulting Neko bytecode (`run.n`). [Makefile:108-108]()
3. On Unix, a C wrapper (`run.c`) is compiled and linked with `libneko`. [Makefile:109-109]()

Sources: [Makefile:105-109](), [Makefile.win:53-57]()

## Platform-Specific Build Details

### Windows (MSVC/Mingw)
Windows builds use `Makefile.win`. It handles the complexity of linking native DLLs like `zlib1.dll`, `libpcre2-8-0.dll`, and `libmbedtls.dll`. It also supports building with MSVC via the `MSVC=1` flag, which changes `NATIVE_LIBS` to use `.lib` and `.obj` files.

Sources: [Makefile.win:1-50](), [Makefile.win:29-31]()

### macOS
The macOS build process assumes that `haxelib` and `neko` will be installed into the `INSTALL_DIR`. It sets `HAXELIB_LDFLAGS` with `-Wl,-rpath` to ensure the binary can find `libneko`.

Sources: [Makefile:95-103](), [Makefile:178-180]()

## Packaging and Distribution

The `package_bin` target (aliasing `package_unix` or `package_win`) automates the creation of release archives.

| Target | Artifact | Contents |
|--------|----------|----------|
| `package_unix` | `.tar.gz` | `haxe`, `haxelib`, `std/`, `LICENSE.txt` [Makefile:154-163]() |
| `package_win` | `.zip` | `haxe.exe`, `haxelib.exe`, `std/`, native DLLs [Makefile.win:62-75]() |
| `package_installer_mac` | `.tar.gz` | Installer scripts, Haxe, and Neko binaries [Makefile:192-212]() |
| `package_choco` | `.nupkg` | Chocolatey package for Windows [Makefile.win:77-86]() |

Sources: [Makefile:154-165](), [Makefile.win:62-86](), [Makefile:192-212]()

## Testing Infrastructure

The Haxe repository includes a comprehensive test runner, `RunCi.hx`, which manages the execution of unit tests across all supported targets.

### Test Targets in RunCi
`RunCi.main` parses arguments or the `TEST` environment variable to determine which targets to test. It calls specific runners in `runci.targets.*`:
- `Macro`: Compiler-side logic.
- `Js`, `Lua`, `Php`, `Python`: Scripting targets.
- `Cpp`, `Cppia`: Native C++ targets.
- `Jvm`: Java Virtual Machine.
- `Hl`: HashLink.

Sources: [tests/RunCi.hx:10-81](), [tests/RunCi.hx:56-79]()

### CI/CD Integration
The `RunCi` script is designed to run in CI environments (like GitHub Actions). It handles dependency installation via `haxelibInstallGit` and uses the `deploy()` function to manage artifacts after testing.

Sources: [tests/RunCi.hx:47-54](), [tests/RunCi.hx:90-90]()

## Advanced Configurations

- **Static Linking**: Controlled by the `STATICLINK` environment variable. When set to `1`, `dune` uses this to influence the generation of `libs.sexp`. [src/dune:43-46](), [Makefile:30-30]()
- **OCaml Plugins**: The `plugin` target builds OCaml-based compiler extensions into `.cmxs` files using `dune build plugins/$(PLUGIN)/$(PLUGIN).cmxs`. [Makefile:72-75]()
- **Revision Tracking**: The `COMMIT_SHA` and `COMMIT_DATE` are extracted via `git` commands in the `Makefile` to tag the generated packages. [Makefile:49-58]()

Sources: [Makefile:30-75](), [src/dune:42-57](), [Makefile:49-58]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.ml](src/codegen/codegen.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/abstract.ml](src/core/abstract.ml)
- [src/core/error.ml](src/core/error.ml)
- [src/core/tFunctions.ml](src/core/tFunctions.ml)
- [src/core/tPrinting.ml](src/core/tPrinting.ml)
- [src/core/tType.ml](src/core/tType.ml)
- [src/core/tUnification.ml](src/core/tUnification.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/tanon_identification.ml](src/typing/tanon_identification.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [tests/unit/src/unit/issues/Issue9577.hx](tests/unit/src/unit/issues/Issue9577.hx)

</details>



The Haxe type system is the central component of the compiler, responsible for ensuring type safety through static type checking, performing bidirectional type inference, and managing the representation of Haxe types during the compilation pipeline.

## Core Type System Architecture

The type system processes the untyped Abstract Syntax Tree (AST) produced by the parser and transforms it into a Typed AST. This process involves type loading, resolution of identifiers, and strict validation of language rules.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserCode["Haxe Source Code"]
        Inferred["Implicit Types"]
        Checked["Type Safety"]
    end

    subgraph "Code Entity Space"
        Parser["Parser (src/parsing)"]
        Typer["typer.ml (Main Entry)"]
        TExpr["texpr.ml (Typed AST)"]
        TType["tType.ml (Internal Types)"]
        TypeCore["typecore.ml (Context)"]
        
        Parser -->|"Ast.expr"| Typer
        Typer -->|"type_expr"| TypeCore
        TypeCore -->|"T.t"| TType
        Typer -->|"T.texpr"| TExpr
    end

    UserCode -.-> Parser
    Inferred -.-> Typer
    Checked -.-> TypeCore
```
Sources: [src/typing/typer.ml:143-165](), [src/context/typecore.ml:129-168](), [src/core/tType.ml:4-73]()

## Type Representation

Haxe types are internally represented as a variant type `t` in the `Type` module. This structure allows the compiler to handle various Haxe constructs like classes, enums, abstracts, and anonymous structures uniformly.

### Internal Type Structure
The following table maps Haxe language constructs to their internal compiler representations defined in `src/core/tType.ml`:

| Haxe Construct | Internal Type (`Type.t`) | Description |
|--------------|-------------------------|-------------|
| `class`, `interface` | `TInst(tclass, params)` | Class instances and interfaces. |
| `enum` | `TEnum(tenum, params)` | Enum instances. |
| `abstract` | `TAbstract(tabstract, params)` | Abstract types (e.g., `Int`, `Float`). |
| `typedef` | `TType(tdef, params)` | Type aliases. |
| `{ field: T }` | `TAnon(anon)` | Anonymous structures. |
| `T1 -> T2` | `TFun(args, ret)` | Function types. |
| `Dynamic` | `TDynamic(t)` | Dynamic types. |
| Unknown/Inferred | `TMono(tmono)` | Type variables used during inference. |

Sources: [src/core/tType.ml:75-135](), [src/typing/typer.ml:38-72]()

## The Typing Context

The `typer` record (often referred to as `ctx`) is the primary state container during the typing phase. It is divided into sub-contexts that track different scopes:

*   **`typer_module` (`ctx.m`)**: Tracks imports, usings, and the current module being typed [src/context/typecore.ml:54-62]().
*   **`typer_class` (`ctx.c`)**: Tracks the current class and the type of `this` [src/context/typecore.ml:64-68]().
*   **`typer_field` (`ctx.f`)**: Tracks local variables and field-level metadata [src/context/typecore.ml:149-157]().
*   **`typer_expr` (`ctx.e`)**: Tracks expression-specific state like the expected return type and loop nesting [src/context/typecore.ml:136-147]().

```mermaid
classDiagram
    class typer {
        +com: context
        +t: basic_types
        +g: typer_globals
        +m: typer_module
        +c: typer_class
        +f: typer_field
        +e: typer_expr
    }
    typer *-- typer_module
    typer *-- typer_class
    typer *-- typer_field
    typer *-- typer_expr
    
    class typer_field {
        +curfield: tclass_field
        +locals: (string, tvar) PMap.t
        +untyped: bool
    }
```
Sources: [src/context/typecore.ml:159-174](), [src/context/typecore.ml:149-157]()

## Major Subsystems

The type system is composed of several specialized subsystems that interact to validate code.

### Type Checking
The type checker validates that expressions match their expected types and that class/interface hierarchies are correct. It handles field access resolution via `field_access` [src/typing/fields.ml:108-164]() and ensures visibility rules (public/private) are respected through `check_field_access` [src/typing/typeload.ml:38-79]().
For details, see [Type Checking](#2.1).
Sources: [src/typing/fields.ml:108-164](), [src/typing/typeload.ml:38-79]()

### Type Inference
Haxe uses a constraint-based inference system. When a type is not explicitly provided, the compiler creates a `TMono` (monomorph) via `spawn_monomorph` [src/typing/typer.ml:45-46](). As the expression is typed, constraints are added to this monomorph until it is bound to a concrete type. The `Monomorph` module handles the classification and checking of these constraints [src/core/tUnification.ml:133-232]().
For details, see [Type Inference](#2.2).
Sources: [src/core/tUnification.ml:133-232](), [src/typing/typer.ml:45-46]()

### Type Unification
Unification is the core algorithm used to determine if two types are compatible. It is managed through a `unification_context` [src/core/tUnification.ml:52-71]() which defines flags for transitive casts, abstract casts, and structural subtyping. The system uses a recursive stack to prevent infinite loops during complex unifications [src/core/tUnification.ml:90-109]().
For details, see [Type Unification](#2.3).
Sources: [src/core/tUnification.ml:52-71](), [src/core/tUnification.ml:90-109]()

## Interaction with Other Systems

*   **Macros**: The type system provides the `compiler_api` [src/macro/macroApi.ml:23-75]() to the macro engine. Macros can trigger the typer to resolve types via `get_type` or perform expression typing via `type_expr` [src/macro/macroApi.ml:29-40]().
*   **Optimization**: The output of the type system (Typed AST) is the input for the optimization pipeline. Inlining, for instance, uses an `inline_context` derived from the `typer` [src/optimization/inline.ml:93-101]().
*   **Code Generation**: Each generator iterates over the `module_def` and `texpr` structures produced by the typer. Modules are created and managed via `ModuleLevel` functions [src/typing/typeloadModule.ml:46-58]().

Sources: [src/macro/macroApi.ml:23-75](), [src/optimization/inline.ml:93-101](), [src/typing/typeloadModule.ml:46-58]()

---

# Page: Type Checking

# Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.ml](src/codegen/codegen.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/abstract.ml](src/core/abstract.ml)
- [src/core/error.ml](src/core/error.ml)
- [src/core/tFunctions.ml](src/core/tFunctions.ml)
- [src/core/tPrinting.ml](src/core/tPrinting.ml)
- [src/core/tType.ml](src/core/tType.ml)
- [src/core/tUnification.ml](src/core/tUnification.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/tanon_identification.ml](src/typing/tanon_identification.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [tests/unit/src/unit/issues/Issue9577.hx](tests/unit/src/unit/issues/Issue9577.hx)

</details>



Type checking is the core phase of the Haxe compiler that transforms the Abstract Syntax Tree (AST) into a Typed AST (Texpr). It verifies type correctness, resolves identifiers, handles field access, and ensures inheritance constraints are met.

## Overview of the Typing Pipeline

The type checker (often referred to as the "Typer") processes the results of the [Parser](6.1) and [Type Loading](2.1). It is responsible for ensuring that every expression has a valid type according to the Haxe Type System. The entry point for expression typing is `type_expr` in `typer.ml`.

```mermaid
graph TD
    subgraph "Frontend"
        AST["Ast.expr (Untyped AST)"]
    end

    subgraph "Typer (typer.ml)"
        TC["typer.ml: type_expr"]
        FI["fields.ml: field_access"]
        OP["operators.ml: make_binop"]
        MA["matcher.ml: match_expr"]
    end

    subgraph "Core Logic"
        UN["tUnification.ml: unify"]
        INF["Type Inference (TMono)"]
    end

    AST --> TC
    TC --> FI
    TC --> OP
    TC --> MA
    TC --> UN
    UN <--> INF
    TC --> TAST["Type.texpr (Typed AST)"]
```

Sources: [src/typing/typer.ml:204-225](), [src/typing/typer.ml:146-158](), [src/typing/matcher.ml:28-41]()

## The Typer Context

The Typer maintains a complex state across several nested structures defined in `typecore.ml`. This context is passed through almost every typing function. The `typer` record is the primary container for all sub-contexts.

| Structure | Role | Key Fields |
|:---|:---|:---|
| `typer` | The primary context object. | `com` (Common context), `t` (Basic types), `g` (Typer globals), `m` (Module context), `c` (Class context), `f` (Field context), `e` (Expression context) |
| `typer_module` | Module-level scope. | `curmod`, `import_resolution`, `module_using`, `own_resolution` |
| `typer_class` | Class-level scope. | `curclass`, `tthis` (The type of `this`) |
| `typer_field` | Field-level scope. | `curfield`, `locals` (PMap of local variables), `untyped` (Bool flag), `meta` |
| `typer_expr` | Expression-level state. | `ret` (Expected return type), `in_loop`, `with_type_stack`, `monomorphs` |

Sources: [src/context/typecore.ml:159-174](), [src/context/typecore.ml:54-62](), [src/context/typecore.ml:64-69](), [src/context/typecore.ml:149-157](), [src/context/typecore.ml:136-147]()

## Typing Passes

Typing is performed in several passes to resolve circular dependencies between modules and classes. These are managed via `typer_pass` and the `g.delayed` task queue in the `typer_globals` structure.

1.  **PBuildModule**: Initial loading of the module structure and type declarations.
2.  **PBuildClass**: Building class inheritance (extends/implements) and field signatures.
3.  **PConnectField**: Linking fields, resolving overloads, and checking overrides.
4.  **PTypeField**: The main pass where expression bodies are typed.
5.  **PCheckConstraint**: Final verification of type parameter constraints.
6.  **PForce**: Used to force completion of delayed tasks.
7.  **PFinal**: Final cleanup and checks.

Sources: [src/context/typecore.ml:176-184](), [src/context/typecore.ml:104-132](), [src/typing/typeloadModule.ml:62-95]()

## Field Access Resolution

Resolving a field (e.g., `obj.field`) is one of the most complex tasks in the compiler, handled primarily by `field_access` in `fields.ml`.

### Resolution Logic

When the compiler encounters `e.f`, it performs the following checks:
1.  **Host Identification**: Determines if the host is an instance (`FHInstance`), static (`FHStatic`), abstract (`FHAbstract`), or anonymous (`FHAnon`).
2.  **Visibility**: Calls `check_field_access` to verify `public`/`private` modifiers based on the current `curclass`.
3.  **Accessor Handling**: If the field is a property (`Var v`) with `AccCall` or `AccPrivateCall` accessors, it may transform the access into a call or property access depending on `bypass_accessor`.
4.  **Abstract Casting**: If the host is an Abstract, it checks for implementation fields via `make_abstract_static_extension_access`.

```mermaid
flowchart TD
    Start["fields.ml: field_access"] --> Host["Identify fa_host"]
    Host --> Visibility["check_field_access"]
    Visibility --> Kind["Check cf_kind"]
    
    Kind --> Method["Method (MethNormal/Inline/Macro)"]
    Kind --> Var["Var (AccNormal/Call/Inline/No)"]
    
    Method --> Inline{"Is Inline?"}
    Inline -->|Yes| AKFieldInline["AKField (inline=true)"]
    Inline -->|No| AKField["AKField (inline=false)"]
    
    Var --> Property{"Is Property?"}
    Property -->|Yes| AKAccessor["AKField (AccCall)"]
    Property -->|No| AKField
```

Sources: [src/typing/fields.ml:108-164](), [src/typing/fields.ml:165-213](), [src/typing/typer.ml:204-225]()

## Inheritance and Override Checking

The compiler ensures that class hierarchies are valid during the `PConnectField` and `PTypeField` passes. This involves checking that overriding fields match parent signatures.

### Key Validations:
-   **Signature Matching**: Handled during field connection to ensure covariance/contravariance rules.
-   **Constructor Access**: `check_constructor_access` ensures private constructors are only accessed from valid scopes.
-   **Abstract Constraints**: `no_abstract_constructor` prevents instantiation of abstract classes that are not abstracts.
-   **Final Fields**: Ensures `final` fields are not re-assigned or incorrectly overridden.

Sources: [src/typing/fields.ml:75-81](), [src/typing/typeloadFields.ml:174-190](), [src/typing/typeload.ml:38-79]()

## Pattern Matching (Matcher)

The `match_expr` function in `matcher.ml` handles the `switch` statement. It converts high-level Haxe patterns into a "Decision Tree" (`dt`) and eventually into a typed expression (`texpr`).

-   **Subjects**: The expressions being matched against, typed via `type_expr`.
-   **Decision Tree**: Generated by `Compile.compile` to represent the branching logic of the switch.
-   **Exhaustiveness**: The matcher verifies that all possible values are covered, particularly for Enums.
-   **Switch Type Inference**: `infer_switch_type` determines the result type of the switch by unifying the types of all case branches using `unify_min`.

Sources: [src/typing/matcher.ml:28-59](), [src/typing/matcher.ml:60-86](), [src/typing/matcher.ml:94-108]()

## Inlining and Macros

Inlining is a transformation performed during typing when a field is marked `inline` or when the optimizer decides to inline a call.

-   **Context**: `inline_context` holds the `typer` and `SafeCom` (a safe wrapper around `Common.context`).
-   **API Inlining**: `api_inline` handles hardcoded compiler optimizations for standard library types like `Std`, `Math`, and `Type`.
-   **Call Inlining**: `make_call` in `calls.ml` triggers `Inline.type_inline` if the target field `f` is an inline method and inlining is enabled.

Sources: [src/optimization/inline.ml:93-101](), [src/optimization/inline.ml:108-125](), [src/typing/calls.ml:12-52](), [src/typing/calls.ml:70-90]()

---

# Page: Type Inference

# Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.ml](src/codegen/codegen.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/abstract.ml](src/core/abstract.ml)
- [src/core/error.ml](src/core/error.ml)
- [src/core/tFunctions.ml](src/core/tFunctions.ml)
- [src/core/tPrinting.ml](src/core/tPrinting.ml)
- [src/core/tType.ml](src/core/tType.ml)
- [src/core/tUnification.ml](src/core/tUnification.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/tanon_identification.ml](src/typing/tanon_identification.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [tests/unit/src/unit/issues/Issue9577.hx](tests/unit/src/unit/issues/Issue9577.hx)

</details>



Type inference is a core component of the Haxe compiler that automatically deduces the types of expressions when they are not explicitly specified. This system allows for a balance between the conciseness of dynamic languages and the safety of static typing. The inference engine primarily relies on **Monomorphs** (placeholders for unknown types) and **Unification** to resolve these placeholders into concrete types.

## Core Mechanisms

The inference process is integrated into the expression typing pass (`type_expr`). It uses both "top-down" information (expected types passed via `WithType`) and "bottom-up" information (the natural type of a sub-expression).

### The Monomorph (TMono)
A monomorph is a temporary type variable representing a type that is not yet known. In the internal representation, this is `TMono of tmono ref` [src/core/tType.ml:87]().

| Entity | Description | File Reference |
|:---|:---|:---|
| `tmono` | A record containing the current bound type (`tm_type`) and constraints (`tm_down_constraints`, `tm_up_constraints`). | [src/core/tType.ml:72-78]() |
| `spawn_monomorph` | Creates a new `TMono` associated with a specific position. | [src/typing/typer.ml:45-45]() |
| `Monomorph.bind` | Permanently links a monomorph to a concrete type and handles constraint propagation. | [src/core/tUnification.ml:250-270]() |

### Expected Type Propagation (`WithType`)
The compiler passes a `WithType` argument during expression typing to inform sub-expressions of the type they are expected to produce.

*   **`NoValue`**: The expression's value is not used (e.g., a statement).
*   **`Value`**: A value is expected, but its specific type is not yet constrained.
*   **`WithType(t, src)`**: The expression must unify with type `t`.

Sources: [src/typing/typer.ml:39-46](), [src/context/typecore.ml:137-140](), [src/typing/typer.ml:204-225]()

## Implementation Flow

The following diagram maps the natural language concept of "Inference" to the specific OCaml functions and types used in the Haxe typing subsystem.

### Diagram: Inference to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        inf["Type Inference"]
        expect["Expected Context"]
        placeholder["Unknown Type"]
        common["Common Supertype"]
    end

    subgraph "Code Entity Space"
        TE["type_ident_raise (typer.ml)"]
        WT["WithType.t (typecore.ml)"]
        TM["TMono (tType.ml)"]
        UM["unify_min (typer.ml)"]
        MC["Monomorph.constrain_to_type (tUnification.ml)"]
        SB["spawn_monomorph (typer.ml)"]
    end

    inf --> TE
    expect --> WT
    placeholder --> TM
    TM --> SB
    TE --> UM
    TM --> MC
```
Sources: [src/typing/typer.ml:39-46](), [src/context/typecore.ml:129-140](), [src/core/tUnification.ml:133-178](), [src/typing/typer.ml:204-225]()

## Constraint Propagation

When a monomorph cannot be immediately bound to a single concrete type, the compiler tracks constraints. For example, if a variable is used as an object with field `f`, the monomorph is constrained to have that field via `MField`.

### Structural Constraints
If a monomorph is accessed via a field (e.g., `v.field`), the compiler adds a structural constraint to the `tmono`. The function `classify_down_constraints` is then used to determine the resulting structure.

```mermaid
sequenceDiagram
    participant T as typer.ml
    participant U as tUnification.ml
    participant M as Monomorph (tUnification.ml)
    
    T->>U: unify(TMono, TAnon)
    U->>M: add_down_constraint(m, MField cf)
    Note over M: Monomorph now "must have field cf"
    M->>M: classify_down_constraints
    M-->>T: CStructural(fields, is_open)
```
Sources: [src/core/tUnification.ml:158-175](), [src/core/tUnification.ml:181-229]()

## Common Type Inference (`unify_min`)

In constructs like `Array` literals or `switch` expressions, the compiler must find a "minimum" common type that all elements can satisfy.

*   **`unify_min`**: Iterates through a list of expressions and finds the most specific common supertype [src/typing/typer.ml:152-158]().
*   **`unify_min_raise`**: Similar to `unify_min` but throws an error if no common type exists [src/typing/typer.ml:146-151]().

For example, in a `switch` statement, the return type is inferred by calling `unify_min` on the expressions of all cases:
[src/typing/matcher.ml:81-84]()

Sources: [src/typing/typer.ml:146-165](), [src/typing/matcher.ml:60-86]()

## Inference in Specific Contexts

### Function Return Inference
If a function lacks a return type hint, the compiler creates a monomorph for the return type. Every `return` statement in the function body then unifies its expression type with this monomorph.
Sources: [src/typing/typer.ml:47-58](), [src/typing/typer.ml:60-71]()

### Identity and Generics
When calling a generic function, the compiler spawns monomorphs for the type parameters. The `Monomorph.spawn_constrained_monos` function is used to create these placeholders while respecting their constraints.
Sources: [src/typing/fields.ml:62-66](), [src/typing/calls.ml:128-132]()

### Binary Operators
Operators like `+` use inference to determine if they represent numeric addition or string concatenation. The `type_binop` logic (often delegated to `Operators`) determines the resulting type based on the operands.
Sources: [src/typing/typer.ml:34-34](), [src/typing/operators.ml:1-10]()

## Technical Summary Table

| Logic Component | Implementation Detail | File Reference |
|:---|:---|:---|
| **Monomorph Creation** | `spawn_monomorph ctx p` creates a new unbound type variable. | [src/typing/typer.ml:45]() |
| **Binding** | `Monomorph.bind` sets `tm_type` and triggers propagation to constraints. | [src/core/tUnification.ml:250]() |
| **Constraint Classification** | `classify_down_constraints` determines if a monomorph is structural, numeric, etc. | [src/core/tUnification.ml:181]() |
| **Contextual Hinting** | `WithType` stack in `typer_expr` tracks expected types during recursion. | [src/context/typecore.ml:137]() |
| **Minimum Type Resolution** | `unify_min` resolves the common supertype for multiple expressions. | [src/typing/typer.ml:152]() |

Sources: [src/typing/typer.ml](), [src/context/typecore.ml](), [src/core/tUnification.ml](), [src/core/tType.ml]()

---

# Page: Type Unification

# Type Unification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.ml](src/codegen/codegen.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/abstract.ml](src/core/abstract.ml)
- [src/core/error.ml](src/core/error.ml)
- [src/core/tFunctions.ml](src/core/tFunctions.ml)
- [src/core/tPrinting.ml](src/core/tPrinting.ml)
- [src/core/tType.ml](src/core/tType.ml)
- [src/core/tUnification.ml](src/core/tUnification.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/matcher/bind.ml](src/typing/matcher/bind.ml)
- [src/typing/matcher/case.ml](src/typing/matcher/case.ml)
- [src/typing/matcher/compile.ml](src/typing/matcher/compile.ml)
- [src/typing/matcher/constructor.ml](src/typing/matcher/constructor.ml)
- [src/typing/matcher/decisionTree.ml](src/typing/matcher/decisionTree.ml)
- [src/typing/matcher/exprToPattern.ml](src/typing/matcher/exprToPattern.ml)
- [src/typing/matcher/matcherGlobals.ml](src/typing/matcher/matcherGlobals.ml)
- [src/typing/matcher/pattern.ml](src/typing/matcher/pattern.ml)
- [src/typing/matcher/subject.ml](src/typing/matcher/subject.ml)
- [src/typing/matcher/texprConverter.ml](src/typing/matcher/texprConverter.ml)
- [src/typing/matcher/useless.ml](src/typing/matcher/useless.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/tanon_identification.ml](src/typing/tanon_identification.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [tests/unit/src/unit/TestGADT.hx](tests/unit/src/unit/TestGADT.hx)
- [tests/unit/src/unit/issues/Issue11715.hx](tests/unit/src/unit/issues/Issue11715.hx)
- [tests/unit/src/unit/issues/Issue2778.hx](tests/unit/src/unit/issues/Issue2778.hx)
- [tests/unit/src/unit/issues/Issue9577.hx](tests/unit/src/unit/issues/Issue9577.hx)

</details>



Type unification is a core process in the Haxe compiler that determines whether two types are compatible with each other. It forms the foundation for type checking, type inference, generic type instantiation, and more. This page explains how type unification works in the Haxe compiler and its various applications.

## How Type Unification Works

Type unification is the process of determining whether two types are compatible or can be made compatible. In Haxe, this involves comparing the structure of two types and checking if one can be used in place of another.

### The Unification Process

```mermaid
flowchart TD
    A["unify_ref (unification_context, A, B)"] --> B{"fast_eq?"}
    B -->|"Yes"| C["Success"]
    B -->|"No"| D{"A is TMono?"}
    D -->|"Yes"| E["Monomorph.bind A to B"]
    D -->|"No"| F{"B is TMono?"}
    F -->|"Yes"| G["Monomorph.bind B to A"]
    F -->|"No"| H{"Structural Check?"}
    H -->|"TAnon"| I["unify_anons"]
    H -->|"TFun"| J["unify_functions"]
    H -->|"TAbstract"| K["AbstractCast.find_to / find_from"]
    E --> C
    G --> C
```

Type unification follows a recursive algorithm defined primarily through `unify_ref` which is initialized in `tUnification.ml`.

1. If the types are exactly the same (checked via `fast_eq`), unification succeeds. [src/core/tUnification.ml:85-87]()
2. If one type is a `TMono` (a monomorph), the compiler attempts to bind it to the other type. [src/core/tUnification.ml:133-162]()
3. For complex types like `TAnon` (structures) or `TFun` (functions), their components are recursively unified.
4. For `TAbstract`, the compiler searches for implicit casts (`@:from`, `@:to`). [src/context/abstractCast.ml:1-50]()

Sources: [src/core/tUnification.ml:85-87](), [src/core/tType.ml:68-78](), [src/core/tUnification.ml:133-162](), [src/context/abstractCast.ml:1-50]()

### Unification Context

The behavior of unification is controlled by the `unification_context` record, which specifies various flags for the typing engine.

```mermaid
classDiagram
    class unification_context {
        +bool allow_transitive_cast
        +bool allow_abstract_cast
        +bool allow_dynamic_to_cast
        +eq_kind equality_kind
        +bool equality_underlying
        +null_follow_mode null_follow_mode
        +rec_stack unify_stack
    }
    
    class eq_kind {
        <<enumeration>>
        EqStrict
        EqCoreType
        EqRightDynamic
        EqBothDynamic
        EqStricter
    }
    
    unification_context --> eq_kind
```

The context differentiates between standard unification (e.g., assignment) and native-like unification (used for cross-target compatibility checks).

| Context Type | Transitive Cast | Abstract Cast | Null Follow |
|--------------|-----------------|---------------|-------------|
| `default_unification_context` | `true` | `true` | `AlwaysFollow` |
| `native_unification_context` | `false` | `false` | `FollowIfNullable` |

Sources: [src/core/tUnification.ml:52-71](), [src/core/tUnification.ml:90-109](), [src/core/tUnification.ml:112-131]()

## Unification Errors

When unification fails, the compiler raises a `Unify_error` containing a list of `unify_error` variants.

| Error Variant | Code Entity | Description |
|---------------|-------------|-------------|
| `Cannot_unify(t1, t2)` | `tUnification.ml:7` | Fundamental type mismatch. |
| `Has_no_field(t, name)` | `tUnification.ml:10` | Type `t` is missing field `name`. |
| `Has_extra_field(t, name)` | `tUnification.ml:12` | Structure has fields not present in target. |
| `Invalid_kind(n, k1, k2)` | `tUnification.ml:13` | Mismatch between `Var` and `Method`. |
| `Invariant_parameter(i)` | `tUnification.ml:17` | Type parameter at index `i` is invariant. |
| `Missing_overload(cf, t)` | `tUnification.ml:19` | No suitable overload found for type `t`. |

Sources: [src/core/tUnification.ml:6-25](), [src/core/error.ml:78-122]()

## Special Unification Cases

### Monomorphs and Constraints

`TMono` represents a type that is not yet known. During unification, it can be bound to a concrete type. If it has constraints (e.g., from generic type parameters), the compiler validates these using `check_down_constraints`.

- **Up-constraints**: Types that the monomorph must be able to be assigned to. [src/core/tUnification.ml:152-157]()
- **Down-constraints**: Types that must be assignable to the monomorph. [src/core/tUnification.ml:158-162]()

Sources: [src/core/tUnification.ml:133-162](), [src/core/tUnification.ml:181-230]()

### Abstract Casting

Abstract types utilize unification to resolve implicit conversions. The `AbstractCast` module provides functions to find these paths:
- `AbstractCast.find_from`: Searches for `@:from` static methods.
- `AbstractCast.find_to`: Searches for `@:to` instance methods.

The compiler handles recursive abstract casts by maintaining an `abstract_cast_stack` in the `unification_context`. [src/core/tUnification.ml:68]()

Sources: [src/core/abstract.ml:40-64](), [src/context/abstractCast.ml:1-100](), [src/core/tUnification.ml:52-71]()

### Structural Subtyping (TAnon)

When unifying two `TAnon` types, the compiler checks field presence and compatibility. The `tanon_identification` module optimizes this by mapping anonymous structures to unique IDs to speed up repeated checks. [src/typing/tanon_identification.ml:1-50]()

If a structure is marked as `Const`, it may have its constant flag temporarily removed during unification to allow larger unification via `remove_constant_flag`. [src/typing/fields.ml:36-59]()

Sources: [src/typing/tanon_identification.ml:68-80](), [src/typing/fields.ml:36-59]()

## Pattern Matching and Unification

In Haxe's `switch` expressions, the `matcher` subsystem uses unification to verify that patterns are compatible with the subject type.

```mermaid
flowchart LR
    Subj["Subject Expr (e)"] --> Matcher["Match.match_expr"]
    Matcher --> CaseMake["Case.make"]
    CaseMake --> UnifyCheck["unify ctx t_switch t"]
    UnifyCheck --> DT["Compile.compile (DecisionTree)"]
```

1. `Match.match_expr` takes an expression and cases. [src/typing/matcher.ml:28-41]()
2. `Case.make` handles the construction of individual patterns and their bindings. [src/typing/matcher.ml:55-59]()
3. The switch type is inferred using `unify_min`, which finds a common supertype for all case branches. [src/typing/matcher.ml:60-86]()

Sources: [src/typing/matcher.ml:25-121](), [src/typing/matcher/case.ml:1-50]()

## Overload Resolution

When a field has multiple overloads, the compiler uses unification to find the best match. This often happens during `field_access` resolution in `fields.ml`. [src/typing/fields.ml:108-164]()

- `CallUnification.unify_call_args`: Unifies the actual call arguments with the expected function parameters. [src/typing/callUnification.ml:1-100]()
- If the field has `CfOverload`, the compiler iterates through overloads to find the first one that unifies without error.

Sources: [src/typing/fields.ml:108-164](), [src/typing/callUnification.ml:1-100](), [src/typing/typer.ml:166-178]()

## Summary of Key Modules

| Module | Role |
|--------|------|
| `TUnification` | Defines the `unification_context` and the base `unify_ref`. [src/core/tUnification.ml]() |
| `AbstractCast` | Handles the complex logic of abstract-to-abstract and abstract-to-type casting. [src/context/abstractCast.ml]() |
| `Monomorph` | Manages the binding and constraint checking of `TMono` types. [src/core/tUnification.ml:133]() |
| `Matcher` | Implements pattern matching logic using unification for exhaustiveness and type safety. [src/typing/matcher.ml]() |

Sources: [src/core/tUnification.ml](), [src/context/abstractCast.ml](), [src/typing/matcher.ml]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genjs.ml](src/generators/genjs.ml)
- [src/generators/genjvm.ml](src/generators/genjvm.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genshared.ml](src/generators/genshared.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [src/generators/jvm/jvmClass.ml](src/generators/jvm/jvmClass.ml)
- [src/generators/jvm/jvmCode.ml](src/generators/jvm/jvmCode.ml)
- [src/generators/jvm/jvmFunctions.ml](src/generators/jvm/jvmFunctions.ml)
- [src/generators/jvm/jvmMethod.ml](src/generators/jvm/jvmMethod.ml)
- [src/generators/jvm/jvmVerificationTypeInfo.ml](src/generators/jvm/jvmVerificationTypeInfo.ml)
- [std/Reflect.hx](std/Reflect.hx)
- [std/Type.hx](std/Type.hx)
- [std/cpp/EnumBase.hx](std/cpp/EnumBase.hx)
- [std/cpp/_std/Reflect.hx](std/cpp/_std/Reflect.hx)
- [std/cpp/_std/Type.hx](std/cpp/_std/Type.hx)
- [std/flash/Boot.hx](std/flash/Boot.hx)
- [std/flash/_std/Reflect.hx](std/flash/_std/Reflect.hx)
- [std/flash/_std/Type.hx](std/flash/_std/Type.hx)
- [std/js/Boot.hx](std/js/Boot.hx)
- [std/js/_std/Reflect.hx](std/js/_std/Reflect.hx)
- [std/js/_std/Std.hx](std/js/_std/Std.hx)
- [std/js/_std/Type.hx](std/js/_std/Type.hx)
- [std/neko/Boot.hx](std/neko/Boot.hx)
- [std/neko/_std/Reflect.hx](std/neko/_std/Reflect.hx)
- [std/neko/_std/Type.hx](std/neko/_std/Type.hx)
- [std/php/Boot.hx](std/php/Boot.hx)
- [std/php/_std/Reflect.hx](std/php/_std/Reflect.hx)
- [std/php/_std/Type.hx](std/php/_std/Type.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/misc/jvm/projects/StructuralSam/Main.hx](tests/misc/jvm/projects/StructuralSam/Main.hx)
- [tests/misc/jvm/projects/StructuralSam/Setup.hx](tests/misc/jvm/projects/StructuralSam/Setup.hx)
- [tests/misc/jvm/projects/StructuralSam/compile.hxml.stdout](tests/misc/jvm/projects/StructuralSam/compile.hxml.stdout)
- [tests/misc/jvm/projects/StructuralSam/project/test/Listeners.java](tests/misc/jvm/projects/StructuralSam/project/test/Listeners.java)
- [tests/unit/src/unit/issues/Issue10571.hx](tests/unit/src/unit/issues/Issue10571.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)

</details>



The Code Generation system in Haxe is responsible for translating the fully typed and optimized AST (Abstract Syntax Tree) into various target languages and formats. This stage occurs after the typing and filtering passes, serving as the final step in the compilation pipeline. The system is designed to be modular, with a shared infrastructure in `src/generators/` that supports diverse outputs ranging from high-level source code (JavaScript, Python) to low-level bytecode (JVM, HashLink).

## Generation Pipeline and Lifecycle

The transition to code generation is managed by the `compiler_stage` [src/context/common.ml:142-143](). The process typically begins after the `CFilteringDone` stage and is signaled by `CGenerationStart`.

The compiler context `Common.context` maintains a list of `callbacks` that allow logic to be injected at various points of the generation lifecycle:
- `add_before_save`: Called before the type state is persisted [src/context/common.ml:74-75]().
- `add_after_generation`: Triggered once the target-specific generator has finished its execution [src/context/common.ml:83-84]().

### Macro Interaction
Macros can hook into the generation phase using the `MacroApi`. Specifically, `on_generate` allows macros to inspect or modify the list of types just before they are passed to the generator [src/typing/macroContext.ml:152-156]().

Sources: [src/context/common.ml:128-160](), [src/typing/macroContext.ml:147-161]().

## Shared Infrastructure

While each target has a unique generator, they interact with a common set of compiler structures. The `Gctx` (Generator Context) module provides shared utilities for feature tracking and target configuration [src/generators/gctx.ml:1-50]().

### Target Initialization
The `compiler.ml` module handles the setup for each platform, defining target-specific flags and locating the appropriate standard library `_std` directories [src/compiler/compiler.ml:73-159]().

| Target | Setup Logic | Key Defines |
| :--- | :--- | :--- |
| **JS** | [src/compiler/compiler.ml:105-122]() | `js_es`, `js_es5` |
| **C++** | [src/compiler/compiler.ml:129-134]() | `hxcpp_api_level`, `cppia` |
| **JVM** | [src/compiler/compiler.ml:135-139]() | (Uses `java` std) |
| **HL** | [src/compiler/compiler.ml:145-155]() | `hl_ver` |

Sources: [src/compiler/compiler.ml:73-159](), [src/generators/gctx.ml:1-50]().

## Target Generators

Haxe supports a wide array of targets, each implemented in the `src/generators/` directory.

### [C++ Target](#3.1)
The C++ generator (`gencpp.ml`) translates Haxe code into C++ source files compatible with the `hxcpp` runtime. It handles complex tasks like mapping Haxe's dynamic features to static C++ types and generating build XMLs for the hxcpp build tool [src/generators/gencpp.ml:105-130]().
- For details, see [C++ Target](#3.1).

### [JVM Target](#3.2)
The JVM backend (`genjvm.ml`) skips source code generation and directly produces Java bytecode. It manages a constant pool and maps Haxe types to JVM signatures [src/generators/genjvm.ml:171-212]().
- For details, see [JVM Target](#3.2).

### [PHP Target](#3.3)
The PHP generator (`genphp7.ml`) targets PHP 7.1+. It relies on a specialized `Boot` class to handle Haxe-specific runtime behaviors like reflection and core type simulation [std/php/Boot.hx:36-59]().
- For details, see [PHP Target](#3.3).

### [Python Target](#3.4)
The Python generator (`genpy.ml`) produces Python 3 code. It includes a transformation pass to adapt Haxe expressions to Python's syntax and scoping rules [src/generators/genpy.ml:103-110]().
- For details, see [Python Target](#3.4).

### [HashLink Target](#3.5)
The HashLink generator (`genhl.ml`) outputs bytecode for the HashLink VM. It defines the bytecode structure in `hlcode.ml` [src/generators/hlcode.ml:227-240]() and can generate C code via `hl2c.ml` [src/generators/hl2c.ml:42-57]().
- For details, see [HashLink Target](#3.5).

### [JavaScript Target](#3.6)
The JS generator (`genjs.ml`) produces ECMAScript compatible code. It supports various output styles, including "flattened" output for smaller file sizes [src/generators/genjs.ml:34-37]().
- For details, see [JavaScript Target](#3.6).

### [Lua Target](#3.7)
The Lua generator (`genlua.ml`) emits Lua code, frequently utilizing table-based structures to simulate Haxe classes and namespaces.
- For details, see [Lua Target](#3.7).

## Runtime and Bootstrapping

Every target requires a "Boot" or runtime support layer to bridge the gap between Haxe's high-level semantics and the target's native behavior. These are typically found in the `std/<target>/_std/` or `std/<target>/` directories.

### System Architecture: Haxe to Target Runtime
The following diagram illustrates how the compiler links generated code to the target's runtime system (using JavaScript as an example).

Title: Haxe to JS Runtime Mapping
```mermaid
graph TD
    subgraph "Compiler Space (OCaml)"
        COM["Common.context"] -- "com.platform = Js" --> GEN["genjs.ml"]
        GEN -- "gen_expr" --> OUT["output.js"]
    end

    subgraph "Target Runtime Space (JS/Haxe)"
        OUT -- "Calls" --> BOOT["js.Boot"]
        BOOT -- "implements" --> INST["__instanceof"]
        OUT -- "Calls" --> TYPE["Type.typeof"]
    end

    subgraph "Code Entities"
        GEN_FN["genjs.ml: print_expr"]
        BOOT_FN["std/js/Boot.hx: __instanceof"]
        STD_FN["std/js/_std/Type.hx: typeof"]
    end
```
Sources: [src/generators/genjs.ml:459-1120](), [std/js/Boot.hx:165-207](), [std/js/_std/Type.hx:192-229]().

### Feature Tracking
The generator uses a feature-based system to include only necessary runtime code. The `__feature__` macro in Haxe code tells the compiler to only include specific logic if that feature is used [std/js/Boot.hx:30-38]().

Title: Feature Dependency Association
```mermaid
graph LR
    subgraph "Entity Association"
        FEAT["Feature: 'js.Boot.isClass'"] 
        CODE["std/js/Boot.hx:30"]
        COMP["genjs.ml: has_feature"]
    end
    FEAT --- CODE
    FEAT --- COMP
```

Sources: [std/js/Boot.hx:29-40](), [src/generators/genjs.ml:139-140]().

## Summary of Core Generation Files

| File | Role |
| :--- | :--- |
| `src/context/common.ml` | Defines the compilation stages and callback system [src/context/common.ml:128-145](). |
| `src/generators/gctx.ml` | Common generator context and feature management. |
| `src/generators/genshared.ml` | Shared logic used by multiple backends. |
| `src/compiler/compiler.ml` | Orchestrates the initialization of target platforms [src/compiler/compiler.ml:73-159](). |
| `src/generators/hlcode.ml` | Defines the HashLink bytecode format and instructions [src/generators/hlcode.ml:98-214](). |

Sources: [src/context/common.ml:1-160](), [src/generators/gctx.ml:1-50](), [src/compiler/compiler.ml:1-225](), [src/generators/hlcode.ml:1-250]().

---

# Page: C++ Target

# C++ Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/cpp/cppAst.ml](src/generators/cpp/cppAst.ml)
- [src/generators/cpp/cppAstTools.ml](src/generators/cpp/cppAstTools.ml)
- [src/generators/cpp/cppRetyper.ml](src/generators/cpp/cppRetyper.ml)
- [src/generators/cpp/cppTypeUtils.ml](src/generators/cpp/cppTypeUtils.ml)
- [src/generators/cpp/gen/cppCppia.ml](src/generators/cpp/gen/cppCppia.ml)
- [src/generators/cpp/gen/cppGen.ml](src/generators/cpp/gen/cppGen.ml)
- [src/generators/cpp/gen/cppGenClassHeader.ml](src/generators/cpp/gen/cppGenClassHeader.ml)
- [src/generators/cpp/gen/cppGenClassImplementation.ml](src/generators/cpp/gen/cppGenClassImplementation.ml)
- [src/generators/cpp/gen/cppGenEnum.ml](src/generators/cpp/gen/cppGenEnum.ml)
- [src/generators/cpp/gen/cppGenInterfaceHeader.ml](src/generators/cpp/gen/cppGenInterfaceHeader.ml)
- [src/generators/cpp/gen/cppGenInterfaceImplementation.ml](src/generators/cpp/gen/cppGenInterfaceImplementation.ml)
- [src/generators/cpp/gen/cppReferences.ml](src/generators/cpp/gen/cppReferences.ml)
- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [std/cpp/ArrayBase.hx](std/cpp/ArrayBase.hx)
- [std/cpp/AutoCast.hx](std/cpp/AutoCast.hx)
- [std/cpp/Callable.hx](std/cpp/Callable.hx)
- [std/cpp/CastCharStar.hx](std/cpp/CastCharStar.hx)
- [std/cpp/ConstCharStar.hx](std/cpp/ConstCharStar.hx)
- [std/cpp/ConstPointer.hx](std/cpp/ConstPointer.hx)
- [std/cpp/Finalizable.hx](std/cpp/Finalizable.hx)
- [std/cpp/Function.hx](std/cpp/Function.hx)
- [std/cpp/Lib.hx](std/cpp/Lib.hx)
- [std/cpp/Native.hx](std/cpp/Native.hx)
- [std/cpp/NativeArray.hx](std/cpp/NativeArray.hx)
- [std/cpp/NativeGc.hx](std/cpp/NativeGc.hx)
- [std/cpp/NativeString.hx](std/cpp/NativeString.hx)
- [std/cpp/Object.hx](std/cpp/Object.hx)
- [std/cpp/Pointer.hx](std/cpp/Pointer.hx)
- [std/cpp/Prime.hx](std/cpp/Prime.hx)
- [std/cpp/RawConstPointer.hx](std/cpp/RawConstPointer.hx)
- [std/cpp/RawPointer.hx](std/cpp/RawPointer.hx)
- [std/cpp/Reference.hx](std/cpp/Reference.hx)
- [std/cpp/SizeT.hx](std/cpp/SizeT.hx)
- [std/cpp/StdString.hx](std/cpp/StdString.hx)
- [std/cpp/StdStringRef.hx](std/cpp/StdStringRef.hx)
- [std/cpp/Stdlib.hx](std/cpp/Stdlib.hx)
- [std/cpp/Void.hx](std/cpp/Void.hx)
- [std/cpp/_std/haxe/atomic/AtomicObject.hx](std/cpp/_std/haxe/atomic/AtomicObject.hx)
- [std/cpp/abi/Abi.hx](std/cpp/abi/Abi.hx)
- [std/cpp/abi/CDecl.hx](std/cpp/abi/CDecl.hx)
- [std/cpp/abi/FastCall.hx](std/cpp/abi/FastCall.hx)
- [std/cpp/abi/StdCall.hx](std/cpp/abi/StdCall.hx)
- [std/cpp/abi/ThisCall.hx](std/cpp/abi/ThisCall.hx)
- [std/cpp/abi/Winapi.hx](std/cpp/abi/Winapi.hx)
- [std/cpp/cppia/Host.hx](std/cpp/cppia/Host.hx)
- [std/cpp/cppia/HostClasses.hx](std/cpp/cppia/HostClasses.hx)
- [std/cpp/cppia/Module.hx](std/cpp/cppia/Module.hx)
- [std/cpp/vm/Gc.hx](std/cpp/vm/Gc.hx)
- [std/cpp/vm/Profiler.hx](std/cpp/vm/Profiler.hx)
- [std/haxe/atomic/AtomicObject.hx](std/haxe/atomic/AtomicObject.hx)
- [std/neko/_std/sys/thread/Semaphore.hx](std/neko/_std/sys/thread/Semaphore.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/threads/src/cases/TestAtomics.hx](tests/threads/src/cases/TestAtomics.hx)
- [tests/threads/src/cases/TestMutex.hx](tests/threads/src/cases/TestMutex.hx)
- [tests/threads/src/cases/TestSemaphore.hx](tests/threads/src/cases/TestSemaphore.hx)
- [tests/unit/compile-cppia-host.hxml](tests/unit/compile-cppia-host.hxml)
- [tests/unit/src/scripthost/Issue12413.hx](tests/unit/src/scripthost/Issue12413.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue12413.hx](tests/unit/src/unit/issues/Issue12413.hx)
- [tests/unit/src/unit/issues/Issue12586.hx](tests/unit/src/unit/issues/Issue12586.hx)
- [tests/unit/src/unit/issues/Issue8457.hx](tests/unit/src/unit/issues/Issue8457.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)

</details>



The Haxe C++ target translates Haxe source code into C++ source code, which is then compiled into native binaries using a C++ compiler (like GCC, Clang, or MSVC). This process is facilitated by the **hxcpp** runtime library, which provides the necessary garbage collection, reflection, and standard library implementations.

## The C++ Generation Pipeline

The generation process is managed primarily by `gencpp.ml`. It transforms the Haxe Typed AST into a C++ representation, handles resource embedding, and generates build instructions for the `hxcpp` build tool.

### Translation Flow

The following diagram illustrates how Haxe code entities are mapped to the C++ generation logic:

**Haxe to C++ Translation Mapping**
```mermaid
graph TD
    subgraph "Haxe Compiler Context"
        COM["common_ctx (Gctx.t)"]
        TYPES["common_ctx.types"]
        RES["common_ctx.resources"]
    end

    subgraph "gencpp.ml Logic"
        GEN["generate (gencpp.ml)"]
        W_RES["write_resources"]
        W_BUILD["write_build_data"]
    end

    subgraph "Output Files"
        CPP_FILES["src/*.cpp"]
        H_FILES["include/*.h"]
        RES_CPP["src/__resources__.cpp"]
        BUILD_XML["Build.xml"]
    end

    TYPES -->|"Iterates types"| GEN
    GEN -->|"new_cpp_file"| CPP_FILES
    GEN -->|"new_cpp_file"| H_FILES
    RES --> W_RES
    W_RES --> RES_CPP
    COM --> W_BUILD
    W_BUILD --> BUILD_XML
```
Sources: [src/generators/gencpp.ml:53-72](), [src/generators/gencpp.ml:105-167](), [src/generators/gencpp.ml:432-468]()

### Type Conversion via CppRetyper
The `CppRetyper` module is responsible for mapping Haxe's high-level types to C++ specific constructs. It determines if a type should be treated as a scalar, a pointer to an object, or a specialized native type.

Key mapping functions in `cppRetyper.ml`:
*   `cpp_type_of`: The main entry point for converting a Haxe `Type.t` to a `TCppType`. It handles monomorphs, enums, and instances. [src/generators/cpp/cppRetyper.ml:72-153]()
*   `cpp_instance_type`: Handles class instances, distinguishing between standard Haxe objects and those marked with `@:nativeGen`. [src/generators/cpp/cppRetyper.ml:87-87]()
*   `cpp_type_from_path`: Maps specific Haxe paths (like `cpp.Int64` or `String`) to C++ types (like `::cpp::Int64` or `String`). [src/generators/cpp/cppRetyper.ml:155-210]()

Sources: [src/generators/cpp/cppRetyper.ml:13-153]()

## hxcpp Build System Integration

Unlike targets that output a single file (like JavaScript), the C++ target produces a complex project structure. Haxe generates a `Build.xml` file that is consumed by the `hxcpp` tool to orchestrate the native compilation.

### Build Data Generation
The function `write_build_data` in `gencpp.ml` constructs the XML configuration. It includes:
*   **Compiler Flags**: Standard includes like `-Iinclude`. [src/generators/gencpp.ml:134-134]()
*   **File Groups**: Categorizes files into `haxe`, `__lib__`, `__main__`, and `__externs__`. [src/generators/gencpp.ml:133-160]()
*   **Dependencies**: Tracks which headers each `.cpp` file depends on to allow incremental compilation via `<depend name="..."/>` tags. [src/generators/gencpp.ml:113-118]()
*   **API Level**: Sets the `HXCPP_API_LEVEL` define based on the compiler configuration. [src/generators/gencpp.ml:131-132]()

Sources: [src/generators/gencpp.ml:105-167]()

## Cppia: Scripting for C++

**Cppia** (C++ Interactive Application) is a specialized mode of the C++ target. Instead of compiling to machine code, Haxe generates a script file (bytecode) that can be loaded at runtime by a C++ "host" executable.

*   **Generation**: Triggered by `-D cppia`. The compiler uses `CppCppia.generate_cppia` to emit the bytecode. [src/generators/gencpp.ml:462-464]()
*   **Host Classes**: The `cpp.cppia.HostClasses` class manages the exclusion of types that are already present in the host binary to reduce script size. [std/cpp/cppia/HostClasses.hx:171-215]()
*   **Exclusion Logic**: `onGenerateCppia` iterates through types and calls `exclude()` on classes or enums that match the host's exported API. [std/cpp/cppia/HostClasses.hx:204-214]()

Sources: [std/cpp/cppia/HostClasses.hx:38-240](), [src/generators/cpp/gen/cppCppia.ml:1-10]()

## Native C++ Externs and Standard Library

Haxe provides extensive support for interacting with native C++ features through the `cpp.*` package.

### Pointers and References
Haxe represents C++ memory concepts using specialized extern classes:
*   **`cpp.Pointer<T>`**: Represents a typed C++ pointer (`T*`). It provides methods like `add`, `dec`, `at`, and `rawCast`. [std/cpp/Pointer.hx:29-86]()
*   **`cpp.ConstPointer<T>`**: A pointer to a constant value (`const T*`). [std/cpp/ConstPointer.hx:26-71]()
*   **`cpp.RawPointer<T>`**: A "thin" pointer used for high-performance scenarios where the safety overhead of `cpp.Pointer` is not desired. [std/cpp/RawPointer.hx:1-10]()
*   **`cpp.Star<T>`**: Used to represent the raw C++ `*` syntax in externs. [std/cpp/ConstPointer.hx:29-29]()

### Native Integration Metadata
The C++ generator respects several metadata tags to control output:
*   `@:headerCode`: Injects raw C++ code into the generated `.h` file.
*   `@:cppFileCode`: Injects raw C++ code into the generated `.cpp` file.
*   `@:native`: Renames the Haxe entity in the generated C++ code. [std/cpp/Pointer.hx:39-42]()
*   `@:fileXml`: Allows injecting custom XML nodes into the `Build.xml` for specific files. [src/generators/gencpp.ml:122-124]()

Sources: [std/cpp/Pointer.hx:29-86](), [std/cpp/ConstPointer.hx:26-71]()

## Comparison: C++ vs. HashLink/C
While the C++ target generates C++ source directly from Haxe AST, Haxe also supports **HashLink/C** (`-hl <file>.c`). 

| Feature | C++ Target (`-cpp`) | HashLink/C (`-hl <file>.c`) |
| :--- | :--- | :--- |
| **Pipeline** | Haxe AST -> C++ Source | Haxe AST -> HL Bytecode -> C Source |
| **Generator** | `gencpp.ml` | `genhl.ml` + `hl2c.ml` |
| **Runtime** | `hxcpp` | `libhl` |
| **Type System** | Class-based, templates | C Structs, `hl_type` |

**HL to C Code Entity Mapping**
```mermaid
graph LR
    subgraph "genhl.ml (Bytecode Gen)"
        T_HL["ttype (Hlcode.ttype)"]
        OP_HL["opcode (Hlcode.opcode)"]
    end

    subgraph "hl2c.ml (C Emitter)"
        CTYPE["ctype (hl2c.ml)"]
        IDENT["ident (hl2c.ml)"]
    end

    T_HL -->|"ctype_no_ptr"| CTYPE
    OP_HL -->|"Emits C code"| IDENT
```
Sources: [src/generators/genhl.ml:32-70](), [src/generators/hl2c.ml:139-169](), [src/generators/hlcode.ml:28-53]()

## Resource Handling
Haxe resources (added via `-resource`) are converted into C++ byte arrays to be embedded in the binary.
1.  `write_resources` iterates through `common_ctx.resources`. [src/generators/gencpp.ml:57-72]()
2.  Each resource is written as an `unsigned char[]` in a separate `.cpp` file under the `hx` namespace. [src/generators/gencpp.ml:60-68]()
3.  A global `::hx::Resource __Resources[]` array is generated in `__resources__.cpp` to allow the runtime to look up resources by name via `GetResources()`. [src/generators/gencpp.ml:89-102]()

Sources: [src/generators/gencpp.ml:53-104]()

---

# Page: JVM Target

# JVM Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/genjvm.ml](src/generators/genjvm.ml)
- [src/generators/genshared.ml](src/generators/genshared.ml)
- [src/generators/jvm/jvmClass.ml](src/generators/jvm/jvmClass.ml)
- [src/generators/jvm/jvmCode.ml](src/generators/jvm/jvmCode.ml)
- [src/generators/jvm/jvmFunctions.ml](src/generators/jvm/jvmFunctions.ml)
- [src/generators/jvm/jvmMethod.ml](src/generators/jvm/jvmMethod.ml)
- [src/generators/jvm/jvmVerificationTypeInfo.ml](src/generators/jvm/jvmVerificationTypeInfo.ml)
- [std/haxe/EnumFlags.hx](std/haxe/EnumFlags.hx)
- [std/haxe/EnumTools.hx](std/haxe/EnumTools.hx)
- [std/haxe/Template.hx](std/haxe/Template.hx)
- [std/java/lang/Boolean.hx](std/java/lang/Boolean.hx)
- [std/java/lang/Byte.hx](std/java/lang/Byte.hx)
- [std/java/lang/Character.hx](std/java/lang/Character.hx)
- [std/java/lang/Double.hx](std/java/lang/Double.hx)
- [std/java/lang/Float.hx](std/java/lang/Float.hx)
- [std/java/lang/Integer.hx](std/java/lang/Integer.hx)
- [std/java/lang/Long.hx](std/java/lang/Long.hx)
- [std/java/lang/Short.hx](std/java/lang/Short.hx)
- [std/jvm/Closure.hx](std/jvm/Closure.hx)
- [std/jvm/DynamicObject.hx](std/jvm/DynamicObject.hx)
- [std/jvm/Enum.hx](std/jvm/Enum.hx)
- [std/jvm/Function.hx](std/jvm/Function.hx)
- [std/jvm/Jvm.hx](std/jvm/Jvm.hx)
- [std/jvm/Object.hx](std/jvm/Object.hx)
- [std/jvm/_std/Reflect.hx](std/jvm/_std/Reflect.hx)
- [std/jvm/_std/Type.hx](std/jvm/_std/Type.hx)
- [std/jvm/_std/sys/thread/Lock.hx](std/jvm/_std/sys/thread/Lock.hx)
- [tests/misc/jvm/projects/StructuralSam/Main.hx](tests/misc/jvm/projects/StructuralSam/Main.hx)
- [tests/misc/jvm/projects/StructuralSam/Setup.hx](tests/misc/jvm/projects/StructuralSam/Setup.hx)
- [tests/misc/jvm/projects/StructuralSam/compile.hxml.stdout](tests/misc/jvm/projects/StructuralSam/compile.hxml.stdout)
- [tests/misc/jvm/projects/StructuralSam/project/test/Listeners.java](tests/misc/jvm/projects/StructuralSam/project/test/Listeners.java)
- [tests/unit/src/unit/issues/Issue10350.hx](tests/unit/src/unit/issues/Issue10350.hx)
- [tests/unit/src/unit/issues/Issue10508.hx](tests/unit/src/unit/issues/Issue10508.hx)
- [tests/unit/src/unit/issues/Issue10571.hx](tests/unit/src/unit/issues/Issue10571.hx)
- [tests/unit/src/unit/issues/Issue12746.hx](tests/unit/src/unit/issues/Issue12746.hx)
- [tests/unit/src/unit/issues/Issue5293.hx](tests/unit/src/unit/issues/Issue5293.hx)
- [tests/unit/src/unit/issues/Issue6705.hx](tests/unit/src/unit/issues/Issue6705.hx)
- [tests/unit/src/unit/issues/Issue8286.hx](tests/unit/src/unit/issues/Issue8286.hx)
- [tests/unit/src/unit/issues/Issue8560.hx](tests/unit/src/unit/issues/Issue8560.hx)
- [tests/unit/src/unit/issues/Issue9372.hx](tests/unit/src/unit/issues/Issue9372.hx)
- [tests/unit/src/unit/issues/Issue9759.hx](tests/unit/src/unit/issues/Issue9759.hx)

</details>



The JVM target enables compilation of Haxe code directly to Java Virtual Machine (JVM) bytecode. This allows Haxe programs to run on any platform that supports the JVM, including Android devices, Java servers, and desktop applications, without requiring a Java source code generation step.

## Architecture

The JVM target consists of several key components that work together to transform Haxe code into JVM bytecode. The process is managed by a pipeline that bridges Haxe's typed expressions to JVM class structures.

**JVM Target Components**

```mermaid
flowchart TB
    subgraph "genjvm.ml Pipeline"
        A["Haxe AST (texpr)"] -- "texpr_to_jvm" --> B["Bytecode Generation"]
        C["Haxe Types"] -- "jsignature_of_type" --> D["JVM Signatures"]
    end

    subgraph "JVM Builder Space"
        E["jvmClass.builder"] -- "spawns" --> F["jvmMethod.builder"]
        F -- "uses" --> G["jvmCode.builder"]
        G -- "manages" --> H["jvmStack: stack"]
    end

    B --> F
    D --> E
    E --> I["jvmWriter.ml: writer"]
    I --> J["Output (.jar / .class)"]

    subgraph "Runtime Support"
        K["jvmFunctions.typed_functions"] -- "manages" --> L["Closure Dispatch"]
        M["jvmConstantPool.constant_pool"] -- "tracks" --> N["Constants"]
    end
```

Sources: [src/generators/genjvm.ml:71-91](), [src/generators/jvm/jvmClass.ml:29-47](), [src/generators/jvm/jvmMethod.ml:148-165]()

The key components are:
- **Type Converter**: Converts Haxe types to JVM signatures using `jsignature_of_type` in `genjvm.ml`. [src/generators/genjvm.ml:171-228]()
- **Class Builder**: Manages class structure, constant pools, and inner classes via `jvmClass.ml`. [src/generators/jvm/jvmClass.ml:29-148]()
- **Method Builder**: High-level builder for method metadata, local variables, and stack frames. [src/generators/jvm/jvmMethod.ml:148-231]()
- **Opcode Builder**: Low-level bytecode emitter with stack size tracking in `jvmCode.ml`.
- **Function Handler**: Manages arity-based dispatch and functional interfaces via `jvmFunctions.ml`. [src/generators/jvm/jvmFunctions.ml:66-128]()

## Type System

The JVM target maps Haxe types to appropriate JVM signatures (`jsignature`).

**Haxe to JVM Type Mapping**

```mermaid
flowchart LR
    subgraph "Haxe Types"
        A["Bool"]
        B["Int"]
        C["Float"]
        D["haxe.Int64"]
        E["jvm.Int16"]
    end

    subgraph "JVM Signatures (jvmSignature.ml)"
        F["TBool (Z)"]
        G["TInt (I)"]
        H["TDouble (D)"]
        I["TLong (J)"]
        J["TShort (S)"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```

Sources: [src/generators/genjvm.ml:157-170](), [src/generators/genjvm.ml:171-228]()

### Basic Types

Haxe basic types are mapped to JVM primitives or boxed types depending on nullability:
- `Bool` → `TBool` (Z) / `java.lang.Boolean`. [src/generators/genjvm.ml:158]()
- `Int` → `TInt` (I) / `java.lang.Integer`. [src/generators/genjvm.ml:161]()
- `Float` → `TDouble` (D) / `java.lang.Double`. [src/generators/genjvm.ml:167]()
- `Single` → `TFloat` (F) / `java.lang.Float`. [src/generators/genjvm.ml:166]()
- `jvm.Int16` → `TShort` (S). [src/generators/genjvm.ml:160]()

### Complex Types

- **Native Arrays**: Mapped to `TArray`. [src/generators/genjvm.ml:189]()
- **Functions**: Haxe functions are mapped to `haxe.jvm.Function`. [src/generators/jvm/jvmFunctions.ml:230-232]()
- **Anonymous Objects**: Handled via `tanon_identification` and mapped to structural classes or `java.lang.Object`. [src/generators/genjvm.ml:78]()

## Code Generation

The generation process is driven by the `texpr_to_jvm` logic in `genjvm.ml`, which traverses the Haxe Typed AST.

### Method and Stack Management

The `jvmMethod.builder` tracks local variables and stack frames to generate the `StackMapTable` attribute required for JVM class verification.

**Method Generation Data Flow**

```mermaid
flowchart TB
    A["texpr_to_jvm: generate"] --> B["jvmMethod: push_scope"]
    B --> C["jvmMethod: add_local"]
    C --> D["jvmCode: Emit Opcodes"]
    D -- "branch target" --> G["jvmMethod: add_stack_frame"]
    G -- "captures" --> H["StackMapTable Entry"]
```

Sources: [src/generators/jvm/jvmMethod.ml:171-200](), [src/generators/jvm/jvmMethod.ml:215-224]()

### Function Dispatch

Because Haxe supports high-order functions with arbitrary arity, the JVM target uses a specialized dispatch system. The `jvmFunctions.ml` module generates `invoke` methods for different argument counts.

- **InvokeDynamic**: Used for calling functions with unknown arity at compile time. [src/generators/jvm/jvmFunctions.ml:179-205]()
- **Typed Functions**: Optimized paths for functions where argument types are known. [src/generators/jvm/jvmFunctions.ml:71-89]()
- **Closures**: Generated via `generate_closures` at the end of the build. [src/generators/genjvm.ml:60-64]()

## Interoperability

### Functional Interfaces

The target identifies Java functional interfaces to allow Haxe functions to be passed directly to Java methods. The preprocessor handles the mapping of Haxe signatures to Java functional interfaces. [src/generators/genjvm.ml:79]()

### Preprocessing

The `genshared.ml` module provides a `preprocessor` that analyzes classes before generation. It handles:
- **Constructor Patching**: Identifying `super()` calls and `this` usage before `super`. [src/generators/genshared.ml:125-194]()
- **Optional Arguments**: Patching methods to handle Haxe's optional parameters on the JVM. [src/generators/genshared.ml:55-81]()
- **Implicit Constructors**: Adding constructors to classes that lack them but inherit from classes with constructors. [src/generators/genshared.ml:120-123]()

## Runtime Library (`jvm.*`)

The Haxe JVM runtime provides essential support for dynamic operations and Haxe-specific semantics.

- **`jvm.Jvm`**: Provides static helpers for `instanceof` checks, reference equality, and dynamic field access. [std/jvm/Jvm.hx:56-60]()
- **Boxing/Unboxing**: Handled by `jvm.Jvm` helpers like `numberToInteger` or `dynamicToDouble` to bridge Java's `Number` hierarchy with Haxe's basic types. [std/jvm/Jvm.hx:228-255]()

### Reflection Implementation

Haxe reflection is implemented using standard `java.lang.reflect`.
- **`Type.getClass`**: Uses `obj.getClass()` and filters out Haxe-specific internal classes. [std/jvm/_std/Type.hx:36-51]()
- **`Type.createInstance`**: Unifies Haxe arguments with Java constructor parameters using `Jvm.unifyCallArguments`. [std/jvm/_std/Type.hx:131-169]()

## Constant Pool Management

The `jvmConstantPool.ml` module manages the `constant_pool` for each class. It deduplicates strings, class references, and method descriptors.

- **`add_path`**: Adds a class reference to the pool. [src/generators/jvm/jvmClass.ml:50]()
- **`add_string`**: Adds a UTF-8 string constant. [src/generators/jvm/jvmClass.ml:191]()

Sources: [src/generators/jvm/jvmClass.ml:31-43](), [src/generators/jvm/jvmConstantPool.ml]()

---

# Page: PHP Target

# PHP Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/CHANGES.txt](extra/CHANGES.txt)
- [src/core/globals.ml](src/core/globals.ml)
- [src/generators/genphp7.ml](src/generators/genphp7.ml)
- [std/cpp/_std/EReg.hx](std/cpp/_std/EReg.hx)
- [std/eval/vm/Context.hx](std/eval/vm/Context.hx)
- [std/flash/_std/EReg.hx](std/flash/_std/EReg.hx)
- [std/js/Syntax.hx](std/js/Syntax.hx)
- [std/js/_std/EReg.hx](std/js/_std/EReg.hx)
- [std/neko/_std/EReg.hx](std/neko/_std/EReg.hx)
- [std/php/Collator.hx](std/php/Collator.hx)
- [std/php/Const.hx](std/php/Const.hx)
- [std/php/Finfo.hx](std/php/Finfo.hx)
- [std/php/Generator.hx](std/php/Generator.hx)
- [std/php/Global.hx](std/php/Global.hx)
- [std/php/Locale.hx](std/php/Locale.hx)
- [std/php/Syntax.hx](std/php/Syntax.hx)
- [std/php/Syntax.macro.hx](std/php/Syntax.macro.hx)
- [std/php/_polyfills.php](std/php/_polyfills.php)
- [std/php/_std/EReg.hx](std/php/_std/EReg.hx)
- [std/php/_std/sys/io/FileInput.hx](std/php/_std/sys/io/FileInput.hx)
- [std/php/_std/sys/io/FileOutput.hx](std/php/_std/sys/io/FileOutput.hx)
- [std/php/_std/sys/net/Socket.hx](std/php/_std/sys/net/Socket.hx)
- [std/php/net/Socket.hx](std/php/net/Socket.hx)
- [tests/unit/src/unit/TestPhp.hx](tests/unit/src/unit/TestPhp.hx)
- [tests/unit/src/unit/TestSyntaxModule.hx](tests/unit/src/unit/TestSyntaxModule.hx)
- [tests/unit/src/unit/issues/Issue7247.hx](tests/unit/src/unit/issues/Issue7247.hx)
- [tests/unit/src/unit/issues/Issue7590.hx](tests/unit/src/unit/issues/Issue7590.hx)
- [tests/unit/src/unit/issues/Issue8053.hx](tests/unit/src/unit/issues/Issue8053.hx)

</details>



The PHP target in Haxe translates Haxe source code into PHP 7.0+ compatible code. It utilizes a specialized generator pipeline, `genphp7.ml`, to handle the conversion of Haxe types, namespaces, and expressions into their PHP equivalents while maintaining Haxe's semantics through a dedicated runtime `Boot` class.

## Compilation Pipeline (genphp7)

The compilation process for PHP involves transforming the typed Haxe AST into PHP source files. This is handled primarily by the `genphp7` generator.

```mermaid
graph TD
    subgraph "Haxe Compiler Core"
        AST["Typed AST (TExpr)"]
    end

    subgraph "src/generators/genphp7.ml"
        Gctx["php_generator_context"]
        Transform["generate_type"]
        ExprGen["generate_expr"]
        Namespace["type_name_used_in_namespace"]
    end

    subgraph "Output Files"
        PHPFiles[".php files"]
        Polyfills["_polyfills.php"]
        Resources["/res/ directory"]
    end

    AST --> Transform
    Transform --> Gctx
    Gctx --> ExprGen
    ExprGen --> Namespace
    Namespace --> PHPFiles
    Transform --> Polyfills
    AST --> Resources
```

The generator maintains a `php_generator_context` to track anonymous structures (`pgc_anons`), namespace caches (`pgc_namespaces_types_cache`), and a buffer for initialization code (`pgc_bottom_buffer`) [src/generators/genphp7.ml:74-92](). The context is reset between file generations using `reset_context` [src/generators/genphp7.ml:97-99]().

Sources: [src/generators/genphp7.ml:1-12](), [src/generators/genphp7.ml:74-92](), [src/generators/genphp7.ml:97-99](), [src/generators/genphp7.ml:175-177]()

## PHP Namespace and Type Handling

Haxe packages are mapped to PHP namespaces. The generator handles reserved PHP keywords by appending `_hx` to identifiers to avoid collisions via `get_real_name` [src/generators/genphp7.ml:210-211]().

### Key Type Paths
The compiler uses specific internal paths for Haxe core types in PHP:
*   **php.Boot**: The main entry point for Haxe-PHP compatibility [src/generators/genphp7.ml:119-119]().
*   **php._Boot.HxEnum**: Base class for all Haxe enums [src/generators/genphp7.ml:123-123]().
*   **php._Boot.HxClass**: Implementation for `Class<Dynamic>` [src/generators/genphp7.ml:127-127]().
*   **php._Boot.HxString**: Implementation for `String` [src/generators/genphp7.ml:131-131]().
*   **php._Boot.HxAnon**: Implementation for anonymous objects [src/generators/genphp7.ml:140-140]().
*   **php._Boot.HxClosure**: Implementation for method closures [src/generators/genphp7.ml:144-144]().
*   **php.Syntax**: Special extern for PHP-specific expressions [src/generators/genphp7.ml:148-148]().

### Name Mangling and Escaping
The function `get_real_name` ensures that Haxe identifiers that are reserved keywords in PHP (like `abstract`, `final`, `yield`, `fn`) are safely renamed [src/generators/genphp7.ml:179-211](). Local variables are also protected from colliding with PHP superglobals (e.g., `$_SERVER`, `$_POST`, `$_GET`) by the `vname` function [src/generators/genphp7.ml:215-220]().

Sources: [src/generators/genphp7.ml:119-164](), [src/generators/genphp7.ml:179-211](), [src/generators/genphp7.ml:215-220]()

## The Boot Class

The `php.Boot` class (defined in `std/php/Boot.hx`) provides the runtime infrastructure required for Haxe features that do not have a direct 1:1 mapping in PHP, such as reflection, metadata, and Haxe-style inheritance.

### Runtime Responsibilities
*   **Initialization**: The `__init__` method sets up UTF-8 encoding and configures the Haxe error handler to convert PHP warnings into `ErrorException` [std/php/Boot.hx:59-82]().
*   **Reflection Support**: Maintains `aliases`, `getters`, `setters`, and `meta` associative arrays to allow `Reflect` and `Type` APIs to function at runtime [std/php/Boot.hx:37-53]().
*   **Class Registration**: Haxe classes register themselves via `registerClass` so they can be resolved by name [std/php/Boot.hx:159-161]().

```mermaid
classDiagram
    class Boot {
        -NativeAssocArray aliases
        -NativeAssocArray classes
        -NativeAssocArray getters
        -NativeAssocArray setters
        -NativeAssocArray meta
        +__init__()
        +registerClass(phpName, haxeName)
        +getClass(phpName) HxClass
        +hasGetter(phpName, prop) Bool
        +getMeta(phpName) Dynamic
    }
    note for Boot "std/php/Boot.hx"
```

Sources: [std/php/Boot.hx:36-53](), [std/php/Boot.hx:59-82](), [std/php/Boot.hx:159-161]()

## PHP FFI and Syntax

Direct PHP integration is achieved through `php.Syntax`. This allows developers to emit raw PHP code or use native PHP constructs that Haxe doesn't natively support in its syntax.

### php.Syntax API
*   **code**: Emits raw PHP code with argument substitution [std/php/Syntax.hx:48-48]().
*   **coalesce**: Generates the PHP null coalescing operator `??` [std/php/Syntax.hx:66-66]().
*   **spaceship**: Generates the spaceship operator `<=>` [std/php/Syntax.hx:59-61]().
*   **foreach**: Maps directly to PHP's `foreach` loop [std/php/Syntax.hx:214-222]().
*   **construct**: Generates a `new` expression for a native PHP class name [std/php/Syntax.hx:232-233]().

### Externs and Global Functions
Classes annotated with `@:phpGlobal` (like `php.Global` and `php.Const`) allow calling native PHP functions and constants as if they were static Haxe members [std/php/Global.hx:10-11](), [std/php/Const.hx:29-30](). This includes core PHP functions like `is_int` [std/php/Global.hx:88-88](), `array_merge` [std/php/Global.hx:196-196](), and constants like `PHP_VERSION_ID` [std/php/Const.hx:39-39]().

```mermaid
graph LR
    subgraph "Haxe Code Entity Space"
        HCode["php.Syntax.code('echo {0}', val)"]
        HGlobal["php.Global.is_int(val)"]
        HConst["php.Const.PHP_EOL"]
    end

    subgraph "Generated PHP Code Space"
        PCode["echo $val;"]
        PGlobal["is_int($val);"]
        PConst["PHP_EOL;"]
    end

    HCode --> PCode
    HGlobal --> PGlobal
    HConst --> PConst
```

Sources: [std/php/Syntax.hx:34-233](), [std/php/Global.hx:10-196](), [std/php/Const.hx:29-48]()

## Resource and File Management

Haxe resources (added via `-resource`) are written to a `res/` directory relative to the output path using `write_resource` [src/generators/genphp7.ml:34-42](). The generator also copies a polyfill file (`_polyfills.php`) to ensure compatibility for functions not present in older PHP 7.0 versions [src/generators/genphp7.ml:175-177]().

Sources: [src/generators/genphp7.ml:34-42](), [src/generators/genphp7.ml:175-177]()

---

# Page: Python Target

# Python Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [std/haxe/Log.hx](std/haxe/Log.hx)
- [std/python/Boot.hx](std/python/Boot.hx)
- [std/python/Lib.hx](std/python/Lib.hx)
- [std/python/Syntax.hx](std/python/Syntax.hx)
- [std/python/_std/Array.hx](std/python/_std/Array.hx)
- [std/python/_std/Math.hx](std/python/_std/Math.hx)
- [std/python/_std/Reflect.hx](std/python/_std/Reflect.hx)
- [std/python/_std/Std.hx](std/python/_std/Std.hx)
- [std/python/_std/String.hx](std/python/_std/String.hx)
- [std/python/_std/Sys.hx](std/python/_std/Sys.hx)
- [std/python/_std/Type.hx](std/python/_std/Type.hx)
- [std/python/_std/haxe/ds/IntMap.hx](std/python/_std/haxe/ds/IntMap.hx)
- [std/python/_std/haxe/ds/ObjectMap.hx](std/python/_std/haxe/ds/ObjectMap.hx)
- [std/python/_std/haxe/ds/StringMap.hx](std/python/_std/haxe/ds/StringMap.hx)
- [std/python/internal/AnonObject.hx](std/python/internal/AnonObject.hx)
- [std/python/internal/ArrayImpl.hx](std/python/internal/ArrayImpl.hx)
- [std/python/internal/HxOverrides.hx](std/python/internal/HxOverrides.hx)
- [std/python/internal/Internal.hx](std/python/internal/Internal.hx)
- [std/python/internal/StringImpl.hx](std/python/internal/StringImpl.hx)
- [std/python/lib/Glob.hx](std/python/lib/Glob.hx)
- [std/python/lib/Math.hx](std/python/lib/Math.hx)
- [std/python/lib/Msvcrt.hx](std/python/lib/Msvcrt.hx)
- [std/python/lib/Os.hx](std/python/lib/Os.hx)
- [std/python/lib/Re.hx](std/python/lib/Re.hx)
- [std/python/lib/Subprocess.hx](std/python/lib/Subprocess.hx)
- [std/python/lib/Sys.hx](std/python/lib/Sys.hx)
- [std/python/lib/Termios.hx](std/python/lib/Termios.hx)
- [std/python/lib/Traceback.hx](std/python/lib/Traceback.hx)
- [std/python/lib/Tty.hx](std/python/lib/Tty.hx)
- [std/python/lib/os/Path.hx](std/python/lib/os/Path.hx)
- [std/python/lib/subprocess/Popen.hx](std/python/lib/subprocess/Popen.hx)
- [std/python/lib/xml/etree/ElementTree.hx](std/python/lib/xml/etree/ElementTree.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue8845.hx](tests/unit/src/unit/issues/Issue8845.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)

</details>



## Purpose and Scope

This document details the Haxe compiler's Python code generation process. It covers the transformation of the Typed AST into Python source code via the `genpy` transformer, the role of the `python.Boot` runtime class, standard library overrides, and the `python.Syntax` FFI for native interoperability.

## Architecture and Data Flow

The Python target follows a transformation pipeline that converts Haxe Typed AST into a Python-compatible structure before emitting source code.

```mermaid
graph TD
    subgraph "Compiler Frontend"
        TypedAST["Typed AST (Type.texpr)"]
    end

    subgraph "Python Generator (src/generators/genpy.ml)"
        Init["Transformer.init"] --> Transform["Transformer.handle_expr"]
        Transform --> KwCheck["KeywordHandler.handle_keywords"]
        KwCheck --> ExprAdjust["Transformer.adjust_expr"]
    end

    subgraph "Runtime Support (std/python/)"
        Boot["python.Boot"]
        HxOver["python.internal.HxOverrides"]
        Internal["python.internal.Internal"]
    end

    TypedAST --> Init
    ExprAdjust --> PythonSource["Generated .py Source"]
    PythonSource -.-> Boot
    PythonSource -.-> HxOver
```

Sources: [src/generators/genpy.ml:103-125](), [std/python/Boot.hx:37-41](), [std/python/internal/HxOverrides.hx:32-35]()

## The genpy Transformer

The core of the Python code generation resides in `src/generators/genpy.ml`. It performs structural adjustments to reconcile Haxe's expression-oriented nature with Python's statement/expression distinction.

### Key Components

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `Transformer` | Main module for AST to Python conversion. | [src/generators/genpy.ml:103-109]() |
| `KeywordHandler` | Manages Python reserved words (e.g., `and`, `del`, `from`). | [src/generators/genpy.ml:67-75]() |
| `adjust_expr` | Handles the "lifting" of expressions that Python treats as statements. | [src/generators/genpy.ml:104-109]() |
| `handle_keywords` | Prefixes reserved identifiers with `_hx_`. | [src/generators/genpy.ml:86-96]() |

### Expression Lifting
Haxe allows blocks and loops to return values (expression-oriented), whereas Python distinguishes between expressions and statements. The `Transformer` uses `a_blocks` within the `adjusted_expr` type to store statements that must precede the final value expression.

Sources: [src/generators/genpy.ml:104-109](), [src/generators/genpy.ml:149-159]()

## Python Boot Class

The `python.Boot` class (defined in `std/python/Boot.hx`) provides essential runtime support for type checking, reflection, and string representation.

### Type Identification and Conversion
The compiler emits calls to `Boot` for runtime type validation and Haxe-compliant stringification.

| Function | Implementation Detail | Source |
| :--- | :--- | :--- |
| `isPyInt` | Uses `isinstance(o, int)` while excluding `bool`. | [std/python/Boot.hx:55-59]() |
| `toString1` | Handles deep recursion (limit 5) and Haxe-specific formatting. | [std/python/Boot.hx:86-97]() |
| `fields` | Extracts object fields using `__dict__` or Haxe internal metadata. | [std/python/Boot.hx:230-245]() |

### Implementation of toString1
`Boot.toString1` is responsible for ensuring that `Std.string()` calls in Haxe produce consistent results across targets. For example, it ensures `1.0` is printed as `1` to match Haxe's `Float` representation.

Sources: [std/python/Boot.hx:108-118](), [std/python/Boot.hx:143-159]()

## Standard Library Overrides

Because Python's native behavior for certain operators and built-ins differs from Haxe semantics, the target uses `python.internal.HxOverrides`.

### Operator Re-implementation
- **Modulo (`%`)**: Python's `%` operator handles negative numbers differently than Haxe. `HxOverrides.mod` and `HxOverrides.modf` provide the Haxe-compliant implementation.
- **Unsigned Right Shift (`>>>`)**: Python lacks a native unsigned right shift. This is simulated by masking the value before shifting.
- **Equality (`==`)**: Arrays in Haxe are compared by reference. `HxOverrides.eq` ensures that `a is b` is used for array comparisons instead of Python's value-based `==`.

```mermaid
graph LR
    subgraph "Haxe Code"
        HaxeOp["a % b"]
    end

    subgraph "HxOverrides (std/python/internal/HxOverrides.hx)"
        Mod["static function mod(a, b)"]
        ModF["static function modf(a, b)"]
    end

    HaxeOp --> |"If Float"| ModF
    HaxeOp --> |"If Int"| Mod
```

Sources: [std/python/internal/HxOverrides.hx:52-57](), [std/python/internal/HxOverrides.hx:146-181]()

## Python Syntax FFI

The `python.Syntax` class provides a Foreign Function Interface (FFI) to access Python-specific features that cannot be expressed in standard Haxe.

### Core FFI Functions
- `Syntax.code(code, args)`: Inlines raw Python code with argument substitution.
- `Syntax.field(o, field)`: Direct Python attribute access, bypassing Haxe's visibility or property rules.
- `Syntax.tuple(args)`: Creates a native Python `tuple`.
- `Syntax.importModule(module)`: Generates a Python `import` statement.

Sources: [std/python/Syntax.hx](), [src/generators/genpy.ml:177-183]()

## Native Interoperability

The Python target uses specific metadata to facilitate interaction with native Python libraries.

| Metadata | Purpose |
| :--- | :--- |
| `@:pythonImport` | Specifies the Python module to import for an `extern` class. |
| `@:native` | Maps a Haxe identifier to a different name in the generated Python. |
| `@:nativeGen` | Marks a class to be generated without Haxe-specific runtime overhead. |

### System Integration
`Sys.hx` for the Python target delegates directly to Python's `os`, `sys`, and `subprocess` modules. For instance, `Sys.args()` uses `python.lib.Sys.argv` but slices off the first element (the script name) to match Haxe's `Sys.args` specification.

Sources: [std/python/_std/Sys.hx:47-50](), [std/python/_std/Sys.hx:104-109]()

## Reflection and Type System

The Python target implements Haxe's reflection API by mapping Haxe types to Python's internal type objects and handling anonymous objects via `python.internal.AnonObject`.

### Reflection Implementation Details

```mermaid
graph TD
    subgraph "Haxe Reflection API (std/python/_std/Type.hx)"
        getClass["Type.getClass"]
        getEnum["Type.getEnum"]
        typeof["Type.typeof"]
    end

    subgraph "Python Runtime Support"
        UBuiltins["python.internal.UBuiltins (isinstance, type)"]
        BootInternal["python.Boot (isClass, isAnonObject)"]
        AnonObj["python.internal.AnonObject"]
    end

    getClass --> UBuiltins
    getEnum --> UBuiltins
    typeof --> BootInternal
    typeof --> AnonObj
```

Sources: [std/python/_std/Type.hx](), [std/python/Boot.hx:64-70](), [std/python/internal/AnonObject.hx]()

---

# Page: HashLink Target

# HashLink Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [std/cpp/_std/haxe/ds/Int64Map.hx](std/cpp/_std/haxe/ds/Int64Map.hx)
- [std/cpp/_std/haxe/ds/Map.hx](std/cpp/_std/haxe/ds/Map.hx)
- [std/haxe/ds/Int64Map.hx](std/haxe/ds/Int64Map.hx)
- [std/haxe/ds/Map.hx](std/haxe/ds/Map.hx)
- [std/hl/Api.hx](std/hl/Api.hx)
- [std/hl/Bytes.hx](std/hl/Bytes.hx)
- [std/hl/Format.hx](std/hl/Format.hx)
- [std/hl/GUID.hx](std/hl/GUID.hx)
- [std/hl/Gc.hx](std/hl/Gc.hx)
- [std/hl/Profile.hx](std/hl/Profile.hx)
- [std/hl/_std/Math.hx](std/hl/_std/Math.hx)
- [std/hl/_std/Reflect.hx](std/hl/_std/Reflect.hx)
- [std/hl/_std/Std.hx](std/hl/_std/Std.hx)
- [std/hl/_std/String.hx](std/hl/_std/String.hx)
- [std/hl/_std/Type.hx](std/hl/_std/Type.hx)
- [std/hl/_std/haxe/crypto/Md5.hx](std/hl/_std/haxe/crypto/Md5.hx)
- [std/hl/_std/haxe/crypto/Sha1.hx](std/hl/_std/haxe/crypto/Sha1.hx)
- [std/hl/_std/haxe/ds/Int64Map.hx](std/hl/_std/haxe/ds/Int64Map.hx)
- [std/hl/types/ArrayBase.hx](std/hl/types/ArrayBase.hx)
- [std/hl/types/ArrayBytes.hx](std/hl/types/ArrayBytes.hx)
- [std/hl/types/ArrayDyn.hx](std/hl/types/ArrayDyn.hx)
- [std/hl/types/ArrayObj.hx](std/hl/types/ArrayObj.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/misc/hl/projects/Issue12401/Main.hx](tests/misc/hl/projects/Issue12401/Main.hx)
- [tests/misc/hl/projects/Issue12401/compile.hxml](tests/misc/hl/projects/Issue12401/compile.hxml)
- [tests/unit/src/unit/TestHL.hx](tests/unit/src/unit/TestHL.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)
- [tests/unit/src/unit/issues/Issue9874.hx](tests/unit/src/unit/issues/Issue9874.hx)

</details>



HashLink is a high-performance runtime target for Haxe. The compiler translates Haxe Typed AST into HashLink bytecode (`.hl`), which can be executed by the HashLink virtual machine (JIT/Interpreter) or further compiled to native C code via the `hl2c` backend.

## Architecture Overview

The HashLink generation pipeline consists of several stages, moving from Haxe types to a register-based bytecode format.

```mermaid
graph TD
    subgraph "Haxe Compiler (OCaml)"
        T["Typed AST"] --> G["genhl.ml (Generator)"]
        G --> O["hlopt.ml (Optimizer)"]
        O --> B["Hlcode.code (Bytecode Structure)"]
        B --> C["hl2c.ml (C Backend)"]
    end

    subgraph "HashLink Runtime (C)"
        B --> VM["HashLink Interpreter/JIT"]
        C --> HLC["Native C Code"]
        HLC --> EXE["Executable"]
    end

    style G fill:none
    style O fill:none
    style C fill:none
```
Sources: [src/generators/genhl.ml:1-124](), [src/generators/hl2c.ml:59-87](), [src/generators/hlopt.ml:29-52]()

## The genhl Pipeline

The main entry point for HashLink generation is `genhl.ml`. It maintains a `context` that maps Haxe symbols to HashLink indices (strings, floats, ints, types, and functions).

### Context and Lookup
The generator uses `lookup` structures to ensure deduplication of constants and types.

| Entity | Code Identifier | Description |
| :--- | :--- | :--- |
| **Registers** | `mregs` | Local variables within a method context. |
| **Opcodes** | `mops` | The stream of instructions for a function. |
| **Globals** | `cglobals` | Static variables and class definitions. |
| **Natives** | `cnatives` | External functions marked with `@:hlNative`. |

Sources: [src/generators/genhl.ml:52-70](), [src/generators/genhl.ml:89-124]()

### Type Mapping
Haxe types are mapped to `Hlcode.ttype`. Unlike some targets, HashLink preserves high-level type information (like class structures and enums) in the bytecode.

```mermaid
classDiagram
    class ttype {
        <<enumeration>>
        HVoid
        HUI8
        HUI16
        HI32
        HI64
        HF32
        HF64
        HBool
        HBytes
        HDyn
        HFun
        HObj
        HVirtual
        HEnum
        HRef
        HNull
    }
    class class_proto {
        string pname
        int pid
        class_proto psuper
        field_proto[] pproto
    }
    ttype --> class_proto : HObj/HStruct
```
Sources: [src/generators/hlcode.ml:28-53](), [src/generators/hlcode.ml:54-67]()

## Bytecode Optimizer (`hlopt.ml`)

Before the bytecode is finalized, it passes through `hlopt.ml`. This optimizer operates on a Control Flow Graph (CFG) composed of `block` entities.

Key Optimization Tasks:
1.  **Dead Code Elimination**: Removing unreachable `opcode` sequences.
2.  **Register Coalescing**: Reducing the number of registers used by analyzing variable lifespans via `opcode_fx`.
3.  **Control Flow Simplification**: Merging blocks and optimizing jumps (`CJCond`, `CJAlways`).

Sources: [src/generators/hlopt.ml:40-52](), [src/generators/hlopt.ml:64-84](), [src/generators/hlopt.ml:85-181]()

## C Backend (`hl2c.ml`)

The `hl2c` backend translates the `Hlcode.code` object into human-readable C code. This allows Haxe programs to be compiled with standard C compilers (GCC, Clang, MSVC) for maximum performance.

### Type Translation
The function `ctype` in `hl2c.ml` determines the C representation of HashLink types:

| HL Type | C Representation | Source |
| :--- | :--- | :--- |
| `HI32` | `int` | [src/generators/hl2c.ml:143]() |
| `HI64` | `int64` | [src/generators/hl2c.ml:144]() |
| `HF64` | `double` | [src/generators/hl2c.ml:146]() |
| `HBytes` | `vbyte*` | [src/generators/hl2c.ml:148]() |
| `HDyn` | `vdynamic*` | [src/generators/hl2c.ml:149]() |
| `HObj` | `struct _[name]*` | [src/generators/hl2c.ml:151]() |

### Code Module Organization
The backend organizes code into `code_module` objects to handle dependencies and avoid massive single-file outputs. It generates:
-   **Functions**: Direct translation of `fundecl`.
-   **Type Descriptors**: Static `hl_type` structs used for runtime reflection.
-   **Field Hashes**: Pre-calculated hashes for dynamic field access via the `hash` function.

Sources: [src/generators/hl2c.ml:42-58](), [src/generators/hl2c.ml:139-165](), [src/generators/hl2c.ml:242-253]()

## HashLink Interpreter (`hlinterp.ml`)

For macro execution and quick testing, Haxe includes an OCaml-based HashLink interpreter.

-   **Value Representation**: The `value` variant handles runtime data, including `VObj` for objects and `VClosure` for functions.
-   **Execution Loop**: It simulates the HL VM stack (`stack`) and global table (`t_globals`).
-   **Prototypes**: The `get_proto` function lazily builds class structures including method tables (`pmethods`) and field bindings.

Sources: [src/generators/hlinterp.ml:26-46](), [src/generators/hlinterp.ml:106-120](), [src/generators/hlinterp.ml:184-201]()

## Runtime Support (Standard Library)

The HashLink target relies on a specialized `_std` implementation in Haxe.

### Reflection and Type Initialization
The `Type` class in `std/hl/_std/Type.hx` interacts directly with the HL runtime via `untyped $allTypes()`.
-   `initClass`: Allocates the runtime object representing a class and registers its name.
-   `initEnum`: Sets up enum constructor mappings (`__emap__`).
-   `resolveClass` / `resolveEnum`: Look up types in the `allTypes` map.

Sources: [std/hl/_std/Type.hx:42-59](), [std/hl/_std/Type.hx:78-97](), [std/hl/_std/Type.hx:137-149]()

### Array Implementations
HashLink uses specific array classes for performance, defined in `hl.types`. `ArrayBase` provides the core allocation logic for specialized types.

| Allocation Function | Result Type | Source |
| :--- | :--- | :--- |
| `allocI32` | `ArrayBytes.ArrayI32` | [std/hl/types/ArrayBase.hx:120-126]() |
| `allocF64` | `ArrayBytes.ArrayF64` | [std/hl/types/ArrayBase.hx:152-158]() |
| `allocUI8` | `ArrayBytes.ArrayUI8` | [std/hl/types/ArrayBase.hx:128-134]() |

Sources: [std/hl/types/ArrayBase.hx:42-108](), [std/hl/types/ArrayBase.hx:120-179]()

---

# Page: JavaScript Target

# JavaScript Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/genjs.ml](src/generators/genjs.ml)
- [std/Reflect.hx](std/Reflect.hx)
- [std/Type.hx](std/Type.hx)
- [std/cpp/EnumBase.hx](std/cpp/EnumBase.hx)
- [std/cpp/_std/Reflect.hx](std/cpp/_std/Reflect.hx)
- [std/cpp/_std/Type.hx](std/cpp/_std/Type.hx)
- [std/flash/Boot.hx](std/flash/Boot.hx)
- [std/flash/_std/Reflect.hx](std/flash/_std/Reflect.hx)
- [std/flash/_std/Type.hx](std/flash/_std/Type.hx)
- [std/flash/_std/haxe/Http.hx](std/flash/_std/haxe/Http.hx)
- [std/haxe/Http.hx](std/haxe/Http.hx)
- [std/haxe/http/HttpBase.hx](std/haxe/http/HttpBase.hx)
- [std/haxe/http/HttpJs.hx](std/haxe/http/HttpJs.hx)
- [std/haxe/http/HttpNodeJs.hx](std/haxe/http/HttpNodeJs.hx)
- [std/haxe/io/ArrayBufferView.hx](std/haxe/io/ArrayBufferView.hx)
- [std/haxe/io/Float32Array.hx](std/haxe/io/Float32Array.hx)
- [std/haxe/io/Float64Array.hx](std/haxe/io/Float64Array.hx)
- [std/haxe/io/Int32Array.hx](std/haxe/io/Int32Array.hx)
- [std/haxe/io/UInt16Array.hx](std/haxe/io/UInt16Array.hx)
- [std/haxe/io/UInt32Array.hx](std/haxe/io/UInt32Array.hx)
- [std/haxe/io/UInt8Array.hx](std/haxe/io/UInt8Array.hx)
- [std/js/Boot.hx](std/js/Boot.hx)
- [std/js/Browser.hx](std/js/Browser.hx)
- [std/js/Cookie.hx](std/js/Cookie.hx)
- [std/js/Error.hx](std/js/Error.hx)
- [std/js/Function.hx](std/js/Function.hx)
- [std/js/JsIterator.hx](std/js/JsIterator.hx)
- [std/js/Lib.hx](std/js/Lib.hx)
- [std/js/Object.hx](std/js/Object.hx)
- [std/js/Promise.hx](std/js/Promise.hx)
- [std/js/Set.hx](std/js/Set.hx)
- [std/js/Symbol.hx](std/js/Symbol.hx)
- [std/js/_std/Reflect.hx](std/js/_std/Reflect.hx)
- [std/js/_std/Std.hx](std/js/_std/Std.hx)
- [std/js/_std/Type.hx](std/js/_std/Type.hx)
- [std/js/_std/haxe/io/ArrayBufferView.hx](std/js/_std/haxe/io/ArrayBufferView.hx)
- [std/js/_std/haxe/io/Bytes.hx](std/js/_std/haxe/io/Bytes.hx)
- [std/js/_std/haxe/io/Float32Array.hx](std/js/_std/haxe/io/Float32Array.hx)
- [std/js/_std/haxe/io/Float64Array.hx](std/js/_std/haxe/io/Float64Array.hx)
- [std/js/_std/haxe/io/Int32Array.hx](std/js/_std/haxe/io/Int32Array.hx)
- [std/js/_std/haxe/io/UInt16Array.hx](std/js/_std/haxe/io/UInt16Array.hx)
- [std/js/_std/haxe/io/UInt32Array.hx](std/js/_std/haxe/io/UInt32Array.hx)
- [std/js/_std/haxe/io/UInt8Array.hx](std/js/_std/haxe/io/UInt8Array.hx)
- [std/js/html/CSSStyleDeclaration.hx](std/js/html/CSSStyleDeclaration.hx)
- [std/js/html/CanvasElement.hx](std/js/html/CanvasElement.hx)
- [std/js/html/DOMElement.hx](std/js/html/DOMElement.hx)
- [std/js/html/DOMImplementation.hx](std/js/html/DOMImplementation.hx)
- [std/js/html/Document.hx](std/js/html/Document.hx)
- [std/js/html/Element.hx](std/js/html/Element.hx)
- [std/js/html/EventListener.hx](std/js/html/EventListener.hx)
- [std/js/html/FullscreenOptions.hx](std/js/html/FullscreenOptions.hx)
- [std/js/html/LinkElement.hx](std/js/html/LinkElement.hx)
- [std/js/html/MediaElement.hx](std/js/html/MediaElement.hx)
- [std/js/html/NamedNodeMap.hx](std/js/html/NamedNodeMap.hx)
- [std/js/html/Node.hx](std/js/html/Node.hx)
- [std/js/html/ShadowRoot.hx](std/js/html/ShadowRoot.hx)
- [std/js/html/StorageEvent.hx](std/js/html/StorageEvent.hx)
- [std/js/html/TrackElement.hx](std/js/html/TrackElement.hx)
- [std/js/html/Window.hx](std/js/html/Window.hx)
- [std/js/lib/Date.hx](std/js/lib/Date.hx)
- [std/js/lib/Function.hx](std/js/lib/Function.hx)
- [std/js/lib/HaxeIterator.hx](std/js/lib/HaxeIterator.hx)
- [std/js/lib/Iterator.hx](std/js/lib/Iterator.hx)
- [std/js/lib/KeyValue.hx](std/js/lib/KeyValue.hx)
- [std/js/lib/Map.hx](std/js/lib/Map.hx)
- [std/js/lib/Object.hx](std/js/lib/Object.hx)
- [std/js/lib/Promise.hx](std/js/lib/Promise.hx)
- [std/js/lib/RegExp.hx](std/js/lib/RegExp.hx)
- [std/js/lib/Set.hx](std/js/lib/Set.hx)
- [std/js/lib/Symbol.hx](std/js/lib/Symbol.hx)
- [std/neko/Boot.hx](std/neko/Boot.hx)
- [std/neko/_std/Reflect.hx](std/neko/_std/Reflect.hx)
- [std/neko/_std/Type.hx](std/neko/_std/Type.hx)
- [std/php/Boot.hx](std/php/Boot.hx)
- [std/php/_std/Reflect.hx](std/php/_std/Reflect.hx)
- [std/php/_std/Type.hx](std/php/_std/Type.hx)
- [std/sys/Http.hx](std/sys/Http.hx)
- [tests/unit/compile-js.hxml](tests/unit/compile-js.hxml)
- [tests/unit/src/unit/TestHttps.hx](tests/unit/src/unit/TestHttps.hx)
- [tests/unit/src/unit/issues/Issue3494.hx](tests/unit/src/unit/issues/Issue3494.hx)
- [tests/unit/src/unit/issues/Issue5742.hx](tests/unit/src/unit/issues/Issue5742.hx)
- [tests/unit/src/unit/issues/Issue7656.hx](tests/unit/src/unit/issues/Issue7656.hx)
- [tests/unit/src/unit/issues/Issue9757.hx](tests/unit/src/unit/issues/Issue9757.hx)

</details>



The Haxe JavaScript target translates Haxe source code into functional JavaScript. The generator supports multiple ECMAScript editions (ES5 and ES6+) and provides a robust runtime environment through `js.Boot` to bridge Haxe's type system (classes, enums, interfaces) with JavaScript's prototype-based nature.

## Compilation Pipeline (`genjs.ml`)

The core of the JavaScript generation is implemented in `src/generators/genjs.ml`. The compiler follows a structured approach to transform the Typed AST into JavaScript source code.

### The Generation Context
The `ctx` record stores the state of the current generation, including the output buffer (`buf`), sourcemap information (`smap`), and flags for ES version compatibility (`es_version`) [src/generators/genjs.ml:27-49]().

### Identifier Handling and Keywords
Haxe ensures generated JavaScript is valid by escaping reserved keywords. 
- **ES5 Keywords**: A set of standard keywords (e.g., `class`, `const`, `await`) are tracked in `es5kwds` [src/generators/genjs.ml:72-79]().
- **Identifier Transformation**: The `ident` function prefixes Haxe identifiers with `$` if they collide with JavaScript keywords [src/generators/genjs.ml:112-112]().
- **Field Access**: The `field` function determines if a property can be accessed via dot notation (e.g., `.name`) or requires bracket notation (e.g., `["class"]`) [src/generators/genjs.ml:110-110]().
- **Variable Sanitization**: The `check_var_declaration` function ensures local variables do not collide with global JS objects like `JSON`, `window`, or `console` by prefixing them with `$` [src/generators/genjs.ml:87-97](), [src/generators/genjs.ml:113-113]().

### ES5 vs. ES6+ Generation
The generator adjusts its output based on the `es_version` flag:
- **Rest Parameters**: For ES5, trailing `Rest<T>` arguments are handled by manually slicing the `arguments` object in a loop to maintain VM optimization via `declare_rest_args_legacy` [src/generators/genjs.ml:201-210]().
- **Static Fields**: In ES6, static methods are generated using standard class syntax. In ES5, or for specific reserved names like `length` or `name`, the generator may use `.$name` to avoid conflicts with native Function properties [src/generators/genjs.ml:115-126]().

### Code Generation Flow
The following diagram illustrates how Haxe entities are mapped to JavaScript structures within `genjs.ml`:

**Haxe to JS Translation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HaxeClass["Haxe Class"]
        HaxeEnum["Haxe Enum"]
        HaxeInterface["Haxe Interface"]
    end

    subgraph "Code Entity Space (genjs.ml)"
        TClass["tclass (Type.hx)"]
        TEnum["tenum (Type.hx)"]
        
        gen["genjs.ml"]
        spr["spr (print to buffer)"]
        newline["newline (add semicolon/nl)"]
        
        js_boot["js.Boot (Runtime)"]
    end

    HaxeClass --> TClass
    HaxeEnum --> TEnum
    
    TClass --> gen
    TEnum --> gen
    
    gen --> spr
    gen --> newline
    
    spr --> JS_Output["Output JS File"]
    js_boot -.-> JS_Output
```
Sources: [src/generators/genjs.ml:27-49](), [src/generators/genjs.ml:156-160](), [src/generators/genjs.ml:168-172]()

## The `js.Boot` Runtime

`js.Boot` is the core support class injected into the generated JavaScript to provide Haxe-specific runtime logic. It handles type checking, inheritance, and string representation.

### Type Checking and Reflection
Haxe's `Std.isOfType` and `cast` operations rely on `js.Boot` functions:
- **`__instanceof`**: Implements Haxe's cross-platform type checking. It handles basic types (`Int`, `Float`, `String`, `Bool`) via `typeof` and complex types via prototype chain inspection or specific Haxe metadata [std/js/Boot.hx:165-207]().
- **`__interfLoop`**: Recursively checks if a class or any of its parents implement a specific interface by looking for the `__interfaces__` property [std/js/Boot.hx:146-163]().
- **`getClass`**: Retrieves the Haxe class of an object, handling special cases like Arrays and native JS objects [std/js/Boot.hx:41-55]().

### Feature-Based Compilation
Haxe uses a "feature" system to only include necessary `js.Boot` code. The `__define_feature__` and `__feature__` calls in `js.Boot` and `Std` allow the compiler's Dead Code Elimination (DCE) to remove unused runtime helpers. For example, `js.Boot.isClass` is only included if the compiler detects a need for class metadata at runtime [std/js/Boot.hx:30-38](), [std/js/_std/Std.hx:72-90]().

### Core Implementation Table
| Haxe Operation | `js.Boot` Implementation | Logic |
| :--- | :--- | :--- |
| `Std.string(v)` | `__string_rec(v, "")` | Recursively stringifies objects, arrays, and enums. Handles circular references via recursion depth check [std/js/Boot.hx:58-144](). |
| `cast(v, T)` | `__cast(v, T)` | Performs `__instanceof` check and throws if it fails. Only included if `typed_cast` feature is used [std/js/Boot.hx:217-222](). |
| `Interface` check | `__implements(o, iface)` | Uses `__interfLoop` to traverse `__interfaces__` [std/js/Boot.hx:213-215](). |

Sources: [std/js/Boot.hx:28-222](), [std/js/_std/Std.hx:33-49]()

## Reflection API Implementation

The `Type` and `Reflect` classes are implemented in `std/js/_std/` to utilize native JavaScript capabilities for Haxe's reflection requirements.

### `Reflect` (`std/js/_std/Reflect.hx`)
- **`field`**: Uses standard bracket access `o[field]` wrapped in a try-catch for safety [std/js/_std/Reflect.hx:29-34]().
- **`getProperty`**: Checks for the existence of `__properties__` (a mapping generated by `genjs.ml`) to call Haxe getters [std/js/_std/Reflect.hx:40-44]().
- **`callMethod`**: Uses native `js.lib.Function.prototype.apply` to execute functions with a specific context [std/js/_std/Reflect.hx:54-56]().

### `Type` (`std/js/_std/Type.hx`)
- **`typeof`**: Maps JavaScript `typeof` results to Haxe `ValueType` enums. It distinguishes between `TInt` and `TFloat` by checking if the number is within the 32-bit integer range [std/js/_std/Type.hx:192-229]().
- **`createInstance`**: Uses `js.lib.Function.prototype.bind` and `js.Syntax.code` to instantiate classes with dynamic arguments [std/js/_std/Type.hx:91-94]().
- **`resolveClass`**: Looks up classes in the global `$hxClasses` object, which is populated during module initialization [std/js/_std/Type.hx:82-84]().

Sources: [std/js/_std/Reflect.hx:22-118](), [std/js/_std/Type.hx:35-229]()

## JavaScript Target Architecture

The interaction between the compiler generator and the Haxe standard library (std) is essential for the JS target.

**JS Target System Interaction**
```mermaid
graph LR
    subgraph "Compiler (OCaml)"
        genjs["genjs.ml"]
        sourcemap["JsSourcemap.ml"]
    end

    subgraph "Generated JS Output"
        Main["Entry Point"]
        Classes["Haxe Classes"]
        hxClasses["$hxClasses Registry"]
        hxEnums["$hxEnums Registry"]
    end

    subgraph "Standard Library (Haxe)"
        Boot["js.Boot.hx"]
        JS_Std["std/js/_std/Std.hx"]
        JS_Type["std/js/_std/Type.hx"]
    end

    genjs --> Main
    genjs --> Classes
    genjs --> hxClasses
    genjs --> hxEnums
    
    Boot --> Classes
    JS_Std --> Classes
    JS_Type --> hxClasses
    JS_Type --> hxEnums
    
    Main -.-> Boot
```
Sources: [src/generators/genjs.ml:1-49](), [std/js/Boot.hx:28-40](), [std/js/_std/Type.hx:64-89]()

## DOM and Browser Externs

Haxe provides comprehensive externs for the JavaScript environment under `js.html.*`. These classes (e.g., `Window`, `Document`, `Element`) do not generate code themselves but define the API for interacting with the browser's native DOM [std/js/html/Window.hx](), [std/js/html/Document.hx]().

- **`js.Syntax`**: Provides a way to inject raw JavaScript or use specific JS operators (like `delete`, `typeof`, `instanceof`) that don't have direct Haxe equivalents [std/js/_std/Reflect.hx:99-99](), [std/js/Boot.hx:64-64]().
- **Native Classes**: Standard Haxe types like `String`, `Array`, and `Date` are mapped to their native JS counterparts in the `__init__` block of `Std.hx` using `Object.defineProperty` to ensure they are not enumerable [std/js/_std/Std.hx:71-90]().
- **Library Utilities**: `js.Lib` provides access to platform-specific features like `debugger`, `eval`, and `require` [std/js/Lib.hx:29-68]().

Sources: [std/js/_std/Std.hx:71-90](), [std/js/Lib.hx:29-161](), [std/js/html/Element.hx]()

---

# Page: Lua Target

# Lua Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/genlua.ml](src/generators/genlua.ml)
- [std/hl/Abstract.hx](std/hl/Abstract.hx)
- [std/hl/BaseType.hx](std/hl/BaseType.hx)
- [std/hl/BytesAccess.hx](std/hl/BytesAccess.hx)
- [std/hl/CArray.hx](std/hl/CArray.hx)
- [std/hl/Type.hx](std/hl/Type.hx)
- [std/lua/Bit.hx](std/lua/Bit.hx)
- [std/lua/Boot.hx](std/lua/Boot.hx)
- [std/lua/Coroutine.hx](std/lua/Coroutine.hx)
- [std/lua/Debug.hx](std/lua/Debug.hx)
- [std/lua/Ffi.hx](std/lua/Ffi.hx)
- [std/lua/Io.hx](std/lua/Io.hx)
- [std/lua/Jit.hx](std/lua/Jit.hx)
- [std/lua/Lib.hx](std/lua/Lib.hx)
- [std/lua/LocaleCategory.hx](std/lua/LocaleCategory.hx)
- [std/lua/Lua.hx](std/lua/Lua.hx)
- [std/lua/Math.hx](std/lua/Math.hx)
- [std/lua/NativeStringTools.hx](std/lua/NativeStringTools.hx)
- [std/lua/Os.hx](std/lua/Os.hx)
- [std/lua/Package.hx](std/lua/Package.hx)
- [std/lua/PairTools.hx](std/lua/PairTools.hx)
- [std/lua/Result.hx](std/lua/Result.hx)
- [std/lua/Syntax.hx](std/lua/Syntax.hx)
- [std/lua/Table.hx](std/lua/Table.hx)
- [std/lua/TableStruct.hx](std/lua/TableStruct.hx)
- [std/lua/TableTools.hx](std/lua/TableTools.hx)
- [std/lua/Thread.hx](std/lua/Thread.hx)
- [std/lua/Time.hx](std/lua/Time.hx)
- [std/lua/_lua/_hx_anon_to_field.lua](std/lua/_lua/_hx_anon_to_field.lua)
- [std/lua/_lua/_hx_bit.lua](std/lua/_lua/_hx_bit.lua)
- [std/lua/_lua/_hx_bit_clamp.lua](std/lua/_lua/_hx_bit_clamp.lua)
- [std/lua/_lua/_hx_module_varargs.lua](std/lua/_lua/_hx_module_varargs.lua)
- [std/lua/_lua/_hx_tab_array_jit.lua](std/lua/_lua/_hx_tab_array_jit.lua)
- [std/lua/_std/EReg.hx](std/lua/_std/EReg.hx)
- [std/lua/_std/Math.hx](std/lua/_std/Math.hx)
- [std/lua/_std/Reflect.hx](std/lua/_std/Reflect.hx)
- [std/lua/_std/Std.hx](std/lua/_std/Std.hx)
- [std/lua/_std/String.hx](std/lua/_std/String.hx)
- [std/lua/_std/Sys.hx](std/lua/_std/Sys.hx)
- [std/lua/_std/Type.hx](std/lua/_std/Type.hx)
- [std/lua/_std/haxe/ds/IntMap.hx](std/lua/_std/haxe/ds/IntMap.hx)
- [std/lua/_std/haxe/ds/ObjectMap.hx](std/lua/_std/haxe/ds/ObjectMap.hx)
- [std/lua/_std/haxe/ds/StringMap.hx](std/lua/_std/haxe/ds/StringMap.hx)
- [std/lua/_std/sys/FileSystem.hx](std/lua/_std/sys/FileSystem.hx)
- [std/lua/_std/sys/net/Host.hx](std/lua/_std/sys/net/Host.hx)
- [std/lua/lib/lrexlib/Rex.hx](std/lua/lib/lrexlib/Rex.hx)
- [std/lua/lib/luasocket/socket/Dns.hx](std/lua/lib/luasocket/socket/Dns.hx)
- [std/lua/lib/luv/Misc.hx](std/lua/lib/luv/Misc.hx)
- [std/lua/lib/luv/Os.hx](std/lua/lib/luv/Os.hx)
- [std/lua/lib/luv/fs/FileSystem.hx](std/lua/lib/luv/fs/FileSystem.hx)
- [std/lua/lib/luv/fs/Open.hx](std/lua/lib/luv/fs/Open.hx)
- [std/lua/lib/luv/net/Dns.hx](std/lua/lib/luv/net/Dns.hx)
- [std/python/lib/Struct.hx](std/python/lib/Struct.hx)
- [std/sys/ssl/DigestAlgorithm.hx](std/sys/ssl/DigestAlgorithm.hx)
- [tests/misc/lua/projects/Issue10874/Main.hx](tests/misc/lua/projects/Issue10874/Main.hx)
- [tests/misc/lua/projects/Issue10874/compile-fail.hxml](tests/misc/lua/projects/Issue10874/compile-fail.hxml)
- [tests/misc/lua/projects/Issue10874/compile-fail.hxml.stderr](tests/misc/lua/projects/Issue10874/compile-fail.hxml.stderr)
- [tests/misc/lua/projects/Issue10979/embedded-native.hxml](tests/misc/lua/projects/Issue10979/embedded-native.hxml)
- [tests/misc/lua/projects/Issue10979/embedded.hxml](tests/misc/lua/projects/Issue10979/embedded.hxml)
- [tests/misc/lua/projects/Issue11013/Main.hx](tests/misc/lua/projects/Issue11013/Main.hx)
- [tests/misc/lua/projects/Issue11013/compile.hxml](tests/misc/lua/projects/Issue11013/compile.hxml)
- [tests/misc/lua/projects/Issue11013/compile.hxml.stdout](tests/misc/lua/projects/Issue11013/compile.hxml.stdout)
- [tests/misc/lua/projects/Issue9412/Main.hx](tests/misc/lua/projects/Issue9412/Main.hx)
- [tests/misc/lua/projects/Issue9412/RunScript.hx](tests/misc/lua/projects/Issue9412/RunScript.hx)
- [tests/misc/lua/projects/Issue9412/compile.hxml](tests/misc/lua/projects/Issue9412/compile.hxml)
- [tests/unit/src/unit/TestLua.hx](tests/unit/src/unit/TestLua.hx)
- [tests/unit/src/unit/issues/Issue10879.hx](tests/unit/src/unit/issues/Issue10879.hx)
- [tests/unit/src/unit/issues/Issue11888.hx](tests/unit/src/unit/issues/Issue11888.hx)
- [tests/unit/src/unit/issues/Issue12118.hx](tests/unit/src/unit/issues/Issue12118.hx)
- [tests/unit/src/unit/issues/Issue12530.hx](tests/unit/src/unit/issues/Issue12530.hx)
- [tests/unit/src/unit/issues/Issue12700.hx](tests/unit/src/unit/issues/Issue12700.hx)
- [tests/unit/src/unit/issues/Issue9484.hx](tests/unit/src/unit/issues/Issue9484.hx)

</details>



The Haxe Lua target translates Haxe source code into Lua source code. It supports multiple Lua versions (5.1, 5.2, 5.3) and provides specialized support for LuaJIT. The generation process focuses on simulating Haxe's object-oriented features using Lua tables and metatables while maintaining performance through specific optimizations like multi-return handling and local variable reuse.

## Overview of the Compilation Pipeline

The Lua code generation is primarily handled by the `genlua.ml` emitter. It transforms the Typed AST (Texpr) into a string buffer representing Lua source code.

### Key Components

| Component | File Path | Responsibility |
| --- | --- | --- |
| **Genlua Emitter** | `src/generators/genlua.ml` | Core OCaml module that iterates over typed classes and expressions to output Lua code. |
| **Lua Boot** | `std/lua/Boot.hx` | Runtime support for type checking, inheritance, and Haxe-specific platform logic. |
| **Table OOP** | `src/generators/genlua.ml` | Logic for simulating classes and interfaces using Lua tables. |
| **Lua API Externs** | `std/lua/Lua.hx`, `std/lua/Table.hx` | Haxe definitions for native Lua functions and data structures. |

### Data Flow Diagram
This diagram illustrates how Haxe entities are mapped to Lua constructs during the generation phase.

**Haxe to Lua Entity Mapping**
```mermaid
graph TD
    subgraph "Haxe Code Entity Space"
        HClass["TClassDecl (TClass)"]
        HStatic["TClassField (Static)"]
        HInstance["TClassField (Instance)"]
        HAnon["TAnon (Anonymous Object)"]
    end

    subgraph "Genlua Emitter (genlua.ml)"
        Emitter["genlua.ml: generate_class"]
        PathResolver["flat_path"]
        FieldResolver["static_field / anon_field"]
    end

    subgraph "Lua Output Space"
        LTable["Lua Table (Namespace)"]
        LMeta["Metatable (__index)"]
        LFlatIdent["Flattened Identifier (e.g. pack_Class)"]
    end

    HClass --> Emitter
    Emitter --> PathResolver
    PathResolver --> LFlatIdent
    HStatic --> FieldResolver
    FieldResolver --> LTable
    HInstance --> LMeta
    HAnon --> LTable
```
Sources: [src/generators/genlua.ml:50-71](), [src/generators/genlua.ml:80-87](), [src/generators/genlua.ml:145-149]()

---

## Object-Oriented Simulation

Lua does not have a native class system. Haxe simulates OOP using tables and the `__index` metamethod.

### Class Representation
Each Haxe class is generated as a global Lua table. Package structures are flattened into identifiers using `_` as a separator to avoid deep table lookups at runtime [src/generators/genlua.ml:80-87]().

1.  **Statics**: Placed directly on the class table.
2.  **Instance Methods**: Placed on a `.prototype` table within the class table.
3.  **Inheritance**: Established by setting the metatable of a subclass prototype to point to the parent's prototype [std/lua/Boot.hx:138-145]().

### The Boot Class
`lua.Boot` provides essential runtime utilities that cannot be easily expressed in pure generated code.

*   **`__instanceof`**: Performs runtime type checking, including support for Haxe interfaces and basic Lua types (number, table, thread) [std/lua/Boot.hx:89-128]().
*   **`isClass` / `isEnum`**: Uses internal fields like `__name__` or `__ename__` to identify Haxe types [std/lua/Boot.hx:50-65]().
*   **Array Conversion**: `defArray` handles the conversion between 1-indexed Lua tables and 0-indexed Haxe arrays [std/lua/Boot.hx:160-175]().

Sources: [std/lua/Boot.hx:28-153](), [src/generators/genlua.ml:153-153]()

---

## Lua-Specific Optimizations

### Multi-return Handling
Lua supports functions returning multiple values. Haxe handles this via the `lua.MultiReturn` type. The compiler detects when a function returns multiple values and avoids boxing them into a table if they are immediately assigned to local variables [tests/unit/src/unit/TestLua.hx:6-48]().

### Local Variable Management
Lua has a limit of 200 local variables per function scope. The generator includes logic to reuse local variables and minimize the creation of temporary identifiers, especially during complex operations like Map access or nested loops [tests/unit/src/unit/TestLua.hx:175-194]().

### LuaJIT Support
When `-D lua-jit` is enabled, the emitter adjusts its output to be more JIT-friendly. This includes:
*   Using specialized table initialization.
*   Optimizing numeric loops.
*   Using `_hx_tab_array_jit.lua` for array operations to leverage LuaJIT's performance characteristics.

Sources: [src/generators/genlua.ml:65-67](), [tests/unit/src/unit/TestLua.hx:6-48]()

---

## Implementation Details: genlua.ml

The emitter maintains a `ctx` (context) object that tracks the current state of generation, including declared locals and loop nesting [src/generators/genlua.ml:50-71]().

### Function Flow in genlua.ml
```mermaid
graph TD
    Start["genlua.ml: generate"] --> GlobalInit["Setup Packages & Keywords"]
    GlobalInit --> ClassLoop["Iterate Types (generate_type)"]
    ClassLoop --> ClassGen["generate_class"]
    ClassGen --> StaticGen["generate_static_field"]
    ClassGen --> ProtoGen["Generate Prototype & Metatables"]
    ClassGen --> InitGen["generate_init (Bootstrapping)"]
    
    subgraph "Expression Generation"
        Expr["gen_expr"]
        Expr --> Const["gen_constant"]
        Expr --> Call["gen_call"]
        Expr --> Local["gen_local"]
    end
    
    StaticGen --> Expr
    ProtoGen --> Expr
```

### Key Functions
*   **`flat_path`**: Escapes underscores and joins package parts with `_` to create a valid Lua identifier [src/generators/genlua.ml:80-87]().
*   **`s_escape_lua`**: Handles string escaping specifically for Lua, using decimal encoding for control characters where necessary [src/generators/genlua.ml:106-119]().
*   **`check_sep`**: Manages the insertion of semicolons or spaces to prevent token merging (e.g., ensuring `end` and an identifier don't merge) [src/generators/genlua.ml:167-186]().
*   **`kwds`**: A lookup table of Lua reserved keywords (e.g., `and`, `break`, `then`, `self`) used for escaping field names and identifiers [src/generators/genlua.ml:122-131]().

Sources: [src/generators/genlua.ml:50-211]()

---

## Standard Library Overrides

Haxe provides Lua-specific implementations for core types to map them to native Lua features.

*   **`String`**: Mapped to native Lua strings. Depending on the flags (`-D lua-vanilla`), it uses either `NativeStringTools` or a UTF-8 library for operations like `length` and `indexOf` [std/lua/_std/String.hx:27-56]().
*   **`Array`**: Implemented as a Lua table. It uses Haxe-style 0-indexing internally by offsetting Lua's 1-indexed operations [std/lua/Boot.hx:160-175]().
*   **`Math`**: Directly maps to the Lua `math` library [std/lua/_std/Math.hx]().
*   **`Sys`**: Relies on the `luv` library (Libuv bindings for Lua) for system operations like `args`, `sleep`, and `environment`. If `-D lua-vanilla` is used, many `Sys` features throw a `NotImplementedException` [std/lua/_std/Sys.hx:23-57]().
*   **`EReg`**: Uses `lrexlib-pcre2` for regular expressions unless `lua-vanilla` is defined, in which case it is unavailable [std/lua/_std/EReg.hx:23-43]().

Sources: [std/lua/_std/String.hx:33-56](), [std/lua/_std/Sys.hx:32-57](), [std/lua/_std/Std.hx:27-56](), [std/lua/_std/EReg.hx:23-85]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)

</details>



The Haxe compiler's optimization system is designed to improve performance and reduce code size by applying various transformations to the typed Abstract Syntax Tree (AST). This document covers the optimization pipeline, its core components, and the high-level flow of optimization passes.

## Architecture

The optimization system is integrated into the compiler's filter pipeline, which processes modules after they have been typed. The central orchestrator for these transformations is the `Analyzer` module.

```mermaid
flowchart TB
    Typer["Typing System"] -->|"Texpr (Typed AST)"| FilterPipeline["Filter Pipeline"]
    
    subgraph "Filter Pipeline [src/filters/filters.ml]"
        TexprFilter["TexprFilter (Normalization)"] --> CFG["CFG Builder"]
        CFG --> SSA["SSA Transformation"]
        SSA --> SCCP["Sparse Conditional Constant Propagation"]
        SCCP --> LocalDCE["Local DCE"]
        LocalDCE --> Fusion["Expression Fusion"]
    end
    
    FilterPipeline --> CodeGen["Code Generation"]
```

Sources: [src/optimization/analyzer.ml:29-35](), [src/filters/filters.ml:181-210]()

### Core Components and Entities

The analyzer operates on a graph-based representation of code. The relationship between the compiler's expression representation (`texpr`) and the analyzer's internal representation is defined across several modules.

```mermaid
classDiagram
    class analyzer_context {
        +graph: Graph
        +com: SafeCom
        +loop_stack: int list
        +name_stack: string list
    }
    note for analyzer_context "Defined in analyzerTypes.ml"

    class Graph {
        +g_nodes: BasicBlock list
        +g_root: BasicBlock
        +g_var_infos: var_info DynArray
        +g_loops: BasicBlock IntMap
    }
    note for Graph "Defined in analyzerTypes.ml"

    class BasicBlock {
        +bb_el: texpr DynArray
        +bb_phi: texpr DynArray
        +bb_terminator: terminator_kind
        +bb_outgoing: cfg_edge list
        +bb_dominator: BasicBlock
    }
    note for BasicBlock "Defined in analyzerTypes.ml"

    class texpr {
        +eexpr: texpr_expr
        +etype: Type.t
        +epos: pos
    }
    note for texpr "Core Typed AST entity [src/core/type.ml]"

    analyzer_context --> Graph : manages
    Graph --> BasicBlock : contains
    BasicBlock --> texpr : stores
```

Sources: [src/optimization/analyzerTypes.ml:33-221](), [src/optimization/analyzer.ml:25-35]()

## Optimization Pipeline

### Analysis
Before transformations occur, the code is converted into a **Control Flow Graph (CFG)** and then into **Static Single Assignment (SSA)** form. This process involves identifying basic blocks and calculating dominance frontiers to insert `phi` functions where execution paths merge. The `DataFlow` framework provides a generic interface for visiting these blocks and expressions.

For details, see [Analysis](#4.1).

Sources: [src/optimization/analyzer.ml:46-184](), [src/optimization/analyzer.ml:213-225](), [src/optimization/analyzerTexprTransformer.ml:37-190]()

### Transformations
The compiler applies a sequence of transformation passes to the CFG and the AST:
*   **Constant Propagation**: Using Sparse Conditional Constant Propagation (SCCP) to evaluate expressions at compile time.
*   **Copy Propagation**: Eliminating redundant variable assignments.
*   **Expression Fusion**: Merging variable declarations with assignments to produce cleaner output.
*   **Constructor Inlining**: Replacing `new` calls with localized field initializations for inlined constructors.
*   **Expression Reduction**: The `Sanitize.reduce_expr` and `reduce_control_flow` passes simplify `if` statements, `while` loops, and `switch` blocks with constant subjects.

For details, see [Transformations](#4.2).

Sources: [src/optimization/analyzer.ml:362-652](), [src/optimization/optimizer.ml:98-170](), [src/optimization/analyzerTexpr.ml:207-218]()

### Dead Code Elimination (DCE)
DCE operates at two levels:
1.  **Local DCE**: Removes unused variables and side-effect-free expressions within a single function during the analyzer pass.
2.  **Global DCE**: A comprehensive pass in `dce.ml` that identifies and removes unused classes, fields, and methods across the entire project based on reachability from the entry point (e.g., `Main.main`). It supports `DceNo`, `DceStd`, and `DceFull` modes.

For details, see [Dead Code Elimination](#4.3).

Sources: [src/optimization/dce.ml:25-146](), [src/optimization/analyzer.ml:664-751](), [src/filters/filters.ml:182-189]()

## Configuration and Control

The optimization pipeline is highly configurable via compiler defines and metadata. This allows developers to disable specific passes for debugging or to handle target-specific edge cases.

### Optimization Defines
| Define | Effect |
| :--- | :--- |
| `analyzer-optimize` | Enables the main analyzer optimization suite. |
| `analyzer-no-const-propagation` | Disables SCCP (Constant Propagation). |
| `analyzer-no-local-dce` | Disables the local (per-function) DCE pass. |
| `analyzer-no-fusion` | Prevents the fusion of expressions and variables. |

Sources: [src/optimization/analyzerConfig.ml:42-52]()

### Metadata Control
The `@:analyzer` metadata can be applied to classes or methods to fine-tune optimization behavior in source code. Conversely, `@:keep` prevents DCE from removing specific entities.

```haxe
@:analyzer(no_const_propagation, no_local_dce)
function criticalPath() {
    // Optimizations are restricted here
}

@:keep class ImportantData {} // Prevent Global DCE removal
```

Sources: [src/optimization/analyzerConfig.ml:71-130](), [src/optimization/dce.ml:91-97](), [tests/optimization/src/TestJs.hx:79-87]()

## Integration with the Compilation Stages

The optimization process is triggered during the filter pipeline. It occurs after the `Typer` has finished but before the final `Generator` produces target code. The `filters.ml` module manages the order of these passes, including `destruction_before_dce` and the main analyzer loop.

```mermaid
flowchart LR
    CTypingDone["CTypingDone"] --> CFilteringStart["CFilteringStart"]
    CFilteringStart --> CAnalyzerStart["CAnalyzerStart"]
    CAnalyzerStart --> CAnalyzerDone["CAnalyzerDone"]
    CAnalyzerDone --> CDceStart["CDceStart"]
    CDceStart --> CGenerationStart["CGenerationStart"]
```

Sources: [src/filters/filters.ml:182-210](), [src/filters/filtersCommon.ml:43-45]()

---

# Page: Analysis

# Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)

</details>



This page documents the Analysis system within the Haxe compiler's optimization pipeline. Analysis transforms typed expressions into a control flow graph representation and performs various optimizations, such as constant propagation, copy propagation, and dead code elimination. For information about actual transformations applied to the code, see [Transformations](4.2), and for details on dead code elimination specifically, see [Dead Code Elimination](4.3).

## Overview

The Analysis system is a key component of the Haxe compiler's optimization pipeline. It operates on typed expressions (`texpr`) post type-checking but before code generation. The system transforms expressions into a control flow graph structure, which enables sophisticated optimization techniques typically used in traditional compilers.

```mermaid
flowchart TD
    TypedAST["Typed AST (Type.texpr)"] --> TexprFilter["TexprFilter (analyzerTexpr.ml)\nPreprocesses expressions"]
    TexprFilter --> Transformer["AnalyzerTexprTransformer (analyzerTexprTransformer.ml)\nConverts expressions to graph"]
    Transformer --> Graph["Control Flow Graph (AnalyzerTypes.Graph)"]
    Graph --> SSA["SSA Transformation (analyzer.ml: Ssa)\nSingle Static Assignment"]
    SSA --> ConstProp["Constant Propagation"]
    ConstProp --> CopyProp["Copy Propagation"]
    CopyProp --> LocalDCE["Local Dead Code Elimination"]
    LocalDCE --> Fusion["Expression Fusion"]
    Fusion --> ToTexpr["Back to Typed AST"]
```

Sources: [src/optimization/analyzer.ml:29-45](), [src/optimization/analyzerTexpr.ml:207-218](), [src/optimization/analyzerTexprTransformer.ml:30-35]()

## System Architecture

The Analysis system is composed of several key components that work together:

```mermaid
classDiagram
    class TexprFilter {
        <<module>>
        +apply(e: texpr): texpr
    }
    
    class AnalyzerTexprTransformer {
        <<module>>
        +func(ctx, bb, tf, t, p): void
    }
    
    class analyzer_context {
        <<record>>
        +graph: Graph.t
        +com: Common.context
    }
    
    class Graph {
        <<module>>
        +g_nodes: BasicBlock.t list
        +g_var_infos: var_info DynArray
        +g_root: BasicBlock.t
    }
    
    class BasicBlock {
        <<module>>
        +bb_el: texpr DynArray
        +bb_phi: texpr DynArray
        +bb_terminator: terminator_kind
        +bb_outgoing: cfg_edge list
    }
    
    class Ssa {
        <<module>>
        +apply(ctx): void
    }
    
    class DataFlow {
        <<functor>>
        +apply(ctx): void
    }
    
    TexprFilter --> analyzer_context
    AnalyzerTexprTransformer --> analyzer_context
    analyzer_context --> Graph
    Graph --> BasicBlock
    Ssa --> Graph
    DataFlow --> Graph
```

Sources: [src/optimization/analyzer.ml:29-35](), [src/optimization/analyzerTypes.ml:33-117](), [src/optimization/analyzerTexprTransformer.ml:37-46]()

## Control Flow Graph

The core of the Analysis system is the control flow graph (CFG), which consists of "basic blocks" — sequences of instructions with no branches except at the entry and exit points.

### Basic Blocks

Basic blocks (`BasicBlock.t`) are the fundamental building blocks in the analysis framework. Each basic block represents a straight-line sequence of code with a single entry and exit. They differ from `TBlock` in that only their final element can be a control flow expression (the terminator) [src/optimization/analyzerTypes.ml:29-32]().

The `block_kind` defines the role of the block [src/optimization/analyzerTypes.ml:34-44]():
- `BKRoot`: The unique root block of the graph.
- `BKNormal`: A standard sequence of expressions.
- `BKFunctionBegin`: Entry block of a function.
- `BKLoopHead`: Header block of a loop.
- `BKUnreachable`: The unique unreachable block.

### Control Flow Edges

Basic blocks are connected by `cfg_edge` records [src/optimization/analyzerTypes.ml:61-66](). The `cfg_edge_kind` describes the transition [src/optimization/analyzerTypes.ml:54-59]():
- `CFGGoto`: An unconditional branch.
- `CFGFunction`: Link to a function.
- `CFGMaybeThrow`: Indicates the block may throw an exception.
- `CFGCondBranch(texpr)`: A conditional branch based on an expression.
- `CFGCondElse`: A conditional alternative (else, default).

Sources: [src/optimization/analyzerTypes.ml:33-117]()

## Transformation Process

### From Expressions to Graph

The conversion of typed expressions to a CFG is handled by `AnalyzerTexprTransformer.func` [src/optimization/analyzerTexprTransformer.ml:37]().

1. **Preprocessing**: `TexprFilter` (within `analyzerTexpr.ml`) rewrites expressions to reduce special cases, such as converting `OpBoolAnd`/`OpBoolOr` to `TIf` and `while` loops to `while(true)` with conditional breaks [src/optimization/analyzerTexpr.ml:207-218]().
2. **Graph Construction**: The transformer recursively visits expressions. `value` and `value'` functions handle expression nodes, creating new blocks when control flow is encountered [src/optimization/analyzerTexprTransformer.ml:97-194]().
3. **Loop Handling**: `begin_loop` manages the loop stack and assigns loop groups to blocks [src/optimization/analyzerTexprTransformer.ml:51-67]().

### SSA Transformation

The `Ssa` module changes the expressions to conform to Static Single Assignment rules, where every variable is assigned exactly once [src/optimization/analyzer.ml:38-45]().

1. **Phi Insertion**: `insert_phi` calculates dominance frontiers and inserts `phi` expressions (represented as `TCall` to a "phi" string constant) where variable definitions merge [src/optimization/analyzer.ml:50-82]().
2. **Renaming**: `rename_in_block` creates and renames variables to ensure the SSA property, using `write_var` to allocate new `tvar` instances via `alloc_var` [src/optimization/analyzer.ml:142-179]().

Sources: [src/optimization/analyzer.ml:46-184](), [src/optimization/analyzerTexprTransformer.ml:37-194]()

## Analysis Frameworks

### DataFlow Framework

The `DataFlow` framework provides a generic way to implement data flow analyses by visiting blocks and expressions in CFG order [src/optimization/analyzer.ml:214-220]().

Analyses implement the `DataFlowApi` signature, which includes [src/optimization/analyzer.ml:186-211]():
- `transfer`: The transfer function for a block and expression.
- `init`: Initialization of the optimization context.
- `bottom` / `top`: Lattice elements.
- `equals`: Equality check for lattice states.

### Constant Propagation

Constant propagation tracks constant values of variables and propagates them through the graph [src/optimization/analyzer.ml:362-365](). It evaluates binary and unary operations on constants using `OptimizerTexpr.optimize_binop` and `optimize_unop` [src/optimization/optimizer.ml:110-113]().

### Local Dead Code Elimination (LocalDCE)

`LocalDce` identifies and removes unused variable assignments and declarations [src/optimization/analyzer.ml:654-657]().

1. **Marking**: It marks variables that are "used" (e.g., passed to a function, returned, or used in a side-effecting operation).
2. **Removal**: Blocks are iterated, and expressions that assign to unmarked variables are removed, provided the right-hand side has no side effects (checked via `has_side_effect`) [src/optimization/analyzer.ml:720-740]().

Sources: [src/optimization/analyzer.ml:186-211](), [src/optimization/analyzer.ml:654-752](), [src/optimization/optimizer.ml:110-113]()

## Expression Fusion and Reduction

The optimization pipeline includes a "Reduce" phase to produce cleaner code from the optimized CFG [src/optimization/optimizer.ml:29]().

Key transformations include:
- **Control Flow Reduction**: `reduce_control_flow` simplifies `if(true)` or `switch` on constant values [src/optimization/optimizer.ml:98-130]().
- **Constructor Inlining**: `reduce_loop` handles `inline function new` by expanding fields into local variables via `type_inline` [src/optimization/optimizer.ml:132-170]().
- **Constant Expression Folding**: `make_constant_expression` recursively evaluates expressions to find compile-time constants [src/optimization/optimizer.ml:181-196]().

Sources: [src/optimization/optimizer.ml:98-196](), [src/optimization/analyzerTexpr.ml:425-435]()

## Global Analysis and Filters

While the analyzer focuses on local/CFG-based optimization, Haxe also performs global analysis during the filter phase [src/filters/filters.ml:1-20]().

- **Feature Tracking**: The compiler tracks used language features via `Common.add_feature` to assist in dead code elimination and target-specific generation [src/filters/filters.ml:92-94]().
- **Metadata Processing**: Filters like `add_rtti` and `add_meta_field` inject metadata-based fields into classes based on analysis of the type system [src/filters/filters.ml:72-112]().
- **DCE Integration**: `dce.ml` performs global dead code elimination by marking entry points (like `@:keep`) and following references through typed expressions [src/optimization/dce.ml:125-155]().

Sources: [src/filters/filters.ml:72-112](), [src/optimization/dce.ml:125-155]()

---

# Page: Transformations

# Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/filters/renameVars.ml](src/filters/renameVars.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/inlineConstructors.ml](src/optimization/inlineConstructors.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [src/optimization/optimizerTexpr.ml](src/optimization/optimizerTexpr.ml)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestInlineConstructors.hx](tests/optimization/src/TestInlineConstructors.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/optimization/src/issues/Issue6229.hx](tests/optimization/src/issues/Issue6229.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/TestFieldVariance.hx](tests/unit/src/unit/TestFieldVariance.hx)
- [tests/unit/src/unit/issues/Issue12031.hx](tests/unit/src/unit/issues/Issue12031.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)
- [tests/unit/src/unit/issues/Issue7546.hx](tests/unit/src/unit/issues/Issue7546.hx)
- [tests/unit/src/unit/issues/Issue8079.hx](tests/unit/src/unit/issues/Issue8079.hx)

</details>



This page documents the various code transformation passes in the Haxe compiler's optimization pipeline. These transformations modify the AST (Abstract Syntax Tree) after type checking to produce more efficient code or to prepare it for subsequent optimization passes.

## Overview of the Transformation Pipeline

Haxe's optimization process consists of multiple passes that transform code in various ways. These transformations happen after type checking and before code generation. The `analyzer.ml` file serves as the primary controller for graph-based optimizations.

Title: Optimization Pipeline Flow
```mermaid
flowchart TB
    subgraph "Input"
        TypedAST["Typed AST"]
    end
    
    subgraph "Transformation Passes"
        TexprFilter["TexprFilter\n(Normalizes expressions)"]
        SSA["Ssa.apply\n(Single Static Assignment)"]
        ConstProp["ConstantPropagation\n(DataFlow)"]
        CopyProp["CopyPropagation\n(DataFlow)"]
        LocalDCE["LocalDce\n(Mark and Sweep)"]
        Fusion["Fusion.apply\n(Expression Fusion)"]
    end
    
    subgraph "Output"
        OptimizedAST["Optimized AST"]
    end
    
    TypedAST --> TexprFilter
    TexprFilter --> SSA
    SSA --> ConstProp
    ConstProp --> CopyProp
    CopyProp --> LocalDCE
    LocalDCE --> Fusion
    Fusion --> OptimizedAST
```

Sources: [src/optimization/analyzer.ml:29-35](), [src/optimization/analyzer.ml:980-1026]()

## Expression Filtering

Before any graph-based transformations, the Haxe compiler applies `TexprFilter` (within `analyzerTexpr.ml`) to normalize expressions into a canonical form. This reduces the number of special cases subsequent analysis passes must handle.

### Common Normalizations

The `TexprFilter` module rewrites the following:
- **Boolean Logic**: `OpBoolAnd` and `OpBoolOr` binary operations are rewritten to `TIf` expressions [src/optimization/analyzerTexpr.ml:212-212]().
- **Assign Ops**: `OpAssignOp` on a variable is rewritten to `OpAssign` [src/optimization/analyzerTexpr.ml:213-213]().
- **Increments**: Prefix and postfix increment/decrement operations are rewritten to `OpAssign` or blocks containing `OpAssign` [src/optimization/analyzerTexpr.ml:214-215]().
- **Loops**: `do {} while(true)` is rewritten to `while(true) {}`, and standard `TWhile` expressions are rewritten to `while (true)` with appropriate conditional `TBreak` [src/optimization/analyzerTexpr.ml:216-217]().

Sources: [src/optimization/analyzerTexpr.ml:207-218]()

## SSA Transformation

The `Ssa` module changes the expressions of a graph to conform to Static Single Assignment rules. In this form, every variable is assigned exactly once, and `SSA-phi` expressions are created where necessary [src/optimization/analyzer.ml:38-45]().

### Implementation Phases
1. **Phi Insertion**: `Ssa.insert_phi` inserts `SSA-phi` expressions (represented as a special `TCall` to `"phi"`) in the dominance frontier of all defining blocks for a variable [src/optimization/analyzer.ml:50-59]().
2. **Renaming**: `Ssa.rename_in_block` creates and renames variables using `alloc_var` to ensure the SSA property across the Control Flow Graph (CFG) [src/optimization/analyzer.ml:142-154]().

Title: SSA Transformation Logic
```mermaid
flowchart TD
    Start["Ssa.apply"] --> DF["Graph.infer_dominance_frontier"]
    DF --> Phi["Ssa.insert_phi"]
    Phi --> Rename["Ssa.rename_in_block (Root)"]
    
    subgraph "Rename Logic"
        Write["write_var: alloc_var + declare_var"]
        Read["local: update_reaching_def"]
    end
    
    Rename --> Write
    Rename --> Read
```

Sources: [src/optimization/analyzer.ml:37-45](), [src/optimization/analyzer.ml:180-184]()

## Data Flow Analysis Framework

The `DataFlow` framework provides a generic engine for data flow analysis. It follows CFG edges from the root of the graph and visits expressions and SSA-phi expressions [src/optimization/analyzer.ml:213-216](). It uses a lattice-based approach with `top` and `bottom` elements.

### DataFlow API
Optimizations implementing `DataFlowApi` must provide:
- `transfer`: The transfer function defining how a `BasicBlock.t` affects the lattice [src/optimization/analyzer.ml:194-194]().
- `init`: Initialization of the optimization context [src/optimization/analyzer.ml:206-206]().
- `lattice`: Functions like `get_cell` and `set_cell` to manage variable states [src/optimization/analyzer.ml:202-204]().

Sources: [src/optimization/analyzer.ml:186-211](), [src/optimization/analyzer.ml:213-220]()

## Constant Propagation

Constant propagation identifies variables with fixed values at compile time. It uses the `DataFlow` framework to propagate `TConst` values and enum constructors through the CFG.

### Implementation details:
- **Lattice**: Variables are tracked via lattice cells managed by the optimization context [src/optimization/analyzer.ml:202-204]().
- **Reduction**: Uses `Optimizer.reduce_expression` to evaluate operations on constants [src/optimization/optimizer.ml:172-179]().
- **Enum Handling**: Tracks `TEnumParameter` and `TEnumIndex` for constant enum instances during reduction [src/optimization/optimizer.ml:117-120]().

Sources: [src/optimization/analyzer.ml:362-380](), [src/optimization/optimizer.ml:105-130]()

## Copy Propagation

`CopyPropagation` identifies when a variable `v2` is simply a copy of `v1` (`v2 = v1`) and replaces subsequent uses of `v2` with `v1`.

### Safety Checks:
- **Capturing**: Skips variables with the `VCaptured` flag [src/optimization/analyzer.ml:554-570]().
- **Reference Semantics**: Checks `ExtType.has_reference_semantics` to avoid unsafe propagation on certain targets [src/optimization/analyzerTexprTransformer.ml:93-96]().
- **Shadowing**: Respects `rc_no_shadowing` configurations for specific platforms during variable renaming [src/filters/renameVars.ml:223-224]().

Sources: [src/optimization/analyzer.ml:554-570](), [src/filters/renameVars.ml:223-224]()

## Local Dead Code Elimination

The `LocalDce` module removes unused local variables and expressions without side effects.

### Mark and Sweep Algorithm:
1. **Mark**: `LocalDce.mark` traverses the graph. An expression is marked if it has side effects (checked via `OptimizerTexpr.has_side_effect`) or if it assigns to a variable that is eventually used [src/optimization/analyzer.ml:654-670]().
2. **Sweep**: `LocalDce.apply` removes any `TVar` or `TBinop(OpAssign, ...)` whose variable was not marked during the traversal.

Sources: [src/optimization/analyzer.ml:654-670]()

## Inline Constructors

The `inlineConstructors.ml` pass eliminates object allocations by spreading object fields into individual local variables. It supports `TNew`, `TObjectDecl`, and `TArrayDecl` [src/optimization/inlineConstructors.ml:31-31]().

### Transformation Logic
1. **Analysis**: Finds instances that have potential to be inlined and tracks variables aliasing them [src/optimization/inlineConstructors.ml:29-32]().
2. **Field Mapping**: `io_fields` maps object field names to `inline_var` locals [src/optimization/inlineConstructors.ml:74-74]().
3. **Cancellation**: If an aliasing variable is assigned more than once or captured, `cancel_io` reverts the optimization [src/optimization/inlineConstructors.ml:133-147]().

Title: Constructor Inlining Mapping
```mermaid
flowchart LR
    subgraph "Source AST"
        NewObj["TNew(Point, [1, 2])"]
        Access["TField(p, x)"]
    end

    subgraph "Internal State"
        IO["inline_object"]
        IV_X["inline_var (p_x)"]
        IV_Y["inline_var (p_y)"]
    end

    NewObj -- "inline_constructors" --> IO
    IO -- "io_fields" --> IV_X
    IO -- "io_fields" --> IV_Y
    Access -- "final_map" --> UseX["TLocal(p_x)"]
```

Sources: [src/optimization/inlineConstructors.ml:28-47](), [src/optimization/inlineConstructors.ml:66-77]()

## Variable Renaming

The `RenameVars` filter ensures local variable names do not conflict with reserved words or other variables in the same scope.

### Scope Management
- **Hoisting**: Handles platforms with variable hoisting (e.g., JavaScript) via `ri_hoisting` [src/filters/renameVars.ml:8-8]().
- **Shadowing**: Prevents or allows variable shadowing based on `ri_no_shadowing` [src/filters/renameVars.ml:9-9]().
- **Reserved Words**: `reserve_init` populates forbidden names based on the target platform (e.g., `this`) [src/filters/renameVars.ml:61-61]().

Sources: [src/filters/renameVars.ml:6-14](), [src/filters/renameVars.ml:51-80]()

## Configuration and Control

Transformations are governed by compiler flags and individual passes can be toggled using the `@:analyzer` metadata [tests/optimization/src/TestJs.hx:27-27]().

| Metadata | Description |
| :--- | :--- |
| `@:analyzer(no_const_propagation)` | Disables Constant Propagation [tests/optimization/src/TestJs.hx:52-52]() |
| `@:analyzer(no_copy_propagation)` | Disables Copy Propagation [tests/optimization/src/TestJs.hx:53-53]() |
| `@:analyzer(no_local_dce)` | Disables Local DCE [tests/optimization/src/TestJs.hx:54-54]() |
| `@:analyzer(no_user_var_fusion)` | Disables Variable Fusion [tests/optimization/src/TestJs.hx:27-27]() |

Sources: [tests/optimization/src/TestJs.hx:27-54]()

## Platform-Specific Behavior

The transformation logic frequently queries `com.platform` to determine safety:
- **Unary Operators**: `target_handles_unops` returns `false` for `Lua` and `Python` [src/optimization/analyzerTexpr.ml:105-107]().
- **Assignment Order**: `target_handles_side_effect_order` checks platform-specific evaluation order [src/optimization/analyzerTexpr.ml:115-119]().
- **Casts**: Unsafe casts are reduced based on target requirements (e.g., `Cpp`, `Flash`, `Jvm`) [src/optimization/optimizer.ml:123-128]().

Sources: [src/optimization/analyzerTexpr.ml:105-119](), [src/optimization/optimizer.ml:121-128]()

---

# Page: Dead Code Elimination

# Dead Code Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/core/ds/atomicLazy.ml](src/core/ds/atomicLazy.ml)
- [src/filters/exception/exceptionFunctions.ml](src/filters/exception/exceptionFunctions.ml)
- [src/filters/exception/exceptionInit.ml](src/filters/exception/exceptionInit.ml)
- [src/filters/exception/exceptions.ml](src/filters/exception/exceptions.ml)
- [src/filters/exception/saveStacks.ml](src/filters/exception/saveStacks.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)

</details>



Dead Code Elimination (DCE) is a multi-layered optimization process in the Haxe compiler designed to identify and remove unreachable or redundant code. It operates at both a global level (removing unused classes, methods, and fields) and a local level (removing unused variables and expressions within a function body using the Analyzer).

## DCE Modes

The compiler's behavior is governed by the `dce_mode` type, which determines the aggressiveness of the elimination process.

| Mode | Type | Description |
| :--- | :--- | :--- |
| `no` | `DceNo` | DCE is disabled. All typed code is preserved. |
| `std` | `DceStd` | Only unused code within the standard library (`std`) is removed. |
| `full` | `DceFull` | All unused code, including user-defined classes and methods, is removed. |

Sources: [src/optimization/dce.ml:25-28]()

## Global DCE Implementation

Global DCE is implemented in `src/optimization/dce.ml`. It uses a reachability algorithm that starts from known entry points (like `main`) and traverses the typed AST to mark used entities.

### Reachability and Marking

The core of the system is the `mark_field` function, which flags a class field as used and recursively explores its dependencies.

Title: Global DCE Marking Logic
```mermaid
graph TD
    subgraph "Entry Points"
        Main["Main Method"]
        Keep["@:keep / @:expose"]
        Init["__init__ Fields"]
    end

    subgraph "DCE Context (dce.ml)"
        MF["mark_field (c, cf, kind)"]
        CFR["resolve_class_field_ref"]
        FT["check_feature"]
        AF["added_fields (DynArray)"]
    end

    subgraph "Type System (type.ml)"
        TClass["tclass"]
        TField["tclass_field"]
        TModule["module_def"]
    end

    Main --> MF
    Keep --> MF
    Init --> MF
    MF -->|recursive call| MF
    MF -.->|sets| CfUsed["CfUsed (class_field_flag)"]
    MF --> AF
    MF --> CFR
    CFR --> TModule
    TModule --> TClass
    TClass --> TField
    MF --> FT
```
Sources: [src/optimization/dce.ml:182-215](), [src/optimization/dce.ml:52-62](), [src/optimization/dce.ml:159-173]()

### The Keep Logic

The function `keep_field` determines if a field must be preserved during the initial marking or final filtering. A field is kept if:
1. It has `@:keep` or `@:expose` metadata. [src/optimization/dce.ml:132-132]()
2. It has already been marked with the `CfUsed` flag. [src/optimization/dce.ml:133-133]()
3. It is an `__init__` field. [src/optimization/dce.ml:134-134]()
4. It overrides an `extern` field. [src/optimization/dce.ml:136-136]()
5. It is a constructor and the parent class's constructor is kept. [src/optimization/dce.ml:138-142]()
6. It is a property accessor (getter/setter) for a kept property. [src/optimization/dce.ml:144-155]()

### Feature Tracking

Haxe uses a "feature" system to link specific language features or class fields to DCE. When a feature is triggered (e.g., via `add_feature` in `filters.ml`), the DCE engine marks the associated class fields as used.

Sources: [src/optimization/dce.ml:159-180](), [src/filters/filters.ml:92-92]()

## Local DCE and the Analyzer

Local DCE handles unused variables and code blocks within a single function. This is managed by the `Analyzer` using Static Single Assignment (SSA) form and control flow graphs (CFG).

### DataFlow and SSA

The `Ssa` module renames variables so each is assigned exactly once, inserting `phi` functions at join points in the CFG. This allows the `DataFlow` framework to track variable usage precisely.

Title: Local DCE Data Flow
```mermaid
graph LR
    subgraph "Analyzer Pipeline (analyzer.ml)"
        CFG["CFG Generation"]
        SSA["Ssa.apply"]
        DF["DataFlow Framework"]
    end

    subgraph "Block Entities (analyzerTypes.ml)"
        BB["BasicBlock.t"]
        TERM["bb_terminator"]
        PHI["bb_phi (SSA Phi)"]
    end

    CFG --> BB
    BB --> SSA
    SSA --> PHI
    PHI --> DF
    DF -->|Identify Unused| L_DCE["Local DCE Filter"]
```
Sources: [src/optimization/analyzer.ml:46-59](), [src/optimization/analyzer.ml:180-184](), [src/optimization/analyzerTypes.ml:33-44]()

## Filter Pipeline Integration

Global DCE is integrated into the compiler's filter pipeline, which manages transformations before code generation.

### Filter Pipeline Stages

The pipeline ensures that generic bases are removed and extern fields are purged before the final reachability pass.

Title: DCE Filter Sequence
```mermaid
sequenceDiagram
    participant C as Common.context
    participant F as Filters (filters.ml)
    participant D as DCE (dce.ml)
    
    C->>F: destruction_before_dce
    F->>F: remove_generic_base
    F->>F: remove_extern_fields
    Note over F: Filters out @:remove interfaces
    F->>D: run_global_dce
    D->>D: mark_field (Reachability)
    D-->>F: Return Marked AST
    F->>F: add_meta_field (__meta__)
    F->>F: add_rtti (__rtti)
```
Sources: [src/filters/filters.ml:181-189](), [src/filters/filters.ml:191-205]()

### Handling Special Metadata

* `@:keep`: Prevents removal. [src/optimization/dce.ml:132-132]()
* `@:keepSub`: Forces all subclasses to be kept. [src/optimization/dce.ml:66-69]()
* `@:remove`: Strips interfaces regardless of usage. [src/filters/filters.ml:115-119]()
* `@:analyzer(no_local_dce)`: Disables local DCE for a specific class or method. [tests/optimization/src/TestJs.hx:163-163]()

## Technical Implementation Details

### Side Effect Analysis
The compiler performs side effect analysis in `analyzerTexpr.ml` to determine if an expression can be safely removed. `has_side_effect` (via `OptimizerTexpr`) is a key check during reduction and elimination.

Sources: [src/optimization/analyzerTexpr.ml:88-98](), [src/optimization/optimizer.ml:31-35]()

### Key Components

| Component | Role | Key Functions |
| :--- | :--- | :--- |
| `dce` (type) | Context for the DCE pass, containing marked fields and feature maps. | `mark_field`, `keep_field` |
| `BasicBlock` | Node in the CFG used for local analysis. | `add_texpr`, `set_syntax_edge` |
| `Ssa` | Transforms expressions to SSA form for analysis. | `insert_phi`, `rename_in_block` |

Sources: [src/optimization/dce.ml:30-47](), [src/optimization/analyzerTypes.ml:95-118](), [src/optimization/analyzer.ml:46-59]()

### Target Specifics
DCE behavior is adjusted for specific platforms. On `Js`, core classes like `Math` or `Array` are often preserved to satisfy native runtime requirements, whereas on static targets like `Cpp` or `Jvm`, DCE can be more aggressive.

Sources: [src/optimization/dce.ml:99-103](), [src/optimization/optimizer.ml:123-127]()

---

# Page: Macro System

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [std/haxe/display/Position.hx](std/haxe/display/Position.hx)
- [std/haxe/macro/Compiler.hx](std/haxe/macro/Compiler.hx)
- [std/haxe/macro/ComplexTypeTools.hx](std/haxe/macro/ComplexTypeTools.hx)
- [std/haxe/macro/Context.hx](std/haxe/macro/Context.hx)
- [std/haxe/macro/MacroStringTools.hx](std/haxe/macro/MacroStringTools.hx)
- [std/haxe/macro/PositionTools.hx](std/haxe/macro/PositionTools.hx)
- [std/haxe/macro/Tools.hx](std/haxe/macro/Tools.hx)
- [std/haxe/macro/Type.hx](std/haxe/macro/Type.hx)
- [std/haxe/macro/TypeTools.hx](std/haxe/macro/TypeTools.hx)
- [std/haxe/macro/TypedExprTools.hx](std/haxe/macro/TypedExprTools.hx)
- [tests/unit/src/unit/issues/Issue9928.hx](tests/unit/src/unit/issues/Issue9928.hx)

</details>



The Haxe Macro System is a powerful metaprogramming facility that allows code generation and manipulation at compile-time. This page documents the internal architecture and components of the macro evaluation system, which enables the execution of Haxe code during compilation.

## Macro System Architecture

The macro system is integrated into the Haxe compiler's typing phase. This execution environment is implemented as an interpreter (the `eval` VM) that executes Haxe code with access to compiler internals through a specialized API. The `MacroContext` module serves as the primary bridge, linking the `eval` interpreter to the compiler's `Typer`.

### Macro Interaction Model

The following diagram illustrates how macro-related OCaml modules interact with the Haxe-side API definitions.

```mermaid
flowchart TD
    subgraph "Haxe Macro API [std/haxe/macro/]"
        HX_Context["Context.hx [Context]"]
        HX_Compiler["Compiler.hx [Compiler]"]
        HX_Type["Type.hx [Type]"]
    end

    subgraph "Compiler Macro Bridge [src/typing/]"
        ML_MacroContext["macroContext.ml [MacroContext]"]
        ML_MacroApi["macroApi.ml [MacroApi]"]
    end

    subgraph "Evaluation Engine [src/macro/eval/]"
        ML_Eval["eval.ml [Eval]"]
        ML_EvalJit["evalJit.ml [EvalJit]"]
        ML_EvalValue["evalValue.ml [EvalValue]"]
    end

    HX_Context -- "calls" --> ML_MacroContext
    ML_MacroContext -- "implements" --> ML_MacroApi
    ML_MacroContext -- "uses" --> ML_Eval
    ML_Eval -- "compiles via" --> ML_EvalJit
    ML_EvalJit -- "produces" --> ML_EvalValue
    ML_MacroApi -- "accesses" --> HX_Type
```

Sources:
- [src/typing/macroContext.ml:28-34]()
- [src/macro/macroApi.ml:23-75]()
- [std/haxe/macro/Context.hx:50-103]()
- [src/context/typecore.ml:125-132]()

## Evaluation

The `eval` interpreter is the heart of the macro system. It uses a JIT (Just-In-Time) pipeline to transform Haxe Typed AST into executable OCaml functions. It manages a sophisticated threading model and a dedicated debugger.

*   **JIT Pipeline**: Translates `TExpr` (Typed Expressions) into executable environments. The entry point for this transformation is often managed through `InterpImpl` (aliased to `Eval`) [src/typing/macroContext.ml:28-32]().
*   **Value Representation**: Uses a specialized value system to represent Haxe types at runtime, ensuring safety when decoding Haxe values back into compiler-internal types [src/typing/macroContext.ml:42-58]().
*   **Execution Hooks**: Macros can hook into various compiler stages such as `after_init_macros`, `after_typing`, and `on_generate` [src/macro/macroApi.ml:32-34]().

For details, see [Evaluation](#5.1).

Sources:
- [src/typing/macroContext.ml:28-58]()
- [src/macro/macroApi.ml:23-43]()
- [src/context/typecore.ml:125-132]()

## Macro API

The Macro API provides the bridge between the interpreted Haxe code and the OCaml compiler internals. It is primarily exposed through the `haxe.macro` package.

*   **Context**: `haxe.macro.Context` is the primary entry point for querying the compiler, reporting errors, and resolving types [std/haxe/macro/Context.hx:50-58](). It loads functions from the compiler using a `load` mechanism [std/haxe/macro/Context.hx:57]().
*   **Compiler**: `haxe.macro.Compiler` provides configuration-level access, such as defining compiler flags via `define` or adding class paths via `addClassPath` [std/haxe/macro/Compiler.hx:67-80]().
*   **Type/Expr**: Macros manipulate code using the `Expr` (untyped AST) and `Type` (typed AST) structures. The `MacroApi` module defines the `compiler_api` record which includes methods for `type_expr`, `resolve_type`, and `define_module` [src/macro/macroApi.ml:23-54]().

For details, see [API](#5.2).

Sources:
- [std/haxe/macro/Context.hx:50-111]()
- [std/haxe/macro/Compiler.hx:32-80]()
- [src/macro/macroApi.ml:23-75]()

## Coroutines

Haxe supports a compile-time coroutine transformation system. While distinct from the macro interpreter, it is integrated into the typing and transformation pipeline.

*   **Transformation**: The compiler checks for coroutine contexts during field initialization [src/typing/typeloadFields.ml:129-132]().
*   **Configuration**: Coroutine behavior is controlled via metadata, retrieved through `CoroConfig.get_coroutine_config` [src/typing/typeloadFields.ml:130]().
*   **Context**: The `typer_globals` structure maintains a `continuation_api` for managing the state machine generation [src/context/typecore.ml:124]().

For details, see [Coroutines](#5.3).

Sources:
- [src/typing/typeloadFields.ml:129-132]()
- [src/context/typecore.ml:124-124]()

## Macro Execution Flow

This diagram bridges the natural language concept of "Macro Execution" to the code entities that handle the transition from Haxe code to the compiler's internal `Typer`.

```mermaid
sequenceDiagram
    participant HX as "Haxe Source (@:build/@:genericBuild)"
    participant TM as "TyperManager [typecore.ml]"
    participant MC as "MacroContext [macroContext.ml]"
    participant API as "MacroApiImpl [macroContext.ml]"
    participant EV as "Eval/Interp [eval.ml]"

    HX->>TM: Trigger Macro
    TM->>MC: do_macro / do_load_macro
    MC->>API: setup compiler_api
    MC->>EV: call macro function
    EV->>API: get_type / type_expr
    API->>TM: Typer.type_expr
    TM-->>API: TExpr
    API-->>EV: encode_expr(TExpr)
    EV-->>MC: return Result
    MC-->>TM: decode_expr(Result)
```

Sources:
- [src/context/typecore.ml:125-127]()
- [src/typing/macroContext.ml:31-34]()
- [src/typing/macroContext.ml:98-114]()

## Summary Table: Core Macro Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `compiler_api` | [src/macro/macroApi.ml:23]() | Record defining all functions available to the Haxe macro engine. |
| `MacroApiImpl` | [src/typing/macroContext.ml:31]() | Functor application that provides the concrete OCaml implementation of the API. |
| `do_macro` | [src/context/typecore.ml:125]() | Hook in `typer_globals` called by the typer to execute an expression macro. |
| `Context` | [std/haxe/macro/Context.hx:50]() | Haxe-side class that users call; uses `load()` to access `compiler_api`. |
| `typer_expr` | [src/context/typecore.ml:136]() | Contextual state including `macro_depth` to prevent infinite macro recursion. |

Sources:
- [src/macro/macroApi.ml:23-75]()
- [src/typing/macroContext.ml:31-34]()
- [src/context/typecore.ml:125-147]()
- [std/haxe/macro/Context.hx:50-60]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/display/displayMemory.ml](src/context/display/displayMemory.ml)
- [src/macro/eval/evalContext.ml](src/macro/eval/evalContext.ml)
- [src/macro/eval/evalDebug.ml](src/macro/eval/evalDebug.ml)
- [src/macro/eval/evalDebugMisc.ml](src/macro/eval/evalDebugMisc.ml)
- [src/macro/eval/evalDebugSocket.ml](src/macro/eval/evalDebugSocket.ml)
- [src/macro/eval/evalDecode.ml](src/macro/eval/evalDecode.ml)
- [src/macro/eval/evalEmitter.ml](src/macro/eval/evalEmitter.ml)
- [src/macro/eval/evalEncode.ml](src/macro/eval/evalEncode.ml)
- [src/macro/eval/evalExceptions.ml](src/macro/eval/evalExceptions.ml)
- [src/macro/eval/evalHash.ml](src/macro/eval/evalHash.ml)
- [src/macro/eval/evalJit.ml](src/macro/eval/evalJit.ml)
- [src/macro/eval/evalLuv.ml](src/macro/eval/evalLuv.ml)
- [src/macro/eval/evalMain.ml](src/macro/eval/evalMain.ml)
- [src/macro/eval/evalMisc.ml](src/macro/eval/evalMisc.ml)
- [src/macro/eval/evalPrinting.ml](src/macro/eval/evalPrinting.ml)
- [src/macro/eval/evalPrototype.ml](src/macro/eval/evalPrototype.ml)
- [src/macro/eval/evalStdLib.ml](src/macro/eval/evalStdLib.ml)
- [src/macro/eval/evalString.ml](src/macro/eval/evalString.ml)
- [src/macro/eval/evalThread.ml](src/macro/eval/evalThread.ml)
- [src/macro/eval/evalValue.ml](src/macro/eval/evalValue.ml)

</details>



This page explains how the Haxe compiler evaluates code during macro execution and compile-time interpretation. It covers the `eval` interpreter's JIT pipeline, value representation, prototype system, threading model, and debugger. For information about the macro API itself, see [API]().

## Overview of the Evaluation System

The macro evaluation system allows Haxe code to be executed during compilation. This is essential for Haxe's metaprogramming capabilities, enabling code generation, compile-time checks, and AST manipulation. The system uses a Just-In-Time (JIT) compilation approach to efficiently execute Haxe code within the compiler.

```mermaid
flowchart TD
    subgraph "Macro Evaluation Pipeline"
        direction TB
        TExpr["Typed Expression (Typecore)"] --> JIT["evalJit.ml (JIT Compiler)"]
        JIT --> Emitter["evalEmitter.ml (Function Generation)"]
        Emitter --> Context["evalContext.ml (Runtime State)"]
        Context --> Execution["evalMain.ml (Execution Loop)"]
    end
    
    subgraph "Value & Runtime System"
        Value["evalValue.ml (Value Representation)"]
        Prototypes["evalPrototype.ml (Class/Object Structure)"]
        StdLib["evalStdLib.ml (Standard Library Hooks)"]
    end
    
    Execution --> Value
    Execution --> Prototypes
    Execution --> StdLib
    
    subgraph "External Interaction"
        Debug["evalDebug.ml (Debugger Logic)"]
        Socket["evalDebugSocket.ml (JSON-RPC)"]
    end
    
    Execution <--> Debug
    Debug <--> Socket
```

Sources: [src/macro/eval/evalMain.ml:38-164](), [src/macro/eval/evalContext.ml:89-132](), [src/macro/eval/evalJit.ml:194-208](), [src/macro/eval/evalValue.ml:189-209]()

## Core Components

### Evaluation Context
The evaluation context (`eval_context`) maintains the state during code execution. It is initialized in `evalMain.ml` and holds references to built-in functions, prototypes, and the thread-local storage for the interpreter.

Key fields in `eval_context`:
- `is_macro`: Distinguishes between `--interp` and macro execution [src/macro/eval/evalMain.ml:101]().
- `builtins`: A record of standard library functions mapped to internal OCaml implementations [src/macro/eval/evalMain.ml:105]().
- `static_prototypes`: Stores the structure of classes and their static fields [src/macro/eval/evalMain.ml:114]().
- `eval`: Thread-local storage for the current execution state (`eval`) [src/macro/eval/evalMain.ml:127]().

Sources: [src/macro/eval/evalContext.ml:115-132](), [src/macro/eval/evalMain.ml:99-134]()

### Value Representation
Haxe values are represented by the `value` variant in `evalValue.ml`. This system bridges Haxe's high-level types with the OCaml interpreter.

| Value Type | Description | Internal Entity |
| :--- | :--- | :--- |
| `VNull` | Represents `null` | [src/macro/eval/evalValue.ml:190]() |
| `VInt32` | 32-bit integer | [src/macro/eval/evalValue.ml:193]() |
| `VString` | Haxe String (UTF-8) | [src/macro/eval/evalValue.ml:198]() |
| `VArray` | Haxe Array | [src/macro/eval/evalValue.ml:199]() |
| `VInstance` | Class Instance | [src/macro/eval/evalValue.ml:197]() |
| `VObject` | Anonymous Object | [src/macro/eval/evalValue.ml:196]() |
| `VFunction` | Interpreted or Native Function | [src/macro/eval/evalValue.ml:202]() |
| `VHandle` | Libuv/Native handle | [src/macro/eval/evalValue.ml:206]() |

Sources: [src/macro/eval/evalValue.ml:189-209](), [src/macro/eval/evalValue.ml:70-78]()

## JIT and Emitter Pipeline

The evaluation system does not interpret the Haxe AST directly. Instead, it goes through a JIT transformation where `TExpr` (Typed Expressions) are converted into optimized OCaml closures.

1.  **JIT (`evalJit.ml`)**: Traverses the typed AST. It handles variable scoping, capturing for closures, and identifies constant expressions [src/macro/eval/evalJit.ml:194-208](). It uses `jit_expr` to transform expressions into executable functions [src/macro/eval/evalJit.ml:194]().
2.  **Emitter (`evalEmitter.ml`)**: Generates the actual execution logic. It provides functions like `emit_local_declaration` [src/macro/eval/evalEmitter.ml:82]() and `emit_if` [src/macro/eval/evalEmitter.ml:138]() which return OCaml closures of type `env -> value`.

```mermaid
flowchart LR
    subgraph "JIT Pipeline"
        A["TExpr (Typed AST)"] -- "jit_expr" --> B["evalJit.ml"]
        B -- "calls" --> C["evalEmitter.ml"]
        C -- "returns" --> D["env -> value Closure"]
    end
    D -- "Executed in" --> E["evalContext.env"]
```

Sources: [src/macro/eval/evalJit.ml:194-208](), [src/macro/eval/evalEmitter.ml:75-94]()

## Prototype System

The interpreter uses a prototype-based system to manage inheritance and field access for Haxe classes and anonymous objects.

-   **`vprototype`**: Defines the "shape" of an object, including its path (`ppath`), static fields (`pfields`), and instance field layout (`pinstance_names`) [src/macro/eval/evalValue.ml:223-240]().
-   **`PrototypeBuilder`**: Manages the intermediate state of prototypes during creation, handling mutual dependencies and static/instance field registration [src/macro/eval/evalPrototype.ml:61-170]().
-   **Initialization**: Static prototypes are registered via `ctx.static_prototypes#add` [src/macro/eval/evalPrototype.ml:162]().

Sources: [src/macro/eval/evalPrototype.ml:61-170](), [src/macro/eval/evalValue.ml:223-240]()

## Threading Model

Haxe's `eval` supports multi-threading, leveraging OCaml's threading and the `Luv` library for asynchronous I/O.
-   **Thread Info**: Each thread is tracked via `vthread` and `eval` structures [src/macro/eval/evalContext.ml:115-132]().
-   **Context Storage**: The `eval_context` holds a `ThreadSafeHashtbl` of all active thread evaluations [src/macro/eval/evalMain.ml:128]().
-   **TLS**: Thread Local Storage is supported via `TlsStorage` [src/macro/eval/evalContext.ml:25-29]() and the `sys.thread.Tls` key [src/macro/eval/evalHash.ml:153]().

Sources: [src/macro/eval/evalMain.ml:93-97](), [src/macro/eval/evalContext.ml:115-132](), [src/macro/eval/evalValue.ml:22-62]()

## Debugging and Socket Communication

The interpreter includes a built-in debugger that can be enabled with `-D eval-debugger`.

-   **`evalDebugSocket.ml`**: Implements a JSON-RPC server. It handles commands like `output_call_stack` [src/macro/eval/evalDebugSocket.ml:166]() and `output_scopes` [src/macro/eval/evalDebugSocket.ml:207]() to provide IDEs with runtime information.
-   **Breakpoints**: Managed in `evalDebugMisc.ml`, allowing file/line breakpoints [src/macro/eval/evalDebugMisc.ml:22-31]() and function breakpoints.
-   **Execution State**: The thread's `debug_state` can transition between `DbgRunning`, `DbgStep`, `DbgNext`, etc. [src/macro/eval/evalContext.ml:134-139]().

```mermaid
flowchart TD
    subgraph "Debugger Communication"
        IDE["IDE (VS Code)"] <--> Socket["evalDebugSocket.ml (JSON-RPC)"]
        Socket <--> Context["eval_debug_context (evalContext.ml)"]
        Context <--> Logic["evalDebugMisc.ml (Breakpoint Logic)"]
    end
    Logic <--> Interpreter["evalEmitter.ml / evalJit.ml"]
```

Sources: [src/macro/eval/evalDebugSocket.ml:166-203](), [src/macro/eval/evalDebugMisc.ml:22-56](), [src/macro/eval/evalContext.ml:134-139]()

## Standard Library Implementation

Core Haxe classes are "hooked" into the interpreter using native OCaml implementations for performance in `evalStdLib.ml`.
-   **`StdArray`**: Native implementation of `push`, `pop`, `map`, and `splice` for Haxe arrays [src/macro/eval/evalStdLib.ml:88-243]().
-   **`StdEvalVector`**: Specialized handling for `eval.Vector` [src/macro/eval/evalStdLib.ml:45-86]().
-   **Libuv Integration**: `evalLuv.ml` provides the binding between Haxe and the `Luv` library for cross-platform asynchronous I/O, including TCP, UDP, and File system operations [src/macro/eval/evalLuv.ml:232-300]().

Sources: [src/macro/eval/evalStdLib.ml:88-243](), [src/macro/eval/evalLuv.ml:1-300](), [src/macro/eval/evalHash.ml:31-155]()

---

# Page: API

# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/ast.ml](src/core/ast.ml)
- [src/syntax/reification.ml](src/syntax/reification.ml)
- [std/haxe/display/Position.hx](std/haxe/display/Position.hx)
- [std/haxe/macro/CompilationServer.hx](std/haxe/macro/CompilationServer.hx)
- [std/haxe/macro/Compiler.hx](std/haxe/macro/Compiler.hx)
- [std/haxe/macro/ComplexTypeTools.hx](std/haxe/macro/ComplexTypeTools.hx)
- [std/haxe/macro/Context.hx](std/haxe/macro/Context.hx)
- [std/haxe/macro/ExampleJSGenerator.hx](std/haxe/macro/ExampleJSGenerator.hx)
- [std/haxe/macro/Expr.hx](std/haxe/macro/Expr.hx)
- [std/haxe/macro/ExprTools.hx](std/haxe/macro/ExprTools.hx)
- [std/haxe/macro/Format.hx](std/haxe/macro/Format.hx)
- [std/haxe/macro/MacroStringTools.hx](std/haxe/macro/MacroStringTools.hx)
- [std/haxe/macro/PositionTools.hx](std/haxe/macro/PositionTools.hx)
- [std/haxe/macro/Printer.hx](std/haxe/macro/Printer.hx)
- [std/haxe/macro/Tools.hx](std/haxe/macro/Tools.hx)
- [std/haxe/macro/Type.hx](std/haxe/macro/Type.hx)
- [std/haxe/macro/TypeTools.hx](std/haxe/macro/TypeTools.hx)
- [std/haxe/macro/TypedExprTools.hx](std/haxe/macro/TypedExprTools.hx)
- [tests/unit/src/unit/TestMacro.hx](tests/unit/src/unit/TestMacro.hx)
- [tests/unit/src/unit/issues/Issue8859.hx](tests/unit/src/unit/issues/Issue8859.hx)
- [tests/unit/src/unit/issues/Issue9928.hx](tests/unit/src/unit/issues/Issue9928.hx)

</details>



This page details the comprehensive API available for Haxe's macro system. The API provides a set of tools for manipulating code at compile-time through metaprogramming, covering the representation of expressions, types, and compiler control.

## Overview of the Macro API

The Haxe macro API allows developers to programmatically manipulate code during compilation. It consists of several core modules that provide access to the compiler's internal structures, enabling manipulation of types, expressions, and compilation flow.

The relationship between the macro-facing Haxe classes and the internal OCaml representation is bridged by the `eval` interpreter.

### Code Entity Space Bridge

The following diagram associates Haxe API classes with the underlying compiler entities they manipulate.

| Haxe Macro Entity | OCaml Compiler Equivalent | Description |
|:---|:---|:---|
| `haxe.macro.Expr` | `Ast.expr` | Untyped syntax tree nodes. |
| `haxe.macro.Type` | `Type.t` | Fully resolved types in the compiler. |
| `haxe.macro.Context` | `MacroApi` / `EvalContext` | Interface to compiler state and operations. |
| `haxe.macro.Compiler` | `Common.context` | Global compiler configuration and flags. |

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserCode["Haxe Source Code"]
        MacroLogic["Macro Logic"]
    end

    subgraph "Code Entity Space (Haxe API)"
        Context["haxe.macro.Context"]
        Expr["haxe.macro.Expr"]
        Type["haxe.macro.Type"]
        Compiler["haxe.macro.Compiler"]
    end

    subgraph "Compiler Internal Space (OCaml)"
        AstExpr["Ast.expr_def"]
        TType["Type.t"]
        Eval["Eval.vm"]
    end

    UserCode --> |"Parsed into"| Expr
    Expr --> |"Reified by"| AstExpr
    MacroLogic --> |"Calls"| Context
    Context --> |"Queries/Modifies"| Eval
    Type --> |"Reflects"| TType
```

Sources: [std/haxe/macro/Context.hx:50-51](), [std/haxe/macro/Expr.hx:269-279](), [std/haxe/macro/Type.hx:44-105](), [src/core/ast.ml:209-240]()

## Core Components

### Context API

The central point of interaction is the `haxe.macro.Context` class. It acts as the gateway to the compiler's typing engine and state.

**Key Functional Areas:**
*   **Error Reporting:** Functions like `error`, `fatalError`, and `reportError` allow macros to communicate with the user. `error` specifically aborts the current macro call [std/haxe/macro/Context.hx:56-58]().
*   **Message Filtering:** Macros can query existing messages via `getMessages` or suppress them using `filterMessages` [std/haxe/macro/Context.hx:93-103]().
*   **Type Resolution:** `getType` and `typeof` allow macros to inspect the type system [std/haxe/macro/Context.hx:327-348]().
*   **Expression Manipulation:** `parse` converts strings to AST nodes, while `makeExpr` converts Haxe values to AST nodes [std/haxe/macro/Context.hx:386-419]().
*   **Positioning:** `currentPos` returns the source location of the macro call [std/haxe/macro/Context.hx:153-155]().

Sources: [std/haxe/macro/Context.hx:50-155](), [std/haxe/macro/Context.hx:316-419]()

### Expression Representation (AST)

Haxe expressions are represented by the `Expr` typedef, which pairs an `ExprDef` (the actual logic) with a `Position` [std/haxe/macro/Expr.hx:269-279]().

```mermaid
flowchart LR
    subgraph "haxe.macro.Expr"
        E["expr: ExprDef"]
        P["pos: Position"]
    end

    E --> EConst["EConst(c: Constant)"]
    E --> EBinop["EBinop(op: Binop, e1: Expr, e2: Expr)"]
    E --> ECall["ECall(e: Expr, params: Array<Expr>)"]
    E --> EFunction["EFunction(kind: FunctionKind, f: Function)"]

    subgraph "Constants"
        CInt["CInt(v: String)"]
        CString["CString(s: String)"]
        CIdent["CIdent(s: String)"]
    end

    EConst --> CInt
    EConst --> CString
    EConst --> CIdent
```

Sources: [std/haxe/macro/Expr.hx:429-450](), [std/haxe/macro/Expr.hx:59-91]()

### Type Representation

The `Type` enum represents the state of a type after the compiler's typing pass. Unlike `Expr` (which is syntax), `Type` contains resolved references to classes, enums, and abstracts [std/haxe/macro/Type.hx:44-105]().

| Type Variant | Description |
|:---|:---|
| `TInst(c, params)` | A class instance (e.g., `String`, `Array<Int>`) [std/haxe/macro/Type.hx:64](). |
| `TEnum(e, params)` | An enum instance [std/haxe/macro/Type.hx:57](). |
| `TAbstract(a, params)` | An abstract type instance [std/haxe/macro/Type.hx:104](). |
| `TFun(args, ret)` | A function type [std/haxe/macro/Type.hx:78](). |
| `TMono(ref)` | A monomorph (a type yet to be inferred) [std/haxe/macro/Type.hx:50](). |
| `TAnonymous(a)` | An anonymous structure type [std/haxe/macro/Type.hx:85](). |

Sources: [std/haxe/macro/Type.hx:44-105]()

## The Tools Ecosystem

Haxe provides "Tools" classes that extend the functionality of core macro types via static extensions (`using`).

### ExprTools
Provides utilities for iterating and mapping expressions without manual recursion.
*   **iter(e, f):** Calls `f` on sub-expressions [std/haxe/macro/ExprTools.hx:71-114]().
*   **map(e, f):** Returns a new expression with transformed sub-expressions [std/haxe/macro/ExprTools.hx:140-211]().
*   **getValue(e):** Extracts the constant value from an expression (e.g., getting a `String` from `EConst(CString(s))`) [std/haxe/macro/ExprTools.hx:214-230]().
*   **toString(e):** Uses `haxe.macro.Printer` to convert an AST back to Haxe code [std/haxe/macro/ExprTools.hx:44-45]().

### TypeTools
Facilitates conversion and inspection of typed entities.
*   **toComplexType(t):** Converts a `Type` back into a syntax-level `ComplexType` [std/haxe/macro/TypeTools.hx:99-142]().
*   **follow(t):** Unwraps typedefs and monomorphs to reach the underlying type [std/haxe/macro/TypeTools.hx:187-188]().
*   **unify(t1, t2):** Checks if two types are compatible according to Haxe's unification rules [std/haxe/macro/TypeTools.hx:209-210]().

Sources: [std/haxe/macro/ExprTools.hx:37-230](), [std/haxe/macro/TypeTools.hx:36-210]()

## Compiler Configuration API

The `haxe.macro.Compiler` class allows macros to modify the global compilation state, typically during the "initialization" phase.

*   **Defines:** `define(flag, value)` sets `-D` flags programmatically [std/haxe/macro/Compiler.hx:67-70]().
*   **Paths:** `addClassPath(path)` adds new source directories [std/haxe/macro/Compiler.hx:77-80]().
*   **Inclusion:** `include(pack, rec)` forces the inclusion of modules or packages in the output [std/haxe/macro/Compiler.hx:142-211]().
*   **Metadata:** `addGlobalMetadata(path, meta)` applies metadata to all types matching a specific pattern [std/haxe/macro/Compiler.hx:341-343]().
*   **Output:** `setOutput(fileOrDir)` changes the compilation target path [std/haxe/macro/Compiler.hx:86-88]().

Sources: [std/haxe/macro/Compiler.hx:32-343]()

## Reification and Printing

### Reification
Reification is the process of converting Haxe syntax inside a `macro` block into its API representation (`Expr`). Internally, this is handled by `src/syntax/reification.ml`.

```mermaid
flowchart LR
    subgraph "Source Code"
        Code["macro $i{name}"]
    end

    subgraph "Reification Logic"
        Reify["reification.ml"]
        ToConst["to_const"]
        ToBinop["to_binop"]
        ToTPath["to_tpath"]
    end

    subgraph "Result"
        APIExpr["haxe.macro.Expr"]
    end

    Code --> Reify
    Reify --> ToConst
    Reify --> ToBinop
    Reify --> ToTPath
    ToConst --> APIExpr
    ToBinop --> APIExpr
    ToTPath --> APIExpr
```

Sources: [src/syntax/reification.ml:22-45](), [src/syntax/reification.ml:46-74](), [src/syntax/reification.ml:108-140]()

### Printer
The `haxe.macro.Printer` class performs the inverse: it takes an `Expr` or `ComplexType` and produces a human-readable `String`.
*   **printExpr(e):** Converts an expression to Haxe source [std/haxe/macro/Printer.hx:251-285]().
*   **printField(f):** Formats class fields, including documentation and metadata [std/haxe/macro/Printer.hx:176-201]().
*   **printComplexType(ct):** Formats type hints (e.g., `Array<Int> -> Void`) [std/haxe/macro/Printer.hx:129-155]().

Sources: [std/haxe/macro/Printer.hx:37-285]()

---

# Page: Coroutines

# Coroutines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/coro/contTypes.ml](src/coro/contTypes.ml)
- [src/coro/coro.ml](src/coro/coro.ml)
- [src/coro/coroConfig.ml](src/coro/coroConfig.ml)
- [src/coro/coroControl.ml](src/coro/coroControl.ml)
- [src/coro/coroElsewhere.ml](src/coro/coroElsewhere.ml)
- [src/coro/coroFromTexpr.ml](src/coro/coroFromTexpr.ml)
- [src/coro/coroFunctions.ml](src/coro/coroFunctions.ml)
- [src/coro/coroInit.ml](src/coro/coroInit.ml)
- [src/coro/coroToTexpr.ml](src/coro/coroToTexpr.ml)
- [src/coro/coroTypes.ml](src/coro/coroTypes.ml)
- [src/typing/nullSafety.ml](src/typing/nullSafety.ml)
- [std/haxe/coro/BaseContinuation.hx](std/haxe/coro/BaseContinuation.hx)
- [std/haxe/coro/CoroStackItem.hx](std/haxe/coro/CoroStackItem.hx)
- [std/haxe/coro/IContinuation.hx](std/haxe/coro/IContinuation.hx)
- [std/haxe/coro/IStackFrame.hx](std/haxe/coro/IStackFrame.hx)
- [std/haxe/coro/SuspensionResult.hx](std/haxe/coro/SuspensionResult.hx)
- [std/haxe/coro/context/Context.hx](std/haxe/coro/context/Context.hx)
- [std/haxe/coro/context/ExceptionHandler.hx](std/haxe/coro/context/ExceptionHandler.hx)
- [tests/misc/cpp/projects/Pull12231/Main.hx](tests/misc/cpp/projects/Pull12231/Main.hx)
- [tests/misc/cpp/projects/Pull12231/compile-fail.hxml.disabled](tests/misc/cpp/projects/Pull12231/compile-fail.hxml.disabled)
- [tests/misc/cpp/projects/Pull12231/compile-fail.hxml.stderr](tests/misc/cpp/projects/Pull12231/compile-fail.hxml.stderr)
- [tests/nullsafety/src/Validator.hx](tests/nullsafety/src/Validator.hx)
- [tests/nullsafety/src/cases/TestConstructorThis.hx](tests/nullsafety/src/cases/TestConstructorThis.hx)
- [tests/nullsafety/src/cases/TestLoose.hx](tests/nullsafety/src/cases/TestLoose.hx)
- [tests/nullsafety/src/cases/TestNonNullable.hx](tests/nullsafety/src/cases/TestNonNullable.hx)
- [tests/nullsafety/src/cases/TestStrict.hx](tests/nullsafety/src/cases/TestStrict.hx)
- [tests/nullsafety/src/cases/TestTypeParameters.hx](tests/nullsafety/src/cases/TestTypeParameters.hx)
- [tests/nullsafety/test.hxml](tests/nullsafety/test.hxml)
- [tests/optimization/src/TestCoroAssert.hx](tests/optimization/src/TestCoroAssert.hx)
- [tests/unit/src/unit/TestCoroutines.hx](tests/unit/src/unit/TestCoroutines.hx)
- [tests/unit/src/unit/issues/Issue12600.hx](tests/unit/src/unit/issues/Issue12600.hx)

</details>



The Haxe coroutine system is a compiler-driven transformation that converts functions marked with `@:coroutine` into state machines. This system enables asynchronous programming by allowing functions to suspend execution without blocking the underlying thread and resume once a result is available. The implementation consists of a transformation pipeline that generates specialized continuation classes and a runtime library that manages execution flow and stack traces.

## Overview of the Transformation Pipeline

The transformation occurs in several distinct phases, moving from typed expressions (`texpr`) to a control-flow graph of blocks, and finally to a generated Haxe class that implements the state machine.

1.  **Capture Analysis**: The compiler identifies variables that are accessed within the coroutine but defined in the outer scope, as well as `this` and `super` usage [src/coro/coroFromTexpr.ml:34-56]().
2.  **Block Generation**: The original expression tree is flattened into a series of `coro_block` objects [src/coro/coroTypes.ml:12-20](). This phase handles complex control flow like `if`, `while`, `switch`, and `try/catch` by creating edges between blocks [src/coro/coroTypes.ml:24-40]().
3.  **Hoisting and Mapping**: Variables used across multiple suspension points are "hoisted" into fields of the generated continuation class [src/coro/coroToTexpr.ml:77-82]().
4.  **Class Generation**: A unique class inheriting from `BaseContinuation` is created for every coroutine [src/coro/coro.ml:93-94](). This class contains the `invokeResume` method, which holds the generated `switch(gotoLabel)` state machine [src/coro/coroToTexpr.ml:250-260]().

### Coroutine Transformation Data Flow

The following diagram illustrates how a typed expression is processed through the coroutine sub-system.

"Coroutine Transformation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["@:coroutine Function"] --> B["AST / TExpr"]
    end

    subgraph "Code Entity Space (src/coro/)"
        B --> C["coroFromTexpr.ml<br/>(expr_to_coro)"]
        C --> D["coroTypes.ml<br/>(coro_block graph)"]
        D --> E["coroToTexpr.ml<br/>(handle_locals)"]
        E --> F["coro.ml<br/>(ContinuationClassBuilder)"]
    end

    subgraph "Output Entities"
        F --> G["HxCoro_... Class"]
        G --> H["invokeResume()"]
        G --> I["_hx_hoistedN fields"]
    end

    style C stroke-width:2px
    style F stroke-width:2px
```
Sources: [src/coro/coroFromTexpr.ml:58-64](), [src/coro/coroToTexpr.ml:49-55](), [src/coro/coro.ml:26-37]()

## State Machine Generation

The core of the coroutine is the `invokeResume` method. The compiler generates a `while(true)` loop containing a `switch(this.gotoLabel)` [src/coro/coroToTexpr.ml:250-265](). Each `coro_block` corresponds to a case in this switch.

### Suspension Mechanics
When a coroutine calls another coroutine, it performs a "suspending call":
1.  The current `gotoLabel` is updated to the next block [src/coro/contTypes.ml:14-15]().
2.  The target coroutine is invoked, passing `this` as the `completion` argument [src/coro/coroToTexpr.ml:36-47]().
3.  If the call returns `SuspensionResult.suspended`, the current `invokeResume` returns immediately [std/haxe/coro/SuspensionResult.hx:10-17]().

### Local Variable Hoisting
Variables that must persist across suspension points are identified in `handle_locals` [src/coro/coroToTexpr.ml:49-55]().
-   **Fields**: Each hoisted variable is assigned a field name like `_hx_hoisted123` in the continuation class [src/coro/coroToTexpr.ml:98-100]().
-   **Restoration**: At the start of every state (switch case) that reads a hoisted variable, the compiler generates code to restore the value from the field to a local variable [src/coro/coroToTexpr.ml:181-190]().
-   **Saving**: Before a suspension point or state transition, modified hoisted variables are written back to their respective fields [src/coro/coroToTexpr.ml:132-140]().

Sources: [src/coro/coroToTexpr.ml:13-34](), [src/coro/coroToTexpr.ml:109-120](), [src/coro/coroToTexpr.ml:250-270]()

## Runtime System (`BaseContinuation`)

All generated coroutines extend `haxe.coro.BaseContinuation<T>` [std/haxe/coro/BaseContinuation.hx:19](). This class manages the lifecycle and integration with the Haxe `Context` and `Dispatcher` systems.

### Key Components

| Class/Interface | Role |
| :--- | :--- |
| `BaseContinuation<T>` | Base class providing `gotoLabel`, `completion` continuation, and `resume()` logic [std/haxe/coro/BaseContinuation.hx:19-50](). |
| `IContinuation<T>` | Interface for objects that can receive a result or error via `resume(result, error)` [std/haxe/coro/IContinuation.hx:1-5]() |
| `SuspensionResult<T>` | A container for the result of a coroutine call, which can be `Pending`, `Returned`, or `Thrown` [std/haxe/coro/SuspensionResult.hx:8-32](). |
| `ExceptionHandler` | Manages coroutine call stacks and exception propagation [std/haxe/coro/context/ExceptionHandler.hx:1-10]() |

### Resumption Logic
The `resume` function is the entry point for continuing a suspended coroutine.

"Coroutine Resumption Flow"
```mermaid
sequenceDiagram
    participant Ext as External Async Source
    participant BC as BaseContinuation
    participant IR as invokeResume (Generated)
    participant Comp as Completion (IContinuation)

    Ext->>BC: resume(val, err)
    BC->>BC: Store val/err in result/error fields
    BC->>IR: call invokeResume()
    IR->>IR: while loop + switch(gotoLabel)
    Note over IR: Execute until Suspend or Return
    IR-->>BC: return SuspensionResult
    alt state == Returned or Thrown
        BC->>Comp: resume(finalResult, finalError)
    else state == Pending
        Note over BC: Remain suspended
    end
```
Sources: [std/haxe/coro/BaseContinuation.hx:59-79](), [std/haxe/coro/BaseContinuation.hx:137-146](), [src/coro/coroToTexpr.ml:250-280]()

## Outcome Configurations

The `@:coroutine` metadata supports an `outcome` parameter that allows fine-tuning the generated code for performance or specific behavior [src/coro/coroFromTexpr.ml:23-32]().

-   **`noThrow`**: If set, the compiler omits the default `try/catch` wrapper around the coroutine body, allowing exceptions to propagate normally through the host platform's stack [unit/src/unit/TestCoroutines.hx:67-71]().
-   **`noSuspend`**: Optimized path for coroutines that are known to return immediately in certain conditions [unit/src/unit/TestCoroutines.hx:167-171]().
-   **Tail Call Optimization (TCO)**: The transformer attempts to optimize "tail" coroutine calls (where the result of a coroutine is immediately returned) by reusing the current continuation instead of creating a new one [src/coro/coroFromTexpr.ml:177-195]().

Sources: [src/coro/coroFromTexpr.ml:23-32](), [src/coro/coroTypes.ml:53-59](), [tests/unit/src/unit/TestCoroutines.hx:51-71]()

---

# Page: Parser

# Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/displayOutput.ml](src/compiler/displayOutput.ml)
- [src/compiler/displayProcessing.ml](src/compiler/displayProcessing.ml)
- [src/context/display/diagnostics.ml](src/context/display/diagnostics.ml)
- [src/context/display/diagnosticsPrinter.ml](src/context/display/diagnosticsPrinter.ml)
- [src/context/display/displayEmitter.ml](src/context/display/displayEmitter.ml)
- [src/context/display/displayException.ml](src/context/display/displayException.ml)
- [src/context/display/displayFields.ml](src/context/display/displayFields.ml)
- [src/context/display/displayJson.ml](src/context/display/displayJson.ml)
- [src/context/display/displayToplevel.ml](src/context/display/displayToplevel.ml)
- [src/core/ast.ml](src/core/ast.ml)
- [src/core/display/completionItem.ml](src/core/display/completionItem.ml)
- [src/core/displayTypes.ml](src/core/displayTypes.ml)
- [src/core/json/genjson.ml](src/core/json/genjson.ml)
- [src/core/type.ml](src/core/type.ml)
- [src/syntax/lexer.ml](src/syntax/lexer.ml)
- [src/syntax/parser.ml](src/syntax/parser.ml)
- [src/syntax/parserEntry.ml](src/syntax/parserEntry.ml)
- [src/syntax/reification.ml](src/syntax/reification.ml)
- [src/typing/typeloadParse.ml](src/typing/typeloadParse.ml)
- [src/typing/typerDisplay.ml](src/typing/typerDisplay.ml)
- [std/haxe/macro/Expr.hx](std/haxe/macro/Expr.hx)
- [std/haxe/macro/ExprTools.hx](std/haxe/macro/ExprTools.hx)
- [std/haxe/macro/Printer.hx](std/haxe/macro/Printer.hx)
- [tests/unit/src/unit/TestMacro.hx](tests/unit/src/unit/TestMacro.hx)
- [tests/unit/src/unit/issues/Issue8859.hx](tests/unit/src/unit/issues/Issue8859.hx)

</details>



The Parser is a core component of the Haxe compiler responsible for transforming Haxe source code into an Abstract Syntax Tree (AST). It sits at the beginning of the compilation pipeline, processing source code before it's passed to the typing system. This document explains the architecture and operation of the Parser system.

For information about the AST representation itself, see [AST](#6.2).

## Parser System Architecture

The Parser system consists of several interconnected components that work together to transform Haxe source code into an AST. The entry point for this process is typically managed by `ParserEntry.parse` which coordinates the lexer and the grammar rules.

Title: Parser System Interaction
```mermaid
graph TD
    subgraph "Parser System"
        LEX["Lexer.lexer_ctx"]
        PAR["Parser (parser.ml)"]
        CTX["parser_ctx"]
        CONF["parser_config"]
        ENTRY["ParserEntry.parse"]
        AST["Ast.expr"]
        ERR["Parser.error_msg"]
        PREPROC["ParserEntry.condition_handler"]
    end
    
    SRC["Haxe Source Code"] --> LEX
    LEX -->|"token stream"| PAR
    CTX --> PAR
    CONF --> CTX
    PAR --> AST
    PAR --> ERR
    ENTRY --> PAR
    PREPROC -->|"conditional blocks"| PAR
    AST --> OUT["AST for Type System"]
```

Sources: [src/syntax/parser.ml:84-154](), [src/syntax/parserEntry.ml:212-216]()

### Key Components

1.  **Lexer**: Converts source code into tokens such as keywords, identifiers, literals, and operators. [src/syntax/lexer.ml:126-137]()
2.  **Parser**: Processes tokens according to grammar rules to build the AST. [src/syntax/parser.ml:1-20]()
3.  **Parser Context**: Maintains state during parsing, including the `lexer_ctx`, syntax errors, and documentation via the `parser_ctx` record. [src/syntax/parser.ml:84-95]()
4.  **Parser Config**: Configuration settings for the parser, such as `defines` and `display_mode`. [src/syntax/parser.ml:75-82]()
5.  **Parser Entry Points**: Entry points for parsing files or expressions via `ParserEntry`. [src/syntax/parserEntry.ml:212-217]()
6.  **AST Builder**: Functions and types defined in `Ast` to create the tree structure. [src/core/ast.ml:209-240]()
7.  **Error Handling**: Detection and reporting of syntax errors using the `error_msg` type. [src/syntax/parser.ml:30-40]()
8.  **Preprocessor**: Handles conditional compilation directives via the `condition_handler`. [src/syntax/parserEntry.ml:122-190]()

## Lexical Analysis

The lexer is the first step in the parsing process. It scans the source code character by character and converts it into tokens. The parser consumes these tokens through a stream interface.

Title: Lexical Pipeline
```mermaid
flowchart LR
    subgraph "Lexical Analysis (lexer.ml)"
        direction LR
        CODE["Source Code"] --> SCAN["Sedlexing.lexbuf"]
        SCAN --> MATCH["Lexer.keywords"]
        MATCH --> TOK["Ast.token stream"]
    end
    
    TOK --> PARSE["Parser (parser.ml)"]
```

Sources: [src/syntax/lexer.ml:126-137](), [src/syntax/parser.ml:178-184]()

### Token Types

Tokens include keywords, identifiers, and various operators defined in the core `Ast` module. [src/core/ast.ml:116-142]()

## Parser Context and Configuration

The `parser_ctx` maintains the mutable state of the parsing session, including cached tokens for lookahead and accumulated syntax errors. [src/syntax/parser.ml:84-95]()

```ocaml
type parser_ctx = {
    lexer_ctx : Lexer.lexer_ctx;
    mutable syntax_errors : (error_msg * pos) list;
    mutable last_doc : (string * int) option;
    in_macro : bool;
    code : Sedlexing.lexbuf;
    mutable had_resume : bool;
    mutable delayed_syntax_completion : syntax_completion_on option;
    cache : (token * pos) DynArray.t;
    config : parser_config;
}
```

The `parser_config` controls behavior like display mode for IDEs and preprocessor defines. [src/syntax/parser.ml:75-82]()

Sources: [src/syntax/parser.ml:75-95]()

## Recursive Descent Parsing

The parser processes Haxe grammar using recursive descent. Operator precedence is handled explicitly in the logic to ensure correct tree nesting. The grammar is defined in `Grammar.parse_file` and associated sub-parsers. [src/syntax/parser.ml:291-315]()

For a detailed look at the language rules, see [Grammar](#6.1).

## Error Handling

When the parser encounters a syntax error, it uses the `error_msg` type to categorize the failure. In IDE display modes, the parser attempts to recover from errors to continue providing services. [src/syntax/parser.ml:30-40]()

```ocaml
type error_msg =
    | Unexpected of token
    | Duplicate_default
    | Missing_semicolon
    | Preprocessor_error of preprocessor_error
    | Unimplemented
    | Missing_type
    | Expected of string list
    | StreamError of string
    | Custom of string
```

Sources: [src/syntax/parser.ml:97-114]()

## Preprocessor Support

The Haxe parser manages conditional compilation through the `condition_handler` class. It evaluates expressions like `#if (debug && !macro)` during the initial pass using `ParserEntry.eval`. [src/syntax/parserEntry.ml:122-190]()

```ocaml
class condition_handler = object(self)
    val mutable conditional_expressions = []
    val mutable conditional_stack = []
    val mutable depths = []

    method cond_if (e : expr) = ...
    method cond_else (p : pos) = ...
    method cond_elseif (e : expr) (p : pos) = ...
    method cond_end (p : pos) = ...
end
```

Sources: [src/syntax/parserEntry.ml:122-180](), [src/syntax/parserEntry.ml:70-106]()

## Display Mode

Display mode is a specialized state used for IDE services. It triggers specific completion logic defined by `syntax_completion`, which allows the compiler to identify what kind of identifier is expected at a specific position (e.g., a type relation like `extends` or a type declaration). [src/syntax/parser.ml:57-63]()

```ocaml
type syntax_completion =
    | SCComment
    | SCClassRelation
    | SCInterfaceRelation
    | SCTypeDecl of type_decl_completion_mode
    | SCAfterTypeFlag of decl_flag list
```

Sources: [src/syntax/parser.ml:57-63](), [src/compiler/displayOutput.ml:12-38]()

## AST Construction

The final output of the parser is an Abstract Syntax Tree. The `Ast.expr` type is the primary building block, representing everything from constants to complex function declarations. [src/core/ast.ml:240]()

Title: AST Structure
```mermaid
classDiagram
    class Expr {
        expr_def: expr_def
        pos: pos
    }
    
    class expr_def {
        EConst(constant)
        EArray(expr, expr)
        EBinop(binop, expr, expr)
        EField(expr, string, efield_kind)
        EFunction(function_kind, func)
    }
    
    Expr --> expr_def
```

Sources: [src/core/ast.ml:209-240](), [std/haxe/macro/Expr.hx:269-279]()

For details on the tree structure and utility tools, see [AST](#6.2).

## Reification

The compiler supports "reification" in macros, which allows turning Haxe code into AST nodes programmatically using the `$e{}` syntax. This is handled by `reification.ml`, which bridges the gap between raw code strings and the internal AST representation. [src/syntax/reification.ml:22-45]()

Sources: [src/syntax/reification.ml:22-140]()

## Testing and Printing

The `haxe.macro.Printer` class provides a way to convert an AST back into a human-readable string. This is used for debugging, code generation in macros, and displaying types in IDEs. [std/haxe/macro/Printer.hx:37-44]()

```haxe
public function printExpr(e:Expr)
    return switch (e.expr) {
        case EConst(c): printConstant(c);
        case EBinop(op, e1, e2): '${printExpr(e1)} ${printBinop(op)} ${printExpr(e2)}';
        // ...
    }
```

Sources: [std/haxe/macro/Printer.hx:37-304](), [std/haxe/macro/ExprTools.hx:44-45]()

---

# Page: Grammar

# Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/displayOutput.ml](src/compiler/displayOutput.ml)
- [src/compiler/displayProcessing.ml](src/compiler/displayProcessing.ml)
- [src/context/display/diagnostics.ml](src/context/display/diagnostics.ml)
- [src/context/display/diagnosticsPrinter.ml](src/context/display/diagnosticsPrinter.ml)
- [src/context/display/displayEmitter.ml](src/context/display/displayEmitter.ml)
- [src/context/display/displayException.ml](src/context/display/displayException.ml)
- [src/context/display/displayFields.ml](src/context/display/displayFields.ml)
- [src/context/display/displayJson.ml](src/context/display/displayJson.ml)
- [src/context/display/displayToplevel.ml](src/context/display/displayToplevel.ml)
- [src/core/display/completionItem.ml](src/core/display/completionItem.ml)
- [src/core/displayTypes.ml](src/core/displayTypes.ml)
- [src/core/json/genjson.ml](src/core/json/genjson.ml)
- [src/core/type.ml](src/core/type.ml)
- [src/syntax/lexer.ml](src/syntax/lexer.ml)
- [src/syntax/parser.ml](src/syntax/parser.ml)
- [src/syntax/parserEntry.ml](src/syntax/parserEntry.ml)
- [src/typing/typeloadParse.ml](src/typing/typeloadParse.ml)
- [src/typing/typerDisplay.ml](src/typing/typerDisplay.ml)

</details>



This page documents the grammar of the Haxe programming language, covering the lexer, token stream, preprocessor directives, conditional compilation, and error recovery mechanisms. The Haxe compiler uses a hand-written recursive descent parser to process source code into an Abstract Syntax Tree (AST).

## Lexer and Tokenization

The Haxe lexer is implemented using `sedlex` (an OCaml lexer generator for Unicode) and is responsible for converting raw source text into a stream of tokens.

### Lexer Context
The `lexer_ctx` maintains the state of the lexical analysis, including the current file, buffer, and line information. The `lexbuf_from_utf8_string` function provides a lazy, single-pass UTF-8 decoder for the lexer buffer.
[src/syntax/lexer.ml:40-52](), [src/syntax/lexer.ml:64-67]()

### Token Types
Tokens include keywords, identifiers, literals (Int, Float, String, Regexp), and operators. The `keywords` hashtable defines reserved words that the lexer recognizes, such as `class`, `function`, and `macro`.
[src/syntax/lexer.ml:143-153]()

### Line Tracking
The lexer tracks line numbers and positions to provide accurate error reporting. The `find_line` function maps a byte position to a line and column by searching the `lalines` cache.
[src/syntax/lexer.ml:205-230]()

Sources: [src/syntax/lexer.ml:40-67](), [src/syntax/lexer.ml:143-153](), [src/syntax/lexer.ml:205-230]()

## Preprocessor and Conditional Compilation

Haxe supports conditional compilation through preprocessor directives (e.g., `#if`, `#else`, `#elseif`, `#end`). These are handled during the tokenization phase, effectively filtering the token stream before it reaches the core parser.

### Conditional Evaluation
The `eval` function in `parserEntry.ml` evaluates preprocessor expressions. It supports boolean logic (`OpBoolAnd`, `OpBoolOr`, `Not`), comparisons, and checking compiler flags via `Define.raw_defined_value`. It also supports the `version("x.y.z")` check for semantic versioning.
[src/syntax/parserEntry.ml:70-106]()

### Condition Handling
The `condition_handler` class manages the stack of conditional blocks. It tracks which branches are active and handles the nesting of `#if` blocks using `conditional_stack`.
[src/syntax/parserEntry.ml:122-190]()

### Dead Block Collection
When a conditional branch is not taken, the code within it is treated as a "dead block". The `dead_block_collector` records these ranges as `(pos * expr)` pairs, which is used by IDE services to dim inactive code.
[src/syntax/parserEntry.ml:192-209]()

### System Mapping: Preprocessor Logic
The following diagram bridges the natural language concepts of conditional compilation to the specific OCaml classes and functions in the compiler.

```mermaid
graph TD
    "Lexer.sk_token" -- "Tokens" --> "Preprocessor"
    "Preprocessor" -- "ParserEntry.eval" --> "Define.raw_defined_value"
    "Preprocessor" -- "condition_handler" --> "TokenFilter"
    "TokenFilter" -- "Active Tokens" --> "Parser"
    "TokenFilter" -- "dead_block_collector" --> "DisplayException"
```
Sources: [src/syntax/parserEntry.ml:70-209](), [src/syntax/lexer.ml:1-100]()

## Parser Architecture

The parser is a recursive descent parser that consumes the token stream produced by the lexer and preprocessor.

### Parser Context (`parser_ctx`)
The `parser_ctx` holds the state of the current parsing session, including:
- `lexer_ctx`: The underlying lexer state.
- `syntax_errors`: A list of recovered errors (`error_msg * pos`).
- `cache`: A `DynArray` of tokens for lookahead and backtracking.
- `config`: `parser_config` containing flags like `in_display` for IDE mode.
[src/syntax/parser.ml:84-95]()

### Data Flow: From Source to AST
The entry point for parsing a file is `ParserEntry.parse`. It initializes the context and invokes the grammar rules defined in `Grammar`. The result is typically a pair of `string list` (package) and `(type_def * pos) list`.
[src/syntax/parserEntry.ml:212-217](), [src/syntax/parser.ml:115-115]()

```mermaid
graph LR
    subgraph "ParserEntry.parse"
    A["Source String"] --> B["Lexer.create_file_ctx"]
    B --> C["Parser.create_context"]
    C --> D["Grammar.parse_file"]
    D --> E["Ast.type_def list"]
    end
```
Sources: [src/syntax/parser.ml:84-115](), [src/syntax/parserEntry.ml:212-217]()

## Error Recovery

Haxe's parser is designed to be resilient, especially for IDE support where code is often in an incomplete state.

### Error Types
The compiler distinguishes between several error types in the `error_msg` type, including `Unexpected` tokens, `Missing_semicolon`, `Missing_type`, and `Preprocessor_error`.
[src/syntax/parser.ml:30-40]()

### Recovery Mechanism
In standard compilation, a syntax error triggers an `exception Error`. However, when `config.in_display` is true (IDE mode), the parser attempts to recover by:
1. Recording the error in `ctx.syntax_errors` using `syntax_error_with_pos`.
2. Continuing to parse to provide as much information as possible for display services.
[src/syntax/parser.ml:191-200]()

### Syntax Completion
During parsing, if the compiler encounters a completion trigger (like a dot or a specific keyword position), it raises a `SyntaxCompletion` exception. This is handled by `displayOutput.ml` to return completion items like `CRTypeDecl` or `CRTypeRelation`.
[src/syntax/parser.ml:73-73](), [src/compiler/displayOutput.ml:12-37]()

Sources: [src/syntax/parser.ml:30-73](), [src/syntax/parser.ml:191-200](), [src/compiler/displayOutput.ml:12-37]()

## Grammar Structure

### Declarations and Flags
The parser handles various declaration types: classes, enums, abstracts, and typedefs. Each has a set of supported flags defined in `decl_flag` (e.g., `DPrivate`, `DExtern`, `DFinal`, `DMacro`). The parser validates if a flag is valid for a specific declaration type using functions like `unsupported_decl_flag_class`.
[src/syntax/parser.ml:41-51](), [src/syntax/parser.ml:233-238]()

### Completion Modes
When parsing type declarations, the parser tracks the `type_decl_completion_mode` to determine what keywords are valid for completion:
- `TCBeforePackage`: Package, Import, Using.
- `TCAfterImport`: Import, Using, Class, etc.
- `TCAfterType`: Class, Interface, Enum, etc.
[src/syntax/parser.ml:52-56](), [src/compiler/displayOutput.ml:21-29]()

Sources: [src/syntax/parser.ml:41-56](), [src/syntax/parser.ml:233-238](), [src/compiler/displayOutput.ml:21-29]()

---

# Page: AST

# AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.ml](src/codegen/codegen.ml)
- [src/core/abstract.ml](src/core/abstract.ml)
- [src/core/ast.ml](src/core/ast.ml)
- [src/core/error.ml](src/core/error.ml)
- [src/core/tFunctions.ml](src/core/tFunctions.ml)
- [src/core/tPrinting.ml](src/core/tPrinting.ml)
- [src/core/tType.ml](src/core/tType.ml)
- [src/core/tUnification.ml](src/core/tUnification.ml)
- [src/syntax/reification.ml](src/syntax/reification.ml)
- [src/typing/tanon_identification.ml](src/typing/tanon_identification.ml)
- [std/haxe/macro/Expr.hx](std/haxe/macro/Expr.hx)
- [std/haxe/macro/ExprTools.hx](std/haxe/macro/ExprTools.hx)
- [std/haxe/macro/Printer.hx](std/haxe/macro/Printer.hx)
- [tests/unit/src/unit/TestMacro.hx](tests/unit/src/unit/TestMacro.hx)
- [tests/unit/src/unit/issues/Issue8859.hx](tests/unit/src/unit/issues/Issue8859.hx)
- [tests/unit/src/unit/issues/Issue9577.hx](tests/unit/src/unit/issues/Issue9577.hx)

</details>



The Abstract Syntax Tree (AST) is the fundamental data structure used in the Haxe compiler to represent parsed Haxe code. This document details the implementation of the AST, covering both the internal OCaml representation and the Haxe-facing macro API, as well as the tools for transformation and reification.

## AST in the Compilation Pipeline

```mermaid
flowchart TD
    Source["Source Code"] --> Parser["src/syntax/parser.ml"]
    Parser --> AST["Untyped AST (Ast.expr)"]
    AST --> |"Macro Expansion"| MacroAST["Modified AST"]
    MacroAST --> Typer["src/typing/typer.ml"]
    Typer --> TypedAST["Typed AST (TType.texpr)"]
    TypedAST --> Analysis["Optimization Passes"]
    Analysis --> CodeGen["Target Generators"]
```

The AST is created during the parsing phase. It initially represents the syntactic structure of the source code without type information. The untyped AST can be manipulated by macros before being passed to the type checker, which transforms it into a typed AST.

Sources: [src/core/ast.ml:209-240](), [src/core/tType.ml:240-244]()

## Core AST Components

The AST foundation consists of expressions (`expr`), type definitions (`type_def`), and positions (`pos`).

### Expressions and Constants
The core of the AST is the `expr` type, which in OCaml is a tuple of an expression definition and a position [src/core/ast.ml:240](). In the Haxe macro API, it is a typedef containing `expr` and `pos` fields [std/haxe/macro/Expr.hx:269-279]().

```mermaid
classDiagram
    class "Ast.expr" {
        +expr_def
        +pos
    }
    
    class "Ast.expr_def" {
        <<enum>>
        +EConst(constant)
        +EBinop(binop, expr, expr)
        +EField(expr, string, efield_kind)
        +ECall(expr, expr list)
        +EBlock(expr list)
        +EFunction(function_kind, func)
        +EVars(evar list)
        +EIf(expr, expr, expr option)
    }

    class "Ast.constant" {
        <<enum>>
        +Int(string, string option)
        +Float(string, string option)
        +String(string, string_literal_kind)
        +Ident(string)
        +Regexp(string, string)
    }

    "Ast.expr" *-- "Ast.expr_def" : contains
    "Ast.expr_def" *-- "Ast.constant" : uses
```

Sources: [src/core/ast.ml:109-115](), [src/core/ast.ml:209-240](), [std/haxe/macro/Expr.hx:59-91](), [std/haxe/macro/Expr.hx:429-509]()

### Key AST Structures

| Structure | OCaml Definition | Macro API Definition | Description |
|-----------|------------------|----------------------|-------------|
| **Position** | `Globals.pos` | `haxe.macro.Position` | File, min, and max byte offsets [std/haxe/macro/Expr.hx:32-47](). |
| **Constant** | `Ast.constant` | `haxe.macro.Constant` | Literals like `CInt`, `CString`, `CIdent` [std/haxe/macro/Expr.hx:59-91](). |
| **Binop** | `Ast.binop` | `haxe.macro.Binop` | Operators like `OpAdd`, `OpAssign`, `OpNullCoal` [src/core/ast.ml:69-95](). |
| **ComplexType** | `Ast.complex_type` | `haxe.macro.ComplexType` | Syntactic type hints (e.g., `TPath`, `TFunction`) [src/core/ast.ml:172-182](). |
| **Field** | `Ast.class_field` | `haxe.macro.Field` | Class/interface members including metadata and access [src/core/ast.ml:316-324](). |

Sources: [src/core/ast.ml:69-115](), [src/core/ast.ml:172-182](), [std/haxe/macro/Expr.hx:59-222]()

## AST Utilities and Tools

Haxe provides several utility classes to traverse and manipulate the AST, primarily located in `haxe.macro`.

### ExprTools
`ExprTools` provides high-level iteration and mapping functions for `Expr` objects. It is designed to be used with Haxe's `using` syntax.

- `iter(e:Expr, f:Expr->Void)`: Non-recursive iteration over immediate sub-expressions [std/haxe/macro/ExprTools.hx:71-114]().
- `map(e:Expr, f:Expr->Expr)`: Non-recursive transformation of sub-expressions [std/haxe/macro/ExprTools.hx:140-211]().
- `getValue(e:Expr)`: Attempts to resolve an expression to a basic Haxe value [std/haxe/macro/ExprTools.hx:214-252]().

### Printer
The `Printer` class converts AST elements back into human-readable Haxe code. It handles complex precedence and formatting rules.

- `printExpr(e:Expr)`: Converts an expression to a string [std/haxe/macro/Printer.hx:258-511]().
- `printComplexType(ct:ComplexType)`: Handles function arrow syntax and anonymous structures [std/haxe/macro/Printer.hx:129-155]().
- `printField(field:Field)`: Formats class fields including docstrings and access modifiers [std/haxe/macro/Printer.hx:176-201]().

Sources: [std/haxe/macro/Printer.hx:37-45](), [std/haxe/macro/ExprTools.hx:37-45]()

## Reification

Reification is the process of converting internal compiler structures into Haxe-facing macro expressions. This is implemented in `src/syntax/reification.ml`.

```mermaid
flowchart LR
    Internal["OCaml Ast.expr"] --> Reifier["src/syntax/reification.ml:reify"]
    Reifier --> MacroExpr["haxe.macro.Expr"]
    
    subgraph "Mapping Logic"
        direction TB
        M1["to_const"]
        M2["to_binop"]
        M3["to_ctype"]
        M4["to_fun"]
    end
    Reifier --- M1
```

The reifier handles the translation of:
- **Constants**: Mapping OCaml `Int`/`String` to macro `CInt`/`CString` [src/syntax/reification.ml:32-45]().
- **Binary Operators**: Exhaustive mapping of all `binop` variants [src/syntax/reification.ml:46-74]().
- **Types**: Converting `complex_type` to the macro-compatible `ComplexType` enum [src/syntax/reification.ml:141-153]().
- **Functions**: Packaging arguments, return types, and bodies into `Function` objects [src/syntax/reification.ml:158-182]().

Sources: [src/syntax/reification.ml:22-31](), [src/syntax/reification.ml:183-201]()

## Working with Untyped vs. Typed AST

The Haxe compiler maintains a strict distinction between the "Untyped" AST (syntax-only) and the "Typed" AST (semantic).

| Feature | Untyped AST (`Expr`) | Typed AST (`texpr`) |
|---------|----------------------|-------------------------|
| **Origin** | Parser | Typer |
| **OCaml Type** | `Ast.expr` [src/core/ast.ml:240]() | `TType.texpr` [src/core/tType.ml:240]() |
| **Structure** | `Ast.expr_def` [src/core/ast.ml:209]() | `TType.texpr_expr` [src/core/tType.ml:190]() |
| **Type Info** | Optional Hints (`ComplexType`) | Mandatory `TType.t` on every node [src/core/tType.ml:242]() |

Sources: [std/haxe/macro/Expr.hx:269-279](), [src/core/ast.ml:209-241](), [src/core/tType.ml:190-244]()

## Practical Examples

### Printing a Field
The `Printer` ensures that access modifiers like `AFinal` are printed in the correct order [std/haxe/macro/Printer.hx:177-181]().

```haxe
var p = new haxe.macro.Printer();
var field = {
    name: "x",
    pos: Context.currentPos(),
    kind: FVar(macro :Int, macro :0),
    access: [AFinal, AStatic]
};
trace(p.printField(field)); // "static final x : Int = 0"
```

### Expression Mapping
Using `ExprTools.map` to transform an AST subtree recursively:

```haxe
function capitalize(e:Expr) {
    return switch(e.expr) {
        case EConst(CString(s, kind)):
            { expr: EConst(CString(s.toUpperCase(), kind)), pos: e.pos };
        case _:
            ExprTools.map(e, capitalize);
    }
}
```

Sources: [std/haxe/macro/ExprTools.hx:140-143](), [std/haxe/macro/Printer.hx:177-181]()

---

# Page: Runtime Libraries

# Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/genjs.ml](src/generators/genjs.ml)
- [std/List.hx](std/List.hx)
- [std/Reflect.hx](std/Reflect.hx)
- [std/StringTools.hx](std/StringTools.hx)
- [std/Type.hx](std/Type.hx)
- [std/cpp/EnumBase.hx](std/cpp/EnumBase.hx)
- [std/cpp/_std/Reflect.hx](std/cpp/_std/Reflect.hx)
- [std/cpp/_std/Type.hx](std/cpp/_std/Type.hx)
- [std/flash/Boot.hx](std/flash/Boot.hx)
- [std/flash/_std/Reflect.hx](std/flash/_std/Reflect.hx)
- [std/flash/_std/Type.hx](std/flash/_std/Type.hx)
- [std/haxe/io/Bytes.hx](std/haxe/io/Bytes.hx)
- [std/haxe/io/BytesBuffer.hx](std/haxe/io/BytesBuffer.hx)
- [std/haxe/io/BytesData.hx](std/haxe/io/BytesData.hx)
- [std/haxe/io/BytesInput.hx](std/haxe/io/BytesInput.hx)
- [std/haxe/io/BytesOutput.hx](std/haxe/io/BytesOutput.hx)
- [std/haxe/io/Input.hx](std/haxe/io/Input.hx)
- [std/haxe/io/Output.hx](std/haxe/io/Output.hx)
- [std/haxe/xml/Access.hx](std/haxe/xml/Access.hx)
- [std/haxe/xml/Fast.hx](std/haxe/xml/Fast.hx)
- [std/haxe/xml/Parser.hx](std/haxe/xml/Parser.hx)
- [std/haxe/xml/Printer.hx](std/haxe/xml/Printer.hx)
- [std/js/Boot.hx](std/js/Boot.hx)
- [std/js/_std/Reflect.hx](std/js/_std/Reflect.hx)
- [std/js/_std/Std.hx](std/js/_std/Std.hx)
- [std/js/_std/Type.hx](std/js/_std/Type.hx)
- [std/neko/Boot.hx](std/neko/Boot.hx)
- [std/neko/_std/Reflect.hx](std/neko/_std/Reflect.hx)
- [std/neko/_std/Type.hx](std/neko/_std/Type.hx)
- [std/php/Boot.hx](std/php/Boot.hx)
- [std/php/_std/Reflect.hx](std/php/_std/Reflect.hx)
- [std/php/_std/String.hx](std/php/_std/String.hx)
- [std/php/_std/StringTools.hx](std/php/_std/StringTools.hx)
- [std/php/_std/Type.hx](std/php/_std/Type.hx)
- [std/php/_std/haxe/xml/Parser.hx](std/php/_std/haxe/xml/Parser.hx)
- [std/python/Bytearray.hx](std/python/Bytearray.hx)
- [std/python/Bytes.hx](std/python/Bytes.hx)
- [tests/unit/src/unit/TestXML.hx](tests/unit/src/unit/TestXML.hx)
- [tests/unit/src/unit/issues/Issue11883.hx](tests/unit/src/unit/issues/Issue11883.hx)
- [tests/unit/src/unit/issues/Issue2633.hx](tests/unit/src/unit/issues/Issue2633.hx)

</details>



The Runtime Libraries in Haxe provide target-specific implementations of core language features and standard library functionality. They ensure that Haxe code works consistently across different target platforms by bridging the gap between Haxe's abstractions and each target platform's native capabilities. This page documents the architecture and implementation details of these runtime libraries.

For information about the macro system that runs at compile-time, see [Macro System](#5).

## Architecture Overview

Runtime libraries are organized by target platform, with each target having its own implementation of standard types and functions. The libraries consist of platform-specific implementations of basic types (like `String`, `Array`), reflection capabilities, and other core functionality.

The compiler uses a directory structure where `_std` directories contain target-specific overrides of the standard library. For example, the JavaScript implementation of `Type` is found in `std/js/_std/Type.hx`, while the generic interface is in `std/Type.hx`.

### Bridging Haxe to Target Runtimes

The following diagram illustrates how Haxe-specific runtime concepts (like `Boot` classes) map to target-specific implementations.

**Runtime Implementation Mapping**
```mermaid
graph TD
    subgraph "Haxe Core API"
        StdAPI["Std.hx"]
        TypeAPI["Type.hx"]
        ReflectAPI["Reflect.hx"]
        StringToolsAPI["StringTools.hx"]
    end
    
    subgraph "JavaScript Runtime (std/js/_std/)"
        JSBoot["js.Boot"]
        JSStd["Std.hx (JS)"]
        JSType["Type.hx (JS)"]
        JSReflect["Reflect.hx (JS)"]
        
        JSStd -- "calls" --> JSBoot
        JSType -- "calls" --> JSBoot
    end

    subgraph "PHP Runtime (std/php/)"
        PHPBoot["php.Boot"]
        PHPStd["Std.hx (PHP)"]
        PHPType["Type.hx (PHP)"]
        PHPReflect["Reflect.hx (PHP)"]
        
        PHPStd -- "uses" --> PHPBoot
        PHPType -- "uses" --> PHPBoot
    end

    StdAPI -.-> JSStd
    StdAPI -.-> PHPStd
    TypeAPI -.-> JSType
    TypeAPI -.-> PHPType
    StringToolsAPI -- "target-specific #if" --> JSStd
```
Sources: [std/js/_std/Std.hx:27-91](), [std/js/_std/Type.hx:35-230](), [std/php/Boot.hx:36-220](), [std/Type.hx:32-212](), [std/StringTools.hx:42-68]()

## Core Runtime Systems

### The Boot Process
Every Haxe target includes a "Boot" class (e.g., `js.Boot`, `php.Boot`, `flash.Boot`) responsible for initializing the runtime environment. This includes setting up error handlers, registering classes for reflection, and defining internal helper functions for type checking.

*   **PHP Boot**: Manages class `aliases`, `metadata` storage, and `getter`/`setter` registration for reflection [std/php/Boot.hx:36-54]().
*   **JS Boot**: Handles inheritance loops via `__interfLoop`, type checking via `__instanceof`, and string recursion for `Std.string` via `__string_rec` [std/js/Boot.hx:28-210]().
*   **Flash Boot**: Manages the stage initialization and trace output to the screen via `__trace` [std/flash/Boot.hx:47-169]().

### Reflection and Type Information
The reflection system provides runtime access to type information. While `Reflect` handles dynamic field access and method calls, `Type` manages class and enum relationships. Target-specific implementations often call into the `Boot` class, such as `js.Boot.__instanceof` [std/js/_std/Std.hx:34-34]().

For details, see [Type Reflection](#7.1).

### I/O and Networking
Haxe provides a cross-platform API for file system access and stream communication. The `haxe.io.Bytes` class is a fundamental building block for data manipulation, providing methods like `blit`, `sub`, and `compare` with per-target optimizations [std/haxe/io/Bytes.hx:83-215](). Cross-platform reading is handled by `haxe.io.Input` [std/haxe/io/Input.hx:34-55]().

For details, see [I/O and Networking](#7.3).

### Collections and Data Structures
Standard collections like `Array` and `Map` are optimized for each target. The runtime also provides advanced string manipulation via `StringTools`, which uses conditional compilation to invoke native platform functions like `encodeURIComponent` on JS or `java.net.URLEncoder` on Java [std/StringTools.hx:42-68]().

For details, see [Collections and Data Structures](#7.4).

## Target-Specific Implementations

### JavaScript Runtime
The JavaScript runtime leverages native JS features. For example, `Type.createEmptyInstance` uses `js.lib.Object.create` [std/js/_std/Type.hx:96-98](), and `Reflect.hasField` uses `hasOwnProperty` [std/js/_std/Reflect.hx:24-26](). The `genjs.ml` generator produces code that reserves keywords like `Infinity` or `console` to ensure clean output [src/generators/genjs.ml:87-96]().

### PHP Runtime
The PHP runtime utilizes native associative arrays (`NativeAssocArray`). The `php.Boot` class maintains a global list of registered Haxe classes in `aliases` to facilitate `Type.resolveClass` [std/php/Boot.hx:38-41](). It also provides a custom error handler that translates PHP warnings into Haxe exceptions [std/php/Boot.hx:63-75]().

### Flash/ActionScript Runtime
The Flash runtime provides integration with the AVM2. It includes specialized handling for enums via `enum_to_string` [std/flash/Boot.hx:85-98]() and manages high-level functionality like `fromCodePoint` for Unicode support [std/flash/Boot.hx:221-228]().

## Serialization System
Haxe includes a built-in serialization format that can preserve complex object graphs across different runtimes.

**Serialization and Data Flow**
```mermaid
graph LR
    subgraph "Data Structures"
        Bytes["haxe.io.Bytes"]
        Input["haxe.io.Input"]
    end

    subgraph "Serialization Logic"
        S["haxe.Serializer"]
        U["haxe.Unserializer"]
    end

    Bytes -- "read by" --> Input
    Input -- "provides data to" --> U
    S -- "outputs to" --> Bytes
```
Sources: [std/haxe/io/Bytes.hx:28-39](), [std/haxe/io/Input.hx:64-85](), [std/haxe/io/BytesInput.hx:1-20]()

The `Bytes` class provides the underlying buffer `b` (of type `BytesData`) used by I/O operations [std/haxe/io/Bytes.hx:31-31](). `Input` provides the high-level API to read various types like `readInt32` or `readFloat` from these buffers [std/haxe/io/Input.hx:199-212]().

---

## Child Pages
- [Type Reflection](#7.1) — Runtime type reflection, `Type` and `Reflect` APIs.
- [Platform-specific Libraries](#7.2) — Target overrides and `Boot` class details.
- [I/O and Networking](#7.3) — File system, Sockets, and `haxe.io` streams.
- [Collections and Data Structures](#7.4) — `Array`, `Map`, and `haxe.ds` implementations.

Sources:
- [std/php/Boot.hx:36-220]()
- [std/js/Boot.hx:28-210]()
- [std/js/_std/Type.hx:35-230]()
- [std/js/_std/Std.hx:27-91]()
- [std/flash/Boot.hx:47-260]()
- [std/Type.hx:32-212]()
- [std/Reflect.hx:29-201]()
- [std/StringTools.hx:38-232]()
- [std/haxe/io/Bytes.hx:28-215]()
- [std/haxe/io/Input.hx:34-263]()
- [src/generators/genjs.ml:27-112]()

---

# Page: Type Reflection

# Type Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/numeric.ml](src/core/numeric.ml)
- [src/generators/genjs.ml](src/generators/genjs.ml)
- [std/Class.hx](std/Class.hx)
- [std/Enum.hx](std/Enum.hx)
- [std/EnumValue.hx](std/EnumValue.hx)
- [std/IntIterator.hx](std/IntIterator.hx)
- [std/Reflect.hx](std/Reflect.hx)
- [std/Std.hx](std/Std.hx)
- [std/StdTypes.hx](std/StdTypes.hx)
- [std/Type.hx](std/Type.hx)
- [std/cpp/EnumBase.hx](std/cpp/EnumBase.hx)
- [std/cpp/_std/Reflect.hx](std/cpp/_std/Reflect.hx)
- [std/cpp/_std/Std.hx](std/cpp/_std/Std.hx)
- [std/cpp/_std/Type.hx](std/cpp/_std/Type.hx)
- [std/flash/Boot.hx](std/flash/Boot.hx)
- [std/flash/Lib.hx](std/flash/Lib.hx)
- [std/flash/_std/Reflect.hx](std/flash/_std/Reflect.hx)
- [std/flash/_std/Std.hx](std/flash/_std/Std.hx)
- [std/flash/_std/Type.hx](std/flash/_std/Type.hx)
- [std/haxe/rtti/CType.hx](std/haxe/rtti/CType.hx)
- [std/haxe/rtti/Meta.hx](std/haxe/rtti/Meta.hx)
- [std/haxe/rtti/Rtti.hx](std/haxe/rtti/Rtti.hx)
- [std/haxe/rtti/XmlParser.hx](std/haxe/rtti/XmlParser.hx)
- [std/js/Boot.hx](std/js/Boot.hx)
- [std/js/_std/Reflect.hx](std/js/_std/Reflect.hx)
- [std/js/_std/Std.hx](std/js/_std/Std.hx)
- [std/js/_std/Type.hx](std/js/_std/Type.hx)
- [std/jvm/_std/Std.hx](std/jvm/_std/Std.hx)
- [std/neko/Boot.hx](std/neko/Boot.hx)
- [std/neko/_std/Reflect.hx](std/neko/_std/Reflect.hx)
- [std/neko/_std/Std.hx](std/neko/_std/Std.hx)
- [std/neko/_std/Type.hx](std/neko/_std/Type.hx)
- [std/php/Boot.hx](std/php/Boot.hx)
- [std/php/_std/Reflect.hx](std/php/_std/Reflect.hx)
- [std/php/_std/Std.hx](std/php/_std/Std.hx)
- [std/php/_std/Type.hx](std/php/_std/Type.hx)
- [tests/unit/src/unit/issues/Issue2042.hx](tests/unit/src/unit/issues/Issue2042.hx)
- [tests/unit/src/unit/issues/Issue3725.hx](tests/unit/src/unit/issues/Issue3725.hx)
- [tests/unit/src/unit/issues/Issue5389.hx](tests/unit/src/unit/issues/Issue5389.hx)
- [tests/unit/src/unit/issues/Issue5757.hx](tests/unit/src/unit/issues/Issue5757.hx)

</details>



Type reflection in Haxe provides runtime inspection capabilities for examining types, creating instances dynamically, and performing operations based on type information. This system allows Haxe to bridge the gap between its static type system and the dynamic nature of many of its target platforms.

## Overview

The Haxe type reflection system consists of two main APIs defined in the standard library:
- **The `Type` class**: Provides methods for inspecting and working with types (Classes, Enums, and primitives).
- **The `Reflect` class**: Provides methods for working with object fields, properties, and method calls in an untyped manner.

These APIs are implemented via `@:coreApi` classes, meaning their interface is defined in the top-level `std/` directory while their implementations reside in target-specific `_std/` directories.

```mermaid
graph TD
    subgraph "Standard Reflection API"
        T["Type (std/Type.hx)"]
        R["Reflect (std/Reflect.hx)"]
        S["Std (std/Std.hx)"]
    end
    
    subgraph "Target Implementations (_std/)"
        JS_T["js/_std/Type.hx"]
        PHP_T["php/_std/Type.hx"]
        JS_R["js/_std/Reflect.hx"]
        PHP_R["php/_std/Reflect.hx"]
        JS_S["js/_std/Std.hx"]
        PHP_S["php/_std/Std.hx"]
    end

    T --> JS_T & PHP_T
    R --> JS_R & PHP_R
    S --> JS_S & PHP_S
```

Sources: [std/Type.hx:32-32](), [std/Reflect.hx:29-29](), [std/Std.hx:29-29]()

## ValueType Enum

The `ValueType` enum defines the possible runtime types a value can represent. It is the return type of `Type.typeof(v)`.

```mermaid
classDiagram
    class ValueType {
        <<enum>>
        TNull
        TInt
        TInt64
        TFloat
        TBool
        TObject
        TFunction
        TClass(c: Class~Dynamic~)
        TEnum(e: Enum~Dynamic~)
        TUnknown
    }
```

Sources: [std/js/_std/Type.hx:22-33](), [std/Type.hx:234-263]()

## Runtime Type Information (RTTI)

While `Type` and `Reflect` handle basic structural reflection, Haxe can generate comprehensive XML-based metadata for classes using the `@:rtti` metadata. This information is stored in a static string field named `__rtti` [std/haxe/rtti/XmlParser.hx:30-30]().

The `haxe.rtti` package provides tools to parse this data:
- **`haxe.rtti.XmlParser`**: Processes the `__rtti` XML string into a structured `TypeRoot` [std/haxe/rtti/XmlParser.hx:34-35]().
- **`haxe.rtti.Rtti`**: A helper class to simplify RTTI retrieval.

### RTTI Data Flow

```mermaid
graph LR
    subgraph "Compile Time"
        SRC["Haxe Source + @:rtti"] -- "Compiler" --> XML["XML Type Description"]
    end
    
    subgraph "Runtime"
        CLASS["Class Instance"] -- "get __rtti field" --> XML_STR["XML String"]
        XML_STR -- "Xml.parse" --> XML_OBJ["Xml Object"]
        XML_OBJ -- "XmlParser.process" --> TREE["TypeTree (CType.hx)"]
    end
```

Sources: [std/haxe/rtti/XmlParser.hx:90-93](), [std/haxe/rtti/CType.hx:1-50]()

## Target-Specific Implementations

Reflection implementation varies significantly depending on the target's native capabilities.

### JavaScript (js.Boot)
The JS target relies on `js.Boot` to handle type checking and identification.
- **Class Identification**: Haxe classes in JS are assigned a `__name__` property [std/js/_std/Type.hx:56-56]().
- **Instance Checking**: `Std.isOfType` maps to `js.Boot.__instanceof` [std/js/_std/Std.hx:33-35](), which traverses the `__interfaces__` and `__super__` chains [std/js/Boot.hx:146-163]().
- **Field Access**: `Reflect.field` uses standard JS bracket notation `o[field]` [std/js/_std/Reflect.hx:29-34]().
- **Feature Optimization**: The compiler uses `__define_feature__` and `__feature__` to tree-shake reflection code if not used [std/js/_std/Std.hx:72-89]().

### PHP (php.Boot)
The PHP target uses a sophisticated aliasing system to map Haxe class names to PHP's namespaced classes.
- **Aliases**: `php.Boot` maintains a `NativeAssocArray` of `aliases` [std/php/Boot.hx:38-38]().
- **Property Accessors**: PHP reflection tracks getters and setters to support Haxe's property syntax via `Reflect.getProperty` [std/php/_std/Reflect.hx:87-100]().
- **Closures**: Method reflection often requires creating closures via `Boot.getInstanceClosure` or `Boot.getStaticClosure` [std/php/_std/Reflect.hx:64-76]().
- **Metadata**: PHP target stores metadata in `php.Boot.meta` [std/php/Boot.hx:50-50]().

## Core API Comparison

| Feature | `Type` Class | `Reflect` Class |
| :--- | :--- | :--- |
| **Focus** | High-level types (Class, Enum) | Dynamic values and structures |
| **Instantiation** | `createInstance`, `createEmptyInstance` | N/A |
| **Field Access** | `getInstanceFields`, `getClassFields` | `field`, `setField`, `fields` |
| **Logic** | `resolveClass`, `typeof`, `enumEq` | `callMethod`, `compare`, `isFunction` |

Sources: [std/Type.hx:40-232](), [std/Reflect.hx:38-200]()

## Implementation of Type Checking

The `Std.isOfType(v, t)` method is the primary entry point for runtime type validation.

```mermaid
sequenceDiagram
    participant User
    participant Std as "Std::isOfType"
    participant Boot as "js::Boot::__instanceof"
    
    User->>Std: isOfType(myInstance, MyClass)
    Std->>Boot: __instanceof(v, t)
    Note over Boot: Check for primitives (Int, Float, etc.)
    alt is Class/Interface
        Boot->>Boot: Check __name__ / __interfaces__
    else is Enum
        Boot->>Boot: Check __ename__ / __enum__
    end
    Boot-->>User: Boolean Result
```

Sources: [std/js/_std/Std.hx:33-35](), [std/js/Boot.hx:165-207](), [std/php/_std/Std.hx:33-35]()

## Field and Property Reflection

`Reflect` distinguishes between raw fields and Haxe properties (which have `get`/`set` accessors).

- **`Reflect.field(o, "name")`**: Accesses the underlying data field directly, ignoring accessors [std/Reflect.hx:51-51]().
- **`Reflect.getProperty(o, "name")`**: Checks for the existence of `get_name()` or similar metadata-driven accessors before falling back to the field [std/js/_std/Reflect.hx:40-44](), [std/php/_std/Reflect.hx:87-100]().

Sources: [std/Reflect.hx:41-72](), [std/js/_std/Reflect.hx:29-52](), [std/php/_std/Reflect.hx:49-110]()

---

# Page: Platform-specific Libraries

# Platform-specific Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/Array.hx](std/Array.hx)
- [std/Sys.hx](std/Sys.hx)
- [std/cpp/_std/Date.hx](std/cpp/_std/Date.hx)
- [std/cpp/_std/EReg.hx](std/cpp/_std/EReg.hx)
- [std/cpp/_std/Sys.hx](std/cpp/_std/Sys.hx)
- [std/flash/_std/EReg.hx](std/flash/_std/EReg.hx)
- [std/hl/Boot.hx](std/hl/Boot.hx)
- [std/hl/_std/Date.hx](std/hl/_std/Date.hx)
- [std/hl/_std/EReg.hx](std/hl/_std/EReg.hx)
- [std/hl/_std/StringBuf.hx](std/hl/_std/StringBuf.hx)
- [std/hl/_std/Sys.hx](std/hl/_std/Sys.hx)
- [std/hl/_std/haxe/ds/IntMap.hx](std/hl/_std/haxe/ds/IntMap.hx)
- [std/hl/_std/haxe/ds/ObjectMap.hx](std/hl/_std/haxe/ds/ObjectMap.hx)
- [std/hl/_std/haxe/ds/StringMap.hx](std/hl/_std/haxe/ds/StringMap.hx)
- [std/js/_std/Array.hx](std/js/_std/Array.hx)
- [std/js/_std/Date.hx](std/js/_std/Date.hx)
- [std/js/_std/EReg.hx](std/js/_std/EReg.hx)
- [std/js/_std/HxOverrides.hx](std/js/_std/HxOverrides.hx)
- [std/js/_std/String.hx](std/js/_std/String.hx)
- [std/lua/_std/Array.hx](std/lua/_std/Array.hx)
- [std/neko/_std/Array.hx](std/neko/_std/Array.hx)
- [std/neko/_std/EReg.hx](std/neko/_std/EReg.hx)
- [std/neko/_std/Sys.hx](std/neko/_std/Sys.hx)
- [std/php/_std/Array.hx](std/php/_std/Array.hx)
- [std/php/_std/EReg.hx](std/php/_std/EReg.hx)
- [std/php/_std/Sys.hx](std/php/_std/Sys.hx)
- [std/python/Boot.hx](std/python/Boot.hx)
- [std/python/Syntax.hx](std/python/Syntax.hx)
- [std/python/_std/Array.hx](std/python/_std/Array.hx)
- [std/python/_std/Math.hx](std/python/_std/Math.hx)
- [std/python/_std/Reflect.hx](std/python/_std/Reflect.hx)
- [std/python/_std/Std.hx](std/python/_std/Std.hx)
- [std/python/_std/String.hx](std/python/_std/String.hx)
- [std/python/_std/Type.hx](std/python/_std/Type.hx)
- [std/python/_std/haxe/ds/IntMap.hx](std/python/_std/haxe/ds/IntMap.hx)
- [std/python/_std/haxe/ds/ObjectMap.hx](std/python/_std/haxe/ds/ObjectMap.hx)
- [std/python/_std/haxe/ds/StringMap.hx](std/python/_std/haxe/ds/StringMap.hx)
- [std/python/internal/AnonObject.hx](std/python/internal/AnonObject.hx)
- [std/python/internal/ArrayImpl.hx](std/python/internal/ArrayImpl.hx)
- [std/python/internal/HxOverrides.hx](std/python/internal/HxOverrides.hx)
- [std/python/internal/Internal.hx](std/python/internal/Internal.hx)
- [std/python/internal/StringImpl.hx](std/python/internal/StringImpl.hx)
- [std/python/lib/Math.hx](std/python/lib/Math.hx)
- [tests/unit/src/unit/TestBasetypes.hx](tests/unit/src/unit/TestBasetypes.hx)
- [tests/unit/src/unit/issues/Issue7247.hx](tests/unit/src/unit/issues/Issue7247.hx)
- [tests/unit/src/unit/issues/Issue8845.hx](tests/unit/src/unit/issues/Issue8845.hx)

</details>



This document details how the Haxe standard library provides platform-specific implementations for different target platforms. Haxe's cross-platform capability is built on its ability to adapt core library functionality to match the characteristics and requirements of each target platform while maintaining a consistent API via the `@:coreApi` mechanism.

## Overview of Platform-specific Library Structure

The Haxe standard library uses a specific directory convention to manage target-specific code. While common logic resides in the root of `std/`, target-specific overrides are located in `_std/` subdirectories within each target's folder (e.g., `std/python/_std/`).

```mermaid
flowchart TD
    StdLib["std/ Standard Library"] --> CoreAPI["Core API Definitions (e.g. Array.hx)"]
    StdLib --> PythonDir["python/"]
    StdLib --> PHPDir["php/"]
    StdLib --> JSDir["js/"]

    PythonDir --> PyStd["_std/ (Overrides)"]
    PythonDir --> PyInternal["internal/ (Helper Classes)"]
    PythonDir --> PyBoot["Boot.hx (Initialization)"]

    PHPDir --> PHPStd["_std/ (Overrides)"]
    PHPDir --> PHPBoot["Boot.hx (Runtime Support)"]

    JSDir --> JSStd["_std/ (Overrides)"]
    
    PyStd --> PyString["String.hx"]
    PHPStd --> PHPArray["Array.hx"]
    JSStd --> JSHxOverrides["HxOverrides.hx"]
```

Sources: [std/python/Boot.hx:23-35](), [std/Array.hx:33-37](), [std/python/internal/HxOverrides.hx:23-32]()

## Core API Implementation via _std

The `@:coreApi` metadata identifies classes that must have a platform-specific implementation matching the standard library's interface exactly. The compiler prioritizes files in the target's `_std` directory during the lookup process.

### Implementation Mapping: Natural Language to Code Entities

The following diagram maps high-level Haxe types to their specific implementation entities in the PHP and Python targets.

```mermaid
graph LR
    subgraph "Haxe Standard API"
        H_Array["Array"]
        H_Std["Std"]
        H_EReg["EReg"]
    end

    subgraph "PHP Implementation (std/php/)"
        PHP_A["_std/Array.hx: NativeIndexedArray"]
        PHP_S["_std/Std.hx"]
        PHP_E["_std/EReg.hx: preg_match"]
    end

    subgraph "Python Implementation (std/python/)"
        PY_A["_std/Array.hx"]
        PY_AI["internal/ArrayImpl.hx: _get"]
        PY_B["Boot.hx: toString"]
        PY_S["_std/Std.hx: isOfType"]
    end

    H_Array --> PHP_A
    H_Array --> PY_A
    PY_A --> PY_AI
    H_Std --> PHP_S
    H_Std --> PY_S
    H_Std --> PY_B
    H_EReg --> PHP_E
```

Sources: [std/php/_std/Array.hx:31-35](), [std/php/_std/EReg.hx:44-54](), [std/python/internal/ArrayImpl.hx:170-173](), [std/python/_std/Std.hx:60-118](), [std/python/Boot.hx:82-84]()

## Boot Classes and Runtime Initialization

Each target platform includes a `Boot` class (and often an `internal` package) to handle low-level operations that the target language does not support natively in the way Haxe expects.

### Python Boot and Overrides
Python's implementation is heavily reliant on `python.Boot` and `python.internal.HxOverrides`. These classes resolve conflicts between Haxe semantics and Python's native behavior.

- **Keyword Handling**: Python keywords like `and`, `elif`, or `yield` are managed via a `Set` in `Boot` [std/python/Boot.hx:38-41]().
- **Dynamic Operations**: `HxOverrides` provides static methods for operations that might be performed on `Dynamic` values, such as `iterator`, `shift`, or `pop`, checking if the object is a Haxe `Array` first [std/python/internal/HxOverrides.hx:35-80]().
- **Stringification**: `Boot.toString1` handles the recursive conversion of Haxe types (including Enums and Anonymous Objects) to strings [std/python/Boot.hx:86-136]().
- **Array Emulation**: Python's native lists are used, but `ArrayImpl` provides Haxe-specific behavior for methods like `push`, `pop`, and `splice` [std/python/internal/ArrayImpl.hx:90-147]().

### JavaScript Overrides
JavaScript uses `HxOverrides` to handle platform inconsistencies, particularly for Dates and Array search.

- **Date Parsing**: `HxOverrides.strDate` implements custom logic to handle various date string formats (8, 10, or 19 characters) [std/js/_std/HxOverrides.hx:34-55]().
- **Strict Equality**: `HxOverrides.indexOf` and `lastIndexOf` use `js.Syntax.strictEq` to ensure correct object comparison in arrays [std/js/_std/HxOverrides.hx:82-110]().

## Platform-Specific Externs and Libraries

Target-specific folders also contain extern definitions for native libraries, allowing Haxe to access platform features directly.

### PHP Native Integration
The PHP target maps Haxe `Array` to a wrapper around `NativeIndexedArray`, utilizing PHP global functions for performance.

- **Array Operations**: Haxe `Array.concat` uses `Global.array_merge`, and `Array.join` uses `Global.implode` [std/php/_std/Array.hx:41-43](), [std/php/_std/Array.hx:103-105]().
- **Regular Expressions**: `EReg` on PHP is a wrapper around `preg_match` and `preg_replace`, handling Haxe's specific escape sequences like `$$` [std/php/_std/EReg.hx:48-54](), [std/php/_std/EReg.hx:141-153]().

### Python Syntax and Builtins
Python uses a specialized `Syntax` class to emit raw Python code and access builtins.

- **Raw Code**: `Syntax.code` allows embedding Python snippets, used extensively in `HxOverrides` for bitwise operations like unsigned right shift [std/python/Syntax.hx:56](), [std/python/internal/HxOverrides.hx:147-149]().
- **Builtins**: The `UBuiltins` class (internal) provides typed access to Python's `len()`, `list()`, `getattr()`, etc [std/python/internal/ArrayImpl.hx:30-40]().

## Data Flow: Array Access Implementation

The following diagram illustrates how an array access `arr[i]` flows through platform-specific overrides in Python to ensure Haxe-compliant behavior (e.g., returning `null` instead of throwing an index out of bounds error).

```mermaid
sequenceDiagram
    participant C as Compiler Generated Code
    participant H as HxOverrides.arrayGet
    participant B as Boot.isArray
    participant A as ArrayImpl._get
    participant P as Python Native List

    C->>H: arrayGet(arr, i)
    H->>B: isArray(arr)
    B-->>H: true
    H->>A: _get(arr, i)
    A->>P: len(arr)
    P-->>A: length
    alt i within bounds
        A->>P: arr[i]
        P-->>A: value
    else out of bounds
        A-->>H: null
    end
    H-->>C: value or null
```

Sources: [std/python/internal/HxOverrides.hx:184-190](), [std/python/internal/ArrayImpl.hx:170-172](), [std/python/Boot.hx:51-63]()

## Summary of Key Platform Files

| Target | Boot/Initialization | Core Overrides | Key Internal Helpers |
| :--- | :--- | :--- | :--- |
| **Python** | `python.Boot` | `std/python/_std/` | `HxOverrides`, `ArrayImpl`, `StringImpl` |
| **PHP** | `php.Boot` | `std/php/_std/` | `Global`, `Syntax` |
| **JavaScript**| `js.Boot` | `std/js/_std/` | `HxOverrides` |
| **Lua** | `lua.Boot` | `std/lua/_std/` | `Table` |

Sources: [std/python/Boot.hx](), [std/php/_std/Array.hx](), [std/js/_std/HxOverrides.hx](), [std/python/internal/ArrayImpl.hx]()

---

# Page: I/O and Networking

# I/O and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/cpp/_std/sys/FileSystem.hx](std/cpp/_std/sys/FileSystem.hx)
- [std/cpp/_std/sys/io/Process.hx](std/cpp/_std/sys/io/Process.hx)
- [std/cpp/_std/sys/net/Socket.hx](std/cpp/_std/sys/net/Socket.hx)
- [std/cpp/_std/sys/net/UdpSocket.hx](std/cpp/_std/sys/net/UdpSocket.hx)
- [std/cpp/_std/sys/ssl/Digest.hx](std/cpp/_std/sys/ssl/Digest.hx)
- [std/cpp/_std/sys/ssl/Key.hx](std/cpp/_std/sys/ssl/Key.hx)
- [std/cpp/_std/sys/ssl/Socket.hx](std/cpp/_std/sys/ssl/Socket.hx)
- [std/cpp/net/Poll.hx](std/cpp/net/Poll.hx)
- [std/eval/_std/sys/FileSystem.hx](std/eval/_std/sys/FileSystem.hx)
- [std/flash/_std/haxe/Http.hx](std/flash/_std/haxe/Http.hx)
- [std/haxe/Http.hx](std/haxe/Http.hx)
- [std/haxe/http/HttpBase.hx](std/haxe/http/HttpBase.hx)
- [std/haxe/http/HttpJs.hx](std/haxe/http/HttpJs.hx)
- [std/haxe/http/HttpNodeJs.hx](std/haxe/http/HttpNodeJs.hx)
- [std/haxe/io/Bytes.hx](std/haxe/io/Bytes.hx)
- [std/haxe/io/BytesBuffer.hx](std/haxe/io/BytesBuffer.hx)
- [std/haxe/io/BytesData.hx](std/haxe/io/BytesData.hx)
- [std/haxe/io/BytesInput.hx](std/haxe/io/BytesInput.hx)
- [std/haxe/io/BytesOutput.hx](std/haxe/io/BytesOutput.hx)
- [std/haxe/io/Input.hx](std/haxe/io/Input.hx)
- [std/haxe/io/Output.hx](std/haxe/io/Output.hx)
- [std/haxe/io/Path.hx](std/haxe/io/Path.hx)
- [std/hl/_std/sys/io/Process.hx](std/hl/_std/sys/io/Process.hx)
- [std/hl/_std/sys/net/UdpSocket.hx](std/hl/_std/sys/net/UdpSocket.hx)
- [std/js/Browser.hx](std/js/Browser.hx)
- [std/js/Cookie.hx](std/js/Cookie.hx)
- [std/js/Lib.hx](std/js/Lib.hx)
- [std/lua/_std/sys/io/Process.hx](std/lua/_std/sys/io/Process.hx)
- [std/lua/lib/luv/Stream.hx](std/lua/lib/luv/Stream.hx)
- [std/neko/_std/sys/FileSystem.hx](std/neko/_std/sys/FileSystem.hx)
- [std/neko/_std/sys/io/Process.hx](std/neko/_std/sys/io/Process.hx)
- [std/neko/_std/sys/net/Socket.hx](std/neko/_std/sys/net/Socket.hx)
- [std/neko/_std/sys/net/UdpSocket.hx](std/neko/_std/sys/net/UdpSocket.hx)
- [std/neko/vm/Loader.hx](std/neko/vm/Loader.hx)
- [std/neko/vm/Module.hx](std/neko/vm/Module.hx)
- [std/neko/vm/Thread.hx](std/neko/vm/Thread.hx)
- [std/php/_std/sys/FileSystem.hx](std/php/_std/sys/FileSystem.hx)
- [std/php/_std/sys/io/Process.hx](std/php/_std/sys/io/Process.hx)
- [std/python/Bytearray.hx](std/python/Bytearray.hx)
- [std/python/Bytes.hx](std/python/Bytes.hx)
- [std/python/_std/sys/FileSystem.hx](std/python/_std/sys/FileSystem.hx)
- [std/python/_std/sys/io/Process.hx](std/python/_std/sys/io/Process.hx)
- [std/sys/FileSystem.hx](std/sys/FileSystem.hx)
- [std/sys/Http.hx](std/sys/Http.hx)
- [std/sys/io/File.hx](std/sys/io/File.hx)
- [std/sys/io/Process.hx](std/sys/io/Process.hx)
- [std/sys/net/Address.hx](std/sys/net/Address.hx)
- [std/sys/net/UdpSocket.hx](std/sys/net/UdpSocket.hx)
- [tests/sys/src/TestFileSystem.hx](tests/sys/src/TestFileSystem.hx)
- [tests/sys/src/io/TestFile.hx](tests/sys/src/io/TestFile.hx)
- [tests/sys/src/io/TestFileInput.hx](tests/sys/src/io/TestFileInput.hx)
- [tests/unit/compile-js.hxml](tests/unit/compile-js.hxml)
- [tests/unit/src/unit/TestHttps.hx](tests/unit/src/unit/TestHttps.hx)
- [tests/unit/src/unit/issues/Issue5742.hx](tests/unit/src/unit/issues/Issue5742.hx)
- [tests/unit/src/unit/issues/Issue6606.hx](tests/unit/src/unit/issues/Issue6606.hx)
- [tests/unit/src/unit/issues/Issue9757.hx](tests/unit/src/unit/issues/Issue9757.hx)

</details>



This page describes the Haxe standard library's cross-platform approach to Input/Output (I/O) and networking. Haxe provides a unified API for handling raw data, file systems, and network communication, while allowing target-specific optimizations in the background.

## Core Data Representation: `haxe.io.Bytes`

The foundation of all I/O in Haxe is the `haxe.io.Bytes` class. It represents a fixed-length sequence of bytes.

### Implementation and Data Flow
`haxe.io.Bytes` acts as a wrapper around a platform-specific type known as `BytesData` [std/haxe/io/Bytes.hx:31]().
*   **Neko**: Uses a native string type via `$sget` and `$sset` [std/haxe/io/Bytes.hx:45-63]().
*   **Flash**: Uses `flash.utils.ByteArray` [std/haxe/io/Bytes.hx:151-153]().
*   **Java**: Uses a native `byte[]` array via `java.lang.System.arraycopy` [std/haxe/io/Bytes.hx:98](), [std/haxe/io/Bytes.hx:155-157]().
*   **Python**: Uses `python.Syntax` to access native byte structures [std/haxe/io/Bytes.hx:51-52](), [std/haxe/io/Bytes.hx:100]().
*   **JavaScript**: Uses `ArrayBuffer` via `js.lib.Uint8Array` [std/haxe/io/BytesBuffer.hx:207]().

Key methods include `get(pos)` and `set(pos, v)` for byte-level access [std/haxe/io/Bytes.hx:44-73](), and `blit` for efficient memory copying between instances [std/haxe/io/Bytes.hx:83-115]().

### Bytes Management Entities
The following diagram shows the relationship between raw data containers and their management classes.

**Data Entity Space: Bytes Management**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["haxe.io.Bytes"] -- "wraps" --> B["haxe.io.BytesData"]
        C["haxe.io.BytesBuffer"] -- "produces" --> A
        D["haxe.io.BytesInput"] -- "reads from" --> A
        E["haxe.io.BytesOutput"] -- "writes to" --> C
    end

    subgraph "Target Specifics"
        B -- "js" --> F["js.lib.Uint8Array"]
        B -- "java" --> G["byte[]"]
        B -- "python" --> H["python.Bytearray"]
    end
```
Sources: [std/haxe/io/Bytes.hx:28-35](), [std/haxe/io/BytesBuffer.hx:27-40](), [std/haxe/io/BytesInput.hx:27-32](), [std/haxe/io/BytesBuffer.hx:193-213]()

## Stream-Based I/O: `Input` and `Output`

Haxe uses two abstract base classes to handle stream-based data: `haxe.io.Input` and `haxe.io.Output`.

### `haxe.io.Input`
An abstract reader that provides methods to read various data types.
*   **Primitive Reading**: `readByte()`, `readInt16()`, `readInt32()`, `readFloat()`, `readDouble()` [std/haxe/io/Input.hx:49-212]().
*   **String Reading**: `readLine()` (reads until CR/LF) and `readUntil(end)` [std/haxe/io/Input.hx:163-192]().
*   **Buffer Management**: `readAll(?bufsize)` reads the entire stream into a `Bytes` object [std/haxe/io/Input.hx:106-125]().
*   **Endianness**: Controlled via the `bigEndian` property [std/haxe/io/Input.hx:40]().

### `haxe.io.Output`
An abstract writer for sending data to a sink.
*   **Primitive Writing**: `writeByte(c)`, `writeInt32(x)`, `writeFloat(x)` [std/haxe/io/Output.hx:48-239]().
*   **Stream Copying**: `writeInput(i, ?bufsize)` allows piping an `Input` directly into an `Output` [std/haxe/io/Output.hx:256-275]().

Sources: [std/haxe/io/Input.hx:34](), [std/haxe/io/Output.hx:33]()

## File System Access

The `sys.FileSystem` class provides a cross-platform API for interacting with the local file system. This API is only available on targets with a `sys` implementation (C++, HashLink, Neko, Python, PHP, Java, etc.).

| Function | Description | Source |
| :--- | :--- | :--- |
| `exists(path)` | Returns true if the file or directory exists. | [std/cpp/_std/sys/FileSystem.hx:30-32]() |
| `stat(path)` | Returns information (size, mtime, etc.) about a file. | [std/cpp/_std/sys/FileSystem.hx:38-58]() |
| `fullPath(path)` | Returns the absolute path using native system calls. | [std/cpp/_std/sys/FileSystem.hx:60-62]() |
| `createDirectory(path)` | Recursively creates a directory path. | [std/cpp/_std/sys/FileSystem.hx:78-90]() |
| `deleteFile(path)` | Deletes a file from the system. | [std/cpp/_std/sys/FileSystem.hx:92-94]() |
| `readDirectory(path)` | Lists the contents of a directory. | [std/cpp/_std/sys/FileSystem.hx:100-102]() |

### Path Manipulation
`haxe.io.Path` provides non-sys utilities for parsing and joining paths, supporting both `/` and `\` separators [std/haxe/io/Path.hx:26-32](). Key functions include `Path.join()` [std/haxe/io/Path.hx:189-200]() and `Path.normalize()` which handles `..` and `.` segments [std/haxe/io/Path.hx:210-257]().

Sources: [std/sys/FileSystem.hx:1](), [std/cpp/_std/sys/FileSystem.hx:29](), [std/haxe/io/Path.hx:32]()

## Networking

Haxe networking is divided into low-level socket communication and high-level HTTP requests.

### Sockets and SSL
The `sys.net.Socket` class provides TCP socket capabilities [std/sys/Http.hx:29](). For secure communication, Haxe provides `sys.ssl.Socket`.
In `sys.Http`, the socket selection logic is handled based on the URL scheme:
*   If `https://` is detected, the compiler selects a target-specific SSL implementation:
    *   `php.net.SslSocket` for PHP [std/sys/Http.hx:105]().
    *   `jvm.net.SslSocket` for JVM [std/sys/Http.hx:107]().
    *   `python.net.SslSocket` for Python [std/sys/Http.hx:109]().
    *   `sys.ssl.Socket` for C++, HashLink, and Neko (with SSL libraries) [std/sys/Http.hx:111]().

### HTTP Requests
The `haxe.Http` class is a `typedef` that resolves to a platform-specific implementation:
*   **Sys targets**: `sys.Http` [std/haxe/Http.hx:26]().
*   **JavaScript (Browser)**: `haxe.http.HttpJs` (using `XMLHttpRequest`) [std/haxe/Http.hx:30](), [std/js/Browser.hx:121-129]().
*   **Node.js**: `haxe.http.HttpNodeJs` [std/haxe/Http.hx:28]().

**Networking Pipeline: HTTP Request Flow**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Http as "haxe.Http (sys.Http)"
    participant Socket as "sys.net.Socket"
    participant Output as "haxe.io.BytesOutput"

    User->>Http: new("http://example.com")
    User->>Http: request(post=true)
    Http->>Http: customRequest()
    Http->>Socket: new()
    Http->>Socket: connect(host, port)
    Http->>Output: writeString("POST / HTTP/1.1...")
    Http->>Socket: write(output.getBytes())
    Socket-->>Http: read response
    Http-->>User: success(responseBytes)
```
Sources: [std/sys/Http.hx:58-74](), [std/sys/Http.hx:92-122](), [std/haxe/Http.hx:23-33]()

## Process Handling
For targets that support system execution, `sys.io.Process` allows running external commands and communicating via pipes.
*   **Standard Streams**: Provides `stdout`, `stderr` (as `haxe.io.Input`) and `stdin` (as `haxe.io.Output`) [std/lua/_std/sys/io/Process.hx:64-66]().
*   **Lifecycle**: Managed via `exitCode()`, `close()`, and `kill()` [std/lua/_std/sys/io/Process.hx:125-142]().
*   **Implementation**: On Lua, it utilizes `luv` (libuv) for asynchronous process spawning and pipe management [std/lua/_std/sys/io/Process.hx:91-112]().

Sources: [std/lua/_std/sys/io/Process.hx:58-66](), [std/sys/io/Process.hx:1]()

---

# Page: Collections and Data Structures

# Collections and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [std/Lambda.hx](std/Lambda.hx)
- [std/Map.hx](std/Map.hx)
- [std/cpp/_std/haxe/Int64.hx](std/cpp/_std/haxe/Int64.hx)
- [std/cpp/_std/haxe/ds/IntMap.hx](std/cpp/_std/haxe/ds/IntMap.hx)
- [std/cpp/_std/haxe/ds/ObjectMap.hx](std/cpp/_std/haxe/ds/ObjectMap.hx)
- [std/cpp/_std/haxe/ds/StringMap.hx](std/cpp/_std/haxe/ds/StringMap.hx)
- [std/cpp/_std/haxe/ds/WeakMap.hx](std/cpp/_std/haxe/ds/WeakMap.hx)
- [std/eval/_std/haxe/Int64.hx](std/eval/_std/haxe/Int64.hx)
- [std/flash/_std/haxe/ds/IntMap.hx](std/flash/_std/haxe/ds/IntMap.hx)
- [std/flash/_std/haxe/ds/ObjectMap.hx](std/flash/_std/haxe/ds/ObjectMap.hx)
- [std/flash/_std/haxe/ds/StringMap.hx](std/flash/_std/haxe/ds/StringMap.hx)
- [std/flash/_std/haxe/ds/UnsafeStringMap.hx](std/flash/_std/haxe/ds/UnsafeStringMap.hx)
- [std/flash/_std/haxe/ds/WeakMap.hx](std/flash/_std/haxe/ds/WeakMap.hx)
- [std/haxe/Constraints.hx](std/haxe/Constraints.hx)
- [std/haxe/Int32.hx](std/haxe/Int32.hx)
- [std/haxe/Int64.hx](std/haxe/Int64.hx)
- [std/haxe/Int64Helper.hx](std/haxe/Int64Helper.hx)
- [std/haxe/ds/BalancedTree.hx](std/haxe/ds/BalancedTree.hx)
- [std/haxe/ds/HashMap.hx](std/haxe/ds/HashMap.hx)
- [std/haxe/ds/IntMap.hx](std/haxe/ds/IntMap.hx)
- [std/haxe/ds/ObjectMap.hx](std/haxe/ds/ObjectMap.hx)
- [std/haxe/ds/StringMap.hx](std/haxe/ds/StringMap.hx)
- [std/haxe/ds/Vector.hx](std/haxe/ds/Vector.hx)
- [std/haxe/ds/WeakMap.hx](std/haxe/ds/WeakMap.hx)
- [std/haxe/io/FPHelper.hx](std/haxe/io/FPHelper.hx)
- [std/haxe/iterators/HashMapKeyValueIterator.hx](std/haxe/iterators/HashMapKeyValueIterator.hx)
- [std/hl/NativeArray.hx](std/hl/NativeArray.hx)
- [std/hl/_std/haxe/Int64.hx](std/hl/_std/haxe/Int64.hx)
- [std/hl/_std/haxe/ds/Vector.hx](std/hl/_std/haxe/ds/Vector.hx)
- [std/hl/_std/haxe/io/Bytes.hx](std/hl/_std/haxe/io/Bytes.hx)
- [std/hl/_std/haxe/io/BytesBuffer.hx](std/hl/_std/haxe/io/BytesBuffer.hx)
- [std/hl/_std/haxe/io/FPHelper.hx](std/hl/_std/haxe/io/FPHelper.hx)
- [std/js/_std/haxe/ds/IntMap.hx](std/js/_std/haxe/ds/IntMap.hx)
- [std/js/_std/haxe/ds/ObjectMap.hx](std/js/_std/haxe/ds/ObjectMap.hx)
- [std/js/_std/haxe/ds/StringMap.hx](std/js/_std/haxe/ds/StringMap.hx)
- [std/jvm/_std/haxe/Int64.hx](std/jvm/_std/haxe/Int64.hx)
- [std/lua/_std/haxe/io/FPHelper.hx](std/lua/_std/haxe/io/FPHelper.hx)
- [std/neko/_std/haxe/ds/IntMap.hx](std/neko/_std/haxe/ds/IntMap.hx)
- [std/neko/_std/haxe/ds/ObjectMap.hx](std/neko/_std/haxe/ds/ObjectMap.hx)
- [std/neko/_std/haxe/ds/StringMap.hx](std/neko/_std/haxe/ds/StringMap.hx)
- [std/php/_std/haxe/ds/IntMap.hx](std/php/_std/haxe/ds/IntMap.hx)
- [std/php/_std/haxe/ds/ObjectMap.hx](std/php/_std/haxe/ds/ObjectMap.hx)
- [std/php/_std/haxe/ds/StringMap.hx](std/php/_std/haxe/ds/StringMap.hx)
- [std/php/_std/haxe/ds/Vector.hx](std/php/_std/haxe/ds/Vector.hx)
- [std/php/_std/haxe/io/FPHelper.hx](std/php/_std/haxe/io/FPHelper.hx)
- [std/python/_std/haxe/io/FPHelper.hx](std/python/_std/haxe/io/FPHelper.hx)
- [tests/unit/src/unit/TestHashMap.hx](tests/unit/src/unit/TestHashMap.hx)
- [tests/unit/src/unit/TestInt64.hx](tests/unit/src/unit/TestInt64.hx)
- [tests/unit/src/unit/issues/Issue11734.hx](tests/unit/src/unit/issues/Issue11734.hx)
- [tests/unit/src/unit/issues/Issue3090.hx](tests/unit/src/unit/issues/Issue3090.hx)
- [tests/unit/src/unit/issues/Issue3462.hx](tests/unit/src/unit/issues/Issue3462.hx)
- [tests/unit/src/unit/issues/Issue4130.hx](tests/unit/src/unit/issues/Issue4130.hx)
- [tests/unit/src/unit/issues/Issue4526.hx](tests/unit/src/unit/issues/Issue4526.hx)
- [tests/unit/src/unit/issues/Issue5493.hx](tests/unit/src/unit/issues/Issue5493.hx)

</details>



This page describes the standard collection types and data structures provided by the Haxe standard library. Haxe provides a unified API for common structures like `Array` and `Map`, while allowing for target-specific optimizations and specialized structures like `Vector` and `BalancedTree`.

## Array

`Array<T>` is the primary dynamic collection in Haxe. It is an ordered, indexable storage for values that can grow or shrink in size [std/Array.hx:24-33]().

### Implementation and Target Overrides
While the interface is unified in `std/Array.hx`, each target provides its own implementation in the `_std` directory to map Haxe array operations to native performance.

*   **JavaScript**: Implemented as a native JS Array. `HxOverrides.indexOf` and `HxOverrides.remove` are used to ensure Haxe-compliant behavior [std/js/_std/HxOverrides.hx:82-118]().
*   **PHP**: Uses `NativeIndexedArray<T>` internally, wrapping PHP's native array structures [std/php/_std/Array.hx:31-37]().
*   **Lua**: Implemented using Lua tables, with manual length management [std/lua/_std/Array.hx:26-30]().
*   **Neko**: Uses `neko.NativeArray<T>` and performs manual memory "growth" via `__grow` when pushing elements [std/neko/_std/Array.hx:26-33]().

### Core Array Operations
| Function | Description |
| --- | --- |
| `push(x)` | Adds an element to the end and returns the new length [std/Array.hx:86-94](). |
| `pop()` | Removes and returns the last element [std/Array.hx:74-84](). |
| `shift()` | Removes and returns the first element [std/Array.hx:105-116](). |
| `unshift(x)` | Adds an element to the beginning [std/Array.hx:187-194](). |
| `splice(pos, len)` | Removes `len` elements at `pos` and returns them [std/Array.hx:153-175](). |

**Sources:** [std/Array.hx](), [std/php/_std/Array.hx](), [std/lua/_std/Array.hx](), [std/neko/_std/Array.hx]()

## Map

`Map<K, V>` is a multi-type abstract that maps keys of type `K` to values of type `V` [std/Map.hx:22](). At compile-time, the Haxe compiler resolves `Map` to a specific implementation based on the type of the key `K`.

### Mapping Logic
The following specialized classes are used based on the key type:
1.  **StringMap**: Used when `K` is `String` [std/haxe/ds/StringMap.hx]().
2.  **IntMap**: Used when `K` is `Int` [std/haxe/ds/IntMap.hx]().
3.  **ObjectMap**: Used when `K` is an object type `{}` [std/haxe/ds/ObjectMap.hx]().
4.  **EnumValueMap**: Used when `K` is an `EnumValue`.

### Target-Specific Map Implementations
| Target | Implementation Detail |
| --- | --- |
| **C++** | Uses native hash functions like `__int_hash_set` and `__object_hash_set` for performance [std/cpp/_std/haxe/ds/IntMap.hx:26-38](), [std/cpp/_std/haxe/ds/ObjectMap.hx:26-39](). |
| **Flash** | Uses a hidden object `h` for standard keys and `rh` for "reserved" keys (e.g., keys that conflict with native prototype properties) [std/flash/_std/haxe/ds/StringMap.hx:26-33](). |
| **JS (ES6+)** | Leverages the native `js.lib.Map` [std/js/_std/haxe/ds/ObjectMap.hx:30-35](). |
| **JS (Legacy)** | Assigns a unique ID (`__id__`) to objects via `Lib.getNextHaxeUID()` to use as keys in a standard JS object [std/js/_std/haxe/ds/ObjectMap.hx:97-109](). |

**Sources:** [std/Map.hx](), [std/cpp/_std/haxe/ds/IntMap.hx](), [std/js/_std/haxe/ds/ObjectMap.hx](), [std/flash/_std/haxe/ds/StringMap.hx]()

## haxe.ds.Vector

`Vector<T>` represents a fixed-size data structure. It is often faster than `Array` because it does not require dynamic resizing logic [std/haxe/ds/Vector.hx:44-50]().

### Data Flow and Representation
`Vector` is an abstract over `VectorData<T>`, which resolves to the most efficient native fixed-size array on each target [std/haxe/ds/Vector.hx:29-42]().

**Vector Implementation Mapping**
```mermaid
graph TD
    VEC["haxe.ds.Vector[T]"] --> ABS["Abstract over VectorData[T]"]
    ABS --> FLASH["flash.Vector[T]"]
    ABS --> NEKO["neko.NativeArray[T]"]
    ABS --> JAVA["jvm.NativeArray[T]"]
    ABS --> EVAL["eval.Vector[T]"]
    ABS --> LUA["lua.Table[Int, T]"]
    ABS --> DEFAULT["Array[T]"]

    subgraph "Allocation Logic (new)"
        JS_CONS["js.Syntax.construct(Array, length)"]
        NEKO_AMAKE["__dollar__amake(length)"]
        CPP_NATIVE["NativeArray.create(length)"]
    end
    
    ABS -.-> JS_CONS
    ABS -.-> NEKO_AMAKE
    ABS -.-> CPP_NATIVE
```

### Key Functions
*   **blit**: Efficiently copies a sub-range from one vector to another. On Java, it calls `java.lang.System.arraycopy` [std/haxe/ds/Vector.hx:186-191](). On C++, it uses `toData().blit` [std/haxe/ds/Vector.hx:192]().
*   **toData**: Returns the underlying native representation via a cast [std/haxe/ds/Vector.hx:253-254]().
*   **fill**: Sets all elements to a specific value using a loop [std/haxe/ds/Vector.hx:176-177]().

**Sources:** [std/haxe/ds/Vector.hx]()

## Specialized Data Structures

### haxe.ds.BalancedTree
A base class for maintaining a balanced binary search tree. It is used as the foundation for `EnumValueMap`. It implements standard AVL-style balancing during insertion and deletion to maintain $O(\log n)$ access time [std/haxe/ds/BalancedTree.hx]().

### Lambda
The `Lambda` class provides functional programming tools (extension methods) that operate on `Iterable` types. Since it works on any `Iterable`, it is cross-platform but may be slower than native methods on `Array` or `List` [std/Lambda.hx:25-38]().

**Common Lambda Operations:**
*   **map/mapi**: Transforms elements into a new `Array` [std/Lambda.hx:69-81]().
*   **filter**: Returns elements satisfying a predicate [std/Lambda.hx:167-169]().
*   **fold/foldi**: Reduces an iterable to a single value [std/Lambda.hx:183-201]().
*   **exists/has**: Checks for the presence of elements [std/Lambda.hx:108-130]().

**Sources:** [std/Lambda.hx](), [std/haxe/ds/BalancedTree.hx]()

## Code Entity Association

The following diagram associates high-level collection concepts with their specific implementation entities within the Haxe standard library.

**Collection Entity Mapping**
```mermaid
graph LR
    subgraph "Standard Interface"
        MAP["Map[K, V]"]
        ARR["Array[T]"]
        VEC["Vector[T]"]
        BYT["haxe.io.Bytes"]
    end

    subgraph "Concrete Implementations"
        SM["haxe.ds.StringMap"]
        IM["haxe.ds.IntMap"]
        OM["haxe.ds.ObjectMap"]
        BT["haxe.ds.BalancedTree"]
        NI["php.NativeIndexedArray"]
        NA["neko.NativeArray"]
        HLB["hl.Bytes"]
    end

    MAP -- "K:String" --> SM
    MAP -- "K:Int" --> IM
    MAP -- "K:Object" --> OM
    MAP -- "K:EnumValue" --> BT
    ARR -- "PHP Target" --> NI
    VEC -- "Neko Target" --> NA
    BYT -- "HL Target" --> HLB
```

### Numerical Types
Haxe provides cross-platform consistent behavior for fixed-width integers:
*   **Int32**: Provides 32-bit signed integers with consistent overflow behavior. On JS, it utilizes `Math.imul` for efficient multiplication [std/haxe/Int32.hx:25-84]().
*   **Int64**: A signed 64-bit integer. It is implemented as an abstract over `__Int64`. On targets without native 64-bit support, it is represented as a structure with `high` and `low` 32-bit words [std/haxe/Int64.hx:28-49]().

**Sources:** [std/Map.hx](), [std/Array.hx](), [std/haxe/ds/Vector.hx](), [std/haxe/ds/BalancedTree.hx](), [std/php/_std/Array.hx](), [std/neko/_std/Array.hx](), [std/haxe/Int32.hx](), [std/haxe/Int64.hx](), [std/hl/_std/haxe/io/Bytes.hx]()

---

# Page: IDE Integration and Display Services

# IDE Integration and Display Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/compilationCache.ml](src/compiler/compilationCache.ml)
- [src/compiler/displayOutput.ml](src/compiler/displayOutput.ml)
- [src/compiler/displayProcessing.ml](src/compiler/displayProcessing.ml)
- [src/compiler/server/serverCache.ml](src/compiler/server/serverCache.ml)
- [src/compiler/server/serverConfig.ml](src/compiler/server/serverConfig.ml)
- [src/context/commonCache.ml](src/context/commonCache.ml)
- [src/context/display/diagnostics.ml](src/context/display/diagnostics.ml)
- [src/context/display/diagnosticsPrinter.ml](src/context/display/diagnosticsPrinter.ml)
- [src/context/display/displayEmitter.ml](src/context/display/displayEmitter.ml)
- [src/context/display/displayException.ml](src/context/display/displayException.ml)
- [src/context/display/displayFields.ml](src/context/display/displayFields.ml)
- [src/context/display/displayJson.ml](src/context/display/displayJson.ml)
- [src/context/display/displayToplevel.ml](src/context/display/displayToplevel.ml)
- [src/context/memory.ml](src/context/memory.ml)
- [src/core/display/completionItem.ml](src/core/display/completionItem.ml)
- [src/core/displayTypes.ml](src/core/displayTypes.ml)
- [src/core/json/genjson.ml](src/core/json/genjson.ml)
- [src/core/type.ml](src/core/type.ml)
- [src/syntax/lexer.ml](src/syntax/lexer.ml)
- [src/syntax/parser.ml](src/syntax/parser.ml)
- [src/syntax/parserEntry.ml](src/syntax/parserEntry.ml)
- [src/typing/typeloadParse.ml](src/typing/typeloadParse.ml)
- [src/typing/typerDisplay.ml](src/typing/typerDisplay.ml)
- [std/haxe/display/Protocol.hx](std/haxe/display/Protocol.hx)
- [std/haxe/display/Server.hx](std/haxe/display/Server.hx)
- [tests/server/build.hxml](tests/server/build.hxml)
- [tests/server/src/Main.hx](tests/server/src/Main.hx)
- [tests/server/src/TestCase.hx](tests/server/src/TestCase.hx)
- [tests/server/src/cases/CsSafeTypeBuilding.hx](tests/server/src/cases/CsSafeTypeBuilding.hx)
- [tests/server/src/cases/display/issues/Issue10414.hx](tests/server/src/cases/display/issues/Issue10414.hx)
- [tests/server/src/cases/issues/Issue12001.hx](tests/server/src/cases/issues/Issue12001.hx)
- [tests/server/src/cases/issues/Issue12807.hx](tests/server/src/cases/issues/Issue12807.hx)
- [tests/server/src/utils/macro/DebugFailures.hx](tests/server/src/utils/macro/DebugFailures.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Macro.macro.hx](tests/server/test/templates/csSafeTypeBuilding/Macro.macro.hx)
- [tests/server/test/templates/issues/Issue12001/Macro.hx](tests/server/test/templates/issues/Issue12001/Macro.hx)
- [tests/server/test/templates/issues/Issue12001/Macro1.hx](tests/server/test/templates/issues/Issue12001/Macro1.hx)

</details>



The Haxe compiler provides a robust set of services designed to power Integrated Development Environments (IDEs). Unlike traditional compilers that only produce executable output, the Haxe compiler includes a specialized "display mode" that provides semantic information about the codebase, such as code completion, type information on hover, and real-time diagnostics.

To ensure high performance in interactive environments, Haxe utilizes a persistent **Compilation Server** that caches modules and dependencies in memory, allowing for near-instantaneous updates during an IDE session.

## High-Level Architecture

The IDE integration layer sits on top of the standard typing pipeline. When the compiler is invoked with specific display arguments (e.g., via JSON-RPC or `--display`), it switches its behavior from code generation to semantic analysis. The entry point for these services is often the `display_handler` class, which configures the `Common.context` for display tasks [src/context/display/displayJson.ml:60-117]().

### System Overview Diagram

This diagram illustrates how IDE requests flow through the compiler's display handlers to interact with the core typing engine and the compilation cache.

```mermaid
graph TD
    subgraph "Natural Language Space (IDE)"
        IDE["IDE (VS Code, IntelliJ, etc.)"]
    end

    subgraph "Code Entity Space (Haxe Compiler)"
        JSONRPC["Jsonrpc_handler.jsonrpc_handler"]
        DISP_JSON["DisplayJson.display_handler"]
        TYPER_DISP["TyperDisplay"]
        COMP_CACHE["CompilationCache.t"]
        DIAG["Diagnostics.run"]
    end

    IDE -- "JSON-RPC Request" --> JSONRPC
    JSONRPC -- "Method Dispatch" --> DISP_JSON
    DISP_JSON -- "enable_display" --> TYPER_DISP
    TYPER_DISP -- "find_module" --> COMP_CACHE
    TYPER_DISP -- "emit_diagnostics" --> DIAG
    DIAG -- "json_of_diagnostics" --> IDE
```
**Sources:** [src/context/display/displayJson.ml:60-117](), [src/typing/typerDisplay.ml:176-180](), [src/compiler/displayOutput.ml:88-93]()

## Display Protocol

The communication between the IDE and the Haxe compiler is primarily handled via a **JSON-RPC** protocol. This protocol allows the IDE to request specific services at particular byte offsets in source files. The `DisplayMode.t` type defines the different kinds of display requests the compiler can handle, such as `DMHover`, `DMDefinition`, or `DMSignature` [src/core/displayTypes.ml:162-180]().

Key services provided by the protocol include:
*   **Completion:** Providing a list of available fields, types, or keywords. This is handled by functions like `raise_toplevel` [src/typing/typerDisplay.ml:176-179]() and `handle_syntax_completion` [src/compiler/displayOutput.ml:12-37]().
*   **Hover:** Returning the type and documentation for the symbol under the cursor via `DisplayHover` exceptions [src/compiler/displayOutput.ml:48-57]().
*   **Diagnostics:** Reporting syntax and typing errors across the workspace using `Diagnostics.run` [src/compiler/displayOutput.ml:88-93]().
*   **Signature Help:** Providing information about function arguments during a call [src/typing/typerDisplay.ml:185-186]().

For details, see [Display Protocol](#8.1).

## Compilation Server

The **Compilation Server** is a persistent process that maintains a `CompilationCache` [src/compiler/compilationCache.ml](). It significantly speeds up IDE services by:
1.  **Module Caching:** Storing the typed AST of modules in a `module_lut` so they don't need to be re-parsed [src/context/display/displayJson.ml:136-138]().
2.  **HXB Support:** Utilizing the **Haxe Binary (HXB)** format to read module data from the cache using `hxb_reader_api_com` [src/context/display/displayJson.ml:119-168]().
3.  **Task Management:** Running background tasks like class path exploration to populate the server state [src/context/display/displayToplevel.ml:111-127]().

For details, see [Compilation Server](#8.2).

## Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| **TyperDisplay** | `src/typing/typerDisplay.ml` | Logic for converting typed expressions (`TField`, `TLocal`) into completion items [src/typing/typerDisplay.ml:27-150](). |
| **DisplayOutput** | `src/compiler/displayOutput.ml` | High-level handlers for display exceptions and diagnostic emission [src/compiler/displayOutput.ml:48-93](). |
| **DisplayJson** | `src/context/display/displayJson.ml` | Implements the JSON-RPC API and manages the `display_handler` state [src/context/display/displayJson.ml:60-117](). |
| **CompletionItem** | `src/core/display/completionItem.ml` | Defines types for completion results, including `CompletionModuleType` [src/core/display/completionItem.ml:49-72](). |
| **Parser** | `src/syntax/parser.ml` | Handles syntax-level completion (e.g., after `extends` or `package`) via `SyntaxCompletion` exceptions [src/syntax/parser.ml:73-82](). |

### Data Flow: Completion Request

When an IDE requests completion, the compiler follows a path from the raw byte offset to a typed expression.

```mermaid
sequenceDiagram
    participant IDE
    participant DJ as DisplayJson.display_handler
    participant TD as TyperDisplay
    participant DF as DisplayFields
    participant CC as CompilationCache

    IDE->>DJ: textDocument/completion (file, offset)
    DJ->>DJ: set_display_file(file, offset)
    DJ->>CC: Get cached context
    DJ->>TD: completion_item_of_expr
    TD->>DF: collect(ctx, e, dk, with_type)
    DF->>TD: PMap of CompletionItem.t
    TD->>DJ: raise DisplayException
    DJ->>IDE: JSON-RPC Result (CompletionList)
```
**Sources:** [src/context/display/displayJson.ml:69-117](), [src/typing/typerDisplay.ml:27-50](), [src/context/display/displayFields.ml:136-161]()

## Related Child Pages
*   **[Display Protocol](#8.1)**: Deep dive into JSON-RPC structures, display modes, and result formatting.
*   **[Compilation Server](#8.2)**: Technical details on the cache, HXB format, and server-side optimization.

**Sources:**
* [src/typing/typerDisplay.ml:1-180]()
* [src/compiler/displayOutput.ml:1-101]()
* [src/context/display/displayJson.ml:1-215]()
* [src/core/displayTypes.ml:162-260]()
* [src/context/display/displayToplevel.ml:111-163]()
* [src/syntax/parser.ml:52-82]()

---

# Page: Display Protocol

# Display Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/displayOutput.ml](src/compiler/displayOutput.ml)
- [src/compiler/displayProcessing.ml](src/compiler/displayProcessing.ml)
- [src/compiler/hxb/hxbData.ml](src/compiler/hxb/hxbData.ml)
- [src/compiler/hxb/hxbReader.ml](src/compiler/hxb/hxbReader.ml)
- [src/compiler/hxb/hxbReaderApi.ml](src/compiler/hxb/hxbReaderApi.ml)
- [src/compiler/hxb/hxbWriter.ml](src/compiler/hxb/hxbWriter.ml)
- [src/context/display/diagnostics.ml](src/context/display/diagnostics.ml)
- [src/context/display/diagnosticsPrinter.ml](src/context/display/diagnosticsPrinter.ml)
- [src/context/display/displayEmitter.ml](src/context/display/displayEmitter.ml)
- [src/context/display/displayException.ml](src/context/display/displayException.ml)
- [src/context/display/displayFields.ml](src/context/display/displayFields.ml)
- [src/context/display/displayJson.ml](src/context/display/displayJson.ml)
- [src/context/display/displayTexpr.ml](src/context/display/displayTexpr.ml)
- [src/context/display/displayToplevel.ml](src/context/display/displayToplevel.ml)
- [src/core/display/completionItem.ml](src/core/display/completionItem.ml)
- [src/core/displayTypes.ml](src/core/displayTypes.ml)
- [src/core/json/genjson.ml](src/core/json/genjson.ml)
- [src/core/type.ml](src/core/type.ml)
- [src/syntax/lexer.ml](src/syntax/lexer.ml)
- [src/syntax/parser.ml](src/syntax/parser.ml)
- [src/syntax/parserEntry.ml](src/syntax/parserEntry.ml)
- [src/typing/typeloadCacheHook.ml](src/typing/typeloadCacheHook.ml)
- [src/typing/typeloadParse.ml](src/typing/typeloadParse.ml)
- [src/typing/typerDisplay.ml](src/typing/typerDisplay.ml)
- [tests/PHP.ini](tests/PHP.ini)
- [tests/display/.vscode/settings.json](tests/display/.vscode/settings.json)
- [tests/display/.vscode/tasks.json](tests/display/.vscode/tasks.json)
- [tests/display/build.hxml](tests/display/build.hxml)
- [tests/display/src-shared/Marker.hx](tests/display/src-shared/Marker.hx)
- [tests/display/src/DisplayTestCase.hx](tests/display/src/DisplayTestCase.hx)
- [tests/display/src/DisplayTestContext.hx](tests/display/src/DisplayTestContext.hx)
- [tests/display/src/Macro.hx](tests/display/src/Macro.hx)
- [tests/display/src/Main.hx](tests/display/src/Main.hx)
- [tests/display/src/Types.hx](tests/display/src/Types.hx)
- [tests/display/src/cases/Abstract.hx](tests/display/src/cases/Abstract.hx)
- [tests/display/src/cases/ArrowFunctions.hx](tests/display/src/cases/ArrowFunctions.hx)
- [tests/display/src/cases/Basic.hx](tests/display/src/cases/Basic.hx)
- [tests/display/src/cases/BuildMacro.hx](tests/display/src/cases/BuildMacro.hx)
- [tests/display/src/cases/Completion.hx](tests/display/src/cases/Completion.hx)
- [tests/display/src/cases/Issue5166.hx](tests/display/src/cases/Issue5166.hx)
- [tests/display/src/cases/Issue5172.hx](tests/display/src/cases/Issue5172.hx)
- [tests/display/src/cases/Issue5712.hx](tests/display/src/cases/Issue5712.hx)
- [tests/display/src/cases/Issue5988.hx](tests/display/src/cases/Issue5988.hx)
- [tests/display/src/cases/Issue5999.hx](tests/display/src/cases/Issue5999.hx)
- [tests/display/src/cases/Issue6029.hx](tests/display/src/cases/Issue6029.hx)
- [tests/display/src/cases/Issue6068.hx](tests/display/src/cases/Issue6068.hx)
- [tests/display/src/cases/Issue6275.hx](tests/display/src/cases/Issue6275.hx)
- [tests/display/src/cases/Issue6422.hx](tests/display/src/cases/Issue6422.hx)
- [tests/display/src/cases/Issue6442.hx](tests/display/src/cases/Issue6442.hx)
- [tests/display/src/cases/Issue6923.hx](tests/display/src/cases/Issue6923.hx)
- [tests/display/src/cases/Issue7023.hx](tests/display/src/cases/Issue7023.hx)
- [tests/display/src/cases/Issue7061.hx](tests/display/src/cases/Issue7061.hx)
- [tests/display/src/cases/Issue7326.hx](tests/display/src/cases/Issue7326.hx)
- [tests/display/src/cases/Issue9133.hx](tests/display/src/cases/Issue9133.hx)
- [tests/display/src/cases/Issue9401.hx](tests/display/src/cases/Issue9401.hx)
- [tests/display/src/cases/IssueTemplate.hx](tests/display/src/cases/IssueTemplate.hx)
- [tests/display/src/cases/NotType.hx](tests/display/src/cases/NotType.hx)
- [tests/display/src/cases/PropertyAccessors.hx](tests/display/src/cases/PropertyAccessors.hx)
- [tests/display/src/cases/Super.hx](tests/display/src/cases/Super.hx)
- [tests/display/src/cases/Toplevel.hx](tests/display/src/cases/Toplevel.hx)
- [tests/unit/src/unit/TestArrowFunctions.hx](tests/unit/src/unit/TestArrowFunctions.hx)
- [tests/unit/src/unit/issues/Issue5078.hx](tests/unit/src/unit/issues/Issue5078.hx)

</details>



The Haxe compiler integrates with IDEs and language servers (like Haxe Language Server) using a JSON-RPC based display protocol. This protocol allows editors to request semantic information such as code completion, type definitions, hover information, and diagnostics. Unlike standard compilation, display requests often operate on a partially typed or broken AST to provide real-time feedback.

## Protocol Architecture

The display protocol is handled primarily through the `Jsonrpc_handler` which routes incoming JSON-RPC methods to specific OCaml handlers. The system relies on a "Compilation Server" to cache modules, allowing subsequent display requests to be significantly faster by only re-typing the necessary files.

### Request Flow
1.  **Entry Point**: The JSON-RPC request is received by the compiler (often running in `--wait` mode).
2.  **Handler Dispatch**: The `display_handler` in `src/context/display/displayJson.ml` parses the request.
3.  **File Setup**: The `set_display_file` method [src/context/display/displayJson.ml:69-116]() configures the `Common.context` with the target file and the byte offset where the cursor is located.
4.  **Display Mode Selection**: Based on the method (e.g., `display/hover`), a `DisplayMode.t` is assigned to `com.display` [src/context/display/displayJson.ml:65-68]().
5.  **Typing**: The compiler starts the typing process. When the typer encounters the cursor position (tracked via `DisplayPosition`), it raises a `DisplayException`.
6.  **Exception Handling**: The `DisplayException` contains the collected semantic data (fields, types, or positions). This is caught, converted to JSON by `DisplayOutput.handle_display_exception` [src/compiler/displayOutput.ml:58-59](), and sent back to the IDE.

### Data Flow Diagram

The following diagram illustrates how a "Hover" request moves from the JSON-RPC interface into the OCaml typing engine.

"Hover Request Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User hovers over 'myVar'"]
    end

    subgraph "Code Entity Space"
        B["JSON-RPC: display/hover"]
        C["display_handler#set_display_file"]
        D["Typer: type_expr"]
        E["DisplayEmitter: display_variable"]
        F["DisplayException: raise_hover"]
        G["DisplayOutput: handle_display_exception"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -- "JSON Response" --> B
```
Sources: [src/context/display/displayJson.ml:60-117](), [src/compiler/displayOutput.ml:48-59](), [src/context/display/displayEmitter.ml:1-20]()

## Core Display Modes

The protocol supports several modes defined in `DisplayMode.t` [src/core/displayTypes.ml:162-180]().

| Mode | Purpose | Implementation Class/Function |
| :--- | :--- | :--- |
| `DMDefault` | Code completion (fields/toplevel) | `DisplayToplevel.collect_and_raise` |
| `DMHover` | Type information on hover | `DisplayEmitter.raise_hover` |
| `DMDefinition` | Go to definition | `DisplayException.send_positions_raise` |
| `DMUsage` | Find all references | `ReferencePosition.set` |
| `DMSignature` | Function signature help | `DisplayException.send_signatures_raise` |

### Completion (Code Completion)
Completion is triggered when the typer hits a "display mark" (usually a dot `.` or an open parenthesis `(`). 
*   **Field Completion**: Handled in `src/context/display/displayFields.ml`. It collects fields from the current expression's type, including inherited fields and static extensions [src/context/display/displayFields.ml:136-161]().
*   **Toplevel Completion**: Handled in `src/context/display/displayToplevel.ml`. it collects types, local variables, and keywords available in the current scope [src/typing/typerDisplay.ml:176-179]().
*   **Syntax Completion**: Triggered during parsing, providing keywords based on the current parser state (e.g., after `extends` or at the start of a class) [src/compiler/displayOutput.ml:12-47]().

### Diagnostics
Diagnostics provide real-time error and warning reporting. Unlike other modes, diagnostics often run a full pass over the typed AST.
1.  **Collection**: `Diagnostics.run` [src/compiler/displayOutput.ml:90-90]() initiates the process.
2.  **Analysis**: The compiler checks for unused variables, code with no effect, and metadata issues.
3.  **Reporting**: Results are serialized via `DiagnosticsPrinter.json_of_diagnostics` [src/compiler/displayOutput.ml:91-93]().

## Implementation Details

### Completion Items
All results returned to the IDE are encapsulated as `CompletionItem.t`. This structure contains the label, documentation, type information, and the "kind" of the item (e.g., Method, Variable, Module) [src/core/display/completionItem.ml:240-270]().

"Completion Item Construction"
```mermaid
graph LR
    subgraph "Typer Entities"
        TVar["tvar (Local Var)"]
        TClassField["tclass_field (Member)"]
        TEnumField["tenum_field (Enum)"]
    end

    subgraph "Display Protocol Entities"
        CI["CompletionItem.t"]
        CT["CompletionType.t"]
        CK["CompletionModuleKind.t"]
    end

    TVar -- "make_ci_local" --> CI
    TClassField -- "make_ci_class_field" --> CI
    TEnumField -- "make_ci_enum_field" --> CI
    
    CI -- "contains" --> CT
    CI -- "references" --> CK
```
Sources: [src/core/display/completionItem.ml:13-35](), [src/typing/typerDisplay.ml:27-50]()

### Type Voodoo
A unique challenge in the Haxe display protocol is handling the dual nature of Haxe: the macro context and the non-macro context. `DisplayToplevel.perform_type_voodoo` [src/context/display/displayToplevel.ml:32-45]() is used to merge function signatures from both contexts, ensuring that the IDE shows the most useful type information (preferring concrete types over `Dynamic`).

### JSON Serialization
The `Genjson` module provides the low-level logic for converting internal compiler types (`Type.t`) and AST nodes into JSON structures.
*   **Positions**: Converted to ranges with line/character offsets via `generate_pos` [src/core/display/completionItem.ml:250-250]().
*   **Completion Result Kinds**: Different completion scenarios (Toplevel, Field, Metadata) are serialized with specific arguments [src/core/displayTypes.ml:88-160]().

### HXB Integration
For the compilation server, display services can read cached data using the HXB (Haxe Binary) format. `hxb_reader_api_com` [src/context/display/displayJson.ml:119-168]() allows the display protocol to resolve types and modules from binary cache chunks without full re-parsing.

Sources:
- `src/typing/typerDisplay.ml`: Implementation of completion item generation from typed expressions.
- `src/compiler/displayOutput.ml`: Top-level handlers for converting exceptions to JSON output and syntax completion.
- `src/context/display/displayJson.ml`: JSON-RPC method routing, file configuration, and HXB reader integration.
- `src/core/displayTypes.ml`: Definition of `DisplayMode` and `CompletionResultKind`.
- `src/core/display/completionItem.ml`: Definition of `CompletionItem` and `CompletionModuleType`.
- `src/context/display/displayToplevel.ml`: Toplevel completion and macro/non-macro type merging.
- `src/context/display/displayFields.ml`: Member field and static extension collection.
- `src/syntax/parser.ml`: Syntax completion exception definitions and parser state tracking.

---

# Page: Compilation Server

# Compilation Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/compilationCache.ml](src/compiler/compilationCache.ml)
- [src/compiler/hxb/hxbData.ml](src/compiler/hxb/hxbData.ml)
- [src/compiler/hxb/hxbReader.ml](src/compiler/hxb/hxbReader.ml)
- [src/compiler/hxb/hxbReaderApi.ml](src/compiler/hxb/hxbReaderApi.ml)
- [src/compiler/hxb/hxbWriter.ml](src/compiler/hxb/hxbWriter.ml)
- [src/compiler/server/serverCache.ml](src/compiler/server/serverCache.ml)
- [src/compiler/server/serverConfig.ml](src/compiler/server/serverConfig.ml)
- [src/context/commonCache.ml](src/context/commonCache.ml)
- [src/context/display/displayTexpr.ml](src/context/display/displayTexpr.ml)
- [src/context/memory.ml](src/context/memory.ml)
- [src/typing/typeloadCacheHook.ml](src/typing/typeloadCacheHook.ml)
- [std/haxe/display/Protocol.hx](std/haxe/display/Protocol.hx)
- [std/haxe/display/Server.hx](std/haxe/display/Server.hx)
- [tests/server/.vscode/settings.json](tests/server/.vscode/settings.json)
- [tests/server/build.hxml](tests/server/build.hxml)
- [tests/server/src/Main.hx](tests/server/src/Main.hx)
- [tests/server/src/TestCase.hx](tests/server/src/TestCase.hx)
- [tests/server/src/cases/CsSafeTypeBuilding.hx](tests/server/src/cases/CsSafeTypeBuilding.hx)
- [tests/server/src/cases/ReplaceRanges.hx](tests/server/src/cases/ReplaceRanges.hx)
- [tests/server/src/cases/ServerTests.hx](tests/server/src/cases/ServerTests.hx)
- [tests/server/src/cases/display/issues/Issue10414.hx](tests/server/src/cases/display/issues/Issue10414.hx)
- [tests/server/src/cases/issues/Issue12001.hx](tests/server/src/cases/issues/Issue12001.hx)
- [tests/server/src/cases/issues/Issue12807.hx](tests/server/src/cases/issues/Issue12807.hx)
- [tests/server/src/utils/macro/DebugFailures.hx](tests/server/src/utils/macro/DebugFailures.hx)
- [tests/server/src/utils/macro/DisplayTestBuilder.macro.hx](tests/server/src/utils/macro/DisplayTestBuilder.macro.hx)
- [tests/server/src/utils/macro/TestBuilder.macro.hx](tests/server/src/utils/macro/TestBuilder.macro.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Bar.hx](tests/server/test/templates/csSafeTypeBuilding/Bar.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Baz.hx](tests/server/test/templates/csSafeTypeBuilding/Baz.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Foo.hx](tests/server/test/templates/csSafeTypeBuilding/Foo.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Macro.macro.hx](tests/server/test/templates/csSafeTypeBuilding/Macro.macro.hx)
- [tests/server/test/templates/csSafeTypeBuilding/Main.hx](tests/server/test/templates/csSafeTypeBuilding/Main.hx)
- [tests/server/test/templates/issues/Issue12001/Macro.hx](tests/server/test/templates/issues/Issue12001/Macro.hx)
- [tests/server/test/templates/issues/Issue12001/Macro1.hx](tests/server/test/templates/issues/Issue12001/Macro1.hx)

</details>



The Haxe Compilation Server is a persistent background process designed to significantly reduce compilation times by caching compilation data across multiple requests. It achieves this by maintaining a long-lived state of modules, files, and type information in memory, allowing the compiler to perform incremental updates instead of full rebuilds.

## Overview and Architecture

The compilation server operates by listening on a socket (TCP or domain) for incoming compilation requests. When a request is received, it forks a new compilation context that has access to the persistent cache.

### Server Lifecycle
1.  **Initialization**: The server is started using the `--wait <port>` or `--connect <port>` command-line arguments.
2.  **Request Handling**: The server maintains a persistent state that can be reset via `server/resetState` or configured via `server/configure` [std/haxe/display/Server.hx:38-45]().
3.  **Context Setup**: For each request, it utilizes a `context_cache` which manages the interaction between the current compilation and the cached data [src/compiler/compilationCache.ml:34-45]().
4.  **Processing**: The compiler processes the request, utilizing the cache to reuse previously typed modules or file parse trees [src/compiler/server/serverCache.ml:11-20]().

### Code Entity Space: Server Entry Point

The following diagram illustrates the flow from a network request to the internal server processing logic, associating high-level actions with the OCaml classes and Haxe protocol definitions.

Title: Server Request Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Haxe Space (std/haxe/display/Server.hx)"
        SM["ServerMethods"]
        SSetCwd["SetCwd"]
        SInvalidate["Invalidate"]
    end

    subgraph "Cache Space (src/compiler/compilationCache.ml)"
        CC["context_cache"]
        BC["binary_cache (HxbData.module_cache)"]
        FC["files (cached_file)"]
    end

    subgraph "Processing Space (src/compiler/server/serverCache.ml)"
        PF["parse_file"]
        CM["check_module"]
    end

    SM --> PF
    PF -- "lookup" --> FC
    CM -- "lookup" --> CC
    CC -- "contains" --> BC
    SInvalidate -- "removes from" --> FC
```
Sources: [std/haxe/display/Server.hx:30-100](), [src/compiler/compilationCache.ml:34-45](), [src/compiler/server/serverCache.ml:11-20]()

---

## Module Caching and Invalidation

The core efficiency of the server comes from the `CompilationCache`. It stores `module_def` objects and `cached_file` objects, which contain the fully typed AST and parsed declarations respectively.

### Cache Structure
The `context_cache` class handles different types of data:
*   **Files**: `files` maps `Path.UniqueKey.t` to `cached_file`, storing file timestamps and parsed declarations (`c_decls`) [src/compiler/compilationCache.ml:7-14]().
*   **Modules**: `modules` maps module paths to `module_def` objects for in-memory reuse [src/compiler/compilationCache.ml:36-36]().
*   **Binary Cache**: `binary_cache` stores modules in the HXB format for efficient restoration [src/compiler/compilationCache.ml:37-37]().

### Invalidation Logic
The server determines if a module can be reused through `check_module` [src/compiler/server/serverCache.ml:138-165](). Invalidation occurs if:
1.  **File Change**: The source file's `mtime` has changed compared to `c_time` in the cache [src/compiler/server/serverCache.ml:25-26]().
2.  **Shadowing**: A new file exists in a higher-priority class path that shadows the cached module [src/compiler/server/serverCache.ml:151-161]().
3.  **Dependency Taint**: A dependency of the module is marked as dirty or has been invalidated via a `server/invalidate` request [tests/server/src/cases/ServerTests.hx:45-57]().

Title: Module Invalidation Logic
```mermaid
graph TD
    M["Module in Cache"]
    Check["check_module (serverCache.ml)"]
    FileCheck["file_time vs c_time"]
    SignCheck["Signature check (m_sign)"]
    ShadowCheck["check_module_shadowing"]

    M --> Check
    Check --> FileCheck
    Check --> SignCheck
    Check --> ShadowCheck
    
    FileCheck -- "mtime > c_time" --> Invalidate["Dirty (FileChanged)"]
    SignCheck -- "Mismatch" --> Invalidate
    ShadowCheck -- "New file in path" --> Invalidate
```
Sources: [src/compiler/server/serverCache.ml:138-180](), [src/compiler/compilationCache.ml:48-64]()

---

## HXB Binary Format

HXB is a binary serialization format used to persist and restore typed modules. It is significantly faster than re-typing from source and allows for "Partial Typing" modes where only necessary parts of a module are loaded.

*   **HxbWriter**: Serializes `module_def` into chunks [src/compiler/hxb/hxbWriter.ml:104-107](). It uses various pools (StringPool, IdentityPool) to deduplicate data [src/compiler/hxb/hxbWriter.ml:53-100]().
*   **HxbReader**: Reconstructs OCaml data structures from chunks [src/compiler/hxb/hxbReader.ml:148-155](). It supports `AllowPartialTyping` to load module headers without full expression bodies [src/compiler/hxb/hxbReader.ml:181-187]().
*   **Integration**: The server caches these chunks in the `binary_cache` of the `context_cache` [src/compiler/compilationCache.ml:89-95]().

Sources: [src/compiler/hxb/hxbWriter.ml:53-107](), [src/compiler/hxb/hxbReader.ml:148-191](), [src/compiler/compilationCache.ml:89-110]()

---

## Server-Side Memory Management

Memory management is handled through explicit cache clearing and OCaml GC interaction.

### Memory Monitoring
The server can report detailed memory statistics via the `server/memory` request [std/haxe/display/Server.hx:54-54](). This includes:
*   **Context Cache**: Size of the module and syntax caches [std/haxe/display/Server.hx:191-193]().
*   **Leaks**: Detection of modules that should have been collected but are still reachable [src/context/memory.ml:49-60]().

### Cache Control
The `CompilationCache` provides methods for different levels of clearing:
*   **clear**: Complete wipe of all caches [src/compiler/compilationCache.ml:194-201]().
*   **soft_clear**: Preserves file parse caches but clears typed modules [src/compiler/compilationCache.ml:203-209]().
*   **clear_modules**: Specifically clears module definitions while keeping stdlib parse trees [src/compiler/compilationCache.ml:120-130]().

Sources: [src/context/memory.ml:1-96](), [src/compiler/compilationCache.ml:186-209](), [std/haxe/display/Server.hx:185-230]()

---

## Server Test Suite

The server test suite (in `tests/server`) ensures that the complex state transitions and invalidation logic remain correct.

### Test Infrastructure
*   **HaxeServerAsync**: Manages the lifecycle of the background Haxe process [tests/server/src/Main.hx:17-25]().
*   **TestCase**: Provides `runHaxeJson` to send JSON-RPC commands like `server/invalidate` or `display/hover` [tests/server/src/TestCase.hx:157-165]().
*   **Vfs**: A virtual file system helper to manipulate source files during a test run [tests/server/src/TestCase.hx:63-65]().

### Common Test Scenarios
| Test Method | Purpose |
| :--- | :--- |
| `testNoModification` | Ensures `assertReuse` passes when nothing changes [tests/server/src/cases/ServerTests.hx:25-33](). |
| `testModification` | Verifies `Tainted("server/invalidate")` after an invalidation call [tests/server/src/cases/ServerTests.hx:35-43](). |
| `testDependency` | Confirms that `DependencyDirty` is reported when a dependency changes [tests/server/src/cases/ServerTests.hx:45-57](). |
| `testDisplayModuleRecache` | Tests interaction between HXB cache and display requests [tests/server/src/cases/ServerTests.hx:140-169](). |

Title: Server Test Space to Code Mapping
```mermaid
graph LR
    subgraph "Test Space (tests/server/src/)"
        TC["TestCase.hx"]
        ST["cases/ServerTests.hx"]
        VFS["utils/Vfs.hx"]
    end

    subgraph "Compiler Logic (src/compiler/server/)"
        SCM["serverCache.ml (check_module)"]
        SCC["serverCompilationContext.ml"]
    end

    ST -- "runHaxeJson" --> TC
    TC -- "socket request" --> SCC
    SCC -- "calls" --> SCM
    ST -- "vfs.putContent" --> VFS
    SCM -- "stat file" --> VFS
```
Sources: [tests/server/src/Main.hx:7-30](), [tests/server/src/TestCase.hx:52-165](), [tests/server/src/cases/ServerTests.hx:15-170]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [extra/choco/haxe.nuspec](extra/choco/haxe.nuspec)
- [extra/installer.nsi](extra/installer.nsi)
- [extra/mac-installer/scripts/haxe-postinstall.sh](extra/mac-installer/scripts/haxe-postinstall.sh)
- [extra/mac-installer/scripts/haxe-preinstall.sh](extra/mac-installer/scripts/haxe-preinstall.sh)
- [extra/mac-installer/scripts/install.sh](extra/mac-installer/scripts/install.sh)
- [extra/mac-installer/scripts/neko-postinstall.sh](extra/mac-installer/scripts/neko-postinstall.sh)
- [extra/mac-installer/scripts/neko-preinstall.sh](extra/mac-installer/scripts/neko-preinstall.sh)
- [tests/RunCi.hx](tests/RunCi.hx)
- [tests/runci/Config.hx](tests/runci/Config.hx)
- [tests/runci/Deployment.hx](tests/runci/Deployment.hx)
- [tests/runci/Linux.hx](tests/runci/Linux.hx)
- [tests/runci/System.hx](tests/runci/System.hx)
- [tests/runci/targets/Cpp.hx](tests/runci/targets/Cpp.hx)
- [tests/runci/targets/Flash.hx](tests/runci/targets/Flash.hx)
- [tests/runci/targets/Hl.hx](tests/runci/targets/Hl.hx)
- [tests/runci/targets/Js.hx](tests/runci/targets/Js.hx)
- [tests/runci/targets/Jvm.hx](tests/runci/targets/Jvm.hx)
- [tests/runci/targets/Lua.hx](tests/runci/targets/Lua.hx)
- [tests/runci/targets/Macro.hx](tests/runci/targets/Macro.hx)
- [tests/runci/targets/Neko.hx](tests/runci/targets/Neko.hx)
- [tests/runci/targets/Php.hx](tests/runci/targets/Php.hx)
- [tests/runci/targets/Python.hx](tests/runci/targets/Python.hx)
- [tests/unit/compile-lua.hxml](tests/unit/compile-lua.hxml)
- [tests/unit/src/RunSauceLabs.hx](tests/unit/src/RunSauceLabs.hx)
- [tests/unit/src/unit/Test.hx](tests/unit/src/unit/Test.hx)
- [tests/unit/src/unit/TestNaN.hx](tests/unit/src/unit/TestNaN.hx)

</details>



The Haxe compiler repository employs a multi-layered testing infrastructure designed to ensure cross-platform consistency and prevent regressions across its numerous compilation targets. The system combines traditional unit testing with a robust Continuous Integration (CI) pipeline that orchestrates complex environments for various operating systems and runtimes.

## System Architecture

The testing ecosystem bridges the OCaml-based compiler with the Haxe-based test suites and external runtime environments.

### Testing Infrastructure Overview
The following diagram illustrates the relationship between the build system, the CI runner, and the target-specific test execution.

```mermaid
graph TD
    subgraph "Build Phase"
        M["Makefile"] -- "dune build" --> H["haxe.exe"]
        M -- "haxelib_unix/win" --> HLB["haxelib.exe"]
    end

    subgraph "CI Orchestration (RunCi.hx)"
        RC["RunCi::main()"] --> ST["runci.System"]
        RC --> CFG["runci.Config"]
        RC --> TR["runci.targets.*"]
    end

    subgraph "Target Execution"
        TR -- "haxe compile-lua.hxml" --> LUA["Lua Runtime"]
        TR -- "haxe compile-cpp.hxml" --> CPP["C++ / hxcpp"]
        TR -- "haxe compile-hl.hxml" --> HL["HashLink"]
        TR -- "haxe --interp" --> EV["Eval (Macro)"]
    end

    H -.-> TR
    HLB -.-> TR
```
**Sources:** [tests/RunCi.hx:11-91](), [Makefile:68-70](), [tests/runci/targets/Lua.hx:150-165]()

## CI/CD Pipeline

The Haxe CI/CD pipeline is primarily hosted on GitHub Actions. It handles the automated building of compiler binaries for Windows, Linux (x86 and ARM64), and macOS, followed by the execution of a massive test matrix.

*   **Build Jobs**: The pipeline compiles the OCaml source using `dune` and `make` across different platforms [Makefile:68-70](). Build jobs include `windows64-build` [.github/workflows/main.yml:16-61]() and `linux-build` [.github/workflows/main.yml:63-129](), which utilize `Makefile.win` [Makefile.win:1-116]() and the standard `Makefile` [Makefile:1-210]() respectively.
*   **Test Matrix**: Tests are split by target (e.g., `js`, `cpp`, `hl`, `jvm`, `lua`) and executed in parallel jobs [.github/workflows/main.yml:156-160]().
*   **RunCi Framework**: A custom Haxe-based tool located in `tests/RunCi.hx` acts as the entry point for CI logic. It detects the environment via `runci.System` [tests/runci/System.hx](), installs dependencies, and dispatches tests to target-specific modules in `runci.targets.*` [tests/RunCi.hx:56-81]().
*   **Artifact Management**: Successful builds generate binaries (e.g., `haxe_bin.tar.gz` or `haxe_bin.zip`) that are uploaded as GitHub artifacts [.github/workflows/main.yml:56-61](), [.github/workflows/main.yml:124-129]() and eventually deployed to S3 via `runci.Deployment.deploy()` [tests/RunCi.hx:90]().

For details, see [CI/CD Pipeline](#9.1).

**Sources:** [.github/workflows/main.yml:15-160](), [tests/RunCi.hx:10-92](), [Makefile:1-210](), [Makefile.win:1-116]()

## Unit and System Tests

Haxe utilizes several specialized test suites to verify different aspects of the compiler's behavior.

### Test Categories
| Suite Type | Description | Code Location |
| :--- | :--- | :--- |
| **Unit Tests** | Core language feature tests using the `utest` library. | `tests/unit/` |
| **System Tests** | Tests for `sys` APIs (File I/O, Sockets, Processes). | `tests/sys/` |
| **Optimization** | Verifies that the compiler correctly applies optimizations. | `tests/optimization/` |
| **Null Safety** | Validates the `@:nullSafety` metadata behavior. | `tests/nullsafety/` |
| **Display/IDE** | Tests JSON-RPC services and completion. | `tests/display/` |
| **Eval/Macro** | Tests the macro interpreter and `eval` target. | `tests/RunCi.hx:57-58]() |

### Target-Specific Runners
Each target has a dedicated runner module in `tests/runci/targets/` that manages its specific requirements:
*   **Lua**: Uses `hererocks` to manage multiple Lua versions (5.1-5.5) and JIT [tests/runci/targets/Lua.hx:93-106](). It handles dependencies like `luasocket` and `luasec` [tests/runci/targets/Lua.hx:136-137]().
*   **HashLink**: Manages the compilation of the HashLink runtime from source [tests/runci/targets/Hl.hx:41-78]() and testing both JIT and C-transpilation (HLC) modes [tests/runci/targets/Hl.hx:125-137]().
*   **C++**: Interfaces with `hxcpp` to compile and run native binaries [tests/runci/targets/Cpp.hx:78-81](), including support for `cppia` script testing [tests/runci/targets/Cpp.hx:105-116]().
*   **PHP**: Ensures `php-mbstring` and `php-sqlite3` are available [tests/runci/targets/Php.hx:45-70]() and tests with optional namespace prefixes [tests/runci/targets/Php.hx:80-84]().

For details, see [Unit and System Tests](#9.2).

**Sources:** [tests/unit/src/unit/Test.hx:13-77](), [tests/runci/targets/Lua.hx:8-167](), [tests/runci/targets/Hl.hx:10-195](), [tests/runci/targets/Cpp.hx:7-117](), [tests/runci/targets/Php.hx:8-102]()

## Code Entity Mapping

This diagram maps high-level testing concepts to specific files and classes in the repository.

```mermaid
classDiagram
    class RunCi {
        <<Haxe Class>>
        +main()
        +parseTargetArg()
    }
    class TestTarget {
        <<Enum>>
        Macro
        Js
        Cpp
        Php
        Lua
    }
    class TargetModule {
        <<runci.targets.*>>
        +getDependencies()
        +run()
    }
    class UTestFramework {
        <<utest.ITest>>
        +eq(v1, v2)
        +feq(f1, f2)
        +aeq(expected, actual)
    }

    RunCi --> TestTarget : selects
    RunCi --> TargetModule : invokes
    TargetModule ..> UTestFramework : executes suite
```
**Sources:** [tests/RunCi.hx:10-27](), [tests/runci/targets/Lua.hx:89-166](), [tests/unit/src/unit/Test.hx:13-28]()

---

**Next Steps:**
*   Learn about the [CI/CD Pipeline](#9.1) implementation details.
*   Explore the [Unit and System Tests](#9.2) structure and writing new tests.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/ocaml-compiler.instructions.md](.github/instructions/ocaml-compiler.instructions.md)
- [.github/instructions/tests.instructions.md](.github/instructions/tests.instructions.md)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [.vscode/schemas/define.schema.json](.vscode/schemas/define.schema.json)
- [.vscode/schemas/meta.schema.json](.vscode/schemas/meta.schema.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [extra/choco/haxe.nuspec](extra/choco/haxe.nuspec)
- [extra/installer.nsi](extra/installer.nsi)
- [extra/mac-installer/scripts/haxe-postinstall.sh](extra/mac-installer/scripts/haxe-postinstall.sh)
- [extra/mac-installer/scripts/haxe-preinstall.sh](extra/mac-installer/scripts/haxe-preinstall.sh)
- [extra/mac-installer/scripts/install.sh](extra/mac-installer/scripts/install.sh)
- [extra/mac-installer/scripts/neko-postinstall.sh](extra/mac-installer/scripts/neko-postinstall.sh)
- [extra/mac-installer/scripts/neko-preinstall.sh](extra/mac-installer/scripts/neko-preinstall.sh)
- [tests/RunCi.hx](tests/RunCi.hx)
- [tests/display/src/cases/Issue5796.hx](tests/display/src/cases/Issue5796.hx)
- [tests/runci/Config.hx](tests/runci/Config.hx)
- [tests/runci/Deployment.hx](tests/runci/Deployment.hx)
- [tests/runci/Linux.hx](tests/runci/Linux.hx)
- [tests/runci/System.hx](tests/runci/System.hx)
- [tests/runci/targets/Cpp.hx](tests/runci/targets/Cpp.hx)
- [tests/runci/targets/Flash.hx](tests/runci/targets/Flash.hx)
- [tests/runci/targets/Hl.hx](tests/runci/targets/Hl.hx)
- [tests/runci/targets/Js.hx](tests/runci/targets/Js.hx)
- [tests/runci/targets/Jvm.hx](tests/runci/targets/Jvm.hx)
- [tests/runci/targets/Lua.hx](tests/runci/targets/Lua.hx)
- [tests/runci/targets/Macro.hx](tests/runci/targets/Macro.hx)
- [tests/runci/targets/Neko.hx](tests/runci/targets/Neko.hx)
- [tests/runci/targets/Php.hx](tests/runci/targets/Php.hx)
- [tests/runci/targets/Python.hx](tests/runci/targets/Python.hx)
- [tests/unit/compile-lua.hxml](tests/unit/compile-lua.hxml)
- [tests/unit/src/RunSauceLabs.hx](tests/unit/src/RunSauceLabs.hx)
- [tests/unit/src/unit/Test.hx](tests/unit/src/unit/Test.hx)
- [tests/unit/src/unit/TestNaN.hx](tests/unit/src/unit/TestNaN.hx)

</details>



The Haxe compiler utilizes a sophisticated CI/CD infrastructure based on GitHub Actions to ensure cross-platform compatibility and stability across its numerous compilation targets. The pipeline handles the automated building of the compiler, execution of a massive test matrix via a custom Haxe-based runner, and the distribution of binaries and documentation.

## Pipeline Architecture

The workflow is defined primarily in `.github/workflows/main.yml` and is triggered on every push and pull request [ .github/workflows/main.yml:4-6](). It employs a "Build-then-Test" strategy where compiler binaries are first produced for major platforms and then used as artifacts to run target-specific tests in parallel.

### Workflow Stages

| Stage | Job Name | Description |
| :--- | :--- | :--- |
| **Build** | `windows64-build`, `linux-build` | Compiles `haxe.exe` and `haxelib.exe` using OCaml/Dune [ .github/workflows/main.yml:16-129](). |
| **Test** | `linux-test`, `windows-test`, `mac-test` | Downloads build artifacts and executes the test matrix across all Haxe targets [ .github/workflows/main.yml:149-160](). |
| **Doc** | `Build xmldoc` | Generates XML documentation for the Haxe Standard Library [ .github/workflows/main.yml:130-141](). |
| **Deploy** | `deploy` | Uploads successful builds to S3 for development builds or prepares release packages [ tests/RunCi.hx:90](). |

### Natural Language to Code Entity Mapping: Build Process

The following diagram maps the conceptual build stages to the specific files and commands executed within the GitHub Actions environment.

```mermaid
graph TD
    subgraph "CI_Build_Logic"
        YAML[".github/workflows/main.yml"]
        MAKE["Makefile / Makefile.win"]
        DUNE["dune"]
    end

    subgraph "Code_Entities"
        HaxeExe["src/haxe.exe"]
        HaxelibExe["extra/haxelib_src/run.c"]
        PackageUnix["package_unix"]
        PackageWin["package_win"]
    end

    YAML -- "invokes" --> MAKE
    MAKE -- "calls" --> DUNE
    DUNE -- "builds" --> HaxeExe
    MAKE -- "compiles" --> HaxelibExe
    MAKE -- "runs" --> PackageUnix
    MAKE -- "runs" --> PackageWin

    style YAML stroke-width:2px
    style MAKE stroke-width:2px
    style DUNE stroke-width:2px
```
**Sources:** [ .github/workflows/main.yml:42-53](), [ .github/workflows/main.yml:107-117](), [ Makefile:68-70](), [ Makefile:105-110](), [ Makefile.win:62-76]()

---

## The RunCi Test Runner

`RunCi` is a custom test orchestration framework written in Haxe, located in `tests/RunCi.hx`. It abstracts the complexity of setting up environment-specific dependencies for different Haxe targets.

### Execution Flow
When the CI job starts a test phase, it calls `haxe RunCi.hxml` followed by `neko RunCi.n [target]` [ tests/RunCi.hx:11-27]().

1.  **Target Selection**: Parses command line arguments or the `TEST` environment variable to determine which targets to exercise (e.g., `macro`, `js`, `hl`, `cpp`) [ tests/RunCi.hx:14-27]().
2.  **Dependency Management**: Each target module (e.g., `runci.targets.Hl`) handles its own system dependencies. For example, `Hl.hx` clones the HashLink repository, builds it via CMake, and installs required Linux packages like `libpng-dev` [ tests/runci/targets/Hl.hx:30-78]().
3.  **Test Execution**: Navigates to the relevant test directory (usually `tests/unit`) and executes the Haxe compiler using the freshly built binary [ tests/RunCi.hx:46-81]().
4.  **Reporting**: Uses `successMsg` and `failMsg` to provide formatted feedback to the CI console [ tests/RunCi.hx:83-87]().

### RunCi Entity Relationship Diagram

This diagram shows how `RunCi.hx` interacts with target-specific classes to manage the lifecycle of a test run.

```mermaid
classDiagram
    class RunCi {
        +main()
        +parseTargetArg()
    }
    class TestTarget {
        <<enumeration>>
        Macro
        Js
        Hl
        Cpp
        Php
    }
    class HlTarget ["runci.targets.Hl"] {
        +getHlDependencies()
        +run(testArgs, haxeArgs)
        +buildAndRunHlc()
    }
    class LuaTarget ["runci.targets.Lua"] {
        +getLuaDependencies()
        +run(args)
        +installLib()
    }

    RunCi --> TestTarget : "switches on"
    RunCi ..> HlTarget : "invokes"
    RunCi ..> LuaTarget : "invokes"
    HlTarget --|> System : "uses runci.System"
    LuaTarget --|> System : "uses runci.System"
```
**Sources:** [ tests/RunCi.hx:10-92](), [ tests/runci/targets/Hl.hx:10-196](), [ tests/runci/targets/Lua.hx:8-167](), [ tests/runci/System.hx:1-20]()

---

## Artifact and Package Management

The pipeline produces several types of artifacts for every successful build on the `main` branch:

### Binary Distributions
The `Makefile` and `Makefile.win` define packaging targets that bundle the compiler, standard library, and licenses into compressed archives.
*   **Unix**: `package_unix` creates a `.tar.gz` containing `haxe`, `haxelib`, and the `std` directory [ Makefile:154-163]().
*   **Windows**: `package_win` creates a `.zip` and includes necessary DLLs (zlib, pcre2, mbedtls) detected via `cygcheck` [ Makefile.win:45-50](), [ Makefile.win:62-76]().
*   **Installers**: The pipeline builds Windows `.exe` installers using NSIS [ Makefile.win:91-114]() and macOS `.pkg` installers [ Makefile:192-210]().

### Documentation (xmldoc)
The `linux-build` job triggers the `xmldoc` target [ .github/workflows/main.yml:130-134](). This process:
1.  Installs `hxcpp` and `hxjava` via haxelib [ Makefile:168-171]().
2.  Runs `haxe doc.hxml` to generate XML representations of the standard library [ Makefile:172]().
3.  Creates an `info.json` containing the commit SHA and branch name for the documentation viewer [ .github/workflows/main.yml:135-141]().

---

## Target-Specific CI Logic

### HashLink (HL)
The HL test suite covers both the JIT and HashLink/C (HLC) compilation paths.
*   **JIT**: Compiles to `.hl` and runs via the `hl` interpreter [ tests/runci/targets/Hl.hx:128-131]().
*   **HLC**: Compiles to `.c`, then uses `gcc` or `clang` to produce a native executable, linking against `libhl` and extensions like `fmt.hdll` [ tests/runci/targets/Hl.hx:87-111]().

### Lua
The Lua pipeline tests against multiple versions (5.1, 5.2, 5.3, 5.4 and JIT) using `hererocks` to manage environments [ tests/runci/targets/Lua.hx:93-109](). It installs dependencies like `luasocket`, `luasec`, and `luv` via `luarocks` before running the unit tests [ tests/runci/targets/Lua.hx:136-148]().

### PHP
The PHP pipeline ensures compatibility with PHP 7.0+ [ tests/runci/targets/Php.hx:46-47](). It manages extensions like `mbstring` and `sqlite3` via `apt` on Linux [ tests/runci/targets/Php.hx:60-61]() and uses `cinst` (Chocolatey) on Windows [ tests/runci/targets/Php.hx:65](). It tests various `php-prefix` configurations to ensure namespace isolation works correctly [ tests/runci/targets/Php.hx:81-84]().

### JavaScript
The JS target includes specialized testing for browser compatibility. `RunSauceLabs.hx` is used to orchestrate testing across various browsers (IE 10/11, Chrome, Firefox, Safari) using the SauceLabs automated testing platform [ tests/unit/src/RunSauceLabs.hx:67-108]().

| Feature | Implementation |
| :--- | :--- |
| **Compiler Build** | `dune build src/haxe.exe` [ Makefile:69]() |
| **Haxelib Build** | `haxe client.hxml` in `extra/haxelib_src` [ Makefile:107]() |
| **Unit Testing** | `utest` library [ tests/RunCi.hx:47]() |
| **Deployment** | `runci.Deployment.deploy()` [ tests/RunCi.hx:90]() |

**Sources:** [ Makefile:68-71](), [ Makefile:154-163](), [ Makefile.win:91-114](), [ tests/RunCi.hx:46-91](), [ tests/runci/targets/Hl.hx:87-137](), [ tests/runci/targets/Lua.hx:93-165](), [ tests/runci/targets/Php.hx:45-101](), [ tests/unit/src/RunSauceLabs.hx:30-54]()

---

# Page: Unit and System Tests

# Unit and System Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [src/optimization/analyzerConfig.ml](src/optimization/analyzerConfig.ml)
- [src/typing/nullSafety.ml](src/typing/nullSafety.ml)
- [std/haxe/coro/context/Context.hx](std/haxe/coro/context/Context.hx)
- [std/php/Lib.hx](std/php/Lib.hx)
- [tests/README.md](tests/README.md)
- [tests/RunCi.hxml](tests/RunCi.hxml)
- [tests/misc/cpp/projects/Pull12231/Main.hx](tests/misc/cpp/projects/Pull12231/Main.hx)
- [tests/misc/cpp/projects/Pull12231/compile-fail.hxml.disabled](tests/misc/cpp/projects/Pull12231/compile-fail.hxml.disabled)
- [tests/misc/cpp/projects/Pull12231/compile-fail.hxml.stderr](tests/misc/cpp/projects/Pull12231/compile-fail.hxml.stderr)
- [tests/nullsafety/src/Validator.hx](tests/nullsafety/src/Validator.hx)
- [tests/nullsafety/src/cases/TestConstructorThis.hx](tests/nullsafety/src/cases/TestConstructorThis.hx)
- [tests/nullsafety/src/cases/TestLoose.hx](tests/nullsafety/src/cases/TestLoose.hx)
- [tests/nullsafety/src/cases/TestNonNullable.hx](tests/nullsafety/src/cases/TestNonNullable.hx)
- [tests/nullsafety/src/cases/TestStrict.hx](tests/nullsafety/src/cases/TestStrict.hx)
- [tests/nullsafety/src/cases/TestTypeParameters.hx](tests/nullsafety/src/cases/TestTypeParameters.hx)
- [tests/nullsafety/test.hxml](tests/nullsafety/test.hxml)
- [tests/optimization/run.hxml](tests/optimization/run.hxml)
- [tests/optimization/src/Macro.hx](tests/optimization/src/Macro.hx)
- [tests/optimization/src/Test.hx](tests/optimization/src/Test.hx)
- [tests/optimization/src/TestNullChecker.hx](tests/optimization/src/TestNullChecker.hx)
- [tests/optimization/src/issues/Issue2236.hx](tests/optimization/src/issues/Issue2236.hx)
- [tests/optimization/src/issues/Issue3713.hx](tests/optimization/src/issues/Issue3713.hx)
- [tests/optimization/testopt.hxproj](tests/optimization/testopt.hxproj)
- [tests/runci/TestTarget.hx](tests/runci/TestTarget.hx)
- [tests/sys/compile.hxml](tests/sys/compile.hxml)
- [tests/sys/gen_test_res.py](tests/sys/gen_test_res.py)
- [tests/sys/run.hxml](tests/sys/run.hxml)
- [tests/sys/src/ExitCode.hx](tests/sys/src/ExitCode.hx)
- [tests/sys/src/FileNames.hx](tests/sys/src/FileNames.hx)
- [tests/sys/src/TestArguments.hx](tests/sys/src/TestArguments.hx)
- [tests/sys/src/TestCommandBase.hx](tests/sys/src/TestCommandBase.hx)
- [tests/sys/src/TestSys.hx](tests/sys/src/TestSys.hx)
- [tests/sys/src/TestUnicode.hx](tests/sys/src/TestUnicode.hx)
- [tests/sys/src/UtilityProcess.hx](tests/sys/src/UtilityProcess.hx)
- [tests/sys/src/io/TestProcess.hx](tests/sys/src/io/TestProcess.hx)
- [tests/unit/compile-each.hxml](tests/unit/compile-each.hxml)
- [tests/unit/compile.hxml](tests/unit/compile.hxml)
- [tests/unit/res2.bin](tests/unit/res2.bin)
- [tests/unit/src/unit/TestJson.hx](tests/unit/src/unit/TestJson.hx)
- [tests/unit/src/unit/TestMain.hx](tests/unit/src/unit/TestMain.hx)
- [tests/unit/src/unit/TestResource.hx](tests/unit/src/unit/TestResource.hx)
- [tests/unit/src/unit/issues/Issue12600.hx](tests/unit/src/unit/issues/Issue12600.hx)

</details>



The Haxe compiler repository maintains an extensive testing infrastructure to ensure stability across its numerous backends and features. This includes unit tests for the standard library and language features, system tests for platform-specific APIs, null safety verification, and specialized tests for optimization and IDE services.

## Unit Test Framework

The primary unit test suite is located in `tests/unit` and utilizes the `utest` library to verify language semantics and standard library consistency across all targets.

### Implementation and Structure
The entry point for unit tests is `unit.TestMain.main` [tests/unit/src/unit/TestMain.hx:12-150](). It initializes the test runner and aggregates various test cases covering different aspects of the language:
*   **Core Semantics**: `TestOps`, `TestLocals`, `TestCasts`, `TestMatch`, and `TestGADT` [tests/unit/src/unit/TestMain.hx:34-72]().
*   **Standard Library**: `TestBytes`, `TestIO`, `TestJson`, `TestReflect`, and `TestSerialize` [tests/unit/src/unit/TestMain.hx:39-51]().
*   **Target Specifics**: Target-specific tests like `TestJava`, `TestLua`, `TestPython`, `TestHL`, and `TestPhp` are conditionally included based on the compilation target [tests/unit/src/unit/TestMain.hx:74-88]().

The test suite also dynamically loads classes from specific directories to track regressions:
*   `TestIssues.addIssueClasses` [tests/unit/src/unit/TestMain.hx:112-113]() loads tests from `src/unit/issues` and `src/unit/hxcpp_issues`.
*   `TestIssues.addTestClasses` [tests/unit/src/unit/TestMain.hx:111]() loads tests from `src/unit/teststd`.

### Data Flow: Unit Test Execution
The `utest.Runner` executes the added cases [tests/unit/src/unit/TestMain.hx:115-118](). For targets like JavaScript, it integrates with the browser DOM to report results [tests/unit/src/unit/TestMain.hx:13-22](). Results are monitored via `runner.onProgress` to determine the overall success state [tests/unit/src/unit/TestMain.hx:123-138]().

**Sources:** [tests/unit/src/unit/TestMain.hx:1-150](), [tests/unit/compile.hxml:1-14](), [tests/unit/compile-each.hxml:1-14]()

## System Tests (Sys Tests)

System tests verify the `sys` package APIs, which interact directly with the operating system (File System, Processes, Environment).

### Key Components
*   **Environment and CWD**: `TestSys` verifies `Sys.environment()`, `Sys.putEnv()`, and working directory manipulation via `Sys.setCwd` [tests/sys/src/TestSys.hx:8-39, 143-153]().
*   **Process Handling**: `TestCommandBase` and `TestArguments` ensure that command-line arguments are correctly escaped and passed to subprocesses across different shells and OSs [tests/sys/src/TestCommandBase.hx:12-50](), [tests/sys/src/TestArguments.hx:10-67]().
*   **Unicode Support**: `TestUnicode` validates that the filesystem correctly handles various Unicode sequences (NFC/NFD normalization) for filenames and paths [tests/sys/src/TestUnicode.hx:46-115](). It uses `UnicodeSequences` to generate valid filenames for testing [tests/sys/src/TestUnicode.hx:53]().

### Test Command Execution
System tests often involve running a "utility process" to check if environment variables or arguments survived the transition to a child process.

**Sys Test Infrastructure Diagram**
```mermaid
graph TD
    subgraph "Test Runner Space"
        TM["TestSys.hx"]
        TCB["TestCommandBase.hx"]
        TA["TestArguments.hx"]
    end

    subgraph "Execution Space"
        UP["UtilityProcess.hx"]
        SYS["Sys.command / sys.io.Process"]
    end

    TM -->|calls| TCB
    TCB -->|invokes| SYS
    SYS -->|spawns| UP
    UP -->|returns exit code| SYS
    SYS -->|asserts| TM
    TA -->|verifies| SYS
```
**Sources:** [tests/sys/src/TestSys.hx:1-155](), [tests/sys/src/TestCommandBase.hx:1-157](), [tests/sys/src/TestUnicode.hx:1-217](), [tests/sys/src/TestArguments.hx:1-123]()

## Null Safety Tests

Null safety is verified through a dedicated suite in `tests/nullsafety`. Unlike standard unit tests, these tests check for *compile-time* errors or warnings.

### Implementation
The infrastructure uses a `Validator` macro to check if specific expressions correctly trigger null safety errors [tests/nullsafety/src/cases/TestStrict.hx:3-4]().
*   **Modes**: Tests cover `Loose` and `Strict` modes, and verify that `@:nullSafety(Off)` is respected [tests/nullsafety/src/cases/TestStrict.hx:53-88]().
*   **Validation**: The `shouldFail` method is used within test cases to mark code that the compiler's null safety pass should flag [tests/nullsafety/src/cases/TestStrict.hx:159-163]().

### Internal Logic
The compiler's null safety logic resides in `src/typing/nullSafety.ml`. It tracks the "nullability" of subjects (locals, fields, `this`) [src/typing/nullSafety.ml:146-176](). It uses `safety_report` to accumulate `sr_errors` and `sr_warnings` during the typing phase [src/typing/nullSafety.ml:20-23]().

**Null Safety Code Association**
```mermaid
graph LR
    subgraph "OCaml Compiler Logic"
        NS["nullSafety.ml"]
        GET_SUB["get_subject"]
        IS_NULLABLE["is_nullable_type"]
        REPORT["safety_report"]
    end

    subgraph "Haxe Test Cases"
        TS["TestStrict.hx"]
        TL["TestLoose.hx"]
        VAL["Validator.hx (Macro)"]
    end

    TS -->|uses| VAL
    VAL -->|triggers compiler pass| NS
    NS -->|calls| GET_SUB
    NS -->|checks| IS_NULLABLE
    NS -->|populates| REPORT
```
**Sources:** [src/typing/nullSafety.ml:6-195](), [tests/nullsafety/src/cases/TestStrict.hx:1-287]()

## Optimization Tests

Optimization tests verify the analyzer's ability to simplify code, remove dead branches, and inline structures.

### Implementation
Located in `tests/optimization`, these tests use `@:js` metadata to define the expected JavaScript output for a given Haxe function [tests/optimization/src/Test.hx:45-48]().
*   **Analyzer Passes**: Tests verify constant folding (`testConstMath`), constructor inlining (`testInlineCtor1`), and switch simplification (`testSwitch1`) [tests/optimization/src/Test.hx:49-61, 208-215]().
*   **DCE Verification**: Dead Code Elimination is verified by ensuring certain expressions are removed from the final output [tests/optimization/src/Test.hx:38-43]().

**Sources:** [tests/optimization/src/Test.hx:1-231]()

## Display and Server Tests

These tests ensure that the compiler's IDE integration features (completion, hover, goto-definition) work correctly, especially when the compilation server is involved.

### Display Tests
Located in `tests/display`, these tests use a specialized DSL within comments to define test positions and expected results.
*   **Functionality**: Tests cover type identification, position lookup, and usage tracking.
*   **Implementation**: `DisplayTestCase` (the base class) parses the metadata in the test file comments and executes JSON-RPC requests against the compiler in display mode.

### Server Tests
The server tests verify the compilation server's caching and invalidation logic. They simulate sequences of edits to files and ensure that:
1.  Only modified modules are re-typed.
2.  Dependency tracking correctly invalidates downstream modules.
3.  The HXB (Haxe Binary) format correctly preserves module state between runs.

**Sources:** [tests/README.md:1-40](), [tests/sys/src/TestArguments.hx:69-100]()

## Summary Table of Test Suites

| Suite | Location | Purpose | Key Tool/Class |
| :--- | :--- | :--- | :--- |
| **Unit** | `tests/unit` | Language & StdLib consistency | `utest.Runner`, `unit.TestMain` |
| **Sys** | `tests/sys` | OS-level API verification | `TestCommandBase`, `UtilityProcess` |
| **Null Safety** | `tests/nullsafety` | Static analysis verification | `Validator` macro, `nullSafety.ml` |
| **Optimization** | `tests/optimization` | DCE and analyzer verification | `@:js` expected output check |
| **Display** | `tests/display` | IDE/Language Server features | `DisplayTestCase`, `JSON-RPC` |

**Sources:** [tests/unit/compile.hxml:1-14](), [tests/sys/run.hxml:1-5](), [tests/nullsafety/test.hxml:1-18](), [tests/optimization/run.hxml:1-5]()

---

# Page: Plugins and Extensions

# Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-json/meta.json](src-json/meta.json)
- [src/macro/eval/evalContext.ml](src/macro/eval/evalContext.ml)
- [src/macro/eval/evalDebug.ml](src/macro/eval/evalDebug.ml)
- [src/macro/eval/evalDebugMisc.ml](src/macro/eval/evalDebugMisc.ml)
- [src/macro/eval/evalDebugSocket.ml](src/macro/eval/evalDebugSocket.ml)
- [src/macro/eval/evalDecode.ml](src/macro/eval/evalDecode.ml)
- [src/macro/eval/evalEmitter.ml](src/macro/eval/evalEmitter.ml)
- [src/macro/eval/evalEncode.ml](src/macro/eval/evalEncode.ml)
- [src/macro/eval/evalExceptions.ml](src/macro/eval/evalExceptions.ml)
- [src/macro/eval/evalHash.ml](src/macro/eval/evalHash.ml)
- [src/macro/eval/evalJit.ml](src/macro/eval/evalJit.ml)
- [src/macro/eval/evalMain.ml](src/macro/eval/evalMain.ml)
- [src/macro/eval/evalMisc.ml](src/macro/eval/evalMisc.ml)
- [src/macro/eval/evalPrinting.ml](src/macro/eval/evalPrinting.ml)
- [src/macro/eval/evalPrototype.ml](src/macro/eval/evalPrototype.ml)
- [src/macro/eval/evalStdLib.ml](src/macro/eval/evalStdLib.ml)
- [src/macro/eval/evalString.ml](src/macro/eval/evalString.ml)
- [src/macro/eval/evalValue.ml](src/macro/eval/evalValue.ml)

</details>



The Haxe compiler provides a robust system for extending its functionality through external plugins and built-in configuration mechanisms. The primary extension point is the **Eval Plugin** system, which allows OCaml-based code to be loaded into the compiler's internal macro interpreter (`eval`). Additionally, the compiler's behavior is extended and configured via a comprehensive system of **Defines** and **Metadata**.

## Eval Plugin System

The Eval plugin system allows developers to write OCaml extensions that interface directly with the Haxe macro interpreter. This is primarily used to expose native system capabilities (like `Luv` for I/O or `Pcre2` for regex) or high-performance OCaml logic to Haxe macros.

### Plugin Loading API
Plugins are loaded at runtime using the `eval.vm.Context.loadPlugin` API. This mechanism allows the compiler to dynamically link OCaml shared libraries and register new native functions into the `eval` environment. The standard library initialization for `eval` is handled in `EvalStdLib`, which sets up built-in OCaml-backed classes like `String`, `Array`, and `eval.Vector` [src/macro/eval/evalStdLib.ml:45-90]().

### OCaml-Haxe Interoperability
The bridge between OCaml and Haxe's `eval` interpreter relies on critical modules for value conversion and environment management:
*   **EvalValue**: Defines the core `value` type, including `VInstance`, `VFunction`, and `VPrototype` [src/macro/eval/evalValue.ml:189-210]().
*   **EvalEncode**: Converts OCaml values and structures into `EvalValue.value` types that the interpreter can process [src/macro/eval/evalEncode.ml:1-20]().
*   **EvalDecode**: Extracts OCaml data from Haxe interpreter values [src/macro/eval/evalDecode.ml:1-20]().
*   **EvalHash**: Manages the hashing of field names and paths to allow fast lookup within the interpreter [src/macro/eval/evalHash.ml:24-30]().

### Architecture Diagram: Plugin Execution Flow
The following diagram illustrates how a Haxe macro call triggers a plugin function through the `eval` JIT and Emitter layers.

**Plugin Call Stack**
```mermaid
graph TD
    subgraph "Haxe Macro Space"
        H["Haxe Macro Code"]
    end

    subgraph "Compiler Internal (eval)"
        JIT["evalJit.ml (jit_expr)"]
        EMIT["evalEmitter.ml (apply)"]
        CTX["evalContext.ml (env)"]
    end

    subgraph "OCaml Plugin Space"
        DEC["EvalDecode (v -> OCaml)"]
        PLG["Plugin Logic (OCaml)"]
        ENC["EvalEncode (OCaml -> v)"]
    end

    H -->|"calls native method"| JIT
    JIT -->|"generates exec function"| EMIT
    EMIT -->|"executes"| DEC
    DEC --> PLG
    PLG --> ENC
    ENC -->|"returns EvalValue.value"| CTX
```
**Sources:** [src/macro/eval/evalJit.ml:194-200](), [src/macro/eval/evalEmitter.ml:75-80](), [src/macro/eval/evalContext.ml:91-113]().

For details on implementing OCaml plugins and value conversion, see [Plugin Architecture](#10.1).

---

## Compiler Defines and Metadata

The compiler uses a structured JSON-based system to define available flags and metadata. This ensures consistency between the compiler's internal logic and the documentation/IDE services.

### Compiler Defines
Defines (passed via `-D`) control various aspects of the compilation process, such as target versions, optimization levels, and debugging features.
*   **Registry**: All supported defines are listed in `src-json/define.json`.
*   **Access**: Within the compiler, these are accessed via the `Common.context.defines` map. For example, `eval` checks for `Define.EvalDebugger` to initialize its debug socket [src/macro/eval/evalMain.ml:54-65]().

### Metadata
Metadata (annotated with `@:`) allows developers to provide hints to the compiler regarding type handling, optimization (e.g., `@:keep`), or target-specific behavior.
*   **Registry**: All supported metadata entries are listed in `src-json/meta.json` [src-json/meta.json:1-150]().
*   **Processing**: Metadata is handled during the typing and optimization phases. In the `eval` interpreter, metadata is converted to a Haxe-accessible object via `Texpr.build_metadata` and attached to prototypes [src/macro/eval/evalPrototype.ml:181-185]().

### Entity Mapping: Configuration to Code
This diagram shows how JSON-defined configurations map to the internal `Common` context and the `eval` environment.

**Configuration Mapping**
```mermaid
graph LR
    subgraph "JSON Definitions"
        D_JSON["define.json"]
        M_JSON["meta.json"]
    end

    subgraph "Compiler Logic"
        COM["Common.context"]
        DEF["Define.t (OCaml GADT)"]
        META["Meta.t (OCaml GADT)"]
    end

    subgraph "Macro Interpreter"
        E_MAIN["evalMain.ml (GlobalState)"]
        E_PROTO["evalPrototype.ml (create_static_prototype)"]
    end

    D_JSON -.->|"generates"| DEF
    M_JSON -.->|"generates"| META
    DEF -->|"stored in"| COM
    COM -->|"read by"| E_MAIN
    META -->|"processed by"| E_PROTO
```
**Sources:** [src/macro/eval/evalMain.ml:38-53](), [src/macro/eval/evalPrototype.ml:178-185](), [src-json/meta.json:1-20]().

For details on the JSON structure and how to add new flags, see [Compiler Defines and Metadata](#10.2).

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macro/eval/evalContext.ml](src/macro/eval/evalContext.ml)
- [src/macro/eval/evalDebug.ml](src/macro/eval/evalDebug.ml)
- [src/macro/eval/evalDebugMisc.ml](src/macro/eval/evalDebugMisc.ml)
- [src/macro/eval/evalDebugSocket.ml](src/macro/eval/evalDebugSocket.ml)
- [src/macro/eval/evalDecode.ml](src/macro/eval/evalDecode.ml)
- [src/macro/eval/evalEmitter.ml](src/macro/eval/evalEmitter.ml)
- [src/macro/eval/evalEncode.ml](src/macro/eval/evalEncode.ml)
- [src/macro/eval/evalExceptions.ml](src/macro/eval/evalExceptions.ml)
- [src/macro/eval/evalHash.ml](src/macro/eval/evalHash.ml)
- [src/macro/eval/evalJit.ml](src/macro/eval/evalJit.ml)
- [src/macro/eval/evalMain.ml](src/macro/eval/evalMain.ml)
- [src/macro/eval/evalMisc.ml](src/macro/eval/evalMisc.ml)
- [src/macro/eval/evalPrinting.ml](src/macro/eval/evalPrinting.ml)
- [src/macro/eval/evalPrototype.ml](src/macro/eval/evalPrototype.ml)
- [src/macro/eval/evalStdLib.ml](src/macro/eval/evalStdLib.ml)
- [src/macro/eval/evalString.ml](src/macro/eval/evalString.ml)
- [src/macro/eval/evalValue.ml](src/macro/eval/evalValue.ml)

</details>



The Haxe compiler supports a plugin architecture primarily through its internal macro interpreter, **Eval**. This system allows OCaml-based extensions to interface with the Haxe compilation process, providing high-performance alternatives to standard Haxe macros and enabling deep integration with the compiler's internal data structures.

## OCaml Plugin Interface

Plugins in Haxe are typically implemented as OCaml modules that are loaded into the `eval` interpreter. The core of this integration lies in the ability to map Haxe values to OCaml values and vice-versa, and to register OCaml functions as "built-ins" that Haxe code (macros or interpreter-mode code) can invoke.

The `eval` system maintains a global state for these built-ins, divided into static and instance-based functions.

### Data Structures for Registration
The `builtins` type in `EvalContext` defines how OCaml functions are stored for lookup by the interpreter:

| Field | Type | Description |
| :--- | :--- | :--- |
| `instance_builtins` | `(int * value) list IntMap.t` | Maps a class path hash to a list of (field name hash, value) for instance methods. |
| `static_builtins` | `(int * value) list IntMap.t` | Maps a class path hash to a list of (field name hash, value) for static methods. |
| `constructor_builtins` | `(value list -> value) IntHashtbl.t` | Custom OCaml constructors for specific Haxe classes. |
| `empty_constructor_builtins` | `(unit -> value) IntHashtbl.t` | Optimized constructors for instances requiring no arguments. |

Sources: [src/macro/eval/evalContext.ml:164-169]()

## Value Conversion: EvalEncode and EvalDecode

To facilitate communication between the Haxe interpreter and OCaml plugins, the compiler provides two primary modules for value conversion: `EvalEncode` and `EvalDecode`.

### EvalEncode (OCaml to Haxe)
`EvalEncode` converts OCaml internal representations into `EvalValue.value` types that the Haxe interpreter understands.
- `vint32`: Wraps an OCaml `int32` into a Haxe `Int` [src/macro/eval/evalValue.ml:193]().
- `vstring`: Wraps an OCaml string into a Haxe `String` [src/macro/eval/evalValue.ml:198]().
- `encode_obj`: Creates a Haxe anonymous object from a list of hashed keys and values [src/macro/eval/evalValue.ml:196]().
- `encode_instance`: Creates a Haxe class instance [src/macro/eval/evalValue.ml:197]().

Sources: [src/macro/eval/evalValue.ml:189-209](), [src/macro/eval/evalEncode.ml:1-50]()

### EvalDecode (Haxe to OCaml)
`EvalDecode` performs the inverse, extracting OCaml data from `EvalValue.value`.
- `decode_int`: Extracts an integer [src/macro/eval/evalEmitter.ml:52-56]().
- `decode_vstring`: Extracts the underlying UTF-8 string from a Haxe string.
- `decode_varray`: Extracts the OCaml array backing a Haxe `Array` [src/macro/eval/evalStdLib.ml:61]().

Sources: [src/macro/eval/evalEmitter.ml:33-60](), [src/macro/eval/evalStdLib.ml:50-63](), [src/macro/eval/evalDecode.ml:1-50]()

### Conversion Data Flow
The following diagram illustrates the flow of data when a Haxe macro calls a plugin-defined OCaml function.

**Data Conversion Pipeline**
```mermaid
graph LR
    subgraph "Haxe Environment"
        HValue["EvalValue.value"]
    end

    subgraph "Conversion Layer"
        Dec["EvalDecode.decode_*"]
        Enc["EvalEncode.encode_*"]
    end

    subgraph "OCaml Plugin Space"
        Native["OCaml Native Types"]
        PluginFn["Plugin Logic"]
    end

    HValue -->|"Argument"| Dec
    Dec --> Native
    Native --> PluginFn
    PluginFn --> Native
    Native --> Enc
    Enc -->|"Return Value"| HValue
```
Sources: [src/macro/eval/evalStdLib.ml:50-63](), [src/macro/eval/evalEmitter.ml:33-60]()

## Plugin Registration and Execution

Plugins are registered during the initialization of the `eval` standard library. The `EvalStdLib` module populates the `builtins` structure, which is then utilized by `EvalPrototype` when building class representations.

### Registration Process
1. **Initialization**: The `EvalMain.create` function initializes the standard library if it hasn't been loaded [src/macro/eval/evalMain.ml:38-50]().
2. **Prototype Building**: When `EvalPrototype.PrototypeBuilder.finalize` is called for a Haxe class, it looks up registered built-ins for that class's path hash from the `builtins` context [src/macro/eval/evalPrototype.ml:107-117]().
3. **Injection**: The OCaml functions are injected into the `pfields` (static) or `pinstance_fields` (instance) arrays of the `vprototype` [src/macro/eval/evalPrototype.ml:149-159]().

### Execution Logic
When the interpreter encounters a field access or call to a plugin-defined function, the `EvalEmitter` or `EvalField` modules resolve the field to the OCaml function wrapped in a `VFunction`.

**Plugin Function Dispatch**
```mermaid
graph TD
    subgraph "evalMain.ml"
        Create["create context"]
    end

    subgraph "evalStdLib.ml"
        InitLib["init_standard_library"]
    end

    subgraph "evalPrototype.ml"
        Builder["PrototypeBuilder.finalize"]
        Inject["Inject OCaml Builtins into pfields"]
    end

    subgraph "evalField.ml"
        Lookup["field_raise / proto_field_raise"]
    end

    Create --> InitLib
    InitLib -->|"Register in"| Builtins["EvalContext.builtins"]
    Builder -->|"Lookup"| Builtins
    Builder --> Inject
    Inject -->|"Populate"| VProto["EvalValue.vprototype"]
    Lookup -->|"Extract VFunction"| VProto
```
Sources: [src/macro/eval/evalMain.ml:40-53](), [src/macro/eval/evalPrototype.ml:107-117](), [src/macro/eval/evalField.ml:1-100]()

## The Eval Standard Library (Example Plugin)

The `EvalStdLib` module serves as the primary example of the plugin architecture. It implements core Haxe types like `Array`, `String`, and `Vector` using optimized OCaml functions.

### Example: `StdArray.push`
The implementation of `Array.push` in OCaml demonstrates the use of `vifun1` (a helper for functions taking one argument) and the conversion between Haxe and OCaml types.

```ocaml
(* Simplified representation of Array.push implementation in evalStdLib.ml *)
let push = vifun1 (fun vthis v ->
    let this = this vthis in (* Extracts OCaml EvalArray *)
    vint32 (Int32.of_int (EvalArray.push this v)) (* Returns encoded Int32 *)
)
```
Sources: [src/macro/eval/evalStdLib.ml:179-182]()

### Key Built-in Modules
- **StdArray**: OCaml implementations for `concat`, `copy`, `filter`, `indexOf`, `push`, etc. [src/macro/eval/evalStdLib.ml:88-243]().
- **StdEvalVector**: Native support for the `eval.Vector` type, providing high-performance array-like access [src/macro/eval/evalStdLib.ml:45-86]().
- **EvalLuv**: Integration with the `Luv` (libuv) library for asynchronous I/O, networking, and file system operations [src/macro/eval/evalValue.ml:156-187]().

## Debugger Integration

Plugins can also interact with the Haxe Eval debugger. The `EvalDebugSocket` and `EvalDebugMisc` modules provide tools for plugins to inspect the call stack, resolve variables by name, and manage breakpoints within the interpreted environment.

- **Variable Resolution**: `get_variable` searches through local scopes and capture infos [src/macro/eval/evalDebugMisc.ml:119-128]().
- **JSON-RPC**: The debugger communicates via JSON-RPC, converting internal `EvalValue.value` objects into JSON representations for IDEs [src/macro/eval/evalDebugSocket.ml:43-63]().
- **Stack Inspection**: `get_call_stack_envs` allows the debugger to retrieve the current execution context for all frames in the stack [src/macro/eval/evalDebugSocket.ml:158-164]().

Sources: [src/macro/eval/evalDebugMisc.ml:119-128](), [src/macro/eval/evalDebugSocket.ml:43-63](), [src/macro/eval/evalDebugSocket.ml:158-164]()

---

# Page: Compiler Defines and Metadata

# Compiler Defines and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-json/define.json](src-json/define.json)
- [src-json/meta.json](src-json/meta.json)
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
- [src/core/meta.ml](src/core/meta.ml)
- [src/generators/gctx.ml](src/generators/gctx.ml)
- [src/prebuild.ml](src/prebuild.ml)
- [std/haxe/display/Display.hx](std/haxe/display/Display.hx)
- [tests/display/src/cases/Issue8712.hx](tests/display/src/cases/Issue8712.hx)

</details>



The Haxe compiler uses a centralized configuration system for managing compilation flags (defines) and code annotations (metadata). These systems are defined using JSON schemas which are then used to generate OCaml source code during the prebuild stage. This ensures that the compiler, documentation, and IDE services share a single source of truth.

## System Architecture

The workflow for defines and metadata involves three main stages: definition in JSON, OCaml code generation via a prebuild tool, and runtime management within the compiler context.

### Data Flow and Code Generation

1.  **Definitions**: All standard defines are listed in `src-json/define.json` [src-json/define.json:1-258](), and metadata in `src-json/meta.json` [src-json/meta.json:1-250]().
2.  **Prebuild**: The `src/prebuild.ml` tool parses these JSON files. It generates `src/core/defineList.ml` and `src/core/metaList.ml`, which contain the OCaml types and documentation strings used by the rest of the compiler.
3.  **Core API**: The modules `src/core/define.ml` and `src/core/meta.ml` wrap the generated lists with functional logic for checking, setting, and retrieving values [src/core/define.ml:1-12](), [src/core/meta.ml:1-3]().

### Component Interaction Diagram

This diagram shows how the JSON definitions are transformed into code entities used during the compilation pipeline.

**Define and Metadata Generation Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (JSON)"
        D_JSON["src-json/define.json"]
        M_JSON["src-json/meta.json"]
    end

    subgraph "PrebuildProcess"
        PB["src/prebuild.ml"]
    end

    subgraph "CodeEntitySpace (OCaml)"
        DL["DefineList (Generated)"]
        ML["MetaList (Generated)"]
        DC["src/core/define.ml"]
        MC["src/core/meta.ml"]
        COM["Common.context"]
    end

    D_JSON --> PB
    M_JSON --> PB
    PB --> DL
    PB --> ML
    DL --> DC
    ML --> MC
    DC -->|"values"| COM
    MC -->|"Metadata logic"| COM
```
Sources: [src/core/define.ml:1-12](), [src/core/meta.ml:1-3](), [src/context/common.ml:25-27]().

---

## Compiler Defines

Defines are key-value pairs (usually defaulting to "1") that control conditional compilation (`#if`) and internal compiler behavior. They are stored within the `common` context under the `defines` field [src/context/common.ml:25]().

### Implementation Details
Defines are managed via the `define` record which contains a `PMap` (Persistent Map) of string values [src/core/define.ml:4-7]().

*   **Signature Neutrality**: Some defines (like `dce-debug` or `display`) are marked `signatureNeutral: true` [src-json/define.json:63](), [src-json/define.json:111](). These do not affect the compilation server's context signature, allowing them to be toggled without forcing a full re-compilation of the project [src/core/define.ml:155-172]().
*   **Initialization**: The compiler initializes target-specific defines during the setup phase, such as setting `js_es5` for JavaScript [src/compiler/compiler.ml:119]() or `hxcpp_api_level` for C++ [src/compiler/compiler.ml:130]().

### Key Functions
| Function | Purpose | Location |
| :--- | :--- | :--- |
| `defined` | Checks if a specific define is active in the current context. | [src/core/define.ml:125-126]() |
| `defined_value` | Retrieves the string value associated with a define. | [src/core/define.ml:131-132]() |
| `define_value` | Sets a define to a specific value and invalidates the signature. | [src/core/define.ml:142-143]() |
| `get_signature` | Computes a MD5 hash of all non-neutral defines to identify the compilation context. | [src/core/define.ml:155-172]() |

Sources: [src/core/define.ml:4-172](), [src/compiler/compiler.ml:73-158](), [src-json/define.json:1-258]().

---

## Metadata

Metadata are annotations starting with `@` (or `@:` for compiler-reserved ones) used to provide additional information to the compiler or targets.

### Implementation Details
Metadata is stored as a list of entries, typically associated with types, fields, or expressions.

*   **Internal Metadata**: Metadata marked as `internal: true` in `meta.json` (e.g., `@:accessor` or `@:ast`) is used by internal compiler passes but is hidden from standard documentation and IDE completion [src-json/meta.json:21](), [src-json/meta.json:54](), [src/core/meta.ml:89-99]().
*   **Target Restrictions**: Metadata can be restricted to specific compilation platforms (e.g., `@:abi` for `cpp`) [src-json/meta.json:6-7]() or specific AST targets like `TClass` or `TClassField` [src-json/meta.json:13-14]().

### Metadata Application Logic
This diagram bridges the code entities in `meta.ml` with the AST structures they annotate.

**Metadata Association and Usage**
```mermaid
graph LR
    subgraph "ASTEntities"
        TClass["TClass (Type.t_class)"]
        TField["TClassField (Type.class_field)"]
        TExpr["TExpr (Type.t_expr)"]
    end

    subgraph "MetaModule (src/core/meta.ml)"
        has["Meta.has"]
        get["Meta.get"]
        parse["Meta.parse"]
    end

    subgraph "CompilerLogic"
        DCE["CDceStart/CDceDone"]
        GEN["Generation (generate.ml)"]
    end

    TClass -->|"cl_meta"| has
    TField -->|"cf_meta"| has
    TExpr -->|"@:bypassAccessor"| has
    has -->|"Check @:keep"| DCE
    get -->|"Process @:build"| GEN
```
Sources: [src/core/meta.ml:4-12](), [src/context/common.ml:139-140](), [src/compiler/generate.ml:142-195](), [src-json/meta.json:101-106]().

---

## IDE and Display Integration

The defines and metadata systems are exposed to IDEs via the JSON-RPC display protocol. This allows tools like VS Code to provide auto-completion and documentation hovers for Haxe-specific annotations.

*   **`display/defines`**: Returns the list of all available compiler defines [std/haxe/display/Display.hx:95]().
*   **`display/metadata`**: Returns the list of all registered metadata [std/haxe/display/Display.hx:90]().

The compiler implementation for these requests uses `get_documentation_list` in both `define.ml` and `meta.ml` to format the JSON-sourced data for the IDE [src/core/define.ml:87-99](), [src/core/meta.ml:101-114]().

Sources: [std/haxe/display/Display.hx:90-95](), [src/core/define.ml:87-99](), [src/core/meta.ml:101-114]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/CHANGES.txt](extra/CHANGES.txt)
- [src-json/define.json](src-json/define.json)
- [src/codegen/dump.ml](src/codegen/dump.ml)
- [src/compiler/args.ml](src/compiler/args.ml)
- [src/compiler/compiler.ml](src/compiler/compiler.ml)
- [src/compiler/generate.ml](src/compiler/generate.ml)
- [src/compiler/haxe.ml](src/compiler/haxe.ml)
- [src/compiler/server/server.ml](src/compiler/server/server.ml)
- [src/compiler/server/serverCompilationContext.ml](src/compiler/server/serverCompilationContext.ml)
- [src/context/abstractCast.ml](src/context/abstractCast.ml)
- [src/context/common.ml](src/context/common.ml)
- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/context/parallel.ml](src/context/parallel.ml)
- [src/context/typecore.ml](src/context/typecore.ml)
- [src/core/define.ml](src/core/define.ml)
- [src/core/globals.ml](src/core/globals.ml)
- [src/core/meta.ml](src/core/meta.ml)
- [src/core/texpr.ml](src/core/texpr.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/generators/gctx.ml](src/generators/gctx.ml)
- [src/generators/gencpp.ml](src/generators/gencpp.ml)
- [src/generators/genhl.ml](src/generators/genhl.ml)
- [src/generators/genphp7.ml](src/generators/genphp7.ml)
- [src/generators/genpy.ml](src/generators/genpy.ml)
- [src/generators/genswf9.ml](src/generators/genswf9.ml)
- [src/generators/hl2c.ml](src/generators/hl2c.ml)
- [src/generators/hlcode.ml](src/generators/hlcode.ml)
- [src/generators/hlinterp.ml](src/generators/hlinterp.ml)
- [src/generators/hlopt.ml](src/generators/hlopt.ml)
- [src/macro/eval/evalContext.ml](src/macro/eval/evalContext.ml)
- [src/macro/eval/evalDebug.ml](src/macro/eval/evalDebug.ml)
- [src/macro/eval/evalDebugMisc.ml](src/macro/eval/evalDebugMisc.ml)
- [src/macro/eval/evalDebugSocket.ml](src/macro/eval/evalDebugSocket.ml)
- [src/macro/eval/evalDecode.ml](src/macro/eval/evalDecode.ml)
- [src/macro/eval/evalEmitter.ml](src/macro/eval/evalEmitter.ml)
- [src/macro/eval/evalEncode.ml](src/macro/eval/evalEncode.ml)
- [src/macro/eval/evalExceptions.ml](src/macro/eval/evalExceptions.ml)
- [src/macro/eval/evalHash.ml](src/macro/eval/evalHash.ml)
- [src/macro/eval/evalJit.ml](src/macro/eval/evalJit.ml)
- [src/macro/eval/evalMain.ml](src/macro/eval/evalMain.ml)
- [src/macro/eval/evalMisc.ml](src/macro/eval/evalMisc.ml)
- [src/macro/eval/evalPrinting.ml](src/macro/eval/evalPrinting.ml)
- [src/macro/eval/evalPrototype.ml](src/macro/eval/evalPrototype.ml)
- [src/macro/eval/evalStdLib.ml](src/macro/eval/evalStdLib.ml)
- [src/macro/eval/evalString.ml](src/macro/eval/evalString.ml)
- [src/macro/eval/evalValue.ml](src/macro/eval/evalValue.ml)
- [src/macro/macroApi.ml](src/macro/macroApi.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/inline.ml](src/optimization/inline.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [src/prebuild.ml](src/prebuild.ml)
- [src/typing/callUnification.ml](src/typing/callUnification.ml)
- [src/typing/calls.ml](src/typing/calls.ml)
- [src/typing/fields.ml](src/typing/fields.ml)
- [src/typing/forLoop.ml](src/typing/forLoop.ml)
- [src/typing/generic.ml](src/typing/generic.ml)
- [src/typing/macroContext.ml](src/typing/macroContext.ml)
- [src/typing/matcher.ml](src/typing/matcher.ml)
- [src/typing/operators.ml](src/typing/operators.ml)
- [src/typing/typeload.ml](src/typing/typeload.ml)
- [src/typing/typeloadCheck.ml](src/typing/typeloadCheck.ml)
- [src/typing/typeloadFields.ml](src/typing/typeloadFields.ml)
- [src/typing/typeloadFunction.ml](src/typing/typeloadFunction.ml)
- [src/typing/typeloadModule.ml](src/typing/typeloadModule.ml)
- [src/typing/typer.ml](src/typing/typer.ml)
- [src/typing/typerBase.ml](src/typing/typerBase.ml)
- [src/typing/typerEntry.ml](src/typing/typerEntry.ml)
- [std/eval/vm/Context.hx](std/eval/vm/Context.hx)
- [std/haxe/display/Display.hx](std/haxe/display/Display.hx)
- [std/js/Syntax.hx](std/js/Syntax.hx)
- [std/php/Generator.hx](std/php/Generator.hx)
- [std/php/Syntax.hx](std/php/Syntax.hx)
- [std/php/Syntax.macro.hx](std/php/Syntax.macro.hx)
- [tests/display/src/cases/Issue8712.hx](tests/display/src/cases/Issue8712.hx)
- [tests/hlcode/.gitignore](tests/hlcode/.gitignore)
- [tests/hlcode/compile.hxml](tests/hlcode/compile.hxml)
- [tests/hlcode/src/Macro.hx](tests/hlcode/src/Macro.hx)
- [tests/hlcode/src/Main.hx](tests/hlcode/src/Main.hx)
- [tests/hlcode/src/cases/HlCodeTests.hx](tests/hlcode/src/cases/HlCodeTests.hx)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/TestPhp.hx](tests/unit/src/unit/TestPhp.hx)
- [tests/unit/src/unit/TestSyntaxModule.hx](tests/unit/src/unit/TestSyntaxModule.hx)
- [tests/unit/src/unit/issues/Issue11466.hx](tests/unit/src/unit/issues/Issue11466.hx)
- [tests/unit/src/unit/issues/Issue12239.hx](tests/unit/src/unit/issues/Issue12239.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)
- [tests/unit/src/unit/issues/Issue7590.hx](tests/unit/src/unit/issues/Issue7590.hx)
- [tests/unit/src/unit/issues/Issue8053.hx](tests/unit/src/unit/issues/Issue8053.hx)
- [tests/unit/src/unit/issues/Issue9174.hx](tests/unit/src/unit/issues/Issue9174.hx)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used throughout the Haxe compiler implementation.

## Core Compiler Concepts

### Common.context (`com`)
The central state object for a compilation task. It stores compiler configuration, defines, the module cache, and references to the standard library. In macro contexts, a separate `macro_com` is often used.
*   **Implementation**: `Common.context` class in [src/context/common.ml:223-335]().
*   **Key Fields**: `com.types` (list of typed modules), `com.defines` (active compiler flags), and `com.callbacks` (hooks for various compilation stages defined in `compiler_callbacks` [src/context/common.ml:55-106]()).
*   **Compiler Stages**: Tracked via `compiler_stage` enum (e.g., `CTypingDone`, `CGenerationStart`) [src/context/common.ml:128-144]().

### Typer Context (`ctx`)
The ephemeral state used during the typing phase. It tracks local variables, the current class/field being typed, and the unification stack.
*   **Implementation**: `Typecore.typer` record in [src/context/typecore.ml:191-236]().
*   **Key Functions**: `type_ident_raise` in [src/typing/typer.ml:204-225]() is a primary entry point for resolving identifiers into typed expressions.

### Module and Module Type
A **Module** corresponds to a single `.hx` file. A module contains one or more **Module Types** (Classes, Enums, Typedefs, or Abstracts).
*   **Data Structures**: `module_def` and `module_type` in [src/core/tType.ml:231-275]().
*   **Lookup**: Managed by `module_lut`, which maps paths to module definitions and handles redefinition checks [src/context/common.ml:167-206]().

**Sources**: [src/context/common.ml:55-206](), [src/context/typecore.ml:191-236](), [src/typing/typer.ml:204-225]().

---

## Type System Jargon

### Monomorph (`TMono`)
A type variable that represents a type not yet known. During type inference, monomorphs are "bound" to concrete types via unification.
*   **Implementation**: `TMono` variant of `t` in [src/core/tType.ml:128-131]().
*   **Binding**: Handled in `Monomorph.bind` in [src/core/tType.ml:450-470]().
*   **Spawning**: New monomorphs are created using `spawn_monomorph` in [src/typing/typer.ml:45-46]().

### Unification
The process of checking if two types are compatible or making them compatible by binding monomorphs.
*   **Logic**: Primarily located in [src/core/tUnification.ml:150-500]().
*   **Operators**: `unify_min` is used to find a common supertype for a list of expressions [src/typing/typer.ml:152-158]().

### Follow
The act of stripping away type aliases (`TType`) and resolving monomorphs to see the underlying "real" type.
*   **Implementation**: `follow` function in [src/core/tType.ml:380-405]().

### Abstract Cast
The mechanism by which `abstract` types define implicit conversions to/from other types using `@:to` and `@:from` methods.
*   **Implementation**: [src/context/abstractCast.ml:10-150]().

**Sources**: [src/core/tType.ml:128-470](), [src/typing/typer.ml:45-158]().

---

## Macro & Evaluation System

### Eval (The Interpreter)
The modern OCaml-based interpreter used for running macros and the `eval` target. It uses a JIT-like approach to transform typed expressions into bytecode.
*   **Implementation**: [src/macro/eval/evalMain.ml:1-100]() and [src/macro/eval/evalJit.ml:1-200]().
*   **Value Representation**: `value` type in [src/macro/eval/evalValue.ml:30-100]().

### Encoding / Decoding
The process of converting between Haxe-space values (used by macros) and OCaml-space compiler entities (like `t` or `texpr`).
*   **Logic**: `EvalEncode` [src/macro/eval/evalEncode.ml:1-100]() and `EvalDecode` [src/macro/eval/evalDecode.ml:1-100]().
*   **Safety**: `safe_decode` handles runtime exceptions during value conversion [src/typing/macroContext.ml:42-58]().

**Sources**: [src/typing/macroContext.ml:42-58](), [src/macro/eval/evalValue.ml:30-100]().

---

## Code Generation Terms

### Physical Field
A field that actually exists at runtime in the target language. Some Haxe fields (like those in interfaces or certain abstracts) are not "physical".
*   **Check**: `is_physical_field` in [src/core/tType.ml:560-580]().
*   **Context**: Used in generators like `genhl` to determine if a field requires a slot [src/generators/genhl.ml:156-158]().

### DCE (Dead Code Elimination)
The process of removing unused types and fields. It operates by "marking" used entities starting from the `main` method.
*   **Implementation**: [src/optimization/dce.ml:1-300]().

**Sources**: [src/core/tType.ml:560-580](), [src/generators/genhl.ml:156-158]().

---

## Data Flow Diagrams

### From Source to Typed IR
This diagram maps the natural language steps of "Loading a Type" to the specific OCaml modules and functions responsible for them.

Title: Type Loading Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Code (.hx)"]
        B["Resolution"]
        C["Structure Building"]
        D["Field Typing"]
    end

    subgraph "Code Entity Space"
        E["Parser::parse_module"]
        F["Typeload::load_module"]
        G["TypeloadModule::create_module_types"]
        H["TypeloadFields::type_class_field"]
    end

    A --> E
    E --> F
    F --> B
    B --> G
    G --> C
    C --> H
    H --> D
```
**Sources**: [src/typing/typeload.ml:173-182](), [src/typing/typeloadModule.ml:62-100](), [src/typing/typeloadFields.ml:174-210]().

### Macro Execution Pipeline
Mapping the macro call process to the `Eval` interpreter entities.

Title: Macro Execution Bridge
```mermaid
graph LR
    subgraph "Macro Request"
        M1["@:autoBuild"]
        M2["Context.typeExpr()"]
    end

    subgraph "Eval Interpreter"
        E1["MacroContext::typing_timer"]
        E2["EvalJit::compile"]
        E3["EvalMain::run"]
        E4["EvalEncode::encode_expr"]
    end

    M1 --> E1
    E1 --> E2
    E2 --> E3
    M2 --> E4
    E4 --> E3
```
**Sources**: [src/typing/macroContext.ml:64-97](), [src/macro/eval/evalMain.ml:28-50](), [src/macro/eval/evalJit.ml:50-120]().

---

## Common Abbreviations

| Abbreviation | Full Name | Description | Pointer |
| :--- | :--- | :--- | :--- |
| **AST** | Abstract Syntax Tree | The raw tree produced by the parser. | [src/syntax/ast.ml]() |
| **T-AST / IR** | Typed AST | The tree after type checking and inference. | [src/core/tType.ml]() |
| **DCE** | Dead Code Elimination | Removal of unreachable code. | [src/optimization/dce.ml]() |
| **JIT** | Just-In-Time | Refers to the `eval` interpreter's execution mode. | [src/macro/eval/evalJit.ml]() |
| **HXB** | Haxe Binary | Binary serialization format for modules/caching. | [src/context/common.ml:207-212]() |

**Sources**: [src/syntax/ast.ml:1-50](), [src/core/tType.ml:1-100](), [src/optimization/dce.ml:1-50](), [src/macro/eval/evalJit.ml:1-30](), [src/context/common.ml:207-212]().