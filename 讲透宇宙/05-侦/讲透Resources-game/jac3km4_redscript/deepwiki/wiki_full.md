# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.rustfmt.toml](.rustfmt.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the REDscript compiler toolchain, a sophisticated development environment for creating statically-typed scripts targeting the REDengine used in Cyberpunk 2077. REDscript is an object-oriented programming language that compiles to REDengine bytecode, enabling mod developers to create complex game modifications with robust type safety and modern language features.

The REDscript project encompasses a complete toolchain including compilation, decompilation, code formatting, and developer tooling. For specific details about the compilation process, see [Compiler Pipeline](#2.1). For information about CLI usage, see [REDscript CLI](#3.1) and [SCC CLI](#3.2). Language-specific processing components are covered in [Language Processing](#5).

## System Architecture

The REDscript toolchain is organized as a multi-crate Rust workspace that provides both modern developer tooling and compatibility with CD Projekt's original workflow. The architecture separates concerns between language processing, compilation stages, and user interfaces.

### High-Level Component Organization

```mermaid
graph TB
    subgraph "User Interfaces"
        redscript_cli["redscript-cli<br/>Main CLI Tool"]
        scc_cli["scc-cli<br/>CD Projekt Compatible"]
        scc_capi["scc-capi<br/>C API Interface"]
    end
    
    subgraph "Core Compilation Pipeline"
        compiler_api["redscript-compiler-api<br/>Unified Interface"]
        compiler_frontend["redscript-compiler-frontend<br/>Analysis & IR Generation"]
        compiler_backend["redscript-compiler-backend<br/>Bytecode Generation"]
    end
    
    subgraph "Language Processing"
        redscript_parser["redscript-parser<br/>Syntax Analysis"]
        redscript_ast["redscript-ast<br/>Tree Representation"]
        redscript_formatter["redscript-formatter<br/>Code Styling"]
        redscript_decompiler["redscript-decompiler<br/>Bytecode Recovery"]
    end
    
    subgraph "Infrastructure"
        redscript_io["redscript-io<br/>Binary File Handling"]
        redscript_dotfile["redscript-dotfile<br/>Configuration"]
        scc_shared["scc-shared<br/>Common SCC Logic"]
    end
    
    redscript_cli --> compiler_api
    redscript_cli --> redscript_decompiler
    redscript_cli --> redscript_formatter
    redscript_cli --> redscript_dotfile
    
    scc_cli --> scc_shared
    scc_capi --> scc_shared
    scc_shared --> compiler_api
    
    compiler_api --> compiler_frontend
    compiler_api --> compiler_backend
    compiler_api --> redscript_io
    
    compiler_frontend --> redscript_parser
    compiler_frontend --> redscript_ast
    compiler_backend --> redscript_io
    
    redscript_parser --> redscript_ast
    redscript_formatter --> redscript_ast
    redscript_decompiler --> redscript_ast
    redscript_decompiler --> redscript_io
```

**Sources:** [Cargo.toml:1-125](), [README.md:21-37]()

### Compilation Data Flow

The compilation process transforms REDscript source code through multiple intermediate representations before generating final bytecode compatible with the REDengine runtime.

```mermaid
flowchart TD
    source["REDscript Source Files<br/>.reds"] --> lexer["chumsky::Parser<br/>Lexical Analysis"]
    lexer --> parser["redscript_parser::parse<br/>Syntax Tree Construction"]
    parser --> ast["redscript_ast::Module<br/>Abstract Syntax Tree"]
    
    subgraph "compiler_frontend"
        name_res["NameResolver<br/>Symbol Table Building"]
        type_infer["TypeInference<br/>Constraint Solving"]
        lowering["Lowering<br/>AST to IR Translation"]
        
        ast --> name_res
        name_res --> type_infer
        type_infer --> lowering
    end
    
    subgraph "compiler_backend"
        mono["Monomorphization<br/>Generic Specialization"]
        assembly["CodeAssembly<br/>Bytecode Generation"]
        
        lowering --> mono
        mono --> assembly
    end
    
    assembly --> bundle["ScriptBundle<br/>Final .redscripts Output"]
    
    subgraph "Reverse Flow"
        bundle -.-> decompiler["redscript_decompiler::decompile"]
        decompiler -.-> recovered_ast["Recovered AST"]
        recovered_ast -.-> formatter["redscript_formatter::format"]
        formatter -.-> formatted["Formatted Source"]
    end
    
    subgraph "Error Reporting"
        diagnostics["DiagnosticReporter<br/>User-Friendly Messages"]
        name_res --> diagnostics
        type_infer --> diagnostics
        parser --> diagnostics
    end
```

**Sources:** [README.md:25-36](), [Cargo.toml:24-34]()

## Core Components

The REDscript toolchain is built around several key architectural components that handle different aspects of the compilation and tooling pipeline.

### Language Foundation

The `redscript-ast` crate defines the core language representation using a visitor-pattern architecture. The AST supports REDscript's object-oriented features including classes, interfaces, enums, and generic types. The `redscript-parser` crate implements a recursive descent parser using the `chumsky` parsing library, providing robust error recovery and detailed diagnostic information.

### Compilation Engine

The `redscript-compiler-frontend` performs semantic analysis including name resolution, type inference with constraint solving for polymorphic types, and lowering to an intermediate representation. The `redscript-compiler-backend` handles monomorphization of generic functions and types, followed by assembly to REDengine bytecode format.

### Developer Tooling

The `redscript-cli` provides the primary user interface with commands for compilation (`compile`), decompilation (`decompile`), code formatting (`format`), and linting (`lint`). The `redscript-formatter` implements configurable code styling with support for the `.redscript` configuration file format handled by `redscript-dotfile`.

### Compatibility Layer

The SCC (Script Compiler Collection) components provide drop-in compatibility with CD Projekt's original tooling. The `scc-cli` matches the original command-line interface while `scc-capi` exposes a C API for integration with external build systems and IDEs.

**Sources:** [README.md:24-36](), [Cargo.toml:3-17]()

## Development Workflow

REDscript supports both modern development workflows and legacy compatibility requirements. Developers can use the `redscript-cli` for an integrated experience with features like automatic formatting, comprehensive error reporting, and bidirectional compilation/decompilation.

For projects requiring compatibility with existing CD Projekt toolchains, the `scc-cli` provides identical command-line interfaces while adding enhanced error reporting and build caching capabilities through the shared `scc-shared` infrastructure.

The `.redscript` configuration file system allows per-project customization of formatting rules, source root directories, and tool-specific settings, making the toolchain adaptable to different development environments and coding standards.

**Sources:** [README.md:8-18](), [Cargo.toml:36]()

## Key Technologies and Dependencies

The REDscript toolchain leverages several key Rust ecosystem libraries to provide robust language processing capabilities. The `chumsky` parser combinator library enables sophisticated error recovery and detailed syntax error reporting. Type checking utilizes `hashbrown` and `indexmap` for efficient symbol table management, while `slab` provides memory-efficient storage for compiler intermediate representations.

Binary file handling through `redscript-io` supports the native REDengine format using custom serialization with the `byte` crate for precise control over data layout. The `argh` library provides command-line argument parsing across all CLI interfaces, ensuring consistent user experience.

Development tooling includes `insta` for snapshot testing of compiler output, `fern` for structured logging, and `mimalloc` for optimized memory allocation during large compilation tasks.

**Sources:** [Cargo.toml:36-68](), [Cargo.lock:1-1534]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.rustfmt.toml](.rustfmt.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This document details the organization of the redscript repository, explaining the various crates that make up the system, their purposes, and how they interact. This page focuses specifically on the structural components rather than their implementation details. For information about the compilation pipeline and how these components interact during code processing, see [Compiler Pipeline](#2.1).

## Repository Organization

The redscript project follows a modular design using Rust's crate system. All project code is organized within the `crates` directory, which contains subdirectories for each logical component of the system.

```mermaid
graph TD
    subgraph "Project Root"
        C["crates/"]
    end
    
    subgraph "Syntax Components"
        S["syntax/"]
        S --> AST["ast/"]
        S --> PARSER["parser/"]
        S --> FORMATTER["formatter/"]
    end
    
    subgraph "Compiler Components"
        COMP["compiler/"]
        COMP --> FRONTEND["frontend/"]
        COMP --> BACKEND["backend/"]
        COMP --> API["api/"]
    end
    
    subgraph "SCC Components"
        SCC["scc/"]
        SCC --> SCC_SHARED["shared/"]
        SCC --> SCC_CAPI["capi/"]
        SCC --> SCC_CLI["cli/"]
    end
    
    C --> S
    C --> COMP
    C --> SCC
    C --> IO["io/"]
    C --> DECOMPILER["decompiler/"]
    C --> CLI["cli/"]
    C --> DOTFILE["dotfile/"]
```

Sources: [Cargo.toml:3-17](), [README.md:20-37]()

## Core Components

The redscript system consists of several key components, each implemented as separate Rust crates. These components can be grouped into logical layers based on their roles in the system.

### Crate Overview

The following table summarizes the purpose of each crate in the system:

| Crate | Purpose |
|-------|---------|
| `syntax/ast` | Defines Abstract Syntax Tree data structures representing REDscript code |
| `syntax/parser` | Parses REDscript source code into AST structures |
| `syntax/formatter` | Formats REDscript source code according to configuration |
| `compiler/frontend` | Performs name resolution, type checking, and lowers AST to IR |
| `compiler/backend` | Generates bytecode from IR and handles monomorphization |
| `compiler/api` | Provides a high-level interface for compiler operations |
| `io` | Reads and writes binary files in the native REDengine format |
| `decompiler` | Converts compiled bytecode back into REDscript source code |
| `cli` | Main command-line interface for all tools |
| `scc/cli` | Drop-in replacement for CD Projekt's original compiler |
| `scc/capi` | C API exposing functionality similar to `scc/cli` with added features |
| `scc/shared` | Common code shared between SCC components |
| `dotfile` | Parses configuration from `.redscript` files |

Sources: [README.md:20-37](), [Cargo.toml:3-17]()

## Component Relationships

The following diagram illustrates the dependencies between components, showing how data flows through the system:

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        CLI["cli"]
        SCC_CLI["scc/cli"]
        SCC_CAPI["scc/capi"]
    end
    
    subgraph "Compiler Layer"
        API["compiler/api"]
        FRONTEND["compiler/frontend"]
        BACKEND["compiler/backend"]
    end
    
    subgraph "Syntax Layer"
        AST["syntax/ast"]
        PARSER["syntax/parser"]
        FORMATTER["syntax/formatter"]
    end
    
    IO["io"]
    DECOMPILER["decompiler"]
    DOTFILE["dotfile"]
    SCC_SHARED["scc/shared"]
    
    CLI --> API
    CLI --> DECOMPILER
    CLI --> FORMATTER
    CLI --> DOTFILE
    
    SCC_CLI --> SCC_SHARED
    SCC_CAPI --> SCC_SHARED
    SCC_SHARED --> API
    
    API --> FRONTEND
    API --> BACKEND
    API --> IO
    API --> PARSER
    
    FRONTEND --> AST
    BACKEND --> FRONTEND
    BACKEND --> IO
    
    PARSER --> AST
    FORMATTER --> AST
    FORMATTER --> PARSER
    
    DECOMPILER --> IO
    DECOMPILER --> AST
    DECOMPILER --> FORMATTER
```

Sources: [Cargo.toml:24-34](), [README.md:38-39]()

## Detailed Component Structure

### Syntax Layer

The syntax layer forms the foundation of the system, providing structures and operations for working with REDscript source code.

```mermaid
classDiagram
    class AST {
        +Module
        +Stmt
        +Expr
        +Type
        +NodeId
    }
    
    class Parser {
        +parse(source: String) -> Module
        +parse_type(source: String) -> Type
        +parse_expr(source: String) -> Expr
    }
    
    class Formatter {
        +format(module: Module) -> String
        +FormatOptions
    }
    
    Parser --> AST : uses
    Formatter --> AST : uses
    Formatter --> Parser : uses
```

**AST (Abstract Syntax Tree):**
- Defines data structures representing REDscript code elements
- Provides foundational types used throughout the compiler
- Used by both the parser and the compiler frontend

**Parser:**
- Transforms REDscript source code text into AST structures
- Handles syntax validation during parsing
- Used by the compiler API to process source files

**Formatter:**
- Converts AST back to text with consistent formatting
- Used by the decompiler to produce readable code
- Available as a standalone tool through the CLI

Sources: [Cargo.toml:4-6](), [Cargo.toml:25-27](), [README.md:33-36]()

### Compiler Layer

The compiler layer performs the actual transformation from source code to bytecode, with distinct components handling different parts of the process.

```mermaid
classDiagram
    class Frontend {
        +NameResolver
        +TypeChecker
        +IRGenerator
        +LowerAst(module: Module) -> IR
    }
    
    class Backend {
        +Monomorphizer
        +Assembly
        +BytecodeGenerator
        +ProcessIR(ir: IR) -> Bytecode
    }
    
    class API {
        +CompileOptions
        +compile(input: String) -> Result
        +compile_files(paths: [Path]) -> Result
    }
    
    class IO {
        +read_bundle(path: Path) -> ScriptBundle
        +write_bundle(bundle: ScriptBundle, path: Path)
    }
    
    API --> Frontend : uses
    API --> Backend : uses
    API --> IO : uses
    Backend --> Frontend : uses IR from
    Backend --> IO : outputs bytecode through
```

**Frontend:**
- Performs semantic analysis (name resolution, type checking)
- Lowers AST to intermediate representation (IR)
- Handles scope resolution and type inference

**Backend:**
- Handles monomorphization of generic types and functions
- Performs optimizations on the IR
- Generates final bytecode instructions

**API:**
- Provides a unified interface to the compilation process
- Coordinates between frontend, backend, and I/O operations
- Used by both CLI and SCC components

**I/O:**
- Handles reading and writing of REDEngine script bundles
- Provides serialization/deserialization of bytecode
- Used by both compiler and decompiler

Sources: [Cargo.toml:8-10](), [Cargo.toml:28-30](), [README.md:25-29]()

### User Interface Layer

The UI layer provides different entry points for users to interact with the system.

```mermaid
classDiagram
    class CLI {
        +compile_command(args)
        +decompile_command(args)
        +format_command(args)
    }
    
    class SCC_CLI {
        +main()
        +compile(args)
    }
    
    class SCC_CAPI {
        +scc_compile()
        +scc_decompile()
        +scc_get_source_map()
    }
    
    class SCC_Shared {
        +Config
        +compile(config)
    }
    
    class Dotfile {
        +parse_config(path)
        +Config
    }
    
    CLI --> "compiler/api" : uses
    CLI --> "decompiler" : uses
    CLI --> "formatter" : uses
    CLI --> Dotfile : uses
    SCC_CLI --> SCC_Shared : uses
    SCC_CAPI --> SCC_Shared : uses
    SCC_Shared --> "compiler/api" : uses
```

**CLI:**
- Primary command-line interface for the project
- Exposes commands for compiling, decompiling, and formatting
- Handles argument parsing and program flow

**SCC Components:**
- Provide compatibility with CD Projekt's original compiler
- `scc/cli`: Command-line interface for SCC functionality
- `scc/capi`: C API for integration with other systems
- `scc/shared`: Common code shared between SCC components

**Dotfile:**
- Parses configuration from `.redscript` files
- Used by the CLI to customize behavior

Sources: [Cargo.toml:12-16](), [Cargo.toml:31-34](), [README.md:24](), [README.md:30-32]()

## Decompiler

The decompiler component performs the reverse operation of the compiler, translating compiled bytecode back into readable REDscript source code.

```mermaid
classDiagram
    class Decompiler {
        +decompile(bundle: ScriptBundle) -> [Module]
        +decompile_function(function) -> String
        +decompile_class(class) -> String
    }
    
    Decompiler --> "io" : reads bytecode using
    Decompiler --> "syntax/ast" : produces
    Decompiler --> "syntax/formatter" : formats output using
```

The decompiler processes compiled script bundles, recreating AST structures that represent the original code as closely as possible, then uses the formatter to generate readable source code.

Sources: [Cargo.toml:11](), [Cargo.toml:32](), [README.md:28]()

## Workspace Configuration

The project uses Cargo workspaces to manage the collection of related crates. The workspace configuration is defined in the root `Cargo.toml` file.

Key aspects of the workspace configuration include:

- Shared version information across all crates
- Common dependencies defined at the workspace level
- Consistent linting rules applied to all crates
- Optimized release profile settings

```mermaid
graph TD
    subgraph "Workspace Configuration"
        V["version = 1.0.0-preview.11"]
        D["dependencies"]
        L["lints"]
        P["profiles"]
    end
    
    subgraph "Crate Configurations"
        C1["crate 1 Cargo.toml"]
        C2["crate 2 Cargo.toml"]
        C3["crate 3 Cargo.toml"]
    end
    
    V --> C1
    V --> C2
    V --> C3
    
    D --> C1
    D --> C2
    D --> C3
    
    L --> C1
    L --> C2
    L --> C3
```

Sources: [Cargo.toml:1-123]()

## External Dependencies

The redscript system relies on several external libraries to provide key functionality:

- **chumsky**: Parser combinator library used for the REDscript parser
- **hashbrown**: Alternative hash map implementation for improved performance
- **indexmap**: Hash map that preserves insertion order
- **thiserror**: Error handling library
- **log** and **fern**: Logging infrastructure
- **vmap**: Memory-mapped file handling
- **serde** and **toml**: Configuration file parsing
- **mimalloc**: Memory allocator for improved performance

These dependencies are declared in the workspace `Cargo.toml` file and shared across relevant crates.

Sources: [Cargo.toml:36-79]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)

</details>



This guide provides step-by-step instructions for installing redscript and using its CLI tools to compile, decompile, and format REDscript code for Cyberpunk 2077 mods. For more detailed information about the language itself, see the [Overview](#1) page.

## Installation

### Binary Installation

To integrate redscript with Cyberpunk 2077 for automatic script compilation on game startup:

1. Download the latest `redscript-mod-{version}.zip` archive from the [latest release](https://github.com/jac3km4/redscript/releases/latest)
2. Extract the contents into your main `Cyberpunk 2077` directory
3. Start the game to verify installation
4. Check the log file at `Cyberpunk 2077/r6/logs/redscript_rCURRENT.log` to confirm successful setup

**Installation Overview**
```mermaid
flowchart TD
    A["Download redscript-mod-{version}.zip"] --> B["Extract to Cyberpunk 2077 directory"]
    B --> C["Start Cyberpunk 2077"]
    C --> D["Check logs in r6/logs/redscript_rCURRENT.log"]
    
    subgraph "Cyberpunk 2077 Directory"
        E["r6/scripts/*.reds files"] --> F["redscript compiler"]
        F --> G["r6/cache/final.redscripts"]
        H["Game Engine"] --> G
    end
```

Sources: [README.md:8-14]()

### Building from Source

To build redscript from source code:

1. Install Rust toolchain (stable channel)
2. Clone the repository: `git clone https://github.com/jac3km4/redscript.git`
3. Build the project: `cargo build --release`
4. Run tests: `cargo test --all-features`
5. The compiled binaries will be in `target/release/`

**Development Workflow**
```mermaid
flowchart LR
    A["git clone"] --> B["cargo build --release"]
    B --> C["cargo test --all-features"]
    C --> D["cargo clippy --all-features"]
    D --> E["cargo +nightly fmt"]
    
    subgraph "CI Pipeline"
        F["check-format"] --> G["lint"]
        G --> H["test"]
        H --> I["package"]
    end
    
    E -.-> F
```

The build process is validated through continuous integration that performs formatting checks, linting with clippy, comprehensive testing, and packaging for Windows and macOS platforms.

Sources: [.github/workflows/ci.yml:8-33](), [.github/workflows/release.yml:9-26]()

## Setting Up Editor Support

REDscript provides language server and debugger support for various editors:

- Visual Studio Code
- Neovim
- IntelliJ IDEA
- Zed
- Helix

Setup instructions for these editors are available in the [REDscript IDE repository](https://github.com/jac3km4/redscript-ide).

Sources: [README.md:16-18]()

## Using the CLI Tools

REDscript provides two main CLI interfaces: the modern `redscript-cli` for general development, and the `scc-cli` for compatibility with CD Projekt's original tooling.

**CLI Tool Overview**
```mermaid
flowchart TD
    subgraph "Modern Interface"
        CLI["redscript-cli"] --> Compile["compile
        -s: source paths
        -b: bundle path
        -o: output path
        -W: enable warnings"]
        
        CLI --> Decompile["decompile
        -b: bundle path
        -o: output path
        -v: verbose"]
        
        CLI --> Lint["lint
        -s: source paths
        -b: bundle path
        -W: enable warnings"]
        
        CLI --> Format["format
        -s: source path
        --save: modify files
        -c: check formatting"]
    end
    
    subgraph "CD Projekt Compatible"
        SCC["scc-cli"] --> SCC_Compile["-compile: scripts directory
        -threads: thread count
        -optimize: enable optimization
        -Wnone: disable warnings"]
        
        SCC --> SCC_Cache["cache_file: output bundle path
        -compilePathsFile: script paths file
        -no-testonly: exclude test functions"]
    end
    
    subgraph "C API Integration"
        CAPI["scc C API"] --> SCC_Settings["scc_settings_new()
        scc_settings_add_script_path()
        scc_compile()"]
    end
```

Sources: [README.md:24-31](), [crates/scc/cli/src/arguments.rs:8-20](), [crates/scc/cli/src/capi.rs:17-38]()

### Compiling Scripts

**Using redscript-cli (Modern Interface)**

To compile REDscript source files into a bytecode bundle:

```bash
redscript-cli compile -s path/to/source -b path/to/input.redscripts -o path/to/output.redscripts
```

Options:
- `-s`: Path to source file or directory (can be specified multiple times)
- `-b`: Path to existing .redscripts file for incremental compilation
- `-o`: Path for the output .redscripts file
- `-W`: Enable specific warnings (e.g., `-W unused_locals`)

**Using scc-cli (CD Projekt Compatible)**

To compile using the SCC interface:

```bash
scc-cli -compile path/to/scripts path/to/output.redscripts -threads 4 -optimize
```

Options:
- `-compile`: Source scripts directory and output bundle path
- `-threads`: Number of compilation threads
- `-optimize`: Enable compiler optimizations
- `-Wnone`: Disable warnings
- `-no-testonly`: Exclude test-only functions
- `-compilePathsFile`: File containing additional script paths

Sources: [crates/scc/cli/src/arguments.rs:48-58](), [crates/scc/cli/src/arguments.rs:75-86]()

### Decompiling Scripts

To decompile a compiled .redscripts file back to source code:

```bash
redscript-cli decompile -b path/to/final.redscripts -o path/to/output.reds
```

Options:
- `-b`: Path to input .redscripts file
- `-o`: Path for the output file
- `-v`: Include implicit operations (conversions, etc.) in the output
- Various formatting options for customizing the output

Sources: [crates/cli/src/main.rs:40-73](), [crates/cli/src/main.rs:234-274]()

### Linting Scripts

To check REDscript source files for errors without producing an output file:

```bash
redscript-cli lint -s path/to/source -b path/to/input.redscripts
```

Options:
- `-s`: Path to source file or directory (can be specified multiple times)
- `-b`: Path to existing .redscripts file for context
- `-W`: Enable specific warnings (e.g., `-W unused_locals`)

Sources: [crates/cli/src/main.rs:93-106](), [crates/cli/src/main.rs:213-232]()

### Formatting Scripts

To format REDscript source files according to style guidelines:

```bash
redscript-cli format -s path/to/source [--save] [-c]
```

Options:
- `-s`: Path to source file or directory
- `--save`: Modify the source files in place
- `-c`: Check formatting without modifying files (returns error code if not properly formatted)
- Various formatting options for customizing the output style

Sources: [crates/cli/src/main.rs:108-142](), [crates/cli/src/main.rs:276-346]()

## Project Structure for Mods

When creating mods for Cyberpunk 2077 using redscript, organize your files as follows:

```mermaid
flowchart TD
    A["Cyberpunk 2077/"] --> B["r6/"]
    B --> C["scripts/"]
    C --> D["your_mod_name/"]
    D --> E["your_mod_scripts.reds"]
    
    B --> F["cache/"]
    F --> G["final.redscripts"]
    
    H["redscript-cli compile"] --> E
    H --> G
    
    I["Game Engine"] --> G
```

The typical workflow:

1. Create your script files in the `r6/scripts/your_mod_name/` directory
2. When the game starts, redscript automatically compiles all .reds files in the scripts directory
3. The compiled scripts are saved to `r6/cache/final.redscripts`
4. The game loads the compiled scripts from the cache

Sources: [README.md:10-14](), [crates/scc/shared/src/lib.rs:41-102]()

## Compilation Process

The Smart Compilation Cache (SCC) system enables efficient incremental compilation. The system integrates with both the game engine and external tools through multiple interfaces.

**SCC System Architecture**
```mermaid
sequenceDiagram
    participant Game as "Cyberpunk 2077"
    participant SCC as "SCC System"
    participant CompilerAPI as "compiler-api"
    participant Frontend as "compiler-frontend"
    participant Backend as "compiler-backend"
    participant Bundle as "ScriptBundle"
    
    Game->>SCC: Start game
    SCC->>SCC: "Arguments::from_env_args()"
    SCC->>CompilerAPI: Initialize compilation
    CompilerAPI->>Frontend: Parse and analyze sources
    Frontend-->>CompilerAPI: Return IR
    CompilerAPI->>Backend: Generate bytecode
    Backend-->>CompilerAPI: Return assembly
    alt Compilation successful
        CompilerAPI->>Bundle: "Save to cache_file"
        Bundle-->>Game: Load compiled scripts
    else Compilation failed
        CompilerAPI->>Game: "Show error popup (if enabled)"
    end
```

**C API Integration**
```mermaid
flowchart TD
    ExtTool["External Tool"] --> CAPI["scc C API"]
    CAPI --> SccSettings["scc_settings_new()"]
    SccSettings --> AddPaths["scc_settings_add_script_path()"]
    AddPaths --> SetCache["scc_settings_set_custom_cache_file()"]
    SetCache --> Compile["scc_compile()"]
    Compile --> Result["scc_get_success() / scc_copy_error()"]
    Result --> SourceRefs["scc_output_get_source_ref()"]
```

Sources: [crates/scc/cli/src/arguments.rs:23-89](), [crates/scc/cli/src/capi.rs:6-40]()

## Troubleshooting

If you encounter issues with redscript, check the following:

| Issue | Solution |
|-------|----------|
| Compilation fails | Check the log file at `Cyberpunk 2077/r6/logs/redscript_rCURRENT.log` for specific errors |
| Game crashes after installing redscript | Verify your game files through Steam/GOG and remove the contents of `r6/cache/` directory |
| Stale backup files | If you see errors about timestamp mismatches, you may need to remove files in `r6/cache/` directory |
| Permission denied errors | Ensure the `r6/cache/final.redscripts` file is not read-only |

Sources: [crates/scc/shared/src/lib.rs:75-88](), [crates/scc/shared/src/lib.rs:166-173]()

## Next Steps

Now that you have redscript installed and understand the basic commands, you can:

1. Learn more about the REDscript language syntax by decompiling existing game scripts
2. Set up your editor with REDscript IDE support for syntax highlighting and auto-completion
3. Create your first mod with simple script modifications
4. Explore the [Architecture](#2) section to understand how redscript works internally

For detailed information about specific components, check out the [Components](#3) section which covers the compiler, decompiler, and formatter in depth.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



This page provides a high-level overview of the REDscript system architecture, illustrating how components interact and how data flows through the system. For detailed information about specific compilation phases, see [Compiler Pipeline](#2.1), and for type system details, see [Type System](#2.2).

## System Overview

The REDscript project is organized as a collection of modular Rust crates, each with a specific responsibility in the compilation toolchain. The architecture follows a layered design with clear separation between user interfaces, core processing components, and infrastructure.

**Overall System Architecture**

```mermaid
graph TB
    subgraph "User Interfaces"
        redscript_cli["redscript-cli<br/>Main CLI Tool"]
        scc_cli["scc-cli<br/>Alternative CLI"]
        scc_capi["scc C API<br/>External Integration"]
    end
    
    subgraph "Core Compiler Toolchain"
        compiler_api["compiler-api<br/>Unified Interface"]
        compiler_frontend["compiler-frontend<br/>Parsing & Analysis"]
        compiler_backend["compiler-backend<br/>Code Generation"]
    end
    
    subgraph "Language Processing"
        syntax_parser["syntax-parser<br/>Lexing & Parsing"]
        syntax_ast["syntax-ast<br/>Abstract Syntax Tree"]
        syntax_formatter["syntax-formatter<br/>Code Formatting"]
        decompiler["decompiler<br/>Bytecode → Source"]
    end
    
    subgraph "Infrastructure & Tools"
        io["io<br/>Binary File Handling"]
        dotfile["dotfile<br/>Configuration"]
        boot_reds["boot.reds<br/>Runtime Intrinsics"]
    end
    
    redscript_cli --> compiler_api
    redscript_cli --> decompiler
    redscript_cli --> syntax_formatter
    redscript_cli --> dotfile
    
    scc_cli --> scc_shared["scc-shared"]
    scc_capi --> scc_shared
    scc_shared --> compiler_api
    
    compiler_api --> compiler_frontend
    compiler_api --> compiler_backend
    compiler_api --> io
    
    compiler_frontend --> syntax_parser
    compiler_frontend --> syntax_ast
    compiler_backend --> io
    
    syntax_parser --> syntax_ast
    syntax_formatter --> syntax_ast
    decompiler --> syntax_ast
    decompiler --> io
    
    compiler_frontend -.->|"uses definitions"| boot_reds
```

Sources: [README.md:20-37](), [crates/cli/src/main.rs:23-37](), [crates/compiler/api/src/lib.rs:1-21](), [crates/scc/shared/src/lib.rs:1-48]()

The system is divided into several key architectural layers:

- **User Interfaces** - Entry points including `redscript-cli` for modern tooling and `scc-cli`/`scc-capi` for CD Projekt compatibility
- **Core Compiler Toolchain** - The `compiler-api` coordinates `compiler-frontend` (analysis) and `compiler-backend` (code generation)
- **Language Processing** - Syntax parsing, AST manipulation, formatting, and decompilation capabilities
- **Infrastructure & Tools** - Binary I/O, configuration management, and runtime intrinsics

## CLI Tool Ecosystem

The REDscript toolchain provides multiple user interfaces to accommodate different workflows and integration requirements.

**CLI Tool Architecture**

```mermaid
graph TD
    User["Developer"] --> CLIChoice{"Choose Tool"}
    
    CLIChoice -->|"Modern Interface"| MainCLI["redscript-cli"]
    CLIChoice -->|"CD Projekt Compatible"| SccCLI["scc-cli"]
    CLIChoice -->|"External Integration"| CApi["scc C API"]
    
    subgraph "Main CLI Features"
        MainCLI --> Compile["compile()"]
        MainCLI --> Decompile["decompile()"]
        MainCLI --> Lint["lint()"]
        MainCLI --> Format["format()"]
    end
    
    subgraph "SCC Ecosystem"
        SccCLI --> SccShared["scc-shared Library"]
        CApi --> SccShared
        SccShared --> compile_inner["compile_inner()"]
        SccShared --> CompilerIntegration["Compiler API Integration"]
    end
    
    subgraph "Configuration"
        DotfileConfig["Dotfile::load_or_default()"]
        DotfileConfig --> FormatSettings["Format Settings"]
        DotfileConfig --> SourceRoots["Source Root Paths"]
    end
    
    MainCLI --> DotfileConfig
    Compile --> CompilerAPI["Compilation::builder()"]
    Decompile --> DecompilerAPI["decompile_all()"]
    Format --> FormatterAPI["format_document()"]
    
    compile_inner --> CompilerAPI
```

Sources: [crates/cli/src/main.rs:23-398](), [crates/scc/shared/src/lib.rs:31-120]()

## Compilation Process Overview

The central process transforms REDscript source code into bytecode through a sophisticated two-phase compilation pipeline. Detailed information about the compilation stages is available in [Compiler Pipeline](#2.1).

**High-Level Compilation Flow**

```mermaid
flowchart TD
    Source["REDscript Source Code"] --> SourceMap["SourceMap::from_paths_recursively()"]
    SourceMap --> Frontend["Frontend Processing"]
    
    subgraph Frontend ["Compiler Frontend"]
        NameRes["Name Resolution"]
        TypeInfer["Type Inference"]
        Lower["AST → IR Lowering"]
        NameRes --> TypeInfer
        TypeInfer --> Lower
    end
    
    Lower --> Backend["Backend Processing"]
    
    subgraph Backend ["Compiler Backend"]
        Mono["Monomorphization"]
        Assemble["Bytecode Assembly"]
        Mono --> Assemble
    end
    
    Assemble --> Bundle["ScriptBundle Output"]
```

Sources: [crates/compiler/api/src/lib.rs:24-92](), [crates/compiler/frontend/src/lib.rs:38-48]()

The compilation process uses the `Compilation<'ctx>` API which coordinates:

1. **Analysis Phase** (`Compilation::new()`):
   - Loads existing script bundle via `ScriptBundle::from_bytes()`
   - Performs `infer_from_sources()` for name resolution and type inference
   - Runs diagnostic passes via `unit.run_diagnostics()`

2. **Code Generation Phase** (`flush()`):
   - Performs monomorphization for generic type specialization
   - Assembles final bytecode via `monomorph.monomorphize()`
   - Writes output via `bundle.into_writeable().save()`

## Core Data Structures

The architecture is built around several key abstractions that coordinate the compilation process and manage system state.

**Compilation Coordination Types**

```mermaid
classDiagram
    class Compilation {
        +sources: &SourceMap
        +symbols: Symbols
        +mappings: PoolMappings
        +unit: LoweredCompilationUnit
        +bundle: ScriptBundle
        +diagnostics: Diagnostics
        +fatal_diagnostic_level: DiagnosticLevel
        +new() Compilation
        +flush() Result~Symbols, Diagnostics~
        +symbols() &Symbols
        +unit() &LoweredCompilationUnit
        +bundle() &ScriptBundle
        +diagnostics() &Diagnostics
    }
    
    class SourceMap {
        +from_paths_recursively() SourceMap
        +populate_boot_lib()
        +files() Iterator
        +display_at() String
    }
    
    class Symbols {
        +types: TypeDef
        +free_funcs: FreeFunctionMap
        +aggregates: AggregateMap
        +get_type() Option~TypeDef~
        +add_type() TypeId
    }
    
    class ScriptBundle {
        +from_bytes() ScriptBundle
        +into_writeable() WriteableBundle
        +save() Result
        +definitions() Iterator
    }
    
    class Diagnostics {
        +has_fatal_errors() bool
        +dump() Result
        +push() void
    }
    
    Compilation --> SourceMap
    Compilation --> Symbols
    Compilation --> ScriptBundle
    Compilation --> Diagnostics
```

Sources: [crates/compiler/api/src/lib.rs:24-109](), [crates/compiler/frontend/src/lib.rs:19-25]()

**Key System Abstractions:**

| Type | Responsibility | Key Methods |
|------|---------------|------------|
| `Compilation<'ctx>` | Coordinates compilation process and manages state | `new()`, `flush()` |
| `SourceMap` | Manages source file collection and boot library | `from_paths_recursively()`, `populate_boot_lib()` |
| `Symbols<'ctx>` | Repository of type definitions and symbol information | Type and function lookups |
| `ScriptBundle<'ctx>` | Binary package representation with serialization | `from_bytes()`, `save()` |
| `Diagnostics<'ctx>` | Error and warning collection with filtering | `has_fatal_errors()`, `dump()` |

## Language Processing Pipeline

The system processes REDscript source code through a multi-stage pipeline that transforms high-level syntax into executable bytecode. Detailed coverage of these stages is provided in [Compiler Pipeline](#2.1).

**Language Processing Components**

```mermaid
graph TB
    subgraph "Syntax Processing"
        SourceCode["Source Code"] --> Lexer["syntax-parser<br/>Lexing"]
        Lexer --> Tokens["Token Stream"]
        Tokens --> Parser["syntax-parser<br/>Parsing"]
        Parser --> AST["syntax-ast<br/>Abstract Syntax Tree"]
    end
    
    subgraph "AST Manipulation"
        AST --> Visitor["Visitor Pattern"]
        AST --> Formatter["syntax-formatter"]
        AST --> Frontend["compiler-frontend"]
        Visitor --> Analysis["Static Analysis"]
        Formatter --> FormattedCode["Formatted Output"]
    end
    
    subgraph "Intermediate Representation"
        Frontend --> NameRes["Name Resolution"]
        NameRes --> TypeInfer["Type Inference"]
        TypeInfer --> Lower["IR Generation"]
        Lower --> IR["ir::Expr, ir::Stmt, ir::Block"]
    end
    
    subgraph "Code Generation"
        IR --> Mono["Monomorphization"]
        Mono --> Assemble["Bytecode Assembly"]
        Assemble --> Instructions["REDengine Bytecode"]
    end
```

Sources: [crates/compiler/frontend/src/lib.rs:50-67](), [crates/compiler/frontend/src/visitor.rs:5-219]()

## Error Handling and Diagnostics

The diagnostic system provides comprehensive error reporting and static analysis capabilities.

**Diagnostic System Architecture**

```mermaid
flowchart LR
    DiagnosticPass["DiagnosticPass trait"] --> Reporter["CompileErrorReporter"]
    Reporter --> DiagnosticsCollection["Diagnostics<'ctx>"]
    
    subgraph "Built-in Passes"
        UnusedLocals["UnusedLocals"]
    end
    
    subgraph "Diagnostic Levels"
        Pedantic["DiagnosticLevel::Pedantic"]
        Warning["DiagnosticLevel::Warning"] 
        Error["DiagnosticLevel::Error"]
    end
    
    UnusedLocals -.-> DiagnosticPass
    DiagnosticsCollection --> DiagnosticFilter["DiagnosticFilter"]
    DiagnosticFilter --> Output["Filtered Output"]
```

Sources: [crates/compiler/frontend/src/diagnostic/pass.rs:7-9](), [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs:8-20](), [crates/compiler/api/src/lib.rs:112-199]()

**Key Diagnostic Components:**

- **`DiagnosticPass`** - Trait for implementing static analysis passes
- **`CompileErrorReporter<'ctx>`** - Collects diagnostics from various stages
- **`Diagnostics<'ctx>`** - Manages sorted error/warning collections
- **`DiagnosticFilter`** - Enables filtering by severity level or custom predicates

## Extensibility

The architecture provides several extension points for adding new functionality:

| Extension Point | Interface | Example Implementation |
|-----------------|-----------|----------------------|
| Static Analysis | `DiagnosticPass` | `UnusedLocals` |
| IR Traversal | `Visitor<'ctx>` | `UnusedLocalVisitor` |
| CLI Commands | `Command` enum | `Compile`, `Lint`, `Format` |
| Configuration | `Dotfile` | Format settings, source roots |

Sources: [crates/compiler/frontend/src/diagnostic/pass.rs:7-9](), [crates/compiler/frontend/src/visitor.rs:5-219](), [crates/cli/src/main.rs:30-37]()

## Integration with Cyberpunk 2077

The redscript system integrates with Cyberpunk 2077 through compatibility layers that mimic CD Projekt Red's original compiler:

```mermaid
flowchart TD
    subgraph "Cyberpunk 2077"
        Game["Game Engine"]
    end
    
    subgraph "Redscript System"
        SCC_CLI["SCC CLI"]
        SCC_CAPI["SCC C API"]
        SCC_Shared["SCC Shared"]
        Compiler["Compiler"]
    end
    
    Game -- "invokes" --> SCC_CLI
    Game -- "loads" --> SCC_CAPI
    SCC_CLI -- "uses" --> SCC_Shared
    SCC_CAPI -- "uses" --> SCC_Shared
    SCC_Shared -- "compiles with" --> Compiler
```

Sources: [Cargo.toml:13-15](), [README.md:8-15]()

The compatibility is achieved through:

- **SCC (Smart Compilation Cache)** - A drop-in replacement for CD Projekt's compiler
- **C API** - Enables integration with the game engine through a C-compatible interface
- **Shared Library** - Common components used by both the CLI and C API

This architecture allows redscript to seamlessly integrate with the game while providing modern development tools and capabilities beyond the original compiler.

---

# Page: Compiler Pipeline

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/src/assemble.rs](crates/compiler/backend/src/assemble.rs)
- [crates/compiler/backend/src/monomorph.rs](crates/compiler/backend/src/monomorph.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/ir.rs](crates/compiler/frontend/src/ir.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/compiler/frontend/src/types.rs](crates/compiler/frontend/src/types.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/decompiler/src/control_flow.rs](crates/decompiler/src/control_flow.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



The REDscript compiler pipeline transforms source code into bytecode executable by the Cyberpunk 2077 REDengine. The pipeline consists of distinct frontend and backend stages, with intermediate representations facilitating optimization and code generation.

## Pipeline Overview

**High-Level Compilation Flow**
```mermaid
flowchart TD
    SourceMap["SourceMap"] --> parse_files["parse_files()"]
    parse_files --> SourceModule["SourceModule[]"]
    SourceModule --> NameResolution["NameResolution::new()"]
    NameResolution --> populate_globals["populate_globals()"]
    populate_globals --> progress["progress()"]
    progress --> TypeInference["TypeInference"]
    TypeInference --> finish["finish()"]
    finish --> LoweredCompilationUnit["LoweredCompilationUnit"]
    LoweredCompilationUnit --> Monomorphizer["Monomorphizer::monomorphize()"]
    Monomorphizer --> process_backlog["process_backlog()"]
    process_backlog --> Assembler["Assembler::assemble_block()"]
    Assembler --> ScriptBundle["ScriptBundle"]
```

The compilation process is orchestrated through the `Compilation` API, which coordinates frontend analysis and backend code generation.

Sources: 
- [crates/compiler/frontend/src/lib.rs:38-81]()
- [crates/compiler/api/src/lib.rs:24-109]()

## Frontend: Parsing and Analysis

### Parsing Phase

**AST Construction Process**
```mermaid
flowchart TD
    SourceMap["SourceMap::files()"] --> parse_files["parse_files()"]
    parse_files --> parser_parse_modules["parser::parse_modules()"]
    parser_parse_modules --> SourceModule["SourceModule<'ctx>"]
    SourceModule --> ast_Item["ast::Item"]
    ast_Item --> ast_Class["ast::Class"]
    ast_Item --> ast_Function["ast::Function"] 
    ast_Item --> ast_Enum["ast::Enum"]
    ast_Item --> ast_Let["ast::Let"]
    parse_files --> CompileErrorReporter["CompileErrorReporter::report_many()"]
```

The parsing stage uses the `redscript_parser` crate to transform source text into structured AST nodes. Key functions:

- `parse_files()` - Processes multiple source files from a `SourceMap`
- `parse_file()` - Handles individual file parsing with error collection
- `parser::parse_modules()` - Core parsing logic producing `SourceModule` collections

Sources:
- [crates/compiler/frontend/src/lib.rs:50-67]()
- [crates/cli/src/main.rs:399-413]()

### Name Resolution Phase

**Symbol Table Construction**
```mermaid
flowchart TD
    SourceModule["SourceModule[]"] --> NameResolution_new["NameResolution::new()"]
    NameResolution_new --> add_module["add_module()"]
    add_module --> process_aggregate["process_aggregate()"]
    add_module --> process_enum["process_enum()"]
    add_module --> process_free_function["process_free_function()"]
    process_aggregate --> Symbols_add_type["Symbols::add_type()"]
    process_free_function --> FunctionAnnotation["FunctionAnnotation"]
    FunctionAnnotation --> WRAP_METHOD_ANNOTATION["@wrapMethod"]
    FunctionAnnotation --> REPLACE_METHOD_ANNOTATION["@replaceMethod"]  
    FunctionAnnotation --> ADD_METHOD_ANNOTATION["@addMethod"]
    progress["progress()"] --> TypeInference["TypeInference::new()"]
    Symbols_add_type --> TypeDef["TypeDef"]
    TypeDef --> TypeSchema["TypeSchema::Aggregate | Enum"]
```

The `NameResolution` stage processes modules through several key operations:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Type Registration | `process_aggregate()` | Registers classes/structs in symbol table |
| Function Processing | `process_free_function()` | Handles function signatures and annotations |
| Enum Processing | `process_enum()` | Creates enum type definitions |
| Import Resolution | `module_map.visit_import()` | Resolves imported symbols |

Annotation processing handles special compiler directives:
- `WRAP_METHOD_ANNOTATION` - Method wrapping for hooks
- `REPLACE_METHOD_ANNOTATION` - Method replacement
- `ADD_METHOD_ANNOTATION` - Runtime method addition

Sources:
- [crates/compiler/frontend/src/stages/resolution.rs:44-385]()
- [crates/compiler/frontend/src/stages/resolution.rs:29-42]()

### Type Inference Phase

**Type Resolution and IR Generation**
```mermaid
flowchart TD
    TypeInference_new["TypeInference::new()"] --> finish["finish()"]
    finish --> function_builder["function_builder()"]
    function_builder --> Lower_function["Lower::function()"]
    Lower_function --> lower_expr_with["lower_expr_with()"]
    lower_expr_with --> coerce["coerce()"]
    lower_expr_with --> resolve_local["resolve_local()"]
    lower_expr_with --> lower_call["lower_call()"]
    function_builder --> LoweredFunction["LoweredFunction"]
    LoweredFunction --> LoweredCompilationUnit["LoweredCompilationUnit"]
    LoweredCompilationUnit --> run_diagnostics["run_diagnostics()"]
```

The `TypeInference` stage transforms the symbol table into executable IR through the `Lower` component:

| Component | Responsibility |
|-----------|---------------|
| `Lower::function()` | Converts function bodies to IR blocks |
| `lower_expr_with()` | Type inference for expressions with hints |
| `coerce()` | Applies type coercion rules |
| `resolve_local()` | Maps identifiers to local variables |
| `lower_call()` | Handles method/function call resolution |

The result is a `LoweredCompilationUnit` containing:
- Method implementations (`methods: IndexMap<FunctionIndex, LoweredFunction>`)
- Free function bodies (`functions: IndexMap<FreeFunctionIndex, LoweredFunction>`)
- Added/replaced method bodies for runtime modification

Sources:
- [crates/compiler/frontend/src/stages/infer.rs:27-212]()
- [crates/compiler/frontend/src/lower.rs:68-136]()

### Lowering to IR

**AST to IR Transformation**
```mermaid
flowchart TD
    Lower_new["Lower::new()"] --> lower_block["lower_block()"]
    lower_block --> lower_stmt["lower_stmt()"]
    lower_stmt --> lower_expr_with["lower_expr_with()"]
    lower_expr_with --> ir_Expr["ir::Expr"]
    ir_Expr --> ir_Call["ir::Call::FreeFunction | Static | Instance"]
    ir_Expr --> ir_NewClass["ir::Expr::NewClass"]
    ir_Expr --> ir_Field["ir::Expr::Field"]
    ir_Expr --> ir_Index["ir::Expr::Index"]
    lower_stmt --> ir_Stmt["ir::Stmt"]
    ir_Stmt --> ir_Switch["ir::Stmt::Switch"]
    ir_Stmt --> ir_While["ir::Stmt::While"]
    ir_Stmt --> ir_Return["ir::Stmt::Return"]
    lower_block --> ir_Block["ir::Block"]
```

The `Lower` component transforms AST nodes into simplified IR structures:

| AST Construct | IR Representation | Function |
|---------------|------------------|----------|
| Function calls | `ir::Call::FreeFunction/Static/Instance` | `lower_call()` |
| Member access | `ir::Expr::Field` | `lower_member()` |
| Object creation | `ir::Expr::NewClass/NewStruct` | Expression lowering |
| Control flow | `ir::Stmt::Switch/While/Branches` | Statement lowering |
| Closures | `ir::Expr::NewClosure` | `lower_closure()` |

Core IR data structures:
- `ir::Block<'ctx>` - Statement sequences with control flow
- `ir::Stmt<'ctx>` - Statements including jumps and variable initialization  
- `ir::Expr<'ctx>` - Expressions with explicit type information
- `ir::Call<'ctx>` - Resolved function/method calls
- `ir::Const<'ctx>` - Compile-time constant values

Sources:
- [crates/compiler/frontend/src/lower.rs:32-987]()
- [crates/compiler/frontend/src/ir.rs:13-615]()

## Backend: Code Generation

### Monomorphization Phase

**Generic Instantiation and Pool Generation**
```mermaid
flowchart TD
    LoweredCompilationUnit["LoweredCompilationUnit"] --> Monomorphizer_new["Monomorphizer::new()"]
    Monomorphizer_new --> monomorphize["monomorphize()"]
    monomorphize --> define_predefs["define_predefs()"]
    monomorphize --> process_backlog["process_backlog()"]
    process_backlog --> class["class()"]
    process_backlog --> function["function()"]
    process_backlog --> method["method()"]
    class --> add_class_to_pool["add_class_to_pool()"]
    function --> MangledFreeFunction["MangledFreeFunction"]
    method --> MangledMethod["MangledMethod"]
    process_backlog --> function_body["function_body()"]
    function_body --> block_builder["block_builder()"]
    block_builder --> ScriptBundle["ScriptBundle"]
```

The `Monomorphizer` converts generic IR to concrete pool definitions:

| Generic Construct | Concrete Output | Method |
|------------------|-----------------|---------|
| Generic classes | `PoolClass` with concrete type args | `class()` |
| Generic functions | Specialized `PoolFunction` instances | `function()` |
| Generic methods | Monomorphized method implementations | `method()` |
| Type applications | `PoolType` with concrete parameters | `type_()` |

Monomorphization workflow:
1. **Predef Generation**: `define_predefs()` creates built-in types
2. **Initial Processing**: Processes non-generic classes and functions
3. **Backlog Processing**: `process_backlog()` handles dependencies iteratively
4. **Name Mangling**: Generates unique names via `MangledFreeFunction`/`MangledMethod`
5. **Code Generation**: `function_body()` converts IR to bytecode instructions

Sources:
- [crates/compiler/backend/src/monomorph.rs:43-162]()
- [crates/compiler/backend/src/monomorph.rs:259-285]()

### Assembly Phase

**IR to Bytecode Translation**
```mermaid
flowchart TD
    block_builder["block_builder()"] --> Assembler_new["Assembler::new()"]
    Assembler_new --> assemble_block["assemble_block()"]
    assemble_block --> assemble["assemble()"]
    assemble --> assemble_expr["assemble_expr()"]
    assemble_expr --> assemble_call["assemble_call()"]
    assemble_expr --> emit["emit()"]
    emit --> Instr["Instr<Label>"]
    Instr --> resolve_labels["resolve labels"]
    resolve_labels --> Instr_resolved["Instr (resolved)"]
    assemble --> into_code["into_code()"]
    into_code --> Vec_Instr["Vec<Instr>"]
```

The `Assembler` converts IR constructs to REDengine bytecode:

| IR Construct | Bytecode Instructions | Handler |
|--------------|----------------------|---------|
| `ir::Stmt::Switch` | `Instr::Switch`, `Instr::SwitchLabel` | `assemble()` |
| `ir::Stmt::While` | `Instr::Jump`, `Instr::JumpIfFalse` | Control flow handling |
| `ir::Expr::Call` | `Instr::InvokeStatic/InvokeVirtual` | `assemble_call()` |
| `ir::Expr::Field` | `Instr::ObjectField/StructField` | Field access handling |
| `ir::Expr::Local` | `Instr::Local/Param` | Variable resolution |

Assembly process details:
1. **Label Management**: `new_label()` and `mark_label()` handle control flow targets
2. **Instruction Emission**: `emit()` generates labeled instructions  
3. **Local Resolution**: Maps `ir::Local` to `PoolLocalIndex`/`PoolParameterIndex`
4. **Label Resolution**: Converts `Label` references to concrete offsets

Sources:
- [crates/compiler/backend/src/assemble.rs:22-161]()
- [crates/compiler/backend/src/assemble.rs:326-592]()

## Compilation API Integration

**Unified Compilation Interface**
```mermaid
flowchart TD
    Compilation_builder["Compilation::builder()"] --> compile["compile()"]
    compile --> CompilationInputs_load["CompilationInputs::load()"]
    CompilationInputs_load --> infer_from_sources["infer_from_sources()"]
    infer_from_sources --> parse_files["parse_files()"]
    infer_from_sources --> process_sources["process_sources()"]
    compile --> run_diagnostics["unit.run_diagnostics()"]
    run_diagnostics --> DiagnosticPass["DiagnosticPass::run()"]
    compile --> flush["flush()"]
    flush --> has_fatal_errors["has_fatal_errors()"]
    flush --> PoolMappings_into_monomorphizer["mappings.into_monomorphizer()"]
    flush --> ScriptBundle_save["bundle.save()"]
```

The `Compilation` API orchestrates the entire pipeline:

| API Method | Pipeline Stage | Output |
|------------|---------------|---------|
| `Compilation::builder().compile()` | Frontend analysis | `Compilation<'ctx>` |
| `flush()` | Backend generation | `(Symbols, Diagnostics)` |
| `symbols()` | Symbol access | `&Symbols<'ctx>` |
| `diagnostics()` | Error reporting | `&Diagnostics<'ctx>` |

Builder pattern configuration:
- `.bundle()` - Input `ScriptBundle` for incremental compilation
- `.sources()` - `SourceMap` containing REDscript files
- `.type_interner()` - String interning for type names
- `.diagnostics()` - Diagnostic pass configuration
- `.fatal_diagnostic_level()` - Error threshold for compilation failure

Sources:
- [crates/compiler/api/src/lib.rs:34-109]()
- [crates/scc/shared/src/lib.rs:81-120]()

## Error Handling and Diagnostics

**Integrated Diagnostic Collection**
```mermaid
flowchart TD
    CompileErrorReporter["CompileErrorReporter<'ctx>"] --> report_many["report_many()"]
    CompileErrorReporter --> report["report()"]
    parse_files["parse_files()"] --> report_many
    NameResolution_report["NameResolution.reporter"] --> report
    Lower_function["Lower::function()"] --> LowerReporter["LowerReporter"]
    LowerReporter --> into_reported["into_reported()"]
    run_diagnostics["run_diagnostics()"] --> DiagnosticPass_run["DiagnosticPass::run()"]
    DiagnosticPass_run --> UnusedLocals["UnusedLocals::run()"]
    UnusedLocals --> Diagnostic_UnusedLocal["Diagnostic::UnusedLocal"]
    into_reported --> Diagnostics["Diagnostics<'ctx>"]
    Diagnostics --> has_fatal_errors["has_fatal_errors()"]
    Diagnostics --> dump["dump()"]
```

Error collection and reporting architecture:

| Reporter Type | Scope | Error Types |
|---------------|-------|-------------|
| `CompileErrorReporter<'ctx>` | Frontend stages | Parse, resolution, type errors |
| `LowerReporter<'ctx>` | Lowering stage | Type coercion, constraint errors |
| `DiagnosticPass` implementations | Post-analysis | Code quality issues |

Diagnostic pass system:
- `DiagnosticPass::run()` - Trait for analysis passes
- `UnusedLocals` - Detects unused local variables via `Visitor` pattern
- `UnusedLocalVisitor` - AST traversal tracking variable usage

Error categorization:
- `DiagnosticLevel::Error` - Fatal compilation errors
- `DiagnosticLevel::Warning` - Non-fatal issues  
- `DiagnosticLevel::Pedantic` - Style/best practice violations

Sources:
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs:8-71]()
- [crates/compiler/api/src/lib.rs:114-148]()
- [crates/compiler/frontend/src/diagnostic/pass.rs:7-9]()

## Summary

The redscript compiler pipeline transforms source code through a series of carefully designed stages, each handling a specific aspect of the compilation process. The pipeline ensures type safety, handles generics through monomorphization, and generates efficient bytecode for the Cyberpunk 2077 game engine.

The division between frontend (parsing, name resolution, type inference, lowering) and backend (monomorphization, assembly) provides a clean separation of concerns that allows for future optimizations and extensions.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/lower/error.rs](crates/compiler/frontend/src/lower/error.rs)
- [crates/compiler/frontend/src/lower/types.rs](crates/compiler/frontend/src/lower/types.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/syntax/parser/src/lexer.rs](crates/syntax/parser/src/lexer.rs)

</details>



The REDscript type system provides sophisticated compile-time type checking and inference capabilities. At its core is a polymorphic type system with constraint-based type inference that automatically deduces types throughout the compilation process. This document explains the type inference engine, polymorphic types, and type checking mechanisms that ensure type safety while minimizing the need for explicit type annotations.

## Type Inference Engine

The type inference engine is centered around the `Lower` struct, which performs type checking and lowering from AST to intermediate representation. The engine uses constraint-based type inference to automatically deduce types.

**Type Inference Pipeline**
```mermaid
flowchart TD
    AST["AST Expression"] --> Lower["Lower::lower_expr_with()"]
    Lower --> TypeEnv["TypeEnv (symbol lookup)"]
    Lower --> PolyType["PolyType generation"]
    PolyType --> Constraints["Constraint solving"]
    Constraints --> Coercion["Type coercion"]
    Coercion --> IR["IR Expression"]
    
    subgraph "Lower Components"
        Locals["Locals (local variables)"]
        Symbols["Symbols (type registry)"]
        Reporter["LowerReporter (errors)"]
    end
    
    Lower --> Locals
    Lower --> Symbols
    Lower --> Reporter
```

Sources: [crates/compiler/frontend/src/lower.rs:32-61](), [crates/compiler/frontend/src/lower.rs:616-653]()

The `Lower` struct maintains several key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `locals` | `Locals<'scope, 'ctx>` | Manages local variable types |
| `return_type` | `PolyType<'ctx>` | Expected return type for current function |
| `symbols` | `&Symbols<'ctx>` | Global type registry and definitions |
| `reporter` | `&LowerReporter<'ctx>` | Error collection and reporting |
| `context` | `Option<TypeId<'ctx>>` | Current type context (for `this`) |

## Polymorphic Type System

The core of type inference is built on polymorphic types represented by `PolyType<'ctx>`, which can represent both concrete types and type variables during inference.

**Polymorphic Type Hierarchy**
```mermaid
classDiagram
    class PolyType {
        "<<enumeration>>"
        "Mono(InferredType)"
        "Var(Var)"
        "+fresh()"
        "+constrain()"
        "+coerce()"
        "+strip_ref()"
    }
    
    class InferredType {
        "<<enumeration>>"  
        "Nothing"
        "Data(InferredTypeApp)"
        "Ctx(InferredCtxVar)"
        "+lub() / glb()"
        "+constrain()"
    }
    
    class Var {
        "lower: InferredType"
        "upper: Option<InferredType>"
        "+unify()"
        "+add_upper() / add_lower()"
    }
    
    class InferredTypeApp {
        "id: TypeId"
        "args: [PolyType]"
        "+instantiate_as()"
        "+coalesce()"
    }
    
    PolyType --> InferredType : contains
    PolyType --> Var : contains  
    InferredType --> InferredTypeApp : contains
    Var --> InferredType : bounds
```

Sources: [crates/compiler/frontend/src/lower/types.rs:263-267](), [crates/compiler/frontend/src/lower/types.rs:484-525](), [crates/compiler/frontend/src/lower/types.rs:21-24]()

### Type Variables and Constraints

Type variables (`Var<'ctx>`) are the foundation of type inference. Each variable maintains lower and upper bounds that are refined through constraint solving.

```mermaid
graph TD
    subgraph "Type Variable State"
        VarState["VarState"]
        Lower["lower: InferredType"]
        Upper["upper: Option<InferredType>"]
        Repr["repr: Option<Var>"]
    end
    
    subgraph "Constraint Operations"
        AddUpper["add_upper()"]
        AddLower["add_lower()"]
        Unify["unify()"]
        Constrain["constrain()"]
    end
    
    VarState --> Lower
    VarState --> Upper  
    VarState --> Repr
    
    AddUpper --> Upper
    AddLower --> Lower
    Unify --> Repr
```

Sources: [crates/compiler/frontend/src/lower/types.rs:601-617](), [crates/compiler/frontend/src/lower/types.rs:526-584]()

### Fresh Type Variables

The inference engine creates fresh type variables using `PolyType::fresh()` when it encounters expressions whose types cannot be immediately determined. These variables accumulate constraints as the inference proceeds.

```rust
// Example: array literal inference
let elem_t = PolyType::fresh();  // Create fresh type variable
let array_t = Type::app(predef::ARRAY, [elem_t.clone()]).into_poly();
```

Sources: [crates/compiler/frontend/src/lower.rs:637-654]()

### Type Bounds and Unification

Type variables maintain bounds that constrain their possible values:

| Bound Type | Purpose | Example |
|------------|---------|---------|
| Lower bound | Minimum type constraint | `T >: Int32` |
| Upper bound | Maximum type constraint | `T <: IScriptable` |

The unification algorithm (`unify()`) merges constraints from multiple type variables, ensuring consistency across the type system.

Sources: [crates/compiler/frontend/src/lower/types.rs:571-584]()

## Type Constraint Solving

The type inference engine uses constraint-based solving to determine types. Constraints are generated during AST traversal and solved through unification and bound propagation.

**Constraint Solving Operations**
```mermaid
flowchart LR
    subgraph "Core Operations"
        Constrain["constrain(a, b)"]
        Lub["lub(a, b) - Least Upper Bound"]
        Glb["glb(a, b) - Greatest Lower Bound"]
        Coerce["coerce(from, to)"]
    end
    
    subgraph "Type Relationships"
        Subtype["is_subtype_compatible()"]
        Strip["strip_ref()"]
        Instantiate["instantiate_as()"]
    end
    
    Constrain --> Lub
    Constrain --> Glb
    Coerce --> Strip
    Coerce --> Constrain
    
    subgraph "Variance Handling"
        Covariant["Covariant (+)"]
        Contravariant["Contravariant (-)"]
        Invariant["Invariant (=)"]
    end
```

Sources: [crates/compiler/frontend/src/lower/types.rs:375-382](), [crates/compiler/frontend/src/lower/types.rs:356-373](), [crates/compiler/frontend/src/lower/types.rs:400-424]()

### Constraint Generation

Constraints are generated during expression type checking:

1. **Assignment constraints**: `expr_type <: target_type`
2. **Function call constraints**: `arg_types <: param_types`
3. **Member access constraints**: `receiver_type` must have the accessed member
4. **Arithmetic constraints**: operands must be compatible with operators

### Least Upper Bound (LUB) and Greatest Lower Bound (GLB)

The type system computes LUB and GLB for type inference:

- **LUB**: Used when combining types (e.g., conditional expressions)
- **GLB**: Used when constraining types to be more specific

The algorithm respects variance annotations on generic types, handling covariant, contravariant, and invariant type parameters appropriately.

Sources: [crates/compiler/frontend/src/lower/types.rs:106-129](), [crates/compiler/frontend/src/lower/types.rs:95-104]()

## Type Coercion System

REDscript supports automatic type coercion through the `coerce()` method, which handles reference conversions and variant boxing.

**Coercion Types**
```mermaid
classDiagram
    class Coercion {
        "<<enumeration>>"
        "FromRef(RefType)"
        "IntoRef(RefType)"
        "IntoVariant"
    }
    
    class CoercionExamples {
        "ref<Car> -> Car (FromRef)"
        "Car -> ref<Car> (IntoRef)"  
        "Int32 -> Variant (IntoVariant)"
        "wref<T> -> ref<T> (not allowed)"
    }
    
    Coercion --> CoercionExamples : "examples"
```

Sources: [crates/compiler/frontend/src/lower/types.rs:619-624](), [crates/compiler/frontend/src/lower/types.rs:400-424]()

### Reference Coercion

The system automatically handles conversions between value types and reference types:

- **FromRef**: Dereferences `ref<T>` or `wref<T>` to `T`
- **IntoRef**: Wraps value types in reference types when needed
- **Variant Boxing**: Converts concrete types to `Variant` when required

### Coercion in Expression Lowering

During expression lowering, the `Lower::coerce()` method inserts necessary coercion operations:

```rust
self.coerce(&mut expr, expr_type, expected_type, env, span)?;
```

This ensures type compatibility while maintaining the semantic meaning of the original expression.

Sources: [crates/compiler/frontend/src/lower.rs:641-650](), [crates/compiler/frontend/src/lower.rs:707-710]()

## Compilation Pipeline Integration

The type system integrates with the compilation pipeline through distinct phases that progressively refine type information.

**Type System Pipeline**
```mermaid
flowchart TD
    subgraph "Frontend Stages"
        NameResolution["NameResolution"]
        TypeInference["TypeInference"]
        Lower["Lower (AST -> IR)"]
    end
    
    subgraph "Type System Components"
        Symbols["Symbols<'ctx>"]
        TypeEnv["TypeEnv<'_, 'ctx>"]
        Env["Env<'_, 'ctx>"]
        PolyTypes["PolyType<'ctx>"]
    end
    
    subgraph "Processing Stages"
        ParsedFunction["ParsedFunction"]
        FuncItem["FuncItem"]
        LoweredFunction["LoweredFunction"]
    end
    
    NameResolution --> TypeInference
    TypeInference --> Lower
    
    NameResolution --> Symbols
    TypeInference --> TypeEnv
    Lower --> Env
    Lower --> PolyTypes
    
    ParsedFunction --> FuncItem
    FuncItem --> LoweredFunction
```

Sources: [crates/compiler/frontend/src/stages/resolution.rs:44-53](), [crates/compiler/frontend/src/stages/infer.rs:21-29](), [crates/compiler/frontend/src/lower.rs:32-40]()

### Name Resolution Stage

The `NameResolution` stage builds the symbol table and resolves type names to `TypeId`s. It processes:

- Type definitions (classes, structs, enums)
- Function signatures
- Import resolution
- Annotation processing (`@intrinsic`, `@addMethod`, etc.)

### Type Inference Stage

The `TypeInference` stage performs constraint-based type inference using the `Lower` struct:

```rust
let (block, output, errors) = Lower::function(
    body, params, env, return_t, context, symbols
);
```

This stage converts function bodies from AST to IR while inferring all types.

Sources: [crates/compiler/frontend/src/stages/infer.rs:238-240]()

### Environment Management

Type checking uses nested scopes managed through environment structures:

| Environment | Purpose | Scope |
|-------------|---------|-------|
| `TypeEnv` | Type name resolution | Lexical scoping |
| `Env` | Combined type + function environment | Function bodies |
| `Locals` | Local variable tracking | Within functions |

Sources: [crates/compiler/frontend/src/lower.rs:8-9]()

## Pattern Matching and Type Refinement

The type system supports sophisticated pattern matching with type refinement, allowing types to be narrowed based on pattern matches.

**Pattern Type Refinement**
```mermaid
flowchart TD
    subgraph "Pattern Types"
        NamePattern["Name Pattern"]
        AsPattern["As Pattern (type cast)"]
        AggregatePattern["Aggregate Pattern"]
        ArrayPattern["Array Pattern"]
        NullablePattern["Nullable Pattern"]
    end
    
    subgraph "Type Operations"
        RuntimeCheck["runtime_type_check()"]
        StripRef["strip_ref()"]
        Constrain["constrain()"]
        ProjectField["project field access"]
    end
    
    AsPattern --> RuntimeCheck
    AsPattern --> StripRef
    AggregatePattern --> ProjectField
    ArrayPattern --> Constrain
    NullablePattern --> RuntimeCheck
```

Sources: [crates/compiler/frontend/src/lower.rs:325-505]()

The pattern matching system generates runtime type checks and refines types within pattern bodies. For example, an `as` pattern generates a runtime type check and narrows the matched value's type within the pattern scope.

Sources: [crates/compiler/frontend/src/lower.rs:349-380](), [crates/compiler/frontend/src/lower.rs:381-427]()

## Expression Type Inference

The type inference engine handles different expression types through specialized lowering methods in the `Lower` struct.

**Expression Type Inference Flow**
```mermaid
flowchart TD
    subgraph "Expression Types"
        Ident["Identifier"]
        Constant["Constant"]
        ArrayLit["Array Literal"]
        Call["Function Call"]
        Member["Member Access"]
        BinOp["Binary Operation"]
        Assign["Assignment"]
    end
    
    subgraph "Inference Methods"
        ResolveLocal["resolve_local()"]
        LowerConstant["lower_constant()"]
        TypeFresh["PolyType::fresh()"]
        ResolveMember["resolve_member()"]
        FunctionCall["lower_call()"]
        BinOpCall["free_function_call()"]
    end
    
    Ident --> ResolveLocal
    Constant --> LowerConstant
    ArrayLit --> TypeFresh
    Member --> ResolveMember
    Call --> FunctionCall
    BinOp --> BinOpCall
    Assign --> ResolveLocal
```

Sources: [crates/compiler/frontend/src/lower.rs:623-629](), [crates/compiler/frontend/src/lower.rs:630-665](), [crates/compiler/frontend/src/lower.rs:706-721]()

### Array Literal Inference

Array literals demonstrate the inference engine's ability to handle complex type relationships:

1. Create fresh type variable for element type
2. Infer type of each element expression
3. Compute LUB of all element types
4. Construct `array<T>` type where `T` is the inferred element type

```rust
let (elems, elem_typ) = elems.iter().try_fold(
    (vec![], PolyType::fresh()),
    |(mut acc, elem_typ), elem| {
        let (mut elem, typ) = self.lower_expr(elem, env)?;
        // Type coercion and LUB computation
        Ok((acc, elem_typ.lub(&typ, self.symbols)?))
    },
)?;
```

Sources: [crates/compiler/frontend/src/lower.rs:637-652]()

### Function Call Resolution

Function call type checking involves:

1. **Overload Resolution**: Finding matching function signatures
2. **Type Argument Inference**: Inferring generic type arguments
3. **Argument Type Checking**: Ensuring argument types match parameters
4. **Return Type Inference**: Determining the call's result type

The system handles both free functions and method calls through the same mechanism.

Sources: [crates/compiler/frontend/src/lower.rs:753-760]()

## Error Handling and Type Diagnostics

The type system provides comprehensive error reporting through the `LowerReporter` and specialized error types.

**Type Error Categories**
```mermaid
classDiagram
    class "TypeError" {
        "Mismatch(found, expected)"
        "Incompatible(lhs, rhs)"
        "CannotUnify(lhs, rhs)"
        "Nested(inner, lhs, rhs)"
    }
    
    class "Error" {
        "Type(TypeError, Span)"
        "UnresolvedVar(name, Span)"
        "UnresolvedType(name, Span)"
        "MultipleMatchingOverloads"
        "InvalidArgCount"
        "InsufficientTypeInformation"
    }
    
    class "CoalesceError" {
        "CannotCoalesce(lower, upper)"
    }
    
    TypeError --> Error : wrapped
    CoalesceError --> Error : context
```

Sources: [crates/compiler/frontend/src/lower/error.rs:17-101](), [crates/compiler/frontend/src/lower/error.rs:229-239](), [crates/compiler/frontend/src/lower/error.rs:241-260]()

### Type Mismatch Diagnostics

The system provides detailed error messages for type mismatches:

```
TYPE_ERR: found `String` when expected `Int32`
```

Type errors include span information for precise error location and can be nested to show the context of complex type relationships.

### Constraint Solving Errors

When constraint solving fails, the system reports specific issues:

- **Cannot Unify**: When two type variables cannot be unified
- **Unsatisfied Bounds**: When type bounds are violated
- **Coalesce Errors**: When type variables cannot be resolved to concrete types

Sources: [crates/compiler/frontend/src/lower/error.rs:14-16](), [crates/compiler/frontend/src/lower/error.rs:229-239]()

### Diagnostic Levels

The type system uses different diagnostic levels to categorize issues:

| Level | Purpose | Example |
|-------|---------|---------|
| `Error` | Fatal compilation errors | Type mismatches |
| `ErrorAllowedAtRuntime` | Errors that don't prevent compilation | Private member access |
| `Warning` | Non-fatal issues | Deprecated syntax |

Sources: [crates/compiler/frontend/src/lower/error.rs:178-191]()

## Error Handling and Diagnostic System

The type system generates errors during compilation when type checking fails.

```mermaid
flowchart LR
    subgraph "Type Errors"
        TypeMismatch["Type Mismatch"]
        UnresolvedType["Unresolved Type"]
        InvalidVariance["Invalid Variance"]
        UnsatisfiedBound["Unsatisfied Bound"]
        InvalidTypeArgs["Invalid Type Arguments"]
    end
    
    subgraph "Example Errors"
        Example1["TYPE_ERR: found String when expected Int32"]
        Example2["INVALID_VARIANCE: type appears in contravariant position"]
        Example3["UNSASTISFIED_BOUND: type does not satisfy expected bound"]
        Example4["INVALID_TYPE_ARG_COUNT: wrong number of type arguments"]
    end
    
    TypeMismatch --> Example1
    InvalidVariance --> Example2
    UnsatisfiedBound --> Example3
    InvalidTypeArgs --> Example4
```

Sources: [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap](), [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap:96-109]()

The type system generates errors for various type-related issues:

1. **Type Mismatches**: When an expression's type doesn't match the expected type
   ```
   TYPE_ERR: found String when expected Int32
   ```

2. **Invalid Variance Usage**: When types are used in positions incompatible with their variance
   ```
   INVALID_VARIANCE: the type 'A' appears in contravariant position, which is incompatible with its declaration
   ```

3. **Unsatisfied Bounds**: When a type doesn't meet the required bounds
   ```
   UNSASTISFIED_BOUND: type Chair does not satisfy expected bound Animal
   ```

4. **Invalid Type Arguments**: When incorrect number of type arguments are provided
   ```
   INVALID_TYPE_ARG_COUNT: type AbstractClass expects 1 type arguments
   ```

## Conclusion

Redscript's type system provides a robust foundation for type safety in the language. It implements inheritance, generics with variance, and type checking to catch errors at compile time rather than runtime. The system is designed to balance static typing with flexibility needed for game modding in Cyberpunk 2077.

The central `Symbols` registry maintains all type information, while operations like subtyping checks, method resolution, and type inference enable the compiler to verify type correctness throughout the compilation pipeline.

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



The REDscript toolchain provides multiple command-line interfaces to accommodate different user workflows and integration scenarios. This ecosystem includes a modern primary CLI tool, a CD Projekt-compatible alternative, and a C API for external tool integration.

The CLI tools serve as the primary user-facing interfaces to the REDscript compiler infrastructure, providing compilation, decompilation, analysis, and formatting capabilities through different interaction models.

## CLI Tool Architecture

The REDscript toolchain provides three primary CLI interfaces, each targeting different use cases and integration scenarios:

**CLI Tool Ecosystem Overview**
```mermaid
graph TB
    subgraph "User Interfaces"
        MainCLI[redscript-cli<br/>Modern Development Tool]
        SccCLI[scc-cli<br/>CD Projekt Compatible]
        CApi[scc C API<br/>External Integration]
    end
    
    subgraph "Core Infrastructure"
        CompilerAPI[compiler-api<br/>Compilation Interface]
        SccShared[scc-shared<br/>Advanced Features]
        Decompiler[decompiler<br/>Bytecode Analysis]
        Formatter[syntax-formatter<br/>Code Style]
    end
    
    subgraph "Configuration"
        Dotfile[dotfile<br/>Project Settings]
    end
    
    MainCLI --> CompilerAPI
    MainCLI --> Decompiler
    MainCLI --> Formatter
    MainCLI --> Dotfile
    
    SccCLI --> SccShared
    CApi --> SccShared
    SccShared --> CompilerAPI
    
    style MainCLI fill:#e1f5fe
    style SccCLI fill:#e1f5fe
    style CApi fill:#f3e5f5
```

Sources: [crates/cli/src/main.rs:1-19](), [crates/scc/shared/src/lib.rs:1-28](), [crates/scc/cli/src/capi.rs:1-15]()

## Tool Comparison and Use Cases

| Tool | Target Users | Key Features | Integration Model |
|------|-------------|--------------|-------------------|
| `redscript-cli` | Mod developers, IDE integration | Modern CLI, comprehensive formatting, linting | Standalone executable |
| `scc-cli` | CD Projekt workflows, legacy tools | Compatible interface, build caching, error popups | Drop-in replacement |
| `scc C API` | External tools, game engines | Programmatic access, memory-safe bindings | Shared library |

**Feature Comparison Matrix**
```mermaid
graph LR
    subgraph "redscript-cli Features"
        MainCompile[Compile]
        MainDecompile[Decompile] 
        MainLint[Lint]
        MainFormat[Format]
        MainConfig[".redscript config"]
    end
    
    subgraph "scc-cli Features"
        SccCompile[Compile]
        SccCache[Build Caching]
        SccErrorUI[Error Popups]
        SccCompatible[CD Projekt Args]
    end
    
    subgraph "scc C API Features"
        ApiCompile[Compile]
        ApiSettings[Runtime Settings]
        ApiSourceRefs[Source References]
        ApiMemSafe[Memory Management]
    end
    
    subgraph "Shared Core"
        CoreCompiler[compiler-api]
        CoreDecompiler[decompiler]
        CoreFormatter[syntax-formatter]
    end
    
    MainCompile --> CoreCompiler
    MainDecompile --> CoreDecompiler
    MainFormat --> CoreFormatter
    
    SccCompile --> CoreCompiler
    ApiCompile --> CoreCompiler
```

Sources: [crates/cli/src/main.rs:23-37](), [crates/scc/shared/src/lib.rs:31-48](), [crates/scc/cli/src/capi.rs:17-40]()

## Implementation Architecture

The CLI tools are built on a layered architecture that separates user interface concerns from core compilation logic:

**CLI Implementation Stack**
```mermaid
graph TB
    subgraph "CLI Layer"
        ArghParser[argh argument parsing]
        MainFn[main.rs entry points]
        CommandHandlers[Command handler functions]
    end
    
    subgraph "Integration Layer"
        LoadSources[load_sources]
        SccSettings[SccSettings]
        CompilationBuilder[Compilation::builder]
    end
    
    subgraph "Core APIs"
        CompilerAPI[compiler-api::Compilation]
        DecompilerAPI[decompiler::decompile_all]
        FormatterAPI[syntax-formatter::format_document]
        DotfileAPI[dotfile::Dotfile]
    end
    
    ArghParser --> CommandHandlers
    CommandHandlers --> LoadSources
    CommandHandlers --> CompilationBuilder
    
    LoadSources --> CompilerAPI
    CompilationBuilder --> CompilerAPI
    CommandHandlers --> DecompilerAPI
    CommandHandlers --> FormatterAPI
    CommandHandlers --> DotfileAPI
    
    SccSettings --> CompilerAPI
```

Sources: [crates/cli/src/main.rs:23-219](), [crates/scc/shared/src/lib.rs:31-120](), [crates/scc/shared/src/settings.rs:21-138]()

## Data Flow Through CLI Tools

The following diagram shows how data flows through the different CLI tools and their integration with the core compiler infrastructure:

**CLI Data Processing Pipeline**
```mermaid
flowchart LR
    subgraph "Input Sources"
        SourceFiles[".reds files"]
        BundleFiles[".redscripts files"]
        ConfigFiles[".redscript config"]
    end
    
    subgraph "CLI Processing"
        RedscriptCLI[redscript-cli commands]
        SccCLI[scc-cli compile]
        SccAPI[scc C API calls]
    end
    
    subgraph "Core Processing"
        SourceMap[SourceMap::from_paths_recursively]
        CompilationNew[Compilation::new]
        SccCompile[scc_shared::compile]
    end
    
    subgraph "Output Generation"
        ScriptBundle[ScriptBundle output]
        Diagnostics[Diagnostic output]
        FormattedCode[Formatted source]
        SourceRefs[SccSourceRef output]
    end
    
    SourceFiles --> RedscriptCLI
    SourceFiles --> SccCLI
    BundleFiles --> RedscriptCLI
    BundleFiles --> SccCLI
    ConfigFiles --> RedscriptCLI
    
    RedscriptCLI --> SourceMap
    RedscriptCLI --> CompilationNew
    
    SccCLI --> SccCompile
    SccAPI --> SccCompile
    
    SourceMap --> CompilationNew
    CompilationNew --> ScriptBundle
    CompilationNew --> Diagnostics
    
    SccCompile --> ScriptBundle
    SccCompile --> SourceRefs
    
    RedscriptCLI --> FormattedCode
```

Sources: [crates/cli/src/main.rs:399-413](), [crates/scc/shared/src/lib.rs:50-120](), [crates/compiler/api/src/lib.rs:34-109]()

## SCC Shared Library Features

The `scc-shared` crate provides advanced compilation features primarily used by the SCC CLI tools:

**SCC Advanced Features**
```mermaid
graph TB
    subgraph "Build Management"
        Cache[Build Caching]
        Timestamp[CompileTimestamp]
        FileLock[FileLock]
        BackupFiles[Backup File Management]
    end
    
    subgraph "Error Handling" 
        ErrorReport[ErrorReport]
        MsgBox[Error Popups]
        CompilationFailure[CompilationFailure]
    end
    
    subgraph "Output Analysis"
        SourceRef[SourceRef extraction]
        ExtractRefs[extract_refs]
        SccOutput[SccOutput]
    end
    
    subgraph "Configuration"
        SccSettings[SccSettings]
        TypeFlags[TypeFlags]
        ScriptPaths[Script Path Management]
    end
    
    Cache --> Timestamp
    Cache --> FileLock
    Cache --> BackupFiles
    
    ErrorReport --> MsgBox
    ErrorReport --> CompilationFailure
    
    ExtractRefs --> SourceRef
    SourceRef --> SccOutput
    
    SccSettings --> TypeFlags
    SccSettings --> ScriptPaths
```

| Feature | Purpose | Key Components |
|---------|---------|----------------|
| Build Caching | Incremental compilation support | `CompileTimestamp`, backup file management |
| Error Reporting | User-friendly error display | `ErrorReport`, message box integration |
| Source Analysis | Extract compilation metadata | `extract_refs`, `SccSourceRef` |
| Configuration | Advanced compilation settings | `SccSettings`, `TypeFlags` |

Sources: [crates/scc/shared/src/lib.rs:19-203](), [crates/scc/shared/src/settings.rs:21-138]()

## C API Integration

The SCC C API enables external tools to integrate REDscript compilation capabilities:

**C API Function Categories**
```mermaid
graph LR
    subgraph "Settings Management"
        SettingsNew[scc_settings_new]
        SetCacheFile[scc_settings_set_custom_cache_file]
        AddScriptPath[scc_settings_add_script_path]
        DisableErrorPopup[scc_settings_disable_error_popup]
    end
    
    subgraph "Compilation"
        Compile[scc_compile]
        GetSuccess[scc_get_success]
        CopyError[scc_copy_error]
        FreeResult[scc_free_result]
    end
    
    subgraph "Source References"
        GetSourceRef[scc_output_get_source_ref]
        SourceRefCount[scc_output_source_ref_count]
        SourceRefType[scc_source_ref_type]
        SourceRefName[scc_source_ref_name]
    end
    
    SettingsNew --> Compile
    Compile --> GetSuccess
    GetSuccess --> GetSourceRef
```

| API Category | Functions | Purpose |
|--------------|-----------|---------|
| Settings | `scc_settings_*` | Configure compilation parameters |
| Compilation | `scc_compile`, `scc_get_success` | Execute compilation |
| Source Analysis | `scc_output_get_source_ref` | Extract metadata |
| Memory Management | `scc_free_result` | Resource cleanup |

Sources: [crates/scc/cli/src/capi.rs:17-40](), [crates/scc/cli/src/capi.rs:76-124]()

## Warning System

The CLI supports a warning system that can be enabled with the `-W/--warn-on` flag. Currently, it only supports one warning type:

| Warning | Description |
|---------|-------------|
| `unused_locals` | Warns about local variables that are declared but never used |

These warnings are implemented as diagnostic passes that run during compilation.

Sources: [crates/cli/src/main.rs:144-166]()

## Exit Codes

The CLI uses standard exit codes to indicate the result of command execution:

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success (compilation or command completed successfully) |
| 1 | Failure (compilation errors or command failed) |

Sources: [crates/cli/src/main.rs:168-186]()

## Common Usage Examples

### Decompiling the Game's Scripts

```bash
redscript decompile -b r6/cache/final.redscripts -o decompiled_scripts.reds
```

### Compiling Mod Scripts

```bash
redscript compile -s my_mod_directory -b r6/cache/final.redscripts -o r6/cache/final.redscripts
```

### Linting Mod Scripts

```bash
redscript lint -s my_mod_directory -b r6/cache/final.redscripts -W unused_locals
```

### Formatting Source Code

```bash
redscript format -s my_mod_directory --save
```

### Checking Format in CI/CD

```bash
redscript format -s my_mod_directory -c
```

## Internal Implementation Details

The CLI commands are implemented in `crates/cli/src/main.rs`, with each command having its own function:

1. `compile()` - Handles compilation of source files
2. `lint()` - Checks source files for errors
3. `decompile()` - Converts a bundle file to source code
4. `format()` - Formats source files

The core command execution flow typically follows these steps:

1. Parse command-line arguments
2. Load source files and/or bundle files
3. Process the inputs based on the command
4. Generate output (compiled bundle, diagnostics, formatted source, etc.)
5. Return appropriate exit code

The CLI command structure is defined using the `argh` crate, which provides a declarative approach to CLI argument parsing.

Sources: [crates/cli/src/main.rs:23-37](), [crates/cli/src/main.rs:168-186]()

---

# Page: REDscript CLI

# REDscript CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



The REDscript CLI (`redscript-cli`) is the primary user-facing command-line interface for the REDscript compiler toolchain. It provides commands for compiling, decompiling, linting, and formatting REDscript source code. The CLI serves as the main entry point for developers working with REDscript, offering a modern interface to the underlying compiler infrastructure.

For information about the alternative SCC CLI interface that provides CD Projekt compatibility, see [SCC CLI](#3.2). For details about the underlying compiler components, see [Compiler API](#4.1).

## CLI Architecture

The REDscript CLI is built around a command-based architecture that delegates to the underlying compiler API for core functionality.

### Command Structure

```mermaid
graph TD
    CLI["redscript-cli"] --> Args["Args struct"]
    Args --> Command["Command enum"]
    
    Command --> Decompile["Decompile"]
    Command --> Compile["Compile"] 
    Command --> Lint["Lint"]
    Command --> Format["Format"]
    
    Decompile --> DecompileOpts["DecompileOpts"]
    Compile --> CompileOpts["CompileOpts"]
    Lint --> LintOpts["LintOpts"] 
    Format --> FormatOpts["FormatOpts"]
    
    DecompileOpts --> decompile_fn["decompile()"]
    CompileOpts --> compile_fn["compile()"]
    LintOpts --> lint_fn["lint()"]
    FormatOpts --> format_fn["format()"]
```

The CLI uses the `argh` crate for argument parsing, with each command having its own dedicated options structure. The main `Args` struct contains a `Command` enum that dispatches to the appropriate handler function.

**Sources:** [crates/cli/src/main.rs:24-37]()

### Integration with Compiler API

```mermaid
graph TD
    subgraph "CLI Layer"
        compile_cmd["compile()"]
        lint_cmd["lint()"] 
        decompile_cmd["decompile()"]
        format_cmd["format()"]
    end
    
    subgraph "Compiler API Layer"
        CompilationBuilder["Compilation::builder()"]
        SourceMap["SourceMap"]
        TypeInterner["TypeInterner"]
        ScriptBundle["ScriptBundle"]
    end
    
    subgraph "Supporting Systems"
        Dotfile["Dotfile"]
        FormatSettings["FormatSettings"]
        Diagnostics["Diagnostics"]
    end
    
    compile_cmd --> CompilationBuilder
    lint_cmd --> CompilationBuilder
    
    decompile_cmd --> ScriptBundle
    decompile_cmd --> FormatSettings
    
    format_cmd --> Dotfile
    format_cmd --> FormatSettings
    
    CompilationBuilder --> SourceMap
    CompilationBuilder --> TypeInterner
    
    CompilationBuilder --> Diagnostics
```

The CLI commands act as thin wrappers around the core compiler API, primarily using the `Compilation` builder pattern to configure and execute compilation tasks.

**Sources:** [crates/cli/src/main.rs:221-283](), [crates/compiler/api/src/lib.rs:34-109]()

## Command Implementations

### Compile Command

The `compile` command transforms REDscript source files into bytecode bundles:

| Option | Description | Type |
|--------|-------------|------|
| `-s, --src` | Source file or directory paths | `Vec<PathBuf>` |
| `-b, --bundle` | Input .redscripts file for incremental compilation | `PathBuf` |
| `-o, --output` | Output .redscripts file path | `PathBuf` |
| `-W, --warn-on` | Enable specific warnings | `Vec<WarnOn>` |
| `-L, --warn-level` | Minimum diagnostic level | `WarnOnLevel` |

The implementation follows this flow:
1. Load the base bundle using memory mapping via `Map::with_options()`
2. Create a `TypeInterner` for type management
3. Load source files using `load_sources()` which integrates with dotfile configuration
4. Configure diagnostic passes based on warning options
5. Build and execute compilation using the `Compilation` builder
6. Handle results and output diagnostics

**Sources:** [crates/cli/src/main.rs:76-94](), [crates/cli/src/main.rs:221-251]()

### Lint Command  

The `lint` command performs static analysis without generating output files:

```mermaid
graph LR
    Sources["Source Files"] --> load_sources["load_sources()"]
    Bundle["Base Bundle"] --> CompilationBuilder["Compilation::builder()"]
    load_sources --> CompilationBuilder
    
    CompilationBuilder --> compile_result["compile()"]
    compile_result --> diagnostics["diagnostics()"]
    diagnostics --> dump["dump()"]
    dump --> ExitCode["ExitCode"]
```

The lint command uses the same compilation pipeline as the compile command but skips the `flush()` step that writes output files. It focuses purely on diagnostic reporting.

**Sources:** [crates/cli/src/main.rs:96-112](), [crates/cli/src/main.rs:253-283]()

### Decompile Command

The `decompile` command converts bytecode back to REDscript source:

| Option | Description | Type |
|--------|-------------|------|
| `-b, --bundle` | Input .redscripts file | `PathBuf` |
| `-o, --output` | Output file path | `PathBuf` |
| `-v, --verbose` | Include implicit operations | `bool` |
| `--indent` | Indentation size | `Option<u16>` |
| `--max-width` | Maximum line width | `Option<u16>` |

The decompile process integrates formatting options directly into the decompilation pipeline, using `FormatCtx` to control output appearance.

**Sources:** [crates/cli/src/main.rs:39-73](), [crates/cli/src/main.rs:285-325]()

### Format Command

The `format` command provides code style enforcement and can operate in multiple modes:

| Mode | Description | Behavior |
|------|-------------|----------|
| Display | Default mode | Prints formatted code to stdout |
| Save | `--save` flag | Writes formatted code back to source files |
| Check | `--check` flag | Validates formatting and returns exit code |

The formatter integrates with the dotfile system to load project-specific formatting preferences, allowing command-line options to override configuration file settings.

**Sources:** [crates/cli/src/main.rs:114-148](), [crates/cli/src/main.rs:327-397]()

## Configuration Integration

### Source Loading Pipeline

```mermaid
graph TD
    src_paths["Source Paths"] --> dotfile_load["Dotfile::load_or_default()"]
    dotfile_load --> expanded_roots["expanded_source_roots()"]
    expanded_roots --> SourceMap["SourceMap::from_paths_recursively()"]
    SourceMap --> populate_boot["populate_boot_lib()"]
    populate_boot --> final_sources["Final SourceMap"]
```

The `load_sources()` function demonstrates the integration between CLI arguments, dotfile configuration, and the compiler's source management system. It automatically discovers source roots through dotfile configuration and populates the boot library containing intrinsic functions.

**Sources:** [crates/cli/src/main.rs:399-413]()

### Warning System

The CLI implements a flexible warning system through the `WarnOn` enum and diagnostic passes:

```mermaid
graph LR
    WarnOn["WarnOn enum"] --> unused_locals["UnusedLocals"]
    unused_locals --> DiagnosticPass["DiagnosticPass trait"]
    DiagnosticPass --> CompilationBuilder["Compilation::builder()"]
    CompilationBuilder --> diagnostics_output["Diagnostic Output"]
```

Currently supported warnings:
- `unused_locals` - Detects unused local variables

The warning level system supports `pedantic` and `warning` levels, mapping to the compiler's `DiagnosticLevel` system.

**Sources:** [crates/cli/src/main.rs:150-199]()

## Error Handling and Diagnostics

The CLI provides comprehensive error handling through the `Diagnostics` system:

| Error Type | Handling | Exit Code |
|------------|----------|-----------|
| Compilation Errors | Display diagnostics, log failure | `FAILURE` |
| I/O Errors | Propagate as `anyhow::Error` | N/A |
| Format Errors | Display per-file errors | `FAILURE` |

The diagnostic system supports filtering by severity level and provides rich error reporting with source location information. All diagnostic output goes through the `dump()` method which formats errors with source context.

**Sources:** [crates/cli/src/main.rs:238-250](), [crates/compiler/api/src/lib.rs:119-143]()

### Logging Configuration

The CLI uses the `fern` crate for structured logging with colored output:

```rust
let colors = fern::colors::ColoredLevelConfig::default();
fern::Dispatch::new()
    .format(move |out, message, record| {
        let level = colors.color(record.level());
        out.finish(format_args!("[{level}] {message}"));
    })
    .chain(std::io::stdout())
    .apply()?;
```

This provides consistent formatting across all CLI operations with level-based color coding for improved readability.

**Sources:** [crates/cli/src/main.rs:202-209]()

---

# Page: SCC CLI

# SCC CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)

</details>



The SCC CLI system provides compatibility with CD Projekt's original Script Compiler Collection (SCC) tooling while leveraging the modern REDscript compiler infrastructure. This system includes both a command-line interface (`scc-cli`) and a C API (`scc` C API) that external tools can integrate with, maintaining backward compatibility with existing workflows.

For information about the main REDscript CLI tool, see [REDscript CLI](#3.1). For details about the underlying compiler implementation, see [Compiler API](#4.1).

## Architecture Overview

The SCC system is built around a shared library architecture that provides both CLI and programmatic access to compilation functionality:

**SCC System Architecture**
```mermaid
graph TB
    subgraph "External Tools"
        CdProjekt["CD Projekt Tools"]
        ThirdParty["Third-party Integrations"]
    end
    
    subgraph "SCC Interfaces"
        SccCli["scc-cli"]
        SccCapi["scc C API"]
    end
    
    subgraph "Shared Implementation"
        SccShared["scc-shared Library"]
        SccLib["scc_lib.dll/dylib/so"]
    end
    
    subgraph "REDscript Compiler"
        CompilerApi["compiler-api"]
        Frontend["compiler-frontend"]
        Backend["compiler-backend"]
    end
    
    CdProjekt --> SccCli
    ThirdParty --> SccCapi
    
    SccCli --> SccShared
    SccCapi --> SccLib
    SccLib --> SccShared
    
    SccShared --> CompilerApi
    CompilerApi --> Frontend
    CompilerApi --> Backend
    
    style SccCli fill:#e1f5fe
    style SccCapi fill:#f3e5f5
    style SccShared fill:#fff3e0
```

Sources: [crates/scc/cli/src/capi.rs:1-40]()

## CLI Interface

The `scc-cli` provides a command-line interface that mimics the original CD Projekt SCC tool's argument structure and behavior. The CLI supports comprehensive argument parsing with special handling for malformed command lines that may occur in existing tooling.

**SCC CLI Argument Processing**
```mermaid
flowchart TD
    EnvArgs["Environment Arguments"] --> FixedArgs["fixed_args()"]
    FixedArgs --> ArgParser["arg_parser()"]
    
    subgraph "Argument Types"
        NamedArg["Named Arguments<br/>-compile path<br/>-threads 4"]
        FlagArg["Flag Arguments<br/>-optimize<br/>-no-debug"]
        PositionalArg["Positional Arguments<br/>cache_file.redscripts"]
    end
    
    ArgParser --> NamedArg
    ArgParser --> FlagArg  
    ArgParser --> PositionalArg
    
    subgraph "Configuration Fields"
        ScriptsDir["scripts_dir: PathBuf"]
        Optimize["optimize: bool"]
        Threads["threads: u8"]
        CacheFile["cache_file: Option<PathBuf>"]
        NoDebug["no_debug: bool"]
    end
    
    NamedArg --> ScriptsDir
    FlagArg --> Optimize
    NamedArg --> Threads
    PositionalArg --> CacheFile
    FlagArg --> NoDebug
```

### Supported Arguments

The CLI supports the following argument categories:

| Argument | Type | Purpose |
|----------|------|---------|
| `-compile` | Named | Specifies the scripts directory to compile |
| `-threads` | Named | Sets the number of compilation threads |
| `-compilePathsFile` | Named | Provides a file listing script paths |
| `-profile` | Named | Controls profiling (on/off) |
| `-optimize` | Flag | Enables optimization |
| `-no-testonly` | Flag | Excludes test-only code |
| `-no-breakpoint` | Flag | Disables breakpoint generation |
| `-no-exec` | Flag | Disables execution |
| `-no-debug` | Flag | Disables debug information |
| `-Wnone` | Flag | Suppresses warnings |

Sources: [crates/scc/cli/src/arguments.rs:22-90](), [crates/scc/cli/src/arguments.rs:46-72]()

### Argument Parsing Resilience

The CLI includes special handling for malformed arguments that may occur when integrating with existing CD Projekt tooling. The `fixed_args` function repairs broken argument structures:

```
Input:  ["-compile", "path\" broken", "args -optimize"]
Output: ["-compile", "path", "broken args", "-optimize"]
```

Sources: [crates/scc/cli/src/arguments.rs:92-121](), [crates/scc/cli/src/arguments.rs:250-279]()

## C API Interface

The SCC C API provides a stable Application Binary Interface (ABI) for external tools to integrate compilation functionality. The API is loaded dynamically from a shared library and maintains backward compatibility.

**C API Function Categories**
```mermaid
graph TB
    subgraph "Settings Management"
        SettingsNew["scc_settings_new"]
        SettingsSetCache["scc_settings_set_custom_cache_file"]
        SettingsAddPath["scc_settings_add_script_path"]
        SettingsDisablePopup["scc_settings_disable_error_popup"]
    end
    
    subgraph "Type Registration"
        RegisterNeverRef["scc_settings_register_never_ref_type"]
        RegisterMixedRef["scc_settings_register_mixed_ref_type"]
    end
    
    subgraph "Compilation"
        Compile["scc_compile"]
        GetSuccess["scc_get_success"]
        CopyError["scc_copy_error"]
        FreeResult["scc_free_result"]
    end
    
    subgraph "Source Reference Analysis"
        GetSourceRef["scc_output_get_source_ref"]
        SourceRefCount["scc_output_source_ref_count"]
        SourceRefType["scc_source_ref_type"]
        SourceRefName["scc_source_ref_name"]
        SourceRefPath["scc_source_ref_path"]
        SourceRefLine["scc_source_ref_line"]
    end
    
    SettingsNew --> Compile
    Compile --> GetSuccess
    Compile --> CopyError
    GetSuccess --> GetSourceRef
    GetSourceRef --> SourceRefType
```

### Core API Types

The C API defines several opaque handle types and data structures:

| Type | Purpose |
|------|---------|
| `SccSettings` | Configuration handle for compilation settings |
| `SccResult` | Result handle containing compilation outcome |
| `SccOutput` | Success result containing compilation artifacts |
| `SccSourceRef` | Reference to a source code element |
| `StrWithLen` | String with explicit length for C interop |

### Source Reference Types

The API provides detailed source code analysis through reference types:

```
SCC_SOURCE_REF_TYPE_UNDEFINED = 0
SCC_SOURCE_REF_TYPE_CLASS     = 1  
SCC_SOURCE_REF_TYPE_FIELD     = 2
SCC_SOURCE_REF_TYPE_FUNCTION  = 3
SCC_SOURCE_REF_TYPE_ENUM      = 4
```

Sources: [crates/scc/cli/src/capi.rs:18-38](), [crates/scc/cli/src/capi.rs:132-137]()

## Shared Library Loading

The C API implementation dynamically loads the appropriate shared library based on the target platform:

| Platform | Library Name |
|----------|--------------|
| Windows | `scc_lib.dll` |
| macOS | `libscc_lib.dylib` |
| Linux | `libscc_lib.so` |

The library is located relative to the current executable path, enabling portable deployment alongside the CLI tools.

**Dynamic Library Loading Process**
```mermaid
sequenceDiagram
    participant CLI as "scc-cli"
    participant Loader as "capi::load()"
    participant FS as "File System"
    participant Lib as "scc_lib"
    
    CLI->>Loader: load()
    Loader->>FS: get current_exe path
    FS-->>Loader: executable path
    Loader->>FS: construct library path
    Loader->>Lib: Library::load()
    Lib-->>Loader: loaded library
    Loader->>Lib: resolve symbols
    Lib-->>Loader: function pointers
    Loader-->>CLI: SccApi struct
```

Sources: [crates/scc/cli/src/capi.rs:6-40]()

## API Stability Guarantees

The C API maintains strict backward compatibility through comprehensive testing of function signatures and data structure layouts. The API ensures that:

- Function signatures cannot change (verified at compile time)
- Data structure sizes and field offsets remain stable
- Enum values maintain consistent numeric assignments

This stability is enforced through automated tests that verify the binary interface:

```rust
assert_eq!(mem::size_of::<StrWithLen>(), 16);
assert_eq!(mem::offset_of!(StrWithLen, str_), 0);
assert_eq!(mem::offset_of!(StrWithLen, len), 8);
```

Sources: [crates/scc/cli/src/capi.rs:50-138](), [crates/scc/cli/src/capi.rs:126-137]()

---

# Page: Compiler Components

# Compiler Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



This document provides an overview of the main compiler subsystems and their interactions within the REDscript toolchain. It covers the unified compiler API, frontend processing stages, backend code generation, and the data flow between these components.

For detailed information about specific compilation stages, see [Compiler Frontend](#4.2) and [Compiler Backend](#4.3). For the programmatic interface to these components, see [Compiler API](#4.1).

## Architecture Overview

The REDscript compiler is organized into a layered architecture with clear separation between frontend analysis, backend code generation, and user-facing APIs. The system processes REDscript source code through multiple stages to produce executable bytecode.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["redscript-cli"]
        SCC["scc-cli / scc C API"]
    end
    
    subgraph "Compiler API Layer"
        CompAPI["Compilation struct"]
        Diagnostics["Diagnostics system"]
        SourceMap["SourceMap"]
    end
    
    subgraph "Frontend Components"
        Parser["parser::parse_modules"]
        NameRes["NameResolution"]
        TypeInf["TypeInference"]
        Lower["Lower"]
        Symbols["Symbols"]
    end
    
    subgraph "Backend Components"
        Mono["Monomorphizer"]
        Assemble["Bytecode Assembly"]
        Bundle["ScriptBundle"]
    end
    
    subgraph "Supporting Systems"
        TypeInt["TypeInterner"]
        Eval["Evaluator"]
        IR["IR (Intermediate Representation)"]
    end
    
    CLI --> CompAPI
    SCC --> CompAPI
    CompAPI --> Parser
    CompAPI --> NameRes
    CompAPI --> TypeInf
    CompAPI --> Mono
    
    Parser --> NameRes
    NameRes --> TypeInf
    TypeInf --> Lower
    Lower --> IR
    IR --> Mono
    Mono --> Assemble
    Assemble --> Bundle
    
    NameRes --> Symbols
    TypeInf --> Symbols
    Lower --> Symbols
    Symbols --> TypeInt
    NameRes --> Eval
```

Sources: [crates/compiler/api/src/lib.rs:24-109](), [crates/compiler/frontend/src/lib.rs:38-82](), [crates/cli/src/main.rs:231-250](), [crates/scc/shared/src/lib.rs:84-92]()

## Compilation Pipeline

The compilation process flows through distinct stages, each transforming the representation of the code while building up semantic information.

```mermaid
flowchart TD
    Source["REDscript Source Files"] --> Parse["parse_modules()"]
    Parse --> AST["ast::SourceModule"]
    
    AST --> NameResStage["NameResolution::new()"]
    NameResStage --> ResolutionScope["populate_globals()"]
    ResolutionScope --> InferStage["TypeInference::new()"]
    
    subgraph "Frontend Processing"
        InferStage --> Methods["Process Methods"]
        InferStage --> Fields["Process Fields"] 
        InferStage --> Functions["Process Functions"]
        Methods --> LowerFunc["Lower::function()"]
        Fields --> LowerConst["Lower::constant()"]
        Functions --> LowerFunc
        LowerFunc --> IRBlock["ir::Block"]
        LowerConst --> IRConst["ir::Const"]
    end
    
    subgraph "Backend Processing"
        IRBlock --> MonoStage["monomorphize()"]
        IRConst --> MonoStage
        MonoStage --> BytecodeGen["Bytecode Generation"]
        BytecodeGen --> FinalBundle["ScriptBundle output"]
    end
    
    subgraph "Symbol Management"
        SymbolTable["Symbols<'ctx>"]
        TypeDefs["TypeDef entries"]
        FuncDefs["Function entries"]
        SymbolTable --> TypeDefs
        SymbolTable --> FuncDefs
    end
    
    NameResStage --> SymbolTable
    InferStage --> SymbolTable
    LowerFunc --> SymbolTable
```

Sources: [crates/compiler/frontend/src/lib.rs:38-82](), [crates/compiler/frontend/src/stages/infer.rs:32-212](), [crates/compiler/frontend/src/lower.rs:68-88]()

## Core Data Structures

The compiler operates on several key data structures that represent different stages of the compilation process and maintain semantic information throughout.

| Component | Purpose | Key Types | Location |
|-----------|---------|-----------|----------|
| **Symbols** | Symbol table and type definitions | `Symbols<'ctx>`, `TypeDef`, `Aggregate` | [frontend/src/symbols/]() |
| **AST** | Source code representation | `ast::SourceModule`, `ast::SourceExpr` | [ast crate]() |
| **IR** | Intermediate representation | `ir::Block`, `ir::Expr`, `ir::Stmt` | [frontend/src/ir/]() |
| **Type System** | Type inference and checking | `PolyType`, `TypeApp`, `TypeInterner` | [frontend/src/types/]() |
| **Diagnostics** | Error and warning reporting | `Diagnostic`, `CompileErrorReporter` | [frontend/src/diagnostic/]() |

## Component Interactions

The following diagram shows the key interactions between compiler components during a typical compilation:

```mermaid
sequenceDiagram
    participant API as "Compilation API"
    participant Parser as "Parser"
    participant NameRes as "NameResolution"
    participant TypeInf as "TypeInference" 
    participant Lower as "Lower"
    participant Backend as "Backend"
    
    API->>Parser: parse_files(sources)
    Parser-->>API: Vec<ast::SourceModule>
    
    API->>NameRes: NameResolution::new(modules, symbols)
    NameRes->>NameRes: populate_globals()
    NameRes-->>API: TypeInference stage
    
    API->>TypeInf: progress().finish()
    TypeInf->>Lower: Lower::function() for each function
    Lower-->>TypeInf: LoweredFunction
    TypeInf-->>API: LoweredCompilationUnit
    
    API->>Backend: monomorphize(unit, symbols)
    Backend-->>API: Updated ScriptBundle
    
    API->>API: flush() to file
```

Sources: [crates/compiler/api/src/lib.rs:46-92](), [crates/compiler/frontend/src/stages/infer.rs:32-212](), [crates/compiler/frontend/src/stages/resolution.rs:287-385]()

## Frontend Stages

### Name Resolution
The `NameResolution` stage processes module imports, builds symbol tables, and resolves type and function references. It handles:

- Import processing and visibility rules
- Type definition registration (`TypeDef` creation)
- Method and field resolution within classes
- Free function registration

Key entry point: `NameResolution::new()` in [crates/compiler/frontend/src/stages/resolution.rs:54-74]()

### Type Inference
The `TypeInference` stage performs semantic analysis and type checking:

- Polymorphic type inference using `PolyType`
- Constraint solving for generic types
- Method signature validation
- Type compatibility checking

Key entry point: `TypeInference::finish()` in [crates/compiler/frontend/src/stages/infer.rs:32-212]()

### Lowering
The `Lower` component transforms AST into intermediate representation:

- Expression lowering with type coercion
- Control flow analysis
- Local variable management
- Closure capture analysis

Key entry point: `Lower::function()` in [crates/compiler/frontend/src/lower.rs:68-88]()

Sources: [crates/compiler/frontend/src/stages/resolution.rs:54-74](), [crates/compiler/frontend/src/stages/infer.rs:32-212](), [crates/compiler/frontend/src/lower.rs:68-88]()

## Backend Processing

The backend takes the lowered IR and generates final bytecode through:

### Monomorphization
Specializes generic types and functions for concrete usage:
- Resolves type parameters to concrete types
- Generates specialized function instances
- Eliminates polymorphic constructs

### Bytecode Assembly  
Translates IR to REDengine bytecode:
- Instruction generation
- Local variable allocation
- Control flow encoding
- Constant pool management

The backend is invoked through `PoolMappings::into_monomorphizer()` as shown in [crates/scc/shared/src/lib.rs:78-92]().

Sources: [crates/scc/shared/src/lib.rs:78-92](), [crates/compiler/backend/tests/bytecode.rs:44-48]()

## Error Handling and Diagnostics

The compiler uses a comprehensive diagnostic system for error reporting:

```mermaid
graph TB
    subgraph "Error Sources"
        ParseErr["Parse Errors"]
        NameErr["Name Resolution Errors"] 
        TypeErr["Type Errors"]
        LowerErr["Lowering Errors"]
        BackendErr["Backend Errors"]
    end
    
    subgraph "Diagnostic System"
        Reporter["CompileErrorReporter"]
        Diagnostic["Diagnostic<'ctx>"]
        Level["DiagnosticLevel"]
    end
    
    subgraph "Output"
        Display["Error Display"]
        Filtering["DiagnosticFilter"]
        Logging["log::error!/log::warn!"]
    end
    
    ParseErr --> Reporter
    NameErr --> Reporter
    TypeErr --> Reporter
    LowerErr --> Reporter
    BackendErr --> Reporter
    
    Reporter --> Diagnostic
    Diagnostic --> Level
    Level --> Filtering
    Filtering --> Display
    Display --> Logging
```

The diagnostic system supports different severity levels and filtering, with output formatting that includes source location information.

Sources: [crates/compiler/api/src/lib.rs:111-148](), [crates/compiler/frontend/src/diagnostic/](), [crates/cli/src/main.rs:244-246]()

---

# Page: Compiler API

# Compiler API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



The Compiler API provides a unified, high-level interface for compilation operations in the REDscript toolchain. It abstracts the complex interaction between frontend (parsing, type checking) and backend (code generation) components, providing a builder-pattern interface for configuring and executing compilation tasks. For details about the underlying frontend processing, see [Compiler Frontend](#4.2). For backend code generation details, see [Compiler Backend](#4.3).

## Core Components

### Compilation Builder

The primary entry point is the `Compilation` struct, which uses a builder pattern for configuration and execution. The builder allows setting various compilation parameters before executing the compilation process.

```mermaid
graph TD
    CompilationBuilder["Compilation::builder()"] --> SetBundle["bundle(&[u8])"]
    SetBundle --> SetSources["sources(&SourceMap)"]
    SetSources --> SetInterner["type_interner(&TypeInterner)"]
    SetInterner --> SetFlags["type_flags(TypeFlags)"]
    SetFlags --> SetDiagnostics["diagnostics(&[DiagnosticPass])"]
    SetDiagnostics --> SetLevel["fatal_diagnostic_level(DiagnosticLevel)"]
    SetLevel --> Compile["compile()"]
    Compile --> CompilationResult["Result<Compilation, Error>"]
    
    CompilationResult --> AccessSymbols["symbols()"]
    CompilationResult --> AccessUnit["unit()"]
    CompilationResult --> AccessBundle["bundle()"]
    CompilationResult --> AccessDiagnostics["diagnostics()"]
    CompilationResult --> Flush["flush(path)"]
```

**API Structure and Builder Pattern**

Sources: [crates/compiler/api/src/lib.rs:24-65](), [crates/compiler/api/src/lib.rs:34-109]()

### Diagnostic System

The API provides comprehensive diagnostic reporting through the `Diagnostics` wrapper, which collects and manages compilation errors, warnings, and other messages throughout the compilation process.

```mermaid
graph TD
    CompileErrorReporter["CompileErrorReporter"] --> DiagnosticCollection["Vec<Diagnostic>"]
    DiagnosticCollection --> DiagnosticsWrapper["Diagnostics<'ctx>"]
    
    DiagnosticsWrapper --> HasFatalErrors["has_fatal_errors()"]
    DiagnosticsWrapper --> DumpDiagnostics["dump()"]
    DiagnosticsWrapper --> IterateDiagnostics["IntoIterator"]
    
    DiagnosticFilter["DiagnosticFilter"] --> FilterMinimum["Minimum(DiagnosticLevel)"]
    DiagnosticFilter --> FilterPredicate["Predicate(Box<dyn Fn>)"]
    
    DumpDiagnostics --> DiagnosticFilter
```

**Diagnostic Management and Filtering**

The diagnostic system supports multiple filtering strategies and severity levels, allowing fine-grained control over which messages are reported to users.

Sources: [crates/compiler/api/src/lib.rs:111-204]()

## Compilation Process Flow

The compilation process orchestrates multiple stages through the API, from parsing source files to generating final bytecode bundles.

```mermaid
flowchart TD
    InputBundle["ScriptBundle (input)"] --> LoadInputs["CompilationInputs::load()"]
    SourceMap["SourceMap"] --> ParseSources["infer_from_sources()"]
    TypeInterner["TypeInterner"] --> LoadInputs
    TypeFlags["TypeFlags"] --> LoadInputs
    
    LoadInputs --> Symbols["Symbols<'ctx>"]
    LoadInputs --> PoolMappings["PoolMappings<'ctx>"]
    
    ParseSources --> LoweredUnit["LoweredCompilationUnit<'ctx>"]
    ParseSources --> UpdatedSymbols["Symbols<'ctx> (updated)"]
    
    DiagnosticPasses["&[DiagnosticPass]"] --> RunDiagnostics["unit.run_diagnostics()"]
    LoweredUnit --> RunDiagnostics
    
    RunDiagnostics --> DiagnosticsVec["Vec<Diagnostic<'ctx>>"]
    DiagnosticsVec --> SortedDiagnostics["Diagnostics<'ctx>"]
    
    CompilationStruct["Compilation<'ctx>"] --> CheckFatalErrors["has_fatal_errors()"]
    CheckFatalErrors -->|"No Fatal Errors"| Monomorphize["monomorphizer.monomorphize()"]
    CheckFatalErrors -->|"Fatal Errors"| CompilationError["FlushError::CompilationErrors"]
    
    Monomorphize --> OutputBundle["ScriptBundle (output)"]
    OutputBundle --> SaveBundle["bundle.save()"]
```

**Complete Compilation Pipeline Through API**

Sources: [crates/compiler/api/src/lib.rs:38-92](), [crates/compiler/frontend/src/lib.rs:38-48]()

## Error Handling

The API defines specific error types for different failure modes during compilation and output generation.

| Error Type | Description | When It Occurs |
|------------|-------------|----------------|
| `Error::Pool` | Pool initialization errors | Loading input bundle fails |
| `Error::Decoding` | Binary deserialization errors | Malformed input bundle |
| `FlushError::CompilationErrors` | Fatal diagnostic errors | Type errors, parse errors exceed threshold |
| `FlushError::Assemble` | Code generation errors | Backend assembly failures |
| `FlushError::Write` | File system errors | Cannot write output file |

Sources: [crates/compiler/api/src/lib.rs:206-228](), [crates/compiler/api/src/lib.rs:67-92]()

## Integration with CLI Tools

### Main CLI Integration

The primary `redscript-cli` tool uses the Compiler API for its compile and lint commands, demonstrating the typical usage pattern.

```mermaid
graph TD
    CLIArgs["CompileOpts/LintOpts"] --> LoadBundle["Map::open(bundle)"]
    CLIArgs --> LoadSources["load_sources(src)"]
    CLIArgs --> CreateInterner["TypeInterner::default()"]
    CLIArgs --> ConfigurePasses["opts.warn_on → DiagnosticPass"]
    
    LoadBundle --> CompilerBuilder["Compilation::builder()"]
    LoadSources --> CompilerBuilder
    CreateInterner --> CompilerBuilder
    ConfigurePasses --> CompilerBuilder
    
    CompilerBuilder --> CompileResult["compile()"]
    CompileResult --> FlushOperation["flush(output)"]
    FlushOperation --> HandleResult["match result"]
    
    HandleResult --> Success["Ok((symbols, diagnostics))"]
    HandleResult --> CompilationFailure["Err(FlushError::CompilationErrors)"]
    HandleResult --> OtherError["Err(other)"]
    
    Success --> DumpSuccess["diagnostics.dump()"]
    CompilationFailure --> DumpFailure["diagnostics.dump()"]
    OtherError --> BailError["anyhow::bail!()"]
```

**CLI Tool Integration Pattern**

Sources: [crates/cli/src/main.rs:221-283]()

### SCC CLI Integration

The SCC tools provide additional caching and error reporting capabilities while using the same core Compiler API.

```mermaid
graph TD
    SccSettings["SccSettings"] --> PrepareCache["prepare_input_cache()"]
    SccSettings --> LoadSources["SourceMap::from_paths_recursively()"]
    SccSettings --> ConfigureFlags["type_flags()"]
    
    PrepareCache --> InputFile["PathBuf (input)"]
    LoadSources --> SourceMapResult["SourceMap"]
    SourceMapResult --> PopulateBootLib["sources.populate_boot_lib()"]
    
    InputFile --> OpenMmap["Map::open()"]
    OpenMmap --> CompilerBuilder["Compilation::builder()"]
    PopulateBootLib --> CompilerBuilder
    ConfigureFlags --> CompilerBuilder
    
    CompilerBuilder --> CompileAndFlush["compile().flush()"]
    CompileAndFlush --> HandleSccResult["match result"]
    
    HandleSccResult --> SccSuccess["extract_refs(symbols)"]
    HandleSccResult --> SccFailure["CompilationFailure::new()"]
    HandleSccResult --> PermissionError["PermissionDenied handling"]
    
    SccSuccess --> UpdateTimestamp["CompileTimestamp::write()"]
    SccSuccess --> SccOutput["SccOutput::new()"]
```

**SCC Integration with Enhanced Features**

Sources: [crates/scc/shared/src/lib.rs:31-120]()

## Diagnostic Pass System

The API supports pluggable diagnostic passes that can analyze the compiled code and report additional warnings or errors.

```mermaid
graph TD
    DiagnosticPass["trait DiagnosticPass"] --> UnusedLocals["UnusedLocals"]
    DiagnosticPass --> CustomPasses["Custom Diagnostic Passes"]
    
    CompilationUnit["LoweredCompilationUnit"] --> RunDiagnostics["unit.run_diagnostics()"]
    DiagnosticPasses["&[&dyn DiagnosticPass]"] --> RunDiagnostics
    CompileErrorReporter["CompileErrorReporter"] --> RunDiagnostics
    
    RunDiagnostics --> VisitFunctions["pass.run(func, reporter)"]
    VisitFunctions --> AnalyzeFunctionBody["Visitor pattern analysis"]
    AnalyzeFunctionBody --> ReportIssues["reporter.report(diagnostic)"]
    
    CLIConfiguration["CLI --warn-on flags"] --> SelectPasses["WarnOn::to_pass()"]
    SelectPasses --> PassesArray["Vec<&dyn DiagnosticPass>"]
    PassesArray --> CompilerBuilder["Compilation::builder().diagnostics()"]
```

**Pluggable Diagnostic Pass Architecture**

Sources: [crates/compiler/frontend/src/diagnostic/pass.rs:1-10](), [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs:8-20](), [crates/cli/src/main.rs:225-229]()

## Testing Integration

The API is designed to be easily testable, as demonstrated in the backend tests that use it to compile test cases and verify bytecode generation.

Sources: [crates/compiler/backend/tests/bytecode.rs:15-50](), [crates/compiler/api/src/lib.rs:230-241]()

---

# Page: Compiler Frontend

# Compiler Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/compiler/frontend/src/stages/resolution/derive_new.rs](crates/compiler/frontend/src/stages/resolution/derive_new.rs)
- [crates/compiler/frontend/src/symbols.rs](crates/compiler/frontend/src/symbols.rs)
- [crates/io/src/index.rs](crates/io/src/index.rs)
- [crates/syntax/ast/src/ast.rs](crates/syntax/ast/src/ast.rs)

</details>



The compiler frontend handles the analysis phase of compilation, transforming REDscript source code through several stages from parsing to intermediate representation. For information about the backend code generation, see [Compiler Backend](#4.3). For details about the unified programming interface, see [Compiler API](#4.1).

## Purpose and Scope

The frontend performs semantic analysis of REDscript source code, including name resolution, type inference, and lowering to intermediate representation. It operates on the Abstract Syntax Tree produced by the parser and outputs typed intermediate representation suitable for backend processing.

## Architecture Overview

The frontend implements a multi-stage compilation pipeline that processes source modules through distinct phases:

```mermaid
flowchart TD
    AST["Abstract Syntax Tree"] --> NameRes["NameResolution"]
    NameRes --> TypeInf["TypeInference"] 
    TypeInf --> Lower["Lower"]
    Lower --> IR["Intermediate Representation"]
    
    subgraph "Symbol Management"
        Symbols["Symbols"]
        TypeDefs["Type Definitions"]
        Methods["Method Tables"]
        Fields["Field Maps"]
    end
    
    NameRes --> Symbols
    TypeInf --> Symbols
    Lower --> Symbols
    
    Symbols --> TypeDefs
    Symbols --> Methods
    Symbols --> Fields
```

**Frontend Processing Stages**
Sources: [crates/compiler/frontend/src/stages/resolution.rs:44-86](), [crates/compiler/frontend/src/stages/infer.rs:21-35](), [crates/compiler/frontend/src/lower.rs:31-62]()

## Main Components

### NameResolution Stage

The `NameResolution` class processes source modules and constructs the symbol table. It handles module imports, type definitions, function declarations, and builds the foundation for type checking.

```mermaid
classDiagram
    class NameResolution {
        -modules: HashMap~Path, Vec~ResolutionStageModule~~
        -symbols: Symbols
        -module_map: ModuleMap
        -evaluator: Evaluator
        +new()
        +add_module()
        +populate_globals()
        +progress()
    }
    
    class ResolutionStageModule {
        +imports: Vec~ParsedImport~
        +classes: Vec~ParsedAggregate~
        +structs: Vec~ParsedAggregate~
        +functions: Vec~ParsedFunction~
        +enums: Vec~ParsedEnum~
        +lets: Vec~ParsedLet~
    }
    
    class ModuleMap {
        +add_type()
        +add_function()
        +visit_import()
        +exports()
    }
    
    NameResolution --> ResolutionStageModule
    NameResolution --> ModuleMap
```

**Name Resolution Processing**
Sources: [crates/compiler/frontend/src/stages/resolution.rs:45-52](), [crates/compiler/frontend/src/stages/resolution.rs:76-264]()

### TypeInference Stage

The `TypeInference` class performs type checking, constraint solving, and prepares for code lowering. It operates on the symbol table built by name resolution.

```mermaid
classDiagram
    class TypeInference {
        -modules: Vec~InferStageModule~
        -symbols: Symbols
        +new()
        +finish()
    }
    
    class InferStageModule {
        +type_scope: IndexMap~str, TypeRef~
        +func_scope: IndexMap~str, FreeFunctionIndexes~
        +classes: Vec~ClassItem~
        +enums: Vec~TypeId~
        +functions: Vec~FuncItemKind~
        +fields: Vec~FieldItem~
    }
    
    class LoweredCompilationUnit {
        +classes: IndexMap~TypeId, LoweredClass~
        +functions: IndexMap~FreeFunctionIndex, LoweredFunction~
        +added_methods: IndexMap~MethodId, LoweredFunction~
        +method_replacements: IndexMap~MethodId, LoweredFunction~
    }
    
    TypeInference --> InferStageModule
    TypeInference --> LoweredCompilationUnit
```

**Type Inference and Lowering**
Sources: [crates/compiler/frontend/src/stages/infer.rs:21-29](), [crates/compiler/frontend/src/stages/infer.rs:31-212](), [crates/compiler/frontend/src/stages/infer.rs:433-445]()

### Lowering Stage

The `Lower` class converts typed AST nodes into intermediate representation, handling expression lowering, pattern matching, and control flow constructs.

```mermaid
classDiagram
    class Lower {
        -locals: Locals
        -return_type: PolyType
        -captures: IndexSet~Capture~
        -stmt_prefix: Vec~Vec~ir_Stmt~~
        -symbols: Symbols
        -reporter: LowerReporter
        +function()
        +constant()
        +lower_expr_with()
        +lower_block()
        +lower_stmt()
    }
    
    class LowerOutput {
        +locals: Vec~ir_LocalInfo~
        +captures: IndexSet~Capture~
    }
    
    class Env {
        +types: TypeEnv
        +funcs: ScopedMap~str, FreeFunctionIndexes~
        +define_local()
        +introduce_scope()
    }
    
    Lower --> LowerOutput
    Lower --> Env
```

**Expression and Statement Lowering**
Sources: [crates/compiler/frontend/src/lower.rs:32-40](), [crates/compiler/frontend/src/lower.rs:68-88](), [crates/compiler/frontend/src/lower.rs:162-178]()

## Symbol Management

The frontend maintains a comprehensive symbol table through the `Symbols` class, which tracks type definitions, function signatures, and program structure.

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `TypeDef` | Type schema and parameters | Schema access, parameter iteration |
| `Aggregate` | Class/struct definitions | Field/method lookup, inheritance |
| `Method` | Function within types | Signature access, overload resolution |
| `FreeFunction` | Module-level functions | Type checking, intrinsic handling |

```mermaid
classDiagram
    class Symbols {
        -types: HashMap~TypeId, TypeDef~
        -free_funcs: FreeFunctionMap
        +get_type()
        +add_type()
        +get_method()
        +query_methods_by_name()
        +base_iter()
    }
    
    class TypeDef {
        -params: Box~CtxVar~
        -schema: TypeSchema
        -doc: Box~str~
        +params()
        +schema()
        +vars()
    }
    
    class TypeSchema {
        <<enumeration>>
        Aggregate
        Enum  
        Primitive
    }
    
    Symbols --> TypeDef
    TypeDef --> TypeSchema
```

**Symbol Table Organization**
Sources: [crates/compiler/frontend/src/symbols.rs:20-23](), [crates/compiler/frontend/src/symbols.rs:304-364](), [crates/compiler/frontend/src/symbols.rs:366-401]()

## Processing Flow

The frontend processes compilation units through a deterministic sequence of operations:

```mermaid
sequenceDiagram
    participant Parser as "syntax-parser"
    participant NameRes as "NameResolution"
    participant TypeInf as "TypeInference"  
    participant Lower as "Lower"
    participant Backend as "compiler-backend"
    
    Parser->>NameRes: AST modules
    NameRes->>NameRes: add_module() for each
    NameRes->>NameRes: process_aggregate()
    NameRes->>NameRes: process_free_function()
    NameRes->>TypeInf: progress() -> InferStageModule[]
    TypeInf->>Lower: function() calls
    TypeInf->>Lower: constant() calls
    Lower->>Lower: lower_expr_with()
    Lower->>Lower: lower_stmt()
    TypeInf->>Backend: LoweredCompilationUnit
```

**Compilation Pipeline Flow**
Sources: [crates/compiler/frontend/src/stages/resolution.rs:287-385](), [crates/compiler/frontend/src/stages/infer.rs:36-212](), [crates/compiler/frontend/src/lower.rs:68-136]()

The frontend ensures type safety and semantic correctness before passing control to the backend for code generation. Each stage builds upon the previous one, with the symbol table serving as the central repository for program information throughout the compilation process.

---

# Page: Parsing and AST

# Parsing and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap](crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap)
- [crates/compiler/frontend/src/stages/resolution/derive_new.rs](crates/compiler/frontend/src/stages/resolution/derive_new.rs)
- [crates/compiler/frontend/src/symbols.rs](crates/compiler/frontend/src/symbols.rs)
- [crates/compiler/frontend/tests/data/inference.reds](crates/compiler/frontend/tests/data/inference.reds)
- [crates/compiler/frontend/tests/data/interpolation-error.reds](crates/compiler/frontend/tests/data/interpolation-error.reds)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@interpolation-error.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@interpolation-error.reds.snap)
- [crates/io/src/index.rs](crates/io/src/index.rs)
- [crates/syntax/ast/src/ast.rs](crates/syntax/ast/src/ast.rs)
- [crates/syntax/ast/src/span.rs](crates/syntax/ast/src/span.rs)
- [crates/syntax/ast/src/visitor.rs](crates/syntax/ast/src/visitor.rs)
- [crates/syntax/parser/src/lib.rs](crates/syntax/parser/src/lib.rs)
- [crates/syntax/parser/src/parser.rs](crates/syntax/parser/src/parser.rs)
- [crates/syntax/parser/src/parser/expr.rs](crates/syntax/parser/src/parser/expr.rs)
- [crates/syntax/parser/src/parser/item.rs](crates/syntax/parser/src/parser/item.rs)
- [crates/syntax/parser/src/parser/stmt.rs](crates/syntax/parser/src/parser/stmt.rs)

</details>



This document covers the lexical analysis, parsing, and Abstract Syntax Tree (AST) construction components of the REDscript compiler frontend. This includes tokenization of source code, recursive descent parsing using parser combinators, and the resulting AST data structures used by subsequent compilation phases.

For symbol resolution and type checking that operate on these ASTs, see [Symbol Management](#4.2.2). For the transformation of ASTs to intermediate representation, see [Lowering to IR](#4.2.4).

## Architecture Overview

The parsing system follows a traditional lexer-parser architecture using the `chumsky` parser combinator library. The process transforms REDscript source code through multiple stages into a structured AST representation.

**Parsing Pipeline Architecture**

```mermaid
flowchart TD
    Source["Source Code (.reds)"] --> Lexer["chumsky Lexer"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Recursive Descent Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    
    subgraph "Parser Components"
        Parser --> ExprParser["expr_with_span_rec()"]
        Parser --> StmtParser["stmt_rec()"] 
        Parser --> ItemParser["item_rec()"]
        Parser --> ItemDeclParser["item_decl_rec()"]
    end
    
    subgraph "AST Node Types"
        AST --> Module["Module<'src, K>"]
        AST --> ItemDecl["ItemDecl<'src, K>"]
        AST --> Expr["Expr<'src, K>"]
        AST --> Stmt["Stmt<'src, K>"]
        AST --> Type["Type<'src, K>"]
    end
    
    Lexer --> LexErrors["Lexical Errors"]
    Parser --> ParseErrors["Parse Errors"]
    LexErrors --> ErrorReporting["Error Reporting System"]
    ParseErrors --> ErrorReporting
```

Sources: [crates/syntax/parser/src/lib.rs:75-114](), [crates/syntax/parser/src/parser.rs:71-101]()

## Lexical Analysis

The lexer transforms source text into a stream of tokens using the `chumsky` parsing library. It handles REDscript's token types including keywords, identifiers, literals, and operators.

### Token Types and Processing

The lexer produces `Token<'src>` values that represent different lexical elements:

| Token Category | Examples | Purpose |
|----------------|----------|---------|
| Keywords | `func`, `class`, `if`, `while` | Language constructs |
| Identifiers | `myVariable`, `ClassName` | Names and references |
| Literals | `42`, `"string"`, `true` | Constant values |
| Operators | `+`, `==`, `->`, `=` | Operations and syntax |
| Delimiters | `{`, `}`, `(`, `)`, `;` | Structure markers |

The main lexing entry points handle different use cases:

```
lex(src: &str, file: FileId) -> ParseResult<Vec<Spanned<Token>>>
lex_with_lf_and_comments(src: &str, file: FileId) -> ParseResult<Vec<Spanned<Token>>>
```

Sources: [crates/syntax/parser/src/lib.rs:75-114]()

## Parser Structure

The parser uses recursive descent with parser combinators to construct AST nodes. The system is organized around mutually recursive parsers for different language constructs.

### Parser Organization

**Core Parser Structure**

```mermaid
flowchart TD
    subgraph "Parser Entry Points"
        ParseModule["parse_module()"]
        ParseItemDecl["parse_item_decl()"]
        ParseStmt["parse_stmt()"]
        ParseExpr["parse_expr()"]
    end
    
    subgraph "Recursive Parsers"
        ItemDeclRec["item_decl_rec()"]
        ItemRec["item_rec()"]
        StmtRec["stmt_rec()"]
        ExprRec["expr_with_span_rec()"]
        BlockRec["block_rec()"]
    end
    
    subgraph "Specialized Parsers"
        FunctionParser["function()"]
        ClassParser["aggregate()"]
        EnumParser["enum_()"]
        ImportParser["import()"]
    end
    
    ParseModule --> ItemDeclRec
    ItemDeclRec --> ItemRec
    ItemRec --> FunctionParser
    ItemRec --> ClassParser
    ItemRec --> EnumParser
    ItemRec --> ImportParser
    
    StmtRec --> ExprRec
    ExprRec --> BlockRec
    BlockRec --> StmtRec
    
    FunctionParser --> BlockRec
    FunctionParser --> ExprRec
```

The parser system uses `Recursive::declare()` to handle mutual recursion between statements, expressions, and blocks. Key parsing functions include:

- `all_parsers()` - Creates the complete parser system
- `block_stmt_expr_parsers()` - Sets up recursive parsers for blocks, statements, and expressions
- Individual parsers for language constructs like `function()`, `aggregate()`, `enum_()`

Sources: [crates/syntax/parser/src/parser.rs:71-101](), [crates/syntax/parser/src/parser/item.rs:18-55]()

### Expression Parsing

Expression parsing handles operator precedence through precedence climbing. The `expr_with_span_impl()` function implements a sophisticated expression parser supporting:

- Unary operators (`-`, `!`, `~`)
- Binary operators with precedence (`+`, `*`, `==`, `&&`, etc.)
- Member access and method calls
- Array indexing and type casting
- Ternary conditional expressions
- Lambda expressions

The precedence climbing algorithm in `climb_prec()` ensures correct operator precedence and associativity.

Sources: [crates/syntax/parser/src/parser/expr.rs:28-278](), [crates/syntax/parser/src/parser/expr.rs:280-310]()

## AST Construction

The AST uses a generic design parameterized by `AstKind` to support both span-less (`Identity`) and span-aware (`WithSpan`) variants. This enables efficient processing while preserving source location information when needed.

### AST Node Hierarchy

**Primary AST Node Types**

```mermaid
classDiagram
    class Module {
        +path: Option~Path~
        +items: Box~ItemDecl~
        +find_at(pos) QueryResult
    }
    
    class ItemDecl {
        +annotations: Vec~Annotation~
        +visibility: Option~Visibility~
        +qualifiers: ItemQualifiers
        +doc: Box~str~
        +item: Item
    }
    
    class Item {
        <<enumeration>>
        Import(Import)
        Class(Aggregate)
        Struct(Aggregate)
        Function(Function)
        Let(Field)
        Enum(Enum)
    }
    
    class Expr {
        <<enumeration>>
        Ident(str)
        Constant(Constant)
        BinOp
        Call
        Member
        Lambda
        +find_at(pos) QueryResult
    }
    
    class Stmt {
        <<enumeration>>
        Let
        Switch
        If
        While
        Return
        Expr(Expr)
    }
    
    Module --> ItemDecl
    ItemDecl --> Item
    Item --> Function
    Item --> Aggregate
    Function --> Stmt
    Stmt --> Expr
```

### Generic AST Design

The AST uses the `AstKind` trait to support different processing modes:

- `Identity`: Basic AST nodes without source spans
- `WithSpan`: Nodes paired with `Span` information for error reporting and IDE features

Key type aliases define the parameterized AST:
- `SourceModule<'src>` = `Module<'src, WithSpan>`
- `SourceExpr<'src>` = `(Expr<'src, WithSpan>, Span)`
- `ExprT<'src, K>` = `<K as AstKind>::Inner<Expr<'src, K>>`

The `unwrapped()` methods convert from `WithSpan` to `Identity` variants for efficient processing.

Sources: [crates/syntax/ast/src/ast.rs:17-43](), [crates/syntax/ast/src/ast.rs:154-164]()

### Span Information and Source Tracking

The `Span` type tracks source locations with file information:

```rust
struct Span {
    start: u32,
    end: u32, 
    file: FileId,
}
```

Spans enable precise error reporting and IDE features like go-to-definition. The `find_at()` methods provide position-based AST queries for language server functionality.

Sources: [crates/syntax/ast/src/span.rs:3-38]()

## Error Handling

The parsing system includes comprehensive error handling with recovery strategies to continue parsing after errors and provide useful diagnostics.

### Error Types and Recovery

The parser produces two main error types:

- `Error::Lex(String, Span)` - Lexical analysis errors
- `Error::Parse(String, Span)` - Parse errors with source location

Error recovery uses `chumsky`'s recovery strategies:
- `nested_delimiters()` for balanced delimiter recovery
- `via_parser()` for alternative parsing strategies
- Custom validation for semantic constraints

The `ErrorDisplay` type formats errors with source context including line numbers and highlighting.

Sources: [crates/syntax/parser/src/lib.rs:141-229]()

### Visitor Pattern for AST Traversal

The AST supports traversal through the `AstVisitor` trait, enabling various analysis passes:

```rust
trait AstVisitor<'src, K: AstKind> {
    fn visit_expr(&mut self, expr: &ExprT<'src, K>) -> Result<(), Self::Error>;
    fn visit_stmt(&mut self, stmt: &StmtT<'src, K>) -> Result<(), Self::Error>;
    fn visit_item_decl(&mut self, item: &ItemDeclT<'src, K>) -> Result<(), Self::Error>;
    // ... other visit methods
}
```

The visitor provides hooks for all AST node types and supports both pre-visit and post-visit processing through `visit_node()` and `post_visit_node()` methods.

Sources: [crates/syntax/ast/src/visitor.rs:10-366]()

---

# Page: Symbol Management

# Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/stages/resolution/derive_new.rs](crates/compiler/frontend/src/stages/resolution/derive_new.rs)
- [crates/compiler/frontend/src/symbols.rs](crates/compiler/frontend/src/symbols.rs)
- [crates/io/src/index.rs](crates/io/src/index.rs)
- [crates/syntax/ast/src/ast.rs](crates/syntax/ast/src/ast.rs)

</details>



## Purpose and Scope

Symbol Management is the compiler frontend subsystem responsible for maintaining a comprehensive catalog of all program elements - types, functions, methods, fields, and their relationships. This system transforms syntactic declarations from the AST into a semantic representation suitable for type checking, name resolution, and code generation.

For information about the AST structures that feed into symbol management, see [Parsing and AST](#4.2.1). For details on how symbols are used during type inference, see [Name Resolution and Type Inference](#4.2.3).

## Core Symbol Table Architecture

The symbol management system centers around the `Symbols` struct, which serves as the primary registry for all program elements during compilation.

```mermaid
graph TD
    Symbols["Symbols&lt;'ctx&gt;"] --> TypesMap["types: HashMap&lt;TypeId, TypeDef&gt;"]
    Symbols --> FreeFuncs["free_funcs: FreeFunctionMap"]
    
    TypesMap --> TypeDef["TypeDef&lt;'ctx&gt;"]
    TypeDef --> TypeParams["params: Box&lt;[CtxVar]&gt;"]
    TypeDef --> Schema["schema: TypeSchema"]
    TypeDef --> Documentation["doc: Box&lt;[&str]&gt;"]
    
    Schema --> Aggregate["Aggregate (classes/structs)"]
    Schema --> Enum["Enum (enumerations)"]
    Schema --> Primitive["Primitive (built-in types)"]
    
    FreeFuncs --> FreeFunction["FreeFunction&lt;'ctx&gt;"]
```

**Symbol Table Components**

Sources: [crates/compiler/frontend/src/symbols.rs:19-23](), [crates/compiler/frontend/src/symbols.rs:286-309]()

The `Symbols` struct maintains two primary collections:

| Component | Type | Purpose |
|-----------|------|---------|
| `types` | `HashMap<TypeId, TypeDef>` | Maps type identifiers to their complete definitions |
| `free_funcs` | `FreeFunctionMap` | Organizes standalone functions by name with overload support |

## Type System Representation

The symbol management system represents types through a hierarchical schema that distinguishes between different categories of types.

```mermaid
graph TB
    TypeSchema["TypeSchema&lt;'ctx&gt;"] --> AggregateSchema["Aggregate"]
    TypeSchema --> EnumSchema["Enum"] 
    TypeSchema --> PrimitiveSchema["Primitive"]
    
    AggregateSchema --> AggregateStruct["Aggregate&lt;'ctx&gt;"]
    AggregateStruct --> BaseType["base: Option&lt;TypeApp&gt;"]
    AggregateStruct --> Fields["fields: FieldMap"]
    AggregateStruct --> Methods["methods: MethodMap"]
    AggregateStruct --> Flags["flags: AggregateFlags"]
    
    EnumSchema --> EnumStruct["Enum&lt;'ctx&gt;"]
    EnumStruct --> Variants["variants: IndexMap&lt;&str, i64&gt;"]
    
    Fields --> FieldMap["FieldMap&lt;'ctx&gt;"]
    FieldMap --> Field["Field&lt;'ctx&gt;"]
    Field --> FieldType["typ: Type"]
    Field --> FieldFlags["flags: FieldFlags"]
    Field --> Properties["properties: Box&lt;[(Cow&lt;str&gt;, Cow&lt;str&gt;)]&gt;"]
```

**Type Definition Structure**

Sources: [crates/compiler/frontend/src/symbols.rs:304-364](), [crates/compiler/frontend/src/symbols.rs:366-401](), [crates/compiler/frontend/src/symbols.rs:433-516]()

Each `TypeDef` encapsulates:
- **Type Parameters**: Generic type variables with variance annotations
- **Schema**: The actual type structure (aggregate, enum, or primitive)
- **Documentation**: Associated documentation strings

**Aggregate Types** represent classes and structs with:
- **Inheritance**: Optional base type through `TypeApp`
- **Fields**: Organized through `FieldMap` with indexed access
- **Methods**: Managed via `MethodMap` supporting overloads
- **Flags**: Compilation attributes (native, abstract, final, etc.)

## Function Management

The symbol system provides sophisticated function management supporting both free functions and methods with overloading capabilities.

```mermaid
graph TD
    FunctionMap["FunctionMap&lt;N, V&gt;"] --> IndexMapStructure["map: IndexMap&lt;N, Slab&lt;V&gt;&gt;"]
    
    IndexMapStructure --> NameIndex["Name Index"]
    IndexMapStructure --> OverloadSlab["Overload Slab"]
    
    OverloadSlab --> FunctionIndex["FunctionIndex"]
    FunctionIndex --> ItemIndex["item_index: usize"]
    FunctionIndex --> OverloadIndex["overload_index: usize"]
    
    FreeFunctionMap["FreeFunctionMap"] --> QualifiedName["QualifiedName&lt;'ctx&gt;"]
    FreeFunctionMap --> FreeFunction["FreeFunction&lt;'ctx&gt;"]
    
    MethodMap["MethodMap"] --> MethodName["&str"]
    MethodMap --> Method["Method&lt;'ctx&gt;"]
    
    FunctionType["FunctionType&lt;'ctx&gt;"] --> TypeParameters["type_params: Box&lt;[CtxVar]&gt;"]
    FunctionType --> Parameters["params: Box&lt;[Param]&gt;"]
    FunctionType --> ReturnType["return_type: Type"]
```

**Function Organization**

Sources: [crates/compiler/frontend/src/symbols.rs:572-643](), [crates/compiler/frontend/src/symbols.rs:806-888](), [crates/compiler/frontend/src/symbols.rs:722-794]()

The `FunctionMap` structure enables efficient function lookup and overload resolution:

- **Two-Level Indexing**: Functions are first indexed by name, then by overload within a `Slab`
- **Stable Indices**: `FunctionIndex` provides stable references combining item and overload positions
- **Overload Support**: Multiple function signatures can exist under the same name

**Function Types** capture complete signatures including:
- **Generic Parameters**: Type variables with constraints
- **Parameter List**: Typed parameters with optional/out/const flags  
- **Return Type**: Complete return type specification

## Symbol Resolution and Access

The symbol table provides multiple access patterns optimized for different compilation phases.

```mermaid
graph LR
    SymbolLookup["Symbol Lookup Operations"] --> TypeLookup["get_type(TypeId)"]
    SymbolLookup --> FieldLookup["get_field(FieldId)"]
    SymbolLookup --> MethodLookup["get_method(MethodId)"]
    SymbolLookup --> FreeFuncLookup["get_free_function(FreeFunctionIndex)"]
    
    TypeLookup --> TypeDef["TypeDef&lt;'ctx&gt;"]
    FieldLookup --> FieldNameAndDef["(&str, &Field)"]
    MethodLookup --> MethodNameAndDef["(&str, &Method)"]
    FreeFuncLookup --> FuncNameAndDef["(&QualifiedName, &FreeFunction)"]
    
    MethodQueries["Method Queries"] --> QueryByName["query_methods_by_name(TypeId, &str)"]
    MethodQueries --> QueryAll["query_methods(TypeId)"]
    
    QueryByName --> MethodIterator["Iterator&lt;MethodEntry&gt;"]
    QueryAll --> MethodIterator
    
    InheritanceOps["Inheritance Operations"] --> BaseIter["base_iter(TypeId)"]
    InheritanceOps --> IsSubtype["is_subtype(TypeId, TypeId)"]
    InheritanceOps --> LUB["lub(TypeId, TypeId)"]
    InheritanceOps --> GLB["glb(TypeId, TypeId)"]
```

**Symbol Access Patterns**

Sources: [crates/compiler/frontend/src/symbols.rs:94-154](), [crates/compiler/frontend/src/symbols.rs:210-237](), [crates/compiler/frontend/src/symbols.rs:170-200]()

The symbol table supports several access patterns:

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `get_type` | Direct type lookup | `Option<&TypeDef>` |
| `get_field` | Field resolution by ID | `Option<(&str, &Field)>` |
| `get_method` | Method resolution by ID | `Option<(&str, &Method)>` |
| `query_methods_by_name` | Method lookup with inheritance | `Iterator<MethodEntry>` |

**Inheritance Support** includes:
- **Base Iteration**: Walking inheritance hierarchies via `base_iter`
- **Subtype Checking**: Determining type relationships with `is_subtype`
- **Type Lattice Operations**: Computing least upper bound (LUB) and greatest lower bound (GLB)

## Symbol Identification and Indexing

The symbol system uses a comprehensive indexing scheme to provide stable, typed references to program elements.

```mermaid
graph TD
    SymbolIds["Symbol Identification"] --> TypeId["TypeId&lt;'ctx&gt;"]
    SymbolIds --> MethodId["MethodId&lt;'ctx&gt;"]
    SymbolIds --> FieldId["FieldId&lt;'ctx&gt;"]
    SymbolIds --> FreeFunctionIndex["FreeFunctionIndex"]
    
    MethodId --> ParentType["parent: TypeId"]
    MethodId --> FuncIndex["index: FunctionIndex"]
    
    FieldId --> FieldParent["parent: TypeId"]
    FieldId --> FieldIndex["index: FieldIndex"]
    
    FunctionIndex --> ItemIdx["item_index: usize"]
    FunctionIndex --> OverloadIdx["overload_index: usize"]
    
    FreeFunctionIndex --> WrappedFuncIndex["FunctionIndex"]
```

**Index Types and Structure**

Sources: [crates/compiler/frontend/src/symbols.rs:646-689](), [crates/compiler/frontend/src/symbols.rs:691-720]()

The indexing system provides:

- **Hierarchical IDs**: `MethodId` and `FieldId` combine parent type with local index
- **Stable References**: Indices remain valid throughout compilation
- **Type Safety**: Each index type is specific to its symbol category
- **Efficient Access**: Direct indexing without string-based lookups

## Integration with Compilation Pipeline

Symbol management bridges the gap between syntactic analysis and semantic processing in the compiler pipeline.

```mermaid
graph TB
    AST["AST (syntax-ast)"] --> SymbolBuilder["Symbol Builder"]
    SymbolBuilder --> Symbols["Symbols&lt;'ctx&gt;"]
    
    Symbols --> NameResolution["Name Resolution"]
    Symbols --> TypeInference["Type Inference"]
    Symbols --> CodeGeneration["Code Generation"]
    
    PredefinedTypes["Predefined Types"] --> SymbolsWithDefaults["with_default_types()"]
    SymbolsWithDefaults --> PrimitiveTypes["Primitive Types (String, Int32, Bool, etc.)"]
    SymbolsWithDefaults --> GenericTypes["Generic Types (Array&lt;T&gt;, Ref&lt;T&gt;, etc.)"]
    SymbolsWithDefaults --> BaseTypes["Base Types (IScriptable)"]
    
    Symbols --> QueryInterface["Query Interface"]
    QueryInterface --> TypeChecking["Type Checking"]
    QueryInterface --> MethodResolution["Method Resolution"]
    QueryInterface --> OverloadResolution["Overload Resolution"]
```

**Pipeline Integration**

Sources: [crates/compiler/frontend/src/symbols.rs:25-92](), [crates/compiler/frontend/src/symbols.rs:240-284]()

The symbol table integrates with the compilation pipeline through:

**Initialization**: The `with_default_types` method populates the symbol table with:
- Built-in primitive types (`String`, `Int32`, `Bool`, etc.)
- Generic container types (`Array<T>`, `Ref<T>`, `Wref<T>`)
- Static array types for fixed-size arrays
- Base framework types (`IScriptable`)

**Compilation Phases**: Symbols support multiple compiler stages:
- **Name Resolution**: Converting identifiers to symbol references
- **Type Inference**: Providing type information for inference algorithms  
- **Code Generation**: Supplying metadata for bytecode emission

**Query Operations**: The symbol table provides rich querying capabilities for:
- Method lookup with inheritance traversal
- Overload resolution based on argument types
- Type relationship checking for subtyping

Sources: [crates/compiler/frontend/src/symbols.rs:1-1347](), [crates/syntax/ast/src/ast.rs:1-1531]()

---

# Page: Name Resolution and Type Inference

# Name Resolution and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/lower/error.rs](crates/compiler/frontend/src/lower/error.rs)
- [crates/compiler/frontend/src/lower/types.rs](crates/compiler/frontend/src/lower/types.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/syntax/parser/src/lexer.rs](crates/syntax/parser/src/lexer.rs)

</details>



This document covers the semantic analysis phase of the REDscript compiler frontend, specifically the name resolution and type inference processes. This stage transforms the parsed AST into a semantically analyzed representation where all identifiers are resolved to their definitions and all expressions have inferred types.

For information about the parsing and AST construction that precedes this stage, see [Parsing and AST](#4.2.1). For details about the symbol table management that supports this process, see [Symbol Management](#4.2.2). For the subsequent IR generation phase, see [Lowering to IR](#4.2.4).

## Overview

The name resolution and type inference stage consists of two main phases:

1. **Name Resolution**: Resolves all identifiers (types, functions, variables) to their definitions and builds comprehensive symbol tables
2. **Type Inference**: Infers types for all expressions, performs type checking, and solves type constraints using a polymorphic type system

## Name Resolution Process

The name resolution process is handled by the `NameResolution` struct, which processes modules in dependency order and builds symbol tables for all program entities.

### Module Processing Pipeline

```mermaid
flowchart TD
    SourceModules["Source Modules"] --> NameResolution["NameResolution::new()"]
    NameResolution --> ProcessModules["Process Each Module"]
    
    ProcessModules --> ParseItems["Parse Item Declarations"]
    ParseItems --> ProcessConditionals["process_conditionals()"]
    ProcessConditionals --> CreateStubs["Create Type Stubs"]
    
    CreateStubs --> ProcessImports["Process Import Statements"]
    ProcessImports --> ProcessAggregates["process_aggregate()"]
    ProcessAggregates --> ProcessEnums["process_enum()"]
    ProcessEnums --> ProcessFreeFunctions["process_free_function()"]
    ProcessFreeFunctions --> ProcessFreeFields["process_free_field()"]
    
    ProcessFreeFields --> TypeInference["TypeInference Stage"]
    
    subgraph "Symbol Table Population"
        CreateStubs --> ModuleMap["ModuleMap"]
        ProcessAggregates --> Symbols["Symbols<'ctx>"]
        ProcessEnums --> Symbols
        ProcessFreeFunctions --> Symbols
    end
```

**Sources**: [crates/compiler/frontend/src/stages/resolution.rs:54-385]()

### Type Resolution and Annotation Processing

The name resolution stage handles various type constructs and annotations:

| Entity Type | Processing Function | Key Responsibilities |
|-------------|-------------------|---------------------|
| Classes/Structs | `process_aggregate()` | Type parameters, inheritance, method/field resolution |
| Enums | `process_enum()` | Variant name and value validation |
| Free Functions | `process_free_function()` | Annotation processing (`@intrinsic`, `@wrapMethod`, etc.) |
| Methods | Method processing within aggregates | Visibility, overriding, static/instance resolution |

**Sources**: [crates/compiler/frontend/src/stages/resolution.rs:387-653]()

### Import and Export Resolution

```mermaid
flowchart LR
    ModuleA["Module A"] --> ImportStmt["import Module.B.*"]
    ImportStmt --> ModuleMap["ModuleMap::visit_import()"]
    ModuleMap --> TypeScope["TypeScope"]
    ModuleMap --> FuncScope["FuncScope"]
    
    ModuleB["Module B"] --> ExportTypes["Export::Type"]
    ModuleB --> ExportFunctions["Export::FreeFunction"]
    
    ExportTypes --> TypeScope
    ExportFunctions --> FuncScope
    
    TypeScope --> LocalResolver["Local Type Resolution"]
    FuncScope --> LocalResolver
```

**Sources**: [crates/compiler/frontend/src/stages/resolution.rs:320-337]()

## Type Inference System

The type inference system uses a sophisticated polymorphic type system with constraint-based solving. The core of this system is the `PolyType` enum and associated constraint solver.

### Polymorphic Type System

```mermaid
classDiagram
    class PolyType {
        +Mono(InferredType)
        +Var(Var)
        +fresh() PolyType
        +coalesce() Type
        +constrain() Result
        +lub() Result
        +glb() Result
    }
    
    class InferredType {
        +Nothing
        +Data(InferredTypeApp)
        +Ctx(InferredCtxVar)
        +constrain() Result
        +is_subtype_compatible() bool
    }
    
    class Var {
        +lower InferredType
        +upper Option~InferredType~
        +add_upper() Result
        +add_lower() Result
        +unify() Result
    }
    
    PolyType --> InferredType
    PolyType --> Var
    InferredType --> InferredTypeApp
```

**Sources**: [crates/compiler/frontend/src/lower/types.rs:264-466]()

### Type Constraint Solving

The constraint solver operates through unification and bounds propagation:

```mermaid
flowchart TD
    TypeVar["Type Variable α"] --> AddLower["add_lower(τ₁)"]
    TypeVar --> AddUpper["add_upper(τ₂)"]
    
    AddLower --> LowerBound["α ⊇ τ₁"]
    AddUpper --> UpperBound["α ⊆ τ₂"]
    
    LowerBound --> Unify["unify(α, β)"]
    UpperBound --> Unify
    
    Unify --> ConstraintCheck["τ₁ ⊆ τ₂"]
    ConstraintCheck --> Success["Unified Variable"]
    ConstraintCheck --> TypeError["TypeError::Mismatch"]
    
    subgraph "Constraint Operations"
        Constrain["constrain(α, β)"]
        LUB["lub(α, β)"]
        GLB["glb(α, β)"]
    end
    
    Constrain --> Unify
    LUB --> AddLower
    GLB --> AddUpper
```

**Sources**: [crates/compiler/frontend/src/lower/types.rs:375-425](), [crates/compiler/frontend/src/lower/types.rs:571-584]()

### Expression Type Inference

The `Lower` struct handles expression-level type inference during the lowering process:

```mermaid
flowchart TD
    Expression["AST Expression"] --> LowerExpr["Lower::lower_expr_with()"]
    LowerExpr --> TypeHint["Type Hint (Optional)"]
    LowerExpr --> ExpressionType["Expression Type Check"]
    
    ExpressionType --> LiteralTypes["Literal Type Inference"]
    ExpressionType --> CallResolution["Function Call Resolution"]
    ExpressionType --> MemberAccess["Member Access Resolution"]
    ExpressionType --> ArrayLiterals["Array Literal Inference"]
    
    CallResolution --> OverloadResolution["Overload Resolution"]
    OverloadResolution --> TypeArgInference["Type Argument Inference"]
    
    MemberAccess --> FieldResolution["Field Resolution"]
    MemberAccess --> MethodResolution["Method Resolution"]
    
    TypeArgInference --> Coercion["Type Coercion"]
    FieldResolution --> Coercion
    MethodResolution --> Coercion
    LiteralTypes --> Coercion
    ArrayLiterals --> Coercion
    
    Coercion --> FinalType["Final Inferred Type"]
```

**Sources**: [crates/compiler/frontend/src/lower.rs:617-926]()

## Type Coercion System

The compiler supports several types of automatic coercion between compatible types:

| Coercion Type | Description | Implementation |
|---------------|-------------|----------------|
| Reference Coercion | `T` ↔ `ref<T>` | `Coercion::FromRef`, `Coercion::IntoRef` |
| Variant Boxing | `T` → `Variant` | `Coercion::IntoVariant` |
| Subtype Coercion | `SubType` → `SuperType` | Direct constraint satisfaction |

```mermaid
flowchart LR
    InputType["Input Type τ₁"] --> CoerceCheck["PolyType::coerce()"]
    TargetType["Target Type τ₂"] --> CoerceCheck
    
    CoerceCheck --> RefCoercion["Reference Coercion Check"]
    CoerceCheck --> VariantCoercion["Variant Coercion Check"]
    CoerceCheck --> DirectConstraint["Direct Constraint"]
    
    RefCoercion --> StripRef["strip_ref()"]
    VariantCoercion --> VariantCheck["target == Variant"]
    DirectConstraint --> ConstrainResult["constrain(τ₁, τ₂)"]
    
    StripRef --> CoercionKind["Some(Coercion)"]
    VariantCheck --> CoercionKind
    ConstrainResult --> NoCoercion["None"]
    ConstrainResult --> TypeError["TypeError"]
```

**Sources**: [crates/compiler/frontend/src/lower/types.rs:400-424]()

## Error Handling and Diagnostics

The type inference system provides detailed error reporting through the `Error` and `TypeError` enums:

### Error Categories

| Error Type | Code | Description |
|------------|------|-------------|
| `UnresolvedVar` | `UNRESOLVED_REF` | Identifier not found in scope |
| `UnresolvedType` | `UNRESOLVED_TYPE` | Type name not found |
| `UnresolvedMember` | `UNRESOLVED_MEMBER` | Member not found on type |
| `TypeError` | `TYPE_ERR` | Type constraint violation |
| `MultipleMatchingOverloads` | `MULTIPLE_MATCHING_OVERLOADS` | Ambiguous function call |

```mermaid
flowchart TD
    TypeError["TypeError<'ctx>"] --> Mismatch["Mismatch(found, expected)"]
    TypeError --> Incompatible["Incompatible(lhs, rhs)"]
    TypeError --> CannotUnify["CannotUnify(lhs, rhs)"]
    TypeError --> Nested["Nested(inner, lhs, rhs)"]
    
    LowerError["Error<'ctx>"] --> TypeWrapper["Type(TypeError, Span)"]
    LowerError --> UnresolvedVar["UnresolvedVar(name, span)"]
    LowerError --> UnresolvedType["UnresolvedType(name, span)"]
    LowerError --> UnresolvedMember["UnresolvedMember(type, member, span)"]
    
    TypeWrapper --> TypeError
    
    subgraph "Error Reporting"
        LowerReporter["LowerReporter"]
        DiagnosticLevel["DiagnosticLevel"]
        ErrorCode["Error Code"]
    end
    
    LowerError --> LowerReporter
    LowerError --> DiagnosticLevel
    LowerError --> ErrorCode
```

**Sources**: [crates/compiler/frontend/src/lower/error.rs:17-192]()

## Integration Points

### Input from Symbol Management

The name resolution stage receives initial symbol tables from the symbol management system and populates them with resolved entities:

- Type definitions from parsed aggregates and enums
- Function signatures from parsed function declarations  
- Import/export mappings from module dependencies

### Output to IR Lowering

The type inference stage produces fully typed AST nodes that are consumed by the IR lowering stage:

- All identifiers resolved to specific symbol table entries
- All expressions annotated with inferred types
- Type constraints satisfied and polymorphic types monomorphized where possible

**Sources**: [crates/compiler/frontend/src/stages/infer.rs:31-212]()

## Key Algorithms

### Hindley-Milner Style Inference

The system implements a constraint-based type inference algorithm similar to Hindley-Milner:

1. Generate fresh type variables for unknown types
2. Collect constraints from expression context
3. Solve constraints through unification
4. Instantiate polymorphic types as needed

### Occurs Check

The unification algorithm includes an occurs check to prevent infinite types, though the current implementation has TODO comments indicating this needs completion.

**Sources**: [crates/compiler/frontend/src/lower/types.rs:527-584]()

---

# Page: Lowering to IR

# Lowering to IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)

</details>



This document covers the lowering phase of the REDscript compiler frontend, which transforms the typed Abstract Syntax Tree (AST) into an Intermediate Representation (IR). This phase occurs after name resolution and type inference, and immediately before backend processing.

For information about the preceding semantic analysis phases, see [Name Resolution and Type Inference](#4.2.3). For details about subsequent IR processing, see [Compiler Backend](#4.3).

## Purpose and Scope

The lowering phase serves as the bridge between high-level language constructs in the AST and the lower-level IR suitable for backend processing. This transformation includes:

- Converting language expressions and statements to IR nodes
- Performing type coercion and runtime type checking
- Compiling pattern matching into conditional logic
- Managing local variable allocation and capture analysis
- Handling control flow constructs like loops and conditionals

## Lowering Pipeline Overview

The lowering process transforms typed AST nodes into IR while maintaining type safety and semantic correctness.

```mermaid
flowchart TD
    AST["Typed AST Nodes<br/>ast::SourceExpr<br/>ast::SourceStmt"] --> Lower["Lower Engine<br/>Lower<'scope, 'ctx>"]
    
    Env["Environment<br/>Env<'_, 'ctx>"] --> Lower
    Symbols["Symbol Table<br/>Symbols<'ctx>"] --> Lower
    TypeInfo["Type Information<br/>PolyType<'ctx>"] --> Lower
    
    Lower --> IRExpr["IR Expressions<br/>ir::Expr<'ctx>"]
    Lower --> IRStmt["IR Statements<br/>ir::Stmt<'ctx>"]
    Lower --> IRBlock["IR Blocks<br/>ir::Block<'ctx>"]
    
    Lower --> Locals["Local Variables<br/>LowerOutput<'ctx>"]
    Lower --> Captures["Captured Variables<br/>IndexSet<Capture>"]
    Lower --> Errors["Lowering Errors<br/>Vec<Error<'ctx>>"]
    
    IRExpr --> Backend["Backend Processing"]
    IRStmt --> Backend
    IRBlock --> Backend
```

**Lower Engine Pipeline**

Sources: [crates/compiler/frontend/src/lower.rs:32-40](), [crates/compiler/frontend/src/stages/infer.rs:238-248]()

## Core Lowering Components

### Lower Struct

The `Lower` struct serves as the central engine for the lowering process, maintaining state during AST traversal.

| Component | Type | Purpose |
|-----------|------|---------|
| `locals` | `Locals<'scope, 'ctx>` | Manages local variable allocation |
| `return_type` | `PolyType<'ctx>` | Expected return type for the current function |
| `captures` | `IndexSet<Capture>` | Tracks captured variables for closures |
| `stmt_prefix` | `Vec<Vec<ir::Stmt<'ctx>>>` | Accumulated prefix statements |
| `symbols` | `&Symbols<'ctx>` | Symbol table for resolution |
| `reporter` | `&LowerReporter<'ctx>` | Error reporting |

Sources: [crates/compiler/frontend/src/lower.rs:32-40]()

### Environment and Context

The lowering process operates within an environment that provides symbol resolution and type information.

```mermaid
graph TD
    subgraph "Lowering Context"
        Lower["Lower<'scope, 'ctx>"]
        Env["Env<'_, 'ctx>"]
        Symbols["Symbols<'ctx>"]
    end
    
    subgraph "Environment Components"
        Env --> TypeEnv["TypeEnv<br/>Type Resolution"]
        Env --> FuncScope["Function Scope<br/>Free Function Resolution"]
        Env --> LocalScope["Local Variables<br/>Name → LocalInfo"]
    end
    
    subgraph "Symbol Information"
        Symbols --> TypeDefs["Type Definitions"]
        Symbols --> Methods["Method Signatures"]
        Symbols --> Fields["Field Information"]
    end
    
    Lower --> Env
    Lower --> Symbols
    
    TypeEnv --> Resolution["Symbol Resolution<br/>During Lowering"]
    FuncScope --> Resolution
    LocalScope --> Resolution
```

**Environment Structure for Lowering**

Sources: [crates/compiler/frontend/src/lower.rs:8-9](), [crates/compiler/frontend/src/lower/env.rs]()

## Expression Lowering

Expression lowering transforms AST expressions into IR expressions while handling type coercion and semantic validation.

### Expression Lowering Flow

```mermaid
flowchart TD
    ASTExpr["ast::SourceExpr<'ctx>"] --> LowerExpr["lower_expr_with()"]
    
    LowerExpr --> ConstExpr["Constants<br/>ir::Const"]
    LowerExpr --> VarExpr["Variables<br/>ir::Expr::Local"]
    LowerExpr --> CallExpr["Function Calls<br/>ir::Expr::Call"]
    LowerExpr --> BinOpExpr["Binary Operations<br/>ir::Expr::Call"]
    LowerExpr --> MemberExpr["Member Access<br/>ir::Expr::Field"]
    LowerExpr --> IndexExpr["Array Indexing<br/>ir::Expr::Index"]
    LowerExpr --> NewExpr["Object Construction<br/>ir::Expr::NewStruct/NewClass"]
    LowerExpr --> LambdaExpr["Closures<br/>ir::Expr::NewClosure"]
    
    LowerExpr --> TypeCheck["Type Checking<br/>& Coercion"]
    TypeCheck --> CoercedExpr["Coerced Expression<br/>(ir::Expr, PolyType)"]
```

**Expression Lowering Dispatch**

### Key Expression Types

| AST Expression | IR Result | Handler Method |
|----------------|-----------|----------------|
| `ast::Expr::Ident` | `ir::Expr::Local` | `resolve_local()` |
| `ast::Expr::Constant` | `ir::Expr::Const` | `lower_constant()` |
| `ast::Expr::Call` | `ir::Expr::Call` | `lower_call()` |
| `ast::Expr::Member` | `ir::Expr::Field` | `lower_member()` |
| `ast::Expr::BinOp` | `ir::Expr::Call` | Binary operators as function calls |
| `ast::Expr::New` | `ir::Expr::NewStruct/NewClass` | Object construction |

Sources: [crates/compiler/frontend/src/lower.rs:617-954]()

## Statement Lowering

Statement lowering handles control flow, variable declarations, and other imperative constructs.

### Statement Processing Pipeline

```mermaid
flowchart TD
    ASTStmt["ast::SourceStmt"] --> LowerStmt["lower_stmt()"]
    
    LowerStmt --> LetStmt["Variable Declaration<br/>ir::Stmt::InitDefault<br/>or ir::Expr::Assign"]
    LowerStmt --> ExprStmt["Expression Statement<br/>ir::Stmt from expr"]
    LowerStmt --> ReturnStmt["Return Statement<br/>ir::Stmt::Return"]
    LowerStmt --> IfStmt["Conditional<br/>ir::Stmt::Branches"]
    LowerStmt --> SwitchStmt["Switch Statement<br/>ir::Stmt::Switch"]
    LowerStmt --> WhileStmt["While Loop<br/>ir::Stmt::While"]
    LowerStmt --> ForStmt["For-In Loop<br/>Desugared to While"]
    LowerStmt --> BreakStmt["Break<br/>ir::Stmt::Break"]
    LowerStmt --> ContinueStmt["Continue<br/>ir::Stmt::Continue"]
    
    LetStmt --> BlockStmt["ir::Block<'ctx>"]
    ExprStmt --> BlockStmt
    ReturnStmt --> BlockStmt
    IfStmt --> BlockStmt
    SwitchStmt --> BlockStmt
    WhileStmt --> BlockStmt
    ForStmt --> BlockStmt
    BreakStmt --> BlockStmt
    ContinueStmt --> BlockStmt
```

**Statement Lowering Flow**

Sources: [crates/compiler/frontend/src/lower.rs:956-1102]()

## Pattern Matching Compilation

Pattern matching is compiled into conditional logic and variable bindings during lowering.

### Pattern Compilation

```mermaid
graph TD
    subgraph "Pattern Types"
        NamePat["Name Pattern<br/>Binding Variable"]
        AsPat["As Pattern<br/>Type Check + Binding"]
        AggrPat["Aggregate Pattern<br/>Field Destructuring"]
        ArrayPat["Array Pattern<br/>Index Access"]
        NullablePat["Nullable Pattern<br/>IsDefined Check"]
    end
    
    subgraph "Compilation Results"
        Prologue["Prologue Statements<br/>Variable Assignments"]
        Conditions["Boolean Conditions<br/>Runtime Checks"]
    end
    
    subgraph "Runtime Support"
        TypeCheck["runtime_type_check<br/>Dynamic Type Validation"]
        IsDefined["IsDefined Intrinsic<br/>Null Checking"]
        Equals["Equals Intrinsic<br/>Value Comparison"]
    end
    
    NamePat --> Prologue
    AsPat --> Conditions
    AsPat --> TypeCheck
    AggrPat --> Conditions
    AggrPat --> TypeCheck
    ArrayPat --> Conditions
    NullablePat --> IsDefined
    
    Conditions --> CombinedCond["Combined with AND<br/>Final Condition"]
```

**Pattern Matching Compilation Strategy**

Sources: [crates/compiler/frontend/src/lower.rs:325-505](), [crates/compiler/frontend/src/lower.rs:575-606]()

## Function and Closure Lowering

### Function Lowering Entry Point

The `Lower::function()` method serves as the main entry point for lowering function bodies.

```mermaid
sequenceDiagram
    participant TypeInf as "Type Inference"
    participant Lower as "Lower::function()"
    participant Builder as "function_builder()"
    participant Env as "Environment"
    participant Output as "LowerOutput"
    
    TypeInf->>Builder: function_builder()
    Builder->>Lower: Lower::function()
    Lower->>Env: Setup parameters
    Lower->>Lower: lower_block()
    Lower->>Output: Collect locals & captures
    Output->>Builder: (ir::Block, LowerOutput)
    Builder->>TypeInf: LoweredFunction
```

**Function Lowering Sequence**

Sources: [crates/compiler/frontend/src/lower.rs:68-136](), [crates/compiler/frontend/src/stages/infer.rs:215-249]()

### Closure Compilation

Closures require special handling for captured variable analysis and closure object creation.

| Closure Component | Implementation |
|------------------|----------------|
| Parameter Types | Inferred from hint or explicitly typed |
| Captured Variables | Tracked in `captures` IndexSet |
| Function Type | `TypeId::fn_with_arity()` construction |
| IR Generation | `ir::Expr::NewClosure` with closure object |

Sources: [crates/compiler/frontend/src/lower.rs:1325-1384]()

## Type Coercion and Validation

The lowering phase performs runtime type coercion and validation where compile-time checking is insufficient.

### Coercion Framework

```mermaid
graph TD
    subgraph "Type Coercion"
        SourceType["Source Type<br/>PolyType<'ctx>"]
        TargetType["Target Type<br/>PolyType<'ctx>"]
        CoerceMethod["coerce()<br/>Method"]
    end
    
    subgraph "Coercion Types"
        StaticCoerce["Static Coercion<br/>Compile-time Safe"]
        DynamicCoerce["Dynamic Coercion<br/>Runtime Type Check"]
        ValueError["Coercion Error<br/>Type Mismatch"]
    end
    
    SourceType --> CoerceMethod
    TargetType --> CoerceMethod
    CoerceMethod --> StaticCoerce
    CoerceMethod --> DynamicCoerce
    CoerceMethod --> ValueError
    
    DynamicCoerce --> RuntimeCheck["Runtime Type Check<br/>ir::Intrinsic calls"]
```

**Type Coercion Strategy**

Sources: [crates/compiler/frontend/src/lower/types.rs](), [crates/compiler/frontend/src/lower.rs:366-374]()

## Error Handling and Reporting

The lowering phase reports various categories of errors through the `LowerReporter`.

### Error Categories

| Error Type | Description | Example |
|------------|-------------|---------|
| `TypeError` | Type constraint violations | Incompatible assignment types |
| `UnresolvedSymbol` | Missing symbols | Undefined variables or functions |
| `InvalidPlaceExpr` | Invalid assignment targets | Assigning to rvalue expressions |
| `MissingBreakInCaseLet` | Control flow errors | Pattern case without break |
| `InvalidTemporary` | Temporary value misuse | Indexing temporary arrays |

Sources: [crates/compiler/frontend/src/lower/error.rs](), [crates/compiler/frontend/src/lower.rs:566-570]()

## Integration with Type Inference

The lowering phase integrates tightly with the type inference stage, receiving typed AST and producing IR for backend consumption.

```mermaid
graph LR
    subgraph "Type Inference Stage"
        TypedAST["Typed AST<br/>With PolyType annotations"]
        Environment["Type Environment<br/>Symbol Resolution"]
    end
    
    subgraph "Lowering Process"
        Lower["Lower Engine"]
        IRGen["IR Generation"]
    end
    
    subgraph "Backend Input"
        IRBlocks["IR Blocks<br/>ir::Block<'ctx>"]
        LocalInfo["Local Variables<br/>ir::LocalInfo<'ctx>"]
    end
    
    TypedAST --> Lower
    Environment --> Lower
    Lower --> IRGen
    IRGen --> IRBlocks
    IRGen --> LocalInfo
```

**Type Inference to Lowering Pipeline**

Sources: [crates/compiler/frontend/src/stages/infer.rs:55-65](), [crates/compiler/frontend/src/stages/infer.rs:238-248]()

---

# Page: Compiler Backend

# Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/assemble.rs](crates/compiler/backend/src/assemble.rs)
- [crates/compiler/backend/src/inputs.rs](crates/compiler/backend/src/inputs.rs)
- [crates/compiler/backend/src/lib.rs](crates/compiler/backend/src/lib.rs)
- [crates/compiler/backend/src/monomorph.rs](crates/compiler/backend/src/monomorph.rs)
- [crates/compiler/frontend/src/ir.rs](crates/compiler/frontend/src/ir.rs)
- [crates/compiler/frontend/src/types.rs](crates/compiler/frontend/src/types.rs)
- [crates/decompiler/src/control_flow.rs](crates/decompiler/src/control_flow.rs)
- [crates/decompiler/src/decompiler.rs](crates/decompiler/src/decompiler.rs)
- [crates/decompiler/src/lib.rs](crates/decompiler/src/lib.rs)
- [crates/io/src/definition.rs](crates/io/src/definition.rs)

</details>



The compiler backend transforms the intermediate representation (IR) generated by the frontend into final bytecode suitable for execution by the REDengine. This stage handles generic type specialization (monomorphization) and instruction generation, producing a `ScriptBundle` containing executable bytecode and metadata.

For information about the frontend compilation stages, see [Compiler Frontend](#4.2). For details on the unified compiler interface, see [Compiler API](#4.1).

## Architecture Overview

The backend consists of two primary stages that execute sequentially to transform IR into executable bytecode:

```mermaid
graph TD
    IR["IR from Frontend"] --> Inputs["CompilationInputs"]
    Inputs --> Monomorph["Monomorphizer"]
    Monomorph --> Assembler["Assembler"]
    Assembler --> Bundle["ScriptBundle"]
    
    Inputs --> Mappings["PoolMappings"]
    Mappings --> Monomorph
    
    Monomorph --> Classes["Class Specialization"]
    Monomorph --> Functions["Function Specialization"] 
    Monomorph --> Types["Type Specialization"]
    
    Classes --> Pool["Pool Generation"]
    Functions --> Pool
    Types --> Pool
    Pool --> Bundle
    
    Assembler --> Instructions["Bytecode Instructions"]
    Instructions --> Bundle
```

**Backend Compilation Pipeline**

Sources: [crates/compiler/backend/src/lib.rs:1-12](), [crates/compiler/backend/src/inputs.rs:26-47](), [crates/compiler/backend/src/monomorph.rs:32-61]()

## Key Components

The backend operates through several core components that handle different aspects of code generation:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| **CompilationInputs** | Load existing bytecode pools for reuse | `CompilationInputs`, `PoolMappings` |
| **Monomorphizer** | Specialize generic types and functions | `Monomorphizer`, `Signature`, `ClassMappings` |
| **Assembler** | Generate bytecode instructions from IR | `Assembler`, `block_builder` |
| **TypeFlags** | Configure type behavior and optimization | `TypeFlags` |

### Monomorphization System

The `Monomorphizer` handles the conversion of polymorphic types and functions into concrete, specialized versions:

```mermaid
graph TB
    subgraph "Generic Code"
        GenClass["class Foo<T>"]
        GenMethod["func process<T>(x: T)"]
        GenType["Array<T>"]
    end
    
    subgraph "Monomorphizer Process"
        Mono["Monomorphizer"]
        ClassMap["ClassMappings"]
        SigMap["Signature Mapping"]
        TypeMap["Type Mapping"]
    end
    
    subgraph "Specialized Code"
        ConClass1["class Foo<String>"]
        ConClass2["class Foo<Int32>"]
        ConMethod1["func process_String(x: String)"]
        ConMethod2["func process_Int32(x: Int32)"]
        ConType1["Array<String>"]
        ConType2["Array<Int32>"]
    end
    
    GenClass --> Mono
    GenMethod --> Mono
    GenType --> Mono
    
    Mono --> ClassMap
    Mono --> SigMap
    Mono --> TypeMap
    
    ClassMap --> ConClass1
    ClassMap --> ConClass2
    SigMap --> ConMethod1
    SigMap --> ConMethod2
    TypeMap --> ConType1
    TypeMap --> ConType2
```

**Monomorphization Process**

Sources: [crates/compiler/backend/src/monomorph.rs:63-93](), [crates/compiler/backend/src/monomorph.rs:914-916](), [crates/compiler/backend/src/inputs.rs:312-345]()

### Assembly Process

The assembler converts IR expressions and statements into REDengine bytecode instructions:

```mermaid
graph LR
    subgraph "IR Structures"
        IRBlock["ir::Block"]
        IRStmt["ir::Stmt"]
        IRExpr["ir::Expr"]
        IRCall["ir::Call"]
    end
    
    subgraph "Assembly Context"
        Assembler["Assembler"]
        Locals["Local Management"]
        Labels["Label Resolution"]
        Context["Type Context"]
    end
    
    subgraph "Output Instructions"
        Instr["Instr"]
        Jumps["Jump Instructions"]
        Calls["Call Instructions"]
        Ops["Operation Instructions"]
    end
    
    IRBlock --> Assembler
    IRStmt --> Assembler
    IRExpr --> Assembler
    IRCall --> Assembler
    
    Assembler --> Locals
    Assembler --> Labels
    Assembler --> Context
    
    Assembler --> Instr
    Assembler --> Jumps
    Assembler --> Calls
    Assembler --> Ops
```

**Assembly Architecture**

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/assemble.rs:46-60](), [crates/compiler/backend/src/assemble.rs:163-266]()

## Compilation Flow

The backend executes a carefully orchestrated process to transform IR into executable bytecode:

```mermaid
sequenceDiagram
    participant Frontend
    participant Inputs as CompilationInputs
    participant Mono as Monomorphizer
    participant Asm as Assembler
    participant Bundle as ScriptBundle
    
    Frontend->>Inputs: LoweredCompilationUnit
    Inputs->>Inputs: load_existing_pools()
    Inputs->>Mono: create_monomorphizer()
    
    Mono->>Mono: process_enums()
    Mono->>Mono: process_classes()
    Mono->>Mono: process_functions()
    
    loop For each specialized item
        Mono->>Mono: monomorphize_item()
        Mono->>Bundle: add_to_pool()
    end
    
    Mono->>Asm: create_assembler()
    
    loop For each function body
        Asm->>Asm: assemble_block()
        Asm->>Asm: emit_instructions()
        Asm->>Bundle: set_function_code()
    end
    
    Bundle-->>Frontend: Complete ScriptBundle
```

**Backend Compilation Sequence**

The process begins with loading existing compilation inputs to enable incremental compilation and code reuse. The monomorphizer then processes all type definitions, creating specialized versions for each concrete type instantiation. Finally, the assembler generates bytecode instructions for each function body.

Sources: [crates/compiler/backend/src/monomorph.rs:63-93](), [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/inputs.rs:32-47]()

## Error Handling

The backend provides comprehensive error reporting for compilation failures:

| Error Type | Source | Description |
|------------|---------|-------------|
| `AssembleError` | Assembly stage | Bytecode generation failures, type mismatches |
| `PoolError` | Input loading | Missing or invalid pool items |
| `CoalesceError` | Type resolution | Unresolved polymorphic types |

The error system preserves source location information through the compilation pipeline, enabling precise error reporting back to the original source code.

Sources: [crates/compiler/backend/src/assemble.rs:15-16](), [crates/compiler/backend/src/inputs.rs:455-463]()

## Integration Points

The backend integrates with other compiler components through well-defined interfaces:

- **Frontend Integration**: Consumes `LoweredCompilationUnit` and `Symbols` from the frontend stages
- **Bundle Generation**: Produces `ScriptBundle` instances containing executable bytecode and metadata  
- **Incremental Compilation**: Reuses existing `PoolMappings` to avoid recompiling unchanged code
- **Type System**: Leverages `MonoType` specializations and type environment mappings

The backend's modular design allows for independent testing and optimization of the monomorphization and assembly stages while maintaining a clean separation of concerns.

Sources: [crates/compiler/backend/src/lib.rs:1-12](), [crates/compiler/backend/src/monomorph.rs:32-41](), [crates/compiler/backend/src/inputs.rs:256-267]()

---

# Page: Monomorphization

# Monomorphization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/assemble.rs](crates/compiler/backend/src/assemble.rs)
- [crates/compiler/backend/src/monomorph.rs](crates/compiler/backend/src/monomorph.rs)
- [crates/compiler/frontend/src/ir.rs](crates/compiler/frontend/src/ir.rs)
- [crates/compiler/frontend/src/types.rs](crates/compiler/frontend/src/types.rs)
- [crates/decompiler/src/control_flow.rs](crates/decompiler/src/control_flow.rs)

</details>



Monomorphization is the compiler backend process that transforms generic (polymorphic) types and functions into concrete, specialized versions. This phase takes the intermediate representation from the frontend and generates specific instances of generic code for each unique type combination used in the program, enabling efficient bytecode generation.

For information about the preceding IR generation phase, see [Lowering to IR](#4.2.4). For details about the subsequent bytecode generation, see [Bytecode Assembly](#4.3.2).

## Overview

Monomorphization operates on the `LoweredCompilationUnit` produced by the frontend and generates specialized entries in the `ScriptBundle` for each concrete type instantiation. The process ensures that generic classes, methods, and functions are transformed into concrete implementations that can be executed by the REDengine runtime.

The monomorphization process handles several key transformations:
- Generic class instantiation with specific type arguments
- Method specialization for concrete receiver types
- Function specialization with concrete type parameters
- Type parameter resolution and substitution
- Dependency-aware processing to handle interconnected generic code

**Monomorphization Pipeline Overview**
```mermaid
flowchart TD
    LCU["LoweredCompilationUnit"] --> Mono["Monomorphizer"]
    Mono --> Initial["Initial Processing"]
    Initial --> Nullary["Process Nullary Types"]
    Nullary --> AddedItems["Process Added Items"]
    AddedItems --> Backlog["Backlog Processing"]
    Backlog --> MoreWork{"Has Backlog?"}
    MoreWork -->|Yes| Classes["Process Classes"]
    MoreWork -->|No| Complete["Complete"]
    Classes --> Methods["Process Methods"]
    Methods --> Functions["Process Functions"]
    Functions --> MoreWork
    Complete --> Bundle["ScriptBundle with Pool Entries"]
```

Sources: [crates/compiler/backend/src/monomorph.rs:63-93](), [crates/compiler/backend/src/monomorph.rs:95-162]()

## Core Components

The `Monomorphizer` struct serves as the central coordinator for the monomorphization process, maintaining specialized mappings and managing the generation of pool entries.

**Monomorphizer Data Structure Relationships**
```mermaid
graph TB
    Mono["Monomorphizer"] --> Sources["sources: SourceMap"]
    Mono --> Files["files: HashMap<FileId, PoolSourceFileIndex>"]
    Mono --> Classes["classes: IncrementalMap<MonoType, ClassMappings>"]
    Mono --> Enums["enums: IndexMap<TypeId, PoolEnumIndex>"]
    Mono --> Methods["methods: IncrementalMap<Signature<MethodWithReceiver>, PoolFunctionIndex>"]
    Mono --> Functions["functions: IncrementalMap<Signature<FreeFunctionIndex>, PoolFunctionIndex>"]
    Mono --> Types["types: IndexMap<MonoType, PoolTypeIndex>"]
    
    Classes --> ClassMappings["ClassMappings"]
    ClassMappings --> ClassIndex["index: PoolClassIndex"]
    ClassMappings --> MethodMap["methods: IndexMap<FunctionIndex, PoolFunctionIndex>"]
    
    IncrementalMap["IncrementalMap<K,V>"] --> Map["map: IndexMap<K,V>"]
    IncrementalMap --> Pos["pos: Cell<usize>"]
```

Sources: [crates/compiler/backend/src/monomorph.rs:32-41](), [crates/compiler/backend/src/monomorph.rs:846-887]()

### Key Data Structures

| Component | Purpose | Storage Type |
|-----------|---------|--------------|
| `classes` | Maps monomorphic types to class pool entries | `IncrementalMap<MonoType, ClassMappings>` |
| `enums` | Maps enum type IDs to pool enum entries | `IndexMap<TypeId, PoolEnumIndex>` |
| `methods` | Maps method signatures to pool function entries | `IncrementalMap<Signature<MethodWithReceiver>, PoolFunctionIndex>` |
| `functions` | Maps function signatures to pool function entries | `IncrementalMap<Signature<FreeFunctionIndex>, PoolFunctionIndex>` |
| `types` | Maps monomorphic types to pool type entries | `IndexMap<MonoType, PoolTypeIndex>` |

The `IncrementalMap` data structure enables dependency-aware processing by tracking which entries have been processed, allowing the monomorphizer to handle items that depend on other specialized items.

Sources: [crates/compiler/backend/src/monomorph.rs:846-887](), [crates/inputs.rs]()

## Type Specialization Process

Type specialization transforms generic types into concrete `MonoType` instances by substituting type parameters with specific type arguments. The process handles various type categories differently based on their semantic properties.

**Type Specialization Flow**
```mermaid
flowchart TD
    GenericType["Generic Type"] --> TypeSchema{"Type Schema"}
    TypeSchema -->|Aggregate| AggCheck{"Is Struct?"}
    TypeSchema -->|Primitive| PrimCheck{"Primitive Category"}
    TypeSchema -->|Enum| EnumProc["Process Enum"]
    
    AggCheck -->|No| RefWrap["Wrap in ref<T>"]
    AggCheck -->|Yes| DirectProc["Direct Processing"]
    RefWrap --> ClassGen["Generate Class Pool Entry"]
    DirectProc --> ClassGen
    
    PrimCheck -->|ref/wref/script_ref| RefTypeGen["Generate Reference Type"]
    PrimCheck -->|array| ArrayTypeGen["Generate Array Type"]
    PrimCheck -->|Static Array| StaticArrayGen["Generate Static Array Type"]
    PrimCheck -->|Other| ClassGen
    
    EnumProc --> EnumPool["Generate Enum Pool Entry"]
    ClassGen --> TypePool["Add to Type Pool"]
    RefTypeGen --> TypePool
    ArrayTypeGen --> TypePool
    StaticArrayGen --> TypePool
    EnumPool --> TypePool
```

Sources: [crates/compiler/backend/src/monomorph.rs:287-368]()

### Type Processing Rules

The monomorphizer applies specific rules based on type schemas:

- **Aggregate Types**: Non-struct aggregates are automatically wrapped in reference types unless marked with `is_never_ref`
- **Reference Types**: `ref<T>`, `wref<T>`, and `script_ref<T>` generate specialized reference type pool entries
- **Array Types**: Dynamic arrays (`array<T>`) and static arrays (`array<T, N>`) get specialized array type entries
- **Primitive Types**: Basic types like integers and strings are handled directly
- **Enum Types**: Generate enum pool entries with properly sized storage

Sources: [crates/compiler/backend/src/monomorph.rs:313-368]()

## Method and Function Specialization

Method and function specialization creates concrete implementations for each unique combination of type arguments. The process distinguishes between free functions, static methods, and instance methods.

### Signature-Based Specialization

The monomorphizer uses `Signature` types to represent unique combinations of type arguments for functions and methods:

```rust
// Free function specialization
Signature<FreeFunctionIndex>  // Function ID + type arguments
Signature<MethodWithReceiver> // Method ID + receiver type + type arguments
```

**Method Specialization Process**
```mermaid
flowchart TD
    Method["Method Call"] --> Receiver["Determine Receiver Type"]
    Receiver --> TypeArgs["Collect Type Arguments"]
    TypeArgs --> Signature["Create Signature"]
    Signature --> Cache{"In Cache?"}
    Cache -->|Yes| Cached["Return Cached Index"]
    Cache -->|No| Specialize["Specialize Method"]
    
    Specialize --> ParentClass["Ensure Parent Class Exists"]
    ParentClass --> TypeEnv["Build Type Environment"]
    TypeEnv --> Mangle["Generate Mangled Name"]
    Mangle --> PoolEntry["Create Pool Function Entry"]
    PoolEntry --> AddToClass["Add to Parent Class"]
    AddToClass --> CacheResult["Cache Result"]
    CacheResult --> Return["Return Pool Index"]
```

Sources: [crates/compiler/backend/src/monomorph.rs:219-246](), [crates/compiler/backend/src/monomorph.rs:164-217]()

### Name Mangling

The monomorphizer generates unique names for specialized functions and methods using mangling schemes that encode type information:

- **Free Functions**: `{name}{type_args};{param_types}` (if not native/exec)
- **Methods**: `{name}{type_args};{param_types}` (if not native/callback/base_native)
- **Type Encoding**: Uses `MangledType`, `MangledFreeFunction`, and `MangledMethod` formatters

Sources: [crates/compiler/backend/src/monomorph.rs:965-1061]()

## Backlog Processing and Dependency Resolution

The monomorphization process uses a backlog system to handle dependencies between specialized items. Items are processed incrementally, with dependent items added to backlogs for later processing.

**Backlog Processing Cycle**
```mermaid
flowchart TD
    Start["Start Backlog Processing"] --> HasWork{"Has Backlog?"}
    HasWork -->|No| Complete["Processing Complete"]
    HasWork -->|Yes| ProcessClasses["Process Unmarked Classes"]
    
    ProcessClasses --> ClassMethods["Generate Class Methods"]
    ClassMethods --> ProcessMethods["Process Unmarked Methods"]
    ProcessMethods --> ProcessFunctions["Process Unmarked Functions"]
    ProcessFunctions --> HasWork
    
    ClassMethods --> Dependencies["May Add Dependencies"]
    Dependencies --> Backlog["Add to Backlog"]
    Backlog --> HasWork
```

Sources: [crates/compiler/backend/src/monomorph.rs:95-162]()

### IncrementalMap Processing

The `IncrementalMap` data structure tracks processing state:

- `pos`: Current position in the processing queue
- `next_unmarked()`: Returns the next unprocessed item
- `has_backlog()`: Checks if more items need processing

This enables the monomorphizer to process items in dependency order, ensuring that required types and methods are available when needed.

Sources: [crates/compiler/backend/src/monomorph.rs:846-887]()

## Pool Generation and Assembly Integration

The monomorphization phase generates pool entries that serve as input to the bytecode assembly phase. Each specialized item gets a corresponding pool entry with resolved type information.

### Pool Entry Generation

| Item Type | Pool Entry Type | Key Information |
|-----------|----------------|-----------------|
| Classes | `PoolClass` | Type parameters resolved, field types specialized |
| Methods | `PoolFunction` | Parameter types resolved, return type specialized |
| Free Functions | `PoolFunction` | Static functions with specialized signatures |
| Types | `PoolType` | Concrete type representations for the runtime |
| Enums | `PoolEnum` | Sized enum entries with variant information |

The assembly phase consumes these pool entries to generate bytecode instructions that reference the specialized items by their pool indices.

Sources: [crates/compiler/backend/src/monomorph.rs:598-656](), [crates/compiler/backend/src/monomorph.rs:658-694]()

### Integration with Assembly

The `Monomorphizer` is passed to the assembly phase through the `block_builder` function, allowing the assembler to request additional specializations as needed during bytecode generation:

- Type specialization for instruction operands
- Method resolution for call instructions  
- Class instantiation for object creation
- Field access resolution for concrete types

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/assemble.rs:378-390]()

---

# Page: Bytecode Assembly

# Bytecode Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/assemble.rs](crates/compiler/backend/src/assemble.rs)
- [crates/compiler/backend/src/inputs.rs](crates/compiler/backend/src/inputs.rs)
- [crates/compiler/backend/src/lib.rs](crates/compiler/backend/src/lib.rs)
- [crates/compiler/backend/src/monomorph.rs](crates/compiler/backend/src/monomorph.rs)
- [crates/compiler/frontend/src/ir.rs](crates/compiler/frontend/src/ir.rs)
- [crates/compiler/frontend/src/types.rs](crates/compiler/frontend/src/types.rs)
- [crates/decompiler/src/control_flow.rs](crates/decompiler/src/control_flow.rs)
- [crates/decompiler/src/decompiler.rs](crates/decompiler/src/decompiler.rs)
- [crates/decompiler/src/lib.rs](crates/decompiler/src/lib.rs)
- [crates/io/src/definition.rs](crates/io/src/definition.rs)

</details>



This page documents the bytecode assembly phase of the redscript compiler backend. Bytecode assembly is the final step in the compilation pipeline where the compiler's Intermediate Representation (IR) is translated into binary bytecode instructions that can be executed by the REDengine virtual machine.

For information about the preceding step in the pipeline, see [Monomorphization](4.3.1).

## Overview of Bytecode Assembly

Bytecode assembly takes the compiler's IR (after monomorphization has created concrete types from any templates/generics) and transforms it into a sequence of low-level `Instr` bytecode instructions. The `Assembler` struct manages this process, converting IR constructs into primitive operations that the REDengine virtual machine can directly execute.

**Assembly Pipeline Flow**

```mermaid
flowchart LR
    IRBlock["ir::Block"] --> |"block_builder()"| Assembler
    Assembler --> |"emit(Instr<Label>)"| InstrStream["Vec<Instr<Label>>"]
    InstrStream --> |"into_code()"| BytecodeInstr["Vec<Instr>"]
    BytecodeInstr --> ScriptBundle["ScriptBundle"]
    
    subgraph "Assembler Methods"
        Assembler -->|"assemble_block()"| ControlFlow["JumpIfFalse, Jump, Switch"]
        Assembler -->|"assemble_call()"| CallInstr["InvokeStatic, InvokeVirtual"]
        Assembler -->|"assemble_expr()"| ExprInstr["Local, ObjectField, Assign"]
        Assembler -->|"assemble_const()"| ConstInstr["StringConst, I32Const, EnumConst"]
    end
```

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/monomorph.rs:370-390]()

## Assembler Component

The `Assembler` struct is the core component responsible for bytecode assembly. It maintains the state needed during the assembly process and provides methods for converting IR constructs to bytecode instructions.

**Assembler Structure and Key Methods**

```mermaid
classDiagram
    class Assembler {
        -code: Vec~Instr~Label~~
        -locals: Vec~(ir::Local, PoolLocalIndex)~
        -params: Vec~(ir::Local, PoolParameterIndex)~
        -captures: Vec~(ir::Local, PoolFieldIndex)~
        -labels: Slab~u32~
        -virtual_offset: u32
        -symbols: &Symbols
        -type_env: &ScopedMap
        -bundle: &mut ScriptBundle
        -monomorph: &mut Monomorphizer
        +new()
        +emit()
        +new_label()
        +mark_label()
        +assemble_block()
        +assemble()
        +assemble_expr()
        +assemble_call()
        +assemble_const()
        +emit_call()
        +emit_intrinsic()
        +into_code()
    }
    
    class block_builder {
        "Builder function for bytecode assembly"
    }
    
    Assembler -- block_builder
```

The `Assembler` manages:
- **Instruction Stream**: `Vec<Instr<Label>>` that accumulates bytecode instructions
- **Variable Mapping**: Maps `ir::Local` to `PoolLocalIndex` and `PoolParameterIndex`
- **Label Resolution**: `Slab<u32>` for forward and backward jumps
- **Type Context**: Access to `Symbols` and type environment for instruction generation

Sources: [crates/compiler/backend/src/assemble.rs:46-60](), [crates/compiler/backend/src/assemble.rs:63-129]()

## Bytecode Assembly Process

The bytecode assembly process starts with the `block_builder` function, which creates an `Assembler` instance and uses it to convert an `ir::Block` into bytecode instructions.

**Assembly Process Flow**

```mermaid
flowchart TD
    Start["block_builder()"] --> CreateAssembler["Assembler::new()"]
    CreateAssembler --> ProcessBlock["assembler.assemble_block()"]
    ProcessBlock --> ProcessStmts["for stmt in block.stmts"]
    ProcessStmts -->|"ir::Stmt::Expr"| AssembleExpr["assemble_expr()"]
    ProcessStmts -->|"ir::Stmt::Block"| NestedBlock["Recursive assemble_block()"]
    ProcessStmts -->|"ir::Stmt::While"| WhileLoop["emit(JumpIfFalse), new_label()"]
    ProcessStmts -->|"ir::Stmt::Branches"| IfElse["emit(JumpIfFalse), mark_label()"]
    ProcessStmts -->|"ir::Stmt::Switch"| SwitchStmt["emit(Switch), SwitchLabel"]
    ProcessStmts -->|"ir::Stmt::Return"| ReturnStmt["emit(Return)"]
    AssembleExpr -->|"ir::Call"| AssembleCall["assemble_call()"]
    AssembleExpr -->|"ir::Const"| AssembleConst["assemble_const()"]
    ProcessBlock --> FinalizeCode["assembler.into_code()"]
    FinalizeCode --> ResolveLabels["Convert Label to Offset"]
    ResolveLabels --> ReturnInstr["Vec<Instr>"]
```

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/assemble.rs:152-162](), [crates/compiler/backend/src/assemble.rs:163-324]()

### Statement Translation

The `assemble` method processes `ir::Stmt` variants one by one, emitting bytecode instructions for each. The translation maps IR constructs to specific `Instr` types:

| IR Statement Type | Generated Instructions | Assembler Method |
|-------------------|------------------------|------------------|
| `ir::Stmt::Expr` | Expression instructions | `assemble_expr()` |
| `ir::Stmt::Block` | Recursive statement processing | `assemble_block()` |
| `ir::Stmt::While` | `JumpIfFalse`, `Jump`, labels | Direct `emit()` calls |
| `ir::Stmt::Branches` | `JumpIfFalse`, `Jump`, conditional labels | `new_label()`, `mark_label()` |
| `ir::Stmt::Switch` | `Switch`, `SwitchLabel`, `SwitchDefault` | Switch-specific instructions |
| `ir::Stmt::InitArray` | `ArrayResize`, `ArrayElement`, `Assign` | Array construction pattern |
| `ir::Stmt::Break/Continue` | `Jump` to appropriate label | Jump to loop labels |
| `ir::Stmt::Return` | `Return`, optional expression | Return with value handling |

Sources: [crates/compiler/backend/src/assemble.rs:163-324]()

### Expression Translation

The `assemble_expr` method translates `ir::Expr` variants into specific `Instr` bytecode instructions:

| IR Expression Type | Generated Instructions | Key Methods |
|-------------------|------------------------|-------------|
| `ir::Expr::Call` | `InvokeStatic`, `InvokeVirtual`, `ParamEnd` | `assemble_call()` |
| `ir::Expr::Const` | `StringConst`, `I32Const`, `EnumConst`, etc. | `assemble_const()` |
| `ir::Expr::Null` | `Null`, `WeakRefNull` | Direct `emit()` |
| `ir::Expr::NewClass` | `New` | Class instantiation |
| `ir::Expr::NewStruct` | `Construct` | Struct construction |
| `ir::Expr::Field` | `ObjectField`, `StructField` | Field access patterns |
| `ir::Expr::Index` | `ArrayElement`, `StaticArrayElement` | Array indexing |
| `ir::Expr::Conditional` | `Conditional` with label jumps | Ternary operator |
| `ir::Expr::Local` | `Local`, `Param` | Variable references |
| `ir::Expr::DynCast` | `DynamicCast` | Type casting |

Sources: [crates/compiler/backend/src/assemble.rs:326-450]()

## Function Call Translation

The `assemble_call` method generates bytecode for different `ir::Call` variants. Each call type produces specific instruction patterns:

**Call Type Translation Map**

```mermaid
flowchart TD
    IRCall["ir::Call"] --> CallVariant{"Call Variant"}
    CallVariant -->|"ir::Call::FreeFunction"| FreeFuncCall["InvokeStatic or emit_intrinsic()"]
    CallVariant -->|"ir::Call::Static"| StaticCall["InvokeStatic with class context"]
    CallVariant -->|"ir::Call::Instance"| InstanceCall["Context + InvokeVirtual"]
    CallVariant -->|"ir::Call::Closure"| ClosureCall["Context + InvokeVirtual via Call method"]
    
    FreeFuncCall --> IntrinsicCheck{"symbols[function].intrinsic()"}
    IntrinsicCheck -->|"Some(intrinsic)"| EmitIntrinsic["emit_intrinsic()"]
    IntrinsicCheck -->|"None"| RegularFunc["emit_call() with InvokeStatic"]
    
    InstanceCall --> EmitContextInstr["emit(Context)"]
    EmitContextInstr --> ProcessReceiver["assemble_expr(receiver)"]
    ProcessReceiver --> EmitCallInstr["emit_call() with InvokeVirtual"]
    
    ClosureCall --> FindCallMethod["find Call method in closure class"]
    FindCallMethod --> CallMethodInvoke["InvokeVirtual on Call method"]
```

Sources: [crates/compiler/backend/src/assemble.rs:452-596](), [crates/compiler/backend/src/assemble.rs:642-701]()

### Intrinsic Handling

The `emit_intrinsic` method handles `ir::Intrinsic` functions with dedicated bytecode instructions. Intrinsics bypass normal function call overhead:

| Intrinsic Function | Generated Instructions | Usage |
|--------------------|------------------------|-------|
| `Intrinsic::Equals` | `Equals` | Type-specific equality |
| `Intrinsic::NotEquals` | `NotEquals` | Type-specific inequality |
| `Intrinsic::ToString` | `ToString` | String conversion |
| `Intrinsic::ArrayClear` | `ArrayClear` | Array operations |
| `Intrinsic::ArraySize` | `ArraySize` | Array length |
| `Intrinsic::ToVariant` | `ToVariant` | Variant boxing |
| `Intrinsic::FromVariant` | `FromVariant` | Variant unboxing |
| `Intrinsic::AsRef` | `AsRef` | Reference creation |
| `Intrinsic::Deref` | `Deref` | Reference dereferencing |
| `Intrinsic::RefToWeakRef` | `RefToWeakRef` | Reference conversion |
| `Intrinsic::NameOf` | `CNameConst` | Compile-time type names |

Sources: [crates/compiler/backend/src/assemble.rs:703-777](), [crates/compiler/frontend/src/ir.rs:500-575]()

## Control Flow Translation

Control flow structures from `ir::Stmt` are translated into bytecode using the `Label` system and jump instructions.

### Conditional Branches (ir::Stmt::Branches)

**Branch Assembly Pattern**

```mermaid
flowchart TD
    BranchesStmt["ir::Stmt::Branches"] --> CreateNextLabel["next_branch = new_label()"]
    CreateNextLabel --> CreateExitLabel["exit = new_label()"]
    CreateExitLabel --> ProcessBranches["for branch in branches"]
    ProcessBranches --> EmitJumpIfFalse["emit(JumpIfFalse(next_branch))"]
    EmitJumpIfFalse --> AssembleCondition["assemble_expr(branch.condition)"]
    AssembleCondition --> AssembleBlock["assemble_block(branch.block)"]
    AssembleBlock --> EmitJumpExit["emit(Jump(exit))"]
    EmitJumpExit --> MarkNextLabel["mark_label(next_branch)"]
    MarkNextLabel --> UpdateNextLabel["next_branch = new_label()"]
    ProcessBranches --> ProcessDefault["if let Some(default)"]
    ProcessDefault --> MarkExitLabel["mark_label(exit)"]
```

Sources: [crates/compiler/backend/src/assemble.rs:186-204]()

### Switch Statements (ir::Stmt::Switch)

Switch statements generate specialized bytecode instructions for efficient case matching:

**Switch Assembly Pattern**

```mermaid
flowchart TD
    SwitchStmt["ir::Stmt::Switch"] --> CreateEndLabel["end = new_label()"]
    CreateEndLabel --> CreateNextLabel["next_label = new_label()"]
    CreateNextLabel --> EmitSwitchInstr["emit(Switch::new(typ, next_label))"]
    EmitSwitchInstr --> AssembleScrutinee["assemble_expr(scrutinee)"]
    AssembleScrutinee --> ProcessCases["for case in branches"]
    ProcessCases --> MarkCaseLabel["mark_label(next_label)"]
    MarkCaseLabel --> CreateBodyLabel["body_label = new_label()"]
    CreateBodyLabel --> EmitSwitchLabel["emit(SwitchLabel::new(next_label, body_label))"]
    EmitSwitchLabel --> AssembleMatcher["assemble_expr(case.matcher)"]
    AssembleMatcher --> MarkBodyLabel["mark_label(body_label)"]
    MarkBodyLabel --> AssembleCaseBlock["assemble_block(case.block)"]
    ProcessCases --> HandleDefault["if let Some(default)"]
    HandleDefault --> EmitSwitchDefault["emit(SwitchDefault)"]
    EmitSwitchDefault --> MarkEndLabel["mark_label(end)"]
```

Sources: [crates/compiler/backend/src/assemble.rs:205-247]()

## Constant Translation

The `assemble_const` method translates `ir::Const` variants into specific constant instructions based on their type:

| IR Constant Type | Generated Instruction | Bundle Operation |
|------------------|----------------------|------------------|
| `ir::Const::Str` | `StringConst(idx)` | `bundle.strings_mut().add()` |
| `ir::Const::CName` | `CNameConst(idx)` | `bundle.cnames_mut().add()` |
| `ir::Const::ResRef` | `ResourceConst(idx)` | `bundle.resources_mut().add()` |
| `ir::Const::TweakDbId` | `TweakDbIdConst(idx)` | `bundle.tdb_ids_mut().add()` |
| `ir::Const::EnumVariant` | `EnumConst { enum_, value }` | Lookup in enum values |
| `ir::Const::I32(0)` | `I32Zero` | Optimized zero constant |
| `ir::Const::I32(1)` | `I32One` | Optimized one constant |
| `ir::Const::I32(val)` | `I32Const(val)` | Regular integer constant |
| `ir::Const::F32/F64` | `F32Const/F64Const` | Floating-point constants |
| `ir::Const::Bool(true/false)` | `TrueConst/FalseConst` | Boolean constants |

Sources: [crates/compiler/backend/src/assemble.rs:598-640](), [crates/compiler/frontend/src/ir.rs:439-457]()

## Label Management

The `Assembler` maintains a `Slab<u32>` of labels for forward and backward jumps. The label system enables structured control flow generation:

**Label Lifecycle**

```mermaid
flowchart LR
    CreateLabel["new_label()"] --> |"labels.insert(u32::MAX)"| LabelId["Label(idx)"]
    LabelId --> |"emit(Jump(label))"| UseInJump["Jump instructions"]
    LabelId --> |"mark_label(label)"| StoreOffset["labels[idx] = virtual_offset"]
    FinalizeCode["into_code()"] --> |"resolve all labels"| ResolveJumps["Convert Label to Offset"]
    ResolveJumps --> |"map_err(AssembleError::UnresolvedLabel)"| FinalInstr["Vec<Instr>"]
```

**Key Label Methods:**
- `new_label()`: Creates unique `Label` by inserting `u32::MAX` placeholder in `Slab`
- `mark_label()`: Sets `labels[label] = virtual_offset` for current position  
- `into_code()`: Resolves all `Label` references to byte `Offset` values

Sources: [crates/compiler/backend/src/assemble.rs:137-149](), [crates/compiler/backend/src/assemble.rs:780-828]()

## Example of Generated Bytecode

Below is an example of bytecode generated for a string interpolation operation, showing how high-level operations are converted to low-level instructions:

```
// Test;Int32 (f0)
assign
local 0
i32.const 1990
assign
local 1
string.const 0
return
invoke.static j212 l5 f1 0000000000000011
as_ref 0
invoke.static j173 l5 f1 0000000000000011
as_ref 0
invoke.static j96 l5 f1 0000000000000011
as_ref 0
invoke.static j57 l5 f1 0000000000000011
as_ref 0
string.const 1
as_ref 0
to_string 0
local 1
param.end
as_ref 0
string.const 2
param.end
```

Sources: [crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap:7-41]()

## Bytecode Instruction Finalization

The final step in bytecode generation is to convert from the internal representation with labels to the final bytecode with resolved offsets. This happens in the `into_code` method, which:

1. Resolves all label references to actual byte offsets
2. Converts from the internal `Instr<Label>` format to the final `Instr` format
3. Handles any necessary alignment or padding

Sources: [crates/compiler/backend/src/assemble.rs:780-828]()

## Integration with the Compilation Pipeline

Bytecode generation integrates with the rest of the compilation pipeline through the `Monomorphizer`:

```mermaid
sequenceDiagram
    participant IR as "IR Code"
    participant Mono as "Monomorphizer"
    participant Assembly as "Assembly"
    participant BG as "Bytecode Generation"
    participant Bundle as "Script Bundle"
    
    IR ->> Mono: Generate concrete types
    Mono ->> Assembly: Prepare for assembly
    Assembly ->> BG: assemble_block()
    BG ->> Bundle: Add bytecode to function
    Bundle ->> Mono: Update bundle
```

The `Monomorphizer` orchestrates the bytecode generation process within its `function_body` method, which is called during various stages of compilation like processing methods, free functions, and closure bodies.

Sources: [crates/compiler/backend/src/monomorph.rs:370-383](), [crates/compiler/backend/src/monomorph.rs:95-161]()

---

# Page: Language Processing

# Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/syntax/ast/src/visitor.rs](crates/syntax/ast/src/visitor.rs)
- [crates/syntax/formatter/src/lib.rs](crates/syntax/formatter/src/lib.rs)
- [crates/syntax/formatter/tests/data/commented.reds](crates/syntax/formatter/tests/data/commented.reds)
- [crates/syntax/formatter/tests/data/control-flow.reds](crates/syntax/formatter/tests/data/control-flow.reds)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@commented.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@commented.reds.snap)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@operators.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@operators.reds.snap)
- [crates/syntax/parser/src/parser.rs](crates/syntax/parser/src/parser.rs)
- [crates/syntax/parser/src/parser/expr.rs](crates/syntax/parser/src/parser/expr.rs)
- [crates/syntax/parser/src/parser/item.rs](crates/syntax/parser/src/parser/item.rs)
- [crates/syntax/parser/src/parser/stmt.rs](crates/syntax/parser/src/parser/stmt.rs)

</details>



This document covers the language processing components of the REDscript toolchain that handle parsing source code into Abstract Syntax Trees (AST), formatting code back to source text, and traversing AST structures for analysis. These components form the foundation for compilation, decompilation, and code analysis operations.

For information about the compiler frontend and backend that consume these language processing components, see [Compiler Components](#4). For details about the CLI tools that expose formatting functionality, see [CLI Tools](#3).

## Overview

The language processing system consists of three main subsystems that work together to handle REDscript source code:

```mermaid
graph TB
    subgraph "Language Processing Pipeline"
        SourceCode["REDscript Source Code"]
        Lexer["chumsky-based Lexer"]
        Parser["Recursive Descent Parser"]
        AST["Abstract Syntax Tree"]
        Formatter["Code Formatter"]
        Visitor["AST Visitor"]
        FormattedCode["Formatted Source Code"]
    end
    
    subgraph "Parser Components"
        ExprParser["expr::expr_with_span_rec"]
        StmtParser["stmt::stmt_rec"] 
        ItemParser["item::item_rec"]
        ModuleParser["parser::module"]
    end
    
    subgraph "Formatter Components"
        FormatSettings["FormatSettings"]
        FormatCtx["FormatCtx"]
        Formattable["Formattable trait"]
        DisplayProxy["DisplayProxy"]
    end
    
    subgraph "Visitor Components"
        AstVisitor["AstVisitor trait"]
        AstNode["AstNode enum"]
        NodeId["NodeId"]
    end
    
    SourceCode --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> Formatter
    AST --> Visitor
    Formatter --> FormattedCode
    
    Parser -.-> ExprParser
    Parser -.-> StmtParser
    Parser -.-> ItemParser
    Parser -.-> ModuleParser
    
    Formatter -.-> FormatSettings
    Formatter -.-> FormatCtx
    Formatter -.-> Formattable
    Formatter -.-> DisplayProxy
    
    Visitor -.-> AstVisitor
    Visitor -.-> AstNode
    Visitor -.-> NodeId
```

Sources: [crates/syntax/parser/src/parser.rs:1-350](), [crates/syntax/formatter/src/lib.rs:1-2000](), [crates/syntax/ast/src/visitor.rs:1-422]()

## Parsing and AST Construction

The parser transforms REDscript source code into a typed Abstract Syntax Tree using a recursive descent approach built on the chumsky parser combinator library.

### Parser Architecture

```mermaid
graph TB
    subgraph "Parser Module Structure"
        ParserMod["parser.rs"]
        ExprMod["parser/expr.rs"]
        StmtMod["parser/stmt.rs"]
        ItemMod["parser/item.rs"]
    end
    
    subgraph "Recursive Parser Components"
        AllParsers["all_parsers()"]
        BlockStmtExpr["block_stmt_expr_parsers()"]
        ExprWithSpan["expr_with_span_rec()"]
        StmtRec["stmt_rec()"]
        ItemRec["item_rec()"]
        ItemDeclRec["item_decl_rec()"]
    end
    
    subgraph "Parse Targets"
        SourceModule["SourceModule"]
        SourceItem["SourceItem"]
        SourceStmt["SourceStmt"]
        SourceExpr["SourceExpr"]
        SourceType["SourceType"]
    end
    
    ParserMod --> AllParsers
    ExprMod --> ExprWithSpan
    StmtMod --> StmtRec
    ItemMod --> ItemRec
    ItemMod --> ItemDeclRec
    
    AllParsers --> BlockStmtExpr
    BlockStmtExpr --> ExprWithSpan
    BlockStmtExpr --> StmtRec
    
    ExprWithSpan --> SourceExpr
    StmtRec --> SourceStmt
    ItemRec --> SourceItem
    ItemDeclRec --> SourceModule
```

The parser uses mutual recursion to handle the interdependent nature of language constructs. The `all_parsers()` function coordinates the creation of recursive parsers that can reference each other.

Sources: [crates/syntax/parser/src/parser.rs:71-101]()

### Expression Parsing

Expression parsing handles the most complex aspects of the language grammar, including operator precedence, associativity, and complex chaining operations.

```mermaid
graph TB
    subgraph "Expression Parser Components"
        AtomExpr["Atomic Expressions"]
        MemberAccess["Member Access Chain"]
        UnaryOps["Unary Operations"]
        BinaryOps["Binary Operations"]
        TernaryOp["Ternary Conditional"]
        Assignment["Assignment"]
    end
    
    subgraph "Atomic Expression Types"
        Literals["Literals (Int, Float, String, etc)"]
        Identifiers["Identifiers"]
        ArrayLit["Array Literals"]
        InterpStr["Interpolated Strings"]
        NewExpr["new Expressions"]
        Lambda["Lambda Functions"]
        Parens["Parenthesized Expressions"]
    end
    
    subgraph "Chain Operations"
        MemberOp["Member Access (.field)"]
        IndexOp["Array Access ([index])"]
        CallOp["Function Calls ()"]
        TypeArgs["Type Arguments <T>"]
    end
    
    AtomExpr --> MemberAccess
    MemberAccess --> UnaryOps
    UnaryOps --> BinaryOps
    BinaryOps --> TernaryOp
    TernaryOp --> Assignment
    
    AtomExpr -.-> Literals
    AtomExpr -.-> Identifiers
    AtomExpr -.-> ArrayLit
    AtomExpr -.-> InterpStr
    AtomExpr -.-> NewExpr
    AtomExpr -.-> Lambda
    AtomExpr -.-> Parens
    
    MemberAccess -.-> MemberOp
    MemberAccess -.-> IndexOp
    MemberAccess -.-> CallOp
    MemberAccess -.-> TypeArgs
```

The expression parser uses precedence climbing to correctly handle operator precedence and associativity. The `climb_prec()` function implements this algorithm.

Sources: [crates/syntax/parser/src/parser/expr.rs:280-310](), [crates/syntax/parser/src/parser/expr.rs:13-278]()

### Statement and Item Parsing

Statement and item parsing handle the structural elements of REDscript programs, from control flow statements to class and function declarations.

| Parse Target | Key Constructs | Parser Function |
|--------------|----------------|-----------------|
| Statements | `let`, `if`, `while`, `for`, `switch`, `return`, `break`, `continue` | `stmt_rec()` |
| Items | `class`, `struct`, `func`, `enum`, `import` | `item_rec()` |
| Item Declarations | Annotations, visibility, qualifiers | `item_decl_rec()` |

Sources: [crates/syntax/parser/src/parser/stmt.rs:12-211](), [crates/syntax/parser/src/parser/item.rs:18-526]()

## Code Formatting

The formatter converts AST nodes back into well-formatted REDscript source code with configurable style settings and intelligent layout decisions.

### Formatter Architecture

```mermaid
graph TB
    subgraph "Formatter Entry Point"
        FormatDocument["format_document()"]
        LexWithComments["lex_with_lf_and_comments()"]
        ParseModule["parse(parser::module())"]
        PrefixCollector["PrefixCollector"]
    end
    
    subgraph "Formatting Context"
        FormatCtx["FormatCtx"]
        FormatSettings["FormatSettings"]
        Prefixes["Comment Prefixes"]
        Depth["Indentation Depth"]
        ParentOp["Parent Operation Context"]
    end
    
    subgraph "Formattable Implementations"
        ModuleFormat["Module::format()"]
        ItemFormat["Item::format()"]
        StmtFormat["Stmt::format()"]
        ExprFormat["Expr::format()"]
        TypeFormat["Type::format()"]
    end
    
    subgraph "Layout Helpers"
        SepBy["SepBy separator"]
        SepByMultiline["SepByMultiline"]
        ChainFormat["format_chain()"]
        Indent["Indent helper"]
    end
    
    FormatDocument --> LexWithComments
    FormatDocument --> ParseModule
    FormatDocument --> PrefixCollector
    
    FormatCtx --> FormatSettings
    FormatCtx --> Prefixes
    FormatCtx --> Depth
    FormatCtx --> ParentOp
    
    ModuleFormat --> ItemFormat
    ItemFormat --> StmtFormat
    StmtFormat --> ExprFormat
    ExprFormat --> TypeFormat
    
    ExprFormat --> SepBy
    ExprFormat --> SepByMultiline
    ExprFormat --> ChainFormat
    FormatCtx --> Indent
```

Sources: [crates/syntax/formatter/src/lib.rs:43-81](), [crates/syntax/formatter/src/lib.rs:83-168]()

### Formatting Configuration

The `FormatSettings` struct provides configurable formatting options:

| Setting | Default | Purpose |
|---------|---------|---------|
| `indent` | 2 | Spaces per indentation level |
| `max_width` | 80 | Maximum line width before wrapping |
| `max_chain_fields` | 4 | Max field accesses before line break |
| `max_chain_calls` | 2 | Max method calls before line break |
| `max_chain_operators` | 4 | Max operators before line break |
| `max_chain_total` | 4 | Max total chain elements before line break |
| `trunc_sig_digits` | None | Optional float precision truncation |

Sources: [crates/syntax/formatter/src/lib.rs:14-41]()

### Expression Chain Formatting

The formatter includes sophisticated logic for formatting expression chains, determining when to break lines for readability:

```mermaid
graph TB
    subgraph "Chain Analysis"
        ChainDetection["Detect Chain Type"]
        ChainFields["Count Field Accesses"]
        ChainCalls["Count Method Calls"] 
        ChainOps["Count Operators"]
        WidthCalc["Calculate Total Width"]
    end
    
    subgraph "Chain Types"
        MemberChain["Member Access Chain"]
        CallChain["Method Call Chain"]
        BinOpChain["Binary Operator Chain"]
        MixedChain["Mixed Chain"]
    end
    
    subgraph "Formatting Decision"
        LineBreak["Should Break Lines?"]
        InlineFormat["Inline Format"]
        MultilineFormat["Multiline Format"]
    end
    
    ChainDetection --> ChainFields
    ChainDetection --> ChainCalls
    ChainDetection --> ChainOps
    ChainDetection --> WidthCalc
    
    ChainDetection -.-> MemberChain
    ChainDetection -.-> CallChain
    ChainDetection -.-> BinOpChain
    ChainDetection -.-> MixedChain
    
    ChainFields --> LineBreak
    ChainCalls --> LineBreak
    ChainOps --> LineBreak
    WidthCalc --> LineBreak
    
    LineBreak --> InlineFormat
    LineBreak --> MultilineFormat
```

Sources: [crates/syntax/formatter/src/lib.rs:1008-1100]()

## AST Visitor Pattern

The visitor pattern provides a systematic way to traverse and analyze AST structures without modifying the AST types themselves.

### Visitor Trait Structure

```mermaid
graph TB
    subgraph "AstVisitor Trait"
        VisitModule["visit_module()"]
        VisitItemDecl["visit_item_decl()"]
        VisitStmt["visit_stmt()"]
        VisitExpr["visit_expr()"]
        VisitPattern["visit_pattern()"]
    end
    
    subgraph "Item Visitors"
        VisitImport["visit_import()"]
        VisitClass["visit_class()"]
        VisitStruct["visit_struct()"]
        VisitFunction["visit_function()"]
        VisitField["visit_field()"]
        VisitEnum["visit_enum()"]
    end
    
    subgraph "Statement Visitors"
        VisitLet["visit_let()"]
        VisitIf["visit_if()"]
        VisitWhile["visit_while()"]
        VisitSwitch["visit_switch()"]
        VisitForIn["visit_for_in()"]
        VisitReturn["visit_return()"]
    end
    
    subgraph "Expression Visitors"
        VisitIdent["visit_ident()"]
        VisitConstant["visit_constant()"]
        VisitBinOp["visit_bin_op()"]
        VisitCall["visit_call()"]
        VisitMember["visit_member()"]
        VisitAssign["visit_assign()"]
    end
    
    VisitModule --> VisitItemDecl
    VisitItemDecl --> VisitImport
    VisitItemDecl --> VisitClass
    VisitItemDecl --> VisitStruct
    VisitItemDecl --> VisitFunction
    VisitItemDecl --> VisitField
    VisitItemDecl --> VisitEnum
    
    VisitStmt --> VisitLet
    VisitStmt --> VisitIf
    VisitStmt --> VisitWhile
    VisitStmt --> VisitSwitch
    VisitStmt --> VisitForIn
    VisitStmt --> VisitReturn
    
    VisitExpr --> VisitIdent
    VisitExpr --> VisitConstant
    VisitExpr --> VisitBinOp
    VisitExpr --> VisitCall
    VisitExpr --> VisitMember
    VisitExpr --> VisitAssign
```

The `AstVisitor` trait provides default implementations that recursively visit child nodes, allowing implementations to override only the specific node types they need to handle.

Sources: [crates/syntax/ast/src/visitor.rs:10-366]()

### Node Identification System

The visitor system includes a `NodeId` mechanism for uniquely identifying AST nodes, enabling tracking and caching during traversal:

| Component | Purpose |
|-----------|---------|
| `AstNode` | Enum wrapper for different node types |
| `NodeId` | Unique identifier based on memory address |
| `visit_node()` | Pre-visit hook for all nodes |
| `post_visit_node()` | Post-visit hook for all nodes |

Sources: [crates/syntax/ast/src/visitor.rs:368-421]()

---

# Page: Syntax and Parsing

# Syntax and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap](crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap)
- [crates/compiler/frontend/tests/data/inference.reds](crates/compiler/frontend/tests/data/inference.reds)
- [crates/compiler/frontend/tests/data/interpolation-error.reds](crates/compiler/frontend/tests/data/interpolation-error.reds)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@interpolation-error.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@interpolation-error.reds.snap)
- [crates/syntax/ast/src/span.rs](crates/syntax/ast/src/span.rs)
- [crates/syntax/ast/src/visitor.rs](crates/syntax/ast/src/visitor.rs)
- [crates/syntax/parser/src/lib.rs](crates/syntax/parser/src/lib.rs)
- [crates/syntax/parser/src/parser.rs](crates/syntax/parser/src/parser.rs)
- [crates/syntax/parser/src/parser/expr.rs](crates/syntax/parser/src/parser/expr.rs)
- [crates/syntax/parser/src/parser/item.rs](crates/syntax/parser/src/parser/item.rs)
- [crates/syntax/parser/src/parser/stmt.rs](crates/syntax/parser/src/parser/stmt.rs)

</details>



This document covers the lexical analysis, parsing, and Abstract Syntax Tree (AST) construction components of the REDscript compiler. The syntax processing system transforms REDscript source code into structured AST representations that can be analyzed and compiled by downstream components.

For information about AST manipulation and code formatting, see [Code Formatting](#5.2). For details about the compiler frontend that consumes these ASTs, see [Compiler Frontend](#4.2).

## Overview

The syntax and parsing system implements a complete lexer and parser for the REDscript language using the `chumsky` parser combinator library. The system is organized into distinct phases that transform source code through tokens into a fully-structured AST with complete source location tracking.

## Parsing Pipeline

The parsing process follows a multi-stage pipeline that processes REDscript source code into structured representations:

```mermaid
flowchart TD
    Source["REDscript Source Code"] --> Lexer["lexer::lex()"]
    Lexer --> Tokens["Vec<(Token, Span)>"]
    Tokens --> Parser["Parser Combinators"]
    
    subgraph "Parser Modules"
        ExprParser["expr.rs<br/>Expression Parser"]
        ItemParser["item.rs<br/>Item Parser"] 
        StmtParser["stmt.rs<br/>Statement Parser"]
        ModuleParser["module()<br/>Module Parser"]
    end
    
    Parser --> ExprParser
    Parser --> ItemParser
    Parser --> StmtParser
    Parser --> ModuleParser
    
    ExprParser --> AST["Abstract Syntax Tree"]
    ItemParser --> AST
    StmtParser --> AST
    ModuleParser --> AST
    
    AST --> SourceModule["SourceModule<'src>"]
    
    subgraph "Error Handling"
        LexErrors["Lex Errors"]
        ParseErrors["Parse Errors"]
        Diagnostics["Error::Parse/Error::Lex"]
    end
    
    Lexer -.-> LexErrors
    Parser -.-> ParseErrors
    LexErrors --> Diagnostics
    ParseErrors --> Diagnostics
```

**Sources:** [crates/syntax/parser/src/lib.rs:30-127](), [crates/syntax/parser/src/parser.rs:71-101]()

## Lexical Analysis

The lexer converts raw source text into a stream of tokens with associated span information. The lexing process handles comments, string interpolation, and various literal types.

### Token Types and Lexing

The lexer produces tokens defined in the `Token` enum and provides configurable lexing modes:

```mermaid
graph TD
    SourceText["Source Text"] --> LexerConfig{"Lexer Configuration"}
    LexerConfig -->|"keep_lf_and_comments=false"| StandardLex["lex()"]
    LexerConfig -->|"keep_lf_and_comments=true"| ExtendedLex["lex_with_lf_and_comments()"]
    
    StandardLex --> TokenStream["Vec<(Token, Span)>"]
    ExtendedLex --> ExtendedTokenStream["Vec<(Token, Span)><br/>with Comments & LF"]
    
    subgraph "Token Categories"
        Literals["Literals<br/>Int, Float, String, etc."]
        Keywords["Keywords<br/>func, class, if, etc."]
        Operators["Operators<br/>+, -, ==, etc."]
        Delimiters["Delimiters<br/>{}, [], (), etc."]
        Identifiers["Identifiers<br/>Variable names"]
    end
    
    TokenStream --> Literals
    TokenStream --> Keywords
    TokenStream --> Operators
    TokenStream --> Delimiters
    TokenStream --> Identifiers
```

The lexer supports specialized string types including interpolated strings with embedded expressions:

| Token Type | Example | Description |
|------------|---------|-------------|
| `String` | `"hello"` | Standard string literal |
| `InterpStr` | `s"value: \(expr)"` | Interpolated string with expressions |
| `CName` | `n"identifier"` | CName literal |
| `ResRef` | `r"resource"` | Resource reference |
| `TdbId` | `t"tweakdb_id"` | TweakDB identifier |

**Sources:** [crates/syntax/parser/src/lib.rs:75-114](), [crates/syntax/parser/src/parser/expr.rs:84-94]()

## Parser Architecture

The parser uses recursive descent parsing with combinator patterns, organized into specialized modules for different language constructs.

### Parser Module Organization

```mermaid
graph TB
    ParserLib["parser/lib.rs<br/>Main Interface"] --> ParserMod["parser.rs<br/>Coordination"]
    
    ParserMod --> ExprMod["expr.rs<br/>Expression Parsing"]
    ParserMod --> ItemMod["item.rs<br/>Item Parsing"]
    ParserMod --> StmtMod["stmt.rs<br/>Statement Parsing"]
    
    subgraph "Expression Parsing"
        ExprMod --> BinOps["Binary Operators<br/>climb_prec()"]
        ExprMod --> Literals["Literals & Constants"]
        ExprMod --> Calls["Function Calls"]
        ExprMod --> Members["Member Access"]
        ExprMod --> Lambda["Lambda Expressions"]
    end
    
    subgraph "Item Parsing"
        ItemMod --> Functions["function()"]
        ItemMod --> Classes["aggregate()"]
        ItemMod --> Enums["enum_()"]
        ItemMod --> Fields["field()"]
        ItemMod --> Imports["import()"]
    end
    
    subgraph "Statement Parsing" 
        StmtMod --> ControlFlow["if, while, for"]
        StmtMod --> LetStmt["let statements"]
        StmtMod --> Switch["switch statements"]
        StmtMod --> Patterns["Pattern matching"]
    end
    
    subgraph "Recursive Structure"
        RecursiveDecl["Recursive::declare()"]
        RecursiveDefine["recursive.define()"]
        RecursiveDecl --> RecursiveDefine
    end
    
    ParserMod --> RecursiveDecl
```

**Sources:** [crates/syntax/parser/src/parser.rs:71-101](), [crates/syntax/parser/src/parser/expr.rs:13-26](), [crates/syntax/parser/src/parser/item.rs:18-39]()

### Expression Parsing

The expression parser handles operator precedence using a precedence climbing algorithm and supports complex expression types:

```mermaid
graph TD
    ExprEntry["expr_with_span_rec()"] --> ExprImpl["expr_with_span_impl()"]
    
    ExprImpl --> Atoms["Atomic Expressions"]
    ExprImpl --> MemberChain["Member Access Chain"]
    ExprImpl --> UnaryOps["Unary Operators"]
    ExprImpl --> BinaryOps["Binary Operators"]
    ExprImpl --> Ternary["Ternary Conditional"]
    ExprImpl --> Assignment["Assignment"]
    
    subgraph "Atomic Expressions"
        Atoms --> Values["Literals<br/>null, true, numbers, strings"]
        Atoms --> Idents["Identifiers"]
        Atoms --> Arrays["Array Literals"]
        Atoms --> NewExpr["new expressions"]
        Atoms --> LambdaExpr["Lambda expressions"]
        Atoms --> InterpStr["Interpolated Strings"]
    end
    
    subgraph "Precedence Climbing"
        BinaryOps --> ClimbPrec["climb_prec()"]
        ClimbPrec --> OpPrec["BinOp::precedence()"]
        ClimbPrec --> OpAssoc["BinOp::assoc()"]
    end
    
    subgraph "Member Access"
        MemberChain --> MemberAccess["obj.field"]
        MemberChain --> ArrayAccess["obj[index]"]
        MemberChain --> FuncCall["obj.method()"]
        MemberChain --> TypeArgs["func<T>()"]
    end
```

**Sources:** [crates/syntax/parser/src/parser/expr.rs:13-278](), [crates/syntax/parser/src/parser/expr.rs:280-310]()

## AST Construction

The parser produces strongly-typed AST nodes with comprehensive span information for all source locations.

### AST Node Types

```mermaid
classDiagram
    class SourceModule {
        +path: Option~Path~
        +items: Box~[ItemDeclT]~
    }
    
    class ItemDeclT {
        +annotations: Box~[Annotation]~
        +visibility: Option~Visibility~
        +qualifiers: ItemQualifiers
        +item: Item
    }
    
    class ExprT {
        +Ident(name)
        +Constant(value)
        +BinOp{lhs, op, rhs}
        +Call{expr, type_args, args}
        +Member{expr, member}
        +Lambda{params, body}
    }
    
    class StmtT {
        +Let{name, typ, value}
        +If{blocks, else_}
        +While(block)
        +Switch{expr, cases, default}
        +Return(expr)
    }
    
    class Span {
        +start: u32
        +end: u32  
        +file: FileId
    }
    
    SourceModule --> ItemDeclT
    ItemDeclT --> ExprT
    ItemDeclT --> StmtT
    ExprT --> Span
    StmtT --> Span
```

All AST nodes are parameterized by an `AstKind` that determines whether they include span information:

| Type Alias | Description |
|------------|-------------|
| `SourceExpr<'src>` | Expression with span: `(Expr<'src>, Span)` |
| `SourceStmt<'src>` | Statement with span: `(Stmt<'src>, Span)` |
| `SourceItem<'src>` | Item with span: `(Item<'src>, Span)` |

**Sources:** [crates/syntax/ast/src/span.rs:3-133](), [crates/syntax/ast/src/visitor.rs:368-396]()

## Error Handling and Recovery

The parser provides comprehensive error handling with source location tracking and recovery strategies.

### Error Types and Diagnostics

```mermaid
graph TD
    ParseInput["Parser Input"] --> ParserCombinator["Parser Combinator"]
    ParserCombinator --> Success["Successful Parse"]
    ParserCombinator --> Errors["Parse Errors"]
    
    subgraph "Error Categories"
        Errors --> LexError["Error::Lex<br/>Lexical errors"]
        Errors --> ParseError["Error::Parse<br/>Syntax errors"]
    end
    
    subgraph "Error Recovery"
        Recovery["Error Recovery"]
        Recovery --> NestedDelims["nested_delimiters()"]
        Recovery --> Validation["validate()"]
        Recovery --> Context["as_context()"]
    end
    
    ParserCombinator --> Recovery
    Recovery --> PartialAST["Partial AST with Errors"]
    
    subgraph "Error Display"
        LexError --> ErrorDisplay["ErrorDisplay"]
        ParseError --> ErrorDisplay
        ErrorDisplay --> SourceMap["SourceMap lookup"]
        ErrorDisplay --> UserMessage["User-friendly message"]
    end
    
    subgraph "Span Information"
        SpanInfo["Span tracking"]
        SpanInfo --> FileId["FileId"]
        SpanInfo --> Position["start/end positions"]
        SpanInfo --> LineCol["line/column mapping"]
    end
    
    Errors --> SpanInfo
```

The error system provides detailed diagnostics with source context:

```
[PARSE_ERR] At example.reds:5:10
  return i;
         ^
unexpected '.' in statement
```

**Sources:** [crates/syntax/parser/src/lib.rs:141-230](), [crates/syntax/parser/src/parser/expr.rs:18-26]()

## Public API and Entry Points

The syntax parser provides several entry points for different parsing needs:

### Main Parsing Functions

```mermaid
graph TD
    ClientCode["Client Code"] --> ParseFunctions["Parse Functions"]
    
    subgraph "Batch Parsing"
        ParseFunctions --> ParseModules["parse_modules()"]
        ParseModules --> MultiFile["Multiple files"]
        ParseModules --> ModuleList["Vec<SourceModule>"]
    end
    
    subgraph "Individual Parsing"
        ParseFunctions --> ParseModule["parse_module()"]
        ParseFunctions --> ParseExpr["parse_expr()"]
        ParseFunctions --> ParseStmt["parse_stmt()"]
        ParseFunctions --> ParseItem["parse_item()"]
        
        ParseModule --> SingleModule["SourceModule"]
        ParseExpr --> Expression["SourceExpr"]
        ParseStmt --> Statement["SourceStmt"]
        ParseItem --> Item["SourceItem"]
    end
    
    subgraph "Internal Pipeline"
        ParsePipeline["parse!() macro"]
        ParsePipeline --> LexStep["lex(src, file)"]
        ParsePipeline --> ParseStep["parse(parser, tokens, file)"]
        
        LexStep --> TokenResult["(Option<Tokens>, Vec<Error>)"]
        ParseStep --> ASTResult["(Option<AST>, Vec<Error>)"]
    end
    
    ParseModule --> ParsePipeline
    ParseExpr --> ParsePipeline
    ParseStmt --> ParsePipeline
    ParseItem --> ParsePipeline
```

### Usage Patterns

The typical usage pattern for parsing REDscript code:

| Function | Input | Output | Use Case |
|----------|-------|--------|----------|
| `parse_modules()` | `[(FileId, &str)]` | `(Vec<SourceModule>, Vec<Error>)` | Batch compilation |
| `parse_module()` | `(&str, FileId)` | `(Option<SourceModule>, Vec<Error>)` | Single file |
| `parse_expr()` | `(&str, FileId)` | `(Option<SourceExpr>, Vec<Error>)` | Expression evaluation |
| `parse_stmt()` | `(&str, FileId)` | `(Option<SourceStmt>, Vec<Error>)` | REPL/interactive |

All parsing functions return both the parsed result (if successful) and any errors encountered, allowing for partial parsing and comprehensive error reporting.

**Sources:** [crates/syntax/parser/src/lib.rs:30-74](), [crates/syntax/parser/src/lib.rs:17-28]()

---

# Page: Code Formatting

# Code Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/syntax/formatter/src/lib.rs](crates/syntax/formatter/src/lib.rs)
- [crates/syntax/formatter/tests/data/commented.reds](crates/syntax/formatter/tests/data/commented.reds)
- [crates/syntax/formatter/tests/data/control-flow.reds](crates/syntax/formatter/tests/data/control-flow.reds)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@commented.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@commented.reds.snap)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@operators.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@operators.reds.snap)

</details>



This document covers the REDscript code formatter, which provides automated code style standardization for REDscript source files. The formatter transforms parsed Abstract Syntax Trees (AST) back into consistently styled source code while preserving comments and semantic meaning.

For information about parsing and AST construction, see [Syntax and Parsing](#5.1). For decompilation workflows that also utilize formatting, see [Decompilation](#5.3).

## Core Architecture

The formatter operates as a post-parsing transformation that takes a parsed AST and produces formatted source code. The system is built around the `Formattable` trait which defines how each AST node type should be rendered.

```mermaid
flowchart TD
    Source["Source Code"] --> Lexer["lex_with_lf_and_comments"]
    Lexer --> Tokens["Token Stream with Comments"]
    Tokens --> Parser["parse(parser::module())"]
    Parser --> AST["Module AST"]
    
    Tokens --> WSCollector["PrefixCollector"]
    WSCollector --> Prefixes["Comment/Whitespace Map"]
    
    AST --> FormatCtx["FormatCtx"]
    Prefixes --> FormatCtx
    Settings["FormatSettings"] --> FormatCtx
    
    FormatCtx --> Formatter["AST.as_fmt()"]
    Formatter --> Output["Formatted Source"]
    
    Formatter --> FormattableImpls["Formattable Implementations"]
    FormattableImpls --> ChainFormat["Chain Expression Formatting"]
    FormattableImpls --> SepBy["SepBy/SepByMultiline"]
    FormattableImpls --> IndentLogic["Indentation Logic"]
```

**Sources:** [crates/syntax/formatter/src/lib.rs:43-81]()

## Configuration System

The formatter behavior is controlled through the `FormatSettings` struct, which defines various formatting preferences and constraints.

| Setting | Default | Purpose |
|---------|---------|---------|
| `indent` | 2 | Number of spaces per indentation level |
| `max_width` | 80 | Maximum line width before wrapping |
| `max_chain_fields` | 4 | Maximum field accesses before line breaking |
| `max_chain_calls` | 2 | Maximum method calls before line breaking |
| `max_chain_operators` | 4 | Maximum operators before line breaking |
| `max_chain_total` | 4 | Maximum total chain length before breaking |
| `trunc_sig_digits` | None | Optional floating-point precision truncation |

```mermaid
graph TD
    FormatSettings["FormatSettings"] --> DEFAULT["DEFAULT constant"]
    FormatSettings --> DefaultImpl["Default::default()"]
    
    FormatSettings --> FormatCtx["FormatCtx"]
    FormatCtx --> IndentCalc["Indent Calculation"]
    FormatCtx --> LineBreaking["Line Breaking Logic"]
    FormatCtx --> ChainLimits["Chain Expression Limits"]
    
    IndentCalc --> ws["ws() method"]
    LineBreaking --> SepByMultiline["SepByMultiline"]
    ChainLimits --> format_chain["format_chain function"]
```

**Sources:** [crates/syntax/formatter/src/lib.rs:14-41]()

## Formatting Context

The `FormatCtx` struct carries formatting state throughout the AST traversal, managing indentation depth, parent operation context, and access to settings and comment prefixes.

```mermaid
graph TB
    FormatCtx["FormatCtx"] --> settings["&FormatSettings"]
    FormatCtx --> prefixes["&HashMap<NodeId, Vec<Prefix>>"]
    FormatCtx --> depth["u16 depth"]
    FormatCtx --> parent["Option<ParentOp>"]
    
    FormatCtx --> Methods["Context Methods"]
    Methods --> bump["bump(n: u16)"]
    Methods --> decrement["decrement()"]
    Methods --> ws["ws() -> Indent"]
    Methods --> with_parent_op["with_parent_op(ParentOp)"]
    Methods --> node_prefix["node_prefix(NodeId)"]
    
    ParentOp["ParentOp"] --> TopPrec["TopPrec"]
    ParentOp --> Unary["Unary"]
    ParentOp --> BinaryLhs["BinaryLhs(BinOp)"]
```

**Sources:** [crates/syntax/formatter/src/lib.rs:83-168]()

## Formattable Trait System

The core formatting interface is the `Formattable` trait, implemented by all AST node types to define their textual representation.

```mermaid
graph TD
    Formattable["trait Formattable"] --> format_method["format(&self, f, ctx) -> fmt::Result"]
    
    Implementations["Implementations"] --> ModuleImpl["Module<K>"]
    Implementations --> ItemDeclImpl["ItemDecl<K>"]
    Implementations --> ItemImpl["Item<K>"]
    Implementations --> ExprImpl["Expr<K>"]
    Implementations --> StmtImpl["Stmt<K>"]
    Implementations --> TypeImpl["Type<K>"]
    
    SyntaxOps["trait SyntaxOps"] --> as_fmt["as_fmt(ctx) -> DisplayProxy"]
    Formattable --> SyntaxOps
    
    DisplayProxy["DisplayProxy<A>"] --> Display["impl Display"]
    Display --> FormatCall["calls A.format(f, ctx)"]
```

Key implementations handle different language constructs:

- `Module`: Formats module declarations and item collections
- `ItemDecl`: Handles annotations, documentation, qualifiers, and visibility
- `Expr`: Comprehensive expression formatting including chains and operators
- `Stmt`: Control flow statements with proper indentation
- `Type`: Type annotations and generic parameters

**Sources:** [crates/syntax/formatter/src/lib.rs:170-996]()

## Expression Chain Formatting

The formatter includes sophisticated logic for handling method chains, field accesses, and binary operator sequences to maintain readability.

```mermaid
flowchart TD
    ChainExpr["Chain Expression"] --> Analyze["Analyze Chain Structure"]
    Analyze --> ChainTypes["Chain Types"]
    
    ChainTypes --> Member["Chain::Member(name)"]
    ChainTypes --> Call["Chain::Call(name, type_args, args)"]
    ChainTypes --> Op["Chain::Op(BinOp, rhs)"]
    ChainTypes --> Index["Chain::Index(expr)"]
    
    Analyze --> Limits["Check Limits"]
    Limits --> FieldLimit["max_chain_fields"]
    Limits --> CallLimit["max_chain_calls"]
    Limits --> OpLimit["max_chain_operators"]
    Limits --> TotalLimit["max_chain_total"]
    
    Limits --> Decision["Breaking Decision"]
    Decision --> Inline["Inline Formatting"]
    Decision --> Multiline["Multi-line Formatting"]
    
    Multiline --> Indented["Indented Chain Elements"]
    Inline --> SingleLine["Single Line Output"]
```

**Sources:** [crates/syntax/formatter/src/lib.rs:997-1115]()

## Comment and Whitespace Preservation

The formatter preserves comments and meaningful whitespace through a prefix collection system that associates comments with AST nodes.

```mermaid
graph TD
    PrefixCollector["PrefixCollector"] --> AstVisitor["impl AstVisitor"]
    PrefixCollector --> ws_tokens["Vec<(Token, Span)>"]
    
    VisitPattern["visit_* methods"] --> collect["Collect comments for NodeId"]
    collect --> PrefixTypes["Prefix Types"]
    
    PrefixTypes --> LineComment["LineComment(&str)"]
    PrefixTypes --> BlockComment["BlockComment(&str)"]
    PrefixTypes --> LineBreak["LineBreak"]
    
    FormatCtx --> node_prefix["node_prefix(NodeId)"]
    node_prefix --> ConvertComments["Convert to Display"]
    ConvertComments --> InlineConversion["Line -> Block for inline"]
    ConvertComments --> PreserveBlock["Preserve Block comments"]
```

**Sources:** [crates/syntax/formatter/src/lib.rs:50-68](), [crates/syntax/formatter/src/lib.rs:143-167]()

## Multi-line Layout System

The formatter includes intelligent multi-line layout for function parameters, array literals, and other comma-separated constructs.

```mermaid
graph TD
    SepByMultiline["SepByMultiline<I>"] --> iter["Iterator I"]
    SepByMultiline --> separator["&'static str"]
    SepByMultiline --> ctx["FormatCtx"]
    SepByMultiline --> padding["&'static str"]
    
    WidthCalc["Width Calculation"] --> ApproxWidth["sum(item.approx_width())"]
    WidthCalc --> SeparatorWidth["separator.len() * count"]
    
    Decision["Layout Decision"] --> WidthCheck["current_indent + width > max_width"]
    Decision --> SingleLine["Single Line: SepBy"]
    Decision --> MultiLine["Multi-line with bump(1)"]
    
    MultiLine --> IndentedItems["Each item on new line"]
    MultiLine --> TrailingComma["Proper separator handling"]
```

**Sources:** [crates/syntax/formatter/src/lib.rs:916-969]()

## Test Infrastructure

The formatter includes comprehensive test coverage through snapshot testing that verifies formatting consistency across various REDscript language constructs.

```mermaid
graph LR
    TestData["tests/data/*.reds"] --> Formatter["format_document"]
    Formatter --> Snapshots["tests/snapshots/*.snap"]
    
    TestCases["Test Cases"] --> ControlFlow["control-flow.reds"]
    TestCases --> Operators["operators.reds"] 
    TestCases --> Comments["commented.reds"]
    
    ControlFlow --> Features["Tests Features"]
    Features --> IfElse["if/else chains"]
    Features --> Loops["while/for loops"]
    Features --> Switch["switch statements"]
    Features --> Patterns["pattern matching"]
    Features --> Lambdas["lambda expressions"]
```

**Sources:** [crates/syntax/formatter/tests/data/control-flow.reds](), [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap]()

---

# Page: Decompilation

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/inputs.rs](crates/compiler/backend/src/inputs.rs)
- [crates/compiler/backend/src/lib.rs](crates/compiler/backend/src/lib.rs)
- [crates/decompiler/src/decompiler.rs](crates/decompiler/src/decompiler.rs)
- [crates/decompiler/src/lib.rs](crates/decompiler/src/lib.rs)
- [crates/io/src/definition.rs](crates/io/src/definition.rs)

</details>



The decompilation system converts compiled REDscript bytecode back into readable source code. It takes `ScriptBundle` files containing compiled definitions and bytecode instructions, and reconstructs the original AST structure and source code representations. This enables reverse engineering, debugging, and analysis of compiled REDscript code.

For information about the compilation process that creates these bundles, see [Compiler Backend](#4.3). For details about the AST structures produced by decompilation, see [AST Structure](#6.3).

## Architecture Overview

The decompilation system consists of several layers that progressively reconstruct source code from binary representations:

```mermaid
graph TD
    Bundle["ScriptBundle<br/>(Binary Format)"] --> Loader["Definition Loader"]
    Bundle --> Instructions["Bytecode Instructions"]
    
    Loader --> TypeDefs["Type Definitions"]
    Loader --> ClassDefs["Class Definitions"] 
    Loader --> EnumDefs["Enum Definitions"]
    Loader --> FunctionDefs["Function Definitions"]
    
    Instructions --> CFAnalysis["Control Flow Analysis"]
    CFAnalysis --> CFGraph["ControlFlowBlock"]
    
    subgraph "Core Decompiler"
        Decompiler["Decompiler Struct"]
        ExprDecomp["Expression Decompiler"]
        StmtDecomp["Statement Decompiler"]
    end
    
    TypeDefs --> Decompiler
    ClassDefs --> Decompiler
    EnumDefs --> Decompiler
    FunctionDefs --> Decompiler
    CFGraph --> Decompiler
    
    Decompiler --> ExprDecomp
    Decompiler --> StmtDecomp
    
    ExprDecomp --> AST["AST Nodes"]
    StmtDecomp --> AST
    
    AST --> Formatter["Code Formatter"]
    Formatter --> Source["REDscript Source Code"]
```

Sources: [crates/decompiler/src/lib.rs:1-328](), [crates/decompiler/src/decompiler.rs:1-713]()

## Decompilation Pipeline

The decompilation process follows a structured pipeline that handles different types of program elements:

```mermaid
flowchart TD
    Input["ScriptBundle Input"] --> DefFilter["Definition Filter"]
    
    DefFilter --> ClassPath["Class Definitions"]
    DefFilter --> FuncPath["Function Definitions"] 
    DefFilter --> EnumPath["Enum Definitions"]
    DefFilter --> FieldPath["Field Definitions"]
    
    ClassPath --> ClassDecomp["decompile_class()"]
    FuncPath --> FuncDecomp["decompile_function()"]
    EnumPath --> EnumDecomp["decompile_enum()"]
    FieldPath --> FieldDecomp["decompile_field()"]
    
    ClassDecomp --> ClassAST["ast::Aggregate"]
    FuncDecomp --> FuncAST["ast::Function"]
    EnumDecomp --> EnumAST["ast::Enum"]
    FieldDecomp --> FieldAST["ast::Field"]
    
    FuncDecomp --> BodyAnalysis["Function Body Analysis"]
    BodyAnalysis --> CFBuild["build_control_flow()"]
    CFBuild --> BlockDecomp["decompile_block()"]
    BlockDecomp --> FuncAST
    
    ClassAST --> ItemDecl["ast::ItemDecl"]
    FuncAST --> ItemDecl
    EnumAST --> ItemDecl
    FieldAST --> ItemDecl
    
    ItemDecl --> Output["Decompiled Source"]
```

The main entry point `decompile_all()` returns an iterator that processes each definition in the bundle according to its type, filtering out irrelevant definitions and routing each to the appropriate specialized decompiler.

Sources: [crates/decompiler/src/lib.rs:36-48]()

## Definition Decompilation

### Class Decompilation

The `decompile_class()` function reconstructs class definitions from the binary format:

| Component | Binary Source | AST Target | Process |
|-----------|---------------|------------|---------|
| Class Name | `class.name()` → Bundle String Pool | `ast::Aggregate.name` | Extract and demangle name |
| Base Class | `class.base()` → Referenced Class | `ast::Aggregate.base` | Resolve base class reference |
| Fields | `class.fields()` → Field Indices | `ast::Aggregate.members` | Decompile each field |
| Methods | `class.methods()` → Function Indices | `ast::Aggregate.members` | Decompile each method |
| Qualifiers | `class.flags()` | `ast::ItemQualifiers` | Extract flags like abstract, final, native |

The process handles inheritance by resolving base class references and reconstructs the complete class hierarchy.

Sources: [crates/decompiler/src/lib.rs:50-89]()

### Function Decompilation

Function decompilation involves multiple stages:

```mermaid
graph TD
    FuncDef["Function Definition"] --> MetaExtract["Extract Metadata"]
    MetaExtract --> ParamExtract["Extract Parameters"]
    MetaExtract --> ReturnExtract["Extract Return Type"]
    MetaExtract --> BodyCheck["Check Function Body"]
    
    ParamExtract --> ParamAST["ast::Param[]"]
    ReturnExtract --> ReturnAST["Option<ast::Type>"]
    
    BodyCheck --> EmptyBody["Empty/Native Body"]
    BodyCheck --> CodeBody["Has Bytecode"]
    
    EmptyBody --> NoBody["None"]
    CodeBody --> CFAnalysis["Control Flow Analysis"]
    CFAnalysis --> Decompiler["Core Decompiler"]
    Decompiler --> BlockAST["ast::Block"]
    
    ParamAST --> FuncAST["ast::Function"]
    ReturnAST --> FuncAST
    NoBody --> FuncAST
    BlockAST --> FuncAST
```

The function decompiler handles both native functions (which have no body) and user-defined functions (which require bytecode decompilation).

Sources: [crates/decompiler/src/lib.rs:118-164]()

### Enum and Field Decompilation

Enum decompilation is straightforward, extracting variants and their integer values:

- **Enum Variants**: Each `EnumValueIndex` is resolved to extract the variant name and numeric value
- **Enum Declaration**: The enum name and visibility are extracted from the definition

Field decompilation extracts field metadata including type information, visibility, and qualifiers like `const`, `native`, and `persistent`.

Sources: [crates/decompiler/src/lib.rs:91-116](), [crates/decompiler/src/lib.rs:166-186]()

## Function Body Decompilation

The core `Decompiler` struct handles the complex process of reconstructing function bodies from bytecode:

```mermaid
graph TD
    subgraph "Decompiler State"
        FuncRef["Function Reference"]
        Bundle["ScriptBundle"]
        CodeIter["CodeIter<Offset>"]
        CFBlock["ControlFlowBlock"]
        Liveness["HashMap<LocalIndex, Bounds>"]
        Declared["HashSet<Declaration>"]
    end
    
    CodeIter --> InstrConsume["consume_instr()"]
    InstrConsume --> StmtDecomp["consume_stmt()"]
    InstrConsume --> ExprDecomp["consume_expr()"]
    
    StmtDecomp --> ControlStmt["Control Flow Statements"]
    StmtDecomp --> ExprStmt["Expression Statements"]
    
    ControlStmt --> Switch["Switch Statements"]
    ControlStmt --> IfElse["If/Else Statements"] 
    ControlStmt --> While["While Loops"]
    ControlStmt --> Return["Return Statements"]
    
    ExprDecomp --> Constants["Constant Expressions"]
    ExprDecomp --> Variables["Variable References"]
    ExprDecomp --> Calls["Function Calls"]
    ExprDecomp --> Operations["Operators & Intrinsics"]
    
    Liveness --> VarLifetime["Variable Lifetime Analysis"]
    VarLifetime --> LocalDecl["Local Variable Declarations"]
```

The decompiler maintains several critical pieces of state to ensure accurate reconstruction:

- **Variable Liveness**: Tracks the lifetime bounds of local variables to determine declaration points
- **Declaration Tracking**: Prevents duplicate variable declarations
- **Control Flow Context**: Uses the control flow graph to properly structure nested statements

Sources: [crates/decompiler/src/decompiler.rs:35-63]()

## Control Flow Reconstruction

The decompiler reconstructs high-level control flow statements from bytecode jump instructions:

### Conditional Statements

```mermaid
graph LR
    JumpIfFalse["JumpIfFalse Instruction"] --> CondCheck["Check Block Type"]
    CondCheck --> WhileLoop["BlockType::While"]
    CondCheck --> IfStmt["BlockType::Conditional"]
    
    WhileLoop --> WhileAST["ast::Stmt::While"]
    IfStmt --> IfElseChain["If/Else Chain"]
    IfElseChain --> IfAST["ast::Stmt::If"]
```

The system distinguishes between different control flow patterns by analyzing the control flow block types and jump targets.

Sources: [crates/decompiler/src/decompiler.rs:189-250]()

### Switch Statements

Switch statement reconstruction involves processing multiple bytecode instructions:

1. **Switch Instruction**: Initiates the switch and provides the scrutinee expression
2. **SwitchLabel Instructions**: Define individual case labels and their jump targets  
3. **SwitchDefault Instruction**: Handles the default case

The decompiler tracks case boundaries and exit points to properly reconstruct the nested case blocks.

Sources: [crates/decompiler/src/decompiler.rs:105-163]()

## Expression Reconstruction

Expression decompilation maps bytecode instructions back to AST expression nodes:

| Instruction Category | Examples | AST Result |
|---------------------|----------|------------|
| Constants | `I32Const`, `StringConst`, `TrueConst` | `ast::Constant` variants |
| Variables | `Local`, `Param` | `ast::Expr::Ident` |
| Member Access | `ObjectField`, `StructField` | `ast::Expr::Member` |
| Function Calls | `InvokeStatic`, `InvokeVirtual` | `ast::Expr::Call` |
| Operators | `Equals`, `ArrayElement` | `ast::Expr::BinOp`, `ast::Expr::Index` |
| Intrinsics | `ArraySize`, `ToString` | `ast::Expr::Call` with intrinsic names |
| Type Operations | `DynamicCast`, `FromVariant` | `ast::Expr::DynCast`, parameterized calls |

### Intrinsic Function Mapping

The decompiler maps many bytecode instructions to intrinsic function calls:

- **Array Operations**: `ArraySize` → `"ArraySize"`, `ArrayPush` → `"ArrayPush"`
- **Type Conversions**: `ToString` → `"ToString"`, `EnumToI32` → `"EnumInt"`
- **Reference Operations**: `RefToBool` → `"IsDefined"`

Sources: [crates/decompiler/src/decompiler.rs:274-571]()

## Configuration and Verbosity

The decompilation system supports configuration through the `Settings` struct:

```mermaid
graph TD
    Settings["Settings Struct"] --> Verbosity["Verbosity Level"]
    Settings --> OmitBodies["omit_function_bodies"]
    
    Verbosity --> Quiet["Quiet (Default)"]
    Verbosity --> Verbose["Verbose"]
    
    Quiet --> HideRef["Hide Reference Conversions"]
    Verbose --> ShowRef["Show WeakRefToRef, RefToWeakRef"]
    
    OmitBodies --> SkipDecomp["Skip Function Body Decompilation"]
    OmitBodies --> HeaderOnly["Generate Headers Only"]
```

- **Verbosity Control**: Determines whether reference conversion instructions are shown explicitly or hidden
- **Body Omission**: Allows generating function signatures without decompiling the implementation bodies

Sources: [crates/decompiler/src/lib.rs:18-34](), [crates/decompiler/src/decompiler.rs:14-19]()

---

# Page: Runtime and I/O

# Runtime and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/reds/boot.reds](assets/reds/boot.reds)
- [crates/compiler/backend/tests/data/implicit-convert.reds](crates/compiler/backend/tests/data/implicit-convert.reds)
- [crates/compiler/backend/tests/data/patmat.reds](crates/compiler/backend/tests/data/patmat.reds)
- [crates/compiler/backend/tests/data/result-type.reds](crates/compiler/backend/tests/data/result-type.reds)
- [crates/compiler/backend/tests/data/super.reds](crates/compiler/backend/tests/data/super.reds)
- [crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap](crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap)
- [crates/compiler/frontend/src/modules.rs](crates/compiler/frontend/src/modules.rs)
- [crates/io/src/bundle.rs](crates/io/src/bundle.rs)
- [crates/io/src/instr.rs](crates/io/src/instr.rs)
- [crates/scc/shared/src/report.rs](crates/scc/shared/src/report.rs)
- [crates/syntax/formatter/tests/formatted.rs](crates/syntax/formatter/tests/formatted.rs)

</details>



This section documents the runtime support systems and data serialization mechanisms that enable REDscript execution. The runtime and I/O subsystem consists of three main components: the Boot Library providing intrinsic functions, the Bundle Format for binary script serialization, and the AST data structures. For information about the compilation pipeline that produces these runtime artifacts, see [Compiler Components](#4). For details about language-level processing, see [Language Processing](#5).

## System Overview

The runtime and I/O infrastructure provides the foundation for REDscript execution through three interconnected subsystems:

```mermaid
graph TB
    subgraph "Runtime Support"
        BootLib["boot.reds<br/>Boot Library"]
        Intrinsics["Intrinsic Functions"]
        BootLib --> Intrinsics
    end
    
    subgraph "Data Serialization"
        Bundle["ScriptBundle"]
        BundleReader["BundleReader"]
        BundleWriter["WriteableBundle"]
        Bundle --> BundleReader
        Bundle --> BundleWriter
    end
    
    subgraph "Memory Representation"
        AST["AST Nodes"]
        Definitions["Definition Types"]
        StringPools["StringPool Collections"]
        AST --> Definitions
        Bundle --> StringPools
    end
    
    subgraph "Runtime Engine"
        InstrSet["Instruction Set"]
        TypeSystem["Runtime Types"]
        InstrSet --> TypeSystem
    end
    
    Intrinsics -.-> InstrSet
    Definitions --> Bundle
    TypeSystem --> Bundle
    
    Compiler[Compiler Backend] --> Bundle
    Runtime[REDengine Runtime] --> Bundle
    Runtime --> Intrinsics
```

**Sources:** [assets/reds/boot.reds](), [crates/io/src/bundle.rs](), [crates/io/src/instr.rs]()

## Boot Library Integration

The boot library serves as the bridge between compiled REDscript code and the runtime engine, providing essential intrinsic functions that cannot be implemented in REDscript itself:

```mermaid
graph LR
    subgraph "Array Operations"
        ArrayClear["ArrayClear<A>"]
        ArraySize["ArraySize<A>"]
        ArrayPush["ArrayPush<A>"]
        ArrayPop["ArrayPop<A>"]
        ArrayResize["ArrayResize<A>"]
    end
    
    subgraph "Type Conversions"
        ToString["ToString<A>"]
        EnumInt["EnumInt<A>"]
        IntEnum["IntEnum<A>"]
        ToVariant["ToVariant<A>"]
        FromVariant["FromVariant<A>"]
    end
    
    subgraph "Reference Management"
        AsRef["AsRef<A>"]
        Deref["Deref<A>"]
        RefToWeakRef["RefToWeakRef<A>"]
        WeakRefToRef["WeakRefToRef<A>"]
        IsDefined["IsDefined"]
    end
    
    subgraph "Function Abstractions"
        Function0["Function0<R>"]
        Function1["Function1<A,R>"]
        Function2["Function2<A,B,R>"]
    end
    
    Compiler2[Frontend] -.->|uses definitions| ArrayClear
    Compiler2 -.->|uses definitions| ToString
    Compiler2 -.->|uses definitions| AsRef
    Runtime2[Runtime Engine] --> ArrayClear
    Runtime2 --> ToString
    Runtime2 --> AsRef
```

**Sources:** [assets/reds/boot.reds:9-309]()

## Bundle Format Architecture

The `ScriptBundle` format provides efficient binary serialization for compiled REDscript programs, using string deduplication and indexed references:

```mermaid
graph TB
    subgraph "Bundle Header"
        Magic["Magic: 'REDS'"]
        Version["Version: 14"]
        Tables["Table Headers"]
        Magic --> Version
        Version --> Tables
    end
    
    subgraph "String Storage"
        StringData["StringData Section"]
        CNames["CName Pool"]
        TweakDbIds["TweakDB ID Pool"]
        Resources["Resource Pool"]
        Strings["String Pool"]
        
        StringData --> CNames
        StringData --> TweakDbIds
        StringData --> Resources
        StringData --> Strings
    end
    
    subgraph "Definition Storage"
        DefHeaders["Definition Headers"]
        DefBodies["Definition Bodies"]
        DefHeaders --> DefBodies
    end
    
    Tables --> StringData
    Tables --> DefHeaders
    
    BundleReader --> Magic
    ScriptBundle --> CNames
    WriteableBundle --> StringData
```

**Sources:** [crates/io/src/bundle.rs:67-88](), [crates/io/src/bundle.rs:108-167]()

## Instruction Set and Runtime Operations

The runtime instruction set provides low-level operations that map directly to REDengine capabilities:

| Category | Instructions | Purpose |
|----------|-------------|---------|
| Constants | `I32Const`, `StringConst`, `CNameConst` | Load literal values |
| Control Flow | `Jump`, `JumpIfFalse`, `Conditional` | Program flow control |
| Function Calls | `InvokeStatic`, `InvokeVirtual` | Function invocation |
| Array Operations | `ArrayPush`, `ArrayPop`, `ArraySize` | Dynamic array manipulation |
| Type Operations | `ToString`, `ToVariant`, `DynamicCast` | Runtime type conversions |
| Reference Operations | `AsRef`, `Deref`, `WeakRefToRef` | Reference management |

**Sources:** [crates/io/src/instr.rs:14-236]()

## Data Flow and Integration

The runtime and I/O systems integrate to provide complete script execution support:

```mermaid
flowchart LR
    Source["REDscript Source"] --> Frontend["Compiler Frontend"]
    Frontend --> Backend["Compiler Backend"]
    Backend --> Bundle["ScriptBundle"]
    
    Bundle --> BundleReader["BundleReader"]
    BundleReader --> Runtime["REDengine Runtime"]
    
    Runtime --> Intrinsics["Boot Library Intrinsics"]
    Runtime --> Instructions["Instruction Execution"]
    
    Instructions --> ArrayOps["Array Operations"]
    Instructions --> TypeOps["Type Conversions"]
    Instructions --> RefOps["Reference Management"]
    
    ArrayOps -.-> Intrinsics
    TypeOps -.-> Intrinsics
    RefOps -.-> Intrinsics
    
    Bundle --> StringPools["StringPool<T>"]
    Bundle --> Definitions["Definition Storage"]
```

**Sources:** [crates/io/src/bundle.rs:116-133](), [crates/io/src/bundle.rs:415-496](), [assets/reds/boot.reds:22-309]()

---

# Page: Boot Library

# Boot Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/reds/boot.reds](assets/reds/boot.reds)
- [crates/compiler/backend/tests/data/implicit-convert.reds](crates/compiler/backend/tests/data/implicit-convert.reds)
- [crates/compiler/backend/tests/data/patmat.reds](crates/compiler/backend/tests/data/patmat.reds)
- [crates/compiler/backend/tests/data/result-type.reds](crates/compiler/backend/tests/data/result-type.reds)
- [crates/compiler/backend/tests/data/super.reds](crates/compiler/backend/tests/data/super.reds)
- [crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap](crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap)
- [crates/compiler/frontend/src/modules.rs](crates/compiler/frontend/src/modules.rs)

</details>



The Boot Library provides the fundamental runtime intrinsics and type abstractions that form the foundation of the REDscript language. This library contains compiler-recognized functions marked with `@intrinsic()` attributes that map directly to runtime operations, as well as abstract function types that enable higher-order programming patterns.

For information about the compilation pipeline that processes these intrinsics, see [Compiler Pipeline](#2.1). For details about the AST structure that represents these function calls, see [AST Structure](#6.3).

## Purpose and Scope

The Boot Library serves as the bridge between REDscript source code and the underlying REDengine runtime system. It defines essential operations that cannot be expressed in pure REDscript and must be implemented at the compiler/runtime level. These intrinsic functions provide:

- Core data structure operations (arrays, variants)
- Type system support (conversions, reflection)
- Memory management primitives (references, weak references)
- Function abstraction framework for higher-order programming

## Intrinsic Function Categories

The Boot Library organizes intrinsic functions into several logical categories, each serving specific runtime needs.

### Intrinsic Function Organization

```mermaid
graph TD
    BootLibrary["boot.reds<br/>Boot Library"] --> Comparison["Comparison Operations"]
    BootLibrary --> Arrays["Array Operations"]
    BootLibrary --> TypeConv["Type Conversions"]
    BootLibrary --> Variants["Variant Operations"]
    BootLibrary --> References["Reference Management"]
    BootLibrary --> Reflection["Type Reflection"]
    BootLibrary --> Functions["Function Abstractions"]
    
    Comparison --> Equals["Equals<A>"]
    Comparison --> NotEquals["NotEquals<A>"]
    
    Arrays --> ArrayClear["ArrayClear<A>"]
    Arrays --> ArraySize["ArraySize<A>"]
    Arrays --> ArrayPush["ArrayPush<A>"]
    Arrays --> ArrayPop["ArrayPop<A>"]
    Arrays --> ArraySort["ArraySort<A>"]
    
    TypeConv --> ToString["ToString<A>"]
    TypeConv --> EnumInt["EnumInt<A>"]
    TypeConv --> IntEnum["IntEnum<A>"]
    
    Variants --> ToVariant["ToVariant<A>"]
    Variants --> FromVariant["FromVariant<A>"]
    Variants --> VariantIsRef["VariantIsRef<A>"]
    
    References --> AsRef["AsRef<A>"]
    References --> Deref["Deref<A>"]
    References --> RefToWeakRef["RefToWeakRef<A>"]
    
    Reflection --> NameOf["NameOf<A>"]
    Reflection --> IsDefined["IsDefined"]
    
    Functions --> Function0["Function0<R>"]
    Functions --> Function1["Function1<A,R>"]
    Functions --> FunctionN["Function2-8<...>"]
```

Sources: [assets/reds/boot.reds:1-309]()

## Array Operations

The Boot Library provides comprehensive array manipulation capabilities through a set of generic intrinsic functions. These operations are essential for dynamic data structure management in REDscript.

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `ArrayClear<A>` | Empties an array | `ArrayClear(arr)` |
| `ArraySize<A>` | Returns array length | `ArraySize(arr)` |
| `ArrayResize<A>` | Changes array size | `ArrayResize(arr, 5)` |
| `ArrayPush<A>` | Adds element to end | `ArrayPush(arr, elem)` |
| `ArrayPop<A>` | Removes last element | `ArrayPop(arr)` |
| `ArrayInsert<A>` | Inserts at index | `ArrayInsert(arr, 1, elem)` |
| `ArrayRemove<A>` | Removes first occurrence | `ArrayRemove(arr, elem)` |
| `ArrayFindFirst<A>` | Finds first index | `ArrayFindFirst(arr, needle)` |
| `ArrayContains<A>` | Tests membership | `ArrayContains(arr, needle)` |
| `ArraySort<A>` | Sorts in place | `ArraySort(arr)` |

### Array Intrinsic Mapping

```mermaid
graph LR
    Source["REDscript Source"] --> Parser["syntax-parser"]
    Parser --> AST["ArrayCall AST Node"]
    AST --> Frontend["compiler-frontend"]
    Frontend --> ArrayIntrinsic["@intrinsic(ArrayPush)"]
    ArrayIntrinsic --> Backend["compiler-backend"]
    Backend --> Bytecode["array.push bytecode"]
    
    ArrayIntrinsic --> ArrayClear["ArrayClear"]
    ArrayIntrinsic --> ArraySize["ArraySize"]
    ArrayIntrinsic --> ArrayPush["ArrayPush"]
    ArrayIntrinsic --> ArrayPop["ArrayPop"]
    ArrayIntrinsic --> ArraySort["ArraySort"]
```

Sources: [assets/reds/boot.reds:22-170](), [crates/compiler/backend/tests/data/patmat.reds:122]()

## Type System Support

The Boot Library provides critical type system operations including conversions, variant handling, and reflection capabilities.

### Type Conversion Functions

```mermaid
graph TD
    TypeConversions["Type Conversion Intrinsics"] --> Basic["Basic Conversions"]
    TypeConversions --> Enum["Enum Conversions"]
    TypeConversions --> Variant["Variant System"]
    
    Basic --> ToString["ToString<A><br/>Any type → String"]
    
    Enum --> EnumInt["EnumInt<A><br/>Enum → Int32"]
    Enum --> IntEnum32["IntEnum<A>(Int32)<br/>Int32 → Enum"]
    Enum --> IntEnum64["IntEnum<A>(Int64)<br/>Int64 → Enum"]
    
    Variant --> ToVariant["ToVariant<A><br/>Type → Variant"]
    Variant --> FromVariant["FromVariant<A><br/>Variant → Type"]
    Variant --> VariantIsRef["VariantIsRef<A><br/>Check if reference"]
    Variant --> VariantIsArray["VariantIsArray<A><br/>Check if array"]
    Variant --> VariantTypeName["VariantTypeName<br/>Get type name"]
```

Sources: [assets/reds/boot.reds:172-224]()

## Reference Management

REDscript's reference system is supported by intrinsic functions that handle conversions between different reference types and lifetime management.

| Function | Parameters | Return Type | Purpose |
|----------|------------|-------------|---------|
| `AsRef<A>` | `a: A` | `script_ref<A>` | Creates script reference |
| `Deref<A>` | `a: script_ref<A>` | `A` | Dereferences script reference |
| `RefToWeakRef<A>` | `weak: A` | `wref<A>` | Converts to weak reference |
| `WeakRefToRef<A>` | `weak: wref<A>` | `A` | Converts from weak reference |
| `IsDefined` | `a: IScriptable` | `Bool` | Tests if object is defined |
| `IsDefined` | `a: Variant` | `Bool` | Tests if variant is defined |

### Reference Conversion Flow

```mermaid
flowchart LR
    Value["Value<A>"] --> AsRef["AsRef<A>"]
    AsRef --> ScriptRef["script_ref<A>"]
    ScriptRef --> Deref["Deref<A>"]
    Deref --> Value
    
    ScriptableValue["A extends IScriptable"] --> RefToWeakRef["RefToWeakRef<A>"]
    RefToWeakRef --> WeakRef["wref<A>"]
    WeakRef --> WeakRefToRef["WeakRefToRef<A>"]
    WeakRefToRef --> ScriptableValue
    
    ScriptableValue --> IsDefined1["IsDefined(IScriptable)"]
    IsDefined1 --> BoolResult1["Bool"]
    
    VariantValue["Variant"] --> IsDefined2["IsDefined(Variant)"]
    IsDefined2 --> BoolResult2["Bool"]
```

Sources: [assets/reds/boot.reds:226-257](), [crates/compiler/backend/tests/data/implicit-convert.reds:2-19]()

## Function Abstractions

The Boot Library defines a hierarchy of abstract function classes that enable higher-order programming patterns. These classes represent callable objects with different arities.

### Function Type Hierarchy

```mermaid
classDiagram
    class Function0 {
        <<abstract>>
        +Call() R
    }
    
    class Function1 {
        <<abstract>>
        +Call(a: A) R
        +Compose(f: Function1) Function1
        +AndThen(f: Function1) Function1
    }
    
    class Function2 {
        <<abstract>>
        +Call(a: A, b: B) R
    }
    
    class Function3 {
        <<abstract>>
        +Call(a: A, b: B, c: C) R
    }
    
    class FunctionN {
        <<abstract>>
        +Call(...) R
        note "Functions 4-8 follow same pattern"
    }
    
    Function1 --> Function0 : "extends pattern"
    Function2 --> Function1 : "extends pattern"
    Function3 --> Function2 : "extends pattern"
    FunctionN --> Function3 : "extends pattern"
```

The `Function1` class provides functional composition methods:
- `Compose<A1>(f: (A1) -> A) -> (A1) -> R` - Function composition (right-to-left)
- `AndThen<R1>(f: (R) -> R1) -> (A) -> R1` - Function composition (left-to-right)

Sources: [assets/reds/boot.reds:268-308]()

## Type Reflection

The Boot Library provides runtime type introspection through the `NameOf<A>()` function, which returns the fully qualified name of any type as a `CName`.

```mermaid
graph LR
    GenericType["Type<A>"] --> NameOf["NameOf<A>()"]
    NameOf --> CName["CName result"]
    CName --> ModulePath["Full module path"]
    
    Int32Example["Int32"] --> NameOfInt32["NameOf<Int32>()"]
    NameOfInt32 --> Int32Result["n\"Int32\""]
    
    CustomClass["MyModule.MyClass"] --> NameOfCustom["NameOf<MyModule.MyClass>()"]
    NameOfCustom --> CustomResult["n\"MyModule.MyClass\""]
```

Sources: [assets/reds/boot.reds:259-266]()

## Compiler Integration

The Boot Library functions are recognized by the compiler frontend and transformed into appropriate bytecode instructions by the backend. The `@intrinsic()` attribute marks functions for special compiler handling.

### Intrinsic Processing Pipeline

```mermaid
sequenceDiagram
    participant Source as "REDscript Source"
    participant Frontend as "compiler-frontend"
    participant Symbols as "Symbol Table"
    participant Backend as "compiler-backend"
    participant Output as "Bytecode"
    
    Source->>Frontend: Function call (e.g., ArrayPush)
    Frontend->>Symbols: Resolve intrinsic function
    Symbols->>Frontend: Return @intrinsic(ArrayPush) marker
    Frontend->>Backend: Lower to intrinsic IR node
    Backend->>Output: Generate array.push instruction
    
    Note over Frontend,Backend: No user-defined implementation needed
    Note over Backend,Output: Direct bytecode generation
```

Sources: [assets/reds/boot.reds:9-309](), [crates/compiler/frontend/src/modules.rs:74-130](), [crates/compiler/backend/tests/snapshots/bytecode__bytecode@implicit-convert.reds.snap:9-34]()

---

# Page: Bundle Format

# Bundle Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/inputs.rs](crates/compiler/backend/src/inputs.rs)
- [crates/compiler/backend/src/lib.rs](crates/compiler/backend/src/lib.rs)
- [crates/decompiler/src/decompiler.rs](crates/decompiler/src/decompiler.rs)
- [crates/decompiler/src/lib.rs](crates/decompiler/src/lib.rs)
- [crates/io/src/bundle.rs](crates/io/src/bundle.rs)
- [crates/io/src/definition.rs](crates/io/src/definition.rs)
- [crates/io/src/instr.rs](crates/io/src/instr.rs)
- [crates/scc/shared/src/report.rs](crates/scc/shared/src/report.rs)
- [crates/syntax/formatter/tests/formatted.rs](crates/syntax/formatter/tests/formatted.rs)

</details>



The Bundle Format defines the binary structure and organization of compiled REDscript code stored in `.redscripts` files. This format serves as the intermediate representation that bridges the compiler backend's bytecode generation with the decompiler's source reconstruction capabilities. For information about the AST structures used during parsing, see [AST Structure](#6.3). For details about the boot library's intrinsic definitions, see [Boot Library](#6.1).

## Overall Bundle Structure

The ScriptBundle format organizes compiled REDscript code into a structured binary format containing multiple indexed sections for efficient storage and retrieval.

### Bundle Architecture

```mermaid
graph TB
    subgraph "ScriptBundle Binary Format"
        Header["Header<br/>Magic: REDS<br/>Version: 14<br/>Timestamps & CRC"]
        StringData["String Data Section<br/>Raw null-terminated strings"]
        CNames["CName Index Table<br/>Game identifiers"]
        TweakDbIds["TweakDbId Index Table<br/>Configuration IDs"]
        Resources["Resource Index Table<br/>Asset references"]
        DefHeaders["Definition Headers<br/>Type tags & offsets"]
        Strings["String Index Table<br/>General strings"]
        DefData["Definition Data<br/>Serialized definitions"]
    end
    
    Header --> StringData
    StringData --> CNames
    CNames --> TweakDbIds
    TweakDbIds --> Resources
    Resources --> DefHeaders
    DefHeaders --> Strings
    Strings --> DefData
    
    subgraph "Access Pattern"
        BundleReader["BundleReader"] --> ItemReader["ItemReader<T>"]
        ItemReader --> "Definition lookup"
        ItemReader --> "String pool access"
    end
```

Sources: [crates/io/src/bundle.rs:67-88](), [crates/io/src/bundle.rs:498-523]()

### Core Bundle Components

The `ScriptBundle` structure provides the primary interface for accessing compiled REDscript data:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `cnames` | Game engine identifiers (CName) | `StringPool<index::types::CName>` |
| `tdb_ids` | TweakDB configuration IDs | `StringPool<index::types::TweakDbId>` |
| `resources` | Asset and resource references | `StringPool<index::types::Resource>` |
| `strings` | General string literals | `StringPool<index::types::String>` |
| `definitions` | Type, class, and function definitions | `Vec<Definition>` |

Sources: [crates/io/src/bundle.rs:108-114]()

## Header Format

The bundle header provides metadata and section layout information using a fixed 104-byte structure.

### Header Structure

```mermaid
graph LR
    subgraph "Header Layout (104 bytes)"
        Magic["magic[4]<br/>REDS"]
        Version["version<br/>u32: 14"]
        Flags["flags<br/>u32"]
        Timestamp["timestamp<br/>u64 bitfield"]
        Build["build<br/>u32"]
        CRC["crc<br/>u32"]
        Segments["segments<br/>u32: 7"]
        
        subgraph "Table Headers"
            StringDataHdr["string_data<br/>TableHeader"]
            CNamesHdr["cnames<br/>TableHeader"]
            TweakDbHdr["tweakdb_ids<br/>TableHeader"]
            ResourcesHdr["resources<br/>TableHeader"]
            DefinitionsHdr["definitions<br/>TableHeader"]
            StringsHdr["strings<br/>TableHeader"]
        end
    end
    
    Magic --> Version
    Version --> Flags
    Flags --> Timestamp
    Timestamp --> Build
    Build --> CRC
    CRC --> Segments
    Segments --> StringDataHdr
```

Each `TableHeader` contains offset, count, and hash information for its respective data section:

Sources: [crates/io/src/bundle.rs:90-95](), [crates/io/src/bundle.rs:84-88]()

## String Pool Management

String pools provide efficient storage and indexing of different categories of strings used throughout the compiled code.

### String Pool Architecture

```mermaid
graph TB
    subgraph "String Storage Strategy"
        RawStrings["Raw String Data<br/>Null-terminated<br/>Deduplicated"]
        StringData["StringData<br/>IndexMap<Str, u32>"]
        
        subgraph "Typed String Pools"
            CNamePool["StringPool<CName><br/>Game identifiers"]
            TweakDbPool["StringPool<TweakDbId><br/>Config references"]
            ResourcePool["StringPool<Resource><br/>Asset paths"]
            StringPool["StringPool<String><br/>General strings"]
        end
        
        StringData --> CNamePool
        StringData --> TweakDbPool
        StringData --> ResourcePool
        StringData --> StringPool
        
        RawStrings --> StringData
    end
    
    subgraph "Access Interface"
        PoolIndex["PoolIndex<T>"] --> PoolItemIndex["PoolItemIndex trait"]
        PoolItemIndex --> GetItem["get_item() method"]
        GetItem --> StringRef["&Str<'i>"]
    end
```

The string pools implement deduplication during serialization to minimize bundle size. The `StringData` structure tracks unique strings and their byte offsets within the string data section.

Sources: [crates/io/src/bundle.rs:624-654](), [crates/io/src/bundle.rs:415-461]()

## Definition Storage System

Definitions represent the core program elements (types, classes, functions, etc.) stored in the bundle with efficient indexed access.

### Definition Type Hierarchy

```mermaid
graph TB
    subgraph "Definition Variants"
        DefinitionEnum["Definition<'i>"]
        
        DefinitionEnum --> Type["Type<br/>Primitive & class types"]
        DefinitionEnum --> Class["Class<br/>Methods, fields, inheritance"]
        DefinitionEnum --> Enum["Enum<br/>Named integer values"]
        DefinitionEnum --> EnumMember["EnumMember<br/>Individual enum values"]
        DefinitionEnum --> Function["Function<'i><br/>Code, parameters, locals"]
        DefinitionEnum --> Parameter["Parameter<br/>Function parameters"]
        DefinitionEnum --> Local["Local<br/>Function locals"]
        DefinitionEnum --> Field["Field<'i><br/>Class fields"]
        DefinitionEnum --> SourceFile["SourceFile<'i><br/>Source metadata"]
        DefinitionEnum --> Bitfield["Bitfield<br/>Placeholder type"]
    end
    
    subgraph "Index Types"
        TypeIndex["TypeIndex"]
        ClassIndex["ClassIndex"]
        EnumIndex["EnumIndex"]
        FunctionIndex["FunctionIndex"]
        ParameterIndex["ParameterIndex"]
        LocalIndex["LocalIndex"]
        FieldIndex["FieldIndex"]
    end
    
    Type -.-> TypeIndex
    Class -.-> ClassIndex
    Enum -.-> EnumIndex
    Function -.-> FunctionIndex
    Parameter -.-> ParameterIndex
    Local -.-> LocalIndex
    Field -.-> FieldIndex
```

Each definition type has specific serialization requirements and relationships. For example, `Function` definitions contain bytecode instructions and reference parameters and locals through their respective indices.

Sources: [crates/io/src/definition.rs:45-57](), [crates/io/src/definition.rs:254-265]()

### Definition Headers and Layout

```mermaid
graph LR
    subgraph "Definition Storage Layout"
        DefinitionHeader["DefinitionHeader<br/>name: CNameIndex<br/>parent: u32<br/>offset: u32<br/>size: u32<br/>type_tag: u16"]
        
        DefinitionHeader --> TypeTag0["Tag 0: Type"]
        DefinitionHeader --> TypeTag1["Tag 1: Class"]
        DefinitionHeader --> TypeTag2["Tag 2: EnumMember"]
        DefinitionHeader --> TypeTag3["Tag 3: Enum"]
        DefinitionHeader --> TypeTag5["Tag 5: Function"]
        DefinitionHeader --> TypeTag8["Tag 8: Field"]
        
        subgraph "Variable Data"
            TypeTag1 --> ClassData["Class data<br/>flags, methods[], fields[]"]
            TypeTag5 --> FunctionData["Function data<br/>bytecode, parameters[]"]
            TypeTag8 --> FieldData["Field data<br/>type, attributes[]"]
        end
    end
```

The definition header system enables random access to definitions while maintaining compact storage. Each definition's type tag determines its deserialization strategy.

Sources: [crates/io/src/definition.rs:16-43](), [crates/io/src/definition.rs:143-214]()

## Indexing and Access Patterns

The bundle uses strongly-typed indices to ensure safe access to different definition categories while maintaining performance.

### Index System Architecture

```mermaid
graph TB
    subgraph "Index Types & Safety"
        PoolIndex["PoolIndex<T><br/>Raw index value"]
        NzPoolIndex["NzPoolIndex<T><br/>Non-zero index"]
        
        PoolIndex --> TypedIndices["Typed Index Newtypes"]
        
        subgraph "Specific Indices"
            TypedIndices --> CNameIndex["CNameIndex"]
            TypedIndices --> ClassIndex["ClassIndex"]
            TypedIndices --> FunctionIndex["FunctionIndex"]
            TypedIndices --> FieldIndex["FieldIndex"]
            TypedIndices --> LocalIndex["LocalIndex"]
        end
    end
    
    subgraph "Access Traits"
        PoolItemIndex["PoolItemIndex<'i><br/>get() -> Option<&Output>"]
        PoolItemIndexMut["PoolItemIndexMut<'i><br/>get_mut() -> Option<&mut Output>"]
        
        PoolItemIndex --> GetItem["ScriptBundle::get_item<I>()"]
        PoolItemIndexMut --> GetItemMut["ScriptBundle::get_item_mut<I>()"]
    end
    
    subgraph "Implementation Pattern"
        GetItem --> IndexCheck["Index bounds check"]
        IndexCheck --> TypeMatch["Definition type match"]
        TypeMatch --> ReturnRef["Return typed reference"]
    end
```

The index system prevents common errors like accessing a function with a class index, while enabling efficient O(1) lookups for all definition types.

Sources: [crates/io/src/bundle.rs:306-314](), [crates/io/src/bundle.rs:345-381]()

## Serialization and Deserialization

The bundle format supports bidirectional conversion between in-memory representations and binary storage.

### Serialization Process

```mermaid
graph TB
    subgraph "WriteableBundle Creation"
        ScriptBundle["ScriptBundle<'i>"] --> WriteableBundle["WriteableBundle<'i>"]
        WriteableBundle --> StringDataMerge["Merge string pools<br/>into StringData"]
        StringDataMerge --> Deduplication["String deduplication<br/>& offset tracking"]
    end
    
    subgraph "Binary Layout Generation"
        Deduplication --> HeaderCalc["Calculate header<br/>& table offsets"]
        HeaderCalc --> StringWrite["Write string data<br/>& index tables"]
        StringWrite --> DefWrite["Write definition<br/>headers & data"]
        DefWrite --> CRCCalc["Calculate CRC<br/>& finalize header"]
    end
    
    subgraph "Output Options"
        CRCCalc --> MemoryBuffer["Vec<u8> buffer"]
        CRCCalc --> MemoryMapped["Memory-mapped file"]
    end
```

The serialization process ensures optimal layout by writing fixed-size sections first, followed by variable-size definition data. This allows for efficient random access during deserialization.

Sources: [crates/io/src/bundle.rs:525-603](), [crates/io/src/bundle.rs:134-152]()

### Deserialization Process

```mermaid
graph TB
    subgraph "Bundle Reading"
        BinaryData["Binary .redscripts file"] --> BundleReader["BundleReader::new()"]
        BundleReader --> HeaderValidation["Validate magic & version"]
        HeaderValidation --> TableReaders["Create ItemReader<T><br/>for each section"]
    end
    
    subgraph "Lazy Loading"
        TableReaders --> StringPools["Load string pools<br/>StringPool::from_iter()"]
        StringPools --> DefinitionLoad["Load definitions<br/>with UNDEFINED placeholder"]
        DefinitionLoad --> ScriptBundle["ScriptBundle<'i>"]
    end
    
    subgraph "Access Interface"
        ScriptBundle --> IndexedAccess["indexed_definitions()<br/>Iterator<IndexedDefinition>"]
        ScriptBundle --> DirectAccess["get_item<I>(index)<br/>Option<&I::Output>"]
        ScriptBundle --> TypedAccess["Typed accessors<br/>for specific definition types"]
    end
```

The deserialization process validates the bundle format and creates lazy accessors for efficient memory usage. The `UNDEFINED` placeholder at index 0 ensures that valid indices are always non-zero.

Sources: [crates/io/src/bundle.rs:117-132](), [crates/io/src/bundle.rs:214-249]()

## Usage in Compilation Pipeline

The bundle format serves as both input and output within the REDscript compilation pipeline, enabling incremental compilation and decompilation workflows.

### Compilation Integration

```mermaid
graph TB
    subgraph "Compiler Backend"
        CompilationInputs["CompilationInputs::load()<br/>Parse existing bundle"] --> Symbols["Symbol table<br/>extraction"]
        Symbols --> PoolMappings["PoolMappings<br/>Index tracking"]
        PoolMappings --> Monomorphizer["Monomorphizer<br/>Generic specialization"]
    end
    
    subgraph "Bundle Generation"
        Monomorphizer --> NewDefinitions["Generate new<br/>definitions"]
        NewDefinitions --> DefineAndInit["define_and_init()<br/>Add to bundle"]
        DefineAndInit --> WriteableBundle["WriteableBundle<br/>Serialization"]
    end
    
    subgraph "Decompiler Usage"
        ScriptBundle --> DecompileAll["decompile_all()<br/>Extract AST"]
        DecompileAll --> ASTItemDecl["ast::ItemDecl<br/>Reconstructed source"]
    end
    
    subgraph "Bundle Transformation"
        ExistingBundle["Existing .redscripts"] --> CompilationInputs
        WriteableBundle --> NewBundle["Updated .redscripts"]
        ScriptBundle --> ASTItemDecl
    end
```

The bundle format enables the compiler to:
1. Load existing definitions for incremental compilation
2. Track index mappings for cross-bundle references
3. Generate optimized bytecode with proper symbol resolution
4. Support decompilation for debugging and analysis

Sources: [crates/compiler/backend/src/inputs.rs:33-47](), [crates/decompiler/src/lib.rs:36-48](), [crates/io/src/bundle.rs:252-291]()

---

# Page: AST Structure

# AST Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/stages/resolution/derive_new.rs](crates/compiler/frontend/src/stages/resolution/derive_new.rs)
- [crates/compiler/frontend/src/symbols.rs](crates/compiler/frontend/src/symbols.rs)
- [crates/io/src/index.rs](crates/io/src/index.rs)
- [crates/syntax/ast/src/ast.rs](crates/syntax/ast/src/ast.rs)
- [crates/syntax/ast/src/visitor.rs](crates/syntax/ast/src/visitor.rs)
- [crates/syntax/parser/src/parser.rs](crates/syntax/parser/src/parser.rs)
- [crates/syntax/parser/src/parser/expr.rs](crates/syntax/parser/src/parser/expr.rs)
- [crates/syntax/parser/src/parser/item.rs](crates/syntax/parser/src/parser/item.rs)
- [crates/syntax/parser/src/parser/stmt.rs](crates/syntax/parser/src/parser/stmt.rs)

</details>



This document details the Abstract Syntax Tree (AST) node types and visitor patterns in the redscript compiler. The AST is the central data representation of parsed REDscript code that serves as input to the name resolution, type inference, and other frontend compilation stages. The AST supports both direct traversal and visitor-based processing for compiler analysis passes.

## Overview of the AST

The Abstract Syntax Tree represents the hierarchical structure of redscript source code after it has been parsed but before it undergoes semantic analysis. It captures the syntactic structure of the program while abstracting away details like whitespace, comments, and specific syntax tokens.

The AST is defined in a generic way that allows it to be used with or without source position information:

* `Identity`: A simple representation without source location information
* `WithSpan`: Includes source code spans for each node, which is useful for error reporting and IDE features

### AST Type Hierarchy

```mermaid
graph TD
    Module["Module&lt;'src, K&gt;"] --> ItemDecl["ItemDecl&lt;'src, K&gt;"]
    ItemDecl --> Item["Item&lt;'src, K&gt;"]
    Item --> Function["Function&lt;'src, K&gt;"]
    Item --> Aggregate["Aggregate&lt;'src, K&gt;"]
    Item --> Field["Field&lt;'src, K&gt;"]
    Item --> Enum["Enum&lt;'src, K&gt;"]
    Item --> Import["Import&lt;'src&gt;"]
    Function --> FunctionBody["FunctionBody&lt;'src, K&gt;"]
    FunctionBody --> Block["Block&lt;'src, K&gt;"]
    Block --> Stmt["Stmt&lt;'src, K&gt;"]
    Stmt --> LetStmt["Let variant"]
    Stmt --> IfStmt["If variant"]
    Stmt --> WhileStmt["While variant"]
    Stmt --> SwitchStmt["Switch variant"]
    Stmt --> ForInStmt["ForIn variant"]
    Stmt --> ReturnStmt["Return variant"]
    Stmt --> ExprStmt["Expr variant"]
    Stmt --> Expr["Expr&lt;'src, K&gt;"]
    Expr --> Ident["Ident variant"]
    Expr --> Constant["Constant&lt;'src&gt;"]
    Expr --> BinOp["BinOp variant"]
    Expr --> Call["Call variant"]
    Expr --> Lambda["Lambda variant"]
```

Sources: [crates/syntax/ast/src/ast.rs:17-946]()

## Core AST Components

### Module Structure

The `Module<'src, K>` struct represents an entire source file and serves as the root of the AST:

```mermaid
classDiagram
    class ModuleGeneric["Module&lt;'src, K: AstKind&gt;"] {
        path: Option~Path~
        items: Box~[ItemDeclT]~
        +new(path, items) Module
        +unwrapped() Module
        +find_at(pos) Option~QueryResult~ (WithSpan only)
    }
    
    class Path {
        segments: Box~[&str]~
        +new(segments) Path
        +as_ref() &[&str]
    }
    
    class ItemDeclGeneric["ItemDecl&lt;'src, K: AstKind&gt;"] {
        annotations: Vec~AnnotationT~
        visibility: Option~Visibility~
        qualifiers: ItemQualifiers
        doc: Box~[&str]~
        item: Item
        +new(...) ItemDecl
        +unwrapped() ItemDecl
        +find_at(pos) QueryResult (WithSpan only)
    }
    
    ModuleGeneric --> Path: optional path
    ModuleGeneric --> ItemDeclGeneric: contains items
```

Sources: [crates/syntax/ast/src/ast.rs:17-59](), [crates/syntax/ast/src/ast.rs:560-578](), [crates/syntax/ast/src/ast.rs:69-140]()

### Item Types

The `Item<'src, K>` enum represents different kinds of top-level declarations:

```mermaid
classDiagram
    class ItemGeneric["Item&lt;'src, K: AstKind&gt;"] {
        <<enum>>
        Import(Import)
        Class(Aggregate)
        Struct(Aggregate)
        Function(Function)
        Let(Field)
        Enum(Enum)
        +unwrapped() Item
    }
    
    class ImportEnum["Import&lt;'src&gt;"] {
        <<enum>>
        Exact(Path)
        Select(Path, Box~[&str]~)
        All(Path)
    }
    
    class AggregateStruct["Aggregate&lt;'src, K&gt;"] {
        name: K::Inner~&str~
        type_params: Box~[TypeParam]~
        extends: Option~Box~TypeT~~
        items: Vec~ItemDeclT~
        +new(...) Aggregate
        +unwrapped() Aggregate
        +find_at(pos) Option~QueryResult~ (WithSpan only)
    }
    
    class FunctionStruct["Function&lt;'src, K&gt;"] {
        name: K::Inner~&str~
        type_params: Box~[TypeParam]~
        params: Box~[ParamT]~
        return_type: Option~Box~TypeT~~
        body: Option~FunctionBody~
        +new(...) Function
        +unwrapped() Function
        +param_names() Iterator
    }
    
    class EnumStruct["Enum&lt;'src, K&gt;"] {
        name: K::Inner~&str~
        variants: Box~[K::Inner~EnumVariant~]~
        +new(name, variants) Enum
        +unwrapped() Enum
    }
    
    class FieldStruct["Field&lt;'src, K&gt;"] {
        name: K::Inner~&str~
        typ: Box~TypeT~
        default: Option~Box~ExprT~~
        +new(name, typ, default) Field
        +unwrapped() Field
    }
    
    ItemGeneric --> ImportEnum: variant
    ItemGeneric --> AggregateStruct: variant (Class/Struct)
    ItemGeneric --> FunctionStruct: variant
    ItemGeneric --> FieldStruct: variant (Let)
    ItemGeneric --> EnumStruct: variant
```

Sources: [crates/syntax/ast/src/ast.rs:143-163](), [crates/syntax/ast/src/ast.rs:62-66](), [crates/syntax/ast/src/ast.rs:166-224](), [crates/syntax/ast/src/ast.rs:253-304](), [crates/syntax/ast/src/ast.rs:334-362](), [crates/syntax/ast/src/ast.rs:227-250]()

### Function Body and Blocks

Functions can have either a block body with multiple statements or an inline expression:

```mermaid
classDiagram
    class FunctionBody {
        <<enum>>
        Block
        Inline
    }
    
    class Block {
        stmts: Box~[Stmt]~
    }
    
    FunctionBody --> Block: variant
    FunctionBody --> Expr: variant (Inline)
```

Sources: [crates/syntax/ast/src/ast.rs:302-327](), [crates/syntax/ast/src/ast.rs:577-623]()

### Statement Types

The `Stmt<'src, K>` enum represents different kinds of statements:

```mermaid
classDiagram
    class StmtEnum["Stmt&lt;'src, K: AstKind&gt;"] {
        <<enum>>
        Let { name, typ, value }
        Switch { expr, cases, default }
        If { blocks, else_ }
        While(ConditionalBlock)
        ForIn { name, iter, body }
        Return(Option~ExprT~)
        Break
        Continue
        Expr(ExprT)
        +unwrapped() Stmt
        +find_at(pos) QueryResult (WithSpan only)
    }
    
    class LetVariant["Let variant"] {
        name: K::Inner~&str~
        typ: Option~Box~TypeT~~
        value: Option~Box~ExprT~~
    }
    
    class SwitchVariant["Switch variant"] {
        expr: Box~ExprT~
        cases: Box~[Case]~
        default: Option~Box~[StmtT]~~
    }
    
    class IfVariant["If variant"] {
        blocks: Box~[ConditionalBlock]~
        else_: Option~Block~
    }
    
    class ForInVariant["ForIn variant"] {
        name: K::Inner~&str~
        iter: Box~ExprT~
        body: Block
    }
    
    class ConditionalBlockStruct["ConditionalBlock&lt;'src, K&gt;"] {
        condition: LetCondition
        body: Block
        +new(condition, body) ConditionalBlock
        +unwrapped() ConditionalBlock
        +find_at(pos) Option~QueryResult~ (WithSpan only)
    }
    
    StmtEnum --> LetVariant: variant
    StmtEnum --> SwitchVariant: variant
    StmtEnum --> IfVariant: variant
    StmtEnum --> ConditionalBlockStruct: variant (While)
    StmtEnum --> ForInVariant: variant
```

Sources: [crates/syntax/ast/src/ast.rs:630-703](), [crates/syntax/ast/src/ast.rs:767-792](), [crates/syntax/ast/src/ast.rs:795-829]()

### Expression Types

The `Expr<'src, K>` enum represents different kinds of expressions:

```mermaid
classDiagram
    class ExprEnum["Expr&lt;'src, K: AstKind&gt;"] {
        <<enum>>
        Ident(&str)
        Constant(Constant)
        ArrayLit(Box~[ExprT]~)
        InterpolatedString(Box~[StrPart]~)
        Assign { lhs, rhs }
        BinOp { lhs, op, rhs }
        UnOp { op, expr }
        Call { expr, type_args, args }
        Member { expr, member }
        Index { expr, index }
        DynCast { expr, typ }
        New { typ, args }
        Conditional { cond, then, else_ }
        Lambda { params, body }
        This
        Super
        Null
        Error
        +unwrapped() Expr
        +find_at(pos) QueryResult (WithSpan only)
    }
    
    class ConstantEnum["Constant&lt;'src&gt;"] {
        <<enum>>
        String(Cow~str~)
        CName(Cow~str~)
        Resource(Cow~str~)
        TweakDbId(Cow~str~)
        F32(f32)
        F64(f64)
        I32(i32)
        I64(i64)
        U32(u32)
        U64(u64)
        Bool(bool)
    }
    
    class BinOpVariant["BinOp variant"] {
        lhs: Box~ExprT~
        op: BinOp
        rhs: Box~ExprT~
    }
    
    class CallVariant["Call variant"] {
        expr: Box~ExprT~
        type_args: Box~[TypeT]~
        args: Box~[ExprT]~
    }
    
    class LambdaVariant["Lambda variant"] {
        params: Box~[ParamT]~
        body: FunctionBody
    }
    
    ExprEnum --> ConstantEnum: variant
    ExprEnum --> BinOpVariant: variant
    ExprEnum --> CallVariant: variant
    ExprEnum --> LambdaVariant: variant
```

Sources: [crates/syntax/ast/src/ast.rs:895-947](), [crates/syntax/ast/src/ast.rs:1094-1106](), [crates/syntax/ast/src/ast.rs:1149-1193](), [crates/syntax/ast/src/ast.rs:1124-1147]()

### Type System Representation

The `Type<'src, K>` enum represents different types in the language:

```mermaid
classDiagram
    class TypeEnum["Type&lt;'src, K: AstKind&gt;"] {
        <<enum>>
        Named { name, args }
        Array(Box~K::Inner~Type~~)
        StaticArray(Box~K::Inner~Type~~, usize)
        Fn { params, return_type }
        +plain(name) Type
        +unwrapped() Type
        +find_at(pos) QueryResult (WithSpan only)
    }
    
    class NamedVariant["Named variant"] {
        name: &str
        args: Box~[K::Inner~Type~]~
    }
    
    class FnVariant["Fn variant"] {
        params: Box~[K::Inner~Type~]~
        return_type: Box~K::Inner~Type~~
    }
    
    class TypeParamStruct["TypeParam&lt;'src, K&gt;"] {
        variance: Variance
        name: K::Inner~&str~
        upper_bound: Option~Box~TypeT~~
        +new(variance, name, upper_bound) TypeParam
        +unwrapped() TypeParam
    }
    
    TypeEnum --> NamedVariant: variant
    TypeEnum --> FnVariant: variant
    TypeEnum --> TypeParamStruct: uses in generics
```

Sources: [crates/syntax/ast/src/ast.rs:409-457](), [crates/syntax/ast/src/ast.rs:495-524]()

## Generic AST Representation

The AST is implemented using generics to allow for different representations:

```mermaid
classDiagram
    class AstKind {
        <<trait>>
        type Inner~T~
    }
    
    class Identity {
        <<implements AstKind>>
        type Inner~T~ = T
    }
    
    class WithSpan {
        <<implements AstKind>>
        type Inner~T~ = (T, Span)
    }
    
    class Wrapper {
        <<trait>>
        +as_wrapped() &T
        +into_wrapped() T
    }
    
    AstKind <|-- Identity
    AstKind <|-- WithSpan
    Identity ..|> Wrapper
    WithSpan ..|> Wrapper
```

Sources: [crates/syntax/ast/src/ast.rs:9-14](), [crates/syntax/ast/src/lib.rs:12-35]()

This design allows the AST to be used with or without source position information:

- Type aliases like `ExprT<'src, A>` represent potentially wrapped expressions using `<A as AstKind>::Inner<Expr<'src, A>>`
- The `WithSpan` implementation provides methods like `find_at` for locating AST nodes at specific source positions
- The `Wrapper` trait provides unified access to wrapped content via `as_wrapped()` and `into_wrapped()`

## AST Visitor Pattern

The AST provides a comprehensive visitor pattern for traversing and analyzing the syntax tree:

### AstVisitor Trait

```mermaid
classDiagram
    class AstVisitor {
        <<trait>>
        type Error
        +visit_module(module) Result
        +visit_import(import) Result
        +visit_class(class) Result
        +visit_struct(struct) Result
        +visit_function(function) Result
        +visit_field(field) Result
        +visit_enum(enum) Result
        +visit_block(block) Result
        +visit_stmt(stmt) Result
        +visit_expr(expr) Result
        +visit_pattern(pattern) Result
        +visit_node(node) Result
        +post_visit_node(node) Result
        ...40+ visit methods
    }
    
    class AstNode {
        <<enum>>
        ItemDecl(&ItemDeclT)
        Stmt(&StmtT)
        Expr(&ExprT)
        Pattern(&PatternT)
        +id() NodeId
        +span() Span (WithSpan only)
    }
    
    class NodeId {
        ptr: *const ()
        +item_decl(item_decl) NodeId
        +stmt(stmt) NodeId
        +expr(expr) NodeId
        +condition(condition) NodeId
    }
    
    AstVisitor --> AstNode: visits
    AstNode --> NodeId: provides
```

Sources: [crates/syntax/ast/src/visitor.rs:10-366](), [crates/syntax/ast/src/visitor.rs:368-395](), [crates/syntax/ast/src/visitor.rs:398-421]()

The `AstVisitor` trait provides methods for visiting each AST node type, including:

| Visit Method | Purpose | Node Type |
|--------------|---------|-----------|
| `visit_module` | Visit module root | `Module<'src, K>` |
| `visit_item_decl` | Visit item declarations | `ItemDecl<'src, K>` |
| `visit_function` | Visit function definitions | `Function<'src, K>` |
| `visit_class`/`visit_struct` | Visit aggregate types | `Aggregate<'src, K>` |
| `visit_stmt` | Visit statements | `Stmt<'src, K>` |
| `visit_expr` | Visit expressions | `Expr<'src, K>` |
| `visit_pattern` | Visit pattern matching | `Pattern<'src, K>` |
| `visit_ident` | Visit identifiers | `&'src str` |
| `visit_constant` | Visit literal values | `Constant<'src>` |

### Working with the AST

#### Finding Nodes at Positions

The AST supports finding nodes at specific source positions through the `find_at` methods:

```mermaid
classDiagram
    class ModuleWithSpan["Module&lt;'src, WithSpan&gt;"] {
        +find_at(pos: u32) Option~QueryResult~
    }
    
    class ItemDeclWithSpan["ItemDecl&lt;'src, WithSpan&gt;"] {
        +find_at(pos: u32) QueryResult
    }
    
    class QueryResult {
        <<enum>>
        ItemDecl(&ItemDecl)
        Stmt(&Stmt)
        Expr(&Expr)
        Type(&Type)
    }
    
    ModuleWithSpan --> ItemDeclWithSpan: delegates to
    ItemDeclWithSpan --> QueryResult: returns
```

This enables IDE features like "go to definition" and hover information.

Sources: [crates/syntax/ast/src/ast.rs:45-52](), [crates/syntax/ast/src/ast.rs:111-139](), [crates/syntax/ast/src/ast.rs:461-493]()

#### Converting Between AST Representations

Each AST node provides an `unwrapped` method to convert a spanned AST into a plain AST:

```mermaid
graph LR
    ModuleWithSpan["Module&lt;'src, WithSpan&gt;"] --> |unwrapped()| ModulePlain["Module&lt;'src&gt;"]
    ItemDeclWithSpan["ItemDecl&lt;'src, WithSpan&gt;"] --> |unwrapped()| ItemDeclPlain["ItemDecl&lt;'src&gt;"]
    ExprWithSpan["Expr&lt;'src, WithSpan&gt;"] --> |unwrapped()| ExprPlain["Expr&lt;'src&gt;"]
```

This is useful for operations that don't need source position information.

Sources: [crates/syntax/ast/src/ast.rs:32-42](), [crates/syntax/ast/src/ast.rs:96-107](), [crates/syntax/ast/src/ast.rs:951-1059]()

## Example AST for Redscript Code

Here's a simple example showing how a function declaration would be represented in the AST:

```redscript
func add(a: Int, b: Int) -> Int {
    return a + b;
}
```

**AST Representation:**

1. `Module` with a single `ItemDecl`
2. `ItemDecl` containing:
   - Empty annotations
   - Default visibility
   - No qualifiers
   - No documentation
   - `Item::Function`
3. `Function` with:
   - Name "add"
   - No type parameters
   - Two parameters "a" and "b" of type "Int"
   - Return type "Int"
   - Body as a `Block`
4. `Block` containing one `Stmt::Return`
5. `Return` containing a `BinOp` expression
6. `BinOp` with:
   - Left: `Expr::Ident("a")`
   - Operator: `BinOp::Add`
   - Right: `Expr::Ident("b")`

Sources: [crates/compiler/backend/tests/data/excluded.reds:8-9]()

## Annotations and Conditional Compilation

The AST supports annotations that can affect compilation, such as conditional compilation with `@if`:

```mermaid
classDiagram
    class AnnotationGeneric["Annotation&lt;'src, K&gt;"] {
        name: &str
        args: Box~[ExprT]~
        +new(name, args) Annotation
        +unwrapped() Annotation
    }
    
    class ItemDeclGeneric["ItemDecl&lt;'src, K&gt;"] {
        annotations: Vec~AnnotationT~
        visibility: Option~Visibility~
        qualifiers: ItemQualifiers
        doc: Box~[&str]~
        item: Item
    }
    
    class Visibility {
        <<enum>>
        Private
        Protected
        Public
    }
    
    class ItemQualifiers {
        <<bitflags>>
        ABSTRACT
        CALLBACK
        CONST
        EXEC
        FINAL
        IMPORT_ONLY
        NATIVE
        PERSISTENT
        QUEST
        STATIC
    }
    
    ItemDeclGeneric --> AnnotationGeneric: contains
    ItemDeclGeneric --> Visibility: optional
    ItemDeclGeneric --> ItemQualifiers: has
```

Sources: [crates/syntax/ast/src/ast.rs:381-406](), [crates/syntax/ast/src/ast.rs:1195-1218](), [crates/syntax/ast/src/ast.rs:1220-1248]()

## Conclusion

The AST structure in redscript is a comprehensive representation of the syntactic elements of Redscript code. It's designed to be flexible, supporting both simple traversal and detailed source code analysis with position information. This flexibility enables various compiler features like semantic analysis, error reporting, and IDE integration.

Understanding the AST structure is essential for working with the redscript compiler frontend, implementing source code analysis tools, or contributing new language features to the compiler.

---

# Page: Diagnostics and Error Handling

# Diagnostics and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/diagnostic.rs](crates/compiler/frontend/src/diagnostic.rs)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@expr-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@expr-checks.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@item-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@item-checks.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@pattern-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@pattern-checks.reds.snap)

</details>



This document covers the comprehensive diagnostic and error handling system within the REDscript compiler toolchain. The system provides structured error reporting, classification, and user-friendly formatting for compilation issues across all stages of the compilation pipeline.

For information about the overall compiler architecture, see [Architecture](#2). For details about specific compilation stages that generate diagnostics, see [Compiler Frontend](#4.2) and [Compiler Backend](#4.3).

## Purpose and Scope

The diagnostic system serves as the central error reporting mechanism for the REDscript compiler, handling everything from syntax errors during parsing to semantic errors during type checking and code generation. It provides:

- Structured diagnostic classification with severity levels
- Source location tracking and context-aware error messages
- User-friendly error formatting with source code highlighting
- Comprehensive error collection and reporting infrastructure
- Integration with all compiler stages for consistent error handling

## Diagnostic System Architecture

### Core Components Diagram

```mermaid
graph TB
    subgraph "Diagnostic Core"
        Diagnostic["Diagnostic&lt;'ctx&gt;<br/>Main Error Type"]
        DiagnosticLevel["DiagnosticLevel<br/>Severity Classification"]
        Reporter["Reporter&lt;A&gt;<br/>Error Collection"]
    end
    
    subgraph "Error Sources"
        SyntaxError["parser::Error<br/>Parsing Failures"]
        TypeError["LowerError&lt;'ctx&gt;<br/>Type System Errors"]
        CoalesceError["CoalesceError&lt;'ctx&gt;<br/>Type Coalescing Issues"]
        SemanticErrors["Semantic Validation<br/>Various Rule Violations"]
    end
    
    subgraph "Error Classification"
        Pedantic["Pedantic<br/>Level 0"]
        Warning["Warning<br/>Level 1"] 
        ErrorRuntime["ErrorAllowedAtRuntime<br/>Level 2"]
        Error["Error<br/>Level 3"]
    end
    
    subgraph "Display System"
        DisplayFn["display() method<br/>Error Formatting"]
        SourceMap["ast::SourceMap<br/>Source Context"]
        UnknownSource["UnknownSource<br/>Span Resolution"]
    end
    
    SyntaxError --> Diagnostic
    TypeError --> Diagnostic
    CoalesceError --> Diagnostic
    SemanticErrors --> Diagnostic
    
    Diagnostic --> DiagnosticLevel
    Diagnostic --> Reporter
    
    DiagnosticLevel --> Pedantic
    DiagnosticLevel --> Warning
    DiagnosticLevel --> ErrorRuntime
    DiagnosticLevel --> Error
    
    Diagnostic --> DisplayFn
    DisplayFn --> SourceMap
    DisplayFn --> UnknownSource
    
    Reporter --> Collected["Vec&lt;A&gt;<br/>Collected Diagnostics"]
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:14-380]()

## Diagnostic Types and Classification

### Diagnostic Categories

The REDscript compiler categorizes diagnostics into several major types, each with specific error codes and handling:

| Category | Error Codes | Description |
|----------|------------|-------------|
| Syntax Errors | `SYNTAX_ERR` | Lexical and parsing failures |
| Type Errors | `TYPE_ERR` | Type system violations and mismatches |
| Symbol Errors | `SYM_REDEFINITION`, `UNRESOLVED_IMPORT` | Name resolution and scope issues |
| Annotation Errors | `INVALID_ANN_USE`, `DUP_FN_ANN` | Attribute and annotation misuse |
| Inheritance Errors | `INVALID_BASE`, `FINAL_FN_OVERRIDE` | Class hierarchy violations |
| Implementation Errors | `MISSING_IMPL`, `DUP_IMPL` | Interface implementation issues |

### Severity Levels

```mermaid
graph LR
    subgraph "DiagnosticLevel Hierarchy"
        Pedantic["Pedantic (0)<br/>DuplicateVariantValue<br/>FinalMethodOverride"]
        Warning["Warning (1)<br/>UnusedItemQualifiers<br/>DuplicateVariantName<br/>UnusedLocal<br/>AddFieldConflict"]
        ErrorRuntime["ErrorAllowedAtRuntime (2)<br/>Runtime-Safe Errors"]
        Error["Error (3)<br/>All Other Diagnostics"]
    end
    
    Pedantic --> Warning
    Warning --> ErrorRuntime  
    ErrorRuntime --> Error
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:260-265](), [crates/compiler/frontend/src/diagnostic.rs:107-120]()

## Error Reporting Pipeline

### Reporter System Flow

```mermaid
flowchart TD
    subgraph "Error Generation"
        ParsePhase["Parsing Phase<br/>parser::Error"]
        TypePhase["Type Checking<br/>LowerError"]
        SemanticPhase["Semantic Analysis<br/>Various Diagnostics"]
    end
    
    subgraph "Reporter Collection"
        ReporterA["Reporter&lt;Diagnostic&gt;<br/>unwrap_err() method"]
        ReportMethod["report() method<br/>Single Error"]
        ReportMany["report_many() method<br/>Batch Errors"]
    end
    
    subgraph "Error Processing"
        ErrorConversion["Into&lt;Diagnostic&gt;<br/>Type Conversion"]
        SpanAttachment["ErrorWithSpan trait<br/>Source Location"]
        LevelAssignment["level() method<br/>Severity Assignment"]
    end
    
    subgraph "Output Generation"
        ErrorCollection["into_reported()<br/>Vec&lt;Diagnostic&gt;"]
        DisplayFormatting["display() method<br/>User Output"]
        CodeGeneration["code() method<br/>Error Codes"]
    end
    
    ParsePhase --> ReporterA
    TypePhase --> ReporterA
    SemanticPhase --> ReporterA
    
    ReporterA --> ReportMethod
    ReporterA --> ReportMany
    
    ReportMethod --> ErrorConversion
    ReportMany --> ErrorConversion
    
    ErrorConversion --> SpanAttachment
    SpanAttachment --> LevelAssignment
    
    LevelAssignment --> ErrorCollection
    ErrorCollection --> DisplayFormatting
    ErrorCollection --> CodeGeneration
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:275-319](), [crates/compiler/frontend/src/diagnostic.rs:358-380]()

## Specific Diagnostic Types

### Comprehensive Error Catalog

The `Diagnostic<'ctx>` enum defines numerous specific error types with detailed messaging:

#### Symbol and Import Errors
- `ImportNotFound`: Unresolved import references
- `ImportIsPrivate`: Access to private symbols  
- `NameRedefinition`: Duplicate symbol definitions
- `UnknownIntrinsic`: Invalid intrinsic function references

#### Type System Errors
- `InvalidTypeArgCount`: Generic type argument mismatches
- `UnsastisfiedBound`: Type constraint violations
- `InvalidVariance`: Type variance rule violations
- `TypeError`: General type system failures

#### Class and Inheritance Errors
- `CircularInheritance`: Cyclic inheritance chains
- `MissingMethodImpls`: Incomplete interface implementations
- `FinalMethodOverride`: Attempts to override final methods
- `DuplicateMethod`: Multiple method definitions

#### Annotation and Attribute Errors
- `UnknownAnnotation`: Invalid annotation usage
- `InvalidAnnotationType`: Wrong annotation target types
- `UserSymbolAnnotation`: User symbol modification attempts
- `IncompatibleAnnotations`: Conflicting annotations

Sources: [crates/compiler/frontend/src/diagnostic.rs:14-104]()

## Diagnostic Display and Formatting

### Source Context Integration

The diagnostic display system provides rich source context through integration with the AST source mapping:

```mermaid
graph TB
    subgraph "Display Generation"
        DiagnosticSpan["Diagnostic.span()<br/>Source Location"]
        SourceMapLookup["sources.get(span.file)<br/>File Resolution"]
        LineContext["file.lookup(span.start)<br/>Position Calculation"]
    end
    
    subgraph "Formatting Components"
        ErrorCode["self.code()<br/>Error Identifier"]
        FileLocation["file.path().display()<br/>File Path"]
        LineNumber["start.line + 1<br/>Human-Readable Line"]
        ColumnNumber["start.col + 1<br/>Human-Readable Column"]
    end
    
    subgraph "Visual Highlighting"
        SourceLine["line.trim_end()<br/>Source Code Line"]
        UnderlineCalc["underline_len calculation<br/>Error Span Marking"]
        CaretDisplay["Caret Positioning<br/>Error Location"]
    end
    
    subgraph "Output Format"
        HeaderLine["[ERROR_CODE] At file:line:col"]
        SourceDisplay["Source code line"]
        CaretLine["       ^^^^ highlighting"]
        MessageLine["Error message text"]
    end
    
    DiagnosticSpan --> SourceMapLookup
    SourceMapLookup --> LineContext
    
    LineContext --> ErrorCode
    LineContext --> FileLocation
    LineContext --> LineNumber
    LineContext --> ColumnNumber
    
    LineContext --> SourceLine
    SourceLine --> UnderlineCalc
    UnderlineCalc --> CaretDisplay
    
    ErrorCode --> HeaderLine
    FileLocation --> HeaderLine
    SourceLine --> SourceDisplay
    CaretDisplay --> CaretLine
    DiagnosticSpan --> MessageLine
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:225-257]()

### Error Code System

Each diagnostic type maps to a specific error code for programmatic handling:

| Error Code | Diagnostic Type | Purpose |
|------------|----------------|---------|
| `SYNTAX_ERR` | `SyntaxError` | Parser failures |
| `TYPE_ERR` | `TypeError` | Type system violations |
| `SYM_REDEFINITION` | `NameRedefinition` | Symbol conflicts |
| `INVALID_ANN_USE` | Annotation errors | Attribute misuse |
| `MISSING_IMPL` | `MissingMethodImpls` | Interface violations |
| `INVALID_BASE` | Inheritance errors | Class hierarchy issues |

Sources: [crates/compiler/frontend/src/diagnostic.rs:177-223]()

## Integration with Compilation Pipeline

### Compiler Stage Integration

The diagnostic system integrates with all major compilation stages:

1. **Parsing Stage**: Collects `parser::Error` instances via `SyntaxError` variant
2. **Frontend Analysis**: Reports type errors, symbol conflicts, and semantic violations  
3. **Backend Generation**: Handles code generation and optimization issues
4. **Validation Passes**: Runs specialized checks for language rules

### Error Recovery and Continuation

The `Reporter<A>` system enables error recovery by:
- Collecting multiple errors before termination
- Allowing compilation to continue after recoverable errors
- Providing batch error reporting for better user experience

Sources: [crates/compiler/frontend/src/diagnostic.rs:275-319](), [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap:1-132]()

## Example Error Output

The test snapshots demonstrate the diagnostic system's output format:

```
[SYM_REDEFINITION] At tests/data/class-checks.reds:23:7
class ClassDefinedTwice {}
      ^^^^^^^^^^^^^^^^^
this name is already defined in the scope

[INVALID_ANN_USE] At tests/data/class-checks.reds:19:1
@badAnnotation()
^^^^^^^^^^^^^^^^
`badAnnotation` is not a valid annotation in this context
```

This format provides:
- Clear error identification with bracketed codes
- Precise source location with file, line, and column
- Source code context with visual highlighting
- Human-readable error descriptions

Sources: [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap:6-14](), [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@expr-checks.reds.snap:6-9]()

---

# Page: Build and CI/CD

# Build and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/package.yml](.github/workflows/package.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [assets/macos/archive/launch_modded.sh](assets/macos/archive/launch_modded.sh)
- [assets/windows/archive/engine/config/base/scripts.ini](assets/windows/archive/engine/config/base/scripts.ini)
- [assets/windows/archive/r6/config/cybercmd/scc.toml](assets/windows/archive/r6/config/cybercmd/scc.toml)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)
- [scripts/package.ps1](scripts/package.ps1)
- [scripts/package.sh](scripts/package.sh)

</details>



This page documents the build system and continuous integration/continuous deployment (CI/CD) processes used in the redscript project. It covers the standard build process, profile-guided optimization builds, CI workflows, testing processes, and release procedures. For information about the configuration options and settings for redscript tools, see [Configuration and Settings](#7).

## Build System

The redscript project uses Cargo for building all components of the toolchain. The build system supports cross-platform compilation and generates multiple artifacts for different target platforms.

### Build Artifacts

**Build Process Overview**
```mermaid
flowchart TD
    A["cargo build --release"] --> B["Generate Platform Artifacts"]
    B --> C1["redscript-cli.exe / redscript-cli"]
    B --> C2["scc.exe / scc"]
    B --> C3["scc_lib.dll / libscc_lib.dylib / libscc_lib.so"]
    
    C3 --> D["C API for External Integration"]
    C2 --> E["CD Projekt Compatible CLI"]
    C1 --> F["Modern REDscript CLI"]
```

The build process generates the following key artifacts:

| Artifact | Purpose | Platforms |
|----------|---------|-----------|
| `redscript-cli` | Main CLI tool | Windows (.exe), macOS, Linux |
| `scc` | CD Projekt compatible compiler | Windows (.exe), macOS, Linux |
| `scc_lib` | Shared library for C API | Windows (.dll), macOS (.dylib), Linux (.so) |

Sources: [.github/workflows/package.yml:32-48](), [scripts/package.ps1:26-28](), [scripts/package.sh:30-38]()

### Cross-Platform Build Configuration

**Platform-Specific Build Matrix**
```mermaid
flowchart TD
    A["GitHub Actions Build Matrix"] --> B1["windows-latest"]
    A --> B2["macos-14"]
    
    B1 --> C1["scc.exe"]
    B1 --> C2["scc_lib.dll"] 
    B1 --> C3["redscript-cli.exe"]
    
    B2 --> D1["scc"]
    B2 --> D2["libscc_lib.dylib"]
    B2 --> D3["redscript-cli-aarch64-darwin"]
```

The build system uses GitHub Actions matrix strategy to build for multiple platforms simultaneously. Each platform produces platform-specific binaries with appropriate file extensions and naming conventions.

Sources: [.github/workflows/ci.yml:38-51](), [.github/workflows/package.yml:13-26]()

## CI Workflow

The CI system runs automatically on pull requests and pushes to version branches. It validates code quality, runs tests, and creates distributable packages.

### CI Trigger Configuration

**CI Workflow Triggers**
```mermaid
flowchart TD
    A1["push: branches: ['*.*.x']"] --> B["ci.yml Workflow"]
    A2["pull_request"] --> B
    
    B --> C["Parallel Job Execution"]
    C --> D1["check-format job"]
    C --> D2["lint job"]
    C --> D3["test job"] 
    C --> D4["package job"]
```

The CI workflow is triggered by:
- Pushes to branches matching `*.*.x` pattern (version branches)
- Any pull request to the repository

Sources: [.github/workflows/ci.yml:3-6]()

### CI Job Pipeline

**Detailed CI Job Flow**
```mermaid
flowchart TD
    subgraph "check-format"
        A1["ubuntu-latest"] --> A2["rustup toolchain install nightly"]
        A2 --> A3["cargo +nightly fmt --all --check"]
    end
    
    subgraph "lint"
        B1["windows-latest"] --> B2["rustup toolchain install stable"]
        B2 --> B3["Swatinem/rust-cache@v2"]
        B3 --> B4["cargo clippy --all-features -D warnings"]
    end
    
    subgraph "test"
        C1["windows-latest"] --> C2["rustup toolchain install stable"]
        C2 --> C3["Swatinem/rust-cache@v2"]
        C3 --> C4["cargo test --all-features"]
    end
    
    subgraph "package"
        D1["package.yml reusable workflow"] --> D2["Matrix: windows-latest, macos-14"]
        D2 --> D3["Build artifacts for each platform"]
    end
```

| Job | Platform | Purpose | Key Commands |
|-----|----------|---------|--------------|
| `check-format` | ubuntu-latest | Code formatting validation | `cargo +nightly fmt --all --check` |
| `lint` | windows-latest | Static analysis with Clippy | `cargo clippy --all-features -D warnings` |
| `test` | windows-latest | Run test suite | `cargo test --all-features` |
| `package` | Matrix (Windows/macOS) | Build release artifacts | Calls `package.yml` workflow |

Sources: [.github/workflows/ci.yml:9-51]()

### Rust Toolchain Configuration

The CI uses different Rust toolchain configurations for different jobs:
- **Formatting**: Nightly toolchain with `rustfmt` component
- **Linting/Testing**: Stable toolchain with `clippy` component
- **Caching**: `Swatinem/rust-cache@v2` for dependency caching

Sources: [.github/workflows/ci.yml:14-33]()

## Packaging and Deployment

The packaging system creates cross-platform distributable artifacts through reusable workflows and platform-specific scripts.

### Package Workflow Architecture

**Reusable Package Workflow Structure**
```mermaid
flowchart TD
    A["package.yml (reusable workflow)"] --> B["Matrix Strategy"]
    B --> C1["windows-latest + suffix: windows"]
    B --> C2["macos-14 + suffix: macos"]
    
    C1 --> D1["scripts/package.ps1"]
    C2 --> D2["scripts/package.sh"]
    
    D1 --> E1["redscript-$tag-windows.zip"]
    D2 --> E2["redscript-$tag-macos.zip"]
    
    E1 --> F["actions/upload-artifact@v4"]
    E2 --> F
```

The `package.yml` workflow accepts input parameters:
- `os`: Target operating system (`windows-latest` or `macos-14`)
- `suffix`: Platform suffix for archive naming (`windows` or `macos`)
- `tag`: Version tag for naming artifacts

Sources: [.github/workflows/package.yml:2-12]()

### Platform-Specific Packaging

**Windows Packaging Process (package.ps1)**
```mermaid
flowchart TD
    A["package.ps1 -archiveName $ARCHIVE_NAME"] --> B["Validate scc.exe exists"]
    B --> C["Create staging directory: $RUNNER_TEMP/redscript-archive"]
    C --> D["Create tools directory: engine/tools"]
    D --> E1["Copy assets/windows/archive/* to staging"]
    D --> E2["Copy scc.exe to engine/tools"]
    D --> E3["Copy scc_lib.dll to engine/tools"]
    D --> E4["Copy redscript-cli.exe to working dir"]
    E1 --> F["Compress-Archive to create .zip"]
    E2 --> F
    E3 --> F
    E4 --> F
```

**Unix Packaging Process (package.sh)**
```mermaid
flowchart TD
    A["package.sh <archive_name>"] --> B["Validate scc exists"]
    B --> C["Create staging directory: $temp_dir/redscript-archive"]
    C --> D["Create tools directory: engine/tools"]
    D --> E1["Copy scc to engine/tools"]
    D --> E2["Copy platform-specific shared library"]
    E2 --> F1["macOS: libscc_lib.dylib + assets/macos/archive/*"]
    E2 --> F2["Linux: libscc_lib.so"]
    F1 --> G1["redscript-cli-aarch64-darwin"]
    F2 --> G2["redscript-cli-x86_64-linux-gnu"]
    G1 --> H["zip -r archive"]
    G2 --> H
```

### Platform Asset Structure

The packaging process includes platform-specific assets:

| Platform | Assets Location | Shared Library | CLI Binary Name |
|----------|----------------|----------------|-----------------|
| Windows | `assets/windows/archive/*` | `scc_lib.dll` | `redscript-cli.exe` |
| macOS | `assets/macos/archive/*` | `libscc_lib.dylib` | `redscript-cli-aarch64-darwin` |
| Linux | None | `libscc_lib.so` | `redscript-cli-x86_64-linux-gnu` |

**Asset Integration Example (macOS)**
```mermaid
flowchart TD
    A["assets/macos/archive/launch_modded.sh"] --> B["Game launch script"]
    B --> C["Calls engine/tools/scc -compile"]
    C --> D["Launches Cyberpunk2077.app"]
```

Sources: [scripts/package.ps1:17-33](), [scripts/package.sh:22-42](), [assets/macos/archive/launch_modded.sh:4-7]()

### Artifact Upload Configuration

The packaging workflow uploads multiple artifacts per platform:

```yaml
- redscript-cli.exe (Windows)
- redscript-cli-aarch64-darwin (macOS)  
- redscript-cli-x86_64-linux-gnu (Linux)
- redscript-$tag-$suffix.zip (Archive)
```

Sources: [.github/workflows/package.yml:39-48]()

### Release Automation

The release system automatically creates GitHub releases when version tags are pushed, with support for both stable and prerelease versions.

**Release Workflow Trigger Patterns**
```mermaid
flowchart TD
    A1["Tag: v[0-9]+.[0-9]+.[0-9]+"] --> B["release.yml Workflow"]
    A2["Tag: v[0-9]+.[0-9]+.[0-9]+-*"] --> B
    
    B --> C["package job (Matrix Build)"]
    C --> D1["windows-latest build"]
    C --> D2["macos-14 build"]
    
    D1 --> E["publish job"]
    D2 --> E
    
    E --> F["actions/download-artifact@v4"]
    F --> G["Prerelease Detection"]
    G --> H1["gh release create (regular)"]
    G --> H2["gh release create --prerelease"]
```

### Release Tag Processing

**Version Tag Classification Logic**
```mermaid
flowchart TD
    A["github.ref_name"] --> B["Tag Format Analysis"]
    B --> C{"Contains dash?"}
    C -->|No| D["Regular Release"]
    C -->|Yes| E["Prerelease"]
    
    D --> F["FLAGS=()"]
    E --> G["FLAGS+=(--prerelease)"]
    
    F --> H["gh release create $tag $ARTIFACTS"]
    G --> I["gh release create $tag --prerelease $ARTIFACTS"]
```

The release logic determines release type using bash pattern matching:
```bash
if echo ${{ github.ref_name }} | grep -E 'v[0-9]+\.[0-9]+\.[0-9]+-.+'; then
  FLAGS+=(--prerelease)
fi
```

### Release Artifact Collection

**Artifact Download and Publishing Flow**
```mermaid
flowchart TD
    A["actions/download-artifact@v4"] --> B["path: artifacts, merge-multiple: true"]
    B --> C["find ./artifacts -type f"]
    C --> D["ARTIFACTS variable"]
    D --> E["gh release create $tag $ARTIFACTS"]
    
    subgraph "Artifact Types"
        F1["redscript-$tag-windows.zip"]
        F2["redscript-$tag-macos.zip"] 
        F3["redscript-cli.exe"]
        F4["redscript-cli-aarch64-darwin"]
    end
    
    C --> F1
    C --> F2
    C --> F3
    C --> F4
```

The publish job:
1. Downloads all artifacts from the package job
2. Merges artifacts from multiple platforms
3. Scans for all files in the artifacts directory
4. Attaches all found artifacts to the GitHub release

Sources: [.github/workflows/release.yml:4-51]()

### Release Permissions and Security

The publish job requires specific GitHub permissions:
```yaml
permissions:
  contents: write
```

This allows the workflow to create releases and upload assets to the repository.

Sources: [.github/workflows/release.yml:32-33]()

## Build and CI/CD Relationship

The relationship between the build system and CI/CD processes ensures that code changes are properly validated, built, and released.

```mermaid
flowchart TD
    subgraph "Development"
        A["Code Changes"]
        A --> B1["Local Build"]
        A --> B2["Push to Repository"]
    end
    
    subgraph "CI/CD System"
        B2 --> C1["CI Workflow (pulls/pushes)"]
        B2 --> C2["Release Workflow (version tags)"]
        
        C1 --> D1["Validate (format, lint, test)"]
        C1 --> D2["Package"]
        
        C2 --> D3["Package"]
        C2 --> D4["Publish Release"]
    end
    
    D2 --> E1["Build Artifacts (CI)"]
    D3 --> E2["Release Artifacts"]
    D4 --> E3["Published GitHub Release"]
```

This integrated system ensures:

1. All code changes are automatically validated
2. Release builds are created consistently
3. Versioned releases are properly published and archived
4. Artifacts are easily accessible for distribution

Sources: [.github/workflows/ci.yml:1-42](), [.github/workflows/release.yml:1-41](), [.github/workflows/package.yml:1-27]()

---

# Page: CI Workflow

# CI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)

</details>



This document covers the continuous integration workflows that automatically validate, test, and build the REDscript compiler toolchain. The CI system uses GitHub Actions to ensure code quality and create distributable packages across multiple platforms.

For information about the packaging and release automation processes, see [Packaging and Release](#8.2).

## Overview

The REDscript project uses a comprehensive CI/CD pipeline built on GitHub Actions that validates code changes, runs tests, and produces distributable artifacts. The system consists of two primary workflows: a continuous integration workflow for pull requests and branch pushes, and a release workflow for publishing tagged versions.

The CI pipeline operates on a multi-stage validation approach, progressing from basic formatting checks to full compilation and packaging across supported platforms.

## Workflow Triggers and Structure

### CI Workflow Triggers

The main CI workflow is triggered by two primary events as defined in [.github/workflows/ci.yml:3-7]():

```mermaid
graph TD
    PushEvent["Push to *.*.x branches"] --> CIWorkflow["CI Workflow"]
    PullRequest["Pull Request"] --> CIWorkflow
    CIWorkflow --> FormatCheck["check-format job"]
    CIWorkflow --> Lint["lint job"] 
    CIWorkflow --> Test["test job"]
    CIWorkflow --> Package["package job"]
```

**Workflow Trigger Analysis**
- **Branch Pattern**: Pushes to branches matching `*.*.x` pattern (e.g., `1.0.x`, `2.1.x`)
- **Pull Requests**: All pull requests trigger the full validation pipeline
- **Parallel Execution**: Most jobs run independently for faster feedback

Sources: [.github/workflows/ci.yml:3-7]()

### Release Workflow Triggers

The release workflow activates on version tag pushes as specified in [.github/workflows/release.yml:4-8]():

```mermaid
graph TD
    VersionTag["Version Tag Push"] --> TagPattern["v[0-9]+.[0-9]+.[0-9]+"]
    TagPattern --> ReleaseWorkflow["Release Workflow"]
    PrereleaseTag["Prerelease Tag"] --> PrereleasePattern["v[0-9]+.[0-9]+.[0-9]+-*"]
    PrereleasePattern --> ReleaseWorkflow
    ReleaseWorkflow --> PackageJob["package job"]
    ReleaseWorkflow --> PublishJob["publish job"]
    PackageJob --> PublishJob
```

**Tag Pattern Matching**
- **Release Tags**: `v1.0.0`, `v2.1.3` format for stable releases
- **Prerelease Tags**: `v1.0.0-alpha`, `v2.1.0-beta.1` format for prereleases

Sources: [.github/workflows/release.yml:4-8]()

## CI Job Pipeline

### Code Quality Validation

The CI pipeline begins with fundamental code quality checks that must pass before proceeding to compilation and testing:

```mermaid
graph LR
    subgraph "Quality Gates"
        CheckFormat["check-format<br/>ubuntu-latest"]
        Lint["lint<br/>windows-latest"] 
        Test["test<br/>windows-latest"]
    end
    
    subgraph "Format Check Process"
        CheckFormat --> InstallNightly["rustup toolchain install nightly"]
        InstallNightly --> RunFmt["cargo +nightly fmt --all -- --check"]
    end
    
    subgraph "Lint Process"
        Lint --> InstallStable["rustup toolchain install stable"]
        InstallStable --> RustCache["Swatinem/rust-cache@v2"]
        RustCache --> RunClippy["cargo clippy --all-features -- -D warnings"]
    end
    
    subgraph "Test Process"
        Test --> InstallStableTest["rustup toolchain install stable"]
        InstallStableTest --> RustCacheTest["Swatinem/rust-cache@v2"]
        RustCacheTest --> RunTests["cargo test --all-features"]
    end
```

**Quality Gate Details**
- **Format Checking**: Uses nightly `rustfmt` to enforce consistent code style
- **Linting**: Clippy runs with all warnings promoted to errors (`-D warnings`)
- **Testing**: Full test suite execution with all features enabled
- **Platform Strategy**: Linting and testing run on Windows to match primary deployment target

Sources: [.github/workflows/ci.yml:9-33]()

### Cross-Platform Package Building

The packaging stage builds distributable artifacts for multiple platforms using a reusable workflow:

```mermaid
graph TD
    subgraph "Package Strategy"
        PackageJob["package job"] --> MatrixStrategy["Matrix Strategy"]
        MatrixStrategy --> WindowsBuild["windows-latest<br/>suffix: windows"]
        MatrixStrategy --> MacOSBuild["macos-14<br/>suffix: macos"]
    end
    
    subgraph "Reusable Workflow"
        WindowsBuild --> PackageWorkflow["./.github/workflows/package.yml"]
        MacOSBuild --> PackageWorkflow
        PackageWorkflow --> TagParameter["tag: github.base_ref || github.ref_name"]
    end
    
    subgraph "Build Parameters"
        TagParameter --> OSParam["os: matrix.os"]
        TagParameter --> SuffixParam["suffix: matrix.suffix"]
    end
```

**Matrix Configuration**
- **Windows**: `windows-latest` runner with `windows` suffix
- **macOS**: `macos-14` runner (Apple Silicon) with `macos` suffix
- **Tag Resolution**: Uses PR base ref for pull requests, ref name for pushes

Sources: [.github/workflows/ci.yml:35-52]()

## Release Publication Process

### Artifact Collection and Publishing

The release workflow coordinates package building with automated GitHub release creation:

```mermaid
graph TD
    subgraph "Release Pipeline"
        PackageStage["package stage"] --> PublishStage["publish stage"]
        PackageStage --> WindowsArtifacts["Windows Artifacts"]
        PackageStage --> MacOSArtifacts["macOS Artifacts"]
    end
    
    subgraph "Publish Job Process"
        PublishStage --> CheckoutCode["actions/checkout@v4"]
        CheckoutCode --> DownloadArtifacts["actions/download-artifact@v4"]
        DownloadArtifacts --> MergeArtifacts["merge-multiple: true"]
        MergeArtifacts --> DetermineFlags["Determine Release Flags"]
        DetermineFlags --> CreateRelease["gh release create"]
    end
    
    subgraph "Release Type Detection"
        DetermineFlags --> PrereleaseCheck["grep -E 'v[0-9]+\\.[0-9]+\\.[0-9]+-.+'"]
        PrereleaseCheck --> PrereleaseFlag["--prerelease flag"]
        PrereleaseCheck --> StandardRelease["Standard Release"]
    end
```

**Release Automation Features**
- **Artifact Merging**: All platform artifacts collected into single directory
- **Prerelease Detection**: Automatic prerelease flag based on tag pattern
- **GitHub CLI Integration**: Uses `gh` tool for release creation with proper permissions

Sources: [.github/workflows/release.yml:28-51]()

## Platform Support and Toolchain Management

### Rust Toolchain Configuration

The CI system manages multiple Rust toolchain configurations for different validation purposes:

| Job | Toolchain | Components | Platform | Purpose |
|-----|-----------|------------|----------|---------|
| `check-format` | nightly | rustfmt | ubuntu-latest | Code style validation |
| `lint` | stable | clippy | windows-latest | Static analysis |
| `test` | stable | default | windows-latest | Test execution |
| `package` | stable | default | multi-platform | Release builds |

**Toolchain Strategy**
- **Nightly for Formatting**: Latest formatting features and consistency
- **Stable for Production**: Ensures compatibility with stable Rust ecosystem
- **Windows Primary**: Reflects primary deployment environment for Cyberpunk 2077
- **Cross-Platform Packaging**: Supports both Windows and macOS distributions

Sources: [.github/workflows/ci.yml:14-31](), [.github/workflows/ci.yml:22-24]()

### Caching and Performance Optimization

The CI pipeline implements caching strategies to improve build performance:

```mermaid
graph LR
    subgraph "Caching Strategy"
        RustCache["Swatinem/rust-cache@v2"] --> CargoCache["Cargo Dependencies"]
        RustCache --> TargetCache["Target Directory"]
        RustCache --> RegistryCache["Registry Index"]
    end
    
    subgraph "Cache Benefits"
        CargoCache --> FasterBuilds["Faster Dependency Resolution"]
        TargetCache --> IncrementalCompilation["Incremental Compilation"]
        RegistryCache --> ReducedNetworkIO["Reduced Network I/O"]
    end
```

**Performance Optimizations**
- **Dependency Caching**: Avoids re-downloading unchanged dependencies
- **Incremental Builds**: Preserves compilation artifacts between runs
- **Registry Optimization**: Caches crates.io registry for faster lookups

Sources: [.github/workflows/ci.yml:23](), [.github/workflows/ci.yml:32]()

## Integration with SCC Compatibility Layer

The CI system validates the SCC (Script Compiler Compatibility) layer that provides compatibility with CD Projekt's original tooling. This includes testing the C API stability and argument parsing compatibility as implemented in [crates/scc/cli/src/capi.rs:50-137]() and [crates/scc/cli/src/arguments.rs:170-305]().

**SCC Validation Components**
- **C API Stability**: Ensures binary compatibility with existing integrations
- **Argument Parsing**: Validates command-line compatibility with original `scc.exe`
- **Cross-Platform Support**: Tests SCC functionality on both Windows and macOS

The CI pipeline ensures that these compatibility layers remain functional across all supported platforms and Rust toolchain updates.

Sources: [crates/scc/cli/src/capi.rs:42-138](), [crates/scc/cli/src/arguments.rs:171-305]()

---

# Page: Packaging and Release

# Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package.yml](.github/workflows/package.yml)
- [assets/macos/archive/launch_modded.sh](assets/macos/archive/launch_modded.sh)
- [assets/windows/archive/engine/config/base/scripts.ini](assets/windows/archive/engine/config/base/scripts.ini)
- [assets/windows/archive/r6/config/cybercmd/scc.toml](assets/windows/archive/r6/config/cybercmd/scc.toml)
- [scripts/package.ps1](scripts/package.ps1)
- [scripts/package.sh](scripts/package.sh)

</details>



This document describes the packaging and release process for the REDscript toolchain. It covers how REDscript binaries are built, packaged into distribution archives, and released across multiple platforms. For information about continuous integration workflows, see [CI Workflow](8.1).

## Release Process Overview

REDscript uses GitHub Actions to automate its cross-platform build and release process. The packaging workflow is a reusable workflow that builds platform-specific distribution packages containing compiled binaries and supporting files.

**Cross-Platform Package Workflow**
```mermaid
flowchart TD
    TagInput["inputs.tag"] --> BuildJob["build job"]
    OSInput["inputs.os"] --> BuildJob
    SuffixInput["inputs.suffix"] --> BuildJob
    
    BuildJob --> RustSetup["rustup toolchain install stable"]
    RustSetup --> CargoBuild["cargo build --release"]
    CargoBuild --> PlatformCheck{"runner.os == 'Windows'"}
    
    PlatformCheck -->|Yes| WindowsPackage["scripts/package.ps1"]
    PlatformCheck -->|No| UnixPackage["scripts/package.sh"]
    
    WindowsPackage --> WindowsArtifacts["redscript-cli.exe + ZIP"]
    UnixPackage --> UnixArtifacts["redscript-cli-platform + ZIP"]
    
    WindowsArtifacts --> UploadArtifacts["actions/upload-artifact@v4"]
    UnixArtifacts --> UploadArtifacts
```

Sources: [.github/workflows/package.yml:1-49]()

## Reusable Packaging Workflow

The packaging workflow is defined as a reusable workflow in `.github/workflows/package.yml` that accepts platform-specific inputs:

| Input | Purpose | Example Values |
|-------|---------|----------------|
| `os` | GitHub runner OS | `windows-latest`, `ubuntu-latest`, `macos-latest` |
| `suffix` | Platform identifier | `win64`, `linux`, `macos` |
| `tag` | Version tag | `v0.5.3` |

**Workflow Steps:**
1. Checkout repository with full git history (`fetch-depth: 0`)
2. Install stable Rust toolchain with minimal profile
3. Enable Rust build caching with platform-specific cache keys
4. Build release binaries with `cargo build --release`
5. Execute platform-specific packaging script
6. Upload generated artifacts

The workflow generates an archive named `redscript-{tag}-{suffix}.zip` and platform-specific CLI executables.

Sources: [.github/workflows/package.yml:1-49]()

## Platform-Specific Package Structure

The packaging creates platform-appropriate archives with Cyberpunk 2077 mod-compatible directory structures.

**Package Archive Structure**
```mermaid
graph TD
    Archive["redscript-{tag}-{suffix}.zip"] --> Root["Archive Root"]
    Root --> EngineTools["engine/tools/"]
    Root --> AssetFiles["Platform Assets"]
    
    EngineTools --> SCCBinary["scc executable"]
    EngineTools --> SCCLib["scc_lib library"]
    
    subgraph "Platform Variants"
        WindowsSCC["scc.exe"]
        WindowsLib["scc_lib.dll"]
        UnixSCC["scc"]
        MacOSLib["libscc_lib.dylib"]
        LinuxLib["libscc_lib.so"]
    end
    
    SCCBinary -.-> WindowsSCC
    SCCBinary -.-> UnixSCC
    SCCLib -.-> WindowsLib
    SCCLib -.-> MacOSLib
    SCCLib -.-> LinuxLib
```

**Platform-Specific Components:**

| Platform | SCC Binary | Library | CLI Output | Asset Source |
|----------|------------|---------|------------|--------------|
| Windows | `scc.exe` | `scc_lib.dll` | `redscript-cli.exe` | `assets/windows/archive/` |
| macOS | `scc` | `libscc_lib.dylib` | `redscript-cli-aarch64-darwin` | `assets/macos/archive/` |
| Linux | `scc` | `libscc_lib.so` | `redscript-cli-x86_64-linux-gnu` | None |

Sources: [scripts/package.ps1:25-28](), [scripts/package.sh:30-38]()

## Cross-Platform Packaging Scripts

### Windows Packaging (`package.ps1`)

The PowerShell script handles Windows package creation with specific validation and directory management:

**Windows Package Process**
```mermaid
flowchart TD
    ValidateBinaries["Test-Path scc.exe"] --> CreateStaging["New-Item $stagingDir"]
    CreateStaging --> CopyAssets["Copy-Item assets/windows/archive/*"]
    CopyAssets --> CopyBinaries["Copy scc.exe, scc_lib.dll"]
    CopyBinaries --> MoveCLI["Copy redscript-cli.exe to working dir"]
    MoveCLI --> CompressArchive["Compress-Archive"]
    
    subgraph "Directory Structure"
        StagingDir["$env:RUNNER_TEMP/redscript-archive"]
        ToolsDir["$stagingDir/engine/tools"]
    end
```

The script uses environment variables to determine temporary directory location (`$env:RUNNER_TEMP` in CI, `$env:TEMP` locally) and creates the standard mod archive structure.

Sources: [scripts/package.ps1:1-34]()

### Unix Packaging (`package.sh`)

The bash script provides cross-platform Unix support with OS-specific handling:

**Unix Package Process**
```mermaid
flowchart TD
    ValidateArgs["Validate argc == 1"] --> CheckBinary["Test scc binary exists"]
    CheckBinary --> DetectOS["Detect OSTYPE"]
    DetectOS --> CopyBinaries["Copy scc, libscc_lib"]
    CopyBinaries --> OSSpecific{"OS Type"}
    
    OSSpecific -->|darwin| MacOSAssets["Copy assets/macos/archive/*"]
    OSSpecific -->|linux-gnu| LinuxBinary["Copy redscript-cli-x86_64-linux-gnu"]
    
    MacOSAssets --> MacOSCLI["Copy redscript-cli-aarch64-darwin"]
    MacOSCLI --> CreateZIP["zip -r archive"]
    LinuxBinary --> CreateZIP
```

The script detects the operating system via `$OSTYPE` and handles platform-specific library names and asset copying.

Sources: [scripts/package.sh:1-44]()

## Platform-Specific Assets

The packaging includes platform-specific assets that provide integration with Cyberpunk 2077's modding infrastructure.

### Windows Assets

Windows packages include configuration files for integration with game launchers and mod managers:

| Asset | Purpose |
|-------|---------|
| `r6/config/cybercmd/scc.toml` | CyberCmd integration configuration |
| `engine/config/base/scripts.ini` | Game engine script compilation settings |

The `scc.toml` configures the `InvokeScc` task for CyberCmd with custom cache directories and error handling options.

Sources: [assets/windows/archive/r6/config/cybercmd/scc.toml:1-9](), [assets/windows/archive/engine/config/base/scripts.ini:1-3]()

### macOS Assets

macOS packages include launch scripts for game execution:

- `launch_modded.sh` - Automatically compiles REDscript and launches Cyberpunk2077.app

The launch script uses the game directory context to locate tools and scripts: `"$game_dir/engine/tools/scc" -compile "$game_dir/r6/scripts"`

Sources: [assets/macos/archive/launch_modded.sh:1-8]()

## Release Artifacts

The packaging workflow produces platform-specific artifacts that are uploaded via `actions/upload-artifact@v4`:

**Artifact Output Matrix**

| Platform | Archive | CLI Executable | Library |
|----------|---------|----------------|---------|
| Windows | `redscript-{tag}-win64.zip` | `redscript-cli.exe` | `scc_lib.dll` |
| macOS | `redscript-{tag}-macos.zip` | `redscript-cli-aarch64-darwin` | `libscc_lib.dylib` |
| Linux | `redscript-{tag}-linux.zip` | `redscript-cli-x86_64-linux-gnu` | `libscc_lib.so` |

Each platform generates an `artifact-{os}` upload containing both the ZIP archive and the standalone CLI executable. The workflow ensures no missing files with `if-no-files-found: error`.

**Artifact Upload Configuration**
```mermaid
graph TD
    WorkflowRun["Packaging Workflow Run"] --> ArtifactUpload["actions/upload-artifact@v4"]
    
    ArtifactUpload --> WindowsArtifact["artifact-windows-latest"]
    ArtifactUpload --> MacOSArtifact["artifact-macos-latest"] 
    ArtifactUpload --> LinuxArtifact["artifact-ubuntu-latest"]
    
    WindowsArtifact --> WinFiles["redscript-cli.exe<br/>redscript-{tag}-win64.zip"]
    MacOSArtifact --> MacFiles["redscript-cli-aarch64-darwin<br/>redscript-{tag}-macos.zip"]
    LinuxArtifact --> LinuxFiles["redscript-cli-x86_64-linux-gnu<br/>redscript-{tag}-linux.zip"]
```

Sources: [.github/workflows/package.yml:39-48]()

## Installation

The redscript package is designed to be extracted into the Cyberpunk 2077 game directory. The package structure ensures that files are placed in the correct locations:

- `scc.exe` and `scc_lib.dll` go to the `engine/tools` directory
- Other assets are placed in their respective locations as defined in the package structure

This allows the game to locate and use the redscript tools during its modding processes.

Sources: [scripts/package.ps1:28-31]()

## Version Management

Version information for releases is derived from Git tags. The packaging workflow uses the following command to extract the most recent tag:

```
git describe --tags $(git rev-list --tags --max-count=1)
```

This tag is used to name the release package, ensuring consistent versioning between Git tags and the distributed archives.

Sources: [.github/workflows/package.yml:18-19]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/dotfile/Cargo.toml](crates/dotfile/Cargo.toml)
- [crates/dotfile/src/lib.rs](crates/dotfile/src/lib.rs)

</details>



This document describes the REDscript configuration system, which manages project settings through `.redscript` configuration files. The system supports source root specification, code formatting preferences, and tool-specific configuration options. For information about CLI tool usage, see [CLI Tools](#3).

## Configuration File Overview

The REDscript toolchain uses TOML-formatted `.redscript` configuration files to manage project settings. The configuration system is implemented in the `redscript-dotfile` crate and provides a unified way to specify compilation sources, formatting preferences, and tool-specific options.

### Configuration Structure

```mermaid
graph TD
    DotfileStruct["Dotfile"] --> SourceRoots["source_roots: Vec&lt;String&gt;"]
    DotfileStruct --> FormatConfig["format: FormatConfig"]
    DotfileStruct --> ToolsConfig["tools: HashMap&lt;String, Value&gt;"]
    
    SourceRoots --> DefaultRoot["Default: ['.']"]
    SourceRoots --> TemplateExpansion["Environment Variable Templates"]
    
    FormatConfig --> IndentSetting["indent: Option&lt;u16&gt;"]
    FormatConfig --> MaxWidth["max_width: Option&lt;u16&gt;"]
    FormatConfig --> ChainLimits["Chain Limits"]
    
    ChainLimits --> MaxChainFields["max_chain_fields: Option&lt;u8&gt;"]
    ChainLimits --> MaxChainCalls["max_chain_calls: Option&lt;u8&gt;"]
    ChainLimits --> MaxChainOperators["max_chain_operators: Option&lt;u8&gt;"]
    ChainLimits --> MaxChainTotal["max_chain_total: Option&lt;u8&gt;"]
    
    ToolsConfig --> ToolSpecific["Tool-specific settings"]
```

Sources: [crates/dotfile/src/lib.rs:11-20](), [crates/dotfile/src/lib.rs:58-66]()

## Source Root Configuration

Source roots define the directories where REDscript source files are located. The system supports environment variable templating for dynamic path resolution.

### Source Root Resolution Process

```mermaid
flowchart TD
    ConfigFile[".redscript file"] --> ParseSourceRoots["Parse source_roots array"]
    ParseSourceRoots --> CheckTemplate["Check for template variables"]
    
    CheckTemplate -->|"Contains {VAR}"| TemplateProcess["Template processing"]
    CheckTemplate -->|"No templates"| DirectPath["Direct path usage"]
    
    TemplateProcess --> NormalizeSlashes["Normalize backslashes to forward slashes"]
    NormalizeSlashes --> ParseTemplate["Template::parse()"]
    ParseTemplate --> RenderTemplate["template.render() with env vars"]
    RenderTemplate --> PathBufConversion["Convert to PathBuf"]
    
    DirectPath --> PathBufConversion
    PathBufConversion --> ExpandedRoots["Vec&lt;PathBuf&gt; result"]
    
    subgraph "Template Variables"
        EnvVars["Environment Variables"]
        CargoManifest["{CARGO_MANIFEST_DIR}"]
        CustomVars["Custom variables"]
    end
    
    RenderTemplate --> EnvVars
```

The `expanded_source_roots()` method processes source root templates by:

1. Normalizing path separators from backslashes to forward slashes
2. Parsing templates using the `leon` template engine
3. Rendering templates with environment variable substitution
4. Converting results to `PathBuf` instances

Sources: [crates/dotfile/src/lib.rs:23-37](), [crates/dotfile/src/lib.rs:125-152]()

## Format Configuration

The `FormatConfig` structure controls code formatting behavior across the REDscript toolchain. All formatting options are optional, allowing selective customization.

### Format Configuration Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `indent` | `Option<u16>` | Number of spaces for indentation | Not specified |
| `max_width` | `Option<u16>` | Maximum line width before wrapping | Not specified |
| `max_chain_fields` | `Option<u8>` | Maximum chained field accesses | Not specified |
| `max_chain_calls` | `Option<u8>` | Maximum chained method calls | Not specified |
| `max_chain_operators` | `Option<u8>` | Maximum chained operators | Not specified |
| `max_chain_total` | `Option<u8>` | Maximum total chain length | Not specified |

Example format configuration:
```toml
[format]
indent = 4
max_width = 100
max_chain_fields = 3
max_chain_calls = 2
```

Sources: [crates/dotfile/src/lib.rs:58-66]()

## Configuration Loading

The configuration system provides automatic discovery and fallback mechanisms for loading `.redscript` files.

### Configuration Loading Flow

```mermaid
flowchart TD
    LoadRequest["load_or_default(path)"] --> BuildPath["path.join('.redscript')"]
    BuildPath --> AttemptRead["fs::read_to_string()"]
    
    AttemptRead -->|"Success"| ParseTOML["toml::from_str()"]
    AttemptRead -->|"NotFound error"| DefaultConfig["Return Dotfile::default()"]
    AttemptRead -->|"Other error"| PropagateError["Return Err(error)"]
    
    ParseTOML -->|"Success"| ReturnConfig["Return parsed Dotfile"]
    ParseTOML -->|"Parse error"| PropagateParseError["Return parse error"]
    
    DefaultConfig --> DefaultValues["Default source_roots: ['.']<br/>Default format: all None<br/>Empty tools map"]
```

The `load_or_default()` method handles configuration loading with these behaviors:

- **File found and valid**: Parses TOML content into `Dotfile` structure
- **File not found**: Returns default configuration with current directory as source root
- **File found but invalid**: Returns parsing error for user correction
- **I/O error**: Propagates the underlying filesystem error

Sources: [crates/dotfile/src/lib.rs:39-45](), [crates/dotfile/src/lib.rs:48-56]()

## Tool-Specific Configuration

The `tools` section provides extensible configuration for different REDscript tools and plugins. This allows tools to store custom settings within the same configuration file.

### Tools Configuration Structure

```mermaid
graph TD
    ToolsMap["tools: HashMap&lt;String, Value&gt;"] --> ToolEntry1["tools.scc"]
    ToolsMap --> ToolEntry2["tools.formatter"]
    ToolsMap --> ToolEntryN["tools.custom_tool"]
    
    ToolEntry1 --> SccSettings["SCC-specific settings"]
    ToolEntry2 --> FormatterExtensions["Extended formatter options"]
    ToolEntryN --> CustomSettings["Custom tool configuration"]
    
    subgraph "Value Types"
        TomlValue["TOML Value enum"]
        StringVal["String values"]
        TableVal["Nested tables"]
        ArrayVal["Array values"]
        NumberVal["Numeric values"]
    end
    
    SccSettings --> TomlValue
    FormatterExtensions --> TomlValue
    CustomSettings --> TomlValue
```

Example tools configuration:
```toml
[tools.whatever]
field = "value"

[tools.whatever.nested]
another_field = "another_value"
```

The tools configuration uses `toml::Value` to support arbitrary TOML structures, enabling flexible tool-specific settings without requiring schema changes to the core configuration system.

Sources: [crates/dotfile/src/lib.rs:19](), [crates/dotfile/src/lib.rs:98-122]()

## Integration with CLI Tools

The configuration system integrates with the CLI toolchain through the `redscript-dotfile` dependency, enabling tools to access project-specific settings.

### CLI Integration Dependencies

```mermaid
graph TD
    RedscriptCLI["redscript-cli"] --> DotfileDep["redscript-dotfile dependency"]
    SccCLI["scc-cli"] --> DotfileDep
    
    DotfileDep --> DotfileLib["Dotfile struct and methods"]
    DotfileLib --> ConfigLoading["Configuration loading"]
    DotfileLib --> SourceRootExpansion["Source root expansion"]
    DotfileLib --> FormatSettings["Format configuration"]
    
    ConfigLoading --> TOMLParsing["TOML parsing with serde"]
    SourceRootExpansion --> TemplateEngine["leon template engine"]
    
    subgraph "External Dependencies"
        SerdeToml["serde + toml crates"]
        LeonTemplate["leon crate"]
        HashbrownMap["hashbrown::HashMap"]
    end
    
    TOMLParsing --> SerdeToml
    TemplateEngine --> LeonTemplate
    DotfileLib --> HashbrownMap
```

The CLI tools use the dotfile system by:

1. Loading configuration from the current working directory or specified path
2. Accessing source roots for compilation input discovery
3. Applying format settings during code formatting operations
4. Reading tool-specific configuration for enhanced functionality

Sources: [crates/cli/Cargo.toml:11](), [crates/dotfile/Cargo.toml:7-12]()