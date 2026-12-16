<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 1 Overview · fetched 2026-11-16 -->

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

