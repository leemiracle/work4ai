# Page: Crystal Language Overview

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

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/discussion.md](.github/ISSUE_TEMPLATE/discussion.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.gitignore](.gitignore)
- [.mbake.toml](.mbake.toml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bin/crystal](bin/crystal)
- [bin/crystal.bat](bin/crystal.bat)
- [bin/crystal.ps1](bin/crystal.ps1)
- [doc/assets/crystal-born-and-raised.svg](doc/assets/crystal-born-and-raised.svg)
- [lib/sanitize/Makefile](lib/sanitize/Makefile)
- [rumdl.toml](rumdl.toml)
- [samples/Makefile](samples/Makefile)
- [samples/Makefile.win](samples/Makefile.win)
- [scripts/generate_data.mk](scripts/generate_data.mk)
- [scripts/git/pre-commit](scripts/git/pre-commit)
- [scripts/update-distribution-scripts.sh](scripts/update-distribution-scripts.sh)
- [spec/compiler/crystal/tools/init_spec.cr](spec/compiler/crystal/tools/init_spec.cr)
- [spec/spec_helper.cr](spec/spec_helper.cr)
- [spec/std/data/zoneinfo.zip](spec/std/data/zoneinfo.zip)
- [spec/std/data/zoneinfo/Foo/Bar](spec/std/data/zoneinfo/Foo/Bar)
- [src/compiler/crystal/codegen/link.cr](src/compiler/crystal/codegen/link.cr)
- [src/compiler/crystal/command.cr](src/compiler/crystal/command.cr)
- [src/compiler/crystal/command/cursor.cr](src/compiler/crystal/command/cursor.cr)
- [src/compiler/crystal/command/env.cr](src/compiler/crystal/command/env.cr)
- [src/compiler/crystal/command/eval.cr](src/compiler/crystal/command/eval.cr)
- [src/compiler/crystal/command/format.cr](src/compiler/crystal/command/format.cr)
- [src/compiler/crystal/command/playground.cr](src/compiler/crystal/command/playground.cr)
- [src/compiler/crystal/command/repl.cr](src/compiler/crystal/command/repl.cr)
- [src/compiler/crystal/command/spec.cr](src/compiler/crystal/command/spec.cr)
- [src/compiler/crystal/compiler.cr](src/compiler/crystal/compiler.cr)
- [src/compiler/crystal/tools/flags.cr](src/compiler/crystal/tools/flags.cr)
- [src/compiler/crystal/tools/init.cr](src/compiler/crystal/tools/init.cr)
- [src/compiler/crystal/tools/init/template/example.cr.ecr](src/compiler/crystal/tools/init/template/example.cr.ecr)
- [src/compiler/crystal/tools/init/template/example_spec.cr.ecr](src/compiler/crystal/tools/init/template/example_spec.cr.ecr)
- [src/compiler/crystal/tools/init/template/gitignore.ecr](src/compiler/crystal/tools/init/template/gitignore.ecr)
- [src/compiler/crystal/tools/init/template/readme.md.ecr](src/compiler/crystal/tools/init/template/readme.md.ecr)
- [src/compiler/crystal/tools/init/template/shard.yml.ecr](src/compiler/crystal/tools/init/template/shard.yml.ecr)
- [src/compiler/crystal/tools/init/template/spec_helper.cr.ecr](src/compiler/crystal/tools/init/template/spec_helper.cr.ecr)
- [src/compiler/crystal/tools/playground.cr](src/compiler/crystal/tools/playground.cr)
- [src/compiler/crystal/util.cr](src/compiler/crystal/util.cr)

</details>



## Purpose and Scope

This document provides a technical guide for installing the Crystal programming language compiler, compiling your first program, and understanding the usage patterns of the `crystal` command-line interface (CLI). It details the role of the `bin/crystal` wrapper script, the `Crystal::Command` dispatcher [src/compiler/crystal/command.cr:15-31](), and project initialization logic.

---

## Installation and Building from Source

### Overview

Crystal is a self-hosting compiled language. To build the compiler from source, a working version of the Crystal compiler (bootstrap compiler) must be available as defined in the `Makefile` [Makefile:28-28]() or `Makefile.win` [Makefile.win:28-28](). The build process is orchestrated through the `Makefile` for Unix-like systems and `Makefile.win` for Windows.

### Build System Architecture

The build system links LLVM extensions (`src/llvm/ext/llvm_ext.o`) and compiles the Crystal source code into a native binary located in `.build/crystal` [Makefile:46-51](). It relies on LLVM toolchain integration via `llvm-config` for compiler and linker flags.

**Natural Language to Code Entity Space: Build Pipeline**

```mermaid
graph TD
    subgraph "Build Environment"
        Bootstrap["BootstrapCompiler[CRYSTAL]"]
        LLVM["LLVMConfig[LLVM_CONFIG]"]
    end

    subgraph "Source Code"
        CompilerSources["CompilerSources[src/compiler/crystal.cr]"]
        LLVMExtObjects["LLVMExtObjects[src/llvm/ext/llvm_ext.o]"]
    end

    subgraph "Build Outputs"
        CrystalExecutable["CrystalExecutable[.build/crystal]"]
        std_spec["StandardLibrarySpecs[O/std_spec]"]
    end

    Bootstrap -->|Compiles| CrystalExecutable
    LLVM -->|Linked with| LLVMExtObjects
    CompilerSources -->|Input to| CrystalExecutable
    CrystalExecutable -->|Builds| std_spec
```

Sources: [README.md:15-22](), [bin/crystal:127-135](), [Makefile:46-51]()

---

## The `bin/crystal` Command Wrapper

### Purpose

The `bin/crystal` script is a POSIX shell wrapper that manages the environment before invoking the actual compiler binary. It ensures that the standard library and linking paths are correctly set.

### Key Environment Variables

- **`CRYSTAL_PATH`**: Defines where the compiler looks for required files. It defaults to `./lib` and the `src` directory of the Crystal installation [bin/crystal:136-136]().
- **`CRYSTAL_LIBRARY_PATH`**: Specifies search paths for native libraries during the linking phase [bin/crystal:171-176]().
- **`CRYSTAL_EXEC_PATH`**: Determines the location of the `crystal` program for external compiler commands [bin/crystal:187-190]().

### Execution Logic

The wrapper prefers a locally built compiler in `.build/` if available, otherwise it falls back to the system `crystal` command [bin/crystal:192-200]().

**Natural Language to Code Entity Space: Wrapper Execution Flow**

```mermaid
flowchart TD
    subgraph WrapperFlow ["Wrapper Execution Flow"]
        Start["StartBinCrystal"]
        SetupEnv["SetupEnvironmentVariables"]
        CheckLocal{".build/crystal exists?"}
        ExecLocal["ExecLocalCompiler[.build/crystal]"]
        CheckParent["CheckParentCrystal[PARENT_CRYSTAL]"]
        ExecParent["ExecParentCrystal"]
        Error["ErrorNoCrystalExecutableFound"]
    end

    Start --> SetupEnv --> CheckLocal
    CheckLocal -- Yes --> ExecLocal
    CheckLocal -- No --> CheckParent
    CheckParent -- Yes --> ExecParent
    CheckParent -- No --> Error
```

Sources: [bin/crystal:127-200]()

---

## The `crystal` Command CLI

The CLI entry point is `Crystal::Command` [src/compiler/crystal/command.cr:15-31](). It parses the first argument to determine the subcommand and dispatches execution via `Crystal::Command#run` [src/compiler/crystal/command.cr:72-84]().

### Subcommand Dispatch

| CLI Command | Code Entity / Method | Implementation File |
| :--- | :--- | :--- |
| `init` | `Crystal::Command#init` | [src/compiler/crystal/command.cr:91-93]() |
| `build` | `Crystal::Command#build` | [src/compiler/crystal/command.cr:94-98]() |
| `run` | `Crystal::Command#run_command` | [src/compiler/crystal/command.cr:128-130]() |
| `spec` | `Crystal::Command#spec` | [src/compiler/crystal/command/spec.cr]() |
| `tool format` | `Crystal::Command#format` | [src/compiler/crystal/command/format.cr:7-65]() |
| `env` | `Crystal::Command#env` | [src/compiler/crystal/command.cr:115-116]() |

Sources: [src/compiler/crystal/command.cr:85-182]()

### The `Compiler` Class

The `Crystal::Compiler` class is the main interface for turning source code into executables [src/compiler/crystal/compiler.cr:40-44](). Key properties include:
- `optimization_mode`: Controls LLVM optimization levels (`O0` to `Oz`) [src/compiler/crystal/compiler.cr:114-152]().
- `n_threads`: Maximum number of LLVM modules compiled in parallel [src/compiler/crystal/compiler.cr:99-106]().
- `emit_targets`: Allows emitting `.s` (ASM), `.o` (OBJ), or LLVM IR instead of a final binary [src/compiler/crystal/compiler.cr:180-194]().

Sources: [src/compiler/crystal/compiler.cr:40-220]()

---

## Project Initialization

The `crystal init` command scaffolds new projects using `Crystal::Init::InitProject` [src/compiler/crystal/tools/init.cr:23-25]().

### Validation and Metadata

The tool enforces naming conventions (no uppercase, no consecutive dashes) [src/compiler/crystal/tools/init.cr:125-138]() and fetches author information from Git configuration:
- **Author**: `git config user.name` [src/compiler/crystal/tools/init.cr:98-100]().
- **Email**: `git config user.email` [src/compiler/crystal/tools/init.cr:102-104]().

### Project Types

1.  **lib**: Creates a library skeleton with a `VERSION` constant in the main module [spec/compiler/crystal/tools/init_spec.cr:174-180]().
2.  **app**: Creates an application skeleton including a `targets` section in `shard.yml` [spec/compiler/crystal/tools/init_spec.cr:168-171]().

Sources: [src/compiler/crystal/tools/init.cr:1-238](), [spec/compiler/crystal/tools/init_spec.cr:61-188]()

---

## Summary of Usage Patterns

| Pattern | Command | Description |
| :--- | :--- | :--- |
| **Development** | `crystal run main.cr` | Compiles to a temporary file via `Crystal.temp_executable` and executes [src/compiler/crystal/command.cr:128-130]() |
| **Production** | `crystal build --release main.cr` | Compiles with `OptimizationMode::O3` and `single_module = true` [src/compiler/crystal/compiler.cr:124-160]() |
| **Testing** | `crystal spec` | Searches for `spec/**/*_spec.cr` files and runs them using the `Spec` framework [src/compiler/crystal/command.cr:131-133]() |
| **Formatting** | `crystal tool format` | Uses `Crystal.format` to rewrite source files in place [src/compiler/crystal/command/format.cr:131-149]() |

Sources: [src/compiler/crystal/command.cr:33-53](), [src/compiler/crystal/compiler.cr:114-160](), [src/compiler/crystal/command/format.cr:1-176]()

---

# Page: Project Structure and Metadata

# Project Structure and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [doc/changelogs/README.md](doc/changelogs/README.md)
- [doc/changelogs/v1.0.md](doc/changelogs/v1.0.md)
- [doc/changelogs/v1.10.md](doc/changelogs/v1.10.md)
- [doc/changelogs/v1.11.md](doc/changelogs/v1.11.md)
- [doc/changelogs/v1.12.md](doc/changelogs/v1.12.md)
- [doc/changelogs/v1.20.md](doc/changelogs/v1.20.md)
- [doc/changelogs/v1.22.md](doc/changelogs/v1.22.md)
- [shard.yml](shard.yml)
- [spec/compiler/crystal/tools/init_spec.cr](spec/compiler/crystal/tools/init_spec.cr)
- [spec/spec_helper.cr](spec/spec_helper.cr)
- [src/SOURCE_DATE_EPOCH](src/SOURCE_DATE_EPOCH)
- [src/VERSION](src/VERSION)
- [src/compiler/crystal/codegen/link.cr](src/compiler/crystal/codegen/link.cr)
- [src/compiler/crystal/command.cr](src/compiler/crystal/command.cr)
- [src/compiler/crystal/command/cursor.cr](src/compiler/crystal/command/cursor.cr)
- [src/compiler/crystal/command/env.cr](src/compiler/crystal/command/env.cr)
- [src/compiler/crystal/command/eval.cr](src/compiler/crystal/command/eval.cr)
- [src/compiler/crystal/command/format.cr](src/compiler/crystal/command/format.cr)
- [src/compiler/crystal/command/playground.cr](src/compiler/crystal/command/playground.cr)
- [src/compiler/crystal/command/repl.cr](src/compiler/crystal/command/repl.cr)
- [src/compiler/crystal/command/spec.cr](src/compiler/crystal/command/spec.cr)
- [src/compiler/crystal/compiler.cr](src/compiler/crystal/compiler.cr)
- [src/compiler/crystal/tools/flags.cr](src/compiler/crystal/tools/flags.cr)
- [src/compiler/crystal/tools/init.cr](src/compiler/crystal/tools/init.cr)
- [src/compiler/crystal/tools/init/template/example.cr.ecr](src/compiler/crystal/tools/init/template/example.cr.ecr)
- [src/compiler/crystal/tools/init/template/example_spec.cr.ecr](src/compiler/crystal/tools/init/template/example_spec.cr.ecr)
- [src/compiler/crystal/tools/init/template/gitignore.ecr](src/compiler/crystal/tools/init/template/gitignore.ecr)
- [src/compiler/crystal/tools/init/template/readme.md.ecr](src/compiler/crystal/tools/init/template/readme.md.ecr)
- [src/compiler/crystal/tools/init/template/shard.yml.ecr](src/compiler/crystal/tools/init/template/shard.yml.ecr)
- [src/compiler/crystal/tools/init/template/spec_helper.cr.ecr](src/compiler/crystal/tools/init/template/spec_helper.cr.ecr)
- [src/compiler/crystal/tools/playground.cr](src/compiler/crystal/tools/playground.cr)
- [src/compiler/crystal/util.cr](src/compiler/crystal/util.cr)

</details>



This page documents how Crystal projects are organized, including the standard directory structure, metadata files, vendored compiler dependencies, and the `crystal init` scaffolding tool. For information about building and compiling projects, see [Build System](#6.1). For documentation generation, see [Documentation Generation](#6.3).

Sources: [src/compiler/crystal/command.cr:91-93](), [src/compiler/crystal/tools/init.cr:23-25]()

## Overview

Crystal projects follow conventional directory structures with standard metadata files. The `crystal init` command bootstraps new projects with recommended layouts, while the `shard.yml` file defines project metadata including name, version, dependencies, and build targets. The compiler and tooling use this metadata for dependency management, source organization, and documentation generation.

Sources: [src/compiler/crystal/command.cr:91-93](), [src/compiler/crystal/tools/init.cr:23-25]()

## Crystal Init Command

The `crystal init` command is the entry point for scaffolding new Crystal projects. It is triggered by the Crystal command-line interface dispatcher and invokes the implementation in `Crystal::Init` [src/compiler/crystal/command.cr:91-93](), [src/compiler/crystal/tools/init.cr:23-25]().

### Init Architecture

The initialization flow starts with argument parsing producing a `Crystal::Init::Config` object. This configuration is enriched with Git user information to personalize templates. The `Crystal::Init::InitProject` class then orchestrates the generation of multiple file views representing the project skeleton.

```mermaid
graph TB
    CLI["Crystal::Command#init"]
    Parse["Crystal::Init.parse_args"]
    Config["Crystal::Init::Config<br/>skeleton_type, name, dir, author, email, github_name"]
    InitProject["Crystal::Init::InitProject"]
    
    subgraph "Template Views"
        GitignoreView["GitignoreView<br/>.gitignore"]
        ShardView["ShardView<br/>shard.yml"]
        ReadmeView["ReadmeView<br/>README.md"]
        LicenseView["LicenseView<br/>LICENSE"]
        SrcView["SrcExampleView<br/>src/{name}.cr"]
        SpecHelperView["SpecHelperView<br/>spec/spec_helper.cr"]
        SpecExampleView["SpecExampleView<br/>spec/{name}_spec.cr"]
        EditorconfigView["EditorconfigView<br/>.editorconfig"]
        GitInitView["GitInitView<br/>.git/"]
    end
    
    Git["Crystal::Git<br/>git config queries"]
    
    CLI --> Parse
    Parse --> Config
    Parse --> Git
    Git -.->|user.name, user.email, github.user| Config
    Config --> InitProject
    InitProject --> GitignoreView
    InitProject --> ShardView
    InitProject --> ReadmeView
    InitProject --> LicenseView
    InitProject --> SrcView
    InitProject --> SpecHelperView
    InitProject --> SpecExampleView
    InitProject --> EditorconfigView
    InitProject --> GitInitView
```

Sources: [src/compiler/crystal/tools/init.cr:23-25](), [src/compiler/crystal/command.cr:91-93](), [src/compiler/crystal/tools/init.cr:224-257]()

### Init Configuration

The `Crystal::Init::Config` class encapsulates the project scaffolding parameters:

| Property         | Description                             | Source / Default                                 |
|------------------|-------------------------------------|----------------------------------------------|
| `skeleton_type`  | Project type `"lib"` or `"app"`        | Command-line argument validated in `fetch_skeleton_type` [src/compiler/crystal/tools/init.cr:110-116]() |
| `name`           | Project name                           | Command-line argument `NAME` or directory basename [src/compiler/crystal/tools/init.cr:73-82]() |
| `dir`            | Target directory                      | Command-line argument `DIR` [src/compiler/crystal/tools/init.cr:73-82]()         |
| `author`         | Author's full name                   | From `git config user.name` or placeholder [src/compiler/crystal/tools/init.cr:98-100]()          |
| `email`          | Author's email                       | From `git config user.email` or placeholder [src/compiler/crystal/tools/init.cr:102-104]()          |
| `github_name`    | GitHub username                     | From `git config github.user` or placeholder [src/compiler/crystal/tools/init.cr:106-108]()           |
| `force`          | Overwrite existing files              | Set by `--force` CLI flag [src/compiler/crystal/tools/init.cr:63-65]()                  |
| `skip_existing`  | Skip existing files during scaffolding | Set by `--skip-existing` CLI flag [src/compiler/crystal/tools/init.cr:67-69]()          |

The `Config` object also offers computed getters such as:

- `expanded_dir` — absolute path of project directory [src/compiler/crystal/tools/init.cr:164]()
- `github_repo` — GitHub repository string `"github_name/project_name"` [src/compiler/crystal/tools/init.cr:166]()

Sources: [src/compiler/crystal/tools/init.cr:140-167]()

### Name Validation

The project `name` must comply with a strict naming convention to ensure compatibility and proper module naming. This validation is implemented in `Crystal::Init.validate_name`:

- Name must be non-empty [src/compiler/crystal/tools/init.cr:127]()
- Maximum length: 50 characters [src/compiler/crystal/tools/init.cr:128]()
- All lowercase letters only [src/compiler/crystal/tools/init.cr:129]()
- Must start with an ASCII letter [src/compiler/crystal/tools/init.cr:130]()
- No consecutive dashes `--` or underscores `__` [src/compiler/crystal/tools/init.cr:131-132]()
- Allowed characters: alphanumerical, `-`, `_` [src/compiler/crystal/tools/init.cr:133-134]()

This is enforced early in argument parsing and raises an error on invalid input [src/compiler/crystal/tools/init.cr:125-138]().

```mermaid
graph LR
    Name["Project Name"] --> LengthCheck["Length <= 50"]
    LengthCheck --> CaseCheck["All lowercase characters"]
    CaseCheck --> StartCheck["Starts with ASCII letter"]
    StartCheck --> CharCheck["Only a-z, 0-9, -, _ allowed"]
    CharCheck --> ConsecCheck["No consecutive -- or __"]
    ConsecCheck --> Valid["Name is valid"]
```

Sources: [src/compiler/crystal/tools/init.cr:125-138]()

### Template System

The project files are generated from embedded ECR (Embedded Crystal) templates wrapped by subclasses of the abstract `Crystal::Init::View` class. Each view knows its output path and the content it renders. The `InitProject` class collects all these views and executes rendering [src/compiler/crystal/tools/init.cr:224-257]().

```mermaid
graph TB
    View["Crystal::Init::View (abstract)<br/>config, full_path, render()"]
    
    View --> GitignoreView["GitignoreView<br/>template: gitignore.ecr"]
    View --> ShardView["ShardView<br/>template: shard.yml.ecr"]
    View --> ReadmeView["ReadmeView<br/>template: readme.md.ecr"]
    View --> LicenseView["LicenseView<br/>template: license.ecr"]
    View --> SrcExampleView["SrcExampleView<br/>template: example.cr.ecr<br/>path: src/{name}.cr"]
    View --> SpecHelperView["SpecHelperView<br/>template: spec_helper.cr.ecr"]
    View --> SpecExampleView["SpecExampleView<br/>template: example_spec.cr.ecr"]
    View --> EditorconfigView["EditorconfigView<br/>template: editorconfig.ecr"]
    
    ViewRegistry["Crystal::Init::View.views<br/>Array(View.class)"]
    
    GitignoreView -.-> ViewRegistry
    ShardView -.-> ViewRegistry
    ReadmeView -.-> ViewRegistry
    LicenseView -.-> ViewRegistry
    SrcExampleView -.-> ViewRegistry
    SpecHelperView -.-> ViewRegistry
    SpecExampleView -.-> ViewRegistry
    EditorconfigView -.-> ViewRegistry
```

Sources: [src/compiler/crystal/tools/init.cr:169-222]()

## Standard Project Structure

The following directory and file structure is scaffolded by `crystal init` and conventionally used in Crystal projects [spec/compiler/crystal/tools/init_spec.cr:61-108]().

```mermaid
graph TB
    Root["project-root/"]

    Root --> Src["src/<br/>Crystal source code"]
    Root --> Spec["spec/<br/>Test specifications"]
    Root --> Lib["lib/<br/>Dependencies (gitignored)"]
    Root --> Bin["bin/<br/>Executables (gitignored)"]
    Root --> Docs["docs/<br/>Generated docs (gitignored)"]
    Root --> Shards[".shards/<br/>Shard installation metadata (gitignored)"]
    
    Root --> ShardYml["shard.yml<br/>Project metadata YAML"]
    Root --> ShardLock["shard.lock<br/>Dependency lock file"]
    Root --> Gitignore[".gitignore"]
    Root --> License["LICENSE"]
    Root --> Readme["README.md"]
    Root --> Editorconfig[".editorconfig"]

    Src --> MainFile["{project_name}.cr<br/>Main source file"]
    Spec --> SpecHelper["spec_helper.cr<br/>Spec setup"]
    Spec --> SpecFiles["{project_name}_spec.cr<br/>Test files"]
```

### Directory Purpose and Gitignore Status

| Directory    | Purpose                           | Gitignored? |
|--------------|---------------------------------|-------------|
| `src/`       | Primary Crystal source code      | No          |
| `spec/`      | Test specifications and examples | No          |
| `lib/`       | External shard dependencies      | Yes         |
| `bin/`       | Executable binaries built by user | Yes         |
| `docs/`      | Generated documentation          | Yes         |
| `.shards/`   | Internal shard management metadata| Yes         |

Sources: [spec/compiler/crystal/tools/init_spec.cr:82-108]()

### Library vs Application Projects

Depending on the project `skeleton_type`, certain files and metadata differ between library and application projects:

| Feature                    | Library (`lib`)                         | Application (`app`)                    |
|----------------------------|---------------------------------------|--------------------------------------|
| `shard.lock` gitignored     | Yes (locked dependencies are ignored) [spec/compiler/crystal/tools/init_spec.cr:85]() | No (needed for tracking app deps) [spec/compiler/crystal/tools/init_spec.cr:92]() |
| `shard.yml` `targets` field | Absent (default build) [spec/compiler/crystal/tools/init_spec.cr:166]() | Present specifying executable(s) [spec/compiler/crystal/tools/init_spec.cr:171]() |

Sources: [spec/compiler/crystal/tools/init_spec.cr:82-95](), [spec/compiler/crystal/tools/init_spec.cr:166-172]()

## Shard.yml Metadata and Vendored Dependencies

The `shard.yml` file is the primary project metadata descriptor used by Crystal tooling and the shards package manager. 

### Crystal Repository shard.yml

The Crystal repository's own `shard.yml` defines the compiler and standard library package requirements, including pinned external dependencies for documentation generation and interactive tooling [shard.yml:1-26]():

```yaml
name: crystal
version: 1.22.0

authors:
  - Crystal Core Team <crystal@manas.tech>

description: |
  The Crystal standard library and compiler.

crystal: ">= 1.13.0"

dependencies:
  markd:
    github: icyleaf/markd
  reply:
    github: I3oris/reply
    commit: 13f7eba083f138dd063c68b859c8e315f44fb523
  sanitize:
    github: straight-shoota/sanitize
    commit: 75c141b619c77956e88f557149566cd28876398b

license: Apache-2.0 WITH Swift-exception

repository: https://github.com/crystal-lang/crystal
homepage: https://crystal-lang.org/
documentation: https://crystal-lang.org/docs
```

Sources: [shard.yml:1-26]()

### Vendored Dependencies Subsystem

The compiler repository relies on specific third-party shards placed in `lib/` during development and build procedures:

- **`markd`**: A Markdown parser (`icyleaf/markd`) utilized by `crystal docs` to render API documentation comments (`src/doc`) [shard.yml:13-14]()
- **`reply`**: A Readline/REPL utility (`I3oris/reply`, pinned at commit `13f7eba`) supporting interactive sessions in `crystal i` (`src/compiler/crystal/command/repl.cr`) [shard.yml:15-17]()
- **`sanitize`**: An HTML sanitizer (`straight-shoota/sanitize`, pinned at commit `75c141b`) used during documentation generation to sanitize user-provided Markdown or HTML snippets [shard.yml:18-20]()

```mermaid
graph TB
    Compiler["Crystal::Compiler / Tools"]
    ShardFile["shard.yml"]
    
    subgraph "Vendored Dependencies (lib/)"
        Markd["markd<br/>icyleaf/markd<br/>(Markdown parser for docs)"]
        Reply["reply<br/>I3oris/reply<br/>(REPL input support)"]
        Sanitize["sanitize<br/>straight-shoota/sanitize<br/>(HTML sanitizer for docs)"]
    end
    
    ShardFile --> Markd
    ShardFile --> Reply
    ShardFile --> SanitizedDep["sanitize"]
    Compiler -->|crystal docs| Markd
    Compiler -->|crystal docs| SanitizedDep
    Compiler -->|crystal i| Reply
```

Sources: [shard.yml:1-26]()

## Module Name Generation

One critical aspect of project scaffolding is generating the appropriate Crystal module name corresponding to the project name string. The `Crystal::Init::View.module_name` method encapsulates this logic, converting project names like `"my-proj_name-1"` into proper nested CamelCase module names like `"My::ProjName1"` [src/compiler/crystal/tools/init.cr:207-219](). The steps include:

1. Removing underscores before non-letter characters [src/compiler/crystal/tools/init.cr:213]()
2. Splitting on hyphens [src/compiler/crystal/tools/init.cr:214]()
3. Filtering segments not starting with a letter [src/compiler/crystal/tools/init.cr:215-217]()
4. Converting each segment to CamelCase [src/compiler/crystal/tools/init.cr:216]()
5. Joining segments with `::` namespace separator [src/compiler/crystal/tools/init.cr:218]()

```mermaid
graph LR
    ProjectName["Project Name:<br/>my-proj_name-1"] --> ReplaceUnderscore["Remove _ before non-letter:<br/>my-projname-1"]
    ReplaceUnderscore --> SplitHyphen["Split on -:<br/>['my', 'projname', '1']"]
    SplitHyphen --> FilterSegments["Filter non-letter starts:<br/>['my', 'projname']"]
    FilterSegments --> Camelcase["Camelcase each:<br/>['My', 'Projname']"]
    Camelcase --> Join["Join with '::':<br/>My::Projname"]
```

Sources: [src/compiler/crystal/tools/init.cr:207-219](), [spec/compiler/crystal/tools/init_spec.cr:67-79]()

## Project Initialization Flow

Combining all components, here is the end-to-end sequence of events when running `crystal init ...`:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Crystal::Command#init"
    participant Parse as "Crystal::Init.parse_args"
    participant Git as "Crystal::Git"
    participant Config as "Crystal::Init::Config"
    participant Project as "Crystal::Init::InitProject"
    participant Views as Template Views
    participant FS as File System
    
    User->>CLI: crystal init lib my-proj
    CLI->>Parse: args: ["lib", "my-proj"]
    Parse->>Git: git_config("user.name")
    Git-->>Parse: "John Doe"
    Parse->>Git: git_config("user.email")
    Git-->>Parse: "john@example.com"
    Parse->>Config: Create with metadata
    Config-->>Parse: config
    Parse->>Config: validate_name("my-proj")
    Config-->>Parse: validation OK
    Parse-->>CLI: config
    CLI->>Project: InitProject.new(config)
    Project->>Project: overwrite_checks(views)
    Project->>Views: views.each(&.render)
    Views->>FS: Write .gitignore
    Views->>FS: Write shard.yml
    Views->>FS: Write README.md
    Views->>FS: Write LICENSE
    Views->>FS: Write src/my-proj.cr
    Views->>FS: Write spec/spec_helper.cr
    Views->>FS: Write spec/my-proj_spec.cr
    Views->>FS: Write .editorconfig
    Views->>Git: git init my-proj
    Git-->>Views: Repository initialized
    Views-->>Project: Complete
    Project-->>CLI: Success
    CLI-->>User: Project created
```

Sources: [src/compiler/crystal/tools/init.cr:23-36](), [src/compiler/crystal/tools/init.cr:224-257](), [src/compiler/crystal/command.cr:91-93]()

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/crystal/tools/init_spec.cr](spec/compiler/crystal/tools/init_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/spec_helper.cr](spec/spec_helper.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/link.cr](src/compiler/crystal/codegen/link.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/command.cr](src/compiler/crystal/command.cr)
- [src/compiler/crystal/command/cursor.cr](src/compiler/crystal/command/cursor.cr)
- [src/compiler/crystal/command/env.cr](src/compiler/crystal/command/env.cr)
- [src/compiler/crystal/command/eval.cr](src/compiler/crystal/command/eval.cr)
- [src/compiler/crystal/command/format.cr](src/compiler/crystal/command/format.cr)
- [src/compiler/crystal/command/playground.cr](src/compiler/crystal/command/playground.cr)
- [src/compiler/crystal/command/repl.cr](src/compiler/crystal/command/repl.cr)
- [src/compiler/crystal/command/spec.cr](src/compiler/crystal/command/spec.cr)
- [src/compiler/crystal/compiler.cr](src/compiler/crystal/compiler.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/tools/flags.cr](src/compiler/crystal/tools/flags.cr)
- [src/compiler/crystal/tools/init.cr](src/compiler/crystal/tools/init.cr)
- [src/compiler/crystal/tools/init/template/example.cr.ecr](src/compiler/crystal/tools/init/template/example.cr.ecr)
- [src/compiler/crystal/tools/init/template/example_spec.cr.ecr](src/compiler/crystal/tools/init/template/example_spec.cr.ecr)
- [src/compiler/crystal/tools/init/template/gitignore.ecr](src/compiler/crystal/tools/init/template/gitignore.ecr)
- [src/compiler/crystal/tools/init/template/readme.md.ecr](src/compiler/crystal/tools/init/template/readme.md.ecr)
- [src/compiler/crystal/tools/init/template/shard.yml.ecr](src/compiler/crystal/tools/init/template/shard.yml.ecr)
- [src/compiler/crystal/tools/init/template/spec_helper.cr.ecr](src/compiler/crystal/tools/init/template/spec_helper.cr.ecr)
- [src/compiler/crystal/tools/playground.cr](src/compiler/crystal/tools/playground.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)
- [src/compiler/crystal/util.cr](src/compiler/crystal/util.cr)

</details>



## Purpose and Scope

This document provides a comprehensive high-level overview of the Crystal compiler's architecture, describing the multi-phase transformation process from source code to executable binary. It outlines the main compilation stages, key system components, and their interaction patterns.

For in-depth technical details on each phase, refer to the child pages:
- [Compilation Pipeline Overview](#2.1)
- [Lexer and Tokenization](#2.2)
- [Parser and AST Construction](#2.3)
- [AST Formatting](#2.4)
- [Semantic Analysis and Type Inference](#2.5)
- [Macro System](#2.6)
- [Code Generation](#2.7)
- [Compiler Commands and CLI](#2.8)
- [Crystal Interpreter](#2.9)

---

## Compilation Stages Overview

The Crystal compiler processes source code through a series of well-defined stages, each progressively refining the representation of the program until final machine code is generated:

| Stage              | Primary Component                | Input              | Output                 |
|--------------------|--------------------------------|--------------------|------------------------|
| **Tokenization**    | `Lexer`                        | Raw source text    | Token stream           |
| **Parsing**         | `Parser`                       | Token stream       | Abstract Syntax Tree (AST) |
| **Normalization**   | `Program#normalize`            | Raw AST            | Normalized AST         |
| **Type Declaration**| `TopLevelVisitor`              | Normalized AST     | Complete type hierarchy |
| **Type Inference**  | `MainVisitor`                  | AST with types     | Fully typed AST        |
| **Cleanup**         | `CleanupTransformer`           | Typed AST          | Simplified AST         |
| **Code Generation** | `CodeGenVisitor`               | Typed AST          | LLVM IR modules        |
| **Linking**         | External linker (e.g. `cc`)   | Object files       | Executable binary      |

This modular pipeline makes the compiler easy to maintain and extend, allowing independent evolution of each phase.

Sources: [src/compiler/crystal/compiler.cr:40-75](), [src/compiler/crystal/semantic/main_visitor.cr:26-38]()

---

## Core Compiler Components

### System Interaction Diagram: Compilation Phases with Code Entities

The diagram below maps the main conceptual compiler phases onto their corresponding classes and source files in the codebase, providing a bridge from natural language terminology to concrete code entities.

Title: "Compilation Phases with Code Entities"
```mermaid
graph TB
  subgraph "Frontend_Components"
    Lexer["Lexer (src/compiler/crystal/syntax/lexer.cr)"]
    Parser["Parser (src/compiler/crystal/syntax/parser.cr)"]
    AST["ASTNode (src/compiler/crystal/syntax/ast.cr)"]
  end

  subgraph "Semantic_Analysis"
    TopLevelVisitor["TopLevelVisitor (src/compiler/crystal/semantic/top_level_visitor.cr)"]
    MainVisitor["MainVisitor (src/compiler/crystal/semantic/main_visitor.cr)"]
  end

  subgraph "Type_System"
    Program["Program (src/compiler/crystal/program.cr)"]
    TypeHierarchy["Type (src/compiler/crystal/types.cr)"]
    MetaVars["MetaVars (src/compiler/crystal/semantic/main_visitor.cr)"]
  end

  subgraph "Backend"
    CodeGenVisitor["CodeGenVisitor (src/compiler/crystal/codegen/codegen.cr)"]
    LLVMTyper["LLVMTyper (src/compiler/crystal/codegen/codegen.cr)"]
  end

  Lexer --> Parser
  Parser --> AST
  AST --> TopLevelVisitor
  TopLevelVisitor --> MainVisitor
  MainVisitor --> CodeGenVisitor

  Program --> TypeHierarchy
  Program --> MetaVars
  MainVisitor --> Program
  TopLevelVisitor --> Program
  CodeGenVisitor --> LLVMTyper
```

Sources: [src/compiler/crystal/program.cr:24-80](), [src/compiler/crystal/semantic/main_visitor.cr:38-66](), [src/compiler/crystal/semantic/top_level_visitor.cr:32-49](), [src/compiler/crystal/codegen/codegen.cr:34-40](), [src/compiler/crystal/types.cr:5-34]()

---

## Detailed Compilation Pipeline

This flowchart illustrates the stages from raw source code input, through parsing, semantic processing, typing, cleanup, and code generation.

Title: "End-to-End Compilation Flow"
```mermaid
flowchart TD
  Start["Source Code (.cr files)"] --> NewProgram["Program.new (src/compiler/crystal/program.cr)"]

  NewProgram --> ParseLoop["Parser.parse (src/compiler/crystal/syntax/parser.cr)"]
  ParseLoop --> ASTNodes["ASTNode Tree (src/compiler/crystal/syntax/ast.cr)"]

  ASTNodes --> TopLevelPass["TopLevelVisitor.visit (src/compiler/crystal/semantic/top_level_visitor.cr)"]

  TopLevelPass --> MainVisitorPass["MainVisitor.visit (src/compiler/crystal/semantic/main_visitor.cr)"]

  MainVisitorPass --> CodeGenPass["CodeGenVisitor.accept (src/compiler/crystal/codegen/codegen.cr)"]

  CodeGenPass --> ModuleGen["Generate LLVM IR Modules"]

  ModuleGen --> Executable["Executable Binary"]
```

Sources: [src/compiler/crystal/program.cr:160-162](), [src/compiler/crystal/semantic/main_visitor.cr:5-23](), [src/compiler/crystal/semantic/top_level_visitor.cr:32-49](), [src/compiler/crystal/codegen/codegen.cr:34-40]()

---

## Sub-Topics and Compilation Phases

For detailed documentation on each sub-topic, see the respective child pages linked below:

### 2.1 Compilation Pipeline Overview
The end-to-end compilation orchestration coordinates source loading, tokenization, parsing, normalization, semantic checks, LLVM code generation, and linking. For details, see [Compilation Pipeline Overview](#2.1).

### 2.2 Lexer and Tokenization
The lexer transforms raw character streams into structured tokens, handling strings, numbers, operators, keywords, and macro-specific constructs. For details, see [Lexer and Tokenization](#2.2).

### 2.3 Parser and AST Construction
Using recursive descent parsing, the parser consumes token streams to construct an Abstract Syntax Tree representing the program structure. For details, see [Parser and AST Construction](#2.3).

### 2.4 AST Formatting
The AST formatter traverses node trees to output consistently formatted source code while preserving comments and heredoc boundaries. For details, see [AST Formatting](#2.4).

### 2.5 Semantic Analysis and Type Inference
Semantic analysis validates types, infers variable bindings via `MainVisitor`, expands literals, and resolves method overloads. For details, see [Semantic Analysis and Type Inference](#2.5).

### 2.6 Macro System
Compile-time metaprogramming relies on `MacroInterpreter` to evaluate macro methods, execute `macro_run`, and dynamically manipulate AST nodes. For details, see [Macro System](#2.6).

### 2.7 Code Generation
`CodeGenVisitor` maps typed AST nodes into LLVM IR, handling unions, casts, debug metadata, and interfacing with LLVM bindings in `src/llvm`. For details, see [Code Generation](#2.7).

### 2.8 Compiler Commands and CLI
The command line interface handles subcommands such as `build`, `run`, `spec`, `tool`, `init`, and `docs`, alongside playground and diagnostics tools. For details, see [Compiler Commands and CLI](#2.8).

### 2.9 Crystal Interpreter
The bytecode interpreter powers `crystal i` and `crystal play`, managing dynamic loading, instruction sets, and REPL integration. For details, see [Crystal Interpreter](#2.9).

---

## Key Classes and Their Responsibilities

### `Program` Class

- **Location:** [src/compiler/crystal/program.cr:24-82]()
- Represents the compilation context and global state.
- Root of the type hierarchy, holding all defined types, symbols, unions, and file modules [src/compiler/crystal/program.cr:27-82]().
- Acts as a repository of global variables (`@vars`) and constants [src/compiler/crystal/program.cr:63-125]().
- Provides facilities for JIT evaluation and type size/alignment calculations [src/compiler/crystal/codegen/codegen.cr:34-75]().

Sources: [src/compiler/crystal/program.cr:24-82](), [src/compiler/crystal/codegen/codegen.cr:34-75]()

### Semantic Visitors

The semantic analysis is decomposed into specialized visitors that traverse and transform the AST:

- **TopLevelVisitor** ([src/compiler/crystal/semantic/top_level_visitor.cr:32-49]())
    - First pass to declare types, process includes, and register methods/macros.
    - Handles class/struct definitions and superclass resolution [src/compiler/crystal/semantic/top_level_visitor.cr:49-168]().
    - Processes `@[Primitive]` and other annotations [src/compiler/crystal/semantic/top_level_visitor.cr:57-75]().

- **MainVisitor** ([src/compiler/crystal/semantic/main_visitor.cr:38-66]())
    - Performs thorough type inference and call resolution.
    - Tracks variables’ current and cumulative types using `MetaVars` [src/compiler/crystal/semantic/main_visitor.cr:60-66]().
    - Manages method instantiation and recursive analysis of method bodies [src/compiler/crystal/semantic/main_visitor.cr:26-30]().

- **Call Resolution** ([src/compiler/crystal/semantic/call.cr:36-112]())
    - Implements the complex logic for matching method calls to definitions (`lookup_matches`).
    - Handles splats, double splats, and named arguments during resolution [src/compiler/crystal/semantic/call.cr:114-188]().

Sources: [src/compiler/crystal/semantic/top_level_visitor.cr:32-168](), [src/compiler/crystal/semantic/main_visitor.cr:26-66](), [src/compiler/crystal/semantic/call.cr:36-188]()

### `CodeGenVisitor` Class

- **Location:** [src/compiler/crystal/codegen/codegen.cr:31-40]()
- Translates fully typed AST into LLVM IR modules.
- Responsible for generating LLVM function signatures and managing the `LLVM::Context` [src/compiler/crystal/codegen/codegen.cr:43-58]().
- Interfaces with `LLVMTyper` to map Crystal types to their LLVM counterparts [src/compiler/crystal/codegen/codegen.cr:173-175]().
- Supports JIT-based evaluation for the interpreter and specs [src/compiler/crystal/codegen/codegen.cr:34-75]().

Sources: [src/compiler/crystal/codegen/codegen.cr:31-75](), [src/compiler/crystal/codegen/codegen.cr:173-175]()

---

# Page: Compilation Pipeline Overview

# Compilation Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/target_spec.cr](spec/compiler/codegen/target_spec.cr)
- [spec/compiler/compiler_spec.cr](spec/compiler/compiler_spec.cr)
- [spec/compiler/crystal/tools/doc/project_info_spec.cr](spec/compiler/crystal/tools/doc/project_info_spec.cr)
- [spec/compiler/crystal/tools/format_spec.cr](spec/compiler/crystal/tools/format_spec.cr)
- [spec/compiler/crystal/tools/init_spec.cr](spec/compiler/crystal/tools/init_spec.cr)
- [spec/compiler/crystal_path/crystal_path_spec.cr](spec/compiler/crystal_path/crystal_path_spec.cr)
- [spec/compiler/data/compiler_sample](spec/compiler/data/compiler_sample)
- [spec/spec_helper.cr](spec/spec_helper.cr)
- [spec/std/io/file_descriptor_spec.cr](spec/std/io/file_descriptor_spec.cr)
- [spec/std/log/builder_spec.cr](spec/std/log/builder_spec.cr)
- [spec/std/log/env_config_spec.cr](spec/std/log/env_config_spec.cr)
- [spec/std/log/main_spec.cr](spec/std/log/main_spec.cr)
- [spec/support/env.cr](spec/support/env.cr)
- [src/compiler/crystal.cr](src/compiler/crystal.cr)
- [src/compiler/crystal/codegen/link.cr](src/compiler/crystal/codegen/link.cr)
- [src/compiler/crystal/codegen/target.cr](src/compiler/crystal/codegen/target.cr)
- [src/compiler/crystal/command.cr](src/compiler/crystal/command.cr)
- [src/compiler/crystal/command/cursor.cr](src/compiler/crystal/command/cursor.cr)
- [src/compiler/crystal/command/env.cr](src/compiler/crystal/command/env.cr)
- [src/compiler/crystal/command/eval.cr](src/compiler/crystal/command/eval.cr)
- [src/compiler/crystal/command/format.cr](src/compiler/crystal/command/format.cr)
- [src/compiler/crystal/command/playground.cr](src/compiler/crystal/command/playground.cr)
- [src/compiler/crystal/command/repl.cr](src/compiler/crystal/command/repl.cr)
- [src/compiler/crystal/command/spec.cr](src/compiler/crystal/command/spec.cr)
- [src/compiler/crystal/compiler.cr](src/compiler/crystal/compiler.cr)
- [src/compiler/crystal/crystal_path.cr](src/compiler/crystal/crystal_path.cr)
- [src/compiler/crystal/semantic/flags.cr](src/compiler/crystal/semantic/flags.cr)
- [src/compiler/crystal/tools/doc/project_info.cr](src/compiler/crystal/tools/doc/project_info.cr)
- [src/compiler/crystal/tools/flags.cr](src/compiler/crystal/tools/flags.cr)
- [src/compiler/crystal/tools/init.cr](src/compiler/crystal/tools/init.cr)
- [src/compiler/crystal/tools/init/template/example.cr.ecr](src/compiler/crystal/tools/init/template/example.cr.ecr)
- [src/compiler/crystal/tools/init/template/example_spec.cr.ecr](src/compiler/crystal/tools/init/template/example_spec.cr.ecr)
- [src/compiler/crystal/tools/init/template/gitignore.ecr](src/compiler/crystal/tools/init/template/gitignore.ecr)
- [src/compiler/crystal/tools/init/template/readme.md.ecr](src/compiler/crystal/tools/init/template/readme.md.ecr)
- [src/compiler/crystal/tools/init/template/shard.yml.ecr](src/compiler/crystal/tools/init/template/shard.yml.ecr)
- [src/compiler/crystal/tools/init/template/spec_helper.cr.ecr](src/compiler/crystal/tools/init/template/spec_helper.cr.ecr)
- [src/compiler/crystal/tools/playground.cr](src/compiler/crystal/tools/playground.cr)
- [src/compiler/crystal/util.cr](src/compiler/crystal/util.cr)
- [src/crystal/system/path.cr](src/crystal/system/path.cr)
- [src/lib_c/x86_64-windows-msvc/c/combaseapi.cr](src/lib_c/x86_64-windows-msvc/c/combaseapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/shlobj_core.cr](src/lib_c/x86_64-windows-msvc/c/shlobj_core.cr)
- [src/log/setup.cr](src/log/setup.cr)
- [src/log/spec.cr](src/log/spec.cr)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the Crystal compiler's end-to-end compilation pipeline. It covers the sequential transformation of source code through lexing, parsing, semantic analysis, macro expansion, code generation, and linking to produce executable binaries or object files. The focus lies on the internal architecture, data flow, and the key classes orchestrating these transformations via `Crystal::Compiler` [src/compiler/crystal/compiler.cr:40-44]() and command line runners like `Crystal::Command` [src/compiler/crystal/command.cr:15-31]().

Sources: [src/compiler/crystal/compiler.cr:40-44](), [src/compiler/crystal/command.cr:15-31]()

---

## Pipeline Architecture

The Crystal compiler manages the progressive translation of source code across multiple distinct phases. The pipeline is coordinated by `Crystal::Compiler`, which holds configuration state such as optimization modes, target platforms, and macro flags [src/compiler/crystal/compiler.cr:44-220]().

```mermaid
---
title: "Compilation Pipeline Architecture (Natural Language to Code Entities)"
---
flowchart TD
    Source["Compiler::Source\nsrc/compiler/crystal/compiler.cr"] --> Lexer["Crystal::Lexer\nsrc/compiler/crystal/syntax/lexer.cr"]
    Lexer --> Parser["Crystal::Parser\nsrc/compiler/crystal/syntax/parser.cr"]
    Parser --> TopLevel["Crystal::TopLevelVisitor\nsrc/compiler/crystal/semantic.cr"]
    TopLevel --> MainVis["Crystal::MainVisitor\nsrc/compiler/crystal/semantic.cr"]
    MainVis --> MacroCheck{"Macro Call?"}
    MacroCheck -->|Yes| MacroInt["Crystal::MacroInterpreter\nsrc/compiler/crystal/macros.cr"]
    MacroInt --> Parser
    MacroCheck -->|No| Cleanup["Crystal::CleanupTransformer\nsrc/compiler/crystal/transformer.cr"]
    Cleanup --> CodeGen["Crystal::CodeGenVisitor\nsrc/compiler/crystal/codegen.cr"]
    CodeGen --> Link["Crystal::Program#lib_flags\nsrc/compiler/crystal/codegen/link.cr"]
    Link --> Binary["Executable / Binary"]
```

- **Source Input**: Source files are encapsulated as `Compiler::Source` structs containing filenames and code strings [src/compiler/crystal/compiler.cr:49-52]().
- **Dependency Resolution**: `CrystalPath` locates required modules and shards within the file system and search paths [src/compiler/crystal/crystal_path.cr:92-107]().

Sources: [src/compiler/crystal/compiler.cr:44-220](), [src/compiler/crystal/crystal_path.cr:92-107]()

---

## Compiler Entry Points and Configuration

Compilation is triggered via CLI commands processed by `Crystal::Command` [src/compiler/crystal/command.cr:72-74]() or programmatically via `Crystal::Compiler#compile` [src/compiler/crystal/compiler.cr:221-226](). 

### Configuration Properties
`Crystal::Compiler` provides extensive configuration parameters governing the compilation flow:
- `optimization_mode`: Controls optimization levels (`O0` through `O3`, `Os`, `Oz`) [src/compiler/crystal/compiler.cr:114-152]().
- `emit_targets`: Emits alternative outputs such as assembly, LLVM bitcode, LLVM IR, or object files [src/compiler/crystal/compiler.cr:181-194]().
- `flags`: Custom flags checked during macro compilation via `flag?(...)` [src/compiler/crystal/compiler.cr:65-67]().

Sources: [src/compiler/crystal/compiler.cr:65-67](), [src/compiler/crystal/compiler.cr:114-194](), [src/compiler/crystal/command.cr:72-74]()

---

## Phase 1: Lexing and Parsing

Raw source text streams are transformed into abstract syntax trees through two core components:
1. **Lexer**: Transforms character streams into discrete tokens, handling keywords, strings, numbers, operators, and macro constructs.
2. **Parser**: A recursive descent parser (`Crystal::Parser`) that consumes tokens to construct untyped AST nodes (`ASTNode`).
- When `require` directives are encountered, `CrystalPath#find` resolves relative or library paths to locate additional source files [src/compiler/crystal/crystal_path.cr:92-107]().

Sources: [src/compiler/crystal/crystal_path.cr:92-107]()

---

## Phase 2: Semantic Analysis and Normalization

Semantic analysis bridges untyped ASTs and fully typed code representations anchored by the `Program` instance.

### 2.1 TopLevelVisitor
`TopLevelVisitor` performs the first semantic pass, discovering all type definitions (`ClassDef`, `ModuleDef`, `EnumDef`, `StructDef`) and method signatures (`Def`). It also evaluates compile-time platform flags managed by `Crystal::Program#flags` [src/compiler/crystal/semantic/flags.cr:14-16]().

### 2.2 MainVisitor and Type Inference
`MainVisitor` traverses expressions and method bodies, inferring types and performing call resolution via signature matching (`lookup_matches`).

Sources: [src/compiler/crystal/semantic/flags.cr:14-16]()

---

## Phase 3: Macro Expansion

Compile-time metaprogramming is handled by `Crystal::MacroInterpreter`. When a macro invocation is encountered during semantic analysis, the interpreter evaluates the macro code and injects the resulting AST nodes back into the parser flow. Conditional compilation is heavily driven by target flags checked via `has_flag?` or `flag?(...)` [src/compiler/crystal/semantic/flags.cr:23-25]().

Sources: [src/compiler/crystal/semantic/flags.cr:23-25]()

---

## Phase 4: Code Generation

Once the AST is fully typed and normalized via transformers, `Crystal::CodeGenVisitor` translates the typed AST nodes into LLVM Intermediate Representation (IR).

```mermaid
---
title: "Code Generation and Linking Flow (Code Entity Space)"
---
flowchart TD
    Program["Crystal::Program\nsrc/compiler/crystal/compiler.cr"] --> CodeGen["Crystal::CodeGenVisitor\nsrc/compiler/crystal/codegen.cr"]
    CodeGen --> LLVMBuilder["LLVM::Builder\nsrc/llvm/builder.cr"]
    LLVMBuilder --> LLVMModule["LLVM::Module\nsrc/llvm/module.cr"]
    LLVMModule --> LinkAnn["Crystal::LinkAnnotation\nsrc/compiler/crystal/codegen/link.cr"]
    LinkAnn --> LibFlags["Crystal::Program#lib_flags\nsrc/compiler/crystal/codegen/link.cr"]
    LibFlags --> SystemLinker["System Linker (cc / cl.exe)\nsrc/compiler/crystal/compiler.cr:45"]
```

- **Primitives**: Low-level operations are lowered directly using `codegen_primitive`.
- **Parallelism**: Compilation modules can be compiled in parallel across multiple worker threads (`n_threads`) [src/compiler/crystal/compiler.cr:99-106]().

Sources: [src/compiler/crystal/compiler.cr:45-106](), [src/compiler/crystal/codegen/link.cr:7-102]()

---

## Phase 5: Linking

The final stage invokes the system linker (`cc` on POSIX or `cl.exe` on MSVC) defined by `Compiler::DEFAULT_LINKER` or `Compiler::MSVC_LINKER` [src/compiler/crystal/compiler.cr:45-46]().
- Library links and flags are parsed from `@[Link]` annotations into `Crystal::LinkAnnotation` records [src/compiler/crystal/codegen/link.cr:7-102]() and compiled into command-line arguments via `Program#lib_flags` [src/compiler/crystal/codegen/link.cr:123-185]().

Sources: [src/compiler/crystal/compiler.cr:45-46](), [src/compiler/crystal/codegen/link.cr:7-102](), [src/compiler/crystal/codegen/link.cr:123-185]()

---

## Pipeline Summary

| Phase | Core Component | Responsibility |
|-------|----------------|----------------|
| **Parsing** | `Crystal::Parser` | Tokenizes source code into untyped AST nodes [src/compiler/crystal/compiler.cr:44-59]() |
| **Semantic (Top)** | `TopLevelVisitor` | Declares types, modules, and method signatures |
| **Semantic (Main)** | `MainVisitor` | Performs type inference, call resolution, and type checking |
| **Macro Expansion**| `Crystal::MacroInterpreter` | Evaluates compile-time meta-programming constructs |
| **Code Generation**| `Crystal::CodeGenVisitor` | Translates typed AST into LLVM IR modules |
| **Linking** | System Linker (`cc` / `cl.exe`) | Combines object files into binaries [src/compiler/crystal/compiler.cr:45-46]() |

Sources: [src/compiler/crystal/compiler.cr:44-59]()

---

# Page: Lexer and Tokenization

# Lexer and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [spec/compiler/formatter/formatter_spec.cr](spec/compiler/formatter/formatter_spec.cr)
- [spec/compiler/lexer/lexer_comment_spec.cr](spec/compiler/lexer/lexer_comment_spec.cr)
- [spec/compiler/lexer/lexer_doc_spec.cr](spec/compiler/lexer/lexer_doc_spec.cr)
- [spec/compiler/lexer/lexer_macro_spec.cr](spec/compiler/lexer/lexer_macro_spec.cr)
- [spec/compiler/lexer/lexer_objects/strings.cr](spec/compiler/lexer/lexer_objects/strings.cr)
- [spec/compiler/lexer/lexer_spec.cr](spec/compiler/lexer/lexer_spec.cr)
- [spec/compiler/lexer/lexer_string_array_spec.cr](spec/compiler/lexer/lexer_string_array_spec.cr)
- [spec/compiler/lexer/lexer_string_spec.cr](spec/compiler/lexer/lexer_string_spec.cr)
- [spec/compiler/lexer/location_spec.cr](spec/compiler/lexer/location_spec.cr)
- [spec/compiler/parser/inspect_spec.cr](spec/compiler/parser/inspect_spec.cr)
- [spec/compiler/parser/parser_spec.cr](spec/compiler/parser/parser_spec.cr)
- [spec/compiler/parser/to_s_spec.cr](spec/compiler/parser/to_s_spec.cr)
- [spec/compiler/parser/warnings_spec.cr](spec/compiler/parser/warnings_spec.cr)
- [spec/std/crystal/syntax_highlighter/colorize_spec.cr](spec/std/crystal/syntax_highlighter/colorize_spec.cr)
- [spec/std/crystal/syntax_highlighter/html_spec.cr](spec/std/crystal/syntax_highlighter/html_spec.cr)
- [spec/std/data/test_template2.ecr](spec/std/data/test_template2.ecr)
- [spec/std/data/test_template3.ecr](spec/std/data/test_template3.ecr)
- [spec/std/data/test_template4.ecr](spec/std/data/test_template4.ecr)
- [spec/std/data/test_template5.ecr](spec/std/data/test_template5.ecr)
- [spec/std/data/test_template6.ecr](spec/std/data/test_template6.ecr)
- [spec/std/data/test_template7.ecr](spec/std/data/test_template7.ecr)
- [spec/std/ecr/ecr_lexer_spec.cr](spec/std/ecr/ecr_lexer_spec.cr)
- [spec/std/ecr/ecr_spec.cr](spec/std/ecr/ecr_spec.cr)
- [src/compiler/crystal/syntax/ast.cr](src/compiler/crystal/syntax/ast.cr)
- [src/compiler/crystal/syntax/lexer.cr](src/compiler/crystal/syntax/lexer.cr)
- [src/compiler/crystal/syntax/location.cr](src/compiler/crystal/syntax/location.cr)
- [src/compiler/crystal/syntax/parser.cr](src/compiler/crystal/syntax/parser.cr)
- [src/compiler/crystal/syntax/to_s.cr](src/compiler/crystal/syntax/to_s.cr)
- [src/compiler/crystal/syntax/token.cr](src/compiler/crystal/syntax/token.cr)
- [src/compiler/crystal/syntax/transformer.cr](src/compiler/crystal/syntax/transformer.cr)
- [src/compiler/crystal/tools/formatter.cr](src/compiler/crystal/tools/formatter.cr)
- [src/compiler/crystal/tools/init/template/editorconfig.ecr](src/compiler/crystal/tools/init/template/editorconfig.ecr)
- [src/crystal/syntax_highlighter.cr](src/crystal/syntax_highlighter.cr)
- [src/crystal/syntax_highlighter/colorize.cr](src/crystal/syntax_highlighter/colorize.cr)
- [src/crystal/syntax_highlighter/html.cr](src/crystal/syntax_highlighter/html.cr)
- [src/ecr.cr](src/ecr.cr)
- [src/ecr/lexer.cr](src/ecr/lexer.cr)
- [src/ecr/macros.cr](src/ecr/macros.cr)
- [src/ecr/process.cr](src/ecr/process.cr)
- [src/ecr/processor.cr](src/ecr/processor.cr)

</details>



## Purpose and Scope

The Lexer is the initial phase of the Crystal compiler's compilation pipeline. It transforms raw Crystal source code text into a stream of tokens that represent the smallest meaningful elements of the language, such as keywords, identifiers, literals, operators, punctuation, and macro-specific tokens. This page details the lexical analysis mechanisms, including how the `Crystal::Lexer` handles various token types like strings, numbers, operators, keywords, and the macro constructs unique to Crystal.

For how tokens are consumed to build the Abstract Syntax Tree (AST), refer to [Parser and AST Construction (2.3)]().

Sources: [src/compiler/crystal/syntax/lexer.cr:7-94](), [src/compiler/crystal/syntax/parser.cr:6-24]()

---

## Overview

The Lexer operates by scanning the source code character-by-character through a buffered character reader (`Char::Reader`) and generating a sequence of `Token` objects. Each token encapsulates a lexical unit's type (`Token::Kind`), textual value, and location information (line and column numbers). The Lexer supports complex language features like string interpolation, heredocs, macro tokens with nested expression parsing, and numeric literals with type suffixes.

### Key Classes and Components

| Component               | Role                                                                                     | Source Location                        |
|------------------------|------------------------------------------------------------------------------------------|-------------------------------------|
| `Crystal::Lexer`       | Main Lexer class controlling tokenization state machine and generating tokens           | [src/compiler/crystal/syntax/lexer.cr:7-94]()          |
| `Crystal::Token`       | Data structure representing individual tokens with type, value, and location info       | [src/compiler/crystal/syntax/token.cr:85-203]()         |
| `Char::Reader`         | Provides efficient UTF-8 character stream reading from the source string                 | [src/compiler/crystal/syntax/lexer.cr:14-14]()           |
| `Crystal::Parser`      | Parser class that inherits from Lexer and consumes tokens to build the AST               | [src/compiler/crystal/syntax/parser.cr:6-79]()         |
| `StringPool`           | Deduplicates string instances for identifiers and literals to reduce memory usage        | [src/compiler/crystal/syntax/lexer.cr:22-23]()         |

### Lexer Data Flow and State Management

```mermaid
graph TD
    SourceCode["Source Code String"]
    CharReader["Char::Reader @reader"]
    Lexer["Crystal::Lexer next_token()"]
    Token1["Token type: IDENT, value: 'foo'"]
    Token2["Token type: OP_EQ, value: nil"]
    Token3["Token type: NUMBER, value: '42'"]
    Parser["Crystal::Parser parse()"]
    
    SourceCode --> CharReader
    CharReader --> Lexer
    Lexer -->|1st_call| Token1
    Lexer -->|2nd_call| Token2
    Lexer -->|3rd_call| Token3
    Token1 --> Parser
    Token2 --> Parser
    Token3 --> Parser
    
    subgraph "LexerState"
        LineNum["@line_number"]
        ColNum["@column_number"]
        Filename["@filename"]
        CurrentToken["@token"]
    end
    
    Lexer -.-> LineNum
    Lexer -.-> ColNum
    Lexer -.-> Filename
    Lexer -.-> CurrentToken
```

Sources: [src/compiler/crystal/syntax/lexer.cr:7-94](), [src/compiler/crystal/syntax/parser.cr:6-24]()

---

## Token Types and Classification

The Lexer produces tokens documented as the `Token::Kind` enum, comprising over a hundred token kinds covering keywords, operators, literals, macro tokens, and special delimiters [src/compiler/crystal/syntax/token.cr:86-203]().

### Token Categories and Examples

| Category        | Token Types                 | Example Tokens / Usage                          |
|-----------------|-----------------------------|------------------------------------------------|
| Keywords        | `IDENT` with keyword values | `def`, `if`, `class`, `module`, `end`          |
| Identifiers     | `IDENT`, `CONST`            | `foo`, `bar!`, `MyClass`                        |
| Literals        | `NUMBER`, `CHAR`, `SYMBOL`, `STRING` | `42`, `'a'`, `:symbol`, `"hello"`             |
| Operators       | `OP_*` variants             | `!`, `==`, `&&`, `||`, `+`, `-`, `*`, etc.    |
| Delimiters      | `OP_LPAREN`, `OP_LCURLY`, etc. | `(`, `)`, `{`, `}`, `[`, `]`                  |
| Special Tokens  | `NEWLINE`, `SPACE`, `EOF`, `COMMENT` | Newline, whitespace, end-of-file, comments     |
| Macro Tokens    | `MACRO_LITERAL`, `MACRO_EXPRESSION_START`, `MACRO_CONTROL_START`, `MACRO_VAR`, `MACRO_END` | `{{`, `{%`, `#{`, `%}}`, macro text           |

### Keyword Identification Logic

Keywords are defined in the `Keyword` enum [src/compiler/crystal/syntax/token.cr:5-83](). They are initially lexed as identifiers but matched against the enum. If the scanned identifier matches a reserved word, the token stores the keyword enum.

```mermaid
graph LR
    Char["CurrentCharacterRangeAZ_"]
    ScanIdent["scan_ident()"]
    CheckKeyword["MatchKeywordEnum"]
    IsKeyword{"IsKeyword?"}
    SetKeyword["SetTokenKeywordEnum"]
    SetIdent["SetTokenIdentString"]
    
    Char --> ScanIdent
    ScanIdent --> CheckKeyword
    CheckKeyword --> IsKeyword
    IsKeyword -->|Yes| SetKeyword
    IsKeyword -->|No| SetIdent
```

Sources: [src/compiler/crystal/syntax/token.cr:5-83](), [spec/compiler/lexer/lexer_spec.cr:156-162]()

---

## Main Tokenization Process

The core function `next_token` drives tokenization [src/compiler/crystal/syntax/lexer.cr:100-112](). It reads the current character state, recognizes token patterns, skips comments and whitespace, and selects the correct lexing routine.

### Tokenization State Machine Flow

```mermaid
graph TD
    Start["next_token()"]
    CheckComment["CheckCurrentCharIsHash"]
    IsComment{"IsComment?"}
    HandleComment["consume_comment() or skip_comment()"]
    
    CheckChar["InspectCurrentChar"]
    IsWhitespace{"IsWhitespace?"}
    IsNewline{"IsNewline?"}
    IsOperator{"IsOperator?"}
    IsDigit{"IsDigit?"}
    IsQuote{"IsQuoteOrDelimiter?"}
    IsIdent{"IsIdentStart?"}
    
    ConsumeWhitespace["consume_whitespace()"]
    HandleNewline["consume_newlines()"]
    ScanNumber["scan_number()"]
    ScanString["delimited_pair()"]
    ScanIdent["scan_ident()"]
    HandleOperator["LexOperators"]
    
    EOF["AssignEOFToken"]
    ReturnToken["ReturnToken"]
    
    Start --> CheckComment
    CheckComment --> IsComment
    IsComment -->|Yes| HandleComment
    IsComment -->|No| CheckChar
    HandleComment --> Start
    
    CheckChar --> IsWhitespace
    IsWhitespace -->|Yes| ConsumeWhitespace
    IsWhitespace -->|No| IsNewline
    
    IsNewline -->|Yes| HandleNewline
    IsNewline -->|No| IsOperator
    
    IsOperator -->|Yes| HandleOperator
    IsOperator -->|No| IsDigit
    
    IsDigit -->|Yes| ScanNumber
    IsDigit -->|No| IsQuote
    
    IsQuote -->|Yes| ScanString
    IsQuote -->|No| IsIdent
    
    IsIdent -->|Yes| ScanIdent
    IsIdent -->|No| EOF
    
    ConsumeWhitespace --> ReturnToken
    HandleNewline --> ReturnToken
    ScanNumber --> ReturnToken
    ScanString --> ReturnToken
    ScanIdent --> ReturnToken
    HandleOperator --> ReturnToken
    EOF --> ReturnToken
```

Sources: [src/compiler/crystal/syntax/lexer.cr:100-250]()

---

## Number Literals

Crystal supports a variety of number literal forms, including integer (signed/unsigned), floating-point, hexadecimal, binary, as well as suffixes indicating precise type hints [spec/compiler/lexer/lexer_spec.cr:169-220]().

### Numeric Literal Formats

The Lexer recognizes these formats and normalizes token values by removing underscores and parsing literal forms [spec/compiler/lexer/lexer_spec.cr:169-220]():

| Example Source | Token Value | Number Kind | Notes                          |
|----------------|-------------|-------------|--------------------------------|
| `42`           | `"42"`      | `i32`       | Default integer                |
| `0xFFFF`       | `"65535"`   | `i32`       | Hexadecimal                   |
| `0b1010`       | `"10"`      | `i32`       | Binary                       |
| `1_000_000`    | `"1000000"` | `i32`       | Underscores ignored          |
| `42_i64`       | `"42"`      | `i64`       | 64-bit integer suffix        |
| `3.14_f32`     | `"3.14"`    | `f32`       | 32-bit floating-point suffix |

### Number Literal in AST

In the AST, number literals are represented as `NumberLiteral` nodes holding the raw value string and the kind of number [src/compiler/crystal/syntax/to_s.cr:75-84]().

Sources: [spec/compiler/lexer/lexer_spec.cr:169-220](), [src/compiler/crystal/syntax/to_s.cr:75-84]()

---

## String Literals and Interpolation

Strings begin with a `DELIMITER_START` token. The Lexer incremental tokenization returns segments including `STRING` tokens, `INTERPOLATION_START` tokens for `#{ ... }`, and `DELIMITER_END`.

### String Tokenization State Diagram

```mermaid
graph TD
    Start["TokenDelimiterStart"]
    NextToken["next_string_token()"]
    
    CheckChar["ReadChar"]
    
    IsEnd{"IsDelimiterEnd?"}
    IsInterpolation{"IsInterpolationStart?"}
    IsEscape{"IsEscapeChar?"}
    IsString["AccumulateString"]
    
    EmitEnd["EmitDelimiterEndToken"]
    EmitInterpolation["EmitInterpolationStartToken"]
    HandleEscape["ProcessEscapeSequence"]
    EmitString["EmitStringToken"]
    
    Start --> NextToken
    NextToken --> CheckChar
    
    CheckChar --> IsEnd
    CheckChar --> IsInterpolation
    CheckChar --> IsEscape
    CheckChar --> IsString
    
    IsEnd -->|Yes| EmitEnd
    IsInterpolation -->|Yes| EmitInterpolation
    IsEscape -->|Yes| HandleEscape
    IsString --> EmitString
    
    EmitInterpolation --> NextToken
    HandleEscape --> EmitString
    EmitString --> NextToken
```

Sources: [src/compiler/crystal/syntax/lexer.cr:104-110](), [spec/compiler/lexer/lexer_string_spec.cr:5-62]()

---

## Heredoc Handling

Heredocs are multi-line string literals introduced with `<<-`. The Lexer maintains a queue of heredocs (`@heredocs`) that are processed when encountering a newline [src/compiler/crystal/syntax/lexer.cr:28-29]().

### Heredoc Tokenization Flow

```mermaid
graph TD
    Detect["DetectHeredocStart"]
    ScanID["ScanHeredocDelimiter"]
    StoreInQueue["PushToHeredocsQueue"]
    EmitStartToken["EmitDelimiterStart"]
    
    OnNewline["EncounterNewline"]
    ProcessHeredocs["ProcessHeredocsQueue"]
    ScanContent["ScanHeredocLine"]
    CheckTerminator{"MatchesTerminator?"}
    
    EmitStringToken["EmitStringToken"]
    EmitEndToken["EmitDelimiterEnd"]
    
    Detect --> ScanID
    ScanID --> StoreInQueue
    StoreInQueue --> EmitStartToken
    EmitStartToken --> OnNewline
    OnNewline --> ProcessHeredocs
    ProcessHeredocs --> ScanContent
    ScanContent --> CheckTerminator
    CheckTerminator -->|No| EmitStringToken
    CheckTerminator -->|Yes| EmitEndToken
    EmitStringToken --> ScanContent
```

Sources: [src/compiler/crystal/syntax/lexer.cr:215-220](), [spec/compiler/lexer/lexer_string_spec.cr:158-170]()

---

## Macro Token Handling

Crystal features distinct lexical token types to represent macro literal text and embedded macro constructs.

### Macro Token Types

| Token Kind               | Description                                        |
|--------------------------|--------------------------------------------------|
| `MACRO_LITERAL`          | Plain literal text in macro context               |
| `MACRO_EXPRESSION_START` | Start of a macro expression: `{{`                 |
| `MACRO_CONTROL_START`    | Start of macro control: `{%`                        |
| `MACRO_VAR`              | Expression marker inside macro strings: `#{`       |
| `MACRO_END`              | End of the macro zone                              |

The Lexer uses `next_macro_token` to handle these states [spec/compiler/lexer/lexer_macro_spec.cr:11](). It tracks nesting levels for keywords like `if`, `begin`, `def`, etc., to identify the macro's end [spec/compiler/lexer/lexer_macro_spec.cr:46-53]().

Sources: [src/compiler/crystal/syntax/lexer.cr:79-88](), [spec/compiler/lexer/lexer_macro_spec.cr:7-77]()

---

## Integration with Parser

The `Crystal::Parser` class subclasses `Crystal::Lexer` [src/compiler/crystal/syntax/parser.cr:6](). The Parser drives the Lexer through:

- `next_token_skip_statement_end` to skip whitespace and reach meaningful tokens [src/compiler/crystal/syntax/parser.cr:85]().
- Flag `slash_is_regex` in the Lexer to disambiguate `/` between regex and division [src/compiler/crystal/syntax/parser.cr:114]().
- Token location tracking, which the Parser attaches to AST nodes via `at(@token.location)` [src/compiler/crystal/syntax/parser.cr:134]().

Sources: [src/compiler/crystal/syntax/parser.cr:6-134]()

---

## Performance Considerations

- **String Pooling**: `StringPool` interns identifiers and literals to reduce memory overhead [src/compiler/crystal/syntax/lexer.cr:22-23]().
- **Efficient UTF-8 Reading**: `Char::Reader` provides codepoint-level access without allocations [src/compiler/crystal/syntax/lexer.cr:14-14]().
- **Token Reuse**: The Lexer updates a pre-allocated `@token` instance in-place [src/compiler/crystal/syntax/lexer.cr:63]().

Sources: [src/compiler/crystal/syntax/lexer.cr:14-63]()

---

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TB
    NL_SourceCode["Crystal Source Code (text)"]
    CharReader["Char::Reader (src/compiler/crystal/syntax/lexer.cr)"]
    Lexer["Crystal::Lexer (src/compiler/crystal/syntax/lexer.cr)"]
    Token["Crystal::Token (src/compiler/crystal/syntax/token.cr)"]
    Parser["Crystal::Parser (src/compiler/crystal/syntax/parser.cr)"]
    AST["Crystal::ASTNode (src/compiler/crystal/syntax/ast.cr)"]

    NL_SourceCode --> CharReader
    CharReader --> Lexer
    Lexer --> Token
    Token --> Parser
    Parser --> AST
```

Sources: [src/compiler/crystal/syntax/lexer.cr:7-94](), [src/compiler/crystal/syntax/parser.cr:6-79](), [src/compiler/crystal/syntax/ast.cr:39-47]()

---

# Page: Parser and AST Construction

# Parser and AST Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/formatter/formatter_spec.cr](spec/compiler/formatter/formatter_spec.cr)
- [spec/compiler/lexer/lexer_comment_spec.cr](spec/compiler/lexer/lexer_comment_spec.cr)
- [spec/compiler/lexer/lexer_doc_spec.cr](spec/compiler/lexer/lexer_doc_spec.cr)
- [spec/compiler/lexer/lexer_macro_spec.cr](spec/compiler/lexer/lexer_macro_spec.cr)
- [spec/compiler/lexer/lexer_spec.cr](spec/compiler/lexer/lexer_spec.cr)
- [spec/compiler/parser/parser_spec.cr](spec/compiler/parser/parser_spec.cr)
- [spec/compiler/parser/to_s_spec.cr](spec/compiler/parser/to_s_spec.cr)
- [src/compiler/crystal/syntax/ast.cr](src/compiler/crystal/syntax/ast.cr)
- [src/compiler/crystal/syntax/lexer.cr](src/compiler/crystal/syntax/lexer.cr)
- [src/compiler/crystal/syntax/parser.cr](src/compiler/crystal/syntax/parser.cr)
- [src/compiler/crystal/syntax/to_s.cr](src/compiler/crystal/syntax/to_s.cr)
- [src/compiler/crystal/syntax/token.cr](src/compiler/crystal/syntax/token.cr)
- [src/compiler/crystal/syntax/transformer.cr](src/compiler/crystal/syntax/transformer.cr)
- [src/compiler/crystal/tools/formatter.cr](src/compiler/crystal/tools/formatter.cr)

</details>



## Purpose and Scope

This document describes how the Crystal compiler's `Parser` transforms a stream of tokens from the `Lexer` into an Abstract Syntax Tree (AST). The parser implements recursive descent parsing to build a hierarchical tree representation of Crystal source code. For information about tokenization, see [Lexer and Tokenization](2.2). For information about how the AST is formatted back to source code, see [AST Formatting](2.4).

Sources: [src/compiler/crystal/syntax/parser.cr:1-100]()

---

## Parser Architecture

### Parser Class Structure

The `Parser` class inherits from `Lexer`, enabling it to consume tokens while leveraging lexical analysis routines. It keeps track of various parser state variables, such as nested definitions, variable scopes, and unclosed constructs [src/compiler/crystal/syntax/parser.cr:6-78]().

You initialize the parser and parse source code with:

```crystal
Parser.new(str, string_pool, var_scopes).parse
```

**Key Parser State Variables:**

| State Variable | Purpose |
|----------------|---------|
| `@var_scopes` | Stack of variable scopes (`Array(Set(String))`), to track current local variable declarations and usage. [src/compiler/crystal/syntax/parser.cr:27]() |
| `@def_nest` | Nesting level of method definitions, controls parsing of def bodies. [src/compiler/crystal/syntax/parser.cr:17]() |
| `@fun_nest` | Nesting level of C function definitions inside `lib` blocks. [src/compiler/crystal/syntax/parser.cr:18]() |
| `@type_nest` | Nesting level of type declarations (e.g., inside `struct`, `class`). [src/compiler/crystal/syntax/parser.cr:19]() |
| `@unclosed_stack` | Stack tracking unclosed constructs, such as `do`, `if`, or blocks, assisting in error detection and recovery. [src/compiler/crystal/syntax/parser.cr:29]() |
| `@stop_on_do` | Flag controlling whether a `do` keyword belongs to current call context or enclosing one. [src/compiler/crystal/syntax/parser.cr:76]() |
| `@no_type_declaration` | Counter preventing type declarations in restricted parsing contexts. [src/compiler/crystal/syntax/parser.cr:51]() |

The parser also manages other flags such as `@calls_super`, `@in_macro_expression`, and tracking of block argument names [src/compiler/crystal/syntax/parser.cr:30-48]().

Sources: [src/compiler/crystal/syntax/parser.cr:6-78]()

### Parsing Modes

`Parser::ParseMode` is an enum that controls behavior depending on the source code context. This is important because inner constructs like a C `struct` declaration inside a `lib` block require different parsing rules than ordinary Crystal code [src/compiler/crystal/syntax/parser.cr:7-12]().

Title: Parser ParseMode Contexts
```mermaid
graph TD
    ParseMode["Parser::ParseMode"]
    Normal["ParseMode::Normal<br/>Standard Crystal parsing"]
    Lib["ParseMode::Lib<br/>Inside a lib block"]
    LibStructOrUnion["ParseMode::LibStructOrUnion<br/>Parsing C struct/union body"]
    Enum["ParseMode::Enum<br/>Enum body"]

    ParseMode --> Normal
    ParseMode --> Lib
    ParseMode --> LibStructOrUnion
    ParseMode --> Enum
```

Sources: [src/compiler/crystal/syntax/parser.cr:7-12](), [src/compiler/crystal/syntax/parser.cr:90-101]()

---

## AST Node Hierarchy

### Base ASTNode Class

Every AST node inherits from the abstract class `Crystal::ASTNode`, which provides location-tracking, cloning, and the visitor pattern interface for traversal and transformation [src/compiler/crystal/syntax/ast.cr:39-153]().

Title: ASTNode Base Class Entity Structure
```mermaid
graph TD
    ASTNode["Crystal::ASTNode<br/>src/compiler/crystal/syntax/ast.cr"]

    location["location : Location?<br/>Start position"]
    end_location["end_location : Location?<br/>End position"]
    doc["doc : String?<br/>Documentation string"]

    clone["clone()<br/>Deep copy including location"]
    accept["accept(visitor : Visitor)<br/>Visitor pattern"]

    ASTNode --> location
    ASTNode --> end_location
    ASTNode --> doc
    ASTNode --> clone
    ASTNode --> accept
```

Sources: [src/compiler/crystal/syntax/ast.cr:39-153]()

### Major AST Node Categories

Title: ASTNode Subclasses and Categories
```mermaid
graph TD
    ASTNode["Crystal::ASTNode"]

    Literals["Literals"]
    Expressions_["Expressions and Containers"]
    Calls["Calls and Method Invocations"]
    Defs["Definitions and Declarations"]
    Control["Control Flow Constructs"]
    Types["Type-related AST Nodes"]

    ASTNode --> Literals
    ASTNode --> Expressions_
    ASTNode --> Calls
    ASTNode --> Defs
    ASTNode --> Control
    ASTNode --> Types

    Literals --> NilLiteral["NilLiteral"]
    Literals --> BoolLiteral["BoolLiteral"]
    Literals --> NumberLiteral["NumberLiteral"]
    Literals --> CharLiteral["CharLiteral"]
    Literals --> StringLiteral["StringLiteral"]
    Literals --> ArrayLiteral["ArrayLiteral"]
    Literals --> HashLiteral["HashLiteral"]

    Expressions_ --> Expressions["Expressions (list of ASTNodes)"]
    Expressions_ --> Nop["Nop (empty expression)"]

    Calls --> Call["Call (method/function invocation)"]
    Calls --> Block["Block (closures)"]

    Defs --> Def["Def (method definition)"]
    Defs --> ClassDef["ClassDef (class)"]
    Defs --> ModuleDef["ModuleDef (module)"]
    Defs --> Macro["Macro (compile-time macro)"]

    Control --> If["If"]
    Control --> Unless["Unless"]
    Control --> Case["Case"]
    Control --> While["While"]

    Types --> Path["Path (type path)"]
    Types --> Generic["Generic (generic type)"]
    Types --> Union["Union (union type)"]
    Types --> ProcNotation["ProcNotation (lambda notation)"]
```

Sources: [src/compiler/crystal/syntax/ast.cr:115-230]()

---

## Recursive Descent Parsing

### Top-Level Parsing Flow

Parsing begins from the `parse` method, which triggers token consumption and leads down a chain of recursive parsing methods to handle expressions, assignments, and finer-grained constructs [src/compiler/crystal/syntax/parser.cr:84-131]().

Title: Recursive Descent Parsing Flow
```mermaid
graph TD
    parse_start["Parser.parse()<br/>Entry point"]

    parse_expressions["parse_expressions()<br/>Parse statement list (Expressions)"]

    parse_multi_assign["parse_multi_assign()<br/>Handle multi-assignment like a, b = 1, 2"]

    parse_expression["parse_expression()<br/>Parse single expression"]

    parse_op_assign["parse_op_assign()<br/>Assignment and operator handling"]

    parse_question_colon["parse_question_colon()<br/>Parse ternary ? : operator"]

    parse_range["parse_range()<br/>Parse range literals"]

    parse_or["parse_or()<br/>Parse logical or operator (||)"]

    parse_start --> parse_expressions
    parse_expressions --> parse_multi_assign
    parse_multi_assign --> parse_expression
    parse_expression --> parse_op_assign
    parse_op_assign --> parse_question_colon
    parse_question_colon --> parse_range
    parse_range --> parse_or
```

Sources: [src/compiler/crystal/syntax/parser.cr:84-131](), [src/compiler/crystal/syntax/parser.cr:581-629]()

### Operator Precedence Hierarchy

The parser enforces operator precedence by the order of nested parsing calls, from low precedence operators at top levels down to high precedence [src/compiler/crystal/syntax/parser.cr:581-629]().

Title: Operator Precedence Method Chain
```mermaid
graph TD
    or["parse_or()<br/>Logical OR (`||`) - lowest precedence"]
    and["parse_and()<br/>Logical AND (`&&`)"]
    equality["parse_equality()<br/>Equality (`==`, `<=`, `>`, `>=`)"]
    cmp["parse_cmp()<br/>Comparison (`==`, `!=`, `=~`, `!~`)"]
    logical_or["parse_logical_or()<br/>Bitwise OR, XOR (`|`, `^`)"]
    logical_and["parse_logical_and()<br/>Bitwise AND (`&`)"]
    shift["parse_shift()<br/>Shift operators (`<<`, `>>`)"]
    add_sub["parse_add_or_sub()<br/>Addition/Subtraction (`+`, `-`)"]
    mul_div["parse_mul_or_div()<br/>Multiplication, division, modulo (`*`, `/`, `//`, `%`)"]
    pow["parse_pow()<br/>Exponentiation (`**`) - highest precedence"]

    or --> and
    and --> equality
    equality --> cmp
    cmp --> logical_or
    logical_or --> logical_and
    logical_and --> shift
    shift --> add_sub
    add_sub --> mul_div
    mul_div --> pow
```

Sources: [src/compiler/crystal/syntax/parser.cr:581-629]()

---

## Key Parsing Workflows

### Multi-Assignment and Expression Parsing

The parser handles multiple assignments by recognizing commas between left-hand side targets and also supports splats (`*`) [src/compiler/crystal/syntax/parser.cr:133-239]().

Title: Multi-Assignment Parsing Workflow
```mermaid
graph TD
    parse_expressions["parse_expressions()"]

    check_end["If next token is end_token? (e.g. EOF or block end)"]

    parse_multi["parse_multi_assign()"]

    skip_stmt["skip_statement_end() - consume statement separators"]

    loop_check["Loop: are there more expressions?"]

    create_expr["Create Expressions container node"]

    parse_expressions --> check_end
    check_end -->|yes| return_nop["Return Nop (empty)"]
    check_end -->|no| parse_multi
    parse_multi --> skip_stmt
    skip_stmt --> loop_check
    loop_check -->|yes| parse_multi
    loop_check -->|no| create_expr
```

Sources: [src/compiler/crystal/syntax/parser.cr:103-240]()

### Method and Call Parsing

After parsing atomic expressions (e.g., literals, identifiers), the parser handles method chaining, calls with arguments, and blocks [src/compiler/crystal/syntax/parser.cr:660-877]().

Title: Method Suffix and Call Parsing
```mermaid
graph TD
    atomic["parse_atomic()<br/>e.g. Var, Int, Const, or literal expression"]

    suffix_loop["parse_atomic_method_suffix()"]

    check_dot["Check for '.' or '::' method access or scope resolution"]

    parse_name["Parse method or constant name"]

    parse_args["parse_call_args() - parse method call arguments"]

    parse_block["parse_block() - parse block argument {...} or do..end"]

    create_call["Create Call AST node"]

    atomic --> suffix_loop
    suffix_loop --> check_dot
    check_dot -->|yes| parse_name
    check_dot -->|no| return_atomic["Return atomic expression"]
    parse_name --> parse_args
    parse_args --> parse_block
    parse_block --> create_call
    create_call --> suffix_loop
```

Sources: [src/compiler/crystal/syntax/parser.cr:660-877]()

---

## Metadata and Location Tracking

### Location Information

Every AST node stores `location` (start position) and `end_location` (end position), both optional. This information is used for error reporting, diagnostics, and source-to-AST mapping [src/compiler/crystal/syntax/ast.cr:40-76]().

Sources: [src/compiler/crystal/syntax/ast.cr:40-76]()

### Documentation Comments

The parser attaches doc comments to definitions if `wants_doc` is enabled [src/compiler/crystal/syntax/parser.cr:20-50](). How this works:
1. The `Lexer` marks a comment as a "doc comment" if it appears on a line before a definition token [src/compiler/crystal/syntax/lexer.cr:102-109]().
2. The `Parser` stores and attaches this doc comment text as the `doc` property to AST nodes like `Def`, `ClassDef`, or `ModuleDef` during parsing [src/compiler/crystal/syntax/parser.cr:20-50]().

Sources: [src/compiler/crystal/syntax/lexer.cr:100-130](), [src/compiler/crystal/syntax/parser.cr:20-50]()

---

## Variable Scope Management

To distinguish between method calls like `foo()` and variable accesses like `foo`, the parser tracks local variable scopes [src/compiler/crystal/syntax/parser.cr:27]():
- `@var_scopes` is a stack of sets containing variable names in scope [src/compiler/crystal/syntax/parser.cr:27]().
- When an assignment like `x = 1` occurs, `x` is added to the top scope set.
- When encountering an identifier, scope checks determine if it is a local variable or a method call.

Sources: [src/compiler/crystal/syntax/parser.cr:27]()

---

## Summary of Data Flow

Title: Data Flow from Source to AST and Serialization
```mermaid
graph TD
    A["Source Code String"] --> B["Lexer.new(string)"]
    B --> C["Token Stream (Tokens)"]
    C --> D["Parser.new(token_stream).parse"]
    D --> E["Abstract Syntax Tree (ASTNode)"]
    E --> F["ASTNode.clone / Transformer / Modifier passes"]
    F --> G["Modified ASTNode"]
    G --> H["ToSVisitor / Formatter"]
    H --> I["Formatted Source Code String"]

    subgraph "Lexing and Parsing Phase"
        B
        C
        D
    end

    subgraph "AST Handling and Serialization"
        F
        G
        H
        I
    end
```

Sources: [src/compiler/crystal/syntax/parser.cr:84-88](), [src/compiler/crystal/syntax/ast.cr:80-86](), [src/compiler/crystal/tools/formatter.cr:8-24]()

---

## Code Entity Mapping Diagrams

### Diagram 1: From Source Code Through Parser Methods

Title: Code Entity Mapping for Parsing Pipeline
```mermaid
graph TD
    Source["Source Code (string)"]
    LexerEntity["Crystal::Lexer<br/>src/compiler/crystal/syntax/lexer.cr"]
    ParserEntity["Crystal::Parser<br/>src/compiler/crystal/syntax/parser.cr"]

    Source --> nextToken["Lexer#next_token()"]
    nextToken --> parseMethod["Parser#parse()"]
    parseMethod --> parseExpressions["Parser#parse_expressions()"]
    parseExpressions --> multiAssign["Parser#parse_multi_assign()"]
    multiAssign --> expression["Parser#parse_expression()"]
    expression --> opAssign["Parser#parse_op_assign()"]
    opAssign --> otherParsingMethods["Parser#parse_question_colon()<br/>Parser#parse_range()<br/>Parser#parse_or()"]

    classDefParse["class, module, def parsing"]
    callParse["Parser#parse_atomic_method_suffix()<br/>Calls and method chains"]

    ParserEntity -.-> classDefParse
    ParserEntity -.-> callParse
```

Sources: [src/compiler/crystal/syntax/parser.cr:84-180](), [src/compiler/crystal/syntax/lexer.cr:31-110]()

---

### Diagram 2: AST Hierarchy with Parsing Entry Points

Title: Code Entity Mapping for AST Nodes and Parsing
```mermaid
graph TD
    ASTNodeEntity["Crystal::ASTNode<br/>src/compiler/crystal/syntax/ast.cr"]

    ExpressionsEntity["Crystal::Expressions<br/>Statement container"]
    CallEntity["Crystal::Call<br/>Method call"]
    DefEntity["Crystal::Def<br/>Method definition"]
    LiteralEntity["Crystal::Literal<br/>Nil, Bool, Number, String, Char"]

    ASTNodeEntity --> ExpressionsEntity
    ASTNodeEntity --> CallEntity
    ASTNodeEntity --> DefEntity
    ASTNodeEntity --> LiteralEntity

    parseExpressions_["Parser#parse_expressions()<br/>-> Expressions"]
    parseCall_["Parser#parse_atomic_method_suffix()<br/>-> Call"]
    parseDef_["Parser#parse_def()<br/>-> Def"]
    parseLiteral_["Parser#parse_literal()<br/>-> literal nodes"]

    parseExpressions_ --> ExpressionsEntity
    parseCall_ --> CallEntity
    parseDef_ --> DefEntity
    parseLiteral_ --> LiteralEntity
```

Sources: [src/compiler/crystal/syntax/parser.cr:84-180](), [src/compiler/crystal/syntax/ast.cr:39-200]()

---

## Summary

The Crystal `Parser` operates as a recursive descent parser building a rich AST from token streams generated by the `Lexer`. This design supports Crystal's expressive grammar and compile-time features with detailed location tracking and variable scope awareness. Parsing is modularized into layered syntactic constructs ensuring proper operator precedence and support for multi-assignments, method calls, and control flow.

Sources: [src/compiler/crystal/syntax/parser.cr:1-100](), [src/compiler/crystal/syntax/ast.cr:39-153]()

---

# Page: AST Formatting

# AST Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/compiler_spec.cr](spec/compiler/compiler_spec.cr)
- [spec/compiler/crystal/tools/doc/project_info_spec.cr](spec/compiler/crystal/tools/doc/project_info_spec.cr)
- [spec/compiler/crystal/tools/format_spec.cr](spec/compiler/crystal/tools/format_spec.cr)
- [spec/compiler/data/compiler_sample](spec/compiler/data/compiler_sample)
- [spec/compiler/formatter/formatter_spec.cr](spec/compiler/formatter/formatter_spec.cr)
- [spec/compiler/lexer/lexer_comment_spec.cr](spec/compiler/lexer/lexer_comment_spec.cr)
- [spec/compiler/lexer/lexer_doc_spec.cr](spec/compiler/lexer/lexer_doc_spec.cr)
- [spec/compiler/lexer/lexer_macro_spec.cr](spec/compiler/lexer/lexer_macro_spec.cr)
- [spec/compiler/lexer/lexer_spec.cr](spec/compiler/lexer/lexer_spec.cr)
- [spec/compiler/parser/parser_spec.cr](spec/compiler/parser/parser_spec.cr)
- [spec/compiler/parser/to_s_spec.cr](spec/compiler/parser/to_s_spec.cr)
- [spec/std/io/file_descriptor_spec.cr](spec/std/io/file_descriptor_spec.cr)
- [src/compiler/crystal/syntax/ast.cr](src/compiler/crystal/syntax/ast.cr)
- [src/compiler/crystal/syntax/lexer.cr](src/compiler/crystal/syntax/lexer.cr)
- [src/compiler/crystal/syntax/parser.cr](src/compiler/crystal/syntax/parser.cr)
- [src/compiler/crystal/syntax/to_s.cr](src/compiler/crystal/syntax/to_s.cr)
- [src/compiler/crystal/syntax/token.cr](src/compiler/crystal/syntax/token.cr)
- [src/compiler/crystal/syntax/transformer.cr](src/compiler/crystal/syntax/transformer.cr)
- [src/compiler/crystal/tools/doc/project_info.cr](src/compiler/crystal/tools/doc/project_info.cr)
- [src/compiler/crystal/tools/formatter.cr](src/compiler/crystal/tools/formatter.cr)

</details>



## Purpose and Scope

AST Formatting is responsible for converting Crystal’s Abstract Syntax Tree (AST) back into source code with consistent styling that preserves comments and respects formatting conventions. Unlike simple AST-to-string visitors, the `Formatter` attentively synchronizes with the lexer's raw token stream to maintain original comments and whitespace significance, especially in complex constructs such as heredocs.

This component underpins the `crystal tool format` feature, ensuring Crystal codebases maintain uniform style and readability without semantic loss.

Sources: [src/compiler/crystal/tools/formatter.cr:4-24](), [src/compiler/crystal/syntax/to_s.cr:1-12]()

---

## Architecture Overview

The formatting system operates by:

- Parsing source code to generate an AST.
- Re-lexing the same source with comments and raw data enabled.
- Traversing the AST via a visitor pattern, named `Crystal::Formatter`.
- Emitting formatted source code by correlating AST nodes and lexer tokens.
- Preserving and placing comments appropriately.
- Handling special cases, such as heredocs and alignment in hashes or multi-assignments.

This dual traversal ensures correct semantics and coherent layout.

### Formatting Pipeline

```mermaid
graph TB
    SourceCode["Source Code (String)"]
    Parser["Crystal::Parser"]
    AST["Crystal::ASTNode"]

    Formatter["Crystal::Formatter"]
    LexerInstance["Crystal::Lexer"]
    TokenStream["Crystal::Token"]

    Output["IO::Memory"]

    SourceCode --> Parser
    Parser --> AST
    SourceCode --> LexerInstance

    AST --> Formatter
    Formatter --> LexerInstance
    LexerInstance --> TokenStream

    Formatter --> Output

    subgraph "Formatter State"
        Indent["@indent: Int32"]
        Line["@line, @column: Int32"]
        LineOutput["@line_output: IO::Memory"]
        Flags["@wrote_newline<br/>@wrote_comment<br/>@exp_needs_indent"]
    end

    Formatter -.-> Indent
    Formatter -.-> Line
    Formatter -.-> LineOutput
    Formatter -.-> Flags
```

The `Formatter` relies on structural information from the AST and raw token input from the `Lexer` to faithfully reproduce source code formatting while preserving comments and spacing.

Sources: [src/compiler/crystal/tools/formatter.cr:9-24](), [src/compiler/crystal/syntax/parser.cr:23-25](), [src/compiler/crystal/tools/formatter.cr:106-114]()

---

## Core Components

### Formatter Class

The `Formatter` class (`Crystal::Formatter`) inherits from the AST `Visitor` pattern and accepts an original source string for initialization [src/compiler/crystal/tools/formatter.cr:8-105](). It constructs an internal `Lexer` instance configured with:

- `comments_enabled = true`: to capture all comments [src/compiler/crystal/tools/formatter.cr:107](),
- `count_whitespace = true`: to track whitespace positioning [src/compiler/crystal/tools/formatter.cr:108](),
- `wants_raw = true`: to preserve raw tokens for accurate formatting [src/compiler/crystal/tools/formatter.cr:109]().

During AST traversal, the formatter steps through tokens from this lexer in lockstep, emitting properly formatted code while inserting comments and spacing as needed.

Sources: [src/compiler/crystal/tools/formatter.cr:8-159](), [src/compiler/crystal/syntax/lexer.cr:7-18](), [src/compiler/crystal/tools/formatter.cr:106-110]()

### Key Instance Variables

| Variable | Type | Description |
|---|---|---|
| `@lexer` | `Crystal::Lexer` | Lexer instance that re-lexes source tracking comments, whitespace, and raw tokens. |
| `@token` | `Crystal::Token` | Current token from `@lexer` used to synchronize lexing position with AST visitation. |
| `@output` | `IO::Memory` | Main output buffer accumulating the formatted source code. |
| `@indent` | `Int32` | Current indentation depth in spaces. |
| `@line_output` | `IO::Memory` | Buffer for the current line, allowing indentation and trailing whitespace adjustments. |
| `@no_rstrip_lines` | `Set(Int32)` | Set of line numbers (e.g., heredoc lines) on which trimming trailing whitespace is avoided. |
| `@doc_comments` | `Array(CommentInfo)` | Tracks doc comments for proper placement. |
| `@heredoc_fixes` | `Array(HeredocFix)` | Records necessary fixes for heredoc indentation restoration. |
| `@hash_infos`, `@assign_infos`, `@when_infos` | `Array(AlignInfo)` | Track alignment information to vertically align hashes, assignments, and when branches. |

Sources: [src/compiler/crystal/tools/formatter.cr:65-103](), [src/compiler/crystal/tools/formatter.cr:106-128](), [src/compiler/crystal/tools/formatter.cr:148-149]()

### Alignment and Metadata Records

- **AlignInfo**: Holds `id` and column positions to assist in aligning expressions vertically (`when` clauses, hash keys, assignments) [src/compiler/crystal/tools/formatter.cr:26-36]().
- **CommentInfo**: Maintains doc comment line ranges and formatting flags for correct output placement [src/compiler/crystal/tools/formatter.cr:38-48]().
- **HeredocFix**: Captures necessary line and indentation offset adjustments for heredocs [src/compiler/crystal/tools/formatter.cr:50-53]().
- **HeredocInfo**: Contains detailed state for a heredoc, such as indentation and token information [src/compiler/crystal/tools/formatter.cr:55-63]().

These are essential for the formatter to fulfill stylistic spacing and comment requirements.

Sources: [src/compiler/crystal/tools/formatter.cr:26-63]()

---

## Formatting Process

### Implementation Details

The formatter employs an AST visitor pattern with manual lex token control to:

- Synchronize node visitation with token consumption,
- Emit source elements, including comments and whitespace,
- Manage indentation levels,
- Insert line breaks and spacing conforming to Crystal's style guide.

#### Expressions Node

When visiting an `Expressions` node, the formatter handles several scenarios:

- Single-expression parentheses blocks [src/compiler/crystal/tools/formatter.cr:172-199](),
- `begin ... end` blocks with special indentation [src/compiler/crystal/tools/formatter.cr:222-238](),
- Multiple expressions separated by semicolons or newlines.

It carefully consumes statement separators from the lexer's token stream, ensuring code styling and comment placement are properly aligned.

Relevant code is in the visitor method `visit(node : Expressions)` which manages indentation, token skipping, and node iteration [src/compiler/crystal/tools/formatter.cr:171-240]().

Sources: [src/compiler/crystal/tools/formatter.cr:171-240]()

### Token Synchronization and Comments

The formatter advances the lexer with `next_token` and `skip_space_or_newline`. Encountered comments (`Token::COMMENT`) are output immediately by the formatter, preserving both inline and standalone comments.

This token-level control allows the formatter to preserve all comments exactly where they appear in the source, a capability not available in pure AST-based stringification.

Sources: [src/compiler/crystal/tools/formatter.cr:106-114](), [src/compiler/crystal/syntax/lexer.cr:114-130]()

### Entry Point Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as Client
    participant Formatter as Crystal::Formatter
    participant Parser as Crystal::Parser
    participant Lexer as Crystal::Lexer
    participant ASTNode as ASTNode

    Client->>Formatter: Crystal.format(source)
    Formatter->>Parser: Parser.new(source)
    Parser->>Parser: parse()
    Parser-->>Formatter: returns AST (Expressions)

    Formatter->>Lexer: Lexer.new(source, comments_enabled=true, wants_raw=true)
    ASTNode->>Formatter: accept(formatter)

    loop Visit each ASTNode
        Formatter->>Lexer: next_token()
        Formatter->>Formatter: emit formatted text
    end

    Formatter->>Client: return formatted string
```

Sources: [src/compiler/crystal/tools/formatter.cr:4-24]()

---

## Special Handling

### Heredocs and String Interpolation

Heredocs require special attention because:

- The lexer records heredoc tokens during lexing [src/compiler/crystal/syntax/lexer.cr:29]().
- Heredoc content lines and their indentation are tracked in `@no_rstrip_lines` to ensure the formatter does not strip trailing whitespace [src/compiler/crystal/tools/formatter.cr:148]().
- `HeredocInfo` stores state about indentation, line, and token to reconstruct heredoc formatting [src/compiler/crystal/tools/formatter.cr:55-63]().

The formatter processes heredocs upon newlines and applies recorded indentation adjustments stored in `@heredoc_fixes`.

Sources: [src/compiler/crystal/syntax/lexer.cr:25-29](), [src/compiler/crystal/tools/formatter.cr:147-149]()

### Alignment Logic

To align multi-line hashes, `case`-`when` branches, and assignments, the formatter first gathers alignment metadata in `@hash_infos`, `@when_infos`, and `@assign_infos` [src/compiler/crystal/tools/formatter.cr:133-135](). It then aligns keys and operators by inserting appropriate whitespace padding.

This preserves readable vertical alignment consistent with Crystal style.

Sources: [src/compiler/crystal/tools/formatter.cr:86-88](), [src/compiler/crystal/tools/formatter.cr:133-135](), [src/compiler/crystal/tools/formatter.cr:240-250]()

---

## Comparison with ToSVisitor

While both `Crystal::Formatter` and `Crystal::ToSVisitor` convert AST nodes to string representations, they differ significantly:

| Aspect | `ToSVisitor` | `Formatter` |
|---|---|---|
| Purpose | Serialize AST to string for debugging or display | User-facing formatted source code |
| Comment Handling | Only doc comments if enabled [src/compiler/crystal/syntax/to_s.cr:40]() | Preserves all comments [src/compiler/crystal/tools/formatter.cr:107]() |
| Whitespace and Style | Minimal or fixed formatting | Applies consistent styling rules |
| Implementation | Pure AST-only visitor | AST visitor + synchronized lexer |
| File Location | `src/compiler/crystal/syntax/to_s.cr` | `src/compiler/crystal/tools/formatter.cr` |

Sources: [src/compiler/crystal/syntax/to_s.cr:12-37](), [src/compiler/crystal/tools/formatter.cr:8-105]()

---

## Diagrams bridging natural language to code

### Diagram 1: System overview mapping natural language components to core code entities

```mermaid
graph TD
    Source["SourceCode"] -->|Parsing| Parser["Crystal::Parser"]
    Parser -->|ASTCreation| AST["Crystal::ASTNode"]
    Source -->|Re-lexing| Lexer["Crystal::Lexer"]
    AST -->|VisitorPattern| Formatter["Crystal::Formatter"]
    Formatter --> Lexer
    Formatter -->|FormattedOutput| Output["IO::Memory"]

    click Parser "src/compiler/crystal/syntax/parser.cr" ""
    click Lexer "src/compiler/crystal/syntax/lexer.cr" ""
    click Formatter "src/compiler/crystal/tools/formatter.cr" ""
    click AST "src/compiler/crystal/syntax/ast.cr" ""
```

Sources: [src/compiler/crystal/tools/formatter.cr:4-24](), [src/compiler/crystal/syntax/parser.cr:23-25](), [src/compiler/crystal/syntax/lexer.cr:7-18]()

### Diagram 2: Formatter internals linking behavior and state fields

```mermaid
graph LR
    Formatter["Crystal::Formatter"]
    LexerInst["@lexer: Crystal::Lexer"]
    CurrentToken["@token: Crystal::Token"]
    OutputBuffer["@output: IO::Memory"]
    Indentation["@indent: Int32"]
    LineBuffer["@line_output: IO::Memory"]
    NoRStripLines["@no_rstrip_lines: Set(Int32)"]
    DocComments["@doc_comments: Array(CommentInfo)"]
    HeredocFixes["@heredoc_fixes: Array(HeredocFix)"]
    AlignInfos["@when_infos, @hash_infos, @assign_infos: Array(AlignInfo)"]
    
    Formatter --> LexerInst
    Formatter --> CurrentToken
    Formatter --> OutputBuffer
    Formatter --> Indentation
    Formatter --> LineBuffer
    Formatter --> NoRStripLines
    Formatter --> DocComments
    Formatter --> HeredocFixes
    Formatter --> AlignInfos

    click Formatter "src/compiler/crystal/tools/formatter.cr" ""
    click LexerInst "src/compiler/crystal/syntax/lexer.cr" ""
    click CurrentToken "src/compiler/crystal/syntax/token.cr" ""
    click ASTNode "src/compiler/crystal/syntax/ast.cr" ""
```

Sources: [src/compiler/crystal/tools/formatter.cr:65-103](), [src/compiler/crystal/syntax/lexer.cr:7-30](), [src/compiler/crystal/syntax/ast.cr:39-272]()

---

## References

- Formatter implementation: [src/compiler/crystal/tools/formatter.cr:4-250]()
- Lexer details: [src/compiler/crystal/syntax/lexer.cr:7-130]()
- AST and Expressions nodes: [src/compiler/crystal/syntax/ast.cr:39-272]()
- ToSVisitor for stringification: [src/compiler/crystal/syntax/to_s.cr:12-37]()
- Parser interface: [src/compiler/crystal/syntax/parser.cr:6-100]()

---

# Page: Semantic Analysis and Type Inference

# Semantic Analysis and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/and_spec.cr](spec/compiler/codegen/and_spec.cr)
- [spec/compiler/codegen/array_literal_spec.cr](spec/compiler/codegen/array_literal_spec.cr)
- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/codegen/case_spec.cr](spec/compiler/codegen/case_spec.cr)
- [spec/compiler/codegen/def_spec.cr](spec/compiler/codegen/def_spec.cr)
- [spec/compiler/codegen/double_splat_spec.cr](spec/compiler/codegen/double_splat_spec.cr)
- [spec/compiler/codegen/hash_literal_spec.cr](spec/compiler/codegen/hash_literal_spec.cr)
- [spec/compiler/codegen/if_spec.cr](spec/compiler/codegen/if_spec.cr)
- [spec/compiler/codegen/multi_assign_spec.cr](spec/compiler/codegen/multi_assign_spec.cr)
- [spec/compiler/codegen/named_tuple_spec.cr](spec/compiler/codegen/named_tuple_spec.cr)
- [spec/compiler/codegen/no_return_spec.cr](spec/compiler/codegen/no_return_spec.cr)
- [spec/compiler/codegen/proc_spec.cr](spec/compiler/codegen/proc_spec.cr)
- [spec/compiler/codegen/splat_spec.cr](spec/compiler/codegen/splat_spec.cr)
- [spec/compiler/codegen/tuple_spec.cr](spec/compiler/codegen/tuple_spec.cr)
- [spec/compiler/codegen/while_spec.cr](spec/compiler/codegen/while_spec.cr)
- [spec/compiler/normalize/and_spec.cr](spec/compiler/normalize/and_spec.cr)
- [spec/compiler/normalize/array_literal_spec.cr](spec/compiler/normalize/array_literal_spec.cr)
- [spec/compiler/normalize/case_spec.cr](spec/compiler/normalize/case_spec.cr)
- [spec/compiler/normalize/chained_comparisons_spec.cr](spec/compiler/normalize/chained_comparisons_spec.cr)
- [spec/compiler/normalize/def_spec.cr](spec/compiler/normalize/def_spec.cr)
- [spec/compiler/normalize/expressions_spec.cr](spec/compiler/normalize/expressions_spec.cr)
- [spec/compiler/normalize/hash_literal_spec.cr](spec/compiler/normalize/hash_literal_spec.cr)
- [spec/compiler/normalize/multi_assign_spec.cr](spec/compiler/normalize/multi_assign_spec.cr)
- [spec/compiler/normalize/or_spec.cr](spec/compiler/normalize/or_spec.cr)
- [spec/compiler/normalize/string_interpolation_spec.cr](spec/compiler/normalize/string_interpolation_spec.cr)
- [spec/compiler/semantic/array_spec.cr](spec/compiler/semantic/array_spec.cr)
- [spec/compiler/semantic/block_spec.cr](spec/compiler/semantic/block_spec.cr)
- [spec/compiler/semantic/cast_spec.cr](spec/compiler/semantic/cast_spec.cr)
- [spec/compiler/semantic/closure_spec.cr](spec/compiler/semantic/closure_spec.cr)
- [spec/compiler/semantic/if_spec.cr](spec/compiler/semantic/if_spec.cr)
- [spec/compiler/semantic/multi_assign_spec.cr](spec/compiler/semantic/multi_assign_spec.cr)
- [spec/compiler/semantic/named_tuple_spec.cr](spec/compiler/semantic/named_tuple_spec.cr)
- [spec/compiler/semantic/no_return_spec.cr](spec/compiler/semantic/no_return_spec.cr)
- [spec/compiler/semantic/proc_spec.cr](spec/compiler/semantic/proc_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/compiler/semantic/tuple_spec.cr](spec/compiler/semantic/tuple_spec.cr)
- [spec/compiler/semantic/while_spec.cr](spec/compiler/semantic/while_spec.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/bindings.cr](src/compiler/crystal/semantic/bindings.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/default_arguments.cr](src/compiler/crystal/semantic/default_arguments.cr)
- [src/compiler/crystal/semantic/filters.cr](src/compiler/crystal/semantic/filters.cr)
- [src/compiler/crystal/semantic/literal_expander.cr](src/compiler/crystal/semantic/literal_expander.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/normalizer.cr](src/compiler/crystal/semantic/normalizer.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



**Purpose and Scope:**  
This document details the semantic analysis phase of the Crystal compiler, encompassing the `TopLevelVisitor`, `MainVisitor`, type normalization, literal expansion, type declaration processing, and method call resolution and type inference mechanisms [src/compiler/crystal/semantic/top_level_visitor.cr:3-32](), [src/compiler/crystal/semantic/main_visitor.cr:26-38](). Semantic analysis converts the parsed, untyped AST into a fully typed, semantically verified AST ready for code generation [src/compiler/crystal/codegen/codegen.cr:22-29]().

---

## Overview

Semantic analysis is a multi-pass process that incrementally builds the program's complete type hierarchy, performs type inference on all expressions and variables, resolves method calls to specific definitions (`Def`), and ensures type correctness [src/compiler/crystal/semantic/top_level_visitor.cr:23-28](), [src/compiler/crystal/semantic/main_visitor.cr:26-38]().

The pipeline consumes the AST produced by the parser and normalization steps [src/compiler/crystal/codegen/codegen.cr:22-29](). The primary components involved are:

- `TopLevelVisitor`: Declares types, methods, and processes surface-level macros [src/compiler/crystal/semantic/top_level_visitor.cr:1-32]().
- `TypeDeclarationVisitor`: Applies explicit type annotations to variables and constants.
- `MainVisitor`: Performs type inference and call resolution by visiting method bodies and top-level code [src/compiler/crystal/semantic/main_visitor.cr:26-38]().
- `Call`: Represents a method call expression and manages its resolution to appropriate method signatures via `Call#recalculate` [src/compiler/crystal/semantic/call.cr:5-36]().
- `CleanupTransformer`: Simplifies the AST post type inference, removing unreachable branches [src/compiler/crystal/semantic/cleanup_transformer.cr:59-66]().

### Semantic Analysis Pipeline

```mermaid
flowchart TD
    ParsedAST["ASTNode"]
    ProgramNormalize["Program#normalize"]
    TopLevelVisitor["TopLevelVisitor"]
    TypeDeclarationVisitor["TypeDeclarationVisitor"]
    MainVisitor["MainVisitor"]
    MacroInterpreter["MacroInterpreter"]
    CleanupTransformer["CleanupTransformer"]
    FullyTypedAST["FullyTypedAST"]

    ParsedAST --> ProgramNormalize
    ProgramNormalize --> TopLevelVisitor
    TopLevelVisitor --> TypeDeclarationVisitor
    TypeDeclarationVisitor --> MainVisitor
    MainVisitor --> MacroExpansionCheck{MacroExpansion?}
    MacroExpansionCheck -->|Yes| MacroInterpreter
    MacroInterpreter --> ProgramNormalize
    MacroExpansionCheck -->|No| CleanupTransformer
    CleanupTransformer --> FullyTypedAST
```
Sources: [src/compiler/crystal/codegen/codegen.cr:22-29](), [src/compiler/crystal/semantic/top_level_visitor.cr:1-32](), [src/compiler/crystal/semantic/main_visitor.cr:1-24](), [src/compiler/crystal/program.cr:6-196]()

---

## Pass 1: TopLevelVisitor - Type and Method Declaration

The `TopLevelVisitor` is the initial semantic pass that traverses the AST nodes to declare all types and top-level methods, establishing the entire type hierarchy [src/compiler/crystal/semantic/top_level_visitor.cr:3-32](). This pass does not analyze method bodies or top-level code expressions [src/compiler/crystal/semantic/top_level_visitor.cr:10-11]().

### Responsibilities

The `TopLevelVisitor` processes:

- Class, struct, and module definitions (`ClassDef`) [src/compiler/crystal/semantic/top_level_visitor.cr:49-53]()
- Includes and extends
- Enum definitions (verifying values are numbers or simple expressions) [src/compiler/crystal/semantic/top_level_visitor.cr:3-17]()
- Method signatures (`Def`) without entering method bodies [src/compiler/crystal/semantic/top_level_visitor.cr:10-11]()
- Alias declarations and constants (without resolving their values) [src/compiler/crystal/semantic/top_level_visitor.cr:12-13]()
- Library definitions (`LibDef`) and contents [src/compiler/crystal/semantic/top_level_visitor.cr:15-15]()
- `fun` declarations with bodies [src/compiler/crystal/semantic/top_level_visitor.cr:16-17]()

### Top-Level Declaration Flow

```mermaid
flowchart TD
    TopLevelVisitorClass["TopLevelVisitor"]
    ClassDefNode["ClassDef"]
    DefNode["Def"]
    LookupTypeDef["lookup_type_def"]
    GenericClassType["GenericClassType"]
    ProcessSuperclass["superclass"]
    AddDef["add_def"]

    TopLevelVisitorClass --> ClassDefNode
    TopLevelVisitorClass --> DefNode
    ClassDefNode --> LookupTypeDef
    LookupTypeDef --> GenericClassType
    GenericClassType --> ProcessSuperclass
    DefNode --> AddDef
```
Sources: [src/compiler/crystal/semantic/top_level_visitor.cr:32-188]()

---

## Pass 2: TypeDeclarationVisitor - Type Annotations

The `TypeDeclarationVisitor`, executed prior to type inference, handles explicit type declarations such as:

- Instance variables: `@x : Int32` [src/compiler/crystal/semantic/main_visitor.cr:27-27]()
- Class variables: `@@x : String`
- Global variables: `$x : Regex`
- C struct/union field types and external function (`fun`) signatures.

This pass locks in variable types ahead of inference to ensure storage locations have well-defined types.

Sources: [src/compiler/crystal/semantic/type_declaration_visitor.cr:1-24]()

---

## Pass 3: MainVisitor - Type Inference and Resolution

The `MainVisitor` performs the bulk of semantic analysis in Crystal by traversing method bodies and top-level code, inferring types for expressions, managing variable type associations, and resolving method calls to specific `Def` instances [src/compiler/crystal/semantic/main_visitor.cr:26-38]().

### Variable Type Tracking

Two data structures manage variable types:

- `@vars` (`MetaVars`): Tracks point-specific types of variables during traversal [src/compiler/crystal/semantic/main_visitor.cr:60-64](). For instance, if `x = 1`, `x` has type `Int32`; if subsequently `x = false`, `x` changes type to `Bool`.
- `@meta_vars` (`MetaVars`): Tracks cumulative (union) types of variables across all assignments in the scope [src/compiler/crystal/semantic/main_visitor.cr:65-66](). Used by the codegen phase to allocate storage.

### MainVisitor Architecture

```mermaid
graph TB
    MainVisitorClass["MainVisitor"]
    VarsMapping["vars: MetaVars"]
    MetaVarsMapping["meta_vars: MetaVars"]
    ScopeType["scope: Type"]
    TypedDef["typed_def: Def"]
    VisitCall["visit(node : Call)"]
    RecalculateCall["Call#recalculate"]

    MainVisitorClass --> VarsMapping
    MainVisitorClass --> MetaVarsMapping
    MainVisitorClass --> ScopeType
    MainVisitorClass --> TypedDef
    MainVisitorClass --> VisitCall
    VisitCall --> RecalculateCall
```
Sources: [src/compiler/crystal/semantic/main_visitor.cr:38-141](), [src/compiler/crystal/semantic/call.cr:37-113]()

---

## Method Resolution and Call Matching

Method call resolution is handled by `Call#recalculate` [src/compiler/crystal/semantic/call.cr:36-112]().

### Call Resolution Pipeline

1. Checks basic conditions (e.g., arguments do not have `NoReturn` type) [src/compiler/crystal/semantic/call.cr:41-77]().
2. Detects splats (`*args`) or double splats (`**kwargs`) [src/compiler/crystal/semantic/call.cr:121-123]().
3. Expands argument types if splats are present [src/compiler/crystal/semantic/call.cr:138-188]().
4. Invokes `lookup_matches_without_splat` [src/compiler/crystal/semantic/call.cr:126]().
5. Searches matching definitions within the receiver's type (`obj.type`) or fallback scopes [src/compiler/crystal/semantic/call.cr:190-202]().
6. Binds and caches the resolved method definitions (`@target_defs`) [src/compiler/crystal/semantic/call.cr:99-103]().

### Call Resolution Flow

```mermaid
flowchart TD
    CallRecalculate["Call#recalculate"]
    CheckPreconditions["CheckPreconditions"]
    HasSplat["HasSplatOrDoubleSplat"]
    LookupMatchesSplat["lookup_matches_with_splat"]
    LookupMatchesNoSplat["lookup_matches_without_splat"]
    LookupMatchesIn["lookup_matches_in"]

    CallRecalculate --> CheckPreconditions
    CheckPreconditions --> HasSplat
    HasSplat -->|Yes| LookupMatchesSplat
    HasSplat -->|No| LookupMatchesNoSplat
    LookupMatchesSplat --> LookupMatchesIn
    LookupMatchesNoSplat --> LookupMatchesIn
```
Sources: [src/compiler/crystal/semantic/call.cr:37-130](), [src/compiler/crystal/semantic/main_visitor.cr:29-30](), [src/compiler/crystal/types.cr:110-114]()

---

## Type Restrictions and Overload Resolution

Crystal supports method overloading and uses type restrictions to resolve candidate calls [src/compiler/crystal/semantic/restrictions.cr:4-27]().

### Overload Comparison Algorithm

The method `compare_strictness` evaluates two `DefWithMetadata` objects by comparing parameter type restrictions [src/compiler/crystal/semantic/restrictions.cr:61-163]():

- Verifies matching yield behavior [src/compiler/crystal/semantic/restrictions.cr:74-75]().
- Compares corresponding positional and named parameter restrictions to determine specificity [src/compiler/crystal/semantic/restrictions.cr:115-130]().
- Returns an integer indicating strictness order (`-1`, `1`, `0`), or `nil` if incomparable [src/compiler/crystal/semantic/restrictions.cr:62-68]().

### Strictness Comparison Flow

```mermaid
graph TD
    CompareStrictness["DefWithMetadata#compare_strictness"]
    CheckYieldsMatch["CheckYieldsMatch"]
    EachCorrespondingParam["each_corresponding_param"]
    RestrictionOf["restriction_of?"]

    CompareStrictness --> CheckYieldsMatch
    CheckYieldsMatch --> EachCorrespondingParam
    EachCorrespondingParam --> RestrictionOf
```
Sources: [src/compiler/crystal/semantic/call_error.cr:114-127](), [src/compiler/crystal/semantic/ast.cr:205-222](), [src/compiler/crystal/semantic/restrictions.cr:61-163]()

---

## Pass 4: Cleanup and Transformation

The `CleanupTransformer` runs after semantic analysis to simplify the typed AST [src/compiler/crystal/semantic/cleanup_transformer.cr:59-65](). It performs:

- Simplification of statically true or false conditional branches [src/compiler/crystal/semantic/cleanup_transformer.cr:61-62]()
- Flattening of nested expression sequences (`Expressions` nodes) [src/compiler/crystal/semantic/cleanup_transformer.cr:164-182]()
- Replacement of unreachable branches with raises for unhandled enum cases [src/compiler/crystal/semantic/cleanup_transformer.cr:200-207]()

### Cleanup Operations Flow

```mermaid
flowchart TD
    CleanupTransformerTransform["CleanupTransformer#transform"]
    TransformIf["transform_If"]
    TransformExpressions["transform_Expressions"]
    TransformCase["transform_Case"]

    CleanupTransformerTransform --> TransformIf
    CleanupTransformerTransform --> TransformExpressions
    CleanupTransformerTransform --> TransformCase
```
Sources: [src/compiler/crystal/semantic/cleanup_transformer.cr:59-197](), [src/compiler/crystal/semantic/cleanup_transformer.cr:200-235]()

---

## Key Data Structures

| Class / Module | Role and Description | Source Location |
|---|---|---|
| `Program` | Root container for all types and top-level methods; manages global compilation context and metadata. | [src/compiler/crystal/program.cr:24-197]() |
| `Type` | Abstract base class for all types (classes, modules, primitives, unions). Holds superclass and methods. | [src/compiler/crystal/types.cr:5-278]() |
| `MetaVars` | Hash-like structure tracking variable type states in the current scope for type inference. | [src/compiler/crystal/semantic/main_visitor.cr:60-66]() |
| `Def` | Represents a method/function definition including signature, annotations, and body AST. | [src/compiler/crystal/semantic/ast.cr:136-238]() |
| `Call` | Represents a method call AST node with logic to resolve method matches and overloads. | [src/compiler/crystal/semantic/call.cr:6-113]() |
| `TopLevelVisitor` | AST visitor pass declaring types, methods, and expanding surface macros without analyzing bodies. | [src/compiler/crystal/semantic/top_level_visitor.cr:32-199]() |
| `MainVisitor` | Main semantic visitor performing type inference, variable tracking, and call resolution. | [src/compiler/crystal/semantic/main_visitor.cr:38-141]() |
| `CleanupTransformer` | Final pass simplifying the typed AST and eliminating unreachable code. | [src/compiler/crystal/semantic/cleanup_transformer.cr:59-235]() |
| `Primitive` | Pseudo-AST nodes representing built-in compiler primitives. | [src/compiler/crystal/semantic/ast.cr:47-59]() |

Sources: [src/compiler/crystal/program.cr:24-197](), [src/compiler/crystal/types.cr:5-278](), [src/compiler/crystal/semantic/main_visitor.cr:38-141](), [src/compiler/crystal/semantic/ast.cr:47-238](), [src/compiler/crystal/semantic/call.cr:6-113](), [src/compiler/crystal/semantic/top_level_visitor.cr:32-199](), [src/compiler/crystal/semantic/cleanup_transformer.cr:59-235]()

---

## Code Entity Bridges

The following diagrams map semantic concepts directly to compiler code entities.

### Visitor Architecture Bridge

```mermaid
graph LR
    SemanticVisitorConcept["Semantic Visitor Concept"] --> TopLevelVisitorCode["TopLevelVisitor\nsrc/compiler/crystal/semantic/top_level_visitor.cr"]
    SemanticVisitorConcept --> MainVisitorCode["MainVisitor\nsrc/compiler/crystal/semantic/main_visitor.cr"]
    SemanticVisitorConcept --> TypeDeclarationVisitorCode["TypeDeclarationVisitor\nsrc/compiler/crystal/semantic/type_declaration_visitor.cr"]
```
Sources: [src/compiler/crystal/semantic/top_level_visitor.cr:1-32](), [src/compiler/crystal/semantic/main_visitor.cr:26-38](), [src/compiler/crystal/semantic/type_declaration_visitor.cr:1-24]()

### Method Resolution Bridge

```mermaid
graph TD
    ResolutionConcept["Method Call Resolution"] --> CallClass["Crystal::Call\nsrc/compiler/crystal/semantic/call.cr"]
    ResolutionConcept --> RecalculateMethod["Call#recalculate\nsrc/compiler/crystal/semantic/call.cr"]
    ResolutionConcept --> LookupMethod["Call#lookup_matches\nsrc/compiler/crystal/semantic/call.cr"]
    ResolutionConcept --> StrictnessMethod["DefWithMetadata#compare_strictness\nsrc/compiler/crystal/semantic/restrictions.cr"]
```
Sources: [src/compiler/crystal/semantic/call.cr:36-130](), [src/compiler/crystal/semantic/restrictions.cr:61-163]()

---

# Page: Macro System

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/macro_spec.cr](spec/compiler/codegen/macro_spec.cr)
- [spec/compiler/crystal/tools/table_print_spec.cr](spec/compiler/crystal/tools/table_print_spec.cr)
- [spec/compiler/macro/macro_expander_spec.cr](spec/compiler/macro/macro_expander_spec.cr)
- [spec/compiler/macro/macro_methods_spec.cr](spec/compiler/macro/macro_methods_spec.cr)
- [spec/compiler/semantic/doc_spec.cr](spec/compiler/semantic/doc_spec.cr)
- [spec/compiler/semantic/macro_spec.cr](spec/compiler/semantic/macro_spec.cr)
- [spec/std/openssl/ssl/hostname_validation_spec.cr](spec/std/openssl/ssl/hostname_validation_spec.cr)
- [spec/std/pp_spec.cr](spec/std/pp_spec.cr)
- [spec/std/pretty_print_spec.cr](spec/std/pretty_print_spec.cr)
- [spec/std/record_spec.cr](spec/std/record_spec.cr)
- [src/compiler/crystal/annotatable.cr](src/compiler/crystal/annotatable.cr)
- [src/compiler/crystal/exception.cr](src/compiler/crystal/exception.cr)
- [src/compiler/crystal/macros.cr](src/compiler/crystal/macros.cr)
- [src/compiler/crystal/macros/interpreter.cr](src/compiler/crystal/macros/interpreter.cr)
- [src/compiler/crystal/macros/macros.cr](src/compiler/crystal/macros/macros.cr)
- [src/compiler/crystal/macros/methods.cr](src/compiler/crystal/macros/methods.cr)
- [src/compiler/crystal/semantic/exception.cr](src/compiler/crystal/semantic/exception.cr)
- [src/compiler/crystal/semantic/semantic_visitor.cr](src/compiler/crystal/semantic/semantic_visitor.cr)
- [src/compiler/crystal/syntax/exception.cr](src/compiler/crystal/syntax/exception.cr)
- [src/compress/deflate/reader.cr](src/compress/deflate/reader.cr)
- [src/compress/deflate/writer.cr](src/compress/deflate/writer.cr)
- [src/compress/gzip/writer.cr](src/compress/gzip/writer.cr)
- [src/compress/zip/checksum_writer.cr](src/compress/zip/checksum_writer.cr)
- [src/compress/zlib/writer.cr](src/compress/zlib/writer.cr)
- [src/macros.cr](src/macros.cr)
- [src/pretty_print.cr](src/pretty_print.cr)

</details>



The macro system in Crystal provides compile-time metaprogramming capabilities through `Crystal::MacroInterpreter`. It enables macros to evaluate code, manipulate Abstract Syntax Tree (AST) nodes, interact with compile-time environment variables and flags, and augment code generation dynamically. This page details the implementation, data flow, key classes, and functions—including macro methods, `macro_run` execution, and AST manipulation features.

For broader architectural context, see [Parser and AST Construction (2.3)]() and [Semantic Analysis and Type Inference (2.5)]().

---

## Architecture Overview

Macros are expanded during the semantic analysis phase by the compiler via `Crystal::SemanticVisitor` [src/compiler/crystal/semantic/semantic_visitor.cr:187-190](). When a macro call or inline macro expression is encountered, the compiler triggers `Crystal::Program#expand_macro`, which instantiates `Crystal::MacroInterpreter` to traverse and evaluate the macro body [src/compiler/crystal/macros/macros.cr:22-49](). The resulting AST nodes are parsed into generated source code and integrated back into the program's AST via `Crystal::Program#parse_macro_source` [src/compiler/crystal/macros/macros.cr:51-66]().

Title: Macro Expansion Pipeline Bridge (`Natural Language -> Code Entity`)
```mermaid
graph TD
    NaturalMacroCall["User Macro Invocation<br/>Natural Language Space"] --> CodeCall["Call Node<br/>Code Entity: Crystal::Call"]
    CodeCall --> NaturalLookup["Macro Definition Lookup<br/>Natural Language Space"]
    NaturalLookup --> CodeLookup["Program Expand Macro<br/>Code Entity: Crystal::Program#expand_macro"]
    CodeLookup --> CodeInterpreter["Macro Interpreter Engine<br/>Code Entity: Crystal::MacroInterpreter"]
    CodeInterpreter --> CodeTopLevel["Top-Level Dispatcher<br/>Code Entity: Crystal::MacroInterpreter#interpret_top_level_call?"]
    CodeInterpreter --> CodeBuffer["Output Stream Buffer<br/>Code Entity: IO::Memory (@str)"]
    CodeBuffer --> CodeParser["Macro Source Parser<br/>Code Entity: Crystal::Program#parse_macro_source"]
    CodeParser --> CodeVirtual["Virtual Source Mapping<br/>Code Entity: Crystal::VirtualFile"]
    CodeVirtual --> CodeSemantic["Semantic Re-Entry<br/>Code Entity: Crystal::SemanticVisitor#accept"]
```

Sources: [src/compiler/crystal/macros/macros.cr:22-66](), [src/compiler/crystal/macros/interpreter.cr:1-114](), [src/compiler/crystal/semantic/semantic_visitor.cr:187-194]()

---

## Core Components

### Crystal::MacroInterpreter

The execution engine for macros is `Crystal::MacroInterpreter`, defined in `src/compiler/crystal/macros/interpreter.cr` [src/compiler/crystal/macros/interpreter.cr:2](). It inherits from `Visitor` and traverses macro AST nodes, evaluating expressions and emitting generated code into an internal buffer.

Key attributes managed by `Crystal::MacroInterpreter`:
- `@program`: References the global `Crystal::Program` instance, granting access to compiler flags, type information, and environment variables [src/compiler/crystal/macros/interpreter.cr:77]()
- `@scope`: Tracks the current `Type` scope [src/compiler/crystal/macros/interpreter.cr:78]()
- `@path_lookup`: Specifies the target type context for path resolution [src/compiler/crystal/macros/interpreter.cr:78]()
- `@vars`: A `Hash(String, ASTNode)` mapping macro parameter and variable names to their bound AST nodes [src/compiler/crystal/macros/interpreter.cr:79]()
- `@str`: An `IO::Memory` buffer collecting generated source code [src/compiler/crystal/macros/interpreter.cr:81]()
- `@last`: Holds the `ASTNode` result of the last evaluated expression [src/compiler/crystal/macros/interpreter.cr:82]()

Title: MacroInterpreter Internal State (`Crystal::MacroInterpreter`)
```mermaid
graph TB
    MacroInterpreter["Crystal::MacroInterpreter"]
    Program["@program : Program<br/>Global Program Context"]
    Scope["@scope : Type<br/>Current Type Scope"]
    PathLookup["@path_lookup : Type<br/>Constant Resolution"]
    Vars["@vars : Hash(String, ASTNode)<br/>Variable Bindings"]
    Str["@str : IO::Memory<br/>Output Code Buffer"]
    Last["@last : ASTNode<br/>Expression Result"]
    Block["@block : Block?"]
    Def["@def : Def?"]
    FreeVars["@free_vars : Hash(String, TypeVar)?"]

    MacroInterpreter --> Program
    MacroInterpreter --> Scope
    MacroInterpreter --> PathLookup
    MacroInterpreter --> Vars
    MacroInterpreter --> Str
    MacroInterpreter --> Last
    MacroInterpreter --> Block
    MacroInterpreter --> Def
    MacroInterpreter --> FreeVars
```

Sources: [src/compiler/crystal/macros/interpreter.cr:77-83]()

#### Variable Binding

When a macro is invoked, `Crystal::MacroInterpreter.new` matches arguments against macro parameters [src/compiler/crystal/macros/interpreter.cr:7-73](). It handles:
- Positional arguments (excluding splats) [src/compiler/crystal/macros/interpreter.cr:14-16]()
- Splat arguments gathered into a `TupleLiteral` [src/compiler/crystal/macros/interpreter.cr:18-30]()
- Double splat named arguments gathered into a `NamedTupleLiteral` [src/compiler/crystal/macros/interpreter.cr:33-45]()
- Default parameter values [src/compiler/crystal/macros/interpreter.cr:48-56]()
- Block arguments bound to `@block` [src/compiler/crystal/macros/interpreter.cr:66-70]()

Sources: [src/compiler/crystal/macros/interpreter.cr:7-73]()

---

## Macro Expression Evaluation

`Crystal::MacroInterpreter` implements visitor methods for handling various macro control flow and interpolation constructs:

| Node Type | Description | Code Action / Effect |
| :--- | :--- | :--- |
| `MacroExpression` | `{{ expr }}` output expression | Evaluates `expr`, appends `@last.to_s` to `@str` [src/compiler/crystal/macros/interpreter.cr:120-138]() |
| `MacroLiteral` | Raw text literal inside macro | Appends literal value verbatim to `@str` [src/compiler/crystal/macros/interpreter.cr:140-143]() |
| `MacroVerbatim` | `{{verbatim expr}}` | Outputs AST structures verbatim without re-expansion [src/compiler/crystal/macros/interpreter.cr:145-155]() |
| `MacroIf` | `{% if cond %}...{% end %}` | Evaluates condition and visits the matching branch [src/compiler/crystal/macros/interpreter.cr:199-215]() |
| `MacroFor` | `{% for var in enum %}...{% end %}` | Iterates collections, binding loop variables during visitation [src/compiler/crystal/macros/interpreter.cr:217-270]() |

Sources: [src/compiler/crystal/macros/interpreter.cr:115-270]()

---

## Top-Level Macro Methods

Top-level macro methods can be invoked directly inside macro bodies without an explicit receiver. They are dispatched by `Crystal::MacroInterpreter#interpret_top_level_call?` [src/compiler/crystal/macros/methods.cr:47]().

| Method Name | Purpose | Return Type | Source |
| :--- | :--- | :--- | :--- |
| `env(name)` | Retrieve environment variable value at compile time | `StringLiteral \| NilLiteral` | [src/compiler/crystal/macros/methods.cr:140-147]() |
| `flag?(name)` | Check if a compile-time target flag is set | `BoolLiteral` | [src/compiler/crystal/macros/methods.cr:149-167]() |
| `host_flag?(name)` | Check if a compile-time host flag is set | `BoolLiteral` | [src/compiler/crystal/macros/methods.cr:149-167]() |
| `run(file, *args)` | Compile and execute an external program | `MacroRunResult` | [src/compiler/crystal/macros/methods.cr:82]() |
| `system(cmd)` | Execute shell command | `MacroId` | [src/compiler/crystal/macros/methods.cr:70-71]() |
| `read_file(f)` | Read file contents as string literal | `StringLiteral` | [src/compiler/crystal/macros/methods.cr:78-81]() |
| `parse_type(str)` | Parse string into type AST node | `ASTNode` | [src/compiler/crystal/macros/methods.cr:169-190]() |
| `puts(...)` | Print to stdout during compilation | `Nop` | [src/compiler/crystal/macros/methods.cr:192-205]() |
| `pp!(...)` | Pretty-print expressions with source labels | `Nop` | [src/compiler/crystal/macros/methods.cr:64-67]() |
| `raise(msg)` | Abort compilation with error message | `NoReturn` | [src/compiler/crystal/macros/methods.cr:72-73]() |

Sources: [src/compiler/crystal/macros/methods.cr:42-87](), [src/compiler/crystal/macros.cr:162-204]()

---

## The `macro_run` Facility and Caching

The `run` macro method delegates execution to `Crystal::Program#macro_run` [src/compiler/crystal/macros.cr:70](). This subsystem compiles external macro utility scripts into standalone executables, caches them via `compiled_macros_cache` using `CompiledMacroRun` records, and runs them to capture stdout/stderr and exit codes [src/compiler/crystal/macros.cr:15-78]().

Title: Macro Run Execution and Caching Bridge (`Natural Language -> Code Entity`)
```mermaid
graph TD
    NaturalRun["Macro `run` Invocation<br/>Natural Language Space"] --> CodeRunMethod["Interpreter Run Handler<br/>Code Entity: Crystal::MacroInterpreter#interpret_run"]
    CodeRunMethod --> CodeMacroRun["Program Macro Runner<br/>Code Entity: Crystal::Program#macro_run"]
    CodeMacroRun --> CodeCacheCheck["Cache Lookup<br/>Code Entity: Crystal::Program#compiled_macros_cache"]
    CodeCacheCheck -->|Cache Miss| CodeCompile["Compile Macro Script<br/>Code Entity: Crystal::Program#macro_compile"]
    CodeCompile --> CodeReuse["Dependency Validation<br/>Code Entity: Crystal::Program#can_reuse_previous_compilation?"]
    CodeReuse -->|Expired| CodeHost["Host Compiler Build<br/>Code Entity: Crystal::Program#host_compiler"]
    CodeCacheCheck -->|Cache Hit| CodeExecute["Execute Process<br/>Code Entity: Process.run"]
    CodeHost --> CodeExecute
    CodeExecute --> CodeResult["Return Output Result<br/>Code Entity: Crystal::Program::MacroRunResult"]
```

Sources: [src/compiler/crystal/macros.cr:70-134](), [src/compiler/crystal/macros/methods.cr:82-83]()

---

## AST Node Methods

The macro interpreter exposes introspection methods on AST nodes, defined in `Crystal::Macros` [src/compiler/crystal/macros.cr:166]() and implemented across AST node classes:

- **General Nodes**:
  - `id`: Converts the node into a `MacroId` [src/compiler/crystal/macros.cr:10]()
  - `stringify`: Converts the node representation to a `StringLiteral`
  - `class_name`: Returns the runtime AST class name as a `StringLiteral`
  - `line_number` / `filename`: Source location introspection
- **StringLiteral / MacroId / SymbolLiteral**:
  - String transformations: `camelcase`, `underscore`, `split`, `gsub`, `match`, `strip`, `upcase`, `downcase` [src/compiler/crystal/macros.cr:8-154]()
- **TypeNode**:
  - Type queries: `instance_vars`, `superclass`, `methods`, `constants`, `name`

Sources: [src/compiler/crystal/macros.cr:8-154](), [src/compiler/crystal/macros/methods.cr:1-100]()

---

## Location Tracking and Error Reporting

Macro expansions use source location pragmas (`Lexer::LocPushPragma` and `Lexer::LocPopPragma`) inserted into the code generation stream [src/compiler/crystal/macros/interpreter.cr:127-131]() to map expanded code back to original macro files.

When errors occur during macro expansion, `Crystal::TypeException.wrap_macro_expression` captures the context [src/compiler/crystal/semantic/exception.cr:54-60](), and `Crystal::ErrorFormat#format_macro_error` formats a comprehensive trace displaying the macro definition location and the resulting expansion text [src/compiler/crystal/exception.cr:162-178]().

Sources: [src/compiler/crystal/exception.cr:162-178](), [src/compiler/crystal/semantic/exception.cr:54-60](), [src/compiler/crystal/macros/interpreter.cr:120-135]()

---

## Integration with Compiler Pipeline

`Crystal::Program` provides expansion hooks and compiler configurations to support tooling, debugging, and cross-compilation:
- `interpreted_node_hook`: Tracks executed macro AST nodes for test coverage [src/compiler/crystal/macros/macros.cr:18]()
- `macro_expanded_hook`: Callback triggered upon completion of macro expansion [src/compiler/crystal/macros/macros.cr:19]()
- `macro_expansion_error_hook`: Intercepts expansion exceptions [src/compiler/crystal/macros/macros.cr:20]()
- `host_compiler`: Configures a host-target compiler instance via `Crystal::Program#host_compiler` to ensure that compile-time `run` commands execute correctly even during cross-compilation [src/compiler/crystal/macros/macros.cr:138-152]()

Sources: [src/compiler/crystal/macros/macros.cr:18-35](), [src/compiler/crystal/macros/macros.cr:138-175]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/check-compiler-flag](bin/check-compiler-flag)
- [spec/compiler/codegen/c_abi/c_abi_spec.cr](spec/compiler/codegen/c_abi/c_abi_spec.cr)
- [spec/compiler/codegen/cast_spec.cr](spec/compiler/codegen/cast_spec.cr)
- [spec/compiler/codegen/class_var_spec.cr](spec/compiler/codegen/class_var_spec.cr)
- [spec/compiler/codegen/const_spec.cr](spec/compiler/codegen/const_spec.cr)
- [spec/compiler/codegen/debug_spec.cr](spec/compiler/codegen/debug_spec.cr)
- [spec/compiler/codegen/extern_spec.cr](spec/compiler/codegen/extern_spec.cr)
- [spec/compiler/codegen/is_a_spec.cr](spec/compiler/codegen/is_a_spec.cr)
- [spec/compiler/codegen/lib_spec.cr](spec/compiler/codegen/lib_spec.cr)
- [spec/compiler/codegen/nilable_cast_spec.cr](spec/compiler/codegen/nilable_cast_spec.cr)
- [spec/compiler/codegen/primitives_spec.cr](spec/compiler/codegen/primitives_spec.cr)
- [spec/compiler/codegen/union_type_spec.cr](spec/compiler/codegen/union_type_spec.cr)
- [spec/compiler/semantic/c_struct_spec.cr](spec/compiler/semantic/c_struct_spec.cr)
- [spec/compiler/semantic/is_a_spec.cr](spec/compiler/semantic/is_a_spec.cr)
- [spec/compiler/semantic/lib_spec.cr](spec/compiler/semantic/lib_spec.cr)
- [spec/compiler/semantic/metaclass_spec.cr](spec/compiler/semantic/metaclass_spec.cr)
- [spec/compiler/semantic/previous_def_spec.cr](spec/compiler/semantic/previous_def_spec.cr)
- [spec/compiler/semantic/primitives_spec.cr](spec/compiler/semantic/primitives_spec.cr)
- [spec/compiler/semantic/reference_storage_spec.cr](spec/compiler/semantic/reference_storage_spec.cr)
- [spec/compiler/semantic/sizeof_spec.cr](spec/compiler/semantic/sizeof_spec.cr)
- [spec/compiler/semantic/super_spec.cr](spec/compiler/semantic/super_spec.cr)
- [spec/compiler/semantic/union_spec.cr](spec/compiler/semantic/union_spec.cr)
- [spec/llvm-ir/assign-unions.cr](spec/llvm-ir/assign-unions.cr)
- [spec/llvm-ir/cast-unions.cr](spec/llvm-ir/cast-unions.cr)
- [spec/llvm-ir/test.sh](spec/llvm-ir/test.sh)
- [spec/primitives/float_spec.cr](spec/primitives/float_spec.cr)
- [spec/primitives/reference_spec.cr](spec/primitives/reference_spec.cr)
- [spec/primitives/slice_spec.cr](spec/primitives/slice_spec.cr)
- [spec/std/llvm/llvm_spec.cr](spec/std/llvm/llvm_spec.cr)
- [spec/std/llvm/type_spec.cr](spec/std/llvm/type_spec.cr)
- [src/compiler/crystal/codegen/cast.cr](src/compiler/crystal/codegen/cast.cr)
- [src/compiler/crystal/codegen/class_var.cr](src/compiler/crystal/codegen/class_var.cr)
- [src/compiler/crystal/codegen/cond.cr](src/compiler/crystal/codegen/cond.cr)
- [src/compiler/crystal/codegen/const.cr](src/compiler/crystal/codegen/const.cr)
- [src/compiler/crystal/codegen/debug.cr](src/compiler/crystal/codegen/debug.cr)
- [src/compiler/crystal/codegen/llvm_builder_helper.cr](src/compiler/crystal/codegen/llvm_builder_helper.cr)
- [src/compiler/crystal/codegen/llvm_typer.cr](src/compiler/crystal/codegen/llvm_typer.cr)
- [src/compiler/crystal/codegen/match.cr](src/compiler/crystal/codegen/match.cr)
- [src/compiler/crystal/codegen/type_id.cr](src/compiler/crystal/codegen/type_id.cr)
- [src/compiler/crystal/codegen/types.cr](src/compiler/crystal/codegen/types.cr)
- [src/compiler/crystal/codegen/unions.cr](src/compiler/crystal/codegen/unions.cr)
- [src/compiler/crystal/semantic/conversions.cr](src/compiler/crystal/semantic/conversions.cr)
- [src/compiler/crystal/semantic/lib.cr](src/compiler/crystal/semantic/lib.cr)
- [src/compiler/crystal/semantic/type_intersect.cr](src/compiler/crystal/semantic/type_intersect.cr)
- [src/compiler/crystal/semantic/type_merge.cr](src/compiler/crystal/semantic/type_merge.cr)
- [src/llvm.cr](src/llvm.cr)
- [src/llvm/abi.cr](src/llvm/abi.cr)
- [src/llvm/abi/aarch64.cr](src/llvm/abi/aarch64.cr)
- [src/llvm/abi/arm.cr](src/llvm/abi/arm.cr)
- [src/llvm/abi/avr.cr](src/llvm/abi/avr.cr)
- [src/llvm/abi/wasm32.cr](src/llvm/abi/wasm32.cr)
- [src/llvm/abi/x86.cr](src/llvm/abi/x86.cr)
- [src/llvm/abi/x86_64.cr](src/llvm/abi/x86_64.cr)
- [src/llvm/abi/x86_win64.cr](src/llvm/abi/x86_win64.cr)
- [src/llvm/builder.cr](src/llvm/builder.cr)
- [src/llvm/context.cr](src/llvm/context.cr)
- [src/llvm/di_builder.cr](src/llvm/di_builder.cr)
- [src/llvm/enums.cr](src/llvm/enums.cr)
- [src/llvm/ext/llvm-versions.txt](src/llvm/ext/llvm-versions.txt)
- [src/llvm/ext/llvm_ext.cc](src/llvm/ext/llvm_ext.cc)
- [src/llvm/function.cr](src/llvm/function.cr)
- [src/llvm/lib_llvm.cr](src/llvm/lib_llvm.cr)
- [src/llvm/lib_llvm/core.cr](src/llvm/lib_llvm/core.cr)
- [src/llvm/lib_llvm/debug_info.cr](src/llvm/lib_llvm/debug_info.cr)
- [src/llvm/lib_llvm/types.cr](src/llvm/lib_llvm/types.cr)
- [src/llvm/lib_llvm_ext.cr](src/llvm/lib_llvm_ext.cr)
- [src/llvm/memory_buffer.cr](src/llvm/memory_buffer.cr)
- [src/llvm/module.cr](src/llvm/module.cr)
- [src/llvm/target_data.cr](src/llvm/target_data.cr)
- [src/llvm/target_machine.cr](src/llvm/target_machine.cr)
- [src/llvm/type.cr](src/llvm/type.cr)
- [src/llvm/value_methods.cr](src/llvm/value_methods.cr)
- [src/primitives.cr](src/primitives.cr)
- [src/reference_storage.cr](src/reference_storage.cr)

</details>



This page details how Crystal translates the typed Abstract Syntax Tree (AST) produced during semantic analysis into LLVM Intermediate Representation (IR), manages LLVM typing and memory layouts, handles casting and union representations, injects debugging metadata, and interfaces with the LLVM C and C++ bindings located in `src/llvm`.

For information about the preceding semantic analysis phase, see page 2.5. For compiler commands and options, see page 2.8.

## Code Generation Overview

Code generation is the final compilation phase in the Crystal compiler. The process takes the typed AST and traverses it via `Crystal::CodeGenVisitor` to produce LLVM IR modules, which are then compiled into object files and linked into a native executable [src/compiler/crystal/codegen/codegen.cr:155-164]().

### Code Generation Pipeline Diagram

```mermaid
graph TB
    SEMANTIC["MainVisitor produces typed AST"] --> COMPILER_CODEGEN["Crystal::Program#codegen"]
    COMPILER_CODEGEN --> VISITOR["Crystal::CodeGenVisitor.new"]
    VISITOR --> ACCEPT["visitor.accept(node)"]
    ACCEPT --> HOOKS["visitor.process_finished_hooks"]
    HOOKS --> FINISH["visitor.finish"]
    FINISH --> MODULES["Hash(String, ModuleInfo) LLVM::Module per type"]
    MODULES --> JIT_EVAL{"evaluate?"}
    JIT_EVAL -->|Yes| JIT["LLVM::JITCompiler or LLVM::Orc::LLJIT"]
    JIT_EVAL -->|No| EMIT["Emit object files"]
    EMIT --> LINKER["System Linker"]
    LINKER --> EXECUTABLE["Final executable"]
```

Sources: [src/compiler/crystal/codegen/codegen.cr:31-38](), [src/compiler/crystal/codegen/codegen.cr:155-164]()

## CodeGenVisitor and LLVM Typer

The `Crystal::CodeGenVisitor` class is the core traversal engine [src/compiler/crystal/codegen/codegen.cr:155-164](). It works alongside `Crystal::LLVMTyper` (`src/compiler/crystal/codegen/llvm_typer.cr`), which maps high-level Crystal types to concrete LLVM types (`LLVM::Type`).

`LLVMTyper` handles recursive type definitions (such as recursive structs or unions) using a `@wants_size_cache` to determine sizes without falling into infinite recursion [src/compiler/crystal/codegen/llvm_typer.cr:15-46](). It also defines basic type mappings via `create_llvm_type`:
- `NilType` maps to an empty struct `{}` [src/compiler/crystal/codegen/llvm_typer.cr:67-69]()
- `BoolType` maps to `i1` [src/compiler/crystal/codegen/llvm_typer.cr:106-108]()
- `CharType` and `SymbolType` map to `i32` [src/compiler/crystal/codegen/llvm_typer.cr:110-112](), [src/compiler/crystal/codegen/llvm_typer.cr:122-124]()
- `IntegerType` maps to `i8`, `i16`, `i32`, `i64`, or `i128` [src/compiler/crystal/codegen/llvm_typer.cr:114-116]()
- `FloatType` maps to `float` or `double` [src/compiler/crystal/codegen/llvm_typer.cr:118-120]()
- Reference types map to a pointer to their underlying LLVM struct type [src/compiler/crystal/codegen/llvm_typer.cr:134-145]()

### Type Mapping Code Entity Space Diagram

This diagram bridges natural language concepts of type translation to the concrete code entities in `Crystal::LLVMTyper`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NilConcept["Nil type mapping"]
        BoolConcept["Boolean type mapping"]
        IntConcept["Integer width resolution"]
        RefConcept["Reference struct pointer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        NilFunc["Crystal::LLVMTyper#create_llvm_type(type : NilType, wants_size)"]
        BoolFunc["Crystal::LLVMTyper#create_llvm_type(type : BoolType, wants_size)"]
        IntFunc["Crystal::LLVMTyper#create_llvm_type(type : IntegerType, wants_size)"]
        RefFunc["Crystal::LLVMTyper#create_llvm_type(type : InstanceVarContainer, wants_size)"]
    end

    NilConcept --> NilFunc
    BoolConcept --> BoolFunc
    IntConcept --> IntFunc
    RefConcept --> RefFunc
```

Sources: [src/compiler/crystal/codegen/llvm_typer.cr:1-145](), [src/compiler/crystal/types.cr:93-114]()

## Casts and Unions

Crystal's `Crystal::CodeGenVisitor` handles type casting and conversions in `src/compiler/crystal/codegen/cast.cr`. Three primary casting operations exist:

1. **Assign (`assign`)**: Stores a value into a target variable pointer [src/compiler/crystal/codegen/cast.cr:72-87](). If the value type matches the target type, a direct store occurs. If the value has a narrower type than a union target (e.g. assigning an `Int32` into `Int32 | String`), `assign_distinct` stores the type ID and the boxed value into the union structure [src/compiler/crystal/codegen/cast.cr:89-154]().
2. **Upcast (`upcast`)**: Boxes a value into a broader type (such as a union or virtual type) without immediately storing it [src/compiler/crystal/codegen/cast.cr:23-45]().
3. **Downcast (`downcast`)**: Unboxes a value from a union or casts a generalized type (like `Reference`) to a specific subclass based on runtime checks (`is_a?` or explicit `.as(...)`) [src/compiler/crystal/codegen/cast.cr:46-70]().

Union types are represented in LLVM as structs containing a type ID tag (`i32`) followed by a data payload large enough to hold the largest constituent type of the union.

### Casting Engine Code Entity Space Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AssignConcept["Variable assignment and union boxing"]
        UpcastConcept["Widening type / boxing"]
        DowncastConcept["Narrowing type / unboxing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AssignMethod["Crystal::CodeGenVisitor#assign"]
        AssignDistinctMethod["Crystal::CodeGenVisitor#assign_distinct"]
        UpcastMethod["Crystal::CodeGenVisitor#upcast"]
        DowncastMethod["Crystal::CodeGenVisitor#downcast"]
    end

    AssignConcept --> AssignMethod
    AssignConcept --> AssignDistinctMethod
    UpcastConcept --> UpcastMethod
    DowncastConcept --> DowncastMethod
```

Sources: [src/compiler/crystal/codegen/cast.cr:1-181](), [src/compiler/crystal/codegen/llvm_typer.cr:15-46]()

## Constants and Globals

Constants are managed by `Crystal::CodeGenVisitor` in `src/compiler/crystal/codegen/const.cr`. Constants are backed by two LLVM global variables:
- The data global holding the actual constant value created via `declare_const` [src/compiler/crystal/codegen/const.cr:43-65]().
- An initialization flag global (`:const_init`) created via `declare_const_initialized_flag` ensuring thread-safe or sequential single-initialization unless marked `no_init_flag` [src/compiler/crystal/codegen/const.cr:91-100](), [src/compiler/crystal/codegen/const.cr:168-173]().

Simple literal constants (numbers, strings, chars) are evaluated at compile time via `initialize_simple_const` and given direct LLVM constant initializers, avoiding runtime checks [src/compiler/crystal/codegen/const.cr:106-123](), [src/compiler/crystal/codegen/const.cr:189-225]().

Sources: [src/compiler/crystal/codegen/const.cr:1-186](), [src/compiler/crystal/codegen/types.cr:171-226]()

## Debug Info Generation

When the `--debug` flag is passed, Crystal generates DWARF (or CodeView on Windows) debugging metadata using `DIBuilder` (`src/compiler/crystal/codegen/debug.cr`) [src/compiler/crystal/codegen/debug.cr:28-53]().

- `di_builder` initializes compile units and manages module-level debug scopes [src/compiler/crystal/codegen/debug.cr:28-38]().
- `get_debug_type` maps Crystal types (`PrimitiveType`, `EnumType`, `InstanceVarContainer`, etc.) to LLVM debug metadata nodes (`DICompositeType`, `DIBasicType`) [src/compiler/crystal/codegen/debug.cr:95-163]().
- Global variables, local allocations, and source line locations (`set_current_debug_location`) are attached to LLVM instructions to enable step-through debugging [src/compiler/crystal/codegen/debug.cr:40-53](), [src/compiler/crystal/codegen/const.cr:67-89]().

Sources: [src/compiler/crystal/codegen/debug.cr:1-163](), [src/compiler/crystal/codegen/const.cr:67-89]()

## LLVM Bindings in src/llvm

Crystal interfaces with LLVM through a dedicated set of bindings and wrappers located in `src/llvm`:

- `src/llvm/lib_llvm.cr`: Declares the LLVM C API bindings via Crystal `lib` declarations, handling conditional version detection (`LibLLVM::VERSION`, `IS_LT_90` through `IS_LT_230`) and library linking flags (`llvm_config`) [src/llvm/lib_llvm.cr:1-91]().
- `src/llvm/builder.cr`: Wraps `LibLLVM::BuilderRef` to provide idiomatic Crystal methods for building LLVM IR instructions (`alloca`, `load`, `store`, `call`, `invoke`, `phi`, `gep`) [src/llvm/builder.cr:1-188]().
- `src/llvm/ext/llvm_ext.cc`: C++ helper extensions bridging missing LLVM C API features across versions (such as operand bundles, `DIBuilder` helpers, and global instruction selection flags) [src/llvm/ext/llvm_ext.cc:1-92]().
- `src/compiler/crystal/codegen/llvm_builder_helper.cr`: Provides higher-level helpers for emitting typed constants, pointer casts, and intrinsic calls within `Crystal::CodeGenVisitor` [src/compiler/crystal/codegen/llvm_builder_helper.cr:1-246]().

### LLVM Bindings Architecture Diagram

```mermaid
graph TD
    CodeGen["Crystal::CodeGenVisitor / Crystal::LLVMTyper"] --> Helper["Crystal::LLVMBuilderHelper"]
    Helper --> Builder["LLVM::Builder (src/llvm/builder.cr)"]
    Builder --> LibLLVM["LibLLVM (src/llvm/lib_llvm.cr)"]
    Builder --> LibExt["LibLLVMExt (src/llvm/lib_llvm_ext.cr)"]
    LibExt --> CxxExt["llvm_ext.cc (src/llvm/ext/llvm_ext.cc)"]
    LibLLVM --> LLVM_C["LLVM C API Library"]
    CxxExt --> LLVM_CPP["LLVM C++ API"]
```

Sources: [src/llvm/lib_llvm.cr:1-91](), [src/llvm/lib_llvm_ext.cr:1-36](), [src/llvm/ext/llvm_ext.cc:1-92](), [src/llvm/builder.cr:1-188](), [src/compiler/crystal/codegen/llvm_builder_helper.cr:1-246]()

# Summary Diagram: From Crystal Source Code to Native Executable with CodeGenVisitor

```mermaid
graph TD
    SourceCode["Crystal Source Code"] --> Parser["Parser produces AST"]
    Parser --> Semantic["Semantic Analysis MainVisitor"]
    Semantic --> TypedAST["Typed AST"]
    TypedAST --> CodeGen["Crystal::CodeGenVisitor"]
    CodeGen --> LLVMModules["LLVM::Module per type"]
    LLVMModules --> Compile["Compilation to Object Files"]
    Compile --> Linker["System Linker"]
    Linker --> Executable["Final Executable"]

    subgraph "CodeGenVisitor internals"
       CodeGen --> Builder["LLVM::Builder (src/llvm/builder.cr)"]
       CodeGen --> Typer["Crystal::LLVMTyper (src/compiler/crystal/codegen/llvm_typer.cr)"]
       CodeGen --> Casts["Casts & Unions (src/compiler/crystal/codegen/cast.cr)"]
       CodeGen --> Debug["Debug Info (src/compiler/crystal/codegen/debug.cr)"]
       CodeGen --> Consts["Constants (src/compiler/crystal/codegen/const.cr)"]
    end
```

Sources: [src/compiler/crystal/codegen/codegen.cr:1-164](), [src/compiler/crystal/codegen/llvm_typer.cr:1-215](), [src/compiler/crystal/codegen/cast.cr:1-181](), [src/compiler/crystal/codegen/debug.cr:1-163](), [src/compiler/crystal/codegen/const.cr:1-186](), [src/llvm/builder.cr:1-188]()

---

# Page: Compiler Commands and CLI

# Compiler Commands and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/impl.cr](samples/impl.cr)
- [samples/pretty_json.cr](samples/pretty_json.cr)
- [spec/compiler/crystal/tools/context_spec.cr](spec/compiler/crystal/tools/context_spec.cr)
- [spec/compiler/crystal/tools/expand_spec.cr](spec/compiler/crystal/tools/expand_spec.cr)
- [spec/compiler/crystal/tools/hierarchy_spec.cr](spec/compiler/crystal/tools/hierarchy_spec.cr)
- [spec/compiler/crystal/tools/implementations_spec.cr](spec/compiler/crystal/tools/implementations_spec.cr)
- [spec/compiler/crystal/tools/init_spec.cr](spec/compiler/crystal/tools/init_spec.cr)
- [spec/compiler/crystal/tools/playground_spec.cr](spec/compiler/crystal/tools/playground_spec.cr)
- [spec/compiler/normalize/op_assign_spec.cr](spec/compiler/normalize/op_assign_spec.cr)
- [spec/compiler/semantic/exception_spec.cr](spec/compiler/semantic/exception_spec.cr)
- [spec/compiler/semantic/ssa_spec.cr](spec/compiler/semantic/ssa_spec.cr)
- [spec/spec_helper.cr](spec/spec_helper.cr)
- [spec/std/colorize_spec.cr](spec/std/colorize_spec.cr)
- [spec/std/crystal/event_loop/polling/arena_spec.cr](spec/std/crystal/event_loop/polling/arena_spec.cr)
- [spec/std/crystal/pointer_linked_list_spec.cr](spec/std/crystal/pointer_linked_list_spec.cr)
- [src/colorize.cr](src/colorize.cr)
- [src/compiler/crystal/codegen/link.cr](src/compiler/crystal/codegen/link.cr)
- [src/compiler/crystal/command.cr](src/compiler/crystal/command.cr)
- [src/compiler/crystal/command/cursor.cr](src/compiler/crystal/command/cursor.cr)
- [src/compiler/crystal/command/env.cr](src/compiler/crystal/command/env.cr)
- [src/compiler/crystal/command/eval.cr](src/compiler/crystal/command/eval.cr)
- [src/compiler/crystal/command/format.cr](src/compiler/crystal/command/format.cr)
- [src/compiler/crystal/command/playground.cr](src/compiler/crystal/command/playground.cr)
- [src/compiler/crystal/command/repl.cr](src/compiler/crystal/command/repl.cr)
- [src/compiler/crystal/command/spec.cr](src/compiler/crystal/command/spec.cr)
- [src/compiler/crystal/compiler.cr](src/compiler/crystal/compiler.cr)
- [src/compiler/crystal/interpreter/closure_context.cr](src/compiler/crystal/interpreter/closure_context.cr)
- [src/compiler/crystal/interpreter/compiled_block.cr](src/compiler/crystal/interpreter/compiled_block.cr)
- [src/compiler/crystal/interpreter/compiled_def.cr](src/compiler/crystal/interpreter/compiled_def.cr)
- [src/compiler/crystal/interpreter/disassembler.cr](src/compiler/crystal/interpreter/disassembler.cr)
- [src/compiler/crystal/interpreter/local_vars.cr](src/compiler/crystal/interpreter/local_vars.cr)
- [src/compiler/crystal/interpreter/local_vars_gatherer.cr](src/compiler/crystal/interpreter/local_vars_gatherer.cr)
- [src/compiler/crystal/tools/context.cr](src/compiler/crystal/tools/context.cr)
- [src/compiler/crystal/tools/expand.cr](src/compiler/crystal/tools/expand.cr)
- [src/compiler/crystal/tools/flags.cr](src/compiler/crystal/tools/flags.cr)
- [src/compiler/crystal/tools/implementations.cr](src/compiler/crystal/tools/implementations.cr)
- [src/compiler/crystal/tools/init.cr](src/compiler/crystal/tools/init.cr)
- [src/compiler/crystal/tools/init/template/example.cr.ecr](src/compiler/crystal/tools/init/template/example.cr.ecr)
- [src/compiler/crystal/tools/init/template/example_spec.cr.ecr](src/compiler/crystal/tools/init/template/example_spec.cr.ecr)
- [src/compiler/crystal/tools/init/template/gitignore.ecr](src/compiler/crystal/tools/init/template/gitignore.ecr)
- [src/compiler/crystal/tools/init/template/readme.md.ecr](src/compiler/crystal/tools/init/template/readme.md.ecr)
- [src/compiler/crystal/tools/init/template/shard.yml.ecr](src/compiler/crystal/tools/init/template/shard.yml.ecr)
- [src/compiler/crystal/tools/init/template/spec_helper.cr.ecr](src/compiler/crystal/tools/init/template/spec_helper.cr.ecr)
- [src/compiler/crystal/tools/playground.cr](src/compiler/crystal/tools/playground.cr)
- [src/compiler/crystal/tools/playground/agent.cr](src/compiler/crystal/tools/playground/agent.cr)
- [src/compiler/crystal/tools/playground/agent_instrumentor_transformer.cr](src/compiler/crystal/tools/playground/agent_instrumentor_transformer.cr)
- [src/compiler/crystal/tools/playground/public/application.css](src/compiler/crystal/tools/playground/public/application.css)
- [src/compiler/crystal/tools/playground/public/application.js](src/compiler/crystal/tools/playground/public/application.js)
- [src/compiler/crystal/tools/playground/public/icon.svg](src/compiler/crystal/tools/playground/public/icon.svg)
- [src/compiler/crystal/tools/playground/public/session.js](src/compiler/crystal/tools/playground/public/session.js)
- [src/compiler/crystal/tools/playground/public/settings.js](src/compiler/crystal/tools/playground/public/settings.js)
- [src/compiler/crystal/tools/playground/server.cr](src/compiler/crystal/tools/playground/server.cr)
- [src/compiler/crystal/tools/playground/views/_about.html](src/compiler/crystal/tools/playground/views/_about.html)
- [src/compiler/crystal/tools/playground/views/_index.html](src/compiler/crystal/tools/playground/views/_index.html)
- [src/compiler/crystal/tools/playground/views/_settings.html](src/compiler/crystal/tools/playground/views/_settings.html)
- [src/compiler/crystal/tools/playground/views/_workbook.html.ecr](src/compiler/crystal/tools/playground/views/_workbook.html.ecr)
- [src/compiler/crystal/tools/playground/views/layout.html.ecr](src/compiler/crystal/tools/playground/views/layout.html.ecr)
- [src/compiler/crystal/tools/print_hierarchy.cr](src/compiler/crystal/tools/print_hierarchy.cr)
- [src/compiler/crystal/tools/table_print.cr](src/compiler/crystal/tools/table_print.cr)
- [src/compiler/crystal/util.cr](src/compiler/crystal/util.cr)
- [src/crystal/pointer_linked_list.cr](src/crystal/pointer_linked_list.cr)

</details>



## Purpose and Scope

This document provides a comprehensive technical description of the Crystal compiler's command-line interface (CLI). It covers all available `crystal` command line subcommands such as `build`, `run`, `spec`, `tool`, `init`, and `docs`, plus the playground server and context/implementations tools. Detailed explanations include the implementation structure, key classes and functions, data flow, and options available for each command. This serves as a reference for developers working with or extending the Crystal compiler's CLI.

Sources: [src/compiler/crystal/command.cr:1-32]()

## Command Dispatcher Architecture

The core of the CLI is implemented in the `Crystal::Command` class [src/compiler/crystal/command.cr:15](). This class parses the command line arguments and dispatches execution to the respective command implementation.

The command dispatcher performs the following steps:
- Parses the first argument to identify the subcommand (e.g., `build`, `run`, `spec`) [src/compiler/crystal/command.cr:86-148]().
- Executes the corresponding method, or in the case of the `tool` subcommand, a secondary dispatch based on tool name [src/compiler/crystal/command.cr:134-136]().
- For unknown commands, attempts to find an external executable of the form `crystal-<command>` and executes it [src/compiler/crystal/command.cr:151-182]().
- Falls back to running a source file directly if the first argument is a file with `.cr` extension [src/compiler/crystal/command.cr:146-147]().

The command dispatch employs prefix match for several commands (e.g., `build`, `play`, `docs`, `spec`), allowing partial commands to work [src/compiler/crystal/command.cr:94-134]().

### Dispatcher Flow

```mermaid
flowchart TD
    Start["crystal <command> [args]"] --> CommandParse["Crystal::Command.run(options)"]
    CommandParse --> Dispatcher["Crystal::Command#run"]
    Dispatcher --> CheckCmd{"First arg (command)?"}

    CheckCmd -->|"init"| InitCmd["init()"]
    CheckCmd -->|"build"| BuildCmd["build()"]
    CheckCmd -->|"run"| RunCmd["run_command(single_file: false)"]
    CheckCmd -->|"spec"| SpecCmd["spec()"]
    CheckCmd -->|"tool"| ToolCmd["tool()"]
    CheckCmd -->|"docs"| DocsCmd["docs()"]
    CheckCmd -->|"env"| EnvCmd["env()"]
    CheckCmd -->|"eval"| EvalCmd["eval()"]
    CheckCmd -->|"play"| PlayCmd["playground()"]
    CheckCmd -->|"clear_cache"| ClearCacheCmd["clear_cache()"]
    CheckCmd -->|"i"|"interactive"| REPLCmd["repl()"]
    CheckCmd -->|"version"| VersionCmd["show version"]
    CheckCmd -->|"help"| HelpCmd["show usage"]
    CheckCmd -->|".cr file"| RunFileCmd["run_command(single_file: true)"]
    CheckCmd -->|"crystal-*"| ExternalCmd["Execute external command"]
    CheckCmd -->|Other| ErrorCmd["Abort unknown command"]
    
    ToolCmd --> ToolParse{"Parse tool subcommand"}
    ToolParse -->|"format"| FormatTool["format()"]
    ToolParse -->|"hierarchy"| HierarchyTool["hierarchy()"]
    ToolParse -->|"expand"| ExpandTool["expand()"]
    ToolParse -->|"flags"| FlagsTool["flags()"]
    ToolParse -->|"types"| TypesTool["types()"]
    ToolParse -->|"implementations"| ImplTool["implementations()"]
    ToolParse -->|"unreachable"| UnreachableTool["unreachable()"]
    ToolParse -->|"dependencies"| DepsTool["dependencies()"]
    ToolParse -->|"context"| ContextTool["context()"]
    ToolParse -->|"macro_code_coverage"| CoverageTool["macro_code_coverage()"]
```

Sources: [src/compiler/crystal/command.cr:72-182]()

## Main Command Implementations

### `build` Command

The `build` command compiles Crystal source into an executable file without running it. It creates a `Crystal::Compiler` instance, configures it with options parsed from the CLI, and triggers the compilation process.

#### Key Features and Options
- `--cross-compile`: Compile to object file for cross compilation and print linker command [src/compiler/crystal/compiler.cr:63-64]().
- `-D`, `--define FLAG`: Define compile-time flags accessible in macros [src/compiler/crystal/compiler.cr:67-68]().
- `--debug`: Include debug info readable by tools like `gdb` and `lldb` [src/compiler/crystal/compiler.cr:72-74]().
- `--emit`: Output files such as assembly (`asm`), LLVM bitcode (`llvm-bc`), LLVM IR (`llvm-ir`), or object files (`obj`) [src/compiler/crystal/compiler.cr:181-194]().
- `--link-flags`: Pass additional flags directly to the linker [src/compiler/crystal/compiler.cr:80-81]().
- `--mcpu`, `--mattr`: Specify CPU and target-specific features for LLVM code generation [src/compiler/crystal/compiler.cr:83-88]().
- `--threads`: Number of parallel compilation threads [src/compiler/crystal/compiler.cr:99-106]().
- `--single-module`: Generate a single LLVM module instead of one per type [src/compiler/crystal/compiler.cr:157-160]().
- `--verbose`: Show executed commands [src/compiler/crystal/compiler.cr:169-171]().
- `--static`: Enable static linking [src/compiler/crystal/compiler.cr:214-215]().

The command handles warnings reporting and fails with exit code 1 if `warnings_fail_on_exit?` is true [src/compiler/crystal/command.cr:97-98]().

Sources: [src/compiler/crystal/command.cr:94-98](), [src/compiler/crystal/compiler.cr:44-222]()

---

### `run` Command

The `run` command compiles and immediately executes a Crystal program [src/compiler/crystal/command.cr:128-130]().

#### Execution Flow:

```mermaid
flowchart TD
    Cmd["crystal run file.cr"] --> CreateCompiler["Crystal::Command#new_compiler()"]
    CreateCompiler --> CheckOutput{"Is output specified?"}
    
    CheckOutput -->|"Yes"| CompileToPath["compile to specified output"]
    CheckOutput -->|"No"| TempFilename["generate Crystal.temp_executable path"]
    
    TempFilename --> CompileTemp["compiler.compile(source, temp_path)"]
    CompileToPath --> CompileFinish["compile finished"]
    
    CompileTemp --> ReportWarnings["report_warnings()"]
    CompileFinish --> ReportWarnings
    ReportWarnings --> CheckWarningsFail{"Warnings fail on exit?"}
    CheckWarningsFail -->|"Yes"| ExitFail["exit 1"]
    CheckWarningsFail -->|"No"| Execute["execute(temp_path)"]
    
    Execute --> RunProcess["run executable with Process.run"]
    RunProcess --> CleanupTempFile["delete temp executable if exists"]
    CleanupTempFile --> ExitStatus["exit with program return code"]
```

- The output executable is transient if output filename is unspecified, using `Crystal.temp_executable` [src/compiler/crystal/util.cr:27-33]().
- After compilation, warnings are reported via `report_warnings` [src/compiler/crystal/command.cr:97]().
- On error with warnings treated as failure, the compiler exits with non-zero status.
- Otherwise, runs the executable using `Process.run` within the `execute` helper.

Sources: [src/compiler/crystal/command.cr:128-130](), [src/compiler/crystal/compiler.cr:231-233](), [src/compiler/crystal/util.cr:27-33]()

---

### `spec` Command

The `spec` command discovers, compiles, and runs test specs [src/compiler/crystal/command/spec.cr:1-15]().

- Finds all spec files matching `spec/**/*_spec.cr` unless specific files are provided [src/compiler/crystal/command/spec.cr:52-53]().
- Supports loading specs at given `file:line` for targeted runs [src/compiler/crystal/command/spec.cr:57-63]().
- Integrates with `Spec::CLI` to display runtime options [src/compiler/crystal/command/spec.cr:30-32]().
- Compiles discovered specs into a temporary executable named `spec` [src/compiler/crystal/command/spec.cr:99]().
- Runs the test binary with passed options using the `execute` method [src/compiler/crystal/command/spec.cr:109]().

Sources: [src/compiler/crystal/command/spec.cr:16-111]()

---

### `eval` Command

The `eval` command compiles and runs Crystal code provided either as CLI arguments or through standard input [src/compiler/crystal/command.cr:117-119]().

Usage:
```bash
crystal eval "puts 'Hello'"
echo "puts 'Hello'" | crystal eval
```

It compiles the source into a temporary executable and runs it.

Sources: [src/compiler/crystal/command.cr:117-119](), [src/compiler/crystal/command/eval.cr:1-33]()

---

### `init` Command

The `init` command scaffolds a new Crystal project directory [src/compiler/crystal/tools/init.cr:1-2]().

- Supports project types: `lib` (library) and `app` (application) [src/compiler/crystal/tools/init.cr:49-51]().
- Validates project names for length, casing, and characters [src/compiler/crystal/tools/init.cr:125-138]().
- Uses author name and email from Git config via `Crystal::Git.git_config` [src/compiler/crystal/tools/init.cr:98-108]().
- Generates project files including `shard.yml`, `README.md`, `LICENSE`, and basic directory structure (`src`, `spec`) [src/compiler/crystal/tools/init.cr:224-240]().

Example project structure:

```mermaid
flowchart TD
    Root["project-name/"] --> Git[".git/"]
    Root --> Gitignore[".gitignore"]
    Root --> Editorconfig[".editorconfig"]
    Root --> License["LICENSE"]
    Root --> Readme["README.md"]
    Root --> Shard["shard.yml"]
    Root --> Src["src/"]
    Root --> Spec["spec/"]
    Src --> MainFile["project-name.cr"]
    Spec --> SpecHelper["spec_helper.cr"]
    Spec --> SpecFile["project-name_spec.cr"]
```

Sources: [src/compiler/crystal/command.cr:91-93](), [src/compiler/crystal/tools/init.cr:7-240]()

---

### `docs` Command

Generates API documentation from Crystal source code [src/compiler/crystal/command.cr:111-113]().

- Parses source and performs semantic analysis to attach doc comments to types and methods [src/compiler/crystal/compiler.cr:172-175]().
- Uses the `Doc::Generator` to traverse program types and generate API docs.
- Supports generation of HTML and JSON formats.

Sources: [src/compiler/crystal/command.cr:111-113](), [src/compiler/crystal/compiler.cr:172-175]()

---

### Playground Server (`play`)

The `play` command starts an HTTP server providing an interactive browser-based playground environment for testing Crystal code snippets [src/compiler/crystal/tools/playground/server.cr:7-10]().

- Instruments user code dynamically using `Playground::AgentInstrumentorTransformer` [src/compiler/crystal/tools/playground/server.cr:22]() to inject inspection callbacks (`_p.i(...)`) into expressions and assignments.
- Communicates real-time execution results, inspection values, and error traces back to the browser client via WebSockets (`HTTP::WebSocket`) [src/compiler/crystal/tools/playground/server.cr:13-185]().
- Spawns compiled temporary binaries in isolated child processes and captures their standard output and error streams [src/compiler/crystal/tools/playground/server.cr:165-205]().

Sources: [src/compiler/crystal/tools/playground/server.cr:1-224]()

---

### Other Commands and Features

- `clear_cache`: Removes the compiler cache directory to clear stored intermediates and artifacts [src/compiler/crystal/command.cr:138-140]().
- `i`/`interactive`: Starts an interactive Crystal REPL session using the interpreter [src/compiler/crystal/command.cr:121-127]().
- `env`: Prints Crystal environment variables like `CRYSTAL_PATH` and `CRYSTAL_CACHE_DIR` [src/compiler/crystal/command.cr:114-116]().
- `play`: Starts the Crystal playground server supporting interactive web-based coding [src/compiler/crystal/command.cr:99-107]().

Sources: [src/compiler/crystal/command.cr:114-140]()

## Tool Subcommands

The `crystal tool` subcommand acts as a dispatcher for various developer tools [src/compiler/crystal/command.cr:55-70]().

### Available Tools

| Tool Name           | Description                                       | Implementation Entry |
|---------------------|-------------------------------------------------|-----------------------------------|
| `context`           | Shows context for a given location in source    | `context` method in `command/cursor.cr` |
| `dependencies`      | Shows file dependency tree                       | `dependencies` method in `tools/dependencies.cr` |
| `expand`            | Shows macro expansion at location                | `expand` method in `command/cursor.cr` |
| `flags`             | Prints all defined macro flags (`flag?` values) | `src/compiler/crystal/tools/flags.cr` |
| `format`            | Formats Crystal code files                        | `src/compiler/crystal/command/format.cr` |
| `hierarchy`          | Shows type hierarchy                              | `src/compiler/crystal/tools/hierarchy.cr` |
| `implementations`   | Shows implementations for call location          | `implementations` method in `command/cursor.cr` |
| `macro_code_coverage`| Generates macro code coverage report             | `src/compiler/crystal/tools/macro_code_coverage.cr` |
| `types`             | Shows types of main variables                     | `src/compiler/crystal/tools/types.cr` |
| `unreachable`       | Shows methods never called                        | `src/compiler/crystal/tools/unreachable.cr` |

Sources: [src/compiler/crystal/command.cr:134-137](), [src/compiler/crystal/command/format.cr:7-65]()

---

### Context and Implementations Tools

Cursor-based analysis tools (`context`, `implementations`, `expand`) locate AST nodes at specific source file coordinates (file, line, column) to perform precise code inspection:
- `context`: Identifies the type and semantic context of an expression at a given source position (`src/compiler/crystal/command/cursor.cr`).
- `implementations`: Resolves dispatch matches and lists all possible method implementations for a call site at a specified file location (`src/compiler/crystal/tools/implementations.cr`).

Sources: [src/compiler/crystal/command.cr:59-65]()

---

### format Tool Detailed Flow

The `format` tool uses `FormatCommand` to handle file discovery and formatting logic [src/compiler/crystal/command/format.cr:67-72]().

```mermaid
flowchart TD
    FormatCmd["crystal tool format"] --> ParseOptions["Parse command line options"]
    ParseOptions --> CheckStdin{"Is input '-' (stdin mode)?"}

    CheckStdin -->|"yes"| ReadStdin["Read source from STDIN"]
    CheckStdin -->|"no"| DiscoverFiles["Discover .cr files under dirs"]

    DiscoverFiles --> FilterExclude["Exclude specified paths"]
    FilterExclude --> FormatEachFile["Format each file"]

    ReadStdin --> FormatSource["Call Crystal.format"]
    FormatEachFile --> FormatSource

    FormatSource --> CheckMode{"Is --check option set?"}
    CheckMode -->|"yes"| CompareOriginal["Compare formatted with original"]
    CheckMode -->|"no"| WriteFormatted["Write formatted source to disk"]

    CompareOriginal --> HasChanges{"Changes found?"}
    HasChanges -->|"yes"| SetErrorStatus["Set status_code=1"]
    HasChanges -->|"no"| ExitSuccess["exit success"]
    WriteFormatted --> ExitSuccess
```

Sources: [src/compiler/crystal/command/format.cr:98-165]()

## Compiler Class and Options

The `Crystal::Compiler` class is the main interface for parsing, type checking, and generating executables [src/compiler/crystal/compiler.cr:40-44]().

### Key Properties and Flags

- `optimization_mode : OptimizationMode` — Controls LLVM optimization levels from `O0` to `Oz` [src/compiler/crystal/compiler.cr:114-152]().
- `emit_targets : EmitTarget` — Bitmask for emitting ASM, OBJ, LLVM_BC, or LLVM_IR [src/compiler/crystal/compiler.cr:181-194]().
- `n_threads : Int32` — Parallelization factor for LLVM module compilation [src/compiler/crystal/compiler.cr:99-106]().
- `link_flags : String?` — Direct string passed to the linker [src/compiler/crystal/compiler.cr:80-81]().
- `codegen_target : String` — Target triple for compilation, defaults to `Config.host_target` [src/compiler/crystal/compiler.cr:165-167]().

### OptimizationLevel Enum

| Level | Description |
|-------|-------------|
| `O0`    | No optimization, fastest compilation [src/compiler/crystal/compiler.cr:116](). |
| `O1`, `O2` | Progressive levels of runtime optimization [src/compiler/crystal/compiler.cr:118-122](). |
| `O3`    | Highest optimization, enabled with `--release` [src/compiler/crystal/compiler.cr:124-126](). |
| `Os`, `Oz` | Size-focused optimizations [src/compiler/crystal/compiler.cr:128-133](). |

Sources: [src/compiler/crystal/compiler.cr:12-222]()

## Linking and Library Flags

Linking logic resides in `src/compiler/crystal/codegen/link.cr`.

- `LinkAnnotation` struct parses `@[Link]` annotations to determine required libraries and flags [src/compiler/crystal/codegen/link.cr:7-22]().
- `CrystalLibraryPath` determines search paths via `CRYSTAL_LIBRARY_PATH` or compiler defaults [src/compiler/crystal/codegen/link.cr:104-120]().
- The `Program#lib_flags` method generates platform-specific linker commands (POSIX vs MSVC) [src/compiler/crystal/codegen/link.cr:123-185]().

Sources: [src/compiler/crystal/codegen/link.cr:1-185]()

## Colorization and Output Handling

- `Crystal::Command` detects color support using `Colorize.default_enabled?` [src/compiler/crystal/command.cr:80]().
- `Crystal.print_error` provides standardized red/bold error reporting [src/compiler/crystal/util.cr:18-21]().
- Source code snippets can be printed with line numbers and highlighting using `Crystal.with_line_numbers` [src/compiler/crystal/util.cr:35-61]().

Sources: [src/compiler/crystal/command.cr:80](), [src/compiler/crystal/util.cr:18-61]()

---

# Summary

The Crystal compiler CLI provides a rich set of commands to build, run, test, document, and work with Crystal programs. The architecture is centered on the `Crystal::Command` dispatcher which routes subcommands to dedicated methods or tool implementations. The `Compiler` class is the core of the compilation process and encapsulates all options affecting the frontend and code generation.

### Relation of CLI Commands to `Crystal::Command` Methods

```mermaid
graph LR
  InitCmd["init"] --> CommandInit["Crystal::Command#init"]
  BuildCmd["build"] --> CommandBuild["Crystal::Command#build"]
  RunCmd["run"] --> CommandRun["Crystal::Command#run_command"]
  SpecCmd["spec"] --> CommandSpec["Crystal::Command#spec"]
  ToolFormat["tool format"] --> CommandFormat["Crystal::Command#format"]
  ToolHierarchy["tool hierarchy"] --> ToolHierarchyImpl["ToolHierarchy"]
  ToolTypes["tool types"] --> ToolTypesImpl["ToolTypes"]
  DocsCmd["docs"] --> CommandDocs["Crystal::Command#docs"]
  EvalCmd["eval"] --> CommandEval["Crystal::Command#eval"]
  ClearCacheCmd["clear_cache"] --> CommandClearCache["Crystal::Command#clear_cache"]
  PlayCmd["play"] --> CommandPlay["Crystal::Command#playground"]
  InteractiveCmd["i"] --> CommandRepl["Crystal::Command#repl"]
```

### Key Files and Classes for Command Implementations

```mermaid
graph LR
  CommandFile["src/compiler/crystal/command.cr"] --> CommandClass["Crystal::Command"]
  CompilerFile["src/compiler/crystal/compiler.cr"] --> CompilerClass["Crystal::Compiler"]
  FormatFile["src/compiler/crystal/command/format.cr"] --> FormatCommandClass["FormatCommand"]
  SpecFile["src/compiler/crystal/command/spec.cr"] --> SpecCommandMethod["Crystal::Command#spec"]
  InitFile["src/compiler/crystal/tools/init.cr"] --> InitProjectClass["Init::InitProject"]
  LinkFile["src/compiler/crystal/codegen/link.cr"] --> LinkAnnotationStruct["LinkAnnotation"]
```

Sources: 
- [src/compiler/crystal/command.cr:1-182]()
- [src/compiler/crystal/compiler.cr:1-222]()
- [src/compiler/crystal/command/spec.cr:1-111]()
- [src/compiler/crystal/command/format.cr:1-176]()
- [src/compiler/crystal/tools/init.cr:1-240]()
- [src/compiler/crystal/codegen/link.cr:1-185]()
- [src/compiler/crystal/util.cr:1-68]()

---

# Page: Crystal Interpreter

# Crystal Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/hooks_spec.cr](spec/compiler/codegen/hooks_spec.cr)
- [spec/compiler/codegen/offsetof_spec.cr](spec/compiler/codegen/offsetof_spec.cr)
- [spec/compiler/crystal/tools/repl_spec.cr](spec/compiler/crystal/tools/repl_spec.cr)
- [spec/compiler/data/ffi/sum.c](spec/compiler/data/ffi/sum.c)
- [spec/compiler/data/interpreter/sum.c](spec/compiler/data/interpreter/sum.c)
- [spec/compiler/data/loader/bar.c](spec/compiler/data/loader/bar.c)
- [spec/compiler/data/loader/foo.c](spec/compiler/data/loader/foo.c)
- [spec/compiler/data/loader/foo2.c](spec/compiler/data/loader/foo2.c)
- [spec/compiler/data/visibility.h](spec/compiler/data/visibility.h)
- [spec/compiler/ffi/ffi_spec.cr](spec/compiler/ffi/ffi_spec.cr)
- [spec/compiler/interpreter/autocast_spec.cr](spec/compiler/interpreter/autocast_spec.cr)
- [spec/compiler/interpreter/blocks_spec.cr](spec/compiler/interpreter/blocks_spec.cr)
- [spec/compiler/interpreter/bugs_spec.cr](spec/compiler/interpreter/bugs_spec.cr)
- [spec/compiler/interpreter/calls_spec.cr](spec/compiler/interpreter/calls_spec.cr)
- [spec/compiler/interpreter/casts_spec.cr](spec/compiler/interpreter/casts_spec.cr)
- [spec/compiler/interpreter/class_vars_spec.cr](spec/compiler/interpreter/class_vars_spec.cr)
- [spec/compiler/interpreter/classes_spec.cr](spec/compiler/interpreter/classes_spec.cr)
- [spec/compiler/interpreter/closures_spec.cr](spec/compiler/interpreter/closures_spec.cr)
- [spec/compiler/interpreter/constants_spec.cr](spec/compiler/interpreter/constants_spec.cr)
- [spec/compiler/interpreter/control_flow_spec.cr](spec/compiler/interpreter/control_flow_spec.cr)
- [spec/compiler/interpreter/exceptions_spec.cr](spec/compiler/interpreter/exceptions_spec.cr)
- [spec/compiler/interpreter/integration_spec.cr](spec/compiler/interpreter/integration_spec.cr)
- [spec/compiler/interpreter/lib_spec.cr](spec/compiler/interpreter/lib_spec.cr)
- [spec/compiler/interpreter/multidispatch_spec.cr](spec/compiler/interpreter/multidispatch_spec.cr)
- [spec/compiler/interpreter/named_tuple_spec.cr](spec/compiler/interpreter/named_tuple_spec.cr)
- [spec/compiler/interpreter/pointers_spec.cr](spec/compiler/interpreter/pointers_spec.cr)
- [spec/compiler/interpreter/primitives_spec.cr](spec/compiler/interpreter/primitives_spec.cr)
- [spec/compiler/interpreter/procs_spec.cr](spec/compiler/interpreter/procs_spec.cr)
- [spec/compiler/interpreter/responds_to_spec.cr](spec/compiler/interpreter/responds_to_spec.cr)
- [spec/compiler/interpreter/spec_helper.cr](spec/compiler/interpreter/spec_helper.cr)
- [spec/compiler/interpreter/tuple_spec.cr](spec/compiler/interpreter/tuple_spec.cr)
- [spec/compiler/interpreter/typeof_spec.cr](spec/compiler/interpreter/typeof_spec.cr)
- [spec/compiler/interpreter/types_spec.cr](spec/compiler/interpreter/types_spec.cr)
- [spec/compiler/interpreter/unions_spec.cr](spec/compiler/interpreter/unions_spec.cr)
- [spec/compiler/loader/msvc_spec.cr](spec/compiler/loader/msvc_spec.cr)
- [spec/compiler/loader/spec_helper.cr](spec/compiler/loader/spec_helper.cr)
- [spec/compiler/loader/unix_spec.cr](spec/compiler/loader/unix_spec.cr)
- [spec/std/crystal/hasher_spec.cr](spec/std/crystal/hasher_spec.cr)
- [src/compiler/crystal/interpreter/cast.cr](src/compiler/crystal/interpreter/cast.cr)
- [src/compiler/crystal/interpreter/compiler.cr](src/compiler/crystal/interpreter/compiler.cr)
- [src/compiler/crystal/interpreter/context.cr](src/compiler/crystal/interpreter/context.cr)
- [src/compiler/crystal/interpreter/instructions.cr](src/compiler/crystal/interpreter/instructions.cr)
- [src/compiler/crystal/interpreter/interpreter.cr](src/compiler/crystal/interpreter/interpreter.cr)
- [src/compiler/crystal/interpreter/multidispatch.cr](src/compiler/crystal/interpreter/multidispatch.cr)
- [src/compiler/crystal/interpreter/primitives.cr](src/compiler/crystal/interpreter/primitives.cr)
- [src/compiler/crystal/interpreter/repl.cr](src/compiler/crystal/interpreter/repl.cr)
- [src/compiler/crystal/interpreter/to_bool.cr](src/compiler/crystal/interpreter/to_bool.cr)
- [src/compiler/crystal/interpreter/value.cr](src/compiler/crystal/interpreter/value.cr)
- [src/compiler/crystal/loader.cr](src/compiler/crystal/loader.cr)
- [src/compiler/crystal/loader/msvc.cr](src/compiler/crystal/loader/msvc.cr)
- [src/compiler/crystal/loader/unix.cr](src/compiler/crystal/loader/unix.cr)
- [src/compiler/crystal/semantic.cr](src/compiler/crystal/semantic.cr)
- [src/compiler/crystal/semantic/fix_missing_types.cr](src/compiler/crystal/semantic/fix_missing_types.cr)
- [src/crystal/hasher.cr](src/crystal/hasher.cr)
- [src/crystal/interpreter.cr](src/crystal/interpreter.cr)
- [src/exception/call_stack/interpreter.cr](src/exception/call_stack/interpreter.cr)
- [src/fiber/context.cr](src/fiber/context.cr)
- [src/fiber/context/interpreted.cr](src/fiber/context/interpreted.cr)
- [src/intrinsics.cr](src/intrinsics.cr)
- [src/lib_c/x86_64-windows-msvc/c/libloaderapi.cr](src/lib_c/x86_64-windows-msvc/c/libloaderapi.cr)

</details>



The Crystal Interpreter is a bytecode-based execution engine that allows running Crystal code without full ahead-of-time compilation to machine code via LLVM. It powers `crystal i` (interactive REPL) and `crystal play` commands, enabling rapid development cycles, live debugging, and interactive exploration of the language.

Sources: [src/compiler/crystal/interpreter/compiler.cr:4-6](), [src/compiler/crystal/interpreter/interpreter.cr:7-10]()

---

### Compilation Pipeline and Architecture

The interpreter relies on Crystal's standard parser and semantic analyzer (`Crystal::Program#semantic`), but replaces the LLVM-based code generator with a dedicated visitor: `Crystal::Repl::Compiler` [src/compiler/crystal/interpreter/compiler.cr:6]() and interpreter virtual machine: `Crystal::Repl::Interpreter` [src/compiler/crystal/interpreter/interpreter.cr:7-10]().

Diagram: Compilation Pipeline to Interpreter VM
```mermaid
graph TD
  subgraph "Natural Language Space"
  Source["Source Code"] --> Parser["Parser & AST"]
  end
  subgraph "Code Entity Space"
  Parser --> Semantic["Crystal::Program#semantic"]
  Semantic --> ReplCompiler["Crystal::Repl::Compiler"]
  ReplCompiler --> Instructions["CompiledInstructions"]
  Instructions --> VM["Crystal::Repl::Interpreter"]
  VM --> Stack["Operand Stack / Execution"]
  end
```
Sources: [src/compiler/crystal/interpreter/compiler.cr:6-64](), [src/compiler/crystal/interpreter/interpreter.cr:155-171](), [src/compiler/crystal/semantic.cr:17-52]()

#### Key Data Structures

| Class / Record | Code Entity & Role |
| --- | --- |
| `Crystal::Repl::Compiler` | Visitor translating typed AST nodes into bytecode instructions [src/compiler/crystal/interpreter/compiler.cr:6]() |
| `Crystal::Repl::Context` | Global program state manager containing constants, class variables, and FFI hooks [src/compiler/crystal/interpreter/context.cr:6-112]() |
| `Crystal::Repl::Interpreter` | VM executing bytecode on a stack-based call frame architecture [src/compiler/crystal/interpreter/interpreter.cr:7-112]() |
| `CompiledDef` | Method compilation metadata storing bytecode, local variables, and owner types [src/compiler/crystal/interpreter/context.cr:21]() |
| `CompiledInstructions` | Buffer holding the serialized bytecode instruction stream [src/compiler/crystal/interpreter/compiler.cr:64]() |

Sources: [src/compiler/crystal/interpreter/compiler.cr:6-64](), [src/compiler/crystal/interpreter/context.cr:6-112](), [src/compiler/crystal/interpreter/interpreter.cr:7-112]()

---

### Instruction Set Architecture

The virtual machine executes a stack-based instruction set defined declaratively in `Crystal::Repl::Instructions` [src/compiler/crystal/interpreter/instructions.cr:27-28](). Each instruction defines its opcode, operands, stack effects, and execution code.

Diagram: Instruction Mapping Space
```mermaid
graph TD
  subgraph "Instruction Definition Space"
    Def["Crystal::Repl::Instructions"] --> Op["put_i64"]
    Op --> Operands["operands: [value : Int64]"]
    Op --> Push["push: true"]
    Op --> Code["code: value"]
  end
  subgraph "Code Entity Space"
    Operands --> CompilerMethod["Crystal::Repl::Compiler#put_i64"]
    Code --> InterpreterExec["Crystal::Repl::Interpreter bytecode evaluation"]
  end
```
Sources: [src/compiler/crystal/interpreter/instructions.cr:27-45]()

#### Instruction Categories

- **Literals & Puts:** `put_nil`, `put_i64`, `put_i128` [src/compiler/crystal/interpreter/instructions.cr:36-51]()
- **Local & Instance Variables:** `get_local`, `set_local`, `get_instance_var`, `set_instance_var`
- **Control Flow:** `jump`, `branch_unless`, `call`, `return`, `yield`
- **Type Conversions:** Numeric casting functions (`i64_to_i8`, `u64_to_f32`, etc.) equipped with overflow trapping (`overflow: true`) [src/compiler/crystal/interpreter/instructions.cr:56-235]()
- **Primitives:** Pointer operations (`pointer_malloc`, `pointer_set`, `pointer_get`, `pointer_add`) [src/compiler/crystal/interpreter/primitives.cr:20-88]()

Sources: [src/compiler/crystal/interpreter/instructions.cr:27-235](), [src/compiler/crystal/interpreter/primitives.cr:20-88]()

---

### Virtual Machine and Execution Loop

Execution is managed by `Crystal::Repl::Interpreter`, which maintains a call stack of `CallFrame` instances [src/compiler/crystal/interpreter/interpreter.cr:7-124]().

#### CallFrame Structure

Each `CallFrame` tracks:
- `compiled_def`: The executed method's `CompiledDef` representation [src/compiler/crystal/interpreter/interpreter.cr:10]()
- `instructions`: The bytecode stream buffer [src/compiler/crystal/interpreter/interpreter.cr:14]()
- `ip`: Instruction pointer tracking current bytecode offset [src/compiler/crystal/interpreter/interpreter.cr:19]()
- `stack`: Operand stack pointer for frame evaluations [src/compiler/crystal/interpreter/interpreter.cr:24]()
- `stack_bottom`: Base pointer demarcating method local variables [src/compiler/crystal/interpreter/interpreter.cr:27]()
- `block_caller_frame_index`: Reference index for block `yield` dispatches [src/compiler/crystal/interpreter/interpreter.cr:34]()

Sources: [src/compiler/crystal/interpreter/interpreter.cr:8-52]()

Diagram: Interpreter Execution Sequence
```mermaid
sequenceDiagram
  participant VM as "Crystal::Repl::Interpreter"
  participant Frame as "CallFrame"
  participant Stack as "Stack Memory"

  VM->>Frame: "Fetch Opcode at IP"
  VM->>Frame: "Read Operands"
  VM->>Stack: "Pop operands/values"
  Note over VM: "Execute instruction block logic"
  VM->>Stack: "Push result (if push: true)"
  VM->>Frame: "Advance IP and update stack pointers"
```
Sources: [src/compiler/crystal/interpreter/interpreter.cr:7-52]()

---

### Type Casting and Union Handling

The interpreter handles Crystal's complex type system by implementing upcasts, downcasts, and union type expansions during bytecode compilation [src/compiler/crystal/interpreter/cast.cr:3-16]().

- **Union Casting (`MixedUnionType`):** Implements dynamic checks via tag comparison against target union types, converting or extending byte structures as required [src/compiler/crystal/interpreter/cast.cr:30-76]()
- **Tuple & Named Tuple Casts:** Handles layout alignments and element conversions inside unions [src/compiler/crystal/interpreter/cast.cr:34-43]()
- **Virtual Types & Metaclasses:** Manages pointer indirections and type ID tags for virtual dispatches [src/compiler/crystal/interpreter/cast.cr:126-148]()

Sources: [src/compiler/crystal/interpreter/cast.cr:3-179]()

---

### Runtime Context and Dynamic Library Loader

Global execution state is centralized in `Crystal::Repl::Context`, which manages constants memory, class variables memory, method compilation caches (`@defs`), and FFI definitions [src/compiler/crystal/interpreter/context.cr:6-112]().

#### Dynamic Library Loading & FFI Integration

External C bindings (`LibC` and `@[Link]`) rely on platform-specific loaders (`Crystal::Loader`) to load shared objects dynamically at runtime:
- **UNIX Loader:** Implemented via `libdl` (`dlopen`, `dlsym`, `dlclose`) [src/compiler/crystal/loader/unix.cr:3-137]()
- **Windows MSVC Loader:** Implemented via Win32 API (`LoadLibraryW`, `GetProcAddress`) parsing import libraries [src/compiler/crystal/loader/msvc.cr:5-129]()
- **LibFFI Closures:** `Crystal::Repl::Context` configures `LibFFI::ClosureFun` callbacks so native C functions can seamlessly invoke interpreted Crystal procs [src/compiler/crystal/interpreter/context.cr:35-38]()

Sources: [src/compiler/crystal/interpreter/context.cr:6-112](), [src/compiler/crystal/loader/unix.cr:3-144](), [src/compiler/crystal/loader/msvc.cr:5-129]()

---

### Multidispatch Expansion

Method overload resolution for union-typed receivers or arguments in interpreted mode is handled via synthetic multidispatch expansions [src/compiler/crystal/interpreter/context.cr:32-33]() [src/compiler/crystal/interpreter/multidispatch.cr:12-13]().

The `Multidispatch` engine generates specialized dispatch methods (`Def`) containing `is_a?` type guards that route calls to the appropriate target definitions, preventing dynamic type fallback errors [src/compiler/crystal/interpreter/multidispatch.cr:12-71]().

Sources: [src/compiler/crystal/interpreter/context.cr:32-33](), [src/compiler/crystal/interpreter/multidispatch.cr:12-71]()

---

### REPL and Pry Integration

The interpreter integrates interactive debugging and REPL features through "pry" mode [src/compiler/crystal/interpreter/interpreter.cr:56-76]().
- **Stepping Control:** Tracks execution nodes and respects frame depth limits for `next`, `step`, and `finish` operations [src/compiler/crystal/interpreter/interpreter.cr:59-70]()
- **PryReader:** Manages user command line input, history, and evaluation of local variables in the current active frame [src/compiler/crystal/interpreter/interpreter.cr:72-76]()

Sources: [src/compiler/crystal/interpreter/interpreter.cr:56-76]()

---

## Sources

- [src/compiler/crystal/interpreter/compiler.cr:1-210]()
- [src/compiler/crystal/interpreter/context.cr:1-200]()
- [src/compiler/crystal/interpreter/instructions.cr:1-240]()
- [src/compiler/crystal/interpreter/primitives.cr:1-220]()
- [src/compiler/crystal/interpreter/interpreter.cr:1-180]()
- [src/compiler/crystal/interpreter/cast.cr:1-180]()
- [src/compiler/crystal/interpreter/multidispatch.cr:1-250]()
- [src/compiler/crystal/loader/unix.cr:1-144]()
- [src/compiler/crystal/loader/msvc.cr:1-129]()
- [src/compiler/crystal/semantic.cr:17-52]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



## Purpose and Scope

This document provides a high-level overview of Crystal's sophisticated type system, detailing its core architecture, representation of types, type inference mechanisms during semantic analysis, and how type information drives method resolution and code generation.

Crystal's type system combines static typing guarantees with global whole-program type inference, allowing developers to write expressive code without excessive type annotations while maintaining compile-time type safety.

For in-depth technical details, refer to the child pages:
- [Type Hierarchy and Relationships](#3.1) — Document the `Type` class hierarchy including `NamedType`, `ModuleType`, `ClassType`, `PrimitiveType`, `UnionType`, and their relationships
- [Generic Types and Type Parameters](#3.2) — Explain generic type instantiation, type parameter resolution, and the `generic_types` cache
- [Method Resolution and Dispatch](#3.3) — Detail how method calls are resolved including `lookup_matches`, signature matching, default/splat arguments, and `def_instances` cache
- [Type Restrictions and Overload Resolution](#3.4) — Explain `restriction_of?`, `compare_strictness`, and the `restrict` method for method overload resolution and type filtering
- [Type Declaration and Inference](#3.5) — Document `TypeDeclarationVisitor`, `TypeGuessVisitor`, `TypeDeclarationProcessor`, enums and exhaustiveness checking

Sources: [src/compiler/crystal/types.cr:5-6]()

---

## Type Hierarchy

The foundation of Crystal's type system is the abstract base class `Crystal::Type` [src/compiler/crystal/types.cr:5-6](). Subclasses represent namespaces, modules, classes, primitive types, and unions.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Type["Crystal::Type"]
        NamedType["Crystal::NamedType"]
        ModuleType["Crystal::ModuleType"]
        ClassType["Crystal::ClassType"]
        NonGenericClassType["Crystal::NonGenericClassType"]
        GenericClassType["Crystal::GenericClassType"]
        UnionType["Crystal::UnionType"]
        MetaclassType["Crystal::MetaclassType"]
    end

    Type --> NamedType
    Type --> UnionType
    Type --> MetaclassType
    NamedType --> ModuleType
    ModuleType --> ClassType
    ClassType --> NonGenericClassType
    ClassType --> GenericClassType
```
*Figure 3.1: Type Hierarchy Mapping to Code Entities.*

Every type belongs to a `Program` instance [src/compiler/crystal/types.cr:8-12](), maintains a namespace [src/compiler/crystal/types.cr:30-34](), and has a unique `opaque_id` [src/compiler/crystal/types.cr:24-28](). Methods and metadata are attached directly to type entities.

For details, see [Type Hierarchy and Relationships](#3.1).

Sources: [src/compiler/crystal/types.cr:5-127]()

---

## Type Representations

Crystal handles several primary categories of type representations:

| Category | Description | Key Code Entity |
| --- | --- | --- |
| **Primitives** | Low-level types mapping directly to machine or LLVM representations (`Int32`, `Bool`, etc.) | `Crystal::PrimitiveType` [src/compiler/crystal/types.cr:5-5]() |
| **Generics** | Parameterized types with unbound parameters or concrete instantiations | `Crystal::GenericClassType`, `Crystal::GenericClassInstanceType` [src/compiler/crystal/types.cr:57-60]() |
| **Unions** | Combined types representing multiple possibilities (e.g. `Int32 | String`) | `Crystal::UnionType` [src/compiler/crystal/program.cr:75-82]() |

Union types are managed via a global cache in `Program#unions` [src/compiler/crystal/program.cr:75-82](), indexed by sorted opaque IDs, ensuring that equivalent unions share a single canonical type representation.

For details, see [Generic Types and Type Parameters](#3.2).

Sources: [src/compiler/crystal/types.cr:57-60](), [src/compiler/crystal/program.cr:75-82]()

---

## Type Inference and Variable Tracking

Type inference during semantic analysis is driven by visitors like `Crystal::MainVisitor`, which tracks variable assignments and infers expression types across control flow.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MainVisitor["Crystal::MainVisitor"]
        Vars["MainVisitor#vars"]
        MetaVars["MainVisitor#meta_vars"]
        Call["Crystal::Call"]
        LookupMatches["Crystal::Call#lookup_matches"]
        CompareStrictness["Crystal::DefWithMetadata#compare_strictness"]
    end

    MainVisitor --> Vars
    MainVisitor --> MetaVars
    MainVisitor --> Call
    Call --> LookupMatches
    LookupMatches --> CompareStrictness
```
*Figure 3.2: Type Inference and Method Dispatch Code Entities.*

- `@vars` stores variable types at the current execution point [src/compiler/crystal/semantic/main_visitor.cr:60-63]().
- `@meta_vars` tracks cumulative assignment types over all execution paths, guiding memory allocation [src/compiler/crystal/semantic/main_visitor.cr:65-66]().

For details, see [Type Declaration and Inference](#3.5).

Sources: [src/compiler/crystal/semantic/main_visitor.cr:38-66]()

---

## Method Resolution and Dispatch

When method calls are encountered, `Crystal::Call#recalculate` [src/compiler/crystal/semantic/call.cr:36-112]() invokes `lookup_matches` [src/compiler/crystal/semantic/call.cr:114-136]() to find valid method definitions. 

Overload resolution compares candidate strictness using `Crystal::DefWithMetadata#compare_strictness` [src/compiler/crystal/semantic/restrictions.cr:69-163]() to order overloads correctly. Selected methods are instantiated and compiled into LLVM IR via `Crystal::CodeGenVisitor`.

For details, see [Method Resolution and Dispatch](#3.3) and [Type Restrictions and Overload Resolution](#3.4).

Sources: [src/compiler/crystal/semantic/call.cr:36-136](), [src/compiler/crystal/semantic/restrictions.cr:69-163]()

---

## Child Pages

- [Type Hierarchy and Relationships](#3.1) — Document the `Type` class hierarchy including `NamedType`, `ModuleType`, `ClassType`, `PrimitiveType`, `UnionType`, and their relationships
- [Generic Types and Type Parameters](#3.2) — Explain generic type instantiation, type parameter resolution, and the `generic_types` cache
- [Method Resolution and Dispatch](#3.3) — Detail how method calls are resolved including `lookup_matches`, signature matching, default/splat arguments, and `def_instances` cache
- [Type Restrictions and Overload Resolution](#3.4) — Explain `restriction_of?`, `compare_strictness`, and the `restrict` method for method overload resolution and type filtering
- [Type Declaration and Inference](#3.5) — Document `TypeDeclarationVisitor`, `TypeGuessVisitor`, `TypeDeclarationProcessor`, enums and exhaustiveness checking

---

# Page: Type Hierarchy and Relationships

# Type Hierarchy and Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/codegen/union_type_spec.cr](spec/compiler/codegen/union_type_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/llvm-ir/assign-unions.cr](spec/llvm-ir/assign-unions.cr)
- [spec/llvm-ir/cast-unions.cr](spec/llvm-ir/cast-unions.cr)
- [spec/llvm-ir/test.sh](spec/llvm-ir/test.sh)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/cast.cr](src/compiler/crystal/codegen/cast.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/cond.cr](src/compiler/crystal/codegen/cond.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/llvm_builder_helper.cr](src/compiler/crystal/codegen/llvm_builder_helper.cr)
- [src/compiler/crystal/codegen/llvm_typer.cr](src/compiler/crystal/codegen/llvm_typer.cr)
- [src/compiler/crystal/codegen/match.cr](src/compiler/crystal/codegen/match.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/codegen/type_id.cr](src/compiler/crystal/codegen/type_id.cr)
- [src/compiler/crystal/codegen/unions.cr](src/compiler/crystal/codegen/unions.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/semantic/type_merge.cr](src/compiler/crystal/semantic/type_merge.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the Crystal compiler's type system, focusing on the class hierarchy of types and their interrelationships. It explicates the abstract `Type` base class and its primary subclasses, including `NamedType`, `ModuleType`, `ClassType`, `PrimitiveType`, and `UnionType`. These types form the backbone of semantic analysis, type inference, and method dispatch within the compiler.

For related topics such as generic types, method resolution, or type inference, see the respective wiki pages [3.2 Generic Types and Type Parameters](), [3.3 Method Resolution and Dispatch](), and [3.5 Type Declaration and Inference]().

---

## Type Class Hierarchy

All types in Crystal's compiler are represented by subclasses of the abstract base class `Type` defined in `src/compiler/crystal/types.cr` [src/compiler/crystal/types.cr:5-260](). The hierarchy is designed to categorize types by their characteristics and usage, supporting polymorphism for operations like type checking, inheritance, and method resolution.

### Core Type Hierarchy Diagram

```mermaid
graph TD
    Type["Type (abstract)<br/>Base class for all types"]
    NamedType["NamedType (abstract)<br/>Types with explicit names"]
    ModuleType["ModuleType (abstract)<br/>Modules and Classes"]

    NonGenericModuleType["NonGenericModuleType<br/>Modules without generics"]
    GenericModuleType["GenericModuleType<br/>Generic Modules, e.g. Enumerable(T)"]

    ClassType["ClassType (abstract)<br/>Classes and Structs"]
    NonGenericClassType["NonGenericClassType<br/>Concrete Classes like String, Int32"]
    GenericClassType["GenericClassType<br/>Generic Classes like Array(T)"]
    GenericClassInstanceType["GenericClassInstanceType<br/>Instantiated generics like Array(Int32)"]

    PrimitiveType["PrimitiveType (abstract)<br/>Built-in fixed-size types"]
    BoolType["BoolType"]
    CharType["CharType"]
    IntegerType["IntegerType"]
    FloatType["FloatType"]

    SpecialTypes["Special Types"]
    UnionType["UnionType<br/>Union of multiple types"]
    NilType["NilType"]
    NoReturnType["NoReturnType"]
    VoidType["VoidType"]
    VirtualType["VirtualType<br/>Union of type + subclasses"]
    MetaclassType["MetaclassType<br/>Singleton class of a type"]
    PointerInstanceType["PointerInstanceType<br/>Pointer(T)"]

    Type --> NamedType
    NamedType --> ModuleType
    ModuleType --> NonGenericModuleType
    ModuleType --> GenericModuleType

    NamedType --> ClassType
    ClassType --> NonGenericClassType
    ClassType --> GenericClassType
    ClassType --> GenericClassInstanceType
    ClassType --> PrimitiveType

    PrimitiveType --> BoolType
    PrimitiveType --> CharType
    PrimitiveType --> IntegerType
    PrimitiveType --> FloatType

    Type --> SpecialTypes
    SpecialTypes --> UnionType
    SpecialTypes --> NilType
    SpecialTypes --> NoReturnType
    SpecialTypes --> VoidType
    SpecialTypes --> VirtualType
    SpecialTypes --> MetaclassType
    SpecialTypes --> PointerInstanceType
```

**Sources:** [src/compiler/crystal/types.cr:5-260]()

---

## Type Base Class Properties and Core API

The root `Type` class defines common behavior and properties shared by all types [src/compiler/crystal/types.cr:5-127]():

- **program**: The `Program` instance this type belongs to [src/compiler/crystal/types.cr:8-11]().
- **namespace**: The containing `ModuleType` namespace. By default, this is the `Program` itself [src/compiler/crystal/types.cr:30-34]().
- **metaclass**: The metatype which holds class methods for this type, created lazily [src/compiler/crystal/types.cr:123-127]().
- **subclasses**: Returns immediate subclasses (empty by default) [src/compiler/crystal/types.cr:144-147]().
- **all_subclasses**: Recursively collects all subclasses [src/compiler/crystal/types.cr:148-155]().
- **defs**: Methods defined directly on this type (excluding ancestors) [src/compiler/crystal/types.cr:110-114]().
- **macros**: Macros defined directly on this type [src/compiler/crystal/types.cr:115-119]().
- **abstract?**: Returns whether the type is abstract [src/compiler/crystal/types.cr:45-48]().
- **class?** and **module?**: Boolean queries to distinguish classes and modules [src/compiler/crystal/types.cr:168-175]().
- **virtual?**: Indicates if this is a `VirtualType` representing a type with subclasses [src/compiler/crystal/types.cr:207-210]().
- **reference_like?**: Indicates if the type is reference-like for pointer representation [src/compiler/crystal/types.cr:90-108]().

Several utility methods assist with type identification, equality, and metaclass initialization.

**Sources:** [src/compiler/crystal/types.cr:5-127]()

---

## Named Types

`NamedType` is the abstract class for types with explicit symbolic names and namespaces, including classes, structs, modules, and aliases.

### NamedType Properties Overview

```mermaid
graph TD
    NamedType["NamedType"]

    namespace["namespace: ModuleType<br/>The containing namespace"]
    name["name: String<br/>Simple name, e.g. 'Array'"]
    full_name["full_name: String<br/>Qualified, e.g. 'IO::File'"]
    types["types: Hash(String => Type)<br/>Nested types inside this type"]
    locations["locations: Array(Location)?<br/>Declaration locations"]
    doc["doc: String?<br/>Optional documentation string"]
    private["private: Bool<br/>Visibility flag"]

    NamedType --> namespace
    NamedType --> name
    NamedType --> full_name
    NamedType --> types
    NamedType --> locations
    NamedType --> doc
    NamedType --> private
```

Namespaces form a hierarchy, with `Program` at the root as a global namespace.

### Example Namespace Hierarchy

```mermaid
graph LR
    Program["Program<br/>(Global namespace)"]
    Crystal["Crystal module"]
    String["String class"]
    Array["Array(T) generic class"]
    IO["IO class"]
    File["File class"]

    Program --> Crystal
    Program --> String
    Program --> Array
    Program --> IO
    IO --> File
```

**Sources:** [src/compiler/crystal/types.cr:30-34]()

---

## ModuleType and ClassType

### ModuleType

`ModuleType` is an abstract class for types that can define methods and constants. It has subclasses for generic and non-generic modules, file-scoped modules, and includes classes.

```mermaid
graph TD
    ModuleType["ModuleType (abstract)"]

    NonGenericModule["NonGenericModuleType<br/>Non-generic modules"]
    GenericModule["GenericModuleType<br/>Generic modules like Enumerable(T)"]
    FileModule["FileModule<br/>Modules for file-private scope"]

    ClassTypeAbstract["ClassType (abstract)"]

    NonGenericClass["NonGenericClassType<br/>Concrete classes like String"]
    GenericClass["GenericClassType<br/>Generic classes like Array(T)"]
    GenericInstance["GenericClassInstanceType<br/>Class instance of generic Array(Int32)"]

    ModuleType --> NonGenericModule
    ModuleType --> GenericModule
    ModuleType --> FileModule
    ModuleType --> ClassTypeAbstract

    ClassTypeAbstract --> NonGenericClass
    ClassTypeAbstract --> GenericClass
    ClassTypeAbstract --> GenericInstance
```

### Class Inheritance and Module Inclusion

- Classes can inherit from a superclass.
- Modules can be included by classes or modules.
- These relationships are built during the top-level visitor traversal of the AST [src/compiler/crystal/semantic/top_level_visitor.cr:49-199]().

#### Example inheritance and inclusion diagram:

```mermaid
graph TD
    Object["Object<br/>NonGenericClassType"]
    Reference["Reference<br/>NonGenericClassType"]
    Value["Value<br/>NonGenericClassType"]

    Comparable["Comparable(T)<br/>GenericModuleType"]
    Enumerable["Enumerable(T)<br/>GenericModuleType"]

    String["String<br/>NonGenericClassType"]
    Array["Array(T)<br/>GenericClassType"]
    Int32["Int32<br/>IntegerType"]

    Object -->|superclass| Reference
    Object -->|superclass| Value
    Reference -->|superclass| String
    Reference -->|superclass| Array
    Value -->|superclass| Int32

    String -.->|includes| Comparable
    Array -.->|includes| Enumerable
    Int32 -.->|includes| Comparable
```

**Sources:** [src/compiler/crystal/semantic/top_level_visitor.cr:49-199](), [src/compiler/crystal/program.cr:165-180]()

### ClassType Properties

`ClassType` adds class-specific properties beyond `ModuleType`.

| Property      | Type       | Description                              |
|---------------|------------|--------------------------------------|
| `superclass`  | `Type?`    | The direct superclass (or nil for root) |
| `subclasses`  | `Array(Type)` | Direct subclasses of this class      |
| `abstract`    | `Bool`     | Marks abstract classes                 |
| `struct`     | `Bool`     | True for structs, false for classes     |
| `extern`      | `Bool`     | Marks C `extern struct` or `union`     |
| `extern_union`| `Bool`     | Marks extern C unions                   |

**Sources:** [src/compiler/crystal/types.cr:45-48](), [src/compiler/crystal/types.cr:69-72](), [src/compiler/crystal/types.cr:75-78](), [src/compiler/crystal/types.cr:144-147]()

---

## Primitive Types

Primitive types represent fixed-size built-in types such as `Bool`, `Int32`, and `Float64`.

### Primitive Type Hierarchy

```mermaid
graph TD
    PrimitiveType["PrimitiveType (abstract)<br/>Fixed-size built-in types"]

    BoolType["BoolType<br/>1 byte"]
    CharType["CharType<br/>4 bytes (UTF-32 codepoint)"]

    IntegerType["IntegerType<br/>Signed and unsigned integers"]
    Int8["Int8 (1 byte, rank 1)"]
    UInt8["UInt8 (1 byte, rank 2)"]
    Int16["Int16 (2 bytes, rank 3)"]
    UInt16["UInt16 (2 bytes, rank 4)"]
    Int32["Int32 (4 bytes, rank 5)"]
    UInt32["UInt32 (4 bytes, rank 6)"]
    Int64["Int64 (8 bytes, rank 7)"]
    UInt64["UInt64 (8 bytes, rank 8)"]
    Int128["Int128 (16 bytes, rank 9)"]
    UInt128["UInt128 (16 bytes, rank 10)"]

    FloatType["FloatType<br/>Floating point types"]
    Float32["Float32 (4 bytes, rank 9)"]
    Float64["Float64 (8 bytes, rank 10)"]

    SymbolType["SymbolType<br/>4 bytes symbol ID"]

    PrimitiveType --> BoolType
    PrimitiveType --> CharType
    PrimitiveType --> IntegerType
    PrimitiveType --> FloatType
    PrimitiveType --> SymbolType

    IntegerType --> Int8
    IntegerType --> UInt8
    IntegerType --> Int16
    IntegerType --> UInt16
    IntegerType --> Int32
    IntegerType --> UInt32
    IntegerType --> Int64
    IntegerType --> UInt64
    IntegerType --> Int128
    IntegerType --> UInt128

    FloatType --> Float32
    FloatType --> Float64
```

### IntegerType Numeric Kind

`IntegerType` carries a `kind` property which is an enum detailing signedness and size rank for numeric operations.

**Sources:** [src/compiler/crystal/codegen/primitives.cr:97-152]()

---

## Generic Types

Generic types represent parameterized types with type variables such as `Array(T)` or `Enumerable(T)`. They are modeled with `GenericType`, `GenericClassType`, `GenericModuleType`, and `GenericClassInstanceType`.

### Generic Type Relationships

```mermaid
graph TD
    GenericType["GenericType (abstract)<br/>Uninstantiated generic classes & modules"]

    GenericClassType["GenericClassType<br/>class Array(T)"]
    GenericModuleType["GenericModuleType<br/>module Enumerable(T)"]

    GenericClassInstanceType["GenericClassInstanceType<br/>Array(Int32)"]

    TypeParameter["TypeParameter"]
    T["T (type variable)"]
    K["K (key type)"]
    V["V (value type)"]

    GenericType --> GenericClassType
    GenericType --> GenericModuleType

    GenericClassType -.->|instantiate| GenericClassInstanceType

    GenericClassType --> TypeParameter
    TypeParameter --> T
    TypeParameter --> K
    TypeParameter --> V

    GenericClassInstanceType -->|generic_type| GenericClassType
```

Generics support type parameter lookup, instantiation, and caching of instances.

**Sources:** [src/compiler/crystal/types.cr:56-60](), [src/compiler/crystal/types.cr:99-101]()

---

## Union Types

`UnionType` represents the logical union of multiple types, allowing variables or expressions to hold any of several types.

### Union Type Structure

```mermaid
graph TD
    UnionType["UnionType<br/>Union of multiple types"]

    ProgramUnions["program.unions<br/>Cache of unions indexed by sorted opaque_ids"]
    OpaqueIDs["Sorted opaque_ids key<br/>[type1.opaque_id, type2.opaque_id]"]

    MemberTypes["union_types: Array(Type)<br/>Member types within the union"]

    SpecialUnionTypes["Special Union Types"]
    NilableType["NilableType<br/>T | Nil"]
    NilableReferenceUnionType["NilableReferenceUnionType<br/>Nilable reference types"]
    ReferenceUnionType["ReferenceUnionType<br/>Reference types only"]

    UnionType --> ProgramUnions
    ProgramUnions --> OpaqueIDs

    UnionType --> MemberTypes

    UnionType --> SpecialUnionTypes
    SpecialUnionTypes --> NilableType
    SpecialUnionTypes --> NilableReferenceUnionType
    SpecialUnionTypes --> ReferenceUnionType
```

### Union Type Creation Process

Union types are created and cached via the `Program` to ensure uniqueness based on sorted opaque IDs of member types [src/compiler/crystal/program.cr:75-82]().

The creation process can be described as:

```mermaid
sequenceDiagram
    participant TypeSystem as "Type System"
    participant MergeUnion as "type_merge_union_of"
    participant ProgramCache as "program.unions Cache"
    participant UnionTypeInstance as "UnionType"

    TypeSystem->>MergeUnion: Request union of [Int32, String]
    MergeUnion->>MergeUnion: Sort types by opaque_id
    MergeUnion->>ProgramCache: Lookup cache with [id(Int32), id(String)]
    alt Cache hit
        ProgramCache-->>MergeUnion: Return cached UnionType
    else Cache miss
        MergeUnion->>UnionTypeInstance: Create new UnionType
        MergeUnion->>ProgramCache: Store new UnionType
        ProgramCache-->>MergeUnion: Return new UnionType
    end
    MergeUnion-->>TypeSystem: Return UnionType
```

**Sources:** [src/compiler/crystal/types.cr:94-96](), [src/compiler/crystal/program.cr:75-82]()

---

## Metaclasses and Virtual Types

Metaclasses and virtual types are specialized type representations used internally for method dispatch and handling class-level types.

### Metaclasses

Every `Type` has an associated metaclass, accessible through the `metaclass` property, which provides class methods for the type [src/compiler/crystal/types.cr:123-127]().

```mermaid
graph TD
    String["String<br/>NonGenericClassType"]
    StringMeta["String.class<br/>MetaclassType"]

    Array["Array(T)<br/>GenericClassType"]
    ArrayMeta["Array.class<br/>GenericClassInstanceMetaclassType"]

    Object["Object<br/>NonGenericClassType"]
    ObjectMeta["Object.class<br/>MetaclassType"]

    String -->|.metaclass| StringMeta
    Array -->|.metaclass| ArrayMeta
    Object -->|.metaclass| ObjectMeta

    StringMeta -.->|instance_type| String
    ArrayMeta -.->|instance_type| Array
    ObjectMeta -.->|instance_type| Object

    String -->|superclass| Object
    StringMeta -->|superclass| ObjectMeta
```

### Virtual Types

`VirtualType` instances represent the union of a base type and all its subclasses, enabling dispatch when an exact runtime type is unknown [src/compiler/crystal/types.cr:207-210]().

```mermaid
graph TD
    IO["IO<br/>NonGenericClassType (base_type)"]
    VirtualIO["IO+<br/>VirtualType<br/>base_type=IO"]

    File["File<br/>NonGenericClassType"]
    Memory["IO::Memory<br/>NonGenericClassType"]

    IO -->|subclasses| File
    IO -->|subclasses| Memory

    VirtualIO -.->|includes| IO
    VirtualIO -.->|includes| File
    VirtualIO -.->|includes| Memory

    File -.->|virtual_type| VirtualIO
    Memory -.->|virtual_type| VirtualIO
```

#### Virtual Type Methods

| Method           | Description                                               |
|------------------|-----------------------------------------------------------|
| `virtual_type`   | Returns a `VirtualType` instance if the type has subclasses, else self [src/compiler/crystal/types.cr:224]() |
| `devirtualize`  | Extracts the base, non-virtual type from a `VirtualType` [src/compiler/crystal/types.cr:54]() |

**Sources:** [src/compiler/crystal/types.cr:123-127](), [src/compiler/crystal/types.cr:207-210](), [src/compiler/crystal/types.cr:224](), [src/compiler/crystal/types.cr:54]()

---

## Program as Root Type Namespace

The `Program` class extends `NonGenericModuleType` and acts as the root namespace and container for all top-level types, methods, unions, and compilation state [src/compiler/crystal/program.cr:24-287]().

### Program Type Diagram

```mermaid
graph TD
    Program["Program<br/>extends NonGenericModuleType"]

    Properties["Key Type System Properties"]
    typesHash["types: Hash(String => Type)<br/>Top-level types"]
    unionsCache["unions: Hash(Array(UInt64) => UnionType)<br/>Cached union types"]
    fileModules["file_modules: Hash(String => FileModule)<br/>File-scoped modules"]

    PredefinedTypes["Predefined Types in Program"]
    objectType["object: Object (NonGenericClassType)"]
    referenceType["reference: Reference (NonGenericClassType)"]
    valueType["value: Value (NonGenericClassType)"]
    nilType["nil: NilType"]
    boolType["bool: BoolType"]
    stringType["string: NonGenericClassType"]
    int32Type["int32: IntegerType"]

    Program --> Properties
    Properties --> typesHash
    Properties --> unionsCache
    Properties --> fileModules

    Program --> PredefinedTypes
    PredefinedTypes --> objectType
    PredefinedTypes --> referenceType
    PredefinedTypes --> valueType
    PredefinedTypes --> nilType
    PredefinedTypes --> boolType
    PredefinedTypes --> stringType
    PredefinedTypes --> int32Type
```

The `Program` constructor initializes core types such as `Object`, `Reference`, `Value`, `Number`, `NoReturn`, and `Void` [src/compiler/crystal/program.cr:158-180]().

**Sources:** [src/compiler/crystal/program.cr:24-287]()

---

## Type Annotations and Metadata

Types are annotated using the `Annotatable` module, allowing arbitrary metadata such as documentation, visibility, and special flags [src/compiler/crystal/types.cr:6](), [src/compiler/crystal/semantic/top_level_visitor.cr:54-75]().

### Annotatable Module Overview

```mermaid
graph TD
    Annotatable["Annotatable Module"]

    AnnotationsStorage["annotations: Hash(AnnotationType, Array(Annotation))"]

    Methods["Annotation Methods"]
    addAnnotation["add_annotation(type, value)"]
    getAnnotation["annotation(type): Annotation?"]

    Annotatable --> AnnotationsStorage
    Annotatable --> Methods
    Methods --> addAnnotation
    Methods --> getAnnotation
```

Typical type annotations include:

- `@[Packed]` — marks a C struct as packed with no padding [src/compiler/crystal/types.cr:84]()
- `@[Link]` — links external libraries or symbols [src/compiler/crystal/semantic/top_level_visitor.cr:21]()
- `@[Primitive]` — used internally to mark special primitive or reference storage types [src/compiler/crystal/semantic/top_level_visitor.cr:44-75]()

Annotations provide additional semantics to the type system and can influence code generation and type checking.

**Sources:** [src/compiler/crystal/types.cr:6](), [src/compiler/crystal/semantic/top_level_visitor.cr:54-75]()

---

# Summary

This page documented the central type hierarchy of Crystal's compiler, elucidating the abstract `Type` base class and its main subclasses, their key properties, and the mechanisms of inheritance, generic instantiation, union types, metaclasses, and virtual types. The `Program` class acts as the root namespace managing types and instance caching. This foundational knowledge enables understanding of type-based semantic analysis, method dispatch, and code generation in Crystal.

---

# References

- [src/compiler/crystal/types.cr:5-260]()
- [src/compiler/crystal/types.cr:5-127]()
- [src/compiler/crystal/types.cr:30-34]()
- [src/compiler/crystal/semantic/top_level_visitor.cr:49-199]()
- [src/compiler/crystal/program.cr:165-180]()
- [src/compiler/crystal/types.cr:45-48]()
- [src/compiler/crystal/types.cr:69-72]()
- [src/compiler/crystal/types.cr:75-78]()
- [src/compiler/crystal/types.cr:144-147]()
- [src/compiler/crystal/codegen/primitives.cr:97-152]()
- [src/compiler/crystal/types.cr:56-60]()
- [src/compiler/crystal/types.cr:99-101]()
- [src/compiler/crystal/types.cr:94-96]()
- [src/compiler/crystal/program.cr:75-82]()
- [src/compiler/crystal/types.cr:123-127]()
- [src/compiler/crystal/types.cr:207-210]()
- [src/compiler/crystal/types.cr:224]()
- [src/compiler/crystal/types.cr:54]()
- [src/compiler/crystal/program.cr:24-287]()
- [src/compiler/crystal/program.cr:158-180]()
- [src/compiler/crystal/types.cr:6]()
- [src/compiler/crystal/semantic/top_level_visitor.cr:54-75]()
- [src/compiler/crystal/types.cr:84]()
- [src/compiler/crystal/semantic/top_level_visitor.cr:21]()

---

# Page: Generic Types and Type Parameters

# Generic Types and Type Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/codegen/class_spec.cr](spec/compiler/codegen/class_spec.cr)
- [spec/compiler/codegen/generic_class_spec.cr](spec/compiler/codegen/generic_class_spec.cr)
- [spec/compiler/semantic/abstract_def_spec.cr](spec/compiler/semantic/abstract_def_spec.cr)
- [spec/compiler/semantic/class_spec.cr](spec/compiler/semantic/class_spec.cr)
- [spec/compiler/semantic/def_spec.cr](spec/compiler/semantic/def_spec.cr)
- [spec/compiler/semantic/generic_class_spec.cr](spec/compiler/semantic/generic_class_spec.cr)
- [spec/compiler/semantic/initialize_spec.cr](spec/compiler/semantic/initialize_spec.cr)
- [spec/compiler/semantic/module_spec.cr](spec/compiler/semantic/module_spec.cr)
- [spec/compiler/semantic/recursive_struct_check_spec.cr](spec/compiler/semantic/recursive_struct_check_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/compiler/semantic/struct_spec.cr](spec/compiler/semantic/struct_spec.cr)
- [spec/compiler/semantic/virtual_metaclass_spec.cr](spec/compiler/semantic/virtual_metaclass_spec.cr)
- [spec/compiler/semantic/virtual_spec.cr](spec/compiler/semantic/virtual_spec.cr)
- [spec/compiler/semantic/warnings_spec.cr](spec/compiler/semantic/warnings_spec.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/abstract_def_checker.cr](src/compiler/crystal/semantic/abstract_def_checker.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/recursive_struct_checker.cr](src/compiler/crystal/semantic/recursive_struct_checker.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/semantic/warnings.cr](src/compiler/crystal/semantic/warnings.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



## Purpose and Scope

This document explains Crystal's generic type system, focusing on generic type instantiation, type parameter resolution, and the compiler's caching mechanisms such as `instantiated_types` within `GenericType` and method instance caches across the program. It details the implementation and data flow through core classes such as `GenericType`, `GenericClassInstanceType`, `TopLevelVisitor`, and `MainVisitor` during semantic analysis and code generation.

For overarching type concepts, see [Type Hierarchy and Relationships](#3.1). For method resolution involving generic types, see [Method Resolution and Dispatch](#3.3).

Sources: `[src/compiler/crystal/types.cr:5-12]`, `[src/compiler/crystal/semantic/top_level_visitor.cr:49-127]`, `[src/compiler/crystal/semantic/main_visitor.cr:26-38]()`

---

## Overview of Generic Types

Crystal represents types via an abstract class hierarchy rooted in `Type` `[src/compiler/crystal/types.cr:5-12]()`. Generic types are divided into uninstantiated type templates (`GenericType` and its subclasses) and concrete, instantiated types (`GenericInstanceType` and its subclasses).

### Generic Type Hierarchy

```mermaid
graph TB
    Type["Type"]
    NamedType["NamedType"]
    GenericType["GenericType"]
    GenericClassType["GenericClassType"]
    GenericModuleType["GenericModuleType"]
    GenericInstanceType["GenericInstanceType"]
    GenericClassInstanceType["GenericClassInstanceType"]
    GenericModuleInstanceType["GenericModuleInstanceType"]

    Type --> NamedType
    NamedType --> GenericType
    GenericType --> GenericClassType
    GenericType --> GenericModuleType

    Type --> GenericInstanceType
    GenericInstanceType --> GenericClassInstanceType
    GenericInstanceType --> GenericModuleInstanceType

    GenericClassType -.-> GenericClassInstanceType
    GenericModuleType -.-> GenericModuleInstanceType
```

Each generic type stores parameter definitions (e.g., `["T"]` for `Array(T)`). Instantiating a generic type produces concrete instance types (e.g., `Array(Int32)`) which are cached within the generic type template to prevent redundant instantiations `[src/compiler/crystal/types.cr:53-67]()`.

Sources: `[src/compiler/crystal/types.cr:5-28]`, `[src/compiler/crystal/types.cr:97-102]`, `[src/compiler/crystal/types.cr:236-239]()`

---

## Generic Type Declaration

Generic types are declared during the top-level semantic analysis pass by `TopLevelVisitor`. When encountering a class or module definition with type variables (e.g., `class Array(T)`), the compiler registers a `GenericClassType` or `GenericModuleType` and stores the type parameters (`type_vars`) as an ordered list of names `[src/compiler/crystal/semantic/top_level_visitor.cr:90-106]()`.

### Generic Type Components

| Component           | Type            | Description                                        |
|---------------------|-----------------|----------------------------------------------------|
| `type_vars`         | `Array(String)` | Ordered type parameter identifiers (e.g., `["T"]`) |
| `splat_index`       | `Int32?`        | Index of variadic type parameter if any (`*T`)    |
| `instantiated_types`| `Hash`          | Cache of concrete instantiated generic types       |

Sources: `[src/compiler/crystal/semantic/top_level_visitor.cr:49-127]`, `[src/compiler/crystal/semantic/top_level_visitor.cr:188-199]()`

---

## Generic Instantiation Process and Cache

When code references a generic type with concrete arguments (e.g., `Array(Int32)`), the compiler invokes instantiation logic inside `MainVisitor` and type lookup routines `[src/compiler/crystal/semantic/main_visitor.cr:26-38]()`.

### Instantiation Data Flow

```mermaid
flowchart TD
    GenericNode["GenericASTNode"]
    MainVisitor["MainVisitor"]
    CheckArgs["ValidateArguments"]
    LookupGeneric["LookupGenericType"]
    InstantiateCall["InstantiateMethod"]
    CheckCache["CheckInstantiatedTypesCache"]
    NewInstance["CreateGenericClassInstanceType"]
    StoreCache["StoreInCache"]
    ReturnInstance["ReturnConcreteType"]

    GenericNode --> MainVisitor --> CheckArgs --> LookupGeneric --> InstantiateCall
    InstantiateCall --> CheckCache
    CheckCache -- cache hit --> ReturnInstance
    CheckCache -- cache miss --> NewInstance --> StoreCache --> ReturnInstance
```

Instantiated types are tracked in `GenericType#instantiated_types` to ensure type identity across the program `[src/compiler/crystal/types.cr:53-67]()`.

Sources: `[src/compiler/crystal/semantic/main_visitor.cr:26-38]`, `[src/compiler/crystal/types.cr:53-67]`, `[src/compiler/crystal/semantic/call.cr:120-136]()`

---

## Type Parameter Resolution

Type parameters appear inside method definitions, instance variable declarations, and inheritance clauses. They are resolved via `MainVisitor` path lookups and free variable bindings `[src/compiler/crystal/semantic/main_visitor.cr:174-188]()`.

### Resolution Context and Flow

```mermaid
graph TB
    PathNode["PathASTNode"]
    TypeLookup["TypeLookupVisitor"]
    FreeVars["FreeVarsHash"]
    GenericTypeParam["GenericTypeParamLookup"]
    ResolvedType["ResolvedConcreteType"]

    PathNode --> TypeLookup
    TypeLookup --> FreeVars
    TypeLookup --> GenericTypeParam
    FreeVars --> ResolvedType
    GenericTypeParam --> ResolvedType
```

- Free type variables are tracked via `free_vars` during signature matching and inheritance resolution `[src/compiler/crystal/semantic/main_visitor.cr:174-188]()`.
- `TopLevelVisitor` populates `free_vars` when resolving superclasses for generic types `[src/compiler/crystal/semantic/top_level_visitor.cr:131-155]()`.

Sources: `[src/compiler/crystal/semantic/main_visitor.cr:174-188]`, `[src/compiler/crystal/semantic/top_level_visitor.cr:131-155]()`

---

## Specialized Generic Types

Crystal includes built-in specialized generic structures:

### Tuple Types
`TupleInstanceType` models fixed-size heterogeneous sequences (e.g., `{Int32, String}`). Compile-time indexing is performed using the `TupleIndexer` AST node during semantic analysis and code generation `[src/compiler/crystal/semantic/ast.cr:62-74]()`.

### Proc Types
`ProcInstanceType` represents callable function types with explicit argument and return types, identified via `proc?` in the type hierarchy `[src/compiler/crystal/types.cr:216-218]()`.

Sources: `[src/compiler/crystal/semantic/ast.cr:62-74]`, `[src/compiler/crystal/types.cr:216-218]`, `[src/compiler/crystal/codegen/primitives.cr:64-67]()`

---

## Generic Method Instantiation and Caching

When a generic method is invoked, concrete method instances are generated by binding type parameters to the call argument types. Method instances are cached in `def_instances` containers across the program `[src/compiler/crystal/program.cr:25]()`.

### Call Resolution and Cache Flow

```mermaid
graph TB
    CallNode["CallNode"]
    MatchMethod["MatchGenericMethod"]
    BindTypes["BindTypeParameters"]
    DefInstanceKey["DefInstanceKey"]
    CacheLookup["DefInstancesCacheLookup"]
    CacheHit["ReturnCachedDef"]
    CacheMiss["InstantiateNewDef"]
    StoreCache["StoreInDefInstances"]

    CallNode --> MatchMethod --> BindTypes --> DefInstanceKey
    DefInstanceKey --> CacheLookup
    CacheLookup -- hit --> CacheHit
    CacheLookup -- miss --> CacheMiss --> StoreCache
```

Sources: `[src/compiler/crystal/semantic/call.cr:36-112]`, `[src/compiler/crystal/program.cr:24-25]()`

---

## Code Generation for Generic Types

`CodeGenVisitor` monomorphizes generic types and methods by emitting specialized LLVM IR for each concrete instantiation `[src/compiler/crystal/codegen/codegen.cr:31-36]()`. Methods are compiled with mangled names that encode their concrete type arguments `[src/compiler/crystal/codegen/fun.cr:20-26]()`.

### Compilation Pipeline for Generics

```mermaid
flowchart TD
    TypedAST["TypedASTNode"]
    ModuleSelection["CodeGenVisitorTypeModule"]
    LLVMTypeGen["LLVMTyperGenerateType"]
    StructLayout["ComputeStructLayout"]
    CodeGen["GenerateLLVMIR"]
    MangledNames["EmitMangledSymbol"]

    TypedAST --> ModuleSelection --> LLVMTypeGen --> StructLayout --> CodeGen --> MangledNames
```

Sources: `[src/compiler/crystal/codegen/codegen.cr:31-36]`, `[src/compiler/crystal/codegen/fun.cr:20-26]()`

---

## Summary of Key Classes and Their Roles

| Class / Module                      | Role in Generics                                                           |
|-----------------------------------|---------------------------------------------------------------------------|
| `GenericType`                     | Abstract base for uninstantiated generic types `[src/compiler/crystal/types.cr:57]()`. |
| `GenericClassType`                | Represents generic classes like `Array(T)` `[src/compiler/crystal/types.cr:99]()`. |
| `GenericClassInstanceType`        | Represents instantiated generic classes like `Array(Int32)` `[src/compiler/crystal/types.cr:101]()`. |
| `Program`                         | Maintains global type and method instance caches `[src/compiler/crystal/program.cr:24-82]()`. |
| `MainVisitor`                     | Handles generic path resolution and instantiation `[src/compiler/crystal/semantic/main_visitor.cr:26-38]()`. |
| `TopLevelVisitor`                 | Declares generic types and parameters `[src/compiler/crystal/semantic/top_level_visitor.cr:49-127]()`. |
| `Call`                            | Manages method matching and overload dispatch `[src/compiler/crystal/semantic/call.cr:36-112]()`. |
| `CodeGenVisitor`                  | Monomorphizes generic types into LLVM IR `[src/compiler/crystal/codegen/codegen.cr:31-36]()`. |

Sources: `[src/compiler/crystal/types.cr:1-3634]`, `[src/compiler/crystal/semantic/main_visitor.cr:1-3674]`, `[src/compiler/crystal/semantic/top_level_visitor.cr:1-1378]`, `[src/compiler/crystal/program.cr:1-773]()`

---

## Diagrams Bridging Language Concepts to Code Entities

### Diagram 1: Generic Class Declaration to Code Entities

```mermaid
graph LR
    NaturalLanguage["GenericClassDeclaration: class Array(T)"]
    ASTNode["ClassDef"]
    Visitor["TopLevelVisitor"]
    GenericClassTypeCode["GenericClassType"]
    TypeVarsStorage["Array(String)"]

    NaturalLanguage --> ASTNode
    ASTNode --> Visitor
    Visitor --> GenericClassTypeCode
    GenericClassTypeCode --> TypeVarsStorage
```
Sources: `[src/compiler/crystal/semantic/top_level_visitor.cr:49-127]()`

### Diagram 2: Generic Type Instantiation to Code Entities

```mermaid
graph LR
    UsageCode["GenericTypeUsage: Array(Int32)"]
    GenericNode["GenericASTNode"]
    MainVisitorCode["MainVisitor"]
    GenericTypeLookup["GenericClassType"]
    InstantiateMethod["instantiate"]
    CacheCheck["instantiated_types"]
    InstanceCreated["GenericClassInstanceType"]

    UsageCode --> GenericNode --> MainVisitorCode --> GenericTypeLookup --> InstantiateMethod --> CacheCheck --> InstanceCreated
```
Sources: `[src/compiler/crystal/semantic/main_visitor.cr:174-188]`, `[src/compiler/crystal/types.cr:53-67]()`

---

# Page: Method Resolution and Dispatch

# Method Resolution and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/automatic_cast_spec.cr](spec/compiler/codegen/automatic_cast_spec.cr)
- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/codegen/double_splat_spec.cr](spec/compiler/codegen/double_splat_spec.cr)
- [spec/compiler/codegen/named_tuple_spec.cr](spec/compiler/codegen/named_tuple_spec.cr)
- [spec/compiler/codegen/proc_spec.cr](spec/compiler/codegen/proc_spec.cr)
- [spec/compiler/codegen/splat_spec.cr](spec/compiler/codegen/splat_spec.cr)
- [spec/compiler/codegen/tuple_spec.cr](spec/compiler/codegen/tuple_spec.cr)
- [spec/compiler/normalize/def_spec.cr](spec/compiler/normalize/def_spec.cr)
- [spec/compiler/semantic/automatic_cast_spec.cr](spec/compiler/semantic/automatic_cast_spec.cr)
- [spec/compiler/semantic/block_spec.cr](spec/compiler/semantic/block_spec.cr)
- [spec/compiler/semantic/call_error_spec.cr](spec/compiler/semantic/call_error_spec.cr)
- [spec/compiler/semantic/cast_spec.cr](spec/compiler/semantic/cast_spec.cr)
- [spec/compiler/semantic/closure_spec.cr](spec/compiler/semantic/closure_spec.cr)
- [spec/compiler/semantic/def_overload_spec.cr](spec/compiler/semantic/def_overload_spec.cr)
- [spec/compiler/semantic/double_splat_spec.cr](spec/compiler/semantic/double_splat_spec.cr)
- [spec/compiler/semantic/named_tuple_spec.cr](spec/compiler/semantic/named_tuple_spec.cr)
- [spec/compiler/semantic/proc_spec.cr](spec/compiler/semantic/proc_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/compiler/semantic/splat_spec.cr](spec/compiler/semantic/splat_spec.cr)
- [spec/compiler/semantic/tuple_spec.cr](spec/compiler/semantic/tuple_spec.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/bindings.cr](src/compiler/crystal/semantic/bindings.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/default_arguments.cr](src/compiler/crystal/semantic/default_arguments.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



## Purpose and Scope

This page details how Crystal's compiler resolves method calls by searching for matching method definitions, selecting appropriate overloads, handling default and splat arguments, instantiating methods with concrete types, and caching these instances via `def_instances`. It also explains how virtual dispatch is implemented for runtime polymorphism.

This covers:
- Method call resolution flow via `Crystal::Call#recalculate` [src/compiler/crystal/semantic/call.cr:37-113]()
- Method lookup implementation via `lookup_matches`, `lookup_matches_with_splat`, and `lookup_matches_without_splat` [src/compiler/crystal/semantic/call.cr:115-202]()
- Overload matching rules and strictness comparison (`compare_strictness`) [src/compiler/crystal/semantic/restrictions.cr:61-163]()
- The `def_instances` cache and `DefInstanceContainer` module [src/compiler/crystal/program.cr:24-25]()
- Virtual method dispatch and code generation integration [src/compiler/crystal/codegen/codegen.cr:24-75]()

---

## Overview

Method resolution translates high-level method calls into concrete, typed method instances (`Def` objects) during the semantic analysis phase. When the `MainVisitor` traverses an AST `Call` node, it triggers recalculation to bind the call to target definitions.

```mermaid
graph TD
    Node["Crystal::Call"]
    Recalc["Crystal::Call#recalculate"]
    Lookup["Crystal::Call#lookup_matches"]
    Match["Crystal::DefWithMetadata#compare_strictness"]
    Cache["Crystal::DefInstanceContainer"]
    TypedDef["ConcreteDefInstance"]
    
    Node --> Recalc
    Recalc --> Lookup
    Lookup --> Match
    Match --> Cache
    Cache --> TypedDef
```

*Diagram: Method Resolution Pipeline bridging to Code Entities*

Sources: [src/compiler/crystal/semantic/call.cr:37-136](), [src/compiler/crystal/semantic/restrictions.cr:69-163](), [src/compiler/crystal/program.cr:24-25]()

---

## Call Resolution Entry Point: `Call#recalculate`

The resolution process begins when `Crystal::Call#recalculate` executes during semantic traversal [src/compiler/crystal/semantic/call.cr:37-113](). 

Key steps in `Call#recalculate`:
- Validates that the receiver type is not `NoReturnType` and checks for special `LibType` (external C function) bindings [src/compiler/crystal/semantic/call.cr:40-47]().
- Aborts resolution if any positional or named argument has a `NoReturnType` type [src/compiler/crystal/semantic/call.cr:76-77]().
- Clears previous `@target_defs` bindings and resets block break bindings [src/compiler/crystal/semantic/call.cr:83-86]().
- Invokes `lookup_matches` to locate valid method overloads [src/compiler/crystal/semantic/call.cr:92]().
- Assigns the resulting matches to `@target_defs` and binds the call node to them [src/compiler/crystal/semantic/call.cr:99-101]().

```mermaid
graph TB
    subgraph CallRecalculate["Crystal::Call#recalculate"]
        CheckReceiver["CheckObjTypeNotNoReturn"]
        CheckArgs["CheckArgsTypeNotNoReturn"]
        Unbind["UnbindPreviousTargetDefs"]
        Lookup["lookup_matches"]
        Bind["BindToMatches"]
    end
    
    CheckReceiver --> CheckArgs
    CheckArgs --> Unbind
    Unbind --> Lookup
    Lookup --> Bind
```

*Diagram: `Call#recalculate` Flow*

Sources: [src/compiler/crystal/semantic/call.cr:37-113]()

---

## Method Lookup Process and Splat Handling

### `lookup_matches`

`lookup_matches` manages the branching logic for evaluating argument lists, checking whether standard lookup or splat expansion is required [src/compiler/crystal/semantic/call.cr:114-136]().

- **Without Splats:** Calls `lookup_matches_without_splat` directly using pre-computed argument types [src/compiler/crystal/semantic/call.cr:124-126]().
- **With Splats:** Delegates to `lookup_matches_with_splat`, which unpacks tuple-typed `Splat` arguments and named tuple-typed `DoubleSplat` arguments into flat positional and named parameter arrays [src/compiler/crystal/semantic/call.cr:138-188]().

```mermaid
graph TD
    Start["lookup_matches"] --> CheckSplat{{"AnySplatOrDoubleSplat"}}
    CheckSplat -->|Yes| SplatFlow["lookup_matches_with_splat"]
    CheckSplat -->|No| NormalFlow["lookup_matches_without_splat"]
    SplatFlow --> InFlow["lookup_matches_in"]
    NormalFlow --> InFlow
```

*Diagram: Splat and Method Lookup Dispatch*

Sources: [src/compiler/crystal/semantic/call.cr:114-206]()

---

## Signature Matching and Overload Strictness

When multiple candidate definitions match a method call name, Crystal resolves the ambiguity by comparing overload strictness using `Crystal::DefWithMetadata#compare_strictness` [src/compiler/crystal/semantic/restrictions.cr:69-163]().

- Compares corresponding parameters based on subsumption order and type restrictions (`restriction_of?`) [src/compiler/crystal/semantic/restrictions.cr:115-130]().
- Returns `-1` if `self` is stricter than `other`, `1` if `other` is stricter, `0` if equivalent, and `nil` if neither is stricter (indicating potential ambiguity or unordered overloads) [src/compiler/crystal/semantic/restrictions.cr:63-68]().
- If preview overload order flags are enabled, named arguments and positional parameters are weighed together to determine the most specific signature [src/compiler/crystal/semantic/restrictions.cr:69-163]().

Sources: [src/compiler/crystal/semantic/restrictions.cr:61-163]()

---

## Method Instantiation and the `def_instances` Cache

Once candidate definitions are filtered, the compiler instantiates them via the cache system managed by `DefInstanceContainer` (included in `Crystal::Program`) [src/compiler/crystal/program.cr:24-25]().

- Instantiations are indexed using a key that combines the method's `Def` object ID, concrete argument types, and block signatures.
- If a matching instantiation exists in `def_instances`, it is returned immediately.
- Otherwise, a new typed copy of the `Def` is created, its body is visited and typed via `MainVisitor`, and the result is cached.

```mermaid
graph TD
    Query["Call#lookup_matches"] --> Key["ConstructDefInstanceKey"]
    Key --> CacheCheck{{"DefInstancesKeyPresent"}}
    CacheCheck -->|Yes| ReturnCached["ReturnCachedTypedDef"]
    CacheCheck -->|No| CreateTyped["PrepareTypedDefWithArgumentTypes"]
    CreateTyped --> Visit["MainVisitor semantic pass"]
    Visit --> CacheStore["StoreInDefInstancesCache"]
    CacheStore --> ReturnCached
```

*Diagram: `def_instances` Caching and Instantiation*

Sources: [src/compiler/crystal/semantic/main_visitor.cr:116-140](), [src/compiler/crystal/program.cr:24-25]()

---

## Virtual Dispatch

When a method receiver has subclasses, the compiler uses a `VirtualType` to represent the union of all concrete implementations [src/compiler/crystal/types.cr:208-210]().

- **Code Generation Support:** During code generation in `Crystal::CodeGenVisitor`, polymorphic calls on virtual types utilize runtime type inspection via the `object_crystal_type_id` primitive [src/compiler/crystal/codegen/primitives.cr:56-57]().
- A dispatch table or conditional block compares the runtime type ID of the receiver instance against known subclasses to execute the appropriate concrete function overload.

```mermaid
graph TD
    Virt["Crystal::VirtualType"] --> CallNode["CallOnPolymorphicReceiver"]
    CallNode --> FetchID["object_crystal_type_id primitive"]
    FetchID --> Dispatch["RuntimeTypeCheckAndBranch"]
    Dispatch --> Sub1["SubclassDefOverload1"]
    Dispatch --> Sub2["SubclassDefOverload2"]
```

*Diagram: Virtual Dispatch Code Entity Flow*

Sources: [src/compiler/crystal/types.cr:208-210](), [src/compiler/crystal/codegen/primitives.cr:56-57]()

---

## Summary

Method resolution in Crystal integrates several key subsystems:
- `Call#recalculate` triggers resolution when argument types are resolved [src/compiler/crystal/semantic/call.cr:37-113]().
- `lookup_matches` handles argument types, splats, and unions [src/compiler/crystal/semantic/call.cr:114-206]().
- `compare_strictness` determines overload precedence [src/compiler/crystal/semantic/restrictions.cr:69-163]().
- `def_instances` caches concrete instantiations to optimize compilation performance [src/compiler/crystal/program.cr:24-25]().
- `VirtualType` and code generation primitives enable efficient runtime polymorphism [src/compiler/crystal/types.cr:208-210](), [src/compiler/crystal/codegen/primitives.cr:56-57]().

Sources:
[src/compiler/crystal/semantic/call.cr:37-113]()
[src/compiler/crystal/semantic/call.cr:114-206]()
[src/compiler/crystal/semantic/restrictions.cr:61-163]()
[src/compiler/crystal/program.cr:24-25]()
[src/compiler/crystal/types.cr:208-210]()
[src/compiler/crystal/codegen/primitives.cr:56-57]()

---

# Page: Type Restrictions and Overload Resolution

# Type Restrictions and Overload Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/automatic_cast_spec.cr](spec/compiler/codegen/automatic_cast_spec.cr)
- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/codegen/def_spec.cr](spec/compiler/codegen/def_spec.cr)
- [spec/compiler/codegen/no_return_spec.cr](spec/compiler/codegen/no_return_spec.cr)
- [spec/compiler/codegen/while_spec.cr](spec/compiler/codegen/while_spec.cr)
- [spec/compiler/normalize/expressions_spec.cr](spec/compiler/normalize/expressions_spec.cr)
- [spec/compiler/semantic/automatic_cast_spec.cr](spec/compiler/semantic/automatic_cast_spec.cr)
- [spec/compiler/semantic/call_error_spec.cr](spec/compiler/semantic/call_error_spec.cr)
- [spec/compiler/semantic/def_overload_spec.cr](spec/compiler/semantic/def_overload_spec.cr)
- [spec/compiler/semantic/double_splat_spec.cr](spec/compiler/semantic/double_splat_spec.cr)
- [spec/compiler/semantic/if_spec.cr](spec/compiler/semantic/if_spec.cr)
- [spec/compiler/semantic/no_return_spec.cr](spec/compiler/semantic/no_return_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/compiler/semantic/splat_spec.cr](spec/compiler/semantic/splat_spec.cr)
- [spec/compiler/semantic/while_spec.cr](spec/compiler/semantic/while_spec.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/filters.cr](src/compiler/crystal/semantic/filters.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)

</details>



## Purpose and Scope

This page explains the technical details of how Crystal handles **method overload resolution** and **type restriction filtering** during compilation. These operations are key to determining which method implementation is invoked when multiple overloads match a call, and how types are narrowed down by restrictions such as `is_a?` checks.

The primary components covered are:

- The predicate `restriction_of?` which defines the **"more specific than"** relationship among restrictions.
- The method `compare_strictness` that compares two method overloads to determine which is more specific.
- The `restrict` method which filters a type based on a restriction and produces a narrower type.

All these mechanisms are defined and implemented mainly within the `Crystal` module in the file `src/compiler/crystal/semantic/restrictions.cr` [src/compiler/crystal/semantic/restrictions.cr:1-9]().

---

## System Overview

The overload resolution and type restriction mechanism in Crystal work together as follows:

### Overload Resolution Data Flow

```mermaid
---
title: "Overload Resolution Data Flow"
---
graph TB
    CallSite["Call_recalculate"]
    MethodList["Overload_Candidates_DefWithMetadata"]
    RestrictMatch["restrict_filtering"]
    CompareStrictness["compare_strictness"]
    RestrictionOf["restriction_of_comparison"]
    Selection["Selected_Overload"]

    CallSite --> |"Invoke lookup_matches"| MethodList
    MethodList --> |"Filter args and params"| RestrictMatch
    RestrictMatch --> MethodList
    MethodList --> CompareStrictness
    CompareStrictness --> RestrictionOf
    CompareStrictness --> Selection
```

- A call site initiates method lookup and obtains candidate definitions.
- Each candidate's argument restrictions are used to filter argument types via `restrict` [src/compiler/crystal/semantic/restrictions.cr:24-26]().
- Candidates are compared by specificity using `compare_strictness` [src/compiler/crystal/semantic/restrictions.cr:69-72]().
- This comparison internally uses `restriction_of?` to decide if one restriction is more specific than another [src/compiler/crystal/semantic/restrictions.cr:127-128]().
- The result is a method selection or an ambiguity error if no unique candidate is found.

Sources:
[src/compiler/crystal/semantic/restrictions.cr:4-27]()

---

## `restriction_of?` Predicate

### Purpose

The `restriction_of?` method determines if one restriction predicate (`self`) is a subset or "more specific" than another (`other`). It returns `true` if `self` is a stronger restriction that should precede `other` in overload order [src/compiler/crystal/semantic/restrictions.cr:11-16]().

Conceptually:
A restriction **A** `restriction_of?` **B** if all values allowed by **A** are also allowed by **B** — that is, **A** is a narrower filter.

### Implementation Details

`restriction_of?` is primarily used on `ASTNode` subclasses representing type restrictions and on `Type` objects.

- For `ASTNode`, e.g., syntax elements representing types or `_` (underscore) placeholders:
  - For `Underscore`, always returns `true` (least specific) [src/compiler/crystal/semantic/restrictions.cr:30-32]().
  - For generic `ASTNode`, returns `self == other` [src/compiler/crystal/semantic/restrictions.cr:34-36]().
  - For the special `Self` node, it delegates to the `owner`'s `restriction_of?` (the type in context) [src/compiler/crystal/semantic/restrictions.cr:48-50]().

- For `Type` and its descendants (such as `UnionType`), the logic compares type hierarchies and inclusion relationships [src/compiler/crystal/semantic/restrictions.cr:38-40]().

If no proper match is found, it raises a runtime bug indicating incorrect usage [src/compiler/crystal/semantic/restrictions.cr:42-44]().

### High-Level Example

```mermaid
---
title: "Restriction Subsumption Hierarchy"
---
graph LR
    subtype["Int32"] --> supertype["Number"]
    restrictionA["Int32.restriction_of.Number"] --> |"true"| stricterA["Int32 is stricter"]
    restrictionB["Number.restriction_of.Int32"] --> |"false"| stricterB["Number not stricter"]
    restrictionC["Int32.restriction_of.Int32"] --> |"true"| stricterC["Equal restrictions"]
```

Sources:
[src/compiler/crystal/semantic/restrictions.cr:28-59]()

---

## `compare_strictness` Method

### Purpose

`DefWithMetadata#compare_strictness` compares two method definitions (overloads) to decide their relative order of precedence during overload resolution [src/compiler/crystal/semantic/restrictions.cr:61-68]().

- Returns:
  - `-1` if `self` is a stricter def than `other`.
  - `1` if `other` is a stricter def than `self`.
  - `0` if `self` and `other` are equivalent defs.
  - `nil` if neither def is stricter than the other.

### Algorithm Details

- Early rejection if the methods differ in whether they yield [src/compiler/crystal/semantic/restrictions.cr:75]().
- Validates named arguments compatibility [src/compiler/crystal/semantic/restrictions.cr:86-109]().
- Walks through corresponding parameters comparing their restrictions using `restriction_of?` [src/compiler/crystal/semantic/restrictions.cr:115-130]().
- Tracks flags `self_stricter` and `other_stricter` updated as restrictions are compared [src/compiler/crystal/semantic/restrictions.cr:111-112]().
- If ambiguity detected, compares parameter position-specificity, where required parameters are considered stricter than optional, and splats are least strict [src/compiler/crystal/semantic/restrictions.cr:137-162]().
- Respects compatibility for positional and named parameters alongside their restrictions.
- Supports a new overload ordering when the `"preview_overload_order"` compiler flag is enabled [src/compiler/crystal/semantic/restrictions.cr:70-72]().

### High-Level Control Flow

```mermaid
---
title: "compare_strictness Control Flow"
---
graph TD
  Start["compare_strictness"] --> YieldsCheck{"Do yields match?"}
  YieldsCheck --> |"No"| ReturnNil["return nil unordered"]
  YieldsCheck --> |"Yes"| CheckNamed["Check named arguments compatibility"]
  CheckNamed --> RequiredNamedCheck{"Required named param mismatch?"}
  RequiredNamedCheck --> |"Yes"| ReturnNil2["return nil"]
  RequiredNamedCheck --> |"No"| InitFlags["self_stricter = true, other_stricter = true"]
  InitFlags --> ParamLoop["For each corresponding parameter"]
  ParamLoop --> RestrictionCompare{"Restrictions present?"}
  RestrictionCompare --> |"Yes"| UpdateFlags["Use restriction_of to update strictness flags"]
  RestrictionCompare --> |"No"| CheckOneHasRestriction["Check parameter presence"]
  UpdateFlags --> EarlyReturnCheck{"Any flags false?"}
  EarlyReturnCheck --> |"Yes"| ReturnEarly["return result early"]
  EarlyReturnCheck --> |"No"| SpecificityCompare["Compare positional and named param specificity"]
  SpecificityCompare --> ReturnFlags["Return stricter_flag as -1, 0, 1 or nil"]
```

Sources:
[src/compiler/crystal/semantic/restrictions.cr:61-163]()

---

## Parameter Specificity Hierarchy

When overloads have ambiguous restrictions, the compiler falls back on parameter-specificity rules:

### Positional Parameters

1. Required positional parameters (no default value) are most specific.
2. Optional positional parameters (with default) are next.
3. Single splat (`*args`) is least specific.

### Named Parameters

1. Required named parameters (no default) are most specific.
2. Optional named parameters (with default) rank below required.
3. Double splat (`**kwargs`) is the least specific [src/compiler/crystal/semantic/restrictions.cr:155-159]().

Sources:
[src/compiler/crystal/semantic/restrictions.cr:137-162]()

---

## The `restrict` Method

### Purpose

`Type#restrict` narrows a type by applying a restriction type. It computes the intersection between two types, reflecting what type remains possible under the restriction [src/compiler/crystal/semantic/restrictions.cr:24-26]().

Example:
- Restricting `Int32 | String` against `Int32` yields `Int32`.
- Restricting `Axx+` against `Mxx` (module) yields the union of subclasses of `Axx` that include `Mxx`.

### Codegen Interaction

The `restrict` logic at the semantic level informs how the `CodeGenVisitor` handles type filtering and casting. When a type is narrowed (e.g., via `is_a?`), the `CodeGenVisitor` uses `assign` or `upcast`/`downcast` to manage the underlying LLVM representation. For example, `CodeGenVisitor#codegen_primitive_convert` handles type conversions, potentially involving `checked` conversions [src/compiler/crystal/codegen/primitives.cr:24-25]().

Sources:
[src/compiler/crystal/semantic/restrictions.cr:24-27](),
[src/compiler/crystal/codegen/primitives.cr:24-25]()

---

## Type Merging and Intersection

During restriction and overload resolution, the compiler often needs to merge types or find intersections. This is handled by `Program#type_merge` and related methods.

- `Program#type_merge` combines multiple types into a single `Type` (often a `UnionType`).
- `Program#combined_union_of` simplifies unions by finding least common ancestors where appropriate.
- `Type#virtual_root?` determines if a type can serve as the base for a `VirtualType` [src/compiler/crystal/types.cr:224-226]().

Sources:
[src/compiler/crystal/types.cr:224-226]()

---

## Summary Table: Overload Resolution Operators

| Method | Role | Returns |
| :------------------- | :------------------------------------------------------------------------------------------------ | :-------------------------------- |
| `restriction_of?` | Checks if one restriction is more specific than another | `Bool` (`true` = more specific) |
| `compare_strictness` | Compares two method overloads using their parameters' restrictions to decide ordering | `-1`, `0`, `1`, or `nil` |
| `restrict` | Filters a `Type` by a restriction `Type`, returning the intersection or `nil` if no overlap | `Type` or `nil` |

---

## Diagrams Bridging Concepts to Code Entities

### Diagram 1: Natural Language Concept to Code Entities — Restriction Specificity

```mermaid
---
title: "Restriction Specificity to Code Entities"
---
graph LR
    TL["IsRestrictionAMoreSpecificThanB"] --> CodeMethod["ASTNode_restriction_of"]
    CodeMethod --> FileLoc["src/compiler/crystal/semantic/restrictions.cr"]
```

Sources:
[src/compiler/crystal/semantic/restrictions.cr:28-59]()

### Diagram 2: Natural Language Concept to Code Entities — Overload Resolution Process

```mermaid
---
title: "Overload Resolution to Code Entities"
---
graph LR
    NLCall["CallSiteResolvingCorrectMethodOverload"] --> CallCR["Call_recalculate_and_lookup_matches"]
    CallCR --> DefMetadata["DefWithMetadata"]
    DefMetadata --> CompareStrict["DefWithMetadata_compare_strictness"]
    CompareStrict --> RestrictionOf["ASTNode_restriction_of"]
    NLCall --> Matching["Call_lookup_matches_with_restrict"]
    Matching --> FileLocations["src_compiler_crystal_semantic_restrictions_cr"]
```

Sources:
[src/compiler/crystal/semantic/call.cr:36-112](),
[src/compiler/crystal/semantic/restrictions.cr:61-163]()

---

# Page: Type Declaration and Inference

# Type Declaration and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/c_enum_spec.cr](spec/compiler/codegen/c_enum_spec.cr)
- [spec/compiler/codegen/enum_spec.cr](spec/compiler/codegen/enum_spec.cr)
- [spec/compiler/semantic/annotation_spec.cr](spec/compiler/semantic/annotation_spec.cr)
- [spec/compiler/semantic/case_spec.cr](spec/compiler/semantic/case_spec.cr)
- [spec/compiler/semantic/const_spec.cr](spec/compiler/semantic/const_spec.cr)
- [spec/compiler/semantic/enum_spec.cr](spec/compiler/semantic/enum_spec.cr)
- [spec/compiler/semantic/instance_var_spec.cr](spec/compiler/semantic/instance_var_spec.cr)
- [spec/compiler/semantic/new_spec.cr](spec/compiler/semantic/new_spec.cr)
- [spec/compiler/semantic/nilable_instance_var_spec.cr](spec/compiler/semantic/nilable_instance_var_spec.cr)
- [spec/compiler/semantic/static_array_spec.cr](spec/compiler/semantic/static_array_spec.cr)
- [src/compiler/crystal/semantic/class_vars_initializer_visitor.cr](src/compiler/crystal/semantic/class_vars_initializer_visitor.cr)
- [src/compiler/crystal/semantic/exhaustiveness_checker.cr](src/compiler/crystal/semantic/exhaustiveness_checker.cr)
- [src/compiler/crystal/semantic/instance_vars_initializer_visitor.cr](src/compiler/crystal/semantic/instance_vars_initializer_visitor.cr)
- [src/compiler/crystal/semantic/math_interpreter.cr](src/compiler/crystal/semantic/math_interpreter.cr)
- [src/compiler/crystal/semantic/type_declaration_processor.cr](src/compiler/crystal/semantic/type_declaration_processor.cr)
- [src/compiler/crystal/semantic/type_declaration_visitor.cr](src/compiler/crystal/semantic/type_declaration_visitor.cr)
- [src/compiler/crystal/semantic/type_guess_visitor.cr](src/compiler/crystal/semantic/type_guess_visitor.cr)
- [src/compiler/crystal/semantic/type_lookup.cr](src/compiler/crystal/semantic/type_lookup.cr)

</details>



## Overview

This document describes the type declaration and inference system in the Crystal compiler, which determines the types of instance variables, class variables, and global variables during semantic analysis. This system operates before the main type checking phase and combines explicit type declarations (e.g., `@x : Int32`) with implicit types inferred from assignments (e.g., `@x = 1`).

The primary goal of this phase is to establish the "shape" of types—what variables they contain and what their types are—so that `MainVisitor` can subsequently verify method bodies and expressions against these established types.

**Sources:** `[src/compiler/crystal/semantic/type_declaration_processor.cr:1-12]()`

## Type Declaration Processing Pipeline

The type declaration and inference system processes code in multiple phases, coordinated by `TypeDeclarationProcessor` `[src/compiler/crystal/semantic/type_declaration_processor.cr:12]()`, which orchestrates specialized visitors to gather and merge type information.

### Processing Flow

```mermaid
graph TD
    Input["Parsed AST"]
    TDP["Crystal::TypeDeclarationProcessor"]
    
    subgraph Phase1["Phase 1: Explicit Declarations"]
        TDV["Crystal::TypeDeclarationVisitor"]
        ExplicitIVars["@explicit_instance_vars<br/>Hash(Type, Hash(TypeDeclarationWithLocation))"]
        ExplicitCVars["class_vars<br/>Hash(ClassVarContainer, Hash(TypeDeclarationWithLocation))"]
    end
    
    subgraph Phase2["Phase 2: Type Inference"]
        TGV["Crystal::TypeGuessVisitor"]
        GuessedIVars["@guessed_instance_vars<br/>Hash(Type, Hash(InstanceVarTypeInfo))"]
        InitInfo["@initialize_infos<br/>Hash(Type, Array(InitializeInfo))"]
        GuessedCVars["class_vars<br/>Hash(ClassVarContainer, Hash(TypeInfo))"]
    end
    
    subgraph Phase3["Phase 3: Initializer Analysis"]
        IVIV["Crystal::InstanceVarsInitializerVisitor"]
        CVIV["Crystal::ClassVarsInitializerVisitor"]
    end

    subgraph Phase4["Phase 4: Type Merging"]
        Process["process_instance_vars_declarations"]
        NonNilable["compute_non_nilable_instance_vars"]
        Declare["declare_meta_type_var"]
    end
    
    Output["Typed AST with MetaTypeVars"]
    
    Input --> TDP
    TDP --> TDV
    TDV --> ExplicitIVars
    TDV --> ExplicitCVars
    
    TDP --> TGV
    TGV --> GuessedIVars
    TGV --> InitInfo
    TGV --> GuessedCVars
    
    TDP --> IVIV
    TDP --> CVIV

    ExplicitIVars --> Process
    GuessedIVars --> Process
    InitInfo --> NonNilable
    
    Process --> Declare
    NonNilable --> Declare
    ExplicitCVars --> Declare
    GuessedCVars --> Declare
    
    Declare --> Output
```

This diagram shows how `TypeDeclarationProcessor` `[src/compiler/crystal/semantic/type_declaration_processor.cr:12]()` first collects explicit type declarations using `TypeDeclarationVisitor` `[src/compiler/crystal/semantic/type_declaration_visitor.cr:24]()`, then infers types from assignments with `TypeGuessVisitor` `[src/compiler/crystal/semantic/type_guess_visitor.cr:6]()`. Next, it analyzes instance and class variable initializers, and finally merges and declares the final meta type variables used in the typed AST.

**Sources:** `[src/compiler/crystal/semantic/type_declaration_processor.cr:131-169]()`, `[src/compiler/crystal/semantic/type_declaration_visitor.cr:24-42]`, `[src/compiler/crystal/semantic/type_guess_visitor.cr:47-52]()`

### TypeDeclarationProcessor Data Structures

`TypeDeclarationProcessor` `[src/compiler/crystal/semantic/type_declaration_processor.cr:12]()` maintains several key data structures to coordinate the type declaration process `[src/compiler/crystal/semantic/type_declaration_processor.cr:79-129]()`.

| Data Structure | Type | Purpose |
|---|---|---|
| `@explicit_instance_vars` | `Hash(Type, Hash(String, TypeDeclarationWithLocation))` | Stores explicit type declarations like `@x : Int32` `[src/compiler/crystal/semantic/type_declaration_processor.cr:93]()` |
| `@guessed_instance_vars` | `Hash(Type, Hash(String, InstanceVarTypeInfo))` | Stores inferred types from assignments `[src/compiler/crystal/semantic/type_declaration_processor.cr:96]()` |
| `@initialize_infos` | `Hash(Type, Array(InitializeInfo))` | Tracks which instance vars are assigned in each `initialize` method `[src/compiler/crystal/semantic/type_declaration_processor.cr:99]()` |
| `@instance_vars_outside` | `Hash(Type, Array(String))` | Instance vars initialized at class level (outside methods) `[src/compiler/crystal/semantic/type_declaration_processor.cr:102]()` |
| `@non_nilable_instance_vars` | `Hash(Type, Array(String))` | Instance vars guaranteed to be initialized in all constructors `[src/compiler/crystal/semantic/type_declaration_processor.cr:106]()` |
| `@errors` | `Hash(Type, Hash(String, Error))` | Tracks invalid types (like `Class`, `Reference`) used in declarations `[src/compiler/crystal/semantic/type_declaration_processor.cr:116]()` |

The processor ensures that explicit declarations override inferred types, and performs necessary checks and validations related to variable types and nilability.

**Sources:** `[src/compiler/crystal/semantic/type_declaration_processor.cr:79-129]()`

## Explicit Type Declarations

### TypeDeclarationVisitor

`TypeDeclarationVisitor` `[src/compiler/crystal/semantic/type_declaration_visitor.cr:24]()` performs the initial pass to gather explicit type declarations for variables and other type-related nodes `[src/compiler/crystal/semantic/type_declaration_visitor.cr:24-42]()`.

It handles:
- **Instance variables**: Parses explicit variable declarations of the form `@x : Int32` `[src/compiler/crystal/semantic/type_declaration_visitor.cr:169-170]()`.
- **Class variables**: Parses `@@x : String` declarations `[src/compiler/crystal/semantic/type_declaration_visitor.cr:171-172]()`.
- **C struct/union fields**: In `lib` definitions, it processes field declarations via `declare_c_struct_or_union_field` `[src/compiler/crystal/semantic/type_declaration_visitor.cr:194-215]()`.
- **Function declarations**: Records `FunDef` nodes, resolving argument and return types to `External` objects `[src/compiler/crystal/semantic/type_declaration_visitor.cr:127-163]()`.
- **Type aliases**: Processes `Alias` nodes by calling `process_value` on the resolved type `[src/compiler/crystal/semantic/type_declaration_visitor.cr:43-46]()`.

**Sources:** `[src/compiler/crystal/semantic/type_declaration_visitor.cr:24-42]`, `[src/compiler/crystal/semantic/type_declaration_visitor.cr:165-181]()`

### TypeDeclarationWithLocation

Explicit declarations are stored as `TypeDeclarationWithLocation` `[src/compiler/crystal/semantic/type_declaration_processor.cr:13]()` records, capturing:

| Field | Type | Purpose |
|---|---|---|
| `type` | `Type` | The declared type of the variable `[src/compiler/crystal/semantic/type_declaration_processor.cr:14]()` |
| `location` | `Location` | Source code location of the declaration `[src/compiler/crystal/semantic/type_declaration_processor.cr:15]()` |
| `uninitialized` | `Bool` | Whether the variable is declared as `uninitialized` `[src/compiler/crystal/semantic/type_declaration_processor.cr:16]()` |
| `annotations` | `Array({AnnotationType, Annotation})?` | Optional annotations attached to the variable `[src/compiler/crystal/semantic/type_declaration_processor.cr:17]()` |

**Sources:** `[src/compiler/crystal/semantic/type_declaration_processor.cr:13-17]()`

## Type Inference from Assignments

### TypeGuessVisitor

`TypeGuessVisitor` `[src/compiler/crystal/semantic/type_guess_visitor.cr:6]()` infers variable types from assignments where explicit declarations are absent `[src/compiler/crystal/semantic/type_guess_visitor.cr:4-15]()`. It scans assignments to `InstanceVar`, `ClassVar`, and `Path` (for globals/constants).

Key features include:
- **Assignment Processing**: Uses `process_assign` to deduce types from the right-hand side of assignments `[src/compiler/crystal/semantic/type_guess_visitor.cr:204-216]()`.
- **Lib FFI Inference**: Handles `out @x` in library calls to infer the type of `@x` from the C function signature `[src/compiler/crystal/semantic/type_guess_visitor.cr:154-202]()`.
- **Initialize Tracking**: Records which instance variables are assigned in `initialize` methods to aid nilability analysis `[src/compiler/crystal/semantic/type_guess_visitor.cr:101]()`.

**Sources:** `[src/compiler/crystal/semantic/type_guess_visitor.cr:6-52]()`

## Initializer Pass and Method Expansion

Instance and class variable initializers run when instances are created or classes are initialized. They are processed via specialized visitors:
- **`InstanceVarsInitializerVisitor`**: Analyzes instance variable initializers (`@x = 1`) prior to main code analysis `[src/compiler/crystal/semantic/instance_vars_initializer_visitor.cr:3-28]()`.
- **`ClassVarsInitializerVisitor`**: Gathers class variable initializers (`@@x = 1`) and resolves them in topological order of simplicity `[src/compiler/crystal/semantic/class_vars_initializer_visitor.cr:14-38]()`.

**Sources:** `[src/compiler/crystal/semantic/instance_vars_initializer_visitor.cr:3-28]`, `[src/compiler/crystal/semantic/class_vars_initializer_visitor.cr:14-38]()`

## Type Lookup and Resolution

Type paths used in declarations are resolved via `TypeLookup` `[src/compiler/crystal/semantic/type_lookup.cr:64]()`.

### Supported Type Grammar Nodes

| AST Node | Purpose |
|---|---|
| `Path` | Lookup by name (e.g., `Foo::Bar`) `[src/compiler/crystal/semantic/type_lookup.cr:82]()` |
| `Union` | Constructs union types (e.g., `Int32 \| String`) `[src/compiler/crystal/semantic/type_lookup.cr:147]()` |
| `Metaclass` | Creates metaclass types (e.g., `Int32.class`) `[src/compiler/crystal/semantic/type_lookup.cr:162]()` |
| `Generic` | Instantiates generics (e.g., `Array(Int32)`) `[src/compiler/crystal/semantic/type_lookup.cr:170]()` |
| `ProcNotation` | Constructs function types (e.g., `Int32 -> String`) `[src/compiler/crystal/semantic/type_lookup.cr:310]()` |

**Sources:** `[src/compiler/crystal/semantic/type_lookup.cr:7-16]`, `[src/compiler/crystal/semantic/type_lookup.cr:44-51]()`

## Enums and Exhaustiveness Checking

Crystal supports `enum` types, which are integral types with named constants `[spec/compiler/semantic/enum_spec.cr:4-10]()`. Enums can be declared with or without explicit values, and can also be marked with the `@[Flags]` annotation for bitmask-like behavior `[spec/compiler/semantic/enum_spec.cr:161-165]()`.

- **Enum Members**: Each member of an enum is a constant of the enum's type. If no explicit value is given, values are assigned sequentially starting from 0 (or 1 for `@[Flags]` enums, with `None = 0` and `All` being automatically defined) `[spec/compiler/semantic/enum_spec.cr:159-181]()`.
- **Reopening Enums**: Enums can be reopened to add methods, but not new members `[spec/compiler/semantic/enum_spec.cr:117-157]()`.
- **Class Variables in Enums**: Enums can declare class variables (`@@class_var`) `[spec/compiler/semantic/enum_spec.cr:279-293]()`.

### Exhaustiveness Checking

`ExhaustivenessChecker` `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:1]()` ensures that `case` expressions cover all possible values of a given type, preventing runtime errors for unhandled cases `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:5-13]()`. This is particularly useful for `Bool` and `Enum` types.

### Exhaustiveness Verification Flow

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        CaseExpr["Case Expression with Condition"]
        WhenPatterns["When Patterns (Types or Members)"]
        CompileError["Exhaustiveness Error Message"]
    end

    subgraph CodeEntity["Code Entity Space"]
        CaseNode["Crystal::Case"]
        ExChecker["Crystal::ExhaustivenessChecker"]
        CondType["Condition Type (EnumType/BoolType/UnionType)"]
        TargetList["List of Targets (TypeTarget/EnumTarget/BoolTarget)"]
    end

    CaseExpr --> CaseNode
    WhenPatterns --> ExChecker
    CaseNode --> ExChecker
    ExChecker --> CondType
    CondType --> TargetList
    TargetList --> CompileError
```

- **`check_single_exp`**: Handles `case` statements with a single condition. It expands union types into their constituent types and computes `Target` objects (`BoolTarget`, `EnumTarget`, `TypeTarget`) to track coverage `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:15-96]()`.
- **`check_tuple_exp`**: Handles `case` statements with tuple conditions, recursively checking exhaustiveness for each element of the tuple `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:98-165]()`.
- **`expand_types`**: Utility method to flatten union types into a list of individual types `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:184-190]()`.
- **Flags Enums**: For `@[Flags]` enums, the checker notes that exhaustiveness cannot be proved by matching against individual enum members due to their bitmask nature `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:167-172]()`.

**Sources:** `[src/compiler/crystal/semantic/exhaustiveness_checker.cr:1-96]`, `[spec/compiler/semantic/case_spec.cr:13-25]`, `[spec/compiler/semantic/enum_spec.cr:4-10]()`

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)

</details>



## Purpose and Scope

The Runtime System provides the foundational execution environment for Crystal programs, orchestrating program lifecycle, cooperative concurrency, memory management, and asynchronous I/O. This document provides a high-level overview of the runtime architecture and its major subsystems.

For deep technical details, consult the following child pages:
- [Program Initialization and Kernel](#4.1) — Details on `kernel.cr`, standard stream setup, global functions, exception handling, and call stack unwinding.
- [Fiber-based Concurrency](#4.2) — In-depth exploration of the `Fiber` class, `Crystal::Scheduler`, cooperative scheduling, and multi-threading models.
- [Garbage Collection](#4.3) — Documentation of the `GC` module, Boehm GC integration (`src/gc/boehm.cr`), stack scanning, and finalizers.
- [Event Loop and Asynchronous I/O](#4.4) — Explanation of non-blocking I/O integration via `Crystal::EventLoop` across event backends.
- [Platform Abstraction and C Bindings](#4.5) — Overview of `Crystal::System` platform abstraction and target-specific C library bindings (`src/lib_c`).

---

## Runtime Architecture Overview

The runtime system coordinates execution across distinct architectural layers, bridging high-level Crystal abstractions with operating system primitives and C libraries.

```mermaid
graph TD
    subgraph "Initialization [src/kernel.cr]"
        kernel["kernel.cr"]
        stdio["STDIN, STDOUT, STDERR"]
    end

    subgraph "Concurrency [src/fiber.cr]"
        fiber["Fiber"]
        scheduler["Crystal::Scheduler"]
        thread["Thread [src/crystal/system/thread.cr]"]
    end

    subgraph "Memory Management [src/gc.cr]"
        gc_mod["GC"]
        libgc["LibGC [src/gc/boehm.cr]"]
    end

    subgraph "I/O & Platform [src/crystal/system/]"
        eventloop["Crystal::EventLoop"]
        system["Crystal::System"]
    end

    kernel --> stdio
    stdio --> fiber
    scheduler --> fiber
    thread --> scheduler
    fiber --> eventloop
    gc_mod --> libgc
    system --> thread
```
Sources: [src/kernel.cr:1-123](), [src/fiber.cr:13-47](), [src/crystal/scheduler.cr:22-38](), [src/gc/boehm.cr:51-129](), [src/crystal/system/thread.cr:62-86]()

---

## Subsystem Overview

### Program Initialization and Kernel
The runtime bootstraps environment variables, command-line arguments (`ARGV`, `PROGRAM_NAME`), and standard I/O descriptors (`STDIN`, `STDOUT`, `STDERR`) inside `src/kernel.cr` [src/kernel.cr:7-81](). Standard streams are configured with non-blocking properties or platform-specific buffering rules to facilitate cooperative concurrency. 

For details, see [Program Initialization and Kernel](#4.1).

Sources: [src/kernel.cr:7-123]()

### Fiber-based Concurrency
Crystal implements lightweight cooperative multitasking using the `Fiber` class [src/fiber.cr:13-47]() and `Crystal::Scheduler` [src/crystal/scheduler.cr:22-38](). Fibers multiplex over OS threads managed by the `Thread` class [src/crystal/system/thread.cr:62-86](). Concurrency primitives coordinate asynchronous execution blocks without incurring operating system thread overhead [src/fiber.cr:13-24]().

For details, see [Fiber-based Concurrency](#4.2).

Sources: [src/fiber.cr:13-47](), [src/crystal/scheduler.cr:22-38](), [src/crystal/system/thread.cr:62-86]()

### Garbage Collection
Automatic memory management is handled through the `GC` module [src/gc.cr:51-78](), which integrates by default with the Boehm-Demers-Weiser garbage collector (`LibGC`) [src/gc/boehm.cr:51-129](). The subsystem provides allocation primitives such as `GC.malloc` and `GC.malloc_atomic` [src/gc.cr:146-168](), alongside runtime hooks for stack scanning and finalizer invocation.

For details, see [Garbage Collection](#4.3).

Sources: [src/gc.cr:51-174](), [src/gc/boehm.cr:51-129]()

### Event Loop and Asynchronous I/O
The runtime coordinates I/O readiness via `Crystal::EventLoop`, which integrates directly with the scheduler [src/crystal/scheduler.cr:23-38](). When a fiber performs an I/O operation that cannot be completed immediately, it suspends execution and yields to the scheduler, allowing other runnable fibers to execute until the event loop signals readiness [src/fiber.cr:27-46]().

For details, see [Event Loop and Asynchronous I/O](#4.4).

Sources: [src/crystal/scheduler.cr:22-38](), [src/fiber.cr:27-46]()

### Platform Abstraction and C Bindings
Operating system discrepancies are hidden behind the `Crystal::System` abstraction layer and target-specific `src/lib_c` bindings. This enables uniform interaction with system threads, synchronization primitives, and low-level system calls across Unix, Windows, and WASI targets.

For details, see [Platform Abstraction and C Bindings](#4.5).

Sources: [src/crystal/system/thread.cr:51-59]()

---

## Initialization Sequence

```mermaid
graph TD
    start([Program Start]) --> gc_init["GC.init"]
    gc_init --> thread_init["Thread.init"]
    thread_init --> fiber_init["Fiber.init"]
    fiber_init --> user_main["LibCrystalMain.__crystal_main"]
    user_main --> exit_proc["At Exit Handlers & Shutdown"]
    exit_proc --> stop([Program End])
```
Sources: [src/crystal/main.cr:38-75](), [src/crystal/main.cr:128-130]()

---

## Summary

The Crystal Runtime System establishes a lightweight, high-performance execution model built on cooperative fibers, non-blocking I/O event loops, and conservative garbage collection. 

For comprehensive coverage of each component, consult the child pages:
- [Program Initialization and Kernel](#4.1)
- [Fiber-based Concurrency](#4.2)
- [Garbage Collection](#4.3)
- [Event Loop and Asynchronous I/O](#4.4)
- [Platform Abstraction and C Bindings](#4.5)

---
Sources: [src/kernel.cr:1-123](), [src/fiber.cr:13-47](), [src/crystal/scheduler.cr:22-38](), [src/gc/boehm.cr:51-129](), [src/crystal/system/thread.cr:62-86](), [src/gc.cr:51-174](), [src/crystal/main.cr:38-75]()

---

# Page: Program Initialization and Kernel

# Program Initialization and Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/all_spec.cr](spec/all_spec.cr)
- [spec/manual/dwarf_spec.cr](spec/manual/dwarf_spec.cr)
- [spec/primitives_spec.cr](spec/primitives_spec.cr)
- [spec/std/crystal/system_spec.cr](spec/std/crystal/system_spec.cr)
- [spec/std/data/collect_within_ensure](spec/std/data/collect_within_ensure)
- [spec/std/exception/call_stack_spec.cr](spec/std/exception/call_stack_spec.cr)
- [spec/std/exception_spec.cr](spec/std/exception_spec.cr)
- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [spec/std/kernel_spec.cr](spec/std/kernel_spec.cr)
- [spec/std/pointer/appender_spec.cr](spec/std/pointer/appender_spec.cr)
- [spec/std/signal_spec.cr](spec/std/signal_spec.cr)
- [spec/std_spec.cr](spec/std_spec.cr)
- [spec/support/mt_abort_timeout.cr](spec/support/mt_abort_timeout.cr)
- [spec/support/process-utils-exe.cr](spec/support/process-utils-exe.cr)
- [src/compiler/crystal/loader/mingw.cr](src/compiler/crystal/loader/mingw.cr)
- [src/crystal/dwarf.cr](src/crystal/dwarf.cr)
- [src/crystal/dwarf/abbrev.cr](src/crystal/dwarf/abbrev.cr)
- [src/crystal/dwarf/addr.cr](src/crystal/dwarf/addr.cr)
- [src/crystal/dwarf/backtraces.cr](src/crystal/dwarf/backtraces.cr)
- [src/crystal/dwarf/info.cr](src/crystal/dwarf/info.cr)
- [src/crystal/dwarf/str_offsets.cr](src/crystal/dwarf/str_offsets.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/main.cr](src/crystal/main.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/print_error.cr](src/crystal/system/print_error.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/elf.cr](src/crystal/system/unix/elf.cr)
- [src/crystal/system/unix/mach_o.cr](src/crystal/system/unix/mach_o.cr)
- [src/crystal/system/unix/main.cr](src/crystal/system/unix/main.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/unix/signal.cr](src/crystal/system/unix/signal.cr)
- [src/crystal/system/wasi/lib_wasi.cr](src/crystal/system/wasi/lib_wasi.cr)
- [src/crystal/system/wasi/main.cr](src/crystal/system/wasi/main.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/pe.cr](src/crystal/system/win32/pe.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/crystal/system/win32/wmain.cr](src/crystal/system/win32/wmain.cr)
- [src/crystal/tracing.cr](src/crystal/tracing.cr)
- [src/docs_main.cr](src/docs_main.cr)
- [src/empty.cr](src/empty.cr)
- [src/exception.cr](src/exception.cr)
- [src/exception/call_stack.cr](src/exception/call_stack.cr)
- [src/exception/call_stack/dwarf.cr](src/exception/call_stack/dwarf.cr)
- [src/exception/call_stack/elf.cr](src/exception/call_stack/elf.cr)
- [src/exception/call_stack/libunwind.cr](src/exception/call_stack/libunwind.cr)
- [src/exception/call_stack/mach_o.cr](src/exception/call_stack/mach_o.cr)
- [src/exception/call_stack/pe.cr](src/exception/call_stack/pe.cr)
- [src/exception/call_stack/stackwalk.cr](src/exception/call_stack/stackwalk.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/fiber/execution_context/thread_pool.cr](src/fiber/execution_context/thread_pool.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c.cr](src/lib_c.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)
- [src/prelude.cr](src/prelude.cr)
- [src/raise.cr](src/raise.cr)
- [src/signal.cr](src/signal.cr)

</details>



## Purpose and Scope

This document explains the implementation of Crystal's kernel layer (`src/kernel.cr`), the fundamental startup module establishing the program environment including standard input/output streams, command-line arguments, global convenience functions, and program exit management. It details how the kernel interfaces with the runtime environment setup in `src/crystal/main.cr`, including interaction with the garbage collector (`src/gc/boehm.cr`, `src/gc/none.cr`), fiber scheduler (`src/crystal/scheduler.cr`), exceptions (`src/exception.cr`), call stack unwinding (`src/raise.cr`), and `at_exit` handlers.

This page focuses exclusively on the kernel and initialization sequence; concurrency primitives and garbage collector internals are covered separately in [Fiber-based Concurrency (4.2)]() and [Garbage Collection (4.3)]().

Sources: [src/kernel.cr:1-124](), [src/crystal/main.cr:1-199](), [src/crystal/scheduler.cr:205-227](), [src/gc/boehm.cr:1-120](), [src/gc/none.cr:1-20]()

---

## Overview

The Crystal kernel is responsible for:

- Instantiating and configuring the standard I/O streams (`STDIN`, `STDOUT`, `STDERR`) [src/kernel.cr:7-69]().
- Providing global variables for the program execution name (`PROGRAM_NAME`) and arguments (`ARGV`) [src/kernel.cr:71-81]().
- Offering stream helpers like `ARGF` [src/kernel.cr:83-123]() and global I/O convenience functions (`print`, `printf`, `gets`, `read_line`, `loop`) [src/kernel.cr:132-178]().
- Coordinating program startup, runtime bootstrapping, and resource initialization [src/crystal/main.cr:79-104]().
- Managing `at_exit` handlers and unhandled exception reporting upon program termination [src/crystal/main.cr:107-119]().

The initialization sequence begins at the platform-native entry point (`main` or `wmain`) and delegates to `Crystal.main` in `src/crystal/main.cr`, which configures the garbage collector, threads, fibers, and the execution scheduler before invoking user code [src/crystal/main.cr:79-174]().

### Key Artifacts and Files

| Concept | Code Entity / File |
| :--- | :--- |
| Standard IO Streams | `STDIN`, `STDOUT`, `STDERR` in `src/kernel.cr:7-69` |
| Program Arguments | `PROGRAM_NAME`, `ARGV`, `ARGF` in `src/kernel.cr:71-123` |
| Kernel Global Functions | `loop`, `gets`, `read_line`, `print`, `printf` in `src/kernel.cr:132-178` |
| Runtime Bootstrapping | `Crystal.main`, `Crystal.init_runtime` in `src/crystal/main.cr:79-104` |
| Scheduler & Thread Init | `Crystal::Scheduler.init` in `src/crystal/scheduler.cr:205-227`, `Thread.init` |
| Garbage Collector Init | `GC.init` in `src/gc/boehm.cr:89`, `src/gc/none.cr:8-11` |
| Exception System | `Exception` and subclasses in `src/exception.cr:1-170` |
| Call Stack Unwinding | `__crystal_personality` and `LEBReader` in `src/raise.cr:1-214` |

Sources: [src/kernel.cr:1-178](), [src/crystal/main.cr:1-174](), [src/crystal/scheduler.cr:205-227](), [src/gc/boehm.cr:89](), [src/gc/none.cr:8-11](), [src/exception.cr:1-170](), [src/raise.cr:1-214]()

---

## Standard I/O Streams

Crystal provides three standard file descriptors wrapped as constant `IO::FileDescriptor` handlers to ensure performant and safe stream access.

### Definitions in Kernel

- `STDIN`: Reads input from file descriptor `0`. On Unix systems, if the descriptor is a TTY, the runtime duplicates it so `STDIN.fd` may not be `0` [src/kernel.cr:7-17](). This duplication enables non-blocking reads for concurrency without modifying the inherited parent process file descriptor states [src/kernel.cr:11-14](). On Windows, `STDIN` is always blocking [src/kernel.cr:16]().
- `STDOUT`: Writes data to file descriptor `1` [src/kernel.cr:19-43](). If it is a TTY device, `sync` is set to `true` for immediate output visibility [src/kernel.cr:23-26](). If piped to a file, `sync` is `false` but `flush_on_newline` is `true` to facilitate line-by-line tracing (such as `tail -f`) [src/kernel.cr:27-31](). On Unix, TTY handles are duplicated to permit non-blocking concurrent writes [src/kernel.cr:35-40]().
- `STDERR`: Writes diagnostics and errors to file descriptor `2` [src/kernel.cr:45-69](). Configured identically to `STDOUT` regarding `sync` and `flush_on_newline` [src/kernel.cr:49-59]().

To prevent race conditions where closed descriptors (0, 1, or 2) are inadvertently recycled by libraries like BDW GC (e.g. opening `/dev/null`), `Crystal.init_stdio_closed` checks and caches closed file descriptor states at very early startup on POSIX platforms [src/crystal/main.cr:7-50]().

### Standard IO Code-to-System Mapping

```mermaid
graph TD
    subgraph "Standard_IO_Initialization [src/kernel.cr]"
        FD0["FileDescriptor_0(stdin)"]
        FD1["FileDescriptor_1(stdout)"]
        FD2["FileDescriptor_2(stderr)"]
        STDIN["STDIN : IO::FileDescriptor"]
        STDOUT["STDOUT : IO::FileDescriptor"]
        STDERR["STDERR : IO::FileDescriptor"]

        FD0 -->|from_stdio(0)| STDIN
        FD1 -->|from_stdio(1)| STDOUT
        FD2 -->|from_stdio(2)| STDERR
    end

    subgraph "Output_Configuration [src/kernel.cr]"
        TTY_CHECK["TTY Detection via fcntl"]
        SYNC_SET["sync = true if TTY"]
        FLUSH_LINE["flush_on_newline = true if piped"]

        TTY_CHECK --> SYNC_SET
        TTY_CHECK --> FLUSH_LINE
    end

    STDOUT --> TTY_CHECK
    STDERR --> TTY_CHECK
```

Sources: [src/kernel.cr:7-69](), [src/crystal/main.cr:7-50]()

---

## Command-Line Arguments and Program Name

The kernel exposes process invocation parameters:

- `PROGRAM_NAME`: Extracted via `String.new(ARGV_UNSAFE.value)`, representing the invocation name or path (`argv[0]`) [src/kernel.cr:71-78]().
- `ARGV`: An array of `String` objects populated from `ARGC_UNSAFE` excluding the executable path: `Array.new(ARGC_UNSAFE - 1) { |i| String.new(ARGV_UNSAFE[1 + i]) }` [src/kernel.cr:80-81]().
- `ARGF`: An `IO::ARGF` instance wrapping `ARGV` and `STDIN`, enabling transparent sequential reading across multiple files passed on the command line [src/kernel.cr:83-123](). As files are fully consumed, they are automatically popped from `ARGV` [src/kernel.cr:111-112]().

Sources: [src/kernel.cr:71-123]()

---

## Program Initialization Sequence

Crystal programs launch through a platform-native entry point (`main` or `wmain`), which immediately transfers control to `Crystal.main` [src/crystal/main.cr:157-199]().

### Flow from Native Main to User Code

```mermaid
flowchart TD
    NativeMain["fun main(argc : Int32, argv : UInt8**) [src/crystal/main.cr:185]"]
    NativeMain --> CrystalMain["Crystal.main(argc, argv) [src/crystal/main.cr:157]"]
    CrystalMain --> StdioClosed["Crystal.init_stdio_closed [src/crystal/main.cr:80]"]
    StdioClosed --> GcInit["GC.init [src/crystal/main.cr:82]"]
    GcInit --> InitRuntime["Crystal.init_runtime [src/crystal/main.cr:98]"]
    InitRuntime --> ThreadInit["Thread.init [src/crystal/main.cr:101]"]
    InitRuntime --> FiberInit["Fiber.init [src/crystal/main.cr:102]"]
    InitRuntime --> OnceInit["Crystal::Once.init [src/crystal/main.cr:103]"]
    OnceInit --> MainUserCode["Crystal.main_user_code(argc, argv) [src/crystal/main.cr:172]"]
    MainUserCode --> LibMain["LibCrystalMain.__crystal_main(argc, argv) [src/crystal/main.cr:173]"]
```

- `Crystal.main`: Orchestrates standard stream preservation, tracing, GC initialization, runtime thread/fiber setup, execution of user code within a rescue guard, and graceful exit handling [src/crystal/main.cr:79-95]().
- `Crystal.init_runtime`: Explicitly initializes class variables for `Thread`, `Fiber`, and `Crystal::Once` before any concurrent primitives are used [src/crystal/main.cr:98-104]().
- `LibCrystalMain.__crystal_main`: Invokes the compiler-generated main method containing top-level user instructions [src/crystal/main.cr:1-4](), [src/crystal/main.cr:173]().

Sources: [src/crystal/main.cr:1-199](), [src/crystal/scheduler.cr:205-227]()

---

## Garbage Collector Initialization

Garbage collection is initialized during the startup sequence before any object allocations occur [src/crystal/main.cr:82](), [src/crystal/main.cr:154-156]().

### Boehm GC (`gc/boehm.cr`)

- `LibGC.init` initializes the Boehm garbage collector runtime [src/gc/boehm.cr:89]().
- Configures fork safety handlers via `GC_set_handle_fork(1)` [src/gc/boehm.cr:100]() and registers callback hooks for thread lifecycle events [src/gc/boehm.cr:150-157]().

### No-Op GC (`gc/none.cr`)

- `GC.init` invokes `Crystal::System::Thread.init_suspend_resume` [src/gc/none.cr:8-11]().
- Allocation routines (`GC.malloc`, `GC.malloc_atomic`) directly invoke system malloc/HeapAlloc and zero-initialize memory [src/gc/none.cr:13-43]().

Sources: [src/gc/boehm.cr:89-157](), [src/gc/none.cr:1-43]()

---

## Program Exit and at_exit Handlers

Program termination—whether resulting from normal completion, an explicit `exit` call, or an unhandled exception—is managed by `Crystal.exit` [src/crystal/main.cr:107-119]().

### Exit Sequence

1. `Crystal::AtExitHandlers.run(status, exception)` executes all registered exit blocks in reverse order (LIFO) [src/crystal/main.cr:108]().
2. If an unhandled exception is present, it is formatted and printed to `STDERR` along with its full backtrace [src/crystal/main.cr:110-113]().
3. `STDOUT` and `STDERR` are flushed safely, ignoring any broken pipe or closed stream errors [src/crystal/main.cr:115-116]().
4. The final integer status code is returned to the operating system [src/crystal/main.cr:118]().

Sources: [src/crystal/main.cr:107-119](), [spec/std/kernel_spec.cr:68-219]()

---

## Exception Handling and Call Stack Unwinding

Crystal exceptions (`Exception`) encapsulate error messages, chained causes, and captured call stacks (`CallStack`) [src/exception.cr:14-23]().

### Core Exception Hierarchy

- `IndexError`, `ArgumentError`, `TypeCastError`, `KeyError`, `DivisionByZeroError`, `OverflowError`, `NotImplementedError`, `NilAssertionError`, and `RuntimeError` provide specific error semantics [src/exception.cr:78-170]().

### Call Stack Unwinding

When an exception is raised, unwinding occurs through platform-specific Personality Routines:

- **ELF / DWARF (Unix)**: `__crystal_personality` acts as the language-specific personality routine for `libunwind`, inspecting landing pads via `LEBReader` and exception headers (`src/raise.cr:187-203`).
- **Windows (MSVC / MinGW)**: Uses `_CxxThrowException` or `__crystal_personality_imp` [src/raise.cr:101-103](), [src/raise.cr:187]().
- **ARM EHABI**: Unwinds single stack frames iteratively via specialized unwinding routines [src/raise.cr:118-163]().

```mermaid
graph TD
    Raise["Raise Exception"] --> Personality{Platform Personality Routine}
    Personality -->|Unix libunwind| UnwindELF["__crystal_personality [src/raise.cr:187]"]
    Personality -->|Win32 MSVC| UnwindWin["_CxxThrowException [src/raise.cr:101]"]
    Personality -->|Win32 MinGW| UnwindMingw["__crystal_personality_imp [src/raise.cr:187]"]

    UnwindELF --> Traverse["traverse_eh_table & LEBReader [src/raise.cr:41]"]
    UnwindWin --> Capture["Exception::CallStack.unwind"]
    UnwindMingw --> Traverse

    Traverse --> Match["Match Landing Pad / Rescue Block"]
    Match --> Decode["Decode CallStack Frames (Function, File, Line)"]
    Decode --> Report["Report to STDERR / Rescue Handler"]
```

Sources: [src/exception.cr:1-170](), [src/raise.cr:41-214]()

---

## Global Convenience Functions

The kernel module defines global functions that forward directly to standard I/O constants or provide utility looping constructs:

| Global Function | Delegate / Implementation | Sources |
| :--- | :--- | :--- |
| `gets` | `STDIN.gets(*args, **options)` | [src/kernel.cr:150-152]() |
| `read_line` | `STDIN.read_line(*args, **options)` | [src/kernel.cr:157-159]() |
| `print` | `STDOUT.print *objects` | [src/kernel.cr:164-166]() |
| `printf` | `STDOUT.printf format_string, args` | [src/kernel.cr:171-178]() |
| `loop` | `while true { yield }` | [src/kernel.cr:141-145]() |

Sources: [src/kernel.cr:141-178]()

---

# Page: Fiber-based Concurrency

# Fiber-based Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/crystal/event_loop/timers_spec.cr](spec/std/crystal/event_loop/timers_spec.cr)
- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [spec/std/thread/condition_variable_spec.cr](spec/std/thread/condition_variable_spec.cr)
- [spec/std/thread/mutex_spec.cr](spec/std/thread/mutex_spec.cr)
- [spec/std/thread_spec.cr](spec/std/thread_spec.cr)
- [src/crystal/event_loop/iocp/fiber_event.cr](src/crystal/event_loop/iocp/fiber_event.cr)
- [src/crystal/event_loop/iocp/timer.cr](src/crystal/event_loop/iocp/timer.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/event_loop/timers.cr](src/crystal/event_loop/timers.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/crystal/system/win32/waitable_timer.cr](src/crystal/system/win32/waitable_timer.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/fiber/execution_context.cr](src/fiber/execution_context.cr)
- [src/fiber/execution_context/concurrent.cr](src/fiber/execution_context/concurrent.cr)
- [src/fiber/execution_context/isolated.cr](src/fiber/execution_context/isolated.cr)
- [src/fiber/execution_context/monitor.cr](src/fiber/execution_context/monitor.cr)
- [src/fiber/execution_context/parallel.cr](src/fiber/execution_context/parallel.cr)
- [src/fiber/execution_context/parallel/scheduler.cr](src/fiber/execution_context/parallel/scheduler.cr)
- [src/fiber/execution_context/scheduler.cr](src/fiber/execution_context/scheduler.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)

</details>



This document explains Crystal's fiber-based concurrency model, which provides lightweight cooperative multitasking within the Crystal runtime. Fibers are managed execution units that enable concurrent programming with minimal overhead compared to operating system threads.

For information about the event loop that handles I/O operations for fibers, see [Event Loop and Asynchronous I/O](4.4). For information about communication between fibers, see [Concurrency Primitives](5.9). For details about program initialization and the main fiber, see [Program Initialization and Kernel](4.1). For memory management aspects, see [Garbage Collection](4.3).

## Overview

Crystal implements concurrency using fibers—lightweight, cooperatively-scheduled execution contexts. Each fiber has its own stack and execution state but shares the same memory space and is managed by the runtime scheduler. Unlike preemptive threading, fibers explicitly yield control to allow other fibers to run [src/fiber.cr:25-30]().
Standard I/O descriptors like `STDIN`, `STDOUT`, and `STDERR` are configured by the kernel to support non-blocking operations on Unix, allowing fibers to yield while waiting for I/O [src/kernel.cr:7-69]().

Sources: [src/fiber.cr:25-47](), [src/kernel.cr:7-69]()

## Fiber Structure

### Core Components

A `Fiber` instance consists of several essential components:

| Component | Type | Purpose |
| :-------------------- | :--------------------------- | :------------------------------------------------------------------------------------------------ |
| `@context` | `Context` | CPU register state and stack pointer used for context switching |
| `@stack` | `Stack` | Represents the fiber's stack memory (bottom and top pointers) |
| `@resume_event` | `Crystal::EventLoop::Event?` | Event used to schedule resumption of the fiber |
| `@timeout_event` | `Crystal::EventLoop::Event?` | Event for handling timeout wakeups |
| `@alive` | `Bool` | Whether the fiber is still alive (not dead) |
| `@name` | `String?` | Optional internal debugging identifier |
| `@execution_context` | `ExecutionContext` | (If enabled) The context managing this fiber's execution |

Sources: [src/fiber.cr:59-88]()

### Fiber Context Structure

The `Fiber::Context` struct is platform-specific and critical for context switching. It stores:

- `stack_top : Void*` — points to the saved stack pointer (the fiber's stack top) [src/fiber/context.cr:8]()
- `resumable : LibC::Long` — a flag indicating if the fiber is paused and resumable (`1`) or currently running/dead (`0`) [src/fiber/context.cr:9]()

```mermaid
graph TB
    subgraph "Code Entity Space"
        Context["Fiber::Context"]
        StackTop["stack_top: Void*"]
        Resumable["resumable: LibC::Long"]
    end

    subgraph "Natural Language Space"
        NaturalStack["Saved Stack Pointer"]
        NaturalState["Execution State Flag"]
    end

    Context --> StackTop
    Context --> Resumable
    StackTop -.-> NaturalStack
    Resumable -.-> NaturalState

    StackTop --> SavedRegs["Points to saved callee-saved registers"]
    Resumable --> State0["0: running or dead"]
    Resumable --> State1["1: paused and resumable"]
```

**Fiber Context Structure and States Bridging Code Entities**

Sources: [src/fiber/context.cr:7-31]()

## Fiber Lifecycle

### Creation and Initialization

When a fiber is created with `Fiber.new`, the runtime:

- Checks out a stack from the `Fiber::StackPool` (8 MiB virtual size reserved, only 4 KiB committed initially) [src/fiber.cr:110-120]()
- Creates a `Fiber::Context` structure to hold CPU register state and stack pointer [src/fiber.cr:124]()
- Calls `makecontext` (platform-specific) to initialize the fiber's stack frame and entry point (`fiber_main`), passing the new fiber as argument [src/fiber.cr:128]()
- Adds the fiber to the global linked list of fibers [src/fiber.cr:130]()

```mermaid
sequenceDiagram
    participant User as User Code
    participant Fiber as "Fiber.new"
    participant StackPool as "Fiber::StackPool"
    participant Scheduler as "Crystal::Scheduler"
    participant LinkedList as "Thread::LinkedList(Fiber)"

    User->>Fiber: new(name, &block)
    Fiber->>StackPool: checkout
    StackPool-->>Fiber: Stack (8MB virtual address space)
    Fiber->>Fiber: Context.new
    Fiber->>Fiber: makecontext(stack, fiber_main)
    Note over Fiber: Initialize stack with entry point and argument (self)
    Fiber->>LinkedList: push(self)
    Note over LinkedList: Adds fiber to global list for GC scanning
    Fiber-->>User: fiber instance
```

Sources: [src/fiber.cr:104-131](), [src/crystal/scheduler.cr:24-28]()

### Fiber States

Fibers transition between several states as managed by the scheduler:

```mermaid
stateDiagram-v2
    [*] --> Created: Fiber.new
    Created --> Runnable: enqueue
    Runnable --> Running: resume
    Running --> Runnable: yield / enqueue (cooperative switch)
    Running --> Suspended: suspend / IO wait
    Suspended --> Runnable: IO/timeout event wakes fiber
    Running --> Dead: proc completes (fiber finishes)
    Dead --> [*]: cleanup

    note right of Created
        resumable? = true
        running? = false
        dead? = false
    end note

    note right of Running
        resumable? = false
        running? = true
        dead? = false
    end note

    note right of Dead
        resumable? = false
        running? = false
        dead? = true
    end note
```

Sources: [src/fiber.cr:214-230]()

### Fiber Termination and Cleanup

When a fiber completes running `@proc.call` in `Fiber#run`:

1. It is removed from the global fibers list (`Fiber.inactive(self)`) [src/fiber.cr:177]().
2. Resume and timeout events are freed [src/fiber.cr:180-181]().
3. Internal hashes cleared to avoid stale references [src/fiber.cr:185-186]().
4. The `@alive` flag is set to `false` [src/fiber.cr:188]().
5. The fiber's stack is returned to the stack pool for reuse or cleanup [src/fiber.cr:197-200]().
6. The fiber suspends itself to switch to another fiber (`Fiber.suspend`) [src/fiber.cr:204]().

Sources: [src/fiber.cr:165-205]()

## Context Switching

### `makecontext`: Initializing a Fiber's Stack Frame

`makecontext` sets up the fiber stack for the first time to call `fiber_main(fiber)` when resumed. The fiber's stack memory region reserves space for:

- Initial context frame with return address and saved registers
- `fiber_main` function pointer
- `self` pointer (fiber instance) passed as first argument

```mermaid
graph TB
    subgraph "Stack Setup"
        Top["Stack Top (Highest address)"]
        InitialContext["Initial Context Frame:<br/> - Return address<br/> - Saved registers<br/> - fiber_main pointer<br/> - self (fiber argument)"]
        Available["Available Stack Space (~8 MiB)"]
        Bottom["Stack Bottom (Lowest address)"]
    end

    Top --> InitialContext
    InitialContext --> Available
    Available --> Bottom

    StackPointer["@context.stack_top"] -.-> InitialContext
```

This setup ensures on first resume, the fiber executes `fiber_main(self)` properly [src/fiber/context.cr:58-65](), [src/fiber.cr:126-128]().

Sources: [src/fiber/context.cr:58-65](), [src/fiber.cr:123-131]()

### `swapcontext`: Switching Fibers

`Fiber.swapcontext` saves the current fiber's CPU registers and stack pointer, updates the `@context` struct, marks it resumable, then restores registers and stack pointer from the target fiber's context activating it.

```mermaid
sequenceDiagram
    participant Current as Current Fiber
    participant swapcontext as "Fiber.swapcontext"

    Current->>swapcontext: swapcontext(current_ctx, target_ctx)
    Note over swapcontext: Save callee-saved registers on current fiber's stack
    swapcontext->>Current: current_ctx.stack_top = SP
    swapcontext->>Current: current_ctx.resumable = 1 (paused)

    Note over swapcontext: Load stack_top and registers from target_ctx
    swapcontext->>Target: target_ctx.resumable = 0 (running)

    swapcontext-->>Target: Return to resumed fiber's execution point
```

Sources: [src/fiber/context.cr:34-56](), [src/crystal/scheduler.cr:110-124]()

## Scheduler Architecture

### Single-Threaded Mode

Each OS thread has a `Crystal::Scheduler` responsible for managing runnable fibers, the event loop, and a stack pool.

```mermaid
graph TB
    subgraph Scheduler["Crystal::Scheduler per OS Thread"]
        MainFiber["@main: Fiber"]
        RunnableQueue["@runnables: Deque(Fiber)"]
        StackPool["@stack_pool: Fiber::StackPool"]
        EventLoop["@event_loop: Crystal::EventLoop"]
        Lock["@lock: Crystal::SpinLock"]
    end

    RunnableQueue --> Fiber1["Fiber 1"]
    RunnableQueue --> Fiber2["Fiber 2"]
    RunnableQueue --> FiberN["Fiber N"]

    EventLoop --> Sleeping["Sleeping fibers waiting for IO/timeouts"]
```

Sources: [src/crystal/scheduler.cr:22-38](), [src/crystal/scheduler.cr:88-97]()

### Scheduling Operations

#### Enqueue

Adding a fiber to the ready queue is done under a lock for thread safety:

```mermaid
flowchart TD
    Start["Scheduler.enqueue(fiber)"]
    Lock["Acquire @lock"]
    Add["@runnables << fiber"]
    Unlock["Release @lock"]
    Done["Return"]

    Start --> Lock
    Lock --> Add
    Add --> Unlock
    Unlock --> Done
```

Sources: [src/crystal/scheduler.cr:102-104]()

#### Resume

To resume a specific fiber, the scheduler validates the fiber state, updates GC state for the fiber's stack, swaps the execution context, and resumes the fiber:

```mermaid
flowchart TD
    Start["Scheduler.resume(fiber)"]
    Validate["Check fiber.resumable?"]
    Invalid{"Valid?"}
    Fatal["Fatal error: cannot resume dead or running fiber"]

    SetStackBottom["GC.set_stackbottom(fiber.@stack.bottom)"]
    SwapCurrent["Swap current fiber with fiber"]
    FiberSwap["Fiber.swapcontext(current_ctx, fiber_ctx)"]
    Done["Resumed fiber"]

    Start --> Validate
    Validate --> Invalid
    Invalid -->|No| Fatal
    Invalid -->|Yes| SetStackBottom
    SetStackBottom --> SwapCurrent
    SwapCurrent --> FiberSwap
    FiberSwap --> Done
```

Sources: [src/crystal/scheduler.cr:110-128]()

#### Reschedule

The scheduler's main loop checks the runnable queue and either resumes the next fiber or runs the event loop when no fibers are runnable:

```mermaid
flowchart TD
    Start["Scheduler.reschedule"]
    CheckQueue{"@runnables.shift?"}
    HasFiber["Got runnable fiber"]
    SameFiber["fiber == current?"]
    Resume["resume(fiber)"]
    Done["Return"]

    NoFiber["No runnable fiber"]
    EventLoop["@event_loop.run(blocking: true)"]
    Loop["Loop back"]

    Start --> CheckQueue
    CheckQueue -->|Found| HasFiber
    CheckQueue -->|Empty| NoFiber
    HasFiber --> SameFiber
    SameFiber -->|No| Resume
    SameFiber -->|Yes| Done
    Resume --> Done

    NoFiber --> EventLoop
    EventLoop --> Loop
    Loop --> CheckQueue
```

Sources: [src/crystal/scheduler.cr:146-157]()

### Multi-Threaded Mode (`preview_mt`)

When compiled with `-Dpreview_mt` (deprecated), Crystal uses multiple OS threads, each with its own `Crystal::Scheduler`. Fibers are assigned to threads and can be moved across threads for execution.

```mermaid
graph TD
    subgraph Workers["@@workers: Array(Thread)"]
        T0["Thread 0"]
        T1["Thread 1"]
        T2["Thread 2"]
        TN["Thread N"]
    end

    subgraph Scheduler0["Scheduler 0"]
        Q0["@runnables queue"]
        W0["worker_fiber"]
        E0["@event_loop"]
        Sleep0["@sleeping"]
    end

    subgraph Scheduler1["Scheduler 1"]
        Q1["@runnables queue"]
        W1["worker_fiber"]
        E1["@event_loop"]
        Sleep1["@sleeping"]
    end

    T0 --> Scheduler0
    T1 --> Scheduler1
    T2 --> Scheduler2["Scheduler 2"]
    TN --> SchedulerN["Scheduler N"]

    Fiber["Fiber"] -.->|assigned via @current_thread| T1
    Fiber -.->|enqueue chooses target thread| Q1
```

Features of this MT mode:
- Each scheduler runs a `worker_fiber` executing a loop taking fibers from its runnable queue [src/crystal/scheduler.cr:172-191]().
- Fibers store their associated current thread via `Fiber#get_current_thread` and `Fiber#set_current_thread` [src/crystal/scheduler.cr:45-53]().
- Fibers can be sent across threads via `send_fiber` which interrupts the idle thread via `Crystal::EventLoop#interrupt` [src/crystal/scheduler.cr:193-203]().
- The number of worker threads defaults to 4 or from `CRYSTAL_WORKERS` [src/crystal/scheduler.cr:229-246]().

Sources: [src/crystal/scheduler.cr:7-13](), [src/crystal/scheduler.cr:159-227]()

## Execution Contexts

Execution contexts are a modern abstraction around fiber execution, providing flexible concurrency and parallelism by decoupling fibers from specific system threads. This system is enabled with the `-Dexecution_context` flag [src/fiber/execution_context.cr:8-9]().

### Overview of Context Types

| Context Type | Parallelism | Behavior |
| :-------------------- | :---------------- | :------------------------------------------------------------------------------------------------------------ |
| `Concurrent` | 1 (single thread) | Fibers run cooperatively on a single OS thread, no parallelism but concurrent multitasking. |
| `Parallel` | N (multi-thread) | Fibers run concurrently and in parallel on multiple OS threads, with work stealing among schedulers. |
| `Isolated` | 1 (dedicated) | Single fiber runs on a dedicated thread without concurrency, useful for blocking or reactive tasks (e.g., GUI). |

Sources: [src/fiber/execution_context.cr:33-65]()

### Execution Context Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        ExecutionContextModule["Fiber::ExecutionContext"]
        ThreadPool["ThreadPool"]
        ParallelContext["Fiber::ExecutionContext::Parallel"]
        ConcurrentContext["Fiber::ExecutionContext::Concurrent"]
        IsolatedContext["Fiber::ExecutionContext::Isolated"]
        Schedulers["Fiber::ExecutionContext::Parallel::Scheduler"]
        Fibers["Fiber"]
    end

    subgraph "Natural Language Space"
        SystemThreadPool["Global System Thread Pool"]
        DefaultCtx["Default Parallel Context"]
    end

    ExecutionContextModule -- "init_default_context" --> ThreadPool
    ThreadPool -.-> SystemThreadPool
    ExecutionContextModule -- "default" --> ParallelContext
    ParallelContext -.-> DefaultCtx

    ParallelContext --> Schedulers
    Schedulers --> Fibers
    ConcurrentContext --> Fibers
    IsolatedContext --> Fibers
```

**Execution Context Architecture Bridging Code Entities**

- The execution context manages a thread pool and one or more schedulers.
- The default execution context (`Fiber::ExecutionContext.default`) is a `Parallel` type with initial parallelism 1 for backward compatibility; this can be increased with `Parallel#resize` [src/fiber/execution_context.cr:113-120]().
- Parallelism respects the `CRYSTAL_WORKERS` environment variable or defaults to effective CPU counts [src/fiber/execution_context.cr:134-142]().

Sources: [src/fiber/execution_context.cr:101-142]()

## Stack Management

### Stack Structure

Each fiber has a stack described by the `Fiber::Stack` struct containing pointers to the bottom (low address) and top (high address) of the stack:

```mermaid
graph TB
    Stack["Fiber::Stack"]
    Bottom["@bottom: Void* (low address)"]
    Top["@top: Void* (high address)"]

    Stack --> Bottom
    Stack --> Top

    Bottom --> Alloc["Actual allocated memory"]
    Top --> Virtual["8 MiB virtual address space reserved,<br/>4 KiB initially committed"]
```

Sources: [src/fiber.cr:19-21](), [src/fiber.cr:60]()

### Stack Pool

`Fiber::StackPool` manages stack allocation and recycling for fibers:
- Stacks are acquired when creating fibers (`StackPool.checkout`) [src/fiber.cr:115-118]().
- Returned to the pool on fiber termination (`StackPool.release`) [src/fiber.cr:197-201]().
- A background fiber (`stack-pool-collector`) runs a cleanup loop to free unused stacks and shrink pool size [src/crystal/scheduler.cr:256-257]().

Sources: [src/crystal/scheduler.cr:24](), [src/crystal/scheduler.cr:256-257]()

## Garbage Collection Integration

### Stack Scanning

The Boehm GC integrates with fibers through a callback registered with `LibGC.set_push_other_roots` to scan all fiber stacks for live object references.

```mermaid
sequenceDiagram
    participant GC as "LibGC"
    participant Callback as "GC push_other_roots callback"
    participant FiberList as "Fiber.fibers"
    participant Fiber as Each Fiber
    participant Stack as Stack Memory

    GC->>Callback: Call registered callback to push roots
    Callback->>FiberList: Fiber.unsafe_each
    loop For each fiber
        FiberList->>Fiber: Check if running fiber
        alt Not current fiber
            Fiber->>Stack: push_gc_roots (passes stack_top and stack.bottom)
            Stack->>GC: Scan memory region for pointers
        end
    end
    Callback->>GC: Done pushing roots
```

The method `Fiber.unsafe_each` iterates all fibers without allocations for GC safety [src/fiber.cr:92-96](), and each fiber calls `push_gc_roots` which calls `LibGC.push_stack` with the stack memory range [src/fiber.cr:372-375]().

Sources: [src/gc/boehm.cr:119-122](), [src/fiber.cr:372-375]()

## Cooperative Scheduling

### Fiber.yield

`Fiber.yield` is a cooperative yield that informs the scheduler to run other fibers immediately:
- A trace entry for debugging
- Calls `Crystal::EventLoop.current.sleep(0.seconds)` to enqueue the current fiber for rescheduling without blocking
- Calls `Crystal::Scheduler.reschedule` which switches to another runnable fiber

```mermaid
flowchart TD
    Start["Fiber.yield"]
    Trace["Crystal.trace :sched, 'yield'"]
    Sleep["Crystal::EventLoop.current.sleep(0 seconds)"]
    Queue["Enqueue current fiber to runnable queue"]
    Reschedule["Crystal::Scheduler.reschedule"]
    ResumeNext["Resume next fiber"]
    Return["Return to caller"]

    Start --> Trace
    Trace --> Sleep
    Sleep --> Queue
    Queue --> Reschedule
    Reschedule --> ResumeNext
    ResumeNext --> Return
```

Sources: [src/fiber.cr:331-338]()

### Fiber.suspend

`Fiber.suspend` indefinitely suspends the current fiber until explicitly resumed and does not re-enqueue it automatically [src/fiber.cr:350-356]().

Sources: [src/fiber.cr:350-356]()

## Integration with Event Loop

Fibers interact with the event loop by associating IO or timeout events managed by the `EventLoop`:

| Method | Purpose |
| :-------------------- | :------------------------------------------ |
| `fiber.resume_event` | Event for scheduling fiber resumption [src/fiber.cr:61]() |
| `fiber.timeout_event` | Event for timeout wakeups [src/fiber.cr:62]() |

Sources: [src/fiber.cr:268-301]()

## Initialization

### Program Startup Sequence

1. `Fiber.init` initializes the global fiber linked list [src/fiber.cr:55-57]().
2. The scheduler is initialized, either `Crystal::Scheduler.init` or `Fiber::ExecutionContext.init_default_context` [src/crystal/scheduler.cr:248-252](), [src/fiber/execution_context.cr:122-126]().
3. The main fiber and thread association is established in `Fiber.new(stack, thread)` [src/fiber.cr:135-162]().
4. Stack pools are setup [src/crystal/scheduler.cr:24](), [src/fiber/execution_context.cr:115]().
5. A background stack collector fiber is spawned [src/crystal/scheduler.cr:256-257]().

Sources: [src/crystal/scheduler.cr:248-257](), [src/fiber.cr:135-162](), [src/fiber/execution_context.cr:122-126]()

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)

</details>



## Purpose and Scope

This page documents Crystal's garbage collection (GC) system, focusing on the `GC` module interface, its integration with the Boehm-Demers-Weiser conservative GC (Boehm GC), fiber stack scanning mechanisms, and support for finalizers and weak references.

Sources: `[src/gc.cr:51-174]()`, `[src/gc/boehm.cr:1-167]()`, `[src/gc/none.cr:7-190]()`

---

## Overview and Architecture

Crystal utilizes the Boehm GC by default for automatic heap memory management. It tracks allocated objects, scans root sets (stack frames, registers, globals), and reclaims unreachable memory. For platforms where GC is not supported or manual management is required (e.g., WebAssembly), a `gc_none` implementation is available.

The main `GC` interface is defined in `[src/gc.cr:51-174]()`, with platform-specific implementations:
- **Boehm GC implementation:** `[src/gc/boehm.cr:1-167]()` - Full-featured conservative collector.
- **No GC implementation:** `[src/gc/none.cr:7-190]()` - Minimal implementation using standard library `malloc`/`free`.

Sources: `[src/gc.cr:51-174]()`, `[src/gc/boehm.cr:1-167](), [src/gc/none.cr:7-190]()`

---

## Boehm GC Integration & LibGC Bindings

### LibGC Bindings

The `LibGC` module `[src/gc/boehm.cr:51-167]()` provides FFI bindings to the Boehm GC C library. The library is typically linked via `pkg-config` as `bdw-gc` or `bdw-gc-threaded` `[src/gc/boehm.cr:23-41]()`.

Title: "Boehm GC Initialization and Control Flow"
```mermaid
flowchart TD
    subgraph Code_Entities ["Code Entities"]
        INIT["GC.init"] --> SET_FORK["LibGC.set_handle_fork"]
        SET_FORK --> INIT_LIB["LibGC.init"]
        INIT_LIB --> REG_ROOTS["LibGC.set_push_other_roots"]
    end
    
    subgraph Runtime_Initialization ["Runtime Initialization"]
        INIT --> SET_FORK
        SET_FORK --> INIT_LIB
        INIT_LIB --> REG_ROOTS
    end
```
Sources: `[src/gc/boehm.cr:23-41]()`, `[src/gc/boehm.cr:51-167]()`, `[src/gc/boehm.cr:89-121]()`

---

## Memory Allocation Interface

Crystal provides low-level allocation hooks and high-level wrappers around `LibGC`. The compiler generates calls to `__crystal_malloc`, `__crystal_malloc_atomic`, and their 64-bit variants `[src/gc.cr:4-49]()`, which delegate to `GC.malloc` and `GC.malloc_atomic`.

Title: "Memory Allocation Data Flow"
```mermaid
sequenceDiagram
    participant CodeGen as "CodeGen / User Code"
    participant GCModule as "GC (src/gc.cr)"
    participant LibGC as "LibGC (src/gc/boehm.cr)"
    
    CodeGen->>GCModule: "__crystal_malloc(size)"
    GCModule->>LibGC: "GC.malloc(size)"
    LibGC->>LibGC: "LibGC.malloc(size)"
    LibGC-->>CodeGen: "Void* pointer"
```
Sources: `[src/gc.cr:4-49]()`, `[src/gc/boehm.cr:89-91]()`

---

## Fiber Stack Scanning and Thread Integration

Because Boehm GC only natively understands operating system thread stacks, Crystal's runtime must manually register and push the stacks of all active `Fiber` instances and `Thread` instances during collection phases.

- `Thread` objects are tracked via a global linked list `Thread.threads` `[src/crystal/system/thread.cr:66-73]()`.
- `Fiber` objects are tracked via `Fiber.fibers` `[src/fiber.cr:47-57]()`.
- During collection, `GC.set_push_other_roots` triggers custom root pushing, invoking methods like `Fiber.unsafe_each` `[src/fiber.cr:92-96]()` to push non-running fiber stacks to the collector.

Sources: `[src/fiber.cr:47-96]()`, `[src/crystal/system/thread.cr:62-173]`, `[src/crystal/scheduler.cr:110-128]()`

---

## Finalizers and Weak References

### Finalizers
Crystal supports object finalization via `GC.add_finalizer`, registering a callback using `LibGC.register_finalizer_ignore_self` `[src/gc/boehm.cr:108]()`. When an object becomes unreachable, its registered finalizer callback runs without preventing final collection of self-referencing graphs.

### Weak References
Weak references utilize disappearing links via `LibGC.general_register_disappearing_link` `[src/gc/boehm.cr:104]()`. If the target object is collected, the GC automatically clears the pointer address.

Sources: `[src/gc/boehm.cr:104-108]()`, `[src/gc/none.cr:99-104]()`

---

## Alternative: GC None

When the `gc_none` compilation flag is set, `[src/gc/none.cr:7-190]()` provides a non-collecting allocator fallback.

- `GC.malloc` uses `LibC.malloc` (Unix) or `LibC.HeapAlloc` (Windows) and explicitly clears allocated memory `[src/gc/none.cr:13-28]()`.
- `GC.collect`, `GC.enable`, and `GC.disable` are no-ops `[src/gc/none.cr:67-74]()`.
- Finalizers and weak link registrations are stubbed out as no-ops `[src/gc/none.cr:99-104]()`.

Sources: `[src/gc/none.cr:7-190]()`

---

## Control and Statistics

The `GC` module exposes inspection routines to query runtime memory statistics:
- `GC.stats`: Returns a `GC::Stats` struct containing `heap_size`, `free_bytes`, `unmapped_bytes`, `bytes_since_gc`, and `total_bytes` `[src/gc.cr:52-79]()`.
- `GC.prof_stats`: Retrieves underlying Boehm GC profiling metrics through `LibGC.get_prof_stats` `[src/gc/boehm.cr:74-87](), [src/gc/boehm.cr:114]()`.

Sources: `[src/gc.cr:51-92]()`, `[src/gc/boehm.cr:74-87]()`, `[src/gc/boehm.cr:111-114]()`

---

# Page: Event Loop and Asynchronous I/O

# Event Loop and Asynchronous I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/crystal/event_loop/polling/poll_descriptor_spec.cr](spec/std/crystal/event_loop/polling/poll_descriptor_spec.cr)
- [src/crystal/event_loop.cr](src/crystal/event_loop.cr)
- [src/crystal/event_loop/epoll.cr](src/crystal/event_loop/epoll.cr)
- [src/crystal/event_loop/file_descriptor.cr](src/crystal/event_loop/file_descriptor.cr)
- [src/crystal/event_loop/io_uring.cr](src/crystal/event_loop/io_uring.cr)
- [src/crystal/event_loop/io_uring/event.cr](src/crystal/event_loop/io_uring/event.cr)
- [src/crystal/event_loop/io_uring/fiber_event.cr](src/crystal/event_loop/io_uring/fiber_event.cr)
- [src/crystal/event_loop/iocp.cr](src/crystal/event_loop/iocp.cr)
- [src/crystal/event_loop/kqueue.cr](src/crystal/event_loop/kqueue.cr)
- [src/crystal/event_loop/libevent.cr](src/crystal/event_loop/libevent.cr)
- [src/crystal/event_loop/polling.cr](src/crystal/event_loop/polling.cr)
- [src/crystal/event_loop/polling/poll_descriptor.cr](src/crystal/event_loop/polling/poll_descriptor.cr)
- [src/crystal/event_loop/socket.cr](src/crystal/event_loop/socket.cr)
- [src/crystal/event_loop/wasi.cr](src/crystal/event_loop/wasi.cr)
- [src/crystal/system/unix/kqueue.cr](src/crystal/system/unix/kqueue.cr)
- [src/crystal/system/win32/iocp.cr](src/crystal/system/win32/iocp.cr)
- [src/lib_c/aarch64-darwin/c/sys/event.cr](src/lib_c/aarch64-darwin/c/sys/event.cr)
- [src/lib_c/x86_64-darwin/c/sys/event.cr](src/lib_c/x86_64-darwin/c/sys/event.cr)
- [src/lib_c/x86_64-dragonfly/c/sys/event.cr](src/lib_c/x86_64-dragonfly/c/sys/event.cr)
- [src/lib_c/x86_64-freebsd/c/sys/event.cr](src/lib_c/x86_64-freebsd/c/sys/event.cr)
- [src/lib_c/x86_64-netbsd/c/sys/event.cr](src/lib_c/x86_64-netbsd/c/sys/event.cr)
- [src/lib_c/x86_64-openbsd/c/sys/event.cr](src/lib_c/x86_64-openbsd/c/sys/event.cr)

</details>



## Purpose and Scope

This document explains Crystal's event loop system and its integration with fibers for non-blocking I/O operations. The event loop provides a platform-agnostic interface to high-performance system calls such as `epoll`, `kqueue`, `IOCP`, `io_uring`, and `libevent` backends. It manages the suspension of fibers when I/O would block and their resumption once the operating system signals readiness or completion.

Sources: [src/crystal/event_loop.cr:1-27](), [src/crystal/system/file_descriptor.cr:9-20]()

---

## Architecture Overview

### Event Loop and Fiber Coordination

```mermaid
graph TB
    subgraph "Fiber_Space"
        Fiber["Fiber.current"]
        FiberEvent["FiberEvent (sleep, timeout)"]
    end
    
    subgraph "Scheduler_Space"
        Scheduler["Crystal::Scheduler"]
        RunnableQueue["@runnables (Fiber::List)"]
    end
    
    subgraph "Event_Loop_Space"
        EvLoop["Crystal::EventLoop Implementation"]
        Timers["Timers(Event)"]
        PollingArena["Polling::Arena (Unix)"]
        IOCPHandle["IOCP Handle (Windows)"]
    end
    
    Fiber -->|"1. I/O operation would block"| EvLoop
    EvLoop -->|"2. Create/reuse FiberEvent"| FiberEvent
    Fiber -->|"3. Suspend fiber"| Scheduler
    
    EvLoop -->|"4. run(blocking)"| EvLoop
    EvLoop -->|"5. OS signals event readiness/completion"| Scheduler
    Scheduler -->|"6. Enqueue fiber"| RunnableQueue
    RunnableQueue -->|"7. Resume fiber"| Fiber
```

**Diagram: Fiber-EventLoop Coordination Cycle**

The event loop orchestrates cooperative multitasking during I/O. When an `IO` operation cannot complete immediately (e.g., a socket read returns `EAGAIN` on Unix or `WSA_IO_PENDING` on Windows), the current fiber suspends via `Fiber.suspend`. The event loop monitors the system handle and upon readiness or completion, it notifies the scheduler to enqueue the fiber back into the runnable queue using `fiber.enqueue`.

Sources: [src/crystal/event_loop/polling.cr:45-58](), [src/crystal/event_loop/iocp.cr:118-127](), [src/crystal/event_loop/libevent.cr:64-75]()

---

## Core Components

### Crystal::EventLoop Interface

`Crystal::EventLoop` is the abstract class representing the event loop. It has multiple platform-specific implementations selected conditionally at compile time using the `backend_class` method [src/crystal/event_loop.cr:2-27]().

| Backend    | Platform                    | Key Mechanism                   | Implementation Class                   |
|------------|-----------------------------|--------------------------------|---------------------------------------|
| Polling    | Linux / BSD                 | `epoll` / `kqueue`             | `Crystal::EventLoop::Polling` [src/crystal/event_loop/polling.cr:59]() |
| IOCP       | Windows                    | I/O Completion Ports (IOCP)    | `Crystal::EventLoop::IOCP` [src/crystal/event_loop/iocp.cr:13]()       |
| IoUring    | Linux                      | `io_uring`                     | `Crystal::EventLoop::IoUring` [src/crystal/event_loop/io_uring.cr:48]() |
| LibEvent   | Generic Unix               | `libevent2`                    | `Crystal::EventLoop::LibEvent` [src/crystal/event_loop/libevent.cr:6]() |
| WASI       | WebAssembly System Interface | (Limited implementation)       | `Crystal::EventLoop::Wasi` [src/crystal/event_loop/wasi.cr:2]()         |

**Key Interface Methods:**
- `run(blocking : Bool)` — runs the event loop cycle, blocking or non-blocking [src/crystal/event_loop.cr:71]()
- `sleep(duration : Time::Span)` — suspends the current fiber for a specified duration [src/crystal/event_loop.cr:121]()
- `create_fd_read_event(io)` — hooks an IO object's file descriptor for read events (LibEvent) [src/crystal/event_loop/libevent.cr:103-116]()
- `create_completion_port(handle)` — associates a `HANDLE` to a completion port (Windows IOCP) [src/crystal/event_loop/iocp.cr:96-115]()

Sources: [src/crystal/event_loop.cr:1-140](), [src/crystal/event_loop/polling.cr:59-66](), [src/crystal/event_loop/iocp.cr:13-90](), [src/crystal/event_loop/libevent.cr:6-123]()

---

## Backend Implementations

### Polling Backend (Unix)

The polling backend implements event loops on Unix systems using polling syscalls like `epoll` (Linux) and `kqueue` (BSD). It leverages a generational arena to track and manage file descriptors independently of Crystal's `IO` objects [src/crystal/event_loop/polling.cr:68-84]().

```mermaid
graph TD
    subgraph "Polling Logic"
        PollingEventLoop["Crystal::EventLoop::Polling"]
        Arena["Arena(PollDescriptor)"]
        PollDescriptor["PollDescriptor"]
        Timers["Timers(Event)"]
    end

    subgraph "System Handles"
        FD["File Descriptor (Handle)"]
        IOFileDescriptor["IO::FileDescriptor"]
        Socket["Socket"]
    end

    IOFileDescriptor -->|"__evloop_data (Arena::Index)"| PollDescriptor
    Socket -->|"__evloop_data (Arena::Index)"| PollDescriptor
    PollingEventLoop -- "manages" --> Arena
    Arena -- "stores" --> PollDescriptor
    PollDescriptor -- "monitors FD readiness" --> FD
    PollDescriptor -- "queues fibers for" --> Readers["Read Queue (Fibers)"]
    PollDescriptor -- "queues fibers for" --> Writers["Write Queue (Fibers)"]
```

**Diagram: Polling Backend Data Structures**

- The generational arena allocates fixed memory for up to the process file descriptor limit, associating `PollDescriptor` entries to each fd [src/crystal/event_loop/polling.cr:99-106]().
- FDs must be set with `O_NONBLOCK` for proper event-driven operation [src/crystal/event_loop/polling.cr:30]().
- `PollDescriptor` maintains separate queues of fibers waiting to read or write, enabling fine-grained I/O readiness handling [src/crystal/event_loop/polling.cr:45-54]().

Sources: [src/crystal/event_loop/polling.cr:18-106]()

---

### Windows IOCP Backend

On Windows, asynchronous I/O uses I/O Completion Ports (IOCP). The IOCP backend drives the event loop using completion notifications for overlapped I/O operations [src/crystal/event_loop/iocp.cr:26-65]().

```mermaid
graph TD
    subgraph "IOCP Logic"
        IOCPEventLoop["Crystal::EventLoop::IOCP"]
        IOCP["System::IOCP"]
        OverlappedOperation["System::IOCP::OverlappedOperation"]
        CompletionKey["System::IOCP::CompletionKey"]
        WaitableTimer["System::WaitableTimer"]
        Timers["Timers(Timer)"]
    end

    subgraph "System Handles"
        WinHandle["LibC::HANDLE (File/Socket)"]
    end

    IOCPEventLoop -- "manages" --> IOCP
    IOCP -- "posts/waits for completions" --> OverlappedOperation
    IOCP -- "posts/waits for notifications" --> CompletionKey
    IOCPEventLoop -- "manages timeouts with" --> WaitableTimer
    IOCPEventLoop -- "manages" --> Timers
    WinHandle -- "associated with" --> IOCP
    OverlappedOperation -- "holds" --> Fiber["Fiber.current"]
    CompletionKey -- "authored per IO event, holds" --> Fiber
```

**Diagram: IOCP Backend Data Structures**

- `OverlappedOperation` encapsulates Windows asynchronous I/O requests and links to the fiber waiting for completion [src/crystal/system/win32/iocp.cr:166-178]().
- `CompletionKey` distinguishes between various types of completion packets such as interrupts, timers, and specific I/O operations [src/crystal/system/win32/iocp.cr:37-43]().
- High-resolution waitable timers optimize timeout precision on modern Windows systems [src/crystal/event_loop/iocp.cr:85-89]().

Sources: [src/crystal/event_loop/iocp.cr:13-115](), [src/crystal/system/win32/iocp.cr:8-165]()

---

### LibEvent Backend

LibEvent provides a higher-level cross-platform event loop on Unix-like systems.

- Uses `Crystal::EventLoop::LibEvent::Event::Base` wrapping the `libevent2` event base [src/crystal/event_loop/libevent.cr:15-16]().
- Creates read/write and timer events associated with fibers or evented IO objects [src/crystal/event_loop/libevent.cr:58-116]().
- Callbacks enqueue fibers when events trigger, resuming suspended fibers safely [src/crystal/event_loop/libevent.cr:58-86]().

Sources: [src/crystal/event_loop/libevent.cr:6-123]()

---

## I/O Integration

Crystal integrates the event loop seamlessly into the `IO` system, leveraging fibers to provide asynchronous behavior transparently.

### Data Flow for a Non-blocking Read

1. **Invocation:** A fiber calls `read` on an `IO::FileDescriptor` [src/crystal/event_loop/libevent.cr:147-155]().
2. **System Call:** The call attempts to read. On Unix, if the fd is non-blocking, the event loop handles the wait [src/crystal/event_loop/libevent.cr:147-155]().
3. **Suspension:** If the operation would block (`EAGAIN` or pending IO), the fiber suspends via `Fiber.suspend`.
4. **Event Loop Monitoring:** The event loop registers the interest in the fd's readiness or awaits completion packets (Windows).
5. **Wakeup:** When the fd is readable or the operation completed, the event loop resumes the fiber [src/crystal/event_loop/libevent.cr:108-116](), [src/crystal/event_loop/iocp.cr:151-161]().

Sources: [src/crystal/event_loop/libevent.cr:147-155]()

---

## Socket and File Descriptor Initialization

To ensure correct operation with the event loop, handles and sockets are set up with proper blocking modes and registrations.

| IO Type             | Initialization Behavior                                                             |
|---------------------|------------------------------------------------------------------------------------|
| **Socket**          | Created non-blocking or overlapped by platform socket layers [src/crystal/event_loop/iocp.cr:20-24]() |
| **FileDescriptor**   | On Windows, associated to IOCP via `create_completion_port` [src/crystal/event_loop/iocp.cr:96-115]() |
|                     | On Unix, set with `O_NONBLOCK` for polling backends [src/crystal/event_loop/polling.cr:30]() |

Sources: [src/crystal/event_loop/iocp.cr:20-24](), [src/crystal/event_loop/iocp.cr:96-115](), [src/crystal/event_loop/polling.cr:30]()

---

## Channel Select and Timeouts

Crystal's event loop handles timeouts and scheduling for channel `select` calls:

- When a `select` clause uses a timeout, a timeout event is created via `create_timeout_event` [src/crystal/event_loop.cr:131]().
- In `LibEvent`, this creates a new event with a callback that checks if the select action has expired before enqueuing the fiber [src/crystal/event_loop/libevent.cr:71-86]().
- In `IOCP`, the loop manages a set of timers and uses `rearm_waitable_timer` to handle the next upcoming expiration [src/crystal/event_loop/iocp.cr:163-177]().

Sources: [src/crystal/event_loop/iocp.cr:163-177](), [src/crystal/event_loop/libevent.cr:71-86](), [src/crystal/event_loop.cr:131]()

---

## Summary Diagram: Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    FiberSpace["Fiber (Fiber.current)"]
    EventLoop["Crystal::EventLoop (abstract)"]
    SchedulerSpace["Crystal::Scheduler"]

    subgraph UnixBackend
        PollingEventLoop["Crystal::EventLoop::Polling"]
        Arena["Polling::Arena (Generational)"]
        PollDescriptor["PollDescriptor"]
        Timers["Timers(Event)"]
        IoUringEventLoop["Crystal::EventLoop::IoUring"]
    end

    subgraph WindowsBackend
        IOCPEventLoop["Crystal::EventLoop::IOCP"]
        IOCP["System::IOCP"]
        OverlappedOp["System::IOCP::OverlappedOperation"]
        CompletionKey["System::IOCP::CompletionKey"]
        WaitableTimer["System::WaitableTimer"]
        TimersIOCP["Timers(Timer)"]
    end

    FiberSpace -->|"I/O Ops block"| EventLoop
    EventLoop -->|Schedules| FiberSpace
    EventLoop -->|Manages| SchedulerSpace
    SchedulerSpace -->|"Maintains fibers queue"| FiberSpace

    PollingEventLoop -->|Uses| Arena
    Arena -->|Holds| PollDescriptor
    PollDescriptor -->|Monitors| FD["File Descriptor (Int32)"]
    PollDescriptor -->|Queues fibers for I/O readiness| FiberSpace
    PollingEventLoop -->|Manages timers| Timers

    IoUringEventLoop -->|Submits ring requests| FiberSpace

    IOCPEventLoop -->|Manages| IOCP
    IOCP -->|Handles completions| OverlappedOp
    IOCP -->|Processes notifications| CompletionKey
    IOCPEventLoop -->|Manages timers| TimersIOCP
    IOCPEventLoop -->|Uses high-res timers| WaitableTimer
    OverlappedOp -->|Associated with| FiberSpace
    CompletionKey -->|Associated with| FiberSpace

    EventLoop -->|Selected by platform| PollingEventLoop & IOCPEventLoop & IoUringEventLoop & LibEvent & Wasi
```

This diagram bridges the conceptual nodes of fibers, schedulers, event loops, and their platform-specific implementations with the actual code classes.

Sources: [src/crystal/event_loop.cr:1-140](), [src/crystal/event_loop/polling.cr:18-106](), [src/crystal/event_loop/iocp.cr:13-90](), [src/crystal/system/win32/iocp.cr:8-165](), [src/crystal/event_loop/libevent.cr:6-123](), [src/crystal/event_loop/io_uring.cr:48-50]()

---

## Detailed Flow of an Asynchronous Read

```mermaid
sequenceDiagram
    participant Fiber as Fiber.current
    participant IOFD as IO::FileDescriptor
    participant EvLoop as Crystal::EventLoop (Polling/IOCP/IoUring)
    participant OS as Operating System (epoll/kqueue/IOCP/io_uring)

    Fiber->>IOFD: read(slice)
    IOFD->>EvLoop: read (via Crystal::System::FileDescriptor)
    EvLoop->>OS: register interest or start overlapped op
    EvLoop-->>Fiber: Fiber.suspend (waiting)

    OS-->>EvLoop: fd ready or completion packet
    EvLoop->>Fiber: Fiber.enqueue (ready to resume)
    Fiber-->>IOFD: resume read operation
    IOFD-->>Fiber: return bytes read
```

This sequence illustrates the core asynchronous read operation flow, bridging Crystal runtime with OS events via the event loop.

Sources: [src/crystal/event_loop/libevent.cr:147-155](), [src/crystal/event_loop/iocp.cr:151-161]()

---

## Conclusion

Crystal’s event loop architecture tightly integrates with fibers to provide an efficient, cooperative concurrency model for non-blocking I/O. It adapts to platform-specific mechanisms — whether polling syscalls on Unix-like systems, `io_uring` on Linux, or IOCP on Windows — abstracting these details behind a unified interface. This setup allows Crystal programs to write asynchronous code in a synchronous style while retaining high performance.

Sources:  
- [src/crystal/event_loop.cr:1-140]()  
- [src/crystal/event_loop/polling.cr:18-106]()  
- [src/crystal/event_loop/iocp.cr:13-115]()  
- [src/crystal/system/win32/iocp.cr:8-165]()  
- [src/crystal/event_loop/libevent.cr:6-123]()

---

# Page: Platform Abstraction and C Bindings

# Platform Abstraction and C Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/crystal/system/cpucount_spec.cr](spec/std/crystal/system/cpucount_spec.cr)
- [spec/std/env_spec.cr](spec/std/env_spec.cr)
- [spec/std/system_error_spec.cr](spec/std/system_error_spec.cr)
- [spec/std/time/instant_spec.cr](spec/std/time/instant_spec.cr)
- [spec/std/winerror_spec.cr](spec/std/winerror_spec.cr)
- [src/crystal/system.cr](src/crystal/system.cr)
- [src/crystal/system/env.cr](src/crystal/system/env.cr)
- [src/crystal/system/file_descriptor.cr](src/crystal/system/file_descriptor.cr)
- [src/crystal/system/random.cr](src/crystal/system/random.cr)
- [src/crystal/system/socket.cr](src/crystal/system/socket.cr)
- [src/crystal/system/time.cr](src/crystal/system/time.cr)
- [src/crystal/system/unix/arc4random.cr](src/crystal/system/unix/arc4random.cr)
- [src/crystal/system/unix/file_descriptor.cr](src/crystal/system/unix/file_descriptor.cr)
- [src/crystal/system/unix/getrandom.cr](src/crystal/system/unix/getrandom.cr)
- [src/crystal/system/unix/linux_cpucount.cr](src/crystal/system/unix/linux_cpucount.cr)
- [src/crystal/system/unix/socket.cr](src/crystal/system/unix/socket.cr)
- [src/crystal/system/unix/syscall.cr](src/crystal/system/unix/syscall.cr)
- [src/crystal/system/unix/sysconf_cpucount.cr](src/crystal/system/unix/sysconf_cpucount.cr)
- [src/crystal/system/unix/sysctl_cpucount.cr](src/crystal/system/unix/sysctl_cpucount.cr)
- [src/crystal/system/unix/time.cr](src/crystal/system/unix/time.cr)
- [src/crystal/system/unix/urandom.cr](src/crystal/system/unix/urandom.cr)
- [src/crystal/system/wasi/cpucount.cr](src/crystal/system/wasi/cpucount.cr)
- [src/crystal/system/wasi/file_descriptor.cr](src/crystal/system/wasi/file_descriptor.cr)
- [src/crystal/system/wasi/socket.cr](src/crystal/system/wasi/socket.cr)
- [src/crystal/system/win32/cpucount.cr](src/crystal/system/win32/cpucount.cr)
- [src/crystal/system/win32/dir.cr](src/crystal/system/win32/dir.cr)
- [src/crystal/system/win32/env.cr](src/crystal/system/win32/env.cr)
- [src/crystal/system/win32/file_descriptor.cr](src/crystal/system/win32/file_descriptor.cr)
- [src/crystal/system/win32/socket.cr](src/crystal/system/win32/socket.cr)
- [src/crystal/system/win32/time.cr](src/crystal/system/win32/time.cr)
- [src/env.cr](src/env.cr)
- [src/errno.cr](src/errno.cr)
- [src/file/error.cr](src/file/error.cr)
- [src/io/file_descriptor.cr](src/io/file_descriptor.cr)
- [src/lib_c/x86_64-freebsd/c/sys/cpuset.cr](src/lib_c/x86_64-freebsd/c/sys/cpuset.cr)
- [src/lib_c/x86_64-freebsd/c/sysctl.cr](src/lib_c/x86_64-freebsd/c/sysctl.cr)
- [src/lib_c/x86_64-netbsd/c/sysctl.cr](src/lib_c/x86_64-netbsd/c/sysctl.cr)
- [src/lib_c/x86_64-openbsd/c/sysctl.cr](src/lib_c/x86_64-openbsd/c/sysctl.cr)
- [src/lib_c/x86_64-windows-msvc/c/delayimp.cr](src/lib_c/x86_64-windows-msvc/c/delayimp.cr)
- [src/lib_c/x86_64-windows-msvc/c/errhandlingapi.cr](src/lib_c/x86_64-windows-msvc/c/errhandlingapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/fileapi.cr](src/lib_c/x86_64-windows-msvc/c/fileapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/ioapiset.cr](src/lib_c/x86_64-windows-msvc/c/ioapiset.cr)
- [src/lib_c/x86_64-windows-msvc/c/minwinbase.cr](src/lib_c/x86_64-windows-msvc/c/minwinbase.cr)
- [src/lib_c/x86_64-windows-msvc/c/processenv.cr](src/lib_c/x86_64-windows-msvc/c/processenv.cr)
- [src/lib_c/x86_64-windows-msvc/c/processthreadsapi.cr](src/lib_c/x86_64-windows-msvc/c/processthreadsapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/winbase.cr](src/lib_c/x86_64-windows-msvc/c/winbase.cr)
- [src/lib_c/x86_64-windows-msvc/c/winnt.cr](src/lib_c/x86_64-windows-msvc/c/winnt.cr)
- [src/socket.cr](src/socket.cr)
- [src/system_error.cr](src/system_error.cr)
- [src/time/instant.cr](src/time/instant.cr)
- [src/winerror.cr](src/winerror.cr)

</details>



This page documents Crystal's platform abstraction layer, primarily through the `Crystal::System` module, and its interaction with C library bindings. Crystal aims to provide a consistent API across different operating systems (Unix-like, Windows, WASI) by abstracting away platform-specific details. This is achieved by defining a common interface in `Crystal::System` and then implementing that interface using target-specific C library bindings found in `src/lib_c`.

Sources:
- [src/prelude.cr:1-97]()
- [src/docs_main.cr:1-26]()

## Crystal::System Abstraction Layer

The `Crystal::System` module provides a high-level, platform-agnostic interface for common system operations. This allows the rest of the Crystal standard library to be written once and function correctly across various operating systems without needing to know the underlying C API differences.

Subsystems such as environment variables (`ENV`) [src/env.cr:44-45](), random number generation [src/crystal/system/random.cr:1-11](), file descriptors (`IO::FileDescriptor`) [src/io/file_descriptor.cr:1-6](), sockets (`Socket`) [src/socket.cr:1-6](), and time operations (`Time`) [src/crystal/system/time.cr:1-10]() delegate directly to `Crystal::System` submodules.

```mermaid
graph TD
    subgraph "Standard Library Facades"
        A[ENV] --> B("Crystal::System::Env")
        C[IO::FileDescriptor] --> D("Crystal::System::FileDescriptor")
        E[Socket] --> F("Crystal::System::Socket")
        G[Time] --> H("Crystal::System::Time")
    end

    subgraph "Platform Dispatch"
        B --> I1{"Target OS"}
        D --> I1
        F --> I1
        H --> I1
    end

    subgraph "Code Entity Space"
        I1 -- "Unix" --> J1("src/crystal/system/unix/file_descriptor.cr")
        I1 -- "Windows" --> J2("src/crystal/system/win32/file_descriptor.cr")
        I1 -- "Unix" --> J3("src/crystal/system/unix/socket.cr")
        I1 -- "Windows" --> J4("src/crystal/system/win32/socket.cr")
    end
```
**Diagram: Crystal::System Dispatcher to Platform Code Entities**

Sources:
- [src/env.cr:44-45]()
- [src/io/file_descriptor.cr:1-6]()
- [src/socket.cr:1-6]()
- [src/crystal/system/unix/file_descriptor.cr:8-15]()
- [src/crystal/system/win32/file_descriptor.cr:9-14]()

### Environment Variables (`Crystal::System::Env`)

The `ENV` module provides a hash-like interface for environment variables [src/env.cr:44-45](). It delegates to `Crystal::System::Env`. Implementations differ by target:
*   **Unix-like systems**: Uses `getenv`, `setenv`, and `unsetenv` from `libc`.
*   **Windows**: Uses `GetEnvironmentVariableW`, `SetEnvironmentVariableW`, and `FreeEnvironmentStringsW` from `kernel32.dll` via `src/lib_c/x86_64-windows-msvc/c/winbase.cr` [src/lib_c/x86_64-windows-msvc/c/winbase.cr:42-45]().

Safety considerations require treating `ENV` as immutable in multi-threaded contexts because POSIX `getenv` and `setenv` implementations are not thread-safe [src/env.cr:28-40]().

Sources:
- [src/env.cr:28-40]()
- [src/env.cr:44-147]()
- [src/lib_c/x86_64-windows-msvc/c/winbase.cr:42-45]()

### File Descriptors and Handles (`Crystal::System::FileDescriptor`)

`IO::FileDescriptor` includes `Crystal::System::FileDescriptor` to abstract low-level file and I/O handles [src/io/file_descriptor.cr:5-6](). 
*   On Unix, `Handle` is defined as an `Int32` representing POSIX file descriptors (`0`, `1`, `2` for stdio) [src/crystal/system/unix/file_descriptor.cr:9-15]().
*   On Windows, `Handle` is an alias for `LibC::UIntPtrT`, wrapping Win32 `HANDLE` references retrieved via `LibC.GetStdHandle` [src/crystal/system/win32/file_descriptor.cr:10-18]().

Methods like `system_read`, `system_write`, `system_seek`, and `system_lock` are implemented separately in `src/crystal/system/unix/file_descriptor.cr` and `src/crystal/system/win32/file_descriptor.cr`. For instance, Windows reads utilize `LibC.ReadFile` [src/crystal/system/win32/file_descriptor.cr:38-38]() or `ConsoleUtils.read` [src/crystal/system/win32/file_descriptor.cr:29-29](), while Unix uses `LibC.read`.

Sources:
- [src/crystal/system/unix/file_descriptor.cr:8-15]()
- [src/crystal/system/win32/file_descriptor.cr:9-18]()
- [src/io/file_descriptor.cr:1-6]()

### Sockets (`Crystal::System::Socket`)

The `Socket` class includes `Crystal::System::Socket` [src/socket.cr:4-6]() to manage network communication across backends.
*   On Unix, `Socket::Handle` is `Int32` [src/crystal/system/unix/socket.cr:8-9](), created via `LibC.socket` with `SOCK_CLOEXEC` flags [src/crystal/system/unix/socket.cr:11-17]().
*   On Windows, `Socket::Handle` is `LibC::SOCKET` [src/crystal/system/win32/socket.cr:5-6](), initialized via Winsock (`WSAStartup`) and created via `LibC.WSASocketW` with `WSA_FLAG_OVERLAPPED` [src/crystal/system/win32/socket.cr:9-12,82-82]().

```mermaid
graph TD
    subgraph "Natural Language: Socket Creation"
        A["Socket.tcp() / TCPSocket.new()"] --> B("Crystal::System::Socket.socket")
    end

    subgraph "Code Entity Space: OS Dispatch"
        B --> C{"Target Flag"}
        C -- "Unix" --> D1("src/crystal/system/unix/socket.cr::LibC.socket")
        C -- "Windows" --> D2("src/crystal/system/win32/socket.cr::LibC.WSASocketW")
    end

    subgraph "Low-Level Descriptors"
        D1 --> E1["Int32 File Descriptor"]
        D2 --> E2["LibC::SOCKET Handle"]
    end
```
**Diagram: Socket Abstraction Mapping to Code Entities**

Sources:
- [src/socket.cr:92-96]()
- [src/crystal/system/unix/socket.cr:8-17]()
- [src/crystal/system/win32/socket.cr:5-12,82-82]()

### Time and Clocks (`Crystal::System::Time`)

Time functions use `Crystal::System::Time` to fetch wall-clock and monotonic time.
*   On Unix, `compute_utc_seconds_and_nanoseconds` invokes `LibC.clock_gettime(LibC::CLOCK_REALTIME, ...)` [src/crystal/system/unix/time.cr:13-17](), and monotonic clocks use `CLOCK_MONOTONIC`, `CLOCK_BOOTTIME`, or `CLOCK_MONOTONIC_RAW` [src/crystal/system/unix/time.cr:22-33]().
*   On Windows, `compute_utc_seconds_and_nanoseconds` invokes `LibC.GetSystemTimePreciseAsFileTime` or `LibC.GetSystemTimeAsFileTime` [src/crystal/system/win32/time.cr:19-27](), and monotonic timers use `LibC.QueryPerformanceCounter` [src/crystal/system/win32/time.cr:61-66]().

Sources:
- [src/crystal/system/unix/time.cr:13-45]()
- [src/crystal/system/win32/time.cr:19-66]()

---

## C Library Bindings (`src/lib_c`)

The `src/lib_c` directory contains target-specific C library bindings (`lib LibC`) required by `prelude.cr` [src/prelude.cr:23](). These definitions map native C functions, structs, enums, and constants into Crystal types.

Sources:
- [src/prelude.cr:23]()

### Error Handling (`Errno`, `WinError`)

Operating system errors are wrapped in platform-specific enums:
*   `Errno`: Wraps POSIX `errno` codes [src/errno.cr:4-22](). `Errno.value` queries `__errno_location` (or equivalent per-platform libc functions) [src/errno.cr:48-66](), and `#message` formats error descriptions using `strerror` or `strerror_r` [src/errno.cr:28-44]().
*   `WinError`: Wraps Windows Win32 error codes and WSA error codes, formatting messages via `LibC.FormatMessageW`.

Sources:
- [src/errno.cr:4-66]()

### Windows-Specific Bindings (`src/lib_c/x86_64-windows-msvc/c/`)

Windows compilation targets rely on modular Win32 API bindings under `src/lib_c/x86_64-windows-msvc/c/`:
*   `winnt.cr`: Defines basic types (`HANDLE`, `BOOLEAN`, `LONG`), memory protection flags, and system structures (`CONTEXT`, `JOBOBJECT_EXTENDED_LIMIT_INFORMATION`) [src/lib_c/x86_64-windows-msvc/c/winnt.cr:3-222]().
*   `winbase.cr`: Exposes kernel functions such as `LibC.FormatMessageA/W`, `LibC.CreateHardLinkW`, and environment block APIs (`GetEnvironmentVariableW`, `GetEnvironmentStringsW`) [src/lib_c/x86_64-windows-msvc/c/winbase.cr:23-45]().

Sources:
- [src/lib_c/x86_64-windows-msvc/c/winnt.cr:3-222]()
- [src/lib_c/x86_64-windows-msvc/c/winbase.cr:23-45]()

---

# Page: Standard Library

# Standard Life / Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/bool_spec.cr](spec/std/bool_spec.cr)
- [spec/std/class_spec.cr](spec/std/class_spec.cr)
- [spec/std/double_spec.cr](spec/std/double_spec.cr)
- [spec/std/kernel_spec.cr](spec/std/kernel_spec.cr)
- [spec/std/object_spec.cr](spec/std/object_spec.cr)
- [spec/std/reference_spec.cr](spec/std/reference_spec.cr)
- [spec/std/signal_spec.cr](spec/std/signal_spec.cr)
- [spec/std/struct_spec.cr](spec/std/struct_spec.cr)
- [spec/support/finalize.cr](spec/support/finalize.cr)
- [spec/support/process-utils-exe.cr](spec/support/process-utils-exe.cr)
- [src/bool.cr](src/bool.cr)
- [src/class.cr](src/class.cr)
- [src/compiler/crystal/codegen/crystal_llvm_builder.cr](src/compiler/crystal/codegen/crystal_llvm_builder.cr)
- [src/compiler/crystal/loader/mingw.cr](src/compiler/crystal/loader/mingw.cr)
- [src/crystal/main.cr](src/crystal/main.cr)
- [src/crystal/system/unix/main.cr](src/crystal/system/unix/main.cr)
- [src/crystal/system/wasi/lib_wasi.cr](src/crystal/system/wasi/lib_wasi.cr)
- [src/crystal/system/wasi/main.cr](src/crystal/system/wasi/main.cr)
- [src/crystal/system/win32/wmain.cr](src/crystal/system/win32/wmain.cr)
- [src/docs_main.cr](src/docs_main.cr)
- [src/empty.cr](src/empty.cr)
- [src/lib_c.cr](src/lib_c.cr)
- [src/nil.cr](src/nil.cr)
- [src/object.cr](src/object.cr)
- [src/prelude.cr](src/prelude.cr)
- [src/reference.cr](src/reference.cr)
- [src/signal.cr](src/signal.cr)
- [src/struct.cr](src/struct.cr)
- [src/union.cr](src/union.cr)
- [src/value.cr](src/value.cr)

</details>



## Purpose and Scope

The Crystal standard library provides the foundational types, data structures, and abstractions that form the building blocks of Crystal programs. It is organized in a layered architecture with clear separation of concerns:

- At the base are core types such as `Object` [src/object.cr:3-3](), `Reference` (for heap-allocated classes) [src/reference.cr:1-15](), `Value` and `Struct` (for stack-allocated types), and special types like `Nil` [src/nil.cr:1-2]() and `Bool`.
- On top of these lie primitive wrappers and text handling (`String`), numeric types, and collection abstractions.
- Higher-level abstractions like enumerables, I/O, concurrency, networking, and process management build on these foundations.
- Utilities such as serialization, logging, testing, and compression complement the core functionality.

This page provides a high-level overview of the standard library's organization and major subsystems. For in-depth technical details and API specifications, see the child pages listed below.

For details, see [Core Types Overview](#5.1), [String and Text Processing](#5.2), [Numeric Types](#5.3), [Collections](#5.4), [I/O Abstractions](#5.5), [File System Operations](#5.6), [Networking and HTTP](#5.7), [Serialization](#5.8), [Concurrency Primitives](#5.9), [Process and System](#5.10), [Security and Cryptography](#5.11), [Time and Date](#5.12), [Testing with Spec](#5.13), [Logging and CLI Utilities](#5.14), and [Compression and Templating](#5.15).

Sources: [src/prelude.cr:23-97](), [src/object.cr:3-3](), [src/reference.cr:1-15](), [src/nil.cr:1-2]()

---

## Architectural Organization

Crystal's standard library is designed in layers where each layer builds upon the preceding primitives, enabling modularity and separation of concerns.

Diagram: Standard Library Layered Architecture
```mermaid
graph TB
    subgraph Layer_1["Layer 1: Primitive Types"]
        Object["class Object (src/object.cr)"]
        Reference["class Reference (src/reference.cr)"]
        Value["class Value (src/value.cr)"]
        Struct["struct Struct (src/struct.cr)"]
        Bool["struct Bool (src/bool.cr)"]
        Nil["struct Nil (src/nil.cr)"]
    end

    subgraph Layer_2["Layer 2: Memory Structures"]
        String["class String (src/string.cr)"]
        SliceT["struct Slice(T) (src/slice.cr)"]
        PointerT["struct Pointer(T) (src/pointer.cr)"]
    end

    subgraph Layer_3["Layer 3: Collection Abstractions"]
        IndexableT["module Indexable(T) (src/indexable.cr)"]
        EnumerableT["module Enumerable(T) (src/enumerable.cr)"]
        IterableT["module Iterable(T) (src/iterable.cr)"]
        IteratorT["module Iterator(T) (src/iterator.cr)"]
    end

    subgraph Layer_4["Layer 4: Collections"]
        ArrayT["class Array(T) (src/array.cr)"]
        HashKV["class Hash(K, V) (src/hash.cr)"]
        SetT["struct Set(T) (src/set.cr)"]
        DequeT["class Deque(T) (src/deque.cr)"]
    end

    subgraph Layer_5["Layer 5: I/O System"]
        IO["abstract class IO (src/io.cr)"]
        File["class File (src/file.cr)"]
        Dir["class Dir (src/dir.cr)"]
    end

    Object --> Reference
    Object --> Value
    Object --> Class["class Class (src/class.cr)"]
    Value --> Struct
    Value --> Nil
    Value --> Bool

    IndexableT -.-> String
    IndexableT -.-> SliceT
    EnumerableT -.-> ArrayT
    EnumerableT -.-> HashKV

    IO --> File
```
Sources: [src/prelude.cr:23-97](), [src/object.cr:3-3](), [src/reference.cr:1-15](), [src/struct.cr:1-8](), [src/nil.cr:1-2]()

---

## Type Hierarchy and Module System

Crystal’s type system centers on a well-defined type hierarchy rooted in `Object` [src/object.cr:3-3](). The main lineage includes:

- **Object**: The root of all objects [src/object.cr:3-3]().
- **Reference**: Base class for heap-allocated classes [src/reference.cr:1-15]().
- **Value**: Base for value types which are copied by value.
- **Struct**: A value type used for stack-allocated data.
- **Nil**: Singleton type representing the absence of a value (`nil`) [src/nil.cr:1-2]().
- **Bool**: Boolean type with values `true` and `false`.
- **Class**: Represents the class objects themselves [src/class.cr:1-1]().

Important behaviors like equality (`==`) [src/object.cr:205-205](), hashing (`hash`) [src/object.cr:273-273](), and inspection (`inspect`) [src/reference.cr:114-114]() are defined in these base types. The macros for defining instance variables and their accessors (`getter`, `setter`, `property`) are provided in `Object` to simplify encapsulation [src/object.cr:5-200](). For detailed inheritance semantics, see [Core Types Overview](#5.1).

Sources: [src/object.cr:3-205](), [src/reference.cr:1-15](), [src/nil.cr:1-2](), [src/class.cr:1-1]()

---

## Property and Accessor Macros

The macros in `Object` facilitate declaring instance variables with getters and setters:

- `getter` defines read-only accessors [src/object.cr:15-15]().
- `setter` defines write accessors [src/object.cr:128-128]().
- `property` defines both getter and setter [src/object.cr:167-167]().

These support type specification, initial values, and lazy initialization via blocks [src/object.cr:83-112](). For detailed property handling, see [Core Types Overview](#5.1).

Sources: [src/object.cr:5-200](), [spec/std/object_spec.cr:245-290]()

---

## Runtime Initialization and Program Entry

Crystal programs start running through a standardized main function defined in the `Crystal` module (`Crystal.main`) [src/crystal/main.cr:79-95](). This function:

- Initializes the garbage collector (`GC.init`) [src/crystal/main.cr:82-82]().
- Sets up runtime components (`Thread.init`, `Fiber.init`, `Crystal::Once.init`) [src/crystal/main.cr:101-103]().
- Invokes user code (`Crystal.main_user_code`) [src/crystal/main.cr:172-174]().
- Runs `at_exit` handlers [src/crystal/main.cr:108-108]().
- Flushes standard output and error [src/crystal/main.cr:115-116]().

Diagram: Program Initialization Flow
```mermaid
sequenceDiagram
    participant C as "fun main (src/crystal/system/unix/main.cr)"
    participant CM as "Crystal.main (src/crystal/main.cr)"
    participant GC as "GC.init"
    participant RT as "Crystal.init_runtime"
    participant UC as "Crystal.main_user_code"
    participant AE as "Crystal::AtExitHandlers.run"

    C->>CM: "main(argc, argv)"
    CM->>GC: "GC.init"
    CM->>RT: "Thread/Fiber/Once.init"
    CM->>UC: "__crystal_main(argc, argv)"
    UC->>CM: "user code executes"
    CM->>AE: "run exit handlers"
    CM-->>C: "status"
```
Sources: [src/crystal/main.cr:79-199](), [src/crystal/system/unix/main.cr:1-10]()

---

## Signals and System Integration

The `Signal` enum provides platform-dependent signal handling [src/signal.cr:49-155](). On POSIX systems, signals are dispatched to the event loop and processed in a dedicated fiber [src/signal.cr:3-7]().

- `Signal#trap` sets a handler for a specific signal [src/signal.cr:110-118]().
- `Signal#reset` restores the OS default action [src/signal.cr:143-145]().
- `Crystal::System::Signal` handles the low-level delivery mechanics.

For process and system details, see [Process and System](#5.10).

Sources: [src/signal.cr:3-155]()

---

## Collection Types Architecture

Collection types implement rich interfaces defined by modules such as `Enumerable(T)` and `Indexable(T)`.

- `Array(T)` is the primary dynamic array type [src/prelude.cr:39-39]().
- `Hash(K, V)` provides key-value mapping [src/prelude.cr:61-61]().
- `Set(T)` stores unique elements [src/prelude.cr:82-82]().
- `Deque(T)` supports double-ended queue operations [src/prelude.cr:50-50]().
- `Slice(T)` is a pointer to a memory region [src/prelude.cr:86-86]().

For detailed usage, see [Collections](#5.4).

Sources: [src/prelude.cr:39-86]()

---

## I/O and System Components

The I/O subsystem is organized around `IO` as the abstract base class [src/prelude.cr:64-64]().

- `File` and `Dir` support file system operations [src/prelude.cr:58-58](), [src/prelude.cr:51-51]().
- `Process` manages child processes, spawning, and environment access [src/prelude.cr:75-75]().
- `Time` provides high-resolution time and date handling [src/prelude.cr:92-92]().

For detailed documentation, see [I/O Abstractions](#5.5), [File System Operations](#5.6), and [Process and System](#5.10).

Sources: [src/prelude.cr:51-92]()

---

# References

- `src/object.cr`
- `src/reference.cr`
- `src/value.cr`
- `src/struct.cr`
- `src/nil.cr`
- `src/bool.cr`
- `src/class.cr`
- `src/prelude.cr`
- `src/crystal/main.cr`
- `src/signal.cr`
- `src/crystal/system/unix/main.cr`
- `spec/std/object_spec.cr`

---

# Page: Core Types Overview

# Core Types Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/bool_spec.cr](spec/std/bool_spec.cr)
- [spec/std/class_spec.cr](spec/std/class_spec.cr)
- [spec/std/double_spec.cr](spec/std/double_spec.cr)
- [spec/std/enum_spec.cr](spec/std/enum_spec.cr)
- [spec/std/json/serialization_spec.cr](spec/std/json/serialization_spec.cr)
- [spec/std/named_tuple_spec.cr](spec/std/named_tuple_spec.cr)
- [spec/std/object_spec.cr](spec/std/object_spec.cr)
- [spec/std/proc_spec.cr](spec/std/proc_spec.cr)
- [spec/std/reference_spec.cr](spec/std/reference_spec.cr)
- [spec/std/struct_spec.cr](spec/std/struct_spec.cr)
- [spec/std/tuple_spec.cr](spec/std/tuple_spec.cr)
- [spec/std/yaml/serialization_spec.cr](spec/std/yaml/serialization_spec.cr)
- [spec/support/finalize.cr](spec/support/finalize.cr)
- [src/big/json.cr](src/big/json.cr)
- [src/big/yaml.cr](src/big/yaml.cr)
- [src/bool.cr](src/bool.cr)
- [src/class.cr](src/class.cr)
- [src/compiler/crystal/codegen/crystal_llvm_builder.cr](src/compiler/crystal/codegen/crystal_llvm_builder.cr)
- [src/compiler/crystal/config.cr](src/compiler/crystal/config.cr)
- [src/enum.cr](src/enum.cr)
- [src/json/from_json.cr](src/json/from_json.cr)
- [src/json/to_json.cr](src/json/to_json.cr)
- [src/named_tuple.cr](src/named_tuple.cr)
- [src/nil.cr](src/nil.cr)
- [src/object.cr](src/object.cr)
- [src/proc.cr](src/proc.cr)
- [src/reference.cr](src/reference.cr)
- [src/struct.cr](src/struct.cr)
- [src/tuple.cr](src/tuple.cr)
- [src/union.cr](src/union.cr)
- [src/value.cr](src/value.cr)
- [src/yaml/from_yaml.cr](src/yaml/from_yaml.cr)
- [src/yaml/to_yaml.cr](src/yaml/to_yaml.cr)

</details>



## Purpose and Scope

This page documents the fundamental root types and value abstractions in Crystal's standard library: `Object` [src/object.cr:3-201](), `Reference` [src/reference.cr:15](), `Value` [src/value.cr:1](), `Struct` [src/struct.cr:1](), `Bool` [src/bool.cr:1](), `Nil` [src/nil.cr:1](), `Tuple` [src/tuple.cr:95](), `NamedTuple` [src/named_tuple.cr:47](), `Proc` [src/proc.cr:102](), and the metaclass `Class` [src/class.cr:1](). These types form the backbone of the Crystal type hierarchy, defining core behaviors for memory management (stack vs. heap), equality semantics, and property definition.

This page serves as the entry point for understanding how Crystal categorizes every entity in the system. For detailed documentation on specific leaf types:
- String methods and UTF-8 handling: see page 5.2 (String and Text Processing)
- Numeric types and arithmetic: see page 5.3 (Numeric Types)
- Collection types (Array, Hash): see page 5.4 (Collections)

Sources: [src/object.cr:3-201](), [src/reference.cr:15](), [src/value.cr:1](), [src/struct.cr:1](), [src/bool.cr:1](), [src/nil.cr:1](), [src/tuple.cr:95](), [src/named_tuple.cr:47](), [src/proc.cr:102](), [src/class.cr:1]()

---

## Core Type Hierarchy

Crystal uses a unified type system where everything is an `Object` [src/object.cr:3-201](). The hierarchy branches primarily based on how data is stored and passed (by value or by reference).

### Type Relationship Diagram
```mermaid
graph TD
    Object["Object (src/object.cr)"]
    Reference["Reference (src/reference.cr)"]
    Value["Value (src/value.cr)"]
    Struct["Struct (src/struct.cr)"]
    Nil["Nil (src/nil.cr)"]
    Bool["Bool (src/bool.cr)"]
    Tuple["Tuple (src/tuple.cr)"]
    NamedTuple["NamedTuple (src/named_tuple.cr)"]
    Proc["Proc (src/proc.cr)"]

    Object --> Reference
    Object --> Value
    Value --> Struct
    Value --> Nil
    Value --> Bool
    Value --> Tuple
    Value --> NamedTuple
    Value --> Proc
```

Sources: [src/object.cr:201](), [src/reference.cr:15-220](), [src/value.cr:1-15](), [src/struct.cr:1-137](), [src/bool.cr:1-23](), [src/tuple.cr:1-240](), [src/named_tuple.cr:1-208](), [src/proc.cr:1-236]()

---

## Object — The Root of All Types

`Object` is the root of the Crystal type hierarchy. Every type derives, directly or indirectly, from `Object` [src/object.cr:3-201]().

### Universal Interface

`Object` defines a base interface that includes:

| Method | Description | Implementation Notes |
|--------|-------------|---------------------|
| `==(other)` | Abstract equality method that subclasses must override [src/object.cr:205]() | Must be implemented to define semantic equality |
| `!=` | Defined as `!(self == other)` by default [src/object.cr:212-214]() | Can be overridden for efficient inequality |
| `===` | Used in `case` expressions; defaults to calling `==` [src/object.cr:248-250]() | Subclasses like `Regex` override for pattern matching |
| `=~` | Pattern match method; returns `nil` by default [src/object.cr:256-258]() | Overridden in `Regex` and `String` for regex matching |
| `hash(hasher)` | Abstract method for contributing to a hash accumulator [src/object.cr:273-274]() | Use macro `def_hash` for generating hash implementations |
| `hash()` | Returns a `UInt64` hash value computed via `Crystal::Hasher` [src/object.cr:276-281]() | Must obey that equal objects have the same hash |

### Property Macros

For ease of defining instance and class variables along with accessor methods, `Object` provides macros declared in `object/properties.cr` and required here [src/object.cr:1]().

- **`getter`**: defines immutable accessors with optional type and initial value. Supports lazy initialization with a block [src/object.cr:83-112]().
- **`setter`**: defines write accessors [src/object.cr:128-160]().
- **`property`**: combines getter and setter [src/object.cr:167-197]().

For example, `getter name : String` generates an `@name : String` instance variable and a `name` method returning it [src/object.cr:48-75]().

Sources: [src/object.cr:1-201](), [src/object.cr:205-314]()

---

## Reference vs. Value Types

Crystal distinguishes types by how values are stored, passed, and managed: reference types (`Reference`) and value types (`Value` and its derivatives).

### `Reference`

- Base class for user-defined classes without an explicit superclass [src/reference.cr:1-7]().
- Instances allocated on the **heap** [src/reference.cr:12-14]().
- Passing by **pointer**: assignments and method passes copy references to the object [src/reference.cr:9-10]().
- Equality (`==`) by default checks identity via `object_id` [src/reference.cr:60-73]().
- `unsafe_construct` allows in-place construction at a specific address, decoupling allocation from initialization [src/reference.cr:53-57]().
- Provides `dup` for shallow copies using `Void*.copy_from` [src/reference.cr:84-95]().

### `Value`

- Base for types passed by **value** (copied bitwise on assignment) [src/value.cr:1-15]().
- Usually allocated on the **stack**.
- Custom user-defined value types derive from `Struct` [src/struct.cr:1-137]().
- Structs define equality by field-wise comparison rather than identity [src/struct.cr:66-76]().

Sources: [src/reference.cr:1-95](), [src/value.cr:1-15](), [src/struct.cr:1-137]()

---

## Stack-Allocated Sequences and Mappings

### Tuple

- A `Tuple` is a fixed-size, immutable, stack-allocated sequence of values [src/tuple.cr:1-2]().
- Elements can have different types, known at compile time [src/tuple.cr:4-5]().
- Indexing with integer literals provides precise types; indexing with variables returns a union type [src/tuple.cr:18-26]().
- Created via literals `{1, "a"}` or `Tuple.new` [src/tuple.cr:95-130]().

### NamedTuple

- `NamedTuple` is a fixed-size, immutable, stack-allocated mapping of `Symbol` keys to values [src/named_tuple.cr:1-5]().
- Keys and their associated types are known at compile time [src/named_tuple.cr:5]().
- Supports runtime conversion from `Hash` via `from(hash)` with type casting [src/named_tuple.cr:91-126]().

### Collection Abstractions Diagram
```mermaid
graph LR
    TupleLiteral["Tuple literal {1, \"hello\", 'x'} (src/tuple.cr)"]
    TupleNew["Tuple.new(*args : *T) (src/tuple.cr)"]
    TupleIndexing["Tuple#[index : Int] (src/tuple.cr)"]
    NamedTupleLiteral["NamedTuple literal {name: String} (src/named_tuple.cr)"]
    NamedTupleNew["NamedTuple.new(**options) (src/named_tuple.cr)"]
    NamedTupleKeyAccess["NamedTuple#[key] (src/named_tuple.cr)"]

    TupleLiteral --> TupleIndexing
    TupleNew --> TupleIndexing

    NamedTupleLiteral --> NamedTupleKeyAccess
    NamedTupleNew --> NamedTupleKeyAccess
```

Sources: [src/tuple.cr:1-240](), [src/named_tuple.cr:1-208]()

---

## Proc - Function Pointers

A `Proc` represents a function pointer with an optional context (closure data) [src/proc.cr:1-2]().

- Internally represented as a pair of pointers: `{function_pointer, closure_data}` [src/proc.cr:186-190]().
- `closure?` returns true if `closure_data` is not null [src/proc.cr:182-184]().
- Supports partial application via `partial(*args)` [src/proc.cr:143-159]().
- Equality compares both the function pointer and the closure data [src/proc.cr:192-194]().

Sources: [src/proc.cr:1-236]()

---

## Class and Metadata

`Class` represents the metaclass of all Crystal types [src/class.cr:1]().

### Class Identity Diagram
```mermaid
graph LR
    Instance["Object instance (src/object.cr)"]
    Klass["Class instance (src/class.cr)"]
    TypeID["crystal_type_id method (src/class.cr)"]
    Cast["Class#cast(other) (src/class.cr)"]

    Instance -- ".class" --> Klass
    Klass -- "==" --> TypeID
    Klass -- "cast(other)" --> Cast
```

- **Comparison**: `==` compares the `crystal_type_id` [src/class.cr:17-19]().
- **Inheritance**: Supports `<` and `>` for checking hierarchy at runtime [src/class.cr:29-61]().
- **Casting**: `cast(other)` uses `as` to perform runtime type conversion [src/class.cr:131-133]().

Sources: [src/class.cr:1-171]()

---

## Core Type Relationships Table

| Type          | Allocation         | Passing Semantics        | Equality & Identity                           |
|---------------|--------------------|-------------------------|----------------------------------------------|
| `Reference`   | Heap               | Reference (Pointer)     | Identity by `object_id` [src/reference.cr:71-73]()        |
| `Struct`      | Stack              | Value (Copy)            | Structural equality by fields [src/struct.cr:66-76]()    |
| `Tuple`       | Stack              | Value (Copy)            | Element-wise equality [src/tuple.cr:97]()                |
| `Proc`        | Stack              | Value (Pointer pair)    | Pointers + Closure match [src/proc.cr:192-194]()        |
| `Nil`         | Singleton          | Value                   | Singleton instance [src/nil.cr:44-60]()                   |
| `Bool`        | Primitive          | Value                   | true/false [src/bool.cr:1-23]()                           |

Sources: [src/reference.cr:15-220](), [src/struct.cr:1-137](), [src/nil.cr:44-60](), [src/bool.cr:1-23](), [src/tuple.cr:1-240](), [src/proc.cr:1-236]()

---

# Page: String and Text Processing

# String and Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_grapheme_break_specs.cr](scripts/generate_grapheme_break_specs.cr)
- [scripts/generate_grapheme_properties.cr](scripts/generate_grapheme_properties.cr)
- [scripts/generate_html_entities.cr](scripts/generate_html_entities.cr)
- [scripts/generate_unicode_data.cr](scripts/generate_unicode_data.cr)
- [scripts/grapheme_properties.ecr](scripts/grapheme_properties.ecr)
- [scripts/html_entities.ecr](scripts/html_entities.ecr)
- [scripts/unicode_data.ecr](scripts/unicode_data.ecr)
- [spec/std/base64_spec.cr](spec/std/base64_spec.cr)
- [spec/std/benchmark_spec.cr](spec/std/benchmark_spec.cr)
- [spec/std/char/reader_spec.cr](spec/std/char/reader_spec.cr)
- [spec/std/char_spec.cr](spec/std/char_spec.cr)
- [spec/std/float_printer/ryu_printf_spec.cr](spec/std/float_printer/ryu_printf_spec.cr)
- [spec/std/float_printer/ryu_printf_test_cases.cr](spec/std/float_printer/ryu_printf_test_cases.cr)
- [spec/std/html_spec.cr](spec/std/html_spec.cr)
- [spec/std/humanize_spec.cr](spec/std/humanize_spec.cr)
- [spec/std/regex/match_data_spec.cr](spec/std/regex/match_data_spec.cr)
- [spec/std/regex_spec.cr](spec/std/regex_spec.cr)
- [spec/std/sprintf_spec.cr](spec/std/sprintf_spec.cr)
- [spec/std/string/grapheme_break_spec.cr](spec/std/string/grapheme_break_spec.cr)
- [spec/std/string/grapheme_spec.cr](spec/std/string/grapheme_spec.cr)
- [spec/std/string/spec_helper.cr](spec/std/string/spec_helper.cr)
- [spec/std/string_scanner_spec.cr](spec/std/string_scanner_spec.cr)
- [spec/std/string_spec.cr](spec/std/string_spec.cr)
- [spec/std/symbol_spec.cr](spec/std/symbol_spec.cr)
- [spec/wasm32_std_spec.cr](spec/wasm32_std_spec.cr)
- [src/base64.cr](src/base64.cr)
- [src/benchmark.cr](src/benchmark.cr)
- [src/benchmark/bm.cr](src/benchmark/bm.cr)
- [src/benchmark/ips.cr](src/benchmark/ips.cr)
- [src/char.cr](src/char.cr)
- [src/char/reader.cr](src/char/reader.cr)
- [src/crystal/small_deque.cr](src/crystal/small_deque.cr)
- [src/crystal/value_with_finalizer.cr](src/crystal/value_with_finalizer.cr)
- [src/float/printer/ryu_printf.cr](src/float/printer/ryu_printf.cr)
- [src/float/printer/ryu_printf_table.cr](src/float/printer/ryu_printf_table.cr)
- [src/html.cr](src/html.cr)
- [src/html/entities.cr](src/html/entities.cr)
- [src/humanize.cr](src/humanize.cr)
- [src/regex.cr](src/regex.cr)
- [src/regex/engine.cr](src/regex/engine.cr)
- [src/regex/lib_pcre.cr](src/regex/lib_pcre.cr)
- [src/regex/lib_pcre2.cr](src/regex/lib_pcre2.cr)
- [src/regex/match_data.cr](src/regex/match_data.cr)
- [src/regex/pcre.cr](src/regex/pcre.cr)
- [src/regex/pcre2.cr](src/regex/pcre2.cr)
- [src/string.cr](src/string.cr)
- [src/string/formatter.cr](src/string/formatter.cr)
- [src/string/grapheme.cr](src/string/grapheme.cr)
- [src/string/grapheme/grapheme.cr](src/string/grapheme/grapheme.cr)
- [src/string/grapheme/properties.cr](src/string/grapheme/properties.cr)
- [src/string_scanner.cr](src/string_scanner.cr)
- [src/symbol.cr](src/symbol.cr)
- [src/unicode/data.cr](src/unicode/data.cr)
- [src/unicode/unicode.cr](src/unicode/unicode.cr)

</details>



## Purpose and Scope

This document covers Crystal's text and symbol processing subsystems, centering on `String`, `Char`, `Symbol`, `Char::Reader`, `Regex`, `String::Formatter` (`sprintf`), Unicode support, HTML/Base64 escaping, and `String::Scanner`. A `String` in Crystal is an immutable sequence of UTF-8 characters, providing comprehensive facilities for text manipulation, conversion, and analysis. The implementation prioritizes resilience, allowing for invalid UTF-8 sequences by treating them as the Unicode replacement character (U+FFFD).

Sources: [src/string.cr:8-144](), [src/char.cr:4-43](), [src/regex.cr:4-158](), [src/base64.cr:1-189]()

## String Representation and Architecture

### Core Design

Crystal's `String` type is implemented as an immutable sequence of UTF-8 bytes. Unlike languages using UTF-16, Crystal uses UTF-8 internally, optimizing space for ASCII text and aligning with web standards.

**String Memory Layout**

The `String` class stores character data inline starting at offset `@c`. The `HEADER_SIZE` constant defines the byte offset to the first character byte. [src/string.cr:150-151]()

Title: String Memory Structure
```mermaid
graph TD
    StringClass["StringClass"]
    StringInstance["StringInstance"]

    StringClass -- "inherits_from" --> Reference["Reference"]
    StringInstance -- "contains" --> Header["bytesize_and_length"]
    StringInstance -- "contains" --> Data["c_char_data"]

    Header -- "byte_count" --> Bytesize["ActualByteLength"]
    Header -- "character_count" --> Length["UTF8CodepointCount"]

    Data -- "inline_storage" --> CharData["UTF8EncodedBytesNullTerminated"]
```
Sources: [src/string.cr:147-151]()

### UTF-8 Handling and Resilience

Strings handle UTF-8 encoding gracefully. If a string is created from invalid byte sequences (e.g., via `String.new(Bytes)`), no exception is raised. Instead, methods like `#chars` interpret offending bytes as the Unicode replacement character `U+FFFD` (`REPLACEMENT`). [src/string.cr:100-144]()

Title: UTF-8 Decoding Logic
```mermaid
graph TD
    InputBytes[("InputByteSequence")]

    subgraph CharReaderEntity["Char::Reader"]
        DecodeChar["Char::Reader.decode_current_char"]
        UTF8Validation["Unicode.valid?"]
        CodePointExtraction["ExtractUnicodeCodepoint"]
    end

    InputBytes --> DecodeChar
    DecodeChar --> UTF8Validation

    UTF8Validation -- "Valid" --> CodePointExtraction
    UTF8Validation -- "Invalid" --> ReplacementChar["Char::REPLACEMENT"]

    CodePointExtraction --> OutputChar[("CharCodepoint")]
    ReplacementChar --> OutputChar
```
Sources: [src/string.cr:100-144](), [src/char.cr:56-57](), [src/char/reader.cr:137-177]()

## Char, Symbol, and Char::Reader

### Char and Symbol Representation
A `Char` represents a single Unicode code point and occupies 32 bits [src/char.cr:4-5]`. A `Symbol` represents an interned string, typically used as an identifier or hash key, providing fast comparison semantics.

Title: Natural Language Text to Code Entities
```mermaid
graph LR
    NLChar["UserPerceivedChar"] --> CharClass["Char (src/char.cr)"]
    NLSym["IdentifierSymbol"] --> SymbolClass["Symbol (src/symbol.cr)"]
    NLText["TextStream"] --> ReaderClass["Char::Reader (src/char/reader.cr)"]
```
Sources: [src/char.cr:4-43](), [src/symbol.cr:1-50](), [src/char/reader.cr:37-45]()

### Char::Reader Iteration
The `Char::Reader` struct provides zero-allocation character iteration over strings or raw byte slices (`Bytes`) [src/char/reader.cr:37-45]`. It maintains state including current byte position (`@pos`), current character (`@current_char`), and character width (`@current_char_width`) [src/char/reader.cr:56-76]`.

Sources: [src/char/reader.cr:1-177]()

## String Creation and Construction

### Construction Methods

Crystal provides several ways to instantiate strings, ranging from literals to low-level pointer-based constructors.

Title: String Construction Paths
```mermaid
graph TD
    Methods["StringConstructionMethods"]

    Methods --> Literal["StringLiterals"]
    Methods --> FromBytes["String.new_from_bytes"]
    Methods --> FromPtr["String.new_from_pointer"]
    Methods --> FromCapacity["String.new_with_capacity"]
    Methods --> Build["String.build"]
    Methods --> FromEncoding["String.new_with_encoding"]

    Literal --> Result["ImmutableString"]
    FromBytes --> Result
    FromPtr --> Result
    FromCapacity --> Result
    Build --> Result
    FromEncoding --> Result
```
Sources: [src/string.cr:157-310]()

**Key Construction APIs:**

| Method                          | Purpose                                   | Safety                          |
|--------------------------------|-------------------------------------------|--------------------------------|
| `String.new(slice : Bytes)`     | Copy bytes from slice                      | Safe [src/string.cr:174-182]()  |
| `String.new(chars : UInt8*)`    | Copy from null-terminated pointer         | Unsafe [src/string.cr:216-219]()|
| `String.new(capacity, &block)`  | Preallocate and yield buffer               | Safe [src/string.cr:292-310]()  |
| `String.build(capacity, &block)`| Build using `String::Builder`               | Safe [src/string.cr:197-199]()  |
| `String.new(bytes, encoding)`   | Transcode from given encoding              | Safe [src/string.cr:196-200]()  |

Sources: [src/string.cr:157-310]()

## String Indexing and Slicing

### Indexing Operations

Crystal supports indexing by character index, ranges, and regular expressions. Character indexing is O(n) because it must traverse UTF-8 codepoints via `Char::Reader`. Byte slicing (`byte_slice`) provides O(1) slicing for ASCII strings.

Sources: [spec/std/string_spec.cr:7-256](), [src/char/reader.cr:1-54]()

## Regular Expressions

Crystal's `Regex` class provides pattern matching backed by PCRE2 [src/regex.cr:83-84]`. 

Title: Regex Matching Process
```mermaid
graph TD
    InputString["InputString"]
    RegexPattern["RegexPattern"]

    subgraph RegexEngine["Regex::PCRE2"]
        PCRE2["LibPCRE2"]
        JITCompilation["LibPCRE2.jit_compile"]
        MatchFunction["LibPCRE2.match"]
    end

    RegexPattern --> PCRE2
    PCRE2 --> JITCompilation
    InputString --> MatchFunction
    MatchFunction --> MatchData["Regex::MatchData"]
```
Sources: [src/regex.cr:1-158](), [src/regex/pcre2.cr:1-47](), [src/regex/match_data.cr:1-189]()

### MatchData
The `Regex::MatchData` struct encapsulates capture groups, providing access via integer indices or named groups [src/regex/match_data.cr:1-189]`.

Sources: [src/regex/match_data.cr:1-189]()

## Text Formatting and sprintf (`String::Formatter`)

The `String::Formatter` struct implements formatting logic for `sprintf` and string interpolation formatting directives [src/string/formatter.cr:4-50]`. It supports sequential, numbered (`%1$s`), and named (`%{key}`) arguments.

Sources: [src/string/formatter.cr:4-248]()

## Unicode Support and Case Operations

Case transformations (`#upcase`, `#downcase`, `#titlecase`) are fully Unicode-aware, utilizing lookup tables generated from Unicode character property data [src/unicode/unicode.cr:1-37](), [src/unicode/data.cr:1-162]().

Sources: [src/unicode/unicode.cr:1-37](), [src/unicode/data.cr:1-162]()

## HTML, Base64 Escaping, and String Scanning

### Escaping and Encoding
- **HTML Escaping**: `HTML.escape` and `HTML.unescape` handle special entity transformations [src/html.cr:1-27]().
- **Base64 Encoding**: The `Base64` module provides RFC 2045 and RFC 4648 encoding and decoding (`encode`, `strict_encode`, `urlsafe_encode`, `decode`) [src/base64.cr:1-189]().

### String Scanning
- **StringScanner**: `String::Scanner` provides efficient pattern scanning and string tokenization over an underlying string.

Sources: [src/base64.cr:1-189](), [src/html.cr:1-27](), [src/string_scanner.cr:1-50]()

---

## Summary Table of Key Components

| Component                   | Description                                                    | File/Loc                           |
|-----------------------------|----------------------------------------------------------------|-----------------------------------|
| `String` class               | Immutable UTF-8 encoded string representation                  | [src/string.cr:8-310]()           |
| `Char` struct               | Unicode code point (32 bits)                                   | [src/char.cr:4-43]()              |
| `Symbol` class              | Interned identifier string                                     | [src/symbol.cr:1-50]()            |
| `Char::Reader`              | Zero-allocation character iterator                             | [src/char/reader.cr:37-45]()      |
| `Regex` class                | Regular expression matching using PCRE2                        | [src/regex.cr:1-158]()            |
| `String::Formatter`         | Formatted text generation (`sprintf`)                          | [src/string/formatter.cr:4-50]()  |
| Unicode Support             | Case conversions and property checks                           | [src/unicode/unicode.cr:1-37]()   |
| Base64 module               | RFC-compliant base64 encoding/decoding                         | [src/base64.cr:1-157]()            |
| HTML module                 | HTML entity escaping and unescaping                            | [src/html.cr:1-27]()               |
| `String::Scanner`           | Text parsing and scanning utility                              | [src/string_scanner.cr:1-50]()    |

Sources: [src/string.cr](), [src/char.cr](), [src/symbol.cr](), [src/regex.cr](), [src/base64.cr](), [src/html.cr]()

---

# Page: Numeric Types

# Numeric Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/sdl/sdl/lib_sdl.cr](samples/sdl/sdl/lib_sdl.cr)
- [spec/std/big/big_decimal_spec.cr](spec/std/big/big_decimal_spec.cr)
- [spec/std/big/big_float_spec.cr](spec/std/big/big_float_spec.cr)
- [spec/std/big/big_int_spec.cr](spec/std/big/big_int_spec.cr)
- [spec/std/big/big_rational_spec.cr](spec/std/big/big_rational_spec.cr)
- [spec/std/comparable_spec.cr](spec/std/comparable_spec.cr)
- [spec/std/complex_spec.cr](spec/std/complex_spec.cr)
- [spec/std/float_spec.cr](spec/std/float_spec.cr)
- [spec/std/int_spec.cr](spec/std/int_spec.cr)
- [spec/std/math_spec.cr](spec/std/math_spec.cr)
- [spec/std/number_spec.cr](spec/std/number_spec.cr)
- [spec/std/range_spec.cr](spec/std/range_spec.cr)
- [src/big.cr](src/big.cr)
- [src/big/big_decimal.cr](src/big/big_decimal.cr)
- [src/big/big_float.cr](src/big/big_float.cr)
- [src/big/big_int.cr](src/big/big_int.cr)
- [src/big/big_rational.cr](src/big/big_rational.cr)
- [src/big/lib_gmp.cr](src/big/lib_gmp.cr)
- [src/comparable.cr](src/comparable.cr)
- [src/complex.cr](src/complex.cr)
- [src/float.cr](src/float.cr)
- [src/int.cr](src/int.cr)
- [src/math/libm.cr](src/math/libm.cr)
- [src/math/math.cr](src/math/math.cr)
- [src/number.cr](src/number.cr)
- [src/range.cr](src/range.cr)

</details>



## Purpose and Scope

This document details Crystal's numeric type system, including integer and floating-point types, their operations, conversions, and formatting. It covers the `Number`, `Int`, and `Float` type hierarchies and their concrete implementations, the `Math` module, the `Complex` numbers support, float printing algorithms, and arbitrary-precision numeric types like `BigInt`, `BigFloat`, `BigDecimal`, and `BigRational`.

For text processing, see [String and Text Processing](5.2). For collection types storing numbers, see [Collections](5.4).

Sources: [src/number.cr:1-6](), [src/int.cr:1-71](), [src/float.cr:1-40]()

---

## Type Hierarchy

Crystal's numeric types form a type hierarchy rooted at the `Number` struct defined in `src/number.cr` [src/number.cr:2-2]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        src_number_cr["src/number.cr:Number"]
        src_int_cr["src/int.cr:Int"]
        src_float_cr["src/float.cr:Float"]
        src_big_int_cr["src/big/big_int.cr:BigInt"]
        src_big_float_cr["src/big/big_float.cr:BigFloat"]
        src_big_decimal_cr["src/big/big_decimal.cr:BigDecimal"]
        src_big_rational_cr["src/big/big_rational.cr:BigRational"]
    end

    src_number_cr --> src_int_cr
    src_number_cr --> src_float_cr
    src_number_cr --> src_big_decimal_cr
    src_number_cr --> src_big_rational_cr
    src_int_cr --> src_big_int_cr
    src_float_cr --> src_big_float_cr
```

**Diagram Title:** Numeric Type Hierarchy to Source File Mapping

Sources: [src/number.cr:1-6](), [src/int.cr:1-71](), [src/float.cr:1-40](), [src/big/big_int.cr:10-10](), [src/big/big_decimal.cr:19-19](), [src/big/big_float.cr:9-9](), [src/big/big_rational.cr:11-11]()

---

## Number Base Type

The `Number` struct acts as the top-level type for all numeric values, incorporating `Comparable(Number)` and `Steppable` [src/number.cr:2-4]().

| Method | Description |
|--------|-------------|
| `Number.zero` | Returns value `0` in the target type [src/number.cr:14-16]() |
| `Number.additive_identity` | Returns additive identity (`0`) [src/number.cr:26-28]() |
| `Number.multiplicative_identity` | Returns multiplicative identity (`1`) [src/number.cr:38-40]() |
| `#abs` | Returns absolute value [src/number.cr:182-184]() |
| `#abs2` | Returns square of the value (`self * self`) [src/number.cr:192-194]() |
| `#sign` | Returns sign as `Int32` (-1, 0, or 1) [src/number.cr:206-208]() |
| `#divmod(number)` | Returns `{quotient, modulus}` using floored division [src/number.cr:217-219]() |

`Number` also provides macros for building arrays, slices, and static arrays with automatic casting (`[]`, `slice`, `static_array`) [src/number.cr:86-147]().

Sources: [src/number.cr:1-247]()

---

## Integer Types

### Type Variants and Ranges

Crystal provides five signed (`Int8`, `Int16`, `Int32`, `Int64`, `Int128`) and five unsigned (`UInt8`, `UInt16`, `UInt32`, `UInt64`, `UInt128`) integer types [src/int.cr:1-70]().

Sources: [src/int.cr:1-32]()

### Integer Literals

Literals support binary (`0b`), octal (`0o`), and hexadecimal (`0x`) prefixes, optional type suffixes (`_i8`, `_u64`, etc.), and readability underscores [src/int.cr:8-66]().

Sources: [src/int.cr:8-66]()

---

## Floating Point Types

### Float32 and Float64

Crystal implements IEEE 754 floating-point standards via `Float32` (binary32) and `Float64` (binary64) [src/float.cr:5-10]().

| Constant | Float32 Value | Float64 Value |
|----------|---------------|---------------|
| `NAN` | `0_f32 / 0_f32` | `0_f64 / 0_f64` [src/float.cr:116-116]() |
| `INFINITY` | `1_f32 / 0_f32` | `1_f64 / 0_f64` [src/float.cr:117-117]() |
| `EPSILON` | `1.19209290e-07_f32` | `2.2204460492503131e-16_f64` [src/float.cr:123-123]() |

Sources: [src/float.cr:5-142]()

---

## Math Module

The `Math` module provides standard mathematical functions (trigonometric, logarithmic, exponential, etc.) implemented across floating-point types, bridging platform math libraries (`libm`).

Sources: [src/math/math.cr:1-1](), [src/math/libm.cr:1-1]()

---

## Arbitrary Precision Types (Big Numbers)

Arbitrary precision numerics are provided in the `big` require target, interfacing with GMP/MPIR via C bindings in `src/big/lib_gmp.cr` [src/big/lib_gmp.cr:1-189]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        BigInt["src/big/big_int.cr:BigInt"]
        BigFloat["src/big/big_float.cr:BigFloat"]
        BigDecimal["src/big/big_decimal.cr:BigDecimal"]
        BigRational["src/big/big_rational.cr:BigRational"]
        LibGMP["src/big/lib_gmp.cr:LibGMP"]
    end

    BigInt -->|wraps MPZ| LibGMP
    BigFloat -->|wraps MPF| LibGMP
    BigRational -->|wraps MPQ| LibGMP
    BigDecimal -->|composes| BigInt
```

**Diagram Title:** Big Numerics to LibGMP Architecture

Sources: [src/big/big_int.cr:10-135](), [src/big/big_float.cr:4-72](), [src/big/big_decimal.cr:9-159](), [src/big/lib_gmp.cr:15-189]()

---

## Arithmetic Operations

- **Floored Division (`//`)**: Rounded toward negative infinity [src/int.cr:91-118]().
- **Truncated Division (`tdiv`)**: Rounded toward zero [src/int.cr:120-144]().
- **Modulus (`%`)**: Sign matches the divisor (floored) [src/int.cr:200-213]().
- **Remainder (`remainder`)**: Sign matches the dividend (truncated) [src/int.cr:220-230]().
- **Bitwise Operators**: `~`, `&`, `\|`, `^`, `<<`, `>>` [src/int.cr:87-89]()

Sources: [src/int.cr:91-257](), [src/float.cr:48-100]()

---

## Type Conversions

Conversions support checked operations (raising `OverflowError`) and unchecked operations (wrapping around silently via methods ending with `!`) [spec/std/int_spec.cr:162-242]().

Sources: [src/int.cr:713-839](), [spec/std/int_spec.cr:162-242]()

---

## Complex Numbers

The `Complex` struct represents numbers in `a + bi` form using `Float64` for components [src/complex.cr:1-22](). It defines arithmetic, polar conversion (`#polar`), absolute value (`#abs`), and conjugation (`#conj`) [src/complex.cr:103-196]().

Sources: [src/complex.cr:1-259]()

---

## Number Formatting and Float Printing Pipeline

Float printing relies on algorithms located under `src/float/printer/`, including Dragonbox, Grisu3, and Hexfloat formatters for accurate shortest representation formatting [src/float/printer.cr:1-10]().

Sources: [src/float/printer.cr:1-10](), [src/float.cr:199-203]()

---

# Page: Collections

# Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/array_spec.cr](spec/std/array_spec.cr)
- [spec/std/bit_array_spec.cr](spec/std/bit_array_spec.cr)
- [spec/std/comparable_spec.cr](spec/std/comparable_spec.cr)
- [spec/std/complex_spec.cr](spec/std/complex_spec.cr)
- [spec/std/deque_spec.cr](spec/std/deque_spec.cr)
- [spec/std/enumerable_spec.cr](spec/std/enumerable_spec.cr)
- [spec/std/float_spec.cr](spec/std/float_spec.cr)
- [spec/std/hash_spec.cr](spec/std/hash_spec.cr)
- [spec/std/indexable_spec.cr](spec/std/indexable_spec.cr)
- [spec/std/int_spec.cr](spec/std/int_spec.cr)
- [spec/std/iterator_spec.cr](spec/std/iterator_spec.cr)
- [spec/std/number_spec.cr](spec/std/number_spec.cr)
- [spec/std/pointer_spec.cr](spec/std/pointer_spec.cr)
- [spec/std/range_spec.cr](spec/std/range_spec.cr)
- [spec/std/set_spec.cr](spec/std/set_spec.cr)
- [spec/std/slice_spec.cr](spec/std/slice_spec.cr)
- [spec/std/static_array_spec.cr](spec/std/static_array_spec.cr)
- [src/array.cr](src/array.cr)
- [src/bit_array.cr](src/bit_array.cr)
- [src/comparable.cr](src/comparable.cr)
- [src/complex.cr](src/complex.cr)
- [src/deque.cr](src/deque.cr)
- [src/enumerable.cr](src/enumerable.cr)
- [src/float.cr](src/float.cr)
- [src/hash.cr](src/hash.cr)
- [src/indexable.cr](src/indexable.cr)
- [src/int.cr](src/int.cr)
- [src/iterable.cr](src/iterable.cr)
- [src/iterator.cr](src/iterator.cr)
- [src/number.cr](src/number.cr)
- [src/pointer.cr](src/pointer.cr)
- [src/range.cr](src/range.cr)
- [src/set.cr](src/set.cr)
- [src/slice.cr](src/slice.cr)
- [src/static_array.cr](src/static_array.cr)

</details>



## Purpose and Scope

This page documents Crystal's collection types and their interfaces. Collections are data structures that store and organize multiple elements, providing methods for traversal, search, modification, and transformation. This page covers the core collection types (`Array`, `Hash`, `Set`, `Deque`, `Slice`, `Pointer`, `BitArray`, `Range`) and the common interfaces they implement (`Enumerable`, `Indexable`, `Iterator`, `Iterable`).

---

## Collection Type Hierarchy

The collection system is organized around several key modules and concrete types. The type hierarchy distinguishes between indexed collections, associative collections, and sequential iteration interfaces.

Title: Collection Module and Class Hierarchy
```mermaid
graph TD
    Enumerable["Enumerable(T)"]
    Iterable["Iterable(T)"]
    Iterator["Iterator(T)"]
    Indexable["Indexable(T)"]
    IndexableMutable["Indexable::Mutable(T)"]
    
    Array["Array(T)"]
    Hash["Hash(K, V)"]
    Set["Set(T)"]
    Deque["Deque(T)"]
    Slice["Slice(T)"]
    Range["Range(B, E)"]
    StaticArray["StaticArray(T, N)"]
    BitArray["BitArray"]
    Pointer["Pointer(T)"]
    
    Enumerable --> Iterable
    Enumerable --> Indexable
    Indexable --> IndexableMutable
    Iterable --> Iterator
    
    IndexableMutable --> Array
    IndexableMutable --> Slice
    IndexableMutable --> Deque
    IndexableMutable --> StaticArray
    IndexableMutable --> BitArray
    
    Enumerable --> Hash
    Iterable --> Hash
    Enumerable --> Set
    Iterable --> Set
    Enumerable --> Range
    
    Set -.->|"wraps"| Hash
    Slice -.->|"wraps"| Pointer
    Array -.->|"uses"| Pointer
    Hash -.->|"uses"| Pointer
```

Sources: `Array` [src/array.cr:48-50](), `Hash` [src/hash.cr:35-37](), `Set` [src/set.cr:24-26](), `Slice` [src/slice.cr:13-15](), `Enumerable` [src/enumerable.cr:29-30](), `Iterator` [src/iterator.cr:114-115]()

---

## Core Collection Interfaces

### Enumerable Module

`Enumerable(T)` provides collection classes with traversal, searching, filtering, and querying methods. Included types must provide an `each` method that yields successive members [src/enumerable.cr:1-5]().

**Key Characteristics:**
- **Eager evaluation**: Most search and filter methods traverse an Enumerable eagerly, producing an `Array` [src/enumerable.cr:26-28]().
- **Predicate methods**: `all?`, `any?`, and `none?` support blocks, patterns (using `===`), or default truthiness [src/enumerable.cr:52-122]().
- **Element transformations**: `compact_map` runs a block and removes `nil` values [src/enumerable.cr:243-258]().
- **Chunking**: Groups consecutive elements based on the return value of a block [src/enumerable.cr:124-146](). Special keys `Enumerable::Chunk::Drop` and `Enumerable::Chunk::Alone` control chunking behavior [src/enumerable.cr:148-154]().
- **Error classes**: `EmptyError` and `NotFoundError` handle specific failure states during querying [src/enumerable.cr:30-40]().

Sources: [src/enumerable.cr:1-245](), [spec/std/enumerable_spec.cr:53-238]()

### Indexable Module

`Indexable(T)` provides integer-indexed random access. Types must implement `size` and `unsafe_fetch(index)` [src/indexable.cr:1-14]().
- `Indexable::Mutable(T)` extends this with mutation support, specifically the `[]=` operator [src/array.cr:49](), [src/slice.cr:14]().
- Indexing supports negative values: `-1` indicates the last element, `-2` the next to last [src/array.cr:3-5]().

Sources: [src/indexable.cr:1-14](), [src/array.cr:49](), [src/slice.cr:14](), [src/array.cr:3-5]()

### Iterator Module

`Iterator(T)` allows lazy sequence processing. Unlike `Enumerable`, it processes sequences without creating intermediate arrays [src/iterator.cr:3-23]().

**Iterator Protocol:**
- The `next` method returns the next element or `Iterator::Stop::INSTANCE` [src/iterator.cr:44-47]().
- `IteratorWrapper` macro `wrapped_next` handles the boilerplate of checking for the `Stop` sentinel when wrapping other iterators [src/iterator.cr:127-135]().
- Iterators only go forward; consuming them (e.g., via `size` or `to_a`) exhausts the elements [src/iterator.cr:32-40]().
- `Iterator.stop` is a shortcut for `Iterator::Stop::INSTANCE` [src/iterator.cr:138-145]().
- `Iterator.empty` returns an iterator that yields no elements [src/iterator.cr:148-150]().
- `accumulate` methods provide prefix sums [src/iterator.cr:204-234]().

Sources: [src/iterator.cr:1-235](), [spec/std/iterator_spec.cr:1-100]()

---

## Array Implementation

`Array(T)` is an ordered, integer-indexed collection of objects of type `T`. It is a dynamic array implemented with an internal buffer and capacity management [src/array.cr:1-31]().

### Internal Structure

- `@size : Int32`: Current number of elements [src/array.cr:62]().
- `@capacity : Int32`: Capacity of the allocated `@buffer` [src/array.cr:68]().
- `@offset_to_buffer : Int32`: Tracks shifts to the buffer. On `shift`, this value increases alongside `@buffer`, allowing the array to function efficiently as a queue/deque [src/array.cr:70-74]().
- `@buffer : Pointer(T)`: Pointer to where elements start [src/array.cr:77]().

Title: Array Internal Memory Layout
```mermaid
graph LR
    subgraph "Array_Instance"
        Size["@size"]
        Capacity["@capacity"]
        Offset["@offset_to_buffer"]
        Buffer["@buffer"]
    end
    
    subgraph "Heap_Allocation"
        Root["Root Buffer"]
        Active["Array Active Elements"]
    end
    
    Buffer --> Active
    Active -.->|"Offset backward"| Root
```

Sources: [src/array.cr:48-97]()

### Initialization
Arrays can be created with `Array(T).new` (empty), `Array(T).new(initial_capacity)` (pre-allocated), `Array.new(size, value)` (filled with a value), or `Array.new(size) { |i| ... }` (filled by a block) [src/array.cr:94-177]().
The `Array.build(capacity) { |buffer| ... }` method is provided for unsafe initialization, typically when interfacing with C functions [src/array.cr:180-195]().

Sources: [src/array.cr:94-195]()

### Operations
- **Indexing**: `[]` and `[]=` provide access and modification by index, supporting negative indices and ranges [spec/std/array_spec.cr:171-247]().
- **Concatenation**: `+` operator concatenates arrays [spec/std/array_spec.cr:126-137]().
- **Set Operations**: `&` (intersection), `|` (union), `-` (difference) are available for arrays [spec/std/array_spec.cr:91-161]().
- **Multiplication**: `*` repeats array elements [spec/std/array_spec.cr:163-169]().

Sources: [src/array.cr:1-206](), [spec/std/array_spec.cr:41-247]()

---

## Hash Implementation

`Hash(K, V)` represents a collection of key-value mappings. Its implementation is based on an open hash table using linear probing for collision resolution [src/hash.cr:3-47](). Keys are unique and enumeration follows insertion order [src/hash.cr:8-9](), [src/hash.cr:30]().

### Data Structures

- `@entries`: A contiguous `Pointer` to `Entry` structs, storing key-value pairs and hash codes. This buffer maintains insertion order [src/hash.cr:54-58]().
- `@indices`: A buffer of indices into the `@entries` buffer. This buffer's size is always a power of 2 and at least twice as big as `@entries` to spread out entries and reduce collisions [src/hash.cr:64-91]().
- `0` in `@indices` signifies an empty slot. Actual entry indices are stored as `index + 1` [src/hash.cr:66-69]().

Sources: [src/hash.cr:35-95]()

### Optimizations
- **Linear Scan**: For hashes with 16 or fewer elements, a linear scan on `@entries` is performed, avoiding the `@indices` lookup overhead [src/hash.cr:109-118]().
- **Compact Indices**: `@indices` uses `UInt8`, `UInt16`, or `UInt32` pointers based on the number of entries to save memory [src/hash.cr:119-127]().
- **Bitmasking**: Uses `value & mask` instead of modulo (`%`) for faster index calculation due to `@indices` size being a power of two [src/hash.cr:129-131]().
- **Deleted Entries**: `@deleted_count` tracks deleted entries, which are marked with a special hash value of `0` [src/hash.cr:133-134]().

Title: Hash Table Linear Probing
```mermaid
graph TD
    Key["Input Key"]
    HashFn["Object#hash"]
    MaskOp["Bitwise AND with mask"]
    IndexLookup["Lookup in @indices"]
    EntryIndex["Entry Index"]
    EntriesAccess["Access @entries"]
    EntryData["Entry struct"]

    Key --> HashFn
    HashFn --> MaskOp
    MaskOp --> IndexLookup
    IndexLookup --> EntryIndex
    EntryIndex --> EntriesAccess
    EntriesAccess --> EntryData
    EntryData --> FoundValue["Value"]
    EntryData --> FoundKey["Key"]
```

Sources: [src/hash.cr:101-134]()

### Operations
- **Assignment**: `[]=` stores key-value pairs [spec/std/hash_spec.cr:36-38]().
- **Retrieval**: `[]` retrieves values, raising `KeyError` if the key is missing, or `[]?` for nilable retrieval [spec/std/hash_spec.cr:155-170]().
- **`put` and `put_if_absent`**: Methods for inserting or updating entries, with optional blocks for existing values or absent keys [spec/std/hash_spec.cr:195-247]().
- **`update`**: Modifies the value of an existing key using a block [spec/std/hash_spec.cr:250-271]().
- **Set-like operations**: `subset_of?`, `superset_of?`, `proper_subset_of?`, `proper_superset_of?` are available [spec/std/hash_spec.cr:100-152]().

Sources: [src/hash.cr:1-134](), [spec/std/hash_spec.cr:27-271]()

---

## Set Implementation

`Set(T)` is a collection of unique values, internally backed by a `Hash(T, Nil)` [src/set.cr:1-24]().

- **Storage**: Uses `Hash` keys to store elements, ensuring `O(1)` lookups and no duplicates [src/set.cr:5-9]().
- **Set Operations**: Implements standard set theory: Intersection (`&`), Union (`|`), Difference (`-`) [src/set.cr:201-285]().
- **Identity**: Supports `compare_by_identity` to use `object_id` for membership instead of equality [src/set.cr:60-82]().

Sources: [src/set.cr:24-162](), [src/set.cr:201-285]()

---

## Slice Implementation

`Slice(T)` is a `Pointer(T)` with an associated `size` and bounds checking [src/slice.cr:4-8]().

- **Safety**: Unlike raw pointers, `Slice` access involves bounds checks [src/slice.cr:6-9]().
- **Read-Only**: Slices can be marked as `read_only`, causing writes to raise an exception [src/slice.cr:10-12](), [src/slice.cr:56]().
- **Memory**: Slices do not necessarily own their memory; they can point to heap-allocated memory or existing pointers. `Slice.new(size)` allocates GC-managed memory [src/slice.cr:74-93]().
- **Creation**: Can be created from a pointer and size, or by allocating new memory [src/slice.cr:70-124](). `Slice[]` literal syntax is also available [src/slice.cr:17-45]().

Title: Slice Structure and Operations
```mermaid
graph LR
    Slice["Slice(T)"]
    Pointer["@pointer"]
    Size["@size"]
    ReadOnly["@read_only"]

    Slice --> Pointer
    Slice --> Size
    Slice --> ReadOnly

    Slice -->|supports| IndexedAccess["[]"]
    Slice -->|supports| AdditionOffset["+"]
    Slice -->|supports| Join["Slice.join"]
    Slice -->|supports| Copy["copy_from / copy_to"]
```

Sources: [src/slice.cr:1-219]()

---

## Pointer Implementation

`Pointer(T)` is a typed pointer to memory. It is the only unsafe type in Crystal, as it does not perform bounds checks [src/pointer.cr:3-9]().

- **Creation**: Pointers can be obtained via `Pointer.new`, `Pointer.malloc`, `pointerof`, or from C function calls [src/pointer.cr:11-12]().
- **Dereferencing**: Use `#value` to access the value at the pointer's address [src/pointer.cr:23]().
- **Null Pointers**: A pointer is `falsey` if its address is zero. `Pointer.null` creates a null pointer [src/pointer.cr:26-29](), [src/pointer.cr:82-84]().
- **Arithmetic**: Supports `+` and `-` operators to move the pointer by `other * sizeof(T)` bytes [src/pointer.cr:96-114]().
- **Indexed Access**: `[]` and `[]=` allow accessing values at an offset [src/pointer.cr:123-149]().
- **Memory Operations**: `copy_from`, `copy_to`, `move_from`, `move_to` for efficient memory manipulation [src/pointer.cr:151-222]().
- **Appender**: `Pointer::Appender` is an unsafe wrapper to write values while advancing the pointer and tracking the number of written elements [src/pointer.cr:33-69]().

Sources: [src/pointer.cr:1-232]()

---

## Specialized Collections

### Deque(T)
A double-ended queue implemented with a circular buffer, providing `O(1)` performance for adding or removing elements from both ends [src/deque.cr:1-20]().

Sources: [src/deque.cr:1-20]()

### BitArray
A space-efficient packed array of booleans, where each boolean value occupies a single bit [src/bit_array.cr:10-12]().

Sources: [src/bit_array.cr:10-12]()

### Range(B, E)
Represents an interval between two values, `B` (begin) and `E` (end). Created using `..` (inclusive) or `...` (exclusive) [src/range.cr:1-20]().

Sources: [src/range.cr:1-23]()

### StaticArray(T, N)
A fixed-size array where the size `N` is known at compile time [src/static_array.cr:10-12]().

Sources: [src/static_array.cr:10-12]()

---

## Natural Language to Code Entity Mapping

### Collection Interfaces and Entities

```mermaid
graph TD
  NL_Collection["Collection"]

  NL_Collection --> Array_NL["Array"]
  Array_NL --> Array_Code["Array(T) [src/array.cr]"]

  NL_Collection --> Hash_NL["Hash Map"]
  Hash_NL --> Hash_Code["Hash(K, V) [src/hash.cr]"]

  NL_Collection --> Set_NL["Set"]
  Set_NL --> Set_Code["Set(T) [src/set.cr]"]

  NL_Collection --> Slice_NL["Slice"]
  Slice_NL --> Slice_Code["Slice(T) [src/slice.cr]"]

  NL_Collection --> Deque_NL["Deque"]
  Deque_NL --> Deque_Code["Deque(T) [src/deque.cr]"]

  NL_Collection --> Pointer_NL["Pointer"]
  Pointer_NL --> Pointer_Code["Pointer(T) [src/pointer.cr]"]

  NL_Collection --> BitArray_NL["BitArray"]
  BitArray_NL --> BitArray_Code["BitArray [src/bit_array.cr]"]

  NL_Collection --> Range_NL["Range"]
  Range_NL --> Range_Code["Range(B, E) [src/range.cr]"]

  NL_Collection --> StaticArray_NL["StaticArray"]
  StaticArray_NL --> StaticArray_Code["StaticArray(T, N) [src/static_array.cr]"]

  Enumerable_Code["Enumerable(T) [src/enumerable.cr]"]
  Indexable_Code["Indexable(T) [src/indexable.cr]"]
  Iterator_Code["Iterator(T) [src/iterator.cr]"]
  Iterable_Code["Iterable(T) [src/iterable.cr]"]

  Array_Code -.-> Enumerable_Code
  Array_Code -.-> Indexable_Code
  Hash_Code -.-> Enumerable_Code
  Hash_Code -.-> Iterable_Code
  Set_Code -.-> Enumerable_Code
  Set_Code -.-> Iterable_Code
  Slice_Code -.-> Indexable_Code
  Deque_Code -.-> Enumerable_Code
  Deque_Code -.-> Indexable_Code
  BitArray_Code -.-> Enumerable_Code
  BitArray_Code -.-> Indexable_Code
  Range_Code -.-> Enumerable_Code
  Range_Code -.-> Iterable_Code
  StaticArray_Code -.-> Enumerable_Code
  StaticArray_Code -.-> Indexable_Code
```

Sources: [src/array.cr](), [src/hash.cr](), [src/set.cr](), [src/slice.cr](), [src/deque.cr](), [src/pointer.cr](), [src/bit_array.cr](), [src/range.cr](), [src/static_array.cr](), [src/enumerable.cr](), [src/indexable.cr](), [src/iterator.cr](), [src/iterable.cr]()

### Collection Operation Mapping

```mermaid
graph TD
  Array_Ops["Array Operations"]
  Array_Init_New["Array(T).new [src/array.cr:94]"]
  Array_Init_Capacity["Array(T).new(capacity) [src/array.cr:112]"]
  Array_Init_Value["Array.new(size, value) [src/array.cr:145]"]
  Array_Init_Block["Array.new(size) { |i| ... } [src/array.cr:171]"]
  Array_Build_Unsafe["Array.build(capacity) { |buffer| ... } [src/array.cr:191]"]

  Array_Ops --> Array_Init_New
  Array_Ops --> Array_Init_Capacity
  Array_Ops --> Array_Init_Value
  Array_Ops --> Array_Init_Block
  Array_Ops --> Array_Build_Unsafe

  Hash_Ops["Hash Operations"]
  Hash_Assign["hash[key] = value [spec/std/hash_spec.cr:187]"]
  Hash_Retrieve["hash[key] / hash[key]? [spec/std/hash_spec.cr:155]"]
  Hash_Put["hash.put(key, value) [spec/std/hash_spec.cr:195]"]
  Hash_PutIfAbsent["hash.put_if_absent(key, value) [spec/std/hash_spec.cr:217]"]

  Hash_Ops --> Hash_Assign
  Hash_Ops --> Hash_Retrieve
  Hash_Ops --> Hash_Put
  Hash_Ops --> Hash_PutIfAbsent

  Set_Ops["Set Operations"]
  Set_Add["set.add(object) [src/set.cr:97]"]
  Set_Delete["set.delete(object) [src/set.cr:149]"]
  Set_Intersect["set & other_set [src/set.cr:207]"]

  Set_Ops --> Set_Add
  Set_Ops --> Set_Delete
  Set_Ops --> Set_Intersect

  Slice_Ops["Slice Operations"]
  Slice_New_Pointer["Slice.new(pointer, size) [src/slice.cr:70]"]
  Slice_New_Alloc["Slice(T).new(size) [src/slice.cr:86]"]

  Slice_Ops --> Slice_New_Pointer
  Slice_Ops --> Slice_New_Alloc

  Pointer_Ops["Pointer Operations"]
  Pointer_Value["pointer.value / pointer.value= [src/pointer.cr:23]"]
  Pointer_Malloc["Pointer(T).malloc(size) [src/pointer.cr:32]"]

  Pointer_Ops --> Pointer_Value
  Pointer_Ops --> Pointer_Malloc
```

Sources: [src/array.cr](), [src/hash.cr](), [src/set.cr](), [src/slice.cr](), [src/pointer.cr](), [spec/std/hash_spec.cr]()

---

# Page: I/O Abstractions

# I/O Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_typos.toml](_typos.toml)
- [lib/reply/src/term_size.cr](lib/reply/src/term_size.cr)
- [samples/2048.cr](samples/2048.cr)
- [samples/binary-trees.cr](samples/binary-trees.cr)
- [samples/brainfuck.cr](samples/brainfuck.cr)
- [samples/channel_primes.cr](samples/channel_primes.cr)
- [samples/degree_days.cr](samples/degree_days.cr)
- [samples/egrep.cr](samples/egrep.cr)
- [samples/fannkuch-redux.cr](samples/fannkuch-redux.cr)
- [samples/havlak.cr](samples/havlak.cr)
- [samples/http_server.cr](samples/http_server.cr)
- [samples/mandelbrot.cr](samples/mandelbrot.cr)
- [samples/mandelbrot2.cr](samples/mandelbrot2.cr)
- [samples/meteor.cr](samples/meteor.cr)
- [samples/nbodies.cr](samples/nbodies.cr)
- [samples/neural_net.cr](samples/neural_net.cr)
- [samples/red_black_tree.cr](samples/red_black_tree.cr)
- [samples/sdl/fire.cr](samples/sdl/fire.cr)
- [samples/sdl/raytracer.cr](samples/sdl/raytracer.cr)
- [samples/sdl/sdl/surface.cr](samples/sdl/sdl/surface.cr)
- [samples/sdl/tv.cr](samples/sdl/tv.cr)
- [samples/sudoku.cr](samples/sudoku.cr)
- [spec/std/data/argf_test_file_3.xml](spec/std/data/argf_test_file_3.xml)
- [spec/std/file/tempfile_spec.cr](spec/std/file/tempfile_spec.cr)
- [spec/std/http/chunked_content_spec.cr](spec/std/http/chunked_content_spec.cr)
- [spec/std/io/argf_spec.cr](spec/std/io/argf_spec.cr)
- [spec/std/io/buffered_spec.cr](spec/std/io/buffered_spec.cr)
- [spec/std/io/delimited_spec.cr](spec/std/io/delimited_spec.cr)
- [spec/std/io/io_spec.cr](spec/std/io/io_spec.cr)
- [spec/std/io/memory_spec.cr](spec/std/io/memory_spec.cr)
- [spec/std/io/sized_spec.cr](spec/std/io/sized_spec.cr)
- [spec/std/string_builder_spec.cr](spec/std/string_builder_spec.cr)
- [src/crystal/atomic_semaphore.cr](src/crystal/atomic_semaphore.cr)
- [src/crystal/iconv.cr](src/crystal/iconv.cr)
- [src/crystal/system/file_descriptor.cr](src/crystal/system/file_descriptor.cr)
- [src/crystal/system/socket.cr](src/crystal/system/socket.cr)
- [src/crystal/system/unix/file_descriptor.cr](src/crystal/system/unix/file_descriptor.cr)
- [src/crystal/system/unix/socket.cr](src/crystal/system/unix/socket.cr)
- [src/crystal/system/wasi/file_descriptor.cr](src/crystal/system/wasi/file_descriptor.cr)
- [src/crystal/system/wasi/socket.cr](src/crystal/system/wasi/socket.cr)
- [src/crystal/system/win32/file_descriptor.cr](src/crystal/system/win32/file_descriptor.cr)
- [src/crystal/system/win32/socket.cr](src/crystal/system/win32/socket.cr)
- [src/http/content.cr](src/http/content.cr)
- [src/io.cr](src/io.cr)
- [src/io/argf.cr](src/io/argf.cr)
- [src/io/buffered.cr](src/io/buffered.cr)
- [src/io/console.cr](src/io/console.cr)
- [src/io/delimited.cr](src/io/delimited.cr)
- [src/io/encoding.cr](src/io/encoding.cr)
- [src/io/file_descriptor.cr](src/io/file_descriptor.cr)
- [src/io/memory.cr](src/io/memory.cr)
- [src/io/sized.cr](src/io/sized.cr)
- [src/socket.cr](src/socket.cr)
- [src/string/builder.cr](src/string/builder.cr)

</details>



This document covers the I/O abstraction layer in Crystal's standard library, including the abstract `IO` class, its core implementations, buffering mechanisms, and encoding support. For file system operations using IO, see [File System Operations](#5.6). For network socket I/O, see [Networking and HTTP](#5.7).

## Purpose and Scope

The I/O abstraction system provides a unified interface for reading and writing data across different sources and destinations. This document covers:

- The `IO` abstract class and its contract (`[src/io.cr:60]()`).
- Core IO implementations: `IO::Memory` (`[src/io/memory.cr:5]()`), `IO::FileDescriptor` (`[src/io/file_descriptor.cr:5]()`), and `String::Builder` (`[src/string/builder.cr:6]()`).
- The `IO::Buffered` mixin for performance optimization (`[src/io/buffered.cr:8]()`).
- Encoding support via `Encoder` and `Decoder` (`[src/io/encoding.cr]()`).
- Console I/O features like `raw` and `noecho` modes (`[src/io/console.cr]()`).

Sources: `[src/io.cr:60]()`, `[src/io/memory.cr:5]()`, `[src/io/buffered.cr:8]()`, `[src/string/builder.cr:6]()`, `[src/io/encoding.cr]()`, `[src/io/console.cr]()`, `[src/io/file_descriptor.cr:5]()`

## IO Class Hierarchy

The following diagram shows the relationship between the abstract `IO` class and its key concrete implementations, bridging system concepts to concrete classes.

### Core I/O Class Structure
```mermaid
graph TB
    IO["abstract class IO<br/>src/io.cr:60"]
    
    subgraph "Core Implementation"
        IOMemory["class IO::Memory < IO<br/>In-memory buffer<br/>src/io/memory.cr:5"]
        IOFileDescriptor["class IO::FileDescriptor < IO<br/>OS file handle wrapper<br/>src/io/file_descriptor.cr:5"]
    end
    
    subgraph "Specialized String Builder"
        StringBuilder["class String::Builder < IO<br/>Optimized string construction<br/>src/string/builder.cr:6"]
    end
    
    subgraph "Performance Enhancement"
        IOBuffered["module IO::Buffered<br/>Input/output buffering mixin<br/>src/io/buffered.cr:8"]
    end
    
    subgraph "Encoding Support"
        Encoder["class Encoder<br/>UTF-8 to other encoding<br/>src/io/encoding.cr:29"]
        Decoder["class Decoder<br/>other encoding to UTF-8<br/>src/io/encoding.cr:61"]
    end
    
    IO --> IOMemory
    IO --> StringBuilder
    IO --> IOFileDescriptor
    
    IOBuffered -.->|"mixed into"| IOFileDescriptor
    
    IO --> Encoder
    IO --> Decoder
```

Sources: `[src/io.cr:60]()`, `[src/io/memory.cr:5]()`, `[src/io/buffered.cr:8]()`, `[src/string/builder.cr:6]()`, `[src/io/encoding.cr:29]()`, `[src/io/encoding.cr:61]()`, `[src/io/file_descriptor.cr:5]()`

## The IO Contract

The `IO` abstract class at `[src/io.cr:60]()` defines the fundamental contract that all IO implementations must satisfy. At minimum, any IO subclass must implement two methods:

| Method | Purpose | Return Type | Location |
|--------|---------|-------------|----------|
| `read(slice : Bytes)` | Read at most slice.size bytes into slice | `Int32` (bytes read, 0 = EOF) | `[src/io.cr:95]()` |
| `write(slice : Bytes)` | Write entire slice contents | `Nil` | `[src/io.cr:105]()` |

Additional optional methods provide enhanced functionality:

| Method | Purpose | Default Behavior | Location |
|--------|---------|------------------|----------|
| `close` | Release resources | No-op | `[src/io.cr:110]()` |
| `closed?` | Check if closed | Returns `false` | `[src/io.cr:116]()` |
| `flush` | Flush buffered data | No-op | `[src/io.cr:127]()` |
| `peek` | Preview next bytes without consuming | Returns `Bytes.empty` (in Buffered) | `[src/io/buffered.cr:110]()` |

The `IO` class also provides methods for common I/O operations like `<<`, `print`, `puts`, and `gets`. For example, `IO.pipe` `[src/io.cr:140]()` creates a connected pair of `IO::FileDescriptor` objects for inter-process communication.

Sources: `[src/io.cr:60]()`, `[src/io.cr:95]()`, `[src/io.cr:105]()`, `[src/io.cr:110-128]()`, `[src/io.cr:140]()`, `[src/io/buffered.cr:110]()`

## IO::Memory - In-Memory Buffer

`IO::Memory` (`[src/io/memory.cr:5]`) provides a resizable byte buffer that implements the IO interface, allowing in-memory read/write operations.

### IO::Memory Construction and Data Flow
```mermaid
graph LR
    subgraph "Initialization Modes"
        empty["def initialize(capacity : Int = 64)<br/>src/io/memory.cr:27<br/>@resizeable=true, @writable=true"]
        from_slice["def initialize(slice : Bytes, writable = true)<br/>src/io/memory.cr:51<br/>@resizeable=false"]
        from_string["def self.new(string : String)<br/>src/io/memory.cr:77<br/>@resizeable=false, @writable=false"]
    end
    
    subgraph "Instance Variables"
        buffer["@buffer : Pointer(UInt8)<br/>src/io/memory.cr:7"]
        bytesize["@bytesize : Int32<br/>src/io/memory.cr:10"]
        capacity["@capacity : Int32<br/>src/io/memory.cr:15"]
        pos["@pos : Int32"]
        resizeable["@resizeable : Bool"]
        writable["@writable : Bool<br/>src/io/memory.cr:13"]
    end
    
    empty --> buffer
    from_slice --> buffer
    from_string --> buffer
```

Sources: `[src/io/memory.cr:7-79]()`

### Key Methods

| Method | Behavior | Raises If | Location |
|--------|----------|-----------|----------|
| `read(slice)` | Copy bytes to slice, advance `@pos` | Closed | `[src/io/memory.cr:82-90]()` |
| `write(slice)` | Write bytes, auto-resize if needed | Non-writable, non-resizeable, closed | `[src/io/memory.cr:94-112]()` |
| `gets(delimiter, limit, chomp)` | Optimized line reading using pointer math | Closed | `[src/io/memory.cr:135-171]()` |
| `peek` | Return remaining bytes as slice | Closed | `[src/io/memory.cr:187-191]()` |
| `clear` | Reset buffer and position to zero | Non-resizeable, closed | `[src/io/memory.cr:254-259]()` |
| `writable?` | Indicates if the `IO::Memory` can be written to | — | `[src/io/memory.cr:13]()` |

Sources: `[src/io/memory.cr:13]()`, `[src/io/memory.cr:82-191]()`, `[src/io/memory.cr:254-259]()`

## IO::Buffered Mixin

The `IO::Buffered` mixin at `[src/io/buffered.cr:8]()` adds input and output buffering to any IO implementation, significantly improving performance for small read/write operations. The default buffer size is `IO::DEFAULT_BUFFER_SIZE` (32768 bytes) `[src/io.cr:62]()`.

### Buffered I/O Execution Logic
```mermaid
graph TD
    subgraph "Read Path"
        read_call["def read(slice : Bytes) : Int32<br/>src/io/buffered.cr:80"]
        check_read_buffer{"@in_buffer_rem.empty?"}
        fill_buffer["fill_buffer<br/>calls unbuffered_read"]
        copy_from_buffer["Copy from @in_buffer_rem"]
        direct_read["unbuffered_read(slice)"]
    end
    
    subgraph "Write Path"
        write_call["def write(slice : Bytes) : Nil<br/>src/io/buffered.cr:139"]
        check_sync{"sync?"}
        check_flush_on_newline{"flush_on_newline?"}
        flush_on_newline_logic["Flush if newline found"]
        check_large_write{"count >= @buffer_size?"}
        flush_before_write["flush"]
        buffer_write["Copy to @out_buffer"]
        unbuffered_write_direct["unbuffered_write(slice)"]
    end
    
    subgraph "Buffers"
        in_buffer["@in_buffer : Pointer(UInt8)<br/>src/io/buffered.cr:9"]
        out_buffer["@out_buffer : Pointer(UInt8)<br/>src/io/buffered.cr:10"]
        buffer_size["@buffer_size : Int32<br/>src/io/buffered.cr:16"]
    end
    
    read_call --> check_read_buffer
    check_read_buffer -->|Yes| fill_buffer
    fill_buffer --> check_read_buffer
    check_read_buffer -->|No| copy_from_buffer
    read_call -->|Large read or no buffering| direct_read

    write_call --> check_sync
    check_sync -->|Yes| unbuffered_write_direct
    check_sync -->|No| check_flush_on_newline
    check_flush_on_newline -->|Yes| flush_on_newline_logic
    flush_on_newline_logic --> check_large_write
    check_flush_on_newline -->|No| check_large_write
    check_large_write -->|Yes| flush_before_write
    flush_before_write --> unbuffered_write_direct
    check_large_write -->|No| flush_before_write
    flush_before_write --> buffer_write
```

Sources: `[src/io/buffered.cr:8-274]()`, `[src/io.cr:62]()`

### Required Abstract Methods

Implementations mixing in `IO::Buffered` must define these abstract methods:
- `unbuffered_read(slice : Bytes)` `[src/io/buffered.cr:22]()`
- `unbuffered_write(slice : Bytes)` `[src/io/buffered.cr:27]()`
- `unbuffered_flush` `[src/io/buffered.cr:32]()`
- `unbuffered_close` `[src/io/buffered.cr:37]()`
- `unbuffered_rewind` `[src/io/buffered.cr:42]()`

Sources: `[src/io/buffered.cr:22]()`, `[src/io/buffered.cr:27]()`, `[src/io/buffered.cr:32]()`, `[src/io/buffered.cr:37]()`, `[src/io/buffered.cr:42]()`

## String::Builder

`String::Builder` at `[src/string/builder.cr:6]()` is a specialized IO optimized for constructing strings efficiently. It manages the string header and ensures proper string finalization.

### Builder Finalization Sequence
```mermaid
graph TD
    subgraph "String Construction"
        to_s_call["to_s<br/>src/string/builder.cr:100"]
        check_finished{"@finished == true?"}
        raise_error["Raise 'Can only invoke 'to_s' once'"]
        add_null["Add null terminator<br/>@buffer[real_bytesize] = 0_u8"]
        resize_if_needed{"@capacity > real_bytesize?"}
        resize_to_capacity["resize_to_capacity(real_bytesize)"]
        set_crystal_type_id["String.set_crystal_type_id(@buffer)"]
        initialize_header["str.initialize_header(bytesize)"]
        return_string["Return @buffer.as(String)"]
    end
    
    subgraph "Memory Layout"
        header["String::HEADER_SIZE reserved"]
        content["Actual character data"]
        terminator["1 byte null terminator"]
    end
    
    to_s_call --> check_finished
    check_finished -->|Yes| raise_error
    check_finished -->|No| add_null
    add_null --> resize_if_needed
    resize_if_needed -->|Yes| resize_to_capacity
    resize_if_needed -->|No| set_crystal_type_id
    resize_to_capacity --> set_crystal_type_id
    set_crystal_type_id --> initialize_header
    initialize_header --> return_string
```

Sources: `[src/string/builder.cr:6-117]()`

## Sized and Delimited IO

Crystal provides specialized IO wrappers for handling streams with known sizes or delimiters:

- **`IO::Sized`**: Wraps an existing ``IO`` and limits the number of bytes that can be read from it. Used in `HTTP::FixedLengthContent` `[src/http/content.cr:26]()` to enforce content length limits.
- **`IO::Delimited`**: Wraps an existing ``IO`` and reads until a specified delimiter sequence is encountered.

Sources: `[src/http/content.cr:26]()`

## Encoding Support

Crystal's IO system supports encoding conversion through the `Encoder` and `Decoder` classes (`[src/io/encoding.cr]()`).

- **`set_encoding`**: Configures the IO to use a specific encoding. String operations perform encoding/decoding, while byte operations (`read`, `write`, `read_byte`, `write_byte`, `getb_to_end`) never do encoding/decoding operations `[src/io.cr:49-53]()`.
- **`Encoder`**: Handles conversion from UTF-8 to target encodings during writes.
- **`Decoder`**: Handles conversion from source encodings to UTF-8 during reads.

Sources: `[src/io.cr:49-53]()`, `[src/io/encoding.cr]()`

## Console I/O Features

`IO::FileDescriptor` provides terminal control methods in `[src/io/console.cr]()`:

| Feature | Method | Description | Location |
|---------|--------|-------------|----------|
| **Echo Control** | `noecho(&)` | Disables character echoing within block. | `[src/io/console.cr:14]()` |
| | `echo(&)` | Enables character echoing within block. | `[src/io/console.cr:24]()` |
| **Raw Mode** | `raw(&)` | Enables raw mode (key-by-key transmission). | `[src/io/console.cr:66]()` |
| **Cooked Mode** | `cooked(&)` | Enables standard line-edited terminal mode. | `[src/io/console.cr:54]()` |

Sources: `[src/io/console.cr:1-120]()`

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/dir_spec.cr](spec/std/dir_spec.cr)
- [spec/std/file_spec.cr](spec/std/file_spec.cr)
- [spec/std/file_utils_spec.cr](spec/std/file_utils_spec.cr)
- [spec/std/path_spec.cr](spec/std/path_spec.cr)
- [src/compiler/crystal/codegen/cache_dir.cr](src/compiler/crystal/codegen/cache_dir.cr)
- [src/crystal/system/dir.cr](src/crystal/system/dir.cr)
- [src/crystal/system/file.cr](src/crystal/system/file.cr)
- [src/crystal/system/group.cr](src/crystal/system/group.cr)
- [src/crystal/system/unix.cr](src/crystal/system/unix.cr)
- [src/crystal/system/unix/dir.cr](src/crystal/system/unix/dir.cr)
- [src/crystal/system/unix/file.cr](src/crystal/system/unix/file.cr)
- [src/crystal/system/unix/group.cr](src/crystal/system/unix/group.cr)
- [src/crystal/system/unix/path.cr](src/crystal/system/unix/path.cr)
- [src/crystal/system/unix/user.cr](src/crystal/system/unix/user.cr)
- [src/crystal/system/user.cr](src/crystal/system/user.cr)
- [src/crystal/system/wasi/file.cr](src/crystal/system/wasi/file.cr)
- [src/crystal/system/wasi/group.cr](src/crystal/system/wasi/group.cr)
- [src/crystal/system/wasi/user.cr](src/crystal/system/wasi/user.cr)
- [src/crystal/system/win32/file.cr](src/crystal/system/win32/file.cr)
- [src/crystal/system/win32/group.cr](src/crystal/system/win32/group.cr)
- [src/crystal/system/win32/path.cr](src/crystal/system/win32/path.cr)
- [src/dir.cr](src/dir.cr)
- [src/dir/glob.cr](src/dir/glob.cr)
- [src/file.cr](src/file.cr)
- [src/file_utils.cr](src/file_utils.cr)
- [src/lib_c/x86_64-netbsd/c/dirent.cr](src/lib_c/x86_64-netbsd/c/dirent.cr)
- [src/lib_c/x86_64-windows-msvc/c/io.cr](src/lib_c/x86_64-windows-msvc/c/io.cr)
- [src/lib_c/x86_64-windows-msvc/c/knownfolders.cr](src/lib_c/x86_64-windows-msvc/c/knownfolders.cr)
- [src/lib_c/x86_64-windows-msvc/c/lm.cr](src/lib_c/x86_64-windows-msvc/c/lm.cr)
- [src/lib_c/x86_64-windows-msvc/c/sddl.cr](src/lib_c/x86_64-windows-msvc/c/sddl.cr)
- [src/lib_c/x86_64-windows-msvc/c/security.cr](src/lib_c/x86_64-windows-msvc/c/security.cr)
- [src/lib_c/x86_64-windows-msvc/c/userenv.cr](src/lib_c/x86_64-windows-msvc/c/userenv.cr)
- [src/path.cr](src/path.cr)
- [src/system/group.cr](src/system/group.cr)
- [src/system/user.cr](src/system/user.cr)

</details>



This document describes Crystal's file system operations API, covering file and directory manipulation, metadata queries, pattern matching, path handling, and platform abstraction. For I/O streaming operations on files, see [I/O Abstractions](#5.5).

Sources: `[src/file.cr:1-126]()`, `[src/dir.cr:1-49]()`, `[src/path.cr:1-60]()`

## Architecture Overview

Crystal's file system operations are organized into three layers: a high-level public API (`File`, `Dir`, `FileUtils`, `Path`), an abstraction layer (`Crystal::System::File`, `Crystal::System::Dir`), and platform-specific implementations.

Title: File System Architecture
```mermaid
graph TB
    subgraph PublicAPI["Public API Layer"]
        File["File"]
        Dir["Dir"]
        FileUtils["FileUtils"]
        PathStruct["Path"]
    end
    
    subgraph PatternMatching["Pattern Matching"]
        DirGlob["Dir.glob"]
        Globber["Dir::Globber"]
        FileMatch["File.match?"]
    end
    
    subgraph AbstractionLayer["Abstraction Layer"]
        SystemFile["Crystal::System::File"]
        SystemDir["Crystal::System::Dir"]
    end
    
    subgraph PlatformImpl["Platform Implementations"]
        UnixFile["unix/file.cr"]
        Win32File["win32/file.cr"]
        UnixDir["unix/dir.cr"]
        Win32Dir["win32/dir.cr"]
    end
    
    File --> SystemFile
    Dir --> SystemDir
    FileUtils --> File
    FileUtils --> Dir
    
    DirGlob --> Globber
    DirGlob --> Dir
    Globber --> FileMatch
    
    SystemFile --> UnixFile
    SystemFile --> Win32File
    SystemDir --> UnixDir
    SystemDir --> Win32Dir
```

Sources: `[src/file.cr:1-126]`, `[src/dir.cr:1-49]`, `[src/file_utils.cr:1-30]`, `[src/crystal/system/file.cr:1-5]`, `[src/crystal/system/dir.cr:1-5]`, `[src/path.cr:1-60]`

## File Class

The `File` class provides operations for reading, writing, and manipulating files. It inherits from `IO::FileDescriptor` to provide streaming capabilities while adding file-specific methods. `[src/file.cr:1-62]`

### File Opening Modes

Files are opened using mode strings that specify access permissions and behavior. The `new` and `open` methods handle these modes. `[src/file.cr:138-172]`

| Mode | Description | Creates | Truncates | Position |
|------|-------------|---------|-----------|----------|
| `r`, `rb` | Read-only | No | No | Beginning |
| `r+`, `r+b`, `rb+` | Read-write | No | No | Beginning |
| `w`, `wb` | Write-only | Yes | Yes | Beginning |
| `w+`, `w+b`, `wb+` | Read-write | Yes | Yes | Beginning |
| `a`, `ab` | Write-only (append) | Yes | No | End |
| `a+`, `a+b`, `ab+` | Read-write | Yes | No | End |

Sources: `[src/file.cr:143-155]`, `[src/crystal/system/win32/file.cr:17-33]`, `[src/crystal/system/unix/file.cr:6-15]`

### Key File Methods

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `File.new` | Open file with mode | Calls `Crystal::System::File.open` `[src/file.cr:174-178]` |
| `File.info?` | Get file metadata | Returns `nil` if missing `[src/file.cr:182-196]` |
| `File.exists?` | Check existence | Uses `accessible?` or `info?` `[src/crystal/system/win32/file.cr:161-163]` |
| `File.tempfile` | Create temp file | Stored in `Dir.tempdir` `[src/file.cr:48-53]` |
| `File.delete` | Delete file | Calls system `unlink` or `DeleteFileW` `[src/crystal/system/unix/file.cr:128-137]` |
| `File::NULL` | Represents the null device | `/dev/null` on UNIX, `NUL` on Windows `[src/file.cr:83-88]` |

Sources: `[src/file.cr:174-178]`, `[src/file.cr:182-198]`, `[src/crystal/system/unix/file.cr:128-137]`, `[src/crystal/system/win32/file.cr:161-163]`, `[src/file.cr:83-88]`

## Directory Class

The `Dir` class provides operations for directory traversal, listing, and manipulation. It includes `Enumerable(String)` and `Iterable(String)`. `[src/dir.cr:10-12]`

### Directory Traversal Methods

| Method | Includes `.` and `..` | Implementation |
|--------|----------------------|----------------|
| `Dir.entries` | Yes | Uses `each` `[src/dir.cr:87-93]` |
| `Dir.children` | No | Uses `each_child` `[src/dir.cr:139-145]` |
| `Dir.each` | Yes | Calls `read` in loop `[src/dir.cr:68-72]` |
| `Dir.each_child` | No | Filters `.` and `..` `[src/dir.cr:111-116]` |

Sources: `[src/dir.cr:68-145]`

### Directory Stream API

The `Dir` class can be instantiated to iterate over directory contents using platform-specific handles.

| Method | Purpose | System Call |
|--------|---------|-------------|
| `Dir.new(path)` | Open directory handle | `Crystal::System::Dir.open` `[src/dir.cr:28-32]` |
| `#read` | Read next entry | `Crystal::System::Dir.next` `[src/dir.cr:157-159]` |
| `#rewind` | Reset iterator | `Crystal::System::Dir.rewind` `[src/dir.cr:162-165]` |
| `#close` | Release handle | `Crystal::System::Dir.close` `[src/dir.cr:173-177]` |

Sources: `[src/dir.cr:27-177]`

## FileUtils Module

The `FileUtils` module provides high-level utilities. It is not loaded by default and requires `require "file_utils"`. `[src/file_utils.cr:1-2]`

### High-Level Operations

- `FileUtils.cd`: Changes the current working directory. `[src/file_utils.cr:14-16]`
- `FileUtils.cmp`: Compares two files for identical content. `[src/file_utils.cr:44-46]`
- `FileUtils.touch`: Updates access/modification times or creates a file. `[src/file_utils.cr:60-62]`
- `FileUtils.cp`: Copies a file or multiple files. `[src/file_utils.cr:93-95]`
- `FileUtils.cp_r`: Recursive directory copy. `[src/file_utils.cr:122-125]`
- `FileUtils.ln`: Creates a hard link. `[src/file_utils.cr:151-156]`
- `FileUtils.ln_s`: Symbolic link creation. `[src/file_utils.cr:187-193]`
- `FileUtils.pwd`: Returns the current working directory. `[src/file_utils.cr:41-43]`

Sources: `[src/file_utils.cr:14-193]`

## Platform Abstraction Layer

Crystal uses a system module to abstract OS-specific behavior between UNIX (POSIX) and Win32.

Title: System Abstraction Flow
```mermaid
graph TB
    subgraph FileAbstractSub["Crystal::System::File"]
        FileAbstract["File_System_Interface"]
        FileAbstract --> open["open(filename, mode, perm, blocking)"]
        FileAbstract --> info["info(path, follow_symlinks)"]
        FileAbstract --> delete["delete(path)"]
        FileAbstract --> realpath["realpath(path)"]
    end
    
    subgraph UnixSub["POSIX src/crystal/system/unix/file.cr"]
        UnixOpen["EventLoop.current.open"]
        UnixStat["LibC.stat / LibC.lstat"]
        UnixUnlink["LibC.unlink"]
    end
    
    subgraph WinSub["Windows src/crystal/system/win32/file.cr"]
        WinOpen["EventLoop.current.open"]
        WinAttr["LibC.GetFileAttributesExW"]
        WinDel["LibC.DeleteFileW"]
    end
    
    open --> UnixOpen
    open --> WinOpen
    info --> UnixStat
    info --> WinAttr
    delete --> UnixUnlink
    delete --> WinDel
```

Sources: `[src/crystal/system/unix/file.cr:6-44]`, `[src/crystal/system/win32/file.cr:17-159]`

### Windows Specifics
On Windows, the system must manually track append mode (`system_append`) because `FILE_APPEND_DATA` can interfere with file truncation and locking. `[src/crystal/system/win32/file.cr:12-15]`. When writing data in append mode, the write offset is set to `UInt64::MAX` in `#write_blocking`. `[src/crystal/system/win32/file.cr:96-98]`

### UNIX Specifics
On UNIX, the standard library handles the absence of certain symbols in `libc.so` (like `stat` on some systems) by linking against internal counterparts like `__xstat` when available, which is critical for the Crystal interpreter. `[src/crystal/system/unix/file.cr:46-76]`

Sources: `[src/crystal/system/win32/file.cr:12-98]`, `[src/crystal/system/unix/file.cr:46-76]`

## Glob Pattern Matching

`Dir.glob` uses the `Globber` module to match file patterns against the filesystem. `[src/dir/glob.cr:137]`

### Pattern Types
The `Globber` compiles patterns into a sequence of `PatternType` records:
- `ConstantDirectory`: Literal path segment. `[src/dir/glob.cr:146]`
- `DirectoryMatch`: Segment with wildcards (`*`, `?`). `[src/dir/glob.cr:148]`
- `RecursiveDirectories`: The `**` pattern for recursive matching. `[src/dir/glob.cr:145]`
- `EntryMatch`: The final file pattern match. `[src/dir/glob.cr:140]`

Sources: `[src/dir/glob.cr:137-153]`

### Match Options
The `File::MatchOptions` enum controls visibility during globbing:
- `DotFiles`: Includes files starting with `.`. `[src/file.cr:93]`
- `NativeHidden`: Includes Windows NTFS hidden files. `[src/file.cr:103]`
- `OSHidden`: Includes Windows system files. `[src/file.cr:115]`
- `glob_default`: Returns a suitable platform-specific default set of options, currently `NativeHidden | OSHidden`. `[src/file.cr:121-122]`

Sources: `[src/file.cr:89-124]`

## Path Handling

The `Path` struct provides lexical manipulation of filesystem paths without direct filesystem access. `[src/path.cr:3-15, 26]`

### Path Kinds
- `Path::Kind::POSIX`: Uses `/` as the only separator. `[src/path.cr:69, 43]`
- `Path::Kind::WINDOWS`: Uses `\` and `/`, handles drive letters and case-insensitivity. `[src/path.cr:70, 43-46]`

### Key Path Methods
- `normalize`: Removes redundant `.` and `..` segments. `[src/path.cr:22]`
- `dirname`: Returns the directory component of the path. `[src/path.cr:198-235]`
- `basename`: Returns the last component of the path. `[src/path.cr:21]`
- `expand`: Resolves a path to its absolute form, handling the current directory or home directory (`~`). `[src/path.cr:23]`

Sources: `[src/path.cr:60-235]`

---

# Page: Networking and HTTP

# Networking and HTTP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/http/client/client_spec.cr](spec/std/http/client/client_spec.cr)
- [spec/std/http/client/response_spec.cr](spec/std/http/client/response_spec.cr)
- [spec/std/http/cookie_spec.cr](spec/std/http/cookie_spec.cr)
- [spec/std/http/cookies_spec.cr](spec/std/http/cookies_spec.cr)
- [spec/std/http/headers_spec.cr](spec/std/http/headers_spec.cr)
- [spec/std/http/http_spec.cr](spec/std/http/http_spec.cr)
- [spec/std/http/params_spec.cr](spec/std/http/params_spec.cr)
- [spec/std/http/request_spec.cr](spec/std/http/request_spec.cr)
- [spec/std/http/server/handlers/compress_handler_spec.cr](spec/std/http/server/handlers/compress_handler_spec.cr)
- [spec/std/uri/params_spec.cr](spec/std/uri/params_spec.cr)
- [spec/std/uri_spec.cr](spec/std/uri_spec.cr)
- [src/http/client.cr](src/http/client.cr)
- [src/http/client/response.cr](src/http/client/response.cr)
- [src/http/common.cr](src/http/common.cr)
- [src/http/cookie.cr](src/http/cookie.cr)
- [src/http/headers.cr](src/http/headers.cr)
- [src/http/params.cr](src/http/params.cr)
- [src/http/request.cr](src/http/request.cr)
- [src/http/server/handlers/compress_handler.cr](src/http/server/handlers/compress_handler.cr)
- [src/uri.cr](src/uri.cr)
- [src/uri/encoding.cr](src/uri/encoding.cr)
- [src/uri/params.cr](src/uri/params.cr)
- [src/uri/uri_parser.cr](src/uri/uri_parser.cr)

</details>



The Crystal standard library provides a robust suite of networking primitives and high-level HTTP abstractions. This includes low-level socket handling, URI parsing, case-insensitive headers, cookie management, and production-ready `HTTP::Client` and `HTTP::Server` implementations. 

For deep technical details, refer to the child pages:
- [HTTP Client and Server](#5.7.1)
- [Sockets and WebSockets](#5.7.2)

---

## 1. Socket and WebSocket Overview

Crystal abstracts low-level network communication through the `Socket` hierarchy and provides high-level protocol implementations such as WebSockets. Sockets integrate with the event loop to provide fiber-aware, non-blocking I/O operations across TCP, UDP, and UNIX domain sockets.

For comprehensive documentation on TCP/UDP/UNIX sockets, address resolution via `Addrinfo`, and the `HTTP::WebSocket` protocol implementation, see [Sockets and WebSockets](#5.7.2).

Sources: `[src/http/common.cr:1-19]()`

---

## 2. URI Handling and Parsing

The `URI` class represents URI references as defined by [RFC 3986](https://www.ietf.org/rfc/rfc3986.txt), providing constructors and accessors for components such as scheme, host, port, path, query, and fragment `[src/uri.cr:5-75]()`.

### URI Components and Parsing
`URI::Parser` implements a spec-compliant parsing algorithm to extract components from string representations `[src/uri.cr:1-5]()`. IPv6 hosts are automatically detected and wrapped in square brackets `[src/uri.cr:102-104]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
    UriParsing["URI String Parsing"]
    end
    subgraph "Code_Entity_Space"
    URIClass["URI\nsrc/uri.cr:75"]
    ParserStruct["URI::Parser\nsrc/uri/uri_parser.cr:3"]
    end
    UriParsing --> URIClass
    URIClass --> ParserStruct
    style URIClass stroke-width:2px
    style ParserStruct stroke-width:2px
```
Sources: `[src/uri.cr:75-184]`, `[src/uri.cr:1-5]`

### Encoding and Query Parameters
`URI` provides methods for percent-encoding and decoding paths and query strings, distinguishing between standard URL encoding and `x-www-form-urlencoded` serialization (`URI.encode_www_form` encodes spaces as `+`, while `.encode_path` uses `%20`) `[src/uri.cr:49-74]()`. `URI::Params` handles query parameter collections `[src/uri/params.cr:1-5]()`.

Sources: `[src/uri.cr:49-74]()`, `[src/uri/params.cr:1-5]()`

---

## 3. HTTP Protocol Architecture

Crystal's HTTP subsystem models requests, responses, headers, and parsing routines to support both client-side requests and server-side connection handling.

### Request and Response Models
`HTTP::Request` represents an HTTP request sent by an `HTTP::Client` or received by an `HTTP::Server` `[src/http/request.cr:6-15]()`. It manages request methods, target resources, headers, body streams, and protocol versions.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
    ClientReq["Client Request Handling"]
    ServerParse["Server Request Parsing"]
    end
    subgraph "Code_Entity_Space"
    ReqClass["HTTP::Request\nsrc/http/request.cr:17"]
    HeadersClass["HTTP::Headers\nsrc/http/headers.cr:9"]
    CommonParse["HTTP.parse_headers_and_body\nsrc/http/common.cr:29"]
    end
    ClientReq --> ReqClass
    ServerParse --> CommonParse
    ReqClass --> HeadersClass
    style ReqClass stroke-width:2px
    style CommonParse stroke-width:2px
    style HeadersClass stroke-width:2px
```
Sources: `[src/http/request.cr:17-27]`, `[src/http/common.cr:29-55]`, `[src/http/headers.cr:9-11]`

For details on `HTTP::Client`, `HTTP::Server`, request processors, and middleware handlers (such as static files, logging, and compression), see [HTTP Client and Server](#5.7.1).

Sources: `[src/http/request.cr:6-27]`, `[src/http/common.cr:29-92]()`

---

## 4. Headers and Cookies

HTTP headers and cookies provide metadata transport and state management across connections.

### HTTP Headers
`HTTP::Headers` provides a case-insensitive, hash-like container for HTTP headers where keys are normalized and downcased (treating underscores and hyphens interchangeably) `[src/http/headers.cr:3-10]()`. It optimizes memory usage by avoiding array allocations for single-value headers `[src/http/headers.cr:61-66]()`.

Sources: `[src/http/headers.cr:3-66]()`

### Cookies
`HTTP::Cookie` represents an HTTP cookie along with attributes such as `expires`, `max_age`, `domain`, `path`, `secure`, `http_only`, and `samesite` `[src/http/cookie.cr:5-28]()`. It enforces RFC 6265 validation rules on names and values, and automatically manages security prefixes like `__Secure-` and `__Host-` `[src/http/cookie.cr:33-51]()`.

Sources: `[src/http/cookie.cr:5-51]()`

---

## 5. Child Pages Reference

For further details on specific networking and HTTP subsystems, consult the following child pages:
- **[HTTP Client and Server](#5.7.1)** — Deep dive into `HTTP::Client`, `HTTP::Server`, request routing, middleware handlers, cookies, headers, and form parameters.
- **[Sockets and WebSockets](#5.7.2)** — Technical documentation on TCP, UDP, and UNIX sockets, `Addrinfo` resolution, and the WebSocket framing protocol.

Sources: `[src/http/request.cr:1-5]()`, `[src/uri.cr:1-5]()`

---

# Page: HTTP Client and Server

# HTTP Client and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/data/static_file_handler/foo/bar.txt](spec/std/data/static_file_handler/foo/bar.txt)
- [spec/std/data/static_file_handler/test.txt.gz](spec/std/data/static_file_handler/test.txt.gz)
- [spec/std/http/client/client_spec.cr](spec/std/http/client/client_spec.cr)
- [spec/std/http/client/response_spec.cr](spec/std/http/client/response_spec.cr)
- [spec/std/http/cookie_spec.cr](spec/std/http/cookie_spec.cr)
- [spec/std/http/cookies_spec.cr](spec/std/http/cookies_spec.cr)
- [spec/std/http/formdata/builder_spec.cr](spec/std/http/formdata/builder_spec.cr)
- [spec/std/http/formdata/parser_spec.cr](spec/std/http/formdata/parser_spec.cr)
- [spec/std/http/formdata_spec.cr](spec/std/http/formdata_spec.cr)
- [spec/std/http/headers_spec.cr](spec/std/http/headers_spec.cr)
- [spec/std/http/http_spec.cr](spec/std/http/http_spec.cr)
- [spec/std/http/params_spec.cr](spec/std/http/params_spec.cr)
- [spec/std/http/request_spec.cr](spec/std/http/request_spec.cr)
- [spec/std/http/server/handlers/compress_handler_spec.cr](spec/std/http/server/handlers/compress_handler_spec.cr)
- [spec/std/http/server/handlers/error_handler_spec.cr](spec/std/http/server/handlers/error_handler_spec.cr)
- [spec/std/http/server/handlers/handler_spec.cr](spec/std/http/server/handlers/handler_spec.cr)
- [spec/std/http/server/handlers/log_handler_spec.cr](spec/std/http/server/handlers/log_handler_spec.cr)
- [spec/std/http/server/handlers/static_file_handler_spec.cr](spec/std/http/server/handlers/static_file_handler_spec.cr)
- [spec/std/http/server/handlers/websocket_handler_spec.cr](spec/std/http/server/handlers/websocket_handler_spec.cr)
- [spec/std/http/server/request_processor_spec.cr](spec/std/http/server/request_processor_spec.cr)
- [spec/std/http/server/response_spec.cr](spec/std/http/server/response_spec.cr)
- [spec/std/http/server/server_spec.cr](spec/std/http/server/server_spec.cr)
- [spec/std/http/web_socket_spec.cr](spec/std/http/web_socket_spec.cr)
- [spec/std/mime/multipart/builder_spec.cr](spec/std/mime/multipart/builder_spec.cr)
- [spec/std/mime/multipart/parser_spec.cr](spec/std/mime/multipart/parser_spec.cr)
- [spec/std/mime/multipart_spec.cr](spec/std/mime/multipart_spec.cr)
- [spec/std/mime_spec.cr](spec/std/mime_spec.cr)
- [spec/std/uri/params_spec.cr](spec/std/uri/params_spec.cr)
- [spec/std/uri_spec.cr](spec/std/uri_spec.cr)
- [src/compiler/crystal/tools/dependencies.cr](src/compiler/crystal/tools/dependencies.cr)
- [src/http/client.cr](src/http/client.cr)
- [src/http/client/response.cr](src/http/client/response.cr)
- [src/http/common.cr](src/http/common.cr)
- [src/http/cookie.cr](src/http/cookie.cr)
- [src/http/formdata.cr](src/http/formdata.cr)
- [src/http/formdata/builder.cr](src/http/formdata/builder.cr)
- [src/http/formdata/parser.cr](src/http/formdata/parser.cr)
- [src/http/formdata/part.cr](src/http/formdata/part.cr)
- [src/http/headers.cr](src/http/headers.cr)
- [src/http/params.cr](src/http/params.cr)
- [src/http/request.cr](src/http/request.cr)
- [src/http/server.cr](src/http/server.cr)
- [src/http/server/context.cr](src/http/server/context.cr)
- [src/http/server/handler.cr](src/http/server/handler.cr)
- [src/http/server/handlers/compress_handler.cr](src/http/server/handlers/compress_handler.cr)
- [src/http/server/handlers/error_handler.cr](src/http/server/handlers/error_handler.cr)
- [src/http/server/handlers/log_handler.cr](src/http/server/handlers/log_handler.cr)
- [src/http/server/handlers/static_file_handler.cr](src/http/server/handlers/static_file_handler.cr)
- [src/http/server/handlers/static_file_handler.html](src/http/server/handlers/static_file_handler.html)
- [src/http/server/handlers/websocket_handler.cr](src/http/server/handlers/websocket_handler.cr)
- [src/http/server/request_processor.cr](src/http/server/request_processor.cr)
- [src/http/server/response.cr](src/http/server/response.cr)
- [src/http/web_socket.cr](src/http/web_socket.cr)
- [src/http/web_socket/protocol.cr](src/http/web_socket/protocol.cr)
- [src/mime.cr](src/mime.cr)
- [src/mime/media_type.cr](src/mime/media_type.cr)
- [src/mime/multipart.cr](src/mime/multipart.cr)
- [src/mime/multipart/builder.cr](src/mime/multipart/builder.cr)
- [src/mime/multipart/parser.cr](src/mime/multipart/parser.cr)
- [src/mime/multipart/state.cr](src/mime/multipart/state.cr)
- [src/uri.cr](src/uri.cr)
- [src/uri/encoding.cr](src/uri/encoding.cr)
- [src/uri/params.cr](src/uri/params.cr)
- [src/uri/uri_parser.cr](src/uri/uri_parser.cr)

</details>



This page details Crystal's `HTTP::Client` and `HTTP::Server` classes, which provide functionalities for making HTTP requests and building HTTP servers, respectively. It covers the core components, request processing, various built-in handlers, and how to manage cookies, headers, and parameters.

## HTTP::Client

The `HTTP::Client` class [src/http/client.cr:7-76]() allows you to make HTTP requests to a server. It supports various HTTP methods, handles parameters, and can manage connections for reuse.

### Basic Usage

You can use `HTTP::Client` for one-shot requests or create an instance for reusing connections.

**One-shot usage:**
When used without a block, `HTTP::Client.get` [src/http/client.cr:15-20]() returns an `HTTP::Client::Response` object, and the response body is available as a `String` via `response.body`.

```crystal
require "http/client"

response = HTTP::Client.get "http://www.example.com"
response.status_code      # => 200
response.body.lines.first # => "<!doctype html>"
```

**Streaming with a block:**
When a block is provided, the response body is available as an `IO` via `response.body_io`, allowing for streaming processing.

```crystal
require "http/client"

HTTP::Client.get("http://www.example.com") do |response|
  response.status_code  # => 200
  response.body_io.gets # => "<!doctype html>"
end
```
[src/http/client.cr:37-46]()

**Reusing a connection:**
For multiple requests to the same host, you can create an `HTTP::Client` instance to reuse the underlying connection.
```crystal
require "http/client"

client = HTTP::Client.new "www.example.com"
response = client.get "/"
response.status_code      # => 200
response.body.lines.first # => "<!doctype html>"
client.close
```
[src/http/client.cr:54-60]()

**Warning:** A single `HTTP::Client` instance is not safe for concurrent use by multiple fibers [src/http/client.cr:63-63]().

### Parameters

Parameters can be added to requests using `URI::Params.encode` [src/http/client.cr:24-33](), which converts a `Hash` or `NamedTuple` into a URL-encoded HTTP query string.

```crystal
require "http/client"

params = URI::Params.encode({"author" => "John Doe", "offset" => "20"}) # => "author=John+Doe&offset=20"
response = HTTP::Client.get URI.new("http", "www.example.com", query: params)
response.status_code # => 200
```

### Compression

`HTTP::Client` automatically handles compression. If `compress` is not set to `false` and no `Accept-Encoding` header is explicitly provided, the client adds `"Accept-Encoding": "gzip, deflate"` and decompresses the response body automatically [src/http/client.cr:66-69]().

### Encoding

If a response includes a `Content-Type` header with a charset, that charset is used for encoding the `IO` or `String` body. Invalid bytes are silently ignored [src/http/client.cr:71-75]().

### `HTTP::Client` Initialization

`HTTP::Client` can be initialized with a host string, host and port, or a `URI` object.
- `HTTP::Client.new(host : String, port = nil, tls : TLSContext = nil)` [src/http/client.cr:129-149]()
- `HTTP::Client.new(uri : URI, tls : TLSContext = nil)` [src/http/client.cr:200-204]()

The `tls` parameter determines whether TLS is used. If `true`, a new `OpenSSL::SSL::Context::Client` is created. If `false` or `nil`, TLS is not used. The default port is 80 for HTTP and 443 for HTTPS [src/http/client.cr:148-148]().

#### `HTTP::Client` Host Validation
When initializing `HTTP::Client` with a string, it validates that the string is solely a host and not a full URI.
The `check_host_only` method [src/http/client.cr:161-170]() parses the input string as a URI and raises an `ArgumentError` if it contains a scheme, port, query, user, password, or path segments.

```mermaid
graph TD
    ClientInit["HTTP::Client.new(string)"] --> CheckHost{"Is string a valid host only?"};
    CheckHost -- "Yes" --> InitClient["Initialize client with host"];
    CheckHost -- "No" --> RaiseErr["Raise ArgumentError"];
    RaiseErr -- "Example: http://www.example.com" --> ErrMsg["Raises The string passed to create an HTTP::Client must be just a host"];
    RaiseErr -- "Example: www.example.com:8080" --> ErrMsg;
    RaiseErr -- "Example: example.com/path" --> ErrMsg;
    RaiseErr -- "Example: example.com?query" --> ErrMsg;
```
**Diagram: `HTTP::Client` Host Validation**
Sources: [src/http/client.cr:161-174](), [spec/std/http/client/client_spec.cr:85-96]()

### `HTTP::Client::Response`

The `HTTP::Client::Response` class represents the response received from an HTTP server. It provides access to the status code, headers, and body of the response.

```crystal
class HTTP::Client::Response
  getter status_code : Int32
  getter status_message : String
  getter version : String
  getter headers : Headers
  getter body_io : IO
  getter body : String
  # ...
end
```

The `body_io` getter provides an `IO` object for streaming the response body, while `body` reads the entire body into a `String`.

Sources: [src/http/client.cr:7-76](), [src/http/client.cr:129-149](), [src/http/client.cr:200-204](), [src/http/client.cr:161-170](), [spec/std/http/client/client_spec.cr:85-96]()

---

## HTTP::Server

The `HTTP::Server` class [src/http/server.cr]() provides a way to create HTTP servers in Crystal. It handles incoming requests, processes them through a chain of handlers, and sends responses back to clients.

### Server Initialization and Binding

An `HTTP::Server` is initialized with a block that defines the request handling logic. It can bind to TCP or Unix sockets.

```crystal
server = HTTP::Server.new do |context|
  context.response.content_type = "text/plain"
  context.response.print "Hello, world!"
end
server.listen(8080)
```

The `bind_unused_port` method [spec/std/http/server/server_spec.cr:31-32]() finds an available port, while `bind_tcp` [spec/std/http/server/server_spec.cr:38-38]() binds to a specific TCP port. The `bind` method [spec/std/http/server/server_spec.cr:98-98]() can also accept a `URI` or string to specify the binding address.

### Request Processing Flow

When a request arrives, `HTTP::Server` uses an `HTTP::Server::RequestProcessor` to parse the request line and headers. The `parse_headers_and_body` method [src/http/common.cr:29-100]() in `HTTP` namespace is responsible for reading HTTP headers and determining the body type (e.g., chunked, fixed-length).

```mermaid
graph TD
    ClientReq["Client Request"] --> ServerListen["HTTP::Server.listen"];
    ServerListen --> ProcProcess["HTTP::Server::RequestProcessor.process"];
    ProcProcess --> ReadLine["Read Request Line"];
    ReadLine --> CommonParse["HTTP::Common.parse_headers_and_body"];
    CommonParse --> CheckEncoding{"Transfer-Encoding?"};
    CheckEncoding -- "chunked" --> ChunkedBody["ChunkedContent"];
    CheckEncoding -- "Content-Length" --> FixedBody["FixedLengthContent"];
    CheckEncoding -- "None, mandatory body" --> UnknownBody["UnknownLengthContent"];
    CommonParse --> CheckCompression{"Content-Encoding?"};
    CheckCompression -- "gzip/deflate" --> DecompressBody["Decompress Body"];
    CheckCompression -- "None" --> RawBody["Raw Body"];
    DecompressBody --> YieldBlock["Yield headers, body"];
    RawBody --> YieldBlock;
    YieldBlock --> ContextCreated["HTTP::Server::Context created"];
    ContextCreated --> HandlerChain["Handler Chain"];
    HandlerChain --> RespSent["Response sent to client"];
```
**Diagram: HTTP Request Processing Flow**
Sources: [src/http/server.cr](), [src/http/common.cr:29-100]()

### `HTTP::Request`

The `HTTP::Request` class [src/http/request.cr:17-17]() represents an incoming HTTP request. It encapsulates the method, resource, headers, body, and version.

```crystal
class HTTP::Request
  getter method : String
  @resource : String
  property headers : Headers
  getter body : IO?
  getter version : String
  @cookies : Cookies?
  @query_params : URI::Params?
  @form_params : HTTP::Params?
  @uri : URI?
  # ...
end
```
[src/http/request.cr:18-27]()

Key properties:
- `method`: The HTTP method (e.g., "GET", "POST") [src/http/request.cr:18-18]().
- `resource`: The request target URI [src/http/request.cr:19-19]().
- `headers`: An `HTTP::Headers` object containing request headers [src/http/request.cr:20-20]().
- `body`: An `IO` object representing the request body [src/http/request.cr:21-21]().
- `version`: The HTTP version (e.g., "HTTP/1.1") [src/http/request.cr:22-22]().
- `cookies`: A convenience wrapper for accessing request cookies [src/http/request.cr:88-90]().
- `query_params`: A convenience wrapper for accessing URL query parameters [src/http/request.cr:94-96]().
- `form_params`: A convenience wrapper for parsing `application/x-www-form-urlencoded` body parameters [src/http/request.cr:99-113]().

The `HTTP::Request.from_io` method [src/http/request.cr:170-191]() parses an `HTTP::Request` from an `IO` stream, handling the request line, headers, and body. It also sets `remote_address` and `local_address` if the `IO` responds to those methods [src/http/request.cr:178-184]().

### `HTTP::Server::Response`

The `HTTP::Server::Response` class is used by handlers to construct the response sent back to the client.

Key properties:
- `headers`: An `HTTP::Headers` object for response headers.
- `status`: The HTTP status code.
- `output`: The `IO` to which the response body is written.

Sources: [src/http/server.cr](), [spec/std/http/server/server_spec.cr:31-32](), [spec/std/http/server/server_spec.cr:38-38](), [spec/std/http/server/server_spec.cr:98-98](), [src/http/common.cr:29-100](), [src/http/request.cr:17-191]()

---

## HTTP Handlers

`HTTP::Server` uses a chain of `HTTP::Handler` objects to process requests. Each handler can perform specific tasks like logging, serving static files, or handling errors.

```mermaid
graph TD
    IncomingReq["Incoming Request"] --> ServerNode["HTTP::Server"];
    ServerNode --> Handler1["Handler 1 (e.g., LogHandler)"];
    Handler1 --> Handler2["Handler 2 (e.g., StaticFileHandler)"];
    Handler2 --> Handler3["Handler 3 (e.g., ErrorHandler)"];
    Handler3 --> AppLogic["Application Logic Handler"];
    AppLogic --> RespNode["Response"];
```
**Diagram: HTTP Handler Chain**
Sources: [src/http/server.cr]()

### `HTTP::StaticFileHandler`

The `HTTP::StaticFileHandler` [src/http/server/handlers/static_file_handler.cr:13-14]() serves static files and lists directories from a specified public directory. It supports precompressed content (e.g., `.gz` files) and handles caching.

**Initialization:**
```crystal
handler = HTTP::StaticFileHandler.new("./public", fallthrough: true, directory_listing: true)
```
[src/http/server/handlers/static_file_handler.cr:34-36]()

**Key features:**
- **Directory Listing:** Can list directory contents if `directory_listing` is `true` [src/http/server/handlers/static_file_handler.cr:34-34]().
- **Precompressed Content:** Serves `.gz` files if available and the client accepts `gzip` encoding, and the gzipped file is not older than the original [src/http/server/handlers/static_file_handler.cr:126-134]().
- **Caching:** Adds `Last-Modified` and `Cache-Control` headers and responds with `304 Not Modified` if the client's cache is fresh [src/http/server/handlers/static_file_handler.cr:110-116]().
- **Range Requests:** Supports `Range` headers for partial content delivery [src/http/server/handlers/static_file_handler.cr:163-186]().

The `call` method [src/http/server/handlers/static_file_handler.cr:44-69]() is the entry point for processing requests. It performs checks for request method, path validity, and then determines whether to serve a file, list a directory, or call the next handler.

### `HTTP::LogHandler`

The `HTTP::LogHandler` logs incoming HTTP requests and their responses.

### `HTTP::ErrorHandler`

The `HTTP::ErrorHandler` catches exceptions that occur during request processing and generates an appropriate HTTP error response (defaulting to a `500 Internal Server Error`).

### `HTTP::CompressHandler`

The `HTTP::CompressHandler` compresses the response body if the client supports it via the `Accept-Encoding` header, supporting `gzip` and `deflate` encodings.

Sources: [src/http/server/handlers/static_file_handler.cr:13-186]()

---

## Cookies

Crystal provides `HTTP::Cookie` [src/http/cookie.cr:5-6]() and `HTTP::Cookies` classes for managing HTTP cookies.

### `HTTP::Cookie`

The `HTTP::Cookie` class represents a single HTTP cookie with attributes like `name`, `value`, `path`, `expires`, `domain`, `secure`, `http_only`, `samesite`, and `max_age` [src/http/cookie.cr:18-27]().

**Initialization:**
```crystal
cookie = HTTP::Cookie.new("session_id", "abc123", path: "/", http_only: true)
```
[src/http/cookie.cr:38-42]()

**Validation:**
- Cookie names and values are validated against RFC 6265 [src/http/cookie.cr:71-85](), [src/http/cookie.cr:95-103]().
- Security prefixes like `__Secure-` and `__Host-` are handled, automatically setting `secure`, `path`, and `domain` attributes if not explicitly provided [src/http/cookie.cr:49-50]().

**Serialization:**
- `to_set_cookie_header` [src/http/cookie.cr:140-163]() generates the `Set-Cookie` header string for responses.
- `to_cookie_header` generates the `Cookie` header string for requests.

### `HTTP::Cookies`

The `HTTP::Cookies` class is a collection of `HTTP::Cookie` objects, providing methods to add, retrieve, and manage cookies.

- `HTTP::Request#cookies` [src/http/request.cr:88-90]() provides access to cookies sent by the client.

Sources: [src/http/cookie.cr:5-163](), [src/http/request.cr:88-90]()

---

## Headers

HTTP headers are managed by the `HTTP::Headers` class. This class provides a case-insensitive dictionary-like interface for storing and retrieving header fields.

**Key features:**
- **Case-insensitivity:** Header names are treated case-insensitively.
- **Multiple values:** Supports multiple values for the same header field.
- **Convenience methods:** Provides methods like `add`, `get`, `set`, `delete`, and `includes_word?`.

Sources: [src/http/common.cr]()

---

## URI and Parameters

The `URI` class [src/uri.cr:75-75]() represents a Uniform Resource Identifier as defined by RFC 3986. It allows parsing, constructing, and manipulating URIs and their components.

**Key components:**
- `scheme`: The URI scheme (e.g., "http", "https") [src/uri.cr:87-87]().
- `host`: The host component [src/uri.cr:99-99]().
- `port`: The port number [src/uri.cr:113-113]().
- `path`: The path component [src/uri.cr:125-125]().
- `query`: The query string [src/uri.cr:137-137]().
- `user`, `password`: User information for authentication [src/uri.cr:149-149](), [src/uri.cr:161-161]().
- `fragment`: The fragment identifier [src/uri.cr:173-173]().

### `URI::Params`

The `URI::Params` class provides a higher-level API for handling URL-encoded query parameters, allowing parsing query strings into a hash-like structure and encoding parameters back into a string.

Sources: [src/uri.cr:75-173]()

---

# Page: Sockets and WebSockets

# Sockets and WebSockets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/data/static_file_handler/foo/bar.txt](spec/std/data/static_file_handler/foo/bar.txt)
- [spec/std/data/static_file_handler/test.txt.gz](spec/std/data/static_file_handler/test.txt.gz)
- [spec/std/http/server/handlers/error_handler_spec.cr](spec/std/http/server/handlers/error_handler_spec.cr)
- [spec/std/http/server/handlers/handler_spec.cr](spec/std/http/server/handlers/handler_spec.cr)
- [spec/std/http/server/handlers/log_handler_spec.cr](spec/std/http/server/handlers/log_handler_spec.cr)
- [spec/std/http/server/handlers/static_file_handler_spec.cr](spec/std/http/server/handlers/static_file_handler_spec.cr)
- [spec/std/http/server/handlers/websocket_handler_spec.cr](spec/std/http/server/handlers/websocket_handler_spec.cr)
- [spec/std/http/server/request_processor_spec.cr](spec/std/http/server/request_processor_spec.cr)
- [spec/std/http/server/response_spec.cr](spec/std/http/server/response_spec.cr)
- [spec/std/http/server/server_spec.cr](spec/std/http/server/server_spec.cr)
- [spec/std/http/web_socket_spec.cr](spec/std/http/web_socket_spec.cr)
- [spec/std/openssl/ssl/server_spec.cr](spec/std/openssl/ssl/server_spec.cr)
- [spec/std/socket/address_spec.cr](spec/std/socket/address_spec.cr)
- [spec/std/socket/addrinfo_spec.cr](spec/std/socket/addrinfo_spec.cr)
- [spec/std/socket/socket_spec.cr](spec/std/socket/socket_spec.cr)
- [spec/std/socket/spec_helper.cr](spec/std/socket/spec_helper.cr)
- [spec/std/socket/tcp_server_spec.cr](spec/std/socket/tcp_server_spec.cr)
- [spec/std/socket/tcp_socket_spec.cr](spec/std/socket/tcp_socket_spec.cr)
- [spec/std/socket/udp_socket_spec.cr](spec/std/socket/udp_socket_spec.cr)
- [spec/std/socket/unix_server_spec.cr](spec/std/socket/unix_server_spec.cr)
- [spec/std/socket/unix_socket_spec.cr](spec/std/socket/unix_socket_spec.cr)
- [spec/support/ssl.cr](spec/support/ssl.cr)
- [src/http/server.cr](src/http/server.cr)
- [src/http/server/context.cr](src/http/server/context.cr)
- [src/http/server/handler.cr](src/http/server/handler.cr)
- [src/http/server/handlers/error_handler.cr](src/http/server/handlers/error_handler.cr)
- [src/http/server/handlers/log_handler.cr](src/http/server/handlers/log_handler.cr)
- [src/http/server/handlers/static_file_handler.cr](src/http/server/handlers/static_file_handler.cr)
- [src/http/server/handlers/static_file_handler.html](src/http/server/handlers/static_file_handler.html)
- [src/http/server/handlers/websocket_handler.cr](src/http/server/handlers/websocket_handler.cr)
- [src/http/server/request_processor.cr](src/http/server/request_processor.cr)
- [src/http/server/response.cr](src/http/server/response.cr)
- [src/http/web_socket.cr](src/http/web_socket.cr)
- [src/http/web_socket/protocol.cr](src/http/web_socket/protocol.cr)
- [src/lib_c/x86_64-windows-msvc/c/netioapi.cr](src/lib_c/x86_64-windows-msvc/c/netioapi.cr)
- [src/openssl/ssl/server.cr](src/openssl/ssl/server.cr)
- [src/socket/address.cr](src/socket/address.cr)
- [src/socket/addrinfo.cr](src/socket/addrinfo.cr)
- [src/socket/ip_socket.cr](src/socket/ip_socket.cr)
- [src/socket/tcp_server.cr](src/socket/tcp_server.cr)
- [src/socket/tcp_socket.cr](src/socket/tcp_socket.cr)
- [src/socket/udp_socket.cr](src/socket/udp_socket.cr)
- [src/socket/unix_server.cr](src/socket/unix_server.cr)
- [src/socket/unix_socket.cr](src/socket/unix_socket.cr)

</details>



This page details Crystal's implementation of network sockets, including TCP, UDP, and UNIX domain sockets, as well as the `Addrinfo` resolution mechanism and the WebSocket protocol. It covers the core classes, their functionalities, and how they interact to provide robust networking capabilities.

## Socket Addresses and Address Resolution

Crystal provides an abstraction for network addresses through the `Socket::Address` hierarchy. This allows for handling different types of network endpoints uniformly.

### `Socket::Address`

The `Socket::Address` abstract struct [src/socket/address.cr:5-73]() serves as the base for all socket address types. It defines common properties like `family` (e.g., `Family::INET`, `Family::INET6`, `Family::UNIX`) and `size`.

It provides class methods for parsing addresses from `LibC::Sockaddr*` pointers [src/socket/address.cr:11-42]() and from URIs [src/socket/address.cr:44-67](). The URI parsing supports `ip://`, `tcp://`, `udp://` for IP addresses and `unix://` for UNIX domain sockets [src/socket/address.cr:53-62]().

Sources:
- [src/socket/address.cr:5-73]()
- [spec/std/socket/address_spec.cr:6-34]()

### `Socket::IPAddress`

The `Socket::IPAddress` struct [src/socket/address.cr:75-175]() represents IPv4 and IPv6 addresses. It stores the IP address and port number. Key features include:
- **Initialization**: Can be created from a string IP address and port [src/socket/address.cr:116-146]() or from a `LibC::SockaddrIn*` or `LibC::SockaddrIn6*` pointer [src/socket/address.cr:148-175]().
- **IPv6 Zone IDs**: Supports scoped/zoned IPv6 link-local addresses (e.g., `fe80::abcd%eth0`), handling both interface names and numerical indices for zone identification [src/socket/address.cr:126-141]().
- **String Representation**: Provides `to_s` and `address` methods for formatted output of IP addresses and ports [spec/std/socket/address_spec.cr:87-127]().
- **Domain Resolution**: `IPAddress` itself does not resolve domain names; it expects a literal IP address. For domain resolution, `Addrinfo.resolve` should be used [src/socket/address.cr:81-84]().

Sources:
- [src/socket/address.cr:75-175]()
- [spec/std/socket/address_spec.cr:36-147]()

### `Socket::UNIXAddress`

The `Socket::UNIXAddress` struct represents addresses for UNIX domain sockets, which are identified by a filesystem path [spec/std/socket/address_spec.cr:23-26]().

Sources:
- [src/socket/address.cr:18-18]()
- [spec/std/socket/address_spec.cr:23-26]()

### `Socket::Addrinfo`

The `Socket::Addrinfo` struct [src/socket/addrinfo.cr:20-26]() is responsible for resolving domain names and service names into a list of `Addrinfo` objects, each containing a `Socket::Address` and other socket-related information (family, type, protocol).

**Resolution Process**:
- The `self.resolve` method [src/socket/addrinfo.cr:49-96]() takes a domain, service, and optional parameters like family, type, protocol, and timeout.
- It uses `Crystal::System::Addrinfo.getaddrinfo` [src/socket/addrinfo.cr:150-159]() internally to perform the system-level lookup.
- Domain names are first converted to IDNA encoding using `URI::Punycode.to_ascii` [src/socket/addrinfo.cr:154]().
- It can yield multiple `Addrinfo` results, as a single domain might resolve to several IP addresses.
- Error handling is designed to allow trying multiple addresses before raising an exception [src/socket/addrinfo.cr:65-82]().

**Concurrency**:
- On most platforms, DNS queries are synchronous and block the thread [src/socket/addrinfo.cr:8-13]().
- On Windows 8 and higher, DNS queries are resolved asynchronously [src/socket/addrinfo.cr:14-16]().

**Convenience Methods**:
- `self.tcp(domain, service)` [src/socket/addrinfo.cr:171-173]() resolves for TCP sockets (stream type, TCP protocol).

Sources:
- [src/socket/addrinfo.cr:20-173]()
- [spec/std/socket/addrinfo_spec.cr:1-50]()

## Socket Types

Crystal provides classes for common socket types: TCP, UDP, and UNIX domain sockets. All socket classes inherit from a base `Socket` class.

### `Socket::TCPSocket`

The `Socket::TCPSocket` class implements client-side TCP connections.
- **Initialization**:
    - `TCPSocket.new(family)`: Creates a new TCP socket ready to be connected.
    - `TCPSocket.new(host, port, ...)`: Connects to a remote TCP server, performing DNS resolution via `Addrinfo.tcp`.
- **`open` method**: Provides a block-based API for managing socket lifecycle, ensuring the socket is closed after use.
- **TCP Options**:
    - `tcp_nodelay?` and `tcp_nodelay=`: Control the Nagle algorithm.
    - `tcp_keepalive_idle`, `tcp_keepalive_interval`, `tcp_keepalive_count`: Configure TCP keep-alive settings.

Sources:
- [src/socket/tcp_socket.cr:1-115]()
- [spec/std/socket/tcp_socket_spec.cr:1-100]()

### `Socket::TCPServer`

The `Socket::TCPServer` class implements server-side TCP functionality and includes the `Socket::Server` module.
- **Initialization**:
    - `TCPServer.new(family)`: Creates a new server socket.
    - `TCPServer.new(host, port, ...)`: Binds the server to a specific host and port, then starts listening for connections using `Addrinfo.tcp`.
    - `TCPServer.new(port, ...)`: Binds to all local interfaces on the specified port.
- **`accept?`**: Accepts an incoming client connection, returning a `TCPSocket` for the client or `nil` if the server is closed.

Sources:
- [src/socket/tcp_server.cr:1-126]()
- [spec/std/socket/tcp_server_spec.cr:1-80]()

### `Socket::UDPSocket`

The `Socket::UDPSocket` class provides User Datagram Protocol (UDP) socket functionality.
- **Initialization**: `UDPSocket.new(family)` creates a new UDP socket.
- **Sending/Receiving**:
    - `send(message)`: Sends a message to the connected peer.
    - `receive(max_message_size)`: Receives a text message and the sender's `IPAddress`.
- **Multicast Options**:
    - `multicast_loopback?` and `multicast_loopback=`: Control loopback for multicast packets.
    - `multicast_hops` and `multicast_hops=`: Control the hop limit (TTL).

Sources:
- [src/socket/udp_socket.cr:1-190]()
- [spec/std/socket/udp_socket_spec.cr:1-100]()

### `Socket::UNIXSocket` and `Socket::UNIXServer`

UNIX domain socket implementations for client (`UNIXSocket`) and server (`UNIXServer`) connections via local file paths. `UNIXServer` automatically cleans up existing files upon initialization and deletion [src/socket/unix_server.cr:40-105]().

Sources:
- [src/socket/unix_socket.cr:1-50]()
- [src/socket/unix_server.cr:24-106]()
- [spec/std/socket/unix_socket_spec.cr:1-60]()
- [spec/std/socket/unix_server_spec.cr:1-60]()

## WebSocket Protocol Implementation

Crystal's standard library includes a robust implementation of the WebSocket protocol, enabling both client and server-side WebSocket communication.

### `HTTP::WebSocket::Protocol`

The `HTTP::WebSocket::Protocol` class [src/http/web_socket/protocol.cr:13-49]() handles the low-level framing and unframing of WebSocket messages according to RFC 6455.

**Key Components**:
- **`GUID`**: A constant string used in the WebSocket handshake [src/http/web_socket/protocol.cr:14]().
- **`Flags` enum**: Defines frame flags like `FINAL`, `RSV1`, `RSV2`, `RSV3` [src/http/web_socket/protocol.cr:17-22]().
- **`Opcode` enum**: Defines frame opcodes such as `CONTINUATION`, `TEXT`, `BINARY`, `CLOSE`, `PING`, `PONG` [src/http/web_socket/protocol.cr:24-31]().
- **`PacketInfo` record**: Stores information about a received packet (opcode, size, final flag) [src/http/web_socket/protocol.cr:36-39]().

**Sending and Receiving**:
- `send(data : String)` and `send(data : Bytes)`: Send text or binary payloads [src/http/web_socket/protocol.cr:102-108]().
- `receive(buffer : Bytes)`: Reads an incoming frame into the buffer and returns `PacketInfo` [src/http/web_socket/protocol.cr:122-132]().
- `read_header` and `write_header`: Parse and construct frame headers [src/http/web_socket/protocol.cr:134-147](), [src/http/web_socket/protocol.cr:185-211]().

Sources:
- [src/http/web_socket/protocol.cr:13-263]()
- [spec/std/http/web_socket_spec.cr:1-211]()

### `HTTP::WebSocket`

The `HTTP::WebSocket` class [src/http/web_socket.cr:5-195]() provides a higher-level API for WebSocket communication, wrapping `HTTP::WebSocket::Protocol`. It supports block-based event callbacks (`on_ping`, `on_pong`, `on_message`, `on_binary`, `on_close`) and message streaming (`stream`) [src/http/web_socket.cr:57-76](), [src/http/web_socket.cr:126-131]().

Sources:
- [src/http/web_socket.cr:5-195]()
- [spec/std/http/web_socket_spec.cr:1-861]()

### `HTTP::WebSocketHandler`

The `HTTP::WebSocketHandler` class [src/http/server/handlers/websocket_handler.cr:17-93]() integrates WebSockets into `HTTP::Server`. It validates handshake headers (`Upgrade`, `Connection`, `Sec-WebSocket-Key`, `Sec-WebSocket-Version`), computes `Sec-WebSocket-Accept` using `WebSocket::Protocol.key_challenge`, sets the response status to `switching_protocols`, and yields to the user block with an upgraded `IO` stream [src/http/server/handlers/websocket_handler.cr:23-72]().

Sources:
- [src/http/server/handlers/websocket_handler.cr:17-93]()
- [spec/std/http/server/handlers/websocket_handler_spec.cr:1-50]()

### Diagram: WebSocket Communication Flow

```mermaid
graph TD
    subgraph Client["Client Entities"]
        C["HTTP::WebSocket.new"] -->|"1. Initiates Handshake"| WS_CLIENT_PROTOCOL["HTTP::WebSocket::Protocol"]
        WS_CLIENT_PROTOCOL -->|"2. Sends WebSocket Frames"| IO_CLIENT["IO"]
        IO_CLIENT -->|"3. Receives WebSocket Frames"| WS_CLIENT_PROTOCOL
        WS_CLIENT_PROTOCOL -->|"4. Processes Frames"| C
    end

    subgraph Server["Server Entities"]
        HTTP_SERVER["HTTP::Server"] -->|"A. Receives HTTP Request"| WS_HANDLER["HTTP::WebSocketHandler"]
        WS_HANDLER -->|"B. Checks Upgrade Request"| WS_HANDLER_VALIDATION["websocket_upgrade_request?"]
        WS_HANDLER_VALIDATION -- No --> NEXT_HANDLER["Call Next HTTP Handler"]
        WS_HANDLER_VALIDATION -- Yes --> WS_HANDLER_HANDSHAKE["Perform Handshake"]
        WS_HANDLER_HANDSHAKE -->|"C. Upgrades IO"| IO_SERVER["HTTP::Server::Response#upgrade"]
        IO_SERVER -->|"D. Creates Server Protocol"| WS_SERVER_PROTOCOL["HTTP::WebSocket::Protocol"]
        WS_SERVER_PROTOCOL -->|"E. Creates WebSocket Session"| WS_SERVER_SESSION["HTTP::WebSocket"]
        WS_SERVER_SESSION -->|"F. Processes Frames"| WS_SERVER_PROTOCOL
        WS_SERVER_PROTOCOL -->|"G. Sends WebSocket Frames"| IO_SERVER
    end

    IO_CLIENT <-->|"TCP/TLS Connection"| IO_SERVER
```
Diagram: WebSocket Communication Flow
Sources:
- [src/http/web_socket.cr:5-55]()
- [src/http/web_socket/protocol.cr:13-120]()
- [src/http/server/handlers/websocket_handler.cr:17-73]()

### Diagram: `HTTP::WebSocket` Message Processing

```mermaid
graph TD
    A["HTTP::WebSocket#receive?"] --> B["HTTP::WebSocket::Protocol#read_header"]
    B --> C["HTTP::WebSocket::Protocol#read_opcode"]
    C -- "Opcode::PING" --> D["Call @on_ping handler"]
    C -- "Opcode::PONG" --> E["Call @on_pong handler"]
    C -- "Opcode::CLOSE" --> F["Call @on_close handler"]
    C -- "TEXT/BINARY/CONTINUATION" --> G["HTTP::WebSocket::Protocol#read_payload"]
    G --> H{"Is Frame Final?"}
    H -- No --> I["Append payload to @current_message"]
    H -- Yes --> J{"Determine Message Type"}
    J -- Text Message --> K["Convert @current_message to String"]
    J -- Binary Message --> L["Return @current_message as Bytes"]
    K --> M["Call @on_message handler"]
    L --> N["Call @on_binary handler"]
    M --> O["Return String message"]
    N --> P["Return Bytes message"]
    I --> A
    D --> A
    E --> A
    F --> Q["Set @closed = true, Break loop"]
    Q --> R["Return nil"]
```
Diagram: `HTTP::WebSocket` Message Processing
Sources:
- [src/http/web_socket.cr:183-209]()
- [src/http/web_socket/protocol.cr:120-242]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/csv/csv_build_spec.cr](spec/std/csv/csv_build_spec.cr)
- [spec/std/csv/csv_lex_spec.cr](spec/std/csv/csv_lex_spec.cr)
- [spec/std/csv/csv_parse_spec.cr](spec/std/csv/csv_parse_spec.cr)
- [spec/std/csv/csv_spec.cr](spec/std/csv/csv_spec.cr)
- [spec/std/json/any_spec.cr](spec/std/json/any_spec.cr)
- [spec/std/json/builder_spec.cr](spec/std/json/builder_spec.cr)
- [spec/std/json/lexer_spec.cr](spec/std/json/lexer_spec.cr)
- [spec/std/json/parser_spec.cr](spec/std/json/parser_spec.cr)
- [spec/std/json/pull_parser_spec.cr](spec/std/json/pull_parser_spec.cr)
- [spec/std/json/serializable_spec.cr](spec/std/json/serializable_spec.cr)
- [spec/std/mime/media_type_spec.cr](spec/std/mime/media_type_spec.cr)
- [spec/std/uuid_spec.cr](spec/std/uuid_spec.cr)
- [spec/std/xml/builder_spec.cr](spec/std/xml/builder_spec.cr)
- [spec/std/xml/html_spec.cr](spec/std/xml/html_spec.cr)
- [spec/std/xml/reader_spec.cr](spec/std/xml/reader_spec.cr)
- [spec/std/xml/xml_spec.cr](spec/std/xml/xml_spec.cr)
- [spec/std/xml/xpath_spec.cr](spec/std/xml/xpath_spec.cr)
- [spec/std/yaml/any_spec.cr](spec/std/yaml/any_spec.cr)
- [spec/std/yaml/builder_spec.cr](spec/std/yaml/builder_spec.cr)
- [spec/std/yaml/nodes/builder_spec.cr](spec/std/yaml/nodes/builder_spec.cr)
- [spec/std/yaml/nodes/parser_spec.cr](spec/std/yaml/nodes/parser_spec.cr)
- [spec/std/yaml/schema/core_spec.cr](spec/std/yaml/schema/core_spec.cr)
- [spec/std/yaml/schema/fail_safe_spec.cr](spec/std/yaml/schema/fail_safe_spec.cr)
- [spec/std/yaml/serializable_spec.cr](spec/std/yaml/serializable_spec.cr)
- [spec/std/yaml/yaml_pull_parser_spec.cr](spec/std/yaml/yaml_pull_parser_spec.cr)
- [spec/std/yaml/yaml_spec.cr](spec/std/yaml/yaml_spec.cr)
- [spec/support/string.cr](spec/support/string.cr)
- [src/csv.cr](src/csv.cr)
- [src/csv/builder.cr](src/csv/builder.cr)
- [src/csv/error.cr](src/csv/error.cr)
- [src/csv/lexer.cr](src/csv/lexer.cr)
- [src/csv/lexer/io_based.cr](src/csv/lexer/io_based.cr)
- [src/csv/lexer/string_based.cr](src/csv/lexer/string_based.cr)
- [src/csv/parser.cr](src/csv/parser.cr)
- [src/csv/token.cr](src/csv/token.cr)
- [src/indexable/mutable.cr](src/indexable/mutable.cr)
- [src/json.cr](src/json.cr)
- [src/json/any.cr](src/json/any.cr)
- [src/json/builder.cr](src/json/builder.cr)
- [src/json/lexer.cr](src/json/lexer.cr)
- [src/json/lexer/io_based.cr](src/json/lexer/io_based.cr)
- [src/json/lexer/string_based.cr](src/json/lexer/string_based.cr)
- [src/json/parser.cr](src/json/parser.cr)
- [src/json/pull_parser.cr](src/json/pull_parser.cr)
- [src/json/serialization.cr](src/json/serialization.cr)
- [src/json/token.cr](src/json/token.cr)
- [src/spec/helpers/iterate.cr](src/spec/helpers/iterate.cr)
- [src/uuid.cr](src/uuid.cr)
- [src/xml.cr](src/xml.cr)
- [src/xml/attribute_type.cr](src/xml/attribute_type.cr)
- [src/xml/attributes.cr](src/xml/attributes.cr)
- [src/xml/builder.cr](src/xml/builder.cr)
- [src/xml/document.cr](src/xml/document.cr)
- [src/xml/error.cr](src/xml/error.cr)
- [src/xml/html_parser_options.cr](src/xml/html_parser_options.cr)
- [src/xml/libxml2.cr](src/xml/libxml2.cr)
- [src/xml/namespace.cr](src/xml/namespace.cr)
- [src/xml/node.cr](src/xml/node.cr)
- [src/xml/node/type.cr](src/xml/node/type.cr)
- [src/xml/node_set.cr](src/xml/node_set.cr)
- [src/xml/parser_options.cr](src/xml/parser_options.cr)
- [src/xml/reader.cr](src/xml/reader.cr)
- [src/xml/reader/type.cr](src/xml/reader/type.cr)
- [src/xml/xpath_context.cr](src/xml/xpath_context.cr)
- [src/yaml.cr](src/yaml.cr)
- [src/yaml/any.cr](src/yaml/any.cr)
- [src/yaml/builder.cr](src/yaml/builder.cr)
- [src/yaml/lib_yaml.cr](src/yaml/lib_yaml.cr)
- [src/yaml/nodes.cr](src/yaml/nodes.cr)
- [src/yaml/nodes/builder.cr](src/yaml/nodes/builder.cr)
- [src/yaml/nodes/parser.cr](src/yaml/nodes/parser.cr)
- [src/yaml/parse_context.cr](src/yaml/parse_context.cr)
- [src/yaml/parser.cr](src/yaml/parser.cr)
- [src/yaml/pull_parser.cr](src/yaml/pull_parser.cr)
- [src/yaml/schema/core.cr](src/yaml/schema/core.cr)
- [src/yaml/schema/core/parser.cr](src/yaml/schema/core/parser.cr)
- [src/yaml/schema/fail_safe.cr](src/yaml/schema/fail_safe.cr)
- [src/yaml/serialization.cr](src/yaml/serialization.cr)

</details>



Crystal provides robust support for serializing and deserializing data formats, primarily focusing on JSON, YAML, XML, and CSV. The standard library offers high-level modules that automate these processes through metaprogramming via `Serializable` modules, as well as low-level parsers, pull parsers, and builders for fine-grained, streaming control.

## JSON

The `JSON` module handles parsing and generating JSON documents. It provides a type-safe interface via `Object.from_json` [src/json/from_json.cr:11-14]() and `#to_json` [src/json/to_json.cr:2-6]().

### Data Flow and Architecture

The JSON subsystem is built on a layered architecture:
1.  **`JSON::Lexer`**: Transforms raw input (String or IO) into a stream of tokens [src/json/lexer.cr:3-35]().
2.  **`JSON::PullParser`**: Consumes tokens on demand, providing a cursor-based API for navigating JSON structures [src/json/pull_parser.cr:1-61](). It maintains a `Kind` enum to track the current state (e.g., `BeginArray`, `Int`, `EOF`) [src/json/pull_parser.cr:62-73]().
3.  **`JSON::Any`**: A recursive wrapper used for dynamic or unknown structures [src/json/any.cr:19-21]().
4.  **`JSON::Builder`**: A streaming API for generating JSON output [src/json/builder.cr:1]().

**JSON Deserialization Flow**

The following diagram illustrates how a JSON string is transformed into a Crystal object using code entities within `JSON::PullParser` and `JSON::Lexer`.

Title: JSON Deserialization Data Flow
```mermaid
graph TD
    Input["StringOrIO"] --> Lexer["JSON::Lexer"]
    Lexer -->|"next_token()"| Token["JSON::Token"]
    Token --> PullParser["JSON::PullParser"]
    PullParser -->|"read_begin_object()"| Object["CrystalObject"]
    PullParser -->|"read_int / read_string"| Fields["InstanceVariables"]
    Object -->|"include"| Serializable["JSON::Serializable"]
```
Sources: [src/json/lexer.cr:3-35](), [src/json/pull_parser.cr:1-61](), [src/json/serialization.cr:5-40](), [src/json/from_json.cr:1-14]()

### `@[JSON::Serializable]`

Including `JSON::Serializable` in a class or struct automatically generates `from_json` and `to_json` methods [src/json/serialization.cr:5-42](). It defines an internal constructor `new(__pull_for_json_serializable pull : ::JSON::PullParser)` to handle field mapping [src/json/serialization.cr:165-174]().

| Property | Description |
| :--- | :--- |
| `key` | The value of the key in the JSON object (by default the name of the instance variable) [src/json/serialization.cr:65](). |
| `ignore` | If `true`, skips this field in serialization and deserialization [src/json/serialization.cr:62](). |
| `ignore_serialize` | If truthy, skips this field in serialization [src/json/serialization.cr:63](). |
| `ignore_deserialize` | If `true`, skips this field in deserialization [src/json/serialization.cr:64](). |
| `root` | Assumes the value is inside a JSON object with a given key [src/json/serialization.cr:66](). |
| `converter` | Specifies an alternate type for parsing and generation. The converter must define `from_json(JSON::PullParser)` and `to_json(value, JSON::Builder)` [src/json/serialization.cr:67](). |
| `presence` | If `true`, a `@{{key}}_present` instance variable will be generated when the key was present (even if it has a `null` value) [src/json/serialization.cr:68](). |
| `emit_null` | If `true`, emits a `null` value for nilable property (by default nulls are not emitted) [src/json/serialization.cr:69](). |

Sources: [src/json/serialization.cr:5-157]()

## YAML

The `YAML` module provides similar capabilities for YAML documents, utilizing `libyaml` bindings for low-level parsing [src/yaml/lib_yaml.cr:1]().

### Core Components
- **`YAML::PullParser`**: Consumes YAML events (scalar, sequence, mapping) [src/yaml/pull_parser.cr:1]().
- **`YAML::Nodes`**: An AST representation of a YAML document [src/yaml/any.cr:31-48]().
- **`YAML::ParseContext`**: Manages anchors and aliases during deserialization to handle YAML's graph structure [src/yaml/from_yaml.cr:12]().
- **`YAML::Any`**: A wrapper for dynamic YAML structures [src/yaml/any.cr:27-29]().

### `@[YAML::Serializable]`

Mirroring the JSON implementation, `YAML::Serializable` generates methods for YAML processing [src/yaml/serialization.cr:5-40](). It supports `Strict` mode to raise on unknown keys and `Unmapped` to store extra keys in a hash [src/yaml/serialization.cr:51-65]().

Title: Serialization Metaprogramming Entities
```mermaid
graph TD
    subgraph "JSON_Space"
        JS["JSON::Serializable"]
        JF["JSON::Field"]
        JO["JSON::Serializable::Options"]
    end
    subgraph "YAML_Space"
        YS["YAML::Serializable"]
        YF["YAML::Field"]
        YO["YAML::Serializable::Options"]
    end
    subgraph "Shared_Concepts"
        Converter["converter: T.from_xxx / to_xxx"]
        Unmapped["JSON::Serializable::Unmapped"]
        Strict["JSON::Serializable::Strict"]
    end
    JS -.-> JF
    YS -.-> YF
    JS --- YS
```
Sources: [src/json/serialization.cr:5-157](), [src/yaml/serialization.cr:5-156]()

## XML

XML support is provided via `libxml2` bindings [src/xml/libxml2.cr:12-19](). Unlike JSON and YAML, XML processing typically involves a DOM-like tree of `XML::Node` objects or a streaming `XML::Reader`.

### `XML::Node` and `XML::Document`
`XML::Node` represents any part of an XML document (elements, attributes, text) [src/xml/node.cr:3-13](). Every node maintains a reference to its owner document [src/xml/node.cr:14-15]().

Key operations include:
- **Attributes**: Accessing element attributes via `attributes` [src/xml/node.cr:81-82]().
- **Navigation**: Moving through the tree via `children` [src/xml/node.cr:96-113]().

### XML Parsing Architecture

Title: XML Library Integration (LibXML2)
```mermaid
graph TD
    XML["XML.parse"] --> LibXML_IO["LibXML.xmlReadIO"]
    LibXML_IO --> DocPtr["LibXML::Doc*"]
    DocPtr --> Document["XML::Document"]
    Document --> Root["XML::Node (Root)"]
    Root --> Children["XML::NodeSet"]
    Children --> Node["XML::Node"]
    Node --> Attributes["XML::Attributes"]
```
Sources: [src/xml/libxml2.cr:73-90](), [src/xml/node.cr:17-30](), [src/xml/libxml2.cr:169-173](), [src/xml/node.cr:153-155]()

## CSV

The `CSV` module provides parsing and building for comma-separated values and tabular data formats. 

### Core Components
- **`CSV::Lexer`**: Scans characters handling delimiters, quotes, and newlines in stream inputs [src/csv/lexer.cr:1]().
- **`CSV::Parser`**: Parses rows and fields into convenient enumerables or direct record structures.
- **`CSV::Builder`**: Generates valid CSV output streams row by row, automatically handling escaping of quotes and delimiters.

Sources: [src/csv.cr:1](), [src/csv/parser.cr:1](), [src/csv/builder.cr:1]()

## Builders

Each major format provides a dedicated builder class for efficient, streaming serialization:
- **`JSON::Builder`**: Writes JSON structures directly to an underlying `IO` without allocating intermediate objects [src/json/builder.cr:1]().
- **`YAML::Nodes::Builder`**: Constructs YAML AST node trees or direct string outputs [src/yaml/builder.cr:1]().
- **`XML::Builder`**: Emits XML elements, attributes, and text nodes sequentially [src/xml/builder.cr:1]().
- **`CSV::Builder`**: Appends fields and rows with proper escaping rules [src/csv/builder.cr:1]().

Sources: [src/json/builder.cr:1](), [src/yaml/builder.cr:1](), [src/xml/builder.cr:1](), [src/csv/builder.cr:1]()

## Enums and Serialization

Enums have specialized serialization logic. By default, they serialize to their underscored name as a string [src/json/to_json.cr:188-235](). 

### Serialization Strategy
- **Regular Enums**: Serialized as a JSON string containing the member name transformed via `String#underscore` [src/json/to_json.cr:188-235]().
- **Flags Enums**: Serialized as a JSON array of underscored member names [src/json/to_json.cr:225-230]().
- **Integer Values**: Using `Enum::ValueConverter.to_json` serializes the member by its underlying integer value [src/json/to_json.cr:237-281]().

### Deserialization Strategy
Deserialization for enums is handled via `Enum.new(pull : JSON::PullParser)` [src/json/from_json.cr:241-264]() or `Enum.new(ctx : YAML::ParseContext, node : YAML::Nodes::Node)` [src/yaml/from_yaml.cr:246-264](). 

- **JSON**: Non-flags enums expect a string; flags enums can accept an array of strings [src/json/from_json.cr:241-264](). Integer types are parsed by checking for overflows and calling `to_i` variants [src/json/from_json.cr:139-153]().
- **YAML**: For non-flags enums, it parses a scalar string and matches it against member names [src/yaml/from_yaml.cr:246-264](). For flags enums, it expects a `YAML::Nodes::Sequence` [src/yaml/from_yaml.cr:248-259]().

Title: Enum Serialization and Deserialization
```mermaid
graph TD
    EnumDef["enum MyEnum"] --> EnumValue["MyEnum::Member"]
    EnumValue -->|"to_json (default)"| JSONString["\"member_name\""]
    EnumValue -->|"to_json (Flags)"| JSONArrayStrings["[\"member_one\", \"member_two\"]"]
    EnumValue -->|"Enum::ValueConverter.to_json"| JSONInt["123"]

    JSONString -->|"Enum.new(JSON::PullParser)"| DeserializedEnum["MyEnum::Member"]
    JSONArrayStrings -->|"Enum.new(JSON::PullParser, Flags)"| DeserializedEnum
    JSONInt -->|"Enum::ValueConverter.new(JSON::PullParser)"| DeserializedEnum

    YAMLString["\"member_name\""] -->|"Enum.new(YAML::ParseContext, YAML::Nodes::Node)"| DeserializedEnum
    YAMLArrayStrings["- member_one\n- member_two"] -->|"Enum.new(YAML::ParseContext, YAML::Nodes::Node, Flags)"| DeserializedEnum
    YAMLInt["123"] -->|"Enum::ValueConverter.new(YAML::ParseContext, YAML::Nodes::Node)"| DeserializedEnum

    EnumValue -->|"to_yaml (default)"| YAMLString
    EnumValue -->|"to_yaml (Flags)"| YAMLArrayStrings
    EnumValue -->|"Enum::ValueConverter.to_yaml"| YAMLInt
```
Sources: [src/json/to_json.cr:188-281](), [src/json/from_json.cr:139-153](), [src/yaml/from_yaml.cr:241-264](), [src/enum.cr:1-103](), [src/json/serialization.cr:5-40](), [src/yaml/serialization.cr:5-40](), [src/enum.cr:145-166](), [src/enum.cr:229-237]()

---

# Page: Concurrency Primitives

# Concurrency Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/atomic_spec.cr](spec/std/atomic_spec.cr)
- [spec/std/channel_spec.cr](spec/std/channel_spec.cr)
- [spec/std/concurrent/select_spec.cr](spec/std/concurrent/select_spec.cr)
- [spec/std/concurrent_spec.cr](spec/std/concurrent_spec.cr)
- [spec/std/crystal/fd_lock_spec.cr](spec/std/crystal/fd_lock_spec.cr)
- [spec/std/mutex_spec.cr](spec/std/mutex_spec.cr)
- [spec/std/spec/hooks_spec.cr](spec/std/spec/hooks_spec.cr)
- [spec/std/spec_helper.cr](spec/std/spec_helper.cr)
- [spec/std/sync/exclusive_spec.cr](spec/std/sync/exclusive_spec.cr)
- [spec/std/sync/shared_spec.cr](spec/std/sync/shared_spec.cr)
- [spec/std/va_list_spec.cr](spec/std/va_list_spec.cr)
- [spec/support/tempfile.cr](spec/support/tempfile.cr)
- [spec/support/wasm32.cr](spec/support/wasm32.cr)
- [src/atomic.cr](src/atomic.cr)
- [src/channel.cr](src/channel.cr)
- [src/channel/select.cr](src/channel/select.cr)
- [src/channel/select/select_action.cr](src/channel/select/select_action.cr)
- [src/channel/select/timeout_action.cr](src/channel/select/timeout_action.cr)
- [src/compiler/crystal/codegen/exception.cr](src/compiler/crystal/codegen/exception.cr)
- [src/compiler/crystal/codegen/once.cr](src/compiler/crystal/codegen/once.cr)
- [src/concurrent.cr](src/concurrent.cr)
- [src/crystal/fd_lock.cr](src/crystal/fd_lock.cr)
- [src/crystal/once.cr](src/crystal/once.cr)
- [src/crystal/rw_lock.cr](src/crystal/rw_lock.cr)
- [src/crystal/spin_lock.cr](src/crystal/spin_lock.cr)
- [src/lib_c/x86_64-windows-msvc/c/stringapiset.cr](src/lib_c/x86_64-windows-msvc/c/stringapiset.cr)
- [src/mutex.cr](src/mutex.cr)
- [src/sync/exclusive.cr](src/sync/exclusive.cr)
- [src/sync/mutex.cr](src/sync/mutex.cr)
- [src/sync/rw_lock.cr](src/sync/rw_lock.cr)
- [src/sync/shared.cr](src/sync/shared.cr)

</details>



Crystal provides a comprehensive suite of concurrency primitives designed to facilitate communication and synchronization between fibers. These range from high-level, CSP-inspired channels to low-level atomic operations, mutual exclusion locks, wait groups, and synchronization helpers located within `src/sync/` [src/channel.cr:6-9]().

Sources: [src/channel.cr:1-9](), [src/atomic.cr:1-12]()

## Channel

A `Channel(T)` enables concurrent communication between fibers without sharing memory or requiring manual lock management [src/channel.cr:6-9](). Channels can be **unbuffered** (default capacity of 0) or **buffered** with a specific capacity [src/channel.cr:83-92]().

### Implementation Detail
Channels use a `Crystal::SpinLock` to protect internal state [src/channel.cr:29](). They maintain two linked lists: `@senders` and `@receivers`, which hold pointers (`Sender(T)` and `Receiver(T)` nodes) to suspended fibers waiting for an operation to complete [src/channel.cr:86-87]().

*   **Unbuffered:** A `send` blocks until a `receive` is ready, and vice-versa.
*   **Buffered:** A `send` only blocks if the internal `@queue` (a `Deque(T)` instantiated when `capacity > 0`) is full [src/channel.cr:89-91, 179-183]().

### Data Flow and Fiber Suspension
When a fiber cannot immediately complete a channel operation, it creates a `Sender` or `Receiver` struct, appends itself to the corresponding linked list, and calls `Fiber.suspend` [src/channel.cr:139-155, 219-227]().

| Method | Behavior on Closed Channel |
| :--- | :--- |
| `send(value)` | Raises `Channel::ClosedError` [src/channel.cr:143-148]() |
| `receive` | Raises `Channel::ClosedError` [src/channel.cr:204]() |
| `receive?` | Returns `nil` [src/channel.cr:214-215]() |
| `close` | Sets `@closed = true` and wakes all blocked fibers [src/channel.cr:108-123]() |

Title: "Channel Entity Mapping and State Flow"
```mermaid
graph TD
    subgraph "Public_API_src_channel_cr"
        CH_NEW["Channel(T).new"]
        CH_SEND["Channel(T)#send"]
        CH_REC["Channel(T)#receive"]
        CH_CLOSE["Channel(T)#close"]
    end

    subgraph "Internal_Structures_src_channel_cr"
        SPIN["Crystal::SpinLock"]
        SEND_NODE["Channel::Sender(T)"]
        REC_NODE["Channel::Receiver(T)"]
        QUEUE["Deque(T)"]
    end

    CH_NEW --> QUEUE
    CH_SEND --> SPIN
    CH_REC --> SPIN
    CH_CLOSE --> SPIN
    SPIN --> SEND_NODE
    SPIN --> REC_NODE
    SPIN --> QUEUE
```

Sources: [src/channel.cr:1-232](), [spec/std/channel_spec.cr:1-232]()

## Select

The `select` keyword and `Channel.select` methods allow a fiber to wait on multiple channel operations simultaneously, executing the first branch that becomes ready [spec/std/concurrent/select_spec.cr:16-22]().

### Execution Logic
1.  **Polling:** It first checks all involved channels to see if any operation can proceed immediately [spec/std/concurrent/select_spec.cr:174-192]().
2.  **Registration:** If none are ready, it registers the current fiber via `SelectContext` into the `senders` or `receivers` lists of every channel involved [src/channel.cr:58, 74]().
3.  **Activation:** The first channel to become ready triggers the context via `try_trigger` [src/channel.cr:45](). This ensures that the fiber is enqueued back into the scheduler only once, even if multiple channels become ready concurrently [spec/std/concurrent/select_spec.cr:109-131]().

Sources: [src/channel.cr:4-5](), [spec/std/concurrent/select_spec.cr:4-131]()

## Mutex, RWLock, and `src/sync` Primitives

`Mutex` and `RWLock` provide mechanisms to protect shared resources. In Crystal, these synchronization primitives are fiber-aware; if a fiber attempts to acquire a locked resource, it is suspended rather than blocking the underlying operating system thread.

### Protection Types
Crystal supports protection modes defined in `Sync::Type` (aliased via `Mutex::Protection`) [src/mutex.cr:20-23]():

| Type | Description |
| :--- | :--- |
| `checked` | (Default) Raises `Sync::Error::Deadlock` if the same fiber tries to lock it recursively [src/sync/mutex.cr:20, 41-43](). |
| `reentrant` | Allows the same fiber to lock the mutex multiple times, maintaining an internal `@counter` [src/sync/mutex.cr:21, 42-44](). |
| `unchecked` | Disables safety checks for raw performance, risking deadlocks if misused [src/sync/mutex.cr:20, 40](). |

### Mutex
The `Mutex` class is a convenience alias for `Sync::Mutex` [src/mutex.cr:20](). It provides deadlock protection by default, raising an exception if a fiber attempts to re-lock it or unlock a mutex it does not own [spec/std/mutex_spec.cr:31-63]().

### RWLock
`Sync::RWLock` allows multiple concurrent readers (via `#read`, `#lock_read`) but exclusive access for a single writer (via `#write`, `#lock_write`) [src/sync/rw_lock.cr:7-18](). It delegates core queueing to an internal `MU` (Mutual Exclusion) structure [src/sync/rw_lock.cr:28]().

Title: "Mutex and Sync Subsystem Entity Mapping"
```mermaid
graph TD
    subgraph "Public_API_src_mutex_cr"
        MTX_ALIAS["Mutex (Alias)"]
        MTX_NEW["Sync::Mutex.new"]
    end

    subgraph "Internal_Logic_src_sync"
        SYNC_MTX["Sync::Mutex"]
        SYNC_RW["Sync::RWLock"]
        SYNC_TYPE["Sync::Type (Protection)"]
        ERR_DEAD["Sync::Error::Deadlock"]
        MU_STRUCT["Sync::MU"]
    end

    MTX_ALIAS --> SYNC_MTX
    MTX_NEW --> SYNC_MTX
    SYNC_MTX --> SYNC_TYPE
    SYNC_RW --> SYNC_TYPE
    SYNC_MTX -- "Recursion_check" --> ERR_DEAD
    SYNC_MTX --> MU_STRUCT
    SYNC_RW --> MU_STRUCT
```

Sources: [src/mutex.cr:1-30](), [src/sync/rw_lock.cr:1-176]()

## Atomic

`Atomic(T)` provides lock-free operations on basic types, including primitive integers, booleans, chars, pointers, and reference types [src/atomic.cr:3-12](). These operations compile directly to LLVM atomic instructions [src/atomic.cr:1]().

### Memory Ordering
Crystal supports memory consistency models via `Atomic::Ordering` [src/atomic.cr:27-33]():
*   `Relaxed`: Only the operation itself is atomic; no inter-thread ordering guarantees [src/atomic.cr:25-28]().
*   `Acquire` / `Release`: Synchronization boundaries [src/atomic.cr:29-30]().
*   `SequentiallyConsistent`: (Default) Strongest guarantee with total global ordering [src/atomic.cr:32]().

### Key Operations
*   `compare_and_set(cmp, new)`: Atomically sets value to `new` only if the current value matches `cmp` [src/atomic.cr:69-71]().
*   `add(value)`, `sub(value)`, `and(value)`: Atomic arithmetic and bitwise modifications [src/atomic.cr:128-165]().

Title: "Atomic Implementation to LLVM Mapping"
```mermaid
graph LR
    subgraph "Crystal_Atomic_src_atomic_cr"
        AT_S["Atomic(T)#set"]
        AT_G["Atomic(T)#get"]
        AT_CAS["Atomic(T)#compare_and_set"]
        AT_RMW["Atomic(T)#add/sub/and"]
    end

    subgraph "LLVM_Intrinsics_src_atomic_cr_Ops"
        OPS_CMPX["Ops.cmpxchg"]
        OPS_RMW["atomicrmw"]
        OPS_LOAD["Ops.load"]
        OPS_STORE["Ops.store"]
    end

    AT_CAS --> OPS_CMPX
    AT_RMW --> OPS_RMW
    AT_G --> OPS_LOAD
    AT_S --> OPS_STORE
```

Sources: [src/atomic.cr:1-166](), [spec/std/atomic_spec.cr:1-136]()

## SpinLock

`Crystal::SpinLock` is a low-level synchronization primitive used internally by the runtime (e.g., inside `Channel` and `Once`) [src/crystal/spin_lock.cr:2]().

Unlike `Sync::Mutex`, a `SpinLock` does not suspend the current fiber. Instead, it busy-waits (spins) using atomic swaps until the lock becomes available [src/crystal/spin_lock.cr:10-18](). It is designed for extremely short critical sections where fiber suspension overhead outweighs spinning. In multi-threaded contexts, it calls `Intrinsics.pause` to optimize CPU pipeline performance [src/crystal/spin_lock.cr:14]().

Sources: [src/crystal/spin_lock.cr:1-43]()

---

# Page: Process and System

# Process and System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/env_spec.cr](spec/std/env_spec.cr)
- [spec/std/io/prefix_suffix_buffer_spec.cr](spec/std/io/prefix_suffix_buffer_spec.cr)
- [spec/std/path_spec.cr](spec/std/path_spec.cr)
- [spec/std/process/exit_reason_spec.cr](spec/std/process/exit_reason_spec.cr)
- [spec/std/process/status_spec.cr](spec/std/process/status_spec.cr)
- [spec/std/process_spec.cr](spec/std/process_spec.cr)
- [spec/std/system_error_spec.cr](spec/std/system_error_spec.cr)
- [spec/std/winerror_spec.cr](spec/std/winerror_spec.cr)
- [src/crystal/system/group.cr](src/crystal/system/group.cr)
- [src/crystal/system/process.cr](src/crystal/system/process.cr)
- [src/crystal/system/unix.cr](src/crystal/system/unix.cr)
- [src/crystal/system/unix/group.cr](src/crystal/system/unix/group.cr)
- [src/crystal/system/unix/path.cr](src/crystal/system/unix/path.cr)
- [src/crystal/system/unix/process.cr](src/crystal/system/unix/process.cr)
- [src/crystal/system/unix/spawn.cr](src/crystal/system/unix/spawn.cr)
- [src/crystal/system/unix/user.cr](src/crystal/system/unix/user.cr)
- [src/crystal/system/user.cr](src/crystal/system/user.cr)
- [src/crystal/system/wasi/group.cr](src/crystal/system/wasi/group.cr)
- [src/crystal/system/wasi/process.cr](src/crystal/system/wasi/process.cr)
- [src/crystal/system/wasi/user.cr](src/crystal/system/wasi/user.cr)
- [src/crystal/system/win32/dir.cr](src/crystal/system/win32/dir.cr)
- [src/crystal/system/win32/env.cr](src/crystal/system/win32/env.cr)
- [src/crystal/system/win32/group.cr](src/crystal/system/win32/group.cr)
- [src/crystal/system/win32/path.cr](src/crystal/system/win32/path.cr)
- [src/crystal/system/win32/process.cr](src/crystal/system/win32/process.cr)
- [src/env.cr](src/env.cr)
- [src/errno.cr](src/errno.cr)
- [src/file/error.cr](src/file/error.cr)
- [src/io/prefix_suffix_buffer.cr](src/io/prefix_suffix_buffer.cr)
- [src/lib_c/x86_64-windows-msvc/c/knownfolders.cr](src/lib_c/x86_64-windows-msvc/c/knownfolders.cr)
- [src/lib_c/x86_64-windows-msvc/c/lm.cr](src/lib_c/x86_64-windows-msvc/c/lm.cr)
- [src/lib_c/x86_64-windows-msvc/c/sddl.cr](src/lib_c/x86_64-windows-msvc/c/sddl.cr)
- [src/lib_c/x86_64-windows-msvc/c/security.cr](src/lib_c/x86_64-windows-msvc/c/security.cr)
- [src/lib_c/x86_64-windows-msvc/c/userenv.cr](src/lib_c/x86_64-windows-msvc/c/userenv.cr)
- [src/path.cr](src/path.cr)
- [src/process.cr](src/process.cr)
- [src/process/capture.cr](src/process/capture.cr)
- [src/process/status.cr](src/process/status.cr)
- [src/system/group.cr](src/system/group.cr)
- [src/system/user.cr](src/system/user.cr)
- [src/system_error.cr](src/system_error.cr)
- [src/winerror.cr](src/winerror.cr)

</details>



The `Process` and `System` modules provide the interface for interacting with the operating system's process management facilities. This includes spawning new processes, managing their lifecycle, handling signals, and accessing environment variables. Crystal provides a platform-agnostic API that abstracts the significant differences between POSIX and Windows process models.

## Process Management

The `Process` class is the primary entry point for executing external commands and managing the current process [src/process.cr:1]().

### Spawning Processes
New processes are created using `Process.new` or `Process.run`. `Process.new` returns a `Process` object immediately, while `Process.run` blocks until the child process completes [src/process.cr:173-174]().

| Method | Returns | Blocking | Use Case |
| :--- | :--- | :--- | :--- |
| `Process.new` | `Process` | No | Asynchronous execution, manual pipe management |
| `Process.run` | `Process::Status` | Yes | Simple command execution where the result is needed immediately [src/process.cr:173-174]() |
| `Process.capture` | `String` | Yes | Executes command and returns its STDOUT as a string [src/process/capture.cr:144-152]() |

`Process.new` and `Process.run` can take arguments as an `Enumerable(String)` or as splat arguments [src/process.cr:171-181](). They raise `File::NotFoundError` if the command does not exist or is not executable, and `IO::Error` for other execution failures [spec/std/process_spec.cr:48-69]().

### Standard I/O Redirection
The `Stdio` alias allows configuring `stdin`, `stdout`, and `stderr` for child processes using three modes defined in `Process::Redirect` [src/process.cr:136-149]():
*   `.Pipe`: Pipe the IO so the parent process can read (or write) to the process IO through `#input`, `#output` or `#error` [src/process.cr:139-141]().
*   `.Close`: Discards the IO [src/process.cr:143-144]().
*   `.Inherit`: Use the IO of the parent process [src/process.cr:146-147]().
*   `IO`: A specific Crystal `IO` object can be passed to redirect output directly to a file or memory buffer [src/process.cr:149]().

### Implementation Data Flow (Unix)
On Unix-like systems, spawning involves a `fork` and `exec` sequence. To prevent race conditions where file descriptors might leak into the child, Crystal uses a `RWLock` during the fork phase [src/crystal/system/unix/process.cr:160-205]().

**Process Spawn Sequence (Unix)**
```mermaid
graph TD
    A["Process.new / Process.run"] --> B["Prepare Args & Env"]
    B --> C["Create Pipe for Error Communication"]
    C --> D["Crystal::System::Process.fork_for_exec"]
    D -- "Parent Process" --> E["Close Write End of Pipe"]
    D -- "Child Process" --> F["Crystal::System::Signal.after_fork_before_exec"]
    F --> G["Reopen I/O (stdin, stdout, stderr)"]
    G --> H["Change Directory (chdir)"]
    H --> I["execvpe (Replace Process Image)"]
    I -- "Success" --> J["New Process Running"]
    I -- "Failure" --> K["Write Error to Pipe"]
    K --> L["LibC._exit 127"]
    E --> M["Read from Pipe"]
    M -- "Error Message/Errno" --> N["Raise IO::Error / RuntimeError"]
    M -- "No Error" --> O["Return Process PID"]
```
Sources: [src/process.cr:136-181](), [src/crystal/system/unix/process.cr:160-205](), [src/crystal/system/unix/spawn.cr:5-59](), [src/crystal/system/process.cr:89-93]()

---

## Process Status and Exit Reasons

When a process terminates, its exit condition is captured in a `Process::Status` object [src/process/status.cr:135](). Crystal maps platform-specific exit codes (e.g., POSIX wait status vs. Windows `NTSTATUS`) to a unified `Process::ExitReason` [src/process/status.cr:9-94]().

### Exit Reason Mapping
The `Process::ExitReason` enum provides high-level categories for termination [src/process/status.cr:9-132]():

| Reason | Unix Source | Windows Source (`NTSTATUS`) |
| :--- | :--- | :--- |
| `Normal` | `exit_signal?` is nil [src/process/status.cr:215-216]() | Status < `0x40000000` [src/process/status.cr:211]() |
| `Aborted` | `SIGABRT`, `SIGKILL`, `SIGQUIT` [src/process/status.cr:217-218]() | `STATUS_FATAL_APP_EXIT` [src/process/status.cr:194-195]() |
| `Interrupted` | `SIGINT` [src/process/status.cr:223-224]() | `STATUS_CONTROL_C_EXIT` [src/process/status.cr:196-197]() |
| `AccessViolation`| `SIGSEGV` [src/process/status.cr:227-228]() | `STATUS_ACCESS_VIOLATION`, `STATUS_STACK_OVERFLOW` [src/process/status.cr:200-201]() |
| `SessionEnded` | `SIGTERM` [src/process/status.cr:221-222]() | `CTRL_LOGOFF_EVENT`, `CTRL_SHUTDOWN_EVENT` [src/process/status.cr:92]() |

The `Process::Status` class provides methods like `exit_code`, `exit_code?`, `system_exit_status`, `success?`, `normal_exit?`, `abnormal_exit?`, `signal_exit?`, and `exit_signal?` to query the termination status [spec/std/process/status_spec.cr:23-117]().

### Code-to-System Mapping: Status Handling
The following diagram illustrates how raw system exit codes are transformed into Crystal objects.

**Process Status Translation**
```mermaid
graph TD
    subgraph "System_Space"
        A["LibC.waitpid (Unix)"] --> B["Int32 @system_exit_status"]
        C["GetExitCodeProcess (Win32)"] --> D["UInt32 @system_exit_status"]
    end

    subgraph "Code_Entity_Space (Process::Status)"
        B --> E["Process::Status.new"]
        D --> E
        E --> F["#exit_reason : ExitReason"]
        E --> G["#exit_code : Int32"]
        E --> H["#success? : Bool"]
    end

    F --> I["ExitReason_Enum"]
    I --> J["Normal"]
    I --> K["Aborted"]
    I --> L["Interrupted"]
    I --> M["AccessViolation"]
```
Sources: [src/process/status.cr:135-186](), [src/crystal/system/unix/process.cr:20-46](), [src/crystal/system/win32/process.cr:61-81](), [src/process/status.cr:189-210]()

---

## Signal Management

Signals provide a mechanism for inter-process communication and handling asynchronous system events. The `Signal` enum defines platform-dependent signal constants [src/signal.cr:49-93]().

### The Signal Loop
Crystal handles signals safely by piping them from the low-level C signal handler to a dedicated fiber. This avoids the "async-signal-safety" limitations of traditional C signal handlers.

1.  **Trap**: `Signal#trap` registers a handler [src/signal.cr:110-118]().
2.  **Kernel Signal**: When the OS sends a signal, the C-level handler captures it. In Unix, this writes the signal value to a self-pipe `@@pipe` [src/crystal/system/unix/signal.cr:15-21](), [src/crystal/system/unix/signal.cr:41-43]().
3.  **Dispatch**: The `start_loop` fiber reads from the pipe and spawns a new fiber to execute the registered Crystal `Handler` [src/crystal/system/unix/signal.cr:91-115]().

`Signal#reset` restores the default OS handler, and `Signal#ignore` clears the handler and prevents the default action [src/signal.cr:138-154]().

### Termination Handling
`Process.on_terminate` is the portable API for handling shutdown requests (e.g., `SIGINT`, `SIGHUP`, `SIGTERM` on Unix; `Ctrl+C`, `Close`, `Shutdown` on Windows) [src/process.cr:95-97](). This method installs a handler that receives a `Process::ExitReason` indicating the cause of termination [src/process.cr:95-97](). `Process.ignore_interrupts!` and `Process.restore_interrupts!` manage the global interrupt handling state [src/process.cr:104-111]().

**Signal System Architecture**
```mermaid
graph LR
    subgraph "OS_Kernel"
        K["Signal (e.g. SIGINT)"]
    end

    subgraph "Crystal_Runtime (Low Level)"
        SA["LibC.sigaction (Unix)"]
        TH["Crystal::System::Signal.writer"]
        WH["LibC.SetConsoleCtrlHandler (Win32)"]
        WHL["Win32_Interrupt_Handler"]
    end

    subgraph "Crystal_Fiber_Space"
        SL["Signal_Loop_Fiber"]
        ISL["Interrupt_Signal_Loop_Fiber (Win32)"]
        UH["User_Block (Proc)"]
    end

    K -- "Unix" --> SA
    SA -- "write to pipe" --> TH
    TH -- "read from pipe" --> SL
    SL -- "spawn & call" --> UH

    K -- "Win32" --> WH
    WH -- "calls" --> WHL
    WHL -- "signals @@interrupt_count" --> ISL
    ISL -- "spawn & call" --> UH
```
Sources: [src/process.cr:95-97](), [src/crystal/system/unix/process.cr:81-103](), [src/crystal/system/win32/process.cr:147-164](), [src/crystal/system/unix/signal.cr:28-50](), [src/crystal/system/unix/signal.cr:91-101]()

---

## Environment Variables

Environment variables are accessed through the `ENV` module, which provides a hash-like interface.

### Access and Modification
*   **Reading**: `ENV["KEY"]` or `ENV.fetch("KEY")`.
*   **Writing**: `ENV["KEY"] = "VALUE"`. Note that this is generally unsafe in multi-threaded environments on POSIX because `setenv` is not thread-safe in most `libc` implementations [src/env.cr:28-40]().
*   **Spawning**: It is recommended to pass environment variables directly to child processes using the `env` argument in `Process.run` rather than modifying the global `ENV` [src/process.cr:178-179]().

### Implementation
On Windows, `ENV` access is case-insensitive [spec/std/env_spec.cr:38-43](). On both platforms, NUL-bytes are disallowed in keys and values [src/env.cr:63-64]().

Sources: [src/process.cr:178-179](), [src/env.cr:28-40](), [src/env.cr:63-64](), [spec/std/env_spec.cr:38-43]()

---

## System Information

The `Process` class also provides metadata about the current execution context:
*   **PID/PPID**: `Process.pid` and `Process.ppid` return the current and parent process identifiers [src/process.cr:25-27](), [src/process.cr:44-46]().
*   **PGID**: `Process.pgid` returns the process group identifier [src/process.cr:30-37]().
*   **Resource Usage**: `Process.times` returns a `Tms` struct containing CPU time spent in userland and kernel mode for the process and its children [src/process.cr:1-9](), [src/process.cr:131-133]().
*   **Debugger Detection**: `Process.debugger_present?` detects if a debugger is attached. On Linux, this is implemented by parsing `/proc/self/status` for `TracerPid` [src/crystal/system/unix/process.cr:117-130](). On Windows, it uses `IsDebuggerPresent` [src/crystal/system/win32/process.cr:206-208]().

Sources: [src/process.cr:1-51](), [src/crystal/system/unix/process.cr:48-70](), [src/crystal/system/unix/process.cr:148-158](), [src/crystal/system/win32/process.cr:99-117](), [src/crystal/system/win32/process.cr:206-208]()

---

## System Errors

The `Errno` enum provides a Crystal-native representation of system error codes, wrapping `libc`'s `errno` [src/errno.cr:4-22](). It allows retrieving the system error message via `Errno#message` [src/errno.cr:28-30]() and accessing the raw integer value. `Errno.value` and `Errno.value=` provide access to the current thread's `errno` [src/errno.cr:48-86]().

Crystal's `IO::Error` and `File::NotFoundError` exceptions often wrap `Errno` values to provide more specific error information [src/file/error.cr:1-3](), [src/system_error.cr:1-3]().

Sources: [src/errno.cr:4-86](), [src/file/error.cr:1-3](), [src/system_error.cr:1-3]()

---

# Page: Security and Cryptography

# Security and Cryptography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/sieve.cr](samples/sieve.cr)
- [scripts/generate_ssl_server_defaults.cr](scripts/generate_ssl_server_defaults.cr)
- [spec/std/crypto/bcrypt/base64_spec.cr](spec/std/crypto/bcrypt/base64_spec.cr)
- [spec/std/crypto/bcrypt/password_spec.cr](spec/std/crypto/bcrypt/password_spec.cr)
- [spec/std/crypto/bcrypt_spec.cr](spec/std/crypto/bcrypt_spec.cr)
- [spec/std/crypto/blowfish_spec.cr](spec/std/crypto/blowfish_spec.cr)
- [spec/std/crypto/subtle_spec.cr](spec/std/crypto/subtle_spec.cr)
- [spec/std/http/spec_helper.cr](spec/std/http/spec_helper.cr)
- [spec/std/io/byte_format_spec.cr](spec/std/io/byte_format_spec.cr)
- [spec/std/oauth/authorization_header_spec.cr](spec/std/oauth/authorization_header_spec.cr)
- [spec/std/oauth/consumer_spec.cr](spec/std/oauth/consumer_spec.cr)
- [spec/std/oauth/request_token_spec.cr](spec/std/oauth/request_token_spec.cr)
- [spec/std/oauth/signature_spec.cr](spec/std/oauth/signature_spec.cr)
- [spec/std/oauth2/access_token_spec.cr](spec/std/oauth2/access_token_spec.cr)
- [spec/std/oauth2/client_spec.cr](spec/std/oauth2/client_spec.cr)
- [spec/std/openssl/cipher_spec.cr](spec/std/openssl/cipher_spec.cr)
- [spec/std/openssl/hmac_spec.cr](spec/std/openssl/hmac_spec.cr)
- [spec/std/openssl/pkcs5_spec.cr](spec/std/openssl/pkcs5_spec.cr)
- [spec/std/openssl/ssl/context_spec.cr](spec/std/openssl/ssl/context_spec.cr)
- [spec/std/openssl/ssl/socket_spec.cr](spec/std/openssl/ssl/socket_spec.cr)
- [spec/std/openssl/x509/certificate_spec.cr](spec/std/openssl/x509/certificate_spec.cr)
- [spec/std/random/isaac_spec.cr](spec/std/random/isaac_spec.cr)
- [spec/std/random/pcg32_spec.cr](spec/std/random/pcg32_spec.cr)
- [spec/std/random/secure_spec.cr](spec/std/random/secure_spec.cr)
- [spec/std/random_spec.cr](spec/std/random_spec.cr)
- [spec/support/channel.cr](spec/support/channel.cr)
- [src/crypto/bcrypt.cr](src/crypto/bcrypt.cr)
- [src/crypto/bcrypt/base64.cr](src/crypto/bcrypt/base64.cr)
- [src/crypto/bcrypt/blowfish.cr](src/crypto/bcrypt/blowfish.cr)
- [src/crypto/bcrypt/password.cr](src/crypto/bcrypt/password.cr)
- [src/crypto/blowfish.cr](src/crypto/blowfish.cr)
- [src/crypto/subtle.cr](src/crypto/subtle.cr)
- [src/io/byte_format.cr](src/io/byte_format.cr)
- [src/oauth/access_token.cr](src/oauth/access_token.cr)
- [src/oauth/authorization_header.cr](src/oauth/authorization_header.cr)
- [src/oauth/consumer.cr](src/oauth/consumer.cr)
- [src/oauth/error.cr](src/oauth/error.cr)
- [src/oauth/oauth.cr](src/oauth/oauth.cr)
- [src/oauth/request_token.cr](src/oauth/request_token.cr)
- [src/oauth/signature.cr](src/oauth/signature.cr)
- [src/oauth2/access_token/access_token.cr](src/oauth2/access_token/access_token.cr)
- [src/oauth2/access_token/bearer.cr](src/oauth2/access_token/bearer.cr)
- [src/oauth2/access_token/mac.cr](src/oauth2/access_token/mac.cr)
- [src/oauth2/client.cr](src/oauth2/client.cr)
- [src/oauth2/error.cr](src/oauth2/error.cr)
- [src/oauth2/error_response.cr](src/oauth2/error_response.cr)
- [src/oauth2/oauth2.cr](src/oauth2/oauth2.cr)
- [src/oauth2/session.cr](src/oauth2/session.cr)
- [src/openssl.cr](src/openssl.cr)
- [src/openssl/algorithm.cr](src/openssl/algorithm.cr)
- [src/openssl/bio.cr](src/openssl/bio.cr)
- [src/openssl/cipher.cr](src/openssl/cipher.cr)
- [src/openssl/hmac.cr](src/openssl/hmac.cr)
- [src/openssl/ktls.cr](src/openssl/ktls.cr)
- [src/openssl/lib_crypto.cr](src/openssl/lib_crypto.cr)
- [src/openssl/lib_ssl.cr](src/openssl/lib_ssl.cr)
- [src/openssl/pkcs5.cr](src/openssl/pkcs5.cr)
- [src/openssl/ssl/context.cr](src/openssl/ssl/context.cr)
- [src/openssl/ssl/defaults.cr](src/openssl/ssl/defaults.cr)
- [src/openssl/ssl/socket.cr](src/openssl/ssl/socket.cr)
- [src/openssl/x509/certificate.cr](src/openssl/x509/certificate.cr)
- [src/random.cr](src/random.cr)
- [src/random/isaac.cr](src/random/isaac.cr)
- [src/random/pcg32.cr](src/random/pcg32.cr)
- [src/random/secure.cr](src/random/secure.cr)

</details>



The `Security and Cryptography` module in Crystal provides essential primitives for secure communication, data integrity, and identity management. It leverages the system's underlying **OpenSSL** or **LibreSSL** libraries for TLS/SSL and low-level cryptographic operations while providing high-level Crystal abstractions for common tasks like password hashing (bcrypt), OAuth/OAuth2 authentication, and digest utilities.

## OpenSSL and TLS/SSL

Crystal's TLS implementation is built on top of `LibSSL` and `LibCrypto` bindings. It supports a wide range of OpenSSL versions (1.1.0 to 4.0+) and LibreSSL (2.0 to 4.0+) [src/openssl/lib_crypto.cr:1-5](), [src/openssl/lib_ssl.cr:7-10]().

### SSL Context

The `OpenSSL::SSL::Context` class represents the configuration for secure socket protocols. It is specialized into `Client` and `Server` subclasses [src/openssl/ssl/context.cr:7-12]().

*   **`Context::Client`**: Generates a new TLS client context with sane defaults. It sets `verify_mode` to `OpenSSL::SSL::VerifyMode::PEER` [src/openssl/ssl/context.cr:42]() and uses `ssl_server` as the default verification parameter [src/openssl/ssl/context.cr:43]().
*   **`Context::Server`**: Generates a new TLS server context. It defaults to `ssl_client` verification parameters [src/openssl/ssl/context.cr:122]().

The context handles certificate chains, private keys, cipher selection, and protocol options (e.g., disabling SSLv3 via `OpenSSL::SSL::Options::NO_SSL_V3`) [src/openssl/lib_ssl.cr:139](). It also provides methods to disable session tickets for TLS 1.3 to avoid broken pipe errors during unidirectional closes [src/openssl/ssl/context.cr:159-165]().

Sources: [src/openssl/lib_crypto.cr:1-5](), [src/openssl/lib_ssl.cr:7-10](), [src/openssl/ssl/context.cr:7-12](), [src/openssl/ssl/context.cr:42-43](), [src/openssl/ssl/context.cr:122](), [src/openssl/lib_ssl.cr:139](), [src/openssl/ssl/context.cr:159-165]()

### SSL Socket

Secure communication is handled by `OpenSSL::SSL::Socket`, which wraps an underlying `IO` object (typically a `TCPSocket`) [src/openssl/ssl/socket.cr:1-3]().

**Data Flow: IO to SSL Encryption**

The interaction between Crystal's `IO` and OpenSSL's C API is managed via a custom **BIO (Basic Input/Output)** abstraction.

1.  The `OpenSSL::SSL::Socket` creates a `LibSSL.ssl_new(context)` handle [src/openssl/ssl/socket.cr:105]().
2.  It instantiates an `OpenSSL::BIO` object wrapping the Crystal `IO`. In modern Crystal versions (1.12.0+), this uses `ReferenceStorage` for optimized memory management [src/openssl/ssl/socket.cr:96-99](), [src/openssl/ssl/socket.cr:111-116]().
3.  The BIO provides C-callback functions (`read`, `write`, `ctrl`) that OpenSSL calls, which in turn call Crystal's `io.read` and `io.write` [src/openssl/bio.cr:14-28]().

#### Code Entity Mapping: TLS Socket Architecture

| System Component | Code Entity | Role |
| :--- | :--- | :--- |
| **SSL State** | `LibSSL::SSL` | Pointer to the C structure holding connection state [src/openssl/lib_ssl.cr:69]() |
| **Transport Wrapper** | `OpenSSL::BIO` | Bridges Crystal `IO` to OpenSSL C callbacks [src/openssl/bio.cr:5-12]() |
| **Client Socket** | `OpenSSL::SSL::Socket::Client` | Implements `ssl_connect` and hostname validation [src/openssl/ssl/socket.cr:2-36]() |
| **Server Socket** | `OpenSSL::SSL::Socket::Server` | Implements `ssl_accept` for incoming handshakes [src/openssl/ssl/socket.cr:54-75]() |

Diagram: TLS Connection Logic
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Socket as "OpenSSL::SSL::Socket::Client"
    participant LibSSL as "LibSSL (C API)"
    participant BIO as "OpenSSL::BIO"
    participant IO as "Underlying IO (TCPSocket)"

    App->>Socket: "new(io, context)"
    Socket->>LibSSL: "ssl_new(context)"
    Socket->>BIO: "new(io)"
    Socket->>LibSSL: "ssl_set_bio(ssl, bio, bio)"
    Socket->>LibSSL: "ssl_connect(ssl)"
    LibSSL->>BIO: "read/write callbacks"
    BIO->>IO: "read/write bytes"
    LibSSL-->>Socket: "Handshake Complete"
    Socket-->>App: "Ready"
```
Sources: [src/openssl/ssl/socket.cr:1-3](), [src/openssl/ssl/socket.cr:105](), [src/openssl/ssl/socket.cr:96-99](), [src/openssl/ssl/socket.cr:111-116](), [src/openssl/bio.cr:14-28](), [src/openssl/lib_ssl.cr:69](), [src/openssl/bio.cr:5-12](), [src/openssl/ssl/socket.cr:2-36](), [src/openssl/ssl/socket.cr:54-75](), [src/openssl/ssl/socket.cr:102-119](), [src/openssl/bio.cr:55-87](), [src/openssl/ssl/socket.cr:28-31]()

## Password Hashing (Bcrypt)

The `Crypto::Bcrypt` module provides a pure Crystal implementation of the bcrypt algorithm [src/crypto/bcrypt.cr:4-6]().

*   **Cost Factor**: Configurable via `DEFAULT_COST` (11), allowing users to scale computational difficulty as hardware improves. Valid costs range from 4 to 31 [src/crypto/bcrypt.cr:33-34]().
*   **Security**: Uses `Random::Secure` for salt generation [src/crypto/bcrypt.cr:64]() and constant-time comparison via `Crypto::Subtle` to prevent timing attacks [src/crypto/bcrypt.cr:2]().
*   **Implementation**: Utilizes a modified Blowfish cipher (`enhance_key_schedule`) to perform the hashing process [src/crypto/bcrypt.cr:131](). The internal `hash_password` method performs 64 iterations of `encrypt_pair` for each pair of the 24-byte cipher text [src/crypto/bcrypt.cr:138-142]().

Sources: [src/crypto/bcrypt.cr:4-6](), [src/crypto/bcrypt.cr:33-34](), [src/crypto/bcrypt.cr:64](), [src/crypto/bcrypt.cr:2](), [src/crypto/bcrypt.cr:131](), [src/crypto/bcrypt.cr:138-142]()

## OAuth and OAuth2

Crystal provides client support for both OAuth 1.0 and OAuth2 protocols.

### OAuth2 Client
The `OAuth2::Client` class facilitates the authorization code flow, client credentials flow, and token refreshing [src/oauth2/client.cr:8-10]().

*   **Authorization**: Generates URIs via `get_authorize_uri`, which handles `client_id`, `redirect_uri`, and optional `scope` and `state` parameters [src/oauth2/client.cr:100-130]().
*   **Token Exchange**: Communicates with the provider using `HTTP::Client` to exchange codes for `AccessToken` objects. It supports both `HTTP Basic` and `Request Body` authentication schemes for client credentials [src/oauth2/client.cr:176-185]().
*   **Authentication**: The `AccessToken` can then be used to authenticate subsequent `HTTP::Client` requests [src/oauth2/access_token/mac.cr:23]().

### OAuth2 Token Types
Crystal supports multiple token types:
1.  **Bearer**: The standard token type where the token itself is the credential [src/oauth2/access_token/bearer.cr]().
2.  **MAC**: A more secure type using a Message Authentication Code calculated from the request method, URI, host, and a nonce. The signature is generated using `OpenSSL::HMAC.digest` with either `SHA1` or `SHA256` [src/oauth2/access_token/mac.cr:37-46]().

Sources: [src/oauth2/client.cr:8-10](), [src/oauth2/client.cr:100-130](), [src/oauth2/client.cr:176-185](), [src/oauth2/access_token/mac.cr:23](), [src/oauth2/access_token/bearer.cr](), [src/oauth2/access_token/mac.cr:37-46]()

## Cryptographic Utilities

### Digest and HMAC
Crystal provides wrappers for common hashing algorithms through the `OpenSSL` module:
*   **Digest**: Hashing algorithms are provided by classes such as `Digest::SHA256` and `Digest::MD5` [src/openssl.cr:15-16](). These are backed by `LibCrypto` functions like `evp_sha256` [src/openssl/lib_crypto.cr:167]().
*   **HMAC**: Implements Hash-based Message Authentication Codes using `OpenSSL::HMAC` and specifying a digest `Algorithm` [src/openssl.cr:17-18]().

Sources: [src/openssl.cr:15-16](), [src/openssl/lib_crypto.cr:167](), [src/openssl.cr:17-18]()

### Randomness
Crystal's `Random` module provides interfaces for generating random values. The default PRNG is `Random::PCG32`, which offers good statistical distribution but is **not cryptographically secure** [src/random.cr:41-45](). For security-sensitive applications, `Random::Secure` should be used, which draws randomness from a system-provided secure source [src/random.cr:46-51]().

The `Random` module also defines a global `#rand` method and delegates to a `Random` instance for methods like `rand`, `next_bool`, and `next_int` [src/random.cr:10-17](). It supports seeding for reproducible sequences [src/random.cr:28-31](). The `split` method allows creating independent instances from an existing one [src/random.cr:110-114]().

#### Code Entity Mapping: Cryptographic Primitives

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Secure Random** | `Random::Secure` | Cryptographically secure random number generation [src/random/secure.cr]() |
| **HMAC** | `OpenSSL::HMAC` | Hash-based Message Authentication Code [src/openssl/hmac.cr]() |
| **Cipher** | `OpenSSL::Cipher` | Symmetric encryption and decryption [src/openssl/cipher.cr]() |
| **Bcrypt** | `Crypto::Bcrypt` | Secure password hashing using Blowfish [src/crypto/bcrypt.cr:29]() |

Diagram: Bcrypt Hashing Data Flow
```mermaid
graph TD
    P["Password String"] --> H["Crypto::Bcrypt.hash_secret"]
    S["Random::Secure.random_bytes"] --> H
    H --> B["Blowfish.enhance_key_schedule"]
    B --> E["blowfish.encrypt_pair (64 iterations)"]
    E --> D["Digest Generation"]
    D --> O["$2a$ Cost $ Salt Digest"]
```
Sources: [src/random.cr:41-45](), [src/random.cr:46-51](), [src/random.cr:10-17](), [src/random.cr:28-31](), [src/random.cr:110-114](), [src/crypto/bcrypt.cr:29](), [src/crypto/bcrypt.cr:54-66](), [src/crypto/bcrypt.cr:129-142]()

---

# Page: Time and Date

# Time and Date

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/data/zoneinfo/Foo/invalid](spec/std/data/zoneinfo/Foo/invalid)
- [spec/std/time/format_spec.cr](spec/std/time/format_spec.cr)
- [spec/std/time/instant_spec.cr](spec/std/time/instant_spec.cr)
- [spec/std/time/location_spec.cr](spec/std/time/location_spec.cr)
- [spec/std/time/span_spec.cr](spec/std/time/span_spec.cr)
- [spec/std/time/time_spec.cr](spec/std/time/time_spec.cr)
- [src/crystal/system/env.cr](src/crystal/system/env.cr)
- [src/crystal/system/time.cr](src/crystal/system/time.cr)
- [src/crystal/system/unix/time.cr](src/crystal/system/unix/time.cr)
- [src/crystal/system/win32/time.cr](src/crystal/system/win32/time.cr)
- [src/lib_c/x86_64-windows-msvc/c/delayimp.cr](src/lib_c/x86_64-windows-msvc/c/delayimp.cr)
- [src/lib_c/x86_64-windows-msvc/c/errhandlingapi.cr](src/lib_c/x86_64-windows-msvc/c/errhandlingapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/fileapi.cr](src/lib_c/x86_64-windows-msvc/c/fileapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/ioapiset.cr](src/lib_c/x86_64-windows-msvc/c/ioapiset.cr)
- [src/lib_c/x86_64-windows-msvc/c/minwinbase.cr](src/lib_c/x86_64-windows-msvc/c/minwinbase.cr)
- [src/lib_c/x86_64-windows-msvc/c/processenv.cr](src/lib_c/x86_64-windows-msvc/c/processenv.cr)
- [src/lib_c/x86_64-windows-msvc/c/processthreadsapi.cr](src/lib_c/x86_64-windows-msvc/c/processthreadsapi.cr)
- [src/lib_c/x86_64-windows-msvc/c/winbase.cr](src/lib_c/x86_64-windows-msvc/c/winbase.cr)
- [src/lib_c/x86_64-windows-msvc/c/winnt.cr](src/lib_c/x86_64-windows-msvc/c/winnt.cr)
- [src/time.cr](src/time.cr)
- [src/time/format.cr](src/time/format.cr)
- [src/time/format/custom/http_date.cr](src/time/format/custom/http_date.cr)
- [src/time/format/custom/iso_8601.cr](src/time/format/custom/iso_8601.cr)
- [src/time/format/custom/rfc_2822.cr](src/time/format/custom/rfc_2822.cr)
- [src/time/format/custom/rfc_3339.cr](src/time/format/custom/rfc_3339.cr)
- [src/time/format/custom/yaml_date.cr](src/time/format/custom/yaml_date.cr)
- [src/time/format/formatter.cr](src/time/format/formatter.cr)
- [src/time/format/parser.cr](src/time/format/parser.cr)
- [src/time/format/pattern.cr](src/time/format/pattern.cr)
- [src/time/instant.cr](src/time/instant.cr)
- [src/time/location.cr](src/time/location.cr)
- [src/time/location/loader.cr](src/time/location/loader.cr)
- [src/time/span.cr](src/time/span.cr)
- [src/time/tz.cr](src/time/tz.cr)

</details>



The purpose of this page is to document Crystal's `Time` struct, `Time::Span`, time zone database and `Time::Location` system, formatting and parsing utilities, and platform-specific clock implementations (`Crystal::System::Time`). The implementation follows the proleptic Gregorian calendar as specified in ISO 8601 [src/time.cr:7-8]().

## 1. Core Data Structures

The system distinguishes between wall clock time (calendaric) and monotonic time (measuring elapsed duration).

### Time Struct
`Time` represents an instant in incremental time observed in a specific `Time::Location` [src/time.cr:3-5](). Internally, it is stored as an `Int64` representing seconds from epoch (`0001-01-01 00:00:00Z`) and an `Int32` representing the nanosecond-of-second in the range `0..999_999_999` [src/time.cr:11-13](). The supported range is `0001-01-01 00:00:00.0` to `9999-12-31 23:59:59.999_999_999` [src/time.cr:15-16]().

### Time::Span Struct
`Time::Span` represents a period of time [src/time/span.cr:1](). It stores `@seconds` as an `Int64` and `@nanoseconds` as an `Int32` in the range `-999_999_999..999_999_999`, maintaining matching signs between seconds and nanoseconds [src/time/span.cr:50-55](). During initialization, nanoseconds are normalized and overflows are added to seconds [src/time/span.cr:66-81]().

**Diagram: Natural Language Space to Code Entity Space: System Clock Acquisition**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_UTC["WallClockTimeUTC"]
        NS_MONO["MonotonicClockElapsed"]
    end

    subgraph "CodeEntitySpace"
        SYS_TIME["Crystal::System::Time"]
        COMP_UTC["Crystal::System::Time.compute_utc_seconds_and_nanoseconds"]
        MONO_FN["Crystal::System::Time.monotonic"]
        LIBC_RT["LibC.clock_gettime"]
        LIBC_WIN["LibC.GetSystemTimePreciseAsFileTime"]
        LIBC_QPC["LibC.QueryPerformanceCounter"]
        T_STRUCT["Time.utc / Time.new"]
    end

    NS_UTC --> SYS_TIME
    NS_MONO --> SYS_TIME
    SYS_TIME --> COMP_UTC
    SYS_TIME --> MONO_FN
    COMP_UTC --> LIBC_RT
    COMP_UTC --> LIBC_WIN
    MONO_FN --> LIBC_QPC
    LIBC_RT --> T_STRUCT
    LIBC_WIN --> T_STRUCT
```
Sources: [src/time.cr:3-17](), [src/time/span.cr:1-55](), [src/crystal/system/unix/time.cr:13-45](), [src/crystal/system/win32/time.cr:19-66]()

Sources: [src/time.cr:3-17](), [src/time/span.cr:1-81]()

## 2. Time Zones and Locations

`Time::Location` maps time instants to the zone in use at that time [src/time/location.cr:3-5](). Fixed locations have a single offset (like `UTC`) [src/time/location.cr:9-10](); variable locations contain an array of `Zone` offsets and `ZoneTransition` rules [src/time/location.cr:7-8]().

### Loading Zones
- **Unix**: `Crystal::System::Time.load_localtime` checks `/etc/localtime` symlinks or reads `/etc/localtime` as a fallback zoneinfo file [src/crystal/system/unix/time.cr:127-155](). IANA zone files are loaded via `Time::Location.read_zoneinfo` [src/time/location/loader.cr:121]().
- **Windows**: `Crystal::System::Time.load_localtime` queries `GetDynamicTimeZoneInformation` and maps Windows zone identifiers via registry entries [src/crystal/system/win32/time.cr:73-86]().
- **Android**: Parses Android `tzdata` files using `Time::Location.read_android_tzdata` [src/crystal/system/unix/time.cr:95-110](), [src/time/location/loader.cr:70]().

**Diagram: Natural Language Space to Code Entity Space: Time Zone Loading Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_ZONE["GeographicTimeZoneName"]
        NS_LOCAL["LocalSystemTimezone"]
    end

    subgraph "CodeEntitySpace"
        LOC_LOAD["Time::Location.load"]
        LOADER["Time::Location.load_from_dir_or_zip"]
        READ_ZI["Time::Location.read_zoneinfo"]
        SYS_LOC["Crystal::System::Time.load_localtime"]
        WIN_REG["WindowsRegistry.open?"]
        Z_TRANS["Time::Location::ZoneTransition"]
    end

    NS_ZONE --> LOC_LOAD
    NS_LOCAL --> SYS_LOC
    LOC_LOAD --> LOADER
    LOADER --> READ_ZI
    SYS_LOC --> WIN_REG
    READ_ZI --> Z_TRANS
```
Sources: [src/time/location.cr:3-15](), [src/time/location/loader.cr:46-121](), [src/crystal/system/unix/time.cr:127-155](), [src/crystal/system/win32/time.cr:73-122]()

Sources: [src/time/location.cr:3-15](), [src/time/location/loader.cr:46-202](), [src/crystal/system/unix/time.cr:95-155](), [src/crystal/system/win32/time.cr:73-122]()

## 3. Formatting and Parsing

`Time::Format` implements formatting and parsing through directive patterns [src/time/format.cr:1]().
- `Time::Format::Parser` processes token patterns, managing 12-hour/24-hour clocks, time zones, and calendar week dates (`Time::Format::Parser#time`) [src/time/format/parser.cr:3-90]().
- `Time::Format::Formatter` handles writing `Time` properties to output streams.

| Directive | Description | Example |
| :--- | :--- | :--- |
| `%Y` | Year with century | `2023` |
| `%m` | Month (01..12) | `05` |
| `%d` | Day of month (01..31) | `15` |
| `%H` | Hour (00..23) | `14` |
| `%M` | Minute (00..59) | `30` |
| `%S` | Second (00..59) | `05` |
| `%z` | Time zone offset | `+0200` |
| `%N` | Fractional seconds | `006000000` |

Sources: [src/time/format/parser.cr:3-132]()

## 4. Platform-Specific Clock Implementations

Low-level time acquisition is encapsulated in `Crystal::System::Time` [src/crystal/system/unix/time.cr:9](), [src/crystal/system/win32/time.cr:7]().
- **Unix**: Uses `LibC.clock_gettime` with `LibC::CLOCK_REALTIME` for wall clock time and monotonic steady clocks (`CLOCK_MONOTONIC_RAW` on Darwin, `CLOCK_BOOTTIME` on Linux) [src/crystal/system/unix/time.cr:13-38](). Epoch offset is `62135596800_i64` (`UNIX_EPOCH_IN_SECONDS`) [src/crystal/system/unix/time.cr:10]().
- **Windows**: Uses `LibC.GetSystemTimePreciseAsFileTime` or `LibC.GetSystemTimeAsFileTime` returning a `FILETIME` struct [src/crystal/system/win32/time.cr:19-27](). Windows epoch (`1601-01-01`) is adjusted by `WINDOWS_EPOCH_IN_SECONDS` (`50_491_123_200_i64`) [src/crystal/system/win32/time.cr:8-32](). Monotonic time uses `QueryPerformanceCounter` and `QueryPerformanceFrequency` [src/crystal/system/win32/time.cr:56-66]().

Sources: [src/crystal/system/unix/time.cr:9-50](), [src/crystal/system/win32/time.cr:7-71]()

## 5. Arithmetic, Comparison, and Measuring Time

`Time` and `Time::Span` support full arithmetic and comparison operators:
- Subtracting two `Time` instances yields a `Time::Span` [src/time/span.cr:13-19]().
- Adding or subtracting a `Time::Span` to/from a `Time` shifts the instant [src/time.cr:160]().
- Comparisons evaluate instant equality across different time zones [src/time.cr:113-121]().
- Monotonic clocks should be used for measuring elapsed durations rather than wall clock `Time.local` calls, which are subject to system clock adjustments [src/time.cr:170-189]().

Sources: [src/time.cr:113-189](), [src/time/span.cr:13-19]()

---

# Page: Testing with Spec

# Testing with Spec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/benchmark_spec.cr](spec/std/benchmark_spec.cr)
- [spec/std/spec/context_spec.cr](spec/std/spec/context_spec.cr)
- [spec/std/spec/expectations_spec.cr](spec/std/spec/expectations_spec.cr)
- [spec/std/spec/filters_spec.cr](spec/std/spec/filters_spec.cr)
- [spec/std/spec/junit_formatter_spec.cr](spec/std/spec/junit_formatter_spec.cr)
- [spec/std/spec/list_tags_spec.cr](spec/std/spec/list_tags_spec.cr)
- [spec/std/spec/spec_helper.cr](spec/std/spec/spec_helper.cr)
- [spec/std/spec/tap_formatter_spec.cr](spec/std/spec/tap_formatter_spec.cr)
- [spec/std/spec_spec.cr](spec/std/spec_spec.cr)
- [spec/std/string_scanner_spec.cr](spec/std/string_scanner_spec.cr)
- [src/benchmark.cr](src/benchmark.cr)
- [src/benchmark/bm.cr](src/benchmark/bm.cr)
- [src/benchmark/ips.cr](src/benchmark/ips.cr)
- [src/spec.cr](src/spec.cr)
- [src/spec/cli.cr](src/spec/cli.cr)
- [src/spec/context.cr](src/spec/context.cr)
- [src/spec/dsl.cr](src/spec/dsl.cr)
- [src/spec/example.cr](src/spec/example.cr)
- [src/spec/example/procsy.cr](src/spec/example/procsy.cr)
- [src/spec/example_group/procsy.cr](src/spec/example_group/procsy.cr)
- [src/spec/expectations.cr](src/spec/expectations.cr)
- [src/spec/filters.cr](src/spec/filters.cr)
- [src/spec/formatter.cr](src/spec/formatter.cr)
- [src/spec/item.cr](src/spec/item.cr)
- [src/spec/junit_formatter.cr](src/spec/junit_formatter.cr)
- [src/spec/methods.cr](src/spec/methods.cr)
- [src/spec/source.cr](src/spec/source.cr)
- [src/spec/tap_formatter.cr](src/spec/tap_formatter.cr)
- [src/string_scanner.cr](src/string_scanner.cr)

</details>



The purpose of this section is to document Crystal's built-in testing framework (`Spec`), its domain-specific language (DSL) for writing executable examples, expectation matchers, formatters, the spec runner CLI architecture, and the accompanying benchmarking subsystem.

Sources: [src/spec.cr:4-7](), [src/benchmark.cr:3-4]()

## Core DSL and Structure

The `Spec` module provides a hierarchical structure to organize tests into logical groups and individual examples [src/spec.cr:35-41](). 

* **`describe` / `context`**: Defines an `ExampleGroup` [src/spec/methods.cr:19-32](). These blocks group related tests. `context` is functionally identical to `describe` but emphasizes specific conditional states [src/spec.cr:39-41]().
* **`it`**: Defines a concrete test case (an `Example`) [src/spec/methods.cr:48-50]().
* **`pending`**: Marks a test case as not yet implemented without executing its block [src/spec/methods.cr:67-76](), [src/spec/example.cr:29-32]().
* **Hooks**:
  * `before_each` / `after_each`: Executes setup or teardown logic around every example within the current and nested contexts [src/spec/methods.cr:126-161](), [src/spec/context.cr:24-38]().
  * `before_all` / `after_all`: Executes once before the first or after the last example in an `ExampleGroup` [src/spec/methods.cr:186-216](), [src/spec/context.cr:40-54]().
  * `around_each`: Yields an `Example::Procsy` to control exact execution control flow around an example [src/spec/dsl.cr:157-159](), [src/spec/context.cr:56-84]().

### Spec Entity Relationships
This diagram maps natural language DSL constructs to their underlying object-oriented classes and execution flow within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        D["describe / context"]
        I["it"]
        P["pending"]
    end

    subgraph "CodeEntitySpace"
        RC["Spec::RootContext"]
        EG["Spec::ExampleGroup"]
        EX["Spec::Example"]
        CLI["Spec::CLI"]
    end

    D -->|"instantiates"| EG
    I -->|"instantiates"| EX
    P -->|"instantiates"| EX
    RC -->|"contains"| EG
    EG -->|"contains"| EX
    CLI -->|"manages"| RC
    EX -->|"reports to"| RC
```
Sources: [src/spec/context.cr:4-55](), [src/spec/example.cr:5-17](), [src/spec/methods.cr:1-50](), [src/spec/dsl.cr:7-30]()

Sources: [src/spec.cr:35-41](), [src/spec/methods.cr:19-216](), [src/spec/context.cr:4-84](), [src/spec/example.cr:5-32]()

## Expectations and Matchers

Expectations are established using the `should` and `should_not` methods (monkey-patched onto `Object`). These methods take a matcher object and verify properties of the receiver.

| Matcher | Description | Implementation Class |
| :--- | :--- | :--- |
| `eq(val)` | Equality check (including byte/size verification for Strings) | `EqualExpectation` [src/spec/expectations.cr:3-21]() |
| `be(val)` | Object identity check (`same?`) | `BeExpectation` [src/spec/expectations.cr:59-65]() |
| `be_truthy` / `be_falsey` | Checks for truthiness or falseiness | `BeTruthyExpectation` / `BeFalseyExpectation` [src/spec/expectations.cr:87-114]() |
| `be_nil` | Checks if the value is `nil` | `BeNilExpectation` [src/spec/expectations.cr:117-129]() |
| `be_close(val, delta)` | Floating point proximity check | `CloseExpectation` [src/spec/expectations.cr:132-147]() |
| `be_a(Type)` | Type check (`is_a?`) | `BeAExpectation` [src/spec/expectations.cr:150-162]() |
| `match(regex)` | Regex pattern matching (`=~`) | `MatchExpectation` [src/spec/expectations.cr:215-230]() |
| `contain(val)` | Collection inclusion (`includes?`) | `ContainExpectation` [src/spec/expectations.cr:233-240]() |

### Assertion Logic Flow
When an assertion check fails, the expectation object generates a failure message and raises a `Spec::AssertionFailed` exception [src/spec/dsl.cr:31-32]().

```mermaid
sequenceDiagram
    participant O as "ActualObject"
    participant S as "should"
    participant E as "Spec::EqualExpectation"
    participant RC as "Spec::RootContext"

    O->>S: "should(matcher)"
    S->>E: "match(actual_value)"
    alt MatchFails
        E-->>S: "false"
        S->>E: "failure_message(actual_value)"
        E-->>S: "Expected/Got message"
        S->>RC: "fail(message)"
        Note over RC: "Raises Spec::AssertionFailed"
    else MatchSucceeds
        E-->>S: "true"
    end
```
Sources: [src/spec/expectations.cr:3-240](), [src/spec/methods.cr:81-83](), [src/spec/example.cr:52-54](), [src/spec/dsl.cr:31-32]()

Sources: [src/spec/expectations.cr:1-240](), [src/spec/methods.cr:81-83](), [src/spec/example.cr:52-54](), [src/spec/dsl.cr:31-32]()

## CLI and Spec Runner

The `Spec::CLI` class orchestrates the execution of test suites, handling command-line option parsing, filtering, and reporting [src/spec/cli.cr:11-141]().

### Execution Phases
1. **Initialization**: `Spec.cli` is initialized as a `class_getter` [src/spec/dsl.cr:7]().
2. **Argument Parsing**: `OptionParser` processes flags such as `--tag`, `--example`, and `--line` [src/spec/cli.cr:111-116]().
3. **Registration**: `describe` and `it` blocks execute at load time, constructing the `RootContext` hierarchy [src/spec/methods.cr:19-50](), [src/spec/context.cr:157-168]().
4. **Filtering**: Filters are applied based on tags, file paths, or line numbers during `execute_examples` [src/spec/dsl.cr:215-220]().
5. **Execution**: `at_exit` hooks trigger the test run, and results are passed to registered formatters [src/spec/dsl.cr:186-204](), [src/spec/context.cr:184-186]().

### Key CLI Options
* `--tag TAG`: Runs specs matching a specific tag or excludes them with `~tag` [src/spec.cr:67-70]()
* `--order MODE`: Controls execution order (e.g., `random` with seed reporting) [src/spec.cr:87-92]()
* `--fail-fast`: Aborts test suite execution on the first failure [src/spec/example.cr:54,59]()
* `--junit_output PATH`: Emits a JUnit-compatible XML report via `JUnitFormatter` [src/spec.cr:101-103]()

Sources: [src/spec.cr:93-144](), [src/spec/dsl.cr:162-220](), [src/spec/context.cr:149-197]()

## Formatters

Formatters dictate how execution progress and results are presented. All formatters inherit from `Spec::Formatter` [src/spec/formatter.cr:3-25]().

* **`DotFormatter`**: The default output generator, printing a character representation (`.` for success, `F` for failure, `E` for error, `*` for pending) [src/spec/formatter.cr:28-61](), [src/spec/context.cr:130-136]().
* **`VerboseFormatter`**: Prints the full nested description tree along with individual example results [src/spec/formatter.cr:64-117]().
* **`TAPFormatter`**: Outputs compliance data using the Test Anything Protocol [src/spec.cr:106]().
* **`JUnitFormatter`**: Serializes suite outcomes into XML compatible with CI pipelines [src/spec.cr:101-103]().

### Result Reporting Data Flow
This diagram maps natural language test execution results to code entities responsible for aggregation and formatting output.

```mermaid
graph LR
    subgraph "NaturalLanguageExecution"
        EX["Spec::Example#run"]
    end
    
    subgraph "CodeEntityOrchestration"
        RC["Spec::RootContext#report"]
        RES["Spec::Result"]
    end
    
    subgraph "CodeEntityOutputs"
        DOT["Spec::DotFormatter"]
        JUNIT["Spec::JUnitFormatter"]
    end

    EX -->|"reports status"| RC
    RC -->|"instantiates"| RES
    RC -->|"broadcasts to"| DOT
    RC -->|"broadcasts to"| JUNIT
    DOT -->|"writes to"| STDOUT["CLI.stdout"]
    JUNIT -->|"writes to"| FILE["XMLOutput"]
```
Sources: [src/spec/example.cr:20-63](), [src/spec/context.cr:176-186](), [src/spec/formatter.cr:1-25]()

Sources: [src/spec/formatter.cr:1-143](), [src/spec/context.cr:176-197](), [src/spec/example.cr:20-63]()

## Benchmarking

The `Benchmark` module provides tools for performance analysis, measuring execution time, CPU cycles, and memory consumption [src/benchmark.cr:3-4]().

### `Benchmark.ips`
`Benchmark.ips` calculates iterations per second (IPS) using a two-stage process:
1. **Warmup Stage**: Determines the number of cycles required to run the block for roughly 100ms over a default duration of 2 seconds [src/benchmark/ips.cr:6-8](), [src/benchmark/ips.cr:64-80]().
2. **Calculation Stage**: Runs the block in sets based on the warmup calibration over a default duration of 5 seconds, compiling statistical mean, standard deviation, and memory metrics [src/benchmark/ips.cr:9-13](), [src/benchmark/ips.cr:81-114]().

### Other Benchmarking Utilities
* **`Benchmark.measure`**: Returns a `BM::Tms` struct containing user CPU time, system CPU time, total CPU time, and real elapsed time [src/benchmark.cr:133-143]().
* **`Benchmark.realtime`**: Returns a `Time::Span` measuring elapsed real time [src/benchmark.cr:150-152]().
* **`Benchmark.memory`**: Computes allocated bytes by inspecting garbage collection statistics before and after block execution [src/benchmark.cr:159-163]().

> **Note:** Benchmarks must be compiled with the `--release` flag to ensure valid performance characteristics [src/benchmark.cr:84](), [src/benchmark.cr:91-93]().

Sources: [src/benchmark.cr:1-164](), [src/benchmark/ips.cr:1-213]()

---

# Page: Logging and CLI Utilities

# Logging and CLI Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/pretty_json.cr](samples/pretty_json.cr)
- [spec/compiler/crystal/tools/hierarchy_spec.cr](spec/compiler/crystal/tools/hierarchy_spec.cr)
- [spec/std/colorize_spec.cr](spec/std/colorize_spec.cr)
- [spec/std/log/broadcast_backend_spec.cr](spec/std/log/broadcast_backend_spec.cr)
- [spec/std/log/context_spec.cr](spec/std/log/context_spec.cr)
- [spec/std/log/format_spec.cr](spec/std/log/format_spec.cr)
- [spec/std/log/io_backend_spec.cr](spec/std/log/io_backend_spec.cr)
- [spec/std/log/log_spec.cr](spec/std/log/log_spec.cr)
- [spec/std/log/metadata_spec.cr](spec/std/log/metadata_spec.cr)
- [spec/std/option_parser_spec.cr](spec/std/option_parser_spec.cr)
- [src/colorize.cr](src/colorize.cr)
- [src/compiler/crystal/interpreter/closure_context.cr](src/compiler/crystal/interpreter/closure_context.cr)
- [src/compiler/crystal/interpreter/compiled_block.cr](src/compiler/crystal/interpreter/compiled_block.cr)
- [src/compiler/crystal/interpreter/compiled_def.cr](src/compiler/crystal/interpreter/compiled_def.cr)
- [src/compiler/crystal/interpreter/disassembler.cr](src/compiler/crystal/interpreter/disassembler.cr)
- [src/compiler/crystal/interpreter/local_vars.cr](src/compiler/crystal/interpreter/local_vars.cr)
- [src/compiler/crystal/interpreter/local_vars_gatherer.cr](src/compiler/crystal/interpreter/local_vars_gatherer.cr)
- [src/compiler/crystal/tools/print_hierarchy.cr](src/compiler/crystal/tools/print_hierarchy.cr)
- [src/crystal/datum.cr](src/crystal/datum.cr)
- [src/log.cr](src/log.cr)
- [src/log/backend.cr](src/log/backend.cr)
- [src/log/broadcast_backend.cr](src/log/broadcast_backend.cr)
- [src/log/builder.cr](src/log/builder.cr)
- [src/log/dispatch.cr](src/log/dispatch.cr)
- [src/log/entry.cr](src/log/entry.cr)
- [src/log/format.cr](src/log/format.cr)
- [src/log/io_backend.cr](src/log/io_backend.cr)
- [src/log/json.cr](src/log/json.cr)
- [src/log/log.cr](src/log/log.cr)
- [src/log/main.cr](src/log/main.cr)
- [src/log/memory_backend.cr](src/log/memory_backend.cr)
- [src/log/metadata.cr](src/log/metadata.cr)
- [src/option_parser.cr](src/option_parser.cr)

</details>



This page documents Crystal's built-in utilities for logging and command-line interface (CLI) program development. It covers the `Log` module for structured logging, including severity levels, backends, and metadata handling, as well as `OptionParser` for parsing command-line arguments and `Colorize` for enhancing terminal output.

## Logging

The `Log` module provides a high-performance, structured logging utility for Crystal applications. It supports hierarchical logging sources, multiple severity levels, asynchronous dispatch via various strategies, and structured metadata associated with both the global fiber context and individual log entries.

### System Architecture

The logging system is built around a centralized `Log::Builder` that manages the lifecycle of `Log` instances and their association with `Log::Backend` implementations.

### Logging Data Flow

The following diagram illustrates the path of a log message from the application code to the final output destination, bridging the natural language concepts to the internal class hierarchy.

**Log Emission and Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Code["Application Code"]
        Msg["'User logged in'"]
        Meta["{user_id: 42}"]
    end

    subgraph "Code Entity Space: src/log/"
        Code -->|".info { ... }"| LogObj["Log (src/log/log.cr)"]
        LogObj -->| "Emitter.emit" | Entry["Log::Entry (src/log/entry.cr)"]
        Entry -->| "dispatch" | Backend["Log::Backend (src/log/backend.cr)"]
        
        subgraph "Dispatch Logic (src/log/dispatch.cr)"
            Backend -->| "Sync/Async/Direct" | Dispatcher["Log::Dispatcher"]
            Dispatcher -->| "write" | IO["Log::IOBackend (src/log/io_backend.cr)"]
            Backend -.->| "Fan-out" | Broadcast["Log::BroadcastBackend (src/log/broadcast_backend.cr)"]
        end
        
        IO -->| "Format" | Formatter["Log::Formatter (src/log/format.cr)"]
        Formatter -->| "Write" | STDOUT["IO (STDOUT/File)"]
    end
```
Sources: [src/log.cr:1-50](), [src/log/log.cr:41-89](), [src/log/entry.cr:34-45](), [src/log/io_backend.cr:17-21](), [src/log/dispatch.cr:1-33]()

### Severity Levels

Severity levels are defined in the `Log::Severity` enum and are used to filter messages. Each level has a corresponding method on the `Log` class (e.g., `Log.info`).

| Level | Value | Description |
| :--- | :--- | :--- |
| `Trace` | 0 | Used for tracing the code and finding specific function parts [src/log/entry.cr:4]() |
| `Debug` | 1 | Information diagnostically helpful to people more than just developers [src/log/entry.cr:6]() |
| `Info` | 2 | Generally useful information to log [src/log/entry.cr:8]() |
| `Notice` | 3 | Normal but significant conditions [src/log/entry.cr:10]() |
| `Warn` | 4 | Conditions that can potentially cause oddities but are recoverable [src/log/entry.cr:12]() |
| `Error` | 5 | Errors fatal to an operation but not the whole service [src/log/entry.cr:14]() |
| `Fatal` | 6 | Errors forcing a shutdown of the application [src/log/entry.cr:16]() |
| `None` | 7 | Used only for severity level filter [src/log/entry.cr:18]() |

Sources: [src/log/entry.cr:1-32](), [spec/std/log/log_spec.cr:21-51]()

### Log Sources and Hierarchy

Logs are organized by "sources", which are dot-separated strings (e.g., `db.pool`).
*   **Inheritance**: Sources can be nested. `Log.for("db.pool")` inherits configuration from `db` unless explicitly overridden [src/log/main.cr:12-16]().
*   **Type-based Sources**: Logs can be created for a specific class using `Log.for(type)`. A type `Foo::Bar` corresponds to the source `foo.bar`. Generic arguments are stripped (e.g., `Foo(T)` becomes `foo`) [src/log/main.cr:18-29]().
*   **Top-level**: The default logger `Log` uses an empty string as its source and acts as the root of the hierarchy [src/log/main.cr:36]().

Sources: [src/log/main.cr:1-36](), [src/log/builder.cr:150-159]()

### Structured Metadata

`Log::Metadata` provides immutable, structured data storage for logs. It is used in two ways:
1.  **Contextual Metadata**: Associated with a `Fiber` via `Log.context`. This context is automatically included in every `Log::Entry` created within that fiber [src/log/main.cr:61-64](), [src/log/entry.cr:39]().
2.  **Entry Metadata**: Specific to a single log statement, provided via the `Log::Emitter` DSL yielded to logging blocks [src/log/main.cr:181-213]().

#### Implementation Detail: Metadata Defragmentation
To maintain performance while allowing context extension, `Log::Metadata` uses a parent-link structure [src/log/metadata.cr:17](). When metadata is iterated or accessed, it performs a `defrag` operation to flatten the hierarchy into a single contiguous memory block to optimize future lookups [src/log/metadata.cr:98-121]().

**Metadata Structure Association**
```mermaid
graph LR
    subgraph "Fiber Context (src/log/metadata.cr)"
        F["Fiber (src/log/metadata.cr)"] -->| "logging_context" | MD["Log::Metadata (src/log/metadata.cr)"]
    end

    subgraph "Metadata Entities"
        MD -->| "@parent" | MDP["Log::Metadata (Parent)"]
        MD -->| "@first" | E["Entry (key: Symbol, value: Value)"]
        E -->| "key" | S["Symbol"]
        E -->| "value" | V["Log::Metadata::Value (src/log/metadata.cr)"]
    end

    subgraph "Value Types"
        V -->| "Crystal.datum" | Raw["Nil|Bool|Int32|Int64|UInt32|UInt64|Float32|Float64|String|Time"]
    end
```
Sources: [src/log/metadata.cr:6-32](), [src/log/metadata.cr:204-206](), [src/crystal/datum.cr:1-1]()

### Backends and Configuration

#### Backends
*   **`Log::IOBackend`**: Writes formatted entries to an `IO` (defaults to `STDOUT`). It uses a `Log::Formatter` to convert entries to text [src/log/io_backend.cr:1-28]().
*   **`Log::MemoryBackend`**: Stores entries in an internal array, primarily for testing and inspection [src/log/memory_backend.cr:1]().
*   **`Log::BroadcastBackend`**: A composite backend that dispatches a single log entry to multiple other backends. It is automatically created by the `Log::Builder` when multiple backends are bound to the same source [src/log/builder.cr:108-118](), [src/log/broadcast_backend.cr:1]().

#### Configuration via Builder
`Log::Builder` manages the bindings between source patterns and backends.
*   **`bind`**: Associates a source pattern (e.g., `db.*`, `*`, or `myapp.auth`) with a severity and backend [src/log/builder.cr:22-35]().
*   **`for`**: Returns a `Log` instance for a source, applying all relevant bindings. It uses `WeakRef` to track created logs [src/log/builder.cr:69-84]().
*   **`setup`**: A high-level DSL for configuring the global `Log.builder` [src/log/setup.cr:1]().
*   **`setup_from_env`**: Allows configuration via the `LOG_LEVEL` environment variable [src/log.cr:127-146]().

Sources: [src/log/builder.cr:12-166](), [src/log/main.cr:52-59](), [src/log.cr:84-121]()

### Dispatch Strategies

Logging in Crystal can be synchronous or asynchronous, controlled by the `Log::Dispatcher` [src/log/dispatch.cr:6]().

*   **`DirectDispatcher`**: Stateless dispatcher that delivers log entries immediately in the current fiber [src/log/dispatch.cr:36-42]().
*   **`AsyncDispatcher`**: Uses a `Channel` (default size 2048) and a dedicated worker fiber to process logs without blocking the caller [src/log/dispatch.cr:45-78]().
*   **`SyncDispatcher`**: Delivers entries directly but uses a `Mutex` to ensure thread-safety during delivery [src/log/dispatch.cr:82-94]().

Sources: [src/log/dispatch.cr:1-95]()

### Log Formatting

`Log::Formatter` defines how a `Log::Entry` is transformed into a string. Crystal provides a `Log::StaticFormatter` to build efficient, template-like formatters using the `define_formatter` macro [src/log/format.cr:168-180]().

Key components of a `Log::Entry` available to formatters:
*   `timestamp`: `Time` of emission [src/log/entry.cr:38]().
*   `source`: `String` identifying the logger [src/log/entry.cr:35]().
*   `severity`: `Log::Severity` [src/log/entry.cr:36]().
*   `message`: The actual log text [src/log/entry.cr:37]().
*   `data`: `Log::Metadata` specific to the entry [src/log/entry.cr:40]().
*   `context`: `Log::Metadata` from the `Fiber` context [src/log/entry.cr:39]().
*   `exception`: Optional `Exception` object with backtrace [src/log/entry.cr:41]().

The default `Log::ShortFormat` produces output like:
`2020-05-07T17:40:07.994508000Z   INFO - my.source: Initializing everything` [src/log/format.cr:183-202]().

Sources: [src/log/entry.cr:34-45](), [src/log/format.cr:11-181]()

## CLI Utilities

Crystal provides powerful utilities for building command-line applications: `OptionParser` for argument parsing and `Colorize` for enhancing terminal output.

### OptionParser

The `OptionParser` class provides a robust way to parse command-line arguments, supporting short and long options, arguments for flags, and subcommands. It also includes automatic help message generation and error handling for invalid or missing options.

To use `OptionParser`, it must be explicitly required: `require "option_parser"` [src/option_parser.cr:10]().

#### Basic Usage

`OptionParser.parse` is used to define and process command-line options. It takes a block where options are defined using the `on` method.

```crystal
require "option_parser"

upcase = false
destination = "World"

OptionParser.parse do |parser|
  parser.banner = "Usage: salute [arguments]"
  parser.on("-u", "--upcase", "Upcases the salute") { upcase = true }
  parser.on("-t NAME", "--to=NAME", "Specifies the name to salute") { |name| destination = name }
  parser.on("-h", "--help", "Show this help") do
    puts parser
    exit
  end
  parser.invalid_option do |flag|
    STDERR.puts "ERROR: #{flag} is not a valid option."
    STDERR.puts parser
    exit(1)
  end
  parser.missing_option do |flag|
    STDERR.puts "ERROR: #{flag} is missing an argument."
    STDERR.puts parser
    exit(1)
  end
end

destination = destination.upcase if upcase
puts "Hello #{destination}!"
```
Sources: [src/option_parser.cr:1-42]()

#### Subcommands

`OptionParser` supports subcommands, allowing for complex CLI structures. When a subcommand is parsed, it effectively creates a new parsing context, removing previous subcommands but keeping flags valid [src/option_parser.cr:200-204]().

```crystal
require "option_parser"

verbose = false
salute = false
welcome = false
name = "World"
parser = OptionParser.new do |parser|
  parser.banner = "Usage: example [subcommand] [arguments]"
  parser.on("salute", "Salute a name") do
    salute = true
    parser.banner = "Usage: example salute [arguments]"
    parser.on("-t NAME", "--to=NAME", "Specify the name to salute") { |_name| name = _name }
  end
  parser.on("welcome", "Print a greeting message") do
    welcome = true
    parser.banner = "Usage: example welcome"
  end
  parser.on("-v", "--verbose", "Enabled verbose output") { verbose = true }
  parser.on("-h", "--help", "Show this help") do
    puts parser
    exit
  end
end

parser.parse

if salute
  STDERR.puts "Saluting #{name}" if verbose
  puts "Hello #{name}"
elsif welcome
  STDERR.puts "Welcoming #{name}" if verbose
  puts "Welcome!"
else
  puts parser
  exit(1)
end
```
Sources: [src/option_parser.cr:44-87]()

#### Key Components

*   **`OptionParser.parse(args = ARGV, ...)`**: Class method to create and run a parser with a block [src/option_parser.cr:120-125]().
*   **`OptionParser.new(...)`**: Constructor for creating a parser instance [src/option_parser.cr:130-136]().
*   **`on(flag : String, description : String, &block)`**: Defines a flag or subcommand. Flags can take optional arguments [src/option_parser.cr:215-220]().
*   **`on(short_flag : String, long_flag : String, description : String, &block)`**: Defines a flag with both short and long forms [src/option_parser.cr:222-227]().
*   **`banner`**: Sets the usage message displayed in the help output [src/option_parser.cr:193]().
*   **`invalid_option` / `missing_option`**: Blocks to handle parsing errors [src/option_parser.cr:28-37]().
*   **`gnu_optional_args`**: A property that controls how optional arguments are parsed, specifically whether they must be attached to the flag without a space (GNU convention) [src/option_parser.cr:179]().

Sources: [src/option_parser.cr:1-227]()

### Colorize

The `Colorize` module allows adding ANSI escape codes to strings for terminal output, enabling foreground/background colors and text decorations. It extends `Object` with the `colorize` method.

To use `Colorize`, it must be explicitly required: `require "colorize"` [src/colorize.cr:7]().

#### Basic Usage

The `colorize` method can be called on any object, which will convert it to a string and apply the specified colors or modes.

```crystal
require "colorize"

"foo".colorize(:green)
100.colorize(:red)
[1, 2, 3].colorize(:blue)
```
Sources: [src/colorize.cr:1-16]()

#### Chaining Methods

The `colorize` method returns a `Colorize::Object` instance, allowing method chaining for multiple styles [src/colorize.cr:69-72]().

```crystal
require "colorize"

"foo".colorize.fore(:yellow).back(:blue).mode(:underline)
```
Sources: [src/colorize.cr:74-75]()

#### Color and Mode Options

*   **Foreground Colors**: Can be set using `colorize(:color_name)`, `colorize.fore(:color_name)`, or `colorize.color_name` (e.g., `colorize.green`) [src/colorize.cr:13-25]().
*   **Background Colors**: Can be set using `colorize.back(:color_name)`, `colorize.on(:color_name)`, or `colorize.on_color_name` (e.g., `colorize.on_green`) [src/colorize.cr:28-35]().
*   **RGB and 8-bit Colors**: Supports direct RGB values (`colorize(r, g, b)`) or 8-bit color codes (`colorize(Colorize::Color256.new(code))`) [src/colorize.cr:38-58]().
*   **Text Decorations**: Modes like `underline`, `bold`, `italic`, `blink`, `strikethrough`, etc., can be applied using `colorize.mode(:decoration_name)` or `colorize.decoration_name` [src/colorize.cr:61-66]().

Available ANSI colors include `:black`, `:red`, `:green`, `:yellow`, `:blue`, `:magenta`, `:cyan`, `:light_gray`, `:dark_gray`, `:light_red`, `:light_green`, `:light_yellow`, `:light_blue`, `:light_magenta`, `:light_cyan`, `:white`, and `:default` [src/colorize.cr:97-116]().

#### Enabling/Disabling Colorization

*   **`Colorize.enabled`**: A class property to globally enable or disable colorization. By default, it's enabled if `STDOUT` and `STDERR` are TTYs and `TERM` is not `dumb`, and `NO_COLOR` environment variable is not set [src/colorize.cr:132-135]().
*   **`Colorize.default_enabled?(stdout, stderr)`**: Determines the default enabled state based on TTY status and environment variables [src/colorize.cr:154-159]().
*   **`Colorize::Object#toggle(bool)`**: Temporarily enables or disables colorization for a specific `Colorize::Object` instance, overriding the global setting [src/colorize.cr:78-85]().
*   **`Colorize.reset(io)`**: Resets the color and text decoration of the given `IO` stream [src/colorize.cr:171-173]().

Sources: [src/colorize.cr:1-235](), [spec/std/colorize_spec.cr:35-82]()

**Colorize System Interaction**
```mermaid
graph TD
    AppCode["Application Code"] -->| "Object#colorize" | ColorizeObject["Colorize::Object (src/colorize.cr)"]
    ColorizeObject -->| "to_s" | ANSIEscapeCodes["ANSI Escape Codes"]
    
    subgraph "Configuration"
        ColorizeModule["Colorize Module (src/colorize.cr)"]
        ColorizeModule -->| "enabled?" | GlobalEnabled["Colorize.enabled?"]
        ColorizeModule -->| "default_enabled?(IO, IO)" | DefaultEnabledCheck["Colorize.default_enabled?"]
        DefaultEnabledCheck -->| "IO#tty?" | TTYStatus["Terminal Status"]
        DefaultEnabledCheck -->| "ENV['TERM']" | TermEnv["TERM Environment Variable"]
        DefaultEnabledCheck -->| "ENV['NO_COLOR']" | NoColorEnv["NO_COLOR Environment Variable"]
    end

    ColorizeObject -->| "fore(:color)" | ForegroundColor["Foreground Color"]
    ColorizeObject -->| "back(:color)" | BackgroundColor["Background Color"]
    ColorizeObject -->| "mode(:decoration)" | TextDecoration["Text Decoration"]
    
    ForegroundColor --> ANSIEscapeCodes
    BackgroundColor --> ANSIEscapeCodes
    TextDecoration --> ANSIEscapeCodes
    
    GlobalEnabled --> ColorizeObject
    TTYStatus --> DefaultEnabledCheck
    TermEnv --> DefaultEnabledCheck
    NoColorEnv --> DefaultEnabledCheck
```
Sources: [src/colorize.cr:1-235](), [spec/std/colorize_spec.cr:35-82]()

---

# Page: Compression and Templating

# Compression and Templating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [spec/compiler/crystal/tools/table_print_spec.cr](spec/compiler/crystal/tools/table_print_spec.cr)
- [spec/compiler/lexer/location_spec.cr](spec/compiler/lexer/location_spec.cr)
- [spec/compiler/semantic/doc_spec.cr](spec/compiler/semantic/doc_spec.cr)
- [spec/std/data/test_template2.ecr](spec/std/data/test_template2.ecr)
- [spec/std/data/test_template3.ecr](spec/std/data/test_template3.ecr)
- [spec/std/data/test_template4.ecr](spec/std/data/test_template4.ecr)
- [spec/std/data/test_template5.ecr](spec/std/data/test_template5.ecr)
- [spec/std/data/test_template6.ecr](spec/std/data/test_template6.ecr)
- [spec/std/data/test_template7.ecr](spec/std/data/test_template7.ecr)
- [spec/std/ecr/ecr_lexer_spec.cr](spec/std/ecr/ecr_lexer_spec.cr)
- [spec/std/ecr/ecr_spec.cr](spec/std/ecr/ecr_spec.cr)
- [spec/std/openssl/ssl/hostname_validation_spec.cr](spec/std/openssl/ssl/hostname_validation_spec.cr)
- [spec/std/pp_spec.cr](spec/std/pp_spec.cr)
- [spec/std/pretty_print_spec.cr](spec/std/pretty_print_spec.cr)
- [spec/std/record_spec.cr](spec/std/record_spec.cr)
- [src/compiler/crystal/annotatable.cr](src/compiler/crystal/annotatable.cr)
- [src/compiler/crystal/syntax/location.cr](src/compiler/crystal/syntax/location.cr)
- [src/compiler/crystal/tools/init/template/editorconfig.ecr](src/compiler/crystal/tools/init/template/editorconfig.ecr)
- [src/compress/deflate/reader.cr](src/compress/deflate/reader.cr)
- [src/compress/deflate/writer.cr](src/compress/deflate/writer.cr)
- [src/compress/gzip/writer.cr](src/compress/gzip/writer.cr)
- [src/compress/zip/checksum_writer.cr](src/compress/zip/checksum_writer.cr)
- [src/compress/zlib/writer.cr](src/compress/zlib/writer.cr)
- [src/ecr.cr](src/ecr.cr)
- [src/ecr/lexer.cr](src/ecr/lexer.cr)
- [src/ecr/macros.cr](src/ecr/macros.cr)
- [src/ecr/process.cr](src/ecr/process.cr)
- [src/ecr/processor.cr](src/ecr/processor.cr)
- [src/macros.cr](src/macros.cr)
- [src/pretty_print.cr](src/pretty_print.cr)

</details>



This page documents Crystal's standard library support for data compression and templating. It covers the `Compress` module, which provides implementations for `Deflate`, `Gzip`, `Zlib`, and `Zip` formats, and the Embedded Crystal (ECR) templating engine.

## Compression

The Crystal standard library provides robust support for various compression formats through the `Compress` module. This includes `Deflate`, `Gzip`, `Zlib`, and `Zip` for both reading and writing compressed data streams. These implementations leverage the `IO` abstraction, allowing for flexible integration with different input/output sources like files, memory, or network sockets.

Sources:
- [src/compress/deflate/reader.cr:1-10]()
- [src/compress/deflate/writer.cr:1-10]()

## Core Concepts

At the heart of Crystal's compression utilities is the `IO` abstract class. All compression and decompression classes typically wrap an existing `IO` object, providing a compressed view of the underlying data stream. This design allows for chaining of `IO` objects, where a compressed `IO` can wrap another `IO` (e.g., `IO::File`, `IO::Memory`) and be further wrapped by other `IO` decorators.

The `IO::Buffered` mixin is often used in conjunction with compression `IO`s to improve performance by reducing the number of direct read/write calls to the underlying `IO`.

### `IO` Abstraction

The `IO` class defines two fundamental abstract methods that must be implemented by any concrete `IO` type:
* `read(slice : Bytes)`: Reads data into a byte slice.
* `write(slice : Bytes)`: Writes a byte slice to the IO.

Compression `IO`s implement these methods to handle the compression/decompression logic transparently.

Sources:
- [src/compress/deflate/reader.cr:1-10]()
- [src/compress/deflate/writer.cr:1-10]()

## Deflate Compression

The `Compress::Deflate` module provides classes for Deflate compression and decompression. Deflate is a lossless data compression algorithm that uses a combination of LZ77 and Huffman coding.

### `Compress::Deflate::Reader`

The `Compress::Deflate::Reader` class is used to decompress data compressed with the Deflate algorithm. It wraps an existing `IO` object from which it reads compressed data.

```crystal
require "compress/deflate"

# Example: Decompressing a Deflate stream from memory
compressed_data = Bytes[120, 156, 243, 72, 205, 201, 201, 87, 40, 207, 47, 210, 73, 1, 0, 100, 15, 4, 147]
io = IO::Memory.new(compressed_data)
reader = Compress::Deflate::Reader.new(io)

decompressed_string = reader.gets_to_end
puts decompressed_string # => "Hello, world!"
```

Sources:
- [src/compress/deflate/reader.cr:1-10]()

### `Compress::Deflate::Writer`

The `Compress::Deflate::Writer` class is used to compress data using the Deflate algorithm. It wraps an existing `IO` object to which it writes compressed data.

```crystal
require "compress/deflate"

# Example: Compressing data to an IO::Memory
output_io = IO::Memory.new
writer = Compress::Deflate::Writer.new(output_io)

writer.print "Hello, world!"
writer.close # Important to close to flush all compressed data

puts output_io.to_s.size
```

Sources:
- [src/compress/deflate/writer.cr:1-10]()

## Gzip Compression

The `Compress::Gzip` module provides classes for Gzip compression and decompression. Gzip uses the Deflate algorithm internally and adds a header and footer for integrity checks and metadata.

### `Compress::Gzip::Reader` and `Compress::Gzip::Writer`

The `Compress::Gzip::Reader` and `Compress::Gzip::Writer` classes manage gzipped streams over underlying `IO` instances.

```crystal
require "compress/gzip"

output_io = IO::Memory.new
writer = Compress::Gzip::Writer.new(output_io)

writer.print "Hello, Gzip world!"
writer.close
```

Sources:
- [src/compress/gzip/writer.cr:1-15]()

## Zlib Compression

The `Compress::Zlib` module offers classes for Zlib compression and decompression. It uses the Deflate algorithm along with a compact header and trailer for error checking.

### `Compress::Zlib::Reader` and `Compress::Zlib::Writer`

```crystal
require "compress/zlib"

output_io = IO::Memory.new
writer = Compress::Zlib::Writer.new(output_io)

writer.print "Hello, Zlib world!"
writer.close
```

Sources:
- [src/compress/zlib/writer.cr:1-15]()

## Zip Archive Support

The `Compress::Zip` module provides functionality for working with Zip archives, including entries reading and writing via `Compress::Zip::ChecksumWriter`.

### `Compress::Zip::ChecksumWriter`

`Compress::Zip::ChecksumWriter` is a utility class used internally by the Zip writer to calculate checksums (like CRC32) of data as it's being written.

```crystal
require "compress/zip"

output_io = IO::Memory.new
checksum_writer = Compress::Zip::ChecksumWriter.new(output_io)

data = "Some data to checksum"
checksum_writer.write(data.to_slice)
checksum_writer.close

puts "CRC32: #{checksum_writer.crc32}"
```

Sources:
- [src/compress/zip/checksum_writer.cr:1-10]()

## Implementation Details and IO Chaining

Compression classes follow the decorator pattern, wrapping an `IO` instance and implementing the `IO` interface.

### Diagram: Compression Class Hierarchy

```mermaid
classDiagram
    direction BT
    class IO {
        <<abstract>>
        +read(slice : Bytes) Int32
        +write(slice : Bytes) Nil
    }
    class DeflateReader ["Compress::Deflate::Reader"] {
        -io : IO
        +read(slice : Bytes) Int32
    }
    class DeflateWriter ["Compress::Deflate::Writer"] {
        -io : IO
        +write(slice : Bytes) Nil
    }
    class GzipWriter ["Compress::Gzip::Writer"] {
        -io : IO
        +write(slice : Bytes) Nil
    }
    class ZlibWriter ["Compress::Zlib::Writer"] {
        -io : IO
        +write(slice : Bytes) Nil
    }
    class ZipChecksumWriter ["Compress::Zip::ChecksumWriter"] {
        -io : IO
        +crc32 : UInt32
        +write(slice : Bytes) Nil
    }

    DeflateReader --|> IO
    DeflateWriter --|> IO
    GzipWriter --|> IO
    ZlibWriter --|> IO
    ZipChecksumWriter --|> IO
```
**Diagram: Compression Class Hierarchy**

Sources:
- [src/compress/deflate/reader.cr:1-5]()
- [src/compress/deflate/writer.cr:1-5]()
- [src/compress/gzip/writer.cr:1-5]()
- [src/compress/zlib/writer.cr:1-5]()
- [src/compress/zip/checksum_writer.cr:1-5]()

### Diagram: Data Flow in a Compressed Pipeline

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Writer as "Compress::Gzip::Writer"
    participant Checksum as "Compress::Zip::ChecksumWriter"
    participant Dest as "IO::Memory"

    User->>Writer: print("data")
    Writer->>Writer: Deflate Algorithm
    Writer->>Checksum: write(compressed_bytes)
    Checksum->>Checksum: Update CRC32
    Checksum->>Dest: write(compressed_bytes)
    Dest->>Dest: Store in Buffer
```
**Diagram: Data Flow in a Compressed Pipeline**

Sources:
- [src/compress/gzip/writer.cr:1-20]()
- [src/compress/zip/checksum_writer.cr:1-20]()

## Templating (ECR)

Crystal provides an embedded templating engine called ECR (Embedded Crystal) for embedding Crystal code directly within text files, compiling them into high-performance Crystal code.

### ECR Syntax

ECR templates use special tags:
* `<% crystal_code %>`: Executes code without direct output insertion.
* `<%= crystal_expression %>`: Evaluates an expression and inserts its string representation.
* `<%% literal_tag %>`: Outputs a literal tag.
* `<%# comment %>`: Comment, ignored during processing.
* `<%- crystal_code %>` / `<%= crystal_expression -%>`: Whitespace suppression tags.

Sources:
- [spec/std/ecr/ecr_spec.cr:15-31]()

### `ECR::Lexer`

`ECR::Lexer` tokenizes an ECR template string into `ECR::Lexer::Token` components (`String`, `Output`, `Control`, `EOF`).

```crystal
require "ecr/lexer"

lexer = ECR::Lexer.new("hello <% foo %> bar")
token = lexer.next_token
puts token.type    # => String
puts token.value   # => "hello "
```

Sources:
- [src/ecr/lexer.cr:2-35]()
- [src/ecr/lexer.cr:37-42]()
- [src/ecr/lexer.cr:44-79]()
- [spec/std/ecr/ecr_lexer_spec.cr:9-47]()

### `ECR::Processor`

`ECR::Processor` consumes tokens from `ECR::Lexer` and translates them into Crystal code that appends strings and evaluations to an `IO` buffer.

```crystal
module ECR
  def process_string(string, filename, buffer_name = DefaultBufferName) : String
    # ...
  end
end
```

Sources:
- [src/ecr/processor.cr:1-104]()
- [spec/std/ecr/ecr_spec.cr:15-31]()

### ECR Macros

ECR provides macros for compiling templates directly:
* `ECR.def_to_s(filename)`: Defines `to_s(io)` method using the embedded ECR file.
* `ECR.embed(filename, io_name)`: Embeds ECR content into an IO variable.
* `ECR.render(filename)`: Renders ECR file to a `String`.

Sources:
- [src/ecr/macros.cr:1-106]()

### Diagram: ECR Processing Flow

```mermaid
graph TD
    Template[ECR Template File] --> MacroCall[ECR.embed / ECR.render Macro Call]
    MacroCall --> Interpreter[Compiler Macro Interpreter]
    Interpreter --> ProcessTool["run('ecr/process', ...)"]
    ProcessTool --> Lexer["ECR::Lexer"]
    Lexer --> Processor["ECR::Processor"]
    Processor --> AstGen[Generated Crystal Code AST]
    AstGen --> Compile[Compile and Link]
    Compile --> Binary[Executable Binary]
```
**Diagram: ECR Processing Flow**

Sources:
- [src/ecr/macros.cr:70]()
- [src/ecr/process.cr:1-11]()

### Location Tracking

ECR insertion injects `#<loc:...>` pragmas to map generated code back to the original ECR template lines and columns using `Crystal::Location`.

Sources:
- [src/compiler/crystal/syntax/location.cr:2-9]()
- [src/ecr/processor.cr:40-41]()
- [src/ecr/processor.cr:95-103]()
- [spec/compiler/lexer/location_spec.cr:43-49]()

### `record` Macro

The `record` macro defines immutable structs with getters, initializers, and `copy_with`/`clone` methods, useful for passing view models to ECR templates.

```crystal
record Point, x : Int32, y : Int32
p = Point.new 1, 2
```

Sources:
- [src/macros.cr:64-138]()
- [spec/std/record_spec.cr:4-14]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/forward-compatibility.yml](.github/workflows/forward-compatibility.yml)
- [.github/workflows/interpreter.yml](.github/workflows/interpreter.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/openssl.yml](.github/workflows/openssl.yml)
- [.github/workflows/regex-engine.yml](.github/workflows/regex-engine.yml)
- [.github/workflows/wasm32.yml](.github/workflows/wasm32.yml)
- [.github/workflows/win.yml](.github/workflows/win.yml)
- [.github/workflows/win_build_portable.yml](.github/workflows/win_build_portable.yml)
- [.github/workflows/xml.yml](.github/workflows/xml.yml)
- [.gitignore](.gitignore)
- [.mbake.toml](.mbake.toml)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [bin/ci](bin/ci)
- [bin/crystal](bin/crystal)
- [bin/crystal.bat](bin/crystal.bat)
- [bin/crystal.ps1](bin/crystal.ps1)
- [lib/sanitize/Makefile](lib/sanitize/Makefile)
- [samples/Makefile](samples/Makefile)
- [samples/Makefile.win](samples/Makefile.win)
- [scripts/generate_data.mk](scripts/generate_data.mk)
- [shell.nix](shell.nix)
- [spec/std/data/zoneinfo.zip](spec/std/data/zoneinfo.zip)
- [spec/std/data/zoneinfo/Foo/Bar](spec/std/data/zoneinfo/Foo/Bar)

</details>



## Purpose and Scope

This page documents the development infrastructure for Crystal, providing an overview of the build systems, CI/CD pipelines, developer tooling, and release workflows. It coordinates compilation across Unix-like systems, Windows, and WebAssembly, leveraging automated scripts and containerized environments.

For detailed information on specific subsystems, see the child pages:
- [Build System](#6.1) — Explain the Makefile-based build system, bin/crystal wrapper, LLVM integration, cross-platform compilation, and Windows build scripts in etc/win-ci/
- [CI/CD Pipeline](#6.2) — Document CircleCI and GitHub Actions workflows for testing, building, and distributing Crystal across platforms
- [Documentation Generation](#6.3) — Explain the crystal docs command, Doc::Generator, HTML/JSON output formats, doc comment syntax, and the markd Markdown renderer
- [Maintenance Scripts, Samples and Test Suites](#6.4) — Document scripts/ (changelog, unicode/data generators, release automation), etc/ shell completions and debugger helpers, samples/, and the layout of the spec/ test suites

---

## Infrastructure Overview

The development infrastructure integrates local developer tooling, version control metadata, and automated continuous integration pipelines. It supports building the compiler binary (`crystal`), running test suites (`_spec`), generating documentation, and creating platform-specific distribution packages.

**Infrastructure Flow Diagram**

```mermaid
graph TB
    subgraph LocalDev["Local Development"]
        Dev["Developer"]
        Makefile["Makefile"]
        MakefileWin["Makefile.win"]
        BinCrystal["bin/crystal"]
        BinCI["bin/ci"]
    end

    subgraph VersionControl["Version Control"]
        Git["Git Repository"]
        VERSION["src/VERSION"]
    end

    subgraph TestingInfra["Testing Infrastructure"]
        GitHubActions["GitHub Actions<br/>.github/workflows/linux.yml"]
        CircleCI["CircleCI<br/>.circleci/config.yml"]
        NixShell["shell.nix"]
    end

    subgraph BuildArtifacts["Build Artifacts"]
        Compiler[".build/crystal"]
        Specs[".build/*_spec"]
        Docs["docs/"]
    end

    Dev --> Makefile
    Dev --> MakefileWin
    Dev --> BinCrystal
    Makefile --> Compiler
    Makefile --> Specs
    Makefile --> Docs

    Git --> GitHubActions
    Git --> CircleCI
    GitHubActions --> Specs
    CircleCI --> Compiler

    VERSION --> Compiler
    BinCI --> GitHubActions
    BinCI --> CircleCI
    NixShell --> Dev
```

Sources: [Makefile:1-176](), [Makefile.win:1-177](), [bin/crystal:1-200](), [bin/ci:1-281](), [.circleci/config.yml:1-214](), [.github/workflows/linux.yml:1-113](), [shell.nix:1-105]()

---

## 6.1 Build System

The build system relies on GNU Make for Unix-like environments (`Makefile`) and NMAKE/cmd-based makefiles for Windows (`Makefile.win`). It handles dependency discovery (such as `llvm-config` via [Makefile:83-88]() or [Makefile.win:81-84]()), C extension compilation (`src/llvm/ext/`), and compiler bootstrapping.

The wrapper script `bin/crystal` acts as the primary entry point for developers, intercepting compiler execution to ensure `CRYSTAL_PATH` [bin/crystal:136]() points correctly to the repository's source tree and preferring a locally compiled compiler binary at `.build/crystal` [bin/crystal:192-195]() over system installations.

For detailed documentation, see [Build System](#6.1).

Sources: [Makefile:1-176](), [Makefile.win:1-177](), [bin/crystal:1-200]()

---

## 6.2 CI/CD Pipeline

Crystal utilizes a multi-provider CI/CD architecture combining GitHub Actions and CircleCI to guarantee cross-platform stability and automated releases.

- **GitHub Actions**: Manages pull request validation, matrix testing across Linux (`.github/workflows/linux.yml`), Windows (`.github/workflows/win.yml`), LLVM versions (`.github/workflows/llvm.yml`), WebAssembly (`.github/workflows/wasm32.yml`), and OpenSSL runtime environments (`.github/workflows/openssl.yml`).
- **CircleCI**: Orchestrates nightly builds, tagging verification, container publishing, and release asset generation using workflow configurations defined in [.circleci/config.yml:1-214]().

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph GHA["GitHub Actions Workflows"]
        LinuxWorkflow[".github/workflows/linux.yml"]
        WinWorkflow[".github/workflows/win.yml"]
        LLVMWorkflow[".github/workflows/llvm.yml"]
        WasmWorkflow[".github/workflows/wasm32.yml"]
    end

    subgraph Circle["CircleCI Workflows"]
        ConfigCircle[".circleci/config.yml"]
        JobLinux["test_linux"]
        JobAlpine["test_alpine"]
        JobDarwin["test_darwin"]
    end

    subgraph Helpers["Execution Helpers"]
        BinCI["bin/ci"]
        BuildScript["bin/ci build"]
    end

    LinuxWorkflow --> BinCI
    WinWorkflow --> BinCI
    LLVMWorkflow --> BinCI
    WasmWorkflow --> BinCI
    ConfigCircle --> JobLinux
    ConfigCircle --> JobAlpine
    ConfigCircle --> JobDarwin
    JobLinux --> BuildScript
    JobAlpine --> BuildScript
    JobDarwin --> BuildScript
```

For detailed documentation, see [CI/CD Pipeline](#6.2).

Sources: [.circleci/config.yml:1-214](), [.github/workflows/linux.yml:1-113](), [.github/workflows/win.yml:1-30](), [.github/workflows/llvm.yml:1-53](), [.github/workflows/wasm32.yml:1-54](), [bin/ci:1-281]()

---

## 6.3 Documentation Generation

API documentation is generated using the built-in compiler subcommand `crystal docs`, driven by `src/docs_main.cr` and `Doc::Generator`. It parses source code and doc comments, leveraging the `markd` Markdown parser/renderer vendored in the project to convert inline documentation into comprehensive HTML and JSON payloads.

For detailed documentation, see [Documentation Generation](#6.3).

Sources: [Makefile.win:153-157]()

---

## 6.4 Maintenance Scripts, Samples and Test Suites

The repository contains auxiliary tooling and resource trees to assist core developers:
- `scripts/`: Maintenance scripts for changelog updates, Unicode data generators, and release automation.
- `samples/`: Example programs validating compiler features and standard library modules, built via `make samples` [Makefile.win:149-151]().
- `spec/`: Comprehensive test suites including standard library specs (`std_spec`), compiler specs (`compiler_spec`), and primitive tests (`primitives_spec`) orchestrated by the Makefile [Makefile:143-164]().

For detailed documentation, see [Maintenance Scripts, Samples and Test Suites](#6.4).

Sources: [Makefile:143-164](), [Makefile.win:149-151]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/mingw-w64.yml](.github/workflows/mingw-w64.yml)
- [.github/workflows/win_arm64.yml](.github/workflows/win_arm64.yml)
- [.github/workflows/win_build_libs.yml](.github/workflows/win_build_libs.yml)
- [.github/workflows/win_steps.yml](.github/workflows/win_steps.yml)
- [.gitignore](.gitignore)
- [.mbake.toml](.mbake.toml)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [bin/crystal](bin/crystal)
- [bin/crystal.bat](bin/crystal.bat)
- [bin/crystal.ps1](bin/crystal.ps1)
- [devenv.lock](devenv.lock)
- [devenv.yaml](devenv.yaml)
- [etc/win-ci/build-gc.ps1](etc/win-ci/build-gc.ps1)
- [etc/win-ci/build-iconv.ps1](etc/win-ci/build-iconv.ps1)
- [etc/win-ci/build-llvm.ps1](etc/win-ci/build-llvm.ps1)
- [etc/win-ci/build-mpir.ps1](etc/win-ci/build-mpir.ps1)
- [etc/win-ci/build-openssl.ps1](etc/win-ci/build-openssl.ps1)
- [etc/win-ci/build-pcre2.ps1](etc/win-ci/build-pcre2.ps1)
- [etc/win-ci/build-xml2.ps1](etc/win-ci/build-xml2.ps1)
- [etc/win-ci/build-yaml.ps1](etc/win-ci/build-yaml.ps1)
- [etc/win-ci/build-z.ps1](etc/win-ci/build-z.ps1)
- [etc/win-ci/crystal.bmp](etc/win-ci/crystal.bmp)
- [etc/win-ci/crystal.iss](etc/win-ci/crystal.iss)
- [etc/win-ci/crystal_small.bmp](etc/win-ci/crystal_small.bmp)
- [etc/win-ci/cygwin-build-iconv.sh](etc/win-ci/cygwin-build-iconv.sh)
- [etc/win-ci/windres-rc.sh](etc/win-ci/windres-rc.sh)
- [lib/sanitize/Makefile](lib/sanitize/Makefile)
- [samples/Makefile](samples/Makefile)
- [samples/Makefile.win](samples/Makefile.win)
- [scripts/docs-versions.sh](scripts/docs-versions.sh)
- [scripts/generate_data.mk](scripts/generate_data.mk)
- [scripts/generate_glob_specs.sh](scripts/generate_glob_specs.sh)
- [scripts/generate_object_properties.cr](scripts/generate_object_properties.cr)
- [spec/std/data/zoneinfo.zip](spec/std/data/zoneinfo.zip)
- [spec/std/data/zoneinfo/Foo/Bar](spec/std/data/zoneinfo/Foo/Bar)
- [spec/std/file/match-fast-glob_spec.cr](spec/std/file/match-fast-glob_spec.cr)
- [spec/std/file/match_spec.cr](spec/std/file/match_spec.cr)
- [src/file/match.cr](src/file/match.cr)
- [src/lib_z/lib_z.cr](src/lib_z/lib_z.cr)
- [src/object/properties.cr](src/object/properties.cr)

</details>



## Purpose and Scope

This document describes Crystal's Makefile-based build system, including the `bin/crystal` wrapper script, LLVM integration, cross-platform compilation support, and the Windows build automation scripts located in `etc/win-ci/`. The build system orchestrates the compilation of the Crystal compiler from source, executes test suites, and manages package installations.

For information about the CI/CD pipelines utilizing this build system, see [CI/CD Pipeline](). For details on compiler architecture, see [Compiler Architecture]().

Sources: [Makefile:1-176](), [Makefile.win:1-177](), [bin/crystal:1-200]()

## Build System Architecture

The Crystal build system consists of three main components:
1.  **Unix Makefile** (`Makefile`) — The primary build system for Unix-like platforms [Makefile:1-176]().
2.  **Windows Makefile** (`Makefile.win`) — Adapted build system for native Windows environments utilizing MSVC [Makefile.win:1-177]().
3.  **Wrapper Script** (`bin/crystal`) — Handles bootstrap compiler resolution and environment variable setup [bin/crystal:1-200]().

### High-Level Build Flow

The following diagram bridges system components to their exact code entities, illustrating how build entry points resolve compilers and interact with LLVM configurations and source inputs.

Title: Build System Data Flow Architecture
```mermaid
graph TB
    subgraph "Build Entry Points"
        Make["make<br/>(Makefile)"]
        MakeWin["make -f Makefile.win<br/>(Makefile.win)"]
        BinCrystal["bin/crystal<br/>(bin/crystal)"]
    end
    
    subgraph "Compiler Resolution"
        ParentCrystal["Parent Compiler<br/>CRYSTAL env var or PATH"]
        BuiltCrystal[".build/crystal<br/>(Built compiler binary)"]
    end
    
    subgraph "Build Dependencies"
        LLVM["LLVM Integration<br/>src/llvm/ext/llvm_ext.o"]
        LLVMConfig["LLVM Config<br/>src/llvm/ext/find-llvm-config.sh"]
        Sources["Crystal Sources<br/>src/**/*.cr"]
    end
    
    subgraph "Build Outputs"
        Compiler[".build/crystal<br/>(crystal binary)"]
        Specs[".build/*_spec<br/>(Spec binaries)"]
    end
    
    Make --> BinCrystal
    MakeWin --> BinCrystal
    BinCrystal --> BuiltCrystal
    BinCrystal --> ParentCrystal
    
    Make --> LLVMConfig
    LLVMConfig --> LLVM
    
    Make --> Sources
    LLVM --> Compiler
    Sources --> Compiler
    ParentCrystal --> Compiler
    BuiltCrystal --> Compiler
    
    Sources --> Specs
    Compiler --> Specs
```

Sources: [Makefile:1-176](), [Makefile.win:1-177](), [bin/crystal:1-200](), [src/llvm/ext/find-llvm-config.sh]()

## The bin/crystal Wrapper Script

The `bin/crystal` wrapper script is a POSIX-compliant shell script that ensures a valid bootstrap compiler is available and configures path variables before executing the compiler binary.

### Compiler Resolution Logic

The script determines which compiler to execute via a structured resolution hierarchy:
1. Checks for a compiled compiler binary at `.build/crystal` [bin/crystal:192-194]().
2. Evaluates the `CRYSTAL` environment variable or system `PATH` [bin/crystal:142-150]().
3. Invokes `remove_path_item()` to strip the current script directory from `PATH` to prevent infinite recursion if `bin/crystal` references itself [bin/crystal:97-101](), [bin/crystal:153-166]().

Title: bin/crystal Resolution Flow
```mermaid
graph TB
    Start["bin/crystal execution"]
    CheckBuilt{"Check .build/crystal exists?"}
    UseBuilt["Execute .build/crystal"]
    CheckParent{"Evaluate CRYSTAL env / PATH"}
    ResolveCycles["Call remove_path_item()"]
    UseParent["Execute parent compiler"]
    Error["Error: No compiler found"]
    
    Start --> CheckBuilt
    CheckBuilt -->|"Yes"| UseBuilt
    CheckBuilt -->|"No"| CheckParent
    CheckParent -->|"Found"| ResolveCycles
    CheckParent -->|"Not found"| Error
    ResolveCycles --> UseParent
```

Sources: [bin/crystal:97-200]()

### Key Functions and Logic

| Function / Routine | Code Location | Purpose |
| :--- | :--- | :--- |
| `realpath()` | [bin/crystal:27-29]() | Resolves absolute paths including symchain lookups. |
| `resolve_symlinks()` | [bin/crystal:31-44]() | Recursively traverses symlink targets. |
| `remove_path_item()` | [bin/crystal:97-101]() | Filters specific directory entries from a colon-delimited path string. |
| Parent resolution | [bin/crystal:143-172]() | Verifies whether the parent compiler exists and avoids recursive loops. |

Sources: [bin/crystal:27-172]()

### Environment Variables Set

The wrapper script exports or configures several environment variables:
* `CRYSTAL_PATH`: Defaults to `./lib:$CRYSTAL_ROOT/src` [bin/crystal:136]().
* `CRYSTAL_LIBRARY_PATH`: Configured from installed configuration or environment [bin/crystal:171-175]().
* `CRYSTAL_HAS_WRAPPER`: Set to `true` to signal wrapper presence [bin/crystal:141]().
* `CRYSTAL_EXEC_PATH`: Points to `$SCRIPT_ROOT` for external compiler subcommands [bin/crystal:189-190]().

Sources: [bin/crystal:136-190]()

## Makefile Targets and Variables

### Common Make Targets

The primary `Makefile` defines targets for building the compiler, executing test suites, and packaging artifacts.

| Target | Code Location | Description |
| :--- | :--- | :--- |
| `all` | [Makefile:137-138]() | Builds the compiler binary (default). |
| `crystal` | [Makefile:138]() | Builds the compiler executable in `.build/`. |
| `spec` | [Makefile:143-144]() | Runs standard library, primitives, and compiler specs. |
| `std_spec` | [Makefile:146-148]() | Executes standard library specs (`.build/std_spec`). |
| `compiler_spec` | [Makefile:150-152]() | Executes compiler specs (`.build/compiler_spec`). |
| `primitives_spec` | [Makefile:154-156]() | Executes primitive specs (`.build/primitives_spec`). |

Sources: [Makefile:137-164]()

### Build Variables and Flags

Build options are controlled via configurable Makefile variables:
* `release`: Compiles with optimizations (`--release`) [Makefile:30](), [Makefile:50]().
* `stats`: Enables compiler statistics output (`--stats`) [Makefile:31](), [Makefile:50]().
* `progress`: Enables compilation progress reporting (`--progress`) [Makefile:32](), [Makefile:50]().
* `threads`: Restricts maximum codegen worker threads [Makefile:33](), [Makefile:50]().
* `static`: Enforces static linking (`--static`) [Makefile:37](), [Makefile:50]().
* `target`: Sets cross-compilation target triples (`--cross-compile --target`) [Makefile:38](), [Makefile:50]().

Title: Makefile Flag Construction Flow
```mermaid
graph TB
    subgraph "User Configuration"
        Vars["release, stats, progress, threads, static, target"]
    end
    
    subgraph "Makefile Evaluation"
        FLAGS["override FLAGS"]
        COMPILER_FLAGS["override COMPILER_FLAGS"]
    end
    
    subgraph "Execution"
        Cmd["crystal build $(FLAGS) $(COMPILER_FLAGS)"]
    end
    
    Vars --> FLAGS
    Vars --> COMPILER_FLAGS
    FLAGS --> Cmd
    COMPILER_FLAGS --> Cmd
```

Sources: [Makefile:28-51]()

## LLVM Integration

Crystal relies on LLVM for code generation and optimization. 

### LLVM Discovery and Versioning

The build system locates a compatible `llvm-config` binary using `src/llvm/ext/find-llvm-config.sh` [Makefile:83-88](). Version requirements are validated against `src/llvm/ext/llvm-versions.txt` [Makefile:134](). For LLVM versions prior to 18, the C++ extension `src/llvm/ext/llvm_ext.o` (or `llvm_ext.obj` on Windows) is built to bridge unsupported API changes [Makefile:124-129](). Crystal bindings for these extensions are defined in `src/llvm/lib_llvm_ext.cr` [src/llvm/lib_llvm_ext.cr:1-36]().

Title: LLVM Configuration Flow
```mermaid
graph TD
    Start["Initialize LLVM check"]
    CheckCfg{"LLVM_CONFIG defined?"}
    RunScript["Run find-llvm-config.sh"]
    VerifyVersion{"Version matches llvm-versions.txt?"}
    CheckMajor{"LLVM Version >= 18?"}
    BuildExt["Compile src/llvm/ext/llvm_ext.cc"]
    SkipExt["Skip extension build"]
    Error["Raise Configuration Error"]
    
    Start --> CheckCfg
    CheckCfg -->|"Yes"| VerifyVersion
    CheckCfg -->|"No"| RunScript
    RunScript --> VerifyVersion
    VerifyVersion -->|"Valid"| CheckMajor
    VerifyVersion -->|"Invalid"| Error
    CheckMajor -->|"< 18"| BuildExt
    CheckMajor -->|">= 18"| SkipExt
```

Sources: [Makefile:83-135](), [src/llvm/ext/llvm_ext.cc:1-92](), [src/llvm/lib_llvm_ext.cr:1-36]()

## Cross-Platform Compilation and Windows Build Scripts (`etc/win-ci/`)

### Windows Build System (`Makefile.win`)

Native Windows builds utilize `Makefile.win`, which invokes the MSVC toolchain (`cl.exe`, `link.exe`, `rc.exe`) under `cmd.exe` [Makefile.win:48-50]().

| Feature | Unix (`Makefile`) | Windows (`Makefile.win`) |
| :--- | :--- | :--- |
| Shell | `sh` [Makefile:79]() | `cmd.exe` [Makefile.win:48]() |
| Compiler | `$(CC)` / `$(CXX)` | `cl.exe` [Makefile.win:49]() |
| Object Suffix | `.o` [Makefile:96]() | `.obj` [Makefile.win:87]() |
| Library Path | `CRYSTAL_CONFIG_LIBRARY_PATH` [Makefile:54]() | `CRYSTAL_CONFIG_LIBRARY_PATH` [Makefile.win:69]() |

Sources: [Makefile:54-79](), [Makefile.win:48-87]()

### Windows CI and Build Scripts (`etc/win-ci/`)

Automated builds and dependency compilation for Windows rely on PowerShell scripts stored in `etc/win-ci/`:
*   `build-gc.ps1`: Automates building the Boehm Garbage Collector [/.github/workflows/win_build_libs.yml:82]().
*   `build-pcre2.ps1`: Builds PCRE2 regex libraries [/.github/workflows/win_build_libs.yml:85]().
*   `build-openssl.ps1`: Compiles OpenSSL with NASM/Clang support [/.github/workflows/win_build_libs.yml:124]().
*   `crystal.iss`: Inno Setup script for packaging the Crystal compiler, binaries, dependencies, and documentation into a standalone Windows installer [etc/win-ci/crystal.iss:1-127]().

Library versions and linking strategies are also reflected in standard library C bindings, such as dynamic DLL link specifications in `src/lib_z/lib_z.cr` [src/lib_z/lib_z.cr:6-11]().

Sources: [/.github/workflows/win_build_libs.yml:80-125](), [etc/win-ci/crystal.iss:1-127](), [src/lib_z/lib_z.cr:6-11]()

## Compiler Build Process

The compiler binary is compiled from `src/compiler/crystal.cr`. Metadata variables such as `CRYSTAL_CONFIG_BUILD_COMMIT`, `CRYSTAL_CONFIG_PATH`, and `SOURCE_DATE_EPOCH` are injected into the compiler environment during compilation [Makefile:55-78]().

The build system also inspects the bootstrap compiler version (`BASE_CRYSTAL_VERSION`) to determine whether multithreading can be safely enabled via `supports_mt` [Makefile:93](). If older or incompatible bootstrap conditions exist, `sequential_codegen` is enforced to prevent codegen failures [Makefile:44](), [Makefile:93]().

Sources: [Makefile:44](), [Makefile:55-78](), [Makefile:93]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/forward-compatibility.yml](.github/workflows/forward-compatibility.yml)
- [.github/workflows/interpreter.yml](.github/workflows/interpreter.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/mingw-w64-steps.yml](.github/workflows/mingw-w64-steps.yml)
- [.github/workflows/openssl.yml](.github/workflows/openssl.yml)
- [.github/workflows/regex-engine.yml](.github/workflows/regex-engine.yml)
- [.github/workflows/smoke.yml](.github/workflows/smoke.yml)
- [.github/workflows/update-devenv.yml](.github/workflows/update-devenv.yml)
- [.github/workflows/wasm32.yml](.github/workflows/wasm32.yml)
- [.github/workflows/win.yml](.github/workflows/win.yml)
- [.github/workflows/win_build_portable.yml](.github/workflows/win_build_portable.yml)
- [.github/workflows/xml.yml](.github/workflows/xml.yml)
- [bin/ci](bin/ci)
- [shell.nix](shell.nix)

</details>



## Purpose and Scope

This document describes the CI/CD infrastructure used to build, test, and distribute the Crystal compiler across multiple platforms. The system uses a combination of CircleCI (for release builds and distribution) and GitHub Actions (for pull request validation and specialized testing). For information about the build system itself, see [Build System](6.1). For information about generating documentation, see [Documentation Generation](6.3).

Sources: [.circleci/config.yml:1-214](), [.github/workflows/linux.yml:1-137]()

## CI/CD Architecture Overview

The Crystal project uses a dual-platform CI/CD strategy that separates concerns between continuous integration (GitHub Actions) and continuous delivery (CircleCI).

### Pipeline Execution & Script Mapping

The following diagram bridges natural language workflow concepts to code entities such as workflow YAML files, orchestration scripts (`bin/ci`), and build functions (`build`, `prepare_build`, `prepare_system`).

```mermaid
graph TB
    subgraph "Trigger_Space"
        PushPR["Git Push / Pull Request"]
        TagRelease["Git Tag Release"]
        Nightly["Cron Nightly Schedule"]
    end
    
    subgraph "Workflow_Code_Space"
        LinuxWorkflow[".github/workflows/linux.yml"]
        MacOSWorkflow[".github/workflows/macos.yml"]
        WinWorkflow[".github/workflows/win.yml"]
        CircleConfig[".circleci/config.yml"]
    end
    
    subgraph "Execution_Script_Space"
        BinCi["bin/ci script"]
        PrepareSystem["prepare_system()"]
        PrepareBuild["prepare_build()"]
        BuildCmd["build()"]
        WithBuildEnv["with_build_env()"]
    end
    
    PushPR --> LinuxWorkflow
    PushPR --> MacOSWorkflow
    PushPR --> WinWorkflow
    TagRelease --> CircleConfig
    Nightly --> CircleConfig
    
    LinuxWorkflow --> BinCi
    MacOSWorkflow --> BinCi
    CircleConfig --> BinCi
    
    BinCi --> PrepareSystem
    BinCi --> PrepareBuild
    BinCi --> BuildCmd
    BuildCmd --> WithBuildEnv
```

Sources: [.circleci/config.yml:1-214](), [.github/workflows/linux.yml:1-94](), [.github/workflows/macos.yml:1-54](), [.github/workflows/win.yml:1-30](), [bin/ci:1-232]()

## CircleCI Pipeline

CircleCI handles the production of release builds, nightly builds, and distribution artifacts. The pipeline is defined in [.circleci/config.yml:1-214]().

### Workflow Types

CircleCI runs distinct workflows depending on the trigger:

| Workflow | Trigger | Purpose | Version Naming |
|----------|---------|---------|----------------|
| `release` | Git tag | Official releases | Tag name (e.g., `1.21.0`) |
| `nightly_release` | Daily cron at 00:00 UTC | Nightly development builds | `$(cat src/VERSION)` |
| Manual | Workflow Dispatch | Maintenance / Testing | Parameterized |

Sources: [.circleci/config.yml:1-214]()

### Pipeline Parameters

The pipeline uses several configurable parameters defined at the top of the configuration [.circleci/config.yml:3-15]():

```yaml
parameters:
  distribution-scripts-repo: "https://github.com/crystal-lang/distribution-scripts.git"
  distribution-scripts-version: "37f308f9287b0476861872a6d34b04b47c675e48"
  previous_crystal_base_url: "https://github.com/crystal-lang/crystal/releases/download/1.21.0/crystal-1.21.0-1"
```

These control the bootstrap compiler version and distribution packaging scripts.

Sources: [.circleci/config.yml:3-15]()

### Job Dependency Graph

```mermaid
graph TD
    PrepareCommon["prepare_common<br/>job"]
    PrepareTagged["prepare_tagged<br/>job"]
    PrepareNightly["prepare_nightly<br/>job"]
    TestLinux["test_linux<br/>job"]
    TestAlpine["test_alpine<br/>job"]
    TestDarwin["test_darwin<br/>job"]
    TestPreviewMt["test_preview_mt<br/>job"]
    
    PrepareCommon --> PrepareTagged
    PrepareCommon --> PrepareNightly
    TestLinux --> PrepareCommon
    TestAlpine --> PrepareCommon
    TestDarwin --> PrepareCommon
    TestPreviewMt --> PrepareCommon
```

Sources: [.circleci/config.yml:40-214]()

### Test Jobs

CircleCI runs comprehensive test suites on multiple platforms:

*   **test_linux Job** ([.circleci/config.yml:40-70]()): Runs on `machine: image: default`. Executes `bin/ci prepare_system`, `bin/ci prepare_build`, and `bin/ci build`. Persists `docs` to workspace.
*   **test_alpine Job** ([.circleci/config.yml:71-80]()): Uses musl libc environment (`ARCH: x86_64-musl`).
*   **test_darwin Job** ([.circleci/config.yml:82-115]()): Runs on `macos: xcode: 16.4.0`. Configures `LLVM_CONFIG` and OpenSSL `PKG_CONFIG_PATH`.
*   **test_preview_mt Job** ([.circleci/config.yml:116-142]()): Tests multi-threading support with `CRYSTAL_WORKERS=4` and `FLAGS="-D preview_mt"`.

Sources: [.circleci/config.yml:40-142]()

## GitHub Actions Workflows

GitHub Actions provides fast feedback on pull requests and tests against a matrix of configurations.

### Linux CI Workflow

The primary Linux testing workflow [.github/workflows/linux.yml:1-137]() runs on every push and pull request.

**Test Job Matrix:**

| Configuration | ARCH | Bootstrap Version | Special Flags |
|---------------|------|-------------------|---------------|
| x86_64 (latest) | `x86_64` | Default (1.21.0) | None |
| x86_64-musl | `x86_64-musl` | Default (1.21.0) | None |
| x86_64 (1.14.1 compat) | `x86_64` | `1.14.1` | None |
| aarch64 | `aarch64` | Default (1.21.0) | None |
| aarch64-musl | `aarch64-musl` | Default (1.21.0) | None |

**Standard Library Matrix** ([.github/workflows/linux.yml:54-93]()):
- Tests `io_uring`, `libevent`, and default event loops via `-Devloop` flags.
- Tests parallel execution with `preview_mt` and `CRYSTAL_WORKERS=4`.

Sources: [.github/workflows/linux.yml:1-137]()

### macOS CI Workflow

The macOS workflow [.github/workflows/macos.yml:1-86]() tests on both `x86_64-darwin` (Intel) and `aarch64-darwin` (Apple Silicon) architectures.

**Key Features:**
- Uses `cachix/install-nix-action` and `cachix/cachix-action` for Nix environment setup and caching [.github/workflows/macos.yml:33-42]().
- Runs `bin/ci prepare_system`, `bin/ci prepare_build`, and `bin/ci build` for core tests [.github/workflows/macos.yml:43-51]().
- Includes a dedicated step for `make interpreter_spec` [.github/workflows/macos.yml:52-54]().
- `test-std` job tests `preview_mt` with `CRYSTAL_WORKERS` on macOS [.github/workflows/macos.yml:55-86]().

Sources: [.github/workflows/macos.yml:1-86]()

### Windows CI Workflow

The Windows workflow [.github/workflows/win.yml:1-30]() handles library compilation and caching for MSVC environments. The actual build logic is encapsulated in reusable workflows like `win_build_portable.yml`.

**Portable Build Process** ([.github/workflows/win_build_portable.yml:1-200]()):
1. Disable CRLF line ending substitution [.github/workflows/win_build_portable.yml:43-46]().
2. Enable Developer Command Prompt for the specified architecture (`x64` or `arm64`) [.github/workflows/win_build_portable.yml:47-51]().
3. Download Crystal source [.github/workflows/win_build_portable.yml:52-56]().
4. Install Crystal bootstrap compiler [.github/workflows/win_build_portable.yml:57-77]().
5. Restore libraries and DLLs from cache [.github/workflows/win_build_portable.yml:78-142]().
6. Set up environment variables for `CRYSTAL_LIBRARY_PATH`, `LLVM_HOST_TARGET`, `LLVM_VERSION`, `LLVM_TARGETS`, and `LLVM_LDFLAGS` [.github/workflows/win_build_portable.yml:144-156]().
7. Build LLVM extensions via `make -f Makefile.win deps` [.github/workflows/win_build_portable.yml:157-159]().
8. Build Crystal via `make -f Makefile.win -B release=1 interpreter=1` [.github/workflows/win_build_portable.yml:160-170]().
9. Download and Build Shards [.github/workflows/win_build_portable.yml:171-182]().
10. Gather Crystal binaries and upload as artifacts [.github/workflows/win_build_portable.yml:183-198]().

Sources: [.github/workflows/win.yml:1-30](), [.github/workflows/win_build_portable.yml:1-200]()

### WebAssembly (Wasm) CI

The WebAssembly workflow [.github/workflows/wasm32.yml:1-54]() validates the `wasm32-wasi` target.

**Pipeline Steps:**
1. Install `wasmtime` v2.0.0 for spec execution [.github/workflows/wasm32.yml:24-28]().
2. Install LLVM 18 and link `wasm-ld` [.github/workflows/wasm32.yml:29-38]().
3. Download `wasm32-wasi-libs` [.github/workflows/wasm32.yml:39-46]().
4. Build standard library specs targeting `wasm32-wasi` with flags `-Dwithout_iconv -Dwithout_openssl -Dwithout_zlib -Dwithout_mt` [.github/workflows/wasm32.yml:47-51]().
5. Execute the resulting `.wasm` file using `wasmtime` [.github/workflows/wasm32.yml:52-54]().

Sources: [.github/workflows/wasm32.yml:1-54]()

### Interpreter Test Workflow

The Interpreter Test workflow [.github/workflows/interpreter.yml:1-96]() focuses on the Crystal bytecode interpreter.

**Jobs:**
- `test-interpreter_spec`: Runs `make interpreter_spec` directly [.github/workflows/interpreter.yml:15-27]().
- `build-interpreter`: Builds the interpreter-enabled compiler (`make interpreter=1 release=1`) and uploads it as an artifact [.github/workflows/interpreter.yml:28-51]().
- `test-interpreter-std_spec`: Downloads the built interpreter and runs `std_spec` using `bin/crystal i` [.github/workflows/interpreter.yml:52-78]().
- `test-interpreter-primitives_spec`: Runs `primitives_spec` using the interpreter [.github/workflows/interpreter.yml:79-100]().

Sources: [.github/workflows/interpreter.yml:1-96]()

### LLVM and OpenSSL Matrix

The LLVM workflow [.github/workflows/llvm.yml:1-81]() tests compatibility with LLVM versions 13 through 24 plus nightly on Ubuntu.

The OpenSSL workflow [.github/workflows/openssl.yml:1-63]() tests against multiple OpenSSL and LibreSSL versions on Alpine Linux.

Sources: [.github/workflows/llvm.yml:1-81](), [.github/workflows/openssl.yml:1-63]()

### Lint Workflow

The Lint workflow [.github/workflows/lint.yml:1-48]() uses `prek` for code quality checks, leveraging `devenv.sh` via Nix [.github/workflows/lint.yml:18-25]().

Sources: [.github/workflows/lint.yml:1-48]()

## Build Orchestration Script

The `bin/ci` script ([bin/ci:1-240]()) is a POSIX shell script that abstracts platform differences for CI environments.

### Commands

| Command | Action |
|---------|--------|
| `prepare_system` | Configures Docker IPv6 and restarts service on Linux ([bin/ci:97-100]()). |
| `prepare_build` | Downloads bootstrap compiler for macOS; verifies `src/VERSION` matches tag ([bin/ci:137-173]()). |
| `build` | Runs `make std_spec`, `make crystal`, `make compiler_spec`, and `make docs` ([bin/ci:102-131]()). |
| `format` | Runs `make format check=1` ([bin/ci:133-135]()). |
| `with_build_env` | Wraps a command in the platform's specific build environment ([bin/ci:184-232]()). |

Sources: [bin/ci:1-240]()

## Development Environment Setup

### Nix Shell

The `shell.nix` file ([shell.nix:1-105]()) provides a reproducible development environment.

```mermaid
graph TD
    subgraph "Nix_Environment_Scope"
        LatestBinary["latestCrystalBinary<br/>shell.nix:59"]
        LlvmPkg["llvmPackages.libllvm<br/>shell.nix:34"]
        StdLibDeps["stdLibDeps<br/>shell.nix:85"]
        ToolList["tools<br/>shell.nix:89"]
    end
    
    LatestBinary --> ShellDerivation["pkgs.stdenv.mkDerivation<br/>shell.nix:92"]
    LlvmPkg --> ShellDerivation
    StdLibDeps --> ShellDerivation
    ToolList --> ShellDerivation
```

Sources: [shell.nix:1-105]()

### Docker Images

The project maintains build-specific Docker images defined by the `DOCKER_TEST_IMAGE` variable in [bin/ci:193-205]().

Sources: [bin/ci:193-205]()

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/compiler_spec.cr](spec/compiler/compiler_spec.cr)
- [spec/compiler/crystal/tools/doc/directives_spec.cr](spec/compiler/crystal/tools/doc/directives_spec.cr)
- [spec/compiler/crystal/tools/doc/generator_spec.cr](spec/compiler/crystal/tools/doc/generator_spec.cr)
- [spec/compiler/crystal/tools/doc/macro_spec.cr](spec/compiler/crystal/tools/doc/macro_spec.cr)
- [spec/compiler/crystal/tools/doc/method_spec.cr](spec/compiler/crystal/tools/doc/method_spec.cr)
- [spec/compiler/crystal/tools/doc/project_info_spec.cr](spec/compiler/crystal/tools/doc/project_info_spec.cr)
- [spec/compiler/crystal/tools/doc/type_spec.cr](spec/compiler/crystal/tools/doc/type_spec.cr)
- [spec/compiler/crystal/tools/format_spec.cr](spec/compiler/crystal/tools/format_spec.cr)
- [spec/compiler/data/compiler_sample](spec/compiler/data/compiler_sample)
- [spec/std/io/file_descriptor_spec.cr](spec/std/io/file_descriptor_spec.cr)
- [src/compiler/crystal/command/docs.cr](src/compiler/crystal/command/docs.cr)
- [src/compiler/crystal/tools/doc/constant.cr](src/compiler/crystal/tools/doc/constant.cr)
- [src/compiler/crystal/tools/doc/generator.cr](src/compiler/crystal/tools/doc/generator.cr)
- [src/compiler/crystal/tools/doc/html/_head.html](src/compiler/crystal/tools/doc/html/_head.html)
- [src/compiler/crystal/tools/doc/html/_list_items.html](src/compiler/crystal/tools/doc/html/_list_items.html)
- [src/compiler/crystal/tools/doc/html/_method_detail.html](src/compiler/crystal/tools/doc/html/_method_detail.html)
- [src/compiler/crystal/tools/doc/html/_method_summary.html](src/compiler/crystal/tools/doc/html/_method_summary.html)
- [src/compiler/crystal/tools/doc/html/_methods_inherited.html](src/compiler/crystal/tools/doc/html/_methods_inherited.html)
- [src/compiler/crystal/tools/doc/html/_other_types.html](src/compiler/crystal/tools/doc/html/_other_types.html)
- [src/compiler/crystal/tools/doc/html/_sidebar.html](src/compiler/crystal/tools/doc/html/_sidebar.html)
- [src/compiler/crystal/tools/doc/html/css/style.css](src/compiler/crystal/tools/doc/html/css/style.css)
- [src/compiler/crystal/tools/doc/html/js/_navigator.js](src/compiler/crystal/tools/doc/html/js/_navigator.js)
- [src/compiler/crystal/tools/doc/html/js/_search.js](src/compiler/crystal/tools/doc/html/js/_search.js)
- [src/compiler/crystal/tools/doc/html/js/_usage-modal.js](src/compiler/crystal/tools/doc/html/js/_usage-modal.js)
- [src/compiler/crystal/tools/doc/html/js/doc.js](src/compiler/crystal/tools/doc/html/js/doc.js)
- [src/compiler/crystal/tools/doc/html/main.html](src/compiler/crystal/tools/doc/html/main.html)
- [src/compiler/crystal/tools/doc/html/type.html](src/compiler/crystal/tools/doc/html/type.html)
- [src/compiler/crystal/tools/doc/item.cr](src/compiler/crystal/tools/doc/item.cr)
- [src/compiler/crystal/tools/doc/macro.cr](src/compiler/crystal/tools/doc/macro.cr)
- [src/compiler/crystal/tools/doc/method.cr](src/compiler/crystal/tools/doc/method.cr)
- [src/compiler/crystal/tools/doc/project_info.cr](src/compiler/crystal/tools/doc/project_info.cr)
- [src/compiler/crystal/tools/doc/templates.cr](src/compiler/crystal/tools/doc/templates.cr)
- [src/compiler/crystal/tools/doc/to_json.cr](src/compiler/crystal/tools/doc/to_json.cr)
- [src/compiler/crystal/tools/doc/type.cr](src/compiler/crystal/tools/doc/type.cr)

</details>



## Purpose and Scope

The documentation generation system provides:
- Extraction of docstrings from Crystal source files.
- Generation of HTML documentation websites with search functionality.
- JSON output for programmatic documentation consumption.
- Support for cross-references, type information, and inheritance relationships.
- Special directives (`:nodoc:`, `:showdoc:`) for controlling documentation visibility.
- Annotation-based flags (DEPRECATED, EXPERIMENTAL, etc.).

Sources: [src/compiler/crystal/tools/doc/generator.cr:1-49](), [src/compiler/crystal/command/docs.cr:1-153]()

## Architecture Overview

The documentation generator is invoked via the `crystal docs` command and operates on a fully semantically-analyzed program AST.

Title: "Documentation Generation Flow"
```mermaid
flowchart TD
    CLI["Crystal::Command#docs src/compiler/crystal/command/docs.cr"]
    COMPILER["Compiler src/compiler/crystal/compiler.cr"]
    PROGRAM["Crystal::Program AST with Type Information"]
    GENERATOR["Crystal::Doc::Generator src/compiler/crystal/tools/doc/generator.cr"]
    
    CLI --> COMPILER
    COMPILER --> PROGRAM
    PROGRAM --> GENERATOR
    
    GENERATOR --> COLLECT["collect_subtypes() src/compiler/crystal/tools/doc/generator.cr:37"]
    GENERATOR --> FILTER["must_include?() src/compiler/crystal/tools/doc/generator.cr:132"]
    
    COLLECT --> WRAPPER["Doc::Type src/compiler/crystal/tools/doc/type.cr<br/>Doc::Method src/compiler/crystal/tools/doc/method.cr<br/>Doc::Macro src/compiler/crystal/tools/doc/macro.cr"]
    FILTER --> WRAPPER
    
    WRAPPER --> FORMAT{"Output Format?"}
    
    FORMAT -->|HTML| HTMLGEN["generate_docs_html() src/compiler/crystal/tools/doc/generator.cr:77"]
    FORMAT -->|JSON| JSONGEN["generate_docs_json() src/compiler/crystal/tools/doc/generator.cr:71"]
    
    HTMLGEN --> HTMLOUT["docs/index.html docs/css/ docs/js/ docs/**/*.html"]
    JSONGEN --> JSONOUT["docs/index.json docs/search-index.js"]
```

Sources: [src/compiler/crystal/tools/doc/generator.cr:4-49](), [src/compiler/crystal/command/docs.cr:149]()

## Command-Line Interface

The `crystal docs` command is integrated into the main compiler CLI.

### Basic Usage

```bash
crystal docs [options]
```

### Key Options

The compiler's `crystal docs` command sets up a `Compiler` instance with specific properties to facilitate documentation extraction.

| Option | Description | Code Reference |
|--------|-------------|---------|
| `--project-name` | Sets the project name | [src/compiler/crystal/command/docs.cr:28-30]() |
| `--project-version` | Sets the project version | [src/compiler/crystal/command/docs.cr:32-34]() |
| `--source-refname` | Sets the source refname (e.g., git tag, commit hash) | [src/compiler/crystal/command/docs.cr:36-38]() |
| `--source-url-pattern` | Sets the URL pattern for source code links | [src/compiler/crystal/command/docs.cr:40-42]() |
| `-o DIR`, `--output=DIR` | Sets the output directory | [src/compiler/crystal/command/docs.cr:44-46]() |
| `-f FORMAT`, `--format=FORMAT` | Sets the output format (`html` or `json`) | [src/compiler/crystal/command/docs.cr:47-53]() |
| `--json-config-url` | Sets the URL for a config file (for discovering versions) | [src/compiler/crystal/command/docs.cr:55-57]() |
| `--canonical-base-url` | Sets the canonical URL for `rel="canonical"` link element | [src/compiler/crystal/command/docs.cr:59-61]() |
| `--base-path` | Sets the base path for assets on the 404 page | [src/compiler/crystal/command/docs.cr:63-65]() |
| `-b URL`, `--sitemap-base-url=URL` | Sets the sitemap base URL and generates a sitemap | [src/compiler/crystal/command/docs.cr:67-69]() |
| `--sitemap-priority` | Sets the sitemap priority | [src/compiler/crystal/command/docs.cr:71-73]() |
| `--sitemap-changefreq` | Sets the sitemap change frequency | [src/compiler/crystal/command/docs.cr:75-77]() |
| `-D FLAG`, `--define FLAG` | Defines a compile-time flag | [src/compiler/crystal/command/docs.cr:79-81]() |
| `--error-trace` | Shows full error trace | [src/compiler/crystal/command/docs.cr:83-85]() |
| `--no-color` | Disables colored output | [src/compiler/crystal/command/docs.cr:87-90]() |
| `--prelude` | Uses a given file as prelude | [src/compiler/crystal/command/docs.cr:92-94]() |
| `-s`, `--stats` | Enables statistics output | [src/compiler/crystal/command/docs.cr:96-98]() |
| `-p`, `--progress` | Enables progress output | [src/compiler/crystal/command/docs.cr:100-102]() |
| `-t`, `--time` | Enables execution time output | [src/compiler/crystal/command/docs.cr:104-106]() |
| `-h`, `--help` | Shows help message | [src/compiler/crystal/command/docs.cr:108-111]() |

Sources: [src/compiler/crystal/command/docs.cr:9-153]()

### Execution Flow

Title: "Docs Command Pipeline"
```mermaid
flowchart LR
    CMD["Crystal::Command#run"]
    DOCS["Crystal::Command#docs src/compiler/crystal/command/docs.cr:9"]
    NEW_COMPILER["new_compiler() src/compiler/crystal/command/docs.cr:17"]
    SETUP_COMPILER["compiler.flags << 'docs' src/compiler/crystal/command/docs.cr:145"]
    SEMANTIC_ANALYSIS["compiler.top_level_semantic(sources) src/compiler/crystal/command/docs.cr:147"]
    GENERATOR_INIT["Doc::Generator.new(...) src/compiler/crystal/command/docs.cr:149"]
    GENERATOR_RUN["generator.run() src/compiler/crystal/command/docs.cr:149"]
    
    CMD --> DOCS
    DOCS --> NEW_COMPILER
    NEW_COMPILER --> SETUP_COMPILER
    SETUP_COMPILER --> SEMANTIC_ANALYSIS
    SEMANTIC_ANALYSIS --> GENERATOR_INIT
    GENERATOR_INIT --> GENERATOR_RUN
```

Sources: [src/compiler/crystal/command/docs.cr:9-153]()

## Core Components

### Doc::Generator

The central orchestrator class responsible for:
- Deciding what types/methods to include in documentation.
- Creating wrapper objects (`Doc::Type`, `Doc::Method`, `Doc::Macro`).
- Rendering markdown docstrings to HTML.
- Generating output files.

Title: "Generator Logic"
```mermaid
graph TB
    GENERATOR["Crystal::Doc::Generator src/compiler/crystal/tools/doc/generator.cr:4"]
    
    GENERATOR -- "1. Collect types" --> COLLECT["collect_subtypes() src/compiler/crystal/tools/doc/generator.cr:37"]
    GENERATOR -- "2. Filter types/methods" --> FILTER["must_include?() src/compiler/crystal/tools/doc/generator.cr:132"]
    GENERATOR -- "3. Render docstrings" --> RENDER["doc() src/compiler/crystal/tools/doc/generator.cr:86"]
    GENERATOR -- "4. Generate output" --> OUTPUT["generate_docs_html() / generate_docs_json() src/compiler/crystal/tools/doc/generator.cr:44-48"]
    
    FILTER --> LOCATION["Location Checks @included_dirs src/compiler/crystal/tools/doc/generator.cr:187"]
    FILTER --> VISIBILITY["Visibility Checks private? src/compiler/crystal/tools/doc/generator.cr:137"]
    FILTER --> DIRECTIVES["Directive Checks nodoc?/showdoc? src/compiler/crystal/tools/doc/generator.cr:138-147"]
```

Sources: [src/compiler/crystal/tools/doc/generator.cr:4-34]()

#### Inclusion Logic

The `must_include?` methods determine what appears in documentation:

**Type Inclusion** [src/compiler/crystal/tools/doc/generator.cr:136-154]():
1. Exclude private types unless marked `:showdoc:` [src/compiler/crystal/tools/doc/generator.cr:137]().
2. Exclude types marked `:nodoc:` [src/compiler/crystal/tools/doc/generator.cr:138]().
3. Exclude types in `:nodoc:` namespaces [src/compiler/crystal/tools/doc/generator.cr:142-144]().
4. Exclude `LibType` unless marked `:showdoc:` [src/compiler/crystal/tools/doc/generator.cr:147-149]().
5. Include types with locations in `@included_dirs` [src/compiler/crystal/tools/doc/generator.cr:151-153]().

**Method Inclusion** [src/compiler/crystal/tools/doc/generator.cr:156-164]():
1. Exclude methods marked `:nodoc:` [src/compiler/crystal/tools/doc/generator.cr:161]().
2. Include methods with locations in `@included_dirs` [src/compiler/crystal/tools/doc/generator.cr:163]().

Sources: [src/compiler/crystal/tools/doc/generator.cr:132-200]()

### Doc::Type

Wrapper around `Crystal::Type` that provides documentation-specific functionality.

Title: "Doc::Type Class Structure"
```mermaid
classDiagram
    class DocType["Crystal::Doc::Type src/compiler/crystal/tools/doc/type.cr:3"] {
        +type: Crystal::Type
        +generator: Generator
        +name() String
        +kind() String
        +superclass() Doc::Type?
        +ancestors() Array~Doc::Type~
        +instance_methods() Array~Method~
        +class_methods() Array~Method~
        +constructors() Array~Method~
        +macros() Array~Macro~
        +constants() Array~Constant~
        +types() Array~Doc::Type~
        +ast_node?() Bool
    }
```

Sources: [src/compiler/crystal/tools/doc/type.cr:1-17](), [src/compiler/crystal/tools/doc/type.cr:203-308]()

### Doc::Method

Wrapper around `Crystal::Def` providing method documentation features.

**Key Features:**

1. **Documentation Inheritance** [src/compiler/crystal/tools/doc/method.cr:57-89]():
   - Searches `previous_def` chain for docs [src/compiler/crystal/tools/doc/method.cr:91-99]().
   - Searches ancestor types for matching method signatures using `compare_strictness` [src/compiler/crystal/tools/doc/method.cr:101-120]().
   - Supports `:inherit:` directive to explicitly pull ancestor docs via `ancestor_doc_info` [src/compiler/crystal/tools/doc/method.cr:62-65]().

2. **Signature Formatting** [src/compiler/crystal/tools/doc/method.cr:235-252]():
   - `args_to_html()` with syntax highlighting via `Crystal::SyntaxHighlighter::HTML` [src/compiler/crystal/tools/doc/method.cr:248-252]().
   - Return type annotations extracted from `@def.return_type` or guessed from instance variables [src/compiler/crystal/tools/doc/method.cr:181-195]().

3. **Constructor Detection** [src/compiler/crystal/tools/doc/method.cr:160-175]():
   - Methods named `new` [src/compiler/crystal/tools/doc/method.cr:162]().
   - Methods returning `self` or the containing type [src/compiler/crystal/tools/doc/method.cr:174]().

Sources: [src/compiler/crystal/tools/doc/method.cr:5-19](), [src/compiler/crystal/tools/doc/method.cr:57-117]()

### Doc::Macro

Wrapper around `Crystal::Macro` providing macro documentation features.

Title: "Doc::Macro Class Structure"
```mermaid
classDiagram
    class DocMacro["Crystal::Doc::Macro src/compiler/crystal/tools/doc/macro.cr:5"] {
        +type: Type
        +macro: Crystal::Macro
        +name() String
        +args() Array~Arg~
        +doc() String?
        +location() Location
        +id() String
        +html_id() String
        +anchor() String
        +prefix() String
        +abstract?() Bool
        +visibility() String?
        +real_name() String?
        +kind() String
        +to_s(io: IO)
        +args_to_s() String
        +args_to_html(html: HTMLOption)
        +has_args?() Bool
        +must_be_included?() Bool
        +to_json(builder: JSON::Builder)
        +annotations(annotation_type)
    }
```

Sources: [src/compiler/crystal/tools/doc/macro.cr:1-175]()

## Documentation Extraction

### Docstring Processing

The generator processes raw docstrings through several stages:

Title: "Docstring Pipeline"
```mermaid
flowchart TD
    RAW["Raw Docstring Crystal::Def#doc"]
    STRIP["Strip :showdoc: Doc::Method#doc src/compiler/crystal/tools/doc/method.cr:46"]
    FLAGS["Extract Flag Lines Crystal::Doc::Generator::FLAG_COLORS src/compiler/crystal/tools/doc/generator.cr:11-21"]
    MARKDOWN["Render Markdown markd"]
    HTML["Final HTML"]
    
    RAW --> STRIP
    STRIP --> FLAGS
    FLAGS --> MARKDOWN
    MARKDOWN --> HTML
```

Sources: [src/compiler/crystal/tools/doc/generator.cr:11-21](), [src/compiler/crystal/tools/doc/generator.cr:86](), [src/compiler/crystal/tools/doc/method.cr:46]()

### Flag Keywords

Documentation can include special flag keywords rendered as colored badges [src/compiler/crystal/tools/doc/generator.cr:11-21]():

| Flag | Color | Description |
|------|-------|-------------|
| `BUG` | red | Known bugs |
| `DEPRECATED` | red | Deprecated features |
| `WARNING` | yellow | Important warnings |
| `EXPERIMENTAL` | lime | Experimental features |
| `FIXME` | yellow | Code that needs fixing |
| `NOTE` | purple | Important notes |
| `OPTIMIZE` | green | Optimization opportunities |
| `TODO` | orange | Future work |

Flags are defined in `FLAG_COLORS` [src/compiler/crystal/tools/doc/generator.cr:11-20]().

Sources: [src/compiler/crystal/tools/doc/generator.cr:11-21]()

### Cross-References

The markdown renderer (based on `markd` [src/compiler/crystal/tools/doc/generator.cr:1]()) handles Crystal-specific cross-references:
- Type paths: `` `Foo::Bar` `` → links to type documentation.
- Method references: `` `#method` `` → links to instance method.
- Class method references: `` `.method` `` → links to class method.

Sources: [src/compiler/crystal/tools/doc/generator.cr:1]()

## Output Formats

### HTML Output

The HTML generator creates a static documentation website [src/compiler/crystal/tools/doc/generator.cr:77-82]():

**Generated Files:**
- `docs/index.html` - Main page (typically README.md content) [src/compiler/crystal/tools/doc/generator.cr:88]().
- `docs/toplevel.html` - Top-level namespace documentation [src/compiler/crystal/tools/doc/generator.cr:114]().
- `docs/TypeName.html` - Type documentation pages [src/compiler/crystal/tools/doc/generator.cr:116]().
- `docs/css/style.css` - Stylesheet [src/compiler/crystal/tools/doc/generator.cr:107]().
- `docs/js/doc.js` - Client-side functionality [src/compiler/crystal/tools/doc/generator.cr:108]().
- `docs/search-index.js` - Search index data [src/compiler/crystal/tools/doc/generator.cr:92]().

Sources: [src/compiler/crystal/tools/doc/generator.cr:77-110]()

### JSON Output

The JSON generator produces structured data via `generate_docs_json` [src/compiler/crystal/tools/doc/generator.cr:71-75](). This format is useful for IDE integrations and external tools.

Sources: [src/compiler/crystal/tools/doc/generator.cr:71-75]()

## Special Directives

### :nodoc:

Excludes elements from generated documentation [src/compiler/crystal/tools/doc/generator.cr:211-218]():

```crystal
# :nodoc:
class InternalImplementation
end
```

Sources: [src/compiler/crystal/tools/doc/generator.cr:211-218]()

### :showdoc:

Forces documentation for private or lib elements [src/compiler/crystal/tools/doc/generator.cr:220-227]():

```crystal
# :showdoc:
private def exposed_private_method
end
```

Sources: [src/compiler/crystal/tools/doc/generator.cr:220-227]()

### :inherit:

Explicitly pulls documentation from ancestor methods via the `compute_doc_info` logic in `Doc::Method` [src/compiler/crystal/tools/doc/method.cr:62-65]().

Sources: [src/compiler/crystal/tools/doc/method.cr:57-89]()

## Location Tracking

The generator uses file location information to determine inclusion:

**Inclusion Directory Logic** [src/compiler/crystal/tools/doc/generator.cr:187-196]():

```crystal
def must_include?(location : Crystal::Location)
  case filename = location.filename
  when String
    @included_dirs.any? { |included_dir| filename.starts_with? included_dir }
  ...
end
```

Sources: [src/compiler/crystal/tools/doc/generator.cr:187-200]()

## Method Sorting

Methods, macros, and constants are sorted for consistent display:

**Sort Order** [src/compiler/crystal/tools/doc/type.cr:273-276]():
1. Operators first (non-alphanumeric characters).
2. Then alphanumeric names (case-insensitive).

Sources: [src/compiler/crystal/tools/doc/type.cr:273-276]()

---

# Page: Maintenance Scripts, Samples and Test Suites

# Maintenance Scripts, Samples and Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/changelogs/v1.21.md](doc/changelogs/v1.21.md)
- [etc/completion.bash](etc/completion.bash)
- [etc/completion.fish](etc/completion.fish)
- [etc/completion.zsh](etc/completion.zsh)
- [samples/2048.cr](samples/2048.cr)
- [samples/binary-trees.cr](samples/binary-trees.cr)
- [samples/brainfuck.cr](samples/brainfuck.cr)
- [samples/channel_primes.cr](samples/channel_primes.cr)
- [samples/degree_days.cr](samples/degree_days.cr)
- [samples/egrep.cr](samples/egrep.cr)
- [samples/fannkuch-redux.cr](samples/fannkuch-redux.cr)
- [samples/havlak.cr](samples/havlak.cr)
- [samples/http_server.cr](samples/http_server.cr)
- [samples/mandelbrot.cr](samples/mandelbrot.cr)
- [samples/mandelbrot2.cr](samples/mandelbrot2.cr)
- [samples/meteor.cr](samples/meteor.cr)
- [samples/nbodies.cr](samples/nbodies.cr)
- [samples/neural_net.cr](samples/neural_net.cr)
- [samples/red_black_tree.cr](samples/red_black_tree.cr)
- [samples/sdl/fire.cr](samples/sdl/fire.cr)
- [samples/sdl/raytracer.cr](samples/sdl/raytracer.cr)
- [samples/sdl/sdl/surface.cr](samples/sdl/sdl/surface.cr)
- [samples/sdl/tv.cr](samples/sdl/tv.cr)
- [samples/sudoku.cr](samples/sudoku.cr)
- [scripts/generate_grapheme_break_specs.cr](scripts/generate_grapheme_break_specs.cr)
- [scripts/generate_grapheme_properties.cr](scripts/generate_grapheme_properties.cr)
- [scripts/generate_unicode_data.cr](scripts/generate_unicode_data.cr)
- [scripts/github-changelog.cr](scripts/github-changelog.cr)
- [scripts/grapheme_properties.ecr](scripts/grapheme_properties.ecr)
- [scripts/release-update.sh](scripts/release-update.sh)
- [scripts/unicode_data.ecr](scripts/unicode_data.ecr)
- [scripts/update-changelog.sh](scripts/update-changelog.sh)
- [spec/all_spec.cr](spec/all_spec.cr)
- [spec/generate_wasm32_spec.sh](spec/generate_wasm32_spec.sh)
- [spec/primitives_spec.cr](spec/primitives_spec.cr)
- [spec/std/data/collect_within_ensure](spec/std/data/collect_within_ensure)
- [spec/std/exception_spec.cr](spec/std/exception_spec.cr)
- [spec/std/string/grapheme_break_spec.cr](spec/std/string/grapheme_break_spec.cr)
- [spec/std/string/grapheme_spec.cr](spec/std/string/grapheme_spec.cr)
- [spec/std/string/spec_helper.cr](spec/std/string/spec_helper.cr)
- [spec/std_spec.cr](spec/std_spec.cr)
- [spec/support/mt_abort_timeout.cr](spec/support/mt_abort_timeout.cr)
- [src/crystal/atomic_semaphore.cr](src/crystal/atomic_semaphore.cr)
- [src/crystal/digest/md5.cr](src/crystal/digest/md5.cr)
- [src/crystal/digest/sha1.cr](src/crystal/digest/sha1.cr)
- [src/crystal/small_deque.cr](src/crystal/small_deque.cr)
- [src/exception.cr](src/exception.cr)
- [src/io/console.cr](src/io/console.cr)
- [src/llvm/ext/find-llvm-config.sh](src/llvm/ext/find-llvm-config.sh)
- [src/raise.cr](src/raise.cr)
- [src/string/grapheme.cr](src/string/grapheme.cr)
- [src/string/grapheme/grapheme.cr](src/string/grapheme/grapheme.cr)
- [src/string/grapheme/properties.cr](src/string/grapheme/properties.cr)
- [src/unicode/data.cr](src/unicode/data.cr)
- [src/unicode/unicode.cr](src/unicode/unicode.cr)

</details>



This page documents the various scripts, sample applications, and test suites that support the Crystal project's development, maintenance, and quality assurance. It covers utility scripts for changelog generation, Unicode data generation, and release automation, as well as shell completion scripts and debugger helpers. Additionally, it explores the `samples/` directory, which showcases Crystal's capabilities, and details the structure and purpose of the `spec/` test suites.

## Maintenance Scripts

The `scripts/` directory contains a collection of utility scripts used for various maintenance tasks within the Crystal project. These scripts automate repetitive processes, generate data, and assist with release management.

### Changelog Generation

The `scripts/github-changelog.cr` script automates the generation of changelog entries by querying the GitHub API for merged pull requests associated with a given milestone [scripts/github-changelog.cr:3-7]().

The script requires a `GITHUB_TOKEN` environment variable for API access [scripts/github-changelog.cr:19](). It takes a milestone name as an argument and can optionally specify a GitHub repository [scripts/github-changelog.cr:29-32]().

The core logic involves:
1.  **Querying GitHub API**: The `query_prs` function constructs a GraphQL query to fetch pull requests for a specified milestone [scripts/github-changelog.cr:37-79]().
2.  **Parsing Response**: The `Milestone` and `PullRequest` records are used to deserialize the JSON response from the GitHub API [scripts/github-changelog.cr:102-141]().
3.  **Categorization and Formatting**: Pull requests are categorized based on their labels (e.g., `topic:`, `kind:breaking`, `kind:feature`, `deprecation`) [scripts/github-changelog.cr:181-264](). The `primary_topic` and `sub_topic` methods help organize entries [scripts/github-changelog.cr:173-178](). The `clean_title` method removes extraneous information from the pull request title for cleaner changelog entries [scripts/github-changelog.cr:279-281]().

The `scripts/update-changelog.sh` script is a shell script that orchestrates the execution of `scripts/github-changelog.cr` and integrates its output into the changelog files [scripts/update-changelog.sh:3-12](). It reads the current version from `src/VERSION`, generates changelog entries, and then updates `src/VERSION`, `shard.yml`, and `src/SOURCE_DATE_EPOCH` with release information [scripts/update-changelog.sh:31-55](). It also manages the creation or update of `doc/changelogs/v${VERSION%.*}.md` files and can create a draft pull request [scripts/update-changelog.sh:57-89]().

#### Changelog Generation Workflow
```mermaid
graph TD
    A["Start"] --> B["Execute scripts/github-changelog.cr"];
    B --> C["Check GITHUB_TOKEN environment variable"];
    C -- "Missing" --> D["Abort: Missing GITHUB_TOKEN"];
    C -- "Present" --> E["Parse command-line arguments: milestone, repository"];
    E --> F["Construct GraphQL query for GitHub API"];
    F --> G["Send HTTP POST request to GitHub GraphQL API"];
    G -- "Failure" --> H["Abort: GitHub API error"];
    G -- "Success" --> I["Parse JSON response into Milestone and PullRequest objects"];
    I --> J["Iterate through PullRequest objects"];
    J --> K["Categorize PRs by labels: topic, kind, etc."];
    K --> L["Format changelog entries"];
    L --> M["Output formatted changelog entries"];
    M --> N["scripts/update-changelog.sh"];
    N --> O["Update src/VERSION, shard.yml, src/SOURCE_DATE_EPOCH"];
    N --> P["Update/Create doc/changelogs/vX.Y.md"];
    P --> Q["Commit and Push Changes"];
    Q --> R["End"];
```
Sources:
- [scripts/github-changelog.cr:3-7]()
- [scripts/github-changelog.cr:19]()
- [scripts/github-changelog.cr:29-32]()
- [scripts/github-changelog.cr:37-79]()
- [scripts/github-changelog.cr:102-141]()
- [scripts/github-changelog.cr:173-178]()
- [scripts/github-changelog.cr:181-264]()
- [scripts/github-changelog.cr:279-281]()
- [scripts/update-changelog.sh:3-12]()
- [scripts/update-changelog.sh:31-55]()
- [scripts/update-changelog.sh:57-89]()

### Unicode Data Generators

The Crystal standard library includes extensive Unicode support. This support relies on generated data tables, which are created by specialized scripts.

The `scripts/generate_unicode_data.cr` script is responsible for generating the `src/unicode/data.cr` file [scripts/generate_unicode_data.cr:3-4](). This generated file contains various data structures, such as `upcase_ranges` and `downcase_ranges`, which are used for efficient Unicode case conversions [src/unicode/data.cr:8-163](). The `src/unicode/data.cr` file explicitly states that it is automatically generated and should not be edited manually [src/unicode/data.cr:1-6](). The script fetches Unicode data from `UCD_ROOT` (e.g., `http://www.unicode.org/Public/17.0.0/ucd/`) [scripts/generate_unicode_data.cr:11, 160, 184]() and processes files like `CaseFolding.txt` and `UnicodeData.txt` [scripts/generate_unicode_data.cr:160-221]().

The `src/unicode/unicode.cr` file utilizes these generated data structures for its `upcase` and `downcase` methods, which handle different `Unicode::CaseOptions` like `ASCII`, `Turkic`, and `Fold` [src/unicode/unicode.cr:1-37](). It also defines a `UTF8_ENCODING_DFA` for validating UTF-8 byte sequences [src/unicode/unicode.cr:96-142]().

Another related script is `scripts/generate_grapheme_break_specs.cr`, which likely generates specifications or test cases for grapheme cluster breaking rules, ensuring correct handling of Unicode text segmentation.

#### Unicode Data Generation Process
```mermaid
graph TD
    A["Unicode Consortium Data Files (CaseFolding.txt, UnicodeData.txt)"] --> B["scripts/generate_unicode_data.cr"];
    B --> C["src/unicode/data.cr"];
    C --> D["src/unicode/unicode.cr"];
    D --> E["Unicode::upcase, Unicode::downcase"];
    E --> F["Crystal Standard Library"];

    G["Grapheme Breaking Rules"] --> H["scripts/generate_grapheme_break_specs.cr"];
    H --> I["spec/unicode/grapheme_break_spec.cr"];
    I --> J["Crystal Test Suite"];
```
Sources:
- [scripts/generate_unicode_data.cr:3-4]()
- [scripts/generate_unicode_data.cr:11, 160, 184]()
- [scripts/generate_unicode_data.cr:160-221]()
- [src/unicode/data.cr:1-6]()
- [src/unicode/data.cr:8-163]()
- [src/unicode/unicode.cr:1-37]()
- [src/unicode/unicode.cr:96-142]()

### Release Automation

The `scripts/release-update.sh` script is a critical component of the Crystal release process. It automates the updates required in the codebase after a new release [scripts/release-update.sh:3-4]().

The script takes the new Crystal version as an argument [scripts/release-update.sh:12](). Its main responsibilities include:
1.  **Updating Development Version**: It writes the development version for the next minor release into `src/VERSION` and updates `shard.yml` accordingly [scripts/release-update.sh:22-28](). The `shard.yml` file specifies the project's version.
2.  **Removing Release Artifacts**: It removes `src/SOURCE_DATE_EPOCH`, which is only used in the source tree of a release [scripts/release-update.sh:30-31]().
3.  **Forward Compatibility Updates**: It adjusts forward compatibility tests by updating the minimum compiler version in `.github/workflows/forward-compatibility.yml` and `src/prelude.cr`, and `shard.yml` [scripts/release-update.sh:36-50]().
4.  **CI/CD Configuration Updates**: It updates various CI/CD configuration files (e.g., `.circleci/config.yml`, `.github/workflows/*.yml`) to use the newly released version as the bootstrap compiler [scripts/release-update.sh:56-66]().
5.  **Nix Package Updates**: It updates the `shell.nix` file with the correct URLs and SHA256 hashes for the new release binaries across different targets (darwin-universal, linux-x86_64, linux-aarch64) using `nix-prefetch-url` [scripts/release-update.sh:69-80]().

#### Release Update Workflow
```mermaid
graph TD
    A["Start scripts/release-update.sh NEW_VERSION"] --> B["Update src/VERSION to next dev version"];
    B --> C["Update shard.yml version"];
    C --> D["Remove src/SOURCE_DATE_EPOCH"];
    D --> E["Update forward compatibility versions in CI workflows and src/prelude.cr"];
    E --> F["Update bootstrap compiler version in CI/CD configs (.circleci, .github/workflows)"];
    F --> G["Update shell.nix with new release binary URLs and SHAs"];
    G --> H["End"];
```
Sources:
- [scripts/release-update.sh:3-4]()
- [scripts/release-update.sh:12]()
- [scripts/release-update.sh:22-28]()
- [scripts/release-update.sh:30-31]()
- [scripts/release-update.sh:36-50]()
- [scripts/release-update.sh:56-66]()
- [scripts/release-update.sh:69-80]()

### Other Scripts

*   `scripts/docs-versions.sh`: Used to manage and update version information within the documentation.
*   `scripts/generate_windows_zone_names.cr`: Generates data for Windows time zone names used by `src/crystal/system/win32/zone_names.cr`.
*   `src/llvm/ext/find-llvm-config.sh`: Locates the `llvm-config` utility for configuring the compiler's LLVM backend.
*   `scripts/update-distribution-scripts.sh`: Updates the `distribution-scripts` repository for building and packaging releases.
*   `scripts/update-shards.sh`: Automates dependency updates managed by the `shards` tool.
*   `scripts/git/pre-commit`: A Git pre-commit hook enforcing code quality and formatting standards.

## Shell Completions and Debugger Helpers

The `etc/` directory contains various configuration files and helper scripts, including shell completion definitions and debugger integration files.

### Shell Completions

Crystal provides shell completion scripts to enhance the command-line experience for users by enabling tab-completion for `crystal` commands, subcommands, and arguments.

*   `etc/completion.bash`: Provides Bash completion for the `crystal` command [etc/completion.bash:1-2](). It defines functions like `_crystal_compgen_options`, `_crystal_compgen_sources`, and `_crystal_compgen_files` to generate completion suggestions [etc/completion.bash:4-32](). The main `_crystal` function handles subcommands such as `init`, `build`, `run`, `tool`, and `play` [etc/completion.bash:34-102]().
*   `etc/completion.zsh`: Provides Zsh completion for the `crystal` command [etc/completion.zsh:1](). It defines arguments and options for various subcommands including `init`, `build`, `env`, `eval`, `play`, `run`, `spec`, and `tool` [etc/completion.zsh:113-235]().
*   `etc/completion.fish`: Provides Fish shell completion for the `crystal` command.

#### Shell Completion Logic
```mermaid
graph TD
    A["User types 'crystal tab'"] --> B["Shell (Bash/Zsh/Fish)"];
    B --> C["Call _crystal completion function"];
    C --> D["Determine current command and argument"];
    D -- "crystal init" --> E["Suggest 'app', 'lib'"];
    D -- "crystal build" --> F["Suggest build options (--debug, --release) or .cr files"];
    D -- "crystal tool" --> G["Suggest tool subcommands (context, format) or tool options"];
    D -- "Other commands" --> H["Suggest command-specific options or files"];
    E & F & G & H --> I["Display completion suggestions"];
```
Sources:
- [etc/completion.bash:1-2]()
- [etc/completion.bash:4-32]()
- [etc/completion.bash:34-102]()
- [etc/completion.zsh:1]()
- [etc/completion.zsh:113-235]()

### Debugger Helpers

The `etc/` directory contains debugger helper files or instructions to assist developers using debuggers like GDB or LLDB with Crystal executables.

## Samples

The `samples/` directory contains a variety of Crystal programs that demonstrate language features, standard library usage, and common programming patterns. These samples serve as educational resources and practical examples for developers.

Examples of sample applications include:

*   `samples/2048.cr`: A command-line implementation of the 2048 game. Demonstrates terminal interaction via `STDIN.raw` for reading key presses [samples/2048.cr:49-50]() and `Colorize` for colored output [samples/2048.cr:35-41]().
*   `samples/http_server.cr`: A basic HTTP server implementation demonstrating networking capabilities.
*   `samples/red_black_tree.cr`: An implementation of a Red-Black Tree data structure.
*   `samples/meteor.cr`, `samples/havlak.cr`, `samples/brainfuck.cr`: Algorithmic implementations and interpreters.
*   `samples/sdl/raytracer.cr`, `samples/sdl/fire.cr`, `samples/sdl/tv.cr`: Samples showing SDL integration and FFI usage.
*   `samples/mandelbrot.cr`, `samples/mandelbrot2.cr`: Computations for generating Mandelbrot sets.
*   `samples/sudoku.cr`, `samples/egrep.cr`, `samples/neural_net.cr`, `samples/nbodies.cr`: Practical utilities and simulations.

## Test Suites

The `spec/` directory houses the comprehensive test suite for the Crystal compiler and standard library. These tests use Crystal's built-in `spec` framework to ensure correctness and stability.

### Spec Framework Overview

The Crystal `spec` framework provides a DSL for writing tests:
*   `describe`: Groups related test cases.
*   `it`: Defines an individual test case.
*   `expect`: Used for assertions within test cases.

The `crystal spec` command runs these tests.

### Test Suite Layout

The `spec/` directory mirrors the structure of the `src/` directory:

*   `spec/compiler/`: Contains tests for the Crystal compiler itself.
    *   `spec/compiler/compiler_spec.cr`: General compiler checks and execution tests for sample programs [spec/compiler/compiler_spec.cr:5-28]().
    *   `spec/compiler/crystal/tools/doc/project_info_spec.cr`: Tests `Crystal::Tools::Doc::ProjectInfo`.
*   `spec/std/`: Contains tests for the standard library.
    *   `spec/std/io/file_descriptor_spec.cr`: Tests `IO::FileDescriptor`, including `noecho` and `raw` settings defined in `src/io/console.cr` [src/io/console.cr:1-90]().
    *   `spec/std/exception_spec.cr`: Tests exception messaging, causes, and backtraces [spec/std/exception_spec.cr:9-46]().
*   `spec/support/`: Helper modules and support files used across tests.

#### Test Suite Structure
```mermaid
graph TD
    A["spec/"] --> B["compiler/"];
    A --> C["std/"];
    A --> D["support/"];

    B --> B1["compiler_spec.cr"];
    B --> B2["crystal/tools/doc/project_info_spec.cr"];

    C --> C1["io/file_descriptor_spec.cr"];
    C --> C2["exception_spec.cr"];

    D --> D1["syntax.cr"];

    B1 -- "Tests" --> E["Crystal Compiler"];
    C1 -- "Tests" --> G["IO::FileDescriptor (src/io/console.cr)"];
    C2 -- "Tests" --> F["Exception (src/exception.cr)"];
```
Sources:
- [spec/compiler/compiler_spec.cr:5-28]()
- [src/io/console.cr:1-90]()
- [spec/std/exception_spec.cr:9-46]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/formatter/formatter_spec.cr](spec/compiler/formatter/formatter_spec.cr)
- [spec/compiler/lexer/lexer_comment_spec.cr](spec/compiler/lexer/lexer_comment_spec.cr)
- [spec/compiler/lexer/lexer_doc_spec.cr](spec/compiler/lexer/lexer_doc_spec.cr)
- [spec/compiler/lexer/lexer_macro_spec.cr](spec/compiler/lexer/lexer_macro_spec.cr)
- [spec/compiler/lexer/lexer_spec.cr](spec/compiler/lexer/lexer_spec.cr)
- [spec/compiler/parser/parser_spec.cr](spec/compiler/parser/parser_spec.cr)
- [spec/compiler/parser/to_s_spec.cr](spec/compiler/parser/to_s_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/std/array_spec.cr](spec/std/array_spec.cr)
- [spec/std/bit_array_spec.cr](spec/std/bit_array_spec.cr)
- [spec/std/deque_spec.cr](spec/std/deque_spec.cr)
- [spec/std/enumerable_spec.cr](spec/std/enumerable_spec.cr)
- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [spec/std/hash_spec.cr](spec/std/hash_spec.cr)
- [spec/std/indexable_spec.cr](spec/std/indexable_spec.cr)
- [spec/std/iterator_spec.cr](spec/std/iterator_spec.cr)
- [spec/std/pointer_spec.cr](spec/std/pointer_spec.cr)
- [spec/std/set_spec.cr](spec/std/set_spec.cr)
- [spec/std/slice_spec.cr](spec/std/slice_spec.cr)
- [spec/std/static_array_spec.cr](spec/std/static_array_spec.cr)
- [src/array.cr](src/array.cr)
- [src/bit_array.cr](src/bit_array.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/syntax/ast.cr](src/compiler/crystal/syntax/ast.cr)
- [src/compiler/crystal/syntax/lexer.cr](src/compiler/crystal/syntax/lexer.cr)
- [src/compiler/crystal/syntax/parser.cr](src/compiler/crystal/syntax/parser.cr)
- [src/compiler/crystal/syntax/to_s.cr](src/compiler/crystal/syntax/to_s.cr)
- [src/compiler/crystal/syntax/token.cr](src/compiler/crystal/syntax/token.cr)
- [src/compiler/crystal/syntax/transformer.cr](src/compiler/crystal/syntax/transformer.cr)
- [src/compiler/crystal/tools/formatter.cr](src/compiler/crystal/tools/formatter.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/deque.cr](src/deque.cr)
- [src/enumerable.cr](src/enumerable.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/hash.cr](src/hash.cr)
- [src/indexable.cr](src/indexable.cr)
- [src/iterable.cr](src/iterable.cr)
- [src/iterator.cr](src/iterator.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)
- [src/pointer.cr](src/pointer.cr)
- [src/set.cr](src/set.cr)
- [src/slice.cr](src/slice.cr)
- [src/static_array.cr](src/static_array.cr)

</details>



This glossary defines technical terms, internal jargon, and domain-specific concepts used within the Crystal compiler and runtime. It serves as a reference for engineers to map conceptual logic to specific implementation details in the codebase.

## Compiler Pipeline Terms

### AST (Abstract Syntax Tree)
The tree representation of the source code. Nodes are defined as subclasses of `ASTNode` [src/compiler/crystal/syntax/ast.cr:1-10](). The `Parser` consumes tokens from the `Lexer` to produce this tree [src/compiler/crystal/syntax/parser.cr:84-88]().

### Semantic Analysis
The phase where the compiler verifies the logic of the AST and assigns types. It is primarily driven by visitors:
*   **TopLevelVisitor**: Discovers types (classes, modules, enums) and method definitions (`def`) [src/compiler/crystal/semantic/top_level_visitor.cr:1-5]().
*   **MainVisitor**: The primary visitor that resolves calls, instantiates methods, and performs type inference [src/compiler/crystal/semantic/main_visitor.cr:26-40](). It tracks variable types at specific points via `@vars` and cumulative types via `@meta_vars` [src/compiler/crystal/semantic/main_visitor.cr:60-66]().

### Macro Expansion
Compile-time metaprogramming where code is generated before final semantic analysis via the macro system and AST manipulation.

### CodeGen (Code Generation)
The final phase where the typed AST is translated into LLVM IR.
*   **CodeGenVisitor**: Traverses the AST and uses `LLVM::Builder` to emit instructions [src/compiler/crystal/codegen/codegen.cr:32-38]().
*   **LLVMTyper**: Maps Crystal types to their corresponding LLVM representations [src/compiler/crystal/codegen/codegen.cr:173-175]().

Title: Compilation Pipeline Data Flow
```mermaid
graph TD
    "SourceText" -- "Lexer.next_token" --> "TokenStream"
    "TokenStream" -- "Parser.parse" --> "ASTNode"
    "ASTNode" -- "TopLevelVisitor" --> "Program"
    "ASTNode" -- "MainVisitor" --> "TypedAST"
    "TypedAST" -- "CodeGenVisitor" --> "LLVM_Module"
    "LLVM_Module" -- "LLVM_TargetMachine" --> "ObjectFile"

    subgraph "Syntax_Space"
        "TokenStream"
        "ASTNode"
    end

    subgraph "Semantic_Space"
        "Program"
        "TypedAST"
    end

    subgraph "LLVM_Space"
        "LLVM_Module"
    end
```
Sources: [src/compiler/crystal/syntax/parser.cr:84-88](), [src/compiler/crystal/codegen/codegen.cr:32-42]()

---

## Type System Concepts

### Program
The root object of the compilation process. It acts as the global namespace and holds references to all types, global variables, and compiler settings [src/compiler/crystal/types.cr:8-12]().

### Type Hierarchy
All types inherit from the abstract class `Type` [src/compiler/crystal/types.cr:3-6]().
*   **ModuleType**: A type that can contain other types (Classes, Modules) [src/compiler/crystal/types.cr:32-34]().
*   **VirtualType**: Represents a type and all its subclasses, used for polymorphism [src/compiler/crystal/types.cr:208-210]().
*   **MetaclassType**: The type of a class itself, holding class methods [src/compiler/crystal/types.cr:123-127]().

### Method Resolution
The process of finding the correct `Def` for a `Call`.
*   **Lookup**: Done via `lookup_matches` which considers overloads and type restrictions [src/compiler/crystal/semantic/call.cr:113-118]().

Sources: [src/compiler/crystal/types.cr:3-12](), [src/compiler/crystal/semantic/call.cr:113-118]()

---

## Runtime and Standard Library Terms

### Fiber
A cooperative execution unit (coroutine) managed by the Crystal `Scheduler`.

### GC (Garbage Collector)
Crystal uses the Boehm-Demers-Weiser conservative garbage collector integration (`src/gc/boehm.cr`).

### Array Buffer and Capacity
An `Array(T)` is implemented using an internal buffer and reallocated when capacity is exceeded [src/array.cr:28-31](). The capacity determines how many elements can be stored without resizing [src/array.cr:64-68]().

### Hash Open Addressing
A `Hash(K, V)` implements an open addressing collision resolution method using linear probing [src/hash.cr:43-48]().

Title: Runtime Concepts to Code Entities
```mermaid
graph LR
    "DynamicArray" --> "Array_T"
    "KeyValStore" --> "Hash_K_V"
    "Coroutine" --> "Fiber"
    "RawMemory" --> "Pointer_T"
    
    "Array_T" --- "src/array.cr"
    "Hash_K_V" --- "src/hash.cr"
    "Fiber" --- "src/fiber.cr"
    "Pointer_T" --- "src/pointer.cr"
```
Sources: [src/array.cr:28-49](), [src/hash.cr:43-48]()

---

## Infrastructure and Tooling

### Crystal Command
The unified CLI for the compiler (`build`, `run`, `spec`, `tool`, `init`, `docs`).

### Formatter
A tool that parses source code and rewrites it according to standard style guidelines using `Crystal::Formatter` [src/compiler/crystal/tools/formatter.cr:8-10]().

Sources: [src/compiler/crystal/tools/formatter.cr:4-15]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **IR** | Intermediate Representation | Refers to LLVM IR generated during CodeGen [src/compiler/crystal/codegen/codegen.cr:1-10]() |
| **LHS / RHS** | Left/Right Hand Side | Used in assignments and binary expressions [src/compiler/crystal/syntax/parser.cr:136-137]() |
| **IVar / CVar** | Instance/Class Variable | Variables prefixed with `@` or `@@` |
| **EOF** | End Of File | A token type indicating the end of the source stream [src/compiler/crystal/syntax/lexer.cr:150-153]() |
| **Splat** | Splat Operator (`*`) | Used for passing multiple arguments or destructuring [src/compiler/crystal/syntax/parser.cr:179-182]() |

Sources: [src/compiler/crystal/codegen/codegen.cr:1-10](), [src/compiler/crystal/syntax/parser.cr:136-182](), [src/compiler/crystal/syntax/lexer.cr:150-153]()