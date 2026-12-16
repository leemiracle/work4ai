<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 1 Crystal Language Overview · fetched 2026-11-17 -->

# Crystal Language Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/discussion.md](.github/ISSUE_TEMPLATE/discussion.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [doc/assets/crystal-born-and-raised.svg](doc/assets/crystal-born-and-raised.svg)
- [doc/changelogs/README.md](doc/changelogs/README.md)
- [doc/changelogs/v1.0.md](doc/changelogs/v1.0.md)
- [doc/changelogs/v1.10.md](doc/changelogs/v1.10.md)
- [doc/changelogs/v1.11.md](doc/changelogs/v1.11.md)
- [doc/changelogs/v1.12.md](doc/changelogs/v1.12.md)
- [doc/changelogs/v1.20.md](doc/changelogs/v1.20.md)
- [doc/changelogs/v1.22.md](doc/changelogs/v1.22.md)
- [rumdl.toml](rumdl.toml)
- [scripts/git/pre-commit](scripts/git/pre-commit)
- [scripts/update-distribution-scripts.sh](scripts/update-distribution-scripts.sh)
- [shard.yml](shard.yml)
- [spec/std/kernel_spec.cr](spec/std/kernel_spec.cr)
- [spec/std/signal_spec.cr](spec/std/signal_spec.cr)
- [spec/support/process-utils-exe.cr](spec/support/process-utils-exe.cr)
- [src/SOURCE_DATE_EPOCH](src/SOURCE_DATE_EPOCH)
- [src/VERSION](src/VERSION)
- [src/compiler/crystal/loader/mingw.cr](src/compiler/crystal/loader/mingw.cr)
- [src/crystal/main.cr](src/crystal/main.cr)
- [src/crystal/system/unix/main.cr](src/crystal/system/unix/main.cr)
- [src/crystal/system/wasi/lib_wasi.cr](src/crystal/system/wasi/lib_wasi.cr)
- [src/crystal/system/wasi/main.cr](src/crystal/system/wasi/main.cr)
- [src/crystal/system/win32/wmain.cr](src/crystal/system/win32/wmain.cr)
- [src/docs_main.cr](src/docs_main.cr)
- [src/empty.cr](src/empty.cr)
- [src/lib_c.cr](src/lib_c.cr)
- [src/prelude.cr](src/prelude.cr)
- [src/signal.cr](src/signal.cr)

</details>



## Purpose and Scope

This page provides a high-level introduction to the Crystal programming language, focusing on its design philosophy, compiler architecture, and standard library overview. Crystal is a statically-typed, compiled language with a Ruby-like syntax that compiles to native code using LLVM [README.md:15-21](). This document briefly introduces the core components of the compiler pipeline, the type system's foundations, runtime initialization, and the structure of the standard library, while pointing to child pages for detailed guidance.

For detailed information on specific topics, consult the child pages:
- Installation, setup, and command-line usage: [Installation and Getting Started](#1.1)
- Project layout, `shard.yml` metadata, and dependencies: [Project Structure and Metadata](#1.2)

Sources: [README.md:15-21](), [src/prelude.cr:1-8]()

---

## Language Characteristics

Crystal aims to blend the productivity of Ruby with the performance of C [README.md:23-29](). It offers static type checking without requiring explicit type annotations for most variables and methods [README.md:18-18]().

Key design goals include:
- Syntax inspired by Ruby, though Ruby compatibility is not a goal [README.md:17-17]().
- Statically typed with type inference to minimize boilerplate [README.md:18-18]().
- Seamless C bindings via explicit bindings written in Crystal [README.md:19-19]().
- Compile-time metaprogramming through macros for code generation [README.md:20-20]().
- Compilation to efficient native code leveraging LLVM [README.md:21-21]().

This combination allows developers to write concise, readable code that compiles into fast executables. The project maintains stability within major versions, ensuring backward compatibility for the standard library [README.md:37-41]().

Sources: [README.md:15-41]()

---

## Child Guides

As a parent page, this document delegates deep technical guides to its dedicated child sections:

- **1.1. Installation and Getting Started**: Guide users through installing Crystal, compiling their first program, and understanding basic usage patterns of the `crystal` command. For details, see [Installation and Getting Started](#1.1).
- **1.2. Project Structure and Metadata**: Explain Crystal project organization, `shard.yml` format, vendored `lib/` dependencies (such as `markd`, `reply`, and `sanitize`), and how `crystal init` scaffolds new projects [shard.yml:12-21](). For details, see [Project Structure and Metadata](#1.2).

Sources: [shard.yml:1-26]()

---

## Compiler Architecture

### Compilation Pipeline Overview

The Crystal compiler processes source files by passing them through several stages, ultimately producing a native executable. These stages include lexing, parsing, semantic analysis, code generation, and linking.

```mermaid
graph TB
    Source["Source Files<br/>(.cr files)"]
    Lexer["Lexer<br/>Crystal::Lexer"]
    Parser["Parser<br/>Crystal::Parser"]
    AST["Abstract Syntax Tree<br/>Crystal::ASTNode"]
    TopLevel["TopLevelVisitor<br/>Type/Method Declarations Pass"]
    MainVisitor["MainVisitor<br/>Type Inference & Call Resolution"]
    CodeGen["CodeGenVisitor<br/>LLVM IR Generation"]
    LLVM["LLVM Backend"]
    Binary["Native Executable"]

    Source --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> TopLevel
    TopLevel --> MainVisitor
    MainVisitor --> CodeGen
    CodeGen --> LLVM
    LLVM --> Binary

    Formatter["Formatter<br/>Crystal::Formatter"]
    AST -.->|"`crystal tool format`"| Formatter
    Formatter -.-> Source
```

**Phase Responsibilities:**

| Phase             | Description                                                                                   |
|-------------------|-----------------------------------------------------------------------------------------------|
| Lexer             | Tokenizes source code into meaningful tokens using `Crystal::Lexer`.                         |
| Parser            | Builds an Abstract Syntax Tree (AST) from tokens using `Crystal::Parser`.                     |
| AST Construction  | Represents program structure hierarchically with `ASTNode` subclasses.             |
| TopLevelVisitor   | Processes type and method declarations, building the initial symbol table.                    |
| MainVisitor       | Performs type inference, resolves method calls, and performs semantic checks.                |
| CodeGenVisitor    | Generates LLVM Intermediate Representation (IR) from the typed AST.   |
| LLVM Backend      | Uses LLVM to optimize and generate machine code, then links to produce binaries.  |

Sources: [src/prelude.cr:1-8](), [README.md:15-21]()

---

### Bridging Natural Language to Code Entities: Compiler Pipeline

```mermaid
graph LR
    SourceFiles["User Source Files (.cr)"]
    Lexer["Lexer (Crystal::Lexer)"]
    Parser["Parser (Crystal::Parser)"]
    ASTNode["AST Tree (ASTNode and subclasses)"]
    TopLevelVisitor["TopLevelVisitor (Declare Types & Methods)"]
    MainVisitor["MainVisitor (Type Inference & Resolution)"]
    CodeGenVisitor["CodeGenVisitor (LLVM IR CodeGen)"]
    LLVMBackend["LLVM Backend (Optimization & Machine Code)"]
    Executable["Native Executable Binary"]

    SourceFiles --> Lexer
    Lexer --> Parser
    Parser --> ASTNode
    ASTNode --> TopLevelVisitor
    TopLevelVisitor --> MainVisitor
    MainVisitor --> CodeGenVisitor
    CodeGenVisitor --> LLVMBackend
    LLVMBackend --> Executable
```

Sources: [src/prelude.cr:1-8](), [README.md:15-21]()

---

## Type System

### Core Types and Hierarchy

Crystal implements a sophisticated type system with a hierarchy rooted at `Object`. Types can be categorized principally into `Reference` types (heap-allocated, e.g., classes) and `Value` types (stack-allocated, e.g., structs and primitives).

```mermaid
graph TB
    Object["Object (src/object.cr)"]
    Reference["Reference (src/reference.cr)"]
    Value["Value (src/value.cr)"]
    Struct["Struct (src/struct.cr)"]
    Nil["Nil (src/nil.cr)"]
    Class["Class (src/class.cr)"]
    PointerT["Pointer(T) (src/pointer.cr)"]

    Object --> Reference
    Object --> Value
    Reference --> Class
    Value --> Struct
    Value --> Nil
    Value --> PointerT
```

- **Object**: The root type for all Crystal objects [src/prelude.cr:25-25]().
- **Reference**: Abstract base for class instances, allocated on the heap [src/prelude.cr:79-79]().
- **Class**: Metatype for reference types [src/prelude.cr:46-46]().
- **Value**: Base for types passed by value, like structs [src/prelude.cr:97-97]().
- **Struct**: Value type for efficient stack-allocated aggregates [src/prelude.cr:88-88]().
- **Nil**: Nil-safe singleton type representing the absence of a value [src/prelude.cr:69-69]().
- **Pointer(T)**: Provides typed access to raw memory [src/prelude.cr:72-72]().

Sources: [src/prelude.cr:25-97]()

---

## Runtime Initialization

Crystal programs start execution in a C-style `main` function defined in `src/crystal/main.cr` [src/crystal/main.cr:185-187](). This entry point delegates to `Crystal.main`, which manages the runtime lifecycle [src/crystal/main.cr:79-95]().

The runtime initialization sequence includes:
1. Initializing the garbage collector via `GC.init` [src/crystal/main.cr:82-82]().
2. Initializing core runtime components: `Thread.init`, `Fiber.init`, and `Crystal::Once.init` [src/crystal/main.cr:98-104]().
3. Executing user code via `LibCrystalMain.__crystal_main` [src/crystal/main.cr:172-174]().
4. Running `at_exit` handlers and flushing standard streams [src/crystal/main.cr:107-118]().

```mermaid
sequenceDiagram
    participant C as "C main()"
    participant CrystalMain as "Crystal.main"
    participant GC as "GC.init"
    participant Runtime as "Crystal.init_runtime"
    participant UserCode as "LibCrystalMain.__crystal_main"
    participant AtExit as "Crystal::AtExitHandlers.run"

    C->>CrystalMain: call main(argc, argv)
    CrystalMain->>GC: initialize GC
    CrystalMain->>Runtime: init Thread, Fiber, Once
    CrystalMain->>UserCode: execute user code
    UserCode-->>CrystalMain: returns result
    CrystalMain->>AtExit: run at_exit handlers
    CrystalMain->>C: return exit status
```

Sources: [src/crystal/main.cr:79-199]()

---

### Bridging Natural Language to Code Entities: Runtime Initialization

```mermaid
graph LR
    CMain["C `main` function (src/crystal/main.cr)"]
    CrystalMain["Crystal.main"]
    GCInit["GC.init"]
    InitRuntime["Crystal.init_runtime (Thread/Fiber/Once)"]
    ExecuteUser["LibCrystalMain.__crystal_main"]
    AtExitHandlers["Crystal::AtExitHandlers.run"]
    ProgramExit["Program Exit Status"]

    CMain --> CrystalMain
    CrystalMain --> GCInit
    CrystalMain --> InitRuntime
    CrystalMain --> ExecuteUser
    ExecuteUser --> CrystalMain
    CrystalMain --> AtExitHandlers
    AtExitHandlers --> ProgramExit
```

Sources: [src/crystal/main.cr:79-199]()

---

## Standard Library

### Overview and Loading Order

The standard library provides fundamental types and utilities, organized in `src/`. The file `src/prelude.cr` defines the required load order to ensure macros are defined before use and core classes like `Object` and `String` are available [src/prelude.cr:1-36]().

Key subsystems include:
- **Core**: `Object`, `Reference`, `Value`, `Array`, `Hash`, `String`, `Number` [src/prelude.cr:33-97]().
- **System**: `Process`, `File`, `Dir`, `Env`, `Signal` [src/signal.cr:1-155](), [src/prelude.cr:51-90]().
- **Concurrency**: `Fiber`, `Channel`, `Mutex`, `Atomic` [src/prelude.cr:40-67](), [src/docs_main.cr:14-23]().
- **Networking**: `HTTP`, `URI`, `Socket` [src/docs_main.cr:16-25]().

The documentation for the standard library is generated using `src/docs_main.cr`, which includes the fictitious `Crystal::Macros` module for API clarity [src/docs_main.cr:1-6]().

Sources: [src/prelude.cr:1-97](), [src/docs_main.cr:1-26](), [src/signal.cr:1-155]()

---

## Development Infrastructure

The Crystal compiler is self-hosted and manages its dependencies via `shard.yml` [shard.yml:1-26]().

Development tools and workflows:
- **Testing**: Extensive specs in `spec/` verify language behavior.
- **Contribution**: The `bin/crystal` wrapper allows developers to use the local source as the standard library during development [CONTRIBUTING.md:99-102]().
- **Documentation**: The `crystal docs` tool uses `src/docs_main.cr` as its entry point to generate the API reference [src/docs_main.cr:1-26]().

Sources: [shard.yml:1-26](), [CONTRIBUTING.md:1-103](), [src/docs_main.cr:1-26]()

---

