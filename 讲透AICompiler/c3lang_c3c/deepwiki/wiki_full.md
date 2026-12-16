# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/compiler/compiler.h](src/compiler/compiler.h)
- [src/compiler/context.c](src/compiler/context.c)
- [src/compiler/linker.c](src/compiler/linker.c)
- [src/compiler/sema_internal.h](src/compiler/sema_internal.h)
- [src/compiler/sema_passes.c](src/compiler/sema_passes.c)
- [src/compiler/sema_types.c](src/compiler/sema_types.c)
- [src/compiler/semantic_analyser.c](src/compiler/semantic_analyser.c)
- [src/compiler/target.c](src/compiler/target.c)
- [src/compiler/target.h](src/compiler/target.h)
- [src/main.c](src/main.c)

</details>



This document provides a comprehensive overview of the C3 compiler's architecture (`c3c`), detailing its internal structure, compilation pipeline, and major subsystems. It serves as a technical reference for understanding how source code is processed, analyzed, optimized, and lowered into executable binaries or libraries.

## Compiler Pipeline Overview

The C3 compiler follows a multi-phase pipeline that transforms source files (`.c3`, `.c3t`, `.c3i`) into an Abstract Syntax Tree (AST), performs multi-pass semantic analysis (`SemaContext`), lowers validated nodes into intermediate representations (LLVM IR or alternative backends), optimizes the code, and invokes the platform linker.

```mermaid
flowchart TD
    SourceCode["Source Code (.c3)"] --> Lexer["Lexer (compiler.c)"]
    Lexer --> Parser["Parser (context.c)"]
    Parser --> AST["AST Representation (compiler_internal.h)"]
    AST --> Sema["Semantic Analysis (sema_internal.h)"]
    
    subgraph "SemaContext Stages (semantic_analyser.c)"
        direction TB
        ModuleHierarchy["Module HierarchyPass (sema_passes.c)"]
        Imports["Process Imports (sema_passes.c)"]
        GlobalDecls["Register Globals (sema_passes.c)"]
        Methods["Register Methods (sema_passes.c)"]
        Decls["Analyze Declarations (sema_passes.c)"]
        Functions["Analyze Functions (sema_passes.c)"]
    end
    
    Sema --> ModuleHierarchy
    ModuleHierarchy --> Imports
    Imports --> GlobalDecls
    GlobalDecls --> Methods
    Methods --> Decls
    Decls --> Functions
    
    Functions --> CodeGen["Codegen (compiler.c)"]
    CodeGen --> ObjectFiles["Object Files / Target Emission"]
    ObjectFiles --> Linker["Linker Invocation (linker.c)"]
    Linker --> Executable["Executable / Library"]
```

The compilation process is initialized via `compiler_init` [src/compiler/compiler.c:48-119](), setting up memory arenas (`ast_arena`, `expr_arena`, `decl_arena`, `type_info_arena`, `sourceloc_arena`) [src/compiler/compiler.c:23-28]() and configuring module search paths and target parameters [src/compiler/compiler.c:101-118]().

Sources: [src/compiler/compiler.c:21-119](), [src/compiler/sema_passes.c:22-90](), [src/compiler/semantic_analyser.c:165-217]()

## Core Data Structures and Code Entity Mapping

The compiler manages state across compilation units, modules, types, and declarations. The relationship between conceptual compiler components and their concrete codebase entities is defined below.

```mermaid
classDiagram
    class CompilationUnit {
        File* file
        Module* module
        Decl** global_decls
        Decl** imports
        HtTable local_symbols
    }
    
    class Module {
        Path* name
        DeclTable symbols
        CompilationUnit** units
        Module* parent_module
        AnalysisStage stage
    }
    
    class Type {
        TypeKind type_kind
        TypeSize size
        AlignSize alignment
        Decl* decl
    }
    
    class Decl {
        DeclKind decl_kind
        char* name
        Type* type
        SourceLocId loc
        Visibility visibility
    }
    
    class SemaContext {
        CompilationUnit* unit
        Module* original_module
        Decl* current_function
        DynamicScope active_scope
    }
    
    CompilationUnit "1" *-- "1" Module : references
    Module "1" *-- "*" CompilationUnit : contains
    CompilationUnit "1" *-- "*" Decl : registers
    Decl o-- Type : has type
    SemaContext --> CompilationUnit : analyzes
```

- **`CompilationUnit`**: Represents a single parsed source file or interface file (`.c3i`) [src/compiler/context.c:7-14]().
- **`Module`**: A namespace grouping multiple compilation units together, tracked in global hash tables [src/compiler/compiler.c:80-80]().
- **`Type`**: Represents primitive, user-defined, or compound types with associated pointer/alignment structures [src/compiler/sema_types.c:100-172]().
- **`Decl`**: Represents any named declaration (functions, structs, variables, enums, imports) registered through `decl_register` [src/compiler/context.c:128-144]().
- **`SemaContext`**: Tracks active scope, loop jump targets, deferred statements, and error context during semantic checks [src/compiler/sema_internal.h:65-66]().

Sources: [src/compiler/compiler.c:75-89](), [src/compiler/context.c:7-14](), [src/compiler/sema_internal.h:65-66](), [src/compiler/sema_types.c:100-172]()

## Semantic Analysis Pipeline

Semantic analysis executes in discrete stages controlled by `sema_analyze_stage` [src/compiler/semantic_analyser.c:165-217](). Each module progresses through stages from hierarchy resolution up to function body and contract analysis.

| Analysis Stage | Function / Pass | Source File & Purpose |
| :--- | :--- | :--- |
| `ANALYSIS_MODULE_HIERARCHY` | `sema_analyse_pass_module_hierarchy` | [src/compiler/sema_passes.c:22-49]() — Resolves parent/child module paths. |
| `ANALYSIS_IMPORTS` | `sema_analysis_pass_process_imports` | [src/compiler/sema_passes.c:75-183]() — Resolves module imports and visibility rules. |
| `ANALYSIS_REGISTER_GLOBAL_DECLARATIONS` | `sema_analysis_pass_register_global_declarations` | [src/compiler/sema_passes.c:185-221]() — Registers global symbols and conditional declarations. |
| `ANALYSIS_DECLS` | `sema_analysis_pass_decls` | [src/compiler/sema_passes.c:87-87]() — Evaluates struct layouts, member types, and constants. |
| `ANALYSIS_FUNCTIONS` | `sema_analysis_pass_functions` | [src/compiler/sema_passes.c:90-90]() — Lowers and type-checks function bodies, statements, and expressions. |

Scope management macros like `SCOPE_START` and `SCOPE_END` enforce lexical boundaries, local variable cleanup, and `defer` statement unwinding [src/compiler/sema_internal.h:28-32]().

Sources: [src/compiler/sema_internal.h:28-32](), [src/compiler/sema_passes.c:22-90](), [src/compiler/semantic_analyser.c:165-217]()

## Code Generation and Target Subsystems

The compiler supports multiple code generation paths. When LLVM is available, modules are translated into LLVM IR via thread tasks (`thread_compile_task_llvm`) [src/compiler/compiler.c:154-158](). Alternatively, the Tilde Backend (`tilde_codegen`) is available if configured [src/compiler/compiler.c:166-170]().

```mermaid
flowchart LR
    subgraph "Backend Dispatch (compiler.c)"
        Modules["Compiled Modules"] --> TaskCheck{LLVM Available?}
        TaskCheck -->|Yes| LLVMTask["thread_compile_task_llvm"]
        TaskCheck -->|No| TBTask["thread_compile_task_tb"]
    end
    
    subgraph "Linking (linker.c)"
        LLVMTask --> ObjectEmission["Emit Object Files"]
        TBTask --> ObjectEmission
        ObjectEmission --> LinkerSetup["linker_setup_windows / POSIX ld"]
        LinkerSetup --> OutputBinary["Executable / Shared Library"]
    end
```

Target architectures, CPU features, and ABIs are configured via `target.c`, supporting x86-64, AArch64, RISC-V, and WebAssembly targets [src/compiler/target.c:37-46](). Linker command assembly and platform-specific library search paths (such as MSVC SDK discovery on Windows) are handled in `linker.c` [src/compiler/linker.c:79-145]().

Sources: [src/compiler/compiler.c:154-184](), [src/compiler/linker.c:79-145](), [src/compiler/target.c:37-107]()

## Build Options and Project Configuration

The compiler driver (`c3c`) parses command-line arguments and `project.json` definitions to configure compilation targets, optimization levels (`-O0` through `-Oz`), and diagnostics warnings [src/build/build_options.c:50-110](), [src/build/project.c:9-92]().

- **Build Options Structure (`BuildOptions`)**: Manages library search paths (`--libdir`), SDK paths, feature flags (`-D`, `-U`), and threading parameters [src/build/build.h:156-253]().
- **Default Targets**: Automatically inferred from the host environment during bootstrapping in `builder.c` [src/build/builder.c:10-104]().

Sources: [src/build/build.h:156-253](), [src/build/builder.c:10-104](), [src/build/build_options.c:50-110](), [src/build/project.c:9-92]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CODESTYLE.md](CODESTYLE.md)
- [README.md](README.md)
- [build-with-docker.sh](build-with-docker.sh)
- [docker/Dockerfile](docker/Dockerfile)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [lib/std/_compiler_rt/i128_rt.c3](lib/std/_compiler_rt/i128_rt.c3)
- [lib/std/crypto/argon2.c3](lib/std/crypto/argon2.c3)
- [lib/std/hash/blake2.c3](lib/std/hash/blake2.c3)
- [lib/std/threads/oneshot_channel.c3](lib/std/threads/oneshot_channel.c3)
- [nix/default.nix](nix/default.nix)
- [nix/shell.nix](nix/shell.nix)
- [src/utils/file_utils.c](src/utils/file_utils.c)
- [src/utils/lib.h](src/utils/lib.h)
- [src/utils/stringutils.c](src/utils/stringutils.c)
- [test/test_suite/cast/cast_simple_cast.c3](test/test_suite/cast/cast_simple_cast.c3)
- [test/test_suite/cast/cast_through_fail.c3](test/test_suite/cast/cast_through_fail.c3)
- [test/test_suite/stdlib/channels.c3](test/test_suite/stdlib/channels.c3)
- [test/test_suite/struct/overaligned_packed.c3t](test/test_suite/struct/overaligned_packed.c3t)
- [test/test_suite/vector/vector_from_i1.c3t](test/test_suite/vector/vector_from_i1.c3t)
- [test/unit/stdlib/crypto/argon2.c3](test/unit/stdlib/crypto/argon2.c3)
- [test/unit/stdlib/crypto/keccak/parallel_hash.c3](test/unit/stdlib/crypto/keccak/parallel_hash.c3)
- [test/unit/stdlib/hash/blake2.c3](test/unit/stdlib/hash/blake2.c3)
- [wrapper/include/c3_llvm.h](wrapper/include/c3_llvm.h)
- [wrapper/src/wrapper.cpp](wrapper/src/wrapper.cpp)

</details>



This document provides step-by-step instructions for building the C3 compiler (`c3c`) from source code. It covers the required dependencies, build process, CMake configuration options, the LLVM/LLD C++ wrapper layer, and integration with modern environments like Docker and Nix.

## Prerequisites

Before building the C3 compiler, you need to install the required compiler toolchain and development libraries.

### Required Software

- **CMake** (version 3.20 or higher) [CMakeLists.txt:1-1]()
- **C/C++ Compiler** supporting C11 and C++17 standards [CMakeLists.txt:59-61]():
  - Windows: MSVC (Visual Studio 2022+) [CMakeLists.txt:63-65](), or Clang/LLD via MSYS2 [.github/workflows/main.yml:130-137]()
  - Linux: Clang (preferred) or GCC [.github/workflows/main.yml:158-160]()
  - macOS: Apple Clang
- **Python 3** (required for test runners and build scripts) [.github/workflows/main.yml:174-174]()

### Required Libraries

- **LLVM & LLD** (versions 19 through 24 supported; 23 is the default) [CMakeLists.txt:3-5]().
- **zlib** and **zstd** (for LLVM link support) [CMakeLists.txt:122-126]().

Sources:
[CMakeLists.txt:1-61](), [.github/workflows/main.yml:130-174]()

## Build Process Overview

The C3 compiler build orchestrates the compilation of the C-based frontend and the C++-based LLVM/LLD wrapper (`wrapper/src/wrapper.cpp`) using CMake.

### Build Workflow Diagram

```mermaid
flowchart TD
    subgraph "Preparation"
        A["git clone"] --> B["git submodule update --init"]
    end

    subgraph "Configuration Space"
        B --> C["cmake -B build -G Ninja"]
        C -- "C3_FETCH_LLVM=ON" --> D["FetchContent downloads LLVM artifacts"]
        C -- "C3_USE_TB=ON" --> E["Initialize Tilde Backend"]
    end

    subgraph "Execution Space"
        D --> F["cmake --build build"]
        E --> F
        F --> G["c3c binary generated"]
    end

    subgraph "Validation Space"
        G --> H["ci_tests.sh"]
        H --> I["test_suite_runner"]
    end
```

Sources:
[.github/workflows/main.yml:76-80](), [CMakeLists.txt:106-118](), [CMakeLists.txt:157-170]()

## Basic Build Instructions

### Standard Build (Linux/macOS)

```bash
# Clone the repository
git clone https://github.com/c3lang/c3c.git
cd c3c

# Configure and build
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Windows Build (MSVC)

The build system can automatically fetch necessary LLVM binaries if `C3_FETCH_LLVM` is enabled [CMakeLists.txt:117-118]().

```cmd
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DC3_FETCH_LLVM=ON
cmake --build build
```

Sources:
[CMakeLists.txt:106-121](), [.github/workflows/main.yml:76-80]()

## Build Configuration Options

The following CMake variables control the features of the `c3c` executable:

| Option | Description | Default |
|--------|-------------|---------|
| `C3_WITH_LLVM` | Build with LLVM backend support [CMakeLists.txt:108]() | `ON` |
| `C3_LINK_DYNAMIC` | Link dynamically with LLVM/LLD libraries [CMakeLists.txt:107]() | `OFF` |
| `C3_USE_TB` | Enable the Tilde Backend (Experimental) [CMakeLists.txt:113]() | `OFF` |
| `C3_USE_MIMALLOC` | Use the `mimalloc` allocator for compiler performance [CMakeLists.txt:111]() | `OFF` |
| `C3_FETCH_LLVM` | Automatically download pre-built LLVM for the host [CMakeLists.txt:117]() | `OFF` |

Sources:
[CMakeLists.txt:106-121]()

## System Architecture Mapping

The build system bridges several logical layers, translating CMake configurations directly into compiler optimization passes and linker targets via `wrapper/include/c3_llvm.h` and `wrapper/src/wrapper.cpp`.

### Build-to-Code Entity Mapping

```mermaid
classDiagram
    class CMakeLists {
        <<Configuration>>
        +C3_WITH_LLVM
        +C3_USE_TB
        +C3_LINK_DYNAMIC
        +C3_FETCH_LLVM
        +C3_LLVM_VERSION
    }

    class LLVMPasses {
        <<Struct>>
        +bool should_debug
        +bool should_verify
        +LLVMOptLevels opt_level
        +SanitizerOptions sanitizer
    }

    class LLVMWrapper {
        <<C++ Interface>>
        +llvm_run_passes(LLVMModuleRef m, LLVMTargetMachineRef tm, LLVMPasses *passes)
        +llvm_link(ObjFormat format, const char **args, int arg_count, const char** error_string)
    }

    CMakeLists ..> LLVMPasses : "Configures"
    LLVMPasses --> LLVMWrapper : "Passed to llvm_run_passes()"
    LLVMWrapper --> "c3_llvm.h" : "Declares C bindings"
```

Sources:
[CMakeLists.txt:106-121](), [wrapper/include/c3_llvm.h:38-67](), [wrapper/src/wrapper.cpp:140-146]()

## Advanced Build Methods

### Docker Builds

A `Dockerfile` and helper script (`build-with-docker.sh`) are provided to build the compiler in a hermetic environment, ensuring all LLVM dependencies are met correctly.

```bash
# Build using the provided script
./build-with-docker.sh
```

The Dockerfile uses Ubuntu as a base and installs specific LLVM versions (defaulting to version 22) along with Ninja and Clang [docker/Dockerfile:1-39](). The `build-with-docker.sh` script executes the CMake configuration within the container, linking against `clang-<LLVM_VERSION>` and `lld-<LLVM_VERSION>` [build-with-docker.sh:30-45]().

Sources:
[docker/Dockerfile:1-39](), [build-with-docker.sh:1-45]()

### Nix Support

The project includes a `flake.nix` and `nix/default.nix` for users of the Nix package manager, providing a reproducible development environment and build workflow.

```bash
# Enter a development shell with all dependencies
nix develop

# Build the compiler directly
nix build
```

The Nix derivation substitutes the git revision into `git_hash.cmake`, sets up build flags such as `C3_ENABLE_CLANGD_LSP` and `C3_LLD_DIR`, and configures cross-compilation target paths for Darwin `compiler-rt` [nix/default.nix:33-63]().

Sources:
[flake.nix:1-42](), [nix/default.nix:1-109]()

## LLVM Wrapper and Linking

The C3 compiler uses a C++ wrapper (`wrapper/src/wrapper.cpp`) to interface directly with the LLVM C++ API and LLD library entry points (`lld::elf::link`, `lld::coff::link`, `lld::macho::link`, `lld::wasm::link`). This bypasses limitations in the standard LLVM C APIs regarding multi-target linking and custom optimization pass pipelines.

### Linker Data Flow & Code Entities

```mermaid
flowchart LR
    subgraph "Input Space"
        Obj[("Object Files (.o / .obj)")]
        Args[("Linker Args (const char**)")]
    end

    subgraph "Wrapper Space"
        Wrapper["wrapper/src/wrapper.cpp:llvm_link()"]
        Format{"ObjFormat"}
    end

    subgraph "LLD Space"
        ELF["lld::elf::link()"]
        COFF["lld::coff::link()"]
        MACHO["lld::macho::link()"]
        WASM["lld::wasm::link()"]
    end

    Obj --> Wrapper
    Args --> Wrapper
    Wrapper --> Format
    Format -- "ELF" --> ELF
    Format -- "COFF" --> COFF
    Format -- "MACHO" --> MACHO
    Format -- "WASM" --> WASM
    ELF --> EXE["Executable Output"]
    COFF --> EXE
    MACHO --> EXE
    WASM --> EXE
```

Sources:
[wrapper/src/wrapper.cpp:41-78](), [wrapper/src/wrapper.cpp:105-136]()

## Verifying the Build

Once compiled, the binary can be verified by running the unified test suite script:

```bash
./scripts/tools/ci_tests.sh "./build/c3c"
```

This script executes unit tests, regression tests, and integration tests across supported compiler targets [.github/workflows/main.yml:106-109](). For Nix builds, the `checkPhase` invokes this script directly with network tests disabled [nix/default.nix:86-95]().

Sources:
[.github/workflows/main.yml:106-109](), [nix/default.nix:86-95]()

---

# Page: Examples and Sample Projects

# Examples and Sample Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/examples/base64.c3](resources/examples/base64.c3)
- [resources/examples/binarydigits.c3](resources/examples/binarydigits.c3)
- [resources/examples/contextfree/boolerr.c3](resources/examples/contextfree/boolerr.c3)
- [resources/examples/contextfree/cleanup.c3](resources/examples/contextfree/cleanup.c3)
- [resources/examples/contextfree/dynscope.c3](resources/examples/contextfree/dynscope.c3)
- [resources/examples/contextfree/guess_number.c3](resources/examples/contextfree/guess_number.c3)
- [resources/examples/contextfree/multi.c3](resources/examples/contextfree/multi.c3)
- [resources/examples/factorial_macro.c3](resources/examples/factorial_macro.c3)
- [resources/examples/fannkuch-redux.c3](resources/examples/fannkuch-redux.c3)
- [resources/examples/fasta.c3](resources/examples/fasta.c3)
- [resources/examples/gameoflife.c3](resources/examples/gameoflife.c3)
- [resources/examples/hash.c3](resources/examples/hash.c3)
- [resources/examples/hello_world_many.c3](resources/examples/hello_world_many.c3)
- [resources/examples/levenshtein.c3](resources/examples/levenshtein.c3)
- [resources/examples/ls.c3](resources/examples/ls.c3)
- [resources/examples/nbodies.c3](resources/examples/nbodies.c3)
- [resources/examples/nolibc-freebsd/project.json](resources/examples/nolibc-freebsd/project.json)
- [resources/examples/notworking/http.c3](resources/examples/notworking/http.c3)
- [resources/examples/notworking/madlibs.c3](resources/examples/notworking/madlibs.c3)
- [resources/examples/notworking/window.c3](resources/examples/notworking/window.c3)
- [resources/examples/plus_minus.c3](resources/examples/plus_minus.c3)
- [resources/examples/project_all_settings.json](resources/examples/project_all_settings.json)
- [resources/examples/raylib/raylib_2d_camera_platformer.c3](resources/examples/raylib/raylib_2d_camera_platformer.c3)
- [resources/examples/raylib/raylib_arkanoid.c3](resources/examples/raylib/raylib_arkanoid.c3)
- [resources/examples/raylib/raylib_audio_module_playing.c3](resources/examples/raylib/raylib_audio_module_playing.c3)
- [resources/examples/raylib/raylib_delta_time.c3](resources/examples/raylib/raylib_delta_time.c3)
- [resources/examples/raylib/raylib_input_gestures.c3](resources/examples/raylib/raylib_input_gestures.c3)
- [resources/examples/raylib/raylib_models_basic_voxel.c3](resources/examples/raylib/raylib_models_basic_voxel.c3)
- [resources/examples/raylib/raylib_shaders_mandelbrot_set.c3](resources/examples/raylib/raylib_shaders_mandelbrot_set.c3)
- [resources/examples/raylib/raylib_snake.c3](resources/examples/raylib/raylib_snake.c3)
- [resources/examples/raylib/raylib_tetris.c3](resources/examples/raylib/raylib_tetris.c3)
- [resources/examples/raylib/raylib_textures_bunnymark.c3](resources/examples/raylib/raylib_textures_bunnymark.c3)
- [resources/examples/spectralnorm.c3](resources/examples/spectralnorm.c3)
- [resources/project_schema.json](resources/project_schema.json)
- [resources/rosettacode/antiprime.c3](resources/rosettacode/antiprime.c3)
- [resources/rosettacode/helloworld.c3](resources/rosettacode/helloworld.c3)
- [resources/testfragments/raylibtest.c3](resources/testfragments/raylibtest.c3)
- [resources/testfragments/tmem.c3](resources/testfragments/tmem.c3)
- [resources/testfragments/toposort.c3](resources/testfragments/toposort.c3)
- [resources/testproject/project.json](resources/testproject/project.json)
- [test/test_suite/expressions/enum_ct_sub.c3t](test/test_suite/expressions/enum_ct_sub.c3t)
- [test/test_suite/functions/vaarg_raw.c3](test/test_suite/functions/vaarg_raw.c3)
- [test/test_suite/macros/macro_vasplat.c3t](test/test_suite/macros/macro_vasplat.c3t)
- [test/test_suite/macros/vasplat_function_call.c3](test/test_suite/macros/vasplat_function_call.c3)

</details>



## Purpose and Scope
This page provides a comprehensive tour of the `resources/` directory within the `c3c` codebase. It details sample project configurations, real-world C3 application patterns, game ports (Raylib), algorithmic benchmarks, context-free syntax showcases, and test fragments. These resources serve as validation suites, developer references, and templates for building C3 applications.

Sources: `resources/testproject/project.json` [resources/testproject/project.json:1-44](), `resources/project_schema.json` [resources/project_schema.json:1-207]()

---

## 1. Project Configuration Schema (`project.json`)

The C3 build system relies on a `project.json` configuration file to define project metadata, target types, compile options, and linking parameters. The canonical schema is defined in `resources/project_schema.json` and demonstrated in `resources/testproject/project.json`.

### Schema Structure and Targets
A typical project configuration specifies global properties (version, authors, language revision `langrev`, global sources) alongside target-specific overrides. Targets can be executables, static libraries, dynamic libraries, benchmarks, or tests.

```mermaid
visibNode [Title: "Project Configuration Schema Mapping"]
graph TD
    A["project.json Root"] --> B["Global Metadata (version, authors, langrev)"]
    A --> C["Sources & Dependencies (sources, dependency-search-paths)"]
    A --> D["Targets Definition (targets)"]
    D --> E["hello_world (type: executable, c-sources)"]
    D --> F["hello_world_win32 (type: executable, c-include-dirs)"]
    D --> G["hello_world_lib (type: static-lib)"]
    D --> H["hello_world_win32_lib (type: static-lib)"]
```
Sources: `resources/testproject/project.json` [resources/testproject/project.json:1-43](), `resources/project_schema.json` [resources/project_schema.json:1-178]()

| Property | Type | Description |
| :--- | :--- | :--- |
| `langrev` | String | Language version of C3 (`"1"`). |
| `sources` | Array[String] | Global source directories compiled for all targets. |
| `dependencies` | Array[String] | Library dependencies resolved via search paths. |
| `targets` | Object | Map of target names to target-specific configurations. |
| `targets.*.type` | Enum | Target type: `executable`, `static-lib`, `dynamic-lib`, `benchmark`, `test`. |
| `targets.*.reloc` | Enum | Relocation model: `none`, `pic`, `PIC`, `pie`, `PIE`. |

Sources: `resources/testproject/project.json` [resources/testproject/project.json:1-43](), `resources/project_schema.json` [resources/testproject/project.json:1-44]()

---

## 2. Raylib Game Ports and Graphical Examples

The `resources/examples/raylib/` directory contains classic games ported from C/Raylib to C3. These examples showcase bindings to native C libraries, memory management, vector math operations (`double[<3>]`, `RLVector2`), and event loops.

### Game Loop Lifecycle
The Raylib examples (`raylib_arkanoid.c3`, `raylib_snake.c3`, `raylib_tetris.c3`) follow a standard initialization, update/draw loop, and de-initialization lifecycle.

```mermaid
visibNode [Title: "Raylib Game Execution Flow"]
graph TD
    A["main()"] --> B["rl::init_window()"]
    B --> C["init_game()"]
    C --> D["rl::set_target_fps(60)"]
    D --> E{"rl::window_should_close()?"}
    E -- No --> F["update_draw_frame()"]
    F --> G["update_game()"]
    G --> H["draw_game()"]
    H --> E
    E -- Yes --> I["unload_game()"]
    I --> J["rl::close_window()"]
```
Sources: `resources/examples/raylib/raylib_arkanoid.c3` [resources/examples/raylib/raylib_arkanoid.c3:71-97](), `resources/examples/raylib/raylib_snake.c3` [resources/examples/raylib/raylib_snake.c3:54-68]()

### Key Game Implementations
- **Arkanoid (`raylib_arkanoid.c3`)**: Implements grid collision detection, ball-paddle physics, and block state matrices `Brick[BRICKS_PER_LINE][LINES_OF_BRICKS]` [resources/examples/raylib/raylib_arkanoid.c3:65]().
- **Snake (`raylib_snake.c3`)**: Utilizes custom enum direction types with associated vector values `enum SnakeDirection : (Vec2 dir)` [resources/examples/raylib/raylib_snake.c3:19-25]().
- **Tetris (`raylib_tetris.c3`)**: Manages 2D grid states (`GridSquare[GRID_VERTICAL_SIZE][GRID_HORIZONTAL_SIZE] grid` [resources/examples/raylib/raylib_tetris.c3:41]()), rotation, line clearing, and falling speed counters.

Sources: `resources/examples/raylib/raylib_arkanoid.c3` [resources/examples/raylib/raylib_arkanoid.c3:1-225](), `resources/examples/raylib/raylib_snake.c3` [resources/examples/raylib/raylib_snake.c3:1-219]()

---

## 3. High-Performance Benchmarks and Algorithms

C3 includes standard algorithmic benchmarks (such as those from the Computer Language Benchmarks Game) under `resources/examples/`. These test vectorization, numerical computation, and raw performance.

### Numerical Simulation (`nbodies.c3` and `fasta.c3`)
- **`nbodies.c3`**: Simulates the Jovian planets using 3D SIMD vectors (`double[<3>]`) [resources/examples/nbodies.c3:11]() for positions and velocities, demonstrating operator overloading and high-performance loop constructs.
- **`fasta.c3`**: Generates DNA sequences using pseudorandom number generators and weighted probability tables.
- **`fannkuch-redux.c3`**: Computes alternating-sign permutation reversals.
- **`spectralnorm.c3`**: Calculates the spectral norm of an infinite matrix using inner products and parallelizable evaluation loops.

Sources: `resources/examples/nbodies.c3` [resources/examples/nbodies.c3:1-140](), `resources/examples/fasta.c3` [resources/examples/fasta.c3:1-105](), `resources/examples/fannkuch-redux.c3` [resources/examples/fannkuch-redux.c3:1-74](), `resources/examples/spectralnorm.c3` [resources/examples/spectralnorm.c3:1-72]()

---

## 4. Context-Free Features and Error Handling

The `resources/examples/contextfree/` directory explores advanced C3 language semantics, particularly optionals, faults, dynamic scoping, and error propagation.

### Fault and Optional Handling (`boolerr.c3` and `guess_number.c3`)
- **`boolerr.c3`**: Demonstrates the interaction between `Maybe` types and fault types (`excuse { TITLE_MISSING, BAD_READ }` [resources/examples/contextfree/boolerr.c3:7]()). It uses expression-level catching (`@catch`) and the elvis operator (`??`) to handle missing document structures safely.
- **`guess_number.c3`**: Implements interactive terminal input parsing with custom fault definitions (`excuse { NOT_AN_INT, FAILED_TO_READ }` [resources/examples/contextfree/guess_number.c3:14]()) and scoped error recovery loops.

Sources: `resources/examples/contextfree/boolerr.c3` [resources/examples/contextfree/boolerr.c3:1-93](), `resources/examples/contextfree/guess_number.c3` [resources/examples/contextfree/guess_number.c3:1-76]()

---

## 5. Rosetta Code and Test Fragments

### Rosetta Code Samples
The `resources/rosettacode/` directory contains small, idiomatic snippets solving classic programming tasks (e.g., `helloworld.c3`, `antiprime.c3`). These serve as quick syntax references for looping constructs, switch statements, and standard library I/O.

### Test Fragments
The `resources/testfragments/` directory holds isolated code snippets (`toposort.c3`, `tmem.c3`, `raylibtest.c3`) utilized by the test harness to verify specific compiler phases, linker behavior, and type checker rules.

Sources: `resources/rosettacode/helloworld.c3` [resources/rosettacode/helloworld.c3:1](), `resources/testfragments/toposort.c3` [resources/testfragments/toposort.c3:1]()

---

# Page: Compiler Internals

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

# Page: Parsing and Lexical Analysis

# Parsing and Lexical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [releasenotes.md](releasenotes.md)
- [src/compiler/ast.c](src/compiler/ast.c)
- [src/compiler/compiler_internal.h](src/compiler/compiler_internal.h)
- [src/compiler/copying.c](src/compiler/copying.c)
- [src/compiler/enums.h](src/compiler/enums.h)
- [src/compiler/expr.c](src/compiler/expr.c)
- [src/compiler/lexer.c](src/compiler/lexer.c)
- [src/compiler/llvm_codegen_expr.c](src/compiler/llvm_codegen_expr.c)
- [src/compiler/parse_expr.c](src/compiler/parse_expr.c)
- [src/compiler/parse_global.c](src/compiler/parse_global.c)
- [src/compiler/parse_stmt.c](src/compiler/parse_stmt.c)
- [src/compiler/parser.c](src/compiler/parser.c)
- [src/compiler/parser_internal.h](src/compiler/parser_internal.h)
- [src/compiler/sema_casts.c](src/compiler/sema_casts.c)
- [src/compiler/sema_decls.c](src/compiler/sema_decls.c)
- [src/compiler/sema_expr.c](src/compiler/sema_expr.c)
- [src/compiler/sema_liveness.c](src/compiler/sema_liveness.c)
- [src/compiler/sema_stmts.c](src/compiler/sema_stmts.c)
- [src/compiler/tokens.c](src/compiler/tokens.c)
- [src/version.h](src/version.h)

</details>



This document describes the parsing and lexical analysis subsystem of the C3 compiler (`c3c`). It covers the process of transforming C3 source code into an Abstract Syntax Tree (AST) through a hand-written recursive-descent parser and a supporting lexer.

## Overview

The C3 compiler uses a multi-stage front-end to process source files. While a formal grammar specification exists, the core compiler uses a hand-written recursive-descent parser for robust error recovery and performance.

1.  **Lexical Analysis (Tokenization)**: Converting source code text into a stream of `Token` structures via `lexer.c`.
2.  **Parsing**: Analyzing the token stream to construct the AST, consisting of `Decl`, `Ast`, and `Expr` nodes via `parser.c`, `parse_stmt.c`, and `parse_expr.c`.

```mermaid
flowchart LR
    SourceCode["SourceCode (.c3)"] --> Lexer["lexer.c"]
    Lexer --> TokenStream["Token Stream"]
    TokenStream --> Parser["parser.c / parse_stmt.c / parse_expr.c"]
    Parser --> AST["AST (Decl/Ast/Expr)"]

    subgraph AST Entities
        Decl["Decl (Declarations)"]
        Ast["Ast (Statements)"]
        Expr["Expr (Expressions)"]
    end
```
Sources: [src/compiler/parser.c:9-30](), [src/compiler/lexer.c:13-44]()

## Lexical Analysis

The lexer is responsible for breaking down source text into tokens. It tracks source locations (`SourceLoc`) including row, column, offset, and length to allow precise error reporting throughout the compilation pipeline.

### Lexer Implementation
The lexer is implemented in `lexer.c`. It identifies keywords, identifiers, literals (string, integer, float), and operators using internal buffer navigation helpers [src/compiler/lexer.c:24-72]().

**Key Data Structures:**
- `Lexer`: Maintains the state of the current file buffer, including `current` pointer, `line_start`, and `current_row` [src/compiler/lexer.c:17-44]().
- `SourceLoc`: Stores the file ID, row, column, offset, and length of a token [src/compiler/lexer.c:105-109]().

### Token Recognition
The lexer recognizes a wide variety of tokens:
- **Keywords and Operators**: Mapped to `TokenType` and converted to string representations via `token_type_to_string` in `tokens.c` [src/compiler/tokens.c:7-324]().
- **Compile-Time Tokens**: Directives like `$if`, `$for`, `$switch`, and `$echo`.
- **Comments**: Supports line comments (`//`) and nested multiline comments (`/* ... */`) [src/compiler/lexer.c:195-240]().
- **Number Parsing**: Handled via dedicated numeric scanners supporting hex (`0x`), octal (`0o`), and binary (`0b`) bases.

```mermaid
stateDiagram-v2
    [*] --> Scan
    Scan --> Identifier: "[a-zA-Z_]"
    Scan --> Number: "[0-9]"
    Scan --> String: "[\"]"
    Scan --> Operator: "[+, -, *, /, etc.]"
    Scan --> Comment: "[/]"
    
    Identifier --> Keyword: "Match against table"
    Identifier --> [*]
    Number --> [*]
    String --> [*]
    Operator --> [*]
    Comment --> Scan: "Skip"
```
Sources: [src/compiler/lexer.c:13-72](), [src/compiler/tokens.c:7-324]()

## Parsing and AST Construction

The parser is a recursive-descent parser split across several files. The interface and helper macros are defined in `parser_internal.h` and implemented across `parser.c`, `parse_global.c`, `parse_stmt.c`, and `parse_expr.c`.

### The ParseContext
The `ParseContext` maintains the state of the current parsing session, including the current token (`tok`), current lexical data, and a reference to the `CompilationUnit` [src/compiler/parser.c:100-108]().

| Function / Macro | Purpose |
| :--- | :--- |
| `advance(ParseContext *c)` | Moves to the next non-comment token in the stream [src/compiler/parser.c:16-30](). |
| `try_consume(ParseContext *c, TokenType type)` | Consumes a token if it matches the type; returns `bool` [src/compiler/parser.c:32-40](). |
| `consume(ParseContext *c, TokenType type, const char *msg)` | Consumes a token or triggers a syntax error [src/compiler/parser.c:42-54](). |
| `tok_is(ParseContext *c, TokenType type)` | Checks if the current token matches the expected type [src/compiler/compiler_internal.h:1-50](). |

Sources: [src/compiler/parser.c:16-54](), [src/compiler/compiler_internal.h:1-50]()

### AST Node Types
The parser produces three primary types of nodes:
1.  **`Decl` (Declarations)**: Represents named entities such as functions, variables, modules, and types.
2.  **`Ast` (Statements)**: Represents control flow statements, blocks, loops, and declarations within statements (`parse_stmt`, `parse_compound_stmt`) [src/compiler/parse_stmt.c:1-50]().
3.  **`Expr` (Expressions)**: Represents value-producing computations, binary/unary operations, and precedence-climbing expressions (`parse_expr`, `parse_precedence`) [src/compiler/parse_expr.c:114-174]().

Sources: [src/compiler/parse_stmt.c:1-50](), [src/compiler/parse_expr.c:114-174]()

## Global and Module Parsing

Parsing starts at the translation unit level. The entry point is `parse_file`, which initializes the lexer and invokes translation unit parsing [src/compiler/parser.c:100-109](). Module paths are parsed via `parse_module_path` [src/compiler/parse_global.c:103-167]().

### Translation Unit Flow
The parser processes module declarations and top-level definitions until `TOKEN_EOF` is reached [src/compiler/parse_global.c:45-87]().

```mermaid
sequenceDiagram
    participant P as "parser.c:parse_file"
    participant T as "parser.c:parse_translation_unit"
    participant G as "parse_global.c:parse_module_path"
    participant L as "lexer.c:lexer_next_token"
    
    P->>L: "lexer_init()"
    P->>T: "advance() x2 (Prime tokens)"
    loop "Until EOF"
        T->>G: "parse_top_level_statement(c)"
        G-->>T: "Decl*"
        T->>T: "add_decl_to_list()"
    end
```
Sources: [src/compiler/parse_global.c:45-167](), [src/compiler/parser.c:64-109]()

## Special Parsing Features

### Constant Expressions and Ranges
`parse_constant_expr` is used when the parser requires a value resolvable at compile time, such as array bounds or enum values. Range expressions (such as array slices or indexing) are parsed using `parse_range` [src/compiler/parse_expr.c:35-78]().

### Statement Parsing and Declarations
Statement parsing is handled by functions like `parse_declaration_stmt` and `parse_decl_stmt_after_type` in `parse_stmt.c`, which correctly disambiguate C3-style array declarations (`int[4] foo`) from C-style declarations [src/compiler/parse_stmt.c:23-142]().

Sources: [src/compiler/parse_expr.c:35-78](), [src/compiler/parse_stmt.c:23-142]()

## Error Handling

The parser uses "poisoning" and synchronization tokens to recover from syntax errors gracefully:
1.  **Error Reporting**: Syntax errors are reported via `PRINT_ERROR_HERE` or `print_error_at_loc` [src/compiler/compiler_internal.h:64-70]().
2.  **Node Poisoning**: When an error occurs in an expression or declaration, the parser returns a poisoned node (`poisoned_expr`, `poisoned_ast`, `poisoned_decl`) to prevent cascading failures.
3.  **Top-Level Recovery**: `recover_top_level` synchronizes the lexer and parser to the next safe synchronization point (such as `import`, `func`, `struct`, or line start constructs) when a parse error occurs [src/compiler/parse_global.c:45-87]().

Sources: [src/compiler/compiler_internal.h:64-70](), [src/compiler/parse_global.c:45-87]()

---

# Page: Semantic Analysis

# Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [releasenotes.md](releasenotes.md)
- [src/compiler/compiler_internal.h](src/compiler/compiler_internal.h)
- [src/compiler/context.c](src/compiler/context.c)
- [src/compiler/copying.c](src/compiler/copying.c)
- [src/compiler/enums.h](src/compiler/enums.h)
- [src/compiler/expr.c](src/compiler/expr.c)
- [src/compiler/llvm_codegen_expr.c](src/compiler/llvm_codegen_expr.c)
- [src/compiler/number.c](src/compiler/number.c)
- [src/compiler/parse_expr.c](src/compiler/parse_expr.c)
- [src/compiler/parse_global.c](src/compiler/parse_global.c)
- [src/compiler/parse_stmt.c](src/compiler/parse_stmt.c)
- [src/compiler/sema_casts.c](src/compiler/sema_casts.c)
- [src/compiler/sema_const.c](src/compiler/sema_const.c)
- [src/compiler/sema_decls.c](src/compiler/sema_decls.c)
- [src/compiler/sema_expr.c](src/compiler/sema_expr.c)
- [src/compiler/sema_initializers.c](src/compiler/sema_initializers.c)
- [src/compiler/sema_internal.h](src/compiler/sema_internal.h)
- [src/compiler/sema_liveness.c](src/compiler/sema_liveness.c)
- [src/compiler/sema_name_resolution.c](src/compiler/sema_name_resolution.c)
- [src/compiler/sema_passes.c](src/compiler/sema_passes.c)
- [src/compiler/sema_stmts.c](src/compiler/sema_stmts.c)
- [src/compiler/sema_types.c](src/compiler/sema_types.c)
- [src/compiler/semantic_analyser.c](src/compiler/semantic_analyser.c)
- [src/compiler/tokens.c](src/compiler/tokens.c)
- [src/version.h](src/version.h)

</details>



Semantic analysis is a critical phase in the C3 compiler pipeline, responsible for validating the correctness of programs beyond their syntactic structure. It analyzes the parsed abstract syntax tree (AST) to enforce language rules, verify type correctness, resolve symbols, perform constant evaluation, and prepare the code for efficient code generation.

## Semantic Analysis in the Compilation Pipeline

Semantic analysis sits between parsing and code generation. It takes the AST produced by the parser and performs various analyses to ensure the program is semantically valid. The process is managed through a multi-pass pipeline defined in `src/compiler/sema_passes.c` and orchestrated by `semantic_analyser.c`.

```mermaid
flowchart TD
    SourceCode["Source Code (.c3)"] --> Lexer["Lexer (Tokenization)"]
    Lexer --> Parser["Parser (src/compiler/parse_global.c)"]
    Parser --> AST["Abstract Syntax Tree (AST)"]
    AST --> Sema["Semantic Analysis (SemaContext)"]
    
    subgraph "Semantic Analysis Stages (src/compiler/sema_passes.c)"
        Sema --> ModuleAnalysis["Module Hierarchy Analysis"]
        ModuleAnalysis --> ImportProcessing["Import Processing"]
        ImportProcessing --> GlobalDecls["Global Declaration Registration"]
        GlobalDecls --> MethodsRegister["Method Registration (type_add_method)"]
        MethodsRegister --> Decls["Declaration Analysis (sema_decls.c)"]
        Decls --> Functions["Function Analysis (sema_analyse_func)"]
        Functions --> Interface["Interface Analysis"]
        Interface --> Lambda["Lambda Analysis"]
    end
    
    Sema --> LivenessAnalysis["Liveness Analysis (src/compiler/sema_liveness.c)"]
    LivenessAnalysis --> CodeGen["Code Generation"]
    
    CodeGen --> LLVMCodegen["LLVM IR Generation (src/compiler/llvm_codegen_expr.c)"]
    CodeGen --> C_Backend["C Backend (src/compiler/c_codegen.c)"]
    
    LLVMCodegen --> ObjectFiles["Object Files"]
    C_Backend --> ObjectFiles
    
    class Sema,LLVMCodegen emphasis
```

Sources: [src/compiler/sema_expr.c:1-26](), [src/compiler/enums.h:53-59](), [src/compiler/sema_internal.h:5-33](), [src/compiler/llvm_codegen_expr.c:1-5]()

## Analysis Stages

The semantic analysis in C3 occurs in multiple well-defined stages to manage circular dependencies and symbol visibility.

### 1. Module Hierarchy and Import Processing
The first stage establishes the module hierarchy and processes `import` declarations via functions in `src/compiler/parse_global.c`. It validates that imports refer to existing modules and handles visibility modifiers like `@public`.
Sources: [src/compiler/parse_global.c:98-161](), [src/compiler/parse_global.c:218-236]()

### 2. Global Declaration and Method Registration
This stage registers all global declarations (functions, variables, types) and methods. Methods are registered on their respective types via `type_add_method` (`src/compiler/sema_decls.c`), handling both direct and extension methods.
Sources: [src/compiler/sema_decls.c:13-17](), [src/compiler/sema_decls.c:112-134]()

### 3. Declaration Analysis
This pass analyzes the contents of declarations like `struct`, `union`, and `enum` in `src/compiler/sema_decls.c`. It validates member types via `sema_analyse_struct_member`, checks for circular dependencies, and calculates layout information.
Sources: [src/compiler/sema_decls.c:26-32](), [src/compiler/sema_decls.c:74-75]()

### 4. Function and Expression Analysis
The most comprehensive stage, where function bodies are analyzed. This involves type checking every expression and statement using functions such as `sema_expr_analyse_call` (`src/compiler/sema_expr.c`) and `sema_analyse_statement_inner` (`src/compiler/sema_stmts.c`).
Sources: [src/compiler/sema_decls.c:7-10](), [src/compiler/sema_expr.c:51-82](), [src/compiler/sema_stmts.c:51-54]()

Sources: [src/compiler/parse_global.c:98-161](), [src/compiler/sema_decls.c:13-32](), [src/compiler/sema_expr.c:51-82]()

## Core Components

### SemaContext
The `SemaContext` is the central data structure passed through all semantic functions (`src/compiler/sema_internal.h`). It tracks the current module, scope, compilation unit state, and active inlining/generic context.

```mermaid
classDiagram
    class SemaContext_ {
        +CompilationUnit* unit
        +InliningSpan* old_inlining
        +Decl* generic_instance
        +bool in_no_eval
    }
    
    class CompilationUnit_ {
        +Module* module
        +Decl** generic_decls
        +DeclId module_doc
    }
    
    class Module_ {
        +Decl** generic_sections
        +Path* path
    }
    
    class Decl_ {
        +DeclKind kind
        +Type* type
        +SourceLoc loc
    }
    
    class Expr_ {
        +ExprKind expr_kind
        +Type* type
        +ExprConst const_expr
        +ResolveStatus resolve_status
    }
    
    SemaContext_ "1" *-- "1" CompilationUnit_ : references
    CompilationUnit_ "1" *-- "1" Module_ : contains
    Module_ "1" *-- "*" Decl_ : contains
    Decl_ o-- Type_ : has
    Expr_ o-- Type_ : has type
    
    class Type_,Decl_,SemaContext_ emphasis
```
Sources: [src/compiler/compiler_internal.h:95-112](), [src/compiler/sema_expr.c:42-47](), [src/compiler/sema_internal.h:20-33]()

### Expression Analysis and Constant Evaluation
Expressions are analyzed recursively (`src/compiler/sema_expr.c`). If an expression can be evaluated at compile-time, its value is stored in `ConstInitializer` or `ExprConst` (`src/compiler/compiler_internal.h`).

- **Symbol Resolution**: Identifiers are resolved to declarations based on scoping rules, often involving `sema_expr_analyse_identifier`.
- **Constant Evaluation**: Performed by `sema_expr_resolve_ct_eval` and evaluation helper logic in `sema_const.c`.
- **Type Inference**: Types are propagated upwards from leaves or downwards via `infer_type` parameters in functions like `sema_expr_analyse_binary`.

Sources: [src/compiler/sema_expr.c:10-26](), [src/compiler/sema_expr.c:51-82](), [src/compiler/compiler_internal.h:192-224]()

### Type Checking and Casting
The compiler enforces strict type rules while permitting implicit conversions and explicit casts (`src/compiler/sema_casts.c`).

- **Implicit Casts**: Handled by `cast_implicit` and `cast_implicit_checked`.
- **Explicit Casts**: Handled by `cast_explicit` and `cast_explicit_checkable`.
- **Cast Rules**: A 2D jump table `cast_rules[CONV_LAST + 1][CONV_LAST + 1]` defined in `sema_casts.c` determines if a conversion between specific conversion groups (`ConvGroup`) is legal.

Sources: [src/compiler/sema_casts.c:48-70](), [src/compiler/sema_casts.c:113-174]()

Sources: [src/compiler/compiler_internal.h:95-112](), [src/compiler/sema_expr.c:10-82](), [src/compiler/sema_casts.c:48-174]()

## Statement Analysis
Statement analysis validates control flow constructs (such as `if`, `for`, `switch`, and `return`) through dedicated visitor functions in `src/compiler/sema_stmts.c`.

| Statement Type | Analyzer Function | Key Validations |
| :--- | :--- | :--- |
| `if` | `sema_analyse_if_stmt` | Condition expression must evaluate to a boolean or an optional type. |
| `switch` | `sema_analyse_switch_stmt` | Case values must be unique constants matching the switch expression type (`sema_check_value_case`). |
| `return` | `sema_analyse_return_stmt` | Return expression type must be assignable to the function return type. |
| `asm` | `sema_analyse_asm_stmt` | Validates inline assembly syntax and target architecture constraints (`asm_is_supported`). |

Sources: [src/compiler/sema_stmts.c:7-24](), [src/compiler/sema_stmts.c:46-51](), [src/compiler/sema_stmts.c:96-121]()

## Liveness and Safety Analysis
After semantic passes, `src/compiler/sema_liveness.c` performs data-flow analysis to detect:
- **Unused Variables**: Declarations that are never read, flagged by `sema_scope_check_locals`.
- **Uninitialized Use**: Reading a variable before it is assigned.
- **Reachability**: Ensuring all code paths in a non-void function return a value.

Sources: [src/compiler/sema_stmts.c:55-78](), [src/compiler/sema_liveness.c:7-20](), [src/compiler/sema_liveness.c:72-86]()

## Implementation Detail: Expression Resolution
The `RESOLVE` macro in `src/compiler/sema_expr.c` implements a state machine pattern for expression analysis to prevent infinite recursion and circular dependency lockups during expression type checking.

```mermaid
stateDiagram-v2
    [*] --> RESOLVE_NOT_DONE
    RESOLVE_NOT_DONE --> RESOLVE_RUNNING : "sema_expr_analyse_..."
    RESOLVE_RUNNING --> RESOLVE_DONE : "Analysis Success"
    RESOLVE_RUNNING --> RESOLVE_NOT_DONE : "Analysis Failed (expr_poison)"
    RESOLVE_RUNNING --> Error : "Recursive resolution of expression"
    RESOLVE_DONE --> [*]
```
Sources: [src/compiler/sema_expr.c:10-27]()

## Implementation Detail: Type Resolution
The `src/compiler/sema_types.c` file handles the construction and caching of concrete `Type` objects from `TypeInfo` AST nodes.

```mermaid
flowchart LR
    TypeInfo["TypeInfo (AST Node)"] --> Resolve["sema_resolve_type_info"]
    Resolve --> Ptr["sema_resolve_ptr_type"]
    Resolve --> Arr["sema_resolve_array_type"]
    Ptr --> Type["Type (Canonical/Flat)"]
    Arr --> Type
    
    subgraph "Internal Checks (sema_types.c)"
        Arr --> CheckArr["sema_check_array_type"]
        CheckArr --> FlexibleCheck["Check for flexible array members"]
    end
```
Sources: [src/compiler/sema_types.c:32-35](), [src/compiler/sema_types.c:98-126](), [src/compiler/sema_types.c:179-182]()

Sources: [src/compiler/sema_stmts.c:7-121](), [src/compiler/sema_expr.c:10-27](), [src/compiler/sema_types.c:32-182]()

## Error Reporting
Semantic errors are reported using `SEMA_ERROR` or `RETURN_SEMA_ERROR` macros [src/compiler/compiler_internal.h:69-75](). The compiler attempts to continue analysis following an error by marking the offending AST node as "poisoned" (`expr_poison` or `decl_poison`), which suppresses downstream cascading errors.

Sources: [src/compiler/compiler_internal.h:69-75](), [src/compiler/sema_expr.c:8-25](), [src/compiler/sema_decls.c:127-141]()

---

# Page: LLVM Code Generation

# LLVM Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/c_codegen.c](src/compiler/c_codegen.c)
- [src/compiler/codegen_general.c](src/compiler/codegen_general.c)
- [src/compiler/codegen_internal.h](src/compiler/codegen_internal.h)
- [src/compiler/llvm_codegen.c](src/compiler/llvm_codegen.c)
- [src/compiler/llvm_codegen_builtins.c](src/compiler/llvm_codegen_builtins.c)
- [src/compiler/llvm_codegen_function.c](src/compiler/llvm_codegen_function.c)
- [src/compiler/llvm_codegen_internal.h](src/compiler/llvm_codegen_internal.h)
- [src/compiler/llvm_codegen_module.c](src/compiler/llvm_codegen_module.c)
- [src/compiler/llvm_codegen_stmt.c](src/compiler/llvm_codegen_stmt.c)
- [src/compiler/llvm_codegen_storeload.c](src/compiler/llvm_codegen_storeload.c)
- [src/compiler/sema_builtins.c](src/compiler/sema_builtins.c)
- [src/compiler/symtab.c](src/compiler/symtab.c)

</details>



This page describes how the C3 compiler translates the semantically analyzed Abstract Syntax Tree (AST) into LLVM Intermediate Representation (IR). This stage bridges high-level C3 language constructs with lower-level LLVM instructions. For details on the semantic analysis phase preceding code generation, see [Semantic Analysis](2.2).

## Overview of the Code Generation Process

The LLVM code generation process takes the validated and annotated AST from the semantic analysis phase and transforms it into LLVM IR. The primary entry point for module lowering is `llvm_gen_module`, which orchestrates building an LLVM module per C3 module [src/compiler/llvm_codegen.c:16-16]().

```mermaid
flowchart TD
    subgraph Frontend["Compiler Frontend"]
        AST["Abstract Syntax Tree\n(after Semantic Analysis)"]
        Types["Fully Resolved Types"]
    end
    
    subgraph Codegen["LLVM Code Generation Space"] 
        Context["GenContext\n[src/compiler/llvm_codegen.c]"]
        Module["LLVM Module Creation\n[src/compiler/llvm_codegen_module.c]"]
        Declarations["Global Declaration Generation"]
        Functions["llvm_emit_function\n[src/compiler/llvm_codegen_function.c]"]
        Expressions["llvm_emit_expr\n[src/compiler/llvm_codegen_expr.c]"]
        Statements["llvm_emit_compound_stmt\n[src/compiler/llvm_codegen_stmt.c]"]
        TypeEmission["Type Mapping"]
        StoreLoad["Store and Load Operations\n[src/compiler/llvm_codegen_storeload.c]"]
    end
    
    subgraph Backend["LLVM Backend"]
        LLVMIR["LLVM IR"]
        Optimization["LLVM PassBuilder"]
        TargetCode["Target-specific Code Generation"]
    end
    
    AST --> Context
    Types --> TypeEmission
    Context --> Module
    Module --> Declarations
    Module --> Functions
    Functions --> Statements
    Statements --> Expressions
    Expressions --> StoreLoad
    TypeEmission --> Functions
    TypeEmission --> Expressions
    
    Declarations --> LLVMIR
    Functions --> LLVMIR
    LLVMIR --> Optimization
    Optimization --> TargetCode
```

Sources: [src/compiler/llvm_codegen.c:16-16](), [src/compiler/llvm_codegen.c:57-89](), [src/compiler/llvm_codegen_function.c:13-14](), [src/compiler/llvm_codegen_stmt.c:10-30](), [src/compiler/llvm_codegen_module.c:58-80]()

## Core Components

### GenContext

`GenContext` is the central structure holding backend compilation state, encapsulating the LLVM context, module builder, target machine metadata, and current function scope [src/compiler/llvm_codegen_internal.h:82-157]().

```mermaid
classDiagram
    class GenContext {
        +bool shared_context
        +LLVMModuleRef module
        +LLVMBuilderRef global_builder
        +LLVMTargetMachineRef machine
        +LLVMTargetDataRef target_data
        +LLVMContextRef context
        +Module* code_module
        +CurrentFunction cur_func
        +DebugContext debug
    }
    
    class BEValue {
        +BackendValueKind kind
        +AlignSize alignment
        +LoweredType* type
        +LLVMValueRef value
        +LLVMValueRef optional
    }
    
    class CurrentFunction {
        +LLVMValueRef ref
        +const char* name
        +FunctionPrototype* prototype
        +Type* rtype
    }
    
    GenContext -- BEValue : "evaluates into"
    GenContext -- CurrentFunction : "tracks current"
```

Sources: [src/compiler/llvm_codegen_internal.h:29-36](), [src/compiler/llvm_codegen_internal.h:82-157]()

### BEValue

The `BEValue` struct represents values within the backend. Unlike a raw `LLVMValueRef`, it tracks whether a value is a direct rvalue (`BE_VALUE`), an lvalue address (`BE_ADDRESS`), a boolean vector, or an optional-wrapped reference, along with its alignment and lowered type [src/compiler/llvm_codegen_internal.h:20-36]().

Sources: [src/compiler/llvm_codegen_internal.h:20-36]()

## Store and Load Operations

Memory interactions are centralized in `src/compiler/llvm_codegen_storeload.c`. The compiler distinguishes between direct register-sized operations and aggregate memory copy routines:

*   `llvm_store_to_ptr_raw_aligned`: Emits a raw `LLVMBuildStore` instruction with explicit alignment and handles vector width padding or expansion when necessary [src/compiler/llvm_codegen_storeload.c:16-48]().
*   `llvm_store`: Dispatches storage based on `BEValue` categories, handling implicit boolean zero extensions, scalar values, or falling back to `llvm_emit_memcpy` for aggregates [src/compiler/llvm_codegen_storeload.c:71-107]().
*   `llvm_load`: Loads values from pointers, including vector sub-word extractions when vector sizes are not powers of two [src/compiler/llvm_codegen_storeload.c:109-136]().

Sources: [src/compiler/llvm_codegen_storeload.c:16-48](), [src/compiler/llvm_codegen_storeload.c:71-107](), [src/compiler/llvm_codegen_storeload.c:109-136]()

## Expression Code Generation

Expressions are lowered via recursive traversal into `BEValue` structures. 

*   **RValue Conversion**: When an expression result is required as an rvalue, `llvm_load_value` or `llvm_value_rvalue` ensures that address-typed expressions are properly dereferenced [src/compiler/llvm_codegen_storeload.c:144-159]().
*   **Optionals**: Optional types carry error/fault tracking alongside the value. When lowering optionals, code is generated to handle fault checks and state propagation.
*   **Vectors and Shuffles**: SIMD and vector operations make extensive use of LLVM shuffle vectors, element insertions, and swizzling builtins [src/compiler/llvm_codegen_builtins.c:9-74]().

Sources: [src/compiler/llvm_codegen_storeload.c:144-159](), [src/compiler/llvm_codegen_builtins.c:9-74]()

## Statement Code Generation

Statements are emitted via functions such as `llvm_emit_compound_stmt` [src/compiler/llvm_codegen_stmt.c:10-30]() and local variable declarations via `llvm_emit_local_decl` [src/compiler/llvm_codegen_stmt.c:65-196]().

*   **Local Variables**: Local variables create stack allocations (`alloca`) unless optimized into register values (`decl->is_value`), while static locals are routed through the global builder [src/compiler/llvm_codegen_stmt.c:33-61](), [src/compiler/llvm_codegen_stmt.c:65-125]().
*   **Control Flow**: Branching handles basic blocks using helper routines like `llvm_emit_br` and block cleanup (`llvm_emit_check_block_branch`) to prevent orphaned basic blocks [src/compiler/llvm_codegen_function.c:21-64]().

Sources: [src/compiler/llvm_codegen_stmt.c:10-196](), [src/compiler/llvm_codegen_function.c:21-64]()

## Builtin Function Code Generation

Builtin functions are mapped directly to LLVM instructions or intrinsics in `src/compiler/llvm_codegen_builtins.c`. Examples include:
*   Vector operations like `$$reverse` and `$$swizzle` (`LLVMBuildShuffleVector`) [src/compiler/llvm_codegen_builtins.c:9-74]().
*   Atomic operations and compare-and-swap primitives (`LLVMBuildAtomicCmpXchg`, volatile loads/stores, fences) [src/compiler/llvm_codegen_builtins.c:76-173]().

Sources: [src/compiler/llvm_codegen_builtins.c:9-173]()

## Module Emission

The module-level generation lifecycle initializes target layouts, diagnostic handlers, and platform-specific data structures [src/compiler/llvm_codegen_module.c:58-80]():
*   `gencontext_begin_module`: Creates the LLVM module, sets the target triple, defines data layouts, and establishes introspection and fault types (`.introspect`, `.fault`) [src/compiler/llvm_codegen_module.c:58-123]().
*   Constructors and Destructors: Platform-specific constructor/destructor arrays (such as Mach-O vs ELF sections) are emitted via `llvm_emit_constructors_and_destructors` [src/compiler/llvm_codegen.c:175-188]().

Sources: [src/compiler/llvm_codegen.c:175-188](), [src/compiler/llvm_codegen_module.c:58-123]()

## Alternative Backends: C Backend

In addition to LLVM, C3 supports an alternative C code backend (`src/compiler/c_codegen.c`) for bootstrapping or environments lacking LLVM support. The C backend translates types via `c_emit_type_decl` and maps AST nodes into readable C code structures (`__c3_struct_*`, `__c3_slice*`, etc.) [src/compiler/c_codegen.c:50-253]().

Sources: [src/compiler/c_codegen.c:50-253]()

## Summary of Data Flow

| Component | Responsibility | Key File & Function |
| :--- | :--- | :--- |
| **Module Gen** | Sets up LLVM module and target context | `src/compiler/llvm_codegen_module.c` (`gencontext_begin_module`) |
| **Function Gen** | Lowers signatures, parameters, and bodies | `src/compiler/llvm_codegen_function.c` |
| **Expression Gen** | Translates expressions to `BEValue` | `src/compiler/llvm_codegen_expr.c` |
| **Statement Gen** | Lowers control flow, scopes, and assignments | `src/compiler/llvm_codegen_stmt.c` (`llvm_emit_compound_stmt`) |
| **Store/Load** | Handles memory alignment and load/store lowering | `src/compiler/llvm_codegen_storeload.c` (`llvm_store`, `llvm_load`) |
| **C Backend** | Alternative AST-to-C translation | `src/compiler/c_codegen.c` (`c_emit_type_decl`) |

Sources: [src/compiler/llvm_codegen_module.c:58-80](), [src/compiler/llvm_codegen_function.c:13-14](), [src/compiler/llvm_codegen_stmt.c:10-30](), [src/compiler/llvm_codegen_storeload.c:71-136](), [src/compiler/c_codegen.c:50-126]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/bigint.c](src/compiler/bigint.c)
- [src/compiler/llvm_codegen_type.c](src/compiler/llvm_codegen_type.c)
- [src/compiler/types.c](src/compiler/types.c)

</details>



The C3 language implements a static, strong type system that classifies data, handles type-checking, enforces safety rules, and maps high-level types to backend representations. This document details the internal implementation of built-in types, canonical types, type caching, structural equivalence, type promotion rules, and LLVM type mapping.

## Overview

The type system bridges syntactic type annotations in source code to concrete memory representations and LLVM IR types. Semantic analysis uses `TypeInfo` and `Type` structures to ensure type safety, resolve pointers/arrays/structs, and perform type promotions.

```mermaid
flowchart TD
    SourceCode["SourceCode"] --> Parser["parse_global.c"]
    Parser --> AST["compiler_internal.h"]
    AST --> Sema["sema_types.c"]
    Sema --> Canonicalization["types.c"]
    Canonicalization --> TypeCheck["sema_casts.c"]
    TypeCheck --> LLVMCodeGen["llvm_codegen_type.c"]
```

Sources: [src/compiler/types.c:1-60](), [src/compiler/llvm_codegen_type.c:1-50]()

## Type Representation and Built-in Types

### The `Type` Structure
Types are instantiated and managed via the `Type` structure defined in `src/compiler/compiler_internal.h`. Each type has a `type_kind`, a `canonical` pointer for normalization, size, alignment, and backend mapping handles.

```mermaid
classDiagram
    class Type {
        +TypeKind type_kind
        +Type* canonical
        +const char* name
        +TypeSize size
        +AlignSize alignment
        +union data
        +LLVMTypeRef backend_type
    }
    class TypeData {
        +Decl* decl
        +Type* pointer
        +Type* optional
        +Signature* signature
        +TypeArray array
    }
    Type --* TypeData : contains
```

Sources: [src/compiler/types.c:120-134]()

### Built-in Types Initialization
Primitive types such as integers, floats, and special types are pre-allocated in static storage within `src/compiler/types.c` and exposed via global pointers like `type_int`, `type_float`, and `type_bool`. C-int widths are initialized dynamically based on target platform specifications via `type_init_cint()`.

| Category | C3 Types / Pointers | Implementation Source |
| :--- | :--- | :--- |
| **Signed Integers** | `type_ichar`, `type_short`, `type_int`, `type_long`, `type_i128` | [src/compiler/types.c:22-54]() |
| **Unsigned Integers**| `type_char`, `type_ushort`, `type_uint`, `type_ulong`, `type_u128` | [src/compiler/types.c:22-54]() |
| **Floating Point** | `type_float16`, `type_bfloat`, `type_float`, `type_double`, `type_f128` | [src/compiler/types.c:22-54]() |
| **Special Types** | `type_bool`, `type_void`, `type_voidptr`, `type_any`, `type_typeid`, `type_fault` | [src/compiler/types.c:22-54]() |

Sources: [src/compiler/types.c:22-57](), [src/compiler/types.c:72-104]()

## Canonical Types and Structural Equivalence

### Canonicalization
To normalize type aliases and distinct types for comparison, every `Type` points to a `canonical` representation. 
- Type aliases and typedefs resolve their canonical pointers to underlying base types when structural equality is evaluated.
- Helper functions like `type_quoted_error_string` inspect the canonical pointer when formatting error messages or diagnostics.

```mermaid
flowchart LR
    subgraph "CanonicalizationMapping"
    AliasType["TypeAlias"] -- "canonical" --> CanonicalBase["CanonicalBaseType"]
    DistinctType["TypedefDecl"] -- "canonical" --> DistinctSelf["DistinctTypeSelf"]
    end
```

Sources: [src/compiler/types.c:117-152]()

### Structural Equivalence
Structural equivalence checks whether two types have identical structure. For compound types (such as arrays, pointers, slices, and function signatures), the compiler recursively traverses their base or component types via `type_append_name_to_scratch` and internal comparison logic.

Sources: [src/compiler/types.c:136-204]()

## Type Promotion and Numeric Conversions

During expression evaluation and arithmetic operations, the compiler applies type promotion rules to unify operand types.
- Integer bit-widths smaller than `i32` are promoted according to C-compatible integer promotion rules.
- 128-bit integer operations utilize the `Int128` structure defined for constant folding and exact arithmetic in `src/compiler/bigint.c`, supporting operations like `i128_add`, `i128_sub`, `i128_mult`, and extension handling via `i128_extend`.

Sources: [src/compiler/bigint.c:167-240]()

## LLVM Type Mapping

The code generator translates C3 types into LLVM IR types via `src/compiler/llvm_codegen_type.c`. Target platform details and calling conventions dictate how structs, arrays, and bitstructs are represented in LLVM.

```mermaid
flowchart TD
    C3Type["Type"] --> TypeSwitch{TypeKind}
    TypeSwitch -- "TYPE_STRUCT" --> StructMap["llvm_type_from_decl (LLVMStructCreateNamed)"]
    TypeSwitch -- "TYPE_ARRAY" --> ArrayMap["llvm_type_from_array (LLVMArrayType)"]
    TypeSwitch -- "TYPE_UNION" --> UnionMap["Union Representation Mapping"]
    TypeSwitch -- "TYPE_BITSTRUCT" --> BitstructMap["Container Integer Type"]
    StructMap --> LLVMIR["LLVMTypeRef"]
    ArrayMap --> LLVMIR
    UnionMap --> LLVMIR
    BitstructMap --> LLVMIR
```

Sources: [src/compiler/llvm_codegen_type.c:13-86]()

### Struct and Union Lowering
- **Structs**: Created using `LLVMStructCreateNamed` and populated with member types (`llvm_get_type`), accounting for explicit padding bytes (`llvm_const_padding_type`). Size assertions verify that the LLVM ABI size matches the C3 type size [src/compiler/llvm_codegen_type.c:32-54]().
- **Unions**: Mapped to a named struct whose body contains the representative largest member type and optional padding [src/compiler/llvm_codegen_type.c:55-81]().
- **Bitstructs**: Mapped directly to their backing integer container types [src/compiler/llvm_codegen_type.c:22-23]().
- **Arrays**: Mapped using `LLVMArrayType` based on array length and canonical base type [src/compiler/llvm_codegen_type.c:89-97]().

Sources: [src/compiler/llvm_codegen_type.c:13-97]()

### ABI Argument Coercion and Expansion
Function prototypes and argument passing rules (`ABIArgInfo`) are handled during LLVM prototype updates in `llvm_update_prototype_abi`. Parameters are expanded or coerced according to target ABI specifications:
- `ABI_ARG_DIRECT`: Passed directly as an LLVM type [src/compiler/llvm_codegen_type.c:171-173]().
- `ABI_ARG_INDIRECT`: Passed via a pointer [src/compiler/llvm_codegen_type.c:160-162]().
- `ABI_ARG_EXPAND`: Struct fields or array elements are expanded into individual parameter slots via `param_expand` [src/compiler/llvm_codegen_type.c:100-150]().
- `ABI_ARG_DIRECT_COERCE_INT`: Coerced to an integer matching the exact bit-width of the type size [src/compiler/llvm_codegen_type.c:184-189]().

Sources: [src/compiler/llvm_codegen_type.c:100-203]()

## Type System Metadata and Diagnostics

Type names, error strings, and paths are generated dynamically for diagnostics. Functions like `type_append_name_to_scratch` append human-readable representations to scratch buffers, correctly formatting pointers (`*`), slices (`[]`), arrays (`[N]`), optionals (`?`), and function signatures.

Sources: [src/compiler/types.c:135-225]()

---

# Page: C ABI Compatibility

# C ABI Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/abi/c_abi.c](src/compiler/abi/c_abi.c)
- [src/compiler/abi/c_abi_aarch64.c](src/compiler/abi/c_abi_aarch64.c)
- [src/compiler/abi/c_abi_riscv.c](src/compiler/abi/c_abi_riscv.c)
- [src/compiler/abi/c_abi_wasm.c](src/compiler/abi/c_abi_wasm.c)
- [src/compiler/abi/c_abi_win64.c](src/compiler/abi/c_abi_win64.c)
- [src/compiler/abi/c_abi_x64.c](src/compiler/abi/c_abi_x64.c)
- [src/compiler/abi/c_abi_x86.c](src/compiler/abi/c_abi_x86.c)
- [src/compiler/asm/x86.h](src/compiler/asm/x86.h)
- [src/compiler/asm_target.c](src/compiler/asm_target.c)
- [src/compiler/codegen_asm.c](src/compiler/codegen_asm.c)
- [src/compiler/sema_asm.c](src/compiler/sema_asm.c)
- [test/test_suite/asm/asm_cr_regs_x64.c3t](test/test_suite/asm/asm_cr_regs_x64.c3t)
- [test/test_suite/asm/asm_defer.c3t](test/test_suite/asm/asm_defer.c3t)
- [test/test_suite/asm/asm_regression.c3t](test/test_suite/asm/asm_regression.c3t)
- [test/test_suite/asm/naked.c3t](test/test_suite/asm/naked.c3t)
- [test/test_suite/asm/naked_call_with_instructions.c3t](test/test_suite/asm/naked_call_with_instructions.c3t)
- [test/test_suite/asm/sideeffect.c3t](test/test_suite/asm/sideeffect.c3t)
- [test/test_suite/asm/syscall.c3t](test/test_suite/asm/syscall.c3t)
- [test/test_suite/lambda/lambda_attributes.c3t](test/test_suite/lambda/lambda_attributes.c3t)
- [test/test_suite/lambda/lambda_global_matches.c3t](test/test_suite/lambda/lambda_global_matches.c3t)

</details>



This document explains how the C3 compiler ensures compatibility with the C Application Binary Interface (ABI) across different platforms and architectures. C ABI compatibility enables seamless interoperation between C3 code and existing C libraries, allows C3 functions to be called from C code, and ensures consistent behavior when interfacing with the underlying operating system.

## Overview of C ABI Compatibility

The C Application Binary Interface (ABI) defines how functions are called, how parameters are passed, how values are returned, and how data is structured in memory at the binary level. C3's C ABI compatibility ensures that C3 code can call C functions and be called by C programs without requiring additional marshaling or conversion code.

The C3 compiler implements platform-specific ABI handling to match the requirements of different operating systems and CPU architectures:

**C ABI Classification Flow**

```mermaid
flowchart TD
    C3Code["C3 Source Code"] --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Sema["Semantic Analysis"]
    
    Sema --> ABIHandling["ABI Handling"]
    
    subgraph "C ABI Compatibility Layer"
        ABIHandling --> TypeClassification["Type Classification"]
        TypeClassification --> ArgClassify["Argument Classification (ABIArgInfo)"]
        TypeClassification --> ReturnClassify["Return Value Classification"]
        
        ArgClassify --> ABIArgInfo["ABIArgInfo Kind (DIRECT, INDIRECT, etc.)"]
        ReturnClassify --> ABIArgInfo
        
        ABIArgInfo --> PlatformABI["Platform-specific ABI Implementations"]
        
        PlatformABI --> Win64["c_abi_func_create_win64"]
        PlatformABI --> X86["c_abi_func_create_x86"]
        PlatformABI --> X64["c_abi_func_create_x64"]
        PlatformABI --> AArch64["c_abi_func_create_aarch64"]
        PlatformABI --> RISCV["c_abi_func_create_riscv"]
        PlatformABI --> WASM["c_abi_func_create_wasm"]
    end
    
    ABIHandling --> CodeGen["LLVM Code Generation"]
```

Sources: [src/compiler/abi/c_abi.c:8-15](), [src/compiler/abi/c_abi_x64.c:38-54](), [src/compiler/abi/c_abi_aarch64.c:78-150](), [src/compiler/abi/c_abi_riscv.c:130-167]()

## ABI Implementation Architecture

The C3 compiler's ABI implementation consists of several key components that work together to ensure C ABI compatibility.

### ABIArgInfo

The `ABIArgInfo` structure represents how function arguments and return values should be handled according to platform-specific ABI rules. The compiler provides various functions to create different types of `ABIArgInfo` based on the `ABIKind` enum:

- **ABI_ARG_DIRECT**: Arguments passed directly in registers or on the stack [src/compiler/abi/c_abi.c:180-183]().
- **ABI_ARG_INDIRECT**: Arguments passed by reference (often using `byval` attribute in LLVM) [src/compiler/abi/c_abi.c:87-91]().
- **ABI_ARG_EXPAND**: Arguments expanded into multiple simpler arguments (e.g., struct members) [src/compiler/abi/c_abi.c:186-189]().
- **ABI_ARG_DIRECT_COERCE**: Arguments coerced to a different type (e.g., passing a small struct as an integer) [src/compiler/abi/c_abi.c:214-219]().
- **ABI_ARG_IGNORE**: Arguments not passed to the called function (e.g., zero-sized types) [src/compiler/abi/c_abi.c:17-21]().

**ABI Logic Code Entities**

```mermaid
classDiagram
    class ABIArgInfo {
        +ABIKind kind
        +Type* original_type
        +ArgAttributes attributes
        +union data
    }
    
    class FunctionPrototype {
        +Type* return_type
        +ABIArgInfo* ret_abi_info
        +ABIArgInfo** abi_args
        +CallABI call_abi
    }
    
    class ABIKind {
        <<enumeration>>
        ABI_ARG_IGNORE
        ABI_ARG_DIRECT
        ABI_ARG_INDIRECT
        ABI_ARG_EXPAND
        ABI_ARG_DIRECT_COERCE
        ABI_ARG_DIRECT_PAIR
    }
    
    FunctionPrototype "1" --> "*" ABIArgInfo : abi_args
    ABIArgInfo --> ABIKind : kind
```

Sources: [src/compiler/abi/c_abi.c:8-15](), [src/compiler/abi/c_abi.c:74-91]()

### Platform-Specific ABI Implementations

The compiler includes specialized ABI implementations for different platforms and architectures, located in `src/compiler/abi/`:

1. **Windows x64**: Implements the Microsoft x64 calling convention [src/compiler/abi/c_abi_win64.c:1-50]() (via helper integration).
2. **x86**: `x86_classify_return()` - Implements the 32-bit x86 calling convention, including classification of return types based on size and structure [src/compiler/abi/c_abi_x86.c:159-216]().
3. **x64 (SysV)**: `x64_classify_argument_type()` and `x64_indirect_result()` - Implement the System V AMD64 ABI, using classification rules for registers (SSE vs Integer) [src/compiler/abi/c_abi_x64.c:38-114]().
4. **AArch64**: `aarch64_classify_argument_type()` and `aarch64_classify_return_type()` - Implement the ARM 64-bit ABI, handling Homogeneous Floating-point Aggregates (HFAs) and illegal vector coercion [src/compiler/abi/c_abi_aarch64.c:78-213]().
5. **RISC-V**: `riscv_classify_argument_type()` - Implements the RISC-V calling convention, handling floating-point calling convention (FPCC) structs [src/compiler/abi/c_abi_riscv.c:130-167]().
6. **WebAssembly**: Implements the WASM ABI coercion rules [src/compiler/abi/c_abi_wasm.c:1-50]().

Sources: [src/compiler/abi/c_abi_x64.c:38-114](), [src/compiler/abi/c_abi_x86.c:159-216](), [src/compiler/abi/c_abi_aarch64.c:78-213](), [src/compiler/abi/c_abi_riscv.c:130-167]()

## Type Mapping and Classification

### Aggregate Handling

A critical part of ABI compatibility is how structs and unions are passed. The compiler uses specific logic to determine if a type should be split or passed by reference.

- **Homogeneous Aggregates**: Structs containing only elements of the same base type (e.g., `struct { float a; float b; }`). These are detected via `type_is_homogeneous_aggregate()` and often passed in multiple registers [src/compiler/abi/c_abi_aarch64.c:106-116]().
- **Single Element Structs**: Structs with only one non-empty field are often treated as the field itself. The function `type_abi_find_single_struct_element()` is used to identify these candidates [src/compiler/abi/c_abi_x86.c:186-197]().

### Coercion and Extension

For types smaller than the register size, the ABI often requires explicit extension or coercion:
- **Integer Extension**: Small integers are extended to the platform's register width (e.g., `i32` to `i64` on RISC-V 64) [src/compiler/abi/c_abi_riscv.c:193-203]().
- **Vector Coercion**: Illegal SIMD vectors (those not natively supported by the hardware) are coerced into standard integer or vector types [src/compiler/abi/c_abi_aarch64.c:27-76]().

Sources: [src/compiler/abi/c_abi_aarch64.c:27-116](), [src/compiler/abi/c_abi_x86.c:186-209](), [src/compiler/abi/c_abi_riscv.c:193-203]()

## Inline Assembly and Calling Conventions

C3 supports inline assembly, which requires precise knowledge of the target's registers and clobbering rules to maintain ABI integrity.

### Register and Instruction Mapping

The compiler maintains a database of architecture-specific registers and instructions in `src/compiler/asm_target.c`. This is used to validate assembly blocks and ensure they respect the calling convention. Functions like `reg_register` [src/compiler/asm_target.c:198-216]() and `reg_instr` [src/compiler/asm_target.c:185-196]() are used to populate these tables during target initialization (e.g., `init_asm_aarch64` [src/compiler/asm_target.c:251-253]()).

**Assembly System Entities**

```mermaid
flowchart LR
    SemaAsm["sema_asm.c"] -- "Uses" --> PlatformTarget["PlatformTarget"]
    PlatformTarget -- "Populated by" --> InitAsmAArch64["init_asm_aarch64 (asm_target.c)"]
    PlatformTarget -- "Populated by" --> RegInstr["reg_instr (asm_target.c)"]
    PlatformTarget -- "Populated by" --> RegRegister["reg_register (asm_target.c)"]
    
    PlatformTarget -- "Contains Registers" --> AsmRegisterArray["AsmRegister[]"]
    PlatformTarget -- "Contains Instructions" --> AsmInstructionArray["AsmInstruction[]"]

    AsmRegisterArray -- "Defined in" --> X86Regs["x86.h"]
    
    SemaAsm -- "Validates arguments using" --> AsmArgType["AsmArgType"]
    AsmArgType -- "Decoded by" --> DecodeArgType["decode_arg_type (asm_target.c)"]
```

Sources: [src/compiler/asm_target.c:94-110](), [src/compiler/asm_target.c:185-216](), [src/compiler/sema_asm.c:64-77]()

### Clobbers and Naked Functions

- **Clobbers**: Inline assembly blocks can specify clobbered registers, which the compiler tracks via the `Clobbers` mask. Instructions that modify flags or specific registers automatically add to the block's clobber list [src/compiler/sema_asm.c:9-21](). The `NO_CLOBBER` constant [src/compiler/asm_target.c:11-12]() represents an empty clobber mask.
- **Naked Functions**: Functions marked `@naked` do not have standard prologues or epilogues. The semantic analyzer enforces that parameters in these functions cannot be directly referenced, as they are not mapped to standard stack/register locations by the compiler [src/compiler/sema_asm.c:57-62]().

Sources: [src/compiler/asm_target.c:11-12](), [src/compiler/sema_asm.c:9-21](), [src/compiler/sema_asm.c:57-62]()

### Assembly Code Generation

The compiler generates target-specific assembly strings in `src/compiler/codegen_asm.c`.

- **x86 AT&T**: `codegen_create_x86att_arg` handles operand reordering and register prefixing [src/compiler/codegen_asm.c:17-88]().
- **AArch64**: `codegen_create_aarch64_arg` handles standard ARM syntax where the destination is typically structured appropriately [src/compiler/codegen_asm.c:90-158]().
- **RISC-V**: `codegen_create_riscv_arg` manages RISC-V specific operand formatting and immediate extension [src/compiler/codegen_asm.c:160-209]().

Sources: [src/compiler/codegen_asm.c:17-88](), [src/compiler/codegen_asm.c:90-158](), [src/compiler/codegen_asm.c:160-209]()

## Conclusion

C ABI compatibility in C3 is achieved through a multi-layered approach: platform-specific classification of types into `ABIArgInfo`, specialized lowering of aggregates, and architecture-aware inline assembly. This architecture ensures that C3 remains a first-class citizen in the C ecosystem, capable of high-performance interoperability on all major hardware targets.

Sources: [src/compiler/abi/c_abi.c:8-15](), [src/compiler/abi/c_abi_x64.c:38-54]()

---

# Page: Compiler Driver, Build Targets and Linking

# Compiler Driver, Build Targets and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/build/build.h](src/build/build.h)
- [src/build/build_internal.h](src/build/build_internal.h)
- [src/build/build_options.c](src/build/build_options.c)
- [src/build/builder.c](src/build/builder.c)
- [src/build/common_build.c](src/build/common_build.c)
- [src/build/libraries.c](src/build/libraries.c)
- [src/build/project.c](src/build/project.c)
- [src/build/project.h](src/build/project.h)
- [src/build/project_creation.c](src/build/project_creation.c)
- [src/build/project_manipulation.c](src/build/project_manipulation.c)
- [src/compiler/compiler.c](src/compiler/compiler.c)
- [src/compiler/compiler.h](src/compiler/compiler.h)
- [src/compiler/headers.c](src/compiler/headers.c)
- [src/compiler/json_output.c](src/compiler/json_output.c)
- [src/compiler/linker.c](src/compiler/linker.c)
- [src/compiler/target.c](src/compiler/target.c)
- [src/compiler/target.h](src/compiler/target.h)
- [src/main.c](src/main.c)

</details>



## Purpose and Scope
This document details the architecture and implementation of the C3 compiler driver (`c3c`), which manages the end-to-end compilation lifecycle. This includes command-line argument parsing, project configuration handling (`project.json`), `.c3l` library resolution and manifest parsing, target/platform configuration, linker invocation across multiple operating systems, project scaffolding, and specialized output modes (such as JSON AST emission and header generation).

---

## 1. CLI Option Parsing and Command Dispatch

The compiler driver entry point resides in `src/main.c`, where `main_real` initializes memory subsystems, parses command-line arguments into a `BuildOptions` structure via `parse_arguments()`, and sets up the global `CompilerState` via `compiler_init()` [src/main.c:85-92].

```mermaid
graph TD
    A["main"] --> B["main_real"]
    B --> C["memory_init"]
    B --> D["parse_arguments"]
    D --> E["BuildOptions"]
    B --> F["compiler_init"]
    F --> G["CompilerState"]
    B --> H{"build_options.command"}
    H -->|"COMMAND_COMPILE"| I["compile_target"]
    H -->|"COMMAND_INIT"| J["create_project"]
    H -->|"COMMAND_BUILD"| K["compile_file_list"]
    H -->|"COMMAND_PRINT_SYNTAX"| L["print_syntax"]

    subgraph "Code Entities"
    B["main_real src/main.c"]
    D["parse_arguments src/build/build_options.c"]
    F["compiler_init src/compiler/compiler.c"]
    I["compile_target src/compiler/compiler.c"]
    end
```

### Command Routing and Options
The CLI supports various high-level commands defined by `CompilerCommand` (`COMMAND_COMPILE`, `COMMAND_BUILD`, `COMMAND_INIT`, `COMMAND_RUN`, etc.) [src/build/build.h:22-47]. Options such as optimization levels (`-O0` through `-Oz`), feature flags (`-D`, `-U`), include paths, and target selection are processed in `src/build/build_options.c` [src/build/build_options.c:50-110].

Sources: `src/main.c:43-164`, `src/build/build_options.c:50-110`, `src/build/build.h:22-47`

---

## 2. Project Configuration (`project.json`) and Creation

Projects are managed via `project.json` manifest files located in the project root. The parser extracts metadata, compiler flags, and target configurations.

### Project Schema and Default Keys
The project configuration recognizes a large set of keys defining project behavior, outputs, optimization settings, and target overrides (`project_default_keys`) [src/build/project.c:9-92].

```c
// Example schema layout handled by src/build/project.c
```

When initializing a new project via `c3c init <name>` or `c3c init-lib <name>`, project templates (`JSON_EXE`, `JSON_STATIC`, `JSON_DYNAMIC`) are instantiated to generate the initial directory tree and configuration [src/build/project_creation.c:7-138].

```mermaid
graph TD
    A["CLI: init/init-lib"] --> B["create_project src/build/project_creation.c"]
    B --> C["JSON_EXE / JSON_STATIC / JSON_DYNAMIC"]
    B --> D["MAIN_TEMPLATE / LIB_TEMPLATE"]
    B --> E["GITIGNORE_TEMPLATE"]
    
    subgraph "Code Entities"
    B["create_project src/build/project_creation.c"]
    C["JSON_EXE src/build/project_creation.c"]
    end
```

Sources: `src/build/project.c:9-92`, `src/build/project_creation.c:7-138`

---

## 3. Library Resolution and `.c3l` Manifests

C3 libraries distributed as `.c3l` packages contain a `manifest.json` file that describes target-specific build requirements, source directories, and external linked libraries.

### Manifest Parsing
The function `add_library()` parses the `manifest.json` file, checking default keys (`manifest_default_keys`) and target-specific properties (`manifest_target_keys`) [src/build/libraries.c:6-129].

| Manifest Property | Type | Description |
| :--- | :--- | :--- |
| `provides` | String | Name of the C3 library module [src/build/libraries.c:16]. |
| `sources` | String Array | Paths to library sources/interfaces [src/build/libraries.c:7]. |
| `linked-libraries` | String Array | External libraries required by targets [src/build/libraries.c:36]. |
| `link-args` | String Array | Additional linker arguments [src/build/libraries.c:37]. |
| `wincrt` | String | Windows CRT linking specification [src/build/libraries.c:19]. |

Libraries are filtered against the project's dependency list, and missing dependencies trigger errors pointing users to use `--libdir` search paths [src/build/libraries.c:96-139].

Sources: `src/build/libraries.c:1-142`

---

## 4. Build Targets and Platform Configuration

The compiler maps target architecture and operating system specifications to an internal enumeration (`ArchOsTarget`), which dictates pointer widths, register sizes, and calling conventions.

### Host Target Detection
During startup, `builder.c` inspects preprocessor definitions (`__x86_64__`, `_WIN32`, `__aarch64__`, etc.) to establish a sensible `default_target` when none is explicitly provided [src/build/builder.c:9-105].

### Optimization Settings
Optimization flags (`-O0` through `-Oz`) modify the `BuildTarget` properties via `update_build_target_with_opt_level()`, configuring loop unrolling, vectorization, function merging, and safety checks [src/build/builder.c:176-216].

```mermaid
graph TD
    A["Optimization Flag -O0..-Oz"] --> B["update_build_target_with_opt_level src/build/builder.c"]
    B --> C["OptimizationLevel"]
    B --> D["SafetyLevel"]
    B --> E["AutoVectorization"]
    B --> F["UnrollLoops"]

    subgraph "Code Entities"
    B["update_build_target_with_opt_level src/build/builder.c"]
    end
```

Sources: `src/build/builder.c:9-216`, `src/compiler/target.c:1-188`

---

## 5. Linker Invocation and Cross-Platform Linking

Once code generation produces object files (`.o` or `.obj`), the compiler driver invokes a linker (either the builtin linker, system `cc`, or a custom executable).

### Windows Linker Setup
For Windows targets, `linker_setup_windows()` configures subsystem flags (`/SUBSYSTEM`), machine architecture (`/MACHINE`), debug info (`/DEBUG`), and SDK library paths (`/LIBPATH`) [src/compiler/linker.c:79-204]. If the Windows SDK is missing, the driver can automatically trigger SDK fetching (`fetch_winsdk`) [src/compiler/linker.c:132-144].

```mermaid
graph TD
    A["Linking Phase"] --> B["linker_setup_windows src/compiler/linker.c"]
    B --> C["win_subsystem_name"]
    B --> D["windows_get_sdk / fetch_winsdk"]
    B --> E["Assemble Linker Arguments"]
    E --> F["System/Builtin Linker Invocation"]

    subgraph "Code Entities"
    B["linker_setup_windows src/compiler/linker.c"]
    D["windows_get_sdk src/compiler/linker.c"]
    end
```

Sources: `src/compiler/linker.c:1-204`

---

## 6. Specialized Output Modes

In addition to producing executables and libraries, the compiler driver supports auxiliary output modes invoked via command-line switches:

*   **Lex-only (`-E`)**: Outputs raw token streams for input source files [src/compiler/compiler.c:121-142].
*   **AST JSON Output (`-P`)**: Traverses compilation units and modules to emit a structured JSON representation of the Abstract Syntax Tree and symbol definitions [src/compiler/json_output.c:3-113].
*   **Documentation Generation (`docgen`)**: Scans source paths and doc comments to generate project documentation [src/main.c:117-126].

Sources: `src/compiler/compiler.c:121-142`, `src/compiler/json_output.c:3-113`, `src/main.c:117-126`

---

# Page: Diagnostics and Compiler Utilities

# Diagnostics and Compiler Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/miniz/miniz.c](dependencies/miniz/miniz.c)
- [dependencies/miniz/miniz.h](dependencies/miniz/miniz.h)
- [dependencies/miniz/zlib_compat.c](dependencies/miniz/zlib_compat.c)
- [src/compiler/diagnostics.c](src/compiler/diagnostics.c)
- [src/compiler/windows_support.c](src/compiler/windows_support.c)
- [src/utils/common.h](src/utils/common.h)
- [src/utils/fetch_sdk/windows_sdk.c](src/utils/fetch_sdk/windows_sdk.c)
- [src/utils/find_msvc.c](src/utils/find_msvc.c)
- [src/utils/malloc.c](src/utils/malloc.c)
- [src/utils/taskqueue.c](src/utils/taskqueue.c)
- [src/utils/unzipper.c](src/utils/unzipper.c)
- [src/utils/vmem.c](src/utils/vmem.c)
- [src/utils/whereami.c](src/utils/whereami.c)
- [src/utils/whereami.h](src/utils/whereami.h)

</details>



This page covers the error and warning reporting subsystem implemented in `src/compiler/diagnostics.c`, along with the foundational support layer in `src/utils/`. This utility layer provides arena allocators, virtual memory management, string/scratch buffers, executable path resolution, multi-threaded task queues, Windows MSVC/SDK discovery, and archive unzipping.

---

## 1. Diagnostics Engine (`src/compiler/diagnostics.c`)

The diagnostics engine handles formatting and outputting compiler errors, warnings, and notes to `stderr`. It supports standard terminal output with visual source-code elision, caret highlighting, language server protocol (`LSP`) output modes, and structured test output modes.

The core dispatch function is `print_error_type_at`, which inspects the active compiler configuration flags (`compiler.build.lsp_output`, `compiler.build.test_output`, `compiler.build.benchmark_output`) to determine the target output format (`[src/compiler/diagnostics.c:97-145]()`).

```mermaid
graph TD
    A["print_error_type_at"] --> B{"compiler.build.lsp_output?"}
    B -- Yes --> C["Format LSPERR message string"]
    B -- No --> D{"test_output or benchmark_output?"}
    D -- Yes --> E["Format structured Error/Warning pipe-delimited string"]
    D -- No --> F["Render terminal view with line numbers and caret highlight"]

    subgraph "Terminal Renderer"
    F --> G["utf8_seq_len / width_of"]
    G --> H["render_line"]
    H --> I["Caret and tilde underline generation"]
    end

    Sources: [src/compiler/diagnostics.c:97-265]()
```

### Key Functions and Data Handling
- **`eprint_escaped_string`**: Sanitizes paths and error messages by escaping control characters (`\t`, `\n`, `\"`, `\\`) for machine-readable protocols (`[src/compiler/diagnostics.c:16-46]`).
- **`utf8_seq_len` and `width_of`**: Computes display column widths for UTF-8 multibyte characters and tabs to correctly align caret indicators beneath source code (`[src/compiler/diagnostics.c:48-69]`).
- **Source Elision and Padding**: If source lines exceed `MAX_WIDTH` (120 columns), the engine shifts the rendered view around the error location, appending ellipses (`...`) and aligning the `^` and `~` range indicators (`[src/compiler/diagnostics.c:147-265]`).

Sources: `[src/compiler/diagnostics.c:5-265]()`

---

## 2. Arena Allocators and Virtual Memory (`src/utils/vmem.c`, `src/utils/malloc.c`)

The C3 compiler relies heavily on custom arena allocators and a virtual memory wrapper (`Vmem`) to manage memory efficiently during AST construction and semantic analysis, avoiding frequent system `malloc`/`free` overhead.

```mermaid
graph TD
    A["memory_init"] --> B["vmem_init arena"]
    A --> C["vmem_init char_arena"]
    
    D["calloc_arena"] --> E["Align size to multiple of 16"]
    E --> F["vmem_alloc"]
    
    F --> G["mmap_allocate"]
    G --> H{"Windows Platform?"}
    H -- Yes --> I["VirtualAlloc MEM_COMMIT pages"]
    H -- No --> J["mmap MAP_ANON backing"]

    Sources: [src/utils/vmem.c:20-115](), [src/utils/malloc.c:19-54]()
```

### Core Memory Utilities
- **`Vmem` Structure and Virtual Memory (`src/utils/vmem.c`)**: Manages raw virtual memory reservation (`MEM_RESERVE` on Windows, `MAP_ANON` on POSIX). Dynamically commits physical pages on demand (`[src/utils/vmem.c:20-98]()`).
- **`memory_init` (`src/utils/malloc.c`)**: Initializes the main AST/compiler node arena (`arena`) and string arena (`char_arena`) with configurable size limits (`[src/utils/malloc.c:19-28]()`).
- **`calloc_arena` (`src/utils/malloc.c`)**: Implements a 16-byte aligned bump allocator over the main compiler arena (`[src/utils/malloc.c:46-54]()`).

Sources: `[src/utils/common.h:1-174]()`, `[src/utils/vmem.c:1-128]()`, `[src/utils/malloc.c:1-101]()`

---

## 3. String and Scratch Buffers (`src/utils/common.h`)

The codebase implements reusable static scratch buffers (`scratch_buffer_*`) to build temporary strings (such as paths, compiler command lines, and formatting diagnostics) without incurring heap allocation churn. 

- **Macro Constants**: Defines system limits such as `MAX_ARRAY_SIZE`, `MAX_STRUCT_SIZE`, and platform conditional detection (`PLATFORM_WINDOWS`, `PLATFORM_POSIX`, `IS_CLANG`, `IS_GCC`) (`[src/utils/common.h:17-52]()`).
- **Error Handling Macros**: Provides standardized error exits, including `FATAL_ERROR`, `TODO`, and `ASSERT`, which embed function names and file line numbers (`[src/utils/common.h:132-168]()`).

Sources: `[src/utils/common.h:1-174]()`

---

## 4. Platform Location and File Utilities (`src/utils/whereami.c`)

To locate relative resource folders (such as standard library headers, target profiles, and MSVC SDK stubs), the compiler needs to discover its own absolute executable path at runtime. `src/utils/whereami.c` provides cross-platform path resolution.

```mermaid
graph TD
    A["find_executable_path"] --> B["get_executable_path_raw"]
    B --> C{"Platform?"}
    C -- Windows --> D["GetModuleFileNameW & _wfullpath"]
    C -- Linux --> E["realpath /proc/self/exe"]
    C -- macOS --> F["_NSGetExecutablePath & realpath"]
    C -- FreeBSD/NetBSD --> D2["sysctl KERN_PROC_PATHNAME"]
    
    D --> G["Normalize backslashes to forward slashes"]
    E --> G
    F --> G
    D2 --> G
    G --> H["Strip executable filename to return parent directory"]

    Sources: [src/utils/whereami.c:13-237]()
```

### Key Implementation Details
- **`get_executable_path_raw`**: Abstracts OS-specific mechanisms for querying the running executable path (`GetModuleFileNameW` on Windows, `/proc/self/exe` on Linux, `_NSGetExecutablePath` on macOS, and `sysctl` on BSD) (`[src/utils/whereami.c:17-141]()`).
- **`find_executable_path`**: Caches the resolved path, converts Windows backslashes to forward slashes, and strips the binary file name to return the containing directory (`[src/utils/whereami.c:212-237]()`).

Sources: `[src/utils/whereami.c:1-237]()`

---

## 5. Concurrency and Task Queue (`src/utils/taskqueue.c`)

The compiler parallelizes file compilation and dependency analysis using a task queue (`taskqueue_run`), supporting POSIX threads (`pthread`) and Windows threads (`_beginthreadex`).

```mermaid
graph TD
    A["taskqueue_run(threads, task_list)"] --> B{"threads == 1?"}
    B -- Yes --> C["Execute tasks sequentially on calling thread"]
    B -- No --> D["Create worker thread pool (threads - 1)"]
    
    D --> E["Initialize Mutex / CriticalSection"]
    E --> F["Spawn workers running taskqueue_thread"]
    
    F --> G["Calling thread enters taskqueue_drain"]
    G --> H["Pop task under lock and execute"]
    
    H --> I["Wait for all worker threads via pthread_join / WaitForMultipleObjects"]
    I --> J["Destroy synchronization primitives"]

    Sources: [src/utils/taskqueue.c:43-137]()
```

### Key Functions
- **`taskqueue_run`**: Determines worker count (`threads - 1`), allocating a stack size of 8 MB for POSIX worker threads (`[src/utils/taskqueue.c:43-78]()`).
- **`taskqueue_drain`**: Safely pops work items from the shared `Task **queue` vector under a mutex lock until exhausted (`[src/utils/taskqueue.c:18-34]()`, `[src/utils/taskqueue.c:91-107]()`).

Sources: `[src/utils/taskqueue.c:1-149]()`

---

## 6. MSVC and Windows SDK Discovery (`src/utils/find_msvc.c`, `src/compiler/windows_support.c`)

When cross-compiling or targeting Windows on non-Windows hosts (or native Windows without an active environment prompt), `c3c` discovers Visual Studio installations, MSVC library paths, and Windows SDK include/lib directories.

```mermaid
graph TD
    A["windows_get_sdk"] --> B{"Platform Windows?"}
    B -- Yes --> C["get_windows_paths(target)"]
    C --> D["find_windows_kit_root (Registry KitsRoot10)"]
    C --> E["find_visual_studio (vswhere.exe query)"]
    D --> F["Locate best Include/Lib version subdirectory"]
    E --> G["Construct VS library and cl.exe paths"]
    
    B -- No --> H["windows_cross_compile_library"]
    H --> I["Check find_rel_exe_dir / C3_MSVC_SDK / XDG_CACHE_HOME"]

    Sources: [src/utils/find_msvc.c:15-78](), [src/compiler/windows_support.c:22-96]()
```

### Key Functions
- **`get_windows_paths` (`src/utils/find_msvc.c`)**: Queries the Windows registry (`SOFTWARE\\Microsoft\\Windows Kits\\Installed Roots`) for the Windows SDK root and executes `vswhere.exe` to find the latest MSVC toolchain path (`[src/utils/find_msvc.c:15-113]()`).
- **`find_best_version` (`src/utils/find_msvc.c`)**: Scans SDK `Include` or `Lib` subdirectories, parsing dotted version strings (e.g., `10.0.19041.0`) to select the highest version available (`[src/utils/find_msvc.c:146-194]()`).
- **`windows_cross_compile_library` (`src/compiler/windows_support.c`)**: Resolves fallback MSVC/SDK directories from environment variables (`C3_MSVC_SDK`), local application data, or XDG cache directories (`[src/compiler/windows_support.c:53-96]()`).

Sources: `[src/utils/find_msvc.c:1-200]`, `[src/compiler/windows_support.c:1-96]()`

---

## 7. Unzipping Utilities and Miniz Integration (`src/utils/unzipper.c`)

C3 libraries (`.c3l` files) are packaged as ZIP archives. The compiler includes a lightweight unzipping utility built on top of `miniz` (`src/utils/unzipper.c`, `dependencies/miniz/miniz.h`) to read archive structures and extract files without external dependencies.

```mermaid
graph TD
    A["zip_dir_iterator"] --> B["Seek to end of ZIP file"]
    B --> C["Scan backwards for ZipEndRecord signature (0x06054B50)"]
    C --> D["Extract central directory offset and entry count"]
    
    D --> E["zip_dir_iterator_next"]
    E --> F["Read ZipGlobalFileHeader (0x02014B50)"]
    F --> G["Extract file name, compression method, and header offsets"]
    
    G --> H["zip_file_read"]
    H --> I{"Compression Method?"}
    I -- Stored (0) --> J["Direct fread into buffer"]
    I -- Deflate (8) --> K["Initialize miniz inflateInit2 with raw window bits"]
    K --> L["Decompress stream chunks into target buffer"]

    Sources: [src/utils/unzipper.c:70-205]()
```

### Key Structures and Functions
- **`ZipEndRecord` and `ZipGlobalFileHeader` (`src/utils/unzipper.c`)**: Packed structures representing ZIP central directory trailers and file headers (`[src/utils/unzipper.c:29-62]()`).
- **`zip_dir_iterator` (`src/utils/unzipper.c`)**: Locates the end-of-central-directory record to initialize iteration over archived module files (`[src/utils/unzipper.c:70-108]()`).
- **`zip_file_read` (`src/utils/unzipper.c`)**: Supports uncompressed (`0`) and deflated (`8`) files, utilizing `miniz` stream inflation (`inflateInit2`) for compressed entries (`[src/utils/unzipper.c:172-205]()`).

Sources: `[src/utils/unzipper.c:1-358]()`, `dependencies/miniz/miniz.h:1-112()`

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/allocators.c3](lib/std/core/allocators.c3)
- [lib/std/core/ansi.c3](lib/std/core/ansi.c3)
- [lib/std/core/array.c3](lib/std/core/array.c3)
- [lib/std/core/builtin.c3](lib/std/core/builtin.c3)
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
- [test/unit/stdlib/core/allocators.c3](test/unit/stdlib/core/allocators.c3)
- [test/unit/stdlib/core/ansi.c3](test/unit/stdlib/core/ansi.c3)
- [test/unit/stdlib/core/array.c3](test/unit/stdlib/core/array.c3)
- [test/unit/stdlib/core/builtintests.c3](test/unit/stdlib/core/builtintests.c3)
- [test/unit/stdlib/net/url_encoding.c3](test/unit/stdlib/net/url_encoding.c3)

</details>



The C3 Standard Library provides essential functionality for C3 programming, serving as a foundation for application development. It offers core types, memory management, collections, I/O operations, networking, and platform integration capabilities under `lib/std/`. This document provides an overview of the library's structure, core components, and usage patterns.

For information about compiler internals, see [Compiler Internals](#2), and for build system details, see [Build and Testing Infrastructure](#4).

## Organization

The C3 Standard Library is organized into hierarchical modules that provide different functionality categories.

```mermaid
flowchart TD
    StdLib["C3 Standard Library\nstd::*"] --> Core["std::core\nFundamental types and operations"]
    StdLib --> Collections["std::collections\nData structures"]
    StdLib --> IO["std::io\nInput/output operations"]
    StdLib --> Net["std::net\nNetworking utilities"]
    StdLib --> Compression["std::compression\nCompression algorithms"]
    StdLib --> OS["std::os\nOperating system integration"]
    StdLib --> Math["std::math\nMathematical functions"]
    StdLib --> Threads["std::thread\nConcurrency primitives"]
    StdLib --> Libc["libc\nC Standard Library Bindings"]
    
    Core --> CoreMem["std::core::mem\nMemory management"]
    Core --> CoreString["std::core::string\nString types"]
    Core --> CoreBuiltin["std::core::builtin\nBuiltin language features"]
    Core --> CoreTypes["std::core::types\nType introspection"]
    Core --> CoreRuntime["std::core::runtime\nRuntime support & Reflection"]
    Core --> CoreEnv["std::core::env\nEnvironment constants"]
    
    IO --> IOPath["std::io::path\nPath handling"]
    IO --> IOFile["std::io::file\nFile operations"]
    
    CoreMem --> Allocators["std::core::mem::allocators\nAllocator implementations"]
```
Sources: [lib/std/core/builtin.c3:4-5](), [lib/std/core/runtime.c3:4-5](), [lib/std/core/env.c3:4](), [lib/std/core/mem.c3:4](), [lib/std/core/string.c3:1-2](), [lib/std/libc/libc.c3:4]()

## Core Types and Built-ins

### Type Introspection and Conversion
The `std::core::types` and `std::core::builtin` modules provide macros for type checking and safe casting. This includes checking for numerical properties and performing runtime type checks on `any` types using reflection metadata.

| Macro / Function | Purpose | Source |
| :--- | :--- | :--- |
| `anycast(v, $Type)` | Converts `any` to a pointer of `$Type` or returns `TYPE_MISMATCH` | [lib/std/core/builtin.c3:99-103]() |
| `any.to(self, $Type)` | Returns the value inside an `any` as `$Type` (safe check) | [lib/std/core/builtin.c3:111-115]() |
| `any.as(self, $Type)` | Force casts `any` to `$Type` (requires type match) | [lib/std/core/builtin.c3:123-126]() |
| `bitsizeof($Type)` | Returns the size of a type in bits | [lib/std/core/builtin.c3:64]() |
| `enum_by_name($Type, name)`| Look up an enum value by its string name | [test/unit/stdlib/core/builtintests.c3:24-29]() |

Sources: [lib/std/core/builtin.c3:64](), [lib/std/core/builtin.c3:99-126](), [test/unit/stdlib/core/builtintests.c3:24-29]()

### Comparison and Hashing
The library provides generic comparison macros that respect operator overloads and member functions.

```mermaid
flowchart LR
    subgraph CoreEntities ["Core Builtin Dispatch"]
        direction TB
        AnyCast["anycast(any v, $Type)"] --> MatchCheck["v.type == $Type"]
        AnyTo["any.to(self, $Type)"] --> DeferCast["*($Type*)self.ptr"]
        Bits["bitsizeof($Type)"] --> SizeEval["$Type::size * 8"]
    end
```
Sources: [lib/std/core/builtin.c3:64](), [lib/std/core/builtin.c3:99-103](), [lib/std/core/builtin.c3:111-115]()

## Major Subsystems and Modules

The standard library is partitioned into distinct functional domains. Below is a summary of each subsystem with pointers to their respective dedicated child pages.

### 3.1 Memory Management
Memory management is centered around the `Allocator` interface, supporting various strategies including heap allocation, dynamic arenas, temporary allocation pools via `@pool`, stack allocation (`@stack_mem`), tracking allocators, and virtual memory mapping. For details, see [Memory Management](#3.1).

Sources: [lib/std/core/allocators.c3:3-15]()

### 3.2 String Types and Operations
Provides foundational text processing types (`String`, `DString`, `ZString`, `WString`) alongside formatting utilities (`string::format`, `string::tformat`), substring operations, splitting, escaping, and UTF-8/UTF-16/UTF-32 conversion support. For details, see [String Types and Operations](#3.2).

Sources: [lib/std/core/string.c3:1-2]()

### 3.3 Collection Types
Contains dynamic data structures including `List`, `LinkedList`, `HashMap`, `HashSet`, `Deque`, `BitSet`, `RingBuffer`, `PriorityQueue`, `EnumSet`, `EnumMap`, and helper utilities like ranges, tuples, and optionals (`Maybe`). For details, see [Collection Types](#3.3).

Sources: [lib/std/collections/hashset.c3]()

### 3.4 I/O and Formatting
Manages streams, file descriptors, memory-mapped files (`mmap`), path manipulation (`std::io::path`), formatters, scanners, byte buffers, directory walking, and logging facilities. For details, see [I/O and Formatting](#3.4).

Sources: [lib/std/io/file.c3]()

### 3.5 Math Functions
Implements scalar and vector mathematics, matrix, quaternion, and complex number operations, big integer calculations, statistical distributions, easing functions, pseudo-random number generators, and generic sorting algorithms. For details, see [Math Functions](#3.5).

Sources: [lib/std/math/math.c3:1-245]()

### 3.6 Networking
Provides cross-platform socket abstractions (POSIX, Win32, BSD, Darwin), TCP/UDP socket handling, internet address resolution, URL parsing and encoding, and HTTP server utilities. For details, see [Networking](#3.6).

Sources: [test/unit/stdlib/net/url_encoding.c3:1-10]()

### 3.7 Concurrency and Threading
Defines primitives for multi-threaded execution including `Thread`, `Mutex`, `ConditionVariable`, `OnceFlag`, synchronization channels (buffered, unbuffered, oneshot, unbounded), thread pools, and task groups. For details, see [Concurrency and Threading](#3.7).

Sources: [resources/examples/benchmarks.c3:3-16]()

### 3.8 Platform Integration
Bridges C3 with underlying operating systems and C runtime libraries (`libc`), managing POSIX/Win32/macOS/Linux platform APIs, environment variables, process control, stack traces, and freestanding WASM initialization shims. For details, see [Platform Integration](#3.8).

Sources: [lib/std/core/runtime.c3:34-54](), [lib/std/libc/libc.c3:72-177]()

### 3.9 Hashing, Crypto and Encoding
Offers cryptographic hash functions (MD5, SHA variants, Blake2/3, Murmur, FNV, CRC), cryptographic primitives (Argon2, RC4, Keccak, HMAC), serialization formats (JSON, CSV, Base32/64, Hex, code pages), and compression algorithms (deflate, gzip, zip, QOI). For details, see [Hashing, Crypto and Encoding](#3.9).

Sources: [lib/std/hash/hash.c3]()

### 3.10 Time and Date
Handles clocks, monotonic/wall-clock time instances, `DateTime` structures, duration arithmetic, time string parsing/formatting, platform clock synchronization, and experimental scheduling tools. For details, see [Time and Date](#3.10).

Sources: [lib/std/time/time.c3]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/atomic.c3](lib/std/atomic.c3)
- [lib/std/core/allocators/arena_allocator.c3](lib/std/core/allocators/arena_allocator.c3)
- [lib/std/core/allocators/backed_arena_allocator.c3](lib/std/core/allocators/backed_arena_allocator.c3)
- [lib/std/core/allocators/dynamic_arena.c3](lib/std/core/allocators/dynamic_arena.c3)
- [lib/std/core/allocators/heap_allocator.c3](lib/std/core/allocators/heap_allocator.c3)
- [lib/std/core/allocators/libc_allocator.c3](lib/std/core/allocators/libc_allocator.c3)
- [lib/std/core/allocators/on_stack_allocator.c3](lib/std/core/allocators/on_stack_allocator.c3)
- [lib/std/core/allocators/temp_allocator.c3](lib/std/core/allocators/temp_allocator.c3)
- [lib/std/core/allocators/tracking_allocator.c3](lib/std/core/allocators/tracking_allocator.c3)
- [lib/std/core/allocators/vmem.c3](lib/std/core/allocators/vmem.c3)
- [lib/std/core/mem.c3](lib/std/core/mem.c3)
- [lib/std/core/mem_mempool.c3](lib/std/core/mem_mempool.c3)
- [lib/std/core/sanitizer/asan.c3](lib/std/core/sanitizer/asan.c3)
- [lib/std/core/sanitizer/sanitizer.c3](lib/std/core/sanitizer/sanitizer.c3)
- [lib/std/core/sanitizer/tsan.c3](lib/std/core/sanitizer/tsan.c3)
- [lib/std/net/inetaddr.c3](lib/std/net/inetaddr.c3)
- [lib/std/os/win32/heap.c3](lib/std/os/win32/heap.c3)
- [test/unit/stdlib/atomic.c3](test/unit/stdlib/atomic.c3)
- [test/unit/stdlib/atomic_types.c3](test/unit/stdlib/atomic_types.c3)
- [test/unit/stdlib/core/mem_mempool.c3](test/unit/stdlib/core/mem_mempool.c3)
- [test/unit/stdlib/net/inetaddr.c3](test/unit/stdlib/net/inetaddr.c3)

</details>



This document describes the memory management system in the C3 compiler and standard library. It covers the core `Allocator` interface, specific allocator implementations (Heap, Arena, Temp, Tracking), memory alignment logic, and platform-specific support including WASM and freestanding environments.

## Overview

The C3 memory management system provides a flexible and extensible way to handle memory allocation, deallocation, and operations. It is centered around the `Allocator` interface which allows different memory allocation strategies to be used interchangeably.

Key features include:
- Multiple allocator implementations for different use cases.
- Thread-local and temporary allocators for different allocation contexts.
- Memory pools for efficient allocation of short-lived objects via the `TempAllocator` [lib/std/core/allocators/temp_allocator.c3:31-44]().
- Scoped memory management with special annotation macros.
- Support for aligned memory and atomic primitives [lib/std/atomic.c3:6-96]().

Sources: [lib/std/core/mem.c3:4-15](), [lib/std/core/allocators/temp_allocator.c3:4-29]()

## Allocator Interface

The `Allocator` interface is the backbone of C3's memory management. Any struct can implement the `Allocator` interface by providing `@dynamic` methods for `acquire`, `resize`, and `release`.

### Interface Definition and Flow

Title: Allocator Interface Data Flow
```mermaid
flowchart TD
    subgraph "Interface Methods"
        Acquire["acquire(sz size, AllocInitType init, sz alignment)"]
        Resize["resize(void* ptr, sz size, sz alignment)"]
        Release["release(void* ptr, bool aligned)"]
    end

    subgraph "Common Logic"
        AlignCheck["alignment_for_allocation(sz alignment)"]
        DefaultAlign["DEFAULT_MEM_ALIGNMENT"]
    end

    Acquire --> AlignCheck
    Resize --> AlignCheck
    Acquire -.-> |"init_type == ZERO"| ZERO["Zero-initialize memory"]
```

- **`acquire`**: Allocates memory. `AllocInitType` determines if memory is `ZERO` or `NO_ZERO`.
- **`resize`**: Resizes an existing allocation, potentially moving it.
- **`release`**: Frees memory. The `aligned` boolean indicates if the original allocation used custom alignment.

Sources: [lib/std/core/allocators/arena_allocator.c3:89-104](), [lib/std/core/allocators/temp_allocator.c3:171-180](), [lib/std/core/mem.c3:9]()

## Allocator Implementations

C3 provides several allocator implementations tailored for specific performance and lifecycle requirements.

### Implementation Hierarchy

Title: Allocator Type Hierarchy
```mermaid
classDiagram
    class Allocator {
        <<interface>>
        +acquire(sz size, AllocInitType init, sz alignment)
        +resize(void* ptr, sz size, sz alignment)
        +release(void* ptr, bool aligned)
    }

    class SimpleHeapAllocator {
        +MemoryAllocFn alloc_fn
        +Header* free_list
    }

    class ArenaAllocator {
        +char[] data
        +sz used
    }

    class TempAllocator {
        +Allocator backing_allocator
        +TempAllocatorPage* last_page
        +sz used
        +sz capacity
    }

    class TrackingAllocator {
        +Allocator inner_allocator
        +AllocMap map
        +sz usage
    }

    class LibcAllocator {
        <<typedef>>
    }

    class DynamicArenaAllocator {
        +Allocator backing_allocator
        +DynamicArenaPage* page
        +sz page_size
    }

    class OnStackAllocator {
        +char[] data
        +Allocator backing_allocator
        +sz used
    }

    class Vmem {
        +VirtualMemory memory
        +sz allocated
        +sz pagesize
    }

    Allocator <|-- SimpleHeapAllocator
    Allocator <|-- ArenaAllocator
    Allocator <|-- TempAllocator
    Allocator <|-- LibcAllocator
    Allocator <|-- DynamicArenaAllocator
    Allocator <|-- TrackingAllocator
    Allocator <|-- OnStackAllocator
    Allocator <|-- Vmem
```

Sources: [lib/std/core/allocators/heap_allocator.c3:15-19](), [lib/std/core/allocators/arena_allocator.c3:11-15](), [lib/std/core/allocators/temp_allocator.c3:31-44](), [lib/std/core/allocators/libc_allocator.c3:10](), [lib/std/core/allocators/tracking_allocator.c3:25-33](), [lib/std/core/allocators/on_stack_allocator.c3:12-18](), [lib/std/core/allocators/dynamic_arena.c3:18-24](), [lib/std/core/allocators/vmem.c3:8-17]()

### LibcAllocator
A wrapper around standard C library functions (`malloc`, `calloc`, `realloc`, `free`). On Windows, it utilizes `win32::_aligned_malloc` and `win32::_aligned_free` for aligned requests [lib/std/core/allocators/libc_allocator.c3:85-120](). On POSIX, it uses `posix::posix_memalign` [lib/std/core/allocators/libc_allocator.c3:17-46]().

Sources: [lib/std/core/allocators/libc_allocator.c3:10](), [lib/std/core/allocators/libc_allocator.c3:17-46](), [lib/std/core/allocators/libc_allocator.c3:85-120]()

### SimpleHeapAllocator
Intended for environments without a native `malloc` (e.g., freestanding WASM). It manages a manual `free_list` of `Header` blocks [lib/std/core/allocators/heap_allocator.c3:15-19](). It performs block splitting and coalescing to minimize fragmentation [lib/std/core/allocators/heap_allocator.c3:82-128]().

Sources: [lib/std/core/allocators/heap_allocator.c3:15-19](), [lib/std/core/allocators/heap_allocator.c3:82-128]()

### ArenaAllocator
An allocator that operates on a fixed-size `char[] data` buffer. It allocates memory sequentially and only supports freeing the last allocated block if it's contiguous [lib/std/core/allocators/arena_allocator.c3:11-15, 70-78](). It can be reset to a previous `mark` [lib/std/core/allocators/arena_allocator.c3:54-62]().

Sources: [lib/std/core/allocators/arena_allocator.c3:11-15](), [lib/std/core/allocators/arena_allocator.c3:70-78](), [lib/std/core/allocators/arena_allocator.c3:54-62]()

### TempAllocator
A thread-local, stack-like arena allocator [lib/std/core/allocators/temp_allocator.c3:11-12](). It is designed for high-performance temporary data. If an allocation exceeds the current page capacity, it allocates a new `TempAllocatorPage` from its `backing_allocator` [lib/std/core/allocators/temp_allocator.c3:231-260](). It supports `derive_allocator` for nested scopes [lib/std/core/allocators/temp_allocator.c3:89-117]().

Sources: [lib/std/core/allocators/temp_allocator.c3:11-12](), [lib/std/core/allocators/temp_allocator.c3:231-260](), [lib/std/core/allocators/temp_allocator.c3:89-117]()

### TrackingAllocator
Wraps an inner allocator and uses a `HashMap` (aliased as `AllocMap`) to track every active allocation, including a captured `backtrace` [lib/std/core/allocators/tracking_allocator.c3:25-33](). It is used to detect leaks and generate memory reports via `fprint_report` [lib/std/core/allocators/tracking_allocator.c3:142-234]().

Sources: [lib/std/core/allocators/tracking_allocator.c3:25-33](), [lib/std/core/allocators/tracking_allocator.c3:142-234]()

### DynamicArenaAllocator
An arena that can grow by adding additional `DynamicArenaPage` blocks. It supports `reset`, which moves used pages to an `unused_page` list for recycling [lib/std/core/allocators/dynamic_arena.c3:18-24, 124-138]().

Sources: [lib/std/core/allocators/dynamic_arena.c3:18-24](), [lib/std/core/allocators/dynamic_arena.c3:124-138]()

### OnStackAllocator
Used by the `@stack_mem` macro. It initially allocates from a stack-provided buffer but falls back to a `backing_allocator` (allocating `OnStackAllocatorExtraChunk` blocks) if the initial buffer is exhausted [lib/std/core/allocators/on_stack_allocator.c3:12-18, 135-159]().

Sources: [lib/std/core/allocators/on_stack_allocator.c3:12-18](), [lib/std/core/allocators/on_stack_allocator.c3:135-159]()

### Vmem (Virtual Memory Allocator)
The `Vmem` allocator manages memory using virtual memory operations, primarily `vm::virtual_alloc` to reserve and commit memory pages [lib/std/core/allocators/vmem.c3:8-17, 44-60](). It supports options like `shrink_on_reset` and `protect_unused_pages` [lib/std/core/allocators/vmem.c3:20-27](). It functions as a bump allocator within its reserved virtual memory region, committing pages as needed [lib/std/core/allocators/vmem.c3:83-96, 206-216]().

Sources: [lib/std/core/allocators/vmem.c3:8-17](), [lib/std/core/allocators/vmem.c3:44-60](), [lib/std/core/allocators/vmem.c3:20-27](), [lib/std/core/allocators/vmem.c3:83-96](), [lib/std/core/allocators/vmem.c3:206-216]()

## Memory Alignment and Primitives

C3 enforces strict alignment rules. `DEFAULT_MEM_ALIGNMENT` is platform-dependent: 8 on Emscripten, 16 on WASM, and `(void*::alignment) * 2` otherwise [lib/std/core/mem.c3:9]().

### Alignment Logic
The library provides macros and functions for pointer manipulation:
- `aligned_offset`: Rounds an offset up to the nearest alignment [lib/std/core/mem.c3:283]().
- `ptr_is_aligned`: Validates if a pointer meets alignment constraints [lib/std/core/mem.c3:459]().
- `MAX_MEMORY_ALIGNMENT`: Capped at `0x1000_0000` [lib/std/core/mem.c3:8]().

Sources: [lib/std/core/mem.c3:8-13](), [lib/std/core/mem.c3:283](), [lib/std/core/mem.c3:459]()

### Atomic and Vector Operations
The system supports atomic operations via the `Atomic<Type>` struct [lib/std/atomic.c3:6-9](). It supports various memory orderings and provides primitives like `load`, `store`, `compare_exchange`, `add`, `sub`, `mul`, `div`, `max`, `min`, `or`, `xor`, and `and` [lib/std/atomic.c3:21-166](). Vectorized memory operations include `masked_load`, `gather`, and `masked_store` [lib/std/core/mem.c3:55-190]().

Sources: [lib/std/atomic.c3:4-125](), [lib/std/atomic.c3:6-9](), [lib/std/atomic.c3:21-166](), [lib/std/core/mem.c3:55-190]()

## Sanitizers

The C3 standard library includes support for AddressSanitizer (ASan) and ThreadSanitizer (TSan) for memory safety and concurrency bug detection. These sanitizers are typically enabled via compiler features (`$feat(ASAN)` or `$feat(TSAN)`).

- **AddressSanitizer (ASan)**: When enabled, ASan functions like `asan::poison_memory_region` and `asan::unpoison_memory_region` are called to mark memory regions as inaccessible or accessible, respectively. This helps detect use-after-free, out-of-bounds access, and other memory errors. For example, `TempAllocator` poisons memory regions upon reset or destruction [lib/std/core/allocators/temp_allocator.c3:131-134, 164-165](), and `Vmem` poisons memory on initialization and free [lib/std/core/allocators/vmem.c3:63-65, 189-191]().
- **ThreadSanitizer (TSan)**: TSan is used to detect data races and other concurrency issues. The `std::thread` module integrates with TSan to instrument thread creation and destruction.

Sources: [lib/std/core/allocators/temp_allocator.c3:131-134](), [lib/std/core/allocators/temp_allocator.c3:164-165](), [lib/std/core/allocators/vmem.c3:63-65](), [lib/std/core/allocators/vmem.c3:189-191](), [lib/std/core/sanitizer/asan.c3](), [lib/std/core/sanitizer/tsan.c3]()

## WASM and Freestanding Support

For WASM or environments without a standard library, C3 uses `SimpleHeapAllocator`. 
- **Page Management**: Uses `os_pagesize()` which defaults to 4096 bytes if not POSIX or Win32 [lib/std/core/mem.c3:25-41]().
- **Allocation**: `simple_alloc_add_block` requests new memory segments from the environment's `MemoryAllocFn` [lib/std/core/allocators/heap_allocator.c3:130-138]().

Sources: [lib/std/core/mem.c3:25-41](), [lib/std/core/allocators/heap_allocator.c3:9-14](), [lib/std/core/allocators/heap_allocator.c3:130-138]()

---

# Page: String Types and Operations

# String Types and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/collections/hashmap.c3](lib/std/collections/hashmap.c3)
- [lib/std/collections/hashset.c3](lib/std/collections/hashset.c3)
- [lib/std/core/bitorder.c3](lib/std/core/bitorder.c3)
- [lib/std/core/cinterop.c3](lib/std/core/cinterop.c3)
- [lib/std/core/conv.c3](lib/std/core/conv.c3)
- [lib/std/core/dstring.c3](lib/std/core/dstring.c3)
- [lib/std/core/slice2d.c3](lib/std/core/slice2d.c3)
- [lib/std/core/string.c3](lib/std/core/string.c3)
- [lib/std/core/string_escape.c3](lib/std/core/string_escape.c3)
- [lib/std/core/string_iterator.c3](lib/std/core/string_iterator.c3)
- [lib/std/core/string_to_real.c3](lib/std/core/string_to_real.c3)
- [test/test_suite/macros/ref_macro_method.c3](test/test_suite/macros/ref_macro_method.c3)
- [test/test_suite/slices/slice_len_error.c3](test/test_suite/slices/slice_len_error.c3)
- [test/test_suite/vector/vector_inc.c3t](test/test_suite/vector/vector_inc.c3t)
- [test/unit/regression/inc_dec.c3](test/unit/regression/inc_dec.c3)
- [test/unit/stdlib/collections/map.c3](test/unit/stdlib/collections/map.c3)
- [test/unit/stdlib/collections/set.c3](test/unit/stdlib/collections/set.c3)
- [test/unit/stdlib/conv_tests.c3](test/unit/stdlib/conv_tests.c3)
- [test/unit/stdlib/core/alloc.c3](test/unit/stdlib/core/alloc.c3)
- [test/unit/stdlib/core/bitorder.c3](test/unit/stdlib/core/bitorder.c3)
- [test/unit/stdlib/core/dstring.c3](test/unit/stdlib/core/dstring.c3)
- [test/unit/stdlib/core/slice2d.c3](test/unit/stdlib/core/slice2d.c3)
- [test/unit/stdlib/core/string.c3](test/unit/stdlib/core/string.c3)
- [test/unit/stdlib/core/string_escape.c3](test/unit/stdlib/core/string_escape.c3)
- [test/unit/stdlib/core/string_iterator.c3](test/unit/stdlib/core/string_iterator.c3)
- [test/unit/stdlib/core/string_to_int.c3](test/unit/stdlib/core/string_to_int.c3)
- [test/unit/stdlib/sort/binarysearch.c3](test/unit/stdlib/sort/binarysearch.c3)
- [test/unit/stdlib/sort/countingsort.c3](test/unit/stdlib/sort/countingsort.c3)
- [test/unit/stdlib/sort/insertionsort.c3](test/unit/stdlib/sort/insertionsort.c3)
- [test/unit/stdlib/sort/quicksort.c3](test/unit/stdlib/sort/quicksort.c3)
- [test/unit/stdlib/sort/sort.c3](test/unit/stdlib/sort/sort.c3)
- [test/unit/stdlib/string_to_float.c3](test/unit/stdlib/string_to_float.c3)

</details>



This page documents the string types and operations available in the C3 standard library. It covers the different string representations, basic operations, conversions between string types, and related utility functions for string manipulation and formatting.

For information about memory management in C3, see [Memory Management](3.1).

## String Types and Memory Layout

C3 provides several string types to suit different needs, from static string literals to dynamically growing strings.

### Entity Relationship Diagram
The following diagram shows the relationship between the primary string types and the core character types defined in the standard library.

```mermaid
classDiagram
    class String {
        <<typedef char[]>>
        ptr: char*
        len: usz
    }

    class ZString {
        <<typedef char*>>
        ptr: char*
    }

    class WString {
        <<typedef Char16*>>
        ptr: Char16*
    }

    class DString {
        <<typedef DStringOpaque*>>
        data: StringData*
    }

    class Char16 {
        <<alias ushort>>
    }

    class Char32 {
        <<alias uint>>
    }

    String -- ZString: conversion
    String -- DString: conversion
    String -- WString: conversion
    DString --> ZString: zstr_view()
    DString --> String: str_view()
    WString -- Char16: elements
```
Sources: [lib/std/core/string.c3:6-33](), [lib/std/core/dstring.c3:7-8]()

### Basic String Types

C3 provides three primary string types:

1.  **String**: An inline slice of characters (`char[]`), representing a view of UTF-8 encoded text. This is the standard string type in C3. [lib/std/core/string.c3:6]()
2.  **ZString**: A null-terminated C-compatible string (`char*`), used for interop with C libraries. [lib/std/core/string.c3:12]()
3.  **WString**: A pointer to a zero-terminated array of `Char16` (`ushort`). On Windows, this corresponds to `wchar_t`. [lib/std/core/string.c3:23]()

Additionally, there are two Unicode character aliases:
*   **Char16**: UTF-16 character (`ushort`). [lib/std/core/string.c3:33]()
*   **Char32**: UTF-32 codepoint (`uint`). [lib/std/core/string.c3:28]()

### Memory Layout

The `String` type in C3 is an inline array slice consisting of a pointer and length. It doesn't necessarily own its memory and doesn't require a trailing null terminator.

```mermaid
graph LR
    subgraph "String_Type_Entity [char[]]"
        ptr["ptr (char*)"]
        len["len (sz)"]
    end

    subgraph "Memory_Storage [Heap/Static]"
        chars["'H' 'e' 'l' 'l' 'o'"]
    end

    ptr --> chars
```
Sources: [lib/std/core/string.c3:6-23]()

### Dynamic String (DString)

The `DString` type provides a dynamic string builder. It is implemented as a pointer to an opaque structure, but internally manages a `StringData` header followed by character data. [lib/std/core/dstring.c3:7-8]()

```mermaid
graph TD
    DStringPtr["DString_Entity (DStringOpaque*)"]

    subgraph "StringData_Allocation [Internal Struct]"
        Header["StringData Header"]
        Chars["Character Buffer (inline)"]
    end

    subgraph "Header_Fields [Metadata]"
        Alloc["allocator: Allocator"]
        Len["len: sz"]
        Cap["capacity: sz"]
    end

    DStringPtr --> Header
    Header --> Alloc
    Header --> Len
    Header --> Cap
    Header -.-> Chars
```
Sources: [lib/std/core/dstring.c3:7-28]()

## String Operations

### Search and Comparison
C3 strings support standard comparison and search operations. Many of these are implemented as methods on the `String` type.

*   **Starts/Ends With**: `starts_with(prefix)` and `ends_with(suffix)`. [test/unit/stdlib/core/string.c3:13-15](), [test/unit/stdlib/core/string.c3:84-86]()
*   **Index Lookup**: `index_of(needle)` and `rindex_of(needle)` return the first or last occurrence index as an optional `sz`. [lib/std/core/string.c3:415-447]() (in full file)
*   **Character Lookup**: `index_of_char(c)` and `rindex_of_char(c)`. [lib/std/core/string.c3:415-447]() (in full file)

### Manipulation
*   **Trimming**: `trim()`, `trim_left()`, and `trim_right()` remove whitespace or specific character sets. [test/unit/stdlib/core/string.c3:96-125]()
*   **Replacement**: `replace(allocator, needle, new_str)` and the temporary version `treplace(needle, new_str)`. [lib/std/core/string.c3:208-242]()
*   **Joining**: The `join(allocator, strings, joiner)` function combines an array of strings. [lib/std/core/string.c3:169-194]()
*   **Splitting**: `split(allocator, delimiter, max_splits, skip_empty)` divides a string into a list of substrings. `split_to_buffer` performs the same operation into a pre-allocated buffer. [test/unit/stdlib/core/string.c3:148-214]()

Sources: [lib/std/core/string.c3:169-242](), [test/unit/stdlib/core/string.c3:13-15](), [test/unit/stdlib/core/string.c3:84-86](), [test/unit/stdlib/core/string.c3:96-125](), [test/unit/stdlib/core/string.c3:148-214]()

## Dynamic String Builder (DString)

`DString` is the primary tool for building strings dynamically. It implements the `OutStream` interface, allowing it to be used with standard I/O functions. [lib/std/core/dstring.c3:7]()

### Initialization and Management
*   **init/tinit**: Initialize a `DString` on a specific allocator or the temporary allocator. [lib/std/core/dstring.c3:20-44]()
*   **new/temp**: Create a new `DString` with initial content. [lib/std/core/dstring.c3:77-95]()
*   **reserve**: Ensure the buffer has enough capacity for future operations. [lib/std/core/dstring.c3:224-229]() (in full file)

### Modification
*   **Append**: `append(string)`, `append_char(c)`, and `append_utf32(chars)`. [test/unit/stdlib/core/dstring.c3:186-191]()
*   **Format**: `appendf(fmt, ...)` allows printf-style formatting directly into the builder. [test/unit/stdlib/core/dstring.c3:223-226]()
*   **Insert/Delete**: `insert_at(index, string)` and `delete(index, length)`. [test/unit/stdlib/core/dstring.c3:125-146]()
*   **Replace**: `replace(needle, replacement)` replaces all occurrences of a substring. [lib/std/core/dstring.c3:123-187]()

Sources: [lib/std/core/dstring.c3:20-187](), [test/unit/stdlib/core/dstring.c3:125-146](), [test/unit/stdlib/core/dstring.c3:186-191](), [test/unit/stdlib/core/dstring.c3:223-226]()

## String Formatting

C3 provides several high-level formatting functions that bridge the gap between raw data and strings.

| Function | Allocator | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `format` | Provided | `String` | Formats a string into newly allocated memory. [lib/std/core/string.c3:115-120]() |
| `tformat` | Temporary | `String` | Formats a string into the temporary memory pool. [lib/std/core/string.c3:149-154]() |
| `bformat` | None (Buffer) | `String` | Formats a string into a provided fixed-size buffer. [lib/std/core/string.c3:128-142]() |
| `tformat_zstr`| Temporary | `ZString` | Formats a temporary null-terminated string. [lib/std/core/string.c3:101-105]() |

### Implementation Detail: Formatter
Formatting is driven by the `Formatter` struct in `std::io`. It uses an `OutputFn` callback to emit characters, allowing it to format into `DString`, `OutStream`, or fixed buffers without redundant allocations. [lib/std/core/string.c3:131-140]()

Sources: [lib/std/core/string.c3:101-154]()

## Conversions and UTF Support

### Character Encodings
The library provides utilities to convert between UTF-8 (default), UTF-16, and UTF-32.

*   **Compile-time Encoding**: Macros like `@wstring`, `@char16`, and `@char32` encode literals at compile time using built-in compiler functions. [lib/std/core/string.c3:66-84]()
*   **Runtime Encoding**: `char32_to_utf8` and `utf8_to_char32` handle individual codepoints. [lib/std/core/conv.c3:41-71](), [lib/std/core/conv.c3:167-215]()
*   **BOM Detection**: `detect_bom(char[])` identifies Unicode Byte Order Marks. [lib/std/core/conv.c3:22-34]()

### String Iteration
The `StringIterator` struct allows iterating over a UTF-8 encoded `String` one codepoint at a time.
*   `StringIterator.next()`: Advances the iterator and returns the next `Char32` codepoint. [lib/std/core/string_iterator.c3:31-40]()
*   `StringIterator.peek()`: Returns the next `Char32` codepoint without advancing. [lib/std/core/string_iterator.c3:50-58]()
*   `StringIterator.has_next()`: Checks if there are more codepoints to read. [lib/std/core/string_iterator.c3:64-67]()

```mermaid
graph TD
    StringIterator["StringIterator"] --> UTF8String["String (UTF-8)"]
    StringIterator -- "current: sz" --> UTF8String
    StringIterator -- "next() -> Char32?" --> UTF8String
    StringIterator -- "peek() -> Char32?" --> UTF8String
    StringIterator -- "has_next() -> bool" --> UTF8String
```
Sources: [lib/std/core/string_iterator.c3:7-67]()

### Numeric Conversions
Strings can be converted to numbers using methods like `to_integer` and float parsing logic based on the Musl library.

*   **Integers**: `string::to_integer{Type}(str, base)` handles signed and unsigned integers. [test/unit/stdlib/core/string_to_int.c3:28]()
*   **Floats**: `decfloat` macro implements high-precision decimal to floating-point conversion. [lib/std/core/string_to_real.c3:37-41]()

Sources: [lib/std/core/string.c3:66-84](), [lib/std/core/conv.c3:22-215](), [lib/std/core/string_to_real.c3:37-41](), [test/unit/stdlib/core/string_to_int.c3:28]()

## Fault Definitions
String and conversion operations use the following faults to signal errors:

| Fault | Description |
| :--- | :--- |
| `INVALID_UTF8` | Encountered an invalid UTF-8 sequence. [lib/std/core/string.c3:39]() |
| `INVALID_UTF16` | Encountered an invalid UTF-16 surrogate pair. [lib/std/core/string.c3:39]() |
| `CONVERSION_FAILED` | General failure during encoding conversion. [lib/std/core/string.c3:39]() |
| `MALFORMED_INTEGER` | String does not represent a valid integer. [lib/std/core/string.c3:40]() |
| `INTEGER_OVERFLOW` | Parsed value exceeds the destination type size. [lib/std/core/string.c3:40]() |
| `MALFORMED_FLOAT` | String does not represent a valid float. [lib/std/core/string.c3:40]()

Sources: [lib/std/core/string.c3:39-40]()

---

# Page: Collection Types

# Collection Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/stdlib/encoding/json.c3](benchmarks/stdlib/encoding/json.c3)
- [lib/std/collections/bitset.c3](lib/std/collections/bitset.c3)
- [lib/std/collections/deque.c3](lib/std/collections/deque.c3)
- [lib/std/collections/enummap.c3](lib/std/collections/enummap.c3)
- [lib/std/collections/enumset.c3](lib/std/collections/enumset.c3)
- [lib/std/collections/hashmap.c3](lib/std/collections/hashmap.c3)
- [lib/std/collections/hashset.c3](lib/std/collections/hashset.c3)
- [lib/std/collections/linkedlist.c3](lib/std/collections/linkedlist.c3)
- [lib/std/collections/list.c3](lib/std/collections/list.c3)
- [lib/std/collections/maybe.c3](lib/std/collections/maybe.c3)
- [lib/std/collections/object.c3](lib/std/collections/object.c3)
- [lib/std/collections/priorityqueue.c3](lib/std/collections/priorityqueue.c3)
- [lib/std/collections/range.c3](lib/std/collections/range.c3)
- [lib/std/collections/tuple.c3](lib/std/collections/tuple.c3)
- [lib/std/core/string.c3](lib/std/core/string.c3)
- [lib/std/encoding/encoding.c3](lib/std/encoding/encoding.c3)
- [lib/std/encoding/json.c3](lib/std/encoding/json.c3)
- [lib/std/encoding/json_marshal.c3](lib/std/encoding/json_marshal.c3)
- [lib/std/math/random.c3](lib/std/math/random.c3)
- [resources/docs.html](resources/docs.html)
- [resources/examples/json_pretty_print.c3](resources/examples/json_pretty_print.c3)
- [src/compiler/docgen.c](src/compiler/docgen.c)
- [test/test_suite/types/arithmetic_through_typedef.c3t](test/test_suite/types/arithmetic_through_typedef.c3t)
- [test/unit/stdlib/collections/bitset.c3](test/unit/stdlib/collections/bitset.c3)
- [test/unit/stdlib/collections/copy_map.c3](test/unit/stdlib/collections/copy_map.c3)
- [test/unit/stdlib/collections/deque.c3](test/unit/stdlib/collections/deque.c3)
- [test/unit/stdlib/collections/linkedlist.c3](test/unit/stdlib/collections/linkedlist.c3)
- [test/unit/stdlib/collections/list.c3](test/unit/stdlib/collections/list.c3)
- [test/unit/stdlib/collections/map.c3](test/unit/stdlib/collections/map.c3)
- [test/unit/stdlib/collections/maybe.c3](test/unit/stdlib/collections/maybe.c3)
- [test/unit/stdlib/collections/object.c3](test/unit/stdlib/collections/object.c3)
- [test/unit/stdlib/collections/range.c3](test/unit/stdlib/collections/range.c3)
- [test/unit/stdlib/collections/set.c3](test/unit/stdlib/collections/set.c3)
- [test/unit/stdlib/core/string.c3](test/unit/stdlib/core/string.c3)
- [test/unit/stdlib/encoding/json.c3](test/unit/stdlib/encoding/json.c3)
- [test/unit/stdlib/encoding/json_marshal.c3](test/unit/stdlib/encoding/json_marshal.c3)
- [test/unit/stdlib/io/bytebuffer.c3](test/unit/stdlib/io/bytebuffer.c3)
- [test/unit/stdlib/io/stream.c3](test/unit/stdlib/io/stream.c3)
- [test/unit/stdlib/sort/binarysearch.c3](test/unit/stdlib/sort/binarysearch.c3)
- [test/unit/stdlib/sort/countingsort.c3](test/unit/stdlib/sort/countingsort.c3)
- [test/unit/stdlib/sort/insertionsort.c3](test/unit/stdlib/sort/insertionsort.c3)
- [test/unit/stdlib/sort/quicksort.c3](test/unit/stdlib/sort/quicksort.c3)
- [test/unit/stdlib/sort/sort.c3](test/unit/stdlib/sort/sort.c3)

</details>



This page documents the collection data structures available in the C3 standard library. These collections provide efficient ways to store and manipulate groups of objects with various access patterns and performance characteristics. The collection types are defined in the `std::collections` namespace and are implemented as generic template types.

## Overview of Collection Types

The C3 standard library offers several collection types to address different use cases:

```mermaid
classDiagram
    class "List~Type~" {
        +sz size
        +sz capacity
        +Allocator allocator
        +Type* entries
        +push(Type element)
        +pop()
        +remove_at(sz index)
    }
    
    class "HashMap~Key,Value~" {
        +Entry*[] table
        +Allocator allocator
        +int count
        +int threshold
        +float load_factor
        +set(Key key, Value value)
        +get(Key key)
        +remove(Key key)
    }
    
    class "LinkedList~Type~" {
        +Allocator allocator
        +sz size
        +Node* _first
        +Node* _last
        +push(Type value)
        +push_front(Type value)
        +pop()
    }
    
    class "RingBuffer~Type,CAPACITY~" {
        +Type[CAPACITY] buf
        +sz head
        +sz tail
        +push(Type element)
        +pop_first()
    }
    
    note for "List~Type~" "Dynamic array with\ncontinuous memory\nand O(1) random access"
    note for "HashMap~Key,Value~" "Hash-based map with\nO(1) average lookup\ntime"
    note for "LinkedList~Type~" "Doubly-linked list with\nO(1) insertion/deletion\nat both ends"
    note for "RingBuffer~Type,CAPACITY~" "Fixed-size circular buffer\nuseful for FIFO queues"
```

Sources: [lib/std/collections/list.c3:18-24](), [lib/std/collections/hashmap.c3:29-38](), [lib/std/collections/linkedlist.c3:16-22](), [lib/std/collections/ringbuffer.c3:14-19]()

## List - Dynamic Array

`List` is a generic dynamic array that automatically resizes as elements are added. It provides fast random access and efficient operations at the end of the collection.

### Definition and Initialization

The `List` struct is defined as:

```mermaid
classDiagram
    class "List~Type~" {
        +sz size: Number of elements
        +sz capacity: Allocated capacity
        +Allocator allocator: Memory allocator
        +Type* entries: Pointer to elements
    }
```

Sources: [lib/std/collections/list.c3:18-24]()

Lists can be initialized in several ways:

```c3
List{int} myList;            
myList.init(mem);            // Initialize with heap allocator [lib/std/collections/list.c3:30-38]
myList.tinit();              // Initialize with temporary allocator [lib/std/collections/list.c3:46-49]
myList.init_with_array(mem, {1, 2, 3}); // Initialize with values [lib/std/collections/list.c3:57-62]
```

### Key Operations

| Operation | Description | Time Complexity |
|-----------|-------------|-----------------|
| `push(element)` | Adds element to the end | Amortized O(1) |
| `pop()` | Removes and returns last element | O(1) |
| `push_front(element)` | Adds element to the front | O(n) |
| `pop_first()` | Removes and returns first element | O(n) |
| `get(index)` | Returns element at index | O(1) |
| `set_at(index, value)` | Sets element at index | O(1) |
| `insert_at(index, element)` | Inserts element at index | O(n) |
| `remove_at(index)` | Removes element at index | O(n) |
| `remove_unordered_at(index)` | Removes by swapping with last | O(1) |

Sources: [lib/std/collections/list.c3:110-114](), [lib/std/collections/list.c3:116-121](), [lib/std/collections/list.c3:225-228](), [lib/std/collections/list.c3:128-133](), [lib/std/collections/list.c3:264-267](), [lib/std/collections/list.c3:247-250](), [lib/std/collections/list.c3:233-242](), [lib/std/collections/list.c3:138-144](), [lib/std/collections/list.c3:152-158]()

## HashMap - Associative Arrays

`HashMap` is a generic key-value store providing fast lookups. It requires the key type to implement a `.hash()` function.

### Definition and Initialization

```mermaid
classDiagram
    class "HashMap~Key,Value~" {
        +Entry*[] table: Hash table buckets
        +Allocator allocator: Memory allocator
        +int count: Number of elements
        +int threshold: Resize threshold
        +float load_factor: Load factor
    }
    
    class "Entry" {
        +uint hash: Hash value
        +Key key: Key
        +Value value: Value
        +Entry* next: Next entry in bucket
    }
    
    "HashMap~Key,Value~" -- "Entry" : contains
```

Sources: [lib/std/collections/hashmap.c3:21-38]()

HashMaps can be initialized via `init`, `tinit`, or macros like `init_with_key_values`.

Sources: [lib/std/collections/hashmap.c3:48-55](), [lib/std/collections/hashmap.c3:64-67](), [lib/std/collections/hashmap.c3:77-84]()

### Key Operations

| Operation | Description | Time Complexity |
|-----------|-------------|-----------------|
| `set(key, value)` | Associates key with value | Average O(1) |
| `get(key)` | Returns value for key | Average O(1) |
| `remove(key)` | Removes key-value pair | Average O(1) |
| `has_key(key)` | Checks if key exists | Average O(1) |
| `get_or_create_ref(key)` | Returns ref, creating if missing | Average O(1) |

Sources: [lib/std/collections/hashmap.c3:255-275](), [lib/std/collections/hashmap.c3:176-185](), [lib/std/collections/hashmap.c3:300-309](), [lib/std/collections/hashmap.c3:289-293](), [lib/std/collections/hashmap.c3:187-188]()

## LinkedList - Doubly Linked List

`LinkedList` is a generic doubly-linked list. It provides efficient insertion and deletion at both ends and in the middle, but slower random access.

### Definition and Initialization

```mermaid
classDiagram
    class "LinkedList~Type~" {
        +Allocator allocator: Memory allocator
        +sz size: Number of elements
        +Node* _first: Pointer to the first node
        +Node* _last: Pointer to the last node
    }

    class "Node" {
        +Node* next: Pointer to the next node
        +Node* prev: Pointer to the previous node
        +Type value: Stored value
    }

    "LinkedList~Type~" -- "Node" : contains
```

Sources: [lib/std/collections/linkedlist.c3:9-14](), [lib/std/collections/linkedlist.c3:16-22]()

LinkedLists can be initialized using `init` or `tinit`, or convenience macros `@new` and `@tnew` which can also take initial values.

```c3
LinkedList{int} myLinkedList;
myLinkedList.init(mem); // Initialize with heap allocator [lib/std/collections/linkedlist.c3:51-55]
myLinkedList.tinit();   // Initialize with temporary allocator [lib/std/collections/linkedlist.c3:57-60]

// Using convenience macros
LinkedList{int} list1 = LinkedList{int}.@new(mem, {1, 2, 3}); // [lib/std/collections/linkedlist.c3:34-40]
LinkedList{int} list2 = LinkedList{int}.@tnew({4, 5});       // [lib/std/collections/linkedlist.c3:42-45]
```

### Key Operations

| Operation | Description | Time Complexity |
|-----------|-------------|-----------------|
| `push(value)` | Adds element to the end | O(1) |
| `push_front(value)` | Adds element to the front | O(1) |
| `pop()` | Removes and returns last element | O(1) |
| `pop_first()` | Removes and returns first element | O(1) |
| `insert_at(index, element)` | Inserts element at index | O(n) |
| `remove_at(index)` | Removes element at index | O(n) |
| `get(index)` | Returns element at index | O(n) |
| `index_of(element)` | Finds first index of element | O(n) |

Sources: [lib/std/collections/linkedlist.c3:120-134](), [lib/std/collections/linkedlist.c3:78-93](), [lib/std/collections/linkedlist.c3:316-320](), [lib/std/collections/linkedlist.c3:306-311](), [lib/std/collections/linkedlist.c3:245-256](), [lib/std/collections/linkedlist.c3:237-241](), [lib/std/collections/linkedlist.c3:193-196](), [lib/std/collections/linkedlist.c3:214-221]()

## Specialized Collections

### BitSet and GrowableBitSet
Used for efficient bit manipulation. `BitSet` has a fixed compile-time size, while `GrowableBitSet` uses a `List` for dynamic growth.
The `BitSet` struct contains a fixed-size array of `uint` to store bits.
```mermaid
classDiagram
    class "BitSet~SIZE~" {
        +uint[SZ] data
        +set(sz i)
        +unset(sz i)
        +get(sz i) bool
        +cardinality() sz
    }
    class "GrowableBitSet~Type~" {
        +GrowableBitSetList data
        +init(Allocator allocator, sz initial_capacity)
        +set(sz i)
        +unset(sz i)
        +get(sz i) bool
        +cardinality() sz
    }
    "GrowableBitSet~Type~" -- "List~Type~" : uses
```
Sources: [lib/std/collections/bitset.c3:13-16](), [lib/std/collections/bitset.c3:183-186](), [lib/std/collections/bitset.c3:38-43](), [lib/std/collections/bitset.c3:127-132](), [lib/std/collections/bitset.c3:143-147](), [lib/std/collections/bitset.c3:21-28](), [lib/std/collections/bitset.c3:235-246](), [lib/std/collections/bitset.c3:248-261](), [lib/std/collections/bitset.c3:263-269]()

### RingBuffer
A FIFO fixed-size circular buffer that does not require element shifting. It uses `head` and `tail` pointers to track the current read and write locations.
Sources: [lib/std/collections/ringbuffer.c3:14-19]()

### Deque
A double-ended queue (deque) that supports efficient insertion and deletion at both ends. It is implemented using a `List` internally.
Sources: [lib/std/collections/deque.c3:10-16]()

### PriorityQueue
A queue where each element has a priority. Elements are dequeued in order of priority (highest priority first).
Sources: [lib/std/collections/priorityqueue.c3:10-15]()

### EnumSet and EnumMap
Optimized collections specifically for `enum` types. 
- `EnumSet` uses bit-packing (often a single integer or a `char` array for counts > 128) to represent set membership. [lib/std/collections/enumset.c3:15-16]()
- `EnumMap` provides an array-backed map where the index is the enum's ordinal value. [lib/std/collections/enummap.c3:7-10]()

### LinkedHashMap and LinkedHashSet
These are versions of `HashMap` and `HashSet` that maintain insertion order. `LinkedHashMap` extends `HashMap` by adding `first` and `last` pointers to track the order of entries.
Sources: [lib/std/collections/orderedmap.c3:21-26](), [lib/std/collections/orderedset.c3:10-15]()

### Range and ExclusiveRange
The `Range` and `ExclusiveRange` structs represent a sequence of ordered values. `Range` is inclusive of both start and end values, while `ExclusiveRange` is exclusive of the end value. They provide methods for checking containment, getting elements by index, and converting to arrays.
```mermaid
classDiagram
    class "Range~Type~" {
        +Type start
        +Type end
        +len() sz
        +contains(Type value) bool
        +get(sz index) Type
    }
    class "ExclusiveRange~Type~" {
        +Type start
        +Type end
        +len() sz
        +contains(Type value) bool
        +get(sz index) Type
    }
```
Sources: [lib/std/collections/range.c3:7-11](), [lib/std/collections/range.c3:50-54](), [lib/std/collections/range.c3:13-17](), [lib/std/collections/range.c3:20-22](), [lib/std/collections/range.c3:27-30](), [lib/std/collections/range.c3:56-60](), [lib/std/collections/range.c3:62-65](), [lib/std/collections/range.c3:75-78]()

### Tuple
The `Tuple` type allows grouping a fixed number of elements of potentially different types into a single compound type. It provides type-safe access to its members.

### Maybe
The `Maybe` type is a discriminated union that can either hold a value of a specified type or indicate the absence of a value (similar to an `Optional` or `Nullable` type in other languages). It helps in handling cases where a function might not return a valid result.

### Object - Dynamic Container
The `Object` type acts as a variant/dynamic container, capable of holding integers, floats, strings, lists (`ObjectInternalList`), or maps (`ObjectInternalMap`). It is frequently used for JSON parsing.
```mermaid
classDiagram
    class "Object" {
        +typeid type
        +Allocator allocator
        +union {
            int128 i
            double f
            bool b
            String s
            void* other
            ObjectInternalList array
            ObjectInternalMap map
        }
        +is_null() bool
        +is_map() bool
        +is_array() bool
        +to_value(Type) Type?
        +free()
    }
    class "ObjectInternalList"
    class "ObjectInternalMap"
    Object --> ObjectInternalList : contains
    Object --> ObjectInternalMap : contains
```
Sources: [lib/std/collections/object.c3:11-25](), [lib/std/encoding/json.c3:17-20](), [lib/std/collections/object.c3:155](), [lib/std/collections/object.c3:157](), [lib/std/collections/object.c3:158](), [lib/std/collections/object.c3:167-225](), [lib/std/collections/object.c3:123-152]()

## Memory Management

All collection types in the C3 standard library follow a consistent pattern for memory management. Each collection accepts an `Allocator` during initialization.

```mermaid
flowchart LR
    subgraph "Collection Allocation Flow"
        direction LR
        A["Call .init(allocator)"] --> B["Allocates internal buffers"]
        C["Call .tinit()"] --> D["Uses thread-local temp allocator"]
        E["Call .free()"] --> F["Releases all internal nodes/buffers"]
    end
```

Special considerations:
1. **List Heap Allocator**: `LIST_HEAP_ALLOCATOR` is a constant used for lists that should default to the system heap. [lib/std/collections/list.c3:12]()
2. **Object Freeing**: Calling `.free()` on an `Object` recursively frees nested maps and lists. [lib/std/collections/object.c3:123-152]()
3. **LinkedList Nodes**: Nodes are allocated individually using the list's allocator via `linked_list_alloc_node`. [lib/std/collections/linkedlist.c3:72-76]()

Sources: [lib/std/collections/list.c3:30-49](), [lib/std/collections/hashmap.c3:48-67](), [lib/std/collections/linkedlist.c3:51-60]()

## JSON Integration

The `std::encoding::json` module utilizes the `Object` collection type to represent parsed JSON data. It supports standard JSON and JSONC (JSON with comments).

```mermaid
sequenceDiagram
    participant User
    participant JSON as std::encoding::json
    participant Object as std::collections::object
    
    User->>JSON: parse(allocator, json_string)
    JSON->>JSON: skip_whitespace(des) // Lexing [lib/std/encoding/json.c3:135-174]
    JSON->>Object: new_obj(allocator) // For LBRACE [lib/std/collections/object.c3:79-82]
    JSON->>Object: new_string(allocator, val) // For STRING [lib/std/collections/object.c3:112-115]
    Object-->>JSON: Object*
    JSON-->>User: Object* (Root)
```

Sources: [lib/std/encoding/json.c3:23-40](), [lib/std/encoding/json.c3:135-174](), [lib/std/collections/object.c3:79-82](), [lib/std/collections/object.c3:112-115]()

## Performance Considerations

### Time Complexity Comparison

| Operation | List | HashMap | LinkedList | RingBuffer |
|-----------|------|---------|------------|------------|
| Access by index | O(1) | N/A | O(n) | O(1) |
| Insert at end | Amortized O(1) | Average O(1) | O(1) | O(1) |
| Insert at front | O(n) | N/A | O(1) | O(1)* |
| Remove from end | O(1) | N/A | O(1) | N/A |
| Remove from front| O(n) | N/A | O(1) | O(1) |

\* RingBuffer `push` always writes to the tail; "front" operations are typically `pop_first`.

Sources: [lib/std/collections/list.c3:110-158](), [lib/std/collections/hashmap.c3:176-200](), [lib/std/collections/linkedlist.c3:78-139](), [lib/std/collections/ringbuffer.c3:35-49]()

---

# Page: I/O and Formatting

# I/O and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/compression/deflate.c3](lib/std/compression/deflate.c3)
- [lib/std/compression/gzip.c3](lib/std/compression/gzip.c3)
- [lib/std/compression/zip.c3](lib/std/compression/zip.c3)
- [lib/std/core/logging.c3](lib/std/core/logging.c3)
- [lib/std/core/runtime.c3](lib/std/core/runtime.c3)
- [lib/std/io/file.c3](lib/std/io/file.c3)
- [lib/std/io/formatter.c3](lib/std/io/formatter.c3)
- [lib/std/io/formatter_private.c3](lib/std/io/formatter_private.c3)
- [lib/std/io/io.c3](lib/std/io/io.c3)
- [lib/std/io/os/chdir.c3](lib/std/io/os/chdir.c3)
- [lib/std/io/os/file_libc.c3](lib/std/io/os/file_libc.c3)
- [lib/std/io/os/file_nolibc.c3](lib/std/io/os/file_nolibc.c3)
- [lib/std/io/os/fileinfo.c3](lib/std/io/os/fileinfo.c3)
- [lib/std/io/os/getcwd.c3](lib/std/io/os/getcwd.c3)
- [lib/std/io/os/ls.c3](lib/std/io/os/ls.c3)
- [lib/std/io/os/mkdir.c3](lib/std/io/os/mkdir.c3)
- [lib/std/io/os/rmdir.c3](lib/std/io/os/rmdir.c3)
- [lib/std/io/os/rmtree.c3](lib/std/io/os/rmtree.c3)
- [lib/std/io/path.c3](lib/std/io/path.c3)
- [lib/std/io/stream.c3](lib/std/io/stream.c3)
- [lib/std/io/stream/buffer.c3](lib/std/io/stream/buffer.c3)
- [lib/std/io/stream/bytebuffer.c3](lib/std/io/stream/bytebuffer.c3)
- [lib/std/io/stream/bytereader.c3](lib/std/io/stream/bytereader.c3)
- [lib/std/io/stream/bytewriter.c3](lib/std/io/stream/bytewriter.c3)
- [lib/std/io/stream/limitreader.c3](lib/std/io/stream/limitreader.c3)
- [lib/std/io/stream/multireader.c3](lib/std/io/stream/multireader.c3)
- [lib/std/io/stream/multiwriter.c3](lib/std/io/stream/multiwriter.c3)
- [lib/std/io/stream/scanner.c3](lib/std/io/stream/scanner.c3)
- [lib/std/io/stream/teereader.c3](lib/std/io/stream/teereader.c3)
- [lib/std/libc/os/android.c3](lib/std/libc/os/android.c3)
- [lib/std/libc/os/darwin.c3](lib/std/libc/os/darwin.c3)
- [lib/std/libc/os/emscripten.c3](lib/std/libc/os/emscripten.c3)
- [lib/std/libc/os/freebsd.c3](lib/std/libc/os/freebsd.c3)
- [lib/std/libc/os/linux.c3](lib/std/libc/os/linux.c3)
- [lib/std/libc/os/netbsd.c3](lib/std/libc/os/netbsd.c3)
- [lib/std/libc/os/openbsd.c3](lib/std/libc/os/openbsd.c3)
- [lib/std/os/env.c3](lib/std/os/env.c3)
- [resources/examples/benchmarks.c3](resources/examples/benchmarks.c3)
- [test/compression/deflate_benchmark.c3](test/compression/deflate_benchmark.c3)
- [test/compression/zip_compare_7z.c3](test/compression/zip_compare_7z.c3)
- [test/test_suite/stdlib/logging.c3t](test/test_suite/stdlib/logging.c3t)
- [test/unit/stdlib/compression/deflate.c3](test/unit/stdlib/compression/deflate.c3)
- [test/unit/stdlib/compression/gzip.c3](test/unit/stdlib/compression/gzip.c3)
- [test/unit/stdlib/compression/zip.c3](test/unit/stdlib/compression/zip.c3)
- [test/unit/stdlib/core/logging.c3](test/unit/stdlib/core/logging.c3)
- [test/unit/stdlib/core/runtime.c3](test/unit/stdlib/core/runtime.c3)
- [test/unit/stdlib/io/bufferstream.c3](test/unit/stdlib/io/bufferstream.c3)
- [test/unit/stdlib/io/bytestream.c3](test/unit/stdlib/io/bytestream.c3)
- [test/unit/stdlib/io/dstringstream.c3](test/unit/stdlib/io/dstringstream.c3)
- [test/unit/stdlib/io/fileinfo.c3](test/unit/stdlib/io/fileinfo.c3)
- [test/unit/stdlib/io/partial_read.c3](test/unit/stdlib/io/partial_read.c3)
- [test/unit/stdlib/io/path.c3](test/unit/stdlib/io/path.c3)
- [test/unit/stdlib/io/printf.c3](test/unit/stdlib/io/printf.c3)
- [test/unit/stdlib/io/scanner.c3](test/unit/stdlib/io/scanner.c3)
- [test/unit/stdlib/io/varint.c3](test/unit/stdlib/io/varint.c3)

</details>



This document details the C3 standard library's input/output facilities and text formatting capabilities. It describes the stream interfaces, the non-allocating formatter system, standard I/O functions, cross-platform file system operations, and binary data utilities.

## 1. I/O System Overview

The C3 I/O system provides a flexible framework for interacting with various data sources and sinks. It is designed around stream interfaces, with standardized functions for reading and writing data, and a powerful formatting system.

### Data Flow and Component Interaction

```mermaid
flowchart TD
    subgraph "I/O System Components"
        InStream["InStream Interface (lib/std/io/stream.c3)"]
        OutStream["OutStream Interface (lib/std/io/stream.c3)"]
        Formatter["Formatter Struct (lib/std/io/formatter.c3)"]
        IO["Standard I/O Macros/Functions (lib/std/io/io.c3)"]
    end

    InStream -- "read(char[]), read_byte()" --> StreamOps["Stream Operations"]
    InStream -- "seek(long, SeekOrigin)" --> StreamOps
    InStream -- "available()" --> StreamOps
    StreamOps --> Read["read() / read_byte()"]
    StreamOps --> Seek["seek()"]
    StreamOps --> ReadHelpers["read_be_int() / read_varint()"]

    OutStream -- "write(char[]), write_byte()" --> WriteOps["Write Operations"]
    OutStream -- "flush()" --> WriteOps
    WriteOps --> Write["write() / write_byte()"]
    WriteOps --> Flush["flush()"]
    WriteOps --> WriteHelpers["write_be_int() / write_varint()"]

    Formatter -- "printf() / vprintf()" --> Print["Print to OutputFn"]
    Formatter -- "Format Specifiers" --> FormatSpec
    FormatSpec --> IntFormat["%d, %x, %b"]
    FormatSpec --> FloatFormat["%f, %e, %g, %a"]
    FormatSpec --> StringFormat["%s"]

    IO --> StdStreams["Standard Streams"]
    StdStreams --> Stdout["io::stdout()"]
    StdStreams --> Stderr["io::stderr()"]
    StdStreams --> Stdin["io::stdin()"]

    IO --> IOFunctions["I/O Functions"]
    IOFunctions --> Printf["fprintf() / printf()"]
    IOFunctions --> Readline["readline() / treadline()"]
```

Sources: [lib/std/io/io.c3:62-113](), [lib/std/io/stream.c3:9-32](), [lib/std/io/formatter.c3:65-92]()

## 2. Stream Interfaces

The I/O system is built upon two primary interfaces: `InStream` for input and `OutStream` for output. These interfaces allow polymorphic access to files, buffers, and network sockets.

### 2.1 InStream Interface
The `InStream` interface provides methods for reading data from a source.

| Method | Description |
| :--- | :--- |
| `read(char[] buffer)` | Reads data into the provided buffer. Returns number of bytes read. |
| `read_byte()` | Reads a single byte from the stream. |
| `seek(long offset, SeekOrigin whence)` | Moves the stream cursor. |
| `available()` | Returns the number of bytes available for reading. |
| `close()` | Closes the stream (optional). |
| `cursor()` | Returns the current position of the stream cursor. |
| `len()` | Returns the length of the stream (optional). |
| `size()` | Returns the size of the stream (optional). |
| `write_to(OutStream out)` | Writes the entire content of this stream to another `OutStream`. |
| `pushback_byte()` | Pushes the last read byte back onto the stream (optional). |

Sources: [lib/std/io/stream.c3:9-22](), [lib/std/io/io.c3:7-12]()

### 2.2 OutStream Interface
The `OutStream` interface defines methods for writing data to a destination.

| Method | Description |
| :--- | :--- |
| `destroy()` | Destroys the stream (optional). |
| `close()` | Closes the stream (optional). |
| `flush()` | Flushes any internal buffers to the destination. |
| `write(char[] bytes)` | Writes the provided buffer to the stream. |
| `write_byte(char c)` | Writes a single byte. |
| `read_to(InStream in)` | Reads from an `InStream` and writes to this stream. |

Sources: [lib/std/io/stream.c3:42-50]()

## 3. Formatting System

The formatting system provides `printf`-style text formatting through the `Formatter` struct. It is designed to perform formatting without mandatory heap allocations, utilizing a callback-based architecture.

### 3.1 Formatter Structure
The `Formatter` uses a callback function (`OutputFn`) to handle character output, decoupling formatting logic from the destination.

```mermaid
classDiagram
    class Formatter {
        +void* data
        +OutputFn out_fn
        +PrintFlags flags
        +int width
        +int prec
        +fault first_fault
        +init(OutputFn out_fn, void* data)
        +vprintf(String format, any[] anys) sz?
        +printf(String format, args...) sz?
        +print_with_function(Printable arg) sz?
        +print_char(char c) void?
        +out_chars(char[] s) sz?
    }
    class PrintFlags {
        +bool zeropad
        +bool left
        +bool plus
        +bool space
        +bool hash
        +bool uppercase
        +bool precision
    }
    Formatter *-- PrintFlags
```

Sources: [lib/std/io/formatter.c3:60-70](), [lib/std/io/formatter.c3:72-81](), [lib/std/io/formatter.c3:83-86]()

### 3.2 Printable Interface
Custom types can control their string representation by implementing the `Printable` interface. If a type does not implement `to_format`, the formatter can fallback to `struct_to_format` to reflectively dump struct members.

```c
interface Printable
{
    fn String to_constant_string() @optional;
    fn sz? to_format(Formatter* formatter) @optional;
}
```

The `struct_to_format` macro [lib/std/io/formatter.c3:34-53]() provides a default implementation for structs and bitstructs that do not define their own `to_format` or `to_constant_string` methods. It iterates over the struct's members and prints them, recursively calling `struct_to_format` for nested structs.

The `Object` struct from `std::collections::object` is an example of a type implementing `Printable`, providing custom formatting for its internal types (int, float, string, bool, list, map).

Sources: [lib/std/io/formatter.c3:10-14](), [lib/std/io/formatter.c3:34-53](), [lib/std/io/formatter.c3:90-121]()

## 4. File I/O and System Operations

C3 provides a `File` struct that encapsulates a `CFile` handle and implements both `InStream` and `OutStream`.

### 4.1 File Operations
Files are opened using `file::open` or `file::open_path` with standard modes (e.g., "rb", "wb"). The implementation delegates to `os::native_fopen`.

```c
fn File? open(String filename, String mode)
{
    return from_handle(os::native_fopen(filename, mode));
}
```

The `std::io::file` module provides functions for common file operations:
*   `file::open(String filename, String mode)`: Opens a file.
*   `file::open_path(Path path, String mode)`: Opens a file using a `Path` object.
*   `file::read_all(Allocator allocator, String filename)`: Reads the entire content of a file into a `char[]`.
*   `file::write_all(String filename, char[] bytes)`: Writes `bytes` to a file.
*   `file::append_all(String filename, char[] bytes)`: Appends `bytes` to a file.

Sources: [lib/std/io/os/file_libc.c3:8-16](), [lib/std/io/os/fileinfo.c3:47-51]()

### 4.2 Path Handling
The `std::io::path` module provides cross-platform path manipulation. It defines `PathWin` and `PathPosix` types, aliasing `Path` based on the target environment.

```mermaid
flowchart LR
    PathAPI["path::new(Allocator, String)"] --> Normalize["normalize(String, PathEnv)"]
    Normalize --> PathType["Path (PathWin / PathPosix)"]
    PathType -- "is_dir(), is_file(), exists()" --> FSQuery["os::native_is_dir(), os::native_is_file(), os::native_file_or_dir_exists()"]
    PathType -- "chdir(), delete()" --> FSModify["os::native_chdir(), os::native_remove()"]
    
    subgraph "Code Entities (OS Layer)"
        os::native_fopen["os::native_fopen (lib/std/io/os/file_libc.c3)"]
        os::native_remove["os::native_remove (lib/std/io/os/file_libc.c3)"]
        os::native_mkdir["os::native_mkdir (lib/std/io/os/mkdir.c3)"]
        os::native_is_file["os::native_is_file (lib/std/io/os/fileinfo.c3)"]
        os::getcwd["os::getcwd (lib/std/io/os/getcwd.c3)"]
        os::native_temp_directory["os::native_temp_directory (lib/std/io/os/temp_directory.c3)"]
    end
```

The `Path` type is an inline `String` with methods for path-specific operations like `append`, `extension`, `filename`, `parent`, `is_absolute`, etc. [lib/std/io/path.c3:8-10]()
The `PathEnv` enum [lib/std/io/path.c3:31-35]() specifies the path environment (Windows or POSIX) and determines the path separator.

Sources: [lib/std/io/path.c3:5-21](), [lib/std/io/path.c3:163-166](), [lib/std/io/os/fileinfo.c3:82-109](), [lib/std/io/path.c3:8-10](), [lib/std/io/path.c3:31-35]()

## 5. Byte Buffers and Streams

### 5.1 Specialized Readers and Writers
The library includes several specialized stream implementations for memory operations:
*   **ByteWriter**: A dynamic buffer for building byte arrays. It implements `OutStream`. [lib/std/io/stream/bytewriter.c3:4-9]()
*   **ByteReader**: A stream for reading from a fixed memory buffer. It implements `InStream`.
*   **LimitReader**: Wraps an `InStream` to limit the number of bytes that can be read.
*   **Scanner**: Provides methods for parsing formatted input from an `InStream`.
*   **ByteBuffer**: A fixed-size buffer that can act as both `InStream` and `OutStream`.

Sources: [lib/std/io/stream/bytewriter.c3:4-9]()

### 5.2 Varint and Endianness
The library provides macros for reading/writing integers in specific endianness and variable-length encodings (Varints) used in protocols like Protocol Buffers.

| Feature | Functions / Macros |
| :--- | :--- |
| **Big Endian** | `read_be_int()`, `read_be_long()`, `write_be_uint()` |
| **Little Endian** | `read_le_int()`, `write_le_short()` |
| **Varint** | `read_varint(stream, x_ptr)`, `write_varint(stream, x)` |

The `read_varint_generic` function reads a variable-length integer, handling both signed and unsigned types and checking for overflow. Similarly, `write_varint_generic` writes a variable-length integer.

Sources: [lib/std/io/stream.c3:257-288](), [lib/std/io/stream.c3:300-319]()

## 6. Directory Operations

Directory manipulation is handled through the `path` and `os` abstraction layers.

| Function | Description |
| :--- | :--- |
| `path::mkdir(path, recursive, permissions)` | Creates a directory (optionally recursive). Calls `_mkdir`. [lib/std/io/path.c3:118-125]() |
| `path::rmdir(path)` | Removes an empty directory. Calls `_rmdir`. [lib/std/io/path.c3:136-143]() |
| `path::rmtree(Path path)` | Deletes a directory and its contents recursively. [lib/std/io/path.c3:148-156]() |
| `path::ls(Allocator, Path dir, ...)` | Lists contents of a directory into a `PathList`. [lib/std/io/path.c3:95-101]() |
| `path::cwd(Allocator)` | Gets the current working directory. [lib/std/io/path.c3:23-29]() |
| `path::chdir(path)` | Changes the current working directory. [lib/std/io/path.c3:47-56]() |
| `path::temp_directory(Allocator)` | Returns the system's temporary directory. [lib/std/io/path.c3:58]() |
| `path::home_directory(Allocator)` | Returns the user's home directory. [lib/std/io/path.c3:59]() |
| `path::is_dir(Path path)` | Checks if a path is a directory. [lib/std/io/path.c3:37]() |
| `path::is_file(Path path)` | Checks if a path is a file. [lib/std/io/path.c3:38]() |
| `path::exists(Path path)` | Checks if a path exists. [lib/std/io/path.c3:40]()

Sources: [lib/std/io/path.c3:95-101](), [lib/std/io/path.c3:118-125](), [lib/std/io/path.c3:136-143](), [lib/std/io/path.c3:23-29](), [lib/std/io/path.c3:148-156](), [lib/std/io/path.c3:47-56](), [lib/std/io/path.c3:58-70](), [lib/std/io/path.c3:37-40]()

## 7. Logging

The `std::core::log` module provides a flexible logging system with configurable priorities, categories, and output targets.

### 7.1 Log Categories and Priorities
Logging messages are associated with a `LogCategory` [lib/std/core/logging.c3:8]() and a `LogPriority` [lib/std/core/logging.c3:46-54]().
`LogCategory` allows filtering and labeling output, with predefined categories like `CATEGORY_APPLICATION`, `CATEGORY_SYSTEM`, `CATEGORY_ERROR`, etc., and a range for custom application-specific categories. [lib/std/core/logging.c3:17-35]()
`LogPriority` defines the severity of a message, from `VERBOSE` to `CRITICAL`. [lib/std/core/logging.c3:46-54]()

### 7.2 Logger Interface
The `Logger` interface [lib/std/core/logging.c3:60-75]() defines how log messages are handled. Users can implement this interface and register their custom logger using `set_logger`.

```c
interface Logger
{
    fn void log(LogPriority priority, LogCategory category, LogTag tag, String file, String function, int line, String fmt, any[] args);
}
```

### 7.3 Logging Macros and Scopes
Convenience macros are provided for logging at different priority levels: `verbose`, `debug`, `info`, `warn`, `error`, `critical`. [lib/std/core/logging.c3:84-89]()
The `@category_scope` macro [lib/std/core/logging.c3:91-101]() temporarily changes the default log category for a block of code, while `@tag_scope` [lib/std/core/logging.c3:104-117]() sets a temporary `LogTag` for correlation.

Sources: [lib/std/core/logging.c3:8](), [lib/std/core/logging.c3:46-54](), [lib/std/core/logging.c3:17-35](), [lib/std/core/logging.c3:60-75](), [lib/std/core/logging.c3:84-89](), [lib/std/core/logging.c3:91-101](), [lib/std/core/logging.c3:104-117]()

---

# Page: Math Functions

# Math Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/types.c3](lib/std/core/types.c3)
- [lib/std/core/values.c3](lib/std/core/values.c3)
- [lib/std/libc/libc_extra.c3](lib/std/libc/libc_extra.c3)
- [lib/std/math/bigint.c3](lib/std/math/bigint.c3)
- [lib/std/math/complex.c3](lib/std/math/complex.c3)
- [lib/std/math/distributions.c3](lib/std/math/distributions.c3)
- [lib/std/math/distributions_private.c3](lib/std/math/distributions_private.c3)
- [lib/std/math/easing.c3](lib/std/math/easing.c3)
- [lib/std/math/math.c3](lib/std/math/math.c3)
- [lib/std/math/matrix.c3](lib/std/math/matrix.c3)
- [lib/std/math/quaternion.c3](lib/std/math/quaternion.c3)
- [lib/std/math/random/math.lcg.c3](lib/std/math/random/math.lcg.c3)
- [lib/std/math/random/math.mcg.c3](lib/std/math/random/math.mcg.c3)
- [lib/std/math/random/math.msws.c3](lib/std/math/random/math.msws.c3)
- [lib/std/math/random/math.pcg.c3](lib/std/math/random/math.pcg.c3)
- [lib/std/math/random/math.seeder.c3](lib/std/math/random/math.seeder.c3)
- [lib/std/math/random/math.sfc.c3](lib/std/math/random/math.sfc.c3)
- [lib/std/math/random/math.simple_random.c3](lib/std/math/random/math.simple_random.c3)
- [lib/std/math/vector.c3](lib/std/math/vector.c3)
- [lib/std/math/vector_private.c3](lib/std/math/vector_private.c3)
- [lib/std/net/url.c3](lib/std/net/url.c3)
- [lib/std/net/url_encoding.c3](lib/std/net/url_encoding.c3)
- [lib/std/sort/binarysearch.c3](lib/std/sort/binarysearch.c3)
- [lib/std/sort/countingsort.c3](lib/std/sort/countingsort.c3)
- [lib/std/sort/insertionsort.c3](lib/std/sort/insertionsort.c3)
- [lib/std/sort/quicksort.c3](lib/std/sort/quicksort.c3)
- [lib/std/sort/sort.c3](lib/std/sort/sort.c3)
- [lib/std/sort/sorted.c3](lib/std/sort/sorted.c3)
- [lib/std/time/format.c3](lib/std/time/format.c3)
- [lib/std/time/os/time_win32.c3](lib/std/time/os/time_win32.c3)
- [test/test_suite/define/aliased_consts.c3t](test/test_suite/define/aliased_consts.c3t)
- [test/test_suite/enumerations/enum_with_bad_overload.c3](test/test_suite/enumerations/enum_with_bad_overload.c3)
- [test/unit/stdlib/math/bigint.c3](test/unit/stdlib/math/bigint.c3)
- [test/unit/stdlib/math/distributions.c3](test/unit/stdlib/math/distributions.c3)
- [test/unit/stdlib/math/math.c3](test/unit/stdlib/math/math.c3)
- [test/unit/stdlib/math/math_vector.c3](test/unit/stdlib/math/math_vector.c3)
- [test/unit/stdlib/math/matrix.c3](test/unit/stdlib/math/matrix.c3)
- [test/unit/stdlib/math/quaternion.c3](test/unit/stdlib/math/quaternion.c3)
- [test/unit/stdlib/net/url.c3](test/unit/stdlib/net/url.c3)
- [test/unit/stdlib/time/format.c3](test/unit/stdlib/time/format.c3)

</details>



The C3 standard library provides a comprehensive suite of mathematical utilities in the `std::math` module and its submodules. These include scalar/vector arithmetic, matrix/quaternion transformations, arbitrary-precision integers, random number generation, and sorting algorithms.

## Overview

The math library is organized into several modules that bridge low-level hardware intrinsics with high-level geometric and numerical operations.

Title: Math Library Module Hierarchy
```mermaid
graph TD
    subgraph "std::math Namespace"
        Core["std::math (math.c3)"]
        BigInt["std::math::bigint"]
        Complex["std::math::complex"]
        Matrix["std::math::matrix"]
        Quat["std::math::quaternion"]
        Random["std::math::random"]
        Shapes["std::math::shapes"]
    end

    subgraph "Utilities"
        Sort["std::sort"]
    end

    Core --> Matrix
    Core --> Quat
    Core --> Complex
    Random --> BigInt
```

Sources: [lib/std/math/math.c3:4-7](), [lib/std/math/bigint.c3:4-5]()

## Core Scalar and Vector Math

The `std::math` module defines fundamental constants and provides macros that dispatch to either C standard library functions or compiler builtins.

### Mathematical Constants
The library defines high-precision constants for both `double` and `float` types, as well as epsilon values for vector comparisons.

| Constant | Code Entity | Value (Approx) |
| :--- | :--- | :--- |
| $\pi$ | `PI` | 3.14159265... |
| $\tau$ ($2\pi$) | `TAU` / `TWO_PI` | 6.28318530... |
| $e$ | `E` | 2.71828182... |
| $\sqrt{2}$ | `SQRT2` | 1.41421356... |
| $\ln(2)$ | `LN2` | 0.69314718... |
| Float Epsilon | `FLOAT_EPSILON` | 1.19209e-07 |

Sources: [lib/std/math/math.c3:11-61]()

### Basic Operations
Most functions use C3's macro system to support type promotion and vectorization. For instance, `abs(x)` dispatches to the `$$abs` builtin, supporting both scalars and vectors.

```c
// Scalar absolute value
int x = math::abs(-5); 
// Vector absolute value
int[<3>] v = math::abs((int[<3>]){-1, -2, -3}); 
```

Trigonometric functions like `sincos(x)` return a vector containing both sine and cosine, optimized for hardware that provides these simultaneously.

Sources: [lib/std/math/math.c3:92-94](), [lib/std/math/math.c3:214-224](), [test/unit/stdlib/math/math.c3:43-67]()

## Linear Algebra: Matrix and Quaternion

The `std::math::matrix` and `std::math::quaternion` modules provide the foundation for 3D graphics and physics.

### Matrix Operations
Matrices are defined as generic structs `Matrix2x2{Real}`, `Matrix3x3{Real}`, and `Matrix4x4{Real}`. The library provides common aliases like `Matrix4` (double) and `Matrix4f` (float).

Title: Matrix Struct and Operation Mapping
```mermaid
classDiagram
    class Matrix4x4 {
        +Real[16] m
        +to_format(Formatter* f)
        +mul(Matrix4x4 b)
        +transpose()
        +determinant()
        +adjoint()
    }
    class Matrix3x3 {
        +Real[9] m
        +apply(Real[3] vec)
    }
    class MatrixConstants {
        +IDENTITY4
        +IDENTITY3
    }
    Matrix4x4 ..> MatrixConstants : uses
    Matrix3x3 ..> MatrixConstants : uses
```

Key transformation functions found in `std::math::matrix`:
- **Projection**: `perspective`, `ortho`, and `frustum` for camera setups.
- **View**: `look_at` for orientation.
- **Arithmetic**: Overloaded operators for `*` (matrix multiplication via `$$matrix_mul`), `+`, and `-`.

Sources: [test/unit/stdlib/math/matrix.c3:6-9](), [test/unit/stdlib/math/matrix.c3:18-22](), [test/unit/stdlib/math/matrix.c3:35-38](), [test/unit/stdlib/math/matrix.c3:56-58](), [test/unit/stdlib/math/matrix.c3:78-81](), [test/unit/stdlib/math/matrix.c3:104-106](), [test/unit/stdlib/math/matrix.c3:135-138](), [test/unit/stdlib/math/matrix.c3:174-177]()

## Arbitrary Precision: BigInt

The `std::math::bigint` module provides a `BigInt` struct capable of handling integers larger than 128 bits. It uses an internal array of `uint` to store the value.

### Implementation Details
The `BigInt` struct is defined with a fixed-size array `data` of `uint`s, with its maximum length `MAX_LEN` set to `BIT_SIZE / 32` [lib/std/math/bigint.c3:14](). `BIT_SIZE` is 8192, allowing it to store numbers up to 8192 bits. The `len` field tracks the actual number of `uint`s used.

- **Initialization**: `from_int` and `init` methods convert standard integer types (`int128`, `uint128`) into `BigInt` [lib/std/math/bigint.c3:27-65](). `init_with_array` allows direct initialization from an array of `uint`s [lib/std/math/bigint.c3:70-91]().
- **Radix Support**: `init_string_radix` parses string representations of numbers in a given base (radix) into a `BigInt` [lib/std/math/bigint.c3:93-131]().
- **Arithmetic**: Overloaded operators (`+`, `-`, `*`) and corresponding `add_this`, `sub_this`, `mult_this` methods provide in-place arithmetic operations [lib/std/math/bigint.c3:138-142](), [lib/std/math/bigint.c3:180-184](), [lib/std/math/bigint.c3:277-281]().
- **Negation**: The `negate` method performs two's complement negation [lib/std/math/bigint.c3:245-273]().
- **Bit Counting**: `bitcount` returns the number of bits required to represent the `BigInt` [lib/std/math/bigint.c3:309-323]().

```c
BigInt a = bigint::from_int(1000000);
BigInt b = bigint::from_int(2000000);
BigInt c = a * b; // Uses BigInt.mult operator
```

Sources: [lib/std/math/bigint.c3:14](), [lib/std/math/bigint.c3:27-65](), [lib/std/math/bigint.c3:70-91](), [lib/std/math/bigint.c3:93-131](), [lib/std/math/bigint.c3:138-142](), [lib/std/math/bigint.c3:180-184](), [lib/std/math/bigint.c3:245-273](), [lib/std/math/bigint.c3:277-281](), [lib/std/math/bigint.c3:309-323]()

## Random Number Generation

The `std::math::random` module provides several generators and a robust seeding mechanism.

### Generators and Seeding
C3 implements multiple PRNG algorithms including PCG, SFC, and LCG. The seeding process uses environmental entropy.

Title: Entropy and Seeding Data Flow
```mermaid
graph LR
    subgraph "Entropy Sources"
        T["$$TIME"]
        Addr["malloc(1) address"]
        AddrRef["&addr"]
        EntropyFnRef["&entropy"]
        RandomInt["static random_int"]
        ClockNow["clock::now()"]
        DStringInitRef["&DString.init"]
        MemRef["mem (allocator)"]
    end
    
    subgraph "Seeding Logic"
        EntropyFn["entropy()"]
        MakeSeedMacro["make_seed($Type, char[] input)"]
        SeederFn["seeder(char[] input, char[] out_buffer)"]
        MixConstants["ODD_PHI64, MUL_MCG64, MUL_LCG64"]
    end
    
    T --> EntropyFn
    Addr --> EntropyFn
    AddrRef --> EntropyFn
    EntropyFnRef --> EntropyFn
    RandomInt --> EntropyFn
    ClockNow --> EntropyFn
    DStringInitRef --> EntropyFn
    MemRef --> EntropyFn

    EntropyFn --> SeederFn : provides char[8*4] entropy data
    MakeSeedMacro --> SeederFn : calls seeder with input and output buffer
    MixConstants --> SeederFn : used in mixing algorithm
    SeederFn --> Result["Seed Buffer (e.g., $Type)"]
```

The `entropy()` function gathers various system-dependent values to create a robust seed. These include the current time (`$$TIME`), memory addresses (`malloc(1)` and function pointers), a static counter (`random_int`), and the current clock time (`clock::now()`). This data is then hashed and combined to produce a `char[8 * 4]` array, which serves as the input for the `seeder` function.

The `seeder` function takes this entropy input and an output buffer. It initializes the output buffer with `ODD_PHI64` and then iteratively mixes the input bytes using `MUL_LCG64` and `MUL_MCG64` constants, performing XOR shifts to thoroughly scramble the seed. This process ensures that even small changes in the input entropy result in significantly different seeds.

Sources: [lib/std/math/random/math.seeder.c3:4-21](), [lib/std/math/random/math.seeder.c3:75-92]()

## Sorting and Searching

The `std::sort` module provides generic sorting algorithms implemented as macros to allow compile-time specialization.

### Sorting Algorithms
1.  **Quicksort**: The primary sorting macro `quicksort(list, cmp, context)`. It uses an iterative implementation with a manual stack to avoid recursion depth issues. The `qsort` function [lib/std/sort/quicksort.c3:56-88]() implements the core logic, utilizing a `StackElementItem` [lib/std/sort/quicksort.c3:47-50]() to manage partitions. The actual partitioning is handled by the `@partition` macro [lib/std/sort/quicksort.c3:120-156]().
2.  **Countingsort**: Optimized for integer-like keys using byte-wise passes. The `countingsort` macro [lib/std/sort/countingsort.c3:10-19]() dispatches to the internal `csort` function [lib/std/sort/countingsort.c3:70-75](), which uses `Counts`, `Ranges`, and `Indexs` arrays [lib/std/sort/countingsort.c3:47-49]() to manage the counting process. It can fall back to `insertionsort_indexed` for smaller sub-arrays [lib/std/sort/countingsort.c3:201-208]().
3.  **Insertionsort**: Used for small sub-arrays (typically < 32 elements) within hybrid sorting strategies. The `insertionsort_indexed` macro [lib/std/sort/countingsort.c3:21-30]() calls the internal `isort` function.

Title: Quicksort Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant SortMacro as std::sort::quicksort
    participant QSortFn as std::sort::qsort
    participant Partition as std::sort::@partition
    participant Cmp as ComparisonFn

    User->>SortMacro: quicksort(my_slice)
    SortMacro->>QSortFn: call specialized qsort
    loop While stack not empty
        QSortFn->>Partition: @partition(list, l, h)
        Partition->>Cmp: compare elements
        Cmp-->>Partition: result
        Partition-->>QSortFn: pivot index
    end
```

Sources: [lib/std/sort/quicksort.c3:11-20](), [lib/std/sort/quicksort.c3:47-50](), [lib/std/sort/quicksort.c3:56-88](), [lib/std/sort/quicksort.c3:120-156](), [lib/std/sort/countingsort.c3:10-19](), [lib/std/sort/countingsort.c3:21-30](), [lib/std/sort/countingsort.c3:47-49](), [lib/std/sort/countingsort.c3:70-75](), [lib/std/sort/countingsort.c3:201-208]()

### Binary Search
The module also provides `binarysearch` for efficient lookup in sorted collections. This macro [lib/std/sort/binarysearch.c3:12-17]() dispatches to the internal `_binarysearch` function [lib/std/sort/binarysearch.c3:19-97](), which implements the standard binary search algorithm. It supports custom comparison functions and contexts.

Sources: [lib/std/sort/binarysearch.c3:1-10](), [lib/std/sort/binarysearch.c3:12-17](), [lib/std/sort/binarysearch.c3:19-97]()

---

# Page: Networking

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/allocators/backed_arena_allocator.c3](lib/std/core/allocators/backed_arena_allocator.c3)
- [lib/std/core/allocators/vmem.c3](lib/std/core/allocators/vmem.c3)
- [lib/std/core/mem_mempool.c3](lib/std/core/mem_mempool.c3)
- [lib/std/core/sanitizer/asan.c3](lib/std/core/sanitizer/asan.c3)
- [lib/std/core/sanitizer/sanitizer.c3](lib/std/core/sanitizer/sanitizer.c3)
- [lib/std/core/sanitizer/tsan.c3](lib/std/core/sanitizer/tsan.c3)
- [lib/std/net/inetaddr.c3](lib/std/net/inetaddr.c3)
- [lib/std/net/net.c3](lib/std/net/net.c3)
- [lib/std/net/os/common.c3](lib/std/net/os/common.c3)
- [lib/std/net/os/darwin.c3](lib/std/net/os/darwin.c3)
- [lib/std/net/os/freebsd.c3](lib/std/net/os/freebsd.c3)
- [lib/std/net/os/linux.c3](lib/std/net/os/linux.c3)
- [lib/std/net/os/netbsd.c3](lib/std/net/os/netbsd.c3)
- [lib/std/net/os/openbsd.c3](lib/std/net/os/openbsd.c3)
- [lib/std/net/os/posix.c3](lib/std/net/os/posix.c3)
- [lib/std/net/os/win32.c3](lib/std/net/os/win32.c3)
- [lib/std/net/socket.c3](lib/std/net/socket.c3)
- [lib/std/net/socket_private.c3](lib/std/net/socket_private.c3)
- [lib/std/net/tcp.c3](lib/std/net/tcp.c3)
- [lib/std/net/udp.c3](lib/std/net/udp.c3)
- [lib/std/os/win32/wsa.c3](lib/std/os/win32/wsa.c3)
- [lib/std/threads/fixed_pool.c3](lib/std/threads/fixed_pool.c3)
- [lib/std/threads/pool.c3](lib/std/threads/pool.c3)
- [lib/std/threads/threadpool.c3](lib/std/threads/threadpool.c3)
- [resources/examples/http_server.c3](resources/examples/http_server.c3)
- [test/unit/stdlib/core/mem_mempool.c3](test/unit/stdlib/core/mem_mempool.c3)
- [test/unit/stdlib/net/inetaddr.c3](test/unit/stdlib/net/inetaddr.c3)
- [test/unit/stdlib/net/socket_address.c3](test/unit/stdlib/net/socket_address.c3)

</details>



This document covers the networking capabilities of the C3 standard library, which provides cross-platform socket-based communication. The networking system is designed to support both high-level protocol operations (TCP, UDP) and low-level socket manipulations, with a consistent interface across different operating systems.

## Overview

The C3 networking library resides in the `std::net` module and its submodules. It provides abstractions for socket-based communication that work uniformly across Windows, Linux, macOS, and other POSIX-compliant systems. The library implements stream-based interfaces for I/O operations, making network communication composable with other I/O systems in the standard library.

```mermaid
graph TD
    subgraph "Networking Library Structure"
        StdNet["std::net"]
        StdNetTcp["std::net::tcp"]
        StdNetUdp["std::net::udp"]
        StdNetOs["std::net::os"]
        StdNetUrl["std::net::url"]
        
        StdNet --> StdNetTcp
        StdNet --> StdNetUdp
        StdNet --> StdNetOs
        StdNet --> StdNetUrl
        
        StdNetOs --> Win32["std::net::os::win32"]
        StdNetOs --> Posix["std::net::os::posix"]
        StdNetOs --> Linux["std::net::os::linux"]
        StdNetOs --> Darwin["std::net::os::darwin"]
        StdNetOs --> OpenBSD["std::net::os::openbsd"]
    end
```

Sources: [lib/std/net/net.c3](), [lib/std/net/tcp.c3:1](), [lib/std/net/udp.c3](), [lib/std/net/os/win32.c3:1](), [lib/std/net/os/posix.c3:1](), [lib/std/net/os/linux.c3](), [lib/std/net/os/darwin.c3](), [lib/std/net/os/openbsd.c3](), [lib/std/net/url.c3]()

## Socket Architecture

The core of the networking system is the `Socket` struct, which provides a platform-independent interface for network communication. Internally, the library adapts this interface to platform-specific socket APIs through conditional compilation and platform-specific modules.

### Core Socket Type

The `Socket` struct implements both `InStream` and `OutStream` interfaces, allowing it to be used with the general I/O system of the C3 standard library.

```mermaid
classDiagram
    class Socket {
        NativeSocket sock
        Socklen_t addrlen
        char[128] addr_storage
        read(char[] bytes) sz?
        write(char[] bytes) sz?
        close() void?
        peek(char[] bytes) sz?
        shutdown(SocketShutdownHow how) void?
    }
    
    class InStream {
        <<interface>>
    }
    
    class OutStream {
        <<interface>>
    }
    
    Socket ..|> InStream
    Socket ..|> OutStream
```

Sources: [lib/std/net/socket.c3:4-11](), [lib/std/net/socket.c3:151-160](), [lib/std/net/socket.c3:164-173](), [lib/std/net/socket.c3:181-184](), [lib/std/net/socket.c3:187-195](), [lib/std/net/socket.c3:204-210]()

The `NativeSocket` type is platform-specific:
- On Windows, it is an alias for `Win32_SOCKET` [lib/std/net/os/win32.c3:17]().
- On POSIX systems, it is an alias for `Fd` (File Descriptor) [lib/std/net/os/posix.c3:7]().

### Platform Abstraction

The networking library uses conditional compilation (e.g., `$if env::WIN32`) to provide platform-specific implementations while maintaining a consistent API.

```mermaid
graph TD
    subgraph "Socket Abstraction Layer"
        Socket["Socket struct (socket.c3)"]
        NativeSocket["NativeSocket (os/posix.c3 or os/win32.c3)"]
        
        Socket --> NativeSocket
        
        NativeSocket -- "POSIX" --> libc_recv["libc::recv (POSIX)"]
        NativeSocket -- "Win32" --> libc_recv_win32["libc::recv (Win32)"]
    end
```

Sources: [lib/std/net/socket.c3:151-157](), [lib/std/net/socket.c3:165-171](), [lib/std/net/os/posix.c3:7](), [lib/std/net/os/win32.c3:17]()

## Socket Operations

The library provides various socket operations for establishing connections, sending/receiving data, and managing socket behavior.

### Connection and Binding

The library provides high-level functions for establishing connections:

- For TCP: `tcp::connect()`, `tcp::listen()`, `tcp::accept()` [lib/std/net/tcp.c3:13-58]().
- For UDP: `udp::connect()` [lib/std/net/udp.c3:13]().

Behind these high-level functions are lower-level operations that handle address resolution and socket manipulation. The `std::net::@loop_over_addresses` macro [lib/std/net/socket.c3:34-47]() is used to iterate through potential addresses returned by `addrinfo` and attempt to create and bind sockets.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TCP as "std::net::tcp"
    participant Net as "std::net"
    participant NetOS as "std::net::os"
    
    App->>TCP: listen(host, port, backlog)
    TCP->>Net: addrinfo(host, port, ...)
    Net->>NetOS: getaddrinfo()
    NetOS-->>Net: AddrInfo* (linked list)
    Net-->>TCP: AddrInfo*
    TCP->>Net: @loop_over_addresses(ai; ...)
    loop For each AddrInfo* in list
        TCP->>NetOS: socket(ai.ai_family, ai.ai_socktype, ai.ai_protocol)
        TCP->>Net: apply_sockoptions(sockfd, options)
        TCP->>NetOS: bind(sockfd, ai.ai_addr, ai.ai_addrlen)
        TCP->>NetOS: listen(sockfd, backlog)
        alt If successful
            TCP-->>App: TcpServerSocket (new_socket(sockfd, ai))
            break Loop ends
        end
    end
    alt If no successful connection
        TCP-->>App: fault (os::socket_error())
    end
```

Sources: [lib/std/net/tcp.c3:41-72](), [lib/std/net/socket.c3:34-47](), [lib/std/net/socket_private.c3:8-12](), [lib/std/net/inetaddr.c3:257-270]()

### Socket Options

Sockets can be configured with various options that control their behavior via `Socket.set_option` [lib/std/net/socket.c3:135-140]().

| Option | Description |
|--------|-------------|
| `REUSEADDR` | Allow reuse of local addresses [lib/std/net/socket.c3:115]() |
| `REUSEPORT` | Allow multiple sockets to bind to same port (Non-Win32) [lib/std/net/socket.c3:116]() |
| `KEEPALIVE` | Keep connections alive with periodic transmissions [lib/std/net/socket.c3:117]() |
| `BROADCAST` | Allow sending broadcast messages [lib/std/net/socket.c3:118]() |
| `OOBINLINE` | Place out-of-band data in the normal data stream [lib/std/net/socket.c3:119]() |
| `DONTROUTE` | Send without using routing tables [lib/std/net/socket.c3:120]() |

Sources: [lib/std/net/socket.c3:113-121](), [lib/std/net/socket.c3:135-140]()

### Polling

The library includes a polling mechanism to wait for events on one or more sockets using the `Poll` struct and `poll()` function [lib/std/net/socket.c3:74-87](). The `PollSubscribe` and `PollEvent` enums define the types of events to subscribe to and the events that occurred, respectively [lib/std/net/socket.c3:51-72]().

Sources: [lib/std/net/socket.c3:51-87]()

## Protocol Support

### TCP

TCP (Transmission Control Protocol) support includes client and server implementations. A notable feature is `TcpSocketPair`, which creates a connected pair of TCP sockets for local inter-process or inter-thread communication [lib/std/net/tcp.c3:78-120](). This is implemented differently on Windows (using a listening socket and connect/accept) versus POSIX (using `socketpair`).

Sources: [lib/std/net/tcp.c3:78-120]()

### UDP

The `std::net::udp` module provides functionality for User Datagram Protocol (UDP) sockets. The `udp::connect` function [lib/std/net/udp.c3:13]() is used to create a UDP socket and connect it to a specific remote address.

Sources: [lib/std/net/udp.c3:13]()

### URL Handling and Encoding

The `std::net::url` module provides robust URL parsing, manipulation, and encoding/decoding capabilities. The `Url` struct [lib/std/net/url.c3:29-41]() represents a parsed URL, breaking it down into components like scheme, host, port, username, password, path, query, and fragment.

- `Url.parse()` and `Url.tparse()`: Parse a URL string into a `Url` struct [lib/std/net/url.c3:50-175]() (not shown in provided files).
- `Url.to_string()`: Re-assembles the `Url` struct into a properly encoded URL string [lib/std/net/url.c3:241-244]() (not shown in provided files).
- `UrlQueryValues`: A utility struct for managing URL query parameters, including parsing and encoding [lib/std/net/url.c3:249-253]() (not shown in provided files).
- `url_encode()` and `url_decode()`: Functions for percent-encoding and decoding URL components [lib/std/net/url_encoding.c3:10-100]() (not shown in provided files).

```mermaid
graph TD
    UrlString["URL String"] --> ParseUrl["Url.parse()"]
    ParseUrl --> UrlStruct["Url struct"]
    UrlStruct --> ToFormat["Url.to_format()"]
    ToFormat --> EncodedUrlString["Encoded URL String"]

    UrlStruct -- "Query String" --> ParseQuery["UrlQueryValues.parse_query()"]
    ParseQuery --> QueryMap["UrlQueryValues (HashMap)"]
    QueryMap --> ToQueryString["UrlQueryValues.to_string()"]
    ToQueryString --> EncodedQueryString["Encoded Query String"]

    subgraph "Encoding/Decoding"
        RawString["Raw String"] --> Encode["url_encode()"]
        Encode --> PercentEncoded["Percent-Encoded String"]
        PercentEncoded --> Decode["url_decode()"]
        Decode --> RawString
    end
```

Sources: [lib/std/net/url.c3:29-41]() (not shown in provided files), [lib/std/net/url.c3:50-175]() (not shown in provided files), [lib/std/net/url.c3:241-244]() (not shown in provided files), [lib/std/net/url.c3:249-253]() (not shown in provided files), [lib/std/net/url_encoding.c3:10-100]() (not shown in provided files)

## IP Addressing

The `InetAddress` struct [lib/std/net/inetaddr.c3:11-43]() provides a unified representation for both IPv4 and IPv6 addresses. It includes methods for parsing string representations and checking address properties (e.g., loopback, multicast).

- `ipv4_from_str()`: Parses an IPv4 string (e.g., "127.0.0.1") into an `InetAddress` [lib/std/net/inetaddr.c3:122-155]().
- `ipv6_from_str()`: Parses an IPv6 string (e.g., "::1") into an `InetAddress` [lib/std/net/inetaddr.c3:68-120]().
- `InetAddress.to_format()`: Formats an `InetAddress` into its string representation [lib/std/net/inetaddr.c3:47-56]().
- `InetAddress.is_loopback()`, `is_any_local()`, `is_link_local()`, `is_site_local()`, `is_multicast()`: Methods to check various properties of an IP address [lib/std/net/inetaddr.c3:157-252]().

```mermaid
graph TD
    IPString["IP Address String"] --> ParseIPv4["ipv4_from_str(String)"]
    IPString --> ParseIPv6["ipv6_from_str(String)"]
    ParseIPv4 --> InetAddr["InetAddress struct"]
    ParseIPv6 --> InetAddr

    InetAddr -- "Property Check" --> IsLoopback["is_loopback()"]
    InetAddr -- "Property Check" --> IsMulticast["is_multicast()"]
    InetAddr -- "Formatting" --> ToFormat["to_format()"]
    ToFormat --> FormattedIPString["Formatted IP String"]
```

Sources: [lib/std/net/inetaddr.c3:11-43](), [lib/std/net/inetaddr.c3:47-56](), [lib/std/net/inetaddr.c3:68-120](), [lib/std/net/inetaddr.c3:122-155](), [lib/std/net/inetaddr.c3:157-252](), [test/unit/stdlib/net/inetaddr.c3:4-161]()

## Platform-specific Considerations

### Windows (Win32)
Windows requires explicit initialization of the Winsock library via `WSAStartup`. The C3 standard library handles this automatically in networking calls using the `os::start_wsa()` macro [lib/std/net/os/win32.c3:31-43](). It also maps `WSAError` codes to standard C3 networking faults [lib/std/net/os/win32.c3:93-116]().

Sources: [lib/std/net/os/win32.c3:31-43](), [lib/std/net/os/win32.c3:93-116]()

### POSIX (Linux/macOS/OpenBSD)
On POSIX systems, socket errors are retrieved via `libc::errno()` and converted to C3 faults in `os::socket_error()` [lib/std/net/os/posix.c3:55-60](). Non-blocking mode is toggled using `fcntl` with `O_NONBLOCK` [lib/std/net/os/posix.c3:81-99]().

Sources: [lib/std/net/os/posix.c3:55-60](), [lib/std/net/os/posix.c3:81-99]()

## HTTP Server Example

The `http_server.c3` example demonstrates a multi-threaded server using `TcpServerSocket`, `TcpSocket`, and a `FixedThreadPool` [resources/examples/http_server.c3:166-170](). It handles incoming HTTP requests, parses them, and sends back responses.

```mermaid
graph LR
    Server["TcpServerSocket (tcp::listen)"] --> Accept["tcp::accept"]
    Accept --> WorkQueue["g_work_queue.push"]
    WorkQueue --> WorkerThread["worker_thread_main"]
    WorkerThread --> ProcessRequest["process_request_task"]
    ProcessRequest --> Logic["handle_request_logic"]
    Logic --> Read["conn.read"]
    Logic --> Parse["parse_http_request"]
    Logic --> Send["conn.write"]
```

Sources: [resources/examples/http_server.c3:166-170](), [resources/examples/http_server.c3:87-90]()

---

# Page: Concurrency and Threading

# Concurrency and Threading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/atomic.c3](lib/std/atomic.c3)
- [lib/std/compression/qoi.c3](lib/std/compression/qoi.c3)
- [lib/std/net/os/freebsd.c3](lib/std/net/os/freebsd.c3)
- [lib/std/net/os/netbsd.c3](lib/std/net/os/netbsd.c3)
- [lib/std/net/os/openbsd.c3](lib/std/net/os/openbsd.c3)
- [lib/std/os/posix/files.c3](lib/std/os/posix/files.c3)
- [lib/std/os/posix/threads.c3](lib/std/os/posix/threads.c3)
- [lib/std/os/win32/process.c3](lib/std/os/win32/process.c3)
- [lib/std/threads/buffered_channel.c3](lib/std/threads/buffered_channel.c3)
- [lib/std/threads/fixed_pool.c3](lib/std/threads/fixed_pool.c3)
- [lib/std/threads/os/thread_none.c3](lib/std/threads/os/thread_none.c3)
- [lib/std/threads/os/thread_posix.c3](lib/std/threads/os/thread_posix.c3)
- [lib/std/threads/os/thread_win32.c3](lib/std/threads/os/thread_win32.c3)
- [lib/std/threads/pool.c3](lib/std/threads/pool.c3)
- [lib/std/threads/thread.c3](lib/std/threads/thread.c3)
- [lib/std/threads/threadgroup.c3](lib/std/threads/threadgroup.c3)
- [lib/std/threads/threadpool.c3](lib/std/threads/threadpool.c3)
- [lib/std/threads/unbounded_channel.c3](lib/std/threads/unbounded_channel.c3)
- [lib/std/threads/unbuffered_channel.c3](lib/std/threads/unbuffered_channel.c3)
- [resources/examples/http_server.c3](resources/examples/http_server.c3)
- [resources/examples/nolibc-freebsd/hello_world.c3](resources/examples/nolibc-freebsd/hello_world.c3)
- [resources/testfragments/diagnostic.c3](resources/testfragments/diagnostic.c3)
- [src/utils/cpus.c](src/utils/cpus.c)
- [test/test_suite/initialize/initialize_finalize.c3t](test/test_suite/initialize/initialize_finalize.c3t)
- [test/unit/stdlib/atomic.c3](test/unit/stdlib/atomic.c3)
- [test/unit/stdlib/atomic_types.c3](test/unit/stdlib/atomic_types.c3)
- [test/unit/stdlib/compression/qoi.c3](test/unit/stdlib/compression/qoi.c3)
- [test/unit/stdlib/net/socket_address.c3](test/unit/stdlib/net/socket_address.c3)
- [test/unit/stdlib/threads/channel.c3](test/unit/stdlib/threads/channel.c3)
- [test/unit/stdlib/threads/mutex.c3](test/unit/stdlib/threads/mutex.c3)
- [test/unit/stdlib/threads/simple_thread.c3](test/unit/stdlib/threads/simple_thread.c3)
- [test/unit/stdlib/threads/threadpool.c3](test/unit/stdlib/threads/threadpool.c3)

</details>



This document details the concurrency and threading capabilities in the C3 standard library. It covers the core threading primitives, synchronization mechanisms, and platform-specific implementations that enable multi-threaded programming in C3.

## Overview

The C3 threading system provides a cross-platform API through the `std::thread` module, implemented with platform-specific backends for POSIX systems (Linux, macOS, BSD, Android) and Windows. The system is designed with a layered architecture where platform-independent types wrap native implementations.

**Thread API Architecture**

```mermaid
classDiagram
    class Thread {
        "create(&thread, ThreadFn, void*, ThreadSettings)"
        "detach(thread)"
        "join(thread)"
        "equals(thread, Thread)"
        "set_priority(thread, ThreadPriority)"
    }

    class Mutex {
        "init(&mutex)"
        "destroy(&mutex)"
        "lock(&mutex)"
        "unlock(&mutex)"
        "try_lock(&mutex)"
    }

    class ConditionVariable {
        "init(&cond)"
        "destroy(&cond)"
        "signal(&cond)"
        "broadcast(&cond)"
        "wait(&cond, Mutex*)"
        "wait_timeout(&cond, Mutex*, Duration)"
        "wait_until(&cond, Mutex*, Time)"
    }

    class OnceFlag {
        "call(&flag, OnceFn)"
    }

    Thread -- NativeThread : "wraps (typedef/inline)"
    Mutex -- NativeMutex : "wraps (typedef)"
    ConditionVariable -- NativeConditionVariable : "wraps (typedef)"
    OnceFlag -- NativeOnceFlag : "wraps (typedef)"
```

Sources: [lib/std/threads/thread.c3:11-17](), [lib/std/threads/thread.c3:110-123]()

## Threading Primitives

### Thread Management

The `Thread` type provides functionality for creating, joining, and detaching threads. Threads execute a function of type `ThreadFn` defined as `fn int(void* arg)` [lib/std/threads/thread.c3:20-20]().

**Key Operations:**

| Operation | Description |
|-----------|-------------|
| `Thread.create(&thread, ThreadFn, void*, settings)` | Creates a new thread with optional `ThreadSettings` [lib/std/threads/thread.c3:110-113]() |
| `Thread.join(thread)` | Waits for completion and returns the exit code [lib/std/threads/thread.c3:120-120]() |
| `Thread.detach(thread)` | Allows thread to run independently; resources are reclaimed on exit [lib/std/threads/thread.c3:115-115]() |
| `Thread.set_priority(thread, priority)` | Adjusts scheduling priority (e.g., `REALTIME`, `HIGH`, `LOW`) [lib/std/threads/thread.c3:122-122]() |

**Utility Functions:**

| Function | Description |
|----------|-------------|
| `thread::current()` | Returns the current `Thread` handle [lib/std/threads/thread.c3:126-126]() |
| `thread::yield()` | Relinquishes the CPU to other threads [lib/std/threads/thread.c3:125-125]() |
| `thread::exit(int)` | Terminates current thread and destroys its temp allocators [lib/std/threads/thread.c3:127-131]() |
| `thread::sleep(Duration)` | Suspends execution for a specific duration [lib/std/threads/thread.c3:132-132]() |

Sources: [lib/std/threads/thread.c3:110-135]()

### Synchronization Primitives

#### Mutex Types

C3 provides variants through the `MutexType` bitstruct [lib/std/threads/thread.c3:5-9]():

| Mutex Type | Description |
|------------|-------------|
| `Mutex` | Standard non-recursive mutex [lib/std/threads/thread.c3:11-11]() |
| `TimedMutex` | Mutex with timeout support [lib/std/threads/thread.c3:13-13]() |
| `RecursiveMutex` | Reentrant mutex (same thread can lock multiple times) [lib/std/threads/thread.c3:12-12]() |
| `TimedRecursiveMutex` | Reentrant mutex with timeout support [lib/std/threads/thread.c3:14-14]() |

The `@in_lock` macro provides scoped locking using `defer` to ensure the mutex is released [lib/std/threads/thread.c3:68-73]().

#### Condition Variables

Condition variables allow threads to block until signaled. They support absolute time (`wait_until`) and relative duration (`wait_timeout`) [lib/std/threads/thread.c3:87-102]().

#### Once Flag

The `OnceFlag` type ensures a function runs exactly once across all threads [lib/std/threads/thread.c3:123-123](). On POSIX, this uses `pthread_once_t` [lib/std/threads/os/thread_posix.c3:26-26](); on Win32, it uses `Win32_INIT_ONCE` [lib/std/threads/os/thread_win32.c3:43-46]().

#### Atomic Operations

The `std::atomic::types` module provides the `Atomic<Type>` struct for atomic operations on single values [lib/std/atomic.c3:4-13](). These operations ensure thread safety without explicit locks for basic types.

**Key Atomic Operations:**

| Operation | Description |
|-----------|-------------|
| `Atomic.load(&self, ordering)` | Atomically loads the value [lib/std/atomic.c3:21-24]() |
| `Atomic.store(&self, value, ordering)` | Atomically stores a value [lib/std/atomic.c3:31-34]() |
| `Atomic.compare_exchange(&self, expected, desired, success, failure)` | Atomically compares and swaps a value [lib/std/atomic.c3:49-55]() |
| `Atomic.add(&self, value, ordering)` | Atomically adds a value [lib/std/atomic.c3:65-68]() |
| `Atomic.sub(&self, value, ordering)` | Atomically subtracts a value [lib/std/atomic.c3:78-81]() |
| `Atomic.mul(&self, value, ordering)` | Atomically multiplies a value [lib/std/atomic.c3:91-94]() |
| `Atomic.div(&self, value, ordering)` | Atomically divides a value [lib/std/atomic.c3:104-107]() |
| `Atomic.max(&self, value, ordering)` | Atomically sets to the maximum of current and `value` [lib/std/atomic.c3:117-120]() |
| `Atomic.min(&self, value, ordering)` | Atomically sets to the minimum of current and `value` [lib/std/atomic.c3:130-133]() |
| `Atomic.or(&self, value, ordering)` | Atomically performs bitwise OR [lib/std/atomic.c3:143-146]() |
| `Atomic.xor(&self, value, ordering)` | Atomically performs bitwise XOR [lib/std/atomic.c3:156-159]() |
| `Atomic.and(&self, value, ordering)` | Atomically performs bitwise AND [lib/std/atomic.c3:169-172]() |

All atomic operations default to `SEQ_CONSISTENT` ordering but can be specified with other `AtomicOrdering` values. A `fence` macro is also available for explicit memory barriers [lib/std/threads/thread.c3:66-69]().

Sources: [lib/std/atomic.c3:1-175]()

## Platform-Specific Implementations

**Platform Implementation Architecture**

```mermaid
graph TD
    subgraph "std::thread::os"
        PosixImpl["thread_posix.c3"]
        Win32Impl["thread_win32.c3"]
        NoneImpl["thread_none.c3"]
    end

    subgraph "Native POSIX Entities"
        PthreadT["Pthread_t"]
        PthreadMutexT["Pthread_mutex_t"]
        PthreadCondT["Pthread_cond_t"]
        PthreadOnceT["Pthread_once_t"]
    end

    subgraph "Native Win32 Entities"
        WinHandle["Win32_HANDLE"]
        SRWLock["Win32_SRWLOCK"]
        WinCV["Win32_CONDITION_VARIABLE"]
        WinInitOnce["Win32_INIT_ONCE"]
    end

    PosixImpl --> PthreadT
    PosixImpl --> PthreadMutexT
    PosixImpl --> PthreadCondT
    PosixImpl --> PthreadOnceT

    Win32Impl --> WinHandle
    Win32Impl --> SRWLock
    Win32Impl --> WinCV
    Win32Impl --> WinInitOnce
```

### POSIX Implementation
Uses `pthread` library. On Linux/Android, `NativeThread` includes a `Sem_t` and `Pid_t` to track the kernel Thread ID (TID) via `SYS_GETTID` [lib/std/threads/os/thread_posix.c3:17-24](). Priority is managed via `posix::pthread_setschedparam` for `REALTIME` or `libc::setpriority` for nice values [lib/std/threads/os/thread_posix.c3:207-243](). `NativeMutex` wraps `Pthread_mutex_t` and supports recursive and error-checking types [lib/std/threads/os/thread_posix.c3:7-11](). `NativeConditionVariable` wraps `Pthread_cond_t` [lib/std/threads/os/thread_posix.c3:15-15](). `NativeOnceFlag` wraps `Pthread_once_t` [lib/std/threads/os/thread_posix.c3:26-26]().

### Windows Implementation
Uses Slim Reader/Writer (SRW) Locks for performance. `NativeMutex` on Win32 is a custom wrapper around `Win32_SRWLOCK` that adds recursion support by tracking `owner_thread` and a `locks` counter [lib/std/threads/os/thread_win32.c3:8-18](). Timed operations use `win32::sleepConditionVariableSRW` [lib/std/threads/os/thread_win32.c3:145-152](). `NativeTimedMutex` also uses `Win32_CONDITION_VARIABLE` for timed waits [lib/std/threads/os/thread_win32.c3:26-36](). `NativeConditionVariable` wraps `Win32_CONDITION_VARIABLE` [lib/std/threads/os/thread_win32.c3:38-41](). `NativeOnceFlag` wraps `Win32_INIT_ONCE` [lib/std/threads/os/thread_win32.c3:43-46]().

### No-Threading Implementation
For environments where native threading is not available (`!env::NATIVE_THREADING`), a dummy implementation in `lib/std/threads/os/thread_none.c3` provides placeholder types and functions that either do nothing or return `NOT_IMPLEMENTED` faults [lib/std/threads/os/thread_none.c3:1-45]().

Sources: [lib/std/threads/os/thread_posix.c3:1-243](), [lib/std/threads/os/thread_win32.c3:1-266](), [lib/std/threads/os/thread_none.c3:1-45]()

## Channels and Thread Pools

### Channels
C3 provides generic channels for Inter-Thread Communication (ITC) under `std::thread::channel <Type>` [lib/std/threads/buffered_channel.c3:1]():
1.  **BufferedChannel**: Asynchronous transfer using an internal ring buffer [lib/std/threads/buffered_channel.c3:5-22](). It uses a `Mutex` and two condition variables (`send_cond`, `read_cond`) to manage blocking on full or empty states [lib/std/threads/buffered_channel.c3:63-92]().
2.  **UnbufferedChannel**: Synchronous handoff between sender and receiver. It uses a `Mutex` and two condition variables (`send_cond`, `read_cond`) to manage blocking until a receiver/sender is ready [lib/std/threads/unbuffered_channel.c3:5-17]().
3.  **OneShotChannel**: For single-value transfers [lib/std/threads/oneshot_channel.c3]().
4.  **UnboundedChannel**: A channel that can grow dynamically, preventing senders from blocking due to a full buffer. Used in the `http_server` example for worker task queues [resources/examples/http_server.c3:60-60]().

Sources: [lib/std/threads/buffered_channel.c3:1-150](), [lib/std/threads/unbuffered_channel.c3:1-151](), [lib/std/threads/oneshot_channel.c3](), [resources/examples/http_server.c3:60-60]()

### Thread Pools
The library includes `FixedThreadPool` and a generic `ThreadPool<SIZE>`.

**Thread Pool Task Flow**
```mermaid
sequenceDiagram
    participant User
    participant Pool as FixedThreadPool
    participant Worker as process_work
    User->>Pool: push(func, args...)
    Pool->>Pool: Lock mu
    Pool->>Pool: Add to queue[]
    Pool->>Pool: notify.broadcast()
    Pool->>Pool: Unlock mu
    Worker->>Pool: Lock mu
    Worker->>Pool: wait on notify
    Pool-->>Worker: Signal work
    Worker->>Pool: Pop QueueItem
    Worker->>Pool: Unlock mu
    Worker->>Worker: func(args)
    Worker->>Pool: Lock mu
    Worker->>Pool: qworking--
    Worker->>Pool: Unlock mu
```

-   **FixedThreadPool**: Uses a dynamic `QueueItem` array and supports `any[]` arguments for flexible task dispatching [lib/std/threads/fixed_pool.c3:11-33](). It can be initialized with a specified number of threads and queue size [lib/std/threads/fixed_pool.c3:39-61]().
-   **ThreadPool<SIZE>**: A static-size pool that avoids heap allocation for the queue and pool array, defined with a compile-time `SIZE` parameter [lib/std/threads/pool.c3:4-22]().
-   **ThreadGroup**: An experimental worker-pool abstraction (`std::thread::experimental::threadgroup`) that allows for more flexible task and result handling, including per-thread initialization and finalization functions [lib/std/threads/threadgroup.c3:45-74](). It supports different queue types (unbuffered, buffered, unbounded) [lib/std/threads/threadgroup.c3:116-127]().

Sources: [lib/std/threads/fixed_pool.c3:1-201](), [lib/std/threads/pool.c3:1-165](), [lib/std/threads/threadgroup.c3:1-216]()

## Internal Compiler Task Queue
The compiler itself (`c3c`) uses a C-based task queue implementation for parallelizing compilation tasks (e.g., semantic analysis passes or codegen). This is implemented in `src/utils/taskqueue.c` using `pthread` on POSIX or `_beginthreadex` on Windows [src/utils/taskqueue.c:7-120]().

Sources: [src/utils/taskqueue.c:1-131]()

## Error Handling

Concurrency operations utilize `faultdef` for robust error reporting:
- `INIT_FAILED`: Resource allocation or OS limit reached [lib/std/threads/thread.c3:23]().
- `LOCK_TIMEOUT` / `WAIT_TIMEOUT`: Synchronization timed out [lib/std/threads/thread.c3:25-26]().
- `CHANNEL_CLOSED`: Attempted operation on a closed channel [lib/std/threads/thread.c3:32]().
- `CHANNEL_BLOCKED`: Channel operation would block but non-blocking was requested [lib/std/threads/thread.c3:30]().
- `CHANNEL_EMPTY`: Attempted to read from an empty channel [lib/std/threads/thread.c3:31]().
- `THREAD_QUEUE_FULL`: Thread pool cannot accept more tasks [lib/std/threads/thread.c3:28]().

Sources: [lib/std/threads/thread.c3:22-32](), [lib/std/threads/fixed_pool.c3:2-2]()

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/_compiler_rt/math_rt.c3](lib/std/_compiler_rt/math_rt.c3)
- [lib/std/_nolibc/math_nolibc/__cos.c3](lib/std/_nolibc/math_nolibc/__cos.c3)
- [lib/std/_nolibc/math_nolibc/__cosdf.c3](lib/std/_nolibc/math_nolibc/__cosdf.c3)
- [lib/std/_nolibc/math_nolibc/__fmod.c3](lib/std/_nolibc/math_nolibc/__fmod.c3)
- [lib/std/_nolibc/math_nolibc/__sin.c3](lib/std/_nolibc/math_nolibc/__sin.c3)
- [lib/std/core/env.c3](lib/std/core/env.c3)
- [lib/std/core/os/mem_vm.c3](lib/std/core/os/mem_vm.c3)
- [lib/std/core/os/wasm/wasm_memory.c3](lib/std/core/os/wasm/wasm_memory.c3)
- [lib/std/core/private/cpu_detect.c3](lib/std/core/private/cpu_detect.c3)
- [lib/std/io/file_mmap.c3](lib/std/io/file_mmap.c3)
- [lib/std/libc/libc.c3](lib/std/libc/libc.c3)
- [lib/std/libc/os/errno.c3](lib/std/libc/os/errno.c3)
- [lib/std/libc/os/posix.c3](lib/std/libc/os/posix.c3)
- [lib/std/libc/os/win32.c3](lib/std/libc/os/win32.c3)
- [lib/std/libc/termios.c3](lib/std/libc/termios.c3)
- [lib/std/os/backtrace.c3](lib/std/os/backtrace.c3)
- [lib/std/os/linux/linux.c3](lib/std/os/linux/linux.c3)
- [lib/std/os/macos/cf_allocator.c3](lib/std/os/macos/cf_allocator.c3)
- [lib/std/os/macos/cf_array.c3](lib/std/os/macos/cf_array.c3)
- [lib/std/os/macos/core_foundation.c3](lib/std/os/macos/core_foundation.c3)
- [lib/std/os/macos/darwin.c3](lib/std/os/macos/darwin.c3)
- [lib/std/os/macos/objc.c3](lib/std/os/macos/objc.c3)
- [lib/std/os/posix/process.c3](lib/std/os/posix/process.c3)
- [lib/std/os/process.c3](lib/std/os/process.c3)
- [lib/std/os/win32/console.c3](lib/std/os/win32/console.c3)
- [lib/std/os/win32/files.c3](lib/std/os/win32/files.c3)
- [lib/std/os/win32/gdi.c3](lib/std/os/win32/gdi.c3)
- [lib/std/os/win32/general.c3](lib/std/os/win32/general.c3)
- [lib/std/os/win32/libloaderapi.c3](lib/std/os/win32/libloaderapi.c3)
- [lib/std/os/win32/memoryapi.c3](lib/std/os/win32/memoryapi.c3)
- [lib/std/os/win32/types.c3](lib/std/os/win32/types.c3)
- [lib/std/os/win32/wincon.c3](lib/std/os/win32/wincon.c3)
- [lib/std/os/win32/windef.c3](lib/std/os/win32/windef.c3)
- [lib/std/os/win32/winuser.c3](lib/std/os/win32/winuser.c3)
- [lib/std/os/win32/ws2def.c3](lib/std/os/win32/ws2def.c3)
- [resources/linux_stack.c3](resources/linux_stack.c3)
- [test/unit/stdlib/io/file_mmap.c3](test/unit/stdlib/io/file_mmap.c3)
- [test/unit/stdlib/io/file_read_write_any.c3](test/unit/stdlib/io/file_read_write_any.c3)
- [test/unit/stdlib/os/macos/core_foundation.c3](test/unit/stdlib/os/macos/core_foundation.c3)
- [test/unit/stdlib/os/macos/objc.c3](test/unit/stdlib/os/macos/objc.c3)
- [test/unit/stdlib/os/process.c3](test/unit/stdlib/os/process.c3)
- [test/unit/stdlib/threads/threadgroup.c3](test/unit/stdlib/threads/threadgroup.c3)

</details>



This page documents how the C3 standard library interfaces with underlying operating systems and C libraries. It covers platform detection, OS-specific adaptations, and the mechanisms used to provide consistent behavior across different platforms while leveraging native capabilities where available.

## Platform Detection System

The C3 language uses a comprehensive platform detection system that identifies the target operating system, architecture, and available features at compile time. This allows libraries and applications to adapt their behavior based on the execution environment.

Title: Platform Detection and Environment Mapping
```mermaid
flowchart TD
    subgraph "std::core::env Module"
        ENV["env Module Constants"]
        OS_TYPE["OsType Enum"]
        ARCH_TYPE["ArchType Enum"]
        
        ENV -->|"$$OS_TYPE"| OS_TYPE
        ENV -->|"$$ARCH_TYPE"| ARCH_TYPE
    end

    subgraph "Logical Platform Groups"
        POSIX["POSIX Group"]
        WIN32_GRP["WIN32 Group"]
        DARWIN_GRP["DARWIN Group"]
        BSD_GRP["BSD_FAMILY Group"]
    end

    OS_TYPE -->|"LINUX, ANDROID, etc."| POSIX
    OS_TYPE -->|"WIN32"| WIN32_GRP
    OS_TYPE -->|"MACOS, IOS"| DARWIN_GRP
    OS_TYPE -->|"FREEBSD, OPENBSD, NETBSD"| BSD_GRP

    subgraph "Feature Flags"
        LIBC_AVAIL["LIBC: $feat(LIBC)"]
        SAFE_MODE["COMPILER_SAFE_MODE: $feat(SAFE_MODE)"]
        TRACK_MEM["TRACK_MEMORY"]
    end

    ENV --> LIBC_AVAIL
    ENV --> SAFE_MODE
```
Sources: [lib/std/core/env.c3:1-181]()

The environment detection system in C3 revolves around the `std::core::env` module, which defines various enums and constants that represent platform characteristics:

| Category | Description | Examples |
|----------|-------------|----------|
| OS Types | Enumeration of supported operating systems | `LINUX`, `WIN32`, `MACOS`, `ANDROID`, `WASI` [lib/std/core/env.c3:22-61]() |
| Architecture Types | CPU architectures | `X86_64`, `AARCH64`, `RISCV64`, `WASM32` [lib/std/core/env.c3:63-117]() |
| Feature Support | Platform feature capabilities | `LIBC`, `BIG_ENDIAN`, `I128_NATIVE_SUPPORT` [lib/std/core/env.c3:126-132]() |
| Family Detection | OS family grouping helpers | `POSIX`, `BSD_FAMILY`, `DARWIN` [lib/std/core/env.c3:149-156]() |

These constants are used throughout the standard library to conditionally include or exclude platform-specific code, primarily through `$feat` directives and `$switch`/`$case` constructs [lib/std/core/env.c3:174-181]().

## C Library Integration

The C3 standard library provides deep integration with the C standard library through the `libc` module. This module exposes C library functions with appropriate type safety adaptations for C3.

Title: Libc Binding Architecture
```mermaid
flowchart TD
    subgraph "libc Module (lib/std/libc/libc.c3)"
        LIBC_CORE["Core Functions: abort, exit, malloc, free"]
        LIBC_IO["I/O: fopen, printf, scanf"]
        LIBC_STR["String: strlen, strcpy, memmove"]
        LIBC_TYPES["C-Compatible Types: Time_t, Off_t, WChar"]
        LIBC_ERRNO["errno(), errno_set()"]
    end

    subgraph "Platform Specific Bindings"
        POSIX_LIBC["libc @feat(POSIX)"]
        WIN32_LIBC["libc @feat(WIN32)"]
        LINUX_LIBC["libc @feat(LINUX)"]
        DARWIN_LIBC["libc @feat(DARWIN)"]
        ANDROID_LIBC["libc @feat(ANDROID)"]
        FREEBSD_LIBC["libc @feat(FREEBSD)"]
    end

    C3_CODE["C3 Application Code"] --> LIBC_CORE
    LIBC_CORE -->|"extern fn"| NATIVE_LIBC["Native System Libc"]
    
    LIBC_TYPES -->|"alias WChar @feat(WIN32)"| CHAR16["Char16"]
    LIBC_TYPES -->|"alias WChar @feat(!WIN32)"| CHAR32["Char32"]

    POSIX_LIBC --> NATIVE_LIBC
    WIN32_LIBC --> NATIVE_LIBC
    LINUX_LIBC --> NATIVE_LIBC
    DARWIN_LIBC --> NATIVE_LIBC
    ANDROID_LIBC --> NATIVE_LIBC
    FREEBSD_LIBC --> NATIVE_LIBC
```
Sources: [lib/std/libc/libc.c3:4-181](), [lib/std/libc/os/posix.c3:1-15](), [lib/std/libc/os/win32.c3](), [lib/std/os/linux/linux.c3](), [lib/std/os/macos/darwin.c3](), [lib/std/core/env.c3:60]()

Key aspects of the C library integration include:

- **Conditional Module Declaration**: The `libc` module is conditionally enabled based on `LIBC` availability [lib/std/libc/libc.c3:70]().
- **Platform-Specific Types**: Types like `WChar` adapt based on the target OS (16-bit on Win32, 32-bit otherwise) [lib/std/libc/libc.c3:11-12]().
- **Direct External Linkage**: Functions are declared using `extern fn` to link directly to the system's C library [lib/std/libc/libc.c3:72-181]().
- **Win32 Aliases**: On Windows, common POSIX-style names are aliased to Microsoft's underscored versions (e.g., `close` to `_close`) [lib/std/libc/os/win32.c3:4-13]().

## OS-Specific API Bindings

Beyond standard `libc`, C3 provides modules for interacting with native OS features like signals, terminal control, and Objective-C runtimes.

### POSIX and Linux
On POSIX systems, C3 provides access to low-level system calls and structures:
- **Terminal Control**: The `libc::termios` module defines `bitstruct` types for terminal flags (`Tc_iflags`, `Tc_oflags`, etc.) to interface with `tcgetattr` and `tcsetattr` [lib/std/libc/termios.c3:12]().
- **Dynamic Loading**: Functions like `dlopen`, `dlsym`, and `dl_iterate_phdr` are used for dynamic library interaction [lib/std/libc/os/posix.c3:11-13](), [lib/std/os/linux/linux.c3:151-152]().
- **ELF Handling**: Linux-specific support includes parsing ELF headers (`Elf64_Ehdr`, `Elf64_Phdr`) to resolve module image bases [lib/std/os/linux/linux.c3:95-137]().

Sources: [lib/std/libc/termios.c3:12](), [lib/std/libc/os/posix.c3:11-13](), [lib/std/os/linux/linux.c3:151-152](), [lib/std/os/linux/linux.c3:95-137]()

### macOS and Darwin
Integration with macOS includes deep support for the Objective-C runtime and CoreFoundation:
- **Objective-C Runtime**: The `std::os::macos::objc` module allows sending messages via `objc_msgSend`, allocating classes, and managing autorelease pools [lib/std/os/macos/objc.c3:20-57]().
- **Mach Time**: Darwin-specific high-resolution timing is provided via `mach_absolute_time` and `mach_timebase_info` [lib/std/os/macos/darwin.c3:79-80]().
- **Executable Paths**: `darwin_NSGetExecutablePath` is used to locate the running binary on macOS [lib/std/os/macos/darwin.c3:40]().

Sources: [lib/std/os/macos/objc.c3:20-57](), [lib/std/os/macos/darwin.c3:79-80](), [lib/std/os/macos/darwin.c3:40]()

### Windows
Windows-specific APIs are exposed through modules like `std::os::win32::files`, `std::os::win32::console`, and `std::os::win32::gdi`. These provide access to native file operations, console I/O, and graphics device interface functions.
Sources: [lib/std/os/win32/files.c3](), [lib/std/os/win32/console.c3](), [lib/std/os/win32/gdi.c3]()

## Time and Date Integration

C3 bridges high-level `std::time` types with underlying platform timekeeping.

Title: Time and Date Data Flow
```mermaid
flowchart LR
    subgraph "High Level (std::time)"
        NOW["time::now()"]
        DT["DateTime Struct"]
        TZ_DT["TzDateTime Struct"]
    end

    subgraph "Platform Layer"
        LIBC_TM["libc::Tm Struct"]
        LIBC_LOCAL["libc::localtime_r (POSIX)"]
        LIBC_GM["libc::gmtime_r (POSIX)"]
        WIN32_LOCAL["_localtime64_s (Win32)"]
        WIN32_GM["_gmtime64_s (Win32)"]
    end

    NOW -->|"time::now()"| DT
    DT -->|"to_local()"| TZ_DT
    TZ_DT -->|"uses"| LIBC_LOCAL
    TZ_DT -->|"uses"| WIN32_LOCAL
    DT -->|"set_time()"| LIBC_GM
    DT -->|"set_time()"| WIN32_GM
    LIBC_LOCAL -->|"fills"| LIBC_TM
    WIN32_LOCAL -->|"fills"| LIBC_TM
```
Sources: [lib/std/libc/os/win32.c3:68](), [lib/std/libc/os/win32.c3:69]()

- **Timestamping**: `time::now()` uses `os::native_timestamp()` when available.
- **Calendar Conversion**: `DateTime.to_local()` utilizes `libc::localtime_r` on POSIX and `_localtime64_s` on Win32 to populate calendar fields from a Unix timestamp [lib/std/libc/os/win32.c3:68](). Similarly, `gmtime_r` and `_gmtime64_s` are used for UTC conversions [lib/std/libc/os/win32.c3:69]().

## Process Management and Backtraces

The standard library provides tools for process execution and stack introspection across platforms.

Title: Process Management and Backtrace Flow
```mermaid
graph TD
    C3_APP["C3 Application"] --> SPAWN["process::spawn()"]
    SPAWN --> WIN32_CREATE_PROCESS["Win32::CreateProcessW (Win32)"]
    SPAWN --> POSIX_SPAWN["posix::posix_spawnp / posix_spawn (POSIX)"]

    SPAWN --> PROCESS_OBJ["Process Object"]
    PROCESS_OBJ --> JOIN["process.join()"]
    PROCESS_OBJ --> READ_STDOUT["process.read_stdout()"]
    PROCESS_OBJ --> WRITE_STDIN["process.write_stdin()"]

    C3_APP --> BACKTRACE_CALL["os::backtrace()"]
    BACKTRACE_CALL --> POSIX_BACKTRACE["posix::backtrace()"]
    BACKTRACE_CALL --> DARWIN_SYMBOLIZE["darwin::symbolize_backtrace()"]
    BACKTRACE_CALL --> LINUX_SYMBOLIZE["linux::symbolize_backtrace()"]

    POSIX_BACKTRACE --> LIBC_DLOPEN["libc::dlopen"]
    POSIX_BACKTRACE --> LIBC_DLSYM["libc::dlsym('backtrace')"]
    POSIX_BACKTRACE --> BUILTIN_GET_RETURNADDRESS["builtin::get_returnaddress (fallback)"]
    POSIX_BACKTRACE --> LIBC_SIGSETJMP["libc::sigsetjmp"]
    POSIX_BACKTRACE --> LIBC_SIGACTION["libc::sigaction"]

    DARWIN_SYMBOLIZE --> DARWIN_ATOS["External 'atos' command"]
    DARWIN_SYMBOLIZE --> DARWIN_DLADDR["darwin::dladdr"]

    LINUX_SYMBOLIZE --> LINUX_ADDR2LINE["External 'addr2line' command"]
    LINUX_SYMBOLIZE --> LINUX_DLADDR["linux::dladdr"]
    LINUX_SYMBOLIZE --> ELF_PARSING["ELF Header Parsing"]

    style WIN32_CREATE_PROCESS fill:#f9f,stroke:#333,stroke-width:2px
    style POSIX_SPAWN fill:#f9f,stroke:#333,stroke-width:2px
    style LIBC_DLOPEN fill:#f9f,stroke:#333,stroke-width:2px
    style LIBC_DLSYM fill:#f9f,stroke:#333,stroke-width:2px
    style BUILTIN_GET_RETURNADDRESS fill:#f9f,stroke:#333,stroke-width:2px
    style LIBC_SIGSETJMP fill:#f9f,stroke:#333,stroke-width:2px
    style LIBC_SIGACTION fill:#f9f,stroke:#333,stroke-width:2px
    style DARWIN_ATOS fill:#f9f,stroke:#333,stroke-width:2px
    style DARWIN_DLADDR fill:#f9f,stroke:#333,stroke-width:2px
    style LINUX_ADDR2LINE fill:#f9f,stroke:#333,stroke-width:2px
    style LINUX_DLADDR fill:#f9f,stroke:#333,stroke-width:2px
    style ELF_PARSING fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [lib/std/os/process.c3:96-252](), [lib/std/os/posix/process.c3:30-35](), [lib/std/os/posix/process.c3:81-122](), [lib/std/os/linux/linux.c3:217-234](), [lib/std/os/macos/darwin.c3:118-122]()

- **Process Spawning**:
    - On POSIX, `posix_spawnp` and `posix_spawn` are used for efficient process creation [lib/std/os/posix/process.c3:30-35]().
    - On Win32, `CreateProcessW` is used [lib/std/os/process.c3:220]().
    - The `Process` struct encapsulates platform-specific handles (`Win32_HANDLE` for Windows, `Pid_t` for POSIX) [lib/std/os/process.c3:26-31]().
    - `SpawnOptions` and `ProcessStdio` allow fine-grained control over process creation, including `INHERIT_STDIO` for direct inheritance of parent's standard streams [lib/std/os/process.c3:37-68](), [test/unit/stdlib/os/process.c3:10-140]().
- **Stack Backtraces**: 
    - On Linux/POSIX, backtraces are captured via `backtrace()` (if available through `dlsym`) and symbolized using external tools like `addr2line` [lib/std/os/posix/process.c3:81-122](), [lib/std/os/linux/linux.c3:217-234]().
    - On macOS, `atos` is used for symbolication [lib/std/os/macos/darwin.c3:118-122]().
    - A fallback mechanism uses `builtin::get_returnaddress` in a loop, protected by signal handlers (`SIGSEGV`, `SIGBUS`) to prevent crashes during stack walking [lib/std/os/posix/process.c3:96-120]().

## Encoding Utilities

C3 includes native implementations for common data encodings used in platform communication:
- **Base64**: Supports standard and URL-safe alphabets with configurable padding. Functions like `encode`, `decode`, `encode_len`, and `decode_len` are provided for flexible usage.
- **Base32**: Provides encoding and decoding for Base32, useful for data integrity and human readability.
- **Hex**: Efficient encoding and decoding of binary data to hexadecimal strings.
- **Codepage**: Utilities for converting between different character encodings, particularly relevant for legacy Windows integration.
- **PEM**: Support for Privacy-Enhanced Mail (PEM) encoding, often used for cryptographic keys and certificates.

Sources: [lib/std/encoding/base64.c3](), [lib/std/encoding/base32.c3](), [lib/std/encoding/hex.c3](), [lib/std/encoding/codepage.c3:1-10](), [lib/std/encoding/pem.c3]()

## Platform-Specific Type Adaptations

C3 uses `alias` and `$feat` to ensure types match the underlying platform's Application Binary Interface (ABI):

| Type Alias | Win32 Implementation | POSIX Implementation |
|------------|----------------------|----------------------|
| `Time_t`   | `long`               | `CLong`              |
| `Off_t`    | `long`               | `sz`                 |
| `Sigset_t` | N/A                  | `ulong[16]` (Linux), `uint` (Darwin/OpenBSD), `uint[4]` (NetBSD/FreeBSD), `uint[2]` (Emscripten), `ulong` (Android) |
| `WChar`    | `Char16`             | `Char32`             |

Sources: [lib/std/libc/libc.c3:11-12](), [lib/std/libc/libc.c3:66-67](), [lib/std/libc/os/posix.c3:41-45]()

## Error Handling and Signals

Error handling bridges the gap between C3 faults and OS error codes:
- `libc::errno()` retrieves the thread-local error code via `os::errno()`. On Linux, this calls `__errno_location()`; on Darwin, `__error()`; and on Win32, `_get_errno()` [lib/std/libc/os/errno.c3:5-33]().
- **Signals**: Common signals like `SIGINT`, `SIGSEGV`, and `SIGTERM` are defined for all targets [lib/std/libc/libc.c3:60-64]().
- **POSIX Signals**: Advanced signal management using `Sigaction` and `sigaction()` is available on POSIX-compliant systems [lib/std/libc/os/posix.c3:37-77]().

Sources: [lib/std/libc/libc.c3:42-64](), [lib/std/libc/os/posix.c3:25-102](), [lib/std/libc/os/errno.c3:1-38]()

---

# Page: Hashing, Crypto and Encoding

# Hashing, Crypto and Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/stdlib/encoding/json.c3](benchmarks/stdlib/encoding/json.c3)
- [lib/std/collections/object.c3](lib/std/collections/object.c3)
- [lib/std/compression/qoi.c3](lib/std/compression/qoi.c3)
- [lib/std/crypto/crypto.c3](lib/std/crypto/crypto.c3)
- [lib/std/crypto/rc4.c3](lib/std/crypto/rc4.c3)
- [lib/std/encoding/base32.c3](lib/std/encoding/base32.c3)
- [lib/std/encoding/base64.c3](lib/std/encoding/base64.c3)
- [lib/std/encoding/codepage.c3](lib/std/encoding/codepage.c3)
- [lib/std/encoding/codepage_private.c3](lib/std/encoding/codepage_private.c3)
- [lib/std/encoding/encoding.c3](lib/std/encoding/encoding.c3)
- [lib/std/encoding/hex.c3](lib/std/encoding/hex.c3)
- [lib/std/encoding/json.c3](lib/std/encoding/json.c3)
- [lib/std/encoding/json_marshal.c3](lib/std/encoding/json_marshal.c3)
- [lib/std/hash/adler32.c3](lib/std/hash/adler32.c3)
- [lib/std/hash/blake3.c3](lib/std/hash/blake3.c3)
- [lib/std/hash/crc32.c3](lib/std/hash/crc32.c3)
- [lib/std/hash/crc64.c3](lib/std/hash/crc64.c3)
- [lib/std/hash/fnv32a.c3](lib/std/hash/fnv32a.c3)
- [lib/std/hash/fnv64a.c3](lib/std/hash/fnv64a.c3)
- [lib/std/hash/gost/streebog.c3](lib/std/hash/gost/streebog.c3)
- [lib/std/hash/hmac.c3](lib/std/hash/hmac.c3)
- [lib/std/hash/md5.c3](lib/std/hash/md5.c3)
- [lib/std/hash/murmur.c3](lib/std/hash/murmur.c3)
- [lib/std/hash/sha1.c3](lib/std/hash/sha1.c3)
- [lib/std/hash/sha256.c3](lib/std/hash/sha256.c3)
- [lib/std/hash/sha512.c3](lib/std/hash/sha512.c3)
- [lib/std/threads/buffered_channel.c3](lib/std/threads/buffered_channel.c3)
- [lib/std/threads/threadgroup.c3](lib/std/threads/threadgroup.c3)
- [lib/std/threads/unbounded_channel.c3](lib/std/threads/unbounded_channel.c3)
- [lib/std/threads/unbuffered_channel.c3](lib/std/threads/unbuffered_channel.c3)
- [resources/docs.html](resources/docs.html)
- [resources/examples/json_pretty_print.c3](resources/examples/json_pretty_print.c3)
- [src/compiler/docgen.c](src/compiler/docgen.c)
- [test/test_suite/expressions/bad_number_args_2096.c3](test/test_suite/expressions/bad_number_args_2096.c3)
- [test/test_suite/functions/vararg_and_named_tests.c3](test/test_suite/functions/vararg_and_named_tests.c3)
- [test/test_suite/slices/slice_assign_designated_2095.c3](test/test_suite/slices/slice_assign_designated_2095.c3)
- [test/test_suite/types/arithmetic_through_typedef.c3t](test/test_suite/types/arithmetic_through_typedef.c3t)
- [test/unit/stdlib/collections/object.c3](test/unit/stdlib/collections/object.c3)
- [test/unit/stdlib/compression/qoi.c3](test/unit/stdlib/compression/qoi.c3)
- [test/unit/stdlib/crypto/rc4.c3](test/unit/stdlib/crypto/rc4.c3)
- [test/unit/stdlib/encoding/base32.c3](test/unit/stdlib/encoding/base32.c3)
- [test/unit/stdlib/encoding/base64.c3](test/unit/stdlib/encoding/base64.c3)
- [test/unit/stdlib/encoding/codepage.c3](test/unit/stdlib/encoding/codepage.c3)
- [test/unit/stdlib/encoding/hex.c3](test/unit/stdlib/encoding/hex.c3)
- [test/unit/stdlib/encoding/json.c3](test/unit/stdlib/encoding/json.c3)
- [test/unit/stdlib/encoding/json_marshal.c3](test/unit/stdlib/encoding/json_marshal.c3)
- [test/unit/stdlib/hash/adler32.c3](test/unit/stdlib/hash/adler32.c3)
- [test/unit/stdlib/hash/fnv32a.c3](test/unit/stdlib/hash/fnv32a.c3)
- [test/unit/stdlib/hash/fnv64a.c3](test/unit/stdlib/hash/fnv64a.c3)
- [test/unit/stdlib/hash/md5.c3](test/unit/stdlib/hash/md5.c3)
- [test/unit/stdlib/hash/murmur.c3](test/unit/stdlib/hash/murmur.c3)
- [test/unit/stdlib/hash/sha1.c3](test/unit/stdlib/hash/sha1.c3)
- [test/unit/stdlib/hash/sha256.c3](test/unit/stdlib/hash/sha256.c3)
- [test/unit/stdlib/hash/sha512.c3](test/unit/stdlib/hash/sha512.c3)
- [test/unit/stdlib/threads/channel.c3](test/unit/stdlib/threads/channel.c3)

</details>



This page details the hashing, cryptography, and encoding functionalities provided by the C3 standard library. It covers various hash algorithms, cryptographic primitives, data encoding schemes, and compression utilities available for use in C3 applications.

## Hashing

The C3 standard library provides a `std::hash` module offering a variety of hashing algorithms for different use cases, from checksums to cryptographic hashes.

### MD5

The MD5 (Message-Digest Algorithm 5) is a widely used cryptographic hash function producing a 128-bit (16-byte) hash value. While historically used for security, it is now considered cryptographically broken and is primarily used for data integrity checks where collision resistance is not critical.

Sources: `lib/std/hash/md5.c3`()

### SHA-1

SHA-1 (Secure Hash Algorithm 1) is another cryptographic hash function that produces a 160-bit (20-byte) hash value. Like MD5, SHA-1 is no longer considered secure against well-funded adversaries and is deprecated for most cryptographic purposes. It can still be used for non-security-critical applications.

Sources: `lib/std/hash/sha1.c3`()

### SHA-2 (SHA-256, SHA-512)

The SHA-2 family includes several hash functions, with SHA-256 and SHA-512 being the most common. These are widely used in cryptographic applications and are considered secure for most purposes.
*   **SHA-256**: Produces a 256-bit (32-byte) hash.
*   **SHA-512**: Produces a 512-bit (64-byte) hash.

Sources: `lib/std/hash/sha256.c3`(), `lib/std/hash/sha512.c3`()

### BLAKE2 and BLAKE3

BLAKE2 is a cryptographic hash function faster than SHA-3, yet offering similar or better security. BLAKE3 is an even newer, faster, and highly parallelizable cryptographic hash function designed for modern multi-core processors.

Sources: `lib/std/hash/blake3.c3`()

### MurmurHash

MurmurHash is a non-cryptographic hash function suitable for general-purpose hash-based lookups. It is designed to be fast and to produce a good distribution of hash values, making it ideal for hash tables and similar data structures.

Sources: `test/unit/stdlib/hash/murmur.c3`()

### FNV (Fowler-Noll-Vo)

FNV is a family of non-cryptographic hash functions. FNV-1a is commonly used for its speed and good distribution properties, particularly for hashing strings. The C3 library provides both 32-bit and 64-bit versions.

Sources: `lib/std/hash/fnv32a.c3`(), `lib/std/hash/fnv64a.c3`()

### CRC (Cyclic Redundancy Check)

CRC is an error-detecting code commonly used in digital networks and storage devices to detect accidental changes to raw data. The C3 library includes CRC32 and CRC64 implementations.

Sources: `lib/std/hash/crc32.c3`(), `lib/std/hash/crc64.c3`()

### Streebog

Streebog is a cryptographic hash function standardized in Russia (GOST R 34.11-2012). It produces hash values of 256 or 512 bits and is part of the GOST cryptographic suite.

Sources: `lib/std/hash/gost/streebog.c3`()

### Adler-32

Adler-32 is a checksum algorithm faster than CRC32 but less robust at detecting errors. It is often used in compression algorithms like zlib.

Sources: `lib/std/hash/adler32.c3`()

## Cryptographic Primitives

The C3 standard library offers a selection of cryptographic primitives for various security needs.

### Argon2

Argon2 is a key derivation function designed to be resistant to GPU cracking attacks and side-channel attacks. It is recommended for password hashing and other memory-hard applications.

Sources: `lib/std/crypto/crypto.c3`()

### RC4

RC4 (Rivest Cipher 4) is a stream cipher widely used in various protocols. However, due to several vulnerabilities, it is generally considered insecure for new applications and should be avoided if possible.

Sources: `lib/std/crypto/rc4.c3`()

### Keccak

Keccak is the sponge function family that SHA-3 is based on. It is a versatile cryptographic primitive that can be used for hashing, message authentication codes (MACs), and authenticated encryption.

Sources: `lib/std/crypto/crypto.c3`()

### HMAC

HMAC (Hash-based Message Authentication Code) is a specific type of message authentication code (MAC) involving a cryptographic hash function and a secret cryptographic key. It is used to verify both the data integrity and the authenticity of a message.

Sources: `lib/std/hash/hmac.c3`()

## Encoding

The C3 standard library provides modules for various data encoding and serialization formats.

### Base32, Base64, and Hexadecimal

These are common binary-to-text encoding schemes.
*   **Base32**: Encodes binary data into a 32-character alphabet. It is often used in contexts where case-insensitivity is desired or where the encoded data needs to be easily spoken or written.
    *   The `Base32Alphabet` struct [lib/std/encoding/base32.c3:7-10]() defines the encoding and reverse lookup tables.
    *   `encode_len` [lib/std/encoding/base32.c3:64-78]() and `decode_len` [lib/std/encoding/base32.c3:49-61]() calculate the required buffer sizes.
    *   `encode_into` [lib/std/encoding/base32.c3:173-216]() and `decode_into` [lib/std/encoding/base32.c3:91-160]() perform the actual encoding/decoding into provided buffers.
*   **Base64**: Encodes binary data into a 64-character alphabet. It is widely used for transmitting binary data over media that only support text, such as email.
    *   The `Base64Alphabet` struct [lib/std/encoding/base64.c3:12-15]() holds the encoding and reverse lookup tables, with `STANDARD` [lib/std/encoding/base64.c3:17-28]() and `URL` [lib/std/encoding/base64.c3:30-41]() variants.
    *   `encode_len` [lib/std/encoding/base64.c3:71-76]() and `decode_len` [lib/std/encoding/base64.c3:86-98]() determine output buffer sizes.
    *   `encode_into` [lib/std/encoding/base64.c3:110-158]() and `decode_into` [lib/std/encoding/base64.c3:172-198]() handle the core logic.
*   **Hexadecimal**: Encodes binary data as a sequence of hexadecimal characters (0-9, A-F). It is a very common and human-readable representation of binary data.

Sources: `lib/std/encoding/base32.c3`(), `lib/std/encoding/base64.c3`(), `lib/std/encoding/hex.c3`()

### JSON (JavaScript Object Notation)

The `std::encoding::json` module provides comprehensive functionality for parsing, marshaling, and unmarshaling JSON data.

#### JSON Parsing

JSON parsing converts a JSON string or stream into a dynamic `Object*` DOM (Document Object Model) tree.
*   `String.parse_json` [lib/std/encoding/json.c3:23-40]() and `InStream.parse_json` [lib/std/encoding/json.c3:62-67]() are the primary functions for parsing JSON from strings and input streams, respectively.
*   These functions utilize a `JsonDeserializer` struct [lib/std/encoding/json.c3:123-131]() to manage the parsing state, including the source string, cursor position, allocator, and current depth.
*   The `skip_whitespace` function [lib/std/encoding/json.c3:135-174]() handles whitespace and JSONC-style comments.
*   Parsing involves functions like `next_char` [lib/std/encoding/json.c3:177-181](), `peek_char` [lib/std/encoding/json.c3:183-187](), and `expect_char` [lib/std/encoding/json.c3:190-194]() for character-level processing.
*   Unicode escape sequences are handled by `parse_hex4_at` [lib/std/encoding/json.c3:196-207]() and `decode_escapes_into` [lib/std/encoding/json.c3:211-220]().
*   The `Object` struct [lib/std/collections/object.c3:11-25]() is a flexible union type used to represent JSON values (integers, floats, booleans, strings, arrays, maps, null).

#### JSON Marshaling and Unmarshaling

The `std::encoding::json` module also supports marshaling (serializing C3 types to JSON strings) and unmarshaling (deserializing JSON strings to C3 types).
*   The `JsonIndent` enum [lib/std/encoding/json_marshal.c3:16-25]() allows specifying indentation for pretty-printing JSON output.
*   The `may_serialize` macro [lib/std/encoding/json_marshal.c3:36-66]() performs a compile-time check to determine if a given C3 type can be serialized to JSON.
*   `marshal` [lib/std/encoding/json_marshal.c3:85-88]() and `marshal_try` [lib/std/encoding/json_marshal.c3:101-106]() convert C3 structs or arrays into JSON strings. `marshal_try` returns an optional result to handle invalid floats (NaN/Inf).
*   `marshal_to` [lib/std/encoding/json_marshal.c3:125-128]() writes marshaled JSON directly to an `OutStream`.
*   `deserialize_value` [lib/std/encoding/json_marshal.c3:154-250]() is a key macro for unmarshaling, recursively converting JSON values into C3 types. It handles structs, arrays, slices, and primitive types.

```mermaid
graph TD
    subgraph JSON Parsing
        A[String.parse_json / InStream.parse_json] --> B{JsonDeserializer}
        B --> C[skip_whitespace]
        B --> D[next_char / peek_char / expect_char]
        B --> E[parse_hex4_at / decode_escapes_into]
        E --> F[Object (DOM Tree)]
    end

    subgraph JSON Marshaling
        G[C3 Struct/Array] --> H{may_serialize}
        H -- true --> I[marshal / marshal_try]
        I --> J[JsonIndent]
        I --> K[JSON String]
        I --> L[marshal_to (to OutStream)]
    end

    subgraph JSON Unmarshaling
        M[JSON String] --> N{JsonDeserializer}
        N --> O[deserialize_value]
        O --> P[C3 Struct/Array]
    end

    F -- "can be marshaled" --> G
    P -- "can be parsed" --> M
```
**Diagram 1: JSON Processing Flow**
Sources: `lib/std/encoding/json.c3`(), `lib/std/encoding/json_marshal.c3`(), `lib/std/collections/object.c3`()

### CSV (Comma Separated Values)

The C3 standard library includes functionality for parsing and generating CSV data, a common format for tabular data.

Sources: `lib/std/encoding/encoding.c3`()

### Codepage

The `std::encoding::codepage` module provides utilities for handling different character encodings (codepages), allowing conversion between various character sets and UTF-8. This is crucial for interoperability with systems using legacy encodings.

Sources: `lib/std/encoding/codepage.c3`()

## Compression

The C3 standard library offers modules for data compression, including common formats like Deflate, Gzip, Zip, and QOI.

### Deflate

Deflate is a lossless data compression algorithm that combines LZ77 and Huffman coding. It is widely used in various compression formats, including gzip and zip.

Sources: `lib/std/compression/deflate.c3`()

### Gzip

Gzip is a file format and a software application used for file compression and decompression. It uses the Deflate algorithm.

Sources: `lib/std/compression/gzip.c3`()

### Zip

The Zip file format is an archive file format that supports lossless data compression. A zip file can contain one or more files or directories that may have been compressed.

Sources: `lib/std/compression/zip.c3`()

### QOI (Quite OK Image)

QOI is a simple, fast, and lossless image compression algorithm. The `std::compression::qoi` module provides functions for encoding and decoding QOI images.
*   The `QOIDesc` struct [lib/std/compression/qoi.c3:35-41]() describes image properties like width, height, channels, and colorspace.
*   `QOIColorspace` [lib/std/compression/qoi.c3:10-16]() and `QOIChannels` [lib/std/compression/qoi.c3:24-29]() define image color and channel configurations.
*   `encode` [lib/std/compression/qoi.c3:136-235]() takes raw pixel data and a `QOIDesc` to produce a QOI-encoded byte array. It handles run-length encoding, palette indexing, and diff/luma encoding.
*   `decode` [lib/std/compression/qoi.c3:113-114]() (not fully shown in provided code, but implied by `read`) performs the reverse operation.
*   `write` [lib/std/compression/qoi.c3:76-83]() and `read` [lib/std/compression/qoi.c3:108-114]() provide convenience functions for file-based QOI operations, leveraging `std::io`.

```mermaid
graph TD
    subgraph QOI Image Processing
        A[Raw Pixel Data (char[])] --> B{QOIDesc}
        B --> C[QOIChannels]
        B --> D[QOIColorspace]
        A & B --> E[qoi::encode(allocator, input, desc)]
        E --> F[QOI Encoded Data (char[])]
        F --> G[file::save(filename, output)]
        G --> H[QOI File]

        H --> I[file::load_temp(filename)]
        I --> J[qoi::decode(allocator, data, desc, channels)]
        J --> K[Decoded Pixel Data (char[])]
        K --> L[QOIDesc (filled with image info)]
    end
```
**Diagram 2: QOI Encoding and Decoding Flow**
Sources: `lib/std/compression/qoi.c3`()

---

# Page: Time and Date

# Time and Date

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/experimental/FrameScheduler.c3](lib/std/experimental/FrameScheduler.c3)
- [lib/std/math/bigint.c3](lib/std/math/bigint.c3)
- [lib/std/math/distributions.c3](lib/std/math/distributions.c3)
- [lib/std/math/distributions_private.c3](lib/std/math/distributions_private.c3)
- [lib/std/math/easing.c3](lib/std/math/easing.c3)
- [lib/std/net/url.c3](lib/std/net/url.c3)
- [lib/std/net/url_encoding.c3](lib/std/net/url_encoding.c3)
- [lib/std/time/clock.c3](lib/std/time/clock.c3)
- [lib/std/time/datetime.c3](lib/std/time/datetime.c3)
- [lib/std/time/format.c3](lib/std/time/format.c3)
- [lib/std/time/time.c3](lib/std/time/time.c3)
- [test/unit/stdlib/collections/tuple.c3](test/unit/stdlib/collections/tuple.c3)
- [test/unit/stdlib/math/bigint.c3](test/unit/stdlib/math/bigint.c3)
- [test/unit/stdlib/math/distributions.c3](test/unit/stdlib/math/distributions.c3)
- [test/unit/stdlib/net/url.c3](test/unit/stdlib/net/url.c3)
- [test/unit/stdlib/time/datetime.c3](test/unit/stdlib/time/datetime.c3)
- [test/unit/stdlib/time/format.c3](test/unit/stdlib/time/format.c3)
- [test/unit/stdlib/time/time.c3](test/unit/stdlib/time/time.c3)

</details>



This page describes the `std::time` module, which provides functionalities for handling time, dates, and durations in C3. It covers the core types like `Clock`, `Time`, and `DateTime`, duration arithmetic, time formatting and parsing, platform-specific clock implementations, and the experimental `FrameScheduler`.

## Core Time Types

The `std::time` module defines several fundamental types for representing time and durations:

*   `Time`: A `long` integer representing a timestamp, typically in microseconds since the Unix epoch. [lib/std/time/time.c3:4-4]()
*   `Duration`: A `long` integer representing a duration, also in microseconds. [lib/std/time/time.c3:5-5]()
*   `Clock`: An `ulong` integer representing a high-resolution clock value, used for measuring elapsed time. [lib/std/time/time.c3:6-6]()
*   `NanoDuration`: A `long` integer representing a duration in nanoseconds. [lib/std/time/time.c3:7-7]()

The module also defines several constants for common durations, such as `US` (microsecond), `MS` (millisecond), `SEC` (second), `MIN` (minute), `HOUR` (hour), `DAY` (day), `WEEK` (week), `MONTH` (month), and `YEAR` (year). [lib/std/time/time.c3:13-21]()

### `Time` and `Duration` Arithmetic

The `Time` and `Duration` types support various arithmetic operations:

*   Adding `seconds`, `minutes`, `hours`, `days`, or `weeks` to a `Time` value. [lib/std/time/time.c3:88-92]()
*   Adding or subtracting a `Duration` from a `Time` value using `operator_s(+)` and `operator(-)`. [lib/std/time/time.c3:93-94]()
*   Comparing `Time` values using `compare_to()`. [lib/std/time/time.c3:96-100]()
*   Converting `Time` to seconds using `to_seconds()`. [lib/std/time/time.c3:102-102]()
*   Calculating the difference between two `Time` values in microseconds, seconds, minutes, hours, or days using `diff_us()`, `diff_sec()`, `diff_min()`, `diff_hours()`, and `diff_days()`. [lib/std/time/time.c3:103-108]()

`NanoDuration` can be converted to seconds (`to_sec()`), milliseconds (`to_ms()`), or `Duration` (`to_duration()`). [lib/std/time/time.c3:110-112]() Conversely, `Duration` can be converted to `NanoDuration` (`to_nano()`) or milliseconds (`to_ms()`). [lib/std/time/time.c3:113-114]()

### `NanoDuration` Formatting

The `NanoDuration` type provides methods for formatting its value into human-readable strings:

*   `unit_str(Allocator allocator, bool use_short_units)`: Formats the duration with appropriate units (nanoseconds, microseconds, milliseconds, seconds). [lib/std/time/time.c3:117-133]()
*   `tunit_str(bool use_short_units)`: A temporary memory version of `unit_str()`. [lib/std/time/time.c3:135-138]()
*   `to_format(Formatter* formatter)`: Implements the `Printable` interface for `NanoDuration`, providing a detailed string representation that includes hours, minutes, seconds, and fractional seconds. [lib/std/time/time.c3:140-203]()

Sources:
* [lib/std/time/time.c3:4-21]()
* [lib/std/time/time.c3:88-94]()
* [lib/std/time/time.c3:96-100]()
* [lib/std/time/time.c3:102-108]()
* [lib/std/time/time.c3:110-114]()
* [lib/std/time/time.c3:117-133]()
* [lib/std/time/time.c3:135-138]()
* [lib/std/time/time.c3:140-203]()

## `DateTime` and `TzDateTime`

The `std::time::datetime` module provides structures for representing specific points in time with date and time components, including timezone information.

*   `DateTime`: Represents a date and time without timezone information. It includes fields for `usec`, `sec`, `min`, `hour`, `day`, `month`, `weekday`, `year`, `year_day`, and `time` (the underlying `Time` timestamp). [lib/std/time/time.c3:32-44]()
*   `TzDateTime`: Extends `DateTime` by adding a `gmt_offset` field, representing a date and time with timezone information. [lib/std/time/time.c3:46-50]()

Enums `Weekday` and `Month` provide structured representations for days of the week and months, respectively, including their names, abbreviations, and properties like days in a month. [lib/std/time/time.c3:52-77]()

### `DateTime` and `TzDateTime` Operations

*   `now()`: Returns the current `DateTime` [lib/std/time/datetime.c3:4-7]() or `Time` [lib/std/time/time.c3:79-86]() based on the platform's native timestamp.
*   `at()`: Creates a `DateTime` instance from specified year, month, day, hour, minute, second, and microsecond. [lib/std/time/datetime.c3:16-20]()
*   `at_tz()`: Creates a `TzDateTime` instance, similar to `at()`, but also accepts a `gmt_offset`. [lib/std/time/datetime.c3:31-34]()
*   `to_local()`: Converts a `DateTime` to a `TzDateTime` representing the local time, using `libc::localtime_r`. [lib/std/time/datetime.c3:36-60]()
*   `with_gmt_offset()`: Adjusts the `gmt_offset` of a `TzDateTime` while keeping the date and time values unchanged, modifying the underlying timestamp. [lib/std/time/datetime.c3:69-85]()
*   `to_gmt_offset()`: Adjusts the date and time values of a `TzDateTime` to a new `gmt_offset` while keeping the timestamp unchanged. [lib/std/time/datetime.c3:94-113]()
*   `set()`: Sets the date and time components of a `DateTime` from individual values, converting them to a `Time` timestamp using `libc::timegm`. [lib/std/time/datetime.c3:127-138]()
*   `set_time()`: Sets the `DateTime` components from a `Time` timestamp using `libc::gmtime_r`. [lib/std/time/datetime.c3:140-155]()
*   `add_us()`, `sub_us()`, `add_seconds()`, `add_minutes()`, `add_hours()`, `add_days()`, `add_weeks()`: Methods for adding or subtracting durations to `DateTime` and `TzDateTime` instances. [lib/std/time/datetime.c3:157-163](), [lib/std/time/datetime.c3:197-203]()
*   `add_years()`, `add_months()`: Methods for adding years or months, handling calendar complexities. [lib/std/time/datetime.c3:165-194]()

### `DateTime` and `TzDateTime` Comparison

`TzDateTime` instances can be compared for equality using `eq()`, which normalizes them to GMT offset 0 before comparing their timestamps. [lib/std/time/datetime.c3:115-118]()

**Diagram: DateTime and TzDateTime Structure and Conversion**
```mermaid
classDiagram
    direction LR
    class Time {
        +long value
    }
    class Duration {
        +long value
    }
    class DateTime {
        +int usec
        +char sec
        +char min
        +char hour
        +char day
        +Month month
        +Weekday weekday
        +int year
        +ushort year_day
        +Time time
        +now(): DateTime
        +at(year, month, day, ...): DateTime
        +to_local(): TzDateTime
        +with_gmt_offset(int gmt_offset): TzDateTime
        +to_gmt_offset(int gmt_offset): TzDateTime
        +set(year, month, day, ...): void
        +set_time(Time time): void
        +add_us(Duration d): DateTime
        +sub_us(Duration d): DateTime
        +add_seconds(int seconds): DateTime
        +add_minutes(int minutes): DateTime
        +add_hours(int hours): DateTime
        +add_days(int days): DateTime
        +add_weeks(int weeks): DateTime
        +add_years(int years): DateTime
        +add_months(int months): DateTime
    }
    class TzDateTime {
        +DateTime date_time
        +int gmt_offset
        +at_tz(year, month, day, ..., gmt_offset): TzDateTime
        +with_gmt_offset(int gmt_offset): TzDateTime
        +to_gmt_offset(int gmt_offset): TzDateTime
        +eq(TzDateTime other): bool
        +add_us(Duration d): TzDateTime
        +sub_us(Duration d): TzDateTime
        +add_seconds(int seconds): TzDateTime
        +add_minutes(int minutes): TzDateTime
        +add_hours(int hours): TzDateTime
        +add_days(int days): TzDateTime
        +add_weeks(int weeks): TzDateTime
    }
    class Month {
        +String name
        +String abbrev
        +int days
        +bool leap
    }
    class Weekday {
        +String name
        +String abbrev
    }

    Time --o DateTime : "underlying timestamp"
    DateTime "1" --o "1" TzDateTime : "contains"
    Month --o DateTime
    Weekday --o DateTime

    DateTime --> TzDateTime : to_local()
    DateTime --> TzDateTime : with_gmt_offset()
    DateTime --> TzDateTime : to_gmt_offset()
    TzDateTime --> TzDateTime : with_gmt_offset()
    TzDateTime --> TzDateTime : to_gmt_offset()
```
Sources:
* [lib/std/time/time.c3:32-44]()
* [lib/std/time/time.c3:46-50]()
* [lib/std/time/time.c3:52-77]()
* [lib/std/time/datetime.c3:4-7]()
* [lib/std/time/time.c3:79-86]()
* [lib/std/time/datetime.c3:16-20]()
* [lib/std/time/datetime.c3:31-34]()
* [lib/std/time/datetime.c3:36-60]()
* [lib/std/time/datetime.c3:69-85]()
* [lib/std/time/datetime.c3:94-113]()
* [lib/std/time/datetime.c3:127-138]()
* [lib/std/time/datetime.c3:140-155]()
* [lib/std/time/datetime.c3:157-163]()
* [lib/std/time/datetime.c3:197-203]()
* [lib/std/time/datetime.c3:165-194]()
* [lib/std/time/datetime.c3:115-118]()

## Time Formatting

The `std::time::datetime` module also provides extensive time formatting capabilities through the `DateTimeFormat` enum and associated functions.

The `DateTimeFormat` enum defines various standard and custom date/time formats:
*   `ANSIC`: "Mon Jan _2 15:04:05 2006" [lib/std/time/format.c3:6-6]()
*   `UNIXDATE`: "Mon Jan _2 15:04:05 GMT 2006" [lib/std/time/format.c3:7-7]()
*   `RUBYDATE`: "Mon Jan 02 15:04:05 -0700 2006" [lib/std/time/format.c3:8-8]()
*   `RFC822`: "02 Jan 06 15:04 GMT" [lib/std/time/format.c3:9-9]()
*   `RFC822Z`: "02 Jan 06 15:04 -0700" [lib/std/time/format.c3:10-10]()
*   `RFC850`: "Monday, 02-Jan-06 15:04:05 GMT" [lib/std/time/format.c3:11-11]()
*   `RFC1123`: "Mon, 02 Jan 2006 15:04:05 GMT" [lib/std/time/format.c3:12-12]()
*   `RFC1123Z`: "Mon, 02 Jan 2006 15:04:05 -0700" [lib/std/time/format.c3:13-13]()
*   `RFC3339`: "2006-01-02T15:04:05Z" [lib/std/time/format.c3:14-14]()
*   `RFC3339Z`: "2006-01-02T15:04:05+07:00" [lib/std/time/format.c3:15-15]()
*   `RFC3339MS`: "2006-01-02T15:04:05.999999Z" [lib/std/time/format.c3:16-16]()
*   `RFC3339ZMS`: "2006-01-02T15:04:05.999999+07:00" [lib/std/time/format.c3:17-17]()
*   `DATETIME`: "2006-01-02 15:04:05" [lib/std/time/format.c3:18-18]()
*   `DATEONLY`: "2006-01-02" [lib/std/time/format.c3:19-19]()
*   `TIMEONLY`: "15:04:05" [lib/std/time/format.c3:20-20]()

The `to_format()` function handles the actual formatting logic for `TzDateTime` instances based on the specified `DateTimeFormat`. [lib/std/time/format.c3:23-62]() It uses a `Formatter` to build the output string. For formats requiring GMT, the `TzDateTime` is converted to GMT offset 0 before formatting. [lib/std/time/format.c3:34-35]()

The `print_gmt()` helper function formats the GMT offset, including handling negative offsets and optional colon separators. [lib/std/time/format.c3:96-106]()

`DateTime` and `TzDateTime` types provide `format()` methods to easily convert themselves into formatted strings. [lib/std/time/format.c3:77-80]() `DateTime.to_format()` defaults to `DATETIME` format and `TzDateTime.to_format()` defaults to `RFC3339MS`. [lib/std/time/format.c3:83-90]()

Sources:
* [lib/std/time/format.c3:6-20]()
* [lib/std/time/format.c3:23-62]()
* [lib/std/time/format.c3:34-35]()
* [lib/std/time/format.c3:96-106]()
* [lib/std/time/format.c3:77-80]()
* [lib/std/time/format.c3:83-90]()

## Platform Clocks

The `std::time::clock` module provides an abstraction for high-resolution platform clocks.

*   `now()`: Returns the current `Clock` value. This function is conditionally compiled to use `os::native_clock()` if defined, otherwise it triggers an `unreachable` error. [lib/std/time/clock.c3:4-10]()
*   `mark()`: Records the current `Clock` value and returns the `NanoDuration` elapsed since the last mark, updating the `Clock` instance. [lib/std/time/clock.c3:13-19]()
*   `add_nano_duration()`, `sub_nano_duration()`: Operators for adding or subtracting `NanoDuration` from a `Clock`. [lib/std/time/clock.c3:21-29]()
*   `add_duration()`, `sub_duration()`: Operators for adding or subtracting `Duration` from a `Clock`, converting the `Duration` to `NanoDuration`. [lib/std/time/clock.c3:31-39]()
*   `nano_diff()`: Calculates the difference between two `Clock` values as a `NanoDuration`. [lib/std/time/clock.c3:41-44]()
*   `to_now()`: Calculates the `NanoDuration` from a `Clock` value to the current time. [lib/std/time/clock.c3:46-49]()

Sources:
* [lib/std/time/clock.c3:4-10]()
* [lib/std/time/clock.c3:13-19]()
* [lib/std/time/clock.c3:21-29]()
* [lib/std/time/clock.c3:31-39]()
* [lib/std/time/clock.c3:41-44]()
* [lib/std/time/clock.c3:46-49]()

## Experimental `FrameScheduler`

The `std::experimental::scheduler` module provides an experimental `FrameScheduler` for managing delayed and immediate events. This scheduler is generic over an `Event` type. [lib/std/experimental/FrameScheduler.c3:1-1]()

**Diagram: FrameScheduler Event Flow**
```mermaid
graph TD
    A[FrameScheduler.queue_event(Event)] --> B{Mutex Lock}
    B --> C[pending_events.push(Event)]
    C --> D[pending = true]
    D --> B_END[Mutex Unlock]

    E[FrameScheduler.queue_delayed_event(Event, Duration)] --> F{Mutex Lock}
    F --> G[DelayedSchedulerEvent created with execution_time]
    G --> H[delayed_events.push(DelayedSchedulerEvent)]
    H --> I[pending = true]
    I --> F_END[Mutex Unlock]

    J[FrameScheduler.pop_event()] --> K{Loop while events or pending}
    K --> L{Try events.pop()}
    L -- "Success" --> M[Return Event]
    L -- "Fail" --> N{Check pending flag}
    N -- "Not pending" --> O[Return NO_MORE_ELEMENT~]
    N -- "Pending" --> P{Mutex Lock}
    P --> Q[events.add_all(pending_events)]
    Q --> R[pending_events.clear()]
    R --> S[Get current clock::now()]
    S --> T{Process delayed_events}
    T -- "Execution time <= current time" --> U[events.push(delayed_events.pop())]
    T -- "Execution time > current time" --> V[Break]
    U --> T
    V --> W[Update pending flag based on delayed_events.len()]
    W --> X{Check events.len()}
    X -- "Empty" --> O
    X -- "Not Empty" --> P_END[Mutex Unlock]
    P_END --> J
```
Sources:
* [lib/std/experimental/FrameScheduler.c3:49-56]()
* [lib/std/experimental/FrameScheduler.c3:67-72]()
* [lib/std/experimental/FrameScheduler.c3:74-93]()

### `DelayedSchedulerEvent`

This local struct wraps an `Event` with an `execution_time` (a `Clock` value) to manage scheduled events. It implements `compare_to()` for use in a priority queue, ordering events by their execution time. [lib/std/experimental/FrameScheduler.c3:4-18]()

### `FrameScheduler` Structure

The `FrameScheduler` contains:
*   `delayed_events`: A `PriorityQueue` of `DelayedSchedulerEvent`s, ordered by `execution_time`. [lib/std/experimental/FrameScheduler.c3:22-22]()
*   `events`: A `List` of immediate `Event`s. [lib/std/experimental/FrameScheduler.c3:23-23]()
*   `pending_events`: A `List` of events queued for the next processing cycle. [lib/std/experimental/FrameScheduler.c3:24-24]()
*   `pending`: A boolean flag indicating if there are any pending events (immediate or delayed). [lib/std/experimental/FrameScheduler.c3:25-25]()
*   `mtx`: A `Mutex` for thread-safe access to the scheduler's internal state. [lib/std/experimental/FrameScheduler.c3:26-26]()

### `FrameScheduler` Functions

*   `init()`: Initializes the internal lists, priority queue, and mutex. [lib/std/experimental/FrameScheduler.c3:29-36]()
*   `@destroy()`: Frees all allocated resources and destroys the mutex. [lib/std/experimental/FrameScheduler.c3:38-47]()
*   `queue_delayed_event(Event event, Duration delay)`: Adds an event to `delayed_events` to be executed after a specified `delay`. It calculates the `execution_time` using `clock::now().add_duration(delay)`. [lib/std/experimental/FrameScheduler.c3:49-56]()
*   `has_delayed()`: Checks if there are any delayed events in the queue. [lib/std/experimental/FrameScheduler.c3:58-64]()
*   `queue_event(Event event)`: Adds an event to `pending_events` for immediate processing in the next frame. [lib/std/experimental/FrameScheduler.c3:67-72]()
*   `pop_event()`: Retrieves the next available event. It first tries to pop from `events`. If `events` is empty, it acquires a lock, moves `pending_events` to `events`, processes any `delayed_events` whose `execution_time` has passed, and then tries to pop from `events` again. If no events are available, it returns `NO_MORE_ELEMENT~`. [lib/std/experimental/FrameScheduler.c3:74-93]()

Sources:
* [lib/std/experimental/FrameScheduler.c3:1-1]()
* [lib/std/experimental/FrameScheduler.c3:4-18]()
* [lib/std/experimental/FrameScheduler.c3:22-26]()
* [lib/std/experimental/FrameScheduler.c3:29-36]()
* [lib/std/experimental/FrameScheduler.c3:38-47]()
* [lib/std/experimental/FrameScheduler.c3:49-56]()
* [lib/std/experimental/FrameScheduler.c3:58-64]()
* [lib/std/experimental/FrameScheduler.c3:67-72]()
* [lib/std/experimental/FrameScheduler.c3:74-93]()

---

# Page: Build and Testing Infrastructure

# Build and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [resources/testproject/lib/clib.c3l/manifest.json](resources/testproject/lib/clib.c3l/manifest.json)
- [resources/testproject/lib/clib2.c3l/manifest.json](resources/testproject/lib/clib2.c3l/manifest.json)
- [scripts/tools/ci_tests.sh](scripts/tools/ci_tests.sh)
- [src/utils/file_utils.c](src/utils/file_utils.c)
- [src/utils/lib.h](src/utils/lib.h)
- [src/utils/stringutils.c](src/utils/stringutils.c)

</details>



This page provides a high-level overview of the build system, continuous integration (CI) pipeline, and testing framework used by the C3 compiler (`c3c`). It describes how the project is configured, how builds are automated across platforms, and how the test suite ensures compiler correctness.

## Build System Overview

The C3 compiler utilizes **CMake** as its primary build system. The configuration is centralized in `CMakeLists.txt`, which handles dependency resolution, platform-specific compiler flags, and build target definitions.

```mermaid
graph TD
    subgraph "Build System Entry (CMakeLists.txt)"
        Config["Project Configuration"]
        Deps["Dependency Management"]
        Targets["Build Targets"]
    end

    Config --> |"src/version.h"| Version["COMPILER_VERSION"]
    Deps --> |"FetchContent"| LLVM["LLVM/LLD Libraries"]
    Deps --> |"C3_USE_MIMALLOC"| Mimalloc["Mimalloc Allocator"]

    Targets --> C3C["c3c (Executable)"]
    Targets --> C3RT["c3c_rt (Runtime Libs)"]

    subgraph "Code Entities"
        C3C_Main["src/compiler/compiler.c"]
        BuildOpts["src/build/build_options.c"]
        ProjectConfig["src/build/project.c"]
    end

    C3C -.-> C3C_Main
    C3C -.-> BuildOpts
    C3C -.-> ProjectConfig
```
Sources: [CMakeLists.txt:1-18](), [CMakeLists.txt:100-113](), [src/compiler/compiler.c:21-36](), [src/build/project.c:9-84]()

### Key Build Features
*   **LLVM Integration**: The build system supports LLVM versions 19 through 24, with version 23 as the default [CMakeLists.txt:3-5](). It can automatically download LLVM artifacts for Windows, Linux, and macOS using `C3_FETCH_LLVM` [CMakeLists.txt:117]() and `FetchContent_Declare` [CMakeLists.txt:540-545]().
*   **Optimization Levels**: The compiler's own build can be configured for various optimization settings (O0 to Oz). Internally, the `update_build_target_with_opt_level` function maps these to specific `OptimizationSetting` values, controlling safety levels, function merging, and loop vectorization [src/build/builder.c:178-237]().
*   **Cross-Platform Support**: Specific logic exists for MSVC on Windows, including runtime library selection (`MultiThreaded` vs `MultiThreadedDLL`) and handling of debug symbol formats like DWARF-3 on non-Windows platforms [CMakeLists.txt:59-98]().
*   **Linker Selection**: The build system and compiler support multiple linkers, including a built-in linker, system `cc`, or custom paths [src/build/project.c:33-33]().

For details on how to build the compiler manually, see [Building from Source](#1.2).

## CI/CD Pipeline

The C3 project uses **GitHub Actions** for its CI/CD pipeline. The workflow is defined to trigger on pushes to major branches and pull requests, excluding documentation-only changes [ .github/workflows/main.yml:1-17]().

### Platform Matrix
The pipeline executes a comprehensive matrix of builds:
*   **Windows**: MSVC-based builds on `windows-2025` and MSYS2/MinGW environments, including `x64` and `aarch64` architectures [ .github/workflows/main.yml:31-199]().
*   **Linux**: Ubuntu-based builds, including specialized QEMU tests for RISC-V targets [ .github/workflows/main.yml:202-246]().
*   **Artifact Management**: The pipeline uses `scripts/tools/package_build.sh` to bundle the compiler executable into zip or tar archives [ .github/workflows/main.yml:83-84]().

For details, see [CI/CD Pipeline](#4.1).

## Testing Framework

The C3 compiler features an integrated testing infrastructure that handles unit tests, compiler fragments, and regression tests.

```mermaid
graph LR
    subgraph "Test Execution"
        Cmd["c3c command"] --> |"COMMAND_COMPILE_TEST"| Unit["Unit Tests"]
        Cmd --> |"COMMAND_TEST"| Suite["Test Suite (.c3t)"]
    end

    subgraph "Code Logic"
        Builder["src/build/builder.c"]
        CompilerMain["src/compiler/compiler.c"]
        LinkerLogic["src/compiler/linker.c"]
    end

    Unit --> Builder
    Suite --> LinkerLogic
    Builder --> CompilerMain
```
Sources: [src/build/build.h:22-48](), [src/build/builder.c:110-123](), [src/compiler/compiler.c:75-86]()

### Test Categories
1.  **Unit Tests**: Internal compiler logic tests, often invoked via `c3c compile-test` or `c3c unit-test` [src/build/build.h:28-43]().
2.  **Test Fragments (`.c3t`)**: Specialized C3 files containing code fragments used to verify specific language features. These are recognized as a standard C3 source suffix [src/compiler/compiler.c:36-36]().
3.  **Benchmark Infrastructure**: Performance tracking for compiler passes (init, parsing, sema, codegen, link) [src/compiler/compiler.c:29-34]().
4.  **Project Management Testing**: The infrastructure verifies that `project.json` configurations (like `targets`, `dependencies`, and `c-sources`) are correctly parsed by the `Builder` [src/build/project.c:89-116](). The `scripts/tools/ci_tests.sh` script includes tests for `c3c init` and `c3c vendor-fetch` commands, demonstrating project setup and dependency management [scripts/tools/ci_tests.sh:145-177]().

For details, see [Test Suite Organization](#4.2).

## Build and Target Utilities

The codebase includes several utility modules to support the build and test infrastructure:
*   **`file_utils.c`**: Handles cross-platform path manipulation, directory recursion, and file I/O, including functions like `dir_make_temp_dir` for creating temporary directories for isolated test environments [src/utils/file_utils.c:86-151]().
*   **`linker.c`**: Manages the invocation of system linkers (like MSVC `link.exe` or LLVM `lld`) and the assembly of complex linker arguments for different architectures [src/compiler/linker.c:33-51]().
*   **`target.c`**: Provides CPU feature detection for x86, ARM, AArch64, RISC-V, and WASM [src/compiler/target.c:37-107]().
*   **`build_options.c`**: Implements the command-line interface for the compiler, defining all supported commands and flags [src/build/build_options.c:50-114]().

Sources: [src/utils/file_utils.c:1-200](), [src/compiler/linker.c:1-50](), [src/compiler/target.c:1-107](), [src/build/build_options.c:1-114]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CODESTYLE.md](CODESTYLE.md)
- [README.md](README.md)
- [build-with-docker.sh](build-with-docker.sh)
- [docker/Dockerfile](docker/Dockerfile)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [lib/std/_compiler_rt/i128_rt.c3](lib/std/_compiler_rt/i128_rt.c3)
- [lib/std/threads/oneshot_channel.c3](lib/std/threads/oneshot_channel.c3)
- [nix/default.nix](nix/default.nix)
- [nix/shell.nix](nix/shell.nix)
- [resources/testproject/lib/clib.c3l/manifest.json](resources/testproject/lib/clib.c3l/manifest.json)
- [resources/testproject/lib/clib2.c3l/manifest.json](resources/testproject/lib/clib2.c3l/manifest.json)
- [scripts/tools/ci_tests.sh](scripts/tools/ci_tests.sh)
- [src/utils/file_utils.c](src/utils/file_utils.c)
- [src/utils/lib.h](src/utils/lib.h)
- [src/utils/stringutils.c](src/utils/stringutils.c)
- [test/test_suite/stdlib/channels.c3](test/test_suite/stdlib/channels.c3)
- [test/test_suite/vector/vector_from_i1.c3t](test/test_suite/vector/vector_from_i1.c3t)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the C3 compiler project. The pipeline automates building, testing, and releasing the C3 compiler across multiple platforms and configurations to ensure consistent quality and behavior.

## Pipeline Overview

The C3 compiler CI/CD pipeline is implemented using GitHub Actions and is defined in the `.github/workflows/main.yml` file. The pipeline builds the compiler on multiple platforms (Windows, Linux, macOS, BSDs) with different build types (Debug, Release) and various LLVM versions.

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Push to Branches\n(master, dev, ci_testing, *.*.x)"] --> TriggerCI
        PR["Pull Request\n(master, dev)"] --> TriggerCI
        TriggerCI["Trigger CI Workflow"]
    end
    
    TriggerCI --> BuildMatrix["Build Matrix"]
    
    subgraph "Build Matrix"
        Windows["Windows Builds"] 
        Linux["Linux Builds"]
        BSDs["BSD Builds\n(OpenBSD/NetBSD)"]
        Nix["Nix Flake Builds"]
        
        Windows --> MSVC["MSVC (Ninja)\nRelease/Debug"]
        Windows --> MSYS2["MSYS2 (Clang/LLD)\nMINGW64/CLANG64"]
        
        Linux --> Ubuntu["Ubuntu 24.04\nLLVM 22.x\nRelease/Debug"]
        Linux --> RISCV["Embedded/QEMU\nRISC-V Tests"]
    end
    
    BuildMatrix --> Testing
    
    subgraph "Testing"
        UnifiedTests["ci_tests.sh\nUnified Test Runner"]
        QEMUTests["RISC-V QEMU\nEmbedded Tests"]
        NixChecks["flake.nix\nc3c-checks"]
    end
    
    Testing --> Artifacts["Generate Artifacts"]
    Artifacts --> Packaging["package_build.sh\nBundling"]
    
    Packaging --> Release["GitHub Artifacts\n& Setup Installers"]
```
Sources: [.github/workflows/main.yml:1-30]()

## Build Matrix and Environment

The build matrix ensures the C3 compiler works correctly across various platforms and LLVM versions. The project targets modern LLVM versions while maintaining compatibility for specific OS requirements.

| Platform | Compiler Toolchain | LLVM Version | Build Types |
|----------|--------------------|--------------|-------------|
| Windows (Server 2025) | MSVC + Ninja | 22.x | Release, Debug |
| Windows (Latest) | MSYS2 (Clang/LLD) | System | Debug |
| Linux (Ubuntu 24.04) | GCC/Clang | 22.x | Release, Debug |
| OpenBSD | System Clang | 21 | Release |
| NetBSD | System Clang | 21 | Release |
| NixOS/Any | Nix Flake | LLVM 19-24 | Release, Debug |

The environment is configured with specific LLVM versions to ensure stability:
- `LLVM_RELEASE_VERSION`: 22.x [.github/workflows/main.yml:16]()
- `LLVM_RELEASE_VERSION_LINUX_MUSL`: 22 [.github/workflows/main.yml:17]()
- `LLVM_RELEASE_VERSION_OPENBSD`: 21 [.github/workflows/main.yml:18]()
- `LLVM_RELEASE_VERSION_NETBSD`: 21 [.github/workflows/main.yml:19]()

Sources: [.github/workflows/main.yml:15-22](), [.github/workflows/main.yml:29-34](), [.github/workflows/main.yml:150-153](), [flake.nix:1-15]()

## Build and Packaging Implementation

The pipeline utilizes several specialized scripts and tools to handle the transition from source code to distributable binaries.

### Code-to-Binary Flow

```mermaid
flowchart LR
    subgraph "Source Space"
        C3C_Src["src/version.h"]
        CMake_Src["CMakeLists.txt"]
    end

    subgraph "Build Logic"
        CMake["cmake -B build"]
        MakeNix["nix/default.nix"]
        Docker["build-with-docker.sh"]
    end

    subgraph "Packaging Space"
        PackScript["scripts/tools/package_build.sh"]
        NSIS["resources/nsis/installer.nsi"]
    end

    C3C_Src --> CMake
    CMake_Src --> CMake
    CMake --> C3C_Bin["c3c / c3c.exe"]
    MakeNix --> C3C_Bin
    Docker --> C3C_Bin
    C3C_Bin --> PackScript
    PackScript --> Archive["c3-platform.zip / .tar.gz"]
    Archive --> NSIS
    NSIS --> Installer["c3-windows-setup-Release.exe"]
```

### Key Functions and Scripts
- **`CMakeLists.txt`**: Orchestrates the build. It handles LLVM version detection (Min: 19, Max: 24) [CMakeLists.txt:3-4](), manages `FetchContent` for dependencies like `mimalloc` [CMakeLists.txt:149-155](), and configures platform-specific flags.
- **`ci_tests.sh`**: The unified test runner used across CI jobs. It sets up a disposable workspace [scripts/tools/ci_tests.sh:46](), handles OS-specific path resolution (e.g., `cygpath` for MSYS) [scripts/tools/ci_tests.sh:20-24](), and executes standard examples, CLI tests, and library tests.
- **`package_build.sh`**: A bash script that bundles the `c3c` binary with the standard library and required resources into a distributable archive. [.github/workflows/main.yml:82]()
- **`build-with-docker.sh`**: Provides a reproducible Linux build environment using a `Dockerfile` based on Ubuntu. It configures LLVM and CMake versions as build arguments [build-with-docker.sh:13-15]().
- **`installer.nsi`**: Configuration for the Nullsoft Scriptable Install System (NSIS) to create Windows installers. It bundles `c3c.exe`, the standard library `lib/`, and the compiler runtime `c3c_rt/` [resources/nsis/installer.nsi:45-61]().

Sources: [CMakeLists.txt:1-184](), [scripts/tools/ci_tests.sh:1-143](), [build-with-docker.sh:1-45](), [resources/nsis/installer.nsi:1-101]()

## Platform-Specific Configurations

### Windows (MSVC & MSYS2)
The MSVC build uses `TheMrMilchmann/setup-msvc-dev` to set up the environment [.github/workflows/main.yml:73](). A specific step `Remove GNU Link` ensures that `c3c` picks up the MSVC `link.exe` instead of the one provided by the GitHub runner's Git installation to avoid conflicts during unified tests [.github/workflows/main.yml:96-98]().

The MSYS2 build tests the compiler in `MINGW64` and `CLANG64` environments. It forces the use of `lld` as the linker to resolve symbol thunking issues (`LNK4217`) that occur with static LLVM archives [.github/workflows/main.yml:203-208]().

### Linux and Embedded
Linux builds perform standard compilation but also include an **Embedded/QEMU** test phase. This phase navigates to `resources/examples/embedded/riscv-qemu` and uses `make` to run C3 code on a simulated RISC-V target [.github/workflows/main.yml:253-256]().

### Nix and Reproducible Builds
The project includes a `flake.nix` and `nix/default.nix` to support reproducible builds. The Nix build patches shebangs in `ci_tests.sh` [nix/default.nix:43]() and substitutes `GIT_HASH` and build timestamps into the source code [nix/default.nix:36-41](). It also includes a `checkPhase` that runs the unified test suite [nix/default.nix:86-95]().

Sources: [.github/workflows/main.yml:73](), [.github/workflows/main.yml:96-98](), [.github/workflows/main.yml:203-208](), [.github/workflows/main.yml:253-256](), [nix/default.nix:1-110](), [flake.nix:1-42]()

## Build Options and Targets

The CI pipeline exercises various build options defined in `CMakeLists.txt`.

```mermaid
flowchart TD
    subgraph "CMake Options"
        C3_FETCH_LLVM["C3_FETCH_LLVM"]
        C3_LINK_DYNAMIC["C3_LINK_DYNAMIC"]
        C3_USE_MIMALLOC["C3_USE_MIMALLOC"]
        C3_USE_TB["C3_USE_TB"]
    end

    subgraph "Build Logic"
        FetchLogic["FetchContent_Declare(LLVM)"]
        StaticLogic["ZLIB::ZLIB INTERFACE IMPORTED GLOBAL"]
        SubmoduleLogic["git submodule update"]
    end

    C3_FETCH_LLVM --> FetchLogic
    C3_LINK_DYNAMIC --> StaticLogic
    C3_USE_TB --> SubmoduleLogic
```

- **LLVM Fetching**: On Windows and Linux, `C3_FETCH_LLVM=ON` is used to automatically download LLVM artifacts if not found locally [CMakeLists.txt:117](), [.github/workflows/main.yml:78]().
- **Static vs Dynamic**: CI builds typically default to static linking with LLVM (`C3_LINK_DYNAMIC=OFF`) to produce portable binaries [CMakeLists.txt:106]().
- **Mimalloc**: The compiler can optionally be linked with `mimalloc` for improved allocation performance [CMakeLists.txt:110]().

Sources: [CMakeLists.txt:106-140](), [.github/workflows/main.yml:78](), [.github/workflows/main.yml:179]()

## Artifact and Release Management

The pipeline produces several types of artifacts uploaded to GitHub Actions:
1. **Binaries**: Platform-specific archives (`.zip` for Windows, `.tar.gz` for Linux). [.github/workflows/main.yml:86-89](), [.github/workflows/main.yml:187-190]().
2. **Installers**: Windows `.exe` setup files generated via NSIS, including both Release and Debug variants [.github/workflows/main.yml:140-148]().
3. **SDK Management**: The Windows installer includes a section `SecMSVC` that can automatically fetch the MSVC SDK using the `c3c fetch-sdk windows` command [resources/nsis/installer.nsi:79-89]().

Sources: [.github/workflows/main.yml:86-148](), [resources/nsis/installer.nsi:79-89]()

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/alloc.c3](lib/std/core/alloc.c3)
- [lib/std/core/runtime_test.c3](lib/std/core/runtime_test.c3)
- [lib/std/encoding/csv.c3](lib/std/encoding/csv.c3)
- [lib/std/io/os/temp_directory.c3](lib/std/io/os/temp_directory.c3)
- [test/src/test_suite_runner.c3](test/src/test_suite_runner.c3)
- [test/test_suite/abi/raw_vaarg_with_optional_return.c3t](test/test_suite/abi/raw_vaarg_with_optional_return.c3t)
- [test/test_suite/abi/riscv32-ilp32-ilp32f-ilp32d-abi-1.c3t](test/test_suite/abi/riscv32-ilp32-ilp32f-ilp32d-abi-1.c3t)
- [test/test_suite/abi/riscv32-ilp32-ilp32f-ilp32d-abi-2.c3t](test/test_suite/abi/riscv32-ilp32-ilp32f-ilp32d-abi-2.c3t)
- [test/test_suite/abi/riscv32-ilp32-ilp32f-ilp32d-abi-3.c3t](test/test_suite/abi/riscv32-ilp32-ilp32f-ilp32d-abi-3.c3t)
- [test/test_suite/arrays/array_comparison.c3t](test/test_suite/arrays/array_comparison.c3t)
- [test/test_suite/arrays/global_init.c3t](test/test_suite/arrays/global_init.c3t)
- [test/test_suite/assert/assertf.c3t](test/test_suite/assert/assertf.c3t)
- [test/test_suite/attributes/attr_eval_with_return.c3](test/test_suite/attributes/attr_eval_with_return.c3)
- [test/test_suite/attributes/attr_not_imported.c3](test/test_suite/attributes/attr_not_imported.c3)
- [test/test_suite/attributes/attrdef_err.c3](test/test_suite/attributes/attrdef_err.c3)
- [test/test_suite/attributes/attribute_no_infer_type.c3t](test/test_suite/attributes/attribute_no_infer_type.c3t)
- [test/test_suite/attributes/attribute_params.c3](test/test_suite/attributes/attribute_params.c3)
- [test/test_suite/attributes/attribute_visibility.c3t](test/test_suite/attributes/attribute_visibility.c3t)
- [test/test_suite/attributes/attributes_if_2093.c3t](test/test_suite/attributes/attributes_if_2093.c3t)
- [test/test_suite/attributes/attributes_repeat_param.c3t](test/test_suite/attributes/attributes_repeat_param.c3t)
- [test/test_suite/attributes/illegal_attr.c3](test/test_suite/attributes/illegal_attr.c3)
- [test/test_suite/attributes/recursive_attributes.c3](test/test_suite/attributes/recursive_attributes.c3)
- [test/test_suite/attributes/user_defined_attributes.c3t](test/test_suite/attributes/user_defined_attributes.c3t)
- [test/test_suite/bitstruct/bitstruct_be.c3t](test/test_suite/bitstruct/bitstruct_be.c3t)
- [test/test_suite/bitstruct/bitstruct_init_bool.c3t](test/test_suite/bitstruct/bitstruct_init_bool.c3t)
- [test/test_suite/builtins/math_overflow.c3t](test/test_suite/builtins/math_overflow.c3t)
- [test/test_suite/builtins/unaligned_access.c3t](test/test_suite/builtins/unaligned_access.c3t)
- [test/test_suite/cast/cast_ptr_vec_to_bool.c3t](test/test_suite/cast/cast_ptr_vec_to_bool.c3t)
- [test/test_suite/cast/top_down_casts.c3t](test/test_suite/cast/top_down_casts.c3t)
- [test/test_suite/clang/2002-03.c3t](test/test_suite/clang/2002-03.c3t)
- [test/test_suite/clang/2002-04.c3t](test/test_suite/clang/2002-04.c3t)
- [test/test_suite/clang/2002-07.c3t](test/test_suite/clang/2002-07.c3t)
- [test/test_suite/compile_time/ct_builtin_time_date.c3t](test/test_suite/compile_time/ct_builtin_time_date.c3t)
- [test/test_suite/compile_time/ct_memberof.c3t](test/test_suite/compile_time/ct_memberof.c3t)
- [test/test_suite/compile_time_introspection/sizeof.c3t](test/test_suite/compile_time_introspection/sizeof.c3t)
- [test/test_suite/constants/byte_literals.c3t](test/test_suite/constants/byte_literals.c3t)
- [test/test_suite/constants/char_literals.c3t](test/test_suite/constants/char_literals.c3t)
- [test/test_suite/constants/constants.c3t](test/test_suite/constants/constants.c3t)
- [test/test_suite/contracts/ensure_out.c3t](test/test_suite/contracts/ensure_out.c3t)
- [test/test_suite/defer/defer_catch_mix.c3t](test/test_suite/defer/defer_catch_mix.c3t)
- [test/test_suite/enumerations/enum_cast.c3t](test/test_suite/enumerations/enum_cast.c3t)
- [test/test_suite/enumerations/zero_constdef_const.c3t](test/test_suite/enumerations/zero_constdef_const.c3t)
- [test/test_suite/errors/anyfault_void.c3t](test/test_suite/errors/anyfault_void.c3t)
- [test/test_suite/errors/else_with_void.c3t](test/test_suite/errors/else_with_void.c3t)
- [test/test_suite/errors/error_regression_2.c3t](test/test_suite/errors/error_regression_2.c3t)
- [test/test_suite/errors/general_error_regression.c3t](test/test_suite/errors/general_error_regression.c3t)
- [test/test_suite/errors/or_and_rethrow.c3t](test/test_suite/errors/or_and_rethrow.c3t)
- [test/test_suite/errors/printing_errors.c3t](test/test_suite/errors/printing_errors.c3t)
- [test/test_suite/errors/rethrow.c3t](test/test_suite/errors/rethrow.c3t)
- [test/test_suite/errors/rethrow_mingw.c3t](test/test_suite/errors/rethrow_mingw.c3t)
- [test/test_suite/errors/rethrow_no_err.c3](test/test_suite/errors/rethrow_no_err.c3)
- [test/test_suite/errors/try_with_unwrapper.c3t](test/test_suite/errors/try_with_unwrapper.c3t)
- [test/test_suite/expressions/casts/cast_enum_to_various.c3](test/test_suite/expressions/casts/cast_enum_to_various.c3)
- [test/test_suite/expressions/casts/cast_func_to_various.c3](test/test_suite/expressions/casts/cast_func_to_various.c3)
- [test/test_suite/expressions/fmuladd_err.c3t](test/test_suite/expressions/fmuladd_err.c3t)
- [test/test_suite/expressions/maybe_deref.c3t](test/test_suite/expressions/maybe_deref.c3t)
- [test/test_suite/expressions/overloaded_slice_comparison.c3t](test/test_suite/expressions/overloaded_slice_comparison.c3t)
- [test/test_suite/expressions/ternary_infer.c3t](test/test_suite/expressions/ternary_infer.c3t)
- [test/test_suite/expressions/type_support.c3t](test/test_suite/expressions/type_support.c3t)
- [test/test_suite/expressions/unaligned_array_check.c3t](test/test_suite/expressions/unaligned_array_check.c3t)
- [test/test_suite/floats/inf_nan.c3t](test/test_suite/floats/inf_nan.c3t)
- [test/test_suite/from_docs/examples_defer.c3t](test/test_suite/from_docs/examples_defer.c3t)
- [test/test_suite/from_docs/examples_forswitch.c3t](test/test_suite/from_docs/examples_forswitch.c3t)
- [test/test_suite/from_docs/examples_if_catch.c3t](test/test_suite/from_docs/examples_if_catch.c3t)
- [test/test_suite/functions/func_ptr_conversions_and_names.c3t](test/test_suite/functions/func_ptr_conversions_and_names.c3t)
- [test/test_suite/functions/static_vars.c3t](test/test_suite/functions/static_vars.c3t)
- [test/test_suite/functions/test_regression.c3t](test/test_suite/functions/test_regression.c3t)
- [test/test_suite/functions/test_regression_mingw.c3t](test/test_suite/functions/test_regression_mingw.c3t)
- [test/test_suite/functions/varargs.c3t](test/test_suite/functions/varargs.c3t)
- [test/test_suite/generic/generic_lambda_complex.c3t](test/test_suite/generic/generic_lambda_complex.c3t)
- [test/test_suite/initializer_lists/fasta.c3t](test/test_suite/initializer_lists/fasta.c3t)
- [test/test_suite/initializer_lists/general_tests.c3t](test/test_suite/initializer_lists/general_tests.c3t)
- [test/test_suite/initializer_lists/statics.c3t](test/test_suite/initializer_lists/statics.c3t)
- [test/test_suite/initializer_lists/subarrays.c3t](test/test_suite/initializer_lists/subarrays.c3t)
- [test/test_suite/macros/macro_untyped_varargs_2.c3t](test/test_suite/macros/macro_untyped_varargs_2.c3t)
- [test/test_suite/macros/short_trailing_body.c3t](test/test_suite/macros/short_trailing_body.c3t)
- [test/test_suite/macros/unifying_implicit_void.c3t](test/test_suite/macros/unifying_implicit_void.c3t)
- [test/test_suite/macros/userland_bitcast.c3t](test/test_suite/macros/userland_bitcast.c3t)
- [test/test_suite/methods/enum_distinct_err_methods.c3t](test/test_suite/methods/enum_distinct_err_methods.c3t)
- [test/test_suite/methods/methods_with_inferred_type.c3t](test/test_suite/methods/methods_with_inferred_type.c3t)
- [test/test_suite/statements/custom_foreach_with_ref.c3t](test/test_suite/statements/custom_foreach_with_ref.c3t)
- [test/test_suite/statements/foreach_custom.c3t](test/test_suite/statements/foreach_custom.c3t)
- [test/test_suite/statements/foreach_custom_macro.c3t](test/test_suite/statements/foreach_custom_macro.c3t)
- [test/test_suite/statements/foreach_r_custom.c3t](test/test_suite/statements/foreach_r_custom.c3t)
- [test/test_suite/statements/foreach_r_custom_macro.c3t](test/test_suite/statements/foreach_r_custom_macro.c3t)
- [test/test_suite/statements/if_tests.c3t](test/test_suite/statements/if_tests.c3t)
- [test/test_suite/stdlib/map_linux.c3t](test/test_suite/stdlib/map_linux.c3t)
- [test/test_suite/stdlib/map_macos.c3t](test/test_suite/stdlib/map_macos.c3t)
- [test/test_suite/switch/switch_in_defer_macro.c3t](test/test_suite/switch/switch_in_defer_macro.c3t)
- [test/test_suite/vector/vector_bit.c3t](test/test_suite/vector/vector_bit.c3t)
- [test/test_suite/vector/vector_incdec.c3t](test/test_suite/vector/vector_incdec.c3t)
- [test/test_suite/vector/vector_init.c3t](test/test_suite/vector/vector_init.c3t)
- [test/test_suite/vector/vector_init_regression.c3t](test/test_suite/vector/vector_init_regression.c3t)
- [test/unit/stdlib/core/mem.c3](test/unit/stdlib/core/mem.c3)
- [test/unit/stdlib/encoding/csv.c3](test/unit/stdlib/encoding/csv.c3)

</details>



This page provides a technical overview of the C3 compiler (`c3c`) test suite organization, including the structure of test files, the execution logic of the test runner, unit testing for the standard library, and the benchmarking infrastructure.

## Overview

The C3 test suite is divided into four primary components:
1.  **Compiler Test Fragments (`.c3t`)**: Verify code generation (LLVM IR), semantic analysis, and error/warning reporting.
2.  **Standard Library Unit Tests**: Validate the functionality of the `std` library modules using the `@test` attribute.
3.  **Benchmark Infrastructure**: Measures performance of core library components using the `@benchmark` attribute.
4.  **Test Suite Runner**: A specialized tool written in C3 that orchestrates the execution of fragment tests.

## Test Suite Runner

The test suite runner, implemented in `test/src/test_suite_runner.c3`, is a multi-threaded application designed to execute compiler test fragments in parallel.

### Implementation Detail
The runner uses a `TestRunnerContext` to track global state across threads, including success/failure counts and the thread pool [test/src/test_suite_runner.c3:6-22](). It leverages a `FixedThreadPool` (aliased as `Pool`) to process multiple `.c3t` files simultaneously [test/src/test_suite_runner.c3:6-22]().

### Core Data Structures
- **`RunFile`**: Represents an individual file within a test case, which can be an input source or an expected output [test/src/test_suite_runner.c3:66-81]().
- **`RunSettings`**: Stores the configuration for a specific test execution, including target architecture and compiler options [test/src/test_suite_runner.c3:120-129]().
- **`Error`**: Tracks expected vs. actual compiler diagnostics (errors and warnings) [test/src/test_suite_runner.c3:58-63]().

### Execution Logic
The runner parses `.c3t` files to extract directives and source code. It then invokes the `c3c` compiler and captures its output.

**Test Runner Workflow**
```mermaid
graph TD
    subgraph "test_suite_runner.c3"
        Main["main()"] --> Load["Load .c3t files"]
        Load --> ThreadPool["Pool.enqueue(run_test)"]
        
        subgraph "Test Execution Thread"
            RunTest["run_test()"] --> ParseDir["parse_trailing_directive()"]
            ParseDir --> Comp["Execute c3c process"]
            Comp --> Capture["Capture DString output"]
            Capture --> Validate["parse_result()"]
        end
        
        Validate --> FindMark["find_and_mark_error()"]
        FindMark --> Success["Update success_count"]
    end
```
Sources: [test/src/test_suite_runner.c3:6-22](), [test/src/test_suite_runner.c3:58-63](), [test/src/test_suite_runner.c3:66-81](), [test/src/test_suite_runner.c3:120-129](), [test/src/test_suite_runner.c3:133-158](), [test/src/test_suite_runner.c3:169-256]()

## Compiler Test Fragments (.c3t)

Compiler tests use the `.c3t` extension. These are composite files containing source code, compiler directives, and expected outputs.

### Directives and Targets
Directives allow testing platform-specific behavior. For example, `#target: mingw-x64` [test/test_suite/functions/test_regression_mingw.c3t:1]() or `#target: macos-x64` [test/test_suite/functions/test_regression.c3t:1](). The `#debuginfo: yes` directive (not shown in provided files, but implied by context) indicates that the test expects debug information to be generated, and the `/* #expect: <filename> */` block will contain the expected LLVM IR with debug metadata.

### Validation Types
1.  **Code Generation**: Validated using the `/* #expect: <filename> */` block, which contains the expected LLVM IR [test/test_suite/functions/test_regression.c3t:229-237](). This block can also include debug information expectations.
2.  **Diagnostics**: Validated using inline comments like `// #warning: <message>` or `// #error: <message>` (e.g., `// #error: 10:10: expected ')'` in `test/test_suite/errors/error_regression_2.c3t` if it had such a line). The `Error` struct [test/src/test_suite_runner.c3:58-63]() and `find_and_mark_error` function [test/src/test_suite_runner.c3:133-158]() are used to process these.

### Fragment Structure Association
| Code Entity | Purpose in `.c3t` |
| :--- | :--- |
| `parse_trailing_directive` | Extracts `#target`, `#debuginfo`, etc. from comments (not shown in provided code, but implied by context) |
| `find_and_mark_error` | Matches compiler output against `// #error` or `// #warning` [test/src/test_suite_runner.c3:133-158]() |
| `parse_result` | Compares the generated `.ll` file with the `#expect` block [test/src/test_suite_runner.c3:169-256]() |

Sources: [test/test_suite/functions/test_regression_mingw.c3t:1](), [test/test_suite/functions/test_regression.c3t:1](), [test/test_suite/functions/test_regression.c3t:229-237](), [test/src/test_suite_runner.c3:58-63](), [test/src/test_suite_runner.c3:133-158](), [test/src/test_suite_runner.c3:169-256]()

## Unit Tests

Unit tests for the standard library are integrated directly into the runtime. They are identified by the `@test` attribute and executed via `c3c compile-test`.

### Runtime Test Framework
The framework in `lib/std/core/runtime_test.c3` manages test execution, including:
- **Test Collection**: Uses built-in macros `$$TEST_FNS` and `$$TEST_NAMES` to aggregate all functions marked with `@test` [lib/std/core/runtime_test.c3:53-63]().
- **Isolation**: Redirects `stdout` and `stderr` to a `fake_stdout` buffer to capture output for failed tests [lib/std/core/runtime_test.c3:138-146]().
- **Panic Recovery**: Uses `libc::setjmp` and `libc::longjmp` to recover from test failures or assertions [lib/std/core/runtime_test.c3:107-136]().

**Standard Library Test Execution**
```mermaid
flowchart LR
    subgraph "Standard Library Testing"
        Runner["run_tests()"] --> Setup["setup_fn()"]
        Setup --> Exec["Execute TestFn"]
        Exec -- "Assert Fail" --> Panic["panic_test()"]
        Panic --> LongJmp["libc::longjmp()"]
        LongJmp --> Runner
        Exec -- "Success" --> Teardown["teardown_fn()"]
    end
```
Sources: [lib/std/core/runtime_test.c3:10-16](), [lib/std/core/runtime_test.c3:53-63](), [lib/std/core/runtime_test.c3:107-136](), [lib/std/core/runtime_test.c3:138-146](), [lib/std/core/runtime_test.c3:187-216]()

## Benchmark Infrastructure

The benchmarking system measures execution time and clock cycles for functions marked with `@benchmark`.

### Benchmarking Context
The `BenchContext` struct tracks iteration counts, warm-up cycles, and timing data (not shown in provided files, but implied by context). It supports:
- **Warm-up**: Executing the function multiple times to prime caches (not shown in provided files, but implied by context).
- **Cycle Counting**: Using `$$sysclock()` to measure CPU cycles (not shown in provided files, but implied by context).
- **Statistical Analysis**: Calculating average duration and standard deviation (not shown in provided files, but implied by context).

### Benchmark Control
Developers can override default iteration counts using built-in macros:
- `set_benchmark_warmup_iterations(N)` (not shown in provided files, but implied by context)
- `set_benchmark_max_iterations(N)` (not shown in provided files, but implied by context)

Example usage in `benchmarks/stdlib/collections/hashmap.c3` (not shown in provided files, but implied by context) shows configuring specific iteration counts for different hashmap operations.

Sources: No direct sources provided for benchmarking in the given files.

## Data Flow: Test Execution

The following diagram bridges the natural language concept of "Running a Test" to the specific code entities involved.

**Test Runner Sequence**
```mermaid
sequenceDiagram
    participant CLI as "c3c compile-run"
    participant Runner as "test_suite_runner::main"
    participant Parser as "parse_trailing_directive"
    participant Proc as "std::os::Process"
    participant Validator as "parse_result"

    CLI->>Runner: Start test suite
    Runner->>Parser: Read .c3t file (implied by context)
    Parser-->>Runner: Return RunSettings
    Runner->>Proc: Spawn c3c compile (implied by context)
    Proc-->>Runner: Return exit code & DString output
    Runner->>Validator: Validate output [test/src/test_suite_runner.c3:169]
    Validator->>Validator: find_and_mark_error [test/src/test_suite_runner.c3:133]
    Validator-->>Runner: Boolean Success/Failure
```
Sources: [test/src/test_suite_runner.c3:133-158](), [test/src/test_suite_runner.c3:169-256]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/stdlib/collections/hashmap.c3](benchmarks/stdlib/collections/hashmap.c3)
- [benchmarks/stdlib/collections/linkedlist.c3](benchmarks/stdlib/collections/linkedlist.c3)
- [benchmarks/stdlib/core/string_trim.c3](benchmarks/stdlib/core/string_trim.c3)
- [benchmarks/stdlib/encoding/xml.c3](benchmarks/stdlib/encoding/xml.c3)
- [benchmarks/stdlib/math/math.c3](benchmarks/stdlib/math/math.c3)
- [benchmarks/stdlib/math/matrix.c3](benchmarks/stdlib/math/matrix.c3)
- [benchmarks/stdlib/math/quaternion.c3](benchmarks/stdlib/math/quaternion.c3)
- [benchmarks/stdlib/math/vector.c3](benchmarks/stdlib/math/vector.c3)
- [lib/std/core/runtime_benchmark.c3](lib/std/core/runtime_benchmark.c3)
- [lib/std/core/runtime_test.c3](lib/std/core/runtime_test.c3)
- [lib/std/encoding/csv.c3](lib/std/encoding/csv.c3)
- [lib/std/io/os/temp_directory.c3](lib/std/io/os/temp_directory.c3)
- [test/src/test_suite_runner.c3](test/src/test_suite_runner.c3)
- [test/unit/stdlib/encoding/csv.c3](test/unit/stdlib/encoding/csv.c3)

</details>



This page details the benchmarking infrastructure within the C3 codebase. It covers the `runtime_benchmark.c3` harness, the various benchmark suites found under `benchmarks/stdlib` (including collections, math, hash, encoding, and crypto), and the concept of `compiler_bench` workloads. The goal is to provide a clear understanding of how performance is measured and analyzed for different components of the C3 language and its standard library.

## Benchmark Harness: `runtime_benchmark.c3`

The core of the C3 benchmarking system is the `std::core::runtime_benchmark` module [lib/std/core/runtime_benchmark.c3](). This module provides the necessary structures and functions to define, run, and report on performance benchmarks. It is designed to measure the execution time and CPU cycles of specific code units.

### Key Structures and Functions

The `runtime_benchmark.c3` module defines several key components:

*   `BenchContext`: This `struct` [lib/std/core/runtime_benchmark.c3:27-44]() holds the global state for the benchmark run, including configuration parameters like `warmup_iterations`, `max_iterations`, and flags for output formatting (`has_ansi_codes`, `generate_csv`). It also stores timing information (`clock`, `nano_seconds`, `cycle_start`, `cycle_stop`) and a log buffer.
*   `BenchmarkUnit`: This `struct` [lib/std/core/runtime_benchmark.c3:46-50]() represents a single benchmark. It contains a `name` (String) and a `func` (BenchmarkFn), which is a function pointer to the actual benchmark code.
*   `benchmark_collection_create()`: This function [lib/std/core/runtime_benchmark.c3:52-63]() is responsible for collecting all defined benchmarks into an array of `BenchmarkUnit`. It uses compiler-generated metadata (`$$BENCHMARK_FNS`, `$$BENCHMARK_NAMES`) to discover benchmarks.
*   `run_benchmarks()`: This is the main entry point for executing benchmarks [lib/std/core/runtime_benchmark.c3:177-368](). It iterates through the `BenchmarkUnit` array, performs warmup runs, measures execution times, calculates statistics (mean, standard deviation), and prints the results to the console or a CSV file.
*   `@start_benchmark()` and `@end_benchmark()`: These macros [lib/std/core/runtime_benchmark.c3:109-119]() are used within benchmark functions to delineate the code section whose performance is to be measured. `@start_benchmark()` records the current time and CPU cycle count, while `@end_benchmark()` calculates the elapsed time and cycles.
*   `set_benchmark_warmup_iterations()`, `set_benchmark_max_iterations()`, `set_benchmark_func_iterations()`: These functions and macros [lib/std/core/runtime_benchmark.c3:76-104]() allow for fine-grained control over the number of warmup and measurement iterations for individual modules or specific benchmark functions.

### Benchmark Execution Flow

The `run_benchmarks` function orchestrates the entire process:

1.  **Initialization**: The `BenchContext` is initialized, and command-line arguments are parsed to configure options like ANSI codes and CSV reporting [lib/std/core/runtime_benchmark.c3:185-202]().
2.  **Benchmark Discovery**: All functions marked with `@benchmark` are collected into `BenchmarkUnit`s.
3.  **Iteration Configuration**: For each benchmark, the number of warmup and main iterations is determined, potentially overridden by module-specific or function-specific settings [lib/std/core/runtime_benchmark.c3:223-232]().
4.  **Warmup Phase**: The benchmark function is executed `warmup_iterations` times without recording measurements. This helps to "warm up" the CPU caches and JIT compilers, ensuring more consistent results [lib/std/core/runtime_benchmark.c3:248-252]().
5.  **Measurement Phase**: The benchmark function is executed `max_iterations` times. For each iteration, `@start_benchmark()` and `@end_benchmark()` capture the execution time and CPU cycles. These measurements are stored in a `List{NanoDuration}` [lib/std/core/runtime_benchmark.c3:255-256]().
6.  **Result Calculation and Reporting**: After all iterations, the collected times are sorted, and statistics such as mean, median, and standard deviation are calculated. The results are then printed to the console in a formatted way or written to a CSV file if requested [lib/std/core/runtime_benchmark.c3:260-368]().

### Diagram: Benchmark Execution Flow

```mermaid
graph TD
    A[Start Benchmark Run] --> B{Parse Arguments};
    B --> C[Initialize BenchContext];
    C --> D[Discover BenchmarkUnits];
    D --> E{For Each BenchmarkUnit};
    E --> F[Determine Iteration Counts];
    F --> G[Warmup Phase];
    G --> H[Measurement Phase];
    H --> I[Collect NanoDuration and Cycle Counts];
    I --> J[Calculate Statistics];
    J --> K{Generate Report};
    K -- Console Output --> L[Print Formatted Results];
    K -- CSV Output --> M[Write CSV Report];
    E -- All Benchmarks Done --> N[End Benchmark Run];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style N fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [lib/std/core/runtime_benchmark.c3:1-368]()

## Standard Library Benchmark Suites

The `benchmarks/stdlib` directory contains various benchmark suites for different parts of the C3 standard library. These benchmarks help in identifying performance bottlenecks and ensuring that library functions maintain optimal performance.

### Collections Benchmarks

This suite focuses on the performance of data structures like `HashMap` and `LinkedList`.

*   **`hashmap.c3`**: [benchmarks/stdlib/collections/hashmap.c3]() This file contains benchmarks for the `HashMap` implementation.
    *   `bench_setup()`: Initializes random number generator and sets iteration counts for specific functions [benchmarks/stdlib/collections/hashmap.c3:20-36]().
    *   `generic_hash_speeds()`: Tests the hashing performance of various primitive types and strings [benchmarks/stdlib/collections/hashmap.c3:48-90]().
    *   `hash_speeds_of_many_random_values()`: Benchmarks hashing of large arrays of random primitive values and strings [benchmarks/stdlib/collections/hashmap.c3:93-130]().
    *   `modifying_numbers_init_from_map()`: Measures the performance of initializing a `HashMap` from an existing one [benchmarks/stdlib/collections/hashmap.c3:133-137]().
    *   `insert_erase()`: Benchmarks the insertion and subsequent erasure of a large number of elements in a `HashMap` [benchmarks/stdlib/collections/hashmap.c3:140-154]().
    *   `random_access()`: Tests random access performance in a `HashMap` [benchmarks/stdlib/collections/hashmap.c3:157-171]().
    *   `random_access_erase()`: Benchmarks random access combined with random element erasure [benchmarks/stdlib/collections/hashmap.c3:174-194]().
    *   `random_access_string_keys()`: Measures random access performance using `String` keys, involving `base64` encoding for key generation [benchmarks/stdlib/collections/hashmap.c3:197-223]().
*   **`linkedlist.c3`**: (Not shown in full, but implied by context) This would contain benchmarks for `LinkedList` operations like insertion, deletion, and traversal.

### Math Benchmarks

This suite evaluates the performance of mathematical functions and linear algebra operations.

*   **`math.c3`**: [benchmarks/stdlib/math/math.c3]() Contains benchmarks for common scalar mathematical functions.
    *   `initialize()`: Sets up initial float values and configures iteration counts for specific math functions [benchmarks/stdlib/math/math.c3:14-30]().
    *   `sin()`, `cos()`, `sqrt()`, `log10()`, `pow()`, `atan2()`: Individual benchmarks for these respective mathematical operations [benchmarks/stdlib/math/math.c3:42-88]().
*   **`matrix.c3`**: [benchmarks/stdlib/math/matrix.c3]() Focuses on `Mat4` (4x4 matrix) operations.
    *   `initialize()`: Sets up initial `Mat4` and vector data, and configures iteration counts [benchmarks/stdlib/math/matrix.c3:15-35]().
    *   `mul()`: Benchmarks matrix multiplication (`Mat4 * Mat4`) [benchmarks/stdlib/math/matrix.c3:49-54]().
    *   `vec_mul()`: Benchmarks matrix-vector multiplication (`Mat4 * Vec4`) [benchmarks/stdlib/math/matrix.c3:57-62]().
    *   `inverse()`: Benchmarks matrix inversion [benchmarks/stdlib/math/matrix.c3:65-70]().
    *   `perspective()`: Benchmarks the generation of a perspective projection matrix [benchmarks/stdlib/math/matrix.c3:73-78]().
    *   `lookat()`: Benchmarks the generation of a look-at view matrix [benchmarks/stdlib/math/matrix.c3:81-86]().
*   **`quaternion.c3`**: [benchmarks/stdlib/math/quaternion.c3]() Benchmarks `Quat` (quaternion) operations.
    *   `initialize()`: Sets up initial `Quat` and vector data, and configures iteration counts [benchmarks/stdlib/math/quaternion.c3:15-36]().
    *   `mul()`: Benchmarks quaternion multiplication (`Quat * Quat`) [benchmarks/stdlib/math/quaternion.c3:49-54]().
    *   `rotate()`: Benchmarks rotating a 3D vector by a quaternion [benchmarks/stdlib/math/quaternion.c3:57-62]().
    *   `normalize()`: Benchmarks quaternion normalization [benchmarks/stdlib/math/quaternion.c3:65-70]().
    *   `slerp()`: Benchmarks spherical linear interpolation between two quaternions [benchmarks/stdlib/math/quaternion.c3:73-78]().
    *   `to_matrix()`: Benchmarks converting a quaternion to a 4x4 rotation matrix [benchmarks/stdlib/math/quaternion.c3:81-86]().
*   **`vector.c3`**: [benchmarks/stdlib/math/vector.c3]() Benchmarks `Vec3` (3D vector) operations.
    *   `initialize()`: Sets up initial vector data and configures iteration counts [benchmarks/stdlib/math/vector.c3:14-29]().
    *   `add()`: Benchmarks vector addition (`Vec3 + Vec3`) [benchmarks/stdlib/math/vector.c3:41-46]().
    *   `dot()`: Benchmarks dot product of two vectors [benchmarks/stdlib/math/vector.c3:49-54]().
    *   `cross()`: Benchmarks cross product of two vectors [benchmarks/stdlib/math/vector.c3:57-62]().
    *   `normalize()`: Benchmarks vector normalization [benchmarks/stdlib/math/vector.c3:65-70]().

### Encoding Benchmarks

This suite focuses on the performance of encoding and decoding operations.

*   **`csv.c3`**: (Not shown in full, but implied by context) This would contain benchmarks for CSV parsing and generation. The `std::encoding::csv` module [lib/std/encoding/csv.c3]() provides `CsvReader` and `CsvRow` for handling CSV data.
*   **`xml.c3`**: (Not shown in full, but implied by context) This would contain benchmarks for XML parsing and generation.

### Crypto Benchmarks

This suite would contain benchmarks for cryptographic primitives and hashing algorithms.

### String Benchmarks

*   **`string_trim.c3`**: [benchmarks/stdlib/core/string_trim.c3]() This file benchmarks various string trimming operations.
    *   `initialize_bench()`: Sets global warmup and max iterations, and specific iteration counts for `trim_many` and `trim_charset_many` [benchmarks/stdlib/core/string_trim.c3:6-12]().
    *   `trim_bench()`: A macro that encapsulates the benchmark logic for different trim functions, allowing testing with various character sets and target strings [benchmarks/stdlib/core/string_trim.c3:14-32]().
    *   `trim_control()`, `trim_whitespace_default()`, `trim_whitespace_default_ordered()`, `trim_whitespace_bad()`, `trim_whitespace_ordered_extended()`, `trim_charset_whitespace()`, `trim_many()`, `trim_charset_many()`: These functions define specific trimming scenarios to be benchmarked, comparing different approaches and character sets [benchmarks/stdlib/core/string_trim.c3:38-48]().

### Diagram: Standard Library Benchmark Suites

```mermaid
graph TD
    A[benchmarks/stdlib] --> B[collections];
    B --> B1[hashmap.c3];
    B --> B2[linkedlist.c3];
    A --> C[math];
    C --> C1[math.c3];
    C --> C2[matrix.c3];
    C --> C3[quaternion.c3];
    C --> C4[vector.c3];
    A --> D[encoding];
    D --> D1[csv.c3];
    D --> D2[xml.c3];
    A --> E[crypto];
    A --> F[core];
    F --> F1[string_trim.c3];
```
Sources: [benchmarks/stdlib/collections/hashmap.c3](), [benchmarks/stdlib/math/matrix.c3](), [benchmarks/stdlib/math/quaternion.c3](), [benchmarks/stdlib/math/vector.c3](), [benchmarks/stdlib/math/math.c3](), [lib/std/encoding/csv.c3](), [benchmarks/stdlib/core/string_trim.c3]()

## Compiler Benchmarks (`compiler_bench` workloads)

While the `runtime_benchmark.c3` harness focuses on standard library and application-level code, `compiler_bench` workloads refer to benchmarks designed to measure the performance of the C3 compiler itself. These typically involve compiling specific C3 source files or projects and measuring metrics like compilation time, memory usage, and generated code size.

The `test_suite_runner.c3` [test/src/test_suite_runner.c3]() is a general-purpose test runner that can be adapted to run compiler benchmarks. It provides utilities for:

*   **Executing external processes**: The test runner can invoke the `c3c` compiler with various arguments.
*   **Capturing output**: It can capture `stdout` and `stderr` from the compiler process for analysis.
*   **Parsing results**: It includes logic to parse compiler output, including errors and warnings [test/src/test_suite_runner.c3:170-256]().
*   **Temporary file management**: It can create and manage temporary files and directories for compilation artifacts.

A `compiler_bench` workload would typically involve:

1.  A C3 source file or project to be compiled.
2.  A script or configuration that invokes `c3c` with specific flags (e.g., optimization levels, target platforms).
3.  Measurement of the time taken for `c3c` to complete.
4.  Analysis of the compiler's output for success/failure, and potentially parsing specific metrics if the compiler is instrumented to report them.

These workloads are crucial for tracking compiler performance regressions and improvements over time.

Sources: [test/src/test_suite_runner.c3:1-889]()

---

# Page: C3 Language Grammar

# C3 Language Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/grammar/Makefile](resources/grammar/Makefile)
- [resources/grammar/c3.l](resources/grammar/c3.l)
- [resources/grammar/check_grammar.sh](resources/grammar/check_grammar.sh)
- [resources/grammar/grammar.y](resources/grammar/grammar.y)
- [src/compiler/lexer.c](src/compiler/lexer.c)

</details>



This document describes the formal grammar specification of the C3 programming language, outlining the lexical elements, syntactic structures, and language constructs that form valid C3 programs. This grammar definition is used by the lexer and parser components of the C3 compiler to transform source code into an abstract syntax tree (AST) for further processing.

For information about the semantic analysis of C3 code after parsing, see [Semantic Analysis](#2.2). For details about the compiler internals that implement this grammar, see [Parsing and Lexical Analysis](#2.1).

## 1. Grammar Definition System

The C3 language grammar is defined using a combination of lexical patterns (handled by Flex) and grammar rules (handled by Bison), following the standard approach for compiler front-ends.

### 1.1 Grammar Components

The core grammar is defined in two primary resource files:
*   `c3.l`: The Flex lexer specification containing regex patterns for tokens.
*   `grammar.y`: The Bison parser specification containing the Context-Free Grammar (CFG).

```mermaid
graph TD
    subgraph "Natural Language Space"
        C3Src["C3 Source Code"]
    end

    subgraph "Code Entity Space"
        Lexer["Lexer (lexer.c / c3.l)"]
        Parser["Parser (grammar.y)"]
        Tokens["TokenType (compiler_internal.h)"]
        AST["AST Nodes (ast.h)"]
    end

    C3Src -->|"lexical scanning"| Lexer
    Lexer -->|"produces"| Tokens
    Tokens -->|"consumed by"| Parser
    Parser -->|"builds"| AST
```

Sources: [resources/grammar/c3.l:1-280](), [resources/grammar/grammar.y:1-40](), [src/compiler/lexer.c:15-186]()

### 1.2 Build Process

The grammar is compiled into lexer and parser components using the following build process:

```mermaid
flowchart LR
    C3L["c3.l"] --> Flex["flex"]
    GrammarY["grammar.y"] --> Bison["bison"]
    Flex --> LexYY["lex.yy.c"]
    Bison --> GrammarTab["grammar.tab.c"]
    LexYY --> CC["cc compiler"]
    GrammarTab --> CC
    CC --> C3Yacc["c3yacc executable"]
```

Sources: [resources/grammar/Makefile:1-4]()

## 2. Lexical Elements

The lexical analyzer (lexer) breaks down the source code into tokens, which are the fundamental building blocks of the language.

### 2.1 Token Types

The C3 language defines several categories of tokens, including:

| Token Category | Examples | Description |
|----------------|----------|-------------|
| Keywords | `IF`, `WHILE`, `RETURN`, `STRUCT` | Reserved words with special meaning [resources/grammar/c3.l:109-173]() |
| Identifiers | `IDENT`, `TYPE_IDENT`, `CONST_IDENT` | Names for variables, types, and constants [resources/grammar/grammar.y:14-15]() |
| Special Identifiers | `AT_IDENT`, `HASH_IDENT`, `CT_IDENT` | Identifiers with special prefixes (`@`, `#`, `$`) [resources/grammar/c3.l:175-186]() |
| Literals | `INTEGER`, `STRING_LITERAL`, `CHAR_LITERAL`, `REAL` | Constant values [resources/grammar/c3.l:187-205]() |
| Operators | `ADD_ASSIGN`, `SHL_OP`, `EQ_OP`, `NE_OP` | Symbols for operations [resources/grammar/c3.l:221-230]() |
| Compile-time | `CT_IF`, `CT_ECHO`, `CT_ASSERT`, `CT_VAARG` | Tokens for compile-time operations [resources/grammar/c3.l:61-88]() |

Sources: [resources/grammar/grammar.y:14-39](), [resources/grammar/c3.l:59-279]()

### 2.2 Lexer Implementation

The compiler implements a manual lexer in `src/compiler/lexer.c` that mirrors many of the rules in `c3.l`. It uses helper functions like `peek()` [src/compiler/lexer.c:19](), `next()` [src/compiler/lexer.c:39](), and `match()` [src/compiler/lexer.c:70]() to traverse the source buffer.

```mermaid
graph LR
    subgraph "lexer.c Scanning"
        WS["skip_whitespace"]
        CM["parse_line_comment"]
        MCM["parse_multiline_comment"]
        TK["lexer_scan_token_inner"]
    end

    TK --> WS
    WS --> CM
    WS --> MCM
```

Sources: [src/compiler/lexer.c:195-246]()

## 3. Syntax Structure

### 3.1 Top-Level Declarations

The C3 language allows the following declarations at the top level of a source file, defined by the `translation_unit` [resources/grammar/grammar.y:43]() and `top_level_decl` [resources/grammar/grammar.y:86]() rules.

*   **Module & Imports**: `MODULE` [resources/grammar/grammar.y:49]() and `IMPORT` [resources/grammar/grammar.y:174]().
*   **Functions**: `func_definition` [resources/grammar/grammar.y:92]().
*   **Types**: `struct_declaration` [resources/grammar/grammar.y:103](), `enum_declaration` [resources/grammar/grammar.y:105](), `typedef_declaration` [resources/grammar/grammar.y:102]().
*   **Globals**: `global_declaration` [resources/grammar/grammar.y:100]() and `const_declaration` [resources/grammar/grammar.y:99]().
*   **Compile-time**: `ct_assert_stmt` [resources/grammar/grammar.y:148](), `ct_error_stmt` [resources/grammar/grammar.y:158](), `ct_echo_stmt` [resources/grammar/grammar.y:162]().

Sources: [resources/grammar/grammar.y:43-109]()

### 3.2 Expression Hierarchy

Expressions in C3 follow a specific precedence hierarchy. The lexer defines the base tokens used in these expressions:

1.  **Constants**: `INTEGER` [resources/grammar/c3.l:190](), `REAL` [resources/grammar/c3.l:198](), `STRING_LITERAL` [resources/grammar/c3.l:204]().
2.  **Assignment**: `MUL_ASSIGN`, `DIV_ASSIGN`, `ADD_ASSIGN`, `SUB_ASSIGN` [resources/grammar/c3.l:225-228]().
3.  **Logical**: `AND_OP`, `OR_OP` [resources/grammar/grammar.y:20]().
4.  **Relational**: `LE_OP`, `GE_OP`, `EQ_OP`, `NE_OP` [resources/grammar/grammar.y:19]().
5.  **Shift**: `SHL_OP`, `SHR_OP` [resources/grammar/grammar.y:19]().

Sources: [resources/grammar/grammar.y:14-22](), [resources/grammar/c3.l:187-230]()

## 4. Language Constructs

### 4.1 Statements

C3 supports a variety of statement types:

| Statement Type | Bison Token | Description |
|----------------|--------------|-------------|
| Control Flow | `IF`, `ELSE`, `SWITCH`, `WHILE`, `DO`, `FOR` | Standard branching and loops [resources/grammar/grammar.y:30-31]() |
| Iteration | `FOREACH`, `FOREACH_R` | Iteration over containers [resources/grammar/grammar.y:30]() |
| Error Handling | `TRY`, `CATCH` | Optional-based error management [resources/grammar/grammar.y:33]() |
| Scoping | `DEFER`, `SCOPE` | Resource and scope management [resources/grammar/grammar.y:33]() |

Sources: [resources/grammar/grammar.y:30-33]()

### 4.2 Type System

C3 supports a rich type system including primitives (e.g., `INT`, `FLOAT128`, `BOOL`), user-defined types (`STRUCT`, `UNION`, `ENUM`), and derived types like pointers and arrays.

| Type Category | Bison Token | Description |
|---------------|-------------|-------------|
| Integer | `INT`, `LONG`, `SHORT`, `CHAR`, `INT128` | Signed integers [resources/grammar/grammar.y:24-25]() |
| Unsigned | `UINT`, `ULONG`, `USHORT`, `ICHAR`, `UINT128` | Unsigned integers [resources/grammar/grammar.y:24-25]() |
| Float | `FLOAT`, `DOUBLE`, `FLOAT16`, `FLOAT128` | Floating point [resources/grammar/grammar.y:24-25]() |
| Special | `VOID`, `ANY`, `TYPEID`, `BOOL` | Built-in special types [resources/grammar/grammar.y:24-26]() |

For details, see the [Type System](#2.4) page.

Sources: [resources/grammar/grammar.y:24-27]()

## 5. Debug Symbols Generation

C3 provides comprehensive support for generating debug information (DWARF for Linux/macOS, CodeView for Windows) based on the language grammar and AST structure. This involves emitting metadata for types, variables, functions, and lexical scopes, which is crucial for effective debugging.

For details, see [Debug Symbols Generation](#5.1).

## 6. Language Features and Metaprogramming

The C3 language includes several distinctive features and metaprogramming capabilities that extend beyond a typical C-like language. These features are integrated into the grammar and supported by the compiler's semantic analysis and code generation phases. Examples include macros, generics, compile-time evaluation, attributes, contracts, and more.

For details, see [Language Features and Metaprogramming](#5.2).

## 7. Example C3 Code

### 7.1 Macros and Attributes
Macros use the `MACRO` keyword and can take attributes using the `@` prefix.
```c3
macro void @swap(&a, &b)
{
    $typeof(*a) temp = *a;
    *a = *b;
    *b = temp;
}
```
Sources: [resources/grammar/grammar.y:108](), [resources/grammar/c3.l:150]()

### 7.2 Faults and Error Handling
Faults are defined with `FAULTDEF` and handled via `try` or `catch`.
```c3
faultdef MyError { BAD_VALUE, OUT_OF_BOUNDS }

fn int! get_value(int i) {
    if (i < 0) return MyError.BAD_VALUE!;
    return i;
}
```
Sources: [resources/grammar/grammar.y:205-212](), [resources/grammar/c3.l:131]()

---

# Page: Debug Symbols Generation

# Debug Symbols Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/llvm_codegen_debug_info.c](src/compiler/llvm_codegen_debug_info.c)
- [test/test_suite/concurrency/atomic_load_store_debug.c3t](test/test_suite/concurrency/atomic_load_store_debug.c3t)
- [test/test_suite/debug_symbols/constants.c3t](test/test_suite/debug_symbols/constants.c3t)
- [test/test_suite/debug_symbols/constants_mingw.c3t](test/test_suite/debug_symbols/constants_mingw.c3t)
- [test/test_suite/debug_symbols/ct_foreach.c3t](test/test_suite/debug_symbols/ct_foreach.c3t)
- [test/test_suite/debug_symbols/defer_macro.c3t](test/test_suite/debug_symbols/defer_macro.c3t)
- [test/test_suite/debug_symbols/foreach.c3t](test/test_suite/debug_symbols/foreach.c3t)

</details>



This page documents the implementation of debug symbols generation in the C3 compiler (`c3c`). The compiler generates industry-standard debug metadata (DWARF for Unix/macOS and CodeView for Windows) by integrating with LLVM's `DIBuilder` API.

## 1. Overview and Architecture

Debug information generation is primarily handled during the LLVM IR generation phase. The compiler tracks source locations, lexical scopes, and type metadata to produce a mapping between the high-level C3 source and the generated machine code.

### 1.1 The Debug Context
The `DebugContext` structure, defined in `src/compiler/llvm_codegen_internal.h`, encapsulates the state required for metadata generation.

| Field | Description |
|-------|-------------|
| `builder` | The `LLVMDIBuilderRef` used to create all metadata nodes. |
| `compile_unit` | The top-level `DICompileUnit` for the current module. |
| `file` | The current source file being processed. |
| `function` | The `DISubprogram` metadata for the current function. |
| `block_stack` | A stack of `DebugScope` objects representing nested lexical blocks. |

Sources: [src/compiler/llvm_codegen_internal.h:51-64]()

### 1.2 Debug Information Pipeline

The following diagram illustrates how C3 entities are transformed into LLVM Debug Metadata via the `GenContext`.

**Diagram: Entity to Metadata Mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space (C3 Entities)"
        C3Module["Module"]
        C3Func["Function (Decl)"]
        C3Var["Local Variable (Decl)"]
        C3Type["Type System"]
    end

    subgraph "Code Entity Space (LLVM Codegen)"
        GenCtx["GenContext (llvm_codegen_internal.h)"]
        DIBuilder["LLVMDIBuilderRef"]
        
        subgraph "Metadata Functions (llvm_codegen_debug_info.c)"
            EmitFunc["llvm_emit_debug_function"]
            EmitLocal["llvm_emit_debug_local_var"]
            GetType["llvm_get_debug_type_internal"]
        end
    end

    subgraph "Output Space (LLVM Metadata)"
        DIUnit["DICompileUnit"]
        DISub["DISubprogram"]
        DIVar["DILocalVariable"]
        DIType["DIType"]
    end

    C3Module --> GenCtx
    C3Func --> EmitFunc
    C3Var --> EmitLocal
    C3Type --> GetType

    EmitFunc --> DISub
    EmitLocal --> DIVar
    GetType --> DIType
    GenCtx --> DIUnit
```

Sources: [src/compiler/llvm_codegen_debug_info.c:108-134](), [src/compiler/llvm_codegen_debug_info.c:154-175](), [src/compiler/llvm_codegen_debug_info.c:9-25]()

## 2. Implementation Details

### 2.1 Lexical Scopes and Tracking
The compiler tracks nested scopes using a `block_stack`. When entering a compound statement (e.g., `{ ... }`), the compiler pushes a new lexical scope.

- **Scope Management**: The compiler uses `llvm_debug_current_scope` to retrieve the active lexical block from the stack. If no block is active, it defaults to the `compile_unit`. [src/compiler/llvm_codegen_debug_info.c:102-106]()
- **Location Mapping**: Instructions are associated with a `DILocation` using `llvm_create_debug_location_with_inline`. This function respects the `inline_loc` from the `block_stack` to support correct debugging of inlined code. [src/compiler/llvm_codegen_debug_info.c:49-54]()

Sources: [src/compiler/llvm_codegen_debug_info.c:102-106](), [src/compiler/llvm_codegen_debug_info.c:49-54]()

### 2.2 Variable Debug Info
Variables are registered with the debugger using either `Declare` or `Value` records:
- **`llvm_emit_debug_declare`**: Inserts a `dbg.declare` record for variables with fixed memory addresses (alloca). [src/compiler/llvm_codegen_debug_info.c:145-152]()
- **`llvm_emit_debug_value`**: Inserts a `dbg.value` record for variables that may be optimized into SSA registers. [src/compiler/llvm_codegen_debug_info.c:136-142]()
- **Local Variables**: `llvm_emit_debug_local_var` handles the creation of `DILocalVariable` metadata, determining if the variable is optimized or a formal argument. [src/compiler/llvm_codegen_debug_info.c:154-175]()

Sources: [src/compiler/llvm_codegen_debug_info.c:136-152](), [src/compiler/llvm_codegen_debug_info.c:154-175]()

### 2.3 Type Metadata Generation
The function `llvm_get_debug_type_internal` (and its specialized variants) maps C3 types to LLVM metadata:
- **Basic Types**: Mapped via `llvm_debug_simple_type` to DWARF encodings such as `DW_ATE_signed` (for `int`) or `DW_ATE_unsigned_char` (for `char`). [src/compiler/llvm_codegen_debug_info.c:14](), [test/test_suite/debug_symbols/ct_foreach.c3t:40]()
- **Composite Types**: Structures are generated via `llvm_get_debug_struct`, which uses `LLVMDIBuilderCreateStructType` to define the layout, including bit-size and alignment. [src/compiler/llvm_codegen_debug_info.c:55-84]()
- **Members**: Structure fields are created using `llvm_get_debug_member`, which calculates the bit offset for each field. [src/compiler/llvm_codegen_debug_info.c:86-98]()
- **Special Types**: Support exists for pointers, vectors, typedefs, arrays, error unions, slices, and enums. [src/compiler/llvm_codegen_debug_info.c:15-25]()

Sources: [src/compiler/llvm_codegen_debug_info.c:9-25](), [src/compiler/llvm_codegen_debug_info.c:55-98]()

## 3. Data Flow for Function Debugging

The following diagram shows the sequence of operations when emitting a function with debug symbols.

**Diagram: Function Debug Emission Sequence**

```mermaid
sequenceDiagram
    participant C as Codegen (GenContext)
    participant D as DebugInfo (llvm_codegen_debug_info.c)
    participant L as LLVM (DIBuilder)

    C->>D: llvm_emit_debug_function(decl)
    activate D
    D->>L: LLVMDIBuilderCreateFunction(...)
    L-->>D: DISubprogram Metadata
    D->>L: LLVMSetSubprogram(backend_ref, metadata)
    deactivate D
    
    Note over C,D: During instruction generation...
    C->>D: llvm_create_debug_location_with_inline(row, col, scope)
    D->>L: LLVMDIBuilderCreateDebugLocation(...)
    L-->>C: DILocation Metadata
```

Sources: [src/compiler/llvm_codegen_debug_info.c:108-134](), [src/compiler/llvm_codegen_debug_info.c:49-54]()

## 4. Special Features Support

### 4.1 Atomic Operations
Atomic operations (e.g., `@atomic_load`, `@atomic_store`) preserve debug information by mapping the LLVM atomic instructions to the source location of the C3 builtin call. For example, a call to `@atomic_load` in `test/test_suite/concurrency/atomic_load_store_debug.c3` results in LLVM IR instructions tagged with `!dbg` metadata pointing to the correct line in the `.c3` source.

Sources: [test/test_suite/concurrency/atomic_load_store_debug.c3t:40-53]()

### 4.2 Macros and Defers
Macros and defer blocks require careful tracking of the "inline at" location to ensure the debugger can trace back to the call site.
- **Inlining**: `llvm_create_debug_location_with_inline` uses `c->debug.block_stack->inline_loc` to correctly attribute code generated from macros. [src/compiler/llvm_codegen_debug_info.c:53]()
- **Defer Scopes**: Lexical blocks inside `defer` or macros (like `@scratch`) maintain their own scopes while linking back to the parent function. For example, the `@scratch` macro in `test/test_suite/debug_symbols/defer_macro.c3t` generates a `defer` block, and the debug information correctly reflects the original source location of the macro invocation. [test/test_suite/debug_symbols/defer_macro.c3t:124-128]()

Sources: [src/compiler/llvm_codegen_debug_info.c:49-54](), [test/test_suite/debug_symbols/defer_macro.c3t:124-128]()

### 4.3 Constants
Global constants are emitted as `DIGlobalVariableExpression`. The compiler distinguishes between internal (private) and public constants using the `isLocal` flag.
- **DWARF Metadata**: Constants like `AA` and `BB` in `test/test_suite/debug_symbols/constants.c3` generate `DIGlobalVariable` entries with the correct `line` and `type` information. [test/test_suite/debug_symbols/constants.c3t:19-29]()
- **CodeView Metadata**: For Windows targets (MinGW), similar `DIGlobalVariable` entries are generated, ensuring debug information is available for constants. [test/test_suite/debug_symbols/constants_mingw.c3t:20-30]()

Sources: [test/test_suite/debug_symbols/constants.c3t:19-29](), [test/test_suite/debug_symbols/constants_mingw.c3t:20-30]()

### 4.4 Foreach Loops
The `foreach` loop construct in C3, as seen in `test/test_suite/debug_symbols/foreach.c3t`, generates debug information that correctly maps the loop variable and its usage back to the source. The `DILexicalBlock` metadata is used to define the scope of the loop variable `a` and any variables declared within the loop body. [test/test_suite/debug_symbols/foreach.c3t:29-32]()

Sources: [test/test_suite/debug_symbols/foreach.c3t:29-32]()

### 4.5 Compile-Time Foreach
The `$foreach` compile-time construct, demonstrated in `test/test_suite/debug_symbols/ct_foreach.c3t`, also generates debug information. Although the loop is unrolled at compile time, the resulting instructions are still associated with the source lines from the original `$foreach` block, allowing for debugging of the generated code. [test/test_suite/debug_symbols/ct_foreach.c3t:17-25]()

Sources: [test/test_suite/debug_symbols/ct_foreach.c3t:17-25]()

## 5. Summary of Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `llvm_emit_debug_function` | `llvm_codegen_debug_info.c` | Creates `DISubprogram` for a function declaration. |
| `llvm_emit_debug_local_var` | `llvm_codegen_debug_info.c` | Creates `DILocalVariable` for stack or register variables. |
| `llvm_get_debug_type_internal` | `llvm_codegen_debug_info.c` | Recursively generates metadata for C3 types. |
| `llvm_get_debug_struct` | `llvm_codegen_debug_info.c` | Specifically handles `DICompositeType` for structs. |
| `llvm_create_debug_location_with_inline` | `llvm_codegen_debug_info.c` | Produces `DILocation` metadata for instructions. |

Sources: [src/compiler/llvm_codegen_debug_info.c:108](), [src/compiler/llvm_codegen_debug_info.c:154](), [src/compiler/llvm_codegen_debug_info.c:9](), [src/compiler/llvm_codegen_debug_info.c:55](), [src/compiler/llvm_codegen_debug_info.c:49]()

---

# Page: Language Features and Metaprogramming

# Language Features and Metaprogramming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/core/builtin.c3](lib/std/core/builtin.c3)
- [releasenotes.md](releasenotes.md)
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
- [src/version.h](src/version.h)
- [test/test_suite/arrays/slice_negative.c3t](test/test_suite/arrays/slice_negative.c3t)
- [test/test_suite/attributes/attr_eval_with_return.c3](test/test_suite/attributes/attr_eval_with_return.c3)
- [test/test_suite/attributes/attr_not_imported.c3](test/test_suite/attributes/attr_not_imported.c3)
- [test/test_suite/attributes/attrdef_err.c3](test/test_suite/attributes/attrdef_err.c3)
- [test/test_suite/attributes/attribute_no_infer_type.c3t](test/test_suite/attributes/attribute_no_infer_type.c3t)
- [test/test_suite/attributes/attribute_params.c3](test/test_suite/attributes/attribute_params.c3)
- [test/test_suite/attributes/attribute_visibility.c3t](test/test_suite/attributes/attribute_visibility.c3t)
- [test/test_suite/attributes/attributes_if_2093.c3t](test/test_suite/attributes/attributes_if_2093.c3t)
- [test/test_suite/attributes/attributes_repeat_param.c3t](test/test_suite/attributes/attributes_repeat_param.c3t)
- [test/test_suite/attributes/illegal_attr.c3](test/test_suite/attributes/illegal_attr.c3)
- [test/test_suite/attributes/recursive_attributes.c3](test/test_suite/attributes/recursive_attributes.c3)
- [test/test_suite/attributes/user_defined_attributes.c3t](test/test_suite/attributes/user_defined_attributes.c3t)
- [test/test_suite/bitstruct/bitstruct_be.c3t](test/test_suite/bitstruct/bitstruct_be.c3t)
- [test/test_suite/builtins/exacts.c3t](test/test_suite/builtins/exacts.c3t)
- [test/test_suite/builtins/overflows.c3t](test/test_suite/builtins/overflows.c3t)
- [test/test_suite/builtins/reverse_builtin.c3t](test/test_suite/builtins/reverse_builtin.c3t)
- [test/test_suite/compile_time/ct_builtin_time_date.c3t](test/test_suite/compile_time/ct_builtin_time_date.c3t)
- [test/test_suite/compile_time/ct_memberof.c3t](test/test_suite/compile_time/ct_memberof.c3t)
- [test/test_suite/errors/general_error_regression.c3t](test/test_suite/errors/general_error_regression.c3t)
- [test/test_suite/errors/or_and_rethrow.c3t](test/test_suite/errors/or_and_rethrow.c3t)
- [test/test_suite/from_docs/examples_defer.c3t](test/test_suite/from_docs/examples_defer.c3t)
- [test/test_suite/from_docs/examples_forswitch.c3t](test/test_suite/from_docs/examples_forswitch.c3t)
- [test/test_suite/initializer_lists/general_tests.c3t](test/test_suite/initializer_lists/general_tests.c3t)
- [test/test_suite/initializer_lists/statics.c3t](test/test_suite/initializer_lists/statics.c3t)
- [test/test_suite/initializer_lists/subarrays.c3t](test/test_suite/initializer_lists/subarrays.c3t)
- [test/test_suite/methods/enum_distinct_err_methods.c3t](test/test_suite/methods/enum_distinct_err_methods.c3t)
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



This page surveys the distinctive language features and metaprogramming capabilities implemented and tested within the C3 compiler (`c3c`). It covers macros, generics, compile-time evaluation, attributes, contracts, optionals/faults, `defer` statements, interfaces, bitstructs, and vectors, detailing their implementation aspects and usage.

## Macros

C3 supports powerful compile-time macros, allowing code generation and transformation. Macros are defined using the `macro` keyword and can take parameters. They are expanded during the semantic analysis phase.

**Implementation Details:**
Macros are processed during semantic analysis. The `sema_analyse_macro` function [src/compiler/sema_decls.c:8-8]() is responsible for analyzing macro declarations. Macro calls are handled by `llvm_emit_macro_block` [src/compiler/llvm_codegen_expr.c:28-28]() and `llvm_emit_macro_body_expansion` [src/compiler/llvm_codegen_expr.c:45-45]() during code generation. The compiler has a maximum recursion depth for macros to prevent infinite loops [src/compiler/compiler_internal.h:55-55]().

**Example:**
```c3
macro my_macro(arg: int) {
    $exec {
        print("Macro called with: %d\n", arg);
    }
}

my_macro(10);
```
Sources:
- [src/compiler/sema_decls.c:8-8]()
- [src/compiler/llvm_codegen_expr.c:28-28]()
- [src/compiler/llvm_codegen_expr.c:45-45]()
- [src/compiler/compiler_internal.h:55-55]()

## Generics

C3 provides generics to write type-agnostic code. Generic declarations can be functions, structs, or other types that operate on type parameters.

**Implementation Details:**
Generic declarations are unified based on their parameter names using `unify_generic_decl` [src/compiler/parse_global.c:176-192](). The compiler tracks generic IDs using `compiler.context.generic_id_counter` [src/compiler/parse_global.c:191-191] to ensure unique identification of generic instances. The maximum depth for generic instantiation is limited by `MAX_GENERIC_DEPTH` [src/compiler/compiler_internal.h:48-48] and the maximum suffix length for generated names is `MAX_GENERIC_SUFFIX` [src/compiler/compiler_internal.h:49-49] to prevent excessively long symbols.

**Example:**
```c3
struct List<T> {
    data: T[];
    count: int;
}

fn add<T>(list: &mut List<T>, item: T) {
    // ... implementation ...
}
```
Sources:
- [src/compiler/parse_global.c:176-192]()
- [src/compiler/parse_global.c:191-191]()
- [src/compiler/compiler_internal.h:48-48]()
- [src/compiler/compiler_internal.h:49-49]()

## Compile-Time Evaluation (`$if`, `$for`, `$exec`)

C3 offers powerful compile-time evaluation features, allowing code to be executed or conditionally compiled during the compilation process.

*   **`$if`**: Conditional compilation based on compile-time expressions.
*   **`$for`**: Compile-time loops for generating repetitive code.
*   **`$exec`**: Executes arbitrary C3 code at compile-time.

**Implementation Details:**
Compile-time `if` statements are handled by `sema_analyse_ct_if_stmt` [src/compiler/sema_stmts.c:14-14](). Compile-time `for` loops are analyzed by `sema_analyse_ct_for_stmt` [src/compiler/sema_stmts.c:12-12]() and `sema_analyse_ct_foreach_stmt` [src/compiler/sema_stmts.c:13-13](). The `$exec` keyword is parsed by `parse_exec` [src/compiler/parse_global.c:22-22](). The `sema_expr_resolve_ct_eval` function [src/compiler/sema_expr.c:59-59]() is crucial for resolving compile-time expressions.

**Example:**
```c3
$if target_os == .windows {
    import "win32";
} else {
    import "posix";
}

$for i in 0..5 {
    const MY_CONST_{i} = i * 10;
}

$exec {
    // This code runs at compile-time
    print("Compile-time execution example.\n");
}
```
Sources:
- [src/compiler/sema_stmts.c:14-14]()
- [src/compiler/sema_stmts.c:12-12]()
- [src/compiler/sema_stmts.c:13-13]()
- [src/compiler/parse_global.c:22-22]()
- [src/compiler/sema_expr.c:59-59]()

## Attributes

Attributes provide a way to attach metadata to declarations, influencing compiler behavior or generating additional code.

**Implementation Details:**
Attributes are parsed and analyzed by `sema_analyse_attribute` [src/compiler/sema_decls.c:37-37]() and `sema_analyse_attributes_inner` [src/compiler/sema_decls.c:38-39](). The `AttributeDomain` enum [src/compiler/sema_decls.c:36-36]() categorizes where attributes can be applied. Attributes like `@align` are checked for validity, ensuring they are power-of-two and within `MAX_ALIGNMENT` [src/compiler/sema_decls.c:55-84](). The `@section` attribute has specific checks for Mach-O targets [src/compiler/sema_decls.c:89-119]().

**Example:**
```c3
@align(16)
struct MyAlignedStruct {
    a: int;
    b: int;
}

@deprecated("Use new_function instead")
fn old_function() {
    // ...
}
```
Sources:
- [src/compiler/sema_decls.c:37-37]()
- [src/compiler/sema_decls.c:38-39]()
- [src/compiler/sema_decls.c:36-36]()
- [src/compiler/sema_decls.c:55-84]()
- [src/compiler/sema_decls.c:89-119]()

## Contracts

Contracts allow specifying preconditions (`@require`) and postconditions (`@ensure`) for functions and other declarations, enabling static analysis and runtime checks.

**Implementation Details:**
Contracts are parsed by `parse_contracts` [src/compiler/parse_global.c:27-27]() and attached to declarations using `parse_attach_contracts` [src/compiler/parse_global.c:195-217](). The `assert_create_from_contract` function [src/compiler/sema_stmts.c:31-31]() is used to generate assertions from contracts. The maximum contract depth is defined by `MAX_CONTRACT_DEPTH` [src/compiler/compiler_internal.h:56-56]().

**Example:**
```c3
fn divide(a: int, b: int) : int
@require b != 0 : "Divisor cannot be zero"
@ensure return * b == a : "Result times divisor must equal dividend"
{
    return a / b;
}
```
Sources:
- [src/compiler/parse_global.c:27-27]()
- [src/compiler/parse_global.c:195-217]()
- [src/compiler/sema_stmts.c:31-31]()
- [src/compiler/compiler_internal.h:56-56]()

## Optionals and Faults

C3 provides `optional` types and `faults` for robust error handling, inspired by concepts like Rust's `Option` and `Result`.

*   **Optionals**: Represent values that may or may not be present.
*   **Faults**: Represent operations that can fail, returning either a successful value or an error.

**Implementation Details:**
Optional expressions are analyzed by `sema_expr_analyse_optional` [src/compiler/sema_expr.c:74-74](). The `!` operator for rethrowing faults is parsed by `parse_rethrow_expr` [src/compiler/parse_expr.c:98-108](). The `try` and `catch` keywords are used for fault handling, with `sema_analyse_try_unwrap` [src/compiler/sema_stmts.c:34-34]() and `sema_analyse_catch_unwrap` [src/compiler/sema_stmts.c:43-43]() handling their semantic analysis. `llvm_emit_optional` [src/compiler/llvm_codegen_expr.c:20-20]() and `llvm_emit_try_unwrap` [src/compiler/llvm_codegen_expr.c:33-33]() are involved in code generation.

**Example:**
```c3
fn find_item(id: int) : optional<string> {
    if id == 42 {
        return "Found it!";
    }
    return null; // Represents no value
}

fn process_item(id: int) : fault<string, MyError> {
    let item = find_item(id)!; // Unwrap optional, rethrow if null
    // ... process item ...
    return item;
}
```
Sources:
- [src/compiler/sema_expr.c:74-74]()
- [src/compiler/parse_expr.c:98-108]()
- [src/compiler/sema_stmts.c:34-34]()
- [src/compiler/sema_stmts.c:43-43]()
- [src/compiler/llvm_codegen_expr.c:20-20]()
- [src/compiler/llvm_codegen_expr.c:33-33]()

## Defer

The `defer` statement ensures that a specified block of code is executed when the current scope exits, regardless of how the scope is exited (e.g., return, throw, or fall-through).

**Implementation Details:**
`defer` statements are analyzed by `sema_analyse_defer_stmt` [src/compiler/sema_stmts.c:17-17]() and `sema_analyse_defer_stmt_body` [src/compiler/sema_stmts.c:29-29](). The compiler checks if a `defer` block contains `try` or `catch` statements using `sema_defer_has_try_or_catch` [src/compiler/sema_stmts.c:27-27]().

**Example:**
```c3
fn open_and_close_file(path: string) {
    let file = open_file(path);
    defer {
        close_file(file); // This will always run
    }
    // ... do something with file ...
}
```
Sources:
- [src/compiler/sema_stmts.c:17-17]()
- [src/compiler/sema_stmts.c:29-29]()
- [src/compiler/sema_stmts.c:27-27]()

## Interfaces

C3 supports interfaces for defining contracts that types can implement, enabling polymorphism.

**Implementation Details:**
Interface methods are parsed by `FUNC_PARSE_INTERFACE` [src/compiler/parse_global.c:14-14](). The `MAX_INTERFACES` constant [src/compiler/compiler_internal.h:44-44]() limits the number of interfaces. Dynamic dispatch for interfaces is handled by `llvm_emit_dynamic_search` [src/compiler/llvm_codegen_expr.c:15-15]().

**Example:**
```c3
interface Logger {
    fn log(message: string);
}

struct ConsoleLogger {
    // ...
}

impl Logger for ConsoleLogger {
    fn log(message: string) {
        print("Console: %s\n", message);
    }
}
```
Sources:
- [src/compiler/parse_global.c:14-14]()
- [src/compiler/compiler_internal.h:44-44]()
- [src/compiler/llvm_codegen_expr.c:15-15]()

## Bitstructs

Bitstructs allow defining structures where members occupy specific bit-fields, providing fine-grained control over memory layout.

**Implementation Details:**
Bitstruct declarations are analyzed by `sema_analyse_bitstruct` [src/compiler/sema_decls.c:26-26]() and their members by `sema_analyse_bitstruct_member` [src/compiler/sema_decls.c:31-31](). The `MAX_BITSTRUCT` constant [src/compiler/compiler_internal.h:45-45]() defines the maximum size. Code generation for bitstructs involves `llvm_emit_initialize_reference_bitstruct` [src/compiler/llvm_codegen_expr.c:24-24]() and `llvm_emit_bitstruct_value_update` [src/compiler/llvm_codegen_expr.c:52-52](). The compiler also checks for byte swapping requirements for bitstructs using `bitstruct_requires_byteswap` [src/compiler/llvm_codegen_expr.c:10-10]().

**Example:**
```c3
bitstruct PacketHeader {
    version: u4;
    type: u4;
    length: u16;
    checksum: u16;
}
```
Sources:
- [src/compiler/sema_decls.c:26-26]()
- [src/compiler/sema_decls.c:31-31]()
- [src/compiler/compiler_internal.h:45-45]()
- [src/compiler/llvm_codegen_expr.c:24-24]()
- [src/compiler/llvm_codegen_expr.c:52-52]()
- [src/compiler/llvm_codegen_expr.c:10-10]()

## Vectors

C3 provides built-in vector types for SIMD operations, allowing efficient processing of multiple data elements in parallel.

**Implementation Details:**
Vector initializers are handled by `llvm_emit_vector_initializer_list` [src/compiler/llvm_codegen_expr.c:34-34](). Vector comparisons are converted by `llvm_convert_vector_comparison` [src/compiler/llvm_codegen_expr.c:37-38]() and emitted by `llvm_emit_vec_comp` [src/compiler/llvm_codegen_expr.c:39-39](). The `llvm_update_vector` function [src/compiler/llvm_codegen_expr.c:13-13]() is used to modify individual elements of a vector. The `releasenotes.md` [releasenotes.md:6-6]() mentions a regression fix for `vec.pow(x)`, indicating specific vector operations are supported. Slice equality for flat types is lowered to `memcmp` [releasenotes.md:32-32](), which can apply to vector-like structures.

**Example:**
```c3
let v1: f32x4 = .{1.0, 2.0, 3.0, 4.0};
let v2: f32x4 = .{5.0, 6.0, 7.0, 8.0};
let v_sum = v1 + v2; // Element-wise addition
```
Sources:
- [src/compiler/llvm_codegen_expr.c:34-34]()
- [src/compiler/llvm_codegen_expr.c:37-38]()
- [src/compiler/llvm_codegen_expr.c:39-39]()
- [src/compiler/llvm_codegen_expr.c:13-13]()
- [releasenotes.md:6-6]()
- [releasenotes.md:32-32]()

## Feature Interaction Diagram

The following diagram illustrates the high-level interactions between some of the C3 language features and their corresponding compiler components.

```mermaid
graph TD
    subgraph "C3 Source Code"
        A[Macros]
        B[Generics]
        C[Compile-Time Evaluation]
        D[Attributes]
        E[Contracts]
        F[Optionals/Faults]
        G[Defer]
        H[Interfaces]
        I[Bitstructs]
        J[Vectors]
    end

    subgraph "C3 Compiler (c3c)"
        P[Parser] --> S[Semantic Analyzer]
        S --> G_C[Code Generator (LLVM)]

        A -- "Macro Expansion" --> S
        B -- "Generic Instantiation" --> S
        C -- "$if, $for, $exec" --> S
        D -- "Attribute Processing" --> S
        E -- "Contract Checks" --> S
        F -- "Optional/Fault Analysis" --> S
        G -- "Defer Statement Analysis" --> S
        H -- "Interface Resolution" --> S
        I -- "Bitstruct Layout" --> S
        J -- "Vector Type Handling" --> S

        S -- "Type System" --> TS[Type System]
        S -- "AST" --> AST[Abstract Syntax Tree]
        G_C -- "LLVM IR" --> LLVM[LLVM Backend]
    end

    subgraph "Compiler Components"
        TS -- "Type Checking" --> S
        AST -- "Code Representation" --> G_C
    end

    click A "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_decls.c#L8"
    click B "https://github.com/c3lang/c3c/blob/main/src/compiler/parse_global.c#L176"
    click C "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_stmts.c#L12"
    click D "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_decls.c#L37"
    click E "https://github.com/c3lang/c3c/blob/main/src/compiler/parse_global.c#L27"
    click F "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_expr.c#L74"
    click G "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_stmts.c#L17"
    click H "https://github.com/c3lang/c3c/blob/main/src/compiler/parse_global.c#L14"
    click I "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_decls.c#L26"
    click J "https://github.com/c3lang/c3c/blob/main/src/compiler/llvm_codegen_expr.c#L34"
```
Sources:
- [src/compiler/sema_decls.c:8-8]()
- [src/compiler/parse_global.c:176-192]()
- [src/compiler/sema_stmts.c:12-12]()
- [src/compiler/sema_decls.c:37-37]()
- [src/compiler/parse_global.c:27-27]()
- [src/compiler/sema_expr.c:74-74]()
- [src/compiler/sema_stmts.c:17-17]()
- [src/compiler/parse_global.c:14-14]()
- [src/compiler/sema_decls.c:26-26]()
- [src/compiler/llvm_codegen_expr.c:34-34]()

## Compile-Time Evaluation Flow

This diagram details the flow of compile-time evaluation within the semantic analysis phase.

```mermaid
graph TD
    A[Source Code] --> B{Is it a Compile-Time Construct?}
    B -- Yes --> C{Construct Type?}
    C -- "$if" --> D[sema_analyse_ct_if_stmt]
    C -- "$for" --> E[sema_analyse_ct_for_stmt / sema_analyse_ct_foreach_stmt]
    C -- "$exec" --> F[parse_exec]
    C -- "Compile-Time Expression" --> G[sema_expr_resolve_ct_eval]

    D --> H[Evaluate Condition]
    E --> I[Generate Code based on Loop]
    F --> J[Execute C3 Code at Compile-Time]
    G --> K[Evaluate Expression to Constant]

    H --> L{Condition True?}
    L -- Yes --> M[Include Code Block]
    L -- No --> N[Discard Code Block]

    M --> O[Continue Semantic Analysis]
    I --> O
    J --> O
    K --> O
    N --> O

    O --> P[AST Transformation / Code Generation]

    click D "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_stmts.c#L14"
    click E "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_stmts.c#L12"
    click F "https://github.com/c3lang/c3c/blob/main/src/compiler/parse_global.c#L22"
    click G "https://github.com/c3lang/c3c/blob/main/src/compiler/sema_expr.c#L59"
```
Sources:
- [src/compiler/sema_stmts.c:14-14]()
- [src/compiler/sema_stmts.c:12-12]()
- [src/compiler/sema_stmts.c:13-13]()
- [src/compiler/parse_global.c:22-22]()
- [src/compiler/sema_expr.c:59-59]()

---

# Page: Glossary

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