<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/app/main.cpp](codon/app/main.cpp)
- [codon/cir/llvm/llvisitor.cpp](codon/cir/llvm/llvisitor.cpp)
- [codon/cir/llvm/llvisitor.h](codon/cir/llvm/llvisitor.h)
- [codon/cir/transform/manager.h](codon/cir/transform/manager.h)
- [codon/compiler/compiler.cpp](codon/compiler/compiler.cpp)
- [codon/compiler/compiler.h](codon/compiler/compiler.h)
- [codon/dsl/dsl.h](codon/dsl/dsl.h)
- [codon/dsl/plugins.cpp](codon/dsl/plugins.cpp)
- [codon/dsl/plugins.h](codon/dsl/plugins.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [docs/start/usage.md](docs/start/usage.md)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



Codon is a high-performance, extensible Python compiler developed by Exaloop Inc. that translates Python code into optimized native executables. Unlike traditional Python interpreters, Codon employs static compilation to achieve significant performance improvements while maintaining compatibility with Python syntax and semantics.

## System Purpose and Scope

Codon transforms Python-compatible source code into efficient machine code through a multi-stage compilation pipeline. It leverages LLVM for backend optimization and code generation, supporting various output formats including executables, shared libraries, and Python extension modules.

This overview provides a high-level understanding of the Codon system architecture, its major components, and the compilation workflow. For more detailed information about specific components, please refer to their respective wiki pages.

## Compiler Architecture

The Codon compiler follows a traditional compiler architecture with clearly defined stages:

```mermaid
flowchart LR
    subgraph "Input"
        source["Source Code (.codon/.py/.seq)"]
    end
    
    subgraph "Frontend"
        parser["PEG Parser"]
        ast["Abstract Syntax Tree"]
        simplify["SimplifyVisitor"]
        typecheck["TypecheckVisitor"]
    end
    
    subgraph "Middle-end"
        translate["TranslateVisitor"]
        cir["Codon IR"]
        passes["IR Transforms"]
    end
    
    subgraph "Backend"
        llvm["LLVMVisitor"]
        llir["LLVM IR"]
        optimize["LLVM Optimizer"]
        codegen["Code Generation"]
    end
    
    subgraph "Output"
        exe["Executable"]
        library["Shared Library"]
        pyext["Python Extension"]
        jit["JIT Execution"]
    end
    
    source --> parser
    parser --> ast
    ast --> simplify
    simplify --> ast
    ast --> typecheck
    typecheck --> ast
    ast --> translate
    translate --> cir
    cir --> passes
    passes --> cir
    cir --> llvm
    llvm --> llir
    llir --> optimize
    optimize --> llir
    llir --> codegen
    codegen --> exe
    codegen --> library
    codegen --> pyext
    llir --> jit
```

Sources: [CMakeLists.txt:1-10](), [codon/compiler/compiler.cpp:1-50](), [codon/app/main.cpp:141-232]()

## Core Components

The diagram below shows the key components of the Codon system and their relationships:

```mermaid
graph TD
    subgraph "Compilation Core"
        Compiler["Compiler Class"]
        Compiler --> Cache["Cache"]
        Compiler --> JIT["JIT Compiler"]
        Compiler --> PassManager["Pass Manager"]
        Compiler --> LLVMVisitor["LLVM Visitor"]
    end
    
    subgraph "Source Processing"
        Parser["PEG Parser"] --> AST["AST Nodes"]
        AST --> SimplifyVisitor["SimplifyVisitor"]
        AST --> TypecheckVisitor["TypecheckVisitor"]
        TypecheckVisitor --> TypeContext["Type Context"]
        TranslateVisitor["TranslateVisitor"] --> IR["Codon IR"]
    end
    
    subgraph "Code Generation"
        IR --> Passes["IR Passes"]
        Passes --> OptIR["Optimized IR"]
        OptIR --> CodeGen["LLVM Code Generation"]
        CodeGen --> Output["Output Formats"]
    end
    
    subgraph "Plugin System"
        PluginManager["PluginManager"] --> DSL["DSL Extensions"]
        PluginManager --> IRPasses["Custom IR Passes"]
    end
    
    Compiler --> Parser
    Compiler --> PluginManager
    Cache <--> TypeContext
    PassManager --> Passes
    JIT --> CodeGen
    
    Output --> Executable["Executable"]
    Output --> Library["Shared Library"]
    Output --> PythonExt["Python Extension"]
```

Sources: [codon/compiler/compiler.h:17-76](), [codon/compiler/compiler.cpp:5-50]()

## Compiler Implementation

The `Compiler` class is the central orchestration point for the compilation process. It manages the following components:

- **Parser**: Transforms source code into an Abstract Syntax Tree (AST)
- **Cache**: Stores AST nodes, type information, and compilation context
- **Visitors**: Process and transform the AST through various stages
- **IR Module**: Holds the intermediate representation of the program
- **Pass Manager**: Applies optimization passes to the IR
- **LLVM Visitor**: Generates LLVM IR from Codon IR

```mermaid
classDiagram
    class Compiler {
        -string argv0
        -bool debug
        -bool pyNumerics
        -bool pyExtension
        -string input
        -PluginManager* plm
        -Cache* cache
        -Module* module
        -PassManager* pm
        -LLVMVisitor* llvisitor
        +parseFile()
        +parseCode()
        +compile()
        +load()
    }
    
    class Cache {
        +Module* module
        +bool pythonExt
        +bool pythonCompat
    }
    
    class Module {
        +setSrcInfo()
    }
    
    class LLVMVisitor {
        +visit()
        +setDebug()
        +run()
        +writeToObjectFile()
        +writeToExecutable()
        +writeToPythonExtension()
    }
    
    Compiler --> Cache : owns
    Compiler --> Module : owns
    Compiler --> LLVMVisitor : owns
    Compiler --> PluginManager : owns
    Compiler --> PassManager : owns
    Module --> Cache : references
    LLVMVisitor --> PluginManager : references
```

Sources: [codon/compiler/compiler.h:17-76](), [codon/compiler/compiler.cpp:33-50]()

## Compilation Pipeline

The compilation process follows these steps:

1. **Parsing**: Source code is parsed into an AST using a PEG parser
2. **Simplification**: The AST is transformed by the `SimplifyVisitor` to normalize code constructs
3. **Type Checking**: The `TypecheckVisitor` performs type analysis and inference
4. **IR Generation**: The `TranslateVisitor` converts the typed AST to Codon IR
5. **IR Optimization**: Multiple optimization passes transform the IR
6. **LLVM Generation**: The IR is translated to LLVM IR by the `LLVMVisitor`
7. **Code Generation**: LLVM generates the final output (executable, library, etc.)

The `compile()` method in the `Compiler` class orchestrates this process:

```
1. Parse source code (parseFile/parseCode)
2. Simplify AST (SimplifyVisitor)
3. Type check AST (TypecheckVisitor)
4. Translate to IR (TranslateVisitor)
5. Optimize IR (PassManager)
6. Generate LLVM IR (LLVMVisitor)
7. Produce final output
```

Sources: [codon/compiler/compiler.cpp:143-175]()

## Command-line Interface

Codon provides a command-line tool with multiple modes:

| Mode | Description | Example |
|------|-------------|---------|
| run | Execute a Codon program | `codon run program.codon` |
| build | Compile a program to various formats | `codon build -o program program.codon` |
| doc | Generate documentation | `codon doc directory/` |
| jit | Run in JIT mode | `codon jit` |
| jupyter | Start Jupyter kernel | `codon jupyter connection.json` |

The build mode supports various output formats:

- LLVM IR (`.ll` files)
- LLVM bitcode (`.bc` files)
- Object files (`.o` files)
- Executables
- Shared libraries (`.so` or `.dylib` files)
- Python extension modules

Sources: [codon/app/main.cpp:426-440](), [codon/app/main.cpp:322-412]()

## Build System

Codon uses CMake for its build system, with the following key components:

- Core libraries:
  - `codonrt`: Runtime library
  - `codonc`: Compiler library
  - `codon_jupyter`: Jupyter integration library
- Main executable: `codon`
- External dependencies managed via CPM (CMake Package Manager)

```mermaid
graph TD
    subgraph "Build System"
        CMake["CMakeLists.txt"] --> Libraries["External Libraries"]
        CMake --> Components["Codon Components"]
        
        Components --> codonrt["codonrt (Runtime)"]
        Components --> codonc["codonc (Compiler)"]
        Components --> codon["codon (Executable)"]
        Components --> codon_jupyter["codon_jupyter (Jupyter)"]
        
        Libraries --> LLVM["LLVM"]
        Libraries --> peglib["PEG Parser"]
        Libraries --> fmt["fmt"]
        Libraries --> gc["Boehm GC"]
        Libraries --> OpenBLAS["OpenBLAS"]
        Libraries --> re2["RE2 Regex"]
    end
```

Sources: [CMakeLists.txt:69-106](), [CMakeLists.txt:180-388](), [cmake/deps.cmake:1-191]()

## Extension System

Codon features a plugin system that allows extending its functionality:

- **DSL Extensions**: Add new language constructs 
- **Custom IR Passes**: Create new IR transformation passes
- **Standard Library Extensions**: Add new types and functions

Plugins are loaded at runtime using the `--plugin` command-line option.

Sources: [codon/compiler/compiler.cpp:51-68](), [codon/app/main.cpp:160-213]()

For more detailed information about specific components of the Codon compiler system, please refer to:

- [Architecture](#1.1) - More details on system architecture
- [Compilation Pipeline](#1.2) - In-depth explanation of the compilation process
- [Build System](#2) - Information about building Codon
- [Compiler Frontend](#3) - Details about the parser, AST, and type system
- [Compiler Middle-end](#4) - Information about the IR and optimization passes
- [Compiler Backend](#5) - Details about LLVM code generation
- [Standard Library](#8) - Documentation of the Codon standard library

---

