<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 2 Architecture · fetched 2026-11-16 -->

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

