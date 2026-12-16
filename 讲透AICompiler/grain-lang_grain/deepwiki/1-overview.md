<!-- source: DeepWiki mcp.deepwiki.com · repo grain-lang/grain · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [docs/contributor/README.md](docs/contributor/README.md)
- [docs/contributor/data_representations.md](docs/contributor/data_representations.md)
- [grain_shorthand_color.png](grain_shorthand_color.png)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This page provides a high-level introduction to the Grain programming language, its architecture, and core components. Grain is a modern, type-safe language that compiles to WebAssembly (Wasm), enabling it to run anywhere WebAssembly is supported.

## What is Grain?

Grain is a programming language that compiles to WebAssembly through Binaryen. The language aims to bring high-level language features and type safety to the WebAssembly ecosystem while maintaining performance and portability.

Key features include:
- Static typing with type inference
- Functional programming capabilities
- Comprehensive standard library
- First-class WebAssembly support
- Module system
- Memory safety through reference counting

Sources: [README.md:21-23](), [package.json:3-4]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Layer"
        User["User Grain Code (.gr files)"]
    end
    
    subgraph "Toolchain"
        CLI["CLI (grain.js)"]
        Compiler["Grain Compiler (grainc)"]
        Format["Formatter (grainformat)"]
        Doc["Documentation Generator (graindoc)"]
        LSP["Language Server (grainlsp)"]
    end
    
    subgraph "Runtime"
        Wasm["WebAssembly (.wasm)"]
        WasmRuntime["WebAssembly Runtime (Node/Browser)"]
    end
    
    subgraph "Dependencies"
        StdLib["Standard Library"]
        Binaryen["Binaryen"]
    end
    
    User --> CLI
    CLI --> Compiler
    CLI --> Format
    CLI --> Doc
    CLI --> LSP
    
    Compiler --> Wasm
    Compiler --> |uses| StdLib
    Compiler --> |uses| Binaryen
    
    Wasm --> WasmRuntime
```

Grain consists of several core components:

1. **CLI**: Command-line interface for compiling and running Grain programs
2. **Compiler**: Transforms Grain code into WebAssembly
3. **Standard Library**: Provides common functionality and data structures
4. **Tools**: Formatter, documentation generator, and LSP server

The workflow generally involves writing Grain code, compiling it to WebAssembly, and then running it in a WebAssembly runtime such as Node.js or a browser.

Sources: [cli/package.json:1-46](), [compiler/package.json:1-46](), [compiler/esy.json:1-74]()

## Compiler Pipeline

```mermaid
flowchart LR
    Source["Source Code (.gr)"] --> Parser["Parsing"]
    Parser --> AST["AST/Parsetree"]
    AST --> TypeCheck["Type Checking"]
    TypeCheck --> TypedAST["Typed AST"]
    TypedAST --> ANF["Linearization (ANF)"]
    ANF --> CodeGen["Code Generation"]
    CodeGen --> MashTree["Mashtree IR"]
    MashTree --> WasmModule["WebAssembly Module"]
    
    ModuleSystem["Module Resolution"] -.-> Parser
    ModuleSystem -.-> TypeCheck
```

The compiler transforms Grain source code through several intermediate representations:

1. **Parsing**: Converts source code into an Abstract Syntax Tree (AST)
2. **Type Checking**: Validates types and produces a typed AST
3. **ANF Conversion**: Transforms the AST into Administrative Normal Form (ANF), a simpler representation
4. **Code Generation**: Converts ANF to WebAssembly code via Mashtree IR
5. **WebAssembly Output**: Produces a final WebAssembly module

The module system handles dependencies between Grain files throughout the pipeline.

Sources: [compiler/dune-project:1-76]()

## Memory Model

Grain uses a unique memory model that combines stack and heap allocation with a tagging system to determine types at runtime.

```mermaid
flowchart TD
    subgraph "Memory Layout"
        Stack["Stack Values"]
        Heap["Heap Values"]
    end
    
    subgraph "Stack Tags"
        SimpleNumbers["Simple Numbers (0bxx1)"]
        ShortValues["Short Values (0b010)"]
        Pointers["Heap Pointers (0b000)"]
    end
    
    subgraph "Heap Structures"
        Tuples["Tuples"]
        Arrays["Arrays"]
        Records["Records"]
        ADTs["Algebraic Data Types"]
        Strings["Strings"]
        Bytes["Bytes"]
        BoxedNumbers["Boxed Numbers"]
    end
    
    Stack --> SimpleNumbers
    Stack --> ShortValues
    Stack --> Pointers
    
    Pointers --> Tuples
    Pointers --> Arrays
    Pointers --> Records
    Pointers --> ADTs
    Pointers --> Strings
    Pointers --> Bytes
    Pointers --> BoxedNumbers
```

Values in Grain can exist either on the stack or the heap:

- **Stack values** (32 bits) are either tagged primitive values or pointers to heap objects
- **Tagged values** reserve a few bits to indicate their type, allowing runtime type detection
- **Heap values** are more complex data structures laid out in memory with type information

This model enables efficient runtime operations while maintaining type safety.

Sources: [docs/contributor/data_representations.md:1-309]()

## Standard Library

```mermaid
flowchart TD
    subgraph "Pervasives"
        Core["Core Functionality"]
    end
    
    subgraph "Base Types"
        Number["Number"]
        String["String"]
        Char["Char"]
        Bool["Boolean"]
        Int32["Int32"]
        Int64["Int64"]
        Float32["Float32"]
        Float64["Float64"]
        Uint32["Uint32"]
        Uint64["Uint64"]
        Rational["Rational"]
        BigInt["BigInt"]
    end
    
    subgraph "Data Structures"
        Array["Array"]
        List["List"]
        Map["Map"]
        Set["Set"]
        Queue["Queue"]
        Stack["Stack"]
        Buffer["Buffer"]
        Bytes["Bytes"]
        Option["Option"]
        Result["Result"]
    end
    
    subgraph "System Interfaces"
        WASI["WASI"]
        File["File"]
        Process["Process"]
        Random["Random"]
        RegExp["RegExp"]
        Uri["Uri"]
    end
    
    Pervasives --> Core
    
    Core --> |uses| Number
    Core --> |uses| String
    Core --> |uses| Bool
    
    WASI --> File
    WASI --> Process
```

Grain's standard library provides a rich set of modules:

- **Core types**: Primitive types and operations
- **Collections**: Data structures like Array, List, Map, etc.
- **System interfaces**: File I/O, processes, and other system functionality
- **WASI modules**: WebAssembly System Interface compatibility

The standard library is organized as a collection of modules that can be imported into Grain programs. Recent versions have moved system modules under the WASI namespace for better organization.

Sources: [stdlib/package.json:1-50](), [stdlib/CHANGELOG.md:52-77]()

## CLI Tools

Grain provides several command-line tools for working with Grain programs:

| Command | Description |
|---------|-------------|
| `grain compile` | Compiles Grain code to WebAssembly |
| `grain run` | Compiles and executes a Grain program |
| `grain doc` | Generates documentation from doc comments |
| `grain format` | Formats Grain source code |
| `grain lsp` | Starts the Language Server Protocol server |

These tools facilitate the development workflow from writing code to documentation and deployment.

Sources: [cli/CHANGELOG.md:1-378]()

## Project Structure

The Grain project is organized as a monorepo with several key components:

| Component | Purpose |
|-----------|---------|
| `/cli` | Command-line interface |
| `/compiler` | Core language compiler |
| `/stdlib` | Standard library |
| `/docs` | Documentation |

The project uses npm for package management and builds native executables using OCaml/Reason through esy.

Sources: [package.json:1-23]()

## Contributing to Grain

Grain is an open-source project that welcomes contributions. The development workflow typically involves:

1. Setting up the development environment
2. Making changes to the relevant component
3. Running tests
4. Submitting a pull request

For more details on contributing, see the [Development Guide](#5).

Sources: [CONTRIBUTING.md:1-54]()

## Conclusion

Grain is a modern language designed for WebAssembly with a focus on type safety, expressiveness, and performance. Its architecture combines a robust compiler, comprehensive standard library, and tooling to provide a complete development experience.

For more detailed information about specific components, see the following wiki pages:
- [Architecture](#2) - Deeper dive into Grain's architecture
- [Compiler Pipeline](#2.1) - Details of the compilation process
- [Memory Model and Type System](#2.2) - How memory and types work in Grain
- [Standard Library](#3) - Overview of the standard library modules

---

