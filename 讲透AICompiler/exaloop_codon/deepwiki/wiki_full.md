# Page: Overview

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

# Page: High-Level Architecture

# Architecture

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
- [codon/runtime/exc.cpp](codon/runtime/exc.cpp)
- [codon/runtime/lib.cpp](codon/runtime/lib.cpp)
- [codon/runtime/lib.h](codon/runtime/lib.h)
- [docs/start/usage.md](docs/start/usage.md)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/dlopen.codon](stdlib/internal/dlopen.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [stdlib/internal/types/error.codon](stdlib/internal/types/error.codon)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



This page provides an overview of the Codon compiler system architecture, describing its major components and their interactions. For details about the step-by-step compilation process, see [Compilation Pipeline](#1.2).

## System Overview

Codon is a high-performance Python compiler that transforms Python-like code into efficient native executables, shared libraries, or Python extensions. The compiler implements ahead-of-time compilation as well as just-in-time execution capabilities.

The following diagram illustrates the high-level architecture of the Codon system:

```mermaid
graph TD
    subgraph "Compiler Frontend"
        Parser["Parser"] --> AST["AST Nodes"]
        AST --> SimplifyVisitor["SimplifyVisitor"]
        SimplifyVisitor --> TypecheckVisitor["TypecheckVisitor"]
    end
    
    subgraph "Compiler Middle-end"
        TypecheckVisitor --> TranslateVisitor["TranslateVisitor"]
        TranslateVisitor --> CIR["Codon IR"]
        CIR --> PassManager["PassManager"]
    end
    
    subgraph "Compiler Backend"
        PassManager --> LLVMVisitor["LLVMVisitor"]
        LLVMVisitor --> OutputFormats["Output Formats"]
    end
    
    subgraph "JIT Subsystem"
        JIT["JIT"] --> JITCompiler["Compiler Instance"]
        JIT --> Engine["Engine"]
        JIT --> PythonData["PythonData"]
    end
    
    subgraph "Runtime System"
        Runtime["Runtime Library"] --> GC["Garbage Collector"]
        Runtime --> ExceptionHandling["Exception Handling"]
    end
    
    JITCompiler --> Compiler["Compiler"]
    Compiler --> Cache["Cache"]
    Compiler --> Module["Module"]
    Compiler --> PassManager
    Compiler --> LLVMVisitor
    Compiler --> PluginManager["PluginManager"]
    
    Cache --> Parser
    LLVMVisitor --> Runtime
```

Sources: [codon/compiler/compiler.h:19-76](), [codon/compiler/jit.h:24-84](), [codon/compiler/jit.cpp:25-80]()

## Core Components

### Compiler

The `Compiler` class orchestrates the compilation process and manages all other components. It's defined in [codon/compiler/compiler.h:19-76]() and implemented in [codon/compiler/compiler.cpp:33-201]().

Key attributes:
- `argv0`: Path to the executable, used for locating standard libraries
- `debug`: Flag indicating whether debug mode is enabled
- `pyNumerics`: Flag controlling whether to use Python-compatible numeric semantics
- `pyExtension`: Flag indicating whether to generate a Python extension
- `cache`: AST cache storing parsing and type information
- `module`: Codon IR module representing the program
- `pm`: Pass manager for IR optimizations
- `llvisitor`: LLVM visitor for code generation

Key methods:
- `parseFile()`: Parses a source file ([codon/compiler/compiler.cpp:143-148]())
- `parseCode()`: Parses a code snippet ([codon/compiler/compiler.cpp:150-155]())
- `compile()`: Compiles the parsed code ([codon/compiler/compiler.cpp:157-175]())
- `load()`: Loads plugins ([codon/compiler/compiler.cpp:51-68]())

### JIT Engine

The `JIT` class enables just-in-time compilation and execution of Codon code, used for interactive sessions and Jupyter notebook integration. It's defined in [codon/compiler/jit.h:24-80]() and implemented in [codon/compiler/jit.cpp:25-323]().

Key attributes:
- `compiler`: Compiler instance configured for JIT compilation
- `engine`: LLVM JIT engine wrapper
- `pydata`: Data structure for Python interoperability

Key methods:
- `init()`: Initializes the JIT environment ([codon/compiler/jit.cpp:32-61]())
- `compile()`: Compiles code snippets ([codon/compiler/jit.cpp:63-82](), [codon/compiler/jit.cpp:84-161]())
- `execute()`: Executes code snippets ([codon/compiler/jit.cpp:189-199]())
- `executePython()`: Executes Python functions wrapped in Codon ([codon/compiler/jit.cpp:276-323]())

### Parser and Type System

The parser subsystem converts source code into an Abstract Syntax Tree (AST), which then undergoes simplification and type checking:

1. **Parser**: Uses a Parsing Expression Grammar (PEG) to parse Python-compatible source code
2. **SimplifyVisitor**: Transforms and simplifies the AST, handling imports, macros, etc. ([codon/compiler/compiler.cpp:83-89]())
3. **TypecheckVisitor**: Performs static type checking on the AST ([codon/compiler/compiler.cpp:98-99]())

### IR Generation and Optimization

After type checking, the AST is converted to Codon's Intermediate Representation (IR) and optimized:

1. **TranslateVisitor**: Translates the typed AST into Codon IR ([codon/compiler/compiler.cpp:111-113]())
2. **PassManager**: Applies optimization passes to the IR ([codon/compiler/compiler.cpp:158]())

### Code Generation

The optimized IR is converted to LLVM IR, which can be compiled to machine code or output in various formats:

1. **LLVMVisitor**: Generates LLVM IR from Codon IR ([codon/compiler/compiler.cpp:164]())
2. **Output Generation**: Produces various output formats ([codon/app/main.cpp:380-409]())

Sources: [codon/compiler/compiler.cpp:77-175](), [codon/app/main.cpp:322-412]()

## Compilation Pipeline

The following diagram shows the end-to-end compilation pipeline:

```mermaid
flowchart LR
    Source["Source Code (.codon/.py)"] --> Parser["PEG Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Simplify["SimplifyVisitor::apply()"]
    Simplify --> TypeCheck["TypecheckVisitor::apply()"]
    TypeCheck --> Translate["TranslateVisitor::apply()"]
    Translate --> CIR["Codon IR (Module)"]
    CIR --> IRPasses["PassManager::run()"]
    IRPasses --> LLVM["LLVMVisitor::visit()"]
    LLVM --> Output["Output Generation"]
    Output --> LLVMIR["LLVM IR (.ll)"]
    Output --> Bitcode["LLVM Bitcode (.bc)"]
    Output --> Object["Object File (.o)"]
    Output --> Exe["Executable"]
    Output --> Lib["Shared Library (.so/.dylib)"]
    Output --> PyExt["Python Extension"]
    LLVMIR -.-> Execution["Execution"]
    Bitcode -.-> Execution
    Object -.-> Execution
    Exe --> Execution
    Lib --> Execution
    PyExt --> Execution
```

Sources: [codon/compiler/compiler.cpp:77-175](), [codon/app/main.cpp:234-246](), [codon/app/main.cpp:322-412]()

The compilation process consists of several stages:

1. **Parsing**: Source code is parsed into an Abstract Syntax Tree
2. **Simplification**: AST undergoes transformations and simplifications
3. **Type Checking**: Static type checking is performed
4. **IR Generation**: Typed AST is translated to Codon IR
5. **IR Optimization**: Optimization passes are applied to the IR
6. **LLVM IR Generation**: Optimized IR is converted to LLVM IR
7. **Output Generation**: LLVM IR is compiled to the desired output format
8. **Execution**: Compiled code is executed

## Execution Modes

Codon supports multiple execution modes through its command-line interface:

| Mode | Description | Example Command |
|------|-------------|----------------|
| run | Run a Codon program interactively | `codon run program.codon` |
| build | Build a Codon program into various output formats | `codon build -o program program.codon` |
| doc | Generate documentation | `codon doc program.codon` |
| jit | Run in JIT mode for interactive sessions | `codon jit` |
| jupyter | Run as a Jupyter kernel | `codon jupyter connection.json` |

The `buildMode` function in [codon/app/main.cpp:322-412]() supports multiple output formats:

1. **LLVM IR**: Textual LLVM representation (`.ll` files)
2. **Bitcode**: Binary LLVM representation (`.bc` files)
3. **Object File**: Native object file (`.o` files)
4. **Executable**: Native executable
5. **Shared Library**: Dynamic/shared library (`.so`/`.dylib` files)
6. **Python Extension**: Python extension module

Sources: [codon/app/main.cpp:95-139](), [codon/app/main.cpp:234-246](), [codon/app/main.cpp:286-320](), [codon/app/main.cpp:322-412](), [codon/app/main.cpp:414-423](), [codon/app/main.cpp:442-476]()

## Plugin System

Codon's architecture supports extensibility through a plugin system. The `PluginManager` class handles loading and managing plugins. Plugins can:

1. Add custom expression and block statements
2. Provide additional IR optimization passes
3. Define custom standard library paths

The plugin system is initialized in the `Compiler` constructor ([codon/compiler/compiler.cpp:33-49]()) and plugins are loaded via the `load()` method ([codon/compiler/compiler.cpp:51-68]()).

Sources: [codon/compiler/compiler.cpp:51-68](), [codon/app/main.cpp:202-213](), [codon/app/main.cpp:297-308]()

## JIT Architecture

The Just-In-Time compilation system is particularly important for interactive use cases. The diagram below shows its detailed architecture:

```mermaid
flowchart TD
    subgraph "JIT System"
        JIT["JIT"] --> Compiler["Compiler Instance"]
        JIT --> Engine["Engine (LLVM JIT)"]
        JIT --> PythonData["PythonData"]
    end
    
    subgraph "JIT Operations"
        Init["init()"] --> Compile["compile()"]
        Compile --> Address["address()"]
        Address --> Run["run()"]
        Run --> Execute["execute()"]
        Execute --> ExecutePython["executePython()"]
    end
    
    subgraph "Python Integration"
        PyObj["pyobj Type"] --> PyWrapper["Python Wrapper"]
        PyWrapper --> PyConversion["Type Conversion"]
        PyConversion --> PyFunction["Python Function Call"]
    end
    
    JIT --> Init
    PythonData --> PyObj
```

Sources: [codon/compiler/jit.h:24-80](), [codon/compiler/jit.cpp:25-323]()

The JIT system supports:
1. Direct execution of Codon code snippets
2. Python interoperability for calling Python functions
3. Capturing output and handling errors
4. Reusing compiled functions through a caching mechanism

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/app/main.cpp](codon/app/main.cpp)
- [codon/cir/llvm/llvisitor.cpp](codon/cir/llvm/llvisitor.cpp)
- [codon/cir/llvm/llvisitor.h](codon/cir/llvm/llvisitor.h)
- [codon/cir/transform/manager.h](codon/cir/transform/manager.h)
- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)
- [docs/start/usage.md](docs/start/usage.md)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



This document provides a detailed overview of the Codon compiler's pipeline, from source code to executable output. The compilation pipeline is a multi-stage process that progressively transforms Python-like code into optimized native code through several intermediate representations. For information about the overall architecture, see [Architecture](#1.1).

## Overview of the Pipeline

Codon's compilation pipeline transforms source code through six distinct stages, from parsing to native code generation:

**Compilation Pipeline Stages**

```mermaid
flowchart TD
    Source["Source Code<br/>.codon/.py"] --> Parse
    
    subgraph Stage1["Stage 1: Parsing"]
        Parse["parseFile/parseCode<br/>grammar.peg"] --> AST["AST<br/>Expr/Stmt nodes"]
    end
    
    subgraph Stage2["Stage 2: Scoping"]
        AST --> Scope["ScopingVisitor::apply<br/>Identifier resolution"]
        Scope --> ScopedAST["Scoped AST"]
    end
    
    subgraph Stage3["Stage 3: Type Checking"]
        ScopedAST --> TC["TypecheckVisitor::apply"]
        TC --> Infer["inferTypes loop<br/>MAX_TYPECHECK_ITER=1000"]
        Infer --> TypedAST["Typed AST"]
    end
    
    subgraph Stage4["Stage 4: IR Translation"]
        TypedAST --> Translate["TranslateVisitor::apply"]
        Translate --> IR["ir::Module<br/>Codon IR"]
    end
    
    subgraph Stage5["Stage 5: IR Optimization"]
        IR --> PM["PassManager::run"]
        PM --> OptIR["Optimized IR"]
    end
    
    subgraph Stage6["Stage 6: Code Generation"]
        OptIR --> LLVis["LLVMVisitor::process"]
        LLVis --> LLVMIR["LLVM Module"]
        LLVMIR --> Opt["optimize()"]
        Opt --> Out["writeToObjectFile<br/>writeToExecutable<br/>writeToPythonExtension"]
    end
    
    Out --> Binary["Object/.o<br/>Executable<br/>Library/.so<br/>Python Extension"]
```

Sources: [codon/compiler/compiler.cpp:70-201](), [codon/parser/visitors/typecheck/infer.cpp:20-167](), [codon/parser/visitors/translate/translate.cpp:25-60](), [codon/cir/llvm/llvisitor.cpp:364-427]()

## Pipeline Entry Points

The `Compiler` class orchestrates the entire compilation process. It maintains a `Cache` object that stores shared state across all compilation stages.

**Compiler Class Structure**

```mermaid
classDiagram
    class Compiler {
        -cache: unique_ptr~Cache~
        -llvisitor: unique_ptr~LLVMVisitor~
        +parseFile(file, testFlags, defines) Error
        +parseCode(file, code, startLine, testFlags, defines) Error
        +compile() Error
        +docgen(files) Expected~string~
        -parse(isCode, file, code, startLine, testFlags, defines) Error
    }

    class Cache {
        +module: ir::Module*
        +typeCtx: shared_ptr~TypeContext~
        +codegenCtx: shared_ptr~TranslateContext~
        +classes: unordered_map~string,Class~
        +functions: unordered_map~string,Function~
        +globals: unordered_map~string,ir::Var*~
    }
    
    class TypeContext {
        +cache: Cache*
        +bases: vector~Base~
        +scope: vector~Context~
        +changedNodes: int
    }
    
    class TranslateContext {
        +cache: Cache*
        +bases: vector~ir::BodiedFunc*~
        +series: vector~ir::SeriesFlow*~
    }

    Compiler "1" --> "1" Cache : owns
    Cache "1" --> "1" TypeContext : owns
    Cache "1" --> "1" TranslateContext : owns
```

The `Cache` maintains:
- `classes` and `functions`: type information for all classes and functions
- `module`: the IR module being built
- `typeCtx`: context for type checking operations
- `codegenCtx`: context for IR translation

Sources: [codon/compiler/compiler.h:19-74](), [codon/parser/cache.h:65-321](), [codon/parser/visitors/typecheck/ctx.h:1-200](), [codon/parser/visitors/translate/translate_ctx.h:1-150]()

## Stage 1: Parsing

Codon uses a PEG (Parsing Expression Grammar) parser to convert source code into an Abstract Syntax Tree. The grammar is defined in `grammar.peg` and generates parser code via a code generation tool.

**Parsing Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Compiler
    participant Parser as "parseFile/parseCode"
    participant PEG as "PEG Parser<br/>grammar.peg"
    
    Client->>Compiler: parseFile(file) or parseCode(code)
    Compiler->>Compiler: parse(isCode, file, code, defines)
    Compiler->>Parser: parseFile(cache, path)<br/>or parseCode(cache, path, code)
    Parser->>PEG: Parse using grammar rules
    PEG-->>Parser: AST nodes
    Parser-->>Compiler: Stmt* (root)
    Note over Compiler: AST created with<br/>Expr and Stmt nodes
```

The parser creates two main node types:
- **Expr nodes**: expressions like `IdExpr`, `CallExpr`, `BinaryExpr`
- **Stmt nodes**: statements like `FunctionStmt`, `ClassStmt`, `AssignStmt`

All nodes inherit from `ASTNode` and contain source location information (`SrcInfo`).

Sources: [codon/compiler/compiler.cpp:70-113](), [codon/parser/peg/grammar.peg:1-850](), [codon/parser/ast/stmt.h:33-47](), [codon/parser/ast/expr.h:1-100]()

## Stage 2: Scoping

After parsing, the `ScopingVisitor` resolves identifier scopes and prepares the AST for type checking. This phase:

- Resolves variable, function, and class names to canonical identifiers
- Detects undefined variables and duplicate definitions
- Handles imports and module namespaces
- Sets up variable dominance analysis for uninitialized variable detection

**Scoping Process**

```mermaid
flowchart LR
    AST["Parsed AST"] --> SV["ScopingVisitor::apply"]
    SV --> Resolve["Resolve identifiers<br/>to canonical names"]
    Resolve --> Imports["Process imports"]
    Imports --> Dominance["Compute variable<br/>dominance"]
    Dominance --> ScopedAST["Scoped AST<br/>with canonical names"]
```

Key operations:
- `ctx->add(name, val)`: adds identifier to current scope
- `ctx->find(name)`: looks up identifier in scope chain
- Canonical names are generated using `cache->generateCanonicalName()`

Sources: [codon/compiler/compiler.cpp:77-91](), [codon/parser/visitors/scoping/scoping.cpp:1-200](), [codon/parser/cache.h:65-95]()

## Stage 3: Type Checking

The `TypecheckVisitor` implements Hindley-Milner type inference with Algorithm W. Type checking is iterative, running up to `MAX_TYPECHECK_ITER` (1000) iterations until all types are resolved or an error is detected.

**Type Checking Iterations**

```mermaid
flowchart TD
    Start["TypecheckVisitor::apply"] --> LoadStdLib["Load standard library<br/>internal.core"]
    LoadStdLib --> SetupDefines["Process -D defines"]
    SetupDefines --> InferLoop["inferTypes loop"]
    
    subgraph InferLoop["Iterative Type Inference"]
        Iter["iteration++"] --> Transform["transform(stmt)"]
        Transform --> Visit["visit() each node"]
        Visit --> Unify["unify() types"]
        Unify --> Realize["realize() when possible"]
        Realize --> Check{All done?}
        Check -->|No, changedNodes > 0| Iter
        Check -->|Yes| Done["Return typed AST"]
        Check -->|No progress| Error["Type error"]
    end
    
    Done --> VTables["prepareVTables()<br/>for polymorphic classes"]
```

Key type checking operations:

| Operation | Purpose | File Reference |
|-----------|---------|----------------|
| `unify(a, b)` | Destructively unify types a and b | [codon/parser/visitors/typecheck/infer.cpp:26-43]() |
| `realize(type)` | Instantiate generic type to concrete type | [codon/parser/visitors/typecheck/infer.cpp:172-232]() |
| `instantiateType(type)` | Create fresh unbound type variables | [codon/parser/visitors/typecheck/typecheck.h:1-300]() |
| `findBestMethod(cls, name, args)` | Select best overload | [codon/parser/visitors/typecheck/typecheck.cpp:423-464]() |
| `wrapExpr(expr, expectedType)` | Coerce expression to expected type | [codon/parser/visitors/typecheck/typecheck.cpp:588-600]() |

The iteration count is tracked in `ctx->getBase()->iteration`, and if it reaches `MAX_TYPECHECK_ITER`, type checking fails with an error.

Sources: [codon/parser/visitors/typecheck/infer.cpp:20-167](), [codon/parser/visitors/typecheck/typecheck.cpp:32-100](), [codon/parser/visitors/typecheck/call.cpp:59-231]()

## Stage 4: IR Translation

The `TranslateVisitor` converts the typed AST into Codon's intermediate representation (IR). This IR is a high-level representation that is easier to optimize than LLVM IR.

**Translation Process**

```mermaid
flowchart TD
    Start["TranslateVisitor::apply"] --> Main["Create main() function<br/>or _jit_N for JIT"]
    Main --> InitGlobals["initializeGlobals()<br/>ir::Var for each global"]
    InitGlobals --> TranslateStmts["translateStmts(stmts)"]
    
    subgraph TranslateStmts["Translation Loop"]
        Transform["transform(stmt)"] --> Visit["visit() specific node"]
        Visit --> MapToIR["Map AST to IR"]
        
        subgraph MapToIR["AST to IR Mapping"]
            Expr["Expr → ir::Value"] --> Stmt["Stmt → ir::Flow/Instr"]
            Stmt --> Func["FunctionStmt → ir::BodiedFunc"]
            Func --> Class["ClassStmt → ir::types::Type"]
        end
        
        MapToIR --> Next{More stmts?}
        Next -->|Yes| Transform
        Next -->|No| Complete["IR Module complete"]
    end
```

**Key IR node mappings:**

| AST Node | IR Node | Purpose |
|----------|---------|---------|
| `IdExpr` | `ir::VarValue` | Variable reference |
| `CallExpr` | `ir::CallInstr` | Function call |
| `IfStmt` | `ir::IfFlow` | Conditional flow |
| `ForStmt` | `ir::ForFlow` | Loop flow |
| `FunctionStmt` | `ir::BodiedFunc` | Function definition |
| `ReturnStmt` | `ir::ReturnInstr` | Return instruction |
| `AssignStmt` | `ir::AssignInstr` | Variable assignment |

The `TranslateContext` (`ctx->codegenCtx`) maintains:
- `bases`: stack of current functions being generated
- `series`: stack of current `SeriesFlow` blocks for statement sequences

Sources: [codon/parser/visitors/translate/translate.cpp:25-60](), [codon/parser/visitors/translate/translate.cpp:80-158](), [codon/parser/visitors/translate/translate.cpp:434-555]()

## Stage 5: IR Optimization

The `PassManager` applies over 50 optimization passes to the Codon IR. These passes are run before LLVM code generation to enable high-level optimizations that would be difficult to perform on LLVM IR.

**Pass Manager Execution**

```mermaid
flowchart LR
    IR["Codon IR Module"] --> PM["PassManager::run()"]
    
    subgraph PM["Pass Manager"]
        Register["Register passes"] --> Execute["Execute in order"]
        
        subgraph Passes["Optimization Passes"]
            P1["Function inlining"]
            P2["Dead code elimination"]
            P3["Constant folding"]
            P4["Loop optimization"]
            P5["Pipeline scheduling"]
            P6["Type simplification"]
            Pn["... 50+ passes"]
        end
        
        Execute --> Passes
    end
    
    PM --> OptIR["Optimized IR"]
```

Key optimization passes include:
- `InlinePass`: inlines small functions
- `DeadCodeElimPass`: removes unreachable code
- `FoldingPass`: constant folding and propagation
- `PipelineSchedulingPass`: optimizes pipeline expressions
- `LoopOptimizationPass`: loop unrolling and vectorization

The pass manager iterates until no more changes are made or a fixed point is reached.

Sources: [codon/compiler/compiler.cpp:157-158](), [codon/cir/transform/pass.h:1-100](), [codon/cir/transform/manager.cpp:1-200]()

## Stage 6: LLVM Code Generation

The `LLVMVisitor` traverses the Codon IR and generates LLVM IR instructions. It maintains an LLVM context, module, and IR builder throughout the process.

**LLVM Visitor Architecture**

```mermaid
classDiagram
    class LLVMVisitor {
        -context: unique_ptr~LLVMContext~
        -M: unique_ptr~Module~
        -B: unique_ptr~IRBuilder~
        -func: llvm::Function*
        -block: llvm::BasicBlock*
        -value: llvm::Value*
        -vars: map~id_t,Value*~
        -funcs: map~id_t,Function*~
        +process(node) void
        +visit(Module) void
        +visit(BodiedFunc) void
        +visit(SeriesFlow) void
        +visit(IfFlow) void
        +visit(WhileFlow) void
        +visit(CallInstr) void
        +visit(ReturnInstr) void
    }
    
    class DebugInfo {
        +builder: DIBuilder*
        +unit: DICompileUnit*
        +getFile(path) DIFile*
    }
    
    LLVMVisitor --> DebugInfo : db
```

**IR to LLVM Translation Flow**

```mermaid
flowchart TD
    Start["LLVMVisitor::process(module)"] --> RegGlobals["registerGlobal() for each var"]
    RegGlobals --> VisitFuncs["visit each BodiedFunc"]
    
    subgraph VisitFuncs["Function Translation"]
        CreateFunc["Create llvm::Function"] --> SetupBlocks["Create entry block"]
        SetupBlocks --> TranslateBody["Translate function body"]
        
        subgraph TranslateBody["Body Translation"]
            VisitFlow["visit(Flow)"] --> CreateBBs["Create BasicBlocks"]
            CreateBBs --> VisitInstr["visit(Instr)"]
            VisitInstr --> EmitLLVM["Emit LLVM instructions"]
        end
        
        TranslateBody --> SetDebug["Set debug info"]
    end
    
    VisitFuncs --> Finalize["db.builder->finalize()"]
    Finalize --> LLVMModule["llvm::Module"]
```

Key mappings from Codon IR to LLVM IR:

| Codon IR | LLVM IR | Method |
|----------|---------|--------|
| `ir::BodiedFunc` | `llvm::Function` | `visit(BodiedFunc*)` |
| `ir::SeriesFlow` | Basic blocks | `visit(SeriesFlow*)` |
| `ir::IfFlow` | Branch instructions | `visit(IfFlow*)` |
| `ir::CallInstr` | `call` instruction | `visit(CallInstr*)` |
| `ir::ReturnInstr` | `ret` instruction | `visit(ReturnInstr*)` |
| `ir::VarValue` | `llvm::Value*` | `getVar(var)` |

The visitor maintains:
- `vars`: map of Codon variables to LLVM values
- `funcs`: map of Codon functions to LLVM functions
- `block`: current LLVM basic block being generated
- `value`: most recently generated LLVM value

Sources: [codon/cir/llvm/llvisitor.h:19-240](), [codon/cir/llvm/llvisitor.cpp:88-312](), [codon/cir/llvm/llvisitor.cpp:354-367]()

## LLVM Optimization and Output

After generating LLVM IR, the module undergoes LLVM's standard optimization pipeline, then is compiled to the target format.

**Optimization and Code Generation**

```mermaid
flowchart TD
    LLVMIR["LLVM Module"] --> Pipeline["runLLVMPipeline()"]
    
    subgraph Pipeline["LLVM Optimization"]
        Finalize["db.builder->finalize()"] --> Optimize["optimize(M, debug, jit, plugins)"]
        
        subgraph Optimize["Optimization Passes"]
            O0["Debug: -O0<br/>No optimization"]
            O2["Release: -O2<br/>Standard opts"]
            O3["Aggressive: -O3<br/>Max performance"]
            Vectorize["Vectorization"]
            IPO["Interprocedural opts"]
        end
    end
    
    Pipeline --> Output["Select output format"]
    
    subgraph Output["Code Generation"]
        Output --> Obj["writeToObjectFile()<br/>.o"]
        Output --> Exe["writeToExecutable()<br/>executable/library"]
        Output --> BC["writeToBitcodeFile()<br/>.bc"]
        Output --> LL["writeToLLFile()<br/>.ll"]
        Output --> PyExt["writeToPythonExtension()<br/>.so Python module"]
    end
```

**Output Format Methods:**

| Method | Output | Optimization | Linking |
|--------|--------|--------------|---------|
| `writeToObjectFile()` | Object file (.o) | Yes | No |
| `writeToExecutable()` | Executable/library | Yes | Yes (with g++) |
| `writeToBitcodeFile()` | LLVM bitcode (.bc) | Yes | No |
| `writeToLLFile()` | LLVM IR text (.ll) | Optional | No |
| `writeToPythonExtension()` | Python module (.so) | Yes | Yes |

The `writeToExecutable()` method:
1. Writes object file via `writeToObjectFile()`
2. Invokes g++/clang++ to link with:
   - `-lcodonrt`: Codon runtime library
   - `-lomp`: OpenMP runtime
   - `-lpthread`, `-ldl`, `-lz`, `-lm`: system libraries
3. Sets up RPATHs for library discovery

For Python extensions, `writeToPythonExtension()` generates:
- `PyMethodDef` structures for exported functions
- `PyTypeObject` structures for exported classes
- `PyInit_<module>` initialization function
- Wrapper functions that convert exceptions to Python exceptions

Sources: [codon/cir/llvm/llvisitor.cpp:371-427](), [codon/cir/llvm/llvisitor.cpp:454-604](), [codon/cir/llvm/llvisitor.cpp:711-1200](), [codon/cir/llvm/optimize.cpp:15-180]()

## Output Generation

Finally, the optimized LLVM IR is used to generate various output formats:

```mermaid
flowchart LR
    subgraph "LLVMVisitor Output Methods"
        runLLVMPipeline["runLLVMPipeline()"] --> outputs
        
        subgraph outputs ["Output Formats"]
            writeToObjectFile["writeToObjectFile()"]
            writeToExecutable["writeToExecutable()"]
            writeToBitcodeFile["writeToBitcodeFile()"]
            writeToLLFile["writeToLLFile()"]
            writeToPythonExtension["writeToPythonExtension()"]
            run["run()"]
        end
    end
    
    writeToObjectFile --> objectFile[".o Object File"]
    writeToExecutable --> executable["Executable/Shared Library"]
    writeToBitcodeFile --> bitcode[".bc LLVM Bitcode"]
    writeToLLFile --> llFile[".ll LLVM IR"]
    writeToPythonExtension --> pyExt["Python Extension"]
    run --> execution["JIT Execution"]
```

The output format is determined by the command-line arguments passed to the `codon` utility:

```cpp
// In main.cpp, buildMode() function
switch (buildKind) {
case BuildKind::LLVM:
  compiler->getLLVMVisitor()->writeToLLFile(filename);
  break;
case BuildKind::Bitcode:
  compiler->getLLVMVisitor()->writeToBitcodeFile(filename);
  break;
case BuildKind::Object:
  compiler->getLLVMVisitor()->writeToObjectFile(filename);
  break;
case BuildKind::Executable:
  compiler->getLLVMVisitor()->writeToExecutable(filename, argv0, false, libsVec, lflags);
  break;
case BuildKind::Library:
  compiler->getLLVMVisitor()->writeToExecutable(filename, argv0, true, libsVec, lflags);
  break;
// ...
}
```

Sources: [codon/app/main.cpp:322-412](), [codon/cir/llvm/llvisitor.cpp:362-435]()

## Compiler Modes

The Codon compiler operates in several modes, each invoking different parts of the compilation pipeline:

**Compiler Operation Modes**

| Mode | Command | Pipeline Stages | Output |
|------|---------|----------------|--------|
| Build | `codon build` | All 6 stages | Object/executable/library |
| Run | `codon run` | All 6 stages + execution | Runs program |
| JIT | `codon` (REPL) | Incremental compilation | Interactive evaluation |
| Doc | `codon doc` | Parse + limited typecheck | JSON documentation |

**Mode Selection Flow**

```mermaid
flowchart TD
    Start["main()"] --> Parse["Parse command line"]
    Parse --> Mode{Mode?}
    
    Mode -->|build| Build["buildMode()"]
    Mode -->|run| Run["runMode()"]
    Mode -->|doc| Doc["docMode()"]
    Mode -->|jupyter| Jupyter["jupyterMode()"]
    Mode -->|default| JIT["JIT REPL"]
    
    subgraph Build["Build Mode"]
        B1["Compiler::parseFile()"] --> B2["Compiler::compile()"]
        B2 --> B3{BuildKind?}
        B3 -->|Object| Obj["writeToObjectFile()"]
        B3 -->|Executable| Exec["writeToExecutable()"]
        B3 -->|Library| Lib["writeToExecutable(library=true)"]
        B3 -->|PyExtension| PyExt["writeToPythonExtension()"]
        B3 -->|LLVM| LLIR["writeToLLFile()"]
        B3 -->|Bitcode| BC["writeToBitcodeFile()"]
    end
    
    subgraph Run["Run Mode"]
        R1["Build executable"] --> R2["fork() + execvp()"]
    end
    
    subgraph JIT["JIT Mode"]
        J1["JIT::init()"] --> J2["Read-eval-print loop"]
        J2 --> J3["JIT::execute()"]
        J3 --> J2
    end
```

**Run mode execution:**
Run mode builds an executable then executes it using `fork()` and `execvp()`. The temporary executable is placed in `/tmp` and cleaned up after execution.

**JIT mode incremental compilation:**
JIT mode uses `JITState` to track compilation checkpoints. Each REPL input:
1. Creates a checkpoint with `checkpoint()`
2. Compiles the input incrementally
3. Executes via LLVM's ORC JIT
4. Can rollback with `restore()` if compilation fails

Sources: [codon/app/main.cpp:114-476](), [codon/compiler/jit.cpp:15-300]()

## Python Integration

Codon provides seamless integration with Python through Python extension modules. When compiling with the `pyext` option, the compiler generates a Python extension module that can be imported directly into Python:

```cpp
// In main.cpp, buildMode() function
case BuildKind::PyExtension:
  compiler->getCache()->pyModule->name =
      pyModule.empty() ? llvm::sys::path::stem(compiler->getInput()).str() : pyModule;
  compiler->getLLVMVisitor()->writeToPythonExtension(*compiler->getCache()->pyModule, filename);
  break;
```

The Python integration includes:
- Converting between Codon and Python types
- Handling Python exceptions
- Supporting Python's object model

Sources: [codon/app/main.cpp:394-403](), [codon/parser/cache.cpp:236-309]()

In summary, Codon's compilation pipeline transforms high-level Python-like code through multiple stages of analysis, transformation, and optimization, ultimately producing efficient native code that can be executed directly or integrated with Python.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/deps.cmake](cmake/deps.cmake)
- [codon/util/serialize.h](codon/util/serialize.h)
- [codon/util/tser.h](codon/util/tser.h)
- [test/main.cpp](test/main.cpp)

</details>



The Codon build system is responsible for compiling the Codon compiler, runtime library, standard library, and associated tools from source code. It uses CMake as the primary build configuration system, CPM for C++ dependency management, and GitHub Actions for continuous integration and deployment. This page covers the build configuration, dependencies, build targets, CI/CD pipeline, and testing infrastructure.

For information about the runtime library's functionality, see [Runtime System](#8). For details about compiler internals, see [Compiler Core](#3).

---

## Build Configuration Overview

The build system is configured through CMake and produces multiple artifacts: the `codon` executable, the compiler library (`libcodonc.so`), the runtime library (`libcodonrt.so`), a Jupyter kernel library, and a test runner. The build supports multiple platforms (Linux x86_64/aarch64, macOS x86_64/arm64) and requires C++20 with LLVM 18.1.7.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Build Configuration"
        CMake["CMakeLists.txt<br/>Project: Codon 0.19.4"]
        DepsCMake["cmake/deps.cmake<br/>CPM Dependency Manager"]
        ConfigH["cmake/config.h.in<br/>Version Configuration"]
        
        CMake --> DepsCMake
        CMake --> ConfigH
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM 18.1.7<br/>find_package"]
        CPMDeps["CPM-Managed Dependencies"]
        
        Peglib["peglib<br/>PEG parser"]
        Fmt["fmt 11.1.0<br/>Formatting"]
        GC["bdwgc 8.0.5<br/>Boehm GC"]
        RE2["re2<br/>Regex engine"]
        Zlib["zlibng 2.0.5<br/>Compression"]
        BZ2["bz2 1.0.8<br/>bzip2"]
        XZ["xz 5.2.5<br/>LZMA"]
        Backtrace["libbacktrace<br/>Stack traces"]
        Highway["highway 1.2.0<br/>SIMD"]
        FastFloat["fast_float 6.1.1<br/>Float parsing"]
        OpenBLAS["OpenBLAS 0.3.29<br/>Linux only"]
        TOML["tomlplusplus 3.2.0<br/>Config parsing"]
        Semver["semver 0.3.0<br/>Version handling"]
        
        CPMDeps --> Peglib
        CPMDeps --> Fmt
        CPMDeps --> GC
        CPMDeps --> RE2
        CPMDeps --> Zlib
        CPMDeps --> BZ2
        CPMDeps --> XZ
        CPMDeps --> Backtrace
        CPMDeps --> Highway
        CPMDeps --> FastFloat
        CPMDeps --> OpenBLAS
        CPMDeps --> TOML
        CPMDeps --> Semver
        
        DepsCMake --> CPMDeps
    end
    
    subgraph "Generated Sources"
        Peg2Cpp["peg2cpp<br/>Tool executable"]
        CodonRules["codon_rules.cpp<br/>From grammar.peg"]
        OMPRules["omp_rules.cpp<br/>From openmp.peg"]
        
        Peg2Cpp --> CodonRules
        Peg2Cpp --> OMPRules
    end
    
    subgraph "Build Targets"
        CodonRT["libcodonrt.so<br/>Runtime library"]
        CodonC["libcodonc.so<br/>Compiler library"]
        CodonExe["codon<br/>Main executable"]
        CodonJupyter["libcodon_jupyter.so<br/>Jupyter kernel"]
        CodonTest["codon_test<br/>Test runner"]
        StdlibRC["codon-stdlib<br/>Embedded resources"]
        
        CodonRules --> CodonC
        OMPRules --> CodonC
        StdlibRC --> CodonC
        
        GC --> CodonRT
        RE2 --> CodonRT
        Zlib --> CodonRT
        BZ2 --> CodonRT
        XZ --> CodonRT
        Backtrace --> CodonRT
        Highway --> CodonRT
        OpenBLAS --> CodonRT
        
        CodonRT --> CodonC
        LLVM --> CodonC
        Fmt --> CodonC
        Peglib --> CodonC
        TOML --> CodonC
        Semver --> CodonC
        FastFloat --> CodonC
        
        CodonC --> CodonExe
        CodonC --> CodonTest
        Fmt --> CodonExe
    end
    
    CMake --> Peg2Cpp
    CMake --> CodonRT
    CMake --> CodonC
    CMake --> CodonExe
    CMake --> CodonJupyter
    CMake --> CodonTest
    CMake --> StdlibRC
```

Sources: [CMakeLists.txt:1-552](), [cmake/deps.cmake:1-182]()

---

## CMake Project Configuration

The root `CMakeLists.txt` defines the Codon project with version 0.19.4 and configures the build environment.

### Project Metadata

| Property | Value | Source |
|----------|-------|--------|
| Project Name | Codon | [CMakeLists.txt:2-6]() |
| Version | 0.19.4 | [CMakeLists.txt:4]() |
| JIT Python Version | 0.4.4 | [CMakeLists.txt:7]() |
| C++ Standard | C++20 | [CMakeLists.txt:17]() |
| Homepage | https://github.com/exaloop/codon | [CMakeLists.txt:5]() |

The version information is configured into header and Python files:
- [CMakeLists.txt:8-9](): Generates `codon/config/config.h` from `cmake/config.h.in`
- [CMakeLists.txt:10-11](): Generates `jit/codon/version.py` from `cmake/config.py.in`

### Compiler Flags

The build system sets different compiler flags based on the compiler and build type:

```mermaid
graph LR
    subgraph "Compiler Detection"
        DetectCompiler["CMAKE_CXX_COMPILER_ID"]
        IsClang{"Clang?"}
        IsGCC["GCC/Other"]
        
        DetectCompiler --> IsClang
        IsClang -->|Yes| ClangFlags
        IsClang -->|No| IsGCC
    end
    
    subgraph "Compiler Flags"
        ClangFlags["Clang Flags:<br/>-pedantic<br/>-fvisibility-inlines-hidden<br/>-Wno-return-type-c-linkage<br/>-Wno-gnu-zero-variadic-macro-arguments<br/>-Wno-deprecated-declarations"]
        GCCFlags["GCC Flags:<br/>-Wno-return-type"]
    end
    
    subgraph "Build Type Flags"
        BuildType{"Build Type"}
        DebugFlags["Debug:<br/>-g<br/>-fno-limit-debug-info (Clang)"]
        ReleaseFlags["Release:<br/>-O3"]
        
        BuildType -->|Debug| DebugFlags
        BuildType -->|Release| ReleaseFlags
    end
```

Sources: [CMakeLists.txt:17-30]()

### RPATH Configuration

The build uses `CMAKE_BUILD_WITH_INSTALL_RPATH` to embed relative runtime paths, making the installation relocatable:

| Platform | RPATH Configuration |
|----------|---------------------|
| macOS | `@loader_path;@loader_path/../lib/codon` |
| Linux | `$ORIGIN:$ORIGIN/../lib/codon` |

Sources: [CMakeLists.txt:47-52]()

---

## Dependency Management with CPM

The build system uses CPM (CMake Package Manager) version 0.40.8 to automatically download and configure external dependencies. The CPM script is downloaded at configure time if not already present.

**Dependency Resolution Flow**

```mermaid
graph TB
    ConfigureTime["CMake Configure Time"]
    CPMDownload{"CPM.cmake exists?"}
    DownloadCPM["Download CPM 0.40.8<br/>from GitHub"]
    IncludeCPM["Include CPM.cmake"]
    
    ConfigureTime --> CPMDownload
    CPMDownload -->|No| DownloadCPM
    CPMDownload -->|Yes| IncludeCPM
    DownloadCPM --> IncludeCPM
    
    IncludeCPM --> CPMAddPackages
    
    subgraph CPMAddPackages["CPMAddPackage Calls"]
        Peglib_Call["peglib<br/>exaloop/cpp-peglib:codon"]
        Fmt_Call["fmt<br/>fmtlib/fmt:11.1.0"]
        TOML_Call["tomlplusplus<br/>marzer/tomlplusplus:v3.2.0"]
        Semver_Call["semver<br/>Neargye/semver:v0.3.0"]
        Zlib_Call["zlib-ng<br/>zlib-ng/zlib-ng:2.0.5"]
        XZ_Call["xz<br/>xz-mirror/xz:5.2.5"]
        BZ2_Call["bz2<br/>bzip2-1.0.8.tar.gz"]
        GC_Call["bdwgc<br/>exaloop/bdwgc:8.0.5"]
        Backtrace_Call["libbacktrace<br/>ianlancetaylor/libbacktrace"]
        RE2_Call["re2<br/>google/re2:2022-06-01"]
        FastFloat_Call["fast_float<br/>fastfloat/fast_float:v6.1.1"]
        OpenBLAS_Call["OpenBLAS<br/>OpenMathLib/OpenBLAS:v0.3.29"]
        Highway_Call["highway<br/>google/highway:1.2.0"]
    end
    
    CPMAddPackages --> BuildTargets["Available for Linking"]
```

Sources: [cmake/deps.cmake:1-182]()

### Key Dependencies

| Dependency | Version | Purpose | Build Options |
|------------|---------|---------|---------------|
| **peglib** | codon branch | PEG parser generator | `BUILD_TESTS OFF` |
| **fmt** | 11.1.0 | String formatting | `CMAKE_POSITION_INDEPENDENT_CODE ON`, `FMT_INSTALL ON` |
| **tomlplusplus** | v3.2.0 | TOML configuration parsing | Header-only |
| **semver** | v0.3.0 | Semantic versioning | Header-only |
| **zlibng** | 2.0.5 | Compression (zlib-compatible) | `ZLIB_COMPAT ON`, `ZLIB_ENABLE_TESTS OFF` |
| **xz** | 5.2.5 | LZMA compression | `BUILD_SHARED_LIBS OFF` |
| **bz2** | 1.0.8 | bzip2 compression | Custom build (static library) |
| **bdwgc** | 8.0.5 | Boehm garbage collector | `enable_threads ON`, `enable_large_config ON` |
| **libbacktrace** | Latest | Stack trace generation | Custom build configuration |
| **re2** | 2022-06-01 | Regular expression engine | `RE2_BUILD_TESTING OFF` |
| **fast_float** | v6.1.1 | Fast floating-point parsing | Header-only |
| **OpenBLAS** | v0.3.29 | Linear algebra (Linux only) | `DYNAMIC_ARCH ON`, `NUM_THREADS 64` |
| **highway** | 1.2.0 | SIMD operations | `HWY_ENABLE_CONTRIB ON` |

Sources: [cmake/deps.cmake:9-182]()

### Special Dependency Handling

**Boehm GC Configuration** [cmake/deps.cmake:78-92]():
- Threads enabled for concurrent collection
- Large configuration support for handling large heaps
- Thread-local allocation optimization
- Fork handling enabled

**libbacktrace Configuration** [cmake/deps.cmake:94-140]():
- Platform-specific configuration (ELF on Linux, Mach-O on macOS)
- Generates `backtrace-supported.h` and `config.h` at configure time
- Enables unwind tables and GNU extensions

**OpenBLAS** (Linux only) [cmake/deps.cmake:158-170]():
- Requires Fortran compiler
- Dynamic architecture detection
- Configured for up to 64 threads

---

## Build Targets

The build produces several libraries and executables. Below is a complete listing:

### Primary Build Targets

| Target | Type | Description | Output |
|--------|------|-------------|--------|
| **codon** | Executable | Command-line compiler tool | `codon` |
| **codonc** | Shared Library | Compiler library containing all compilation infrastructure | `libcodonc.so`/`.dylib` |
| **codonrt** | Shared Library | Runtime library with GC, exceptions, I/O | `libcodonrt.so`/`.dylib` |
| **codon_jupyter** | Shared Library | Jupyter kernel integration | `libcodon_jupyter.so`/`.dylib` |
| **codon_test** | Executable | Google Test test runner | `codon_test` |
| **peg2cpp** | Executable | PEG grammar to C++ converter (build tool) | `peg2cpp` |
| **codonfloat** | Static Library | Floating-point conversion routines | `libcodonfloat.a` |
| **codon-stdlib** | Resource Library | Embedded standard library files | (embedded in `libcodonc`) |

**Build Dependency Graph**

```mermaid
graph TD
    subgraph "Tool Targets"
        peg2cpp["peg2cpp<br/>Tool Executable"]
    end
    
    subgraph "Generated Sources"
        codon_rules["codon_rules.cpp<br/>grammar.peg → C++"]
        omp_rules["omp_rules.cpp<br/>openmp.peg → C++"]
    end
    
    subgraph "Support Libraries"
        codonfloat["codonfloat<br/>Static Library"]
        codon_stdlib["codon-stdlib<br/>Resource Library"]
    end
    
    subgraph "Core Libraries"
        codonrt["codonrt<br/>Runtime Shared Library"]
        codonc["codonc<br/>Compiler Shared Library"]
    end
    
    subgraph "Executables"
        codon["codon<br/>Main Executable"]
        codon_test["codon_test<br/>Test Runner"]
    end
    
    subgraph "Special Targets"
        codon_jupyter["codon_jupyter<br/>Jupyter Kernel"]
        headers["headers<br/>Custom Target"]
        libs["libs<br/>Custom Target"]
    end
    
    peg2cpp --> codon_rules
    peg2cpp --> omp_rules
    
    codon_rules --> codonc
    omp_rules --> codonc
    codon_stdlib --> codonc
    
    codonfloat --> codonrt
    codonrt --> codonc
    
    codonc --> codon
    codonc --> codon_test
    
    codonrt --> headers
    codonc --> headers
    
    codonrt --> libs
    codonc --> libs
```

Sources: [CMakeLists.txt:54-515]()

### Parser Generation

The build system generates C++ code from PEG grammar files using the `peg2cpp` tool:

1. **Build peg2cpp** [CMakeLists.txt:54-56](): A tool executable that converts PEG grammars to C++ parsers
2. **Generate codon_rules.cpp** [CMakeLists.txt:57-61](): Converts `codon/parser/peg/grammar.peg` to C++ parser code
3. **Generate omp_rules.cpp** [CMakeLists.txt:62-66](): Converts `codon/parser/peg/openmp.peg` to OpenMP parser code

These generated files are then compiled into the `codonc` library.

### Runtime Library (codonrt)

The runtime library contains core services required at program execution time:

**Runtime Library Components** [CMakeLists.txt:73-172]():

```mermaid
graph TB
    subgraph "Source Files"
        lib_h["codon/runtime/lib.h"]
        lib_cpp["codon/runtime/lib.cpp"]
        re_cpp["codon/runtime/re.cpp"]
        exc_cpp["codon/runtime/exc.cpp"]
        numpy_sort["codon/runtime/numpy/sort.cpp"]
        numpy_loops["codon/runtime/numpy/loops.cpp"]
        numpy_zmath["codon/runtime/numpy/zmath.cpp"]
    end
    
    subgraph "Static Dependencies"
        codonfloat["codonfloat<br/>Float conversions"]
        zlibstatic["zlibstatic"]
        gc["gc<br/>Boehm GC"]
        bz2["bz2"]
        liblzma["liblzma"]
        re2["re2"]
        hwy["hwy"]
        hwy_contrib["hwy_contrib"]
    end
    
    subgraph "System Libraries"
        libgfortran["libgfortran"]
        libquadmath["libquadmath"]
        libgcc["libgcc_s"]
        OpenBLAS["OpenBLAS<br/>(Linux)"]
        Accelerate["Accelerate<br/>(macOS)"]
    end
    
    subgraph "Linking Strategy"
        WholeArchive["Whole Archive Linking<br/>(forces all symbols)"]
        RegularLink["Regular Linking"]
    end
    
    lib_h --> codonrt
    lib_cpp --> codonrt
    re_cpp --> codonrt
    exc_cpp --> codonrt
    numpy_sort --> codonrt
    numpy_loops --> codonrt
    numpy_zmath --> codonrt
    
    codonfloat --> WholeArchive
    zlibstatic --> WholeArchive
    gc --> WholeArchive
    bz2 --> WholeArchive
    liblzma --> WholeArchive
    re2 --> WholeArchive
    hwy --> WholeArchive
    hwy_contrib --> WholeArchive
    OpenBLAS --> WholeArchive
    
    WholeArchive --> codonrt
    
    libgfortran --> RegularLink
    libquadmath --> RegularLink
    libgcc --> RegularLink
    Accelerate --> RegularLink
    
    RegularLink --> codonrt
    
    codonrt["libcodonrt.so<br/>Shared Library"]
```

**Platform-Specific Linking** [CMakeLists.txt:139-159]():
- **macOS**: Uses `-Wl,-force_load` to include all symbols; links with Accelerate framework
- **Linux**: Uses `-Wl,--whole-archive` and `-Wl,--no-whole-archive`; statically links OpenBLAS

**System Libraries** [CMakeLists.txt:106-131]():
The build requires system Fortran libraries. The `CODON_SYSTEM_LIBRARIES` environment variable must point to a directory containing:
- `libgfortran.so.5` (or `.dylib` on macOS)
- `libquadmath.so.0` (optional, x86_64 only)
- `libgcc_s.so.1` (or `.dylib` on macOS)

These are copied into the build directory using the `scripts/get_system_libs.sh` script.

Sources: [CMakeLists.txt:98-172]()

### Compiler Library (codonc)

The compiler library contains all compiler infrastructure: parsing, type checking, IR generation, optimization, and code generation.

**Compiler Library Structure** [CMakeLists.txt:174-440]():

| Component | File Count | Description |
|-----------|------------|-------------|
| Headers | 103 files | Public API in `CODON_HPPFILES` variable |
| Source Files | 100 files | Implementation in `CODON_CPPFILES` variable |
| Generated | 2 files | `codon_rules.cpp`, `omp_rules.cpp` |
| Embedded Resources | ~200 files | Standard library `.codon` files via CMakeRC |

The standard library files are embedded as resources using the CMakeRC system [CMakeLists.txt:429-438]():
```cmake
cmrc_add_resource_library(
  codon-stdlib
  NAMESPACE codon
  ${CODON_STDLIB_RESOURCES}
)
```

This allows the compiler to access standard library files without requiring them to be installed separately.

Sources: [CMakeLists.txt:177-440]()

### Main Executable (codon)

The `codon` executable is the command-line interface to the compiler [CMakeLists.txt:482-484]():
- Source: `codon/app/main.cpp`
- Links: `fmt`, `codonc`, `codon_jupyter`, `Threads::Threads`

### Custom Targets

**headers** [CMakeLists.txt:443-453](): Collects all `.h` files into `include/codon/` directory for plugin development

**libs** [CMakeLists.txt:456-480](): Collects all shared libraries into `lib/codon/` directory for plugin compilation

These targets enable external plugins to compile against the Codon compiler.

---

## Testing Infrastructure

The build system integrates Google Test for comprehensive testing of compiler functionality.

### Test Runner Configuration

The `codon_test` executable is built with Google Test framework [CMakeLists.txt:486-517]():

**Test Components**

```mermaid
graph TB
    subgraph "Test Framework"
        FetchGTest["FetchContent<br/>Download googletest<br/>03597a01ee50ed33"]
        GTestMain["gtest_main<br/>Library"]
    end
    
    subgraph "Test Source Files"
        main_cpp["test/main.cpp<br/>Main test runner"]
        
        subgraph "CIR Tests"
            dominator["test/cir/analyze/dominator.cpp"]
            reaching["test/cir/analyze/reaching.cpp"]
            base["test/cir/base.cpp"]
            constant["test/cir/constant.cpp"]
            flow["test/cir/flow.cpp"]
            func["test/cir/func.cpp"]
            instr["test/cir/instr.cpp"]
            module["test/cir/module.cpp"]
            manager["test/cir/transform/manager.cpp"]
            types["test/cir/types/types.cpp"]
            matching["test/cir/util/matching.cpp"]
            value["test/cir/value.cpp"]
            var["test/cir/var.cpp"]
        end
        
        types_test["test/types.cpp"]
    end
    
    subgraph "Custom Test Passes"
        TestOutliner["TestOutliner<br/>IR pass for outlining tests"]
        TestInliner["TestInliner<br/>IR pass for inlining tests"]
        EscapeValidator["EscapeValidator<br/>Capture analysis validation"]
    end
    
    FetchGTest --> GTestMain
    
    main_cpp --> codon_test
    dominator --> codon_test
    reaching --> codon_test
    base --> codon_test
    constant --> codon_test
    flow --> codon_test
    func --> codon_test
    instr --> codon_test
    module --> codon_test
    manager --> codon_test
    types --> codon_test
    matching --> codon_test
    value --> codon_test
    var --> codon_test
    types_test --> codon_test
    
    GTestMain --> codon_test
    
    codon_test --> TestOutliner
    codon_test --> TestInliner
    codon_test --> EscapeValidator
    
    codon_test["codon_test<br/>Test Executable"]
```

Sources: [CMakeLists.txt:486-517](), [test/main.cpp:1-602]()

### Test Suites

The test infrastructure defines multiple test suites using Google Test's parameterized testing [test/main.cpp:415-595]():

| Test Suite | Description | File Count | Test Mode |
|------------|-------------|------------|-----------|
| **TypeTests** | Type system and type checking tests | 16 files | Compile + Run |
| **CoreTests** | Core language features | 16 files | Compile + Run (Debug & Release) |
| **NumericsTests** | Python-compatible numerics | 1 file | Compile + Run (Python numerics mode) |
| **StdlibTests** | Standard library functionality | 13 files | Compile + Run (Debug & Release) |
| **OptTests** | IR optimization passes | 11 files | Compile + Run (Debug & Release) |
| **GpuTests** | GPU kernel compilation | 1 file | Compile only (no execution) |
| **NumPyTests** | NumPy compatibility | 22 files | Compile + Run (Debug & Release) |

**Type Test Discovery** [test/main.cpp:380-413]():
The type tests use a special format with `#%%` markers to define multiple test cases within a single file:
```
#%% test_name, options
test code here
#%% another_test
more code
```

Each section becomes a separate parameterized test case.

### Custom Test Utilities

The test runner includes custom IR passes for testing specific compiler features [test/main.cpp:34-182]():

1. **TestOutliner** [test/main.cpp:34-78](): Tests the outlining transformation by detecting `__outline_begin__` and `__outline_end__` markers
2. **TestInliner** [test/main.cpp:80-102](): Tests inlining by detecting functions with `inline_me` in their name
3. **EscapeValidator** [test/main.cpp:140-182](): Validates capture analysis results using `expect_capture` function calls

Sources: [test/main.cpp:1-602]()

---

## CI/CD Pipeline

The continuous integration and deployment pipeline is implemented using GitHub Actions and builds the compiler for multiple platforms.

**CI/CD Workflow Overview**

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PushDevelop["Push to develop"]
        PullRequest["Pull Request to develop"]
        TagRelease["Tag push (v*)"]
    end
    
    subgraph "Jobs"
        CreateRelease["create_release<br/>Job<br/>(tags only)"]
        Build["build<br/>Job<br/>(matrix strategy)"]
        BuildDocs["build_documentation<br/>Job"]
    end
    
    PushMaster --> Build
    PushDevelop --> Build
    PullRequest --> Build
    TagRelease --> CreateRelease
    TagRelease --> Build
    
    CreateRelease --> ReleaseOutput["GitHub Release<br/>with upload_url"]
    
    subgraph "Build Matrix Platforms"
        Linux_x64["ubuntu-latest<br/>linux-x86_64"]
        Linux_arm["ubuntu-24.04-arm<br/>linux-aarch64"]
        Manylinux_x64["ubuntu-latest<br/>manylinux2014-x86_64"]
        Manylinux_arm["ubuntu-24.04-arm<br/>manylinux2014-aarch64"]
        Mac_x64["macos-15-intel<br/>darwin-x86_64"]
        Mac_arm["macos-14<br/>darwin-arm64"]
    end
    
    Build --> Linux_x64
    Build --> Linux_arm
    Build --> Manylinux_x64
    Build --> Manylinux_arm
    Build --> Mac_x64
    Build --> Mac_arm
    
    Linux_x64 --> Tarball_x64["codon-linux-x86_64.tar.gz"]
    Linux_arm --> Tarball_arm["codon-linux-aarch64.tar.gz"]
    Manylinux_x64 --> Tarball_many_x64["codon-manylinux2014-x86_64.tar.gz"]
    Manylinux_arm --> Tarball_many_arm["codon-manylinux2014-aarch64.tar.gz"]
    Mac_x64 --> Tarball_mac_x64["codon-darwin-x86_64.tar.gz"]
    Mac_arm --> Tarball_mac_arm["codon-darwin-arm64.tar.gz"]
    
    Tarball_x64 --> Artifacts["Upload Artifacts"]
    Tarball_arm --> Artifacts
    Tarball_many_x64 --> Artifacts
    Tarball_many_arm --> Artifacts
    Tarball_mac_x64 --> Artifacts
    Tarball_mac_arm --> Artifacts
    
    ReleaseOutput --> UploadAssets["Upload Release Assets"]
    Artifacts --> UploadAssets
    
    Manylinux_x64 --> PyPI["Publish to PyPI<br/>(linux-x86_64 only)"]
    
    Artifacts --> BuildDocs
    BuildDocs --> MkDocsAPI["Generate API docs<br/>codon doc command"]
    MkDocsAPI --> MkDocsBuild["mkdocs build --strict"]
    MkDocsBuild --> DeployPages["Deploy to GitHub Pages<br/>docs.exaloop.io"]
```

Sources: [.github/workflows/ci.yml:1-145]()

### Build Matrix

The CI builds Codon for six platform/architecture combinations [.github/workflows/ci.yml:29-43]():

| OS | Architecture | Runner | Purpose |
|----|--------------|--------|---------|
| ubuntu-latest | linux-x86_64 | ubuntu-latest | Standard Linux x86_64 build |
| ubuntu-latest | manylinux2014-x86_64 | ubuntu-latest | PyPI-compatible wheel (x86_64) |
| ubuntu-24.04-arm | linux-aarch64 | ubuntu-24.04-arm | Standard Linux ARM64 build |
| ubuntu-24.04-arm | manylinux2014-aarch64 | ubuntu-24.04-arm | PyPI-compatible wheel (ARM64) |
| macos-15-intel | darwin-x86_64 | macos-15-intel | macOS Intel build |
| macos-14 | darwin-arm64 | macos-14 | macOS Apple Silicon build |

### Build Process

**Linux Build** [.github/workflows/ci.yml:58-62]():
1. Uses Docker with custom Dockerfiles: `.github/build-linux/Dockerfile.{arch}`
2. Mounts current directory into container
3. Runs build script inside Docker

**macOS Build** [.github/workflows/ci.yml:64-71]():
1. Installs LLVM from GitHub release: `exaloop/llvm-project:codon-20.1.7`
2. Installs GCC via Homebrew
3. Runs build script: `.github/build-linux/entrypoint.sh`

### Release Process

When a version tag (starting with `v`) is pushed:

1. **Create Release** [.github/workflows/ci.yml:15-26](): Uses `ncipollo/release-action@v1` to create a GitHub release
2. **Build All Platforms** [.github/workflows/ci.yml:28-88](): Builds tarballs for all six platforms
3. **Upload Release Assets** [.github/workflows/ci.yml:79-88](): Attaches tarballs to the GitHub release
4. **Publish to PyPI** [.github/workflows/ci.yml:90-92](): Publishes the `linux-x86_64` package to PyPI (requires PyPI trusted publishing setup)

### Documentation Build

The documentation build process [.github/workflows/ci.yml:94-144]():

1. **Download Artifact**: Gets the `linux-x86_64` build artifact
2. **Extract Codon**: Unpacks the tarball
3. **Generate API Docs** [.github/workflows/ci.yml:127-132]():
   ```bash
   codon doc codon-deploy-linux-x86_64/lib/codon/stdlib > docs.json
   python scripts/docgen.py docs.json docs/libraries/api $(pwd)/codon-deploy-linux-x86_64/lib/codon/stdlib
   ```
4. **Build MkDocs Site** [.github/workflows/ci.yml:134-135](): Runs `mkdocs build --strict`
5. **Deploy** [.github/workflows/ci.yml:137-144](): Publishes to `docs.exaloop.io` using GitHub Pages (only on `master` branch)

Sources: [.github/workflows/ci.yml:1-145]()

---

## Installation Layout

The build produces a relocatable installation with the following structure:

**Installation Directory Structure**

```mermaid
graph TB
    InstallRoot["Installation Root<br/>(CMAKE_INSTALL_PREFIX)"]
    
    BinDir["bin/"]
    LibDir["lib/codon/"]
    IncludeDir["include/"]
    PythonDir["python/"]
    
    InstallRoot --> BinDir
    InstallRoot --> LibDir
    InstallRoot --> IncludeDir
    InstallRoot --> PythonDir
    
    BinDir --> CodonExe["codon<br/>Main executable"]
    
    LibDir --> CodonRT["libcodonrt.so"]
    LibDir --> CodonC["libcodonc.so"]
    LibDir --> CodonJupyter["libcodon_jupyter.so"]
    LibDir --> LibOMP["libomp.so"]
    LibDir --> LibGfortran["libgfortran.so.5"]
    LibDir --> LibQuadmath["libquadmath.so.0<br/>(optional)"]
    LibDir --> LibGCC["libgcc_s.so.1"]
    LibDir --> StdlibDir["stdlib/<br/>Standard library .codon files"]
    LibDir --> PluginsDir["plugins/<br/>Plugin directory"]
    
    IncludeDir --> CodonHeaders["codon/<br/>Compiler headers"]
    IncludeDir --> LLVMHeaders["llvm/<br/>LLVM headers"]
    IncludeDir --> LLVMCHeaders["llvm-c/<br/>LLVM C API headers"]
    
    PythonDir --> JITModule["JIT Python module<br/>for embedding"]
```

### Installation Targets

The installation is configured with `install()` commands [CMakeLists.txt:519-536]():

| Component | Source | Destination |
|-----------|--------|-------------|
| Libraries | `codonrt`, `codonc`, `codon_jupyter` | `lib/codon/` |
| OpenMP | `libomp.so` | `lib/codon/` |
| System libs | `libgfortran`, `libquadmath`, `libgcc_s` | `lib/codon/` |
| Executable | `codon` | `bin/` |
| Headers | `include/codon/` | `include/codon/` |
| LLVM headers | LLVM installation | `include/llvm/`, `include/llvm-c/` |
| Standard library | `stdlib/` directory | `lib/codon/stdlib/` |
| JIT Python module | `jit/` directory | `python/` |
| Plugin directory | (empty) | `lib/codon/plugins/` |

### RPATH Fixup (macOS)

On macOS, after installation, a script adjusts library paths to use `@loader_path` [CMakeLists.txt:538-551]():
```cmake
install(CODE [[
  if(APPLE)
    execute_process(
      COMMAND /bin/bash "${CMAKE_SOURCE_DIR}/scripts/fix_loader_paths.sh" "${_root}"
    )
  endif()
]])
```

This ensures all libraries can find their dependencies relative to their installation location, making the installation portable.

Sources: [CMakeLists.txt:519-551]()

---

## Development Workflow

### Building from Source

Basic build commands:
```bash
# Configure
cmake -B build -DCMAKE_BUILD_TYPE=Release \
  -DCODON_SYSTEM_LIBRARIES=/path/to/system/libs

# Build
cmake --build build -j$(nproc)

# Install
cmake --install build --prefix /opt/codon
```

### Debug Build

For development with debug symbols [CMakeLists.txt:26-29]():
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build -j$(nproc)
```

Debug builds include:
- `-g` flag for debug symbols
- `-fno-limit-debug-info` (Clang only) for complete debug information
- Optimized parser generation (`-O2` for `codon_rules.cpp`) even in debug mode [CMakeLists.txt:395-398]()

### AddressSanitizer Support

The build supports ASan for memory error detection [CMakeLists.txt:160-167](), [CMakeLists.txt:387-393]():
```bash
cmake -B build -DASAN=ON
cmake --build build -j$(nproc)
```

ASan is enabled for both `codonrt` and `codonc` when the `ASAN` option is set.

### Running Tests

```bash
# Build tests
cmake --build build --target codon_test

# Run all tests
cd build && ./codon_test

# Run specific test suite
./codon_test --gtest_filter='CoreTests/*'
```

Sources: [CMakeLists.txt:1-552](), [test/main.cpp:597-601]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/deps.cmake](cmake/deps.cmake)
- [codon/util/serialize.h](codon/util/serialize.h)
- [codon/util/tser.h](codon/util/tser.h)
- [test/main.cpp](test/main.cpp)

</details>



This document details the CMake build configuration for the Codon compiler, including external dependencies, build targets, and installation layout. For information about the CI/CD pipeline and release process, see [CI/CD and Release Process](#2.2).

## Overview

The Codon project uses CMake 3.14+ as its build system with CPM (CMake Package Manager) to manage external dependencies. The build produces five primary artifacts: the `codon` command-line executable, the `libcodonc` compiler library, the `libcodonrt` runtime library, the `libcodon_jupyter` Jupyter kernel library, and the `codon_test` test runner. The configuration supports multiple platforms (Linux x86_64/aarch64, macOS x86_64/arm64) and requires C++20.

Sources: [CMakeLists.txt:1-552](), [cmake/deps.cmake:1-182]()

## Project Configuration

### Basic Settings

The project is defined as Codon version 0.19.4 at [CMakeLists.txt:2-6]():

```cmake
project(
  Codon
  VERSION "0.19.4"
  HOMEPAGE_URL "https://github.com/exaloop/codon"
  DESCRIPTION "high-performance, extensible Python compiler")
```

The build requires C++20 and configures compiler flags at [CMakeLists.txt:17-30]():
- Standard flags: `-pedantic -fvisibility-inlines-hidden` (Clang)
- Debug flags: `-g`, with `-fno-limit-debug-info` for Clang
- Release flags: `-O3`

Version configuration is generated into headers via template files:
- `codon/config/config.h` from [cmake/config.h.in]()
- `jit/codon/version.py` from [cmake/config.py.in]()

### Platform Detection

Platform-specific configuration at [CMakeLists.txt:33-52]():
- `APPLE_ARM` flag set for Apple Silicon (arm64)
- RPATH configuration:
  - macOS: `@loader_path` and `@loader_path/../lib/codon`
  - Linux: `$ORIGIN` and `$ORIGIN/../lib/codon`
- `CMAKE_BUILD_WITH_INSTALL_RPATH` enabled for relocatable binaries

Sources: [CMakeLists.txt:1-52]()

## External Dependencies

### Dependency Management

Dependencies are managed via CPM (CMake Package Manager) at [cmake/deps.cmake:1-7](). CPM is automatically downloaded if not present and cached in the build directory.

```mermaid
graph TB
    subgraph "Core Dependencies"
        LLVM["LLVM 18.1.7<br/>System Package"]
        Threads["Threads<br/>System Package"]
    end
    
    subgraph "CPM-Managed Dependencies"
        peglib["peglib<br/>PEG Parser<br/>exaloop/cpp-peglib"]
        fmt["fmt 11.1.0<br/>String Formatting<br/>fmtlib/fmt"]
        toml["tomlplusplus 3.2.0<br/>TOML Parser<br/>marzer/tomlplusplus"]
        semver["semver 0.3.0<br/>Version Parser<br/>Neargye/semver"]
        zlibng["zlib-ng 2.0.5<br/>Compression<br/>zlib-ng/zlib-ng"]
        xz["xz 5.2.5<br/>LZMA Compression<br/>xz-mirror/xz"]
        bz2["bzip2 1.0.8<br/>Compression<br/>sourceware.org"]
        bdwgc["bdwgc 8.0.5<br/>Boehm GC<br/>exaloop/bdwgc"]
        backtrace["libbacktrace<br/>Stack Traces<br/>ianlancetaylor/libbacktrace"]
        re2["re2 2022-06-01<br/>Regex Engine<br/>google/re2"]
        fast_float["fast_float 6.1.1<br/>Float Parsing<br/>fastfloat/fast_float"]
        openblas["OpenBLAS 0.3.29<br/>Linear Algebra<br/>OpenMathLib/OpenBLAS"]
        highway["highway 1.2.0<br/>SIMD Library<br/>google/highway"]
    end
    
    subgraph "System Libraries"
        libgfortran["libgfortran.5"]
        libquadmath["libquadmath.0"]
        libgcc["libgcc_s"]
    end
    
    LLVM --> codonc
    peglib --> codonc
    fmt --> codonc
    fmt --> codonrt
    toml --> codonc
    semver --> codonc
    fast_float --> codonc
    fast_float --> codonrt
    zlibng --> codonrt
    xz --> codonrt
    bz2 --> codonrt
    bdwgc --> codonrt
    backtrace --> codonrt
    re2 --> codonrt
    openblas --> codonrt
    highway --> codonrt
    Threads --> codonc
    libgfortran --> codonrt
    libquadmath --> codonrt
    libgcc --> codonrt
```

**External Dependency Graph**

Sources: [cmake/deps.cmake:1-182](), [CMakeLists.txt:39-44]()

### Key Dependencies

| Dependency | Version | Purpose | Configuration |
|------------|---------|---------|---------------|
| **LLVM** | 18.1.7 | Code generation infrastructure | System package, required |
| **Boehm GC** | 8.0.5 | Conservative garbage collector | `enable_threads`, `enable_large_config`, `enable_thread_local_alloc` |
| **re2** | 2022-06-01 | Regular expression engine | Position-independent code |
| **fmt** | 11.1.0 | String formatting library | Position-independent code |
| **peglib** | exaloop/cpp-peglib | PEG parser generator | Custom fork with Codon modifications |
| **zlib-ng** | 2.0.5 | Compression (zlib-compatible) | `ZLIB_COMPAT ON` |
| **OpenBLAS** | 0.3.29 | Linear algebra (Linux only) | `DYNAMIC_ARCH ON`, `NUM_THREADS 64` |
| **highway** | 1.2.0 | Portable SIMD library | Contrib enabled |

Additional dependencies:
- **tomlplusplus**: Plugin configuration parsing at [cmake/deps.cmake:22-25]()
- **semver**: Version comparison at [cmake/deps.cmake:27-30]()
- **fast_float**: Fast float parsing at [cmake/deps.cmake:152-156]()
- **libbacktrace**: Stack trace generation at [cmake/deps.cmake:94-140]()
- **xz/liblzma**: LZMA compression at [cmake/deps.cmake:46-57]()
- **bzip2**: BZ2 compression at [cmake/deps.cmake:59-76]()

### System Libraries

System libraries (libgfortran, libquadmath, libgcc) are required and handled via the `CODON_SYSTEM_LIBRARIES` environment variable at [CMakeLists.txt:106-131](). The build script [scripts/get_system_libs.sh]() copies these libraries to the build directory.

Sources: [cmake/deps.cmake:1-182](), [CMakeLists.txt:106-131]()

## Build Targets

### Build Target Overview

```mermaid
graph TB
    subgraph "Build Stages"
        peg2cpp["peg2cpp<br/>Grammar Compiler"]
        grammar_peg["codon/parser/peg/grammar.peg"]
        openmp_peg["codon/parser/peg/openmp.peg"]
        
        codon_rules["codon_rules.cpp<br/>Generated PEG Rules"]
        omp_rules["omp_rules.cpp<br/>Generated OpenMP Rules"]
        
        grammar_peg --> peg2cpp
        openmp_peg --> peg2cpp
        peg2cpp --> codon_rules
        peg2cpp --> omp_rules
    end
    
    subgraph "Library Targets"
        codonfloat["codonfloat<br/>STATIC<br/>Float16 Support"]
        codonrt["codonrt<br/>SHARED<br/>Runtime Library"]
        codonc["codonc<br/>SHARED<br/>Compiler Library"]
        codon_stdlib["codon-stdlib<br/>Embedded Resources"]
        codon_jupyter["codon_jupyter<br/>SHARED<br/>Jupyter Kernel"]
    end
    
    subgraph "Executable Targets"
        codon_exe["codon<br/>Command-line Tool"]
        codon_test["codon_test<br/>Test Runner"]
    end
    
    subgraph "Utility Targets"
        headers["headers<br/>Collect Headers"]
        libs["libs<br/>Collect Libraries"]
    end
    
    codonfloat --> codonrt
    codon_rules --> codonc
    omp_rules --> codonc
    codon_stdlib --> codonc
    codonrt --> codonc
    codonc --> codon_exe
    codon_jupyter --> codon_exe
    codonc --> codon_test
    codonrt --> codon_test
    
    codonrt --> headers
    codonc --> headers
    codonrt --> libs
    codonc --> libs
```

**Build Target Dependency Graph**

Sources: [CMakeLists.txt:54-515]()

### Grammar Compilation Tool

**peg2cpp** is a custom tool that converts PEG grammar files to C++ code at [CMakeLists.txt:54-66]():

```cmake
add_executable(peg2cpp codon/util/peg2cpp.cpp)
target_link_libraries(peg2cpp PRIVATE Threads::Threads fmt)

add_custom_command(
  OUTPUT codon_rules.cpp
  COMMAND peg2cpp ${CMAKE_SOURCE_DIR}/codon/parser/peg/grammar.peg
          codon_rules.cpp codon
  DEPENDS peg2cpp codon/parser/peg/grammar.peg)
```

It generates two files:
- `codon_rules.cpp` from `grammar.peg` (main language grammar)
- `omp_rules.cpp` from `openmp.peg` (OpenMP extension grammar)

Sources: [CMakeLists.txt:54-66]()

### Runtime Library (codonrt)

**libcodonrt.so** provides runtime services at [CMakeLists.txt:98-172]():

| Component | Files | Purpose |
|-----------|-------|---------|
| **Core Runtime** | `codon/runtime/lib.cpp` | Initialization, allocation, I/O |
| **Regular Expressions** | `codon/runtime/re.cpp` | Regex support via re2 |
| **Exception Handling** | `codon/runtime/exc.cpp` | C++ unwinding-based exceptions |
| **NumPy Support** | `codon/runtime/numpy/*.cpp` | Array operations, sorting, math |
| **Float16 Support** | `codonfloat` static library | 16-bit float conversions |

Dependencies are linked using whole-archive on Linux and force_load on macOS at [CMakeLists.txt:139-159]() to ensure all symbols are available for JIT compilation.

On macOS, the Accelerate framework is used for BLAS at [CMakeLists.txt:150](). On Linux, OpenBLAS is statically linked at [CMakeLists.txt:152-158]().

Sources: [CMakeLists.txt:73-172]()

### Compiler Library (codonc)

**libcodonc.so** contains the complete compiler infrastructure at [CMakeLists.txt:174-440]():

```mermaid
graph LR
    subgraph "Compiler Components"
        compiler["compiler/<br/>Compiler, JIT, Engine"]
        dsl["dsl/<br/>Plugin System"]
        parser["parser/<br/>Parser, AST, Cache"]
        visitors["parser/visitors/<br/>Scoping, Typecheck, Translate"]
        cir["cir/<br/>IR, Transforms, Analysis"]
        llvm_vis["cir/llvm/<br/>LLVM Code Generation"]
    end
    
    compiler --> codonc_lib["libcodonc.so"]
    dsl --> codonc_lib
    parser --> codonc_lib
    visitors --> codonc_lib
    cir --> codonc_lib
    llvm_vis --> codonc_lib
```

**Compiler Library Components**

The library includes 280+ header files and 100+ source files organized into:
- **Compiler Core**: `codon/compiler/` - Compiler class, JIT engine, memory manager
- **DSL System**: `codon/dsl/` - Plugin infrastructure
- **Parser**: `codon/parser/` - AST nodes, type system, caching
- **Visitors**: `codon/parser/visitors/` - Scoping, type checking, IR translation
- **CIR**: `codon/cir/` - Intermediate representation, transforms, analysis
- **LLVM Backend**: `codon/cir/llvm/` - LLVM IR generation, optimization

LLVM components linked at [CMakeLists.txt:399-427]():
- All target code generators, assemblers, parsers
- IPO, InstCombine, ScalarOpts, Vectorize
- OrcJIT for JIT compilation
- MCJIT for legacy JIT support

Standard library is embedded as a CMakeRC resource library at [CMakeLists.txt:429-440]():

```cmake
file(GLOB_RECURSE CODON_STDLIB_RESOURCES
  CONFIGURE_DEPENDS
  "${CMAKE_CURRENT_SOURCE_DIR}/stdlib/*.codon")
cmrc_add_resource_library(
  codon-stdlib
  NAMESPACE codon
  ${CODON_STDLIB_RESOURCES})
```

Sources: [CMakeLists.txt:174-440]()

### Executable Targets

**codon** executable at [CMakeLists.txt:482-484]():
```cmake
add_executable(codon codon/app/main.cpp)
target_link_libraries(codon PUBLIC fmt codonc codon_jupyter Threads::Threads)
```

**codon_test** test runner at [CMakeLists.txt:486-517]() uses Google Test framework:
- Fetches Google Test 1.14.0 at configure time
- Links against `codonc`, `codonrt`, and `gtest_main`
- Defines `TEST_DIR` pointing to test directory

**codon_jupyter** Jupyter kernel library at [CMakeLists.txt:68-70]():
```cmake
add_library(codon_jupyter SHARED ${CODON_JUPYTER_FILES})
```

Sources: [CMakeLists.txt:68-70](), [CMakeLists.txt:482-517]()

### Utility Targets

**headers** target at [CMakeLists.txt:442-453]() collects all header files:
```cmake
add_custom_target(
  headers ALL
  COMMAND ${CMAKE_COMMAND} -E make_directory "${CMAKE_BINARY_DIR}/include/codon"
  COMMAND ${CMAKE_COMMAND} -E copy_directory "${CMAKE_SOURCE_DIR}/codon"
          "${CMAKE_BINARY_DIR}/include/codon"
  COMMAND find "${CMAKE_BINARY_DIR}/include" -type f ! -name "*.h" -exec rm {} \;)
```

**libs** target at [CMakeLists.txt:455-480]() collects runtime libraries for plugin compilation:
- Copies `libcodonc.so`, `libcodonrt.so`, `libomp.so`
- Copies system libraries (libgfortran, libquadmath, libgcc)

Sources: [CMakeLists.txt:442-480]()

## Build Optimization

### Compiler Flags

Optimization settings by build type:
- **Debug** (`CMAKE_BUILD_TYPE=Debug`): `-g`, with unlimited debug info on Clang
- **Release** (`CMAKE_BUILD_TYPE=Release`): `-O3`

Special handling at [CMakeLists.txt:395-398]():
```cmake
if(CMAKE_BUILD_TYPE MATCHES Debug)
  set_source_files_properties(codon_rules.cpp codon/parser/peg/peg.cpp
                              PROPERTIES COMPILE_FLAGS "-O2")
endif()
```

Generated PEG parser code is always built with `-O2` even in debug mode to reduce compilation time.

### AddressSanitizer Support

Optional ASan instrumentation controlled by `ASAN` flag at [CMakeLists.txt:160-167](), [CMakeLists.txt:387-394]():
```cmake
if(ASAN)
  target_compile_options(
    codonrt PRIVATE "-fno-omit-frame-pointer" "-fsanitize=address"
                    "-fsanitize-recover=address")
```

Sources: [CMakeLists.txt:160-167](), [CMakeLists.txt:387-398]()

## Installation Layout

### Installation Structure

```mermaid
graph TB
    prefix["CMAKE_INSTALL_PREFIX"]
    
    bin["bin/"]
    lib["lib/codon/"]
    include["include/"]
    python["python/"]
    
    prefix --> bin
    prefix --> lib
    prefix --> include
    prefix --> python
    
    bin --> codon_bin["codon<br/>Main executable"]
    
    lib --> codonrt_lib["libcodonrt.so<br/>Runtime library"]
    lib --> codonc_lib["libcodonc.so<br/>Compiler library"]
    lib --> jupyter_lib["libcodon_jupyter.so<br/>Jupyter kernel"]
    lib --> omp_lib["libomp.so<br/>OpenMP runtime"]
    lib --> system_libs["libgfortran.5<br/>libquadmath.0<br/>libgcc_s"]
    lib --> stdlib_dir["stdlib/<br/>Standard library"]
    lib --> plugins_dir["plugins/<br/>Plugin directory"]
    
    include --> codon_headers["codon/<br/>Compiler headers"]
    include --> llvm_headers["llvm/<br/>LLVM headers"]
    include --> llvmc_headers["llvm-c/<br/>LLVM C headers"]
    
    python --> jit_module["codon/<br/>JIT Python module"]
```

**Installation Directory Structure**

Sources: [CMakeLists.txt:519-536]()

### Installation Rules

Installation targets at [CMakeLists.txt:519-536]():

| Target | Destination | Notes |
|--------|-------------|-------|
| `codon` | `bin/` | Main executable |
| `libcodonrt.so` | `lib/codon/` | Runtime library |
| `libcodonc.so` | `lib/codon/` | Compiler library |
| `libcodon_jupyter.so` | `lib/codon/` | Jupyter kernel |
| `libomp.so` | `lib/codon/` | OpenMP runtime |
| System libraries | `lib/codon/` | libgfortran, libquadmath, libgcc |
| Headers | `include/codon/` | Compiler headers |
| LLVM headers | `include/llvm/`, `include/llvm-c/` | For plugin development |
| Standard library | `lib/codon/stdlib/` | All `.codon` files |
| JIT module | `python/` | Python integration |
| Plugin directory | `lib/codon/plugins/` | Empty directory for plugins |

### Post-Install Processing

On macOS, loader paths are fixed post-install at [CMakeLists.txt:538-551]():

```cmake
install(CODE [[
  if(APPLE)
    set(_root "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}")
    execute_process(
      COMMAND /bin/bash "${CMAKE_SOURCE_DIR}/scripts/fix_loader_paths.sh" "${_root}"
      RESULT_VARIABLE rc)
  endif()
]])
```

The script [scripts/fix_loader_paths.sh]() adjusts `@rpath` references in dylibs to use `@loader_path` for relocatable installation.

Sources: [CMakeLists.txt:519-551]()

## Configuration Files

### Version Configuration

Template files generate version information:

**codon/config/config.h** at [CMakeLists.txt:8-9]():
```cmake
configure_file("${PROJECT_SOURCE_DIR}/cmake/config.h.in"
               "${PROJECT_SOURCE_DIR}/codon/config/config.h")
```

Defines C++ macros:
- `CODON_VERSION` - Project version (0.19.4)
- `CODON_BUILD` - Build timestamp
- `CODON_PYTHON_VERSION` - JIT module version

**jit/codon/version.py** at [CMakeLists.txt:10-11]():
```cmake
configure_file("${PROJECT_SOURCE_DIR}/cmake/config.py.in"
               "${PROJECT_SOURCE_DIR}/jit/codon/version.py")
```

Defines Python variables for JIT module version.

### CMakeRC Integration

The build uses CMakeRC at [CMakeLists.txt:45]() to embed the standard library as compiled-in resources, eliminating the need to locate stdlib files at runtime during compilation. This is essential for the JIT system.

Sources: [CMakeLists.txt:8-11](), [CMakeLists.txt:429-440](), [cmake/CMakeRC.cmake]()

---

# Page: CI/CD and Release Process

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document provides an overview of the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Codon project. It describes the automated build, test, and release processes that ensure code quality and streamline the deployment of Codon across different platforms.

For information about the overall build system configuration, see [CMake Configuration](#2.1).

## Pipeline Overview

The Codon CI/CD pipeline is implemented using GitHub Actions and is defined in the `.github/workflows/ci.yml` file. The pipeline is triggered on:

- Push events to `master` and `develop` branches
- Push events with tags (for releases)
- Pull requests targeting the `develop` branch

```mermaid
flowchart TB
    subgraph "Triggers"
        push_master["Push to master"]
        push_develop["Push to develop"]
        push_tags["Push tags"]
        pull_requests["Pull requests to develop"]
    end

    subgraph "CI/CD Pipeline"
        create_release["Create GitHub Release"]
        manylinux["Manylinux Build Job"]
        main["Main Build Job"]
    end

    subgraph "Outputs"
        release["GitHub Release"]
        artifacts["Build Artifacts"]
        pypi["PyPI Package"]
    end

    push_master --> main
    push_develop --> main
    push_tags --> create_release
    push_tags --> manylinux
    push_tags --> main
    pull_requests --> main
    
    create_release --> release
    manylinux --> artifacts
    manylinux --> release
    main --> artifacts
    main --> release
    main --> pypi
```

Sources: [.github/workflows/ci.yml:3-12]()

## Job Structure

The CI/CD pipeline consists of three main jobs:

1. **create_release**: Creates a GitHub release when a tag with format "v*" is pushed
2. **manylinux**: Builds Codon for Linux platforms using manylinux containers
3. **main**: Builds and tests Codon on multiple platforms (Ubuntu, macOS)

These jobs have dependencies between them, with both the `manylinux` and `main` jobs depending on the `create_release` job when building a tagged release.

```mermaid
flowchart TD
    create_release["create_release Job"]
    manylinux["manylinux Job"]
    main["main Job"]
    
    create_release -- "upload_url" --> manylinux
    create_release -- "upload_url" --> main
    
    subgraph "manylinux Tasks"
        ml_checkout["Checkout Code"]
        ml_cache["Cache Dependencies"]
        ml_build["Build (x86_64/aarch64)"]
        ml_upload_release["Upload Release Asset"]
        ml_upload_artifact["Upload Artifacts"]
    end
    
    subgraph "main Tasks"
        m_checkout["Checkout Code"]
        m_setup_python["Setup Python"]
        m_setup_os["OS-specific Setup"]
        m_cache["Cache Dependencies"]
        m_build_deps["Build Dependencies"]
        m_build["Build Codon"]
        m_build_cython["Build Cython"]
        m_test["Run Tests"]
        m_prepare["Prepare Artifacts"]
        m_upload_release["Upload Release Asset"]
        m_upload_artifact["Upload Artifacts"]
        m_publish["Publish to PyPI"]
    end
    
    manylinux --> ml_checkout
    ml_checkout --> ml_cache
    ml_cache --> ml_build
    ml_build --> ml_upload_release
    ml_build --> ml_upload_artifact
    
    main --> m_checkout
    m_checkout --> m_setup_python
    m_setup_python --> m_setup_os
    m_setup_os --> m_cache
    m_cache --> m_build_deps
    m_build_deps --> m_build
    m_build --> m_build_cython
    m_build_cython --> m_test
    m_test --> m_prepare
    m_prepare --> m_upload_release
    m_prepare --> m_upload_artifact
    m_prepare --> m_publish
```

Sources: [.github/workflows/ci.yml:14-36](), [.github/workflows/ci.yml:74-229]()

## The create_release Job

The `create_release` job is responsible for creating a GitHub release when a tag is pushed. It runs on Ubuntu and uses the `ncipollo/release-action` action to create the release.

Key characteristics:
- Only runs when a tag matching pattern "tags/v" is pushed
- Requires write permissions to the repository contents
- Outputs the upload URL for use by other jobs

Sources: [.github/workflows/ci.yml:15-26]()

## The manylinux Job

The `manylinux` job builds Codon for Linux platforms using manylinux containers to ensure compatibility with a wide range of Linux distributions.

Key characteristics:
- Uses a matrix strategy to build for different architectures (currently only x86_64 is active)
- Depends on the `create_release` job
- Caches LLVM dependencies to speed up builds
- Uses custom actions for building (`.github/actions/build-manylinux-x86_64`)
- Uploads built artifacts and release assets

```mermaid
flowchart LR
    subgraph "manylinux Job Environment"
        x86_64["x86_64 Architecture"]
        aarch64["aarch64 Architecture (disabled)"]
    end
    
    subgraph "manylinux Build Process"
        checkout["actions/checkout@v4"]
        cache["Cache Dependencies"]
        build_x86["build-manylinux-x86_64 Action"]
        build_aarch["build-manylinux-aarch64 Action"]
        upload_release["Upload Release Asset"]
        upload_artifact["Upload Artifacts"]
    end
    
    x86_64 --> checkout
    aarch64 -.-> checkout
    
    checkout --> cache
    cache --> build_x86
    cache -.-> build_aarch
    
    build_x86 --> upload_release
    build_x86 --> upload_artifact
    build_aarch -.-> upload_release
    build_aarch -.-> upload_artifact
```

Sources: [.github/workflows/ci.yml:28-73]()

## The main Job

The `main` job is the most comprehensive job in the pipeline, responsible for building, testing, and packaging Codon on multiple platforms.

Key characteristics:
- Uses a matrix strategy to build on multiple platforms (Ubuntu, macOS)
- Sets up specific environments for each platform
- Builds and tests Codon
- Prepares and uploads artifacts
- Publishes to PyPI when a tag is pushed

### Platform-specific Setup

The job has different setup steps depending on the platform:

- **Linux (x86_64)**:
  - Installs necessary dependencies (gfortran, LLVM 17)
  - Sets environment variables for the build

- **Linux (arm64)**:
  - Similar to x86_64 but with ARM-specific paths

- **macOS**:
  - Sets macOS-specific environment variables
  - Uses Homebrew for dependencies

Sources: [.github/workflows/ci.yml:93-129]()

### Build Process

The build process includes:

1. Setting up Python and installing required packages
2. Caching and building dependencies (if not cached)
3. Building Codon using CMake
4. Building the Cython package
5. Running tests
6. Preparing artifacts

```mermaid
flowchart TD
    subgraph "Environment Setup"
        setup_os["OS-specific Setup"]
        setup_python["Setup Python"]
        cache["Cache Dependencies"]
        build_deps["Build Dependencies"]
    end
    
    subgraph "Build & Test"
        cmake_config["Configure CMake"]
        build["Build Codon"]
        install["Install to codon-deploy"]
        build_cython["Build Cython Package"]
        test["Run Tests"]
    end
    
    subgraph "Artifact & Release"
        prepare["Prepare Artifacts"]
        codesign["Codesign (macOS only)"]
        upload_artifact["Upload Artifacts"]
        upload_release["Upload Release Asset"]
        publish_pypi["Publish to PyPI"]
    end
    
    setup_os --> setup_python
    setup_python --> cache
    cache -- "Cache miss" --> build_deps
    cache -- "Cache hit" --> cmake_config
    build_deps --> cmake_config
    
    cmake_config --> build
    build --> install
    install --> build_cython
    build_cython --> test
    
    test --> prepare
    prepare -- "macOS" --> codesign
    prepare -- "Other OS" --> upload_artifact
    codesign --> upload_artifact
    prepare --> upload_release
    prepare -- "Tag push" --> publish_pypi
```

Sources: [.github/workflows/ci.yml:131-166](), [.github/workflows/ci.yml:167-177](), [.github/workflows/ci.yml:178-229]()

## Build Artifacts

The CI/CD pipeline produces several types of artifacts:

1. **Platform-specific archives**: Compressed tar archives containing the Codon binaries, libraries, and standard library for each platform
   - Format: `codon-{os}-{arch}.tar.gz` (e.g., `codon-linux-x86_64.tar.gz`, `codon-darwin-arm64.tar.gz`)

2. **Python package**: A Python wheel package for the Codon JIT compiler integration

These artifacts are:
- Uploaded as GitHub Actions artifacts for all builds
- Attached to GitHub Releases when a tag is pushed
- Published to PyPI (Python package only) when a tag is pushed

Sources: [.github/workflows/ci.yml:178-224]()

## Release Process

The release process is triggered when a tag with format "v*" is pushed to the repository:

1. The `create_release` job creates a GitHub release
2. The `manylinux` and `main` jobs build the project and upload artifacts
3. Release assets are attached to the GitHub release
4. The Python package is published to PyPI

This automated process ensures consistent releases across platforms and makes new versions of Codon readily available through multiple distribution channels.

```mermaid
flowchart LR
    push_tag["Push tag v*"]
    
    subgraph "Release Creation"
        create_release["Create GitHub Release"]
    end
    
    subgraph "Asset Generation"
        linux_build["Linux Build"]
        macos_build["macOS Build"]
        python_package["Python Package"]
    end
    
    subgraph "Publication"
        github_release["GitHub Release"]
        pypi["PyPI"]
    end
    
    push_tag --> create_release
    push_tag --> linux_build
    push_tag --> macos_build
    push_tag --> python_package
    
    create_release --> github_release
    linux_build --> github_release
    macos_build --> github_release
    python_package --> github_release
    python_package --> pypi
```

Sources: [.github/workflows/ci.yml:24-26](), [.github/workflows/ci.yml:57-66](), [.github/workflows/ci.yml:194-228]()

## Key Environment Variables

The CI/CD pipeline uses several environment variables to configure the build process:

| Variable | Purpose | Set By |
|----------|---------|--------|
| `LIBEXT` | Library extension (.so for Linux, .dylib for macOS) | OS-specific setup |
| `OS_NAME` | Operating system name for artifacts | OS-specific setup |
| `CODON_SYSTEM_LIBRARIES` | Path to system libraries | OS-specific setup |
| `CC` | C compiler | OS-specific setup |
| `CXX` | C++ compiler | OS-specific setup |
| `FC` | Fortran compiler (macOS only) | macOS setup |
| `CODON_PYTHON` | Path to Python library | Python setup |
| `CODON_PATH` | Path to Codon standard library | Test environment |
| `PYTHONPATH` | Python module search path | Test environment |
| `LD_LIBRARY_PATH` | Library search path | Test environment |
| `CODON_BUILD_ARCHIVE` | Name of the build archive | Artifact environment |

Sources: [.github/workflows/ci.yml:101-105](), [.github/workflows/ci.yml:116-119](), [.github/workflows/ci.yml:124-129](), [.github/workflows/ci.yml:138](), [.github/workflows/ci.yml:174-176](), [.github/workflows/ci.yml:180]()

## Integration with Overall Build System

The CI/CD pipeline integrates closely with the Codon build system:

1. It uses the same CMake-based build configuration as described in [CMake Configuration](#2.1)
2. It runs the build script `./scripts/deps.sh` to build dependencies
3. It configures CMake with platform-specific settings
4. It builds and packages the project in a consistent way across platforms

This integration ensures that the CI/CD builds match local development builds, making it easier to reproduce and debug issues.

Sources: [.github/workflows/ci.yml:149](), [.github/workflows/ci.yml:153-159]()

---

# Page: Compiler Core

# Compiler Core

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
- [docs/start/usage.md](docs/start/usage.md)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



## Purpose and Scope

This page introduces the `Compiler` class, which serves as the central orchestrator of the Codon compilation process. The `Compiler` class integrates all major compilation components—frontend parsing and type checking, IR generation and optimization, and backend code generation—into a cohesive pipeline. This page provides an overview of the `Compiler` class architecture, its key components, and how it coordinates the compilation flow.

For detailed information about the `Compiler` class API and methods, see [Compiler Class and Entry Points](#3.1). For information about extending the compiler with plugins, see [Plugin System](#3.2). For details on individual pipeline stages, see [Compiler Frontend](#4), [Compiler Middle-end](#5), and [Compiler Backend](#6).

## Architecture Overview

The `Compiler` class acts as a facade that manages five core subsystems:

```mermaid
graph TB
    Compiler["Compiler<br/>(codon/compiler/compiler.h)"]
    
    subgraph "Managed Components"
        PLM["PluginManager<br/>(plm)"]
        Cache["ast::Cache<br/>(cache)"]
        Module["ir::Module<br/>(module)"]
        PM["ir::transform::PassManager<br/>(pm)"]
        LLVM["ir::LLVMVisitor<br/>(llvisitor)"]
    end
    
    subgraph "Compilation Pipeline"
        Parse["parseFile()<br/>parseCode()"]
        TypeCheck["TypecheckVisitor::apply()"]
        Translate["TranslateVisitor::apply()"]
        Optimize["PassManager::run()"]
        CodeGen["LLVMVisitor::visit()"]
    end
    
    Compiler --> PLM
    Compiler --> Cache
    Compiler --> Module
    Compiler --> PM
    Compiler --> LLVM
    
    Parse --> TypeCheck
    TypeCheck --> Translate
    Translate --> Optimize
    Optimize --> CodeGen
    
    Compiler -.orchestrates.-> Parse
    Cache -.used by.-> TypeCheck
    Module -.populated by.-> Translate
    PM -.optimizes.-> Module
    LLVM -.lowers.-> Module
```

**Sources:** [codon/compiler/compiler.h:19-81](), [codon/compiler/compiler.cpp:32-51]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `plm` | `PluginManager` | Loads and manages DSL plugins |
| `cache` | `ast::Cache` | Stores type context, function realizations, imports |
| `module` | `ir::Module` | Contains Codon IR (functions, types, globals) |
| `pm` | `ir::transform::PassManager` | Runs IR optimization passes |
| `llvisitor` | `ir::LLVMVisitor` | Generates LLVM IR from Codon IR |

**Sources:** [codon/compiler/compiler.h:27-39](), [codon/compiler/compiler.cpp:32-51]()

## Compilation Modes

The `Compiler` supports three compilation modes that determine optimization levels and pass selection:

```mermaid
graph LR
    subgraph "Compiler::Mode"
        DEBUG["DEBUG<br/>No optimizations<br/>Debug info enabled"]
        RELEASE["RELEASE<br/>Full optimizations<br/>Debug info disabled"]
        JIT["JIT<br/>Fast compilation<br/>Dynamic execution"]
    end
    
    subgraph "PassManager Initialization"
        DEBUG --> PMDebug["PassManager::Init::DEBUG<br/>(or RELEASE if isTest)"]
        RELEASE --> PMRelease["PassManager::Init::RELEASE"]
        JIT --> PMJIT["PassManager::Init::JIT"]
    end
    
    PMDebug --> Passes1["Basic passes only"]
    PMRelease --> Passes2["Full optimization passes"]
    PMJIT --> Passes3["Minimal passes<br/>for fast compilation"]
```

**Sources:** [codon/compiler/compiler.h:21-25](), [codon/compiler/compiler.cpp:16-30]()

The mode affects:
- Whether debug symbols are generated (`db.debug` in `LLVMVisitor`)
- Which optimization passes are registered in the `PassManager`
- LLVM optimization level (-O0, -O2, -O3)

## Compilation Flow

The `Compiler` orchestrates a multi-stage compilation pipeline:

```mermaid
sequenceDiagram
    participant App as Application<br/>(main.cpp)
    participant C as Compiler
    participant P as Parser/Typechecker
    participant M as Module (IR)
    participant PM as PassManager
    participant L as LLVMVisitor
    
    App->>C: new Compiler(argv0, mode)
    Note over C: Initialize components:<br/>Cache, Module, PassManager,<br/>LLVMVisitor, PluginManager
    
    App->>C: load(plugin)
    C->>C: plm->load(plugin)
    Note over C: Register custom keywords,<br/>IR passes, stdlib paths
    
    App->>C: parseFile(file) / parseCode(code)
    C->>P: ast::parseFile() / ast::parseCode()
    P-->>C: AST nodes
    C->>P: TypecheckVisitor::apply()
    Note over P: Iterative type inference<br/>up to MAX_TYPECHECK_ITER
    P-->>C: Typed AST
    C->>M: TranslateVisitor::apply()
    Note over M: AST -> IR translation
    
    App->>C: compile()
    C->>PM: pm->run(module)
    Note over PM: Execute optimization passes<br/>in dependency order
    PM-->>C: Optimized IR
    C->>L: llvisitor->visit(module)
    Note over L: IR -> LLVM IR lowering
    L-->>C: LLVM Module
    
    App->>L: writeToExecutable() /<br/>writeToObjectFile() / etc.
    Note over L: Emit final output
```

**Sources:** [codon/compiler/compiler.cpp:79-163](), [codon/app/main.cpp:161-252]()

### Key Methods

#### Parsing Phase

- **`parseFile(file, testFlags, defines)`** - Parses a Codon source file
  - Calls `ast::parseFile()` to generate AST
  - Invokes `TypecheckVisitor::apply()` for type inference
  - Calls `TranslateVisitor::apply()` to generate IR
  - Returns `llvm::Error` on failure

- **`parseCode(file, code, startLine, testFlags, defines)`** - Parses Codon code from a string
  - Similar to `parseFile()` but takes code directly
  - Used by JIT compilation and REPL

**Sources:** [codon/compiler/compiler.cpp:79-143]()

#### Compilation Phase

- **`compile()`** - Executes the IR optimization and LLVM code generation
  - Runs `pm->run(module.get())` to optimize IR
  - Calls `llvisitor->visit(module.get())` to generate LLVM IR
  - Returns `llvm::Error` on failure

**Sources:** [codon/compiler/compiler.cpp:145-163]()

## Component Integration

### Cache Integration

The `ast::Cache` object stores type context and manages the abstract syntax tree traversal state:

```mermaid
graph TB
    Compiler["Compiler"]
    Cache["ast::Cache"]
    
    subgraph "Cache Contents"
        TypeCtx["Type Context<br/>Scoped bindings"]
        Funcs["Function Registry<br/>Overloads & realizations"]
        Classes["Class Registry<br/>Types & MRO"]
        Imports["Import Cache"]
        CustomKW["Custom Keywords<br/>from plugins"]
    end
    
    Compiler -->|"cache.get()"| Cache
    Cache --> TypeCtx
    Cache --> Funcs
    Cache --> Classes
    Cache --> Imports
    Cache --> CustomKW
    
    TypeCheck["TypecheckVisitor"] -.uses.-> Cache
    Translate["TranslateVisitor"] -.uses.-> Cache
    
    Cache -->|"cache->module"| Module["ir::Module"]
    Cache -->|"cache->compiler"| Compiler
```

**Sources:** [codon/compiler/compiler.cpp:43-46]()

### Module Integration

The `ir::Module` serves as the container for Codon IR:

```mermaid
graph LR
    subgraph "ir::Module"
        Funcs["Functions<br/>(BodiedFunc, ExternalFunc)"]
        Vars["Global Variables"]
        Types["Type Definitions"]
        SrcInfo["Source Information"]
    end
    
    Translate["TranslateVisitor"] -->|populates| Funcs
    Translate -->|populates| Vars
    Translate -->|populates| Types
    
    PM["PassManager"] -->|transforms| Funcs
    LLVMVis["LLVMVisitor"] -->|lowers| Funcs
    LLVMVis -->|lowers| Vars
```

**Sources:** [codon/compiler/compiler.cpp:39-47]()

### PassManager Integration

The `PassManager` runs optimization passes on the IR:

```mermaid
graph TB
    Compiler["Compiler(mode, disabledPasses)"]
    
    PM["PassManager<br/>(Init mode)"]
    
    subgraph "Pass Registration"
        Init["registerStandardPasses()"]
        Custom["Plugin IR passes"]
    end
    
    subgraph "Pass Execution"
        Order["Execution Order<br/>(dependency sorted)"]
        Analyses["Analysis Results<br/>(cached)"]
        Invalidation["Invalidation Tracking"]
    end
    
    Compiler -->|"pm.get()"| PM
    PM --> Init
    PM --> Custom
    
    Init --> Order
    Custom --> Order
    
    Order --> Analyses
    Analyses --> Invalidation
    
    PM -->|"run(module)"| Module["ir::Module"]
```

**Sources:** [codon/compiler/compiler.cpp:40-41](), [codon/cir/transform/manager.h:20-191]()

### LLVMVisitor Integration

The `LLVMVisitor` performs the final lowering to LLVM IR:

```mermaid
graph TB
    Compiler["Compiler"]
    LLVM["LLVMVisitor"]
    
    subgraph "LLVMVisitor Configuration"
        Debug["setDebug(debug)"]
        PluginMgr["setPluginManager(plm)"]
        Standalone["setStandalone()"]
    end
    
    subgraph "LLVMVisitor Outputs"
        Exec["writeToExecutable()"]
        Obj["writeToObjectFile()"]
        BC["writeToBitcodeFile()"]
        LL["writeToLLFile()"]
        PyExt["writeToPythonExtension()"]
    end
    
    Compiler -->|"llvisitor.get()"| LLVM
    
    Compiler --> Debug
    Compiler --> PluginMgr
    
    LLVM --> Exec
    LLVM --> Obj
    LLVM --> BC
    LLVM --> LL
    LLVM --> PyExt
```

**Sources:** [codon/compiler/compiler.cpp:48-49](), [codon/cir/llvm/llvisitor.h:259-388]()

## Plugin Integration

Plugins extend the compiler through the `PluginManager`:

```mermaid
graph TB
    App["Application"]
    Compiler["Compiler"]
    PLM["PluginManager"]
    
    App -->|"compiler->load(path)"| Compiler
    Compiler -->|"plm->load(path)"| PLM
    
    subgraph "Plugin Loading"
        TOML["plugin.toml<br/>Metadata"]
        SO["libplugin.so<br/>DSL implementation"]
        Stdlib["stdlib_ext/<br/>Codon library code"]
    end
    
    PLM --> TOML
    PLM --> SO
    PLM --> Stdlib
    
    subgraph "Plugin Integration Points"
        Keywords["Custom Keywords<br/>(cache->customExprStmts,<br/>customBlockStmts)"]
        IRPasses["IR Passes<br/>(pm->addIRPasses())"]
        StdlibPath["Stdlib Search Path<br/>(cache->fs->add_search_path())"]
    end
    
    SO --> Keywords
    SO --> IRPasses
    Stdlib --> StdlibPath
    
    Keywords -.registered in.-> Cache["ast::Cache"]
    IRPasses -.registered in.-> PM["PassManager"]
```

**Sources:** [codon/compiler/compiler.cpp:52-72](), [codon/dsl/plugins.cpp:24-128]()

The `load()` method:
1. Calls `plm->load(plugin)` to load the plugin's shared library
2. Extracts plugin metadata from `plugin.toml`
3. Registers custom keywords in `cache->customExprStmts` and `cache->customBlockStmts`
4. Calls `dsl->addIRPasses(pm.get(), debug)` to register IR passes
5. Adds plugin stdlib path to `cache->fs` search paths

## Usage Patterns

### Command-Line Tool

The main Codon executable uses the `Compiler` in three primary modes:

```mermaid
graph LR
    subgraph "codon run"
        Run1["Compiler(argv0, mode)"]
        Run2["parseFile(file)"]
        Run3["compile()"]
        Run4["llvisitor->run(args, libs)"]
        
        Run1 --> Run2 --> Run3 --> Run4
    end
    
    subgraph "codon build"
        Build1["Compiler(argv0, mode)"]
        Build2["parseFile(file)"]
        Build3["compile()"]
        Build4["llvisitor->writeToExecutable()<br/>or writeToObjectFile()<br/>or writeToBitcodeFile()"]
        
        Build1 --> Build2 --> Build3 --> Build4
    end
    
    subgraph "codon doc"
        Doc1["Compiler(argv0)"]
        Doc2["docgen(files)"]
        
        Doc1 --> Doc2
    end
```

**Sources:** [codon/app/main.cpp:254-267](), [codon/app/main.cpp:342-448](), [codon/app/main.cpp:114-159]()

### JIT Compilation

For JIT execution, the `jit::JIT` class wraps the `Compiler` with additional state management:

```mermaid
graph TB
    JIT["jit::JIT"]
    Compiler["Compiler<br/>(Mode::JIT)"]
    State["JITState<br/>(checkpoint/rollback)"]
    
    JIT --> Compiler
    JIT --> State
    
    Execute["execute(code)"]
    CheckPt["checkpoint()"]
    Rollback["rollback()"]
    
    JIT --> Execute
    Execute --> CheckPt
    Execute -.on error.-> Rollback
```

**Sources:** [codon/app/main.cpp:306-340]()

## Error Handling

The `Compiler` uses `llvm::Error` and `llvm::Expected<T>` for error propagation:

| Method | Return Type | Error Type |
|--------|-------------|------------|
| `load()` | `llvm::Error` | `error::PluginErrorInfo` |
| `parseFile()` | `llvm::Error` | `error::ParserErrorInfo` |
| `parseCode()` | `llvm::Error` | `error::ParserErrorInfo` |
| `compile()` | `llvm::Error` | (always succeeds) |
| `docgen()` | `llvm::Expected<std::string>` | `error::ParserErrorInfo` |

Errors are handled using `llvm::handleAllErrors()`:

```cpp
llvm::handleAllErrors(
    compiler->parseFile(input),
    [&failed](const codon::error::ParserErrorInfo &e) {
        display(e);
        failed = true;
    });
```

**Sources:** [codon/app/main.cpp:223-245](), [codon/compiler/error.h]()

## Compile-Time Configuration

The `Compiler` accepts compile-time definitions through the `defines` parameter:

```mermaid
graph LR
    CmdLine["-DN=16<br/>command-line flag"]
    DefMap["defines map<br/>{'N': '16'}"]
    Early["getEarlyDefines()<br/>{'__debug__': '0',<br/>'__py_numerics__': '0',<br/>...}"]
    
    CmdLine --> DefMap
    DefMap --> Parse["parseFile(file, testFlags, defines)"]
    Early --> Parse
    Parse --> TypeCheck["TypecheckVisitor::apply()<br/>(merges defines)"]
```

Early defines are automatically provided based on compilation mode:
- `__debug__` - "1" if debug mode, "0" otherwise
- `__py_numerics__` - "1" if Python numeric semantics enabled
- `__py_extension__` - "1" if compiling as Python extension
- `__apple__` - "1" on macOS, "0" otherwise

**Sources:** [codon/compiler/compiler.cpp:174-187](), [codon/app/main.cpp:195-212]()

---

# Page: Compiler Class and Entry Points

# Compiler Class and Entry Points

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
- [docs/start/usage.md](docs/start/usage.md)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



This page documents the `Compiler` class, which serves as the primary API for invoking Codon's compilation pipeline. It covers the class structure, compilation modes, entry point methods for parsing and compiling code, and integration points with other compiler subsystems. 

For details on the plugin system architecture, see [Plugin System](#3.2). For information on the internal compilation stages after parsing, see [Compilation Pipeline](#1.2).

---

## Purpose and Scope

The `Compiler` class ([codon/compiler/compiler.h:19-81]()) provides the main programmatic interface for compiling Codon programs. It orchestrates the entire compilation process by:

- Managing compilation state through `Cache`, `Module`, `PassManager`, and `LLVMVisitor` components
- Providing methods to parse files or code strings (`parseFile`, `parseCode`)
- Supporting different compilation modes (DEBUG, RELEASE, JIT)
- Loading and integrating DSL plugins
- Executing the compilation pipeline via `compile()`
- Generating documentation via `docgen()`

The class acts as a facade, hiding the complexity of the multi-stage compilation process and providing a simple interface for client code in [codon/app/main.cpp]().

---

## Compiler Class Structure

### Component Composition

The `Compiler` class owns and coordinates five major subsystems:

```mermaid
graph TB
    subgraph "Compiler Class"
        Compiler["Compiler<br/>(codon/compiler/compiler.h:19)"]
        
        Compiler --> Cache["ast::Cache<br/>Type context & symbol tables"]
        Compiler --> Module["ir::Module<br/>Codon IR representation"]
        Compiler --> PassManager["ir::transform::PassManager<br/>IR optimization passes"]
        Compiler --> LLVMVisitor["ir::LLVMVisitor<br/>LLVM IR generation"]
        Compiler --> PluginManager["PluginManager<br/>DSL plugin management"]
    end
    
    Cache -.references.-> Module
    Module -.references.-> Cache
    LLVMVisitor -.uses.-> PluginManager
    
    subgraph "State"
        Mode["Mode: DEBUG/RELEASE/JIT"]
        Flags["Flags: debug, pyNumerics, pyExtension"]
        Input["input: source file path"]
    end
    
    Compiler --> Mode
    Compiler --> Flags
    Compiler --> Input
```

**Diagram: Compiler class composition and owned components**

Sources: [codon/compiler/compiler.h:27-38](), [codon/compiler/compiler.cpp:32-49]()

### Member Variables

| Member | Type | Purpose |
|--------|------|---------|
| `argv0` | `std::string` | Executable path, used for locating stdlib and plugins |
| `debug` | `bool` | Whether debug mode is enabled |
| `pyNumerics` | `bool` | Whether to use Python numeric semantics |
| `pyExtension` | `bool` | Whether compiling as Python extension |
| `input` | `std::string` | Path to input source file |
| `plm` | `std::unique_ptr<PluginManager>` | Plugin manager instance |
| `cache` | `std::unique_ptr<ast::Cache>` | Type checking cache and context |
| `module` | `std::unique_ptr<ir::Module>` | Codon IR module |
| `pm` | `std::unique_ptr<ir::transform::PassManager>` | IR pass manager |
| `llvisitor` | `std::unique_ptr<ir::LLVMVisitor>` | LLVM code generator |
| `loadedPlugins` | `std::unordered_set<std::string>` | Set of loaded plugin paths |

Sources: [codon/compiler/compiler.h:27-38]()

---

## Compilation Modes

The `Compiler::Mode` enum defines three compilation modes that determine which IR optimization passes are registered:

```mermaid
graph LR
    subgraph "Compiler::Mode Enum"
        DEBUG["DEBUG<br/>Debug mode"]
        RELEASE["RELEASE<br/>Release mode"]
        JIT["JIT<br/>JIT compilation"]
    end
    
    DEBUG --> PMDebug["PassManager::Init::DEBUG<br/>(for non-test)<br/>PassManager::Init::RELEASE<br/>(for test)"]
    RELEASE --> PMRelease["PassManager::Init::RELEASE"]
    JIT --> PMJIT["PassManager::Init::JIT"]
    
    PMDebug --> PassSet1["Minimal optimizations<br/>Full debug info"]
    PMRelease --> PassSet2["Full optimizations<br/>No debug info"]
    PMJIT --> PassSet3["JIT-optimized passes"]
```

**Diagram: Compilation mode mapping to PassManager initialization**

Sources: [codon/compiler/compiler.h:21-25](), [codon/compiler/compiler.cpp:16-29]()

### Mode Selection

The mode is determined during `Compiler` construction and affects:

1. **PassManager initialization** - Different optimization passes are registered ([codon/compiler/compiler.cpp:40-41]())
2. **Debug info generation** - `llvisitor->setDebug(debug)` enables DWARF debug information ([codon/compiler/compiler.cpp:48]())
3. **Early defines** - `__debug__` compile-time variable is set ([codon/compiler/compiler.cpp:176]())

From the command line ([codon/app/main.cpp:167-174]()):
- `-debug` or default → `Mode::DEBUG`
- `-release` → `Mode::RELEASE`
- JIT mode → `Mode::JIT` (used by [JIT class](#7.1))

---

## Entry Points and Methods

### Constructor

```mermaid
graph TB
    Construct["Compiler(...)<br/>Constructor"]
    
    Construct --> Init1["Initialize argv0, mode flags"]
    Init1 --> Init2["Create PluginManager(argv0)"]
    Init2 --> Init3["Create ast::Cache(argv0, fs)"]
    Init3 --> Init4["Create ir::Module()"]
    Init4 --> Init5["Create PassManager(mode, disabled, flags)"]
    Init5 --> Init6["Create LLVMVisitor()"]
    
    Init6 --> Link1["cache->module = module.get()"]
    Link1 --> Link2["cache->compiler = this"]
    Link2 --> Link3["module->setCache(cache.get())"]
    Link3 --> Link4["llvisitor->setDebug(debug)"]
    Link4 --> Link5["llvisitor->setPluginManager(plm.get())"]
```

**Diagram: Compiler constructor initialization sequence**

Sources: [codon/compiler/compiler.cpp:32-50]()

The constructor ([codon/compiler/compiler.cpp:32-50]()) accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `argv0` | `const std::string&` | Executable path for stdlib/plugin location |
| `mode` | `Mode` | Compilation mode (DEBUG/RELEASE/JIT) |
| `disabledPasses` | `const std::vector<std::string>&` | Pass names to disable |
| `isTest` | `bool` | Whether running in test mode |
| `pyNumerics` | `bool` | Use Python numeric semantics |
| `pyExtension` | `bool` | Compile as Python extension |
| `fs` | `const std::shared_ptr<ast::IFilesystem>&` | Filesystem abstraction (defaults to real FS) |

### Plugin Loading

```cpp
llvm::Error Compiler::load(const std::string &plugin)
```

The `load` method ([codon/compiler/compiler.cpp:52-72]()) loads a DSL plugin by:

1. Calling `plm->load(plugin)` to load the plugin shared library and parse `plugin.toml`
2. Adding plugin's stdlib path to `cache->fs` search paths
3. Registering plugin's custom expression and block keywords with `cache`
4. Adding plugin's IR passes to `PassManager` via `p->dsl->addIRPasses(pm.get(), debug)`
5. Recording the plugin path in `loadedPlugins` set

Sources: [codon/compiler/compiler.cpp:52-72](), [codon/dsl/plugins.cpp:24-128]()

### Code Parsing Methods

```mermaid
graph TB
    subgraph "Public API"
        ParseFile["parseFile(file, testFlags, defines)"]
        ParseCode["parseCode(file, code, startLine, testFlags, defines)"]
    end
    
    ParseFile --> Parse["parse(isCode=false, file, '', 0, testFlags, defines)"]
    ParseCode --> Parse2["parse(isCode=true, file, code, startLine, testFlags, defines)"]
    
    Parse --> Stage1
    Parse2 --> Stage1
    
    subgraph "Internal parse() Method"
        Stage1["ast::parseFile() or<br/>ast::parseCode()"]
        Stage1 --> Stage2["ast::TypecheckVisitor::apply()"]
        Stage2 --> Stage3["ast::TranslateVisitor::apply()"]
        Stage3 --> Stage4["Update module->setSrcInfo()"]
    end
    
    Stage4 --> Result["Return llvm::Error"]
```

**Diagram: Code parsing entry points and internal flow**

#### `parseFile`

```cpp
llvm::Error parseFile(const std::string &file, 
                      int testFlags = 0,
                      const std::unordered_map<std::string, std::string> &defines = {})
```

Parses a Codon source file ([codon/compiler/compiler.cpp:131-136]()):
- Reads file from filesystem via `Cache::fs`
- Delegates to internal `parse(isCode=false, ...)`

#### `parseCode`

```cpp
llvm::Error parseCode(const std::string &file,
                      const std::string &code,
                      int startLine = 0,
                      int testFlags = 0,
                      const std::unordered_map<std::string, std::string> &defines = {})
```

Parses a code string ([codon/compiler/compiler.cpp:138-143]()):
- Used for JIT compilation and REPL
- `file` parameter is the "virtual" filename (e.g., `"-"` for stdin)
- `startLine` parameter adjusts line numbers for error reporting
- Delegates to internal `parse(isCode=true, ...)`

#### Internal `parse` Method

The shared `parse` method ([codon/compiler/compiler.cpp:79-129]()) performs three major stages:

1. **Parsing** - Invokes PEG parser to create AST
   - `ast::parseFile()` or `ast::parseCode()` depending on `isCode` parameter
   - Returns `ast::StmtPtr` (root AST node)

2. **Type Checking** - Resolves types and performs semantic analysis
   - `ast::TypecheckVisitor::apply(cache, codeStmt, abspath, defines, earlyDefines, testFlags>1)`
   - Iterates up to `MAX_TYPECHECK_ITER` times to resolve type constraints
   - Stores realized types and functions in `cache`

3. **IR Translation** - Converts typed AST to Codon IR
   - `ast::TranslateVisitor::apply(cache, typechecked)`
   - Populates `module` with IR functions, types, and globals

All three stages can throw `exc::ParserException`, which is caught and converted to `llvm::Error`.

Sources: [codon/compiler/compiler.cpp:79-129]()

### Compilation Execution

```cpp
llvm::Error compile()
```

The `compile` method ([codon/compiler/compiler.cpp:145-163]()) executes the optimization and code generation phases:

1. **IR Optimization** - `pm->run(module.get())` applies all registered IR passes
2. **LLVM IR Generation** - `llvisitor->visit(module.get())` converts Codon IR to LLVM IR

After `compile()` returns, the `LLVMVisitor` holds the generated LLVM module, which can be:
- Written to object file via `llvisitor->writeToObjectFile()`
- Written to executable via `llvisitor->writeToExecutable()`
- Executed via `llvisitor->run()`
- Retrieved for JIT execution via `llvisitor->takeModule()`

Sources: [codon/compiler/compiler.cpp:145-163]()

### Documentation Generation

```cpp
llvm::Expected<std::string> docgen(const std::vector<std::string> &files)
```

The `docgen` method ([codon/compiler/compiler.cpp:165-172]()) generates JSON documentation for the provided source files:
- Used by `codon doc` command ([codon/app/main.cpp:114-159]())
- Invokes `ast::DocVisitor::apply(argv0, files)`
- Returns JSON string on success or `ParserErrorInfo` on failure

Sources: [codon/compiler/compiler.cpp:165-172]()

---

## Compilation Pipeline Integration

### Compile-Time Defines

The `Compiler` provides "early defines" that are available during type checking ([codon/compiler/compiler.cpp:174-187]()):

| Define | Value | Purpose |
|--------|-------|---------|
| `__debug__` | `"1"` or `"0"` | Debug mode status |
| `__py_numerics__` | `"1"` or `"0"` | Python numeric semantics |
| `__py_extension__` | `"1"` or `"0"` | Python extension compilation |
| `__apple__` | `"1"` or `"0"` | macOS platform detection |

These are merged with user-provided defines (from `-D` command-line flags) before type checking.

Sources: [codon/compiler/compiler.cpp:174-187](), [codon/app/main.cpp:195-212]()

### State Management

```mermaid
graph TB
    subgraph "Compiler State"
        Cache["ast::Cache"]
        Module["ir::Module"]
        LLVMVisitor["ir::LLVMVisitor"]
    end
    
    subgraph "State Flow"
        Parse["parseFile/parseCode"]
        Compile["compile()"]
        Output["Output Methods"]
    end
    
    Parse --> PopulateCache["Populate Cache:<br/>- Type realizations<br/>- Function realizations<br/>- Global symbols"]
    PopulateCache --> PopulateModule["Populate Module:<br/>- IR functions<br/>- IR types<br/>- IR globals"]
    
    Compile --> RunPasses["PassManager::run():<br/>Transform IR"]
    RunPasses --> GenerateLLVM["LLVMVisitor::visit():<br/>Generate LLVM IR"]
    
    GenerateLLVM --> Output
    
    Output --> Out1["writeToObjectFile()"]
    Output --> Out2["writeToExecutable()"]
    Output --> Out3["run()"]
    Output --> Out4["takeModule() - for JIT"]
```

**Diagram: State flow through compilation stages**

Sources: [codon/compiler/compiler.cpp:79-163]()

---

## Application Entry Points

The `Compiler` class is invoked from several command modes in [codon/app/main.cpp]():

### Command Mode Dispatch

```mermaid
graph TB
    Main["main(argc, argv)<br/>codon/app/main.cpp:479"]
    
    Main --> Parse["Parse argv[1]<br/>for command mode"]
    
    Parse --> Run["codon run<br/>runMode()"]
    Parse --> Build["codon build<br/>buildMode()"]
    Parse --> Doc["codon doc<br/>docMode()"]
    Parse --> JIT["codon jit<br/>jitMode()"]
    Parse --> Jupyter["codon jupyter<br/>jupyterMode()"]
    
    Run --> ProcessSource["processSource(...)<br/>Creates Compiler"]
    Build --> ProcessSource
    Doc --> CreateCompiler["new Compiler(argv[0])"]
    JIT --> CreateJIT["new jit::JIT(argv[0])"]
    
    ProcessSource --> ParseFile["compiler->parseFile()"]
    ProcessSource --> CompileCode["compiler->compile()"]
    
    CreateCompiler --> DocGen["compiler->docgen()"]
    
    CreateJIT --> JITInit["jit->init()"]
    JITInit --> JITExec["jit->execute()"]
```

**Diagram: Application entry points and command mode dispatch**

Sources: [codon/app/main.cpp:479-513]()

### `processSource` Helper

The `processSource` function ([codon/app/main.cpp:161-252]()) is a shared helper for `run` and `build` modes:

```mermaid
graph TB
    Start["processSource(args, standalone, pyExtension)"]
    
    Start --> ParseArgs["Parse command-line:<br/>- Input file<br/>- Optimization mode<br/>- Defines (-D)<br/>- Disabled opts<br/>- Plugins<br/>- Log flags"]
    
    ParseArgs --> CreateCompiler["Create Compiler:<br/>- Mode: DEBUG or RELEASE<br/>- isTest: false<br/>- pyNumerics: from -numerics flag<br/>- pyExtension: callback result"]
    
    CreateCompiler --> SetStandalone["llvisitor->setStandalone(standalone)"]
    
    SetStandalone --> LoadPlugins["For each -plugin:<br/>compiler->load(plugin)"]
    
    LoadPlugins --> Parse["compiler->parseFile(input, testFlags, defmap)"]
    
    Parse --> Compile["compiler->compile()"]
    
    Compile --> Return["Return unique_ptr<Compiler>"]
```

**Diagram: processSource helper function flow**

Key parameters:
- `standalone` - Set to `true` for `build`, `false` for `run` (affects code generation)
- `pyExtension` - Callback that returns `true` if building Python extension

Sources: [codon/app/main.cpp:161-252]()

### Run Mode

```cpp
int runMode(const std::vector<const char *> &args)
```

The `codon run` command ([codon/app/main.cpp:254-267]()):
1. Calls `processSource(args, standalone=false)`
2. Collects library flags (`-l`) and program arguments
3. Invokes `compiler->getLLVMVisitor()->run(argsVec, libsVec)` to execute in-memory

Sources: [codon/app/main.cpp:254-267]()

### Build Mode

```cpp
int buildMode(const std::vector<const char *> &args, const std::string &argv0)
```

The `codon build` command ([codon/app/main.cpp:342-449]()) supports multiple output types:

| Output Type | Flag | Extension | Method Called |
|-------------|------|-----------|---------------|
| LLVM IR | `-llvm` | `.ll` | `writeToLLFile()` |
| Bitcode | `-bc` | `.bc` | `writeToBitcodeFile()` |
| Object file | `-obj` | `.o` | `writeToObjectFile()` |
| Assembly | `-asm` | `.s` | `writeToObjectFile(pic=false, assembly=true)` |
| Executable | `-exe` | (none) | `writeToExecutable()` |
| Shared library | `-lib` | `.so`/`.dylib` | `writeToExecutable(library=true)` |
| Python extension | `-pyext` | `.o` | `writeToPythonExtension()` |
| Codon IR | `-cir` | `.cir` | `ir::util::format()` |
| Auto-detect | `-detect` | (auto) | `compile()` - determines from extension |

Sources: [codon/app/main.cpp:342-449]()

### Doc Mode

```cpp
int docMode(const std::vector<const char *> &args, const std::string &argv0)
```

The `codon doc` command ([codon/app/main.cpp:114-159]()):
1. Collects file paths (recursively if directory)
2. Creates `Compiler` instance
3. Calls `compiler->docgen(files)`
4. Outputs JSON result to stdout

Sources: [codon/app/main.cpp:114-159]()

### JIT Mode

```cpp
int jitMode(const std::vector<const char *> &args)
```

The `codon jit` command ([codon/app/main.cpp:306-340]()):
1. Creates `jit::JIT` instance (which internally creates a `Compiler`)
2. Loads plugins via `jit.getCompiler()->load(plugin)`
3. Calls `jit.init()` to initialize JIT state
4. Enters loop reading code blocks separated by `#%%` markers
5. Executes each block via `jit.execute(code)`

For details on JIT implementation, see [JIT Engine](#7.1).

Sources: [codon/app/main.cpp:306-340]()

---

## Accessor Methods

The `Compiler` class provides accessor methods to retrieve its managed components:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `getArgv0()` | `std::string` | Get executable path |
| `getInput()` | `std::string` | Get input file path |
| `getPluginManager()` | `PluginManager*` | Access plugin manager |
| `getCache()` | `ast::Cache*` | Access type checking cache |
| `getModule()` | `ir::Module*` | Access IR module |
| `getPassManager()` | `ir::transform::PassManager*` | Access pass manager |
| `getLLVMVisitor()` | `ir::LLVMVisitor*` | Access LLVM visitor |
| `isPluginLoaded()` | `bool` | Check if plugin is loaded |

Sources: [codon/compiler/compiler.h:58-66]()

---

## Error Handling

All major methods return `llvm::Error` or `llvm::Expected<T>`:

```cpp
// Success case
llvm::Error err = compiler->parseFile("program.codon");
if (!err) {
    // Success
}

// Error case - must be handled
llvm::handleAllErrors(
    std::move(err),
    [](const codon::error::ParserErrorInfo &e) {
        // Handle parser error
    }
);
```

Error types:
- `error::ParserErrorInfo` - Parsing, type checking, or translation errors
- `error::PluginErrorInfo` - Plugin loading errors

Sources: [codon/compiler/error.h](), [codon/app/main.cpp:66-91]()

---

## Usage Examples

### Standalone Compilation

```cpp
// Create compiler in release mode
auto compiler = std::make_unique<Compiler>(
    "/usr/local/bin/codon",
    Compiler::Mode::RELEASE
);

// Load plugins
llvm::cantFail(compiler->load("/path/to/plugin"));

// Parse file
auto err = compiler->parseFile("program.codon");
if (err) {
    llvm::handleAllErrors(std::move(err), ...);
    return;
}

// Compile to IR and LLVM
llvm::cantFail(compiler->compile());

// Generate executable
compiler->getLLVMVisitor()->writeToExecutable(
    "program",
    "/usr/local/bin/codon",
    /*library=*/false
);
```

Sources: [codon/app/main.cpp:216-251]()

### JIT Compilation

```cpp
// Create compiler in JIT mode
auto compiler = std::make_unique<Compiler>(
    argv0,
    Compiler::Mode::JIT
);

// Parse code string
auto err = compiler->parseCode(
    "<stdin>",
    "print('hello')",
    /*startLine=*/1
);

// Compile and execute
llvm::cantFail(compiler->compile());
auto [M, ctx] = compiler->getLLVMVisitor()->takeModule(
    compiler->getModule()
);
// ... add module to JIT engine and execute
```

For full JIT implementation, see [JIT Engine](#7.1).

Sources: [codon/compiler/jit.cpp]()

---

Sources for this page: [codon/compiler/compiler.h:1-82](), [codon/compiler/compiler.cpp:1-190](), [codon/app/main.cpp:1-514](), [codon/cir/llvm/llvisitor.h:1-455](), [codon/cir/llvm/llvisitor.cpp:1-605](), [codon/dsl/plugins.h:1-58](), [codon/dsl/plugins.cpp:1-131]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/compiler.cpp](codon/compiler/compiler.cpp)
- [codon/compiler/compiler.h](codon/compiler/compiler.h)
- [codon/dsl/dsl.h](codon/dsl/dsl.h)
- [codon/dsl/plugins.cpp](codon/dsl/plugins.cpp)
- [codon/dsl/plugins.h](codon/dsl/plugins.h)

</details>



## Purpose and Scope

The Plugin System enables domain-specific language (DSL) extensions to the Codon compiler without modifying the core compiler source code. Plugins can register custom syntax keywords, inject IR optimization passes, add LLVM passes, and extend the standard library. This document covers the plugin architecture, the `DSL` base class interface, plugin loading mechanics via `PluginManager`, and integration with the compiler pipeline.

For information about the Compiler class that loads plugins, see [Compiler Class and Entry Points](#3.1). For details on IR optimization passes that plugins can register, see [Compiler Middle-end](#5).

---

## Plugin Architecture Overview

The plugin system consists of three main components: the `DSL` base class interface that plugins implement, the `PluginManager` that discovers and loads plugins, and the `Compiler` integration points where plugins extend compiler behavior.

**Architecture: Plugin System Components**

```mermaid
graph TB
    subgraph "Plugin Structure"
        PluginDir["Plugin Directory"]
        TOML["plugin.toml<br/>(metadata)"]
        SharedLib["lib*.so/.dylib<br/>(C++ DSL implementation)"]
        StdlibExt["stdlib_ext/<br/>(Codon library code)"]
        
        PluginDir --> TOML
        PluginDir --> SharedLib
        PluginDir --> StdlibExt
    end
    
    subgraph "Plugin Loading - codon/dsl/plugins.cpp"
        PM["PluginManager"]
        LoadMethod["load(path)"]
        ParseTOML["Parse plugin.toml"]
        CheckVersion["semver::range::satisfies()"]
        LoadDylib["DynamicLibrary::getPermanentLibrary()"]
        GetEntry["handle.getAddressOfSymbol('load')"]
        CallEntry["(*entry)() -> unique_ptr&lt;DSL&gt;"]
        
        PM --> LoadMethod
        LoadMethod --> ParseTOML
        ParseTOML --> CheckVersion
        CheckVersion --> LoadDylib
        LoadDylib --> GetEntry
        GetEntry --> CallEntry
    end
    
    subgraph "DSL Interface - codon/dsl/dsl.h"
        DSLClass["DSL (base class)"]
        InfoStruct["Info struct<br/>(name, version, paths)"]
        AddIRPasses["addIRPasses(pm, debug)"]
        AddLLVMPasses["addLLVMPasses(pb, debug)"]
        GetExprKW["getExprKeywords()"]
        GetBlockKW["getBlockKeywords()"]
        
        DSLClass --> InfoStruct
        DSLClass --> AddIRPasses
        DSLClass --> AddLLVMPasses
        DSLClass --> GetExprKW
        DSLClass --> GetBlockKW
    end
    
    subgraph "Compiler Integration - codon/compiler/compiler.cpp"
        CompilerLoad["Compiler::load(plugin)"]
        AddSearchPath["cache->fs->add_search_path()"]
        RegExprKW["cache->customExprStmts[kw]"]
        RegBlockKW["cache->customBlockStmts[kw]"]
        RegIRPass["dsl->addIRPasses(pm, debug)"]
        
        CompilerLoad --> AddSearchPath
        CompilerLoad --> RegExprKW
        CompilerLoad --> RegBlockKW
        CompilerLoad --> RegIRPass
    end
    
    CallEntry --> DSLClass
    PM --> CompilerLoad
    InfoStruct --> AddSearchPath
    GetExprKW --> RegExprKW
    GetBlockKW --> RegBlockKW
    AddIRPasses --> RegIRPass
```

**Sources:** [codon/dsl/plugins.h:1-58](), [codon/dsl/plugins.cpp:1-131](), [codon/dsl/dsl.h:1-79](), [codon/compiler/compiler.cpp:52-72]()

---

## Plugin Structure

### Directory Layout

A plugin is organized as a directory containing:

| Component | Required | Description |
|-----------|----------|-------------|
| `plugin.toml` | Yes | Metadata file defining plugin information, library paths, and version constraints |
| `lib*.so` or `lib*.dylib` | No | Shared library containing the C++ DSL implementation |
| `stdlib_ext/` | No | Directory with Codon source files to extend the standard library |

The `PluginManager` searches for plugins in two locations:
1. The path provided to `load()` directly
2. The default installation path: `<argv0>/../lib/codon/plugins/<path>/plugin.toml`

**Sources:** [codon/dsl/plugins.cpp:24-40]()

### plugin.toml Format

The `plugin.toml` file uses TOML syntax and contains two main sections: `[about]` and `[library]`.

| Section | Field | Type | Description |
|---------|-------|------|-------------|
| `[about]` | `name` | string | Plugin name |
| `[about]` | `description` | string | Human-readable description |
| `[about]` | `version` | string | Plugin version (semantic versioning) |
| `[about]` | `url` | string | Plugin homepage or repository URL |
| `[about]` | `supported` | string | Supported Codon versions (semver range) |
| `[library]` | `cpp` | string | Name of C++ shared library (without extension) |
| `[library]` | `codon` | string | Path to stdlib extension directory |
| `[library]` | `link` | string or array | Linker arguments to replace default `-l` flag |

The `supported` field uses semantic versioning ranges and is checked via `semver::range::satisfies()`. If the current Codon version doesn't satisfy the range, plugin loading fails.

**Sources:** [codon/dsl/plugins.cpp:42-105](), [codon/dsl/dsl.h:21-39]()

### Shared Library Requirements

The C++ shared library must export a single function with C linkage:

```cpp
extern "C" std::unique_ptr<DSL> load();
```

This function is called by `PluginManager::load()` after the library is loaded via `llvm::sys::DynamicLibrary::getPermanentLibrary()`. The function must return a heap-allocated instance of a class derived from `DSL`.

**Sources:** [codon/dsl/plugins.cpp:21-22](), [codon/dsl/plugins.cpp:116-121]()

---

## DSL Base Class

The `DSL` base class defines the interface that all plugins must implement. It provides four extension points for modifying compiler behavior.

### DSL::Info Structure

The `Info` structure stores metadata extracted from `plugin.toml`:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `std::string` | Plugin name |
| `description` | `std::string` | Plugin description |
| `version` | `std::string` | Plugin version |
| `url` | `std::string` | Plugin URL |
| `supported` | `std::string` | Supported Codon versions |
| `stdlibPath` | `std::string` | Absolute path to stdlib extensions |
| `dylibPath` | `std::string` | Absolute path to shared library |
| `linkArgs` | `std::vector<std::string>` | Linker arguments for this plugin |

**Sources:** [codon/dsl/dsl.h:21-39](), [codon/dsl/plugins.cpp:85-92]()

### Extension Points

#### addIRPasses

```cpp
virtual void addIRPasses(ir::transform::PassManager *pm, bool debug)
```

Registers IR optimization passes with the pass manager. Passes are executed during the IR optimization phase before LLVM code generation. The `debug` flag indicates whether the compiler is in debug mode.

**Sources:** [codon/dsl/dsl.h:57-60](), [codon/compiler/compiler.cpp:67]()

#### addLLVMPasses

```cpp
virtual void addLLVMPasses(llvm::PassBuilder *pb, bool debug)
```

Registers LLVM passes with the pass builder. These passes run on LLVM IR after Codon IR has been lowered to LLVM IR.

**Sources:** [codon/dsl/dsl.h:62-65]()

#### getExprKeywords

```cpp
virtual std::vector<ExprKeyword> getExprKeywords()
```

Returns custom expression keywords of the form `keyword <expr>`. Each `ExprKeyword` contains:

| Field | Type | Description |
|-------|------|-------------|
| `keyword` | `std::string` | The keyword string to recognize |
| `callback` | `KeywordCallback` | Function to transform `CustomStmt` to concrete AST node |

The `KeywordCallback` signature is:
```cpp
std::function<ast::Stmt *(ast::TypecheckVisitor *, ast::CustomStmt *)>
```

**Sources:** [codon/dsl/dsl.h:41-47](), [codon/dsl/dsl.h:67-70](), [codon/compiler/compiler.cpp:61-63]()

#### getBlockKeywords

```cpp
virtual std::vector<BlockKeyword> getBlockKeywords()
```

Returns custom block keywords of the form `keyword [<expr>]: <block>`. Each `BlockKeyword` contains:

| Field | Type | Description |
|-------|------|-------------|
| `keyword` | `std::string` | The keyword string to recognize |
| `callback` | `KeywordCallback` | Function to transform `CustomStmt` to concrete AST node |
| `hasExpr` | `bool` | Whether the keyword expects an expression |

**Sources:** [codon/dsl/dsl.h:49-53](), [codon/dsl/dsl.h:72-75](), [codon/compiler/compiler.cpp:64-66]()

---

## Plugin Loading Process

**Plugin Loading Flow**

```mermaid
sequenceDiagram
    participant Comp as "Compiler"
    participant PM as "PluginManager"
    participant FS as "Filesystem"
    participant TOML as "toml::parse_file"
    participant DL as "DynamicLibrary"
    participant DSL as "Plugin DSL"
    
    Comp->>PM: load(path)
    PM->>FS: Check plugin.toml locations
    FS-->>PM: tomlPath
    PM->>TOML: parse_file(tomlPath)
    TOML-->>PM: tml (parsed TOML)
    PM->>PM: Extract [about] and [library] sections
    PM->>PM: semver::range::satisfies(CODON_VERSION, supported)
    alt Version mismatch
        PM-->>Comp: PluginErrorInfo
    end
    PM->>FS: Resolve dylibPath, stdlibPath
    PM->>DL: getPermanentLibrary(dylibPath)
    DL-->>PM: handle
    PM->>DL: handle.getAddressOfSymbol("load")
    DL-->>PM: entry function pointer
    PM->>DSL: (*entry)()
    DSL-->>PM: unique_ptr<DSL>
    PM->>PM: plugins.push_back(Plugin{dsl, info, handle})
    PM-->>Comp: Plugin*
    Comp->>DSL: addIRPasses(pm, debug)
    Comp->>PM: Register keywords and paths
```

**Sources:** [codon/dsl/plugins.cpp:24-128](), [codon/compiler/compiler.cpp:52-72]()

### PluginManager::load Implementation

The `PluginManager::load()` method performs plugin discovery and loading in several steps:

1. **Locate plugin.toml**: Checks the provided path and the default installation directory
2. **Parse TOML**: Uses `toml::parse_file()` to read plugin metadata
3. **Extract metadata**: Reads `[about]` and `[library]` sections into `DSL::Info`
4. **Version validation**: Checks `supported` field against `CODON_VERSION` using semver
5. **Resolve paths**: Constructs absolute paths for `dylibPath`, `stdlibPath`, and `linkArgs`
6. **Load shared library**: Calls `llvm::sys::DynamicLibrary::getPermanentLibrary()`
7. **Get entry point**: Retrieves the `load` function symbol
8. **Instantiate DSL**: Calls the entry function to create the DSL instance
9. **Store plugin**: Adds the plugin to the internal `plugins` vector

If any step fails, an `llvm::Error` containing `error::PluginErrorInfo` is returned.

**Sources:** [codon/dsl/plugins.cpp:24-128]()

### Version Checking

Version compatibility is enforced using the `semver` library. The plugin's `supported` field specifies a semantic version range (e.g., `">=0.19.0 <0.20.0"`). The current Codon version (from `CODON_VERSION_MAJOR`, `CODON_VERSION_MINOR`, `CODON_VERSION_PATCH`) is checked against this range:

```cpp
semver::range::satisfies(
    semver::version(CODON_VERSION_MAJOR, CODON_VERSION_MINOR, CODON_VERSION_PATCH),
    info.supported)
```

**Sources:** [codon/dsl/plugins.cpp:94-105]()

---

## Compiler Integration

The `Compiler` class integrates loaded plugins into the compilation pipeline through the `Compiler::load()` method.

### Compiler::load Implementation

```mermaid
graph TB
    Load["Compiler::load(plugin)"]
    PLMLoad["plm->load(plugin)"]
    CheckErr{"Error?"}
    GetPlugin["plugin = *result"]
    
    AddStdlib["cache->fs->add_search_path(stdlibPath)"]
    
    subgraph "Register Expression Keywords"
        GetExprKW["dsl->getExprKeywords()"]
        RegExpr["cache->customExprStmts[kw.keyword] = kw.callback"]
    end
    
    subgraph "Register Block Keywords"
        GetBlockKW["dsl->getBlockKeywords()"]
        RegBlock["cache->customBlockStmts[kw.keyword] = {hasExpr, callback}"]
    end
    
    AddPasses["dsl->addIRPasses(pm, debug)"]
    TrackLoaded["loadedPlugins.insert(plugin)"]
    Success["return llvm::Error::success()"]
    
    Load --> PLMLoad
    PLMLoad --> CheckErr
    CheckErr -->|Yes| Ret["return err"]
    CheckErr -->|No| GetPlugin
    GetPlugin --> AddStdlib
    AddStdlib --> GetExprKW
    GetExprKW --> RegExpr
    RegExpr --> GetBlockKW
    GetBlockKW --> RegBlock
    RegBlock --> AddPasses
    AddPasses --> TrackLoaded
    TrackLoaded --> Success
```

**Sources:** [codon/compiler/compiler.cpp:52-72]()

### Integration Points

| Integration Point | Code Location | Description |
|-------------------|---------------|-------------|
| Stdlib search path | [codon/compiler/compiler.cpp:58-60]() | Adds plugin's `stdlibPath` to filesystem search paths |
| Expression keywords | [codon/compiler/compiler.cpp:61-63]() | Registers callbacks in `cache->customExprStmts` map |
| Block keywords | [codon/compiler/compiler.cpp:64-66]() | Registers callbacks in `cache->customBlockStmts` map |
| IR passes | [codon/compiler/compiler.cpp:67]() | Calls `addIRPasses()` on the pass manager |
| LLVM passes | [codon/cir/llvm/llvisitor.h]() (via `llvisitor->setPluginManager()`) | Called during LLVM code generation |
| Plugin tracking | [codon/compiler/compiler.cpp:69]() | Stores path in `loadedPlugins` set |

**Sources:** [codon/compiler/compiler.cpp:52-72](), [codon/compiler/compiler.h:33-38]()

### Custom Keyword Processing

Custom keywords are processed during type checking. When the parser encounters a `CustomStmt` node (created for unrecognized keywords), the `TypecheckVisitor` looks up the keyword in the appropriate map and invokes the registered callback:

- **Expression keywords**: Stored in `cache->customExprStmts` (type: `std::unordered_map<std::string, KeywordCallback>`)
- **Block keywords**: Stored in `cache->customBlockStmts` (type: `std::unordered_map<std::string, std::pair<bool, KeywordCallback>>`)

The callback receives the `TypecheckVisitor` instance and the `CustomStmt` node, allowing it to transform the custom syntax into standard AST nodes.

**Sources:** [codon/compiler/compiler.cpp:61-66](), [codon/dsl/dsl.h:41-53]()

---

## Plugin Lifecycle

**Plugin Lifecycle Diagram**

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Discovering: Compiler::load(path)
    Discovering --> Parsing: Found plugin.toml
    Parsing --> Validating: toml::parse_file()
    Validating --> Loading: Version check passed
    Validating --> Error: Version mismatch
    Loading --> Instantiating: DynamicLibrary::getPermanentLibrary()
    Instantiating --> Registered: Entry function called
    Registered --> Active: DSL integrated into Compiler
    Active --> Active: Compilation uses plugin features
    Error --> [*]
    
    note right of Discovering
        Checks provided path and
        default installation location
    end note
    
    note right of Validating
        semver::range::satisfies()
        checks supported version range
    end note
    
    note right of Registered
        - stdlib path added to search paths
        - Keywords registered in cache
        - IR passes registered in pm
    end note
```

**Sources:** [codon/dsl/plugins.cpp:24-128](), [codon/compiler/compiler.cpp:52-72]()

### Plugin State Management

The `Compiler` class maintains a set of loaded plugin paths in the `loadedPlugins` member. The `isPluginLoaded()` method checks if a plugin has already been loaded to prevent duplicate loading:

```cpp
bool Compiler::isPluginLoaded(const std::string &path) const {
  return loadedPlugins.find(path) != loadedPlugins.end();
}
```

**Sources:** [codon/compiler/compiler.h:38](), [codon/compiler/compiler.cpp:75-77]()

### Plugin Persistence

Once loaded via `llvm::sys::DynamicLibrary::getPermanentLibrary()`, plugins remain loaded for the lifetime of the process. The `DynamicLibrary` handle is stored in the `Plugin` structure but cannot be explicitly unloaded due to LLVM's permanent library loading semantics.

**Sources:** [codon/dsl/plugins.cpp:109-115](), [codon/dsl/plugins.h:18-28]()

---

## Error Handling

Plugin loading can fail at multiple points, with errors returned as `llvm::Error` objects containing `error::PluginErrorInfo`:

| Failure Point | Error Condition | Error Message Format |
|---------------|-----------------|----------------------|
| TOML parsing | Invalid TOML syntax | `[toml::parse_file("<path>")] <error>` |
| Version check | Unsupported version | `unsupported version <current> (supported: <range>)` |
| Semver parsing | Invalid version range | `[semver::range::satisfies(..., "<range>")] <error>` |
| Library loading | Missing or invalid .so/.dylib | `[llvm::sys::DynamicLibrary::getPermanentLibrary("<path>", ...)] <error>` |
| Symbol lookup | Missing `load` function | `could not find 'load' in plugin shared library: <path>` |

**Sources:** [codon/dsl/plugins.cpp:17-19](), [codon/dsl/plugins.cpp:43-120]()

---

## Example Plugin Structure

A minimal GPU plugin might have this structure:

```
gpu/
├── plugin.toml
├── libgpu.so
└── stdlib_ext/
    └── gpu.codon
```

**plugin.toml:**
```toml
[about]
name = "gpu"
description = "GPU acceleration support"
version = "0.1.0"
supported = ">=0.19.0 <0.20.0"
url = "https://github.com/example/codon-gpu"

[library]
cpp = "libgpu"
codon = "stdlib_ext"
link = ["-L{root}", "-lgpu"]
```

**libgpu.so** exports:
```cpp
extern "C" std::unique_ptr<DSL> load() {
  return std::make_unique<GPUExtension>();
}
```

**GPUExtension** implements:
- `getExprKeywords()`: Returns `@gpu` decorator
- `addIRPasses()`: Registers GPU kernel transformation passes
- `addLLVMPasses()`: Registers CUDA/ROCm code generation passes

**gpu.codon** provides:
- GPU array types
- Kernel launch primitives
- Device memory management functions

**Sources:** [codon/dsl/plugins.cpp:24-92](), [codon/dsl/dsl.h:16-76]()

---

# Page: Compiler Frontend

# Compiler Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/expr.cpp](codon/parser/ast/expr.cpp)
- [codon/parser/ast/expr.h](codon/parser/ast/expr.h)
- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/parser/simplify_stmt.codon](test/parser/simplify_stmt.codon)
- [test/parser/typecheck_stmt.codon](test/parser/typecheck_stmt.codon)
- [test/parser/types.codon](test/parser/types.codon)

</details>



The Compiler Frontend in Codon is responsible for transforming source code into a well-typed Abstract Syntax Tree (AST). It consists of three main components: the PEG Parser, the AST definitions, and the TypecheckVisitor. This page provides an overview of how these components work together to parse, represent, and validate Codon code before it's passed to the [Compiler Middle-end](#4) for further processing.

## Overview and Architecture

The Compiler Frontend serves as the entry point for the Codon compilation pipeline, handling the initial processing of source code. It transforms raw text into a structured representation that can be optimized and eventually translated into machine code.

```mermaid
flowchart TD
    subgraph "Compiler Frontend"
        direction LR
        SourceCode["Source Code"] --> PEGParser["PEG Parser"]
        PEGParser --> AST["Abstract Syntax Tree"]
        AST --> SimplifyVisitor["SimplifyVisitor"]
        SimplifyVisitor --> |"Simplified AST"| TypecheckVisitor["TypecheckVisitor"]
        TypecheckVisitor --> |"Typed AST"| MiddleEnd["Compiler Middle-end"]
    end
    
    class SourceCode,PEGParser,AST,SimplifyVisitor,TypecheckVisitor,MiddleEnd node
```

Sources: [codon/parser/peg/peg.cpp:93-107](), [codon/parser/visitors/typecheck/typecheck.h:40-41]()

## Parsing Process

The parsing process transforms Codon source code into an AST. The parser is implemented using a PEG (Parsing Expression Grammar) library.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Cache as "Cache"
    participant PEGParser as "PEG Parser"
    participant AST as "AST Construction"
    
    User->>Cache: parseFile(file)
    Cache->>PEGParser: initParser()
    Note over PEGParser: Initialize grammar rules
    Cache->>PEGParser: parseCode(cache, file, code)
    PEGParser->>AST: Apply grammar actions
    AST->>Cache: Return AST root (StmtPtr)
    Cache->>User: Return parsed AST
```

The parser is initialized with a set of grammar rules and semantic actions that define how to construct AST nodes from recognized language constructs.

Sources: [codon/parser/peg/peg.cpp:21-53](), [codon/parser/peg/peg.cpp:93-132]()

### Key Parser Functions

The parser provides several functions to handle different parsing scenarios:

| Function | Purpose |
|----------|---------|
| `parseCode` | Parses a string of code into an AST |
| `parseFile` | Reads and parses an entire file |
| `parseExpr` | Parses an expression string (used for f-strings) |
| `parseOpenMP` | Parses OpenMP pragma directives |

Sources: [codon/parser/peg/peg.cpp:93-168]()

## Abstract Syntax Tree

The Abstract Syntax Tree (AST) is the core data structure of the Compiler Frontend. It represents the structure and semantics of the source code in a form that can be easily processed by later stages of compilation.

### AST Node Hierarchy

```mermaid
classDiagram
    Expr <|-- NoneExpr
    Expr <|-- BoolExpr
    Expr <|-- IntExpr
    Expr <|-- FloatExpr
    Expr <|-- StringExpr
    Expr <|-- IdExpr
    Expr <|-- CollectionExpr
    CollectionExpr <|-- TupleExpr
    CollectionExpr <|-- ListExpr
    CollectionExpr <|-- SetExpr
    CollectionExpr <|-- DictExpr
    Expr <|-- OperatorExpr
    OperatorExpr <|-- UnaryExpr
    OperatorExpr <|-- BinaryExpr
    OperatorExpr <|-- PipeExpr
    Expr <|-- AccessExpr
    AccessExpr <|-- IndexExpr
    AccessExpr <|-- DotExpr
    Expr <|-- FunctionExpr
    FunctionExpr <|-- CallExpr
    FunctionExpr <|-- LambdaExpr
    
    class Expr {
        +TypePtr type
        +bool isTypeExpr
        +StaticValue staticValue
        +bool done
        +int attributes
        +toString()
        +validate()
        +clone()
        +accept(ASTVisitor&)
    }
    
    class CollectionExpr {
        +vector~ExprPtr~ items
    }
    
    class OperatorExpr {
        +string op
    }
    
    class AccessExpr {
        +ExprPtr expr
    }
    
    class FunctionExpr {
        +ExprPtr expr
    }
```

Sources: [codon/parser/ast/expr.h:58-145](), [codon/parser/ast/expr.cpp:28-47]()

### Expression Types

The AST includes a wide variety of expression types to represent different language constructs:

| Expression Type | Description | 
|----------------|-------------|
| `NoneExpr` | Represents `None` values |
| `BoolExpr` | Boolean literals (`True`, `False`) |
| `IntExpr` | Integer literals with optional suffixes |
| `FloatExpr` | Floating-point literals |
| `StringExpr` | String literals with optional prefixes |
| `IdExpr` | Identifiers (variable names) |
| `TupleExpr` | Tuple expressions `(a, b, c)` |
| `ListExpr` | List expressions `[a, b, c]` |
| `SetExpr` | Set expressions `{a, b, c}` |
| `DictExpr` | Dictionary expressions `{a: 1, b: 2}` |
| `UnaryExpr` | Unary operations like `-a` or `not b` |
| `BinaryExpr` | Binary operations like `a + b` or `c == d` |
| `PipeExpr` | Pipe expressions like `a \|> b \|> c` |
| `IndexExpr` | Index access expressions like `a[i]` |
| `DotExpr` | Attribute access expressions like `a.b` |
| `CallExpr` | Function call expressions like `f(a, b)` |
| `LambdaExpr` | Lambda expressions like `lambda x: x + 1` |

Each expression type implements the `Expr` interface and provides specific functionality related to its type.

Sources: [codon/parser/ast/expr.h:172-654](), [codon/parser/ast/expr.cpp:108-521]()

### Static Analysis Support

The AST nodes include support for static analysis through features like:

1. **Type information**: Each expression stores its inferred type (`types::TypePtr type`)
2. **Static value tracking**: For expressions that can be evaluated at compile time (`StaticValue staticValue`)
3. **Attributes**: Flags that indicate special properties of expressions (`int attributes`)

Sources: [codon/parser/ast/expr.h:58-87](), [codon/parser/ast/expr.cpp:39-74]()

## Type Checking

The type checking phase is handled by the `TypecheckVisitor`, which visits each node in the AST, infers types, performs type-guided transformations, and validates type correctness.

```mermaid
flowchart TD
    subgraph "Type Checking Process"
        AST["Untyped AST"] --> TV["TypecheckVisitor"]
        TV --> |"Visit Nodes"| Type["Type Inference"]
        Type --> |"For each node"| Check["Type Validation"]
        Check --> |"If needed"| Transform["Type-guided Transformation"]
        Transform --> TypedAST["Typed AST"]
    end
    
    class AST,TV,Type,Check,Transform,TypedAST node
```

Sources: [codon/parser/visitors/typecheck/typecheck.h:20-26]()

### Type Inference Strategy

The type checker implements a sophisticated type inference algorithm that:

1. Infers types for expressions based on their structure and context
2. Propagates type information up and down the AST
3. Resolves generic types based on usage
4. Unifies types when necessary (e.g., in conditional expressions)

```mermaid
sequenceDiagram
    participant TC as "TypecheckVisitor"
    participant Expr as "Expression"
    participant Type as "Type System"
    
    TC->>Expr: transform(expr)
    Expr->>TC: accept(visitor)
    TC->>Type: Infer type
    Type-->>TC: Return inferred type
    TC->>Expr: setType(inferredType)
    TC->>Expr: Apply transformations
    Expr-->>TC: Return transformed expr
```

Sources: [codon/parser/visitors/typecheck/typecheck.h:47-62](), [codon/parser/visitors/typecheck/typecheck.h:198-205]()

### Type Checking Capabilities

The TypecheckVisitor has specialized handling for different language constructs:

| Feature | Handling |
|---------|----------|
| Literals | Direct type assignment |
| Collections | Element type inference and homogenization |
| Operators | Operator overload resolution |
| Function calls | Argument matching and generic instantiation |
| Generics | Type parameter inference and specialization |
| Static expressions | Compile-time evaluation |

Sources: [codon/parser/visitors/typecheck/typecheck.h:69-196]()

## Integration with Other Components

The Compiler Frontend communicates with other parts of the Codon compiler through well-defined interfaces:

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        direction TB
        Source["Source Code"] --> Frontend["Compiler Frontend"]
        Frontend --> |"Typed AST"| MiddleEnd["Compiler Middle-end"]
        MiddleEnd --> |"Codon IR"| Backend["Compiler Backend"]
        Backend --> |"LLVM IR"| LLVM["LLVM Processing"]
        LLVM --> |"Binary"| Output["Executable"]
    end
    
    subgraph "Frontend Components"
        Parser["PEG Parser"] --> ASTNodes["AST Nodes"]
        ASTNodes --> TypeChecker["Type Checker"]
    end
    
    subgraph "Support Systems"
        Cache["Cache"] -.-> Parser
        Cache -.-> TypeChecker
        TypeSystem["Type System"] -.-> TypeChecker
    end
    
    Frontend --- Frontend Components
    
    class Source,Frontend,MiddleEnd,Backend,LLVM,Output,Parser,ASTNodes,TypeChecker,Cache,TypeSystem node
```

The frontend leverages a cache system to store parsed ASTs, type information, and other intermediate results to improve compilation performance across multiple runs.

Sources: [codon/parser/visitors/typecheck/typecheck.h:40-41]()

## Visitor Pattern Implementation

The Compiler Frontend heavily relies on the visitor pattern to process AST nodes. This pattern allows different operations to be performed on the AST without modifying the node classes themselves.

```mermaid
classDiagram
    class ASTVisitor {
        +visit(NoneExpr*)
        +visit(BoolExpr*)
        +visit(IntExpr*)
        +visit(StringExpr*)
        +visit(IdExpr*)
        +visit(CallExpr*)
        +...()
    }
    
    class TypecheckVisitor {
        -TypeContext ctx
        -vector~StmtPtr~ prependStmts
        -ExprPtr resultExpr
        -StmtPtr resultStmt
        +transform(ExprPtr&)
        +transform(StmtPtr&)
        +transformType(ExprPtr&)
    }
    
    class Expr {
        +accept(ASTVisitor&)
    }
    
    class NoneExpr {
        +accept(ASTVisitor&)
    }
    
    class CallExpr {
        +accept(ASTVisitor&)
    }
    
    ASTVisitor <|-- TypecheckVisitor
    Expr <|-- NoneExpr
    Expr <|-- CallExpr
```

Each AST node implements an `accept` method that takes a visitor, and each visitor implements `visit` methods for each node type. This allows visitors like `TypecheckVisitor` to handle each node type appropriately.

Sources: [codon/parser/ast/expr.cpp:20-22](), [codon/parser/visitors/typecheck/typecheck.h:20-26]()

## Conclusion

The Compiler Frontend is a critical component of the Codon compiler, responsible for transforming source code into a well-typed Abstract Syntax Tree. Through its three main components—the PEG Parser, AST definitions, and TypecheckVisitor—it provides a solid foundation for the later stages of compilation.

The frontend's design follows established compiler engineering principles, using the visitor pattern to separate operations from data structures and implementing a robust type system that supports advanced features like generics, overloading, and static evaluation.

---

# Page: AST Structure

# AST Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/expr.cpp](codon/parser/ast/expr.cpp)
- [codon/parser/ast/expr.h](codon/parser/ast/expr.h)
- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)
- [test/parser/simplify_stmt.codon](test/parser/simplify_stmt.codon)
- [test/parser/typecheck_stmt.codon](test/parser/typecheck_stmt.codon)
- [test/parser/types.codon](test/parser/types.codon)

</details>



This document describes the Abstract Syntax Tree (AST) structure in the Codon compiler, including the base node types, the visitor pattern implementation, and how AST nodes are organized. The AST is the core data structure of the compiler frontend that represents the syntactic structure of Codon code after parsing.

The AST consists of two main node hierarchies: expressions (`Expr`) and statements (`Stmt`). Both inherit from a common base class (`ASTNode`) and use the visitor pattern for traversal and transformation. For detailed information about specific expression types, see [Expression Nodes](#4.1.1). For statement types, see [Statement Nodes](#4.1.2).

## AST Node Hierarchy

The AST has a three-level hierarchy with `ASTNode` as the root, and `Expr` and `Stmt` as the two main branches.

**Diagram: AST Node Class Hierarchy**
```mermaid
classDiagram
    class "ASTNode" {
        +Cache* cache
        +SrcInfo srcInfo
        +Attributes attributes
        +std::string toString(int indent)
        +ASTNode* clone(bool clean)
        +void accept(ASTVisitor&)
    }
    
    class "Expr" {
        +types::TypePtr type
        +bool done
        +Expr* origExpr
        +types::Type* getType()
        +void setType(types::TypePtr)
        +bool isDone()
        +void setDone()
        +types::ClassType* getClassType()
    }
    
    class "Stmt" {
        +bool done
        +bool isDone()
        +void setDone()
        +Stmt* firstInBlock()
    }
    
    "ASTNode" <|-- "Expr"
    "ASTNode" <|-- "Stmt"
```

### ASTNode Base Class

All AST nodes inherit from `ASTNode`, which provides:

| Member | Description |
|--------|-------------|
| `cache` | Pointer to the `Cache` object for creating new nodes |
| `srcInfo` | Source location information (file, line, column) |
| `attributes` | Generic attribute storage using the attribute system |
| `toString()` | S-expression string representation |
| `clone()` | Deep copy with optional cleaning |
| `accept()` | Visitor pattern entry point |

Sources: [codon/parser/ast/node.h:15-45]()

### Expression Base Class

The `Expr` class extends `ASTNode` and adds expression-specific functionality:

| Member | Description |
|--------|-------------|
| `type` | The inferred type of the expression (set during type checking) |
| `done` | Flag indicating if type inference is complete |
| `origExpr` | Pointer to the original expression before transformation |

Key methods include:
- `getType()` / `setType()` - Type access
- `getClassType()` - Convenience method to get `ClassType` if applicable
- `isDone()` / `setDone()` - Type checking completion status

Sources: [codon/parser/ast/expr.h:38-72](), [codon/parser/ast/expr.cpp:32-49]()

### Statement Base Class

The `Stmt` class extends `ASTNode` and provides statement-specific functionality:

| Member | Description |
|--------|-------------|
| `done` | Flag indicating if type checking is complete for this statement |

Key methods include:
- `isDone()` / `setDone()` - Type checking completion status
- `firstInBlock()` - Returns the first statement in a suite (for control flow analysis)

Sources: [codon/parser/ast/stmt.h:36-59](), [codon/parser/ast/stmt.cpp:24-31]()

## Helper Structures

The AST includes several helper structures used by expression and statement nodes.

### Param Structure

The `Param` structure represents function parameters and generic type parameters:

**Diagram: Param Structure**
```mermaid
classDiagram
    class "Param" {
        +std::string name
        +Expr* type
        +Expr* defaultValue
        +enum status
        +bool isValue()
        +bool isGeneric()
        +bool isHiddenGeneric()
        +Param clone(bool clean)
    }
```

Parameters have three status values:
- `Value` - Normal value parameter
- `Generic` - Generic type parameter (e.g., `T` in `def foo[T](x: T)`)
- `HiddenGeneric` - Implicitly generic parameter

Sources: [codon/parser/ast/expr.h:75-101](), [codon/parser/ast/expr.cpp:51-81]()

### CallArg Structure

The `CallArg` structure represents arguments in function calls:

```mermaid
classDiagram
    class "CallArg" {
        +std::string name
        +Expr* value
        +CallArg clone(bool clean)
    }
```

Call arguments can be:
- Positional: `CallArg("", expr)` 
- Named: `CallArg("name", expr)`

Sources: [codon/parser/ast/expr.h:442-456](), [codon/parser/ast/expr.cpp:408-419]()

## Expression and Statement Node Types

The AST defines two main categories of nodes: expressions and statements. This section provides an overview of the categories; detailed information about each node type is available in the child pages.

### Expression Node Categories

**Diagram: Expression Node Categories**
```mermaid
graph TB
    "Expr"["Expr Base"]
    
    "Literals"["Literals"]
    "Containers"["Containers"]
    "Operations"["Operations"]
    "Access"["Access"]
    "Control"["Control Flow"]
    "Functions"["Functions"]
    "Special"["Special"]
    
    "Expr" --> "Literals"
    "Expr" --> "Containers"
    "Expr" --> "Operations"
    "Expr" --> "Access"
    "Expr" --> "Control"
    "Expr" --> "Functions"
    "Expr" --> "Special"
    
    "Literals" --> "NoneExpr"
    "Literals" --> "BoolExpr"
    "Literals" --> "IntExpr"
    "Literals" --> "FloatExpr"
    "Literals" --> "StringExpr"
    
    "Containers" --> "TupleExpr"
    "Containers" --> "ListExpr"
    "Containers" --> "SetExpr"
    "Containers" --> "DictExpr"
    
    "Operations" --> "UnaryExpr"
    "Operations" --> "BinaryExpr"
    "Operations" --> "ChainBinaryExpr"
    "Operations" --> "PipeExpr"
    
    "Access" --> "IdExpr"
    "Access" --> "DotExpr"
    "Access" --> "IndexExpr"
    
    "Control" --> "IfExpr"
    "Control" --> "GeneratorExpr"
    
    "Functions" --> "CallExpr"
    "Functions" --> "LambdaExpr"
    "Functions" --> "StarExpr"
    "Functions" --> "KeywordStarExpr"
    
    "Special" --> "EllipsisExpr"
    "Special" --> "SliceExpr"
    "Special" --> "YieldExpr"
    "Special" --> "AssignExpr"
    "Special" --> "RangeExpr"
    "Special" --> "StmtExpr"
    "Special" --> "InstantiateExpr"
```

Expression nodes represent values and computations. Common categories include:

| Category | Examples | Purpose |
|----------|----------|---------|
| Literals | `NoneExpr`, `BoolExpr`, `IntExpr`, `FloatExpr`, `StringExpr` | Constant values |
| Containers | `TupleExpr`, `ListExpr`, `SetExpr`, `DictExpr` | Collection literals |
| Operations | `UnaryExpr`, `BinaryExpr`, `PipeExpr` | Arithmetic and logical operations |
| Access | `IdExpr`, `DotExpr`, `IndexExpr` | Variable and member access |
| Control Flow | `IfExpr`, `GeneratorExpr` | Conditional expressions and comprehensions |
| Functions | `CallExpr`, `LambdaExpr` | Function invocation and definition |
| Special | `SliceExpr`, `StmtExpr`, `InstantiateExpr` | Special-purpose constructs |

For detailed documentation of each expression type, see [Expression Nodes](#4.1.1).

Sources: [codon/parser/ast/expr.h:105-631]()

### Statement Node Categories

**Diagram: Statement Node Categories**
```mermaid
graph TB
    "Stmt"["Stmt Base"]
    
    "Simple"["Simple Statements"]
    "Compound"["Compound Statements"]
    "Control"["Control Flow"]
    "Definition"["Definitions"]
    "Exception"["Exception Handling"]
    
    "Stmt" --> "Simple"
    "Stmt" --> "Compound"
    "Stmt" --> "Control"
    "Stmt" --> "Definition"
    "Stmt" --> "Exception"
    
    "Simple" --> "ExprStmt"
    "Simple" --> "AssignStmt"
    "Simple" --> "DelStmt"
    "Simple" --> "PrintStmt"
    "Simple" --> "ReturnStmt"
    "Simple" --> "YieldStmt"
    "Simple" --> "AssertStmt"
    "Simple" --> "BreakStmt"
    "Simple" --> "ContinueStmt"
    
    "Compound" --> "SuiteStmt"
    "Compound" --> "WithStmt"
    "Compound" --> "ImportStmt"
    
    "Control" --> "IfStmt"
    "Control" --> "WhileStmt"
    "Control" --> "ForStmt"
    "Control" --> "MatchStmt"
    
    "Definition" --> "FunctionStmt"
    "Definition" --> "ClassStmt"
    "Definition" --> "GlobalStmt"
    
    "Exception" --> "TryStmt"
    "Exception" --> "ExceptStmt"
    "Exception" --> "ThrowStmt"
```

Statement nodes represent program logic and structure. Common categories include:

| Category | Examples | Purpose |
|----------|----------|---------|
| Simple | `ExprStmt`, `AssignStmt`, `ReturnStmt` | Single-line statements |
| Compound | `SuiteStmt`, `WithStmt` | Statement blocks and context managers |
| Control Flow | `IfStmt`, `WhileStmt`, `ForStmt`, `MatchStmt` | Loops and conditionals |
| Definitions | `FunctionStmt`, `ClassStmt` | Function and class definitions |
| Exception Handling | `TryStmt`, `ExceptStmt`, `ThrowStmt` | Error handling constructs |

For detailed documentation of each statement type, see [Statement Nodes](#4.1.2).

Sources: [codon/parser/ast/stmt.h:63-675]()

## Visitor Pattern Implementation

The AST uses the visitor pattern to traverse and transform nodes. This enables the compiler to perform various operations (type checking, simplification, translation) without modifying the AST node classes themselves.

### Visitor Architecture

**Diagram: Visitor Pattern Flow**
```mermaid
sequenceDiagram
    participant "Client"
    participant "ASTVisitor"
    participant "ASTNode"
    
    "Client"->>"ASTVisitor": transform(node)
    "ASTVisitor"->>"ASTNode": node->accept(*this)
    "ASTNode"->>"ASTVisitor": visitor.visit(this)
    "ASTVisitor"->>  "ASTVisitor": process node
    "ASTVisitor"->>"Client": return result
```

The visitor pattern is implemented through three components:

1. **Base Visitor (`ASTVisitor`)** - Defines `visit()` methods for each node type
2. **Node Accept Method** - Each node implements `accept(ASTVisitor&)` 
3. **Visitor Implementations** - Concrete visitors that process nodes

Sources: [codon/parser/visitors/visitor.h:13-85]()

### Base Visitor Interface

The `ASTVisitor` base class defines virtual `visit()` methods for all expression and statement types:

**Diagram: ASTVisitor Interface**
```mermaid
classDiagram
    class "ASTVisitor" {
        +visit(NoneExpr*)
        +visit(BoolExpr*)
        +visit(IntExpr*)
        +visit(CallExpr*)
        +visit(IfStmt*)
        +visit(ForStmt*)
        +visit(FunctionStmt*)
        +...40+ more visit methods
        #defaultVisit(Expr*)
        #defaultVisit(Stmt*)
    }
```

Each `visit()` method by default calls `defaultVisit()`, which can be overridden by subclasses to provide default behavior for unhandled node types.

Sources: [codon/parser/visitors/visitor.h:17-85]()

### Accept Method Implementation

Each AST node class implements the `accept()` method using the `ACCEPT_IMPL` macro:

```cpp
#define ACCEPT_IMPL(T, X)                                                              \
  ASTNode *T::clone(bool c) const { return cache->N<T>(*this, c); }                    \
  void T::accept(X &visitor) { visitor.visit(this); }                                  \
  const char T::NodeId = 0;
```

This macro generates three things:
1. A `clone()` method for deep copying
2. An `accept()` method that calls the visitor's type-specific `visit()` method
3. A unique `NodeId` for runtime type identification

Sources: [codon/parser/ast/expr.cpp:22-25](), [codon/parser/ast/stmt.cpp:14-17]()

### Callback Visitor Templates

The AST provides template-based callback visitors for type-safe transformations:

**Diagram: Callback Visitor Types**
```mermaid
classDiagram
    class "CallbackASTVisitor~TE, TS~" {
        +TE transform(Expr*)
        +TS transform(Stmt*)
        +visit() methods...
    }
    
    class "ReplacingCallbackASTVisitor" {
        +Expr* transform(Expr*)
        +Stmt* transform(Stmt*)
        +visit() methods modify in place
    }
    
    "ASTVisitor" <|-- "CallbackASTVisitor~TE, TS~"
    "CallbackASTVisitor~Expr*, Stmt*~" <|-- "ReplacingCallbackASTVisitor"
```

Two main callback visitor types:

| Visitor Type | Purpose | Transform Signature |
|--------------|---------|-------------------|
| `CallbackASTVisitor<TE, TS>` | Generic transformation with custom return types | `TE transform(Expr*)`, `TS transform(Stmt*)` |
| `ReplacingCallbackASTVisitor` | In-place AST modification | `Expr* transform(Expr*)`, `Stmt* transform(Stmt*)` |

The callback visitors automatically traverse child nodes and can be easily extended to implement custom transformations.

Sources: [codon/parser/visitors/visitor.h:94-509]()

### Example: FormatVisitor

The `FormatVisitor` demonstrates visitor pattern usage for converting AST to formatted strings:

```mermaid
classDiagram
    class "FormatVisitor" {
        +string transform(Expr*)
        +string transform(Stmt*)
        +visit(IntExpr*) "converts to '42'"
        +visit(BinaryExpr*) "converts to '(a + b)'"
        +visit(IfStmt*) "converts to 'if x:...'"
    }
    
    "CallbackASTVisitor~string, string~" <|-- "FormatVisitor"
```

The `FormatVisitor` produces human-readable string representations of AST nodes, used for debugging and pretty-printing.

Sources: [codon/parser/visitors/format/format.h:17-139](), [codon/parser/visitors/format/format.cpp:47-452]()

## AST in the Compilation Pipeline

The AST is a central component in the Codon compiler frontend:

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        source["Source Code"]
        parser["Parser"]
        ast["AST"]
        simplify["SimplifyVisitor"]
        typecheck["TypecheckVisitor"]
        translate["TranslateVisitor"]
        ir["Codon IR"]
        
        source --> parser
        parser --> ast
        ast --> simplify
        simplify --> ast
        ast --> typecheck
        typecheck --> ast
        ast --> translate
        translate --> ir
    end
```

1. The parser converts source code into an AST
2. The AST is processed by various visitors:
   - `SimplifyVisitor`: Simplifies and normalizes the AST
   - `TypecheckVisitor`: Performs type checking and inference
   - `TranslateVisitor`: Translates the AST to Codon IR

Sources: [codon/parser/ast/expr.h](), [codon/parser/ast/expr.cpp]()

---

# Page: Expression Nodes

# Expression Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/expr.cpp](codon/parser/ast/expr.cpp)
- [codon/parser/ast/expr.h](codon/parser/ast/expr.h)
- [test/parser/simplify_stmt.codon](test/parser/simplify_stmt.codon)
- [test/parser/typecheck_stmt.codon](test/parser/typecheck_stmt.codon)
- [test/parser/types.codon](test/parser/types.codon)

</details>



## Purpose and Scope

This document details the expression node types that form the Abstract Syntax Tree (AST) in the Codon compiler frontend. Expression nodes represent all value-producing constructs in Codon source code, from simple literals to complex operators and function calls. Each expression node type is defined as a C++ class that inherits from the base `Expr` class and implements the visitor pattern for processing by various compiler passes.

For information about statement nodes, see [Statement Nodes](#4.1.2). For details on how these nodes are processed during type checking, see [Expression and Statement Type Checking](#4.4.1). For AST-to-IR translation, see [AST to IR Translation](#5.1).

---

## Base Expression Class

### Expr Base Class Structure

The `Expr` class is the base class for all expression nodes in the AST. It provides common functionality including type information, completion status, and cloning support.

```mermaid
classDiagram
    class ASTNode {
        +SrcInfo srcInfo
        +Cache* cache
    }
    
    class Expr {
        -TypePtr type
        -bool done
        -Expr* origExpr
        +getType() Type*
        +setType(TypePtr)
        +isDone() bool
        +setDone()
        +getOrigExpr() Expr*
        +setOrigExpr(Expr*)
        +wrapType(string) string
    }
    
    ASTNode <|-- Expr
    
    note for Expr "Base class for all expression nodes\nProvides type tracking and visitor support"
```

**Sources:** [codon/parser/ast/expr.h:38-72](), [codon/parser/ast/expr.cpp:32-49]()

#### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `type` | `types::TypePtr` | The inferred type of the expression (nullptr until type checking) |
| `done` | `bool` | Flag indicating whether all types in the expression are fully inferred |
| `origExpr` | `Expr*` | Pointer to the original expression before transformations |

The `done` flag is set to `true` when the type-checking procedure successfully infers all types in the expression. The `origExpr` field preserves the original AST node before any transformations, which is useful for error reporting.

**Sources:** [codon/parser/ast/expr.h:65-71](), [codon/parser/ast/expr.cpp:32-49]()

---

## Param Helper Class

The `Param` class represents function signature parameters, including their names, types, default values, and generic status.

```mermaid
classDiagram
    class Param {
        +string name
        +Expr* type
        +Expr* defaultValue
        +enum status
        +getName() string
        +getType() Expr*
        +getDefault() Expr*
        +isValue() bool
        +isGeneric() bool
        +isHiddenGeneric() bool
        +getNameWithStars() pair~int,string~
    }
    
    class ParamStatus {
        <<enumeration>>
        Value
        Generic
        HiddenGeneric
    }
    
    Param --> ParamStatus
    
    note for Param "Used for function parameters\nSupports generic type parameters"
```

**Sources:** [codon/parser/ast/expr.h:75-101](), [codon/parser/ast/expr.cpp:51-81]()

### Parameter Status

The `status` field determines how the parameter is treated:

- **Value** (0): Regular function parameter
- **Generic** (1): Generic type parameter (e.g., `T` in `def foo[T](x: T)`)
- **HiddenGeneric** (2): Implicitly generic parameter (detected from type annotations)

The constructor at [codon/parser/ast/expr.cpp:51-60]() automatically detects generic parameters by checking if the type expression matches `Type`, `Trait`, or `Static[T]`/`Literal[T]` patterns.

**Sources:** [codon/parser/ast/expr.h:79-95](), [codon/parser/ast/expr.cpp:51-60]()

---

## Literal Expression Nodes

### Literal Node Hierarchy

```mermaid
graph TB
    Expr["Expr (base)"]
    
    subgraph "Literal Expressions"
        NoneExpr["NoneExpr<br/>None values"]
        BoolExpr["BoolExpr<br/>True/False"]
        IntExpr["IntExpr<br/>Integer literals<br/>with optional suffix"]
        FloatExpr["FloatExpr<br/>Float literals<br/>with optional suffix"]
        StringExpr["StringExpr<br/>String literals<br/>with prefix support"]
    end
    
    Expr --> NoneExpr
    Expr --> BoolExpr
    Expr --> IntExpr
    Expr --> FloatExpr
    Expr --> StringExpr
    
    note1["Examples:<br/>None, True, 42,<br/>3.14, 'hello'"]
```

**Sources:** [codon/parser/ast/expr.h:103-215]()

### NoneExpr

Represents the `None` literal value. This is the simplest expression node with no additional fields.

**Sources:** [codon/parser/ast/expr.h:105-110](), [codon/parser/ast/expr.cpp:83-85]()

### BoolExpr

Represents boolean literals (`True` or `False`). Stores the boolean value internally.

```mermaid
classDiagram
    class BoolExpr {
        -bool value
        +getValue() bool
    }
```

**Sources:** [codon/parser/ast/expr.h:114-124](), [codon/parser/ast/expr.cpp:87-93]()

### IntExpr

Represents integer literals with optional suffixes (e.g., `123u`, `0b1010`). Supports binary, octal, decimal, and hexadecimal formats.

```mermaid
classDiagram
    class IntExpr {
        -string value
        -string suffix
        -optional~int64_t~ intValue
        +getValue() int64_t
        +hasStoredValue() bool
        +getRawData() pair~string,string~
    }
    
    note for IntExpr "Parses integers on construction\nSupports suffixes like 'u'\nHandles underscores in literals"
```

The `value` field stores the raw string representation (with underscores removed). The `intValue` field stores the parsed 64-bit integer value if it fits, otherwise it remains empty for large integers that require arbitrary precision handling during type checking.

**Sources:** [codon/parser/ast/expr.h:130-148](), [codon/parser/ast/expr.cpp:95-125]()

### FloatExpr

Represents floating-point literals with optional suffixes. Uses the fast_float library for efficient parsing.

```mermaid
classDiagram
    class FloatExpr {
        -string value
        -string suffix
        -optional~double~ floatValue
        +getValue() double
        +hasStoredValue() bool
        +getRawData() pair~string,string~
    }
    
    note for FloatExpr "Uses fast_float for parsing\nSupports scientific notation\nHandles suffixes for precision"
```

**Sources:** [codon/parser/ast/expr.h:154-172](), [codon/parser/ast/expr.cpp:127-157]()

### StringExpr

Represents string literals with support for prefixes (e.g., `s'ACGT'`), f-strings, and string concatenation. Complex structure for handling formatted strings.

```mermaid
classDiagram
    class StringExpr {
        -vector~String~ strings
        +getValue() string
        +isSimple() bool
    }
    
    class String {
        +string value
        +string prefix
        +Expr* expr
        +FormatSpec format
    }
    
    class FormatSpec {
        +string text
        +string conversion
        +string spec
    }
    
    StringExpr --> String
    String --> FormatSpec
    
    note for StringExpr "Supports f-strings and prefixes\nHandles string concatenation\nStores format specifications"
```

The `strings` vector can contain multiple string segments for concatenation and f-string interpolation. Each `String` can have an optional `expr` for f-string expressions and a `FormatSpec` for format specifications.

**Sources:** [codon/parser/ast/expr.h:177-215](), [codon/parser/ast/expr.cpp:159-183]()

---

## Identifier and Collection Nodes

### IdExpr

Represents identifier references to variables, functions, classes, or other named entities.

```mermaid
classDiagram
    class IdExpr {
        -string value
        +getValue() string
        -setValue(string)
    }
    
    note for IdExpr "Resolved during scoping phase\nCan refer to variables, functions, or types"
```

The `setValue` method is private and only accessible to `ScopingVisitor`, which resolves identifiers to their canonical names.

**Sources:** [codon/parser/ast/expr.h:218-232](), [codon/parser/ast/expr.cpp:185-190]()

### Collection Expression Nodes

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Collection Nodes"
        TupleExpr["TupleExpr<br/>(1, 2, 3)"]
        ListExpr["ListExpr<br/>[1, 2, 3]"]
        SetExpr["SetExpr<br/>{1, 2, 3}"]
        DictExpr["DictExpr<br/>{'a': 1, 'b': 2}"]
    end
    
    Items["Items&lt;Expr*&gt;<br/>mixin"]
    
    Expr --> TupleExpr
    Expr --> ListExpr
    Expr --> SetExpr
    Expr --> DictExpr
    
    TupleExpr -.implements.-> Items
    ListExpr -.implements.-> Items
    SetExpr -.implements.-> Items
    DictExpr -.implements.-> Items
    
    note1["All collection nodes inherit from Items<br/>which provides iteration over elements"]
```

**Sources:** [codon/parser/ast/expr.h:264-297]()

All collection nodes inherit from the `Items<Expr*>` mixin, which provides container functionality (iteration, indexing, size) for the vector of expression items. The `DictExpr` stores key-value pairs as `TupleExpr` nodes with exactly two elements.

**Sources:** [codon/parser/ast/expr.cpp:206-241]()

---

## Unpacking and Generator Expressions

### Star Expression Nodes

```mermaid
classDiagram
    class StarExpr {
        -Expr* expr
        +getExpr() Expr*
    }
    
    class KeywordStarExpr {
        -Expr* expr
        +getExpr() Expr*
    }
    
    note for StarExpr "Used for unpacking: *args"
    note for KeywordStarExpr "Used for keyword unpacking: **kwargs"
```

**Sources:** [codon/parser/ast/expr.h:236-260](), [codon/parser/ast/expr.cpp:192-204]()

### GeneratorExpr

Represents generator expressions and comprehensions (list, set, dict, tuple). Contains a complex nested structure of for-loops and if-statements.

```mermaid
classDiagram
    class GeneratorExpr {
        -GeneratorKind kind
        -Stmt* loops
        +loopCount() int
        +getFinalSuite() Stmt*
        +getFinalExpr() Expr*
        -getFinalStmt() Stmt**
        -setFinalExpr(Expr*)
        -setFinalStmt(Stmt*)
    }
    
    class GeneratorKind {
        <<enumeration>>
        Generator
        ListGenerator
        SetGenerator
        TupleGenerator
        DictGenerator
    }
    
    GeneratorExpr --> GeneratorKind
    
    note for GeneratorExpr "Nested structure:<br/>ForStmt -> IfStmt -> ForStmt -> ...<br/>-> SuiteStmt(ExprStmt)"
```

The `loops` field contains a nested chain of `ForStmt` and `IfStmt` nodes, with the final expression stored in an `ExprStmt` at the deepest level. The constructor at [codon/parser/ast/expr.cpp:243-259]() builds this nested structure from a flat vector of loop/condition statements.

**Key Methods:**
- `loopCount()`: Counts the number of for-loops and if-conditions
- `getFinalExpr()`: Retrieves the expression being generated
- `formCompleteStmt()`: Constructs the nested statement structure

**Sources:** [codon/parser/ast/expr.h:302-334](), [codon/parser/ast/expr.cpp:243-330]()

---

## Operator Expression Nodes

### Operator Node Types

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Operator Expressions"
        UnaryExpr["UnaryExpr<br/>-x, not y"]
        BinaryExpr["BinaryExpr<br/>x + y, a and b"]
        ChainBinaryExpr["ChainBinaryExpr<br/>1 &lt; x &lt;= 10"]
        PipeExpr["PipeExpr<br/>a |> b ||> c"]
    end
    
    Expr --> UnaryExpr
    Expr --> BinaryExpr
    Expr --> ChainBinaryExpr
    Expr --> PipeExpr
```

**Sources:** [codon/parser/ast/expr.h:353-425]()

### UnaryExpr

Represents unary operators applied to a single operand.

```mermaid
classDiagram
    class UnaryExpr {
        -string op
        -Expr* expr
        +getOp() string
        +getExpr() Expr*
    }
    
    note for UnaryExpr "Operators: -, not, ~, +, etc."
```

**Sources:** [codon/parser/ast/expr.h:355-367](), [codon/parser/ast/expr.cpp:343-349]()

### BinaryExpr

Represents binary operators with left and right operands. Supports in-place operations (e.g., `+=`).

```mermaid
classDiagram
    class BinaryExpr {
        -string op
        -Expr* lexpr
        -Expr* rexpr
        -bool inPlace
        +getOp() string
        +getLhs() Expr*
        +getRhs() Expr*
        +isInPlace() bool
    }
    
    note for BinaryExpr "Operators: +, -, *, /, and, or, etc.<br/>inPlace flag for augmented assignment"
```

**Sources:** [codon/parser/ast/expr.h:372-390](), [codon/parser/ast/expr.cpp:351-360]()

### ChainBinaryExpr

Represents chained comparison operators (e.g., `a < b <= c`). Stores a vector of operator-expression pairs.

```mermaid
classDiagram
    class ChainBinaryExpr {
        -vector~pair~string,Expr*~~ exprs
    }
    
    note for ChainBinaryExpr "Example: 1 < x <= 10<br/>exprs: [('', 1), ('<', x), ('<=', 10)]"
```

**Sources:** [codon/parser/ast/expr.h:394-402](), [codon/parser/ast/expr.cpp:362-374]()

### PipeExpr

Represents pipeline operations with `|>` and `||>` operators. Used for function composition and parallel pipelines.

```mermaid
classDiagram
    class PipeExpr {
        -vector~Pipe~ items
        -vector~TypePtr~ inTypes
    }
    
    class Pipe {
        +string op
        +Expr* expr
    }
    
    PipeExpr --> Pipe
    
    note for PipeExpr "Operators: |> (sequential), ||> (parallel)<br/>inTypes tracks intermediate types"
```

The `inTypes` vector stores the type of each intermediate result in the pipeline, which is used during type checking to resolve partial applications.

**Sources:** [codon/parser/ast/expr.h:404-425](), [codon/parser/ast/expr.cpp:376-396]()

---

## Access and Call Expression Nodes

### Access Expression Types

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Access Expressions"
        IndexExpr["IndexExpr<br/>a[5], List[int]"]
        CallExpr["CallExpr<br/>foo(1, b=2)"]
        DotExpr["DotExpr<br/>obj.member"]
        SliceExpr["SliceExpr<br/>1:10:2"]
    end
    
    Expr --> IndexExpr
    Expr --> CallExpr
    Expr --> DotExpr
    Expr --> SliceExpr
```

**Sources:** [codon/parser/ast/expr.h:429-518]()

### IndexExpr

Represents indexing operations and generic type instantiation.

```mermaid
classDiagram
    class IndexExpr {
        -Expr* expr
        -Expr* index
        +getExpr() Expr*
        +getIndex() Expr*
    }
    
    note for IndexExpr "Used for both:<br/>- Element access: a[5]<br/>- Generic instantiation: List[int]"
```

**Sources:** [codon/parser/ast/expr.h:429-440](), [codon/parser/ast/expr.cpp:398-406]()

### CallExpr and CallArg

Represents function and method calls with positional and keyword arguments.

```mermaid
classDiagram
    class CallExpr {
        -Expr* expr
        -vector~CallArg~ items
        -bool ordered
        -bool partial
        +getExpr() Expr*
        +isOrdered() bool
        +isPartial() bool
    }
    
    class CallArg {
        +string name
        +Expr* value
        +getName() string
        +getExpr() Expr*
    }
    
    CallExpr --> CallArg
    
    note for CallExpr "ordered: args reordered by typechecker<br/>partial: partial application"
```

The `ordered` flag is set to `true` after the type checker reorders arguments to match the function signature. The `partial` flag indicates that the call is a partial application (some arguments are ellipsis).

**Sources:** [codon/parser/ast/expr.h:442-482](), [codon/parser/ast/expr.cpp:408-445]()

### DotExpr

Represents member access operations.

```mermaid
classDiagram
    class DotExpr {
        -Expr* expr
        -string member
        +getExpr() Expr*
        +getMember() string
    }
    
    note for DotExpr "Used for:<br/>- Attribute access<br/>- Method calls"
```

**Sources:** [codon/parser/ast/expr.h:486-499](), [codon/parser/ast/expr.cpp:447-454]()

### SliceExpr

Represents slice expressions used in indexing operations. Any component can be `nullptr` for partial slices.

```mermaid
classDiagram
    class SliceExpr {
        -Expr* start
        -Expr* stop
        -Expr* step
        +getStart() Expr*
        +getStop() Expr*
        +getStep() Expr*
    }
    
    note for SliceExpr "Examples:<br/>1:10:2 (all present)<br/>::  (all null)<br/>::-1 (only step)"
```

**Sources:** [codon/parser/ast/expr.h:505-518](), [codon/parser/ast/expr.cpp:456-466]()

---

## Special Expression Nodes

### Special Expression Types

```mermaid
graph TB
    Expr["Expr"]
    
    subgraph "Special Expressions"
        EllipsisExpr["EllipsisExpr<br/>... (partial/pipe)"]
        LambdaExpr["LambdaExpr<br/>lambda x: x + 1"]
        YieldExpr["YieldExpr<br/>yield in generators"]
        AssignExpr["AssignExpr<br/>x := value"]
        RangeExpr["RangeExpr<br/>1 ... 10"]
        IfExpr["IfExpr<br/>a if cond else b"]
    end
    
    Expr --> EllipsisExpr
    Expr --> LambdaExpr
    Expr --> YieldExpr
    Expr --> AssignExpr
    Expr --> RangeExpr
    Expr --> IfExpr
```

**Sources:** [codon/parser/ast/expr.h:338-595]()

### EllipsisExpr

Represents ellipsis (`...`) with three different modes for different contexts.

```mermaid
classDiagram
    class EllipsisExpr {
        -EllipsisType mode
        +getMode() EllipsisType
        +isStandalone() bool
        +isPipe() bool
        +isPartial() bool
    }
    
    class EllipsisType {
        <<enumeration>>
        PIPE
        PARTIAL
        STANDALONE
    }
    
    EllipsisExpr --> EllipsisType
    
    note for EllipsisExpr "PIPE: placeholder in pipe expressions<br/>PARTIAL: partial application<br/>STANDALONE: general ellipsis"
```

**Sources:** [codon/parser/ast/expr.h:522-541](), [codon/parser/ast/expr.cpp:468-474]()

### LambdaExpr

Represents anonymous function expressions.

```mermaid
classDiagram
    class LambdaExpr {
        -vector~Param~ items
        -Expr* expr
        +getExpr() Expr*
    }
    
    note for LambdaExpr "Syntax: lambda a, b: a + b<br/>items contains parameters<br/>expr is the body"
```

**Sources:** [codon/parser/ast/expr.h:545-555](), [codon/parser/ast/expr.cpp:476-486]()

### AssignExpr

Represents walrus operator (`:=`) for assignment within expressions.

```mermaid
classDiagram
    class AssignExpr {
        -Expr* var
        -Expr* expr
        +getVar() Expr*
        +getExpr() Expr*
    }
    
    note for AssignExpr "Syntax: x := value<br/>Allows assignment in expressions"
```

**Sources:** [codon/parser/ast/expr.h:568-579](), [codon/parser/ast/expr.cpp:492-500]()

### IfExpr

Represents ternary conditional expressions.

```mermaid
classDiagram
    class IfExpr {
        -Expr* cond
        -Expr* ifexpr
        -Expr* elsexpr
        +getCond() Expr*
        +getIf() Expr*
        +getElse() Expr*
    }
    
    note for IfExpr "Syntax: ifexpr if cond else elsexpr"
```

**Sources:** [codon/parser/ast/expr.h:338-351](), [codon/parser/ast/expr.cpp:332-341]()

### RangeExpr

Represents range expressions used exclusively in match-case statements.

```mermaid
classDiagram
    class RangeExpr {
        -Expr* start
        -Expr* stop
        +getStart() Expr*
        +getStop() Expr*
    }
    
    note for RangeExpr "Syntax: start ... stop<br/>Only used in match cases"
```

**Sources:** [codon/parser/ast/expr.h:584-595](), [codon/parser/ast/expr.cpp:502-510]()

### YieldExpr

Represents yield expressions in generator functions.

```mermaid
classDiagram
    class YieldExpr {
    }
    
    note for YieldExpr "Minimal node<br/>Indicates generator function"
```

**Sources:** [codon/parser/ast/expr.h:559-564](), [codon/parser/ast/expr.cpp:488-490]()

---

## Type-Checking Generated Expressions

These expression types are created during the type-checking phase and do not appear in the original parsed AST.

### StmtExpr

Represents a sequence of statements followed by an expression. Used to support short-circuit evaluation and deferred execution.

```mermaid
classDiagram
    class StmtExpr {
        -vector~Stmt*~ items
        -Expr* expr
        +getExpr() Expr*
    }
    
    note for StmtExpr "Created during type-checking<br/>Statements execute only if expr evaluates<br/>Supports short-circuiting"
```

**Sources:** [codon/parser/ast/expr.h:603-615](), [codon/parser/ast/expr.cpp:512-533]()

### InstantiateExpr

Represents explicit type parameter instantiation for generic functions and classes.

```mermaid
classDiagram
    class InstantiateExpr {
        -Expr* expr
        -vector~Expr*~ items
        +getExpr() Expr*
    }
    
    note for InstantiateExpr "Created during type-checking<br/>Explicitly instantiates generics<br/>Example: foo[int, str](args)"
```

**Sources:** [codon/parser/ast/expr.h:619-631](), [codon/parser/ast/expr.cpp:535-545]()

---

## Expression Composition Patterns

### Visitor Pattern Implementation

All expression nodes implement the visitor pattern through the `ACCEPT` macro, which generates the necessary methods for double dispatch.

```mermaid
graph LR
    subgraph "Visitor Pattern"
        ASTVisitor["ASTVisitor<br/>(abstract)"]
        TypecheckVisitor["TypecheckVisitor"]
        TranslateVisitor["TranslateVisitor"]
        ScopingVisitor["ScopingVisitor"]
        
        ASTVisitor --> TypecheckVisitor
        ASTVisitor --> TranslateVisitor
        ASTVisitor --> ScopingVisitor
    end
    
    subgraph "Expression Nodes"
        Expr1["BinaryExpr::accept()"]
        Expr2["CallExpr::accept()"]
        Expr3["IdExpr::accept()"]
    end
    
    Expr1 -.calls.-> TypecheckVisitor
    Expr2 -.calls.-> TypecheckVisitor
    Expr3 -.calls.-> ScopingVisitor
    
    note1["Each node's accept() method<br/>calls visitor.visit(this)"]
```

**Sources:** [codon/parser/ast/expr.cpp:22-25](), [codon/parser/ast/expr.cpp:562-590]()

### Cloning and Transformation

Expressions support deep cloning with optional "clean" mode that resets type information and completion status.

```mermaid
graph TB
    Original["Original Expression<br/>(type set, done=true)"]
    Clone1["clone(false)<br/>Preserves type info"]
    Clone2["clone(true)<br/>Cleans type info"]
    
    Original --> Clone1
    Original --> Clone2
    
    Clone1Res["Cloned Expression<br/>(type preserved, done=true)"]
    Clone2Res["Cleaned Expression<br/>(type=nullptr, done=false)"]
    
    Clone1 --> Clone1Res
    Clone2 --> Clone2Res
```

Each expression node implements a copy constructor that takes a `bool clean` parameter. When `clean` is `true`, the `type` pointer is set to `nullptr` and `done` is set to `false`, creating a fresh expression ready for re-analysis.

**Sources:** [codon/parser/ast/expr.cpp:33-38]()

### Helper Functions

The `expr.cpp` file provides utility functions for expression analysis:

| Function | Purpose |
|----------|---------|
| `isId(Expr*, string)` | Checks if an expression is an `IdExpr` with a specific value |
| `getStaticGeneric(Expr*)` | Extracts static/literal type parameters from type expressions |

**Sources:** [codon/parser/ast/expr.cpp:547-558]()

### Expression Nesting Example

```mermaid
graph TB
    CallExpr["CallExpr<br/>foo(x + 1, y)"]
    FuncId["IdExpr<br/>'foo'"]
    Arg1["BinaryExpr<br/>x + 1"]
    Arg2["IdExpr<br/>'y'"]
    
    ArgX["IdExpr<br/>'x'"]
    ArgInt["IntExpr<br/>1"]
    
    CallExpr --> FuncId
    CallExpr --> Arg1
    CallExpr --> Arg2
    
    Arg1 --> ArgX
    Arg1 --> ArgInt
    
    note1["Expressions compose recursively<br/>CallExpr contains BinaryExpr<br/>BinaryExpr contains IdExpr and IntExpr"]
```

This diagram illustrates how expressions nest to form complex AST structures. The `CallExpr` contains multiple child expressions, including a `BinaryExpr` which itself contains two leaf expressions.

**Sources:** [codon/parser/ast/expr.h:1-639]()

---

## Complete Expression Node Taxonomy

```mermaid
graph TB
    Expr["Expr<br/>(base class)"]
    
    subgraph "Literals"
        L1["NoneExpr"]
        L2["BoolExpr"]
        L3["IntExpr"]
        L4["FloatExpr"]
        L5["StringExpr"]
    end
    
    subgraph "Identifiers"
        I1["IdExpr"]
    end
    
    subgraph "Collections"
        C1["TupleExpr"]
        C2["ListExpr"]
        C3["SetExpr"]
        C4["DictExpr"]
    end
    
    subgraph "Unpacking"
        U1["StarExpr"]
        U2["KeywordStarExpr"]
    end
    
    subgraph "Operators"
        O1["UnaryExpr"]
        O2["BinaryExpr"]
        O3["ChainBinaryExpr"]
        O4["PipeExpr"]
    end
    
    subgraph "Access"
        A1["IndexExpr"]
        A2["CallExpr"]
        A3["DotExpr"]
        A4["SliceExpr"]
    end
    
    subgraph "Control Flow"
        F1["IfExpr"]
        F2["GeneratorExpr"]
        F3["LambdaExpr"]
    end
    
    subgraph "Special"
        S1["EllipsisExpr"]
        S2["YieldExpr"]
        S3["AssignExpr"]
        S4["RangeExpr"]
    end
    
    subgraph "Type-Checking Generated"
        T1["StmtExpr"]
        T2["InstantiateExpr"]
    end
    
    Expr --> L1 & L2 & L3 & L4 & L5
    Expr --> I1
    Expr --> C1 & C2 & C3 & C4
    Expr --> U1 & U2
    Expr --> O1 & O2 & O3 & O4
    Expr --> A1 & A2 & A3 & A4
    Expr --> F1 & F2 & F3
    Expr --> S1 & S2 & S3 & S4
    Expr --> T1 & T2
```

**Sources:** [codon/parser/ast/expr.h:38-632](), [codon/parser/ast/expr.cpp:562-590]()

---

# Page: Statement Nodes

# Statement Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)

</details>



## Purpose and Scope

Statement nodes represent executable statements in the Codon Abstract Syntax Tree (AST). Unlike expression nodes which produce values, statements perform actions such as control flow, variable binding, function/class definitions, and I/O operations. This document covers the structure, types, and behavior of all statement node types in the Codon compiler frontend.

For information about expression nodes, see [Expression Nodes](#4.1.1). For details on how statements are type-checked and transformed, see [Expression and Statement Type Checking](#4.4.1).

---

## Statement Node Architecture

### Base Statement Class

All statement nodes inherit from the `Stmt` base class, which provides common infrastructure for AST traversal and state tracking.

```mermaid
classDiagram
    class ASTNode {
        +SrcInfo srcInfo
        +attributes
    }
    
    class Stmt {
        +bool done
        +isDone() bool
        +setDone()
        +firstInBlock() Stmt*
        +wrapStmt() string
    }
    
    class AcceptorExtend {
        +accept(Visitor)
        +clone(bool)
    }
    
    ASTNode <|-- AcceptorExtend
    AcceptorExtend <|-- Stmt
    
    Stmt <|-- SuiteStmt
    Stmt <|-- ControlFlowStmts
    Stmt <|-- DefinitionStmts
    Stmt <|-- ExpressionStmts
    Stmt <|-- ExceptionStmts
```

The `Stmt` class maintains a `done` flag that indicates whether all types in the statement have been successfully inferred during type checking. This flag is critical for the iterative type inference algorithm.

**Sources:** [codon/parser/ast/stmt.h:36-59](), [codon/parser/ast/stmt.cpp:24-31]()

---

## Statement Type Hierarchy

### Complete Statement Node Taxonomy

The Codon AST defines 27 distinct statement node types organized into functional categories:

```mermaid
graph TD
    Stmt["Stmt (Base)"]
    
    Stmt --> Suite["SuiteStmt"]
    Stmt --> Control["Control Flow"]
    Stmt --> Defs["Definitions"]
    Stmt --> ExprBased["Expression-Based"]
    Stmt --> Exceptions["Exception Handling"]
    Stmt --> Advanced["Advanced Features"]
    Stmt --> Metadata["Metadata"]
    
    Control --> Break["BreakStmt"]
    Control --> Continue["ContinueStmt"]
    Control --> While["WhileStmt"]
    Control --> For["ForStmt"]
    Control --> If["IfStmt"]
    Control --> Match["MatchStmt"]
    Control --> Return["ReturnStmt"]
    Control --> Yield["YieldStmt"]
    Control --> YieldFrom["YieldFromStmt"]
    Control --> Await["AwaitStmt"]
    
    Defs --> Function["FunctionStmt"]
    Defs --> Class["ClassStmt"]
    
    ExprBased --> Expr["ExprStmt"]
    ExprBased --> Assign["AssignStmt"]
    ExprBased --> AssignMember["AssignMemberStmt"]
    ExprBased --> Del["DelStmt"]
    ExprBased --> Print["PrintStmt"]
    ExprBased --> Assert["AssertStmt"]
    
    Exceptions --> Try["TryStmt"]
    Exceptions --> Except["ExceptStmt"]
    Exceptions --> Throw["ThrowStmt"]
    
    Advanced --> With["WithStmt"]
    Advanced --> Import["ImportStmt"]
    Advanced --> Global["GlobalStmt"]
    Advanced --> Custom["CustomStmt"]
    
    Metadata --> Comment["CommentStmt"]
    Metadata --> Directive["DirectiveStmt"]
```

**Sources:** [codon/parser/ast/stmt.h:14-679](), [codon/parser/visitors/visitor.h:57-84]()

---

## Suite Statement

`SuiteStmt` is a container statement that holds a sequence of other statements, representing a block of code. It is the fundamental building block for compound statements.

### Structure

| Field | Type | Description |
|-------|------|-------------|
| `items` | `std::vector<Stmt*>` | Ordered list of child statements |

### Key Methods

- **`flatten()`**: Recursively flattens nested `SuiteStmt` nodes into a single level
- **`addStmt(Stmt*)`**: Appends a statement to the suite
- **`wrap(Stmt*)`**: Static factory method that wraps a statement in a suite if it isn't already one
- **`firstInBlock()`**: Returns the first non-suite statement in the block

```mermaid
graph LR
    Suite["SuiteStmt"]
    S1["Stmt 1"]
    S2["Stmt 2"]
    Nested["SuiteStmt"]
    S3["Stmt 3"]
    S4["Stmt 4"]
    
    Suite --> S1
    Suite --> S2
    Suite --> Nested
    Suite --> S4
    Nested --> S3
    
    Suite2["After flatten()"]
    Suite2 --> S1b["Stmt 1"]
    Suite2 --> S2b["Stmt 2"]
    Suite2 --> S3b["Stmt 3"]
    Suite2 --> S4b["Stmt 4"]
```

**Sources:** [codon/parser/ast/stmt.h:61-79](), [codon/parser/ast/stmt.cpp:33-76]()

---

## Control Flow Statements

### Simple Control Flow

#### BreakStmt and ContinueStmt

These are minimal statements with no child nodes, used to control loop execution.

```mermaid
graph LR
    Break["BreakStmt"]
    Continue["ContinueStmt"]
    
    Break -.exits.-> Loop["Innermost Loop"]
    Continue -.jumps to.-> Loop
```

**Sources:** [codon/parser/ast/stmt.h:81-97](), [codon/parser/ast/stmt.cpp:78-83]()

#### ReturnStmt and YieldStmt

Both statements optionally carry an expression that produces a value.

| Statement | Field | Type | Description |
|-----------|-------|------|-------------|
| `ReturnStmt` | `expr` | `Expr*` | Expression to return (nullable) |
| `YieldStmt` | `expr` | `Expr*` | Expression to yield (nullable) |

A `nullptr` expr indicates an empty return/yield statement.

**Sources:** [codon/parser/ast/stmt.h:176-206](), [codon/parser/ast/stmt.cpp:122-135]()

### Conditional Statements

#### IfStmt

Represents if-elif-else chains.

```mermaid
graph TD
    If["IfStmt"]
    Cond["cond: Expr*"]
    IfSuite["ifSuite: SuiteStmt*"]
    ElseSuite["elseSuite: SuiteStmt*"]
    
    If --> Cond
    If --> IfSuite
    If --> ElseSuite
    
    ElseSuite -.can be.-> NextIf["Another IfStmt (elif)"]
    ElseSuite -.or.-> FinalElse["Final else block"]
    ElseSuite -.or.-> Null["nullptr (no else)"]
```

**Grammar Transformation**: The parser builds elif chains by nesting `IfStmt` nodes in the `elseSuite` field.

**Sources:** [codon/parser/ast/stmt.h:311-334](), [codon/parser/ast/stmt.cpp:212-228](), [codon/parser/peg/grammar.peg:265-274]()

#### MatchStmt

Pattern matching statement with multiple cases.

| Field | Type | Description |
|-------|------|-------------|
| `expr` | `Expr*` | Expression to match against |
| `items` | `std::vector<MatchCase>` | List of match cases |

**MatchCase Structure:**
- `pattern`: Expression representing the pattern
- `guard`: Optional guard condition (`if` clause)
- `suite`: Code to execute if pattern matches

```mermaid
graph TD
    Match["MatchStmt"]
    Expr["expr: Expr*"]
    Cases["items: vector&lt;MatchCase&gt;"]
    
    Match --> Expr
    Match --> Cases
    
    Cases --> Case1["MatchCase"]
    Cases --> Case2["MatchCase"]
    Cases --> CaseN["..."]
    
    Case1 --> Pattern1["pattern: Expr*"]
    Case1 --> Guard1["guard: Expr* (optional)"]
    Case1 --> Suite1["suite: SuiteStmt*"]
```

**Sources:** [codon/parser/ast/stmt.h:336-371](), [codon/parser/ast/stmt.cpp:230-255]()

### Loop Statements

#### WhileStmt

```mermaid
graph TD
    While["WhileStmt"]
    Cond["cond: Expr*"]
    Suite["suite: SuiteStmt*"]
    Else["elseSuite: SuiteStmt*"]
    Goto["gotoVar: string"]
    
    While --> Cond
    While --> Suite
    While --> Else
    While --> Goto
    
    Else -.executes if.-> NoBreak["Loop completes without break"]
    Goto -.used for.-> GotoEmulation["Emulating goto statements"]
```

The `elseSuite` executes only if the loop completes normally without encountering a `break` statement. The `gotoVar` field is used internally to emulate goto statements as `while gotoVar: ...`.

**Sources:** [codon/parser/ast/stmt.h:240-264](), [codon/parser/ast/stmt.cpp:154-175]()

#### ForStmt

A comprehensive loop statement with support for async iteration and parallel execution.

| Field | Type | Description |
|-------|------|-------------|
| `var` | `Expr*` | Loop variable(s) |
| `iter` | `Expr*` | Iterable expression |
| `suite` | `SuiteStmt*` | Loop body |
| `elseSuite` | `SuiteStmt*` | Else clause (optional) |
| `decorator` | `Expr*` | Loop decorator (e.g., `@par`) |
| `ompArgs` | `std::vector<CallArg>` | OpenMP-style arguments |
| `async` | `bool` | Whether loop is async |
| `wrapped` | `bool` | Whether iter was wrapped with `__iter__()` |
| `flat` | `bool` | True if no break/continue within loop |

```mermaid
graph TD
    For["ForStmt"]
    
    For --> Var["var: Expr*"]
    For --> Iter["iter: Expr*"]
    For --> Suite["suite: SuiteStmt*"]
    For --> Else["elseSuite: SuiteStmt*"]
    For --> Dec["decorator: Expr*"]
    
    Dec -.examples.-> Par["@par (parallel)"]
    Dec -.examples.-> Prefetch["@prefetch"]
    Dec -.examples.-> GPU["@gpu"]
    
    For --> Flags["Flags"]
    Flags --> Async["async: bool"]
    Flags --> Wrapped["wrapped: bool"]
    Flags --> Flat["flat: bool"]
```

**Sources:** [codon/parser/ast/stmt.h:266-309](), [codon/parser/ast/stmt.cpp:177-210]()

---

## Exception Handling

### TryStmt

The try-except-else-finally statement for exception handling.

```mermaid
graph TD
    Try["TryStmt"]
    Suite["suite: SuiteStmt*"]
    Catches["items: vector&lt;ExceptStmt*&gt;"]
    Else["elseSuite: SuiteStmt*"]
    Finally["finally: SuiteStmt*"]
    
    Try --> Suite
    Try --> Catches
    Try --> Else
    Try --> Finally
    
    Catches --> Catch1["ExceptStmt 1"]
    Catches --> Catch2["ExceptStmt 2"]
    Catches --> CatchN["..."]
    
    Else -.executes if.-> NoException["No exception raised"]
    Finally -.always.-> Executes["Executes regardless"]
```

**Sources:** [codon/parser/ast/stmt.h:434-458](), [codon/parser/ast/stmt.cpp:293-319]()

### ExceptStmt

Represents a single exception handler within a try statement.

| Field | Type | Description |
|-------|------|-------------|
| `var` | `std::string` | Variable name to bind exception (empty if unnamed) |
| `exc` | `Expr*` | Exception type to catch (nullable for catch-all) |
| `suite` | `SuiteStmt*` | Handler body |

**Sources:** [codon/parser/ast/stmt.h:414-432](), [codon/parser/ast/stmt.cpp:279-291]()

### ThrowStmt

Raises an exception.

| Field | Type | Description |
|-------|------|-------------|
| `expr` | `Expr*` | Exception to raise (nullable for re-raise) |
| `from` | `Expr*` | Source exception for chaining |
| `transformed` | `bool` | Flag to prevent multiple transformations |

During type checking, `throw` statements are transformed to include exception metadata:

```
raise exc
↓
raise __internal__.set_header(exc, "fn", "file", line, col)
```

**Sources:** [codon/parser/ast/stmt.h:460-479](), [codon/parser/ast/stmt.cpp:321-330](), [codon/parser/visitors/typecheck/error.cpp:176-204]()

---

## Definition Statements

### FunctionStmt

Defines a function with parameters, return type, and body.

```mermaid
graph TD
    Func["FunctionStmt"]
    Name["name: string"]
    Items["items: vector&lt;Param&gt;"]
    Ret["ret: Expr*"]
    Suite["suite: SuiteStmt*"]
    Decs["decorators: vector&lt;Expr*&gt;"]
    Async["async: bool"]
    Sig["signature: string"]
    
    Func --> Name
    Func --> Items
    Func --> Ret
    Func --> Suite
    Func --> Decs
    Func --> Async
    Func --> Sig
    
    Items --> Param1["Param: name, type, default"]
    Items --> Param2["Param: *args"]
    Items --> Param3["Param: **kwargs"]
```

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `getSignature()` | `std::string` | S-expression of generic and argument types |
| `getStarArgs()` | `size_t` | Index of `*args` parameter |
| `getKwStarArgs()` | `size_t` | Index of `**kwargs` parameter |
| `getDocstr()` | `std::string` | First string literal in body (if any) |
| `getNonInferrableGenerics()` | `set<string>` | Generic parameters not used in signature |
| `hasFunctionAttribute()` | `bool` | Check for specific function attribute |

**Sources:** [codon/parser/ast/stmt.h:497-538](), [codon/parser/ast/stmt.cpp:340-408](), [codon/parser/ast/stmt.cpp:410-458]()

### ClassStmt

Defines a class with members, methods, and inheritance.

```mermaid
graph TD
    Class["ClassStmt"]
    Name["name: string"]
    Items["items: vector&lt;Param&gt;"]
    Suite["suite: SuiteStmt*"]
    Decs["decorators: vector&lt;Expr*&gt;"]
    Bases["baseClasses: vector&lt;Expr*&gt;"]
    Static["staticBaseClasses: vector&lt;Expr*&gt;"]
    
    Class --> Name
    Class --> Items
    Class --> Suite
    Class --> Decs
    Class --> Bases
    Class --> Static
    
    Items --> Field1["Field/Generic"]
    Items --> Field2["Field/Generic"]
    
    Suite --> Methods["Method definitions"]
    Suite --> Nested["Nested classes"]
```

**Special Class Types:**

- **Records (Tuples)**: Classes with `@tuple` attribute, created using `isRecord()` method
- **Class Variables**: Identified by `isClassVar()` - fields with `ClassVar[T]` type annotation or no type

**Sources:** [codon/parser/ast/stmt.h:540-574](), [codon/parser/ast/stmt.cpp:460-522]()

---

## Expression-Based Statements

### ExprStmt

Wraps an expression as a statement (for expressions evaluated for side effects).

| Field | Type | Description |
|-------|------|-------------|
| `expr` | `Expr*` | Expression to evaluate |

**Sources:** [codon/parser/ast/stmt.h:99-111](), [codon/parser/ast/stmt.cpp:85-90]()

### AssignStmt

Assignment statement with optional type annotation.

```mermaid
graph TD
    Assign["AssignStmt"]
    Lhs["lhs: Expr*"]
    Rhs["rhs: Expr*"]
    Type["type: Expr*"]
    Mode["update: UpdateMode"]
    
    Assign --> Lhs
    Assign --> Rhs
    Assign --> Type
    Assign --> Mode
    
    Mode --> Assign1["Assign"]
    Mode --> Update["Update"]
    Mode --> Atomic["UpdateAtomic"]
```

**Update Modes:**
- `Assign`: Normal assignment (`a = b`)
- `Update`: In-place update (`a += b`)
- `UpdateAtomic`: Atomic update for concurrent operations

**Augmented Assignment Transformation:**
```
a += b
↓
a = a + b  (with special handling to ensure a is evaluated once)
```

**Sources:** [codon/parser/ast/stmt.h:113-144](), [codon/parser/ast/stmt.cpp:92-103](), [codon/parser/peg/grammar.peg:137-146]()

### AssignMemberStmt

Specialized assignment for class member fields (created during type checking).

| Field | Type | Description |
|-------|------|-------------|
| `lhs` | `Expr*` | Object expression |
| `member` | `std::string` | Member name |
| `rhs` | `Expr*` | Value to assign |
| `type` | `Expr*` | Type annotation (optional) |

**Sources:** [codon/parser/ast/stmt.h:640-661](), [codon/parser/ast/stmt.cpp:590-599]()

### DelStmt, PrintStmt, AssertStmt

Simple expression-carrying statements:

| Statement | Field | Description |
|-----------|-------|-------------|
| `DelStmt` | `expr` | Expression to delete |
| `PrintStmt` | `items: vector<Expr*>` | Expressions to print |
| | `noNewline: bool` | Trailing comma suppresses newline |
| `AssertStmt` | `expr` | Condition to assert |
| | `message: Expr*` | Optional error message |

**Assert Transformation:**
```
assert foo(), "msg"
↓
if not foo(): 
    raise __internal__.seq_assert(file, line, str(msg))
```

**Sources:** [codon/parser/ast/stmt.h:146-224](), [codon/parser/ast/stmt.cpp:105-145](), [codon/parser/visitors/typecheck/error.cpp:14-36]()

---

## Advanced Statement Features

### ImportStmt

Handles various import forms including C imports and Python interop.

```mermaid
graph TD
    Import["ImportStmt"]
    From["from: Expr*"]
    What["what: Expr*"]
    As["as: string"]
    Dots["dots: size_t"]
    Args["args: vector&lt;Param&gt;"]
    Ret["ret: Expr*"]
    IsFunc["isFunction: bool"]
    
    Import --> From
    Import --> What
    Import --> As
    Import --> Dots
    Import --> Args
    Import --> Ret
    Import --> IsFunc
    
    Import -.form1.-> Simple["import module"]
    Import -.form2.-> FromImport["from module import name"]
    Import -.form3.-> Relative["from ...module import name"]
    Import -.form4.-> CImport["from c import func(int) -> int"]
    Import -.form5.-> PyImport["from python import module.func"]
```

**Import Statement Variants:**

| Form | `from` | `what` | `args` | `ret` |
|------|--------|--------|--------|-------|
| `import a` | `a` | `nullptr` | `[]` | `nullptr` |
| `from b import a` | `b` | `a` | `[]` | `nullptr` |
| `from c import foo(int) -> int` | `c` | `foo` | `[int]` | `int` |

The `dots` field counts leading dots in relative imports (`from ...foo`).

**Sources:** [codon/parser/ast/stmt.h:373-412](), [codon/parser/ast/stmt.cpp:257-277]()

### WithStmt

Context manager statement that ensures cleanup actions.

| Field | Type | Description |
|-------|------|-------------|
| `items` | `std::vector<Expr*>` | Context manager expressions |
| `vars` | `std::vector<std::string>` | Variable names (empty if unnamed) |
| `suite` | `SuiteStmt*` | Body |

**Transformation:**
```
with foo() as a, bar() as b:
    ...
↓
tmp1 = foo()
tmp1.__enter__()
try:
    a = bar()
    a.__enter__()
    try:
        ...
    finally:
        a.__exit__()
finally:
    tmp1.__exit__()
```

**Sources:** [codon/parser/ast/stmt.h:590-607](), [codon/parser/ast/stmt.cpp:531-565](), [codon/parser/visitors/typecheck/error.cpp:206-237]()

### GlobalStmt

Declares a variable as global or nonlocal.

| Field | Type | Description |
|-------|------|-------------|
| `var` | `std::string` | Variable name |
| `nonLocal` | `bool` | True for `nonlocal`, false for `global` |

**Sources:** [codon/parser/ast/stmt.h:481-495](), [codon/parser/ast/stmt.cpp:332-338]()

### CustomStmt

Extensible statement for DSL plugins.

| Field | Type | Description |
|-------|------|-------------|
| `keyword` | `std::string` | Custom keyword |
| `expr` | `Expr*` | Optional expression |
| `suite` | `SuiteStmt*` | Optional body |

Used by the plugin system (see [Plugin System](#3.2)) to add domain-specific constructs like `@gpu` blocks.

**Sources:** [codon/parser/ast/stmt.h:609-625](), [codon/parser/ast/stmt.cpp:567-579]()

### YieldFromStmt and AwaitStmt

Async programming primitives.

| Statement | Field | Description |
|-----------|-------|-------------|
| `YieldFromStmt` | `expr` | Generator to yield from |
| `AwaitStmt` | `expr` | Coroutine to await |

**Sources:** [codon/parser/ast/stmt.h:576-588, 226-238](), [codon/parser/ast/stmt.cpp:524-529, 147-152]()

---

## Metadata Statements

### CommentStmt

Represents a comment (used for pretty-printing only).

| Field | Type | Description |
|-------|------|-------------|
| `comment` | `std::string` | Comment text |

**Sources:** [codon/parser/ast/stmt.h:663-675](), [codon/parser/ast/stmt.cpp:601-607]()

### DirectiveStmt

Compiler directive (`## codon:key = value`).

| Field | Type | Description |
|-------|------|-------------|
| `key` | `std::string` | Directive key |
| `value` | `std::string` | Directive value |

**Sources:** [codon/parser/ast/stmt.h:627-638](), [codon/parser/ast/stmt.cpp:581-588]()

---

## Visitor Pattern Integration

### Statement Traversal

All statement nodes implement the visitor pattern through the `accept()` method defined by the `ACCEPT` macro:

```mermaid
graph LR
    Client["Client Code"]
    Stmt["Stmt Node"]
    Visitor["ASTVisitor"]
    
    Client -->|"stmt->accept(visitor)"| Stmt
    Stmt -->|"visitor.visit(this)"| Visitor
    Visitor -->|"process node"| Stmt
```

### Visitor Types

| Visitor | Purpose | Example |
|---------|---------|---------|
| `ASTVisitor` | Base visitor interface | Type checking, scoping |
| `CallbackASTVisitor<TE,TS>` | Generic transformation | Statement rewriting |
| `ReplacingCallbackASTVisitor` | In-place transformation | AST mutations |
| `FormatVisitor` | Pretty-printing | Code generation |

**Common Visitor Operations:**

```mermaid
graph TD
    Visit["visit(Stmt*)"]
    
    Visit --> Suite["SuiteStmt: iterate items"]
    Visit --> Control["Control flow: process conditions/bodies"]
    Visit --> Def["Definitions: process params/suite"]
    Visit --> Expr["Expr-based: process expressions"]
    
    Suite --> Child1["Transform each child"]
    Control --> Cond["Transform condition"]
    Control --> Body["Transform body"]
    Def --> Params["Transform parameters"]
    Def --> DefBody["Transform body"]
```

**Sources:** [codon/parser/visitors/visitor.h:13-509](), [codon/parser/ast/stmt.h:16-27](), [codon/parser/ast/stmt.cpp:14-17]()

---

## Statement Cloning and Serialization

### Cloning Mechanism

Each statement implements a `clone()` method that creates a deep copy. The `clean` parameter controls whether to reset transient state:

| When `clean=true` | Effect |
|-------------------|--------|
| `done` flag | Reset to `false` |
| Temporary attributes | Cleared |
| Source information | Preserved |

**Implementation Pattern:**
```
SuiteStmt::SuiteStmt(const SuiteStmt &stmt, bool clean)
    : AcceptorExtend(stmt, clean), 
      Items(ast::clone(stmt.items, clean)) {}
```

**Sources:** [codon/parser/ast/stmt.cpp:27-30, 35-36]()

### Serialization Support

Statements use the `SERIALIZE` macro to support serialization via the `tser` library:

```mermaid
graph LR
    Stmt["Statement Node"]
    Archive["Archive"]
    Serializer["PolymorphicSerializer"]
    
    Stmt -->|"operator<<"| Archive
    Archive -->|"save(key, type)"| Serializer
    Serializer -->|"stores"| File["Persistent Storage"]
    
    File -->|"loads"| Serializer2["PolymorphicSerializer"]
    Serializer2 -->|"operator>>"| Archive2["Archive"]
    Archive2 -->|"reconstructs"| Stmt2["Statement Node"]
```

The serialization system supports polymorphic types by storing a type key along with each statement.

**Sources:** [codon/parser/ast/stmt.h:27](), [codon/parser/ast/stmt.h:681-702]()

---

## Statement Parsing

### Grammar Integration

Statements are parsed according to the PEG grammar rules:

```mermaid
graph TD
    Program["program"]
    Statements["statements"]
    Statement["statement"]
    
    Program --> Statements
    Statements --> Statement
    
    Statement --> Simple["simple_stmt"]
    Statement --> Compound["compound_stmt"]
    
    Simple --> SmallStmt["small_stmt"]
    SmallStmt --> Pass["pass"]
    SmallStmt --> Break["break"]
    SmallStmt --> Continue["continue"]
    SmallStmt --> Return["return"]
    SmallStmt --> Yield["yield"]
    SmallStmt --> Assert["assert"]
    SmallStmt --> Del["del"]
    SmallStmt --> Print["print"]
    SmallStmt --> Import["import"]
    SmallStmt --> Assign["assignment"]
    SmallStmt --> ExprS["expressions"]
    
    Compound --> Func["function"]
    Compound --> If["if_stmt"]
    Compound --> Class["class"]
    Compound --> With["with_stmt"]
    Compound --> For["for"]
    Compound --> Try["try_stmt"]
    Compound --> While["while_stmt"]
    Compound --> Match["match_stmt"]
    Compound --> Custom["custom_stmt"]
```

**Indentation Sensitivity:**
- `SAMEDENT`: Enforces same indentation level
- `INDENT`/`DEDENT`: Marks block boundaries
- Used for suite grouping

**Sources:** [codon/parser/peg/grammar.peg:87-500]()

---

## Statement Type Checking Transformations

During type checking, several statements undergo significant transformations:

### Transform Summary Table

| Statement | Transformation | Purpose |
|-----------|----------------|---------|
| `assert` | Wraps in `if` + `seq_assert()` | Error reporting with location |
| `with` | Expands to try-finally | Ensures cleanup via `__exit__()` |
| `throw` | Adds `set_header()` call | Exception metadata tracking |
| `try` | Separates Python exceptions | Special handling for `pyobj` types |

### Python Exception Handling

Try-except blocks with Python exceptions are specially transformed:

```mermaid
graph TD
    Original["try:<br/>  ...<br/>except python.Error as e:<br/>  ...<br/>except PyExc as f:<br/>  ..."]
    
    Transformed["try:<br/>  ...<br/>except PyExc as pyexc:<br/>  while True:<br/>    if isinstance(pyexc.pytype, python.Error):<br/>      e = pyexc.pytype; ...; break<br/>    f = pyexc; ...; break<br/>    raise"]
    
    Original -->|"Type checking"| Transformed
```

This transformation allows Python exceptions (which have dynamic types) to be caught alongside static Codon exceptions.

**Sources:** [codon/parser/visitors/typecheck/error.cpp:38-239]()

---

# Page: Parser and Grammar

# Parser and Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/stmt.cpp](codon/parser/ast/stmt.cpp)
- [codon/parser/ast/stmt.h](codon/parser/ast/stmt.h)
- [codon/parser/peg/grammar.peg](codon/parser/peg/grammar.peg)
- [codon/parser/visitors/format/format.cpp](codon/parser/visitors/format/format.cpp)
- [codon/parser/visitors/format/format.h](codon/parser/visitors/format/format.h)
- [codon/parser/visitors/typecheck/error.cpp](codon/parser/visitors/typecheck/error.cpp)
- [codon/parser/visitors/visitor.h](codon/parser/visitors/visitor.h)

</details>



This document describes the parsing phase of the Codon compiler, which transforms source code text into Abstract Syntax Tree (AST) nodes. It covers the PEG (Parsing Expression Grammar) parser implementation, the structure of the grammar file, and how parsing rules generate AST nodes. For details on the AST node structure and types, see [AST Structure](#4.1). For information on how the parsed AST is type-checked, see [Type System](#4.3) and [Type Checking](#4.4).

## Overview

The Codon parser is implemented using a PEG (Parsing Expression Grammar) parser that reads `.codon` source files and produces an Abstract Syntax Tree. The grammar is defined in [codon/parser/peg/grammar.peg:1-850]() and uses the `peglib` library as its parsing engine. The parser generates AST nodes representing expressions (`Expr`) and statements (`Stmt`), which are then passed to subsequent compilation phases.

Sources: [codon/parser/peg/grammar.peg:1-52]()

## Parser Architecture

### Parsing Flow

```mermaid
graph TB
    Source["Source Code<br/>.codon file"]
    Lexer["PEG Lexer<br/>Token stream"]
    Grammar["grammar.peg<br/>PEG Rules"]
    Parser["PEG Parser<br/>(peglib)"]
    Actions["Semantic Actions<br/>C++ callbacks"]
    AST["AST Nodes<br/>Expr* and Stmt*"]
    Context["ParseContext<br/>Custom keywords"]
    Cache["Cache<br/>Node allocation"]
    
    Source --> Lexer
    Lexer --> Parser
    Grammar --> Parser
    Parser --> Actions
    Context --> Actions
    Actions --> Cache
    Cache --> AST
    
    style Parser fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Actions fill:#ffe1e1,stroke:#333,stroke-width:2px
    style AST fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Parsing Pipeline**: The parser processes source code in a single pass, building AST nodes directly through semantic actions attached to grammar rules.

Sources: [codon/parser/peg/grammar.peg:1-52]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `grammar.peg` | PEG Grammar | Defines language syntax rules |
| `peglib` | External Library | PEG parsing engine |
| `ParseContext` | C++ Class | Tracks custom keywords for plugins |
| `Cache` | C++ Class | Allocates and manages AST nodes |
| `SemanticValues` | PEG Type | Holds matched rule values |
| `SrcInfo` | C++ Struct | Source location information |

Sources: [codon/parser/peg/grammar.peg:7-51]()

### Node Allocation Macros

The grammar preamble defines convenience macros for creating AST nodes:

```cpp
#define aste(T, s, ...) setSI<Expr>(CTX.cache->N<T ## Expr>(__VA_ARGS__), s)
#define asts(T, s, ...) setSI<Stmt>(CTX.cache->N<T ## Stmt>(__VA_ARGS__), s)
```

These macros allocate nodes through the `Cache` and automatically set source information. For example:
- `aste(Int, LOC, "42")` creates an `IntExpr` node
- `asts(Assign, LOC, lhs, rhs)` creates an `AssignStmt` node

Sources: [codon/parser/peg/grammar.peg:21-22]()

## Grammar Structure

### File Organization

The `grammar.peg` file is organized into logical sections:

```mermaid
graph TD
    Preamble["Preamble<br/>C++ includes & macros<br/>Lines 7-51"]
    Program["Program Entry<br/>program rule<br/>Lines 53-57"]
    Macros["Macro Definitions<br/>list(), tlist()<br/>Lines 84-85"]
    Statements["Statement Rules<br/>Lines 87-500"]
    Expressions["Expression Rules<br/>Lines 502-779"]
    Terminals["Terminal Rules<br/>INT, FLOAT, NAME<br/>Lines 780-850"]
    
    Program --> Statements
    Program --> Expressions
    Statements --> Expressions
    Expressions --> Terminals
    
    style Program fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Statements fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Expressions fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Grammar Sections**: The grammar is divided into preamble (C++ code), statement rules, expression rules, and terminal/lexical rules.

Sources: [codon/parser/peg/grammar.peg:1-850]()

### PEG Rule Syntax

PEG rules use standard operators:

| Operator | Meaning | Example |
|----------|---------|---------|
| `/` | Ordered choice | `a / b` (try a, then b) |
| `_` | Sequence | `a _ b` (a then whitespace then b) |
| `*` | Zero or more | `a*` |
| `+` | One or more | `a+` |
| `?` | Optional | `a?` |
| `&` | Positive lookahead | `&a` |
| `!` | Negative lookahead | `!a` |
| `<>` | Capture token | `<'+'/>` |

Sources: [codon/parser/peg/grammar.peg:84-850]()

## Statement Grammar Rules

### Top-Level Structure

```mermaid
graph LR
    program["program"]
    statements["statements"]
    statement["statement"]
    compound["compound_stmt"]
    simple["simple_stmt"]
    small_stmt["small_stmt"]
    
    program --> statements
    statements --> statement
    statement --> compound
    statement --> simple
    simple --> small_stmt
    
    style program fill:#e1f5ff,stroke:#333,stroke-width:2px
    style compound fill:#ffe1e1,stroke:#333,stroke-width:2px
    style small_stmt fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Statement Hierarchy**: Statements are divided into simple (single-line) and compound (multi-line) statements.

Sources: [codon/parser/peg/grammar.peg:53-97]()

### Statement Types

| Rule | AST Node | Example |
|------|----------|---------|
| `assignment` | `AssignStmt` | `x = 5`, `x: int = 5` |
| `function` | `FunctionStmt` | `def foo(x): ...` |
| `class` | `ClassStmt` | `class Foo: ...` |
| `if_stmt` | `IfStmt` | `if x: ...` |
| `for` | `ForStmt` | `for i in range(10): ...` |
| `while_stmt` | `WhileStmt` | `while True: ...` |
| `try_stmt` | `TryStmt` | `try: ... except: ...` |
| `match_stmt` | `MatchStmt` | `match x: case 1: ...` |
| `import_stmt` | `ImportStmt` | `import foo`, `from bar import baz` |
| `return_stmt` | `ReturnStmt` | `return x` |
| `yield_stmt` | `YieldStmt` | `yield x` |

Sources: [codon/parser/peg/grammar.peg:98-302]()

### Function Definition Rule

The function definition rule demonstrates how complex statements are parsed:

```
function_def <-
  / 'def' SPACE NAME _ generics _ params (_ '->' _ expression)? _ ':' {
    auto params = ac<SemVals>(V2).transform<Param>();
    for (auto &p: ac<vector<Param>>(V1))
      params.push_back(p);
    return asts(Function, LOC,
      ac<string>(V0),
      VS.size() == 4 ? ac_expr(VS[3]) : nullptr,
      params,
      nullptr
    );
  }
  / 'def' SPACE NAME _ params (_ '->' _ expression)? _ ':' { ... }
```

This rule:
1. Matches the `def` keyword
2. Captures the function name (`NAME`)
3. Optionally parses generics `[T, U]`
4. Parses parameter list `(args...)`
5. Optionally parses return type `-> Type`
6. Creates a `FunctionStmt` AST node in the semantic action

Sources: [codon/parser/peg/grammar.peg:371-390]()

### Class Definition Rule

```
class_def <- 'class' SPACE NAME _ class_args? _ ':' _ suite {
  vector<Param> generics;
  vector<Expr*> baseClasses;
  if (VS.size() == 3)
    std::tie(generics, baseClasses) = ac<pair<vector<Param>, vector<Expr*>>>(V1);
  vector<Param> args;
  auto suite = (SuiteStmt*)(asts(Suite, LOC));
  auto s = cast<SuiteStmt>(ac_stmt(VS.size() == 3 ? V2 : V1));
  for (auto *i: *s) {
    if (auto a = cast<AssignStmt>(i))
      if (auto ei = cast<IdExpr>(a->getLhs())) {
        args.push_back(Param(a->getSrcInfo(), ei->getValue(), a->getTypeExpr(), a->getRhs()));
        continue;
      }
    suite->addStmt(i);
  }
  ...
}
```

The class rule extracts field declarations from the suite and converts them to `Param` entries, separating them from method definitions.

Sources: [codon/parser/peg/grammar.peg:442-465]()

## Expression Grammar Rules

### Expression Precedence

```mermaid
graph TD
    expressions["expressions<br/>(tuple)"]
    expression["expression<br/>(ternary if)"]
    lambdef["lambdef<br/>(lambda)"]
    pipe["pipe<br/>(|>, ||>)"]
    disjunction["disjunction<br/>(or)"]
    conjunction["conjunction<br/>(and)"]
    inversion["inversion<br/>(not)"]
    comparison["comparison<br/>(==, <, etc)"]
    bitwise_or["bitwise_or<br/>(|)"]
    bitwise_xor["bitwise_xor<br/>(^)"]
    bitwise_and["bitwise_and<br/>(&)"]
    shift_expr["shift_expr<br/>(<<, >>)"]
    sum["sum<br/>(+, -)"]
    term["term<br/>(*, /, %)"]
    factor["factor<br/>(unary +, -, ~)"]
    power["power<br/>(**)"]
    primary["primary<br/>(calls, dots, index)"]
    atom["atom<br/>(literals, ids)"]
    
    expressions --> expression
    expression --> pipe
    pipe --> disjunction
    disjunction --> conjunction
    conjunction --> inversion
    inversion --> comparison
    comparison --> bitwise_or
    bitwise_or --> bitwise_xor
    bitwise_xor --> bitwise_and
    bitwise_and --> shift_expr
    shift_expr --> sum
    sum --> term
    term --> factor
    factor --> power
    power --> primary
    primary --> atom
    
    style expressions fill:#e1f5ff,stroke:#333,stroke-width:2px
    style primary fill:#ffe1e1,stroke:#333,stroke-width:2px
    style atom fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Operator Precedence**: Expression rules are ordered from lowest to highest precedence, implementing standard mathematical operator precedence.

Sources: [codon/parser/peg/grammar.peg:506-594]()

### Binary Operator Chaining

The `chain` helper function creates left-associative binary expressions:

```cpp
Expr *chain(const ParseContext &CTX, peg::SemanticValues &VS, const SrcInfo &LOC) {
  Expr *b = ac_expr(V0);
  for (int i = 1; i < VS.size(); i++)
    b = aste(Binary, LOC, b, VS.token_to_string(i - 1), ac_expr(VS[i]));
  return b;
}
```

Used by rules like:
- `bitwise_or <- bitwise_xor (_ <'|'> _ bitwise_xor)* { return chain(CTX, VS, LOC); }`
- `sum <- term (_ <'+' / '-'> _ term)* { return chain(CTX, VS, LOC); }`

Sources: [codon/parser/peg/grammar.peg:40-45](), [codon/parser/peg/grammar.peg:579-584]()

### Primary Expression Rule

The `primary` rule handles postfix operators (calls, member access, indexing):

```
primary <- atom (_ primary_tail)* {
  auto e = ac<Expr*>(V0);
  for (int i = 1; i < VS.size(); i++) {
    auto p = ac<pair<int, any>>(VS[i]);
    if (p.first == 0) {
      e = aste(Dot, LOC, e, ac<string>(p.second));      // .member
    } else if (p.first == 1) {
      e = aste(Call, LOC, e, ac_expr(p.second));        // genexp
    } else if (p.first == 2) {
      e = aste(Call, LOC, e, ac<vector<CallArg>>(p.second)); // (args)
    } else {
      e = aste(Index, LOC, e, ac_expr(p.second));       // [index]
    }
  }
  return e;
}
```

This allows expressions like `obj.method(arg)[0].field`.

Sources: [codon/parser/peg/grammar.peg:595-610]()

### Atomic Expressions

| Rule | AST Node | Example |
|------|----------|---------|
| `STRING` | `StringExpr` | `"hello"`, `f"value: {x}"` |
| `INT` | `IntExpr` | `42`, `0xFF`, `0b1010` |
| `FLOAT` | `FloatExpr` | `3.14`, `1e-5` |
| `id` (NAME) | `IdExpr` | `variable` |
| `'True'` / `'False'` | `BoolExpr` | `True`, `False` |
| `'None'` | `NoneExpr` | `None` |
| `'...'` | `EllipsisExpr` | `...` |
| `tuple` | `TupleExpr` | `(1, 2, 3)` |
| `listexpr` | `ListExpr` | `[1, 2, 3]` |
| `set` | `SetExpr` | `{1, 2, 3}` |
| `dict` | `DictExpr` | `{a: 1, b: 2}` |

Sources: [codon/parser/peg/grammar.peg:625-677]()

## Import Statement Parsing

### Import Variants

The grammar supports multiple import forms:

```mermaid
graph TB
    import_stmt["import_stmt"]
    import_name["import_name<br/>import foo"]
    import_from["import_from<br/>from foo import bar"]
    
    from_regular["Regular Import<br/>from mod import func"]
    from_c["C Import<br/>from c import func(int) -> int"]
    from_python["Python Import<br/>from python import numpy"]
    from_relative["Relative Import<br/>from ...mod import func"]
    from_star["Star Import<br/>from mod import *"]
    
    import_stmt --> import_name
    import_stmt --> import_from
    
    import_from --> from_regular
    import_from --> from_c
    import_from --> from_python
    import_from --> from_relative
    import_from --> from_star
    
    style import_stmt fill:#e1f5ff,stroke:#333,stroke-width:2px
    style from_c fill:#ffe1e1,stroke:#333,stroke-width:2px
    style from_python fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Import Forms**: Codon supports standard Python imports plus special forms for C and Python interop.

Sources: [codon/parser/peg/grammar.peg:188-250]()

### C Function Import Syntax

```
from_id <-
  / dot_name _ from_params (_ '->' _ expression)? {
    return tuple(
      ac_expr(V0),
      ac<SemVals>(V1).transform<Param>(),
      VS.size() > 2 ? ac_expr(V2) : aste(Id, LOC, "NoneType"),
      true
    );
  }
```

Example: `from c import malloc(int) -> Ptr[byte]`

This creates an `ImportStmt` with:
- `what`: function name
- `args`: parameter types
- `ret`: return type
- `isFunction`: true

Sources: [codon/parser/peg/grammar.peg:227-239]()

## Comprehensions and Generators

### Generator Expression Structure

```mermaid
graph LR
    genexp["genexp"]
    expression["named_expression"]
    for_if["for_if_clauses"]
    for_clause["for ... in ..."]
    if_clause["if condition"]
    
    genexp --> expression
    genexp --> for_if
    for_if --> for_clause
    for_if --> if_clause
    
    style genexp fill:#e1f5ff,stroke:#333,stroke-width:2px
    style for_if fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Generator Expressions**: Created with `GeneratorExpr` nodes containing a value expression and a list of `ForStmt`/`IfStmt` nodes.

Sources: [codon/parser/peg/grammar.peg:655-716]()

### List/Set/Dict Comprehensions

All comprehensions are translated to `GeneratorExpr` with different generator types:

```
listcomp <- '[' _ named_expression SPACE for_if_clauses _ ']' {
  return aste(Generator,
    LOC, CTX.cache, GeneratorExpr::ListGenerator, ac_expr(V0), ac<std::vector<Stmt*>>(V1)
  );
}

setcomp <- '{' _ named_expression SPACE for_if_clauses _ '}' {
  return aste(Generator,
    LOC, CTX.cache, GeneratorExpr::SetGenerator, ac_expr(V0), ac<std::vector<Stmt*>>(V1)
  );
}

dictcomp <- '{' _ kvpair SPACE for_if_clauses _ '}' {
  auto p = ac<Expr*>(V0);
  return aste(Generator,
    LOC, CTX.cache, (*cast<TupleExpr>(p))[0], (*cast<TupleExpr>(p))[1], ac<std::vector<Stmt*>>(V1)
  );
}
```

The `GeneratorExpr` type determines the collection produced.

Sources: [codon/parser/peg/grammar.peg:663-684]()

## Custom Syntax Extension

### Plugin Keyword Support

The grammar supports custom keywords registered by DSL plugins:

```
custom_stmt <-
  / NAME SPACE expression _ ':' _ suite {
    return asts(Custom, LOC, ac<string>(V0), ac_expr(V1), ac_stmt(V2));
  }
  / NAME _ ':' _ suite {
    return asts(Custom, LOC, ac<string>(V0), nullptr, ac_stmt(V2));
  }
custom_stmt__PREDICATE {
  auto kwd = ac<string>(V0);
  return CTX.hasCustomStmtKeyword(kwd, VS.choice() == 0);
}

custom_small_stmt <- NAME SPACE expressions {
  return any(asts(Custom, LOC, ac<string>(V0), ac_expr(V1), nullptr));
}
custom_small_stmt__PREDICATE {
  auto kwd = ac<string>(V0);
  return CTX.hasCustomExprStmt(kwd);
}
```

The `__PREDICATE` suffix creates a semantic predicate that checks if the keyword is registered in `ParseContext`. This allows plugins to add new statement forms like:

```python
@gpu
def kernel():
    gpu_parallel:  # custom keyword
        ...
```

Sources: [codon/parser/peg/grammar.peg:477-495]()

### ParseContext Interface

The `ParseContext` class tracks custom keywords:

```cpp
class ParseContext {
  bool hasCustomStmtKeyword(const std::string &kwd, bool hasExpr) const;
  bool hasCustomExprStmt(const std::string &kwd) const;
  // ...
};
```

Plugins register keywords via the DSL interface (see [Plugin System](#3.2)).

Sources: [codon/parser/peg/grammar.peg:484-494]()

## F-String Parsing

### F-String Grammar

F-strings support Python-style format specifications:

```
fstring <- fstring_prefix _ fstring_tail? _ !. {
  StringExpr::FormatSpec fs {"", "", ""};
  auto [e, t] = ac<std::pair<Expr *, string>>(V0);
  fs.text = t;
  if (VS.size() > 1) {
    auto [c, s] = ac<std::pair<string, string>>(V1);
    fs.conversion = c;
    fs.spec = s;
  }
  return make_pair(e, fs);
}

fstring_prefix <- star_expressions _ '='? {
  auto text = VS.sv();
  return make_pair(ac_expr(V0),
                   string(!VS.sv().empty() && VS.sv().back() == '=' ? VS.sv() : ""));
}

fstring_conversion <- "!" ("s" / "r" / "a") { return string(VS.sv().substr(1)); }
fstring_spec <- ':' format_spec { return ac<string>(V0); }
```

Example: `f"value={x!r:10.2f}"` is parsed as:
- Expression: `x`
- Conversion: `"r"` (repr)
- Format spec: `"10.2f"`
- Text: `"value="`

Sources: [codon/parser/peg/grammar.peg:59-82]()

## Error Handling

### Parse Errors

The PEG parser automatically reports syntax errors with line and column information. Common error scenarios:

1. **Indentation Errors**: Tracked via `INDENT`, `DEDENT`, `SAMEDENT` tokens
2. **Unmatched Brackets**: PEG backtracking finds the correct alternative
3. **Invalid Syntax**: Failed rule matches propagate up
4. **Custom Error Messages**: The `^` operator marks expected tokens

Example with error marker:
```
assignment <- star_expression _ augassign '=' ^ _ star_expressions
```

The `^` after `'='` indicates that this token is expected, improving error messages.

Sources: [codon/parser/peg/grammar.peg:138-141]()

## Terminal Rules

### Lexical Tokens

| Rule | Pattern | Example |
|------|---------|---------|
| `NAME` | `[a-zA-Z_][a-zA-Z_0-9]*` (excluding keywords) | `variable`, `_tmp` |
| `INT` | `DECINT / HEXINT / BININT` | `42`, `0xFF`, `0b101` |
| `FLOAT` | `PTFLOAT / EXPFLOAT` | `3.14`, `1e-5` |
| `STRING` | Quoted strings (single/double/triple) | `"hello"`, `'''text'''` |
| `SPACE` | Whitespace (excluding newlines) | ` `, `\t` |
| `EOL` | End of line | `\n`, `\r\n` |
| `INDENT` | Indentation increase | (automatic) |
| `DEDENT` | Indentation decrease | (automatic) |

Sources: [codon/parser/peg/grammar.peg:780-850]()

### Number Literals

```
INT <- (BININT / HEXINT / DECINT) { return string(VS.sv()); }
BININT <- <'0' [bB] [0-1] ('_'* [0-1])*>
HEXINT <- <'0' [xX] [0-9a-fA-F] ('_'? [0-9a-fA-F])*>
DECINT <- <[0-9] ('_'? [0-9])*>

FLOAT <- (EXPFLOAT / PTFLOAT) { return string(VS.sv()); }
PTFLOAT <- DECINT? '.' DECINT / DECINT '.'
EXPFLOAT <- (PTFLOAT / DECINT) [eE] <'+' / '-'>? DECINT
```

Supports Python 3 numeric literals including underscores for readability: `1_000_000`.

Sources: [codon/parser/peg/grammar.peg:780-786]()

## Integration with AST

### Node Creation Flow

```mermaid
graph TB
    GrammarRule["Grammar Rule<br/>Matches input"]
    SemanticAction["Semantic Action<br/>C++ code block"]
    Cache["Cache::N<T><br/>Allocate node"]
    Constructor["Node Constructor<br/>e.g., IntExpr()"]
    SetSrcInfo["setSrcInfo()<br/>Attach location"]
    ASTNode["AST Node<br/>Expr* or Stmt*"]
    
    GrammarRule --> SemanticAction
    SemanticAction --> Cache
    Cache --> Constructor
    Constructor --> SetSrcInfo
    SetSrcInfo --> ASTNode
    
    style SemanticAction fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Cache fill:#ffe1e1,stroke:#333,stroke-width:2px
    style ASTNode fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**AST Construction**: Every grammar rule with a semantic action creates AST nodes via the `Cache` allocator.

Sources: [codon/parser/peg/grammar.peg:21-28]()

### Example: Assignment Statement

Input: `x: int = 5`

Grammar rule:
```
assignment <-
  / id _ ':' _ expression (_ '=' _ star_expressions)? {
    return asts(Assign, LOC,
      ac_expr(V0), VS.size() > 2 ? ac_expr(V2) : nullptr, ac_expr(V1)
    );
  }
```

AST created:
```
AssignStmt(
  lhs: IdExpr("x"),
  rhs: IntExpr("5"),
  type: IdExpr("int")
)
```

Sources: [codon/parser/peg/grammar.peg:118-122](), [codon/parser/ast/stmt.cpp:92-103]()

### SuiteStmt Flattening

After parsing, `SuiteStmt` nodes may be nested. The `flatten()` method removes nesting:

```cpp
void SuiteStmt::flatten() {
  std::vector<Stmt *> ns;
  for (auto &s : items) {
    if (!s)
      continue;
    if (!cast<SuiteStmt>(s)) {
      ns.push_back(s);
    } else {
      for (auto *ss : *cast<SuiteStmt>(s))
        ns.push_back(ss);
    }
  }
  items = ns;
}
```

This ensures statements at the same scope level are in a flat list.

Sources: [codon/parser/ast/stmt.cpp:52-65]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/types/class.cpp](codon/parser/ast/types/class.cpp)
- [codon/parser/ast/types/class.h](codon/parser/ast/types/class.h)
- [codon/parser/ast/types/function.cpp](codon/parser/ast/types/function.cpp)
- [codon/parser/ast/types/function.h](codon/parser/ast/types/function.h)
- [codon/parser/ast/types/link.cpp](codon/parser/ast/types/link.cpp)
- [codon/parser/ast/types/link.h](codon/parser/ast/types/link.h)
- [codon/parser/ast/types/type.h](codon/parser/ast/types/type.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



The Codon type system implements Hindley-Milner type inference with Algorithm W, providing static type checking while maintaining Python-like syntax. This page documents the type representation architecture and the type inference mechanisms. For details on how the type checker applies these mechanisms to AST nodes, see [Type Checking](4.4).

## Type Representation Hierarchy

All types in Codon are represented by C++ classes that inherit from the abstract `Type` base class. The hierarchy is designed to support unification-based type inference and generic type instantiation.

**Type Hierarchy Class Structure**

```mermaid
classDiagram
    class Type {
        <<abstract>>
        +SrcInfo srcInfo
        +Cache* cache
        +unify(Type*, Unification*) int
        +generalize(int) TypePtr
        +instantiate(int, int*, map*) TypePtr
        +canRealize() bool
        +hasUnbounds(bool) bool
        +debugString(char) string
        +realizedName() string
    }
    
    class LinkType {
        +Kind kind
        +int id
        +int level
        +TypePtr type
        +LiteralKind staticKind
        +Trait* trait
        +TypePtr defaultType
        +string genericName
    }
    
    class ClassType {
        +string name
        +vector~Generic~ generics
        +vector~Generic~ hiddenGenerics
        +bool isTuple
        +getPartial() ClassType*
        +getPartialFunc() FuncType*
    }
    
    class FuncType {
        +FunctionStmt* ast
        +vector~Generic~ funcGenerics
        +TypePtr funcParent
        +getRetType() Type*
        +getFuncName() string
    }
    
    class StaticType {
        +StaticValue expr
        +getStaticExpr() Expr*
        +getNonStaticType() Type*
    }
    
    class UnionType {
        +vector~TypePtr~ pendingTypes
        +bool sealed
        +addType(ClassType*) bool
        +seal()
        +getRealizationTypes() vector
    }
    
    Type <|-- LinkType
    Type <|-- ClassType
    ClassType <|-- FuncType
    Type <|-- StaticType
    Type <|-- UnionType
```

Sources: [codon/parser/ast/types/type.h:40-112](), [codon/parser/ast/types/link.h:15-74](), [codon/parser/ast/types/class.h:18-85](), [codon/parser/ast/types/function.h:23-62]()

### Type Base Class

The `Type` class in [codon/parser/ast/types/type.h:40-112]() defines the interface for all type operations:

- **`unify(Type*, Unification*)`**: Destructive unification operation that attempts to make two types compatible, returning a score (-1 for failure, ≥0 for success). Higher scores indicate better matches.
- **`generalize(int atLevel)`**: Converts unbound types at or below the specified level into generic types (e.g., `?1` → `T`).
- **`instantiate(int atLevel, int* unboundCount, map*)`**: Creates a fresh copy of the type with new unbound variables for generics.
- **`canRealize()`**: Returns true if the type has no unresolved unbound variables and can be lowered to IR.
- **`hasUnbounds(bool)`**: Checks if the type contains any unbound type variables.

Sources: [codon/parser/ast/types/type.h:40-112]()

### ClassType

`ClassType` represents all class/record types in Codon, including built-in types like `int`, `str`, `Tuple`, and user-defined classes. Each `ClassType` has:

- **`name`**: The canonical type name (e.g., `"Tuple"`, `"Optional"`, `"List"`)
- **`generics`**: A vector of `Generic` objects representing type parameters (e.g., `T` in `List[T]`)
- **`isTuple`**: Flag indicating if this is a record type (tuple/value type) vs reference type

```mermaid
graph LR
    ClassType["ClassType"] --> Generic1["Generic: name='T'<br/>type=LinkType<br/>id=1"]
    ClassType --> Generic2["Generic: name='U'<br/>type=ClassType('int')<br/>id=2"]
    
    Generic1 --> LinkUnbound["LinkType<br/>kind=Unbound<br/>id=42"]
    Generic2 --> ConcreteInt["ClassType<br/>name='int'"]
```

Sources: [codon/parser/ast/types/class.h:18-85](), [codon/parser/ast/types/class.cpp:45-51]()

### FuncType

`FuncType` extends `ClassType` to represent function types, inheriting from the `Function[T, TR]` class type. Key fields:

- **`ast`**: Pointer to the `FunctionStmt` AST node defining this function
- **`funcGenerics`**: Function-level generics (e.g., `T` in `def foo[T](x: T)`)
- **`funcParent`**: The enclosing class or function, if any

The base `ClassType` generics represent the function signature: argument types as a tuple and the return type.

Sources: [codon/parser/ast/types/function.h:23-62](), [codon/parser/ast/types/function.cpp:13-16]()

## LinkType and Type Variables

`LinkType` is the central type for representing type variables and implements the three states needed for Algorithm W:

**LinkType States**

| State | Description | Usage |
|-------|-------------|-------|
| **`Unbound`** | Unknown type variable (e.g., `?42`) | Fresh type variables during inference |
| **`Generic`** | Generic type parameter (e.g., `T`, `#1`) | Quantified variables in function/class signatures |
| **`Link`** | Pointer to another type | Result of unification |

```mermaid
stateDiagram-v2
    [*] --> Unbound: instantiate()
    Unbound --> Link: unify() success
    Generic --> Unbound: instantiate()
    Unbound --> Generic: generalize()
    Link --> [*]: follow()
    
    note right of Unbound
        id: unique identifier
        level: nesting depth
        trait: optional constraint
        defaultType: fallback
    end note
    
    note right of Generic
        id: parameter index
        genericName: display name
        staticKind: compile-time flag
    end note
    
    note right of Link
        type: pointer to target
        (follows transitively)
    end note
```

Sources: [codon/parser/ast/types/link.h:15-74](), [codon/parser/ast/types/link.cpp:13-30]()

### Type Variable States in Detail

**Unbound**: Created during type inference with a unique ID and a nesting level. The `level` field prevents invalid generalizations by tracking the scope depth where the variable was created. The optional `trait` field allows constraining unbound types (e.g., requiring a type to have certain methods).

**Generic**: Represents a type parameter in a generic definition. The `genericName` field stores the user-visible name (e.g., `"T"`), while `id` identifies the parameter uniquely. The `staticKind` field indicates if this is a compile-time static parameter (e.g., `N` in `Int[N]`).

**Link**: Points to the resolved type after unification. The `follow()` method follows chains of links transitively to reach the final type.

Sources: [codon/parser/ast/types/link.cpp:13-30](), [codon/parser/ast/types/link.cpp:31-121]()

## Type Inference with Algorithm W

Codon implements Hindley-Milner type inference using Algorithm W. The core operation is destructive unification that modifies types in place.

**Unification Process**

```mermaid
flowchart TD
    Start["unify(Type* a, Type* b)"] --> CheckIdentity{"a == b?"}
    CheckIdentity -->|Yes| Return1["return 0 (already unified)"]
    CheckIdentity -->|No| CheckLink{"Is a LinkType?"}
    
    CheckLink -->|"Link"| FollowA["Follow a to target"]
    CheckLink -->|"Unbound/Generic"| UnifyUnbound["Unify unbound variable"]
    CheckLink -->|"No"| CheckClass{"Is a ClassType?"}
    
    UnifyUnbound --> OccursCheck{"a occurs in b?"}
    OccursCheck -->|Yes| Return2["return -1 (recursive)"]
    OccursCheck -->|No| UpdateLevel["Update level if needed"]
    UpdateLevel --> MakeLink["a.kind = Link<br/>a.type = b"]
    MakeLink --> RecordUndo["Record in undo.linked"]
    RecordUndo --> Return3["return 1 + complexity"]
    
    CheckClass -->|Yes| UnifyClass["ClassType::unify()"]
    UnifyClass --> CheckNames{"Names match?"}
    CheckNames -->|No| Return4["return -1"]
    CheckNames -->|Yes| UnifyGenerics["Unify each generic"]
    UnifyGenerics --> Return5["return sum of scores"]
    
    FollowA --> Start
```

Sources: [codon/parser/ast/types/link.cpp:31-121](), [codon/parser/ast/types/class.cpp:53-159]()

### Unification Algorithm Implementation

The `TypecheckVisitor::unify()` method in [codon/parser/visitors/typecheck/infer.cpp:26-43]() wraps the destructive `Type::unify()` operation with error handling:

1. Check if types are compatible using `(*a) << b` (a non-destructive check)
2. If incompatible, attempt unification anyway to gather context
3. Report an error with pretty-printed type names if unification fails

The destructive unification is necessary because it maintains referential sharing—when two type variables are unified, all references to them see the update immediately. The `Unification` object tracks changes for potential rollback.

Sources: [codon/parser/visitors/typecheck/infer.cpp:26-43]()

### Type Inference Loop

`TypecheckVisitor::inferTypes()` implements the main inference loop in [codon/parser/visitors/typecheck/infer.cpp:47-167]():

1. **Iteration**: Loop up to `MAX_TYPECHECK_ITER` (1000) times
2. **Transform**: Apply `TypecheckVisitor::transform()` to traverse and type-check the AST
3. **Progress Check**: Track `ctx->changedNodes` to detect when new nodes are fully typed
4. **Default Resolution**: If no progress, try unifying unbounds with their `defaultType`
5. **Completion**: Exit when `stmt->isDone()` returns true

```mermaid
flowchart LR
    Iter["Iteration i"] --> Transform["transform(stmt)"]
    Transform --> Check{"changedNodes > 0?"}
    Check -->|Yes| Iter
    Check -->|No| Defaults["Try defaultType"]
    Defaults --> CheckDone{"stmt.isDone()?"}
    CheckDone -->|Yes| Done["Success"]
    CheckDone -->|No| Error["Type error"]
```

Sources: [codon/parser/visitors/typecheck/infer.cpp:47-167]()

## Type Realization

Type realization converts generic types with all variables resolved into concrete types suitable for code generation. This process creates IR type objects and function instances.

**Realization Pipeline**

```mermaid
flowchart TD
    Start["realize(Type*)"] --> Check{"canRealize()?"}
    Check -->|No| Fail["return nullptr"]
    Check -->|Yes| TypeCheck{"Type kind?"}
    
    TypeCheck -->|FuncType| RealizeFunc["realizeFunc()"]
    TypeCheck -->|ClassType| RealizeType["realizeType()"]
    
    RealizeFunc --> CheckCache1{"Already realized?"}
    CheckCache1 -->|Yes| Return1["return cached"]
    CheckCache1 -->|No| CloneAST["Clone function AST"]
    CloneAST --> Instantiate1["Instantiate generics"]
    Instantiate1 --> InferBody["inferTypes(suite)"]
    InferBody --> CreateIR1["makeIRFunction()"]
    CreateIR1 --> CacheResult1["Store in realizations map"]
    
    RealizeType --> CheckCache2{"Already realized?"}
    CheckCache2 -->|Yes| Return2["return cached"]
    CheckCache2 -->|No| RealizeFields["Realize all field types"]
    RealizeFields --> CreateIR2["makeIRType()"]
    CreateIR2 --> CacheResult2["Store in realizations map"]
    
    CacheResult1 --> Return3["return FuncType*"]
    CacheResult2 --> Return4["return ClassType*"]
```

Sources: [codon/parser/visitors/typecheck/infer.cpp:172-232](), [codon/parser/visitors/typecheck/infer.cpp:337-540](), [codon/parser/visitors/typecheck/infer.cpp:236-335]()

### Class Realization

`realizeType()` in [codon/parser/visitors/typecheck/infer.cpp:236-335]() realizes a `ClassType`:

1. **Check Cache**: Look up `realizations[realizedName()]` in the class's cache
2. **Realize Generics**: Recursively realize all generic type parameters
3. **Realize Fields**: Ensure all field types can be realized
4. **Create IR Type**: Call `makeIRType()` to create the LLVM IR type representation
5. **Store Realization**: Save the realized type in `Cache::Class::realizations`

The `realizedName()` includes the fully instantiated generics (e.g., `"List[int]"` vs `"List[T]"`).

Sources: [codon/parser/visitors/typecheck/infer.cpp:236-335]()

### Function Realization

`realizeFunc()` in [codon/parser/visitors/typecheck/infer.cpp:337-540]() realizes a `FuncType`:

1. **Clone AST**: Create a fresh copy of the generic function's AST
2. **Populate Scope**: Add function arguments and generics to the type context
3. **Infer Body**: Run `inferTypes()` on the function body
4. **Create IR**: Call `makeIRFunction()` to create the IR function stub
5. **Add to Pending**: Insert into `pendingRealizations` for later code generation

The realization map stores multiple realizations per function, keyed by `realizedName()` which includes all type parameters.

Sources: [codon/parser/visitors/typecheck/infer.cpp:337-540]()

## Type Realization

Type realization is the process of transforming generic types into concrete types that can be used for code generation. This includes:

1. Resolving all type variables
2. Creating LLVM IR representations of types
3. Generating code for generic functions with specific type parameters

```mermaid
flowchart TD
    A["realize(TypePtr)"] --> B{"Can type be realized?"}
    B -->|"No"| C["Return nullptr"]
    B -->|"Yes"| D{"Is it a Static type?"}
    D -->|"Yes"| E["Return type as-is"]
    D -->|"No"| F{"Is it a Function?"}
    F -->|"Yes"| G["realizeFunc()"]
    F -->|"No"| H{"Is it a Class?"}
    H -->|"Yes"| I["realizeType()"]
    G --> J["Return realized type"]
    I --> J
```

Sources: [codon/parser/visitors/typecheck/infer.cpp:142-208](), [codon/parser/visitors/typecheck/infer.cpp:212-307](), [codon/parser/visitors/typecheck/infer.cpp:309-419]()

## Special Type Systems

### Static Types

`StaticType` represents compile-time known values stored in the type system. These appear as static generics like `N` in `Int[N]` or `Literal[int]` parameters.

**Static Type Kinds**:
- **`LiteralKind::Int`**: Integer literals (e.g., `16` in `Int[16]`)
- **`LiteralKind::String`**: String literals
- **`LiteralKind::Bool`**: Boolean literals

Static types have an `expr` field storing the compile-time value and a `getNonStaticType()` method to get the runtime equivalent (e.g., `Literal[int]` → `int`).

```mermaid
graph TD
    StaticType["StaticType"] --> Kind{"LiteralKind"}
    Kind -->|Int| IntStatic["IntStaticType<br/>value: int64_t"]
    Kind -->|String| StrStatic["StrStaticType<br/>value: string"]
    Kind -->|Bool| BoolStatic["BoolStaticType<br/>value: bool"]
    
    StaticType --> Underlying["getNonStaticType()"]
    Underlying --> Runtime["Runtime type<br/>(int, str, bool)"]
```

Sources: [codon/parser/ast/types/static.h:1-89]()

### Union Types

`UnionType` represents sum types that can hold a value of any member type. The union has:

- **`pendingTypes`**: Vector of possible types (initially may contain unbounds)
- **`sealed`**: Flag indicating if the union type set is finalized
- **`addType()`**: Method to dynamically add new types during inference
- **`seal()`**: Finalizes the type set and prevents further additions

Union types track which type they currently hold using a tag byte at runtime. The compiler generates dispatch code in `__internal__.union_member()` and `__internal__.union_call()` to invoke methods on the current type.

```mermaid
flowchart LR
    UnionType["Union[T1, T2, T3]"] --> Tag["byte tag<br/>(0, 1, or 2)"]
    UnionType --> Data["union data<br/>(largest type)"]
    
    Access["Access member"] --> CheckTag["union_get_tag()"]
    CheckTag --> Dispatch["Dispatch to<br/>T1, T2, or T3"]
    Dispatch --> Extract["union_get_data()"]
```

Sources: [codon/parser/ast/types/union.h:1-69](), [stdlib/internal/internal.codon:207-281]()

### Optional Types

`Optional[T]` is a special case of `ClassType` with name `"Optional"` and one generic parameter. The implementation varies by the underlying type:

**Reference Types**: Represented as a nullable pointer
```mermaid
graph LR
    OptRef["Optional[RefType]"] --> Null["nullptr = None"]
    OptRef --> NonNull["non-null = Some(value)"]
```

**Tuple Types**: Represented as a struct with a boolean flag
```mermaid
graph LR
    OptTuple["Optional[TupleType]"] --> Flag["bool hasValue"]
    OptTuple --> Value["TupleType data"]
```

The compiler provides special intrinsics in [stdlib/internal/internal.codon:394-458]():
- `opt_ref_new()` / `opt_tuple_new()`: Create empty Optional
- `opt_ref_new_arg()` / `opt_tuple_new_arg()`: Create from value
- `opt_ref_bool()` / `opt_tuple_bool()`: Check if has value
- `opt_ref_invert()` / `opt_tuple_invert()`: Unwrap value

Sources: [codon/parser/ast/types/class.cpp:161-175](), [stdlib/internal/internal.codon:394-458]()

### Partial Types

Partial types represent partially applied functions. A `ClassType` with name `"Partial"` has:
- **Generic 0**: The underlying `FuncType`
- **Generic 1**: A tuple of the known argument types
- **`getPartialMask()`**: Returns a string encoding which arguments are provided

The mask uses:
- `'0'` (Missing): Argument not yet provided
- `'1'` (Included): Argument stored in the partial
- `'2'` (Default): Argument will use default value

```mermaid
graph TD
    Partial["Partial[fn, Tuple[T1, T2]]"] --> Mask["mask = '010100'"]
    Mask --> Stored["Stored args:<br/>positions 1, 3"]
    Mask --> Missing["Missing args:<br/>positions 0, 2, 4, 5"]
    
    Call["Call partial(x, y)"] --> Fill["Fill missing<br/>slots 0, 2"]
    Fill --> Invoke["Invoke underlying<br/>fn(x, arg1, y, arg3)"]
```

Sources: [codon/parser/ast/types/class.cpp:198-225](), [codon/parser/visitors/typecheck/call.cpp:69-230]()

## Function Overloading and Generic Functions

Codon supports function overloading and generic functions, allowing multiple function implementations to share the same name.

### Function Overloading

Multiple functions with the same name but different parameter types can be defined using the `@overload` decorator:

```python
def foo(x: int):
    return 1, x

@overload
def foo(x, y):
    return 2, x, y
```

The compiler selects the most appropriate overload based on the argument types at the call site.

Sources: [test/parser/types.codon:1225-1269](), [test/parser/types.codon:1271-1277]()

### Generic Functions

Functions can be parameterized with type variables using the syntax `def func[T](arg: T)`:

```python
def map[T, S](l: List[T], f: Callable[[T], S]):
    return [f(x) for x in l]
```

Generic functions are instantiated with concrete types when called, and the compiler generates specialized versions for each set of type parameters.

Sources: [test/parser/types.codon:29-37](), [test/parser/types.codon:528-568]()

## Type System Implementation

Codon's type system is implemented as a hierarchy of C++ classes that represent different kinds of types.

```mermaid
classDiagram
    class "Type" {
        +getSrcInfo()
        +unify(Type*, Unification*)
        +canRealize()
        +prettyString()
    }
    class "LinkType" {
        +kind: LinkType::Kind
        +defaultType
    }
    class "ClassType" {
        +name: string
        +generics: vector~Generic~
        +getRecord()
        +getFunc()
        +getPartial()
    }
    class "FuncType" {
        +ast: FunctionStmt
        +funcGenerics: vector~Generic~
        +getRetType()
        +getArgTypes()
    }
    class "StaticType" {
        +expr: StaticValue
        +isStaticType()
    }
    class "UnionType" {
        +pendingTypes: vector~TypePtr~
        +isSealed()
        +addType()
        +seal()
    }
    "Type" <|-- "LinkType"
    "Type" <|-- "ClassType"
    "Type" <|-- "FuncType"
    "Type" <|-- "StaticType"
    "Type" <|-- "UnionType"
```

Sources: [codon/parser/ast/types.h:1-12]()

### Type Checking Call Expressions

Call expressions involve complex type-checking to handle overloading, generics, partial application, keyword arguments, and varargs. The process includes:

1. Transforming and expanding arguments
2. Identifying and handling partial calls
3. Reordering arguments to match function signatures
4. Unifying argument types with the function's parameter types
5. Handling special cases like constructors, static method calls, etc.

Sources: [codon/parser/visitors/typecheck/call.cpp:42-159](), [codon/parser/visitors/typecheck/call.cpp:164-219](), [codon/parser/visitors/typecheck/call.cpp:225-286](), [codon/parser/visitors/typecheck/call.cpp:292-487](), [codon/parser/visitors/typecheck/call.cpp:494-558]()

## Conclusion

Codon's type system provides a powerful foundation for static type checking while maintaining Python-like syntax. It combines the expressiveness of Python with the performance benefits of static typing. The system supports advanced features like generics, union types, function overloading, and static type parameters, enabling both flexibility and performance.

---

# Page: Type Representation

# Type Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/types/class.cpp](codon/parser/ast/types/class.cpp)
- [codon/parser/ast/types/class.h](codon/parser/ast/types/class.h)
- [codon/parser/ast/types/function.cpp](codon/parser/ast/types/function.cpp)
- [codon/parser/ast/types/function.h](codon/parser/ast/types/function.h)
- [codon/parser/ast/types/link.cpp](codon/parser/ast/types/link.cpp)
- [codon/parser/ast/types/link.h](codon/parser/ast/types/link.h)
- [codon/parser/ast/types/type.h](codon/parser/ast/types/type.h)

</details>



This page documents the internal representation of types in the Codon compiler's type system. It covers the data structures used to represent types during compilation, including the type hierarchy, generic parameters, and type variable states. For information about how types are unified and inferred, see [Type Inference and Unification](#4.3.2). For how types are checked during semantic analysis, see [Type Checking](#4.4).

## Type System Architecture

The Codon type system represents all types as instances of classes derived from the `Type` base class. The system uses a shared pointer model where types are mutable and can be modified during type inference. Each type maintains a pointer to the `Cache` object which holds global compilation state.

**Type Class Hierarchy**

```mermaid
graph TB
    Type["Type<br/>(base class)"]
    Type --> ClassType["ClassType<br/>Classes, tuples, unions"]
    Type --> LinkType["LinkType<br/>Type variables & links"]
    ClassType --> FuncType["FuncType<br/>Function signatures"]
    
    Type -.interface.-> unify["unify(Type*, Unification*)"]
    Type -.interface.-> generalize["generalize(int atLevel)"]
    Type -.interface.-> instantiate["instantiate(...)"]
    Type -.interface.-> canRealize["canRealize()"]
    Type -.interface.-> debugString["debugString(char mode)"]
    
    ClassType -.has.-> Generic["Generic struct<br/>name, type, id, staticKind"]
    LinkType -.has.-> Kind["Kind enum<br/>Unbound | Generic | Link"]
    FuncType -.has.-> FunctionStmt["FunctionStmt* ast"]
```

Sources: [codon/parser/ast/types/type.h:40-132](), [codon/parser/ast/types/class.h:18-86](), [codon/parser/ast/types/function.h:23-62](), [codon/parser/ast/types/link.h:15-74]()

## The Type Base Class

The `Type` class defines the interface for all types in the system. It provides three core operations required for Hindley-Milner type inference: `unify`, `generalize`, and `instantiate`.

### Core Interface

| Method | Purpose | Returns |
|--------|---------|---------|
| `unify(Type*, Unification*)` | Unify two types destructively | Score: -1 (failure) or ≥0 (success) |
| `generalize(int atLevel)` | Convert unbounds to generics | New type with generics |
| `instantiate(int atLevel, ...)` | Convert generics to unbounds | New type with fresh unbounds |
| `follow()` | Follow `LinkType` chains | Final type |
| `canRealize()` | Check if type can be realized | `true` if realizable |
| `isInstantiated()` | Check if fully instantiated | `true` if no unbounds/generics |

Sources: [codon/parser/ast/types/type.h:58-96]()

### Unification Tracking

The `Type::Unification` structure tracks destructive modifications during unification to support rollback:

```mermaid
graph LR
    Unification["Type::Unification"]
    Unification --> linked["linked: vector&lt;TypePtr&gt;<br/>Types that were linked"]
    Unification --> leveled["leveled: vector&lt;pair&lt;TypePtr, int&gt;&gt;<br/>Types whose level changed"]
    Unification --> traits["traits: vector&lt;TypePtr&gt;<br/>Types with assigned traits"]
    Unification --> statics["statics: vector&lt;TypePtr&gt;<br/>Types with changed static status"]
    
    Unification --> undo["undo()<br/>Reverse all modifications"]
```

The unification process is destructive - it modifies both types being unified. The `Unification` structure records all changes so they can be reversed if needed during type inference iterations.

Sources: [codon/parser/ast/types/type.h:43-56]()

### Type Identification Methods

The `Type` base class provides virtual methods that return casts to specific type subclasses:

| Method | Returns | Purpose |
|--------|---------|---------|
| `getFunc()` | `FuncType*` | Cast to function type |
| `getClass()` | `ClassType*` | Cast to class type |
| `getPartial()` | `ClassType*` | Cast to partial application type |
| `getLink()` | `LinkType*` | Cast to link type |
| `getUnbound()` | `LinkType*` | Cast to unbound type variable |
| `getStatic()` | `StaticType*` | Cast to static type |
| `getIntStatic()` | `IntStaticType*` | Cast to integer static |
| `getStrStatic()` | `StrStaticType*` | Cast to string static |
| `getBoolStatic()` | `BoolStaticType*` | Cast to boolean static |
| `getUnion()` | `UnionType*` | Cast to union type |

These methods return `nullptr` for incompatible types and avoid explicit casting throughout the codebase.

Sources: [codon/parser/ast/types/type.h:110-119]()

## ClassType: Classes and Concrete Types

`ClassType` represents all concrete types in Codon including classes, tuples, named tuples, unions, and partial applications. Each `ClassType` has a name and a list of generic parameters.

### ClassType Structure

```mermaid
graph TB
    ClassType["ClassType"]
    ClassType --> name["name: string<br/>Canonical type name"]
    ClassType --> generics["generics: vector&lt;Generic&gt;<br/>Type parameters"]
    ClassType --> hiddenGenerics["hiddenGenerics: vector&lt;Generic&gt;<br/>Hidden type parameters"]
    ClassType --> isTuple["isTuple: bool<br/>Whether this is a tuple"]
    
    Generic["Generic struct"]
    Generic --> gname["name: string<br/>Parameter name"]
    Generic --> gid["id: int<br/>Unique identifier"]
    Generic --> gtype["type: TypePtr<br/>Resolved type"]
    Generic --> gstatic["staticKind: LiteralKind<br/>Runtime|Int|String|Bool"]
    
    generics -.contains.-> Generic
```

Sources: [codon/parser/ast/types/class.h:18-86](), [codon/parser/ast/types/class.cpp:45-51]()

### Generic Parameters

Each generic parameter in a `ClassType` is represented by the `Generic` struct with four fields:

- **name**: The parameter name (e.g., `"T"`, `"K"`, `"V"`)
- **id**: A unique numeric identifier for the generic
- **type**: A `TypePtr` pointing to the resolved type (or a `LinkType` if unresolved)
- **staticKind**: Indicates if this is a static parameter (e.g., `N` in `Int[N]`)

The `Generic` struct provides its own `generalize()` and `instantiate()` methods that handle static types specially - non-static references to static types are converted to their non-static equivalents.

Sources: [codon/parser/ast/types/class.h:23-43](), [codon/parser/ast/types/class.cpp:12-43]()

### Special ClassType Instances

**ClassType Examples by Name**

```mermaid
graph LR
    subgraph "Basic Types"
        Int["int"]
        IntN["Int[N: int]<br/>generics: [N]"]
        Float["float"]
        Str["str"]
    end
    
    subgraph "Container Types"
        List["List[T]<br/>generics: [T]"]
        Dict["Dict[K,V]<br/>generics: [K, V]"]
        Tuple["Tuple[T1, T2, ...]<br/>generics: [T1, T2, ...]"]
    end
    
    subgraph "Special Types"
        Union["Union[T1|T2|...]<br/>generics: [Tuple[T1,T2,...]]"]
        Partial["Partial[...]<br/>generics: [mask, args, kwargs, func]"]
        NTuple["__NTuple__[N, T]<br/>generics: [N, T]"]
    end
```

**Tuple Types**: When `isTuple` is `true`, the type is a record/tuple. Regular tuples have name `TYPE_TUPLE`, while named tuples have name `"NamedTuple"` with a static int generic pointing to the tuple ID in `cache->generatedTupleNames`.

**Union Types**: Union types have name `"Union"` with a single generic containing a tuple of the union members. The `realizedName()` formats these as `"T1 | T2 | ..."`.

**Partial Types**: Partial application types have name `"Partial"` with four generics:
1. A string static containing the mask of applied arguments
2. A tuple of instantiated argument types
3. A named tuple of keyword arguments
4. A wrapper tuple containing the function type

Sources: [codon/parser/ast/types/class.cpp:232-354]()

### ClassType Unification

The `ClassType::unify()` method implements special cases for type compatibility:

**Special Unification Cases**

```mermaid
graph TD
    start["unify(Type* typ)"]
    start --> check1{"typ is ClassType?"}
    check1 -->|Yes| check2{"Special case?"}
    check1 -->|No| link["Handle LinkType"]
    
    check2 -->|"int ↔ Int[64]"| int_case["Unify with Int[64]"]
    check2 -->|"unrealized_type"| unrealized["Instantiate and unify"]
    check2 -->|"__NTuple__"| ntuple["Handle N-tuple unification"]
    check2 -->|"Normal"| normal["Check names match"]
    
    normal --> generics["Unify all generics"]
    generics --> hidden["Unify hidden generics"]
    hidden --> return["Return score"]
    
    int_case --> return
    unrealized --> return
    ntuple --> return
    link --> return
```

Key unification rules:
- `int` and `Int[64]` are compatible
- `unrealized_type` instantiates both sides before unifying
- `__NTuple__[N, T]` can unify with regular tuples if sizes match
- Type names must match exactly for normal classes
- Generic counts must match

Sources: [codon/parser/ast/types/class.cpp:53-158]()

## FuncType: Function Types

`FuncType` extends `ClassType` to represent function signatures. It inherits a `ClassType` base that realizes `Function[args_tuple, return_type]` and adds function-specific metadata.

### FuncType Structure

```mermaid
graph TB
    FuncType["FuncType extends ClassType"]
    FuncType --> base["ClassType base<br/>Function[args, return]"]
    FuncType --> ast["ast: FunctionStmt*<br/>Canonical AST node"]
    FuncType --> funcGenerics["funcGenerics: vector&lt;Generic&gt;<br/>Function-level generics"]
    FuncType --> funcParent["funcParent: TypePtr<br/>Enclosing class/function"]
    
    base --> generics0["generics[0]: Tuple[arg types]"]
    base --> generics1["generics[1]: return type"]
    
    funcGenerics -.example.-> T["T in def foo[T](x: T)"]
    funcParent -.example.-> Class["Class in class C:<br/>  def method(self)"]
```

The `FuncType` maintains two levels of generics:
1. **Class generics** (inherited): Arguments and return type in `Function[Tuple[...], RetType]`
2. **Function generics** (funcGenerics): Function-level type parameters like `T` in `def foo[T](...)`

Sources: [codon/parser/ast/types/function.h:23-62](), [codon/parser/ast/types/function.cpp:13-16]()

### FuncType Methods

`FuncType` provides convenience methods for accessing function components:

| Method | Returns | Purpose |
|--------|---------|---------|
| `getRetType()` | `Type*` | Return type (`generics[1]`) |
| `getFuncName()` | `string` | Function name from AST |
| `getParentType()` | `Type*` | Enclosing class or function |
| `operator[](size_t i)` | `Type*` | i-th argument type |
| `size()` | `size_t` | Number of arguments |
| `begin()`/`end()` | Iterator | Iterate over arguments |

Sources: [codon/parser/ast/types/function.cpp:198-217]()

### FuncType Unification

Function unification requires matching:
1. Function names
2. Parent types (if present)
3. Function generics (must have same count)
4. Base `ClassType` unification (arguments and return)

The parent type comparison ensures methods from different classes don't unify even if they have the same name and signature.

Sources: [codon/parser/ast/types/function.cpp:18-42]()

### Function Realization

`FuncType::canRealize()` implements special logic for functions with the `Attr::AllowPassThrough` attribute. These functions can be realized even with unresolved argument types, as long as the unresolved types are unbound (not generic) and marked as `passThrough`.

Sources: [codon/parser/ast/types/function.cpp:103-126]()

## LinkType: Type Variables and References

`LinkType` is the most versatile type, representing three distinct states in the type system: unbound type variables, generic type parameters, and links to resolved types.

### LinkType States

```mermaid
stateDiagram-v2
    [*] --> Unbound: Fresh type variable<br/>id = new_id
    Unbound --> Link: unify() succeeds<br/>links to concrete type
    Unbound --> Generic: generalize(level)<br/>level >= atLevel
    Generic --> Unbound: instantiate()<br/>creates fresh unbound
    
    note right of Unbound
        ?id - Unknown type
        level tracks nesting
        can have trait constraint
    end note
    
    note right of Generic
        #id - Type parameter
        e.g., T, K, V
        level = 0
    end note
    
    note right of Link
        Resolved reference
        type != nullptr
        follows to final type
    end note
```

Sources: [codon/parser/ast/types/link.h:15-74](), [codon/parser/ast/types/link.cpp:12-29]()

### LinkType Fields

```mermaid
graph TB
    LinkType["LinkType"]
    LinkType --> kind["kind: Kind<br/>Unbound | Generic | Link"]
    LinkType --> id["id: int<br/>Unique identifier"]
    LinkType --> level["level: int<br/>Type-checking nesting level"]
    LinkType --> type["type: TypePtr<br/>Resolved type (Link only)"]
    LinkType --> staticKind["staticKind: LiteralKind<br/>Runtime | Int | String | Bool"]
    LinkType --> trait["trait: shared_ptr&lt;Trait&gt;<br/>Constraint on unbound"]
    LinkType --> genericName["genericName: string<br/>Display name (e.g., 'T')"]
    LinkType --> defaultType["defaultType: TypePtr<br/>Fallback if unresolved"]
    LinkType --> passThrough["passThrough: bool<br/>Allow unrealized in functions"]
```

**Field Descriptions:**

- **kind**: Current state (Unbound/Generic/Link)
- **id**: Unique identifier, preserved through generalization
- **level**: Nesting depth when created (used for generalization)
- **type**: Points to resolved type (only for Link state)
- **staticKind**: Whether this is a static type parameter
- **trait**: Optional constraint (e.g., `T: Hashable`)
- **genericName**: Pretty-print name (e.g., `"T"` instead of `"#42"`)
- **defaultType**: Type to use if unbound remains unresolved
- **passThrough**: Allows function realization with this type unresolved

Sources: [codon/parser/ast/types/link.h:17-34]()

### LinkType Unification

The `LinkType::unify()` method handles three cases:

**LinkType Unification Cases**

```mermaid
graph TD
    start["LinkType::unify(Type* typ)"]
    start --> check_kind{"this->kind?"}
    
    check_kind -->|Link| follow["Follow link:<br/>this->type->unify(typ)"]
    check_kind -->|Generic| generic["Generic case:<br/>Must match IDs"]
    check_kind -->|Unbound| unbound["Unbound unification"]
    
    unbound --> check_static{"Static kinds<br/>compatible?"}
    check_static -->|No| adjust_static["Adjust static kind"]
    check_static -->|Yes| check_typ{"typ type?"}
    
    check_typ -->|LinkType| handle_link["Handle other link"]
    check_typ -->|Other| check_occurs["Check occurs(typ):<br/>Prevent recursion"]
    
    check_occurs -->|Recursive| fail["Return -1"]
    check_occurs -->|OK| check_trait{"Has trait?"}
    
    check_trait -->|Yes| unify_trait["trait->unify(typ)"]
    unify_trait --> link_type["Link this to typ"]
    check_trait -->|No| link_type
    
    link_type --> record_undo["Record in Unification:<br/>- undo->linked.push_back(this)<br/>- this->kind = Link<br/>- this->type = typ"]
    
    generic --> match_id{"IDs match?"}
    match_id -->|Yes| return_1["Return 1"]
    match_id -->|No| return_neg1["Return -1"]
    
    follow --> return["Return result"]
    record_undo --> return_0["Return 0"]
    fail --> return_neg1
    return_1 --> return
    return_neg1 --> return
    return_0 --> return
```

Key points:
- Link state: Delegates to the linked type
- Generic state: Only unifies with identical generic IDs (or returns 1 for non-destructive unification)
- Unbound state: The core unification logic
  - Checks for static kind compatibility
  - Prevents recursive types via `occurs()` check
  - Verifies trait constraints
  - Links this type to `typ` (destructive if `undo` is provided)

Sources: [codon/parser/ast/types/link.cpp:31-94]()

### LinkType State Transitions

**Generalization**: Converts unbound to generic if level is high enough

```
?42 (level=5) --generalize(atLevel=3)--> #42  (Generic)
?42 (level=2) --generalize(atLevel=3)--> ?42  (Unchanged)
```

**Instantiation**: Creates fresh unbound from generic

```
#42 --instantiate(atLevel=7, id=999)--> ?999 (level=7, Unbound)
```

The instantiation cache ensures multiple references to the same generic map to the same unbound: `Dict[T, List[T]]` becomes `Dict[?999, List[?999]]`, not `Dict[?999, List[?1000]]`.

Sources: [codon/parser/ast/types/link.cpp:96-144]()

### Follow Operation

The `follow()` method traverses Link chains to find the final type:

```
LinkType(Link) -> LinkType(Link) -> ClassType("int")
                                    ^^^^^^^^^
                                    follow() returns this
```

This is essential because unification can create chains of links, and we need to access the underlying concrete type.

Sources: [codon/parser/ast/types/link.cpp:146-151]()

## Type Representation Examples

**Example 1: Simple Type**

```
def foo(x: int) -> str:
    return str(x)
```

The function type is represented as:
```
FuncType {
  ast: <FunctionStmt for foo>
  funcGenerics: []
  funcParent: nullptr
  (ClassType base) {
    name: "Function"
    generics: [
      { type: ClassType("Tuple", [ClassType("int")]) },  // args
      { type: ClassType("str") }                          // return
    ]
  }
}
```

**Example 2: Generic Function**

```
def identity[T](x: T) -> T:
    return x
```

Initial representation (before type checking):
```
FuncType {
  funcGenerics: [
    { name: "T", type: LinkType(Generic, id=42, genericName="T") }
  ]
  generics: [
    { type: ClassType("Tuple", [LinkType(Generic, id=42)]) },
    { type: LinkType(Generic, id=42) }
  ]
}
```

**Example 3: Partial Application**

```
def add(x: int, y: int) -> int:
    return x + y

partial_add = add(5, ...)
```

The `partial_add` type:
```
ClassType {
  name: "Partial"
  generics: [
    { type: StrStaticType("10") },              // mask: '1' and '0'
    { type: ClassType("Tuple", [int]) },        // instantiated args
    { type: ClassType("NamedTuple", []) },      // kwargs (empty)
    { type: ClassType("Tuple", [FuncType]) }    // wrapper with function
  ]
}
```

Sources: [codon/parser/ast/types/class.cpp:248-291](), [codon/parser/ast/types/class.cpp:336-354]()

## Type String Representations

Types provide multiple string representations for different purposes:

| Method | Mode | Purpose | Example |
|--------|------|---------|---------|
| `debugString(0)` | Pretty | User-facing error messages | `List[int]`, `Dict[str, int]` |
| `debugString(1)` | LLVM | Internal representation | `List[int]`, `Dict[str,int]` |
| `debugString(2)` | Debug | Full type details | `List[T=int]`, `foo[T=#42;x=int]` |
| `realizedName()` | Realization | Type realization cache key | `List[int]`, `foo[int]` |
| `toString()` | Wrapper | Calls `debugString(1)` | Same as mode 1 |
| `prettyString()` | Wrapper | Calls `debugString(0)` | Same as mode 0 |

The debug mode (2) shows:
- Generic IDs with `#` prefix for Generic, `?` for Unbound
- Argument names for functions
- Hidden generics prefixed with `-`
- Trait constraints
- Static kind markers

Sources: [codon/parser/ast/types/type.h:98-105](), [codon/parser/ast/types/class.cpp:232-334]()

---

# Page: Type Inference and Unification

# Type Inference and Unification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/types/class.cpp](codon/parser/ast/types/class.cpp)
- [codon/parser/ast/types/class.h](codon/parser/ast/types/class.h)
- [codon/parser/ast/types/function.cpp](codon/parser/ast/types/function.cpp)
- [codon/parser/ast/types/function.h](codon/parser/ast/types/function.h)
- [codon/parser/ast/types/link.cpp](codon/parser/ast/types/link.cpp)
- [codon/parser/ast/types/link.h](codon/parser/ast/types/link.h)
- [codon/parser/ast/types/type.h](codon/parser/ast/types/type.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



## Purpose and Scope

This document describes the type inference and unification system in the Codon compiler, which implements a Hindley-Milner style Algorithm W for automatic type deduction. The inference engine operates on the type representation structures described in [Type Representation](#4.3.1), transforming unbound type variables into concrete or generic types through iterative unification and realization.

The type checker in [Type Checking](#4.4) uses these inference mechanisms to validate and transform the typed AST. For details on how types are represented internally, see [Type Representation](#4.3.1).

---

## Type Inference Algorithm Overview

Codon implements a variant of Algorithm W (Hindley-Milner type inference) with support for explicit type annotations, generics, static types, and traits. The algorithm operates through iterative transformation passes that progressively refine type information until all types are either resolved or determined to be unresolvable.

### Core Inference Loop

The main type inference entry point is `TypecheckVisitor::inferTypes()`, which iterates until either the statement is fully typed or no progress is made:

```mermaid
flowchart TD
    Start["inferTypes(stmt)"] --> Init["iteration = 1<br/>changedNodes = 0"]
    Init --> Check{iteration >= MAX_TYPECHECK_ITER?}
    Check -->|Yes| Error["Throw ParserException<br/>'cannot typecheck in reasonable time'"]
    Check -->|No| Transform["TypecheckVisitor::transform(stmt)<br/>Visit and transform AST nodes"]
    Transform --> Progress{changedNodes > 0?}
    Progress -->|No| CheckDone{stmt->isDone()?}
    Progress -->|Yes| Increment["iteration++"]
    CheckDone -->|Yes| Success["Return fully typed stmt"]
    CheckDone -->|No| DefaultUnify["Try default type unification<br/>Apply generic defaults<br/>Seal dynamic unions"]
    DefaultUnify --> AnyProgress{Applied defaults?}
    AnyProgress -->|Yes| Increment
    AnyProgress -->|No| Fail["Return nullptr"]
    Increment --> Check
    Error --> End["Error"]
    Success --> End
    Fail --> End
```

**Diagram: The Iterative Type Inference Loop in `inferTypes()`**

Sources: [codon/parser/visitors/typecheck/infer.cpp:45-167]()

### Key Constants and Limits

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_TYPECHECK_ITER` | 1000 | Maximum inference iterations before timeout |
| `MAX_REALIZATION_DEPTH` | 200 | Maximum depth for nested type realizations |
| `MAX_STATIC_ITER` | 1024 | Maximum iterations for static evaluation |

Sources: [codon/parser/visitors/typecheck/infer.cpp:20](), [codon/parser/cache.h:43-44]()

---

## The Unification Process

Unification is the core operation that determines if two types are compatible and merges their constraints. The operation is **destructive** - it modifies both types during the process.

### The `unify()` Operation

The `Type::unify()` method takes two parameters:
- `typ`: The type to unify with
- `undo`: A `Type::Unification` structure to track changes for potential rollback

Returns:
- `-1`: Unification failed (types are incompatible)
- `≥ 0`: Unification succeeded (higher scores indicate "better" matches)

```mermaid
flowchart TD
    Start["unify(type_a, type_b, undo)"] --> CheckSame{type_a == type_b?}
    CheckSame -->|Yes| Return0["return 0<br/>(identical, no work)"]
    CheckSame -->|No| FollowLinks["Follow type->follow()<br/>to resolve LinkTypes"]
    FollowLinks --> Dispatch{What kind of types?}
    
    Dispatch -->|Both ClassType| ClassUnify["ClassType::unify()<br/>Match name and generics"]
    Dispatch -->|Both FuncType| FuncUnify["FuncType::unify()<br/>Match signature and parent"]
    Dispatch -->|LinkType involved| LinkUnify["LinkType::unify()<br/>Handle Unbound/Generic/Link"]
    
    ClassUnify --> CheckGenerics{All generics unify?}
    CheckGenerics -->|No| Fail["return -1"]
    CheckGenerics -->|Yes| Success["return score"]
    
    FuncUnify --> CheckSig{Signature matches?}
    CheckSig -->|No| Fail
    CheckSig -->|Yes| Success
    
    LinkUnify --> LinkKind{LinkType kind?}
    LinkKind -->|Link| FollowLink["Follow link->type<br/>recursively unify"]
    LinkKind -->|Unbound| UnboundUnify["Bind unbound to typ<br/>Record in undo->linked"]
    LinkKind -->|Generic| GenericCheck{Generic IDs match?}
    
    GenericCheck -->|Yes| Return1["return 1"]
    GenericCheck -->|No| Fail
    
    UnboundUnify --> OccursCheck{occurs(typ)?}
    OccursCheck -->|Yes| Fail
    OccursCheck -->|No| Bind["Link unbound to typ<br/>Adjust levels"]
    
    Bind --> Success
    FollowLink --> Dispatch
    
    Fail --> End["return -1"]
    Success --> End
    Return0 --> End
    Return1 --> End
```

**Diagram: Type Unification Decision Tree**

Sources: [codon/parser/visitors/typecheck/infer.cpp:26-43](), [codon/parser/ast/types/link.cpp:31-100](), [codon/parser/ast/types/class.cpp:53-235]()

### Unification Tracking and Rollback

The `Type::Unification` structure tracks all destructive changes to enable rollback:

```mermaid
classDiagram
    class Unification {
        +vector~shared_ptr~Type~~ linked
        +vector~pair~Type*, int~~ leveled
        +vector~shared_ptr~Type~~ traits
        +vector~shared_ptr~Type~~ statics
        +undo() void
    }
    
    class LinkType {
        +Kind kind
        +int id
        +int level
        +TypePtr type
        +unify(Type*, Unification*) int
    }
    
    Unification --> LinkType : tracks changes to
    
    note for Unification "linked: Types that were bound\nleveled: Level adjustments\ntraits: Trait assignments\nstatics: Static kind changes"
```

**Diagram: Unification Tracking Structure**

The `undo()` method reverses all recorded changes:

| Field | Purpose | Restoration |
|-------|---------|-------------|
| `linked` | Unbound types that were bound to other types | Reset `kind` to Unbound and clear `type` |
| `leveled` | Type levels that were adjusted | Restore original `level` |
| `traits` | Trait constraints that were added | Clear `trait` |
| `statics` | Static kind changes | Restore original `staticKind` |

Sources: [codon/parser/ast/types/type.h:41-56](), [codon/parser/ast/types/link.cpp:210-228]()

### Example Unification Scenarios

```mermaid
flowchart LR
    subgraph "Scenario 1: Unbound with Concrete"
        U1["?1: Unbound"] -->|"unify(?1, int)"| L1["?1 → int<br/>(Link)"]
    end
    
    subgraph "Scenario 2: Class with Generics"
        C1["List[?2]"] -->|"unify(List[int])"| C2["List[int]<br/>(?2 → int)"]
    end
    
    subgraph "Scenario 3: Function Signature"
        F1["(T, T) -> T"] -->|"unify((int, int) -> int)"| F2["(int, int) -> int<br/>(T → int)"]
    end
    
    subgraph "Scenario 4: Incompatible Types"
        I1["int"] -->|"unify(str)"| I2["FAIL<br/>return -1"]
    end
```

**Diagram: Common Unification Scenarios**

Sources: [codon/parser/visitors/typecheck/infer.cpp:26-43](), [codon/parser/ast/types/link.cpp:31-100]()

---

## Type Instantiation and Generalization

Type inference relies on two key transformations to convert between generic type parameters and fresh type variables.

### Instantiation: Generic to Unbound

The `instantiate()` method creates fresh type variables from generic types, allowing the same generic function or class to be used with different concrete types:

```mermaid
flowchart TD
    Start["instantiate(atLevel)"] --> HasCache{cache param<br/>provided?}
    HasCache -->|No| CreateCache["cache = new map"]
    HasCache -->|Yes| UseCache["Use provided cache"]
    
    CreateCache --> Process
    UseCache --> Process
    
    Process["Process type recursively"] --> TypeCheck{Type kind?}
    
    TypeCheck -->|LinkType<br/>Generic| GenericInst["Create new Unbound<br/>id = unboundCount++<br/>level = atLevel"]
    TypeCheck -->|LinkType<br/>Unbound| KeepUnbound["Return unbound as-is"]
    TypeCheck -->|LinkType<br/>Link| FollowInst["Recursively instantiate<br/>linked type"]
    TypeCheck -->|ClassType| ClassInst["Instantiate all generics<br/>Return new ClassType"]
    TypeCheck -->|FuncType| FuncInst["Instantiate funcGenerics<br/>and parent"]
    
    GenericInst --> CacheIt{Generic ID<br/>in cache?}
    CacheIt -->|Yes| ReuseUnbound["Return cached unbound<br/>(consistent instantiation)"]
    CacheIt -->|No| StoreCache["Store new unbound in cache<br/>Return unbound"]
    
    KeepUnbound --> Return
    FollowInst --> Return
    ClassInst --> Return
    FuncInst --> Return
    ReuseUnbound --> Return
    StoreCache --> Return["Return instantiated type"]
```

**Diagram: Type Instantiation Process**

Key aspects:
- **Fresh variables**: Each generic `#N` becomes a new unbound `?id` with `id = unboundCount++`
- **Caching**: The `cache` map ensures that the same generic is consistently mapped to the same unbound within a single instantiation
- **Level tracking**: New unbounds are created at `atLevel` to control generalization scope

Sources: [codon/parser/ast/types/link.cpp:103-134](), [codon/parser/ast/types/class.cpp:329-359](), [codon/parser/ast/types/function.cpp:55-70]()

### Generalization: Unbound to Generic

The `generalize()` method converts unbound type variables to generic parameters when a function or type is being defined:

```mermaid
flowchart TD
    Start["generalize(atLevel)"] --> Process["Process type recursively"]
    
    Process --> TypeCheck{Type kind?}
    
    TypeCheck -->|LinkType<br/>Unbound| CheckLevel{unbound.level<br/>> atLevel?}
    CheckLevel -->|Yes| ToGeneric["Convert to Generic<br/>kind = Generic<br/>Keep same ID"]
    CheckLevel -->|No| KeepUnbound["Return unbound as-is<br/>(belongs to outer scope)"]
    
    TypeCheck -->|LinkType<br/>Generic| KeepGeneric["Return generic as-is"]
    TypeCheck -->|LinkType<br/>Link| FollowGen["Recursively generalize<br/>linked type"]
    TypeCheck -->|ClassType| ClassGen["Generalize all generics<br/>Return new ClassType"]
    TypeCheck -->|FuncType| FuncGen["Generalize funcGenerics<br/>and parent"]
    
    ToGeneric --> Return
    KeepUnbound --> Return
    KeepGeneric --> Return
    FollowGen --> Return
    ClassGen --> Return
    FuncGen --> Return["Return generalized type"]
```

**Diagram: Type Generalization Process**

The level-based approach ensures that only type variables introduced within the current function/class definition are generalized:

| Level Comparison | Action | Meaning |
|------------------|--------|---------|
| `unbound.level > atLevel` | Generalize | Variable belongs to current scope |
| `unbound.level ≤ atLevel` | Keep as unbound | Variable belongs to outer scope |

Sources: [codon/parser/ast/types/link.cpp:136-166](), [codon/parser/ast/types/class.cpp:361-373](), [codon/parser/ast/types/function.cpp:44-53]()

### Instantiation Example

Consider a generic function `def foo[T](x: T) -> T`:

```mermaid
flowchart LR
    subgraph "Generic Definition"
        G1["FuncType:<br/>T (#1)<br/>params: [T]<br/>return: T"]
    end
    
    subgraph "First Call: foo(5)"
        I1["instantiate(level=1)"] --> U1["FuncType:<br/>?256<br/>params: [?256]<br/>return: ?256"]
        U1 --> Unify1["unify(?256, int)"] --> R1["FuncType:<br/>int<br/>params: [int]<br/>return: int"]
    end
    
    subgraph "Second Call: foo('hello')"
        I2["instantiate(level=1)"] --> U2["FuncType:<br/>?257<br/>params: [?257]<br/>return: ?257"]
        U2 --> Unify2["unify(?257, str)"] --> R2["FuncType:<br/>str<br/>params: [str]<br/>return: str"]
    end
    
    G1 --> I1
    G1 --> I2
```

**Diagram: Generic Function Instantiation Example**

Sources: [codon/parser/visitors/typecheck/infer.cpp:172-232]()

---

## LinkType States and Transitions

`LinkType` is the fundamental type used during inference, representing three distinct states:

### State Definitions

```mermaid
stateDiagram-v2
    [*] --> Unbound: Create fresh<br/>type variable
    Unbound --> Link: unify() binds<br/>to concrete type
    Unbound --> Generic: generalize()<br/>at function definition
    Generic --> Unbound: instantiate()<br/>at function call
    Link --> [*]: Follow to<br/>concrete type
    
    note right of Unbound
        ?N (e.g., ?256)
        level: scope depth
        defaultType: fallback
        trait: constraint
    end note
    
    note right of Generic
        #N (e.g., #1)
        genericName: "T"
        Immutable ID
    end note
    
    note right of Link
        Points to resolved type
        Transparent wrapper
    end note
```

**Diagram: LinkType State Transitions**

### LinkType Structure

| Field | Type | Purpose |
|-------|------|---------|
| `kind` | `Kind` enum | Current state: Unbound, Generic, or Link |
| `id` | `int` | Unique identifier for the type variable |
| `level` | `int` | Scope depth for generalization |
| `type` | `TypePtr` | Target type (only set for Link state) |
| `staticKind` | `LiteralKind` | Whether this is a static type (Int/String/Bool/Runtime) |
| `trait` | `shared_ptr<Trait>` | Optional trait constraint (e.g., TypeTrait, CallableTrait) |
| `genericName` | `string` | Human-readable name for generics (e.g., "T", "U") |
| `defaultType` | `TypePtr` | Fallback type if unification fails |
| `passThrough` | `bool` | Allow unrealized during function realization |

Sources: [codon/parser/ast/types/link.h:15-74](), [codon/parser/ast/types/link.cpp:13-29]()

### Unbound Type Resolution

When an unbound type variable is unified with a concrete type, the system must check for recursive definitions:

```mermaid
flowchart TD
    Start["unify(unbound ?N, type T)"] --> OccursCheck{"occurs(?N, T)?<br/>(recursive check)"}
    
    OccursCheck -->|Yes| Fail["return -1<br/>(prevents infinite types)"]
    OccursCheck -->|No| CheckLevel{"T has unbounds<br/>with level > ?N.level?"}
    
    CheckLevel -->|Yes| AdjustLevels["Lower their levels<br/>to ?N.level<br/>(Record in undo.leveled)"]
    CheckLevel -->|No| Bind
    
    AdjustLevels --> Bind["?N.kind = Link<br/>?N.type = T<br/>(Record in undo.linked)"]
    
    Bind --> Success["return score"]
    
    Fail --> End
    Success --> End
```

**Diagram: Unbound Type Binding with Occurs Check**

The **occurs check** prevents creation of infinite types like `?1 = List[?1]` by detecting when an unbound appears within the type it's being unified with.

The **level adjustment** ensures that type variables from inner scopes don't escape to outer scopes, maintaining proper scoping for generalization.

Sources: [codon/parser/ast/types/link.cpp:69-100](), [codon/parser/ast/types/link.cpp:168-208]()

---

## Type Realization

Once types are fully inferred and instantiated, they must be **realized** to create corresponding IR types and generate code.

### The `realize()` Process

```mermaid
flowchart TD
    Start["realize(type)"] --> CanRealize{type->canRealize()?}
    
    CanRealize -->|No| ReturnNull["return nullptr<br/>(type has unresolved unbounds)"]
    CanRealize -->|Yes| CheckKind{Type kind?}
    
    CheckKind -->|FuncType| RealizeFunc["realizeFunc(funcType)<br/>Create IR function stub"]
    CheckKind -->|ClassType| RealizeType["realizeType(classType)<br/>Create IR type stub"]
    
    RealizeFunc --> CheckCache1{Already realized?}
    CheckCache1 -->|Yes| ReturnCached1["return cached<br/>realization"]
    CheckCache1 -->|No| InferFuncBody["inferTypes(funcBody)<br/>Typecheck function"]
    
    InferFuncBody --> BodyDone{Body typechecked?}
    BodyDone -->|No| ReturnNull
    BodyDone -->|Yes| MakeIRFunc["makeIRFunction()<br/>Create ir::Func"]
    
    MakeIRFunc --> CacheFunc["Store in<br/>realizations map"]
    CacheFunc --> AddPending["Add to<br/>pendingRealizations"]
    
    RealizeType --> CheckCache2{Already realized?}
    CheckCache2 -->|Yes| ReturnCached2["return cached<br/>realization"]
    CheckCache2 -->|No| RealizeFields["Realize all<br/>field types"]
    
    RealizeFields --> FieldsDone{All fields realized?}
    FieldsDone -->|No| ReturnNull
    FieldsDone -->|Yes| MakeIRType["makeIRType()<br/>Create ir::types::Type"]
    
    MakeIRType --> CacheType["Store in<br/>realizations map"]
    
    ReturnNull --> End
    ReturnCached1 --> End
    ReturnCached2 --> End
    AddPending --> End["return realized type"]
    CacheType --> End
```

**Diagram: Type Realization Process**

### Realization Keys and Caching

Each realized type/function is stored with a unique **realized name** that includes all concrete type parameters:

| Generic Type | Instantiation | Realized Name |
|--------------|---------------|---------------|
| `List[T]` | `T = int` | `List[int]` |
| `Dict[K,V]` | `K = str, V = int` | `Dict[str,int]` |
| `foo[T](x: T) -> T` | `T = float` | `foo[float]` |
| `Optional[T]` | `T = List[int]` | `Optional[List[int]]` |

The realization cache prevents duplicate work and ensures type/function identity:

```mermaid
graph LR
    subgraph "Cache Structure"
        Classes["classes map<br/>(canonical name → Class)"]
        Realizations["realizations map<br/>(realized name → ClassRealization)"]
        IR["ir: ir::types::Type*"]
        
        Classes --> Realizations
        Realizations --> IR
    end
    
    subgraph "Realization Lookup"
        Req["realize(List[int])"]
        Check{"realizations[List[int]]<br/>exists?"}
        Hit["Return cached<br/>ir::types::Type*"]
        Miss["Create new<br/>realization"]
        
        Req --> Check
        Check -->|Yes| Hit
        Check -->|No| Miss
    end
```

**Diagram: Type Realization Caching**

Sources: [codon/parser/visitors/typecheck/infer.cpp:172-232](), [codon/parser/visitors/typecheck/infer.cpp:234-335](), [codon/parser/visitors/typecheck/infer.cpp:337-540]()

### Function Realization Depth Limit

To prevent infinite recursion during realization of mutually recursive or deeply nested generic functions, the system enforces `MAX_REALIZATION_DEPTH`:

```mermaid
flowchart TD
    Start["realizeFunc(funcType)"] --> CheckDepth{getRealizationDepth()<br/>> MAX_REALIZATION_DEPTH?}
    
    CheckDepth -->|Yes| Error["E(Error::MAX_REALIZATION)<br/>'maximum realization depth exceeded'"]
    CheckDepth -->|No| PushBase["ctx->bases.push_back()<br/>(track realization stack)"]
    
    PushBase --> AddBlock["ctx->addBlock()<br/>(new scope)"]
    AddBlock --> InferBody["inferTypes(ast->suite)"]
    InferBody --> PopBlock["ctx->popBlock()"]
    PopBlock --> PopBase["ctx->bases.pop_back()"]
    
    Error --> End
    PopBase --> End["Return realization"]
```

**Diagram: Function Realization with Depth Tracking**

Sources: [codon/parser/visitors/typecheck/infer.cpp:337-540](), [codon/parser/cache.h:43]()

---

## Default Type Handling

When inference reaches a fixed point with unresolved types, the system attempts to apply default types before failing:

### Default Type Application

```mermaid
flowchart TD
    Start["inferTypes() iteration"] --> Progress{changedNodes > 0?}
    Progress -->|Yes| Continue["Continue next iteration"]
    Progress -->|No| Done{stmt->isDone()?}
    
    Done -->|Yes| Success["Return typed stmt"]
    Done -->|No| Defaults["Try default types"]
    
    Defaults --> UnionDefault["For dynamic Union types:<br/>seal() the union"]
    UnionDefault --> ExplicitDefault["For unbounds with defaultType:<br/>unify(unbound, defaultType)"]
    
    ExplicitDefault --> ImplicitDefault["For compiler-generated unbounds:<br/>(e.g., optional unwrap)<br/>unify with NoneType"]
    
    ImplicitDefault --> CheckProgress{Applied any defaults?}
    CheckProgress -->|Yes| Continue
    CheckProgress -->|No| Fail["Return nullptr<br/>(unresolvable)"]
    
    Continue --> Start
    Success --> End
    Fail --> End
```

**Diagram: Default Type Resolution Strategy**

### Default Type Sources

| Unbound Source | Default Type | Example |
|----------------|-------------|---------|
| Generic with default | Specified type | `def foo[T = int](x: T)` → `T` defaults to `int` |
| Union type | `Union[NoneType]` | `Union[?1]` → `Union[NoneType]` if `?1` unresolved |
| Optional unwrap placeholder | `NoneType` | Compiler-generated variables |
| Return type placeholder | `NoneType` | Function with no return statements |

Sources: [codon/parser/visitors/typecheck/infer.cpp:116-164]()

---

## Summary

The Codon type inference system implements Algorithm W through:

1. **Iterative refinement**: Up to `MAX_TYPECHECK_ITER` passes refine types
2. **Destructive unification**: `unify()` modifies types but supports rollback via `Unification`
3. **Level-based generalization**: Converts unbounds to generics based on scope depth
4. **Fresh instantiation**: Creates new unbounds from generics for each call site
5. **Realization caching**: Prevents duplicate IR generation for the same concrete types
6. **Default fallbacks**: Applies sensible defaults when inference stalls

The system handles complex scenarios including:
- Recursive types with occurs checking
- Higher-rank polymorphism through explicit instantiation
- Trait constraints on type variables
- Static types (compile-time known values)
- Union and optional types with delayed sealing
- Partial function application with masked arguments

Sources: [codon/parser/visitors/typecheck/infer.cpp:1-755](), [codon/parser/ast/types/link.cpp:1-228](), [codon/parser/ast/types/class.cpp:1-516](), [codon/parser/ast/types/function.cpp:1-176]()

---

# Page: Type Checking

# Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/error.cpp](codon/compiler/error.cpp)
- [codon/compiler/error.h](codon/compiler/error.h)
- [codon/parser/ast/error.h](codon/parser/ast/error.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/assign.cpp](codon/parser/visitors/typecheck/assign.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/class.cpp](codon/parser/visitors/typecheck/class.cpp)
- [codon/parser/visitors/typecheck/collections.cpp](codon/parser/visitors/typecheck/collections.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/loops.cpp](codon/parser/visitors/typecheck/loops.cpp)
- [codon/parser/visitors/typecheck/op.cpp](codon/parser/visitors/typecheck/op.cpp)
- [codon/parser/visitors/typecheck/special.cpp](codon/parser/visitors/typecheck/special.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/parser/typecheck/test_access.codon](test/parser/typecheck/test_access.codon)
- [test/parser/typecheck/test_call.codon](test/parser/typecheck/test_call.codon)
- [test/parser/typecheck/test_class.codon](test/parser/typecheck/test_class.codon)
- [test/parser/typecheck/test_infer.codon](test/parser/typecheck/test_infer.codon)
- [test/parser/typecheck/test_typecheck.codon](test/parser/typecheck/test_typecheck.codon)

</details>



## Purpose and Scope

The type checking phase validates and infers types for all expressions and statements in the Abstract Syntax Tree (AST). This phase implements a Hindley-Milner-style type inference algorithm (Algorithm W) with extensions for generics, static types, and partial functions. Type checking operates iteratively, gradually refining type information until all types are resolved or an error is detected.

This document covers the overall type checking architecture and process. For detailed information on:
- Expression and statement transformation rules, see [Expression and Statement Type Checking](#4.4.1)
- Class and function type checking mechanics, see [Class and Function Type Checking](#4.4.2)
- Special AST transformations and built-in functions, see [Special Transformations and Intrinsics](#4.4.3)

For information on the type representation system and unification algorithm, see [Type Inference and Unification](#4.3.2).

## Type Checking Architecture

The type checking phase is implemented by the `TypecheckVisitor` class, which traverses the AST using the visitor pattern and applies type inference rules. The visitor maintains a shared `TypeContext` that tracks variable bindings, type definitions, and function overloads across scopes.

```mermaid
graph TB
    subgraph "Type Checking Components"
        TV["TypecheckVisitor"]
        TCtx["TypeContext"]
        Cache["Cache"]
        
        TV -->|"uses"| TCtx
        TV -->|"updates"| Cache
        TCtx -->|"manages scopes in"| Cache
    end
    
    subgraph "Input/Output"
        AST["Typed AST<br/>(from ScopingVisitor)"]
        Result["Type-checked AST<br/>(ready for translation)"]
        
        AST -->|"transform()"| TV
        TV -->|"produces"| Result
    end
    
    subgraph "Type System"
        Type["Type"]
        LinkType["LinkType<br/>(Unbound/Generic/Link)"]
        ClassType["ClassType"]
        FuncType["FuncType"]
        
        Type --> LinkType
        Type --> ClassType
        Type --> FuncType
        
        TCtx -->|"tracks"| Type
    end
    
    subgraph "Key Operations"
        Transform["transform()<br/>Transform nodes"]
        Unify["unify()<br/>Type unification"]
        Realize["realize()<br/>Type realization"]
        InferTypes["inferTypes()<br/>Iterative inference"]
        
        TV -->|"calls"| Transform
        TV -->|"calls"| Unify
        TV -->|"calls"| Realize
        TV -->|"runs"| InferTypes
    end
```

**Key Classes and Their Roles:**

| Class | Purpose | File |
|-------|---------|------|
| `TypecheckVisitor` | Main type checking visitor that transforms AST nodes and infers types | [codon/parser/visitors/typecheck/typecheck.h:25]() |
| `TypeContext` | Manages scoped type bindings, function overloads, and context state | [codon/parser/visitors/typecheck/ctx.h]() |
| `Cache` | Global compilation state including classes, functions, and realizations | [codon/parser/cache.h:65]() |

Sources: [codon/parser/visitors/typecheck/typecheck.h:1-57](), [codon/parser/visitors/typecheck/typecheck.cpp:1-100](), [codon/parser/visitors/typecheck/ctx.h]()

## Iterative Type Inference Process

Type checking proceeds iteratively, refining type information with each pass until all types are fully resolved. The process is controlled by the `inferTypes()` function, which executes up to `MAX_TYPECHECK_ITER` (1000) iterations.

```mermaid
flowchart TD
    Start["Start inferTypes()"] --> Init["Initialize iteration counter"]
    Init --> Loop{{"Iteration < MAX_TYPECHECK_ITER?"}}
    
    Loop -->|"Yes"| Transform["Transform statement<br/>transform(stmt)"]
    Transform --> CheckDone{"Statement done?"}
    
    CheckDone -->|"Yes"| HandleUnions["Handle unsealed unions<br/>Seal dynamic unions"]
    HandleUnions --> Success["Return typed statement"]
    
    CheckDone -->|"No"| CheckChanged{"changedNodes > 0?"}
    CheckChanged -->|"Yes"| Loop
    CheckChanged -->|"No"| CheckDefaults["Check pending defaults"]
    
    CheckDefaults --> HasDefaults{"Has unbound types<br/>with defaults?"}
    HasDefaults -->|"Yes"| UnifyDefaults["Unify with default types"]
    UnifyDefaults --> Loop
    HasDefaults -->|"No"| Fail["Return nullptr<br/>(typecheck failure)"]
    
    Loop -->|"No"| Error["Throw MAX_TYPECHECK_ITER error"]
    
    style Loop fill:#f9f9f9
    style CheckDone fill:#f9f9f9
    style CheckChanged fill:#f9f9f9
    style HasDefaults fill:#f9f9f9
```

**Iteration Logic:**

The `inferTypes()` function maintains three key state variables during iteration:

1. **`changedNodes`**: Tracks how many AST nodes were marked as "done" in the current iteration
2. **`ctx->returnEarly`**: Flag indicating a return statement was encountered in non-conditional scope
3. **`pendingDefaults`**: Map of unbound types that have default values

Each iteration calls `transform()` on the statement, which recursively transforms all child nodes and applies type inference rules. A node is marked "done" when its type is fully resolved.

Sources: [codon/parser/visitors/typecheck/infer.cpp:45-167]()

### Iteration Termination Conditions

The iteration terminates under three conditions:

```mermaid
graph LR
    Iterate["Iterate"] --> Condition1{"All nodes done?"}
    Condition1 -->|"Yes"| Success1["✓ Success"]
    Condition1 -->|"No"| Condition2{"Changed > 0?"}
    
    Condition2 -->|"Yes"| Iterate
    Condition2 -->|"No"| Condition3{"Has defaults?"}
    
    Condition3 -->|"Yes"| ApplyDefaults["Apply defaults"] --> Iterate
    Condition3 -->|"No"| Fail["✗ Failure<br/>Return nullptr"]
    
    Iterate2["After MAX iterations"] --> Error["✗ Error<br/>Throw exception"]
```

Sources: [codon/parser/visitors/typecheck/infer.cpp:67-163]()

## Type Realization

Type realization converts generic (parameterized) types into concrete types by:
1. Verifying all type parameters are instantiated
2. Creating IR type stubs
3. For function types, realizing the function body

The `realize()` function is the entry point for type realization:

```mermaid
graph TB
    Realize["realize(Type*)"] --> CanRealize{"type->canRealize()?"}
    
    CanRealize -->|"No"| ReturnNull["Return nullptr"]
    CanRealize -->|"Yes"| CheckKind{"Type kind?"}
    
    CheckKind -->|"FuncType"| RealizeFunc["realizeFunc()<br/>1. Clone generic AST<br/>2. Add arguments to context<br/>3. Infer function body<br/>4. Create IR function stub"]
    CheckKind -->|"ClassType"| RealizeType["realizeType()<br/>1. Check field types<br/>2. Generalize generics<br/>3. Create IR type stub<br/>4. Realize field types"]
    
    RealizeFunc --> MakeIRFunc["makeIRFunction()<br/>Create ir::Func stub"]
    RealizeType --> MakeIRType["makeIRType()<br/>Create ir::types::Type stub"]
    
    MakeIRFunc --> CacheFn["Cache in<br/>Cache::Function::realizations"]
    MakeIRType --> CacheType["Cache in<br/>Cache::Class::realizations"]
    
    CacheFn --> Return["Return realized type"]
    CacheType --> Return
    ReturnNull --> Return
```

**Realization Caching:**

Realized types are cached by their `realizedName()` (a unique identifier derived from the type name and generic parameters). This prevents duplicate realizations and supports recursive type definitions.

```
Cache structure:
├── classes
│   └── [className]
│       └── realizations
│           └── [realizedName] → ClassRealization
│               ├── type: ClassType*
│               ├── fields: [(name, Type)]
│               └── ir: ir::types::Type*
└── functions
    └── [functionName]
        └── realizations
            └── [realizedName] → FunctionRealization
                ├── type: FuncType*
                ├── ast: FunctionStmt*
                └── ir: ir::Func*
```

Sources: [codon/parser/visitors/typecheck/infer.cpp:172-232](), [codon/parser/visitors/typecheck/infer.cpp:234-335](), [codon/parser/visitors/typecheck/infer.cpp:337-540]()

### IR Stub Generation

Type realization creates IR stubs for both types and functions:

| Entity | IR Stub Type | Created By | Purpose |
|--------|-------------|------------|---------|
| Class | `ir::types::RecordType` or `ir::types::RefType` | `makeIRType()` | Represents the realized type in IR |
| Function | `ir::BodiedFunc`, `ir::ExternalFunc`, or `ir::LLVMFunc` | `makeIRFunction()` | Represents the realized function in IR |
| Built-in type | `ir::IntType`, `ir::FloatType`, etc. | `makeIRType()` | Built-in type representation |

IR stubs are stored in the `Cache::Class::ClassRealization::ir` and `Cache::Function::FunctionRealization::ir` fields for later translation to LLVM IR.

Sources: [codon/parser/visitors/typecheck/infer.cpp:543-674](), [codon/parser/visitors/typecheck/infer.cpp:677-735]()

## Entry Points

The `TypecheckVisitor` provides two main entry points:

### Primary Entry Point: `apply(Cache*, Stmt*, ...)`

This entry point initializes the type checking phase for a compilation unit:

```cpp
Stmt *TypecheckVisitor::apply(
    Cache *cache, Stmt *node, const std::string &file,
    const std::unordered_map<std::string, std::string> &defines,
    const std::unordered_map<std::string, std::string> &earlyDefines,
    bool barebones)
```

**Process:**
1. Load standard library if not already loaded (`loadStdLibrary()`)
2. Create `TypeContext` for the file
3. Add compile-time defines (e.g., `-DFOO=1`)
4. Run `ScopingVisitor` to resolve identifiers
5. Run `inferTypes()` to typecheck the AST
6. Prepare vtables for polymorphic classes

Sources: [codon/parser/visitors/typecheck/typecheck.cpp:32-100]()

### Secondary Entry Point: `apply(TypeContext*, Stmt*, ...)`

This entry point is used for typechecking code fragments within an existing context (e.g., for JIT compilation or runtime code generation):

```cpp
Stmt *TypecheckVisitor::apply(
    const std::shared_ptr<TypeContext> &ctx, Stmt *node,
    const std::string &file)
```

Sources: [codon/parser/visitors/typecheck/typecheck.cpp:176-194]()

### Standard Library Loading

The standard library is loaded in two stages:

```mermaid
graph TB
    LoadStd["loadStdLibrary()"] --> Stage1["Stage 1: Load core definitions<br/>from internal.core import *"]
    Stage1 --> Stage2["Stage 2: Load early defines<br/>(compile-time constants)"]
    Stage2 --> Stage3["Stage 3: Load full stdlib<br/>(__init__.codon)"]
    
    Stage1 --> ParseCore["parseCode()"]
    ParseCore --> TypecheckCore["TypecheckVisitor.inferTypes()"]
    
    Stage3 --> ParseStdlib["parseFile()"]
    ParseStdlib --> TypecheckStdlib["TypecheckVisitor.inferTypes()"]
    
    TypecheckCore --> Preamble["Add to preamble<br/>(prepended to user code)"]
    TypecheckStdlib --> Preamble
```

The preamble contains all standard library definitions and is prepended to every compilation unit. This ensures that built-in types like `int`, `str`, `Optional`, etc. are available without explicit imports.

Sources: [codon/parser/visitors/typecheck/typecheck.cpp:102-173]()

## TypeContext Management

The `TypeContext` class manages scoped type bindings and compilation state throughout the type checking phase. It maintains a hierarchical scope structure with three visibility levels:

```mermaid
graph TB
    subgraph "TypeContext Scope Hierarchy"
        Context["TypeContext"]
        
        Context --> Scopes["scope: vector&lt;Item&gt;<br/>Current scope variables"]
        Context --> Bases["bases: vector&lt;Base&gt;<br/>Function/class stack"]
        Context --> AlwaysVisible["Cache::alwaysVisibleItems<br/>Global definitions"]
        
        Scopes --> ScopeVar["Variable bindings<br/>in current scope"]
        Bases --> BaseVar["Variable bindings<br/>in function/class"]
        AlwaysVisible --> GlobalVar["Global type/function<br/>definitions"]
    end
    
    subgraph "Lookup Order"
        Find["find(name)"] --> Check1["1. Search current scope"]
        Check1 --> Check2["2. Search parent scopes"]
        Check2 --> Check3["3. Search function/class bases"]
        Check3 --> Check4["4. Search alwaysVisible"]
    end
    
    subgraph "Scope Operations"
        AddBlock["addBlock()<br/>Push new scope"] --> Block["New scope level"]
        PopBlock["popBlock()<br/>Pop scope"] --> Remove["Remove scope"]
        Add["add(name, item)<br/>Add to current scope"] --> ScopeVar
    end
```

**Key Context State:**

| Field | Type | Purpose |
|-------|------|---------|
| `scope` | `vector<TypeContext::Item>` | Stack of scoped variable bindings |
| `bases` | `vector<TypeContext::Base>` | Stack of function/class contexts |
| `typecheckLevel` | `int` | Current nesting depth in type inference |
| `changedNodes` | `int` | Count of nodes marked done in current iteration |
| `blockLevel` | `int` | Current conditional block depth |

Sources: [codon/parser/visitors/typecheck/ctx.h](), [codon/parser/visitors/typecheck/typecheck.cpp:198-203]()

## Transform Operations

The `TypecheckVisitor` provides several `transform()` methods for different AST node types:

```mermaid
graph LR
    subgraph "Transform Methods"
        TE["transform(Expr*)<br/>Transform expression"]
        TS["transform(Stmt*)<br/>Transform statement"]
        TT["transformType(Expr*)<br/>Transform type expression"]
        
        TE --> SetType["Set unbound type<br/>if not set"]
        TE --> Visit["Call visit()"]
        TE --> Realize["Realize type<br/>if possible"]
        TE --> Return["Return transformed expr"]
        
        TS --> VisitS["Call visit()"]
        TS --> HandlePrepend["Handle prepended stmts"]
        TS --> ReturnS["Return transformed stmt"]
        
        TT --> ConvertNone["Convert None → NoneType"]
        TT --> TE
        TT --> Check["Verify result is type"]
    end
```

Each `transform()` call:
1. Creates a new `TypecheckVisitor` instance
2. Sets source info from the node
3. Calls the appropriate `visit()` method
4. Returns the result from `resultExpr` or `resultStmt`

Sources: [codon/parser/visitors/typecheck/typecheck.cpp:207-249](), [codon/parser/visitors/typecheck/typecheck.cpp:289-320]()

## Error Handling

Type checking errors are reported through the `ParserException` mechanism. When type inference fails, the system:

1. Calls `findTypecheckErrors()` to collect detailed error information
2. Annotates errors with realization context (e.g., "during realization of foo()")
3. Throws `exc::ParserException` with error messages

Common error conditions:

| Error | Condition | Example |
|-------|-----------|---------|
| `Error::TYPE_UNIFY` | Types cannot be unified | Assigning `str` to `int` variable |
| `Error::MAX_TYPECHECK_ITER` | Iteration limit reached | Circular type dependency |
| `Error::TYPE_CANNOT_REALIZE_ATTR` | Field type not realizable | Class with undefined field type |
| `Error::ID_NOT_FOUND` | Identifier not in context | Using undefined variable |

Sources: [codon/parser/visitors/typecheck/infer.cpp:27-43](), [codon/parser/visitors/typecheck/infer.cpp:53-64](), [codon/parser/visitors/typecheck/infer.cpp:192-230]()

---

# Page: Expression and Statement Type Checking

# Expression and Statement Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/types.h](codon/parser/ast/types.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/parser/typecheck_expr.codon](test/parser/typecheck_expr.codon)

</details>



## Purpose and Scope

This page documents how the `TypecheckVisitor` performs type inference and type checking on individual expressions and statements in the Codon compiler. It covers the iterative inference algorithm, type unification, type coercion through expression wrapping, and the visitor pattern implementation for processing AST nodes.

For class and function type checking specifically, see [Class and Function Type Checking](#4.4.2). For special AST transformations like `isinstance`, `hasattr`, and compiler intrinsics, see [Special Transformations and Intrinsics](#4.4.3). For the overall type system architecture, see [Type System](#4.3).

---

## TypecheckVisitor Overview

The `TypecheckVisitor` class implements the Hindley-Milner type inference algorithm using a visitor pattern to traverse and transform AST nodes. It is responsible for:

- Inferring types for expressions and statements
- Unifying type constraints
- Performing type-guided transformations
- Wrapping expressions for type coercion
- Realizing generic types and functions

### Key Components

| Member | Type | Purpose |
|--------|------|---------|
| `ctx` | `std::shared_ptr<TypeContext>` | Shared context holding bindings, cache, and state |
| `resultExpr` | `Expr*` | Stores transformed expression result from `visit()` |
| `resultStmt` | `Stmt*` | Stores transformed statement result from `visit()` |
| `prependStmts` | `std::shared_ptr<std::vector<Stmt*>>` | Statements to prepend before current statement |
| `preamble` | `SuiteStmt*` | Global preamble for stdlib and definitions |

**Sources:** [codon/parser/visitors/typecheck/typecheck.h:25-37](), [codon/parser/visitors/typecheck/typecheck.cpp:198-203]()

---

## Transformation Methods

The visitor provides several transformation entry points that wrap the visitor pattern:

```mermaid
graph TB
    subgraph "Expression Transformation"
        transformExpr["transform(Expr*)"]
        transformExprAllowTypes["transform(Expr*, allowTypes)"]
        transformType["transformType(Expr*)"]
        
        transformExpr --> transformExprAllowTypes
        transformType --> transformExprAllowTypes
    end
    
    subgraph "Statement Transformation"
        transformStmt["transform(Stmt*)"]
    end
    
    subgraph "Visitor Pattern"
        expr_accept["expr->accept(visitor)"]
        stmt_accept["stmt->accept(visitor)"]
        visit_methods["visit(...) methods"]
        
        transformExprAllowTypes --> expr_accept
        transformStmt --> stmt_accept
        expr_accept --> visit_methods
        stmt_accept --> visit_methods
        visit_methods --> resultExpr
        visit_methods --> resultStmt
    end
    
    resultExpr["resultExpr set by visit()"]
    resultStmt["resultStmt set by visit()"]
    
    transformExprAllowTypes --> return_resultExpr["Return resultExpr"]
    transformStmt --> return_resultStmt["Return resultStmt"]
```

### Expression Transformation

The `transform(Expr*)` method orchestrates expression type checking:

1. **Initialize type**: If the expression has no type, assign an unbound type variable
2. **Create visitor**: Instantiate a `TypecheckVisitor` with the current context
3. **Accept pattern**: Call `expr->accept(v)` to invoke the appropriate `visit()` method
4. **Retrieve result**: The `visit()` method sets `v.resultExpr` which is returned
5. **Mark done**: If the expression is fully typed, increment `ctx->changedNodes`
6. **Realize type**: Attempt to realize the expression's type if possible

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:207-249]()

### Statement Transformation

The `transform(Stmt*)` method follows a similar pattern but handles statement-specific concerns:

1. **Time tracking**: Preserves and restores time context for captures
2. **Prepend statements**: Collects statements that need to be prepended
3. **Suite consolidation**: Flattens nested `SuiteStmt` nodes
4. **Done tracking**: Marks statements as done when fully type-checked

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:289-320]()

---

## The Iterative Inference Loop

Type inference in Codon uses an iterative algorithm that repeatedly transforms the AST until all types are resolved or no progress is made.

```mermaid
flowchart TB
    start["inferTypes(Stmt*, isToplevel)"]
    start --> init["iteration = 1"]
    
    init --> loop_start["Loop Start"]
    
    loop_start --> check_max{"iteration >= MAX_TYPECHECK_ITER?"}
    check_max -->|Yes| max_error["Throw ParserException<br/>'cannot typecheck in reasonable time'"]
    
    check_max -->|No| increment["typecheckLevel++<br/>changedNodes = 0"]
    increment --> transform["tv.transform(result)"]
    
    transform --> first_iter{"iteration == 1 && isToplevel?"}
    first_iter -->|Yes| realize_forced["Realize @force_realize,<br/>@export, @c functions"]
    first_iter -->|No| check_done
    realize_forced --> check_done
    
    check_done{"result->isDone()?"}
    check_done -->|Yes| seal_unions["Seal dynamic unions<br/>in return type"]
    seal_unions --> success["Return result"]
    
    check_done -->|No| changed{"changedNodes > 0?"}
    changed -->|Yes| next_iter["iteration++"]
    next_iter --> loop_start
    
    changed -->|No| try_defaults["Try unifying unbound types<br/>with default values"]
    try_defaults --> defaults_worked{"Any defaults applied?"}
    defaults_worked -->|Yes| next_iter
    defaults_worked -->|No| fail["Return nullptr<br/>(typecheck failed)"]
```

### Iteration Mechanics

The `inferTypes()` function implements the core type inference loop with the following characteristics:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_TYPECHECK_ITER` | 1000 | Maximum iterations before timeout |

**Key variables:**
- `ctx->changedNodes`: Count of nodes marked done in current iteration
- `ctx->returnEarly`: Flag to skip remaining statements after return
- `ctx->typecheckLevel`: Nesting depth of type checking

**Termination conditions:**
1. **Success**: `result->isDone()` returns true
2. **Progress**: `changedNodes > 0` in current iteration (continue)
3. **No progress**: `changedNodes == 0` (try defaults, then fail)
4. **Timeout**: Iteration count exceeds `MAX_TYPECHECK_ITER`

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:45-167]()

### Default Type Unification

When no progress is made, the algorithm attempts to unify unbound types with their default values:

1. **Collect pending defaults**: From `ctx->getBase()->pendingDefaults`
2. **Seal dynamic unions**: Mark union types as sealed
3. **Apply default types**: Unify unbound generics with their defaults
4. **Retry**: If any defaults were applied, run another iteration

This handles cases like optional return types defaulting to `Union[NoneType]`.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:119-164]()

---

## Type Unification

Type unification is the core operation that resolves type constraints. The `unify()` method implements destructive unification with error handling.

```mermaid
graph LR
    unify["unify(Type* a, Type* b)"]
    unify --> check["Check if a << b<br/>(can unify)"]
    
    check -->|Compatible| perform["a->unify(b, &undo)"]
    check -->|Incompatible| undo_prepare["Create Unification undo"]
    
    undo_prepare --> attempt["a->unify(b, &undo)"]
    attempt --> error["Throw E(TYPE_UNIFY)<br/>with prettyString()"]
    
    perform --> return_a["Return a"]
```

### Unification Process

The unification algorithm:

1. **Quick check**: Test if types are already compatible using `a << b` operator
2. **Destructive unify**: Call `a->unify(b, &undo)` which modifies both types
3. **Error handling**: If unification fails, throw `TYPE_UNIFY` error with pretty-printed types
4. **Return**: Return the unified type (always `a`)

### Undo Support

The `Type::Unification` object tracks changes made during unification:
- Allows rollback if unification fails
- Used in speculative type matching (e.g., in `canCall()`)
- Prevents permanent type modifications during failed attempts

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:26-43]()

---

## Type Coercion and Expression Wrapping

The `wrapExpr()` and `canWrapExpr()` functions implement automatic type coercion by wrapping expressions with conversion calls.

```mermaid
graph TB
    start["wrapExpr(Expr** expr, Type* expectedType)"]
    start --> can_wrap["canWrap = canWrapExpr(exprType, expectedType)"]
    
    can_wrap --> check_result{"canWrap == true?"}
    check_result -->|No| fail["Return false"]
    
    check_result -->|Yes| has_fn{"Has conversion fn?"}
    has_fn -->|No| done["Return true"]
    has_fn -->|Yes| apply["*expr = transform(fn(*expr))"]
    apply --> done
    
    subgraph "canWrapExpr Decision Tree"
        canWrapExpr["canWrapExpr(exprType, expectedType)"]
        
        canWrapExpr --> type_check["Check type compatibility"]
        
        type_check --> generator{"Expected Generator?"}
        generator -->|Yes| iter_wrap["Wrap with __iter__()"]
        
        type_check --> float_int{"Expected float,<br/>got int?"}
        float_int -->|Yes| float_wrap["Wrap with float()"]
        
        type_check --> optional{"Expected Optional[T],<br/>got T?"}
        optional -->|Yes| opt_wrap["Wrap with Optional()"]
        
        type_check --> unwrap_opt{"Expected T,<br/>got Optional[T]?"}
        unwrap_opt -->|Yes| unwrap_wrap["Wrap with unwrap()"]
        
        type_check --> pyobj{"Expected pyobj?"}
        pyobj -->|Yes| to_py["Wrap with __to_py__()"]
        
        type_check --> from_pyobj{"Expected T,<br/>got pyobj?"}
        from_pyobj -->|Yes| from_py["Wrap with __from_py__()"]
        
        type_check --> callable{"Expected Callable?"}
        callable -->|Yes| partial_wrap["Convert to Callable"]
        
        type_check --> union{"Expected Union[...],<br/>got T?"}
        union -->|Yes| new_union["Wrap with __internal__.new_union()"]
        
        type_check --> unwrap_union{"Expected T,<br/>got Union[...]?"}
        unwrap_union -->|Yes| get_union["Wrap with __internal__.get_union()"]
        
        type_check --> super_cast{"Expected base class,<br/>got derived?"}
        super_cast -->|Yes| cast_super["Cast to super class"]
    end
```

### Common Coercion Patterns

| Source Type | Expected Type | Coercion | Function Called |
|-------------|---------------|----------|-----------------|
| `int` | `float` | Integer to float | `float(expr)` |
| `T` | `Optional[T]` | Wrap in optional | `Optional(expr)` |
| `Optional[T]` | `T` | Unwrap optional | `unwrap(expr)` |
| Any iterable | `Generator` | Call iterator | `expr.__iter__()` |
| `T` | `pyobj` | Convert to Python | `pyobj(expr.__to_py__())` |
| `pyobj` | `T` | Convert from Python | `T.__from_py__(expr.p)` |
| `T` | `Union[T, ...]` | Create union | `__internal__.new_union(expr, Union[...])` |
| `Union[T, ...]` | `T` | Extract union | `__internal__.get_union(expr, T)` |
| Function/Partial | `Callable[Args, Ret]` | Create callable wrapper | Generate proxy function |
| Derived class | Base class | Upcast | `__internal__.class_super(expr)` |

### No-Wrap Conditions

The `@no_argument_wrap` attribute on a function disables automatic coercion for its arguments.

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:588-930]()

---

## Expression Type Checking

The `TypecheckVisitor` implements specific `visit()` methods for each expression type. Each method follows a common pattern:

### Basic Expression Pattern

```mermaid
sequenceDiagram
    participant Client
    participant TypecheckVisitor
    participant Expr
    participant TypeContext
    
    Client->>TypecheckVisitor: transform(expr)
    TypecheckVisitor->>Expr: Initialize expr->type if null
    TypecheckVisitor->>Expr: accept(visitor)
    Expr->>TypecheckVisitor: visit(expr)
    TypecheckVisitor->>TypeContext: Look up types/values
    TypecheckVisitor->>TypecheckVisitor: Transform subexpressions
    TypecheckVisitor->>TypecheckVisitor: Unify types
    TypecheckVisitor->>TypecheckVisitor: Attempt realize()
    TypecheckVisitor->>Expr: Mark isDone() if complete
    TypecheckVisitor->>TypeContext: Increment changedNodes if done
    TypecheckVisitor->>Client: Return transformed expr
```

### Key Expression Types

**Literal expressions** (`NoneExpr`, `BoolExpr`, `IntExpr`, `FloatExpr`, `StringExpr`):
- Set type directly from literal value
- Static evaluation for compile-time constants
- Immediately marked as done

**Sources:** [codon/parser/visitors/typecheck/basic.cpp:12-111]()

**Identifier expressions** (`IdExpr`):
1. Look up identifier in context using `ctx->find()`
2. Check for captures and validate scope
3. Instantiate the type from the binding
4. Realize static expressions (replace with literal value)
5. Handle `@overload` dispatch functions
6. Mark done when type is fully realized

**Sources:** [codon/parser/visitors/typecheck/access.cpp:20-80]()

**Tuple expressions** (`TupleExpr`):
1. Transform each tuple element
2. Generate tuple type with `generateTuple(size)`
3. Unify each element with corresponding generic parameter
4. Mark done when all elements are done

**Sources:** [codon/parser/visitors/typecheck/collections.cpp:16-35]()

### Statement Expression (`StmtExpr`)

`StmtExpr` nodes wrap a sequence of statements followed by a final expression. Type checking:

1. Transform each statement in sequence
2. Transform the final expression
3. Unify the `StmtExpr` type with the final expression type
4. Mark done when all statements and expression are done

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:329-339]()

---

## Statement Type Checking

Statement type checking follows a similar visitor pattern but does not produce type values (statements have no type in the type system).

### Suite Statement Processing

`SuiteStmt` represents a sequence of statements. The visitor:

1. **Extract bindings**: Process `@Bindings` attribute for dominated variables
2. **Transform statements**: Call `transform()` on each statement
3. **Handle early return**: Stop processing if `ctx->returnEarly` is set
4. **Flatten suites**: Inline nested `SuiteStmt` nodes
5. **Mark done**: Set done when all statements are done

```mermaid
graph TB
    suite_start["visit(SuiteStmt*)"]
    suite_start --> extract_bindings["Extract @Bindings attribute"]
    extract_bindings --> add_decls["Add declarations for<br/>dominated variables"]
    
    add_decls --> loop_start["For each statement"]
    
    loop_start --> check_return{"ctx->returnEarly?"}
    check_return -->|Yes| skip_rest["Skip remaining statements"]
    check_return -->|No| transform_stmt["s = transform(s)"]
    
    transform_stmt --> check_suite{"Is SuiteStmt?"}
    check_suite -->|Yes| flatten["Flatten into parent list"]
    check_suite -->|No| add_to_list["Add to result list"]
    
    flatten --> next
    add_to_list --> next["Next statement"]
    next --> loop_start
    
    skip_rest --> mark_done["Mark done if all done"]
    mark_done --> suite_end["Return"]
```

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:342-380]()

### Expression Statements

`ExprStmt` simply wraps an expression and transforms it:

```cpp
void TypecheckVisitor::visit(ExprStmt *stmt) {
  stmt->expr = transform(stmt->getExpr());
  if (stmt->getExpr()->isDone())
    stmt->setDone();
}
```

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:383-387]()

### The `isDone()` Mechanism

Expressions and statements track completion status with `isDone()`:

- **Not done**: Contains unbound types or unresolved identifiers
- **Done**: All types resolved and expression can be code-generated
- **Changed tracking**: When marking a node done, `ctx->changedNodes` is incremented

This mechanism enables the iterative inference loop to determine when to stop iterating.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:51-118]()

---

## Complete Type Checking Example

Here's how type checking proceeds for a simple expression like `x + 1`:

```mermaid
sequenceDiagram
    participant Loop as Inference Loop
    participant Visitor as TypecheckVisitor
    participant Binary as BinaryExpr(+)
    participant IdExpr as IdExpr(x)
    participant IntExpr as IntExpr(1)
    
    Note over Loop: Iteration 1
    Loop->>Visitor: transform(x + 1)
    Visitor->>Binary: accept(visitor)
    Binary->>Visitor: visit(BinaryExpr)
    
    Visitor->>IdExpr: transform(x)
    IdExpr->>Visitor: Look up x in context
    Note over Visitor: x has type ?1 (unbound)
    IdExpr-->>Visitor: Done=false
    
    Visitor->>IntExpr: transform(1)
    Note over IntExpr: Type is int (concrete)
    IntExpr-->>Visitor: Done=true (changedNodes++)
    
    Note over Visitor: Try to find __add__ method
    Note over Visitor: Need concrete type for x
    Binary-->>Visitor: Done=false
    
    Note over Loop: Iteration 2
    Note over Loop: x is unified with int elsewhere
    Loop->>Visitor: transform(x + 1)
    Visitor->>Binary: accept(visitor)
    Binary->>Visitor: visit(BinaryExpr)
    
    Visitor->>IdExpr: transform(x)
    Note over IdExpr: x now has type int
    IdExpr-->>Visitor: Done=true (changedNodes++)
    
    Note over Visitor: Find int.__add__(int, int) -> int
    Visitor->>Visitor: Unify result type with int
    Binary-->>Visitor: Done=true (changedNodes++)
    
    Note over Loop: result->isDone() == true
    Loop->>Loop: Return result
```

**Sources:** [codon/parser/visitors/typecheck/op.cpp:61-204](), [codon/parser/visitors/typecheck/infer.cpp:45-167]()

---

## Summary

Expression and statement type checking in Codon follows these key principles:

1. **Iterative inference**: The `inferTypes()` loop repeatedly transforms the AST until all types are resolved
2. **Visitor pattern**: Each AST node type has a corresponding `visit()` method
3. **Type unification**: The `unify()` operation resolves type constraints destructively
4. **Automatic coercion**: The `wrapExpr()` mechanism inserts conversion calls automatically
5. **Progress tracking**: The `isDone()` and `changedNodes` mechanisms enable termination detection
6. **Default fallback**: Unbound types with defaults are unified when no progress is made

This design enables gradual type inference where partial type information is propagated through the AST over multiple iterations until a fixed point is reached.

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:1-420](), [codon/parser/visitors/typecheck/infer.cpp:1-167](), [codon/parser/visitors/typecheck/typecheck.h:1-100]()

---

# Page: Class and Function Type Checking

# Class and Function Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/error.cpp](codon/compiler/error.cpp)
- [codon/compiler/error.h](codon/compiler/error.h)
- [codon/parser/ast/error.h](codon/parser/ast/error.h)
- [codon/parser/visitors/typecheck/assign.cpp](codon/parser/visitors/typecheck/assign.cpp)
- [codon/parser/visitors/typecheck/class.cpp](codon/parser/visitors/typecheck/class.cpp)
- [codon/parser/visitors/typecheck/collections.cpp](codon/parser/visitors/typecheck/collections.cpp)
- [codon/parser/visitors/typecheck/loops.cpp](codon/parser/visitors/typecheck/loops.cpp)
- [codon/parser/visitors/typecheck/op.cpp](codon/parser/visitors/typecheck/op.cpp)
- [codon/parser/visitors/typecheck/special.cpp](codon/parser/visitors/typecheck/special.cpp)
- [test/parser/typecheck/test_access.codon](test/parser/typecheck/test_access.codon)
- [test/parser/typecheck/test_call.codon](test/parser/typecheck/test_call.codon)
- [test/parser/typecheck/test_class.codon](test/parser/typecheck/test_class.codon)
- [test/parser/typecheck/test_infer.codon](test/parser/typecheck/test_infer.codon)
- [test/parser/typecheck/test_typecheck.codon](test/parser/typecheck/test_typecheck.codon)

</details>



## Purpose and Scope

This page documents how the Codon compiler performs type checking for class and function definitions, including generic type parameters, inheritance hierarchies, method dispatch, and virtual table generation for polymorphic types. The type checking phase validates type annotations, resolves generic parameters, computes method resolution order (MRO), and generates magic methods.

For type checking of expressions and statements (including function and method calls), see [Expression and Statement Type Checking](#4.4.1). For special transformations and compiler intrinsics, see [Special Transformations and Intrinsics](#4.4.3).

## Class Type Checking Overview

Class type checking occurs in the `TypecheckVisitor::visit(ClassStmt*)` method, which processes class definitions in multiple phases:

```mermaid
graph TB
    Start["ClassStmt AST"] --> CheckExtend{"@extend attribute?"}
    CheckExtend -->|No| NewClass["Generate canonical name<br/>Create ClassType/UnionType"]
    CheckExtend -->|Yes| FindExisting["Find existing class<br/>Validate extension allowed"]
    
    NewClass --> AddGenerics["Process generic parameters<br/>Add to type context"]
    FindExisting --> AddGenerics
    
    AddGenerics --> ParseBases["Parse base classes<br/>Compute MRO"]
    ParseBases --> ProcessFields["Collect class fields<br/>Handle class variables"]
    ProcessFields --> NestedClasses["Transform nested classes"]
    NestedClasses --> GenerateMagics["Generate magic methods<br/>__new__, __init__, etc."]
    GenerateMagics --> InheritMethods["Add inherited methods<br/>Mark virtual methods"]
    InheritMethods --> ProcessMethods["Transform class methods<br/>Handle @property, @setter"]
    ProcessMethods --> Generalize["Generalize generic types<br/>Remove from context"]
    Generalize --> Done["ClassStmt typechecked<br/>Added to cache"]
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:22-388]()

### Class Registration and Context Management

When a new class is encountered, the compiler generates a canonical name and creates either a `ClassType` or `UnionType`. The class is added to the type context and made always visible to allow recursive references:

| Step | Action | Context Changes |
|------|--------|-----------------|
| 1. Generate canonical name | `ctx->generateCanonicalName(name, ...)` | Unique identifier created |
| 2. Create ClassType | `std::make_shared<ClassType>(...)` | Type object instantiated |
| 3. Instantiate type var | `instantiateTypeVar(classItem->getType())` | Wraps in type variable |
| 4. Add to context | `ctx->add(name, timedItem)` | Name binding created |
| 5. Add always visible | `ctx->addAlwaysVisible(classItem)` | Available in nested scopes |

**Sources:** [codon/parser/visitors/typecheck/class.cpp:36-62]()

## Generic Type Parameters

Generic parameters are processed before base classes and fields. Each generic becomes either a type generic or a static generic:

```mermaid
graph LR
    Param["Generic Parameter"] --> CheckStatic{"Static generic?"}
    CheckStatic -->|Yes| StaticVar["Create Unbound with staticKind<br/>Add as variable"]
    CheckStatic -->|No| CheckTrait{"TypeTrait?"}
    CheckTrait -->|Yes| TraitVar["Parse trait constraint<br/>Set trait on Link"]
    CheckTrait -->|No| TypeVar["Create Unbound<br/>Add as type"]
    
    StaticVar --> AddToClass["Add to ClassType.generics<br/>with LiteralKind"]
    TraitVar --> AddToClass
    TypeVar --> AddToClass
    
    AddToClass --> Generalize["Generalize at typecheckLevel"]
```

Generic parameters support:
- **Type generics**: `T`, `U`, etc. represented as `LinkType` with `kind=Unbound`
- **Static generics**: `Literal[int]`, `Literal[str]`, `Literal[bool]` for compile-time values
- **Trait constraints**: `CallableTrait[[T], R]`, `TypeTrait[T]` for constrained generics
- **Default types**: Optional default type for generic parameters

**Sources:** [codon/parser/visitors/typecheck/class.cpp:106-143]()

### Generic Parameter Storage

Each generic is stored in `ClassType::generics` as a tuple of `(name, type, id, staticKind)`:

```cpp
// From ClassType representation
struct Generic {
    std::string name;           // Canonical name (e.g., "T1")
    TypePtr type;               // The generic type (Link with Unbound)
    int id;                     // Unique identifier
    LiteralKind staticKind;     // Runtime, Int, Str, or Bool
};
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:139-141]()

## Inheritance and Method Resolution Order

### Static Inheritance

Codon supports static inheritance using the `Static[BaseClass]` syntax, which copies fields and methods from the base class without runtime polymorphism:

```mermaid
graph TB
    ParseBases["parseBaseClasses()"] --> Validate{"Validate inheritance<br/>rules"}
    Validate -->|Tuple inherits Tuple| AllowTuple["Copy fields"]
    Validate -->|Reference inherits Reference| AllowRef["Copy fields & methods"]
    Validate -->|Invalid combination| Error["E(Error::CLASS_NO_INHERIT)"]
    
    AllowTuple --> AddHiddenGenerics["Add hidden generics<br/>from base classes"]
    AllowRef --> AddHiddenGenerics
    
    AddHiddenGenerics --> CopyFields["Copy base class fields<br/>with name deduplication"]
    CopyFields --> ComputeMRO["Compute MRO using C3<br/>linearization algorithm"]
    ComputeMRO --> MarkRTTI{"Dynamic inheritance?"}
    MarkRTTI -->|Yes| SetRTTI["Set rtti=true<br/>Enable vtables"]
    MarkRTTI -->|No| SkipRTTI["Static only"]
    SetRTTI --> Done["MRO computed"]
    SkipRTTI --> Done
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:395-480]()

### MRO Computation

The Method Resolution Order (MRO) is computed using the C3 linearization algorithm via `Cache::mergeC3()`:

| Input | Processing | Output |
|-------|------------|--------|
| Base class list | For each base: `getClass(base)->mro` | Ordered list of types |
| Current class | Insert as first element | Defines method lookup order |
| Merge conflicts | C3 algorithm resolution | Error if no consistent order |

The MRO determines:
1. Method lookup order for overriding
2. Field layout for memory allocation
3. Virtual method table organization

**Sources:** [codon/parser/visitors/typecheck/class.cpp:400-478]()

### Field Inheritance

Fields from base classes are copied with name deduplication:

```cpp
// Pseudo-code from parseBaseClasses
for (auto &field : baseClass->fields) {
    string fieldName = field.name;
    // Deduplicate: if "x" exists, rename to "x#1", "x#2", etc.
    int count = countSameName(args, fieldName);
    if (count > 0)
        fieldName = fmt::format("{}#{}", fieldName, count);
    
    cls->fields.emplace_back(
        fieldName,
        instantiateType(field.type, derivedClass),
        field.baseClass  // Track original class
    );
}
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:441-468]()

## Class Field Processing

### Field Types

Classes contain three types of fields:

```mermaid
graph LR
    Fields["Class Fields"] --> Regular["Regular Fields<br/>x: int = 10"]
    Fields --> ClassVar["Class Variables<br/>cx: ClassVar[str]"]
    Fields --> Static["Static Constants<br/>cx = 15"]
    
    Regular --> Instance["Stored in instances<br/>Each object has own copy"]
    ClassVar --> Shared["Stored globally<br/>Shared across instances"]
    Static --> Global["Module-level global<br/>Shared across instances"]
    
    Instance --> TypeCheck["Must be type-annotated<br/>or auto-deduced"]
    Shared --> GlobalVar["Registered as global<br/>in JIT mode"]
    Global --> GlobalVar
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:177-202]()

### Class Variable Handling

Class variables (marked with `ClassVar` or defined without type annotation at class level) are transformed into module-level globals:

```cpp
// For: class Foo: cx = 15
string varName = fmt::format("{}.{}", canonicalName, fieldName);
auto assign = N<AssignStmt>(N<IdExpr>(varName), fieldDefault, nullptr);
assign->setUpdate();
varStmts.push_back(assign);
cls.classVars[fieldName] = varName;  // Track mapping

// Register as global
auto val = ctx->forceFind(varName);
val->baseName = "";
val->scope = {0};
registerGlobal(val->canonicalName);
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:180-194]()

### Auto-Deduced Members

Classes with `@deduce` attribute automatically deduce member types from the first `__init__` method:

```mermaid
graph TB
    Deduce["@deduce attribute"] --> FindInit["Find first __init__<br/>with self parameter"]
    FindInit --> ExtractMembers["Extract self.x assignments<br/>from method body"]
    ExtractMembers --> CreateGenerics["Create generic T_x<br/>for each member x"]
    CreateGenerics --> AddFields["Add fields:<br/>x: T_x"]
    AddFields --> RemoveInit["Remove 'init' from<br/>magic method list"]
```

Example transformation:
```python
# Input:
@deduce
class Foo:
    def __init__(self):
        self.x = 1
        self.y = "s"

# Transformed to:
class Foo[T_x, T_y]:
    x: T_x
    y: T_y
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:494-518]()

## Method Processing

### Method Collection

Class methods are collected from nested `FunctionStmt` nodes within the class suite:

```mermaid
graph TB
    Suite["ClassStmt suite"] --> GetMethods["getClassMethods()"]
    GetMethods --> Filter{"Statement type?"}
    Filter -->|FunctionStmt| AddMethod["Add to fnStmts"]
    Filter -->|ClassStmt| AddNested["Process nested class"]
    Filter -->|ExprStmt| CheckDoc{"Docstring?"}
    Filter -->|Other| Error["E(Error::CLASS_BAD_ATTR)"]
    
    CheckDoc -->|StringExpr| Ignore["Ignore"]
    CheckDoc -->|Other| Error
    
    AddMethod --> CheckSetter{"@property.setter?"}
    CheckSetter -->|Yes| RenameSetter["Rename to __setter_name"]
    CheckSetter -->|No| KeepName["Keep original name"]
    
    RenameSetter --> Transform["transform(FunctionStmt)"]
    KeepName --> Transform
    AddNested --> Transform
    Transform --> AddToCache["Add to cls.methods"]
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:296-312](), [codon/parser/visitors/typecheck/class.cpp:523-537]()

### Virtual Method Marking

Methods are marked as virtual if they override a method from a base class:

```cpp
// Banned methods cannot be virtual
auto banned = std::set<std::string>{
    "__init__", "__new__", "__raw__",
    "__tuplesize__", "__repr_default__"
};

// Check each method against parent classes
for (const auto &method : cls.methods | std::views::keys) {
    for (size_t mi = 1; mi < cls.mro.size(); mi++) {
        auto baseClass = cls.mro[mi]->name;
        if (in(getClass(baseClass)->methods, method) && 
            !in(banned, method)) {
            cls.virtuals.insert(method);
            // Also mark in parent classes
            getClass(baseClass)->virtuals.insert(method);
        }
    }
}
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:323-340]()

### Property Setters

Property setters use special syntax `@property_name.setter`:

```python
class Foo:
    @property
    def x(self): return self._x
    
    @x.setter
    def x(self, v): self._x = v
```

The setter decorator is transformed by renaming the method to `__setter_x`:

```cpp
// Check for @setter pattern
if (match(decorator, M<DotExpr>(M<IdExpr>(funcName), "setter")) &&
    fp->size() == 2) {
    fp->name = fmt::format("{}{}", FN_SETTER_SUFFIX, funcName);
    decorator = nullptr;  // Remove decorator
}
```

Assignment to `obj.x` becomes a call to `__setter_x(obj, value)`.

**Sources:** [codon/parser/visitors/typecheck/class.cpp:299-305]()

## Magic Method Generation

### Overview

The compiler automatically generates magic methods for classes based on attributes:

```mermaid
graph TB
    ClassStmt["ClassStmt with attributes"] --> CheckMagics{"Attr::ClassMagic?"}
    CheckMagics -->|Yes| GetList["Get magic method list<br/>from attribute"]
    CheckMagics -->|No| NoMagics["No auto-generation"]
    
    GetList --> IterateMagics["For each magic in list"]
    IterateMagics --> Generate["codegenMagic(magic, type, args)"]
    Generate --> Transform["transform(FunctionStmt)"]
    Transform --> AddMethod["Add to class methods"]
    
    Generate -->|"new"| NewMethod["__new__() -> T"]
    Generate -->|"init"| InitMethod["__init__(self, fields...)"]
    Generate -->|"eq/ne/lt/..."| CmpMethod["Comparison methods"]
    Generate -->|"hash"| HashMethod["__hash__() -> int"]
    Generate -->|"getitem"| GetItem["__getitem__(index)"]
    Generate -->|"iter"| Iter["__iter__()"]
    Generate -->|"pickle"| Pickle["Serialization methods"]
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:257-263](), [codon/parser/visitors/typecheck/class.cpp:578-711]()

### Magic Method Catalog

| Magic | Signature | Purpose |
|-------|-----------|---------|
| `new` | `__new__(fields...) -> T` | Construct instance (tuple) or allocate (class) |
| `init` | `__init__(self, fields...)` | Initialize instance fields |
| `raw` | `__raw__(self)` | Get raw pointer to object |
| `hash` | `__hash__(self) -> int` | Compute hash value |
| `eq`, `ne`, `lt`, `le`, `gt`, `ge` | `__op__(self, other: T) -> bool` | Comparison operators |
| `getitem` | `__getitem__(self, index: int)` | Tuple element access |
| `iter` | `__iter__(self)` | Iterate over tuple elements |
| `contains` | `__contains__(self, what) -> bool` | Membership test |
| `len` | `__len__(self) -> int` | Get length |
| `pickle` | `__pickle__(self, dest: Ptr[byte])` | Serialize to bytes |
| `unpickle` | `__unpickle__(src: Ptr[byte]) -> T` | Deserialize from bytes |
| `to_py`, `from_py` | Python interop | Convert to/from PyObject |
| `to_gpu`, `from_gpu` | GPU interop | Transfer to/from GPU memory |

**Sources:** [codon/parser/visitors/typecheck/class.cpp:578-711]()

### Constructor Generation

For reference classes, `__new__` allocates and `__init__` initializes:

```python
# Generated for: class Foo: x: int; y: str
def __new__() -> Foo:
    return __magic__.new(Foo)  # Allocates memory

def __init__(self: Foo, x: int, y: str) -> None:
    self.x = x
    self.y = y
```

For tuples, `__new__` directly constructs the value:

```python
# Generated for: @tuple class Foo: x: int; y: str
def __new__(x: int, y: str) -> Foo:
    return (x, y)  # Internal tuple construction
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:593-612]()

### Comparison Method Generation

All comparison methods delegate to `__magic__.op(self, other)`:

```python
# Generated comparison methods
def __eq__(self: T, obj: T) -> bool:
    return __magic__.eq(self, obj)

def __lt__(self: T, obj: T) -> bool:
    return __magic__.lt(self, obj)
```

The magic methods perform member-wise comparison:

**Sources:** [codon/parser/visitors/typecheck/class.cpp:637-643]()

## Virtual Tables and Polymorphism

### vtable Structure

When classes use dynamic inheritance (non-`Static` base classes), the compiler generates virtual tables for dynamic dispatch:

```mermaid
graph TB
    VirtualMethod["Virtual method identified"] --> GetThunkID["class_get_thunk_id(F, T)"]
    GetThunkID --> AssignID["Assign unique thunk ID"]
    AssignID --> BaseVTable["Add to base class vtable"]
    BaseVTable --> IterateDerived["For each derived class"]
    
    IterateDerived --> GenerateThunk["generateThunkAST(fp, base, derived)"]
    GenerateThunk --> ThunkBody["Create thunk function:<br/>_thunk.BASE.FN.ARGS"]
    ThunkBody --> CastSelf["Cast self from BASE to DERIVED<br/>via class_base_to_derived"]
    CastSelf --> CallMethod["Call actual derived method"]
    CallMethod --> RealizeThunk["Realize thunk function"]
    RealizeThunk --> AddToVTable["Add to derived vtable[key]"]
    
    AddToVTable --> PopulateVTables["class_populate_vtables()"]
    PopulateVTables --> SetRTTI["class_set_rtti_vtable(id, size)"]
    SetRTTI --> SetFns["class_set_rtti_vtable_fn(id, fnID, ptr)"]
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:24-71](), [codon/parser/visitors/typecheck/special.cpp:139-266]()

### Thunk Generation

A thunk is a wrapper function that adjusts the `self` pointer and dispatches to the correct method:

```cpp
// Thunk for: class Base; class Derived(Base)
// When calling base.method() on a Derived instance:

def _thunk.Base.method.Base.int(self: Base, arg: int):
    // Debug call
    __internal__.class_thunk_debug("Base", "method", "Base.int", 
                                   self, arg)
    
    // Cast self from Base to Derived
    derived_self = __internal__.class_base_to_derived(
        self, Base, Derived)
    
    // Call actual Derived.method
    return Derived.method(derived_self, arg)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:139-197]()

### vtable Population

After all thunks are generated, `class_populate_vtables()` fills the runtime vtables:

```cpp
// Generated AST in generateClassPopulateVTablesAST()
for each realized class:
    if class.vtable.empty(): continue
    
    // Set up vtable structure
    __internal__.class_set_rtti_vtable(
        class.id, thunkIds.size() + 2, class.type)
    
    // Fill each vtable slot
    for (key, function) in class.vtable:
        thunkID = thunkIds[key]
        fnPtr = Function[Args, Ret](function).__raw__()
        __internal__.class_set_rtti_vtable_fn(
            class.id, thunkID, fnPtr, class.type)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:73-108]()

### Base-to-Derived Distance

For pointer adjustment during casting, the compiler computes field offsets:

```cpp
// class_base_derived_dist(Base, Derived) returns:
// Tuple[<types before Base in Derived>].__elemsize__

// Example: class Derived(Base)
//   Base fields: x: int, y: int
//   Derived adds: z: str before Base fields
// Distance = sizeof(str) = offset to Base fields in Derived
```

This allows the runtime to correctly adjust pointers when casting between base and derived classes.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:110-137]()

## Tuple Type Special Handling

### Tuple Generation

Tuples are handled specially with compile-time size constraints:

```cpp
ClassType* generateTuple(size_t n, bool generateNew) {
    if (n > MAX_TUPLE)  // MAX_TUPLE = 16
        E(Error::CUSTOM, "tuple too large");
    
    string key = fmt::format("{}.{}", TYPE_TUPLE, n);
    auto val = getImport(STDLIB_IMPORT)->ctx->find(key);
    
    if (!val) {
        // Create Tuple type with n generics
        auto t = std::make_shared<ClassType>(ctx->cache, TYPE_TUPLE);
        t->isTuple = true;
        
        // Add generics: T1, T2, ..., Tn
        for (size_t i = 0; i < n; i++) {
            t->generics.emplace_back(
                fmt::format("T{}", i + 1),
                fieldType, linkId, LiteralKind::Runtime);
        }
        val = getImport(STDLIB_IMPORT)->ctx->addType(key, key, t);
    }
    
    // Generate __new__ method if needed
    if (generateNew && !in(ctx->cache->generatedTuples, n)) {
        // Create: def __new__(item1: T1, ..., itemN: TN) -> Tuple[T1,...,TN]
        ctx->cache->generatedTuples.insert(n);
        // ... generate and transform __new__ function
    }
    
    return val->getType()->getClass();
}
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:731-782]()

### Heterogeneous Tuple Iteration

Heterogeneous tuples cannot be iterated with normal for loops, but special static iteration is supported:

```python
# Heterogeneous tuple: (int, str, float)
t = (1, "s", 3.14)

# Static iteration (unrolled at compile time)
for i in statictuple(t):
    print(i)  # Type of i varies: int, str, float
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:351-357]()

## Nested Classes

### Nested Class Naming

Nested classes have their names qualified with the parent class name:

```cpp
void transformNestedClasses(const ClassStmt *stmt, ...) {
    for (const auto &sp : getClassMethods(stmt->suite)) {
        if (auto cp = cast<ClassStmt>(sp)) {
            auto origName = cp->getName();
            auto parentName = stmt->getName();
            
            // Rename: class A.B instead of just B
            cp->name = fmt::format("{}.{}", parentName, origName);
            
            auto tsp = transform(cp);
            // Process transformed class
            
            // Add short name alias in context
            ctx->add(origName, ctx->forceFind(fullName));
        }
    }
}
```

This ensures nested classes can be referenced as `Outer.Inner` while still allowing short name `Inner` within the outer class scope.

**Sources:** [codon/parser/visitors/typecheck/class.cpp:540-565]()

## Function Type Checking Integration

Function type checking (covered in detail in [Expression and Statement Type Checking](#4.4.1)) integrates with class type checking through:

### Method Realization

Methods are realized with class generics in scope:

```cpp
// When realizing class methods
withClassGenerics(baseClass, [&]() {
    return transform(clean_clone(functionAST));
});
```

This ensures method generic parameters properly reference class generics.

**Sources:** [codon/parser/visitors/typecheck/class.cpp:272-289]()

### Overload Resolution

Method overloads are stored per method name in `cls.methods`:

```cpp
// Storage: map<methodName, list<overload_canonical_names>>
cls.methods[methodName].push_back(methodCanonicalName);

// Lookup during call resolution:
auto overloads = findMethod(classType, methodName);
for (auto &overload : overloads) {
    // Try to unify call with this overload
    if (canUnify(callArgs, overload->args))
        return overload;
}
```

**Sources:** References in method lookup throughout typecheck/

## Named Tuples

Named tuples are synthetic classes generated from `namedtuple()` calls:

```mermaid
graph LR
    Call["namedtuple('Foo', ['x', ('y', int)])"] --> Extract["Extract name and fields"]
    Extract --> CreateGenerics["Create T1, T2, ...<br/>for untyped fields"]
    CreateGenerics --> CreateParams["Create field params:<br/>x: T1, y: int"]
    CreateParams --> GenerateClass["Generate ClassStmt:<br/>@tuple class Foo[T1]"]
    GenerateClass --> InheritTuple["Base: tuple"]
    InheritTuple --> Transform["Transform to add to cache"]
```

Example transformation:
```python
# Input:
Foo = namedtuple('Foo', ['x', ('y', int)])

# Transformed to:
@tuple
class Foo[T1]:
    x: T1
    y: int
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:381-414]()

## Error Handling

### Common Type Checking Errors

| Error Code | Condition | Example |
|------------|-----------|---------|
| `CLASS_ID_NOT_FOUND` | Base class not found | `class Foo(Bar): pass` where `Bar` undefined |
| `CLASS_NO_INHERIT` | Invalid inheritance | Tuple inheriting from reference class |
| `CLASS_TUPLE_INHERIT` | Reference inheriting tuple | `class Foo(Tuple): pass` |
| `CLASS_BAD_MRO` | Inconsistent hierarchy | Diamond inheritance without valid C3 order |
| `CLASS_NO_EXTEND` | Extending forbidden class | `@extend class Tuple: ...` |
| `CLASS_ARG_TWICE` | Duplicate field | `class Foo: x: int; x: str` |
| `CLASS_BAD_ATTR` | Invalid class member | Statement other than def/class/docstring |
| `GENERICS_MISMATCH` | Wrong generic count | `List[int, str]` (List takes 1 generic) |

**Sources:** [codon/compiler/error.h:63-75](), [codon/parser/visitors/typecheck/class.cpp:66-75]()

### Error Context

Type checking errors include full realization context:

```
'float' does not match expected type 'int'
during the realization of Foo[float].method(x: float, y: int)
during the realization of Bar[float]
```

**Sources:** Test files showing error messages

---

**Primary Sources:**
- [codon/parser/visitors/typecheck/class.cpp:1-785]()
- [codon/parser/visitors/typecheck/special.cpp:24-373]()
- [codon/parser/visitors/typecheck/op.cpp:1-200]()
- [codon/parser/visitors/typecheck/assign.cpp:1-507]()
- [codon/compiler/error.h:1-223]()
- [test/parser/typecheck/test_class.codon:1-572]()
- [test/parser/typecheck/test_call.codon:1-480]()
- [test/parser/typecheck/test_infer.codon:1-400]()

---

# Page: Special Transformations and Intrinsics

# Special Transformations and Intrinsics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/error.cpp](codon/compiler/error.cpp)
- [codon/compiler/error.h](codon/compiler/error.h)
- [codon/parser/ast/error.h](codon/parser/ast/error.h)
- [codon/parser/visitors/typecheck/special.cpp](codon/parser/visitors/typecheck/special.cpp)
- [test/parser/typecheck/test_access.codon](test/parser/typecheck/test_access.codon)
- [test/parser/typecheck/test_call.codon](test/parser/typecheck/test_call.codon)
- [test/parser/typecheck/test_class.codon](test/parser/typecheck/test_class.codon)
- [test/parser/typecheck/test_infer.codon](test/parser/typecheck/test_infer.codon)
- [test/parser/typecheck/test_typecheck.codon](test/parser/typecheck/test_typecheck.codon)

</details>



## Purpose and Scope

This document describes special AST transformations and compiler intrinsics handled during type checking. These transformations enable advanced features like static type introspection, vtable generation for polymorphism, and compile-time evaluation of built-in functions. The transformations occur in the `TypecheckVisitor` and generate specialized ASTs or evaluate expressions statically.

For general type checking of expressions and statements, see [Expression and Statement Type Checking](#4.4.1). For class and function type checking, see [Class and Function Type Checking](#4.4.2).

## System Overview

```mermaid
graph TB
    subgraph "TypecheckVisitor Entry Points"
        TC["TypecheckVisitor"]
        PrepVT["prepareVTables()"]
        GenSpec["generateSpecialAst()"]
        TransBuiltin["transform*() methods"]
    end
    
    subgraph "VTable & Polymorphism"
        GenThunk["generateThunkAST()"]
        GenThunkID["generateGetThunkIDAst()"]
        PopVT["generateClassPopulateVTablesAST()"]
        BaseDist["generateBaseDerivedDistAST()"]
    end
    
    subgraph "Type Introspection"
        IsInstance["transformIsInstance()"]
        HasAttr["transformHasAttr()"]
        TypeFn["transformTypeFn()"]
        StaticLen["transformStaticLen()"]
        HasRTTI["transformHasRttiFn()"]
    end
    
    subgraph "Special Constructors"
        NamedTuple["transformNamedTuple()"]
        Partial["transformFunctoolsPartial()"]
        Ptr["transformPtr()"]
        Array["transformArray()"]
    end
    
    subgraph "Inheritance Helpers"
        Super["transformSuper()"]
        SuperF["transformSuperF()"]
    end
    
    subgraph "Union Operations"
        UnionNew["generateUnionNewAST()"]
        UnionTag["generateUnionTagAST()"]
    end
    
    subgraph "Static Operations"
        Realized["transformRealizedFn()"]
        StaticPrint["transformStaticPrintFn()"]
        FnCanCall["transformStaticFnCanCall()"]
        FnArgType["transformStaticFnArgGetType()"]
    end
    
    subgraph "Generated AST"
        FnCallInt["generateFunctionCallInternalAST()"]
        NamedKeys["generateNamedKeysAST()"]
        TupleMul["generateTupleMulAST()"]
    end
    
    TC --> PrepVT
    TC --> GenSpec
    TC --> TransBuiltin
    
    PrepVT --> GenThunk
    PrepVT --> GenThunkID
    PrepVT --> PopVT
    PrepVT --> BaseDist
    
    GenSpec --> FnCallInt
    GenSpec --> UnionNew
    GenSpec --> UnionTag
    GenSpec --> NamedKeys
    GenSpec --> TupleMul
    
    TransBuiltin --> IsInstance
    TransBuiltin --> HasAttr
    TransBuiltin --> TypeFn
    TransBuiltin --> StaticLen
    TransBuiltin --> NamedTuple
    TransBuiltin --> Partial
    TransBuiltin --> Ptr
    TransBuiltin --> Array
    TransBuiltin --> Super
    TransBuiltin --> SuperF
    TransBuiltin --> Realized
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:1-1161]()

## VTable Generation and Polymorphism

### Overview

VTable generation enables dynamic dispatch for polymorphic class hierarchies. When a derived class overrides methods from a base class, the compiler generates thunks that handle type conversions between base and derived types.

```mermaid
graph TB
    subgraph "VTable Preparation Flow"
        Start["prepareVTables()"]
        GetThunkID["class_get_thunk_id()"]
        PopVTables["class_populate_vtables()"]
        BaseDist["class_base_derived_dist()"]
    end
    
    subgraph "Per-Function Processing"
        GenThunkID["generateGetThunkIDAst()"]
        GenThunk["generateThunkAST()"]
        ThunkCache["ctx->cache->thunkIds"]
    end
    
    subgraph "Runtime Setup"
        SetRTTI["__internal__.class_set_rtti_vtable()"]
        SetVTFn["__internal__.class_set_rtti_vtable_fn()"]
    end
    
    Start --> GetThunkID
    Start --> PopVTables
    Start --> BaseDist
    
    GetThunkID --> GenThunkID
    GenThunkID --> GenThunk
    GenThunkID --> ThunkCache
    GenThunk --> ThunkCache
    
    PopVTables --> SetRTTI
    PopVTables --> SetVTFn
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:28-71]()

### Thunk Generation

Thunks are adapter functions that convert a base class pointer to a derived class pointer and call the appropriate overridden method.

**Thunk Structure:**
```
def _thunk.<BASE>.<FN>.<ARGS>(self, <ARGS...>):
    return <FN>(
        __internal__.class_base_to_derived(self, <BASE>, <DERIVED>),
        <ARGS...>)
```

The thunk generation process:

1. **Identify virtual methods** - Methods that can be overridden in derived classes
2. **Create unique thunk ID** - Stored in `ctx->cache->thunkIds` using signature `(baseCls, fnSig)`
3. **Generate thunk for each derived class** - Creates adapter for each class in the MRO
4. **Store in vtable** - Each class realization maintains `vtable` mapping thunk keys to functions

**Implementation Details:**

| Function | Purpose | Key Operations |
|----------|---------|---------------|
| `prepareVTables()` | Main entry point | Iterates all functions, realizes special vtable functions |
| `generateGetThunkIDAst()` | Generate thunk ID getter | Creates thunks for all derived classes, returns unique ID |
| `generateThunkAST()` | Create individual thunk | Generates adapter function with base-to-derived conversion |
| `generateClassPopulateVTablesAST()` | Populate runtime vtables | Generates calls to `class_set_rtti_vtable_fn` |
| `generateBaseDerivedDistAST()` | Calculate offset | Returns byte offset from base to derived class fields |

**Sources:** [codon/parser/visitors/typecheck/special.cpp:139-266]()

### Example Usage

From test file showing polymorphism with vtables:

```python
class A:
    def foo(self, a: int): return (f'A({self.a})', a)
    
class B(A):
    def foo(self, a): return (f'B({self.a},{self.b})', a + self.b)

def foo(i: A):  # polymorphic call
    x = i.foo(1)
    print(*x)

l = [A(1), B(2,3)]
for i in l: foo(i)  # vtable dispatch occurs here
```

**Sources:** [test/parser/typecheck/test_call.codon:793-821]()

## Type Introspection Functions

### isinstance() Transformation

The `isinstance()` function is evaluated at compile time, returning a static boolean expression.

**Special Cases:**

| Check | Meaning | Example |
|-------|---------|---------|
| `isinstance(obj, ByVal)` | Is tuple type? | `isinstance((1,2), ByVal)` → `True` |
| `isinstance(obj, ByRef)` | Is reference type? | `isinstance([1], ByRef)` → `True` |
| `isinstance(obj, Union)` | Is union type? | `isinstance(x, Union)` where `x: Union[int,str]` |
| `isinstance(obj, (T1, T2, ...))` | Check multiple types | `isinstance(x, (int, float))` |

**Union Type Handling:**

For union types, `isinstance` generates a runtime tag check:
```python
# isinstance(u, int) where u: Union[int, str]
# Transforms to:
__internal__.union_get_tag(u) == 0  # if int is at index 0
```

**Implementation Flow:**

```mermaid
graph TB
    IsInst["transformIsInstance()"]
    
    subgraph "Static Evaluation Path"
        CheckType["Check target type"]
        EvalByVal["ByVal/ByRef check?"]
        EvalUnion["Union type check?"]
        EvalStatic["Static type match?"]
    end
    
    subgraph "Dynamic Path"
        GenTag["Generate union tag check"]
        GenMRO["Check MRO for inheritance"]
    end
    
    subgraph "Result"
        BoolTrue["N<BoolExpr>(true)"]
        BoolFalse["N<BoolExpr>(false)"]
        TagCheck["N<BinaryExpr>(tag == id)"]
    end
    
    IsInst --> CheckType
    CheckType --> EvalByVal
    CheckType --> EvalUnion
    CheckType --> EvalStatic
    
    EvalByVal --> BoolTrue
    EvalByVal --> BoolFalse
    EvalUnion --> GenTag
    GenTag --> TagCheck
    EvalStatic --> GenMRO
    GenMRO --> BoolTrue
    GenMRO --> BoolFalse
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:572-649]()

### hasattr() Transformation

The `hasattr()` function checks for attribute or method existence at compile time, with optional argument type checking.

**Extended Syntax:**
```python
hasattr(obj, "method")                    # Basic attribute check
hasattr(obj, "method", int)               # Check method with specific arg type
hasattr(obj, "method", int, key=str)      # Check with named arguments
```

**For Union Types:**

```python
# hasattr generates disjunction over all union members
hasattr(u, "method")  # where u: Union[int, str]
# Transforms to:
isinstance(u, int) and hasattr(int, "method") or 
isinstance(u, str) and hasattr(str, "method")
```

**For NamedTuple:**

The check looks up field names in `ctx->cache->generatedTupleNames`:
```python
NT = namedtuple("NT", ["a", "b"])
hasattr(NT, "a")  # → True (compile-time)
hasattr(NT, "c")  # → False (compile-time)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:679-736]()

### staticlen() Transformation

Returns the compile-time length of tuple types or static strings.

```python
static.len((1, 2, 3))     # → 3
static.len("hello")       # → 5
static.len(Union[int,str]) # → 2 (number of union members)
```

**Supported Types:**

| Type | Result |
|------|--------|
| Tuple types | Number of elements |
| Static strings | String length |
| Union types | Number of union members |

**Sources:** [codon/parser/visitors/typecheck/special.cpp:651-674]()

### type() Function

The `type()` function returns a type identifier that can be used in type contexts.

```python
a = 5
T = type(a)              # T is 'int' type
l: List[type(a)] = []    # List[int]
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:809-819]()

## Special Constructor Transformations

### namedtuple() Constructor

Transforms `namedtuple()` calls into tuple class definitions with named fields.

**Syntax:**
```python
namedtuple("Name", ["field1", ("field2", Type)])
```

**Transformation:**

```mermaid
graph LR
    Input["namedtuple('NT', ['a', ('b', int)])"]
    Parse["Extract name and fields"]
    GenClass["@tuple class NT:<br/>  a: T1<br/>  b: int"]
    Realize["Transform and realize"]
    Output["Type identifier: NT"]
    
    Input --> Parse
    Parse --> GenClass
    GenClass --> Realize
    Realize --> Output
```

**Generated Class Structure:**

```python
# namedtuple("NT", ["a", ("b", int)])
# Generates:
@tuple
class NT[T1]:
    a: T1
    b: int
```

**Named Keys Access:**

The generated tuple names are stored in `ctx->cache->generatedTupleNames` and accessed via `__internal__.namedkeys()`.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:375-414](), [codon/parser/visitors/typecheck/special.cpp:320-329]()

### partial() Constructor

Transforms `functools.partial()` calls into partial function applications.

**Syntax:**
```python
partial(func, arg1, kwarg1=val1)
```

**Transformation:**

```python
# partial(foo, 1, a=2)
# Transforms to:
foo(1, a=2, ...)  # Ellipsis marks partial application
```

The ellipsis `...` indicates unfilled arguments, creating a new function type that captures provided arguments.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:416-425]()

### __ptr__() Intrinsic

Creates a pointer to a variable. Validates that the target is a valid lvalue.

**Validation Rules:**

1. Target must be an identifier or tuple field access
2. For tuple fields, all intermediate types must be tuples (records)
3. Final target must be a variable binding

**Valid Examples:**
```python
v = 5
p = __ptr__(v)              # Ptr[int]

@tuple
class A:
    n: int
x = A(1)
p = __ptr__(x.n)           # Ptr[int]
```

**Invalid Examples:**
```python
__ptr__(1)                  # Error: not a variable
__ptr__(foo().x)           # Error: not a variable

class B:                    # Reference type
    a: A                    # Tuple type inside
@tuple
class C:
    b: B
x = C(B(A(1)))
__ptr__(x.b.a.n)           # Error: b is reference type
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:529-559]()

### __array__() Intrinsic

Creates a stack-allocated array using LLVM's `alloca` instruction.

```python
a = __array__[int](10)  # Array[int] with 10 elements
a[0] = 5
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:562-570]()

## Inheritance Helpers

### super() Transformation

Transforms `super()` calls to access parent class methods or cast to parent type.

**For Reference Types:**

```python
class A:
    def foo(self): return 'A'
class B(A):
    def foo(self): return super().foo()  # Call parent method

# Transforms to:
__internal__.class_super(self, A)
```

**For Tuple Types:**

```python
@tuple
class A:
    a: int
@tuple
class B(A):
    b: int
    def get_base(self):
        return super()  # Get base tuple

# Transforms to:
tuple(self.a)  # Reconstruct base tuple from fields
```

**MRO Handling:**

For dynamic inheritance, `super()` uses the Method Resolution Order (MRO) to find the next class:

```mermaid
graph TB
    Super["super() call"]
    CheckMRO["Check cls.mro"]
    Static["Static parent?"]
    Dynamic["Dynamic MRO"]
    
    subgraph "Static Path"
        GetFirst["Get first inherited class"]
        CastTuple["Tuple: reconstruct"]
        CastRef["Reference: class_super()"]
    end
    
    subgraph "Dynamic Path"
        GetNext["Get next in MRO"]
        GenCast["Generate cast"]
    end
    
    Super --> CheckMRO
    CheckMRO --> Static
    CheckMRO --> Dynamic
    
    Static --> GetFirst
    GetFirst --> CastTuple
    GetFirst --> CastRef
    
    Dynamic --> GetNext
    GetNext --> GenCast
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:476-525]()

### superf() Transformation

The `superf()` function calls the previous matching overload of the current function.

**Use Case:**
```python
class Foo:
    def foo(a):
        print('foo-1', a)
    def foo(a: int):
        superf(a)        # Call previous foo
        print('foo-2', a)
    def foo(a: str):
        superf(a)        # Call previous int overload
        print('foo-3', a)
```

**Resolution:**

1. Find current function in overload list
2. Collect all previous overloads (excluding dispatch functions)
3. Find best matching overload for given arguments
4. Generate call to that overload

**Sources:** [codon/parser/visitors/typecheck/special.cpp:437-471]()

## Union Type Operations

### Union.__new__() Generation

Creates new union values by wrapping a value with its type tag.

**Generated AST:**
```python
# Union.__new__(value)
# Generates:
__internal__.new_union(value, UnionType)
```

The runtime function `new_union` allocates a union object and sets the appropriate tag based on the value's type.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:295-303]()

### Union Tag Access

Retrieves the value from a union given a static tag index.

**Generated AST:**
```python
# __internal__.get_union_tag[N](union_value)
# Generates:
__internal__.union_get_data(union_value, UnionTypes[N])
```

This performs a runtime check and extracts the value if the tag matches.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:305-318]()

## Static Analysis Functions

### static.realized()

Returns a fully realized (monomorphized) type identifier for a generic function.

```python
def foo[T](x: T): return x

# Get realized version with specific types
fn = static.realized(foo, (int,))  # Returns identifier for foo[int]
```

**Process:**

1. Extract function type
2. Unify with provided argument tuple types
3. Realize (instantiate) the function
4. Return type identifier

**Sources:** [codon/parser/visitors/typecheck/special.cpp:822-846]()

### static.has_rtti()

Returns whether a type has Runtime Type Information (RTTI) enabled.

```python
static.has_rtti(List[int])  # → True (reference types have RTTI)
static.has_rtti((int, int)) # → False (tuples don't have RTTI)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:860-868]()

### internal.static Function Introspection

These intrinsics enable reflection on function signatures:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `fn_can_call(fn, args, kwargs)` | Check if function callable with types | `bool` |
| `fn_arg_has_type(fn, index)` | Check if argument at index has type | `bool` |
| `fn_arg_get_type(fn, index)` | Get type of argument at index | `type` |
| `fn_args(fn)` | Get tuple of argument names | `Tuple[str,...]` |
| `fn_has_default(fn, name)` | Check if argument has default | `bool` |

**Example Usage:**
```python
def foo(x: int, y: str = "hi"): pass

internal.static.fn_can_call(foo, (int, str), ())     # → True
internal.static.fn_arg_has_type(foo, 0)               # → True
internal.static.fn_arg_get_type(foo, 0)               # → int
internal.static.fn_args(foo)                          # → ("x", "y")
internal.static.fn_has_default(foo, "y")              # → True
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:871-958]()

## Dynamic AST Generation

### Function.__call_internal__

Generates LLVM IR for calling function pointers stored in `Function` objects.

**Generated LLVM Pattern:**
```llvm
%0 = extractvalue {tuple_type} %args, 0
%1 = extractvalue {tuple_type} %args, 1
...
%N = call {return_type} %self({arg_types})
ret {return_type} %N
```

This enables dynamic function dispatch through function objects.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:268-293]()

### Tuple Multiplication

Generates AST for tuple repetition: `tuple * N`.

```python
# (1, 2) * 3
# Generates:
(1, 2, 1, 2, 1, 2)
```

**Implementation:**

For `tuple * N`, generates a new tuple expression with the tuple elements repeated N times.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:331-343]()

### tuple() Function

Converts classes to tuple types or values.

**Type Conversion:**
```python
class Foo:
    a: int
    b: str

tuple(Foo)  # → Type: Tuple[int, str]
```

**Value Conversion:**
```python
f = Foo(1, "hi")
tuple(f)    # → Value: (1, "hi")
```

**Process:**

1. Extract class field types
2. Realize all field types
3. Generate `InstantiateExpr` for tuple type
4. For values, generate field access expressions

**Sources:** [codon/parser/visitors/typecheck/special.cpp:774-806]()

## Error Handling

### compile_error()

Raises a compile-time error with a custom message.

```python
compile_error("This code path is not supported")
```

This function is evaluated during type checking and immediately throws a `ParserException` with the provided message, halting compilation.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:768-772]()

## Summary Table: Transform Functions

| Transform | Input | Output | Evaluation |
|-----------|-------|--------|-----------|
| `transformNamedTuple` | `namedtuple(name, fields)` | Class definition | Compile-time |
| `transformFunctoolsPartial` | `partial(fn, args)` | Partial call expr | Compile-time |
| `transformSuperF` | `superf(args)` | Call to previous overload | Compile-time |
| `transformSuper` | `super()` | Base class cast | Compile-time |
| `transformPtr` | `__ptr__(var)` | Pointer type | Compile-time |
| `transformArray` | `__array__[T](n)` | Array type | Compile-time |
| `transformIsInstance` | `isinstance(obj, T)` | Boolean constant | Compile-time |
| `transformStaticLen` | `static.len(x)` | Integer constant | Compile-time |
| `transformHasAttr` | `hasattr(obj, attr)` | Boolean constant | Compile-time |
| `transformGetAttr` | `getattr(obj, attr)` | Dot expression | Compile-time |
| `transformSetAttr` | `setattr(obj, attr, val)` | Assignment | Compile-time |
| `transformCompileError` | `compile_error(msg)` | Exception | Compile-time |
| `transformTupleFn` | `tuple(x)` | Tuple expr or type | Compile-time |
| `transformTypeFn` | `type(x)` | Type identifier | Compile-time |
| `transformRealizedFn` | `static.realized(fn, args)` | Type identifier | Compile-time |
| `transformHasRttiFn` | `static.has_rtti(T)` | Boolean constant | Compile-time |

**Sources:** [codon/parser/visitors/typecheck/special.cpp:375-958]()

---

# Page: Compiler Middle-end

# Compiler Middle-end

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



The Compiler Middle-end in the Codon compiler transforms the Abstract Syntax Tree (AST) produced by the [Compiler Frontend](#3) into Codon's Intermediate Representation (IR). This IR serves as a bridge between the high-level AST and the lower-level LLVM IR required by the [Compiler Backend](#5). The middle-end is responsible for AST-to-IR translation and applying transformation passes to optimize the IR before code generation.

## Middle-end Architecture

The middle-end consists of two main components: the translation mechanism and the IR transformation passes.

```mermaid
flowchart TD
    subgraph "AST from Frontend"
        ast[AST with Type Information]
    end

    subgraph "Middle-end Components"
        translate[TranslateVisitor]
        cir[Codon IR]
        passes[IR Transformation Passes]
    end

    subgraph "Cache System"
        cache[Compilation Cache]
    end

    subgraph "Output to Backend"
        llvm[LLVM Visitor]
    end

    ast --> translate
    translate --> cir
    cir --> passes
    passes --> cir
    cache <--> translate
    cache <--> passes
    cir --> llvm

    classDef component font-weight:bold;
    class translate,cir,passes component;
```

Sources: [codon/parser/visitors/translate/translate.cpp:22-27](), [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

## Translation Process

The translation from AST to IR is handled by the `TranslateVisitor` class, which implements the visitor pattern to traverse the AST and generate corresponding IR nodes.

```mermaid
flowchart LR
    subgraph "AST" 
        expr["AST Expression Nodes"]
        stmt["AST Statement Nodes"]
    end

    subgraph "TranslateVisitor"
        transform_expr["transform(ExprPtr)"]
        transform_stmt["transform(StmtPtr)"]
        visit_methods["Visit Methods"]
    end

    subgraph "IR"
        values["IR Values
        - VarValue
        - IntConst
        - StringConst
        - etc."]
        
        flows["IR Flows
        - SeriesFlow
        - IfFlow
        - WhileFlow
        - ForFlow
        - etc."]
        
        instrs["IR Instructions
        - CallInstr
        - ReturnInstr
        - AssignInstr
        - etc."]
    end
    
    expr --> transform_expr
    stmt --> transform_stmt
    transform_expr --> visit_methods
    transform_stmt --> visit_methods
    visit_methods --> values
    visit_methods --> flows
    visit_methods --> instrs
```

Sources: [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

### AST to IR Translation

The `TranslateVisitor` provides two main entry points for translation:

1. `transform(const ExprPtr &expr)` - Transforms expressions into IR values
2. `transform(const StmtPtr &stmt)` - Transforms statements into IR flows or instructions

These methods dispatch to specific visitor methods based on the AST node type, such as:

- `visit(NoneExpr*)`, `visit(BoolExpr*)`, `visit(IntExpr*)` - For literal expressions
- `visit(CallExpr*)` - For function calls
- `visit(IfStmt*)`, `visit(WhileStmt*)`, `visit(ForStmt*)` - For control flow statements
- `visit(ReturnStmt*)`, `visit(YieldStmt*)` - For function return statements

Each visitor method creates the appropriate IR nodes to represent the semantics of the AST node.

Sources: [codon/parser/visitors/translate/translate.cpp:148-265](), [codon/parser/visitors/translate/translate.cpp:338-539]()

### Function Translation

Functions are translated using specialized methods:

- `transformFunctionRealizations(const std::string &name, bool isLLVM)` - Processes all realizations of a function
- `transformFunction(types::FuncType *type, FunctionStmt *ast, ir::Func *func)` - Translates a regular function
- `transformLLVMFunction(types::FuncType *type, FunctionStmt *ast, ir::Func *func)` - Translates an LLVM function

LLVM functions contain embedded LLVM IR code as strings, which are extracted and processed separately.

Sources: [codon/parser/visitors/translate/translate.cpp:552-674]()

## Codon IR Structure

The Codon IR is an intermediate representation designed to:

1. Represent the program semantics in a structured form
2. Facilitate optimization through transformation passes
3. Be easily translatable to LLVM IR

The IR consists of several key abstractions:

| IR Component | Description | Examples |
|--------------|-------------|----------|
| Values | Represent data used in computations | `VarValue`, `IntConst`, `StringConst` |
| Instructions | Represent operations that produce values | `CallInstr`, `AssignInstr`, `ReturnInstr` |
| Flows | Represent control flow structures | `SeriesFlow`, `IfFlow`, `WhileFlow`, `ForFlow` |
| Functions | Represent callable units of code | `BodiedFunc`, `LLVMFunc` |
| Types | Represent types in the program | Various type classes in the IR type system |

Sources: [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

## Cache System and IR Generation

The Codon compiler uses a cache system to store and manage shared data across compilation stages.

```mermaid
flowchart LR
    subgraph "Cache Components"
        classes["Classes
        - AST
        - Methods
        - Fields
        - Realizations"]
        
        functions["Functions
        - AST
        - Types
        - Realizations"]
        
        types["Types
        - Class Types
        - Function Types"]
        
        realizations["Pending Realizations
        - Function realizations
        - Class realizations"]
    end

    subgraph "TranslateVisitor"
        transform["transform()"]
        getType["getType()"]
        realize["transformFunctionRealizations()"]
    end

    classes <--> transform
    functions <--> transform
    types <--> getType
    realizations <--> realize
```

Sources: [codon/parser/cache.h:51-232](), [codon/parser/cache.cpp:93-234]()

### Key Cache Components

The cache stores several crucial data structures for IR generation:

1. **Classes**: Stores class definitions and their realizations.
2. **Functions**: Stores function definitions and their realizations.
3. **Types**: Provides access to type information.
4. **Pending Realizations**: Tracks which function realizations need to be translated.

During IR generation, the `TranslateVisitor` interacts with the cache to:

- Look up type information using `getType()`
- Process function realizations using `transformFunctionRealizations()`
- Access class and function definitions for translation

Sources: [codon/parser/cache.h:51-232](), [codon/parser/visitors/translate/translate.cpp:543-549]()

### Template Realization

One key aspect of the middle-end is handling generic templates and their realizations:

1. The AST may contain generic functions and classes with type parameters.
2. During typechecking, concrete types are determined for these parameters.
3. During IR generation, the middle-end realizes these templates by generating specialized IR for each concrete type combination.
4. The cache tracks these realizations and ensures each is translated only once.

Sources: [codon/parser/cache.cpp:93-151](), [codon/parser/visitors/translate/translate.cpp:552-567]()

## Python Integration

For Python interoperability, the middle-end includes special handling to generate Python extension bindings:

1. The `populatePythonModule()` method in the cache creates Python bindings for exported Codon types and functions.
2. Special wrapper functions are generated to convert between Codon and Python types.
3. Python method mappings are created for exposed Codon methods.

Sources: [codon/parser/cache.cpp:236-557]()

## IR Transformation Flow

```mermaid
sequenceDiagram
    participant Frontend as "Compiler Frontend"
    participant TranslateVisitor as "TranslateVisitor"
    participant IR as "Codon IR"
    participant Passes as "IR Transformation Passes"
    participant Backend as "Compiler Backend"
    
    Frontend->>TranslateVisitor: AST with Type Information
    TranslateVisitor->>IR: translate expressions
    TranslateVisitor->>IR: translate statements
    TranslateVisitor->>IR: translate functions
    
    IR->>Passes: Apply transformation passes
    Passes->>IR: Return optimized IR
    
    IR->>Backend: Pass optimized IR for LLVM generation
```

Sources: [codon/parser/visitors/translate/translate.cpp:25-66](), [codon/parser/cache.cpp:180-193]()

## Conclusion

The Compiler Middle-end forms a critical bridge in the Codon compilation pipeline. It transforms the typed AST from the frontend into a structured IR that can be effectively optimized and translated to LLVM IR by the backend. Its key responsibilities include:

1. Translating AST nodes to IR constructs
2. Managing template instantiations and realizations
3. Providing a foundation for optimization passes
4. Supporting Python interoperability features

For information about how the IR is further processed and lowered to machine code, see the [Compiler Backend](#5) page. For details about specific IR optimization passes, see [IR Passes](#4.2).

---

# Page: AST to IR Translation

# AST to IR Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



## Purpose and Scope

This documentation covers the process of translating the Abstract Syntax Tree (AST) to Codon's Intermediate Representation (IR) in the Codon compiler. This is a critical middle-end phase that bridges the gap between the compiler frontend (parsing and type checking) and the backend (LLVM IR generation). In the overall compilation pipeline, this step follows type checking (described in [Type Checking](#3.4)) and precedes the IR optimization passes (described in [IR Passes](#4.2)).

## Translation Architecture

The AST to IR translation is primarily handled by the `TranslateVisitor` class, which implements the visitor pattern to traverse the AST and generate equivalent IR constructs. It works closely with the `TranslateContext` to maintain state during translation and the compilation `Cache` to access shared data.

```mermaid
classDiagram
    class TranslateVisitor {
        +TranslateContext ctx
        +ir::Value* result
        +apply(Cache*, StmtPtr)
        +transform(ExprPtr)
        +transform(StmtPtr)
        +transformFunctionRealizations(string, bool)
        +transformFunction(FuncType*, FunctionStmt*, Func*)
        +transformLLVMFunction(FuncType*, FunctionStmt*, Func*)
    }
    
    class TranslateContext {
        +Cache* cache
        +Module* module
        +vector<BodiedFunc*> bases
        +vector<SeriesFlow*> series
        +vector<vector<pair<ExprAttr, Value*>>> seqItems
        +add(TranslateItem, string, value)
        +find(string)
        +getModule()
        +getSeries()
        +getBase()
    }
    
    class Cache {
        +Module* module
        +unordered_map<string, Function> functions
        +unordered_map<string, Class> classes
        +set<pair<string, string>> pendingRealizations
        +shared_ptr<TranslateContext> codegenCtx
    }
    
    TranslateVisitor --> TranslateContext : uses
    TranslateContext --> Cache : references
```

Sources: [codon/parser/visitors/translate/translate.cpp:22-146](), [codon/parser/cache.h:51-321]()

## The Translation Process

The entry point for AST to IR translation is the `TranslateVisitor::apply` method, which takes a `Cache` object and AST statements, then returns an IR function. The method:

1. Sets up the entry function (main function or JIT function)
2. Creates a series flow for the function body
3. Initializes the translation context
4. Processes global variables
5. Visits AST nodes to translate them to IR
6. Processes pending function realizations

```mermaid
flowchart TD
    A["AST (StmtPtr)"] --> B["TranslateVisitor::apply"]
    B --> C{"Cache::isJit?"}
    C -- Yes --> D["Create JIT function\nwith unique name"]
    C -- No --> E["Get main function\nfrom module"]
    D --> F["Create body SeriesFlow"]
    E --> F
    F --> G["Setup codegenCtx\nwith bases and series"]
    G --> H["Process globals\nand add to context"]
    H --> I["Create TranslateVisitor\nand transform AST"]
    I --> J["Transform function\nrealizations"]
    J --> K["Populate Python module\nif needed"]
    K --> L["Return IR function"]
    
    subgraph "transform(StmtPtr)"
        M["Create visitor\nwith context"] --> N["Set source info"]
        N --> O["Visit stmt node"]
        O --> P["Add result to\ncurrent series flow"]
    end
    
    subgraph "transform(ExprPtr)"
        Q["Create visitor\nwith context"] --> R["Set source info"]
        R --> S["Process attributes"]
        S --> T["Visit expr node"]
        T --> U["Process attributes\nafter visit"]
        U --> V["Return IR value"]
    end
    
    I --> M
    I --> Q
```

Sources: [codon/parser/visitors/translate/translate.cpp:25-66](), [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:329-336]()

## AST Node to IR Construct Mapping

The translation process maps each type of AST node to a corresponding IR construct. The following table and diagram illustrate key mappings:

| AST Node Type  | IR Construct        | TranslateVisitor Method     |
|----------------|---------------------|----------------------------|
| `NoneExpr`     | `CallInstr`         | `visit(NoneExpr*)`        |
| `BoolExpr`     | `BoolConst`         | `visit(BoolExpr*)`        |
| `IntExpr`      | `IntConst`          | `visit(IntExpr*)`         |
| `FloatExpr`    | `FloatConst`        | `visit(FloatExpr*)`       |
| `StringExpr`   | `StringConst`       | `visit(StringExpr*)`      |
| `IdExpr`       | `VarValue`          | `visit(IdExpr*)`          |
| `CallExpr`     | `CallInstr`         | `visit(CallExpr*)`        |
| `DotExpr`      | `ExtractInstr`      | `visit(DotExpr*)`         |
| `IfExpr`       | `TernaryInstr`      | `visit(IfExpr*)`          |
| `BreakStmt`    | `BreakInstr`        | `visit(BreakStmt*)`       |
| `ContinueStmt` | `ContinueInstr`     | `visit(ContinueStmt*)`    |
| `WhileStmt`    | `WhileFlow`         | `visit(WhileStmt*)`       |
| `ForStmt`      | `ForFlow`           | `visit(ForStmt*)`         |
| `IfStmt`       | `IfFlow`            | `visit(IfStmt*)`          |
| `TryStmt`      | `TryCatchFlow`      | `visit(TryStmt*)`         |
| `ReturnStmt`   | `ReturnInstr`       | `visit(ReturnStmt*)`      |
| `ThrowStmt`    | `ThrowInstr`        | `visit(ThrowStmt*)`       |

```mermaid
graph TD
    subgraph "AST Expression Nodes"
        NoneExpr["NoneExpr"] 
        BoolExpr["BoolExpr"] 
        IntExpr["IntExpr"] 
        FloatExpr["FloatExpr"] 
        StringExpr["StringExpr"] 
        IdExpr["IdExpr"] 
        CallExpr["CallExpr"] 
        DotExpr["DotExpr"] 
        IfExpr["IfExpr"]
        YieldExpr["YieldExpr"]
        PipeExpr["PipeExpr"]
    end
    
    subgraph "AST Statement Nodes"
        BreakStmt["BreakStmt"]
        ContinueStmt["ContinueStmt"]
        ReturnStmt["ReturnStmt"]
        YieldStmt["YieldStmt"]
        WhileStmt["WhileStmt"]
        ForStmt["ForStmt"]
        IfStmt["IfStmt"]
        TryStmt["TryStmt"]
        ThrowStmt["ThrowStmt"]
        FunctionStmt["FunctionStmt"]
    end
    
    subgraph "IR Constructs"
        CallInstr["CallInstr"] 
        BoolConst["BoolConst"] 
        IntConst["IntConst"] 
        FloatConst["FloatConst"] 
        StringConst["StringConst"] 
        VarValue["VarValue"] 
        ExtractInstr["ExtractInstr"] 
        TernaryInstr["TernaryInstr"]
        YieldInInstr["YieldInInstr"]
        PipelineFlow["PipelineFlow"]
        
        BreakInstr["BreakInstr"]
        ContinueInstr["ContinueInstr"]
        ReturnInstr["ReturnInstr"]
        YieldInstr["YieldInstr"]
        WhileFlow["WhileFlow"]
        ForFlow["ForFlow"]
        IfFlow["IfFlow"]
        TryCatchFlow["TryCatchFlow"]
        ThrowInstr["ThrowInstr"]
        BodiedFunc["BodiedFunc"]
    end
    
    NoneExpr --> CallInstr
    BoolExpr --> BoolConst
    IntExpr --> IntConst
    FloatExpr --> FloatConst
    StringExpr --> StringConst
    IdExpr --> VarValue
    CallExpr --> CallInstr
    DotExpr --> ExtractInstr
    IfExpr --> TernaryInstr
    YieldExpr --> YieldInInstr
    PipeExpr --> PipelineFlow
    
    BreakStmt --> BreakInstr
    ContinueStmt --> ContinueInstr
    ReturnStmt --> ReturnInstr
    YieldStmt --> YieldInstr
    WhileStmt --> WhileFlow
    ForStmt --> ForFlow
    IfStmt --> IfFlow
    TryStmt --> TryCatchFlow
    ThrowStmt --> ThrowInstr
    FunctionStmt --> BodiedFunc
```

Sources: [codon/parser/visitors/translate/translate.cpp:148-192](), [codon/parser/visitors/translate/translate.cpp:197-326](), [codon/parser/visitors/translate/translate.cpp:338-539]()

## Expression Translation

Expression translation is handled by the `transform(ExprPtr)` method, which:

1. Creates a new visitor instance with the current context
2. Sets source information
3. Processes attributes for special expression types (like lists, sets, dictionaries)
4. Visits the expression node to generate IR
5. Processes attributes again after the visit (for collecting sequence items)
6. Returns the resulting IR value

Some noteworthy expression translations:

- **`NoneExpr`**: Translated to a call to `Optional.__new__:0`
- **`IdExpr`**: Looks up the identifier in the context and returns a `VarValue` or function value
- **`CallExpr`**: Handles special cases like `__ptr__`, `__array__.__new__:0`, and yield-related functions
- **`PipeExpr`**: Creates either nested function calls (for simple pipelines) or a `PipelineFlow` (for generator pipelines)

Sources: [codon/parser/visitors/translate/translate.cpp:70-146](), [codon/parser/visitors/translate/translate.cpp:197-265](), [codon/parser/visitors/translate/translate.cpp:262-326]()

## Statement Translation

Statement translation is handled by the `transform(StmtPtr)` method, which:

1. Creates a new visitor instance with the current context
2. Sets source information
3. Visits the statement node to generate IR
4. Adds the resulting IR instruction to the current series flow

Notable statement translations:

- **`WhileStmt`**: Creates a `WhileFlow` with a condition and body series flow
- **`ForStmt`**: Creates a `ForFlow` with an iterator, variable, and body series flow (with special handling for OpenMP parallelism)
- **`IfStmt`**: Creates an `IfFlow` with condition, true series, and false series
- **`TryStmt`**: Creates a `TryCatchFlow` with body, catch blocks, and finally block
- **`YieldStmt`**: Creates a `YieldInstr` and marks the function as a generator

Sources: [codon/parser/visitors/translate/translate.cpp:329-336](), [codon/parser/visitors/translate/translate.cpp:424-439](), [codon/parser/visitors/translate/translate.cpp:454-473](), [codon/parser/visitors/translate/translate.cpp:475-490](), [codon/parser/visitors/translate/translate.cpp:492-525](), [codon/parser/visitors/translate/translate.cpp:420-423]()

## Function Translation

Function translation is a key aspect of the AST to IR process, handled by these methods:

1. **`transformFunctionRealizations`**: Processes pending function realizations
2. **`transformFunction`**: Translates standard function AST to IR
3. **`transformLLVMFunction`**: Handles LLVM-specific function translation

```mermaid
flowchart TD
    A["transformFunctionRealizations"] --> B["Process pending realizations"]
    B --> C{"Is LLVM function?"}
    C -- Yes --> D["Call transformLLVMFunction"]
    C -- No --> E["Call transformFunction"]
    
    subgraph "transformFunction"
        F["Extract argument names"] --> G["Set attributes"]
        G --> H["Setup argument variables"]
        H --> I["Create body SeriesFlow"]
        I --> J["Transform function suite"]
        J --> K["Set function body"]
    end
    
    subgraph "transformLLVMFunction"
        L["Extract argument names"] --> M["Set attributes"]
        M --> N["Parse LLVM body string"]
        N --> O["Extract declarations and constants"]
        O --> P["Process LLVM literals"]
        P --> Q["Set LLVM body and declarations"]
    end
    
    D --> L
    E --> F
```

Sources: [codon/parser/visitors/translate/translate.cpp:551-566](), [codon/parser/visitors/translate/translate.cpp:569-609](), [codon/parser/visitors/translate/translate.cpp:611-674]()

### Standard Function Translation

For standard functions, the `transformFunction` method:

1. Extracts argument names and indices
2. Sets function attributes (from AST attributes)
3. Sets up argument variables and adds them to the context
4. Creates a series flow for the function body
5. Transforms the function suite (body)
6. Sets the transformed body on the function

Sources: [codon/parser/visitors/translate/translate.cpp:569-609]()

### LLVM Function Translation

For LLVM functions, the `transformLLVMFunction` method:

1. Extracts argument names and indices
2. Sets function attributes
3. Extracts LLVM IR code from the string literal in the function body
4. Separates declarations and constants from the function body
5. Processes LLVM literals from subsequent statements
6. Sets the LLVM body, declarations, and literals on the function

Sources: [codon/parser/visitors/translate/translate.cpp:611-674]()

## Special Translation Cases

### Pipeline Expressions

Pipeline expressions (`|>`) are handled by the `visit(PipeExpr*)` method, which:

1. Checks if any stage in the pipeline is a generator
2. For simple pipelines (without generators), transforms the pipeline into nested function calls
3. For generator pipelines, creates a `PipelineFlow` with stages for each pipeline component
4. Handles parallel pipelines (`||>`) by setting the parallel flag on the corresponding stage

Sources: [codon/parser/visitors/translate/translate.cpp:266-316]()

### Generator Functions

Generator functions are marked during translation when a `yield` statement or expression is encountered:

1. `YieldStmt` is translated to `YieldInstr` and marks the function as a generator
2. `YieldExpr` is translated to `YieldInInstr`
3. Special handling for `__internal__.yield_final:0` to properly terminate generators

Sources: [codon/parser/visitors/translate/translate.cpp:262-264](), [codon/parser/visitors/translate/translate.cpp:420-423](), [codon/parser/visitors/translate/translate.cpp:353-361]()

### Attribute Handling

AST nodes can have attributes that influence their translation:

- **Collection literals**: Attributes are used to gather elements for lists, sets, and dictionaries
- **Partial function applications**: Attributes specify which arguments are provided and which are placeholders
- **Sequence items**: Special handling for sequence items and starred sequence items

Sources: [codon/parser/visitors/translate/translate.cpp:74-143]()

## Integration with Cache and Pending Realizations

The translation process interacts closely with the `Cache` to:

1. Access the IR module for adding new IR constructs
2. Retrieve type information for AST nodes
3. Process pending function realizations
4. Handle global variables

The `TranslateVisitor::apply` method adds pending function realizations to be processed later, ensuring that all required functions are translated to IR before they are needed.

A key aspect is handling "pendingRealizations" in the Cache, which tracks function instantiations that need to be translated to IR. The `transformFunctionRealizations` method processes these pending realizations, ensuring that all required functions are available in IR form.

Sources: [codon/parser/visitors/translate/translate.cpp:25-66](), [codon/parser/visitors/translate/translate.cpp:551-566](), [codon/parser/cache.cpp:107-151]()

## Type Handling

Types are handled through the `getType` method, which converts AST types to IR types:

1. It looks up the class type in the context
2. Retrieves the IR type from the realized class

This ensures that type information is properly transferred from the AST to the IR, maintaining consistency across the compilation phases.

Sources: [codon/parser/visitors/translate/translate.cpp:543-549]()

## Conclusion

The AST to IR translation is a crucial step in the Codon compiler pipeline that bridges the gap between the frontend and backend. It transforms the language-specific AST into a more optimization-friendly IR that can later be lowered to LLVM IR. The process is implemented through a visitor pattern, with dedicated methods for translating different AST node types to their IR counterparts.

---

# Page: Type Realization

# Type Realization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



## Purpose and Scope

Type realization is the process of converting generic (parametric) types and functions into concrete, fully instantiated versions with specific type parameters. This phase occurs during type checking and bridges the gap between the generic type system and the concrete intermediate representation (IR). Type realization determines which type and function instantiations are actually needed by the program, generates their concrete implementations, and creates corresponding IR nodes.

For information about the type inference and unification that precedes realization, see [4.3.2](#4.3.2). For information about the IR translation that follows realization, see [5.1](#5.1).

---

## Core Concepts

### Generic vs Realized Types

Codon supports generic types and functions that are parametric over type variables. These generics exist as templates that must be instantiated with concrete type arguments before code generation:

- **Generic Types**: Uninstantiated type templates (e.g., `List[T]`, `Optional[T]`, `Tuple[T1, T2, ...]`)
- **Realized Types**: Concrete instantiations with all type parameters resolved (e.g., `List[int]`, `Optional[str]`, `Tuple[int, str]`)

A type can be realized when `canRealize()` returns true, meaning all its type parameters are known and concrete.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:172-175]()

### Realization Process

The realization process follows these steps:

1. **Type Instantiation**: Unify generic type parameters with concrete types
2. **Realizability Check**: Verify all type parameters are concrete
3. **Realization Table Lookup**: Check if this instantiation was already realized
4. **IR Generation**: Create IR type/function nodes
5. **Caching**: Store the realization for future use

The process is triggered when the compiler encounters code that requires a concrete type (e.g., variable declarations, function calls, return statements).

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:172-232](), [codon/parser/visitors/typecheck/typecheck.cpp:240-244]()

---

## Type Realization Flow

```mermaid
graph TB
    subgraph "Triggering Realization"
        Expr["Expression Transformation<br/>(transform())"]
        Check["Realizability Check<br/>(canRealize())"]
        Expr --> Check
    end
    
    subgraph "realize() Dispatch"
        Check --> Realize["realize(Type*)"]
        Realize --> CheckFunc{"Is FuncType?"}
        Realize --> CheckClass{"Is ClassType?"}
        
        CheckFunc -->|Yes| RealizeFunc["realizeFunc()"]
        CheckClass -->|Yes| RealizeType["realizeType()"]
    end
    
    subgraph "Class Realization"
        RealizeType --> CheckCached1{"Already<br/>Realized?"}
        CheckCached1 -->|Yes| ReturnCached1["Return Cached Type"]
        CheckCached1 -->|No| RealizeGenerics["Realize Generic<br/>Parameters"]
        RealizeGenerics --> RealizeFields["Realize Class Fields"]
        RealizeFields --> MakeIRType["makeIRType()"]
        MakeIRType --> StoreClass["Store in<br/>realizations table"]
    end
    
    subgraph "Function Realization"
        RealizeFunc --> CheckCached2{"Already<br/>Realized?"}
        CheckCached2 -->|Yes| ReturnCached2["Return Cached Type"]
        CheckCached2 -->|No| CloneAST["Clone Generic AST"]
        CloneAST --> AddArgs["Add Arguments<br/>to Context"]
        AddArgs --> InferBody["inferTypes()<br/>on Function Body"]
        InferBody --> RealizeRet["Realize Return Type"]
        RealizeRet --> MakeIRFunc["makeIRFunction()"]
        MakeIRFunc --> StoreFunc["Store in<br/>realizations table"]
        StoreFunc --> MarkPending["Mark in<br/>pendingRealizations"]
    end
    
    subgraph "Result"
        ReturnCached1 --> Result["Realized Type*"]
        ReturnCached2 --> Result
        StoreClass --> Result
        MarkPending --> Result
    end
```

**Diagram: Type Realization Dispatch and Flow**

The `realize()` function serves as the entry point, dispatching to specialized realization functions based on the type kind. Class realization creates IR types immediately, while function realization defers IR translation to a later phase.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:172-232](), [codon/parser/visitors/typecheck/infer.cpp:236-335](), [codon/parser/visitors/typecheck/infer.cpp:337-540]()

---

## Class Realization

### Realization Process

Class realization converts generic class types into concrete types with all fields and generics resolved:

```mermaid
graph TB
    Start["realizeType(ClassType*)"]
    Start --> CheckGeneric{"Type has<br/>generics?"}
    
    CheckGeneric -->|Yes| InstantiateGen["Instantiate Generics<br/>(e.g., List[T] → List[int])"]
    CheckGeneric -->|No| CheckRealized
    
    InstantiateGen --> GenName["Generate Realized Name<br/>(realizedName())"]
    GenName --> CheckRealized{"Check<br/>realizations table"}
    
    CheckRealized -->|Found| ReturnCached["Return Cached<br/>ClassRealization"]
    CheckRealized -->|Not Found| CheckFields{"All Fields<br/>Known?"}
    
    CheckFields -->|No| ReturnNull["Return nullptr<br/>(defer realization)"]
    CheckFields -->|Yes| RealizeGenParams["Realize Generic<br/>Parameters"]
    
    RealizeGenParams --> RealizeFields["Realize Field Types<br/>(getClassFieldTypes())"]
    RealizeFields --> CheckFieldsOk{"All Fields<br/>Realizable?"}
    
    CheckFieldsOk -->|No| Error["Error:<br/>TYPE_CANNOT_REALIZE_ATTR"]
    CheckFieldsOk -->|Yes| CreateIR["makeIRType()"]
    
    CreateIR --> RecordOrRef{"Record or<br/>Reference?"}
    RecordOrRef -->|Record| CreateRecord["Create RecordType<br/>(stack-allocated)"]
    RecordOrRef -->|Reference| CreateRef["Create RefType<br/>(heap-allocated)"]
    
    CreateRecord --> PopulateFields["Populate IR Type<br/>with Fields"]
    CreateRef --> PopulateFields
    
    PopulateFields --> StoreReal["Store in<br/>classes[name].realizations[rn]"]
    StoreReal --> CreateItem["Create TypecheckItem<br/>(addAlwaysVisible)"]
    CreateItem --> ReturnType["Return Realized<br/>ClassType*"]
```

**Diagram: Class Realization Process**

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:236-335]()

### Realization Table

The `Cache::Class::ClassRealization` structure stores information about each realized class:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `shared_ptr<ClassType>` | The realized class type (generalized) |
| `fields` | `vector<pair<string, TypePtr>>` | Realized field names and types |
| `ir` | `ir::types::Type*` | Pointer to the IR type node |
| `vtable` | `map<pair<string, string>, shared_ptr<FuncType>>` | Virtual method table for polymorphic classes |
| `id` | `size_t` | Unique realization ID for RTTI |

The realization is stored in `Cache::classes[canonicalName].realizations[realizedName]`.

**Sources:** [codon/parser/cache.h:160-178](), [codon/parser/visitors/typecheck/infer.cpp:294-302]()

### Special Cases

**NTuple Expansion**: `__NTuple__[N, T]` types are expanded inline to regular tuples:

```
__NTuple__[3, int] → Tuple[int, int, int]
```

**Built-in Types**: Primitive types (`int`, `float`, `str`, `bool`, etc.) are mapped directly to IR primitive types without field realization.

**Recursive Types**: Types like `class Node: left: Optional[Node]` are handled by creating the IR type stub first, then populating fields after to break the cycle.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:246-260](), [codon/parser/visitors/typecheck/infer.cpp:585-673]()

---

## Function Realization

### Realization Process

Function realization instantiates generic functions with concrete type arguments and generates executable IR:

```mermaid
graph TB
    Start["realizeFunc(FuncType*, force=false)"]
    Start --> CheckCache{"Already in<br/>realizations?"}
    
    CheckCache -->|Yes & !force| ReturnCached["Return Cached<br/>FunctionRealization"]
    CheckCache -->|No or force| CheckDepth{"Depth ><br/>MAX_REALIZATION_DEPTH?"}
    
    CheckDepth -->|Yes| Error["Error:<br/>MAX_REALIZATION"]
    CheckDepth -->|No| SetupContext["Setup TypeContext<br/>(addBlock, bases.push_back)"]
    
    SetupContext --> RealizeArgs["Realize Argument Types<br/>(extractFuncArgType)"]
    RealizeArgs --> CloneAST["Clone Generic AST<br/>(clean_clone())"]
    
    CloneAST --> SpecialAST{"Has Special<br/>AST?"}
    SpecialAST -->|Yes| GenSpecial["generateSpecialAst()"]
    SpecialAST -->|No| UseOriginal["Use Cloned AST"]
    
    GenSpecial --> AddGenerics
    UseOriginal --> AddGenerics
    
    AddGenerics["addClassGenerics()<br/>(add parent class generics)"]
    AddGenerics --> ProcessCaptures["Process Captures<br/>(Bindings attribute)"]
    
    ProcessCaptures --> AddArgsCtx["Add Arguments to Context<br/>(ctx->add)"]
    AddArgsCtx --> CreateRealization["Create FunctionRealization<br/>(pre-populate table)"]
    
    CreateRealization --> HasAST{"Has<br/>AST Body?"}
    HasAST -->|No| Internal["Internal/C/LLVM Function<br/>(no body needed)"]
    HasAST -->|Yes| InferTypes["inferTypes(suite)"]
    
    InferTypes --> InferSuccess{"Inference<br/>Succeeded?"}
    InferSuccess -->|No| CleanupFail["Cleanup & Return nullptr<br/>(defer realization)"]
    InferSuccess -->|Yes| RealizeRet["realize(returnType)"]
    
    Internal --> RealizeRet
    RealizeRet --> CheckUnbounds{"Has Remaining<br/>Unbounds?"}
    
    CheckUnbounds -->|Yes| CleanupFail
    CheckUnbounds -->|No| CreateIRFunc["makeIRFunction()"]
    
    CreateIRFunc --> GeneralizeType["Generalize Type<br/>(generalize(0))"]
    GeneralizeType --> UpdateKey["Update Realization Key<br/>(may differ after inference)"]
    
    UpdateKey --> MarkPending["Add to<br/>pendingRealizations"]
    MarkPending --> AddVisible["addAlwaysVisible()<br/>(TypecheckItem)"]
    AddVisible --> CleanupSuccess["Cleanup Context<br/>(popBlock, bases.pop_back)"]
    CleanupSuccess --> ReturnReal["Return Realized<br/>FuncType*"]
```

**Diagram: Function Realization Process**

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:337-540]()

### Function Realization Table

The `Cache::Function::FunctionRealization` structure stores realized function data:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `shared_ptr<FuncType>` | The realized function type (generalized) |
| `ast` | `FunctionStmt*` | Realized function AST for later IR translation |
| `ir` | `ir::Func*` | Pointer to the IR function node |
| `captures` | `vector<string>` | Resolved capture canonical names |

The realization is stored in `Cache::functions[canonicalName].realizations[realizedName]`.

**Sources:** [codon/parser/cache.h:218-230](), [codon/parser/visitors/typecheck/infer.cpp:441-448]()

### Pending Realizations

Realized functions are not immediately translated to IR. Instead, they're marked in `Cache::pendingRealizations` (a set of `{functionName, realizedName}` pairs) and translated later by `TranslateVisitor`:

1. **Realization Phase**: `realizeFunc()` creates IR function stub and marks as pending
2. **Translation Phase**: `TranslateVisitor::translateStmts()` processes pending realizations
3. **Cleanup**: Realized function is removed from `pendingRealizations`

This deferred approach allows multiple realizations to be batched and handles circular dependencies between functions.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:707-708](), [codon/parser/visitors/translate/translate.cpp:55-60](), [codon/parser/visitors/translate/translate.cpp:686-692]()

### Special Function Realizations

**Generic Argument Handling**: Function arguments are added to the context with appropriate types:
- Type arguments (`T: type`) → added as types
- Static arguments (`N: Literal[int]`) → added with static type
- Regular arguments → added as link types

**Captures**: Captured variables from outer scopes are resolved and their canonical names stored in the realization.

**@force_realize**: Functions marked with this attribute are realized immediately during the first type checking iteration, even if never called.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:406-434](), [codon/parser/visitors/typecheck/infer.cpp:86-98]()

---

## IR Generation

### IR Type Creation

The `makeIRType()` function creates IR type nodes for realized class types:

```mermaid
graph TB
    Start["makeIRType(ClassType*)"]
    Start --> GetRealName["Get Realized Name<br/>(realizedName())"]
    GetRealName --> CheckIRCache{"IR Already<br/>Cached?"}
    
    CheckIRCache -->|Yes| ReturnCached["Return Cached<br/>ir::types::Type*"]
    CheckIRCache -->|No| CheckBuiltin{"Is Built-in<br/>Type?"}
    
    CheckBuiltin -->|Yes| CreateBuiltin["Create Built-in IR Type"]
    CheckBuiltin -->|No| CheckRecord{"Is Record<br/>Type?"}
    
    subgraph "Built-in Types"
        CreateBuiltin --> BuiltinInt["int → IntType"]
        CreateBuiltin --> BuiltinFloat["float → FloatType"]
        CreateBuiltin --> BuiltinStr["str → StringType"]
        CreateBuiltin --> BuiltinPtr["Ptr[T] → PointerType"]
        CreateBuiltin --> BuiltinGen["Generator[T] → GeneratorType"]
        CreateBuiltin --> BuiltinOpt["Optional[T] → OptionalType"]
        CreateBuiltin --> BuiltinUnion["Union[...] → UnionType"]
    end
    
    CheckRecord -->|Yes| CreateRecord["Create RecordType<br/>(stack-allocated)"]
    CheckRecord -->|No| CreateRef["Create RefType<br/>(heap-allocated)"]
    
    CreateRecord --> RealizeFields1["Realize All Field Types"]
    CreateRef --> RealizeFields2["Fields Already Realized"]
    
    RealizeFields1 --> PopulateRecord["record->realize(typeArgs, names)"]
    RealizeFields2 --> SetPolymorphic{"Has RTTI?"}
    
    SetPolymorphic -->|Yes| MarkPoly["setPolymorphic()"]
    SetPolymorphic -->|No| SetAstType
    MarkPoly --> SetAstType
    
    PopulateRecord --> SetAstType["setAstType()<br/>(link to AST type)"]
    SetAstType --> StoreIR["Store in<br/>realizations[rn]->ir"]
    
    BuiltinInt --> StoreIR
    BuiltinFloat --> StoreIR
    BuiltinStr --> StoreIR
    BuiltinPtr --> StoreIR
    BuiltinGen --> StoreIR
    BuiltinOpt --> StoreIR
    BuiltinUnion --> StoreIR
    
    StoreIR --> ReturnIR["Return ir::types::Type*"]
```

**Diagram: IR Type Generation Process**

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:543-674]()

### IR Function Creation

The `makeIRFunction()` function creates IR function nodes:

```mermaid
graph TB
    Start["makeIRFunction(FunctionRealization)"]
    Start --> CheckAttr{"Function<br/>Attribute?"}
    
    CheckAttr -->|@internal| CreateInternal["Create InternalFunc<br/>(compiler intrinsic)"]
    CheckAttr -->|@llvm| CreateLLVM["Create LLVMFunc<br/>(inline LLVM IR)"]
    CheckAttr -->|@c| CreateExternal["Create ExternalFunc<br/>(C function)"]
    CheckAttr -->|None| CreateBodied["Create BodiedFunc<br/>(normal function)"]
    
    CreateInternal --> SetName
    CreateLLVM --> SetName
    CreateExternal --> SetName
    CreateBodied --> SetName
    
    SetName["setUnmangledName()<br/>(from reverseIdentifierLookup)"]
    SetName --> CheckParent{"Has Parent<br/>Class?"}
    
    CheckParent -->|Yes| RealizeParent["Realize Parent Class<br/>setParentType()"]
    CheckParent -->|No| SetGlobal
    RealizeParent --> SetGlobal
    
    SetGlobal["setGlobal()<br/>(mark as global symbol)"]
    SetGlobal --> MarkPending["Add to<br/>pendingRealizations"]
    
    MarkPending --> CollectArgs["Collect Argument Names<br/>and Types"]
    CollectArgs --> CheckVarArg{"Has<br/>CVarArg?"}
    
    CheckVarArg -->|Yes| RemoveLast["Remove Last Arg<br/>(varargs sentinel)"]
    CheckVarArg -->|No| CreateFuncType
    RemoveLast --> CreateFuncType
    
    CreateFuncType["Create FuncType<br/>(unsafeGetFuncType)"]
    CreateFuncType --> LinkAstType["setAstType()<br/>(link to AST type)"]
    LinkAstType --> Realize["func->realize(irType, names)"]
    Realize --> Return["Return ir::Func*"]
```

**Diagram: IR Function Generation Process**

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:677-735]()

### IR Node Types

The IR system distinguishes between different function and type kinds:

**Function Kinds:**
- `ir::BodiedFunc` - Normal functions with Codon implementations
- `ir::InternalFunc` - Compiler intrinsics (e.g., `__new__`, `Ptr.__new__`)
- `ir::ExternalFunc` - C functions declared with `@c`
- `ir::LLVMFunc` - Functions with inline LLVM IR (`@llvm`)

**Type Kinds:**
- `ir::types::RecordType` - Stack-allocated tuple/record types
- `ir::types::RefType` - Heap-allocated reference types (classes)
- `ir::types::IntType`, `ir::types::FloatType` - Primitive numeric types
- `ir::types::PointerType` - Raw pointers
- `ir::types::GeneratorType` - Generator/iterator types
- `ir::types::OptionalType` - Optional/nullable types
- `ir::types::UnionType` - Tagged union types
- `ir::types::FuncType` - Function types

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:682-691](), [codon/parser/visitors/typecheck/infer.cpp:585-669]()

---

## Realization Cache and Data Structures

### Cache Organization

```mermaid
graph TB
    subgraph "Cache Structure"
        Cache["Cache"]
        Classes["classes:<br/>map<string, Class>"]
        Functions["functions:<br/>map<string, Function>"]
        Pending["pendingRealizations:<br/>set<pair<string, string>>"]
        
        Cache --> Classes
        Cache --> Functions
        Cache --> Pending
    end
    
    subgraph "Class Entry"
        Class["Class"]
        ClassAST["ast: ClassStmt*"]
        ClassFields["fields: vector<ClassField>"]
        ClassMethods["methods: map<string, string>"]
        ClassReals["realizations:<br/>map<string, ClassRealization>"]
        ClassRTTI["rtti: bool"]
        ClassMRO["mro: vector<ClassType>"]
        
        Class --> ClassAST
        Class --> ClassFields
        Class --> ClassMethods
        Class --> ClassReals
        Class --> ClassRTTI
        Class --> ClassMRO
    end
    
    subgraph "ClassRealization Entry"
        ClassReal["ClassRealization"]
        ClassRealType["type: shared_ptr<ClassType>"]
        ClassRealFields["fields: vector<pair>"]
        ClassRealIR["ir: ir::types::Type*"]
        ClassRealVTable["vtable: map"]
        ClassRealID["id: size_t"]
        
        ClassReal --> ClassRealType
        ClassReal --> ClassRealFields
        ClassReal --> ClassRealIR
        ClassReal --> ClassRealVTable
        ClassReal --> ClassRealID
    end
    
    subgraph "Function Entry"
        Func["Function"]
        FuncAST["ast: FunctionStmt*"]
        FuncType["type: shared_ptr<FuncType>"]
        FuncReals["realizations:<br/>map<string, FunctionRealization>"]
        FuncCaptures["captures: set<string>"]
        
        Func --> FuncAST
        Func --> FuncType
        Func --> FuncReals
        Func --> FuncCaptures
    end
    
    subgraph "FunctionRealization Entry"
        FuncReal["FunctionRealization"]
        FuncRealType["type: shared_ptr<FuncType>"]
        FuncRealAST["ast: FunctionStmt*"]
        FuncRealIR["ir: ir::Func*"]
        FuncRealCaptures["captures: vector<string>"]
        
        FuncReal --> FuncRealType
        FuncReal --> FuncRealAST
        FuncReal --> FuncRealIR
        FuncReal --> FuncRealCaptures
    end
    
    ClassReals -.contains.-> ClassReal
    FuncReals -.contains.-> FuncReal
```

**Diagram: Realization Cache Data Structures**

**Sources:** [codon/parser/cache.h:123-195](), [codon/parser/cache.h:204-238]()

### Key Lookup Patterns

**Class Realization Lookup:**
```
canonicalName = "std.collections.list.List"
realizedName = "List[int]"
realization = cache->classes[canonicalName].realizations[realizedName]
irType = realization->ir
```

**Function Realization Lookup:**
```
canonicalName = "foo:0"  // first overload
realizedName = "foo:0[int,str]"
realization = cache->functions[canonicalName].realizations[realizedName]
irFunc = realization->ir
```

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:265-267](), [codon/parser/visitors/typecheck/infer.cpp:341-342]()

### Realization Naming

Realized names are generated by the `realizedName()` method and encode the concrete type parameters:

- Generic class: `List.1` → Realized: `List[int]`
- Generic function: `foo.2:0` → Realized: `foo.2:0[str,bool]`
- Nested generics: `Dict.1` → Realized: `Dict[str,List[int]]`

The realized name serves as a unique key in the realization tables and prevents duplicate realizations of the same instantiation.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:263](), [codon/parser/visitors/typecheck/infer.cpp:438]()

### Realization Dependencies

Realizations can trigger cascading realizations:

1. **Field Realization**: Realizing a class requires realizing all its field types
2. **Generic Parameter Realization**: Type parameters must be realized before the containing type
3. **Return Type Realization**: Function realization requires realizing the return type
4. **Base Class Realization**: Derived classes require base class realization for MRO

The system handles these dependencies through lazy realization - returning `nullptr` when a dependency cannot yet be realized allows the type checker to retry later.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:274-277](), [codon/parser/visitors/typecheck/infer.cpp:285-290](), [codon/parser/visitors/typecheck/infer.cpp:492-502]()

---

## Integration with Type Checking

### Realization Triggers

Realization is triggered at several points during type checking:

1. **Expression Transformation**: When `transform(Expr*)` processes an expression with attribute `Attr::ExprDoNotRealize` not set
2. **Explicit realize() Calls**: When code needs concrete types (variable declarations, returns)
3. **Method Dispatch**: When selecting the best method overload
4. **Force Realization**: Functions with `@force_realize`, `@export`, or `@c` attributes

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:240-244](), [codon/parser/visitors/typecheck/infer.cpp:86-98]()

### Realizability Checks

The `canRealize()` method checks if a type is ready for realization:

- All type parameters must be concrete (no unbound variables)
- All fields must have known types
- For function types, all argument types and return type must be realizable
- Static types must have resolved values

Types that cannot yet be realized return `nullptr` from `realize()`, deferring the process.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:173-175](), [codon/parser/visitors/typecheck/infer.cpp:238]()

### Error Handling

Realization can fail with specific errors:

| Error | Cause | Location |
|-------|-------|----------|
| `MAX_REALIZATION` | Realization depth exceeds 200 | Function realization |
| `TYPE_CANNOT_REALIZE_ATTR` | Field type cannot be realized | Class field realization |
| Deferred (nullptr) | Dependencies not yet available | Various points |

Parser exceptions during realization include context about the realization stack for debugging.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:192-229](), [codon/parser/visitors/typecheck/infer.cpp:314-316](), [codon/parser/visitors/typecheck/infer.cpp:352-354]()

---

# Page: Compiler Backend

# Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/app/main.cpp](codon/app/main.cpp)
- [codon/cir/llvm/llvisitor.cpp](codon/cir/llvm/llvisitor.cpp)
- [codon/cir/llvm/llvisitor.h](codon/cir/llvm/llvisitor.h)
- [codon/cir/transform/manager.h](codon/cir/transform/manager.h)
- [docs/start/usage.md](docs/start/usage.md)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



The Codon Compiler Backend is responsible for transforming Codon's internal representation (Codon IR) into executable machine code. It handles LLVM IR generation, code optimization, and final code generation for various output formats including executables, shared libraries, and Python extensions. This component acts as the final stage in the compilation pipeline, taking the optimized Codon IR from the [Compiler Middle-end](#4) and producing the executable artifacts.

## Architecture Overview

The Compiler Backend consists of three primary components:

1. **LLVM Visitor** - Traverses the Codon IR and generates LLVM IR
2. **Optimization Pipeline** - Applies both standard LLVM and custom optimization passes
3. **Code Generation** - Produces various output formats from the optimized LLVM IR

```mermaid
flowchart TD
    subgraph "Input"
        CIR["Codon IR"]
    end

    subgraph "LLVM Visitor"
        LLV["LLVMVisitor"]
        Types["Type Mapping"]
        Functions["Function Generation"]
        Variables["Variable Handling"]
        Control["Control Flow"]
        Debug["Debug Info"]
    end

    subgraph "Optimization"
        CustomOpt["Custom Optimizations"]
        LLVMOpt["LLVM Optimization Passes"]
        Verify["Verification"]
    end

    subgraph "Code Generation"
        Object["Object Files"]
        Bitcode["LLVM Bitcode"]
        LLIR["LLVM IR"]
        Executable["Executables"]
        PyExt["Python Extensions"]
        JIT["JIT Execution"]
    end

    CIR --> LLV
    LLV --> Types
    LLV --> Functions
    LLV --> Variables
    LLV --> Control
    LLV --> Debug
    
    LLV --> CustomOpt
    CustomOpt --> LLVMOpt
    LLVMOpt --> Verify
    
    Verify --> Object
    Verify --> Bitcode
    Verify --> LLIR
    Verify --> Executable
    Verify --> PyExt
    Verify --> JIT
```

Sources: [codon/cir/llvm/llvisitor.cpp:74-582](), [codon/cir/llvm/optimize.cpp:996-1088]()

## LLVM Visitor

The LLVM Visitor is the core component that translates Codon IR to LLVM IR. It implements the visitor pattern to traverse the IR nodes and emit corresponding LLVM instructions.

### Main Components and Functionality

```mermaid
classDiagram
    class LLVMVisitor {
        -llvm::LLVMContext* context
        -llvm::Module* M
        -llvm::IRBuilder<>* B
        -llvm::Function* func
        -llvm::BasicBlock* block
        -llvm::Value* value
        -std::unordered_map<id_t, llvm::Value*> vars
        -std::unordered_map<id_t, llvm::Function*> funcs
        -CoroData coro
        -std::vector<LoopData> loops
        -std::vector<TryCatchData> trycatch
        -DebugInfo db
        +process(Node*)
        +getLLVMType(Type*)
        +writeToObjectFile()
        +writeToExecutable()
        +writeToPythonExtension()
        +optimize()
    }

    class DebugInfo {
        +std::unique_ptr<llvm::DIBuilder> builder
        +llvm::DICompileUnit* unit
        +bool debug
        +bool jit
        +bool standalone
    }

    class CoroData {
        +llvm::Value* promise
        +llvm::Value* handle
        +llvm::BasicBlock* cleanup
        +llvm::BasicBlock* suspend
        +llvm::BasicBlock* exit
    }

    LLVMVisitor "1" -- "1" DebugInfo
    LLVMVisitor "1" -- "1" CoroData
```

Sources: [codon/cir/llvm/llvisitor.h:19-94](), [codon/cir/llvm/llvisitor.cpp:74-210]()

### Type Handling

The LLVMVisitor maps Codon types to LLVM types through its `getLLVMType` method. It handles primitive types, complex data structures, and function types.

Key aspects of type handling:
- Primitive types map directly to LLVM's built-in types
- Complex types are represented as LLVM structures
- Function types are converted to LLVM function types with appropriate signatures
- Debug type information is generated for debugging support

Sources: [codon/cir/llvm/llvisitor.h:380-388]()

### Code Generation Process

The visitor traverses the IR in a depth-first manner, generating LLVM instructions as it visits each node:

1. Starts with a Codon IR module
2. Registers all global variables and functions
3. Processes each function body, generating LLVM IR instructions
4. Handles control flow, variables, and expressions
5. Generates debug information if in debug mode

```mermaid
flowchart TD
    Start["Start Processing IR"] --> RegisterGlobals["Register Global Variables and Functions"]
    RegisterGlobals --> ProcessFuncs["Process Function Bodies"]
    ProcessFuncs --> GenerateDebug["Generate Debug Information"]
    GenerateDebug --> OptimizeLLVM["Run LLVM Optimization Passes"]
    OptimizeLLVM --> GenerateCode["Generate Target Code"]
    
    subgraph "Function Processing"
        PF_Start["Process Function"] --> PF_Entry["Create Entry Block"]
        PF_Entry --> PF_Args["Process Arguments"]
        PF_Args --> PF_Body["Process Function Body"]
        PF_Body --> PF_Return["Generate Return"]
    end

    ProcessFuncs -.-> PF_Start
```

Sources: [codon/cir/llvm/llvisitor.cpp:121-210](), [codon/cir/llvm/llvisitor.cpp:300-353]()

## Optimization Pipeline

The backend implements a sophisticated optimization pipeline that applies both standard LLVM optimizations and custom passes specifically designed for Codon's memory model and patterns.

### Custom Optimization Passes

Several custom optimization passes are implemented to improve performance:

1. **AllocationRemover** - Removes unnecessary heap allocations or converts them to stack allocations where possible
2. **AllocationHoister** - Hoists allocations out of loops to reduce allocation overhead
3. **AllocationAutoFree** - Automatically inserts free calls for allocations that don't escape their scope
4. **CoroBranchSimplifier** - Simplifies branch conditions in coroutines

The optimization process is controlled by command-line flags like `--fast-math` and `--auto-free`.

Sources: [codon/cir/llvm/optimize.cpp:572-989]()

### LLVM Optimization Pipeline

After custom passes, standard LLVM optimization passes are applied:

```mermaid
flowchart LR
    IR["LLVM IR"] --> DebugTransform["Apply Debug Transformations"]
    DebugTransform --> FastMath["Apply Fast Math Transformations"]
    FastMath --> CustomPasses["Apply Custom Optimization Passes"]
    CustomPasses --> LLVMPasses["Run LLVM Optimization Passes"]
    LLVMPasses --> Verify["Verify Module"]
    Verify --> OptimizedIR["Optimized LLVM IR"]
```

Sources: [codon/cir/llvm/optimize.cpp:996-1088]()

## Code Generation

The backend can generate various output formats from the optimized LLVM IR:

### Output Formats

| Format | Function | Description |
|--------|----------|-------------|
| Object Files | `writeToObjectFile()` | Generates native object files (.o) |
| LLVM Bitcode | `writeToBitcodeFile()` | Generates LLVM bitcode (.bc) |
| LLVM IR | `writeToLLFile()` | Generates human-readable LLVM IR (.ll) |
| Executables | `writeToExecutable()` | Links object files into executables |
| Shared Libraries | `writeToExecutable(library=true)` | Creates shared libraries (.so/.dylib) |
| Python Extensions | `writeToPythonExtension()` | Creates Python extension modules |

Sources: [codon/cir/llvm/llvisitor.cpp:355-405](), [codon/cir/llvm/llvisitor.cpp:470-582]()

### Executable Generation

When generating executables, the backend:

1. Creates object files
2. Invokes an external linker (like `g++`)
3. Links against the Codon runtime library and other dependencies
4. Sets up dynamic linking and runtime paths

```mermaid
flowchart TD
    LLVMIR["Optimized LLVM IR"] --> ObjectFile["Generate Object File"]
    ObjectFile --> SetupLinking["Setup Linking Configuration"]
    SetupLinking --> InvokeLinker["Invoke External Linker"]
    InvokeLinker --> Executable["Final Executable"]
    
    subgraph "Linking Process"
        LinkRuntime["Link Codon Runtime"]
        LinkLibs["Link User Libraries"]
        SetRPaths["Set Runtime Paths"]
    end
    
    InvokeLinker -.-> LinkRuntime
    LinkRuntime -.-> LinkLibs
    LinkLibs -.-> SetRPaths
```

Sources: [codon/cir/llvm/llvisitor.cpp:471-582]()

### Python Extension Generation

The backend has specialized support for generating Python extension modules:

1. Creates wrapper functions for exception handling
2. Generates Python type objects with appropriate slots
3. Sets up Python module initialization functions
4. Links against the Python C API

Sources: [codon/cir/llvm/llvisitor.cpp:601-917]()

## Debug Support

The backend generates debug information to support source-level debugging:

1. Uses LLVM's Debug Information (DI) API to generate DWARF debug info
2. Maps Codon source locations to corresponding LLVM instructions
3. Preserves variable names and types
4. Disables certain optimizations when in debug mode to maintain debugging experience

Debug information generation is controlled by the `setDebug()` method on the LLVMVisitor.

Sources: [codon/cir/llvm/llvisitor.cpp:38-50](), [codon/cir/llvm/llvisitor.cpp:340-348](), [codon/cir/llvm/optimize.cpp:64-89]()

## Integration with Target Platforms

The backend supports different target platforms by:

1. Detecting the host triple (architecture-vendor-operating system)
2. Configuring the appropriate target machine
3. Setting up platform-specific code generation options
4. Handling platform-specific linking requirements

```mermaid
flowchart TD
    DetectTarget["Detect Target Platform"] --> ConfigureTarget["Configure Target Machine"]
    ConfigureTarget --> SetDataLayout["Set Data Layout"]
    SetDataLayout --> GenerateCode["Generate Platform-Specific Code"]
    
    subgraph "Platform Adaptation"
        TargetTriple["Target Triple\n(e.g., x86_64-apple-darwin)"]
        CPUFeatures["CPU Features\n(e.g., avx2, sse4.2)"]
        RelocationModel["Relocation Model\n(PIC/non-PIC)"]
    end
    
    ConfigureTarget -.-> TargetTriple
    ConfigureTarget -.-> CPUFeatures
    ConfigureTarget -.-> RelocationModel
```

Sources: [codon/cir/llvm/optimize.cpp:27-61](), [codon/cir/llvm/llvisitor.cpp:235-265]()

---

# Page: LLVM IR Generation

# LLVM IR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/app/main.cpp](codon/app/main.cpp)
- [codon/cir/llvm/llvisitor.cpp](codon/cir/llvm/llvisitor.cpp)
- [codon/cir/llvm/llvisitor.h](codon/cir/llvm/llvisitor.h)
- [codon/cir/transform/manager.h](codon/cir/transform/manager.h)
- [docs/start/usage.md](docs/start/usage.md)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



This document describes the LLVM IR generation phase of the Codon compiler. In this phase, the Codon Internal Representation (CIR) is translated into LLVM Intermediate Representation (IR), which serves as the foundation for downstream optimization, code generation, and machine code output. For information about the IR optimization passes, see [Optimization](#5.2).

## Overview

LLVM IR generation is a critical stage in the Codon compilation pipeline. It transforms the compiler's internal representation into LLVM IR, which enables Codon to leverage LLVM's powerful optimization and code generation capabilities. This translation process maintains semantic equivalence while introducing platform-specific details needed for efficient execution.

```mermaid
flowchart LR
    subgraph "Codon IR"
        cirNodes["IR Nodes"]
        cirTypes["Type Information"]
        cirAttrs["IR Attributes"]
    end
    
    subgraph "LLVM IR Generation"
        llvmVisitor["LLVMVisitor"]
        llvmContext["LLVM Context"]
        llvmBuilder["IR Builder"]
        llvmModule["LLVM Module"]
    end
    
    subgraph "Output"
        llvmIR["LLVM IR"]
        llvmOpt["Optimized IR"]
        objFile["Object File"]
        executable["Executable"]
        pythonExt["Python Extension"]
    end
    
    cirNodes --> llvmVisitor
    cirTypes --> llvmVisitor
    cirAttrs --> llvmVisitor
    
    llvmVisitor --> llvmModule
    llvmContext --> llvmVisitor
    llvmBuilder --> llvmVisitor
    
    llvmModule --> llvmIR
    llvmIR --> llvmOpt
    llvmOpt --> objFile
    objFile --> executable
    llvmOpt --> pythonExt
```

Sources: [codon/cir/llvm/llvisitor.cpp:75-120](), [codon/cir/llvm/llvisitor.h:19-56]()

## The LLVMVisitor

The core component of LLVM IR generation is the `LLVMVisitor` class, which implements the visitor pattern to traverse the Codon IR and generate corresponding LLVM IR constructs.

### Key Components

```mermaid
classDiagram
    class LLVMVisitor {
        -LLVM Context
        -LLVM Module
        -LLVM IR Builder
        -Variable/Function Maps
        -Debug Information
        +process(Node*)
        +getLLVMType(Type*)
        +makeModule()
        +writeToObjectFile()
        +writeToExecutable()
    }
    
    class DebugInfo {
        +DIBuilder
        +debug/jit flags
    }
    
    class CoroData {
        +promise
        +handle
        +cleanup blocks
    }
    
    LLVMVisitor *-- DebugInfo
    LLVMVisitor *-- CoroData
```

Sources: [codon/cir/llvm/llvisitor.h:19-127]()

The `LLVMVisitor` maintains several critical data structures:

- **LLVM Context & Module**: Provides the foundation for all LLVM operations
- **IR Builder**: Creates and inserts instructions into basic blocks
- **Variable & Function Maps**: Maps Codon IR entities to their LLVM counterparts
- **CoroData**: Supports coroutine code generation
- **DebugInfo**: Manages debug information generation

### Initialization Process

When the `LLVMVisitor` is initialized, it:

1. Sets up the LLVM context
2. Initializes LLVM targets, target MCs, assemblers, and parsers
3. Registers necessary LLVM passes

```cpp
// Key initialization steps
llvm::InitializeAllTargets();
llvm::InitializeAllTargetMCs();
llvm::InitializeAllAsmPrinters();
llvm::InitializeAllAsmParsers();

// Initialize pass registry
auto &registry = *llvm::PassRegistry::getPassRegistry();
llvm::initializeCore(registry);
llvm::initializeScalarOpts(registry);
// ... and many more
```

Sources: [codon/cir/llvm/llvisitor.cpp:75-120]()

## Module Generation

Before IR generation can begin, the system must create an LLVM module properly configured for the target architecture.

### Module Initialization

```mermaid
flowchart TB
    start["makeModule()"] --> builder["Create EngineBuilder"]
    builder --> target["Select Target"]
    target --> module["Create LLVM Module"]
    module --> triple["Set Target Triple"]
    triple --> layout["Set Data Layout"]
    layout --> debug["Setup Debug Info"]
    debug --> finish["Return Module"]
```

Sources: [codon/cir/llvm/llvisitor.cpp:235-265]()

The `makeModule` method is responsible for:

1. Creating an LLVM module
2. Setting the appropriate target triple and data layout
3. Initializing debug information if needed

This setup ensures that the generated LLVM IR will be compatible with the target architecture.

## Translation Process

### Variable and Function Handling

The translation process relies on maintaining mappings between Codon IR entities and their LLVM counterparts:

1. **Variable Registration**:
   - Global variables are registered via `registerGlobal`
   - Creates appropriate LLVM global variables with correct linkage
   - Sets up debug information when necessary

2. **Function Registration**:
   - Functions are registered with proper name mangling
   - Function types are translated to LLVM function types
   - Debug information is attached to functions

```mermaid
flowchart TB
    regGlobal["registerGlobal(var)"] --> isFunc{"Is Func?"}
    isFunc -- Yes --> insertFunc["Register as LLVM Function"]
    isFunc -- No --> global["Create LLVM Global Variable"]
    global --> external{"Is External?"}
    external -- Yes --> extLink["Setup External Linkage"]
    external -- No --> privLink["Setup Private Linkage"]
    privLink --> debugInfo["Add Debug Information"]
```

Sources: [codon/cir/llvm/llvisitor.cpp:122-161](), [codon/cir/llvm/llvisitor.cpp:52-73]()

### Node Visitation

The LLVM IR generation follows the visitor pattern, with dedicated visit methods for each type of IR node:

- **Constants**: Translates Codon constants (integer, float, boolean, string) to LLVM constants
- **Flow Control**: Translates control flow structures (if, while, for, try-catch) to LLVM basic blocks and branches
- **Instructions**: Translates Codon IR instructions to LLVM instructions (call, assign, extract, etc.)

The translation process is driven by the `process` method, which:
1. Sets the debug information for the current node
2. Invokes the appropriate visitor method based on the node type

Sources: [codon/cir/llvm/llvisitor.cpp:350-353](), [codon/cir/llvm/llvisitor.h:400-438]()

## Type System Translation

A critical aspect of LLVM IR generation is translating Codon's type system to LLVM types.

### Type Mapping

The `getLLVMType` method converts Codon IR types to their LLVM equivalents:

- **Primitive types**: Mapped to corresponding LLVM primitive types
- **Pointer types**: Mapped to LLVM pointer types
- **Struct/Record types**: Translated to LLVM struct types
- **Function types**: Converted to LLVM function types with appropriate return and parameter types

Debug type information is also generated through the `getDIType` method, which creates LLVM debug type descriptors.

Sources: [codon/cir/llvm/llvisitor.h:377-388]()

## Optimization and Code Generation

After LLVM IR is generated, it goes through optimization and code generation phases.

### LLVM Optimization Pipeline

```mermaid
flowchart LR
    module["LLVM Module"] --> verify["Verify Module"]
    verify --> applyDebug["Apply Debug Transformations"]
    applyDebug --> applyMath["Apply Fast Math"]
    applyMath --> passes["Run Optimization Passes"]
    passes --> allocRemover["Apply Allocation Remover"]
    allocRemover --> allocHoister["Apply Allocation Hoister"]
    allocHoister --> verifyAgain["Verify Module Again"]
```

Sources: [codon/cir/llvm/optimize.cpp:996-1088]()

The optimization process includes:

1. **Module Verification**: Ensures the generated LLVM IR is valid
2. **Debug Transformations**: Modifies IR for better debugging if in debug mode
3. **Optimization Passes**: Applies LLVM's optimization pipeline
4. **Custom Passes**: Applies Codon-specific optimizations like allocation management

### Code Generation Options

The `LLVMVisitor` supports various output formats:

1. **Object Files**: Via `writeToObjectFile`
2. **LLVM Bitcode**: Via `writeToBitcodeFile`
3. **LLVM IR Text**: Via `writeToLLFile`
4. **Executables**: Via `writeToExecutable`, which invokes an external linker
5. **Python Extensions**: Via `writeToPythonExtension`

```mermaid
flowchart TD
    llvmIR["LLVM IR"] --> runPipeline["Run LLVM Pipeline"]
    runPipeline --> output{"Output Type"}
    output -- Object --> objFile["writeToObjectFile()"]
    output -- Bitcode --> bcFile["writeToBitcodeFile()"]
    output -- IR Text --> llFile["writeToLLFile()"]
    output -- Executable --> exe["writeToExecutable()"]
    output -- Python Extension --> pyExt["writeToPythonExtension()"]
    
    objFile --> machine["Get Target Machine"]
    machine --> passManager["Create Pass Manager"]
    passManager --> emitObj["Emit Object File"]
    
    exe --> objFile
    exe --> linker["Invoke External Linker"]
    linker --> finalExe["Generate Executable"]
```

Sources: [codon/cir/llvm/llvisitor.cpp:362-408](), [codon/cir/llvm/llvisitor.cpp:471-582](), [codon/cir/llvm/llvisitor.cpp:689-1119]()

## Advanced Features

### Exception Handling

The LLVM IR generator has robust support for exception handling:

1. **Try-Catch-Finally Blocks**: Translates to LLVM invoke instructions and landing pads
2. **Exception Type Information**: Maintains type information for exceptions
3. **Cleanup Code**: Generates appropriate cleanup code for exception cases

### Coroutine Support

Codon's coroutine support is implemented through LLVM's coroutine intrinsics:

1. **Coroutine Frame**: Allocates and manages coroutine frames
2. **Promise Objects**: Manages state and yielded values
3. **Suspend/Resume Points**: Handles coroutine suspension and resumption

```mermaid
flowchart TB
    coroutine["Coroutine Function"] --> initFrame["Initialize Coroutine Frame"]
    initFrame --> body["Process Coroutine Body"]
    body --> yield{"Yield Point?"}
    yield -- Yes --> suspend["Generate Suspend Code"]
    suspend --> resume["Setup Resume Point"]
    resume --> body
    yield -- No --> finalize["Finalize Coroutine"]
```

Sources: [codon/cir/llvm/llvisitor.h:21-34]()

### Python Extension Generation

The `writeToPythonExtension` method generates Python extension modules:

1. **Module Definition**: Creates Python module definition structures
2. **Type Definitions**: Generates Python type objects for Codon types
3. **Method Tables**: Creates method tables for Python-callable functions
4. **Exception Handling**: Sets up proper Python exception integration

Sources: [codon/cir/llvm/llvisitor.cpp:689-1119]()

## Debugging Support

The LLVM IR generator includes comprehensive debugging support:

1. **Source Location Tracking**: Maintains source file, line, and column information
2. **Variable Debug Info**: Generates debug information for variables
3. **Type Debug Info**: Creates detailed type descriptions for debugging
4. **Function Frame Info**: Sets up proper function frame information for stack traces

This debug information is used by debuggers to enable source-level debugging of Codon code.

Sources: [codon/cir/llvm/llvisitor.h:100-126](), [codon/cir/llvm/llvisitor.cpp:38-50](), [codon/cir/llvm/llvisitor.cpp:340-348]()

## Conclusion

The LLVM IR generation phase is a critical component of the Codon compiler. It enables Codon to leverage LLVM's powerful optimization and code generation capabilities while maintaining the high-level semantics of the original code. The `LLVMVisitor` class provides a flexible and extensible framework for translating Codon IR to LLVM IR, with support for advanced features like coroutines, exception handling, and debug information.

---

# Page: Code Generation and Output Formats

# Code Generation and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/app/main.cpp](codon/app/main.cpp)
- [codon/cir/llvm/llvisitor.cpp](codon/cir/llvm/llvisitor.cpp)
- [codon/cir/llvm/llvisitor.h](codon/cir/llvm/llvisitor.h)
- [codon/cir/transform/manager.h](codon/cir/transform/manager.h)
- [docs/start/usage.md](docs/start/usage.md)
- [test/core/exceptions.codon](test/core/exceptions.codon)

</details>



This page documents the backend code generation phase of the Codon compiler, focusing on how Codon's intermediate representation (IR) is translated to LLVM IR and subsequently compiled into various output formats. This covers the final stage of the compilation pipeline where optimized IR is lowered to machine code.

For information about IR generation from typed AST, see [AST to IR Translation](#5.1). For details about the LLVM IR translation process specifically, see [LLVM IR Generation](#6.1).

## Overview

The backend is responsible for:
- Translating Codon IR to LLVM IR via the `LLVMVisitor` class
- Running LLVM optimization passes
- Generating multiple output formats from a single IR module
- Handling platform-specific code generation
- Managing linking and dependency resolution

The `LLVMVisitor` class ([codon/cir/llvm/llvisitor.h:19-454]()) serves as the primary interface for all code generation tasks. It maintains LLVM context, module, and IR builder state while traversing the Codon IR tree.

Sources: [codon/cir/llvm/llvisitor.h:1-454](), [codon/cir/llvm/llvisitor.cpp:1-134]()

## Code Generation Architecture

```mermaid
graph TB
    subgraph "Codon IR Layer"
        CodonModule["Module<br/>(Codon IR)"]
        CodonFunc["BodiedFunc<br/>ExternalFunc<br/>InternalFunc"]
        CodonFlow["Flow nodes<br/>(SeriesFlow, IfFlow, etc)"]
        CodonInstr["Instructions<br/>(CallInstr, AssignInstr, etc)"]
    end
    
    subgraph "LLVM Visitor Translation"
        LLVMVisitor["LLVMVisitor<br/>context, M, B"]
        ProcessNode["process(Node*)"]
        VisitMethods["visit() methods<br/>for each IR node type"]
        GetLLVMType["getLLVMType(Type*)"]
        MakeFunc["makeLLVMFunction(Func*)"]
    end
    
    subgraph "LLVM IR Layer"
        LLVMModule["llvm::Module"]
        LLVMFunc["llvm::Function"]
        LLVMBlock["llvm::BasicBlock"]
        LLVMInstr["llvm::Instruction"]
        LLVMValue["llvm::Value"]
    end
    
    subgraph "Output Generation"
        RunPipeline["runLLVMPipeline()<br/>optimize(M)"]
        TargetMachine["llvm::TargetMachine"]
        CodeGen["Code generation<br/>passes"]
    end
    
    subgraph "Output Formats"
        ObjFile["Object File (.o)"]
        Assembly["Assembly (.s)"]
        LLFile["LLVM IR (.ll)"]
        BCFile["Bitcode (.bc)"]
        Executable["Executable"]
        SharedLib["Shared Library (.so/.dylib)"]
        PyExt["Python Extension"]
    end
    
    CodonModule --> ProcessNode
    CodonFunc --> VisitMethods
    CodonFlow --> VisitMethods
    CodonInstr --> VisitMethods
    
    ProcessNode --> LLVMVisitor
    VisitMethods --> LLVMVisitor
    GetLLVMType --> LLVMVisitor
    MakeFunc --> LLVMVisitor
    
    LLVMVisitor --> LLVMModule
    LLVMModule --> LLVMFunc
    LLVMFunc --> LLVMBlock
    LLVMBlock --> LLVMInstr
    LLVMInstr --> LLVMValue
    
    LLVMModule --> RunPipeline
    RunPipeline --> TargetMachine
    TargetMachine --> CodeGen
    
    CodeGen --> ObjFile
    CodeGen --> Assembly
    RunPipeline --> LLFile
    RunPipeline --> BCFile
    ObjFile --> Executable
    ObjFile --> SharedLib
    ObjFile --> PyExt
```

**Code Generation Flow from Codon IR to Output**

The translation process follows these steps:

1. **IR Traversal**: The `LLVMVisitor::process()` method ([codon/cir/llvm/llvisitor.cpp:364-367]()) traverses Codon IR nodes, setting debug info and dispatching to type-specific visit methods
2. **Type Translation**: `getLLVMType()` ([codon/cir/llvm/llvisitor.h:392]()) maps Codon types to LLVM types
3. **Value Generation**: Visit methods populate the internal `value` field with generated LLVM values
4. **Module Construction**: LLVM functions, globals, and instructions are built incrementally
5. **Optimization**: `runLLVMPipeline()` ([codon/cir/llvm/llvisitor.cpp:371-374]()) applies LLVM optimization passes
6. **Output Generation**: Format-specific write methods produce final artifacts

Sources: [codon/cir/llvm/llvisitor.cpp:354-374](), [codon/cir/llvm/llvisitor.h:19-454]()

## Output Format Generation

The `LLVMVisitor` class provides multiple methods for generating different output formats. Each format serves specific use cases:

| Format | Method | Extension | Use Case |
|--------|--------|-----------|----------|
| Executable | `writeToExecutable()` | none | Standalone programs |
| Shared Library | `writeToExecutable()` (library=true) | `.so`, `.dylib` | Runtime-loadable modules |
| Object File | `writeToObjectFile()` | `.o` | Incremental compilation, linking |
| Assembly | `writeToObjectFile()` (assembly=true) | `.s` | Code inspection, debugging |
| LLVM IR | `writeToLLFile()` | `.ll` | IR inspection, debugging |
| LLVM Bitcode | `writeToBitcodeFile()` | `.bc` | Binary IR distribution |
| Python Extension | `writeToPythonExtension()` | `.o` | CPython module loading |

Sources: [codon/cir/llvm/llvisitor.h:343-369](), [codon/app/main.cpp:99-112]()

### Object File Generation

```mermaid
graph TB
    Start["writeToObjectFile(filename, pic, assembly)"]
    CheckGlobalCtor{"GlobalCTOR == Yes?"}
    SetupCtor["setupGlobalCtor()"]
    RunPipeline["runLLVMPipeline()"]
    CreateOutput["Create ToolOutputFile"]
    GetTarget["getTargetMachine(M, pic)"]
    CreatePM["Create PassManager"]
    AddTLI["Add TargetLibraryInfo"]
    AddPasses["addPassesToEmitFile()<br/>ObjectFile or AssemblyFile"]
    RunPM["pm.run(*M)"]
    KeepOutput["out->keep()"]
    
    Start --> CheckGlobalCtor
    CheckGlobalCtor -->|Yes| SetupCtor
    CheckGlobalCtor -->|No| RunPipeline
    SetupCtor --> RunPipeline
    RunPipeline --> CreateOutput
    CreateOutput --> GetTarget
    GetTarget --> CreatePM
    CreatePM --> AddTLI
    AddTLI --> AddPasses
    AddPasses --> RunPM
    RunPM --> KeepOutput
```

**Object File Code Generation Process**

The `writeToObjectFile()` method ([codon/cir/llvm/llvisitor.cpp:376-405]()) performs these operations:

1. **Global Constructor Setup** (optional): If `GlobalCTOR` flag is set to `Yes`, calls `setupGlobalCtor()` to wrap main code in a global constructor function
2. **Optimization**: Runs `runLLVMPipeline()` to apply LLVM optimization passes
3. **Output Creation**: Creates an `llvm::ToolOutputFile` for writing
4. **Target Machine**: Obtains platform-specific `TargetMachine` with PIC (position-independent code) setting if requested
5. **Pass Manager**: Creates `llvm::legacy::PassManager` and adds target library info
6. **Code Emission**: Calls `machine->addPassesToEmitFile()` with either `ObjectFile` or `AssemblyFile` type
7. **Execution**: Runs the pass manager to generate output

Sources: [codon/cir/llvm/llvisitor.cpp:376-405]()

### Bitcode and LLVM IR Generation

```mermaid
graph LR
    BitcodeStart["writeToBitcodeFile(filename)"]
    LLStart["writeToLLFile(filename, optimize)"]
    
    BitcodeStart --> RunPipe1["runLLVMPipeline()"]
    RunPipe1 --> OpenStream["Open raw_fd_ostream"]
    OpenStream --> WriteBitcode["WriteBitcodeToFile(*M, stream)"]
    
    LLStart --> CheckGC{"GlobalCTOR == Yes?"}
    CheckGC -->|Yes| SetupGC["setupGlobalCtor()"]
    CheckGC -->|No| CheckOpt
    SetupGC --> CheckOpt{"optimize?"}
    CheckOpt -->|Yes| RunPipe2["runLLVMPipeline()"]
    CheckOpt -->|No| OpenFile["Open file stream"]
    RunPipe2 --> OpenFile
    OpenFile --> WriteLLVM["fout << *M"]
```

**Bitcode and IR Generation Methods**

- **Bitcode** ([codon/cir/llvm/llvisitor.cpp:407-415]()): Always runs optimization pipeline, then uses `llvm::WriteBitcodeToFile()` to serialize the module
- **LLVM IR** ([codon/cir/llvm/llvisitor.cpp:417-426]()): Optionally runs optimization, then streams module to text file using LLVM's output operator

Both formats preserve the full LLVM IR module for later use. Bitcode is binary and compact, while LLVM IR is human-readable text.

Sources: [codon/cir/llvm/llvisitor.cpp:407-426]()

### Executable and Shared Library Generation

```mermaid
graph TB
    Start["writeToExecutable(filename, argv0, library, libs, lflags)"]
    CheckLib{"library && GlobalCTOR != No?"}
    SetupGC["setupGlobalCtor()"]
    WriteObj["writeToObjectFile(objFile, pic=library)"]
    GetBase["Get executable_path(argv0)"]
    FindRPaths["Find relative paths<br/>../lib, ../lib/codon"]
    BuildCmd["Build g++ command"]
    
    subgraph "Command Construction"
        AddWarn["Add -Wno-unused-command-line-argument"]
        AddObj["Add object file"]
        AddShared{"library?"}
        AddLibPaths["Add -L and -Wl,-rpath"]
        AddPlugins["Process plugin link args"]
        AddLibs["Add -l flags for libs"]
        AddRuntime["Add -lcodonrt -lomp -lpthread -ldl -lz -lm -lc"]
        AddOutput["Add -o filename"]
        AddUserFlags["Add user lflags"]
        AddNoPie{"library?"}
    end
    
    Execute["executeCommand(command)"]
    CheckDebug{"debug && macOS?"}
    RunDsymutil["executeCommand(['dsymutil', filename])"]
    RemoveObj["Remove object file"]
    
    Start --> CheckLib
    CheckLib -->|Yes| SetupGC
    CheckLib -->|No| WriteObj
    SetupGC --> WriteObj
    WriteObj --> GetBase
    GetBase --> FindRPaths
    FindRPaths --> BuildCmd
    BuildCmd --> AddWarn
    AddWarn --> AddObj
    AddObj --> AddShared
    AddShared -->|Yes| AddLibPaths
    AddShared -->|No| AddLibPaths
    AddLibPaths --> AddPlugins
    AddPlugins --> AddLibs
    AddLibs --> AddRuntime
    AddRuntime --> AddOutput
    AddOutput --> AddUserFlags
    AddUserFlags --> AddNoPie
    AddNoPie -->|No| AddNoPieFlag["Add -no-pie"]
    AddNoPie -->|Yes| Execute
    AddNoPieFlag --> Execute
    Execute --> CheckDebug
    CheckDebug -->|Yes| RunDsymutil
    CheckDebug -->|No| RemoveObj
    RunDsymutil --> RemoveObj
```

**Executable and Library Linking Process**

The `writeToExecutable()` method ([codon/cir/llvm/llvisitor.cpp:493-604]()) handles both executables and shared libraries:

1. **Global Constructor**: For libraries (if `GlobalCTOR != No`), sets up global constructor to execute main code on library load
2. **Object File Generation**: Calls `writeToObjectFile()` with PIC enabled for libraries
3. **RPATH Calculation**: Determines relative paths (`../lib`, `../lib/codon`) from executable location for runtime library loading
4. **Command Construction**: Builds `g++` command line with:
   - Object file as input
   - `-shared` flag for libraries
   - Library search paths (`-L`) and rpaths (`-Wl,-rpath`)
   - Plugin library dependencies
   - User-specified libraries
   - Standard runtime libraries: `libcodonrt`, `libomp`, `libpthread`, `libdl`, `libz`, `libm`, `libc`
   - User linker flags
   - `-no-pie` flag for executables (to avoid PIE complaints on some systems)
5. **Execution**: Forks and executes the linker command via `executeCommand()` ([codon/cir/llvm/llvisitor.cpp:428-451]())
6. **Debug Symbols** (macOS only): Runs `dsymutil` to generate dSYM bundle if in debug mode
7. **Cleanup**: Removes intermediate object file

Sources: [codon/cir/llvm/llvisitor.cpp:428-604]()

### Python Extension Generation

Python extension generation is more complex, requiring creation of Python C API structures:

```mermaid
graph TB
    Start["writeToPythonExtension(pymod, filename)"]
    
    subgraph "Type Setup"
        SetupTypes["Setup LLVM types:<br/>PyMethodDef, PyModuleDef,<br/>PyTypeObject, PyMemberDef, etc"]
        CreateHelpers["Create helper lambdas:<br/>pyFunc, pyString,<br/>pyFunctions, pyMembers, pyGetSet"]
    end
    
    subgraph "Module Definition"
        CreateModDef["Build PyModuleDef struct"]
        CreateWrapper["createPyTryCatchWrapper()<br/>for each function"]
        BuildMethods["Build PyMethodDef array"]
    end
    
    subgraph "Type Objects"
        IterTypes["For each PyType in pymod"]
        BuildSlots["Build number/sequence/mapping slots"]
        CreateTypeObj["Create PyTypeObject"]
        BuildMembers["Build PyMemberDef array"]
        BuildGetSet["Build PyGetSetDef array"]
    end
    
    subgraph "Init Function"
        CreateInit["Create PyInit_<module> function"]
        CreateMod["PyModule_Create(&pyModuleDef)"]
        InitTypes["Initialize and add types"]
        AddFuncs["Add module functions"]
        ReturnMod["Return module"]
    end
    
    WriteObj["writeToObjectFile(filename, pic=false)"]
    
    Start --> SetupTypes
    SetupTypes --> CreateHelpers
    CreateHelpers --> CreateModDef
    CreateModDef --> CreateWrapper
    CreateWrapper --> BuildMethods
    BuildMethods --> IterTypes
    IterTypes --> BuildSlots
    BuildSlots --> CreateTypeObj
    CreateTypeObj --> BuildMembers
    BuildMembers --> BuildGetSet
    BuildGetSet --> CreateInit
    CreateInit --> CreateMod
    CreateMod --> InitTypes
    InitTypes --> AddFuncs
    AddFuncs --> ReturnMod
    ReturnMod --> WriteObj
```

**Python Extension Module Structure**

The `writeToPythonExtension()` method ([codon/cir/llvm/llvisitor.cpp:711-1076+]()) creates a CPython-compatible extension module:

1. **Type Definitions**: Creates LLVM struct types matching Python C API structures like `PyMethodDef`, `PyModuleDef`, `PyTypeObject`, etc.

2. **Function Wrappers**: For each exported function, creates a try-catch wrapper via `createPyTryCatchWrapper()` ([codon/cir/llvm/llvisitor.cpp:623-709]()) that:
   - Invokes the Codon function inside an LLVM `invoke` instruction
   - Catches exceptions via landing pad
   - Converts Codon exceptions to Python exceptions using `PyErr_SetString()`
   - Returns `-1` or `NULL` on error per Python conventions

3. **Method Tables**: Constructs `PyMethodDef` arrays for module functions and type methods, setting appropriate flags:
   - `METH_NOARGS` (0 arguments)
   - `METH_O` (1 argument)  
   - `METH_FASTCALL` (multiple arguments)
   - `METH_FASTCALL | METH_KEYWORDS` (keyword arguments)
   - `METH_CLASS`, `METH_STATIC`, `METH_COEXIST` modifiers

4. **Type Objects**: For each custom type in `pymod.types`, creates full `PyTypeObject` with:
   - Number protocol slots (arithmetic operations)
   - Sequence protocol slots (length, contains)
   - Mapping protocol slots (getitem, setitem)
   - Member definitions (struct fields)
   - Getter/setter definitions (properties)

5. **Module Init**: Generates `PyInit_<modulename>()` function that:
   - Creates the module via `PyModule_Create()`
   - Initializes all type objects via `PyType_Ready()`
   - Adds types and functions to module
   - Returns the module object

6. **Object File**: Writes the module as a position-independent object file

Sources: [codon/cir/llvm/llvisitor.cpp:606-709](), [codon/cir/llvm/llvisitor.cpp:711-1076+]()

## Global Constructor Setup

```mermaid
graph TB
    Start["setupGlobalCtor()"]
    CheckExists{"M->getNamedValue('llvm.global_ctors')?"}
    FindMain["Find 'main' or '.main.unclash'"]
    CheckMain{"main found?"}
    RenameMain["Rename to '.main.unclash'<br/>Set private linkage"]
    CreateTypes["Create ctor function type<br/>and array type"]
    CreateFunc["Create '.main.ctor' function"]
    CreateEntry["Create entry block"]
    CallMain["Call main(0, nullptr)"]
    RetVoid["Return void"]
    CreateEntry2["Create global ctor entry<br/>with priority 65535"]
    CreateGlobal["Create 'llvm.global_ctors'<br/>global variable"]
    
    Start --> CheckExists
    CheckExists -->|Yes| End["Return (already exists)"]
    CheckExists -->|No| FindMain
    FindMain --> CheckMain
    CheckMain -->|No| End
    CheckMain -->|Yes| RenameMain
    RenameMain --> CreateTypes
    CreateTypes --> CreateFunc
    CreateFunc --> CreateEntry
    CreateEntry --> CallMain
    CallMain --> RetVoid
    RetVoid --> CreateEntry2
    CreateEntry2 --> CreateGlobal
    CreateGlobal --> End
```

**Global Constructor for Shared Libraries**

The `setupGlobalCtor()` method ([codon/cir/llvm/llvisitor.cpp:454-491]()) converts a program's main function into a global constructor:

1. **Check Existing**: Returns early if `llvm.global_ctors` already exists
2. **Find Main**: Locates the main function (named `main` or `.main.unclash`)
3. **Rename**: Renames main to `.main.unclash` and sets private linkage to avoid symbol conflicts
4. **Create Wrapper**: Creates a new `.main.ctor` function that:
   - Takes no arguments
   - Calls the renamed main with `(0, nullptr)` as argc/argv
   - Returns void
5. **Register Constructor**: Creates `llvm.global_ctors` array with:
   - Priority `65535` (default)
   - Pointer to `.main.ctor`
   - Appending linkage so multiple libraries can have constructors

This mechanism allows shared libraries to execute initialization code when loaded, controlled by the `-global-ctor` command-line flag ([codon/cir/llvm/llvisitor.cpp:37-43]()):
- `no`: Keep code in main function
- `yes`: Force global constructor
- `auto`: Use global constructor for shared libraries, main function otherwise

Sources: [codon/cir/llvm/llvisitor.cpp:36-491]()

## Optimization Pipeline

```mermaid
graph TB
    Start["runLLVMPipeline()"]
    Finalize["db.builder->finalize()<br/>(debug info)"]
    CallOpt["optimize(M.get(), db.debug, db.jit, plugins)"]
    
    subgraph "optimize() function"
        GetTarget["getTargetMachine(M, setFunctionAttributes=true)"]
        CreatePB["Create PassBuilder"]
        RegisterPlugins["Register plugin LLVM passes"]
        
        CheckDebug{"debug?"}
        DebugPipeline["Parse 'default<O0>' pipeline"]
        ReleasePipeline["Parse 'default<O2>' pipeline"]
        
        CreateFPM["Create FunctionPassManager"]
        CreateMPM["Create ModulePassManager"]
        RunPasses["Run optimization passes"]
    end
    
    Start --> Finalize
    Finalize --> CallOpt
    CallOpt --> GetTarget
    GetTarget --> CreatePB
    CreatePB --> RegisterPlugins
    RegisterPlugins --> CheckDebug
    CheckDebug -->|Yes| DebugPipeline
    CheckDebug -->|No| ReleasePipeline
    DebugPipeline --> CreateFPM
    ReleasePipeline --> CreateFPM
    CreateFPM --> CreateMPM
    CreateMPM --> RunPasses
```

**LLVM Optimization Pass Execution**

The `runLLVMPipeline()` method ([codon/cir/llvm/llvisitor.cpp:371-374]()) finalizes debug info and calls the `optimize()` function, which:

1. **Target Machine**: Creates platform-specific `TargetMachine` and sets function attributes based on target capabilities
2. **Pass Builder**: Initializes `llvm::PassBuilder` for managing optimization passes
3. **Plugin Integration**: Registers custom LLVM passes from loaded plugins via `plugin->addLLVMPasses()`
4. **Pipeline Selection**: Chooses optimization level:
   - Debug mode: `default<O0>` - minimal optimizations, preserve debuggability
   - Release mode: `default<O2>` - standard optimizations balancing speed and compile time
   - Can also use `<O3>` for aggressive optimizations
5. **Pass Execution**: Runs function and module-level optimization passes through the pipeline

The optimization pipeline includes over 50 LLVM passes initialized in the constructor ([codon/cir/llvm/llvisitor.cpp:88-133]()), including:
- Scalar optimizations (GVN, SCCP, InstCombine)
- Vectorization passes
- Inlining and inter-procedural optimization
- Code generation preparation passes
- Target-specific lowering passes

Sources: [codon/cir/llvm/llvisitor.cpp:88-133](), [codon/cir/llvm/llvisitor.cpp:371-374](), [codon/cir/llvm/optimize.h](), [codon/cir/llvm/optimize.cpp]()

## Command-Line Interface

The `codon build` command in `main.cpp` orchestrates output generation:

```mermaid
graph TB
    Start["buildMode(args, argv0)"]
    ParseArgs["Parse command-line args:<br/>-llvm, -bc, -obj, -asm, -exe, -lib, -pyext"]
    ProcessSrc["processSource(args, standalone=true)"]
    CheckOutput{"output file<br/>specified?"}
    DetermineExt["Determine extension from<br/>build kind or output filename"]
    
    subgraph "Build Kind Dispatch"
        CheckKind{"buildKind?"}
        WriteLLVM["writeToLLFile(filename)"]
        WriteBitcode["writeToBitcodeFile(filename)"]
        WriteObj["writeToObjectFile(filename)"]
        WriteAsm["writeToObjectFile(filename,<br/>pic=false, assembly=true)"]
        WriteExe["writeToExecutable(filename,<br/>argv0, library=false, libs, lflags)"]
        WriteLib["writeToExecutable(filename,<br/>argv0, library=true, libs, lflags)"]
        WritePyExt["writeToPythonExtension(*pyModule,<br/>filename)"]
        WriteDetect["compile(filename, argv0,<br/>libs, lflags)"]
    end
    
    Start --> ParseArgs
    ParseArgs --> ProcessSrc
    ProcessSrc --> CheckOutput
    CheckOutput -->|No| DetermineExt
    CheckOutput -->|Yes| DetermineExt
    DetermineExt --> CheckKind
    CheckKind -->|LLVM| WriteLLVM
    CheckKind -->|Bitcode| WriteBitcode
    CheckKind -->|Object| WriteObj
    CheckKind -->|Assembly| WriteAsm
    CheckKind -->|Executable| WriteExe
    CheckKind -->|Library| WriteLib
    CheckKind -->|PyExtension| WritePyExt
    CheckKind -->|Detect| WriteDetect
```

**Build Mode Command Processing**

The `buildMode()` function ([codon/app/main.cpp:342-449]()) handles the `codon build` subcommand:

1. **Argument Parsing**: Uses LLVM's CommandLine library to parse:
   - `-l <lib>`: Libraries to link
   - `-linker-flags <flags>`: Additional linker arguments
   - Build kind flags: `-llvm`, `-bc`, `-obj`, `-asm`, `-exe`, `-lib`, `-pyext`, `-detect`
   - `-o <file>`: Output file path
   - `-module <name>`: Python extension module name

2. **Source Processing**: Calls `processSource()` ([codon/app/main.cpp:161-252]()) to parse, type-check, and compile to IR

3. **Output Determination**: 
   - If output file specified, may infer build kind from extension
   - Otherwise, derives output filename from input filename and build kind
   - Extension mapping ([codon/app/main.cpp:379-405]()):
     - `.ll` → LLVM IR
     - `.bc` → Bitcode
     - `.o` → Object file
     - `.s` → Assembly
     - `.so`/`.dylib` → Shared library
     - None → Executable

4. **Build Dispatch**: Calls appropriate `LLVMVisitor` method based on build kind

5. **Detect Mode**: The `compile()` method automatically detects output type from filename extension

Sources: [codon/app/main.cpp:114-449]()

## Platform-Specific Considerations

The code generator handles platform differences:

### macOS vs. Linux

- **Shared Library Extension**: `.dylib` on macOS ([codon/app/main.cpp:394]()), `.so` on Linux
- **DWARF Version**: Darwin forces DWARF v2 ([codon/cir/llvm/llvisitor.cpp:272-275]())
- **Debug Symbols**: macOS uses `dsymutil` to create separate `.dSYM` bundles ([codon/cir/llvm/llvisitor.cpp:598-601]())
- **PIE Handling**: `-no-pie` flag added for Linux executables to avoid relocation errors ([codon/cir/llvm/llvisitor.cpp:593-594]())

### Architecture Detection

The `makeModule()` method ([codon/cir/llvm/llvisitor.cpp:248-278]()) uses `llvm::EngineBuilder` to:
- Detect target architecture from `llvm::codegen::getMArch()`
- Get CPU type from `llvm::codegen::getCPUStr()`
- Obtain feature list from `llvm::codegen::getFeatureList()`
- Set target triple and data layout on the LLVM module

### RPATH Handling

For executables and libraries, rpaths are calculated relative to the binary location ([codon/cir/llvm/llvisitor.cpp:503-519]()):
- Searches `../lib` and `../lib/codon` relative to the executable
- Only adds paths that exist on the filesystem
- Enables runtime library loading without environment variables
- Plugin libraries also contribute their own rpaths

Sources: [codon/cir/llvm/llvisitor.cpp:248-278](), [codon/cir/llvm/llvisitor.cpp:503-604](), [codon/app/main.cpp:30-36](), [codon/app/main.cpp:394]()

## Exception Handling in Code Generation

The backend respects the `-disable-exceptions` flag ([codon/cir/llvm/llvisitor.cpp:44-46]()) which:
- Disables generation of exception handling code
- Removes LLVM personality functions
- Eliminates landing pads and invoke instructions
- Enables additional optimizations by reducing control flow complexity
- Automatically enabled for GPU execution contexts

When exceptions are enabled, the backend generates:
- Exception allocation via `seq_alloc_exc()` with backtrace capture
- Throw mechanism via `seq_throw()` using C++ unwinding
- Personality function `seq_personality()` following C++ ABI
- Landing pads for catch blocks
- Cleanup code in finally blocks

Sources: [codon/cir/llvm/llvisitor.cpp:44-46](), [codon/cir/llvm/llvisitor.h:174-181]()

## Summary Table of Output Methods

| Method | Input | Output | Optimization | Linking |
|--------|-------|--------|--------------|---------|
| `writeToObjectFile()` | Module | `.o` file | Yes | No |
| `writeToBitcodeFile()` | Module | `.bc` file | Yes | No |
| `writeToLLFile()` | Module | `.ll` file | Optional | No |
| `writeToExecutable()` (exe) | Module | Executable | Yes | Yes (g++) |
| `writeToExecutable()` (lib) | Module | `.so`/`.dylib` | Yes | Yes (g++) |
| `writeToPythonExtension()` | Module + PyModule | `.o` file | Yes | No |
| `compile()` | Module | Auto-detected | Yes | If needed |
| `run()` | Module | JIT execution | Yes | In-memory |

Each method follows a similar pattern:
1. Optionally set up global constructor
2. Run optimization pipeline
3. Generate output via LLVM backend
4. Optionally invoke external linker
5. Clean up temporary files

Sources: [codon/cir/llvm/llvisitor.h:343-387]()

---

# Page: JIT Compilation

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/jit.cpp](codon/compiler/jit.cpp)
- [codon/compiler/jit.h](codon/compiler/jit.h)

</details>



The JIT (Just-In-Time) compilation system enables dynamic code execution in Codon, allowing code to be compiled and executed at runtime. This system is primarily used for interactive environments like REPL (Read-Eval-Print Loop) and Jupyter notebooks, as well as for Python integration where Codon functions are called from Python code.

For information about the overall compilation pipeline, see [Compilation Pipeline](#1.2). For details about LLVM IR generation and code generation output formats, see [Compiler Backend](#6).

## Overview

The JIT system reuses Codon's standard compilation pipeline (parsing, type checking, IR generation, optimization, and LLVM code generation) but operates in an incremental mode where code is compiled and executed in fragments. The system maintains compilation state across multiple execution requests and supports rollback for error recovery.

**Key Features:**
- Incremental compilation of code fragments
- State checkpoint and rollback mechanism
- Python interoperability with automatic wrapper generation
- Forgetful mode for isolated execution contexts
- LLVM ORC (On-Request Compilation) JIT engine integration

Sources: [codon/compiler/jit.h:1-109](), [codon/compiler/jit.cpp:1-422]()

## JIT Class Architecture

The `JIT` class [codon/compiler/jit.h:44-105]() serves as the primary interface for JIT compilation. It encapsulates a `Compiler` instance configured in `Mode::JIT`, an `Engine` for LLVM JIT execution, and a `PythonData` structure for Python integration support.

### JIT Class Diagram

```mermaid
graph TB
    JIT["JIT Class"]
    Compiler["Compiler<br/>(Mode::JIT)"]
    Engine["Engine<br/>(LLVM ORC JIT)"]
    PythonData["PythonData<br/>(Python integration)"]
    
    JIT -->|"owns"| Compiler
    JIT -->|"owns"| Engine
    JIT -->|"owns"| PythonData
    
    Compiler -->|"getCache()"| Cache["ast::Cache"]
    Compiler -->|"getModule()"| Module["ir::Module"]
    Compiler -->|"getPassManager()"| PassMgr["PassManager"]
    Compiler -->|"getLLVMVisitor()"| LLVMVis["LLVMVisitor"]
    
    PythonData -->|"contains"| CObjType["cobj Type<br/>(Ptr[byte])"]
    PythonData -->|"caches"| WrapperCache["Wrapper Function Cache<br/>Map[string, ir::Func*]"]
    
    Engine -->|"addModule()"| LLVMModule["LLVM Module"]
    Engine -->|"lookup()"| Symbol["Function Symbol"]
```

Sources: [codon/compiler/jit.h:44-76](), [codon/compiler/jit.cpp:25-36]()

### JIT Initialization

The `init()` method [codon/compiler/jit.cpp:50-86]() initializes the JIT environment by:

1. Setting up forgetful mode if requested (isolates filesystem access)
2. Marking the cache as JIT mode (`cache->isJit = true`)
3. Type-checking an empty suite to initialize the type system
4. Translating to IR and generating a `main()` function
5. Running IR optimization passes
6. Generating LLVM IR via `LLVMVisitor`
7. Adding the LLVM module to the `Engine`
8. Looking up and executing the `main()` function to initialize runtime

| Initialization Step | Purpose |
|---------------------|---------|
| Forgetful Mode Setup | Creates `ResourceFilesystem` with `allowExternal=false` to restrict imports |
| Type Checking | Initializes type context with empty suite |
| Translation | Creates initial IR module with `main()` function |
| Optimization | Runs standard IR optimization passes |
| LLVM Code Gen | Generates LLVM IR and adds to JIT engine |
| Main Execution | Initializes Codon runtime (GC, exceptions, etc.) |

Sources: [codon/compiler/jit.cpp:50-86]()

## Compilation Process

The JIT compilation process involves multiple stages, each handling different aspects of transforming source code into executable machine code.

### Compilation Flow Diagram

```mermaid
flowchart TB
    subgraph "Compile Code String"
        Code["Source Code String"]
        Parse["ast::parseCode()"]
        Scope["ScopingVisitor::apply()"]
        Typecheck["TypecheckVisitor::apply()"]
        Translate["TranslateVisitor::apply()"]
        
        Code --> Parse
        Parse --> Scope
        Scope --> Typecheck
        Typecheck --> Translate
        Translate --> IRFunc["ir::Func*"]
    end
    
    subgraph "Compile IR Function"
        IRFunc --> PassMgr["PassManager::run()"]
        PassMgr --> LLVMVis["LLVMVisitor::takeModule()"]
        LLVMVis --> LLVMModule["LLVM Module + Context"]
        LLVMModule --> EngineAdd["Engine::addModule()"]
    end
    
    subgraph "Execute"
        EngineAdd --> Lookup["Engine::lookup()"]
        Lookup --> FuncPtr["Function Pointer"]
        FuncPtr --> Call["Execute Function"]
        Call --> Output["Captured Output"]
    end
    
    subgraph "Error Handling"
        Parse -.error.-> Rollback["JITState::undo()"]
        Scope -.error.-> Rollback
        Typecheck -.error.-> Rollback
        Call -.exception.-> JITError["runtime::JITError"]
        JITError --> HandleError["handleJITError()"]
    end
```

Sources: [codon/compiler/jit.cpp:147-251]()

### Code String Compilation

The `compile(const std::string &code, const std::string &file, int line)` method [codon/compiler/jit.cpp:147-200]() compiles a code string through the following steps:

1. **Create JITState checkpoint** for potential rollback [codon/compiler/jit.cpp:152]()
2. **Parse code** using `ast::parseCode()` [codon/compiler/jit.cpp:155-159]()
3. **Wrap final expression** for REPL display by transforming the last `ExprStmt` into `_jit_display(expr, mode)` [codon/compiler/jit.cpp:162-172]()
4. **Apply scoping** via `ScopingVisitor` [codon/compiler/jit.cpp:174-175]()
5. **Type check** via `TypecheckVisitor` [codon/compiler/jit.cpp:176]()
6. **Realize pending functions** by adding newly realized generic instantiations [codon/compiler/jit.cpp:183-190]()
7. **Translate to IR** via `TranslateVisitor` [codon/compiler/jit.cpp:191]()
8. **Increment JIT cell counter** for tracking execution order [codon/compiler/jit.cpp:192]()

If any step throws a `ParserException`, the state is rolled back via `JITState::undo()` [codon/compiler/jit.cpp:195-199]().

Sources: [codon/compiler/jit.cpp:147-200]()

### IR Function Compilation

The `compile(const ir::Func *input, llvm::orc::ResourceTrackerSP rt)` method [codon/compiler/jit.cpp:88-107]() takes an IR function and compiles it to machine code:

1. **IR Optimization** - Runs `PassManager::run()` on the module [codon/compiler/jit.cpp:94]()
2. **LLVM Code Generation** - Generates LLVM IR via `LLVMVisitor::takeModule()` [codon/compiler/jit.cpp:98]()
3. **JIT Engine Addition** - Adds the LLVM module to the `Engine` [codon/compiler/jit.cpp:102]()

The method uses `Timer` objects to measure performance of each phase. The optional `ResourceTrackerSP` parameter enables cleanup of compiled code.

Sources: [codon/compiler/jit.cpp:88-107]()

### Execution Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `address()` | Compiles function and returns its address | `llvm::Expected<void*>` |
| `run()` | Executes compiled function and captures output | `llvm::Expected<std::string>` |
| `execute()` | Compiles code string and executes it | `llvm::Expected<std::string>` |
| `executeSafe()` | Safe wrapper returning `JITResult` | `JITResult` |

The `execute()` method [codon/compiler/jit.cpp:230-251]() combines compilation and execution, optionally creating a `JITState` checkpoint in forgetful mode. The `run()` method [codon/compiler/jit.cpp:215-228]() catches `runtime::JITError` exceptions and converts them to LLVM errors with backtrace information.

Sources: [codon/compiler/jit.cpp:202-251](), [codon/compiler/jit.h:82-89]()

## JIT State Management

The `JITState` class [codon/compiler/jit.h:26-42]() provides checkpoint and rollback capabilities for JIT compilation. This is essential for error recovery in interactive environments where a failed compilation should not corrupt the state.

### State Management Diagram

```mermaid
graph TB
    subgraph "JITState Structure"
        JITState["JITState"]
        CachePtr["cache: ast::Cache*"]
        Forgetful["forgetful: bool"]
        
        BCache["bCache: ast::Cache"]
        MainCtx["mainCtx: TypeContext"]
        StdlibCtx["stdlibCtx: TypeContext"]
        TypeCtx["typeCtx: TypeContext"]
        TranslateCtx["translateCtx: TranslateContext"]
        
        JITState -->|"references"| CachePtr
        JITState -->|"flag"| Forgetful
        JITState -->|"backup"| BCache
        JITState -->|"backup"| MainCtx
        JITState -->|"backup"| StdlibCtx
        JITState -->|"backup"| TypeCtx
        JITState -->|"backup"| TranslateCtx
    end
    
    subgraph "Undo Process"
        UndoCall["undo()"]
        CheckForgetful{{"forgetful?"}}
        UndoIR["undoUnusedIR()"]
        RestoreState["Restore all contexts"]
        CleanRealizations["cleanUpRealizations()"]
        
        UndoCall --> CheckForgetful
        CheckForgetful -->|"No"| UndoIR
        CheckForgetful -->|"Yes"| RestoreState
        UndoIR --> RestoreState
        RestoreState --> CheckForgetful
        CheckForgetful -->|"Yes"| CleanRealizations
    end
```

Sources: [codon/compiler/jit.h:26-42](), [codon/compiler/jit.cpp:109-145]()

### State Checkpointing

The `JITState` constructor [codon/compiler/jit.cpp:109-113]() creates snapshots of:

- `ast::Cache` - Global compilation cache
- `TypeContext` for main import
- `TypeContext` for stdlib import  
- Global `TypeContext`
- `TranslateContext` for code generation

These snapshots are stored by value, enabling complete restoration on error.

Sources: [codon/compiler/jit.cpp:109-113]()

### State Rollback

The `undo()` method [codon/compiler/jit.cpp:115-127]() rolls back state by:

1. **Cleaning unused IR nodes** (non-forgetful mode) - Removes IR functions that were created but not present in the backup snapshot [codon/compiler/jit.cpp:116-117](), [codon/compiler/jit.cpp:129-140]()
2. **Restoring cache and contexts** - Overwrites current state with backup snapshots [codon/compiler/jit.cpp:119-123]()
3. **Cleaning realizations** (forgetful mode) - Additional cleanup for isolated execution [codon/compiler/jit.cpp:125-126](), [codon/compiler/jit.cpp:142-145]()

The `undoUnusedIR()` method [codon/compiler/jit.cpp:129-140]() specifically removes IR functions that were added during the failed compilation attempt but don't exist in the backup state. This prevents the IR module from accumulating partially-compiled functions.

Sources: [codon/compiler/jit.cpp:115-145]()

### Forgetful Mode

Forgetful mode is enabled by passing `forgetful=true` to `init()` [codon/compiler/jit.cpp:51-56]() or `execute()` [codon/compiler/jit.cpp:237-238](). In this mode:

- A `ResourceFilesystem` with `allowExternal=false` restricts imports to only embedded stdlib [codon/compiler/jit.cpp:53-55]()
- State is checkpointed before each `execute()` call [codon/compiler/jit.cpp:237-238]()
- State is always rolled back after execution [codon/compiler/jit.cpp:247-248]()
- Realizations are cleaned up to prevent accumulation [codon/compiler/jit.cpp:125-126]()

This mode is useful for isolated execution contexts where each code fragment should not affect future compilations.

Sources: [codon/compiler/jit.cpp:51-56](), [codon/compiler/jit.cpp:237-248]()

## Python Integration

The JIT system provides seamless Python interoperability by automatically generating wrapper functions that handle type conversions between Python and Codon.

### Python Wrapper Generation

```mermaid
flowchart LR
    subgraph "Python Call"
        PyCall["Python calls<br/>Codon function"]
        Args["PyTuple args"]
    end
    
    subgraph "Wrapper Cache Lookup"
        BuildKey["buildKey(name, types)"]
        CacheLookup{{"Wrapper<br/>cached?"}}
    end
    
    subgraph "Generate Wrapper"
        GenWrapper["buildPythonWrapper()"]
        WrapperCode["@export def __codon_wrapped__..."]
        CompileWrapper["compile(wrapper_code)"]
        Realize["getOrRealizeFunc()"]
        GetAddr["address(wrapper)"]
    end
    
    subgraph "Execute Wrapper"
        WrapperPtr["PyWrapperFunc* wrap"]
        CallWrapper["(*wrap)(args)"]
        Convert["Convert args:<br/>PyObject* → Codon types"]
        CallTarget["Call original<br/>Codon function"]
        ConvertResult["Convert result:<br/>Codon → PyObject*"]
        Result["Return PyObject*"]
    end
    
    PyCall --> Args
    Args --> BuildKey
    BuildKey --> CacheLookup
    CacheLookup -->|"Yes"| WrapperPtr
    CacheLookup -->|"No"| GenWrapper
    GenWrapper --> WrapperCode
    WrapperCode --> CompileWrapper
    CompileWrapper --> Realize
    Realize --> GetAddr
    GetAddr --> WrapperPtr
    WrapperPtr --> CallWrapper
    CallWrapper --> Convert
    Convert --> CallTarget
    CallTarget --> ConvertResult
    ConvertResult --> Result
```

Sources: [codon/compiler/jit.cpp:265-375]()

### PythonData Structure

The `PythonData` structure [codon/compiler/jit.h:46-52]() manages Python integration state:

```cpp
struct PythonData {
    ir::types::Type *cobj;              // Cached cobj type (Ptr[byte])
    std::unordered_map<std::string, ir::Func *> cache;  // Wrapper function cache
    
    PythonData();
    ir::types::Type *getCObjType(ir::Module *M);
};
```

The `cobj` type represents Python's `PyObject*` as `Ptr[byte]` in Codon's type system. The cache maps unique keys (function name + argument types) to compiled wrapper functions, avoiding redundant compilation.

Sources: [codon/compiler/jit.h:46-52](), [codon/compiler/jit.cpp:309-316]()

### Wrapper Function Generation

The `buildPythonWrapper()` function [codon/compiler/jit.cpp:275-306]() generates Codon code for a wrapper:

```python
@export
def __codon_wrapped__<name>_<idx>(args: cobj) -> cobj:
    a0 = <type0>.__from_py__(PyTuple_GetItem(args, 0))
    a1 = <type1>.__from_py__(PyTuple_GetItem(args, 1))
    # ... more arguments
    py0 = pyobj._get_module("<pyModule>")._getattr("<pyVar0>")
    # ... more python variables
    return <name>(a0, a1, ..., py0, ...)__to_py__()
```

This wrapper:
1. Accepts a `cobj` (Python tuple of arguments)
2. Extracts each argument and converts using `Type.__from_py__()`
3. Fetches Python variables from specified module using `pyobj`
4. Calls the original Codon function
5. Converts the result to Python using `__to_py__()`

Sources: [codon/compiler/jit.cpp:275-306]()

### Python Execution Flow

The `executePython()` method [codon/compiler/jit.cpp:328-375]() implements the following flow:

1. **Build cache key** from function name and argument types [codon/compiler/jit.cpp:333]()
2. **Check wrapper cache** [codon/compiler/jit.cpp:335-342]()
   - If cached: Look up symbol in engine and get function pointer
   - If not cached: Generate wrapper code, compile it, realize it, and cache it [codon/compiler/jit.cpp:344-365]()
3. **Execute wrapper** with Python arguments [codon/compiler/jit.cpp:367-369]()
4. **Handle errors** by converting `runtime::JITError` to `JITResult` [codon/compiler/jit.cpp:370-374]()

The method returns a `JITResult` structure [codon/compiler/jit.h:54-61]():

```cpp
struct JITResult {
    void *result;         // Return value (or nullptr on error)
    std::string message;  // Error message (empty on success)
    
    operator bool() const { return message.empty(); }
    static JITResult success(void *result = nullptr);
    static JITResult error(const std::string &message);
};
```

Sources: [codon/compiler/jit.cpp:328-375](), [codon/compiler/jit.h:54-61]()

## Error Handling

The JIT system uses LLVM's `Expected<T>` and `Error` types for error propagation, along with custom error handling for runtime exceptions.

### Error Conversion

The `handleJITError()` method [codon/compiler/jit.cpp:253-263]() converts runtime exceptions to LLVM errors:

```mermaid
graph LR
    JITError["runtime::JITError<br/>thrown by runtime"]
    GetBacktrace["getBacktrace()"]
    PrettyBT["Engine::getPrettyBacktrace()"]
    CreateError["RuntimeErrorInfo<br/>LLVM error"]
    
    JITError --> GetBacktrace
    GetBacktrace --> PrettyBT
    PrettyBT --> CreateError
    
    JITError -->|"includes"| Output["Captured output"]
    JITError -->|"includes"| Type["Exception type"]
    JITError -->|"includes"| Message["Error message"]
    JITError -->|"includes"| Location["File:Line:Col"]
    
    Output --> CreateError
    Type --> CreateError
    Message --> CreateError
    Location --> CreateError
```

The method extracts:
- Captured output before the error
- Exception type name
- Error message
- Source location (file, line, column)
- Backtrace with pretty-printed source locations

Sources: [codon/compiler/jit.cpp:253-263]()

### Error Types

| Error Type | LLVM Type | Usage |
|------------|-----------|-------|
| Parse errors | `error::ParserErrorInfo` | Syntax and type errors during compilation |
| Runtime errors | `error::RuntimeErrorInfo` | Exceptions thrown during execution |

The `compile()` methods return `llvm::Expected<ir::Func*>` or `llvm::Expected<void*>`, while `execute()` returns `llvm::Expected<std::string>`. The safe variants (`executeSafe()`, `executePython()`) return `JITResult` instead.

Sources: [codon/compiler/jit.cpp:195-199](), [codon/compiler/jit.cpp:253-263](), [codon/compiler/jit.h:54-61]()

## C API for External Use

The JIT system exposes a C API [codon/compiler/jit.cpp:380-421]() for integration with other languages (primarily Python via the `codon` Python package).

### C API Functions

```mermaid
graph TB
    subgraph "C API Functions"
        Init["jit_init(char* name)"]
        Exit["jit_exit(void* jit)"]
        ExecPy["jit_execute_python(...)"]
        ExecSafe["jit_execute_safe(...)"]
        GetLib["get_jit_library()"]
    end
    
    subgraph "JIT Lifecycle"
        Init -->|"returns"| JITPtr["void* jit<br/>(opaque pointer)"]
        JITPtr -->|"passed to"| ExecPy
        JITPtr -->|"passed to"| ExecSafe
        JITPtr -->|"passed to"| Exit
    end
    
    subgraph "Return Type"
        ExecPy -->|"returns"| Result1["CJITResult"]
        ExecSafe -->|"returns"| Result2["CJITResult"]
        Result1 -->|"contains"| ResultPtr["void* result"]
        Result1 -->|"contains"| Message["char* message"]
        Result2 -->|"contains"| ResultPtr
        Result2 -->|"contains"| Message
    end
```

Sources: [codon/compiler/jit.cpp:380-421]()

### API Function Signatures

| Function | Purpose | Parameters |
|----------|---------|------------|
| `jit_init()` | Creates and initializes a JIT instance | `char* name` - Program name (argv[0]) |
| `jit_exit()` | Destroys a JIT instance | `void* jit` - JIT instance pointer |
| `jit_execute_python()` | Executes Codon function from Python | `void* jit`, `char* name`, `char** types`, `size_t types_size`, `char* pyModule`, `char** py_vars`, `size_t py_vars_size`, `void* arg`, `uint8_t debug` |
| `jit_execute_safe()` | Executes code string safely | `void* jit`, `char* code`, `char* file`, `int32_t line`, `uint8_t debug` |
| `get_jit_library()` | Returns stdlib library path | None |

The `CJITResult` struct contains:
- `void* result` - Return value on success, `nullptr` on error
- `char* message` - Error message on failure (allocated with `strndup`, caller must free)

Sources: [codon/compiler/jit.cpp:380-421](), [codon/compiler/jit_extern.h]()

### Usage Example

```c
// Initialize JIT
void* jit = jit_init("myprogram");

// Execute code
CJITResult result = jit_execute_safe(jit, "print('Hello, world!')", 
                                     "<stdin>", 1, 0);
if (result.message) {
    fprintf(stderr, "Error: %s\n", result.message);
    free(result.message);
} else {
    // Success
}

// Clean up
jit_exit(jit);
```

The C API is designed for Foreign Function Interface (FFI) usage, particularly from the Python `codon` package which wraps these functions to provide Python integration.

Sources: [codon/compiler/jit.cpp:380-421]()

---

# Page: JIT Engine

# JIT Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/jit.cpp](codon/compiler/jit.cpp)
- [codon/compiler/jit.h](codon/compiler/jit.h)

</details>



## Purpose and Scope

The JIT Engine provides just-in-time compilation and execution capabilities for Codon code. It enables interactive REPL environments, Jupyter notebook support, and runtime code generation. The engine compiles Codon source code or IR functions on-demand and executes them immediately using LLVM's ORC (On-Request Compilation) JIT infrastructure.

For information about managing JIT compilation state and rollback mechanisms, see [JIT State Management](#7.2). For details on the overall compilation pipeline, see [Compilation Pipeline](#1.2).

Sources: [codon/compiler/jit.h:1-109](), [codon/compiler/jit.cpp:1-422]()

---

## JIT Class Architecture

The `JIT` class serves as the main interface for just-in-time compilation. It maintains three key components: a `Compiler` instance configured for JIT mode, an `Engine` wrapper around LLVM's ORC JIT, and `PythonData` for Python interoperability.

**JIT Class Structure**

```mermaid
classDiagram
    class JIT {
        -unique_ptr~Compiler~ compiler
        -unique_ptr~Engine~ engine
        -unique_ptr~PythonData~ pydata
        -string mode
        -bool forgetful
        +JIT(argv0, mode, stdlibRoot)
        +init(forgetful) Error
        +compile(ir::Func*) Error
        +compile(string, file, line) Expected~ir::Func*~
        +address(ir::Func*) Expected~void*~
        +run(ir::Func*) Expected~string~
        +execute(code, file, line) Expected~string~
        +executePython(name, types, pyModule, pyVars, arg) JITResult
        +executeSafe(code, file, line) JITResult
        +handleJITError(JITError) Error
    }
    
    class Compiler {
        +Cache* getCache()
        +Module* getModule()
        +PassManager* getPassManager()
        +LLVMVisitor* getLLVMVisitor()
    }
    
    class Engine {
        +addModule(llvm_module, resource_tracker) Error
        +lookup(name) Expected~ExecutorAddr~
        +getDebugListener() DebugListener*
    }
    
    class PythonData {
        -ir::types::Type* cobj
        -unordered_map~string, ir::Func*~ cache
        +getCObjType(Module*) ir::types::Type*
    }
    
    class JITResult {
        +void* result
        +string message
        +operator bool()
        +success(result) JITResult
        +error(message) JITResult
    }
    
    JIT *-- Compiler
    JIT *-- Engine
    JIT *-- PythonData
    JIT ..> JITResult : returns
```

The `JIT` constructor initializes the compiler in `Compiler::Mode::JIT` mode, which affects various compilation behaviors such as enabling incremental compilation and disabling certain optimizations incompatible with interactive execution.

Sources: [codon/compiler/jit.h:44-109](), [codon/compiler/jit.cpp:25-36]()

---

## Initialization Process

The `init()` method performs the initial setup required before any user code can be executed. This includes compiling an empty program to establish the runtime environment and executing the implicit `main()` function.

**Initialization Flow**

```mermaid
flowchart TD
    A["init(forgetful)"] --> B{"forgetful mode?"}
    B -->|Yes| C["Set forgetful=true<br/>Create ResourceFilesystem<br/>allowExternal=false"]
    B -->|No| D["Use default filesystem"]
    C --> E["Get Cache, Module, PassManager,<br/>LLVMVisitor"]
    D --> E
    E --> F["Set cache.isJit=true"]
    F --> G["TypecheckVisitor::apply<br/>empty SuiteStmt"]
    G --> H["Set cache.isJit=false<br/>(need main() initially)"]
    H --> I["TranslateVisitor::apply<br/>Generate IR"]
    I --> J["Set cache.isJit=true again"]
    J --> K["Set module source:<br/>JIT_FILENAME"]
    K --> L["PassManager.run(module)"]
    L --> M["LLVMVisitor.accept(module)"]
    M --> N["LLVMVisitor.takeModule()"]
    N --> O["Engine.addModule(llvm_module)"]
    O --> P["Engine.lookup('main')"]
    P --> Q["Execute main(0, nullptr)"]
    Q --> R["Return Error::success()"]
```

The initialization sequence establishes the baseline compilation context. The `isJit` flag toggles to false temporarily because the first compilation requires a `main()` function entry point. Subsequent compilations operate in pure JIT mode without requiring `main()`.

Forgetful mode uses a restricted filesystem (`allowExternal=false`) to prevent loading external files, which is useful for sandboxed environments like Jupyter notebooks.

Sources: [codon/compiler/jit.cpp:50-86]()

---

## Compilation Pipeline

The JIT engine provides multiple compilation entry points depending on the input format. The primary workflows are: (1) compiling a string of source code, and (2) compiling an existing IR function.

**String to IR Compilation**

```mermaid
flowchart TD
    A["compile(code, file, line)"] --> B["Create JITState<br/>Save cache state"]
    B --> C["parseCode(cache, file, code)"]
    C --> D{"Parse error?"}
    D -->|Yes| E["throw ParserException"]
    D -->|No| F["Find last ExprStmt"]
    F --> G{"Last stmt is expr?"}
    G -->|Yes| H["Wrap in _jit_display(expr, mode)"]
    G -->|No| I["Keep as-is"]
    H --> J["ScopingVisitor::apply"]
    I --> J
    J --> K["TypecheckVisitor::apply"]
    K --> L["Add to typechecked SuiteStmt"]
    L --> M["Collect pendingRealizations"]
    M --> N["TranslateVisitor::apply"]
    N --> O["cache.jitCell++"]
    O --> P["Return ir::Func*"]
    E --> Q["state.undo()"]
    Q --> R["Return ParserErrorInfo"]
```

When compiling source code, the JIT automatically wraps expression statements with `_jit_display()` to capture and format the result. The `mode` parameter controls the display format (e.g., REPL vs. notebook output).

The compilation process maintains a `JITState` checkpoint that allows rollback on errors, ensuring the compiler remains in a consistent state even after failed compilations.

Sources: [codon/compiler/jit.cpp:147-200]()

**IR to Machine Code Compilation**

```mermaid
flowchart TD
    A["compile(ir::Func*, resource_tracker)"] --> B["Timer: jit/ir"]
    B --> C["PassManager.run(module)"]
    C --> D["Timer: jit/llvm"]
    D --> E["LLVMVisitor.takeModule()"]
    E --> F["Timer: jit/engine"]
    F --> G["Engine.addModule(llvm_module, rt)"]
    G --> H["Return Error::success()"]
```

IR function compilation runs the optimization pass pipeline, generates LLVM IR, and adds the module to the ORC JIT engine. The three-stage timing breakdown helps profile JIT performance bottlenecks.

The optional `resource_tracker` parameter enables cleanup and unloading of dynamically compiled code, which is essential for long-running REPL sessions to prevent memory leaks.

Sources: [codon/compiler/jit.cpp:88-107]()

---

## Execution Models

The JIT engine supports multiple execution patterns: direct execution, address lookup for repeated calls, and safe wrappers for error handling.

**Execution Methods**

| Method | Input | Output | Use Case |
|--------|-------|--------|----------|
| `execute(code, file, line, debug, rt)` | Source code string | `Expected<string>` (captured output) | One-shot execution with output capture |
| `address(ir::Func*, rt)` | IR function | `Expected<void*>` (function pointer) | Get native function pointer for repeated calls |
| `run(ir::Func*, rt)` | IR function | `Expected<string>` (captured output) | Execute function and capture output |
| `executeSafe(code, file, line, debug)` | Source code string | `JITResult` | Error-safe execution for C API |

**Complete Execution Flow**

```mermaid
flowchart TD
    A["execute(code, file, line, debug, rt)"] --> B{"forgetful mode?"}
    B -->|Yes| C["Create JITState checkpoint"]
    B -->|No| D["Skip checkpoint"]
    C --> E["compile(code, file, line)"]
    D --> E
    E --> F{"Compilation error?"}
    F -->|Yes| G["Return error"]
    F -->|No| H["compile(ir::Func*, rt)"]
    H --> I{"Compilation error?"}
    I -->|Yes| G
    I -->|No| J["run(ir::Func*, rt)"]
    J --> K["address(ir::Func*, rt)"]
    K --> L["Engine.lookup(name)"]
    L --> M["Cast to InputFunc*"]
    M --> N["Execute function()"]
    N --> O{"JITError?"}
    O -->|Yes| P["handleJITError(e)"]
    O -->|No| Q["getCapturedOutput()"]
    Q --> R{"forgetful?"}
    P --> R
    R -->|Yes| S["state.undo()"]
    R -->|No| T["Return result"]
    S --> T
```

The `execute()` method combines all compilation and execution steps into a single operation. In forgetful mode, it creates a checkpoint before compilation and rolls back after execution, maintaining a clean state for each cell in notebook environments.

Sources: [codon/compiler/jit.cpp:202-251]()

---

## Python Integration

The JIT engine provides special support for executing Codon functions from Python with automatic type conversion. This is implemented through dynamically generated wrapper functions.

**Python Wrapper Generation**

```mermaid
flowchart TD
    A["executePython(name, types, pyModule, pyVars, arg)"] --> B["buildKey(name, types)"]
    B --> C{"Wrapper cached?"}
    C -->|Yes| D["Retrieve from cache"]
    C -->|No| E["Generate wrapper code:<br/>buildPythonWrapper()"]
    E --> F["Wrapper function signature:<br/>def wrapname(args: cobj) -> cobj"]
    F --> G["Extract args:<br/>ai = typesi.__from_py__(PyTuple_GetItem(args, i))"]
    G --> H["Import Python vars:<br/>pyi = pyobj._get_module(pyModule)._getattr(pyVars[i])"]
    H --> I["Call target:<br/>name(a0, a1, ..., py0, py1, ...).__to_py__()"]
    I --> J["compile(wrapper_code)"]
    J --> K["Module.getOrRealizeFunc(wrapname)"]
    K --> L["address(wrapper_func)"]
    L --> M["Cache wrapper"]
    D --> N["Engine.lookup(wrapper_name)"]
    M --> N
    N --> O["Cast to PyWrapperFunc*"]
    O --> P["Execute wrapper(arg)"]
    P --> Q{"JITError?"}
    Q -->|Yes| R["handleJITError(e)<br/>Return JITResult::error"]
    Q -->|No| S["Return JITResult::success(result)"]
```

**Generated Wrapper Example**

For a call to `myfunction(x: int, y: str)` with Python variable `z` from module `mymodule`, the generated wrapper code is:

```codon
@export
def __codon_wrapped__myfunction_0(args: cobj) -> cobj:
    a0 = int.__from_py__(PyTuple_GetItem(args, 0))
    a1 = str.__from_py__(PyTuple_GetItem(args, 1))
    py0 = pyobj._get_module("mymodule")._getattr("z")
    return myfunction(a0, a1, py0).__to_py__()
```

The wrapper cache uses a key combining the function name and argument types to avoid recompiling identical wrappers. The `PythonData` struct maintains this cache and the `cobj` type (pointer to `byte`).

Sources: [codon/compiler/jit.cpp:265-375](), [codon/compiler/jit.h:46-52]()

---

## Error Handling

The JIT engine uses LLVM's `Expected<T>` and `Error` types for error propagation. Runtime exceptions are caught and converted to structured error information.

**Error Flow**

```mermaid
flowchart TD
    A["JIT execution"] --> B{"Exception thrown?"}
    B -->|runtime::JITError| C["handleJITError(e)"]
    B -->|exc::ParserException| D["state.undo()<br/>Return ParserErrorInfo"]
    B -->|No error| E["Return success"]
    
    C --> F["Extract backtrace PCs"]
    F --> G["For each PC:<br/>DebugListener.getPrettyBacktrace(pc)"]
    G --> H["Build backtrace strings"]
    H --> I["Create RuntimeErrorInfo<br/>(output, type, message, file, line, col, backtrace)"]
    I --> J["Return Error"]
    
    D --> K["Packaged in Expected"]
    J --> K
    E --> K
```

**Error Types**

| Error Class | Source | Contains |
|-------------|--------|----------|
| `error::ParserErrorInfo` | Parser/typecheck failures | List of error messages with locations |
| `error::RuntimeErrorInfo` | Runtime exceptions | Exception type, message, file, line, column, backtrace |
| `runtime::JITError` | Codon runtime | Captured output, exception type, backtrace PCs |

The `JITResult` struct provides a simplified error interface for C API consumers, combining success/failure status with an optional error message.

Sources: [codon/compiler/jit.cpp:253-263](), [codon/compiler/jit.h:54-61]()

---

## LLVM ORC Integration

The JIT engine uses LLVM's On-Request Compilation (ORC) JIT infrastructure through the `Engine` wrapper class. The ORC JIT provides lazy compilation, symbol resolution, and runtime code generation.

**Engine and LLVM ORC**

```mermaid
graph TB
    subgraph "JIT Class"
        JIT["JIT"]
        Compiler["Compiler<br/>(JIT mode)"]
    end
    
    subgraph "Engine Wrapper"
        Engine["Engine"]
        RT["ResourceTracker"]
        DL["DebugListener"]
    end
    
    subgraph "LLVM ORC"
        JD["JITDylib<br/>(symbol table)"]
        OL["ObjectLayer"]
        CL["CompileLayer"]
        IL["IRCompileLayer"]
        ES["ExecutionSession"]
    end
    
    JIT --> Compiler
    JIT --> Engine
    Compiler -->|"takeModule()"| LLVM["LLVM Module"]
    LLVM -->|"addModule()"| Engine
    Engine --> RT
    Engine --> DL
    Engine --> ES
    ES --> JD
    JD --> OL
    OL --> CL
    CL --> IL
    
    IL -->|"lookup(symbol)"| Addr["ExecutorAddr"]
    DL -->|"backtrace"| Pretty["Pretty printed location"]
```

**Key Operations**

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `Engine::addModule()` | Add LLVM module to JIT | Adds to JITDylib with resource tracker |
| `Engine::lookup()` | Resolve symbol address | Queries JITDylib, triggers lazy compilation |
| `DebugListener::getPrettyBacktrace()` | Map PC to source location | Uses DWARF debug info from module |
| `ResourceTracker` | Manage module lifetime | Enables cleanup and unloading of code |

The LLVM ORC JIT compiles functions on-demand when their symbols are first looked up. This lazy compilation reduces startup time for large codebases. The debug listener maintains a mapping between machine code addresses and source locations, enabling pretty-printed backtraces for exceptions.

Sources: [codon/compiler/jit.cpp:76-86, 102-107, 207-213, 255-259](), [codon/compiler/jit.h:65, 75]()

---

## C API Entry Points

The JIT engine exposes a C API for integration with other languages and tools. These functions wrap the C++ API with C-compatible types.

**External C Functions**

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `jit_init(name)` | Create and initialize JIT | `char* name` (argv0) | `void*` (JIT instance) |
| `jit_exit(jit)` | Destroy JIT instance | `void* jit` | `void` |
| `jit_execute_safe(jit, code, file, line, debug)` | Execute code safely | JIT, code string, file, line, debug flag | `CJITResult` |
| `jit_execute_python(jit, name, types, ..., arg, debug)` | Execute from Python | JIT, function name, types, Python module, vars, arg, debug | `CJITResult` |
| `get_jit_library()` | Get library path | None | `char*` (library path) |

**CJITResult Structure**

```c
struct CJITResult {
    void *result;   // Python object pointer or NULL
    char *message;  // Error message or NULL
};
```

The C API uses manual memory management with `strndup()` for error messages. Callers must free the `message` field if non-NULL.

Sources: [codon/compiler/jit.cpp:380-421](), [codon/compiler/jit_extern.h]()

---

# Page: JIT State Management

# Debug Facilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/jit.cpp](codon/compiler/jit.cpp)
- [codon/compiler/jit.h](codon/compiler/jit.h)

</details>



This document describes the debugging facilities in Codon's JIT compilation system. These facilities enable runtime error diagnostics, backtrace generation, and source-level debugging by mapping machine instructions back to Codon source code. For information about the JIT engine itself, see [JIT Engine](#6.1).

## Overview

The debug facilities in Codon provide mechanisms to track compiled code in memory and map program addresses back to source code locations. This mapping is crucial for generating human-readable error messages, backtraces, and supporting interactive debugging. Codon implements debug tracking for both LLVM's older MCJIT system and the newer JITLink system.

Sources: [codon/compiler/engine.h](), [codon/compiler/debug_listener.h]()

## Debug Architecture

The debug facilities are integrated directly into Codon's JIT engine and interact with LLVM's debugging infrastructure. The following diagram illustrates how the debug components fit into the overall system:

**JIT Engine Debug Architecture**

```mermaid
flowchart TB
    subgraph "JIT Engine"
        Engine["Engine"]
        LLJIT["LLVM::ORC::LLJIT"]
        ObjLink["ObjectLinkingLayer"]
    end
    
    subgraph "Debug Facilities"
        DebugPlugin["DebugPlugin"]
        JITDbg["JITLoaderGDBRegistrar"]
    end
    
    subgraph "Runtime"
        Backtrace["Backtrace Generation"]
        ErrorHandling["Error Diagnostics"]
    end
    
    Engine --> LLJIT
    Engine --> DebugPlugin
    LLJIT --> ObjLink
    ObjLink --> DebugPlugin
    ObjLink --> JITDbg
    DebugPlugin --> Backtrace
    Backtrace --> ErrorHandling
```

Sources: [codon/compiler/engine.cpp:11-54](), [codon/compiler/debug_listener.h:14-52]()

## Debug Components

Codon's debug facilities consist of two primary components:

1. **DebugListener**: Tracks debug information for code compiled with MCJIT
2. **DebugPlugin**: Tracks debug information for code compiled with JITLink

Both components serve similar purposes but are designed to work with different LLVM JIT implementations. The following diagram shows the structure and relationships of these components:

**Debug Facilities Components**

```mermaid
classDiagram
    class Engine {
        -LLJIT* jit
        -DebugPlugin* debug
        +getDebugListener() DebugPlugin*
    }
    
    class DebugListener {
        -vector~ObjectInfo~ objects
        +symbolize(uintptr_t pc) DILineInfo
        +getPrettyBacktrace(uintptr_t pc) string
        +getPrettyBacktrace(vector~uintptr_t~ backtrace) string
    }
    
    class DebugPlugin {
        -map pendingObjs
        -map registeredObjs
        +symbolize(uintptr_t pc) DILineInfo
        +getPrettyBacktrace(uintptr_t pc) string
        +getPrettyBacktrace(vector~uintptr_t~ backtrace) string
    }
    
    class ObjectInfo {
        -ObjectKey key
        -ObjectFile* object
        -MemoryBuffer* buffer
        -uintptr_t start
        -uintptr_t stop
        +contains(uintptr_t pc) bool
    }
    
    class JITObjectInfo {
        -MemoryBuffer* backingBuffer
        -ObjectFile* object
        -StringMap~uint64_t~ sectionLoadAddresses
    }
    
    Engine --> DebugPlugin
    DebugListener --> ObjectInfo
    DebugPlugin --> JITObjectInfo
```

Sources: [codon/compiler/debug_listener.h:15-88](), [codon/compiler/engine.h:14-32]()

### DebugListener

The `DebugListener` class is a debug information tracker for LLVM's MCJIT system. It:

- Implements the `llvm::JITEventListener` interface
- Tracks compiled objects in memory using `ObjectInfo` instances
- Provides methods to convert program counters to source location information
- Generates formatted backtraces for debugging

Sources: [codon/compiler/debug_listener.h:15-52](), [codon/compiler/debug_listener.cpp:11-78]()

### DebugPlugin

The `DebugPlugin` class is a debug information tracker for LLVM's JITLink system. It:

- Implements the `llvm::orc::ObjectLinkingLayer::Plugin` interface
- Tracks objects being compiled and their memory locations
- Records section load addresses for precise debugging
- Provides symbolization and backtrace generation similar to `DebugListener`

Sources: [codon/compiler/debug_listener.h:56-88](), [codon/compiler/debug_listener.cpp:80-211]()

## Symbolization Process

The core functionality of the debug facilities is symbolization - the process of mapping a program counter (address) to source code information. The following diagram illustrates this process:

**Symbolization Process Flow**

```mermaid
flowchart LR
    PC["Program Counter (PC)"]
    Objects["Object Repository"]
    FindObj["Find Containing Object"]
    Symbolizer["LLVM Symbolizer"]
    DIInfo["Debug Line Info"]
    Backtrace["Formatted Backtrace"]
    
    PC --> FindObj
    Objects --> FindObj
    FindObj --> Symbolizer
    Symbolizer --> DIInfo
    DIInfo --> Backtrace
    
    subgraph "Debug Info Components"
        DIInfo --> FuncName["Function Name"]
        DIInfo --> FileName["File Name"]
        DIInfo --> Line["Line Number"]
        DIInfo --> Column["Column Number"]
    end
```

Sources: [codon/compiler/debug_listener.cpp:53-78](), [codon/compiler/debug_listener.cpp:177-211]()

## Key Functionalities

### Object Tracking

Both debug components track compiled objects in memory. When an object is loaded:

1. They store a copy of the object file
2. They record the memory range where the object is loaded
3. They keep track of section load addresses for precise debugging

When objects are unloaded, they are removed from tracking.

| Component | Object Information | Memory Tracking |
|-----------|-------------------|-----------------|
| DebugListener | `ObjectInfo` struct | Tracks start/stop addresses |
| DebugPlugin | `JITObjectInfo` struct | Tracks section load addresses |

Sources: [codon/compiler/debug_listener.cpp:29-44](), [codon/compiler/debug_listener.cpp:70-175]()

### Symbolization

Symbolization converts program counters to source information:

1. Find the object containing the given address
2. Calculate the offset within that object
3. Use LLVM's symbolizer to retrieve source information
4. Return debug information (function name, file name, line, column)

This is implemented in the `symbolize` methods of both classes.

Sources: [codon/compiler/debug_listener.cpp:53-63](), [codon/compiler/debug_listener.cpp:177-196]()

### Backtrace Generation

Backtrace generation produces human-readable error traces:

1. For each address in the backtrace:
   - Symbolize the address to get line information
   - Format the information into a readable string
2. Combine all frames into a complete backtrace

The `getPrettyBacktrace` methods implement this functionality, which is used by the runtime system when errors occur.

Sources: [codon/compiler/debug_listener.cpp:13-27](), [codon/compiler/debug_listener.cpp:64-78](), [codon/compiler/debug_listener.cpp:197-211]()

## Integration with the JIT Engine

The debug facilities are integrated into the JIT engine during initialization:

1. The `Engine` constructor creates a new `DebugPlugin`
2. The plugin is added to the object linking layer
3. The engine stores a pointer to the plugin for later access

This integration allows the JIT system to track compiled code and provide debugging information when needed.

Sources: [codon/compiler/engine.cpp:11-54]()

## Memory Management Considerations

Special consideration is given to garbage collection when managing debug information:

1. The `BoehmGCMemoryManager` and `BoehmGCJITLinkMemoryManager` ensure proper tracking of garbage collection roots
2. Debug information structures are designed to handle memory management safely

This integration with the garbage collector ensures that debug information remains valid even when the garbage collector runs.

Sources: [codon/compiler/memory_manager.cpp:9-255]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/runtime/exc.cpp](codon/runtime/exc.cpp)
- [codon/runtime/lib.cpp](codon/runtime/lib.cpp)
- [codon/runtime/lib.h](codon/runtime/lib.h)
- [stdlib/internal/dlopen.codon](stdlib/internal/dlopen.codon)
- [stdlib/internal/types/error.codon](stdlib/internal/types/error.codon)

</details>



The Runtime System provides essential services for executing compiled Codon programs, including memory management, exception handling, I/O operations, and threading primitives. The runtime is implemented as `libcodonrt.so` and is linked with all compiled Codon programs.

This page covers the core runtime library and its services. For information about the standard library that builds on top of the runtime, see [Standard Library](#9). For memory management details specific to garbage collection, see [Memory Management](#8.2). For exception handling mechanisms, see [Exception Handling](#8.3).

## Runtime Architecture

The runtime system is divided into several key functional areas:

```mermaid
graph TB
    subgraph "Runtime Library - libcodonrt.so"
        Init["seq_init()<br/>Runtime Initialization"]
        
        subgraph "Memory Management"
            GC["Boehm GC Integration<br/>GC_INIT, GC_MALLOC"]
            AllocAPI["Allocation API<br/>seq_alloc*"]
            Finalizers["seq_register_finalizer()"]
            Roots["GC Roots Management<br/>seq_gc_add_roots"]
        end
        
        subgraph "Exception System"
            ExcAlloc["seq_alloc_exc()<br/>Exception Allocation"]
            Throw["seq_throw()<br/>_Unwind_RaiseException"]
            Personality["seq_personality()<br/>C++ ABI Handler"]
            Terminate["seq_terminate()<br/>Unhandled Exceptions"]
            Backtrace["Backtrace Capture<br/>backtrace_full"]
        end
        
        subgraph "I/O & Utilities"
            Time["Time Functions<br/>seq_time*"]
            Print["seq_print*<br/>Output Capture"]
            StrConv["String Conversion<br/>seq_str_*"]
            FileIO["File Handles<br/>seq_stdin/stdout/stderr"]
        end
        
        subgraph "Threading"
            Locks["seq_lock_new/acquire/release<br/>std::timed_mutex"]
            RLocks["seq_rlock_*<br/>std::recursive_timed_mutex"]
        end
        
        subgraph "System Interface"
            PID["seq_pid()"]
            Env["seq_env()"]
            Sleep["seq_sleep()"]
            Errno["seq_check_errno()"]
        end
    end
    
    Init --> GC
    Init --> ExcAlloc
    
    AllocAPI --> GC
    ExcAlloc --> Backtrace
    Throw --> Personality
    Personality --> Terminate
    
    Print -.uses.-> FileIO
```

**Sources:** [codon/runtime/lib.h:1-135](), [codon/runtime/lib.cpp:1-385](), [codon/runtime/exc.cpp:1-657]()

## Runtime Initialization

The runtime must be initialized before any Codon code executes. This is handled by `seq_init()`:

```mermaid
flowchart LR
    Start["Program Start"] --> SeqInit["seq_init(flags)"]
    SeqInit --> GCInit["GC_INIT()<br/>Initialize Boehm GC"]
    GCInit --> GCConfig["Configure GC<br/>• Warn handler<br/>• Thread registration<br/>• OpenMP callbacks"]
    GCConfig --> ExcInit["seq_exc_init(flags)<br/>Setup exception unwinding"]
    ExcInit --> FlagsSet["Store seq_flags<br/>Global runtime flags"]
    FlagsSet --> Ready["Runtime Ready"]
```

**Sources:** [codon/runtime/lib.cpp:51-62]()

### Runtime Flags

The runtime behavior is controlled by flags passed to `seq_init()`:

| Flag | Value | Description |
|------|-------|-------------|
| `SEQ_FLAG_DEBUG` | `1 << 0` | Enables debug mode with backtrace capture |
| `SEQ_FLAG_CAPTURE_OUTPUT` | `1 << 1` | Captures stdout/stderr for JIT execution |
| `SEQ_FLAG_STANDALONE` | `1 << 2` | Indicates standalone binary (vs. library/JIT) |

**Sources:** [codon/runtime/lib.h:16-18](), [codon/runtime/lib.cpp:49-62]()

## Core Runtime Functions

### Time and System Functions

```mermaid
graph LR
    subgraph "Time Functions"
        T1["seq_time()"]
        T2["seq_time_monotonic()"]
        T3["seq_time_highres()"]
        T4["seq_localtime()"]
        T5["seq_gmtime()"]
        T6["seq_mktime()"]
        T7["seq_sleep()"]
    end
    
    subgraph "System Functions"
        S1["seq_pid()"]
        S2["seq_env()"]
        S3["seq_check_errno()"]
    end
    
    subgraph "C++ Standard Library"
        Clock["std::chrono"]
        TM["struct tm"]
        Env["environ"]
        Sleep["std::this_thread::sleep_for"]
    end
    
    T1 --> Clock
    T2 --> Clock
    T3 --> Clock
    T4 --> TM
    T5 --> TM
    T6 --> TM
    T7 --> Sleep
    S2 --> Env
```

**Sources:** [codon/runtime/lib.cpp:64-141](), [codon/runtime/lib.h:47-56]()

The time functions provide nanosecond precision timestamps:

- `seq_time()`: System clock (wall time)
- `seq_time_monotonic()`: Monotonic clock (never decreases)
- `seq_time_highres()`: High-resolution clock
- `seq_localtime()` / `seq_gmtime()`: Convert timestamps to structured time
- `seq_mktime()`: Convert structured time to timestamp

All timestamps are returned as `seq_int_t` (64-bit integer) representing nanoseconds.

**Sources:** [codon/runtime/lib.cpp:66-133]()

### String Conversion Functions

The runtime provides efficient string formatting using the `fmt` library:

| Function | Purpose | Format Support |
|----------|---------|----------------|
| `seq_str_int()` | Convert signed integer | Full `fmt` format specs |
| `seq_str_uint()` | Convert unsigned integer | Full `fmt` format specs |
| `seq_str_float()` | Convert floating point | Full `fmt` format specs with `:g` default |
| `seq_str_ptr()` | Convert pointer | Hexadecimal representation |
| `seq_str_str()` | Format string | Full `fmt` format specs |

All conversion functions return `seq_str_t` structures and accept optional format strings. Parsing uses the fast_float library for performance.

**Sources:** [codon/runtime/lib.cpp:227-293](), [codon/runtime/lib.h:79-84]()

### I/O Functions

```mermaid
graph TB
    subgraph "I/O API"
        Print["seq_print(str)"]
        PrintFull["seq_print_full(str, fo)"]
        StdIn["seq_stdin()"]
        StdOut["seq_stdout()"]
        StdErr["seq_stderr()"]
    end
    
    subgraph "Output Capture"
        Capture["std::ostringstream capture"]
        Lock["std::mutex captureLock"]
        GetCapture["getCapturedOutput()"]
    end
    
    subgraph "C FILE*"
        CStdIn["stdin"]
        CStdOut["stdout"]
        CStdErr["stderr"]
    end
    
    Print --> PrintFull
    PrintFull --> Capture
    PrintFull --> CStdOut
    PrintFull --> CStdErr
    
    StdIn --> CStdIn
    StdOut --> CStdOut
    StdErr --> CStdErr
    
    Capture --> GetCapture
```

**Sources:** [codon/runtime/lib.cpp:298-334](), [codon/runtime/lib.h:85-90]()

When `SEQ_FLAG_CAPTURE_OUTPUT` is set, `seq_print_full()` captures output to an internal string stream instead of writing to files. This is used for JIT execution where output needs to be returned to the caller.

**Sources:** [codon/runtime/lib.cpp:313-321]()

### Threading Primitives

The runtime provides thread-safe locks using C++ standard library mutexes:

```mermaid
graph LR
    subgraph "Lock API"
        LockNew["seq_lock_new()"]
        LockAcq["seq_lock_acquire(lock, block, timeout)"]
        LockRel["seq_lock_release(lock)"]
    end
    
    subgraph "RLock API"
        RLockNew["seq_rlock_new()"]
        RLockAcq["seq_rlock_acquire(lock, block, timeout)"]
        RLockRel["seq_rlock_release(lock)"]
    end
    
    subgraph "C++ Mutexes"
        TimedMutex["std::timed_mutex"]
        RecTimedMutex["std::recursive_timed_mutex"]
    end
    
    LockNew --> TimedMutex
    LockAcq --> TimedMutex
    LockRel --> TimedMutex
    
    RLockNew --> RecTimedMutex
    RLockAcq --> RecTimedMutex
    RLockRel --> RecTimedMutex
```

**Sources:** [codon/runtime/lib.cpp:339-384](), [codon/runtime/lib.h:92-97]()

Both lock types support:
- Non-blocking acquisition (`block=false`)
- Timed acquisition with timeout in seconds
- Blocking acquisition (`block=true`, `timeout<0`)

Recursive locks (`seq_rlock_*`) allow the same thread to acquire the lock multiple times.

**Sources:** [codon/runtime/lib.cpp:343-383]()

## Memory Allocation API

The runtime exposes four primary allocation functions that map to Boehm GC:

```mermaid
graph TB
    subgraph "Allocation Functions"
        A1["seq_alloc(n)<br/>Scanned, Collectable"]
        A2["seq_alloc_atomic(n)<br/>Unscanned, Collectable"]
        A3["seq_alloc_uncollectable(n)<br/>Scanned, Uncollectable"]
        A4["seq_alloc_atomic_uncollectable(n)<br/>Unscanned, Uncollectable"]
        Realloc["seq_realloc(p, newsize, oldsize)"]
        Free["seq_free(p)"]
    end
    
    subgraph "Boehm GC Functions"
        GCM["GC_MALLOC"]
        GCMA["GC_MALLOC_ATOMIC"]
        GCMU["GC_MALLOC_UNCOLLECTABLE"]
        GCMAU["GC_MALLOC_ATOMIC_UNCOLLECTABLE"]
        GCR["GC_REALLOC"]
        GCF["GC_FREE"]
    end
    
    A1 --> GCM
    A2 --> GCMA
    A3 --> GCMU
    A4 --> GCMAU
    Realloc --> GCR
    Free --> GCF
```

**Sources:** [codon/runtime/lib.cpp:146-192](), [codon/runtime/lib.h:58-64]()

### Allocation Categories

| Function | Scanned | Collectable | Use Case |
|----------|---------|-------------|----------|
| `seq_alloc` | ✓ | ✓ | Objects with pointers (default) |
| `seq_alloc_atomic` | ✗ | ✓ | Primitive data, strings |
| `seq_alloc_uncollectable` | ✓ | ✗ | Long-lived objects with pointers |
| `seq_alloc_atomic_uncollectable` | ✗ | ✗ | Long-lived primitive data |

**Scanned** means the GC will scan the allocated memory for pointers to other objects.
**Collectable** means the memory can be automatically freed by the GC.

**Sources:** [codon/runtime/lib.cpp:146-176]()

### Finalizers and GC Roots

```mermaid
graph LR
    subgraph "Finalizer Registration"
        RegFinal["seq_register_finalizer(p, f)"]
        FinalFunc["Finalizer Function<br/>void (*f)(void *obj, void *data)"]
    end
    
    subgraph "GC Roots Management"
        AddRoots["seq_gc_add_roots(start, end)"]
        RemRoots["seq_gc_remove_roots(start, end)"]
        ClearRoots["seq_gc_clear_roots()"]
        ExcludeRoots["seq_gc_exclude_static_roots(start, end)"]
    end
    
    subgraph "Boehm GC"
        GCRegFinal["GC_REGISTER_FINALIZER"]
        GCAddRoots["GC_add_roots"]
        GCRemRoots["GC_remove_roots"]
        GCClearRoots["GC_clear_roots"]
        GCExclude["GC_exclude_static_roots"]
    end
    
    RegFinal --> GCRegFinal
    AddRoots --> GCAddRoots
    RemRoots --> GCRemRoots
    ClearRoots --> GCClearRoots
    ExcludeRoots --> GCExclude
```

**Sources:** [codon/runtime/lib.cpp:194-222](), [codon/runtime/lib.h:64-69]()

Finalizers are called by the GC when an object is about to be collected, allowing cleanup of external resources. GC roots management functions allow marking memory regions that should always be considered reachable.

**Sources:** [codon/runtime/lib.cpp:194-222]()

## Exception Data Structures

The exception system uses a specific memory layout compatible with C++ exception unwinding:

```mermaid
graph TB
    subgraph "OurBaseException_t"
        ExcType["OurExceptionType_t type<br/>int type"]
        ExcObj["void *obj<br/>Seq exception instance"]
        ExcBT["Backtrace bt<br/>Frame capture"]
        ExcUnwind["_Unwind_Exception unwindException<br/>C++ unwinding data"]
    end
    
    subgraph "SeqExcHeader_t (at obj)"
        HdrType["seq_str_t type<br/>Exception typename"]
        HdrMsg["seq_str_t msg<br/>Error message"]
        HdrFunc["seq_str_t func<br/>Function name"]
        HdrFile["seq_str_t file<br/>Source file"]
        HdrLine["seq_int_t line<br/>Line number"]
        HdrCol["seq_int_t col<br/>Column number"]
        HdrPyType["void *python_type<br/>Python exception type"]
        HdrCause["void *cause<br/>Chained exception"]
    end
    
    subgraph "Backtrace"
        BTFrames["BacktraceFrame *frames<br/>Array of frames"]
        BTCount["size_t count<br/>Frame count"]
        BTFrame["BacktraceFrame<br/>• function<br/>• filename<br/>• pc<br/>• lineno"]
    end
    
    ExcObj --> HdrType
    ExcBT --> BTFrames
    BTFrames --> BTFrame
```

**Sources:** [codon/runtime/exc.cpp:136-158](), [stdlib/internal/types/error.codon:5-25]()

The `OurBaseException_t` structure contains:
- `type`: Exception type ID for matching
- `obj`: Pointer to Codon exception object (follows `SeqExcHeader_t` layout)
- `bt`: Backtrace frames (only captured if `SEQ_FLAG_DEBUG` is set)
- `unwindException`: C++ unwinding metadata with class `SEQ_EXCEPTION_CLASS` (0x6f626a0073657100)

**Sources:** [codon/runtime/exc.cpp:136-158](), [codon/runtime/lib.h:20]()

## Exception Allocation and Throwing

```mermaid
flowchart TB
    AllocExc["seq_alloc_exc(type, obj)"]
    Alloc["Allocate OurException<br/>seq_alloc(sizeof)"]
    SetFields["Set type, obj<br/>exception_class<br/>exception_cleanup"]
    CheckDebug{"SEQ_FLAG_DEBUG?"}
    InitBT["Initialize Backtrace<br/>bt.frames = nullptr<br/>bt.count = 0"]
    CheckStandalone{"SEQ_FLAG_STANDALONE?"}
    CreateState["Create backtrace_state<br/>backtrace_create_state"]
    FullBT["backtrace_full<br/>seq_backtrace_full_callback"]
    SimpleBT["backtrace_simple<br/>seq_backtrace_simple_callback"]
    Return["Return _Unwind_Exception*"]
    
    AllocExc --> Alloc
    Alloc --> SetFields
    SetFields --> CheckDebug
    CheckDebug -->|Yes| InitBT
    CheckDebug -->|No| Return
    InitBT --> CheckStandalone
    CheckStandalone -->|Yes| CreateState
    CheckStandalone -->|No| SimpleBT
    CreateState --> FullBT
    FullBT --> Return
    SimpleBT --> Return
```

**Sources:** [codon/runtime/exc.cpp:190-219]()

The `seq_alloc_exc()` function allocates and initializes an exception:
1. Allocates `OurException` structure using `seq_alloc()`
2. Sets type, object pointer, and C++ unwinding metadata
3. If debug mode is enabled, captures backtrace:
   - Standalone binaries use `backtrace_full()` with full symbol resolution
   - JIT/library mode uses `backtrace_simple()` with just program counters
4. Returns pointer to the `_Unwind_Exception` member

**Sources:** [codon/runtime/exc.cpp:190-219]()

### Exception Throwing

```mermaid
flowchart LR
    Throw["seq_throw(exc)"]
    Unwind["_Unwind_RaiseException(exc)"]
    Personality["seq_personality()"]
    Handler{"Handler<br/>Found?"}
    Install["Install Context<br/>Jump to landing pad"]
    NoHandler["No Handler"]
    Terminate["seq_terminate(exc)"]
    
    Throw --> Unwind
    Unwind --> Personality
    Personality --> Handler
    Handler -->|Yes| Install
    Handler -->|No| NoHandler
    NoHandler --> Terminate
```

**Sources:** [codon/runtime/exc.cpp:312-316]()

The `seq_throw()` function initiates exception unwinding:
1. Calls `_Unwind_RaiseException()` to start C++ unwinding
2. The unwinder calls `seq_personality()` for each stack frame
3. If a handler is found, execution resumes at the landing pad
4. If no handler is found, `seq_terminate()` is called

**Sources:** [codon/runtime/exc.cpp:312-316]()

## Personality Function and LSDA Processing

The `seq_personality()` function implements the C++ exception ABI personality function:

```mermaid
flowchart TB
    Personality["seq_personality(version, actions, class, exc, context)"]
    GetLSDA["_Unwind_GetLanguageSpecificData(context)"]
    HandleLSDA["handleLsda()"]
    GetIP["Get instruction pointer<br/>_Unwind_GetIP - 1"]
    ParseLSDA["Parse LSDA Header<br/>• lpStartEncoding<br/>• ttypeEncoding<br/>• classInfoOffset"]
    WalkCallSites["Walk call-site table"]
    CheckRange{"PC in<br/>range?"}
    CheckAction{"Action<br/>entry?"}
    MatchType["handleActionValue()<br/>Match exception type"]
    SearchPhase{"_UA_SEARCH_PHASE?"}
    ReturnHandler["Return _URC_HANDLER_FOUND"]
    InstallContext["_Unwind_SetGR<br/>_Unwind_SetIP<br/>Return _URC_INSTALL_CONTEXT"]
    Continue["Return _URC_CONTINUE_UNWIND"]
    
    Personality --> GetLSDA
    GetLSDA --> HandleLSDA
    HandleLSDA --> GetIP
    GetIP --> ParseLSDA
    ParseLSDA --> WalkCallSites
    WalkCallSites --> CheckRange
    CheckRange -->|Yes| CheckAction
    CheckRange -->|No| WalkCallSites
    CheckAction -->|Yes| MatchType
    CheckAction -->|No| SearchPhase
    MatchType --> SearchPhase
    SearchPhase -->|Yes| ReturnHandler
    SearchPhase -->|No| InstallContext
    WalkCallSites -.No more entries.-> Continue
```

**Sources:** [codon/runtime/exc.cpp:501-625]()

The personality function processes the Language Specific Data Area (LSDA) which contains:
- **Call-site table**: Maps instruction ranges to landing pads
- **Action table**: Maps landing pads to exception type filters
- **Type table**: Contains exception type information

For each call site:
1. Check if the current PC falls within the call site's range
2. If there's an action entry, match the exception type against type filters
3. In search phase, return `_URC_HANDLER_FOUND` if a matching handler exists
4. In cleanup phase, set registers and return `_URC_INSTALL_CONTEXT` to jump to landing pad

**Sources:** [codon/runtime/exc.cpp:501-625]()

## Exception Termination

When an exception is not caught, `seq_terminate()` handles cleanup and reporting:

```mermaid
flowchart TB
    Terminate["seq_terminate(exc)"]
    GetHeader["Extract SeqExcHeader_t<br/>from exception object"]
    CheckSysExit{"typename ==<br/>'SystemExit'?"}
    Exit["exit(status)"]
    BuildOutput["Build error message<br/>• Captured output<br/>• Exception type and message<br/>• Source location"]
    CheckDebug{"SEQ_FLAG_DEBUG &&<br/>SEQ_FLAG_STANDALONE?"}
    FormatBT["Format backtrace frames<br/>makeBacktraceFrameString"]
    CheckStandalone{"SEQ_FLAG_STANDALONE?"}
    WriteStderr["fwrite to stderr<br/>abort()"]
    ThrowJIT["Construct JITError<br/>Call jitErrorCallback or throw"]
    
    Terminate --> GetHeader
    GetHeader --> CheckSysExit
    CheckSysExit -->|Yes| Exit
    CheckSysExit -->|No| BuildOutput
    BuildOutput --> CheckDebug
    CheckDebug -->|Yes| FormatBT
    CheckDebug -->|No| CheckStandalone
    FormatBT --> CheckStandalone
    CheckStandalone -->|Yes| WriteStderr
    CheckStandalone -->|No| ThrowJIT
```

**Sources:** [codon/runtime/exc.cpp:238-310]()

The termination handler:
1. Checks for `SystemExit` exception and calls `exit()` with the status code
2. Builds a formatted error message including:
   - Captured output (if `SEQ_FLAG_CAPTURE_OUTPUT`)
   - Exception type and message
   - Source location (function, file, line, column)
   - Backtrace (if debug mode and standalone)
3. For standalone binaries, writes to stderr and aborts
4. For JIT/library mode, constructs a `JITError` and calls the callback or throws

**Sources:** [codon/runtime/exc.cpp:238-310]()

## Exception Type Hierarchy

The Codon standard library defines a comprehensive exception hierarchy:

```mermaid
graph TB
    BaseExc["BaseException"]
    Exc["Exception"]
    SysExit["SystemExit"]
    
    NameErr["NameError"]
    OSErr["OSError"]
    IOErr["IOError"]
    ValErr["ValueError"]
    LookupErr["LookupError"]
    CErr["CError"]
    TypeErr["TypeError"]
    ArithErr["ArithmeticError"]
    AttrErr["AttributeError"]
    RuntimeErr["RuntimeError"]
    StopIter["StopIteration"]
    AssertErr["AssertionError"]
    EOFErr["EOFError"]
    StaticErr["StaticCompileError"]
    
    IdxErr["IndexError"]
    KeyErr["KeyError"]
    
    ZeroDiv["ZeroDivisionError"]
    Overflow["OverflowError"]
    
    NotImpl["NotImplementedError"]
    
    BaseExc --> Exc
    BaseExc --> SysExit
    
    Exc --> NameErr
    Exc --> OSErr
    Exc --> IOErr
    Exc --> ValErr
    Exc --> LookupErr
    Exc --> CErr
    Exc --> TypeErr
    Exc --> ArithErr
    Exc --> AttrErr
    Exc --> RuntimeErr
    Exc --> StopIter
    Exc --> AssertErr
    Exc --> EOFErr
    Exc --> StaticErr
    
    LookupErr --> IdxErr
    LookupErr --> KeyErr
    
    ArithErr --> ZeroDiv
    ArithErr --> Overflow
    
    RuntimeErr --> NotImpl
```

**Sources:** [stdlib/internal/types/error.codon:5-179]()

All exception types follow the `SeqExcHeader_t` layout with:
- `typename`: Exception class name as string
- `message`: Error message
- `func`, `file`, `line`, `col`: Source location information
- `python_type`: C object pointer for Python interop
- `cause`: Optional chained exception

The `BaseException` class includes a `_pytype` class variable that can be set to link Codon exceptions with Python exception types for seamless FFI integration.

**Sources:** [stdlib/internal/types/error.codon:5-42]()

## Platform-Specific Exception Handling

### Apple Silicon Workaround

On Apple Silicon, the runtime includes a workaround for LLVM issue #49036:

```mermaid
flowchart LR
    Init["seq_exc_init(flags)"]
    CheckPlatform{"Apple Silicon &&<br/>!STANDALONE?"}
    GetSymbol["dlsym<br/>__unw_add_find_dynamic_unwind_sections"]
    RegCallback["Register<br/>find_dynamic_unwind_sections"]
    FakeMachHeader["Returns fake_mach_header<br/>MH_MAGIC_64, CPU_TYPE_ARM64"]
    
    Init --> CheckPlatform
    CheckPlatform -->|Yes| GetSymbol
    CheckPlatform -->|No| Done["Continue"]
    GetSymbol --> RegCallback
    RegCallback --> FakeMachHeader
```

**Sources:** [codon/runtime/exc.cpp:160-170](), [codon/runtime/exc.cpp:17-58]()

For JIT compilation on Apple Silicon (ARM64 macOS), the runtime registers a callback that provides a minimal Mach-O header to the unwinder. This ensures exception unwinding works correctly for dynamically generated code.

**Sources:** [codon/runtime/exc.cpp:17-58](), [codon/runtime/exc.cpp:160-170]()

## Runtime Configuration

The runtime can be compiled with or without standard malloc by setting the `USE_STANDARD_MALLOC` macro:

| Mode | `USE_STANDARD_MALLOC` | Behavior |
|------|----------------------|----------|
| Normal | 0 (default) | Use Boehm GC for all allocations |
| Standard | 1 | Use `malloc/realloc/free` directly |

When using standard malloc, all GC-related operations become no-ops, and finalizer registration is disabled. This mode is primarily for debugging purposes.

**Sources:** [codon/runtime/lib.cpp:37](), [codon/runtime/lib.cpp:146-198]()

## OpenMP Integration

The runtime provides GC callbacks for OpenMP threads:

```mermaid
graph LR
    KMPCSet["__kmpc_set_gc_callbacks"]
    GetStackBase["GC_get_stack_base"]
    RegThread["GC_register_my_thread"]
    AddRoots["GC_add_roots"]
    DelRoots["GC_remove_roots"]
    
    KMPCSet --> GetStackBase
    KMPCSet --> RegThread
    KMPCSet --> AddRoots
    KMPCSet --> DelRoots
```

**Sources:** [codon/runtime/lib.cpp:40-57]()

During initialization, the runtime registers GC callbacks with the OpenMP runtime (via `__kmpc_set_gc_callbacks`). This ensures that:
- New OpenMP threads register themselves with the GC
- Thread-local roots are properly tracked
- The GC can scan all thread stacks

**Sources:** [codon/runtime/lib.cpp:40-57]()

---

# Page: Runtime Library

# Runtime Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/runtime/exc.cpp](codon/runtime/exc.cpp)
- [codon/runtime/lib.cpp](codon/runtime/lib.cpp)
- [codon/runtime/lib.h](codon/runtime/lib.h)
- [stdlib/internal/dlopen.codon](stdlib/internal/dlopen.codon)
- [stdlib/internal/types/error.codon](stdlib/internal/types/error.codon)

</details>



The Runtime Library (`libcodonrt.so`) provides essential C-level functions that support Codon program execution. This page documents the core runtime initialization, runtime flags, utility functions for time, string conversion, I/O, and threading primitives. For memory management details including the Boehm GC integration, see [Memory Management](#8.2). For exception handling implementation, see [Exception Handling](#8.3).

## Purpose and Scope

The runtime library is compiled as a shared library (`libcodonrt.so` on Linux, `libcodonrt.dylib` on macOS) that all Codon programs link against. It provides:

- Runtime initialization and configuration via flags
- Time and date utilities with nanosecond precision
- String conversion and formatting functions
- Standard I/O stream access and output capture
- Threading synchronization primitives (locks and recursive locks)
- Environment variable access
- Dynamic library loading utilities

The runtime is implemented in C++ and exposes a C ABI through functions prefixed with `seq_`. All runtime functions are declared with the `SEQ_FUNC` macro, which expands to `extern "C"` for C linkage.

**Sources:** [codon/runtime/lib.cpp:1-384](), [codon/runtime/lib.h:1-135]()

## Runtime Initialization

### Initialization Flow

```mermaid
flowchart TB
    Start["Program Entry Point"] --> seq_init["seq_init(flags)"]
    seq_init --> CheckMalloc{"USE_STANDARD_MALLOC?"}
    
    CheckMalloc -->|No| GCInit["GC_INIT()"]
    CheckMalloc -->|Yes| SkipGC["Skip GC initialization"]
    
    GCInit --> GCConfig["Configure GC"]
    GCConfig --> SetWarn["GC_set_warn_proc(GC_ignore_warn_proc)"]
    SetWarn --> AllowThreads["GC_allow_register_threads()"]
    AllowThreads --> OMPCallbacks["__kmpc_set_gc_callbacks(...)"]
    
    OMPCallbacks --> ExcInit["seq_exc_init(flags)"]
    SkipGC --> ExcInit
    
    ExcInit --> CheckStandalone{"flags & SEQ_FLAG_STANDALONE?"}
    CheckStandalone -->|Yes| BacktraceState["Initialize backtrace_state"]
    CheckStandalone -->|No| UnwindSetup["Setup dynamic unwind sections"]
    
    BacktraceState --> SaveFlags["seq_flags = flags"]
    UnwindSetup --> SaveFlags
    SaveFlags --> End["Runtime Ready"]
    
    style seq_init fill:#f9f9f9
    style GCInit fill:#f9f9f9
    style ExcInit fill:#f9f9f9
```

**Diagram: Runtime Initialization Sequence**

The `seq_init` function performs three main tasks: initializes the Boehm garbage collector (unless `USE_STANDARD_MALLOC` is defined), sets up exception handling infrastructure, and stores the runtime flags globally.

**Sources:** [codon/runtime/lib.cpp:51-62](), [codon/runtime/exc.cpp:160-170]()

### Runtime Flags

The runtime behavior is controlled by three compile-time and runtime flags stored in the global variable `seq_flags`:

| Flag | Value | Purpose |
|------|-------|---------|
| `SEQ_FLAG_DEBUG` | `1 << 0` | Enables debug mode, captures stack traces in exceptions |
| `SEQ_FLAG_CAPTURE_OUTPUT` | `1 << 1` | Redirects stdout/stderr writes to an internal buffer |
| `SEQ_FLAG_STANDALONE` | `1 << 2` | Indicates compilation as standalone binary (vs JIT/library) |

These flags are defined in [codon/runtime/lib.h:16-18]() and used throughout the runtime to enable conditional behavior:

```mermaid
graph LR
    subgraph "Flag Usage"
        Debug["SEQ_FLAG_DEBUG"] --> Backtrace["Capture stack traces"]
        Debug --> ExcInfo["Store exception details"]
        
        Capture["SEQ_FLAG_CAPTURE_OUTPUT"] --> Buffer["Redirect to ostringstream"]
        Capture --> GetOutput["getCapturedOutput()"]
        
        Standalone["SEQ_FLAG_STANDALONE"] --> BacktraceLib["Use backtrace_create_state"]
        Standalone --> NoJIT["Disable JIT features"]
    end
    
    style Debug fill:#f9f9f9
    style Capture fill:#f9f9f9
    style Standalone fill:#f9f9f9
```

**Diagram: Runtime Flag Effects**

**Sources:** [codon/runtime/lib.h:16-18](), [codon/runtime/lib.cpp:49-62](), [codon/runtime/exc.cpp:176-178](), [codon/runtime/exc.cpp:198-217](), [codon/runtime/exc.cpp:288-290]()

## Core Runtime Functions

### Time Functions

The runtime provides high-precision timing functions that return nanosecond timestamps as `seq_int_t` (64-bit signed integer):

```mermaid
graph TB
    subgraph "Time Function Hierarchy"
        seq_time["seq_time()"] --> SystemClock["std::chrono::system_clock"]
        seq_time_monotonic["seq_time_monotonic()"] --> SteadyClock["std::chrono::steady_clock"]
        seq_time_highres["seq_time_highres()"] --> HRClock["std::chrono::high_resolution_clock"]
        
        seq_localtime["seq_localtime(secs, output)"] --> LocalTimeR["localtime_r()"]
        seq_gmtime["seq_gmtime(secs, output)"] --> GMTimeR["gmtime_r()"]
        seq_mktime["seq_mktime(time)"] --> MkTime["mktime()"]
        
        seq_sleep["seq_sleep(secs)"] --> ThreadSleep["std::this_thread::sleep_for"]
    end
    
    SystemClock --> Nanos["Nanoseconds since epoch"]
    SteadyClock --> Nanos
    HRClock --> Nanos
    
    LocalTimeR --> SeqTime["seq_time_t struct"]
    GMTimeR --> SeqTime
    MkTime --> Timestamp["Unix timestamp"]
    
    style seq_time fill:#f9f9f9
    style seq_time_monotonic fill:#f9f9f9
    style seq_time_highres fill:#f9f9f9
```

**Diagram: Time Function Categories and Underlying Implementation**

The `seq_time_t` structure represents broken-down time with the following fields:

```c
struct seq_time_t {
  int16_t year;   // Years since 1900
  int16_t yday;   // Day of year [0-365]
  int8_t sec;     // Seconds [0-60]
  int8_t min;     // Minutes [0-59]
  int8_t hour;    // Hours [0-23]
  int8_t mday;    // Day of month [1-31]
  int8_t mon;     // Month [0-11]
  int8_t wday;    // Day of week [0-6]
  int8_t isdst;   // DST flag
};
```

**Sources:** [codon/runtime/lib.cpp:64-137](), [codon/runtime/lib.h:31-41](), [codon/runtime/lib.h:47-54]()

### String Conversion Functions

The runtime provides bidirectional string conversion for primitive types using the `fmt` library for formatting and `fast_float` for parsing:

```mermaid
graph TB
    subgraph "String Formatting Functions"
        seq_str_int["seq_str_int(n, format, error)"]
        seq_str_uint["seq_str_uint(n, format, error)"]
        seq_str_float["seq_str_float(f, format, error)"]
        seq_str_ptr["seq_str_ptr(p, format, error)"]
        seq_str_str["seq_str_str(s, format, error)"]
        
        seq_str_int --> fmt_conv_int["fmt_conv&lt;seq_int_t&gt;"]
        seq_str_uint --> fmt_conv_uint["fmt_conv&lt;uint64_t&gt;"]
        seq_str_float --> fmt_conv_float["fmt_conv&lt;double&gt;"]
        seq_str_ptr --> fmt_conv_ptr["fmt_conv(fmt::ptr(p))"]
        seq_str_str --> fmt_conv_str["fmt_conv(string)"]
        
        fmt_conv_int --> FmtLib["fmt::format()"]
        fmt_conv_uint --> FmtLib
        fmt_conv_float --> FmtLib
        fmt_conv_ptr --> FmtLib
        fmt_conv_str --> FmtLib
        
        FmtLib --> string_conv["string_conv(std::string)"]
        string_conv --> seq_alloc_atomic["seq_alloc_atomic(n)"]
        seq_alloc_atomic --> seq_str_t["seq_str_t {len, str}"]
    end
    
    subgraph "String Parsing Functions"
        seq_int_from_str["seq_int_from_str(s, e, base)"] --> fast_float_int["fast_float::from_chars()"]
        seq_float_from_str["seq_float_from_str(s, e)"] --> fast_float_float["fast_float::from_chars()"]
        
        fast_float_int --> ParsedInt["seq_int_t + error ptr"]
        fast_float_float --> ParsedFloat["double + error ptr"]
    end
    
    style FmtLib fill:#f9f9f9
    style fast_float_int fill:#f9f9f9
    style fast_float_float fill:#f9f9f9
```

**Diagram: String Conversion Function Flow**

The `seq_str_t` structure represents a string slice:

```c
struct seq_str_t {
  seq_int_t len;  // String length
  char *str;      // String data (not null-terminated)
};
```

All formatting functions accept an optional format string (using Python-style format specifiers) and return an error flag. Parsing functions return a pointer to the first character that could not be parsed.

**Sources:** [codon/runtime/lib.cpp:227-292](), [codon/runtime/lib.h:26-29](), [codon/runtime/lib.h:79-84]()

### I/O Functions

The runtime provides standard stream access and output functions with optional capture support:

```mermaid
graph TB
    subgraph "Standard Stream Access"
        seq_stdin["seq_stdin()"] --> StdIn["stdin"]
        seq_stdout["seq_stdout()"] --> StdOut["stdout"]
        seq_stderr["seq_stderr()"] --> StdErr["stderr"]
    end
    
    subgraph "Output Functions"
        seq_print["seq_print(str)"] --> seq_print_full["seq_print_full(str, stdout)"]
        
        seq_print_full --> CheckCapture{"seq_flags &<br/>SEQ_FLAG_CAPTURE_OUTPUT?"}
        CheckCapture -->|Yes| CheckStream{"fo == stdout<br/>|| fo == stderr?"}
        CheckCapture -->|No| DirectWrite["fwrite(str.str, str.len, fo)"]
        
        CheckStream -->|Yes| Capture["captureLock.lock()<br/>capture.write(str.str, str.len)<br/>captureLock.unlock()"]
        CheckStream -->|No| DirectWrite
    end
    
    subgraph "Capture API"
        getCapturedOutput["getCapturedOutput()"] --> ReturnCapture["return capture.str()"]
        ReturnCapture --> ClearCapture["capture.str('')"]
    end
    
    style seq_print_full fill:#f9f9f9
    style CheckCapture fill:#f9f9f9
```

**Diagram: I/O Functions and Output Capture Mechanism**

The output capture mechanism uses a thread-safe `std::ostringstream` to buffer output when `SEQ_FLAG_CAPTURE_OUTPUT` is set. This is primarily used for JIT execution where output needs to be captured and returned to the calling Python process.

**Sources:** [codon/runtime/lib.cpp:308-333](), [codon/runtime/lib.h:85-90]()

### Threading Primitives

The runtime provides lock types backed by C++ standard library mutexes:

```mermaid
graph LR
    subgraph "Lock Types"
        seq_lock_new["seq_lock_new()"] --> StdTimedMutex["std::timed_mutex"]
        seq_rlock_new["seq_rlock_new()"] --> StdRecursiveMutex["std::recursive_timed_mutex"]
        
        StdTimedMutex --> LockOps["seq_lock_acquire(lock, block, timeout)<br/>seq_lock_release(lock)"]
        StdRecursiveMutex --> RLockOps["seq_rlock_acquire(lock, block, timeout)<br/>seq_rlock_release(lock)"]
    end
    
    subgraph "Acquire Modes"
        LockOps --> CheckTimeout{"timeout < 0?"}
        CheckTimeout -->|Yes| CheckBlock{"block?"}
        CheckTimeout -->|No| TryLockFor["try_lock_for(duration)"]
        
        CheckBlock -->|Yes| Lock["lock()"]
        CheckBlock -->|No| TryLock["try_lock()"]
    end
    
    style seq_lock_new fill:#f9f9f9
    style seq_rlock_new fill:#f9f9f9
```

**Diagram: Threading Lock Types and Acquisition Strategies**

Both lock types support three acquisition modes:
1. **Blocking** (`block=true`, `timeout<0`): Calls `lock()`, waits indefinitely
2. **Non-blocking** (`block=false`, `timeout<0`): Calls `try_lock()`, returns immediately
3. **Timed** (`timeout>=0`): Calls `try_lock_for(timeout)`, waits up to timeout seconds

**Sources:** [codon/runtime/lib.cpp:339-384](), [codon/runtime/lib.h:92-97]()

### Environment and System Utilities

```mermaid
graph TB
    subgraph "System Information"
        seq_pid["seq_pid()"] --> GetPID["getpid()"]
        seq_env["seq_env()"] --> EnvP["environ (global)"]
    end
    
    subgraph "Error Handling"
        seq_check_errno["seq_check_errno()"] --> CheckErrno{"errno != 0?"}
        CheckErrno -->|Yes| StrError["strerror(errno)"]
        CheckErrno -->|No| NullStr["Return {0, nullptr}"]
        StrError --> AllocMsg["seq_alloc_atomic(msg.size())"]
        AllocMsg --> ReturnMsg["Return seq_str_t"]
    end
    
    style seq_pid fill:#f9f9f9
    style seq_env fill:#f9f9f9
    style seq_check_errno fill:#f9f9f9
```

**Diagram: System Utility Functions**

The `seq_check_errno` function is called after C library functions to convert `errno` into a Codon string. It returns an empty string if no error occurred.

**Sources:** [codon/runtime/lib.cpp:64](), [codon/runtime/lib.cpp:139-140](), [codon/runtime/lib.cpp:298-306](), [codon/runtime/lib.h:47](), [codon/runtime/lib.h:55-56]()

## Runtime Data Structures

The runtime uses several key data structures for interoperability between Codon and C:

| Structure | Purpose | Size | Fields |
|-----------|---------|------|--------|
| `seq_str_t` | String slice (non-owning) | 16 bytes | `len` (seq_int_t), `str` (char*) |
| `seq_time_t` | Broken-down time | 9 bytes | `year`, `mon`, `mday`, `hour`, `min`, `sec`, `wday`, `yday`, `isdst` |

### Type Aliases

The runtime defines platform-independent type aliases:

```c
typedef int64_t seq_int_t;  // Standard integer type
```

All integer values in Codon are represented as `seq_int_t` (64-bit signed) unless explicitly using smaller types.

**Sources:** [codon/runtime/lib.h:24-41]()

## Dynamic Library Loading

The standard library provides utilities for dynamic library loading through `dlopen`/`dlsym` wrappers:

```mermaid
graph TB
    subgraph "Dynamic Loading API"
        dlopen["dlopen(name, flag)"] --> c_dlopen["c_dlopen(name.c_str(), flag)"]
        c_dlopen --> CheckNull{"handle == cobj()?"}
        CheckNull -->|Yes| RaiseError["raise CError(dlerror())"]
        CheckNull -->|No| ReturnHandle["return handle"]
        
        dlsym["dlsym(lib, name, Fn)"] --> GetHandle{"isinstance(lib, str)?"}
        GetHandle -->|Yes| CallDlopen["dlopen(lib)"]
        GetHandle -->|No| UseHandle["use lib as handle"]
        CallDlopen --> c_dlsym["c_dlsym(handle, name.c_str())"]
        UseHandle --> c_dlsym
        c_dlsym --> CheckSymbol{"symbol == cobj()?"}
        CheckSymbol -->|Yes| RaiseError2["raise CError(dlerror())"]
        CheckSymbol -->|No| CastFn["return Fn(symbol)"]
        
        dlclose["dlclose(handle)"] --> c_dlclose["c_dlclose(handle)"]
        c_dlclose --> CheckResult{"result != 0?"}
        CheckResult -->|Yes| RaiseError3["raise CError(dlerror())"]
        CheckResult -->|No| Return["return"]
    end
    
    subgraph "Platform Constants"
        Constants["RTLD_LAZY = 1<br/>RTLD_NOW = 2<br/>RTLD_GLOBAL = 8 (macOS) | 256 (Linux)<br/>RTLD_LOCAL = 0 (macOS) | 256 (Linux)"]
    end
    
    style dlopen fill:#f9f9f9
    style dlsym fill:#f9f9f9
    style dlclose fill:#f9f9f9
```

**Diagram: Dynamic Library Loading Functions**

The `dlsym` function is generic and takes a type parameter `Fn` that represents the function signature. This allows type-safe dynamic function loading where the returned function pointer is automatically cast to the correct type.

**Sources:** [stdlib/internal/dlopen.codon:1-63]()

## OpenMP GC Integration

The runtime includes special support for OpenMP parallel regions via GC callback registration:

```mermaid
graph LR
    __kmpc_set_gc_callbacks["__kmpc_set_gc_callbacks(...)"] --> SetCallbacks["Register 4 callbacks"]
    
    SetCallbacks --> GCStackBase["GC_get_stack_base"]
    SetCallbacks --> GCRegisterThread["GC_register_my_thread"]
    SetCallbacks --> GCAddRoots["GC_add_roots"]
    SetCallbacks --> GCDelRoots["GC_remove_roots"]
    
    GCStackBase --> OMPThreadInit["Called when OpenMP thread starts"]
    GCRegisterThread --> OMPThreadInit
    GCAddRoots --> OMPThreadRoots["Called to register thread-local roots"]
    GCDelRoots --> OMPThreadRoots
    
    style __kmpc_set_gc_callbacks fill:#f9f9f9
```

**Diagram: OpenMP and GC Integration**

This integration ensures that threads created by OpenMP are properly registered with the Boehm GC and their thread-local storage is scanned for roots. The callbacks are defined at [codon/runtime/lib.cpp:40-45]() and registered during initialization at [codon/runtime/lib.cpp:56-57]().

**Sources:** [codon/runtime/lib.cpp:40-57]()

## Runtime Constants

The runtime defines several important constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `SEQ_EXCEPTION_CLASS` | `0x6f626a0073657100` | Magic number identifying Codon exceptions |
| `SEQ_FUNC` | `extern "C"` | Macro for C linkage on exported functions |
| `USE_STANDARD_MALLOC` | `0` | Compile-time flag to disable GC (for debugging) |

The `SEQ_EXCEPTION_CLASS` constant is used in the exception unwinding mechanism to distinguish Codon exceptions from other exceptions during stack unwinding (see [Exception Handling](#8.3) for details).

**Sources:** [codon/runtime/lib.h:20-22](), [codon/runtime/lib.cpp:37]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/runtime/exc.cpp](codon/runtime/exc.cpp)
- [codon/runtime/lib.cpp](codon/runtime/lib.cpp)
- [codon/runtime/lib.h](codon/runtime/lib.h)
- [stdlib/internal/dlopen.codon](stdlib/internal/dlopen.codon)
- [stdlib/internal/types/error.codon](stdlib/internal/types/error.codon)

</details>



This page documents the memory management system in Codon, with a focus on its garbage collection implementation, memory allocation functions, and root management features. For information about exception handling, which interacts closely with memory management, see [Exception Handling](#7.2).

## Overview

Codon uses the Boehm Garbage Collector (GC) for memory management, providing automatic memory management with minimal developer overhead. The memory management system offers both garbage-collected allocations and uncollectable memory regions, atomic memory allocations, and finalizer support.

```mermaid
flowchart TD
    subgraph "Memory Management System"
        GC["Boehm Garbage Collector"]
        Allocator["Memory Allocator"]
        RootMgmt["Root Management"]
        Finalizers["Finalizer Support"]
    end
    
    subgraph "Codon Runtime"
        ExcHandling["Exception Handling"]
        Threads["Threading Support"]
        IO["I/O Operations"]
    end
    
    subgraph "Codon Compiler"
        Compiler["Compiler Pipeline"]
        CodeGen["Code Generation"]
    end
    
    GC --- Allocator
    GC --- RootMgmt
    GC --- Finalizers
    
    Allocator --> ExcHandling
    RootMgmt --> Threads
    Allocator --> IO
    
    Compiler --> Allocator
    CodeGen --> GC
```

Sources: [codon/runtime/lib.cpp:24-27](), [codon/runtime/lib.cpp:154-232]()

## Memory Allocation Functions

Codon provides several memory allocation functions with different behaviors to support various use cases:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `seq_alloc` | Standard allocation with GC | `GC_MALLOC` |
| `seq_alloc_atomic` | Allocation for data without pointers | `GC_MALLOC_ATOMIC` |
| `seq_alloc_uncollectable` | Allocation for memory that should not be reclaimed | `GC_MALLOC_UNCOLLECTABLE` |
| `seq_alloc_atomic_uncollectable` | Uncollectable allocation without pointers | `GC_MALLOC_ATOMIC_UNCOLLECTABLE` |
| `seq_realloc` | Resize an existing allocation | `GC_REALLOC` |
| `seq_free` | Explicitly free memory | `GC_FREE` |

The implementation allows switching between garbage collection and standard malloc by toggling the `USE_STANDARD_MALLOC` macro, though the default is to use the garbage collector.

```mermaid
graph TD
    subgraph "seq_alloc_functions"
        seq_alloc["seq_alloc()"]
        seq_alloc_atomic["seq_alloc_atomic()"]
        seq_alloc_uncollectable["seq_alloc_uncollectable()"]
        seq_alloc_atomic_uncollectable["seq_alloc_atomic_uncollectable()"]
        seq_realloc["seq_realloc()"]
        seq_free["seq_free()"]
    end

    subgraph "Boehm GC Functions"
        GC_MALLOC["GC_MALLOC()"]
        GC_MALLOC_ATOMIC["GC_MALLOC_ATOMIC()"]
        GC_MALLOC_UNCOLLECTABLE["GC_MALLOC_UNCOLLECTABLE()"]
        GC_MALLOC_ATOMIC_UNCOLLECTABLE["GC_MALLOC_ATOMIC_UNCOLLECTABLE()"]
        GC_REALLOC["GC_REALLOC()"]
        GC_FREE["GC_FREE()"]
    end

    seq_alloc --> GC_MALLOC
    seq_alloc_atomic --> GC_MALLOC_ATOMIC
    seq_alloc_uncollectable --> GC_MALLOC_UNCOLLECTABLE
    seq_alloc_atomic_uncollectable --> GC_MALLOC_ATOMIC_UNCOLLECTABLE
    seq_realloc --> GC_REALLOC
    seq_free --> GC_FREE
```

Sources: [codon/runtime/lib.cpp:156-202](), [codon/runtime/lib.h:59-65]()

## Garbage Collection Initialization

The garbage collector is initialized during Codon runtime initialization. The `seq_init` function initializes the garbage collector, configures warning handling, and enables thread registration.

```mermaid
sequenceDiagram
    participant App as "Codon Application"
    participant Runtime as "Codon Runtime"
    participant GC as "Boehm GC"
    participant OpenMP as "OpenMP Support"
    
    App->>Runtime: Start application
    Runtime->>GC: GC_INIT()
    Runtime->>GC: GC_set_warn_proc()
    Runtime->>GC: GC_allow_register_threads()
    Runtime->>OpenMP: Register GC callbacks
    Note over Runtime,OpenMP: Sets up proper GC integration with OpenMP
```

Sources: [codon/runtime/lib.cpp:52-63](), [codon/runtime/lib.h:45]()

## Managing GC Roots

Codon provides several functions to manage garbage collection roots:

1. `seq_gc_add_roots`: Register a memory range as containing pointers to be tracked
2. `seq_gc_remove_roots`: Remove a previously registered memory range
3. `seq_gc_clear_roots`: Clear all registered root ranges
4. `seq_gc_exclude_static_roots`: Exclude specific static memory areas from root scanning

These functions allow fine-grained control over which memory regions are scanned during garbage collection, which can help optimize performance and control memory usage patterns.

Sources: [codon/runtime/lib.cpp:210-232](), [codon/runtime/lib.h:67-70]()

## Finalizer Support

Codon supports finalizers through the `seq_register_finalizer` function, which registers a callback to be invoked when an object is about to be garbage collected. The finalizer callback provides a mechanism for performing cleanup operations before an object is reclaimed.

```c
// Function signature
void seq_register_finalizer(void *p, void (*f)(void *obj, void *data));
```

The finalizer receives the object being finalized and can perform any necessary cleanup operations.

Sources: [codon/runtime/lib.cpp:204-208](), [codon/runtime/lib.h:65]()

## Memory Management in Exception Handling

Exception handling in Codon interacts closely with the memory management system. Exceptions are allocated using `seq_alloc` and are configured with finalizers to ensure proper cleanup when they are no longer needed.

```mermaid
flowchart TD
    subgraph "Exception Creation and Handling"
        seq_alloc_exc["seq_alloc_exc()"]
        seq_throw["seq_throw()"]
        seq_delete_exc["seq_delete_exc()"]
    end
    
    subgraph "Memory Management"
        seq_alloc["seq_alloc()"]
        seq_free["seq_free()"]
    end
    
    seq_alloc_exc --> seq_alloc
    seq_alloc_exc --> seq_throw
    seq_delete_exc --> seq_free
```

The exception handling system uses a custom exception structure (`OurBaseException_t`) that includes:
- Exception type information
- Exception object pointer
- Backtrace information (when debugging is enabled)
- Unwinding exception data

When an exception is thrown, it's allocated with the garbage collector, and when it's caught or the stack is unwound, the appropriate cleanup is performed.

Sources: [codon/runtime/exc.cpp:142-150](), [codon/runtime/exc.cpp:192-221](), [codon/runtime/exc.cpp:174-182]()

## Thread Safety

The memory management system in Codon is designed to be thread-safe. During initialization, the runtime calls `GC_allow_register_threads()` to enable garbage collection in a multi-threaded environment. Additionally, OpenMP integration is set up to ensure proper handling of GC operations across parallel regions.

Sources: [codon/runtime/lib.cpp:52-57]()

## Best Practices

When using Codon's memory management system, consider the following best practices:

1. **Use appropriate allocation functions**: Choose between regular and atomic allocations based on whether your data will contain pointers.

2. **Consider collection impact**: For temporary objects with large memory footprints, use uncollectable allocations and free them explicitly when no longer needed.

3. **Register finalizers when needed**: For resources that need cleanup beyond memory reclamation (file handles, network connections), use finalizers.

4. **Manage roots carefully**: Register roots only when necessary, and remove them when they're no longer needed to avoid memory leaks.

5. **Be cautious with explicit free**: While `seq_free` is available, it should be used judiciously since incorrect use can lead to issues with the garbage collector.

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/runtime/exc.cpp](codon/runtime/exc.cpp)
- [codon/runtime/lib.cpp](codon/runtime/lib.cpp)
- [codon/runtime/lib.h](codon/runtime/lib.h)
- [stdlib/bz2.codon](stdlib/bz2.codon)
- [stdlib/internal/builtin.codon](stdlib/internal/builtin.codon)
- [stdlib/internal/c_stubs.codon](stdlib/internal/c_stubs.codon)
- [stdlib/internal/dlopen.codon](stdlib/internal/dlopen.codon)
- [stdlib/internal/file.codon](stdlib/internal/file.codon)
- [stdlib/internal/python.codon](stdlib/internal/python.codon)
- [stdlib/internal/types/error.codon](stdlib/internal/types/error.codon)
- [test/core/bltin.codon](test/core/bltin.codon)

</details>



This document describes the exception handling system in Codon. It covers the runtime mechanisms that enable the creation, throwing, and catching of exceptions, as well as how stack unwinding works during exception propagation. For information about the type system aspects of exceptions, see [Type System](#3.3).

## Overview

Codon implements a custom exception handling mechanism that integrates with the standard C++ unwinding facilities. The system provides:

1. Creation and throwing of exception objects
2. Stack unwinding using DWARF-based unwinder
3. Exception backtrace collection (in debug mode)
4. Integration with both standalone execution and JIT compilation modes

The exception handling system is a critical part of the runtime that enables Codon programs to use Python-like try/except/finally patterns with robust error reporting.

```mermaid
flowchart TD
    subgraph "Exception Flow"
        throw["seq_throw()"] --> unwind["_Unwind_RaiseException()"]
        unwind --> personality["seq_personality()"]
        personality --> handleLSDA["handleLsda()"]
        handleLSDA --> match{"Exception Matched?"}
        match -->|"Yes"| landing["Landing Pad"]
        match -->|"No"| continue["Continue Unwinding"]
        continue --> terminate["seq_terminate()"]
    end
    
    subgraph "Exception Creation"
        alloc["seq_alloc_exc()"] --> excObj["OurBaseException_t"]
        excObj --> unwindObj["_Unwind_Exception"]
        excObj --> backtrace["Backtrace (Debug Mode)"]
    end
```

Sources: [codon/runtime/exc.cpp:150-220](), [codon/runtime/exc.cpp:314-318](), [codon/runtime/lib.h:73-78]()

## Exception Structure

Codon exceptions are organized in a layered structure that allows for integration with the C++ unwinding mechanism while maintaining rich information about the exception.

### Runtime Exception Structure

```mermaid
classDiagram
    class "_Unwind_Exception" {
        uint64_t exception_class
        _Unwind_Exception_Cleanup_Fn exception_cleanup
    }
    
    class "OurBaseException_t" {
        OurExceptionType_t type
        void* obj
        Backtrace bt
        _Unwind_Exception unwindException
    }
    
    class "OurExceptionType_t" {
        int type
    }
    
    class "SeqExcHeader_t" {
        seq_str_t type
        seq_str_t msg
        seq_str_t func
        seq_str_t file
        seq_int_t line
        seq_int_t col
        void* python_type
        void* cause
    }
    
    class "Backtrace" {
        BacktraceFrame* frames
        size_t count
    }
    
    class "BacktraceFrame" {
        char* function
        char* filename
        uintptr_t pc
        int32_t lineno
    }
    
    "OurBaseException_t" *-- "_Unwind_Exception"
    "OurBaseException_t" *-- "OurExceptionType_t"
    "OurBaseException_t" *-- "Backtrace"
    "OurBaseException_t" --> "SeqExcHeader_t"
    "Backtrace" o-- "BacktraceFrame"
```

Sources: [codon/runtime/exc.cpp:60-106](), [codon/runtime/exc.cpp:136-160]()

Key components of the runtime exception structure:

1. **`_Unwind_Exception`**: The standard C++ unwinding structure that interfaces with libunwind
2. **`OurBaseException_t`**: Codon's main exception container that includes type information and backtrace data
3. **`OurExceptionType_t`**: Stores the integer type ID used for type matching during unwinding
4. **`SeqExcHeader_t`**: Contains detailed information about the exception including message, file, line, and optional chained cause
5. **`Backtrace`**: Stores stack trace information when `SEQ_FLAG_DEBUG` is set
6. **`BacktraceFrame`**: Individual frame containing function name, filename, program counter, and line number

The `exception_class` field in `_Unwind_Exception` is set to `SEQ_EXCEPTION_CLASS` (0x6f626a0073657100) to identify Codon exceptions during unwinding. The `obj` field in `OurBaseException_t` points to the actual exception instance, which always begins with a `SeqExcHeader_t` followed by exception-specific data.

Sources: [codon/runtime/lib.h:20](), [codon/runtime/exc.cpp:196-197]()

### Codon Exception Type Hierarchy

The Codon standard library defines a hierarchy of exception types that mirror Python's exception system:

```mermaid
classDiagram
    class "BaseException" {
        str typename
        str message
        str func
        str file
        int line
        int col
        cobj python_type
        Optional~BaseException~ cause
        +__str__() str
        +__repr__() str
        +__cause__ property
    }
    
    class "Exception" {
        <<Static~BaseException~>>
    }
    
    class "SystemExit" {
        <<Static~BaseException~>>
        int _status
        +status property
    }
    
    class "ArithmeticError" {
        <<Static~Exception~>>
    }
    
    class "LookupError" {
        <<Static~Exception~>>
    }
    
    class "RuntimeError" {
        <<Static~Exception~>>
    }
    
    "BaseException" <|-- "Exception"
    "BaseException" <|-- "SystemExit"
    "Exception" <|-- "ArithmeticError"
    "Exception" <|-- "LookupError"
    "Exception" <|-- "RuntimeError"
    "Exception" <|-- "ValueError"
    "Exception" <|-- "TypeError"
    "Exception" <|-- "NameError"
    "Exception" <|-- "OSError"
    "Exception" <|-- "IOError"
    "Exception" <|-- "StopIteration"
    "Exception" <|-- "AssertionError"
    "Exception" <|-- "EOFError"
    "ArithmeticError" <|-- "ZeroDivisionError"
    "ArithmeticError" <|-- "OverflowError"
    "LookupError" <|-- "IndexError"
    "LookupError" <|-- "KeyError"
    "RuntimeError" <|-- "NotImplementedError"
    "Exception" <|-- "AttributeError"
```

Sources: [stdlib/internal/types/error.codon:5-179]()

Each exception class:
- Inherits from `BaseException` (directly or through `Exception`)
- Uses `Static[T]` to enable efficient inheritance without vtables
- Includes a `_pytype` class variable for Python interoperability
- Stores metadata in the `SeqExcHeader_t` structure at runtime

The `BaseException` structure in Codon code must match the `SeqExcHeader_t` structure in the runtime, as noted in the comment at [stdlib/internal/types/error.codon:3-4]().

| Exception Type | Purpose |
|---------------|---------|
| `BaseException` | Root of exception hierarchy |
| `Exception` | Base for user-catchable exceptions |
| `SystemExit` | Program termination with exit code |
| `ValueError` | Invalid value/argument |
| `TypeError` | Type mismatch or invalid operation |
| `IndexError` | Sequence index out of range |
| `KeyError` | Dictionary key not found |
| `IOError` | I/O operation failure |
| `ZeroDivisionError` | Division by zero |
| `StopIteration` | Generator/iterator exhausted |
| `AssertionError` | Assertion failed |

Sources: [stdlib/internal/types/error.codon:5-179]()

## Exception Creation and Throwing

### Creation

Exceptions are created using the `seq_alloc_exc` function, which allocates and initializes an exception object.

```mermaid
sequenceDiagram
    participant Code as "Codon Code"
    participant Alloc as "seq_alloc_exc()"
    participant GC as "GC_MALLOC()"
    participant BT as "backtrace_full()"
    
    Code->>Alloc: Create exception(type, obj)
    Alloc->>GC: Allocate memory
    
    alt Debug Mode
        Alloc->>BT: Collect backtrace
        BT-->>Alloc: Return frames
    end
    
    Alloc-->>Code: Return exception pointer
```

Sources: [codon/runtime/exc.cpp:192-221](), [codon/runtime/lib.h:72]()

The `seq_alloc_exc` function:
1. Allocates memory for the exception structure
2. Sets the exception type and object
3. Initializes the `_Unwind_Exception` with the Codon exception class
4. Collects backtrace information if in debug mode
5. Returns a pointer to the `_Unwind_Exception` structure

### Throwing

Exceptions are thrown using the `seq_throw` function:

```mermaid
flowchart TD
    throw["seq_throw()"] --> raise["_Unwind_RaiseException()"]
    
    raise -->|"Normal unwinding"| catch["Exception caught"]
    raise -->|"Unwinding failed"| terminate["seq_terminate()"]
    
    terminate --> printError["Format error message"]
    terminate -->|"Standalone mode"| abort["abort()"]
    terminate -->|"JIT mode"| jitError["Throw JITError"]
```

Sources: [codon/runtime/exc.cpp:314-318](), [codon/runtime/exc.cpp:240-312]()

When `seq_throw` is called, it:
1. Invokes `_Unwind_RaiseException` to start the unwinding process
2. If unwinding fails (no handler found), calls `seq_terminate` to:
   - Format an error message including backtrace if available
   - In standalone mode: Print the error and abort
   - In JIT mode: Generate a `JITError` for the Python host

## Unwinding Mechanism

Codon uses a custom personality function (`seq_personality`) and DWARF-based unwinding to implement exception handling.

```mermaid
flowchart TD
    unwind["_Unwind_RaiseException()"] --> search["Search Phase"]
    search --> personality["seq_personality()"]
    personality --> handleLSDA["handleLsda()"]
    handleLSDA --> readLSDA["Parse LSDA data"]
    readLSDA --> findCallSite["Find matching call site"]
    findCallSite --> handleAction["handleActionValue()"]
    handleAction --> match{"Type match?"}
    
    match -->|"Yes (search)"| foundHandler["_URC_HANDLER_FOUND"]
    match -->|"Yes (cleanup)"| installContext["_URC_INSTALL_CONTEXT"]
    match -->|"No"| continueUnwind["_URC_CONTINUE_UNWIND"]
    
    search --> cleanup["Cleanup Phase"]
    cleanup --> personality2["seq_personality()"]
    personality2 --> setRegisters["Set exception registers"]
    setRegisters --> landingPad["Jump to landing pad"]
```

Sources: [codon/runtime/exc.cpp:319-618]()

The unwinding process:

1. **Search Phase**: 
   - The unwinder walks through stack frames looking for handlers
   - `seq_personality` is called for each frame
   - It parses the Language Specific Data Area (LSDA) to find matching handlers
   - If a match is found, it returns `_URC_HANDLER_FOUND`

2. **Cleanup Phase**:
   - The unwinder walks back through the frames to execute cleanup code and handlers
   - `seq_personality` is called again to set up registers and jump to landing pads
   - It returns `_URC_INSTALL_CONTEXT` to transfer control to the landing pad

3. **Landing Pads**:
   - Generated by the compiler to handle exceptions or cleanup resources
   - Receive the exception object and action value in registers

## Debug Support

Codon's exception handling system includes robust debugging capabilities:

1. **Backtrace Collection**: When in debug mode, `seq_alloc_exc` collects a backtrace when an exception is created
2. **Error Formatting**: `seq_terminate` formats detailed error messages with:
   - Exception type and message
   - Source location (function, file, line, column)
   - Backtrace (in debug mode with standalone builds)
3. **JIT Integration**: In JIT mode, exceptions are converted to `JITError` objects with backtrace information

### Backtrace Generation

```mermaid
flowchart LR
    subgraph "Debug Mode"
        alloc["seq_alloc_exc()"] --> checkDebug{"SEQ_FLAG_DEBUG set?"}
        checkDebug -->|"Yes"| checkStandalone{"Standalone mode?"}
        
        checkStandalone -->|"Yes"| fullBT["backtrace_full()"]
        checkStandalone -->|"No"| simpleBT["backtrace_simple()"]
        
        fullBT --> storeBT["Store in exception"]
        simpleBT --> storeBT
    end
```

Sources: [codon/runtime/exc.cpp:192-220](), [codon/runtime/exc.cpp:65-106]()

## Integration with Codon

The exception handling system is initialized during Codon's runtime initialization and integrates with other runtime components.

```mermaid
flowchart TD
    init["seq_init()"] --> excInit["seq_exc_init()"]
    
    subgraph "Exception Handling"
        excInit --> macSetup["Setup Apple Silicon support (if needed)"]
    end
    
    subgraph "System Integration"
        init --> gcInit["GC_INIT()"]
        init --> flagsSet["Set seq_flags"]
    end
    
    usage["User Code"] --> throw["seq_throw()"]
    throw --> unwind["Unwinding"]
    unwind --> catch["Exception Handler"]
    unwind --> terminate["seq_terminate()"]
```

Sources: [codon/runtime/lib.cpp:51-62](), [codon/runtime/exc.cpp:160-170]()

### Standalone vs JIT Mode

The exception handling system behaves differently based on the mode:

| Feature | Standalone Mode | JIT Mode |
|---------|----------------|----------|
| Exception termination | Prints to stderr and calls `abort()` | Throws a `JITError` to Python |
| Backtrace collection | Uses `backtrace_full()` with symbolic info | Uses `backtrace_simple()` |
| Error reporting | Terminal with ANSI colors | `JITError` object with structured data |
| Exit handling | `SystemExit` calls `exit()` directly | `SystemExit` converted to `JITError` |

Sources: [codon/runtime/exc.cpp:238-310](), [codon/runtime/lib.h:101-123]()

The behavior is controlled by runtime flags:
- `SEQ_FLAG_STANDALONE`: Set for standalone binaries
- `SEQ_FLAG_DEBUG`: Enables backtrace collection
- `SEQ_FLAG_CAPTURE_OUTPUT`: Captures stdout/stderr for JIT mode

Sources: [codon/runtime/lib.h:16-18]()

### Python Exception Integration

When using Python interoperability, Codon provides bidirectional exception handling:

```mermaid
flowchart TD
    subgraph "Python to Codon"
        pyCall["Python function call"] --> pyExc{"Exception raised?"}
        pyExc -->|"Yes"| pyFetch["PyErr_Fetch()"]
        pyFetch --> pyNorm["PyErr_NormalizeException()"]
        pyNorm --> codonExc["Raise Codon exception"]
    end
    
    subgraph "Codon to Python"
        codonCall["Codon function call"] --> codonExc2{"Exception raised?"}
        codonExc2 -->|"Yes"| pySet["PyErr_SetString()"]
        pySet --> pyReturn["Return NULL"]
    end
```

Sources: [stdlib/internal/python.codon:113-115](), [stdlib/internal/python.codon:591-610]()

The Python interop module maintains mappings between Codon and Python exception types through the `PyExc_*` global variables:

| Codon Exception | Python Exception |
|----------------|------------------|
| `BaseException` | `PyExc_BaseException` |
| `Exception` | `PyExc_Exception` |
| `ValueError` | `PyExc_ValueError` |
| `TypeError` | `PyExc_TypeError` |
| `IndexError` | `PyExc_IndexError` |
| `KeyError` | `PyExc_KeyError` |
| `OSError` | `PyExc_OSError` |
| `ZeroDivisionError` | `PyExc_ZeroDivisionError` |
| `RuntimeError` | `PyExc_RuntimeError` |
| `StopIteration` | `PyExc_StopIteration` |

Each Codon exception type stores a `python_type` field that points to the corresponding Python exception type object when Python interop is initialized. This enables proper exception type matching when crossing the Codon/Python boundary.

Sources: [stdlib/internal/python.codon:145-165](), [stdlib/internal/python.codon:454-473](), [stdlib/internal/types/error.codon:6](), [stdlib/internal/types/error.codon:23]()

## Special Case: Apple Silicon

Codon includes special handling for Apple Silicon (ARM64) platforms to work around limitations in the unwinding libraries:

```mermaid
flowchart LR
    excInit["seq_exc_init()"] --> isMac{"Is Apple Silicon?"}
    isMac -->|"Yes"| isStandalone{"Is Standalone?"}
    isStandalone -->|"No"| register["Register dynamic unwinder"]
    isStandalone -->|"Yes"| skip["Skip special handling"]
    isMac -->|"No"| skip
```

Sources: [codon/runtime/exc.cpp:17-61](), [codon/runtime/exc.cpp:162-172]()

The special handling involves:
1. Detecting if running on Apple Silicon
2. If not in standalone mode, registering a custom unwinding section finder
3. Setting up a minimal Mach-O header for JIT-compiled code

This ensures that exception handling works correctly on Apple Silicon Macs when running in JIT mode.

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdlib/bz2.codon](stdlib/bz2.codon)
- [stdlib/cmath.codon](stdlib/cmath.codon)
- [stdlib/internal/__init_test__.codon](stdlib/internal/__init_test__.codon)
- [stdlib/internal/builtin.codon](stdlib/internal/builtin.codon)
- [stdlib/internal/c_stubs.codon](stdlib/internal/c_stubs.codon)
- [stdlib/internal/file.codon](stdlib/internal/file.codon)
- [stdlib/internal/python.codon](stdlib/internal/python.codon)
- [stdlib/internal/types/array.codon](stdlib/internal/types/array.codon)
- [stdlib/internal/types/byte.codon](stdlib/internal/types/byte.codon)
- [stdlib/internal/types/complex.codon](stdlib/internal/types/complex.codon)
- [stdlib/internal/types/float.codon](stdlib/internal/types/float.codon)
- [stdlib/internal/types/int.codon](stdlib/internal/types/int.codon)
- [stdlib/internal/types/intn.codon](stdlib/internal/types/intn.codon)
- [stdlib/internal/types/ptr.codon](stdlib/internal/types/ptr.codon)
- [test/core/arithmetic.codon](test/core/arithmetic.codon)
- [test/core/bltin.codon](test/core/bltin.codon)
- [test/stdlib/cmath_test.codon](test/stdlib/cmath_test.codon)
- [test/stdlib/cmath_testcases.txt](test/stdlib/cmath_testcases.txt)

</details>



The Codon Standard Library provides a comprehensive set of built-in types, functions, and modules that form the core foundation of any Codon program. This document covers the fundamental components of the standard library, including built-in types (numeric, container, etc.), built-in functions, and utility modules.

For information about Python interoperability features, see [Python Interoperability](#8.4).

## Standard Library Organization

The following diagram illustrates the main components of the Codon Standard Library and their relationships:

```mermaid
graph TD
    StdLib["Standard Library"] --> BuiltinTypes["Built-in Types"]
    StdLib --> BuiltinFuncs["Built-in Functions"]
    StdLib --> Modules["Modules"]
    
    BuiltinTypes --> NumericTypes["Numeric Types"]
    BuiltinTypes --> ContainerTypes["Container Types"]
    BuiltinTypes --> StringType["String Type (str)"]
    BuiltinTypes --> ErrorTypes["Error Types"]
    
    NumericTypes --> Int["int"]
    NumericTypes --> Float["float/float32/float16/bfloat16"]
    NumericTypes --> Complex["complex/complex64"]
    NumericTypes --> Bool["bool"]
    NumericTypes --> Byte["byte"]
    
    ContainerTypes --> List["List[T]"]
    ContainerTypes --> Dict["Dict[K,V]"]
    ContainerTypes --> Set["Set[T]"]
    ContainerTypes --> Tuple["Tuple"]
    ContainerTypes --> Generator["Generator[T]"]
    ContainerTypes --> Optional["Optional[T]"]
    ContainerTypes --> Slice["Slice"]
    ContainerTypes --> Range["Range"]
    
    BuiltinFuncs --> IOFuncs["I/O Functions"]
    BuiltinFuncs --> MathFuncs["Math Functions"]
    BuiltinFuncs --> IterFuncs["Iterator Functions"]
    BuiltinFuncs --> ConvFuncs["Conversion Functions"]
    
    IOFuncs --> Print["print()"]
    IOFuncs --> Input["input()"]
    
    MathFuncs --> Min["min()"]
    MathFuncs --> Max["max()"]
    MathFuncs --> Sum["sum()"]
    MathFuncs --> Abs["abs()"]
    MathFuncs --> Pow["pow()"]
    MathFuncs --> Round["round()"]
    
    IterFuncs --> Map["map()"]
    IterFuncs --> Filter["filter()"]
    IterFuncs --> Zip["zip()"]
    IterFuncs --> Enumerate["enumerate()"]
    IterFuncs --> Reversed["reversed()"]
    
    ConvFuncs --> IntConv["int()"]
    ConvFuncs --> FloatConv["float()"]
    ConvFuncs --> StrConv["str()"]
    ConvFuncs --> ComplexConv["complex()"]
    ConvFuncs --> Repr["repr()"]
    
    Modules --> TimeModule["time"]
    Modules --> MathModule["math"]
    Modules --> CMathModule["cmath"]
```

Sources: [stdlib/internal/__init_test__.codon:1-15](), [stdlib/internal/builtin.codon:1-30]()

## Source Code Organization

The standard library source files are organized as follows:

```mermaid
graph TD
    stdlib["stdlib/"] --> internalDir["internal/"]
    stdlib --> timeModule["time.codon"]
    
    internalDir --> builtinFile["builtin.codon"]
    internalDir --> cStubsFile["c_stubs.codon"]
    internalDir --> typesDir["types/"]
    
    typesDir --> complexFile["complex.codon"]
    typesDir --> intFile["int.codon"]
    typesDir --> floatFile["float.codon"]
    typesDir --> strFile["str.codon"]
    typesDir --> collectionsDir["collections/"]
    
    collectionsDir --> listFile["list.codon"]
    collectionsDir --> dictFile["dict.codon"]
    collectionsDir --> setFile["set.codon"]
    
    builtinFile --> objectClass["object class"]
    builtinFile --> printFunc["print function"]
    builtinFile --> inputFunc["input function"]
    builtinFile --> minMaxFunc["min/max functions"]
    builtinFile --> sumFunc["sum function"]
    builtinFile --> mapFunc["map function"]
    builtinFile --> filterFunc["filter function"]
    
    complexFile --> complexClass["complex class"]
    complexFile --> complex64Class["complex64 class"]
    
    timeModule --> timeFunc["time function"]
    timeModule --> sleepFunc["sleep function"]
    timeModule --> structTimeClass["struct_time class"]
```

Sources: [stdlib/internal/__init_test__.codon:1-154]()

## Built-in Types

Codon's type system is hierarchical, with all types ultimately deriving from `object`. The following diagram shows the main built-in types:

```mermaid
graph TD
    Object["object"] --> NumericTypes["Numeric Types"]
    Object --> ContainerTypes["Container Types"]
    Object --> StringType["str"]
    Object --> ErrorTypes["Exception Types"]
    
    NumericTypes --> Int["int"]
    NumericTypes --> Float["float"]
    NumericTypes --> Complex["complex"]
    NumericTypes --> Bool["bool"]
    NumericTypes --> Byte["byte"]
    
    Float --> Float32["float32"]
    Float --> Float16["float16"]
    Float --> BFloat16["bfloat16"]
    
    Complex --> Complex64["complex64"]
    
    ContainerTypes --> List["List[T]"]
    ContainerTypes --> Dict["Dict[K,V]"]
    ContainerTypes --> Set["Set[T]"]
    ContainerTypes --> Tuple["Tuple"]
    ContainerTypes --> Generator["Generator[T]"]
    ContainerTypes --> Optional["Optional[T]"]
    ContainerTypes --> Slice["Slice"]
    ContainerTypes --> Range["Range"]
    
    ErrorTypes --> ValueError["ValueError"]
    ErrorTypes --> TypeError["TypeError"]
    ErrorTypes --> KeyError["KeyError"]
    ErrorTypes --> IndexError["IndexError"]
```

Sources: [stdlib/internal/__init_test__.codon:5-22]()

### Numeric Types

#### `int`

The `int` type represents integer values and supports arithmetic operations, bitwise operations, and comparisons. Methods are provided for string conversion with various bases.

Key features:
- Methods for conversion to/from strings with various bases (decimal, binary, octal, hex)
- Support for standard arithmetic and bitwise operations
- Automatic overflow checking

```python
# Converting strings to integers with different bases
int("42")      # 42 (decimal)
int("0b101", 2)  # 5 (binary)
int("0o77", 8)   # 63 (octal)
int("0xFF", 16)  # 255 (hexadecimal)
```

Sources: [stdlib/internal/builtin.codon:403-489]()

#### `float` and `float32`

The `float` type represents double-precision floating-point numbers, while `float32` represents single-precision floating-point numbers.

Key features:
- Methods for conversion to/from strings
- Support for mathematical operations
- Special values (infinity, NaN)

```python
# Converting strings to floats
float("3.14159")  # 3.14159
float("inf")      # infinity
float("-inf")     # negative infinity
float("nan")      # Not a Number
```

Sources: [stdlib/internal/builtin.codon:491-503]()

#### `complex` and `complex64`

The `complex` type represents complex numbers with real and imaginary parts. The `complex64` type is a 32-bit variant that uses `float32` for its components.

```python
@tuple
class complex:
    real: float
    imag: float
    
    # Methods for creating, manipulating, and converting complex numbers
```

Key features:
- Arithmetic operations: addition, subtraction, multiplication, division, exponentiation
- Special methods: `conjugate()`, polar form conversion
- String conversion and representation

```python
# Creating complex numbers
z1 = complex(3, 4)      # 3+4j
z2 = 2 + 3j             # 2+3j

# Arithmetic operations
z3 = z1 + z2            # 5+7j
z4 = z1 * z2            # -6+17j

# Getting properties
abs_z1 = abs(z1)        # 5.0
conjugate_z1 = z1.conjugate()  # 3-4j
```

Sources: [stdlib/internal/types/complex.codon:9-288](), [stdlib/internal/types/complex.codon:336-764]()

### Container Types

Codon provides various container types for storing and manipulating collections of objects:

- `List[T]`: A dynamic array that can store elements of type T
- `Dict[K, V]`: A key-value mapping where keys are of type K and values are of type V
- `Set[T]`: A collection of unique elements of type T
- `Tuple`: A fixed-size collection of heterogeneous elements
- `Generator[T]`: An iterator that yields values of type T
- `Optional[T]`: Represents a value that may be of type T or None
- `Slice`: Represents a slice of a sequence (start:stop:step)
- `Range`: Represents a range of integers

Sources: [stdlib/internal/__init_test__.codon:37-91]()

## Built-in Functions

### I/O Functions

#### `print()`

Prints objects to the text stream with options for separation, ending, and destination.

```python
def print(*args, sep: str = " ", end: str = "\n", file=_stdout, flush: bool = False):
    """Print args to the text stream file."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:18-35]()

#### `input()`

Reads a line from the input stream, optionally displaying a prompt.

```python
def input(prompt: str = ""):
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:37-57]()

### Mathematical Functions

#### `min()` and `max()`

Returns the minimum or maximum value from an iterable or multiple arguments.

```python
def min(*args, key=None, default=None):
    """Return the smallest item in an iterable or the smallest of multiple arguments."""
    # Implementation details...

def max(*args, key=None, default=None):
    """Return the largest item in an iterable or the largest of multiple arguments."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:64-146]()

#### `sum()`

Returns the sum of elements of an iterable.

```python
def sum(x, start=0):
    """Return the sum of the items added together from x"""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:310-329]()

#### `abs()`

Returns the absolute value of a number.

```python
def abs(x):
    """Return the absolute value of x"""
    return x.__abs__()
```

Sources: [stdlib/internal/builtin.codon:160-164]()

#### `pow()`

Returns the power of a number.

```python
def pow(base: float, exp: float):
    """Return base raised to the power of exp."""
    return base ** exp

@overload
def pow(base: int, exp: int, mod: Optional[int] = None):
    """
    Return base raised to the power of exp, optionally modulo mod.
    If mod is present, return (base ** exp) % mod.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:380-401]()

### Iterator Functions

#### `map()`

Applies a function to each item in an iterable or multiple iterables.

```python
def map(f, *args):
    """Applies a function on all elements in the iterables and returns a map object."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:255-266]()

#### `filter()`

Filters elements from an iterable based on a function.

```python
def filter(f: Callable[[T], bool], x: Generator[T], T: type) -> Generator[T]:
    """Returns all elements from the iterable x that are filtered by f."""
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:247-253]()

#### `zip()`

Aggregates elements from multiple iterables.

```python
def zip(*args):
    """
    Returns a zip object, which is an iterator of tuples
    that aggregates elements based on the iterables passed.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:228-245]()

#### `enumerate()`

Returns an iterator of tuples containing indices and values.

```python
def enumerate(x, start: int = 0):
    """
    Creates a tuple containing a count (from start which defaults
    to 0) and the values obtained from iterating over x.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:268-276]()

#### `reversed()`

Returns an iterator that accesses elements in reverse order.

```python
def reversed(x):
    """
    Return an iterator that accesses x in the reverse order.
    """
    # Implementation details...
```

Sources: [stdlib/internal/builtin.codon:290-300]()

### Conversion and Utility Functions

Codon provides various utility functions for type conversion and other common operations:

- `int()`: Converts a value to an integer
- `float()`: Converts a value to a float
- `str()`: Converts a value to a string
- `complex()`: Converts a value to a complex number
- `repr()`: Returns a string representation of an object
- `len()`: Returns the length of an object
- `hash()`: Returns the hash value of an object
- `id()`: Returns the identity of an object
- `type()`: Returns the type of an object

Sources: [stdlib/internal/builtin.codon:10-14](), [stdlib/internal/builtin.codon:148-170](), [stdlib/internal/builtin.codon:331-379]()

## Time Module

The `time` module provides functions for handling time-related operations.

```python
def time() -> float:
    """Returns the current time as a floating-point number of seconds since the epoch."""
    return _C.seq_time() / 1e9

def sleep(secs: float):
    """Suspends execution for the specified number of seconds."""
    if secs < 0:
        raise ValueError("sleep length must be non-negative")
    _C.seq_sleep(secs)

@tuple
class struct_time:
    """Represents a time as a named tuple with various components."""
    # Fields and methods...

def localtime(secs: int = -1) -> struct_time:
    """Converts a time expressed in seconds since the epoch to a struct_time in local time."""
    # Implementation details...

def gmtime(secs: int = -1) -> struct_time:
    """Converts a time expressed in seconds since the epoch to a struct_time in UTC."""
    # Implementation details...

def mktime(t) -> int:
    """Converts a struct_time to seconds since the epoch."""
    # Implementation details...
```

The module also includes utility classes like `TimeInterval` for measuring elapsed time:

```python
class TimeInterval:
    """
    Utility class for timing Codon code.
    Can be used as a context manager or manually.
    """
    # Implementation details...
```

Sources: [stdlib/time.codon:1-269]()

## Complex Number Support

Complex numbers deserve special mention as they are fully implemented with support for all mathematical operations. The standard library offers two complex number types:

1. `complex` - Uses 64-bit double-precision floats for real and imaginary parts
2. `complex64` - Uses 32-bit single-precision floats for real and imaginary parts

### Complex Number Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| Creation | Create complex numbers | `z = complex(3, 4)` or `z = 3 + 4j` |
| Addition | Add complex numbers | `z1 + z2` |
| Subtraction | Subtract complex numbers | `z1 - z2` |
| Multiplication | Multiply complex numbers | `z1 * z2` |
| Division | Divide complex numbers | `z1 / z2` |
| Exponentiation | Raise complex to a power | `z ** 2` or `z ** z2` |
| Absolute Value | Get magnitude | `abs(z)` |
| Conjugate | Get complex conjugate | `z.conjugate()` |
| Boolean Conversion | Test if non-zero | `bool(z)` |

Complex numbers also support mixed operations with `int` and `float` types, and provide proper string representation.

Sources: [stdlib/internal/types/complex.codon:9-288](), [test/stdlib/cmath_test.codon:27-146]()

## Usage Examples

### Using Built-in Functions

```python
# Using min and max
values = [5, 2, 8, 1, 9]
min_value = min(values)  # 1
max_value = max(values)  # 9

# Using map and filter
squared = list(map(lambda x: x**2, values))  # [25, 4, 64, 1, 81]
even = list(filter(lambda x: x % 2 == 0, values))  # [2, 8]

# Using zip
names = ["Alice", "Bob", "Charlie"]
ages = [25, 30, 35]
for name, age in zip(names, ages):
    print(f"{name}: {age}")  # Alice: 25, Bob: 30, Charlie: 35
```

### Working with Complex Numbers

```python
# Creating complex numbers
z1 = complex(3, 4)  # 3+4j
z2 = 2 + 3j        # 2+3j

# Arithmetic operations
sum_z = z1 + z2    # 5+7j
prod_z = z1 * z2   # -6+17j

# Getting properties
abs_z1 = abs(z1)   # 5.0
conj_z1 = z1.conjugate()  # 3-4j
```

### Using the Time Module

```python
import time

# Get current time
current_time = time.time()

# Sleep for 2 seconds
time.sleep(2)

# Time measurement
start_time = time.time()
# Do something...
elapsed_time = time.time() - start_time
print(f"Elapsed time: {elapsed_time} seconds")

# Using TimeInterval as a context manager
with time.TimeInterval() as ti:
    # Do something...
    pass  # Will print elapsed time when exiting the context
```

Sources: [test/core/bltin.codon:3-405](), [test/stdlib/cmath_test.codon:79-367](), [stdlib/time.codon:26-69]()

---

# Page: Numeric Types

# Numeric Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdlib/cmath.codon](stdlib/cmath.codon)
- [stdlib/internal/__init_test__.codon](stdlib/internal/__init_test__.codon)
- [stdlib/internal/types/array.codon](stdlib/internal/types/array.codon)
- [stdlib/internal/types/byte.codon](stdlib/internal/types/byte.codon)
- [stdlib/internal/types/complex.codon](stdlib/internal/types/complex.codon)
- [stdlib/internal/types/float.codon](stdlib/internal/types/float.codon)
- [stdlib/internal/types/int.codon](stdlib/internal/types/int.codon)
- [stdlib/internal/types/intn.codon](stdlib/internal/types/intn.codon)
- [stdlib/internal/types/ptr.codon](stdlib/internal/types/ptr.codon)
- [test/core/arithmetic.codon](test/core/arithmetic.codon)
- [test/stdlib/cmath_test.codon](test/stdlib/cmath_test.codon)
- [test/stdlib/cmath_testcases.txt](test/stdlib/cmath_testcases.txt)

</details>



This page documents the numeric types available in the Codon standard library. Numeric types form the foundation of scientific computing and data processing in Codon, providing efficient implementations for integer and floating-point arithmetic. For information about complex numbers, see [Complex Number Support](#8.3).

## Overview of Numeric Types

Codon provides a rich set of numeric types that closely match hardware capabilities, enabling high-performance numerical computing with precise control over memory usage and precision.

```mermaid
graph TD
    subgraph "Numeric Types"
        Numeric["Numeric Types"]
        
        subgraph "Integer Types"
            Int["int (64-bit)"]
            
            subgraph "Fixed Width Signed"
                IntN["Int[N]"]
                i8["i8 (Int[8])"]
                i16["i16 (Int[16])"]
                i32["i32 (Int[32])"]
                i64["i64 (Int[64])"]
                i128["i128 (Int[128])"]
            end
            
            subgraph "Fixed Width Unsigned"
                UIntN["UInt[N]"]
                u8["u8 (UInt[8])"]
                u16["u16 (UInt[16])"]
                u32["u32 (UInt[32])"]
                u64["u64 (UInt[64])"]
                u128["u128 (UInt[128])"]
            end
        end
        
        subgraph "Floating Point Types"
            Float["float (64-bit)"]
            Float32["float32 (32-bit)"]
            Float16["float16 (16-bit)"]
            BFloat16["bfloat16 (Brain Float)"]
            Float128["float128 (128-bit)"]
        end
        
        Numeric --> Int
        Numeric --> IntN
        Numeric --> UIntN
        Numeric --> Float
        Numeric --> Float32
        Numeric --> Float16
        Numeric --> BFloat16
        Numeric --> Float128
        
        IntN --> i8
        IntN --> i16
        IntN --> i32
        IntN --> i64
        IntN --> i128
        
        UIntN --> u8
        UIntN --> u16
        UIntN --> u32
        UIntN --> u64
        UIntN --> u128
    end
```

Sources: [stdlib/internal/types/int.codon](), [stdlib/internal/types/intn.codon](), [stdlib/internal/types/float.codon]()

## Integer Types

### Standard Integer (`int`)

The default integer type in Codon is `int`, which is a 64-bit signed integer. It corresponds to `i64` in the LLVM IR and provides a range from -2^63 to 2^63-1.

```mermaid
graph LR
    subgraph "int Core Operations"
        CO["Operations"]
        A["Arithmetic: +, -, *, /, //, %, **"]
        B["Bitwise: &, |, ^, ~, <<, >>"]
        C["Comparison: ==, !=, <, >, <=, >="]
        S["Special: __abs__, popcnt, __ctpop__, __ctlz__, __cttz__"]
        AT["Atomic: xchg, add, sub, and, or, xor, min, max"]
    end
    
    CO --> A
    CO --> B
    CO --> C
    CO --> S
    CO --> AT
```

Sources: [stdlib/internal/types/int.codon:6-420]()

### Fixed-width Integers

Codon provides fixed-width signed and unsigned integers through the parameterized types `Int[N]` and `UInt[N]`, where `N` is the number of bits.

#### Signed Integers (`Int[N]`)

`Int[N]` is a signed integer type with a specified bit width. Common predefined types include:

- `i8`: 8-bit signed integer (-128 to 127)
- `i16`: 16-bit signed integer (-32,768 to 32,767)
- `i32`: 32-bit signed integer (-2^31 to 2^31-1)
- `i64`: 64-bit signed integer (-2^63 to 2^63-1)
- `i128`: 128-bit signed integer (-2^127 to 2^127-1)

#### Unsigned Integers (`UInt[N]`)

`UInt[N]` is an unsigned integer type with a specified bit width. Common predefined types include:

- `u8`: 8-bit unsigned integer (0 to 255)
- `u16`: 16-bit unsigned integer (0 to 65,535)
- `u32`: 32-bit unsigned integer (0 to 2^32-1)
- `u64`: 64-bit unsigned integer (0 to 2^64-1)
- `u128`: 128-bit unsigned integer (0 to 2^128-1)

Sources: [stdlib/internal/types/intn.codon:10-535]()

### Integer Operations

All integer types support the following operations:

| Operation | Description | Example |
|-----------|-------------|---------|
| Addition | `+` operator | `a + b` |
| Subtraction | `-` operator | `a - b` |
| Multiplication | `*` operator | `a * b` |
| Integer Division | `//` operator | `a // b` |
| True Division | `/` operator | `a / b` (returns float) |
| Modulo | `%` operator | `a % b` |
| Power | `**` operator | `a ** b` |
| Bitwise AND | `&` operator | `a & b` |
| Bitwise OR | `\|` operator | `a \| b` |
| Bitwise XOR | `^` operator | `a ^ b` |
| Bitwise NOT | `~` operator | `~a` |
| Left Shift | `<<` operator | `a << b` |
| Right Shift | `>>` operator | `a >> b` |
| Comparison | `==`, `!=`, `<`, `>`, `<=`, `>=` | `a < b` |

Additionally, integer types provide specialized functions:

- `popcnt()`: Population count (number of bits set to 1)
- `__abs__()`: Absolute value
- `__bitreverse__()`: Bit reversal (standard `int` only)
- `__bswap__()`: Byte swap (standard `int` only)
- `__ctpop__()`, `__ctlz__()`, `__cttz__()`: Count population, leading zeros, trailing zeros (standard `int` only)

Sources: [stdlib/internal/types/int.codon:57-354](), [stdlib/internal/types/intn.codon:88-246](), [stdlib/internal/types/intn.codon:347-495]()

## Floating-Point Types

### Standard Float (`float`)

The default floating-point type is `float`, which is a 64-bit double-precision floating point (equivalent to IEEE 754 double). It provides approximately 15-17 significant decimal digits of precision.

### Alternative Floating-Point Types

Codon supports several floating-point precisions:

- `float32` (alias `f32`): 32-bit single-precision floating point
- `float16` (alias `f16`): 16-bit half-precision floating point
- `bfloat16` (alias `bf16`): 16-bit brain floating point (used in machine learning)
- `float128` (alias `f128`): 128-bit quadruple-precision floating point

```mermaid
graph TB
    subgraph "Floating Point Precision"
        FP["Floating Point Types"]
        Float16["float16 (16-bit)<br>5-bit exponent<br>10-bit mantissa<br>1-bit sign"]
        BFloat16["bfloat16 (16-bit)<br>8-bit exponent<br>7-bit mantissa<br>1-bit sign"]
        Float32["float32 (32-bit)<br>8-bit exponent<br>23-bit mantissa<br>1-bit sign"]
        Float64["float (64-bit)<br>11-bit exponent<br>52-bit mantissa<br>1-bit sign"]
        Float128["float128 (128-bit)<br>15-bit exponent<br>112-bit mantissa<br>1-bit sign"]
    end

    FP --> Float16
    FP --> BFloat16
    FP --> Float32
    FP --> Float64
    FP --> Float128
```

Sources: [stdlib/internal/types/float.codon:23-1904]()

### Floating-Point Operations

All floating-point types support the following operations:

| Operation | Description | Example |
|-----------|-------------|---------|
| Addition | `+` operator | `a + b` |
| Subtraction | `-` operator | `a - b` |
| Multiplication | `*` operator | `a * b` |
| Floor Division | `//` operator | `a // b` |
| True Division | `/` operator | `a / b` |
| Modulo | `%` operator | `a % b` |
| Power | `**` operator | `a ** b` |
| Comparison | `==`, `!=`, `<`, `>`, `<=`, `>=` | `a < b` |

Additionally, floating-point types provide mathematical functions:

- `sqrt()`: Square root
- `sin()`, `cos()`: Trigonometric functions
- `exp()`, `exp2()`: Exponential functions
- `log()`, `log10()`, `log2()`: Logarithmic functions
- `__abs__()`: Absolute value
- `__floor__()`, `__ceil__()`, `__trunc__()`: Rounding functions
- `rint()`, `nearbyint()`, `__round__()`: Additional rounding modes
- `min()`, `max()`: Minimum and maximum
- `copysign()`: Copy sign from one value to another
- `fma()`: Fused multiply-add

Sources: [stdlib/internal/types/float.codon:169-300](), [stdlib/internal/types/float.codon:618-756](), [stdlib/internal/types/float.codon:1018-1154](), [stdlib/internal/types/float.codon:1361-1498](), [stdlib/internal/types/float.codon:1703-1839]()

## Type Conversions

Codon provides automatic and explicit type conversions between numeric types.

```mermaid
graph TD
    subgraph "Type Conversion Flow"
        Int["int"] 
        IntN["Int[N]"]
        UIntN["UInt[N]"]
        Float["float"]
        FloatN["Other float types<br>(float32, float16, etc.)"]
        
        Int -- "int()" --> IntN
        Int -- "UInt[N]()" --> UIntN
        Int -- "float()" --> Float
        Int -- "float32(), float16(), etc." --> FloatN
        
        IntN -- "int()" --> Int
        IntN -- "UInt[N]()" --> UIntN
        IntN -- "float()" --> Float
        IntN -- "float32(), etc." --> FloatN
        
        UIntN -- "int()" --> Int
        UIntN -- "Int[N]()" --> IntN
        UIntN -- "float()" --> Float
        UIntN -- "float32(), etc." --> FloatN
        
        Float -- "int()" --> Int
        Float -- "Int[N]()" --> IntN
        Float -- "UInt[N]()" --> UIntN
        Float -- "float32(), etc." --> FloatN
        
        FloatN -- "float()" --> Float
        FloatN -- "int()" --> Int
        FloatN -- "Int[N]()" --> IntN
        FloatN -- "UInt[N]()" --> UIntN
    end
```

### Integer-Float Conversions

Codon supports seamless operations between integer and floating-point types:

```python
# Integer to float
a = int(42)
b = float(a)  # 42.0

# Float to integer (truncates toward zero)
c = float(3.14)
d = int(c)    # 3

# Operations between different types
result = a + c  # Result is float 45.14
```

Sources: [test/core/arithmetic.codon:32-106](), [stdlib/internal/types/float.codon:421-461]()

### Integer Width Conversions

Codon handles conversions between integer types of different widths:

```python
# Smaller to larger (sign extension for signed types)
a = i16(1000)
b = int(a)    # 1000 (64-bit)
c = i128(a)   # 1000 (128-bit)

# Larger to smaller (truncation)
d = int(1000000)
e = i16(d)    # Truncated value (1000000 & 0xFFFF)
```

Sources: [stdlib/internal/types/intn.codon:25-34](), [stdlib/internal/types/intn.codon:54-64]()

## Mixed-Type Operations

Codon supports operations between different numeric types. When operating on mixed types, the result is typically in the wider or more precise type:

| Left Operand | Right Operand | Result Type |
|--------------|---------------|-------------|
| int | float | float |
| int | float32 | float32 |
| Int[N] | UInt[M] | If N ≥ M: Int[N], else: implementation-dependent |
| float | float32 | float |
| int | Int[N] | If N > 64: Int[N], else: int |

```python
# Examples of mixed-type operations
a = 3         # int
b = 2.5       # float
c = a + b     # 5.5 (float)
d = a * b     # 7.5 (float)
e = float32(1.5) + a  # 4.5 (float32)
```

Sources: [test/core/arithmetic.codon:203-241](), [stdlib/internal/types/float.codon:1905-2082]()

## Special Integer Features

### Arbitrary Precision Integers

Codon supports arbitrarily sized integers via `Int[N]` and `UInt[N]`, though operations like division and modulus are limited to sizes ≤ 128 bits.

```python
# Example of large integer
x = Int[512](31) ** Int[512](31)
# Result: 17069174130723235958610643029059314756044734431
```

Sources: [test/core/arithmetic.codon:129-141](), [stdlib/internal/types/intn.codon:138-141](), [stdlib/internal/types/intn.codon:156-159]()

### Bit Manipulation

Codon provides various bit manipulation operations:

- Population count: `popcnt()`
- Bit reversal: `__bitreverse__()` (standard `int` only)
- Byte swap: `__bswap__()` (standard `int` only)
- Count operations: `__ctpop__()`, `__ctlz__()`, `__cttz__()` (standard `int` only)

```python
# Examples
assert (42).popcnt() == 3  # Three bits set in 42 (101010)
assert u8(-1).popcnt() == 8  # All 8 bits set
```

Sources: [test/core/arithmetic.codon:21-30](), [stdlib/internal/types/int.codon:214-246](), [stdlib/internal/types/intn.codon:268-274]()

## Special Floating-Point Features

### Mathematical Functions

All floating-point types provide standard mathematical functions:

```python
x = float(2.0)
y = x.sqrt()      # Square root: 1.414...
z = x.log()       # Natural logarithm: 0.693...
s = x.sin()       # Sine: 0.909...
e = x.exp()       # e^x: 7.389...
```

Sources: [stdlib/internal/types/float.codon:169-223]()

### Special Values

Floating-point types support special values:

```python
inf = 1.0 / 0.0          # Positive infinity
neg_inf = -1.0 / 0.0     # Negative infinity
nan = 0.0 / 0.0          # Not a Number
```

Sources: [test/core/arithmetic.codon:6-7]()

### Rounding Operations

Floating-point types provide various rounding functions:

- `__floor__()`: Round down to nearest integer
- `__ceil__()`: Round up to nearest integer
- `__trunc__()`: Round toward zero
- `rint()`, `nearbyint()`: Round to nearest integer, ties to even
- `__round__()`: Round to nearest integer, ties away from zero

Sources: [stdlib/internal/types/float.codon:233-272]()

---

# Page: Python Interoperability

# Python Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdlib/bz2.codon](stdlib/bz2.codon)
- [stdlib/internal/builtin.codon](stdlib/internal/builtin.codon)
- [stdlib/internal/c_stubs.codon](stdlib/internal/c_stubs.codon)
- [stdlib/internal/file.codon](stdlib/internal/file.codon)
- [stdlib/internal/python.codon](stdlib/internal/python.codon)
- [test/core/bltin.codon](test/core/bltin.codon)

</details>



This page documents Codon's Python interoperability features, which allow bidirectional communication between Codon and Python. It covers how to use Python libraries from Codon code and how to create Python extensions using Codon.

## 1. Overview

Codon provides comprehensive Python interoperability through a well-defined interface that enables:

1. **Using Python from Codon**: Import and use Python modules, classes, and functions directly in Codon code
2. **Extending Python with Codon**: Create Python extension modules in Codon that can be imported and used in Python code
3. **Seamless Type Conversion**: Automatic conversion between Codon and Python data types

The interoperability layer is implemented using the Python C API, which is accessed through dynamic library loading or static binding mechanisms.

```mermaid
flowchart TD
    subgraph "Codon Code"
        CodonCode["Codon Application Code"]
        PyBindings["Python C-API Bindings"]
        PyObjClass["pyobj Class"]
        TypeConversions["Type Conversion System"]
    end
    
    subgraph "Python Runtime"
        PythonInterpreter["Python Interpreter"]
        PythonModules["Python Modules"]
        PythonObjects["Python Objects"]
    end
    
    CodonCode -- "Imports" --> PyObjClass
    PyObjClass -- "Uses" --> PyBindings
    PyBindings -- "Calls" --> PythonInterpreter
    PythonInterpreter -- "Loads" --> PythonModules
    PythonInterpreter -- "Creates" --> PythonObjects
    PyObjClass -- "Wraps" --> PythonObjects
    TypeConversions -- "Converts between" --> PythonObjects
    TypeConversions -- "Converts between" --> CodonCode
```

Sources: [stdlib/internal/python.codon:1-164](), [stdlib/internal/python.codon:905-932]()

## 2. The `pyobj` Class

The `pyobj` class is the cornerstone of Python interoperability in Codon. It wraps Python objects and provides methods to interact with them using Codon syntax.

### 2.1 Core Functionality

- Wraps Python objects (represented as C pointers)
- Manages reference counting with `incref()` and `decref()` methods
- Provides attribute access with `_getattr()`
- Supports Python function calls with `__call__()`
- Handles Python exceptions with `exc_check()` and `exc_wrap()`
- Implements Python operators through special methods

```mermaid
classDiagram
    class pyobj {
        -p: Ptr[byte]
        +__init__(p: Ptr[byte], steal: bool)
        +__del__()
        +_getattr(name: str) -> pyobj
        +__call__(*args, **kwargs) -> pyobj
        +incref() -> pyobj
        +decref() -> pyobj
        +__to_py__() -> cobj
        +__from_py__(p: cobj) -> pyobj
        +__str__() -> str
        +__repr__() -> str
        +__iter__() -> Generator[pyobj]
        +to_str(errors: str, empty: str) -> str
    }
    
    class "Python Operators" {
        __add__, __sub__, __mul__
        __truediv__, __floordiv__
        __eq__, __lt__, __gt__
        ... and many more
    }
    
    pyobj -- "Python Operators" : implements
```

Sources: [stdlib/internal/python.codon:955-1286]()

### 2.2 Static Methods

The `pyobj` class also provides static methods for interacting with Python:

| Method | Description |
|--------|-------------|
| `_import(name: str)` | Imports a Python module |
| `_exec(code: str)` | Executes Python code |
| `_globals()` | Gets Python globals dictionary |
| `_builtins()` | Gets Python builtins dictionary |
| `_main_module()` | Gets Python `__main__` module |
| `exc_check()` | Checks for and raises Python exceptions |
| `exc_wrap(retval: T)` | Checks for exceptions and wraps return value |

Sources: [stdlib/internal/python.codon:1211-1280]()

## 3. Type Conversions

Codon provides bidirectional type conversions between Python and Codon types through the `__to_py__()` and `__from_py__()` extension methods.

### 3.1 Supported Type Conversions

| Codon Type | Python Type |
|------------|-------------|
| `None` | `None` |
| `int` | `int` |
| `float` | `float` |
| `bool` | `bool` |
| `byte` | `bytes` (single character) |
| `str` | `str` |
| `complex` | `complex` |
| `List[T]` | `list` |
| `Dict[K, V]` | `dict` |
| `Set[T]` | `set` |
| `Tuple[...]` | `tuple` |
| `Slice` | `slice` |
| `Optional[T]` | `None` or type `T` |
| `ellipsis` | `Ellipsis` |

```mermaid
flowchart LR
    subgraph "Codon Types"
        CInt["int"]
        CFloat["float"]
        CStr["str"]
        CList["List[T]"]
        CDict["Dict[K,V]"]
    end
    
    subgraph "Python Types"
        PInt["int"]
        PFloat["float"]
        PStr["str"]
        PList["list"]
        PDict["dict"]
    end
    
    CInt -- "__to_py__()" --> PInt
    PInt -- "__from_py__()" --> CInt
    
    CFloat -- "__to_py__()" --> PFloat
    PFloat -- "__from_py__()" --> CFloat
    
    CStr -- "__to_py__()" --> PStr
    PStr -- "__from_py__()" --> CStr
    
    CList -- "__to_py__()" --> PList
    PList -- "__from_py__()" --> CList
    
    CDict -- "__to_py__()" --> PDict
    PDict -- "__from_py__()" --> CDict
```

Sources: [stdlib/internal/python.codon:1317-1517]()

### 3.2 Implementation

Type conversions are implemented as extension methods on Codon types. For example, here's how `int` conversion is implemented:

```
@extend
class int:
    def __to_py__(self) -> cobj:
        return pyobj.exc_wrap(PyLong_FromLong(self))

    def __from_py__(i: cobj) -> int:
        _ensure_type(i, PyLong_Type, "int")
        return PyLong_AsLong(i)
```

Each supported type implements:
- `__to_py__()`: Converts from Codon to Python
- `__from_py__()`: Converts from Python to Codon

The system performs type checking to ensure valid conversions and raises appropriate exceptions when conversions fail.

Sources: [stdlib/internal/python.codon:1329-1336]()

## 4. Python Initialization

Before using Python interoperability features, the Python runtime must be initialized. Codon provides several mechanisms for this:

### 4.1 Initialization Process

1. **Dynamic Loading**: When running as a standalone program, Codon dynamically loads the Python library
2. **Static Binding**: When creating Python extensions, Codon uses static binding to the Python API
3. **Function Resolution**: Python API functions are resolved from the library
4. **Runtime Setup**: The Python interpreter is initialized if not already running

```mermaid
flowchart TD
    Start["Start Codon Program"] --> CheckInit{"Python Already Initialized?"}
    
    CheckInit -- "No" --> CheckExt{"Running as Python Extension?"}
    CheckInit -- "Yes" --> Done["Use Python API"]
    
    CheckExt -- "Yes" --> StaticBind["Initialize Using Static Binding"]
    CheckExt -- "No" --> DynamicLoad["Dynamically Load Python Library"]
    
    DynamicLoad --> InitPy["Initialize Python Interpreter"]
    StaticBind --> MapFuncs["Map Python API Functions"]
    
    InitPy --> MapFuncs
    MapFuncs --> Done
```

Sources: [stdlib/internal/python.codon:905-932](), [stdlib/internal/python.codon:201-473](), [stdlib/internal/python.codon:474-881]()

### 4.2 Library Resolution

Codon uses platform-specific methods to locate and load the Python library:

- On most systems, it uses `libpython.so`
- On macOS, it uses `libpython.dylib`
- The library path can be customized via the `CODON_PYTHON` environment variable

The dynamic loading is handled by the `dlopen` module, which provides cross-platform library loading functions.

Sources: [stdlib/internal/python.codon:914-915](), [stdlib/internal/dlopen.codon:18-22]()

## 5. Using Python from Codon

### 5.1 Importing Python Modules

To use Python modules in Codon code:

```python
# Import a Python module
numpy = pyobj._import("numpy")

# Create a NumPy array
arr = numpy._getattr("array")([[1, 2, 3], [4, 5, 6]])

# Call NumPy functions
result = numpy._getattr("sum")(arr)
```

Imported modules are cached for efficiency in the `_PY_MODULE_CACHE` dictionary.

Sources: [stdlib/internal/python.codon:1252-1258](), [stdlib/internal/python.codon:165]()

### 5.2 Calling Python Functions

Python functions can be called using the `__call__` method on `pyobj`:

```python
# Get a Python function
func = module._getattr("function_name")

# Call with positional arguments
result = func(arg1, arg2)

# Call with keyword arguments
result = func(arg1, key2=arg2)
```

The `pyobj.__call__` method converts Codon arguments to Python, executes the call, and converts the result back to Codon.

Sources: [stdlib/internal/python.codon:1230-1237]()

### 5.3 Working with Python Objects

Codon code can interact with Python objects in a Pythonic way:

```python
# Attribute access
value = obj._getattr("attribute_name")

# Method calls
result = obj._getattr("method_name")(arg1, arg2)

# Operators 
sum_obj = obj1 + obj2
product = obj * 5
```

All Python operators are supported through special methods on the `pyobj` class.

Sources: [stdlib/internal/python.codon:974-1155]()

## 6. Creating Python Extensions with Codon

Codon can be used to create Python extension modules that can be imported directly into Python code.

### 6.1 Extension Architecture

```mermaid
flowchart TD
    subgraph "Python Code"
        PyImport["import myext"]
        PyUse["myext.function(args)"]
    end
    
    subgraph "Codon Extension"
        CodonCode["Codon Implementation"]
        ExtWrappers["Extension Wrappers"]
        CFunc["C-compatible Functions"]
    end
    
    subgraph "Python C API"
        PyModule["Python Module Object"]
        ModuleDef["Module Definition"]
    end
    
    CodonCode --> ExtWrappers
    ExtWrappers --> CFunc
    CFunc --> ModuleDef
    ModuleDef --> PyModule
    PyImport --> PyModule
    PyModule --> PyUse
```

Sources: [test/python/pyext.py:1-419]()

### 6.2 Extension Features

Python extensions created with Codon can include:

- Functions with positional and keyword arguments
- Classes with constructors, methods, and properties
- Special methods for operator overloading
- Type conversions between Codon and Python types

The `test/python/pyext.py` file demonstrates a wide range of extension capabilities, including:

- Function overloading
- Class constructors with default arguments
- Method calls with various parameter combinations
- Operator overloads (+, -, *, /, etc.)
- Special methods (__str__, __repr__, __len__, etc.)
- Attribute access and modification

Sources: [test/python/pyext.py:19-409]()

## 7. Implementation Details

### 7.1 Python C API Bindings

Codon provides comprehensive bindings to the Python C API through function pointers:

```python
# General Python API functions
Py_DecRef = Function[[cobj], NoneType](cobj())
Py_IncRef = Function[[cobj], NoneType](cobj())
Py_Initialize = Function[[], NoneType](cobj())

# Object manipulation
PyObject_GetAttr = Function[[cobj, cobj], cobj](cobj())
PyObject_Call = Function[[cobj, cobj, cobj], cobj](cobj())

# Type conversions
PyLong_FromLong = Function[[int], cobj](cobj())
PyFloat_FromDouble = Function[[float], cobj](cobj())
```

These bindings are initialized either through dynamic loading or static binding, depending on how Codon is being used.

Sources: [stdlib/internal/python.codon:9-109]()

### 7.2 Error Handling

Python exceptions are properly captured and converted to Codon exceptions:

```python
def exc_check():
    ptype, pvalue, ptraceback = cobj(), cobj(), cobj()
    PyErr_Fetch(__ptr__(ptype), __ptr__(pvalue), __ptr__(ptraceback))
    PyErr_NormalizeException(__ptr__(ptype), __ptr__(pvalue), __ptr__(ptraceback))
    if ptype != cobj():
        py_msg = PyObject_Str(pvalue) if pvalue != cobj() else pvalue
        msg = pyobj.to_str(py_msg, "ignore", "<empty Python message>")
        
        pyobj.decref(ptype)
        pyobj.decref(ptraceback)
        pyobj.decref(py_msg)
        
        raise PyError(msg, pyobj(pvalue))
```

This ensures that Python exceptions are properly propagated to Codon code with meaningful error messages.

Sources: [stdlib/internal/python.codon:1197-1210]()

## 8. Summary

Codon's Python interoperability system provides a robust bridge between Codon and Python, allowing developers to:

1. Use Python libraries from Codon with minimal overhead
2. Extend Python with high-performance Codon code
3. Seamlessly convert between Codon and Python data types

This bidirectional integration enables developers to leverage the strengths of both languages: Python's vast ecosystem and Codon's performance benefits.

---

# Page: File I/O and System Utilities

# File I/O and System Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdlib/bz2.codon](stdlib/bz2.codon)
- [stdlib/internal/builtin.codon](stdlib/internal/builtin.codon)
- [stdlib/internal/c_stubs.codon](stdlib/internal/c_stubs.codon)
- [stdlib/internal/file.codon](stdlib/internal/file.codon)
- [stdlib/internal/python.codon](stdlib/internal/python.codon)
- [test/core/bltin.codon](test/core/bltin.codon)

</details>



## Purpose and Scope

This document covers Codon's standard library facilities for file input/output operations and system-level utilities. This includes the `File`, `gzFile`, and `bzFile` classes for working with regular and compressed files, standard I/O functions (`print()` and `input()`), and system utilities for time, process information, and threading primitives. For Python interoperability functions, see [Python Interoperability](#9.2). For numeric types and mathematical functions, see [Numeric Types](#9.1).

---

## File I/O Architecture

The file I/O system provides three main classes for handling different file types, all sharing a similar interface. These classes wrap C standard library functions to provide Python-like file operations with proper error handling.

**File I/O Class Hierarchy**

```mermaid
graph TB
    subgraph "File I/O Classes"
        File["File<br/>(Regular Files)"]
        gzFile["gzFile<br/>(Gzip Compressed)"]
        bzFile["bzFile<br/>(Bzip2 Compressed)"]
    end
    
    subgraph "C Library Functions"
        STDIO["stdio.h<br/>fopen/fread/fwrite/fclose"]
        ZLIB["zlib.h<br/>gzopen/gzread/gzwrite/gzclose"]
        BZLIB["bzlib.h<br/>BZ2_bzopen/BZ2_bzread/BZ2_bzclose"]
    end
    
    subgraph "Common Operations"
        OPS["read(sz=-1)<br/>write(s)<br/>__iter__()<br/>readlines()<br/>close()"]
        CTXMGR["__enter__()<br/>__exit__()"]
        SEEK["seek(offset, whence)<br/>tell()"]
        FLUSH["flush()"]
    end
    
    File --> STDIO
    gzFile --> ZLIB
    bzFile --> BZLIB
    
    File --> OPS
    gzFile --> OPS
    bzFile --> OPS
    
    File --> CTXMGR
    gzFile --> CTXMGR
    bzFile --> CTXMGR
    
    File --> SEEK
    gzFile --> SEEK
    
    File --> FLUSH
    gzFile --> FLUSH
    bzFile --> FLUSH
    
    subgraph "Factory Functions"
        OPEN["open(path, mode='r')"]
        GZOPEN["gzopen(path, mode='r')"]
        BZOPEN["bzopen(path, mode='r')"]
    end
    
    OPEN --> File
    GZOPEN --> gzFile
    BZOPEN --> bzFile
```

Sources: [stdlib/internal/file.codon:5-418](), [stdlib/internal/c_stubs.codon:571-742]()

---

## File Class

The `File` class provides access to regular files through the C standard library `FILE*` interface. It supports three initialization modes: from a path string, from a file descriptor, or from an existing C file pointer.

### File Structure and Lifecycle

```mermaid
graph LR
    subgraph "File Object"
        FP["fp: cobj<br/>(FILE* pointer)"]
        BUF["buf: Ptr[byte]<br/>(getline buffer)"]
        SZ["sz: int<br/>(buffer size)"]
    end
    
    subgraph "Initialization"
        INIT1["__init__(path, mode)"]
        INIT2["__init__(fd, mode)"]
        INIT3["__init__(fp: cobj)"]
    end
    
    subgraph "C Functions"
        FOPEN["fopen(path, mode)"]
        FDOPEN["fdopen(fd, mode)"]
        GETLINE["getline(&buf, &sz, fp)"]
    end
    
    INIT1 --> FOPEN
    INIT2 --> FDOPEN
    INIT3 --> FP
    
    FP --> GETLINE
    BUF --> GETLINE
    SZ --> GETLINE
    
    subgraph "Cleanup"
        CLOSE["close()"]
        FCLOSE["fclose(fp)"]
        FREE["free(buf)"]
    end
    
    CLOSE --> FCLOSE
    CLOSE --> FREE
```

Sources: [stdlib/internal/file.codon:5-108]()

### File Operations

| Operation | Method | Description | Return Type |
|-----------|--------|-------------|-------------|
| **Open** | `open(path, mode)` | Factory function to open file | `File` |
| **Read** | `read(sz=-1)` | Read up to `sz` bytes (all if -1) | `str` |
| **Write** | `write(s)` | Write string to file | `None` |
| **Iterate** | `__iter__()` | Iterate over lines | `Generator[str]` |
| **Readlines** | `readlines()` | Read all lines into list | `List[str]` |
| **Position** | `tell()` | Get current file position | `int` |
| **Seek** | `seek(offset, whence)` | Change file position | `None` |
| **Flush** | `flush()` | Flush output buffer | `None` |
| **Close** | `close()` | Close file and free resources | `None` |

Sources: [stdlib/internal/file.codon:14-93]()

### Error Handling

The `File` class performs error checking after each C library operation through the `_errcheck()` method, which inspects `ferror()` and raises `IOError` if an error occurred.

```mermaid
graph TD
    OP["File Operation<br/>(read/write/seek)"]
    CFUNC["C Library Function"]
    ERRCHECK["_errcheck(msg)"]
    FERROR["ferror(fp)"]
    CHECK{"Error?"}
    RAISE["raise IOError"]
    CONT["Continue"]
    
    OP --> CFUNC
    CFUNC --> ERRCHECK
    ERRCHECK --> FERROR
    FERROR --> CHECK
    CHECK -->|"err != 0"| RAISE
    CHECK -->|"err == 0"| CONT
```

Sources: [stdlib/internal/file.codon:26-29](), [stdlib/internal/file.codon:44-65]()

---

## gzFile Class

The `gzFile` class provides transparent reading and writing of gzip-compressed files using the zlib library. It shares a similar interface with `File` but uses zlib functions internally.

### gzFile Implementation Details

```mermaid
graph TB
    subgraph "gzFile Object"
        GZFP["fp: cobj<br/>(gzFile* pointer)"]
        GZBUF["buf: Ptr[byte]<br/>(line buffer)"]
        GZSZ["sz: int<br/>(buffer size)"]
    end
    
    subgraph "Initialization"
        GZINIT["__init__(path, mode)"]
        GZOPEN["gzopen(path, mode)"]
    end
    
    subgraph "Read Operations"
        GZREAD["read(sz=-1)"]
        GZGETS["_getline()"]
        GZGETSFUNC["gzgets(fp, buf, sz)"]
    end
    
    subgraph "Write Operations"
        GZWRITE["write(s)"]
        GZWRITEFUNC["gzwrite(fp, ptr, len)"]
    end
    
    subgraph "Position Operations"
        GZTELL["tell()"]
        GZSEEK["seek(offset, whence)"]
        GZTELLFUNC["gztell(fp)"]
        GZSEEKFUNC["gzseek(fp, offset, whence)"]
    end
    
    subgraph "Error Handling"
        GZERRCHECK["_gz_errcheck(fp)"]
        GZERROR["gzerror(fp, &errnum)"]
    end
    
    GZINIT --> GZOPEN
    GZOPEN --> GZFP
    
    GZREAD --> GZGETS
    GZGETS --> GZGETSFUNC
    
    GZWRITE --> GZWRITEFUNC
    
    GZTELL --> GZTELLFUNC
    GZSEEK --> GZSEEKFUNC
    
    GZTELLFUNC --> GZERRCHECK
    GZSEEKFUNC --> GZERRCHECK
    GZWRITEFUNC --> GZERRCHECK
    GZERRCHECK --> GZERROR
```

Sources: [stdlib/internal/file.codon:128-253]()

### gzFile Buffer Management

Unlike `File`, which relies on `getline()` for line iteration, `gzFile` implements its own buffering strategy in `_getline()`. The buffer grows dynamically when lines exceed the current buffer size:

```mermaid
graph TD
    START["_getline() called"]
    CHECKBUF{"buf allocated?"}
    ALLOC["Allocate 128 bytes"]
    LOOP["Read chunk into buf+offset"]
    GZGETS["gzgets(fp, buf+offset, sz-offset)"]
    CHECKREAD{"Data read?"}
    CHECKNL{"Ends with newline?"}
    GROW["Double buffer size<br/>realloc(buf, sz*2, oldsz)"]
    RETURN["Return offset"]
    
    START --> CHECKBUF
    CHECKBUF -->|"no"| ALLOC
    CHECKBUF -->|"yes"| LOOP
    ALLOC --> LOOP
    LOOP --> GZGETS
    GZGETS --> CHECKREAD
    CHECKREAD -->|"no data"| RETURN
    CHECKREAD -->|"data"| CHECKNL
    CHECKNL -->|"yes"| RETURN
    CHECKNL -->|"no"| GROW
    GROW --> LOOP
```

Sources: [stdlib/internal/file.codon:143-165]()

---

## bzFile Class

The `bzFile` class provides support for bzip2-compressed files through the bzlib library. Unlike gzip files, bzip2 files do not support seeking or appending (the `mode` parameter only supports read and write modes).

### bzFile Architecture

```mermaid
graph TB
    subgraph "bzFile Object"
        BZFP["fp: cobj<br/>(BZFILE* pointer)"]
        BZBUF["buf: Ptr[byte]<br/>(line buffer)"]
        BZSZ["sz: int<br/>(buffer size)"]
    end
    
    subgraph "Initialization"
        BZINIT["__init__(path, mode)"]
        BZOPEN["BZ2_bzopen(path, mode)"]
    end
    
    subgraph "Read Operations"
        BZREAD["read(sz=-1)"]
        BZGETLINE["_getline()"]
        BZGETS["_gets(buf, sz)"]
        BZREADFUNC["BZ2_bzread(fp, buf, sz)"]
    end
    
    subgraph "Write Operations"
        BZWRITE["write(s)"]
        BZWRITEFUNC["BZ2_bzwrite(fp, ptr, len)"]
    end
    
    subgraph "No Seek Support"
        NOSEEK["No tell()/seek()"]
    end
    
    subgraph "Error Handling"
        BZERRCHECK["_bz_errcheck(fp)"]
        BZERROR["BZ2_bzerror(fp, &errnum)"]
    end
    
    BZINIT --> BZOPEN
    BZOPEN --> BZFP
    
    BZREAD --> BZGETLINE
    BZGETLINE --> BZGETS
    BZGETS --> BZREADFUNC
    
    BZWRITE --> BZWRITEFUNC
    
    BZWRITEFUNC --> BZERRCHECK
    BZREADFUNC --> BZERRCHECK
    BZERRCHECK --> BZERROR
```

Sources: [stdlib/internal/file.codon:260-399]()

### bzFile Line Reading Implementation

The `bzFile._gets()` method implements character-by-character line reading because bzlib doesn't provide a line-oriented read function like `fgets()` or `gzgets()`:

```mermaid
graph TD
    START["_gets(buf, sz) called"]
    INIT["i = 0"]
    LOOP{"i < sz-1?"}
    READ["BZ2_bzread(fp, &b, 1)"]
    CHECKSTAT{"status?"}
    STORE["buf[i] = b"]
    INCR["i += 1"]
    CHECKNL{"b == newline?"}
    DONE["return i"]
    ERROR["return -1"]
    
    START --> INIT
    INIT --> LOOP
    LOOP -->|"yes"| READ
    LOOP -->|"no"| DONE
    READ --> CHECKSTAT
    CHECKSTAT -->|"0 (EOF)"| DONE
    CHECKSTAT -->|"< 0 (error)"| ERROR
    CHECKSTAT -->|"> 0 (ok)"| STORE
    STORE --> INCR
    INCR --> CHECKNL
    CHECKNL -->|"yes"| DONE
    CHECKNL -->|"no"| LOOP
```

Sources: [stdlib/internal/file.codon:379-399]()

---

## Common File Patterns

All three file classes support Python-style context managers and iteration patterns:

### Context Manager Usage

```mermaid
graph LR
    WITH["with open(path) as f:"]
    ENTER["f.__enter__()"]
    BODY["File operations"]
    EXIT["f.__exit__()"]
    CLOSE["f.close()"]
    
    WITH --> ENTER
    ENTER --> BODY
    BODY --> EXIT
    EXIT --> CLOSE
```

Sources: [stdlib/internal/file.codon:31-35](), [stdlib/internal/file.codon:171-175](), [stdlib/internal/file.codon:308-312]()

### Iteration and Generator Support

All file classes implement `__iter__()` to yield lines and `__file_write_gen__()` to write from generators:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__iter__()` | Iterate over lines | Calls `_iter()` and copies strings with `__ptrcopy__()` |
| `_iter()` | Internal line iteration | Uses `getline()` (File), `_getline()` (gzFile/bzFile) |
| `_iter_trim_newline()` | Iterate with newlines stripped | Checks for trailing `\n` and adjusts length |
| `readlines()` | Read all lines to list | Returns `[l for l in self]` |
| `__file_write_gen__()` | Write from generator | Iterates generator, converts to string, writes |

Sources: [stdlib/internal/file.codon:37-40](), [stdlib/internal/file.codon:98-120](), [stdlib/internal/file.codon:167-169](), [stdlib/internal/file.codon:304-306]()

---

## Standard I/O Functions

Codon provides `print()` and `input()` functions that work similarly to Python's built-in functions, with some differences in implementation.

### print() Function

```mermaid
graph TB
    PRINT["print(*args, sep=' ', end='\n', file=stdout, flush=False)"]
    GETFP["Get file pointer"]
    CHECKTYPE{"file is cobj?"}
    USECOBJ["fp = file"]
    USEFILE["fp = file.fp"]
    LOOP["Iterate over args"]
    CHECKSEP{"i > 0 and sep?"}
    PRINTSEP["seq_print_full(sep, fp)"]
    PRINTARG["seq_print_full(str(a), fp)"]
    PRINTEND["seq_print_full(end, fp)"]
    CHECKFLUSH{"flush?"}
    FFLUSH["fflush(fp)"]
    DONE["Return"]
    
    PRINT --> GETFP
    GETFP --> CHECKTYPE
    CHECKTYPE -->|"yes"| USECOBJ
    CHECKTYPE -->|"no"| USEFILE
    USECOBJ --> LOOP
    USEFILE --> LOOP
    LOOP --> CHECKSEP
    CHECKSEP -->|"yes"| PRINTSEP
    CHECKSEP -->|"no"| PRINTARG
    PRINTSEP --> PRINTARG
    PRINTARG --> LOOP
    LOOP -->|"done"| PRINTEND
    PRINTEND --> CHECKFLUSH
    CHECKFLUSH -->|"yes"| FFLUSH
    CHECKFLUSH -->|"no"| DONE
    FFLUSH --> DONE
```

Sources: [stdlib/internal/builtin.codon:18-32]()

The `print()` function accepts either a C file pointer (`cobj`) or a Codon `File` object. It uses the runtime function `seq_print_full()` declared in [stdlib/internal/c_stubs.codon:5]().

### input() Function

```mermaid
graph TD
    INPUT["input(prompt='')"]
    FLUSH1["fflush(stderr)"]
    FLUSH2["fflush(stdout)"]
    PROMPT["print(prompt, end='')"]
    GETLINE["getline(&buf, &n, stdin)"]
    CHECKS{"s > 0?"}
    CHECKLF{"buf[s-1] == '\n'?"}
    STRIPL["s -= 1"]
    CHECKCR{"s != 0 and buf[s-1] == '\r'?"}
    STRIPC["s -= 1"]
    MAKESTR["str(buf, s).__ptrcopy__()"]
    FREE["free(buf)"]
    RETURN["Return string"]
    RAISEOF["raise EOFError"]
    
    INPUT --> FLUSH1
    FLUSH1 --> FLUSH2
    FLUSH2 --> PROMPT
    PROMPT --> GETLINE
    GETLINE --> CHECKS
    CHECKS -->|"yes"| CHECKLF
    CHECKS -->|"no"| FREE
    CHECKLF -->|"yes"| STRIPL
    CHECKLF -->|"no"| CHECKCR
    STRIPL --> CHECKCR
    CHECKCR -->|"yes"| STRIPC
    CHECKCR -->|"no"| MAKESTR
    STRIPC --> MAKESTR
    MAKESTR --> FREE
    FREE --> RETURN
    FREE --> RAISEOF
```

Sources: [stdlib/internal/builtin.codon:34-54]()

The `input()` function uses C's `getline()` to read a line from stdin, then strips trailing newline (`\n`) and carriage return (`\r`) characters.

### Standard Streams

Three standard stream functions provide access to C's stdin/stdout/stderr:

| Function | Return Type | C Function | Usage |
|----------|-------------|------------|-------|
| `seq_stdin()` | `cobj` | Returns stdin | Input stream |
| `seq_stdout()` | `cobj` | Returns stdout | Output stream |
| `seq_stderr()` | `cobj` | Returns stderr | Error stream |

Sources: [stdlib/internal/c_stubs.codon:49-60]()

---

## System Utilities

The standard library provides several system-level utilities through C function wrappers.

### Time Functions

```mermaid
graph TB
    subgraph "Time Measurement"
        SEQTIME["seq_time()<br/>Epoch time in nanoseconds"]
        SEQMONO["seq_time_monotonic()<br/>Monotonic time in ns"]
        SEQHIGH["seq_time_highres()<br/>High-resolution time in ns"]
    end
    
    subgraph "Time Conversion"
        LOCALTIME["seq_localtime(time, tm_struct)<br/>Convert to local time"]
        GMTIME["seq_gmtime(time, tm_struct)<br/>Convert to UTC"]
        MKTIME["seq_mktime(tm_struct)<br/>Convert to epoch time"]
    end
    
    subgraph "Sleep"
        SLEEP["seq_sleep(seconds: float)<br/>Sleep for specified duration"]
    end
    
    subgraph "Attributes"
        NOSIDE["@no_side_effect<br/>on time functions"]
        PURE["@pure<br/>on mktime"]
    end
    
    NOSIDE --> SEQTIME
    NOSIDE --> SEQMONO
    NOSIDE --> SEQHIGH
    NOSIDE --> LOCALTIME
    NOSIDE --> GMTIME
    PURE --> MKTIME
```

Sources: [stdlib/internal/c_stubs.codon:62-97]()

| Function | Return Type | Description |
|----------|-------------|-------------|
| `seq_time()` | `int` | Current time since epoch in nanoseconds |
| `seq_time_monotonic()` | `int` | Monotonic clock time in nanoseconds |
| `seq_time_highres()` | `int` | High-resolution clock time in nanoseconds |
| `seq_localtime(time, tm)` | `bool` | Convert epoch time to local time struct |
| `seq_gmtime(time, tm)` | `bool` | Convert epoch time to UTC time struct |
| `seq_mktime(tm)` | `int` | Convert time struct to epoch time |
| `seq_sleep(seconds)` | `None` | Sleep for specified duration |

### Process Information

```mermaid
graph LR
    PID["seq_pid()"]
    RET["Returns: int<br/>(Current process ID)"]
    ATTR["@pure attribute"]
    
    ATTR --> PID
    PID --> RET
```

Sources: [stdlib/internal/c_stubs.codon:100-102]()

### Threading Primitives

Codon provides low-level lock and recursive lock primitives for synchronization:

```mermaid
graph TB
    subgraph "Lock Operations"
        LOCKNEW["seq_lock_new()<br/>Create new lock"]
        LOCKACQ["seq_lock_acquire(lock, blocking, timeout)<br/>Acquire lock"]
        LOCKREL["seq_lock_release(lock)<br/>Release lock"]
    end
    
    subgraph "Recursive Lock Operations"
        RLOCKNEW["seq_rlock_new()<br/>Create recursive lock"]
        RLOCKACQ["seq_rlock_acquire(lock, blocking, timeout)<br/>Acquire recursive lock"]
        RLOCKREL["seq_rlock_release(lock)<br/>Release recursive lock"]
    end
    
    subgraph "Attributes"
        PURE["@pure<br/>on _new()"]
        NOCAPTURE["@nocapture<br/>on acquire/release"]
    end
    
    PURE --> LOCKNEW
    PURE --> RLOCKNEW
    NOCAPTURE --> LOCKACQ
    NOCAPTURE --> LOCKREL
    NOCAPTURE --> RLOCKACQ
    NOCAPTURE --> RLOCKREL
```

Sources: [stdlib/internal/c_stubs.codon:104-132]()

| Function | Parameters | Return Type | Description |
|----------|------------|-------------|-------------|
| `seq_lock_new()` | None | `cobj` | Create a new lock |
| `seq_lock_acquire(lock, blocking, timeout)` | `cobj, bool, float` | `bool` | Acquire lock with optional timeout |
| `seq_lock_release(lock)` | `cobj` | `None` | Release lock |
| `seq_rlock_new()` | None | `cobj` | Create a new recursive lock |
| `seq_rlock_acquire(lock, blocking, timeout)` | `cobj, bool, float` | `bool` | Acquire recursive lock |
| `seq_rlock_release(lock)` | `cobj` | `None` | Release recursive lock |

---

## C Function Binding Architecture

All C functions are declared in `stdlib/internal/c_stubs.codon` using Codon's C interop attributes. The binding system uses several decorators to control behavior:

### C Function Attributes

```mermaid
graph TB
    subgraph "Purity Attributes"
        PURE["@pure<br/>No side effects, no memory access"]
        NOSIDE["@no_side_effect<br/>No external side effects"]
        NOCAP["@nocapture<br/>Doesn't capture pointers"]
    end
    
    subgraph "Example Functions"
        MATH["Math functions<br/>ceil, floor, sqrt, etc."]
        TIME["Time functions<br/>seq_time, seq_localtime"]
        FILE["File functions<br/>fread, fwrite, fclose"]
        STR["String functions<br/>memcmp, memchr"]
    end
    
    PURE --> MATH
    PURE --> STR
    NOSIDE --> TIME
    NOCAP --> FILE
    
    subgraph "Interop Syntax"
        CDECL["@C decorator<br/>Declares C function"]
        CFROM["from C import fn<br/>Direct C import"]
    end
```

Sources: [stdlib/internal/c_stubs.codon:1-742]()

| Attribute | Meaning | Example Usage |
|-----------|---------|---------------|
| `@pure` | Function has no side effects and doesn't access memory | Math functions (sqrt, sin, cos) |
| `@no_side_effect` | Function doesn't modify external state | Time functions (seq_time) |
| `@nocapture` | Function doesn't retain pointer arguments | File I/O (fread, fwrite) |
| `@C` | Declares C function with type signature | Custom declarations |
| `from C import` | Direct import from C | Simple functions (exit, sleep) |

### File Operation C Bindings

```mermaid
graph TB
    subgraph "Standard I/O (stdio.h)"
        FOPEN["fopen(path, mode)<br/>cobj → cobj"]
        FDOPEN["fdopen(fd, mode)<br/>int, cobj → cobj"]
        FCLOSE["fclose(fp)<br/>cobj → int"]
        FREAD["fread(buf, size, count, fp)<br/>4 params → int"]
        FWRITE["fwrite(buf, size, count, fp)<br/>4 params → int"]
        FTELL["ftell(fp)<br/>cobj → int"]
        FSEEK["fseek(fp, offset, whence)<br/>cobj, int, i32 → i32"]
        FGETS["fgets(buf, size, fp)<br/>3 params → cobj"]
        FFLUSH["fflush(fp)<br/>cobj → None"]
        GETLINE["getline(&buf, &size, fp)<br/>3 pointers → int"]
        FERROR["ferror(fp)<br/>cobj → i32"]
        FGETC["fgetc(fp)<br/>cobj → i32"]
    end
    
    subgraph "Compression (zlib.h)"
        GZOPEN["gzopen(path, mode)<br/>cobj, cobj → cobj"]
        GZCLOSE["gzclose(fp)<br/>cobj → int"]
        GZREAD["gzread(fp, buf, len)<br/>cobj, cobj, u32 → i32"]
        GZWRITE["gzwrite(fp, buf, len)<br/>cobj, cobj, u32 → i32"]
        GZTELL["gztell(fp)<br/>cobj → int"]
        GZSEEK["gzseek(fp, offset, whence)<br/>cobj, int, i32 → int"]
        GZFLUSH["gzflush(fp, flush_mode)<br/>cobj, i32 → i32"]
        GZERROR["gzerror(fp, &errnum)<br/>cobj, Ptr[i32] → cobj"]
        GZGETC["gzgetc(fp)<br/>cobj → i32"]
        GZGETS["gzgets(fp, buf, len)<br/>3 params → cobj"]
    end
    
    subgraph "Compression (bzlib.h)"
        BZOPEN["BZ2_bzopen(path, mode)<br/>cobj, cobj → cobj"]
        BZCLOSE["BZ2_bzclose(fp)<br/>cobj → None"]
        BZREAD["BZ2_bzread(fp, buf, len)<br/>cobj, cobj, i32 → i32"]
        BZWRITE["BZ2_bzwrite(fp, buf, len)<br/>cobj, cobj, i32 → i32"]
        BZFLUSH["BZ2_bzflush(fp)<br/>cobj → i32"]
        BZERROR["BZ2_bzerror(fp, &errnum)<br/>cobj, Ptr[i32] → cobj"]
    end
    
    subgraph "Attributes"
        NOCAPTURE["@nocapture<br/>on most functions"]
        PURE["@pure<br/>on ferror"]
    end
    
    NOCAPTURE --> FOPEN
    NOCAPTURE --> FREAD
    NOCAPTURE --> FWRITE
    PURE --> FERROR
```

Sources: [stdlib/internal/c_stubs.codon:571-742]()

### String and Memory C Bindings

```mermaid
graph LR
    subgraph "String Functions (string.h)"
        MEMCMP["memcmp(lhs, rhs, count)<br/>Ptr[byte], Ptr[byte], int → i32"]
        MEMCHR["memchr(p, ch, count)<br/>Ptr[byte], i32, int → Ptr[byte]"]
    end
    
    subgraph "Memory Management (stdlib.h)"
        FREE["free(ptr)<br/>cobj → None"]
        SYSTEM["system(command)<br/>cobj → int"]
        ATOI["atoi(str)<br/>cobj → int"]
        EXIT["exit(code)<br/>int → (no return)"]
    end
    
    subgraph "Attributes"
        PURE["@pure"]
        NOCAPTURE["@nocapture"]
    end
    
    PURE --> MEMCMP
    PURE --> MEMCHR
    PURE --> ATOI
    NOCAPTURE --> FREE
    NOCAPTURE --> SYSTEM
```

Sources: [stdlib/internal/c_stubs.codon:633-648](), [stdlib/internal/c_stubs.codon:733-742]()

---

## Utility Functions

### is_binary() Function

The `is_binary()` function heuristically determines whether a file contains binary data by examining its header:

```mermaid
graph TD
    START["is_binary(path: str)"]
    TEXTCHARS["Define text character set<br/>{7,8,9,10,12,13,27} ∪ [0x20,0x100) - {0x7F}"]
    OPEN["Open file in binary mode"]
    READ["Read first 1024 bytes"]
    CHECK["Check if any byte not in textchars"]
    RESULT["Return bool"]
    
    START --> TEXTCHARS
    TEXTCHARS --> OPEN
    OPEN --> READ
    READ --> CHECK
    CHECK --> RESULT
```

Sources: [stdlib/internal/file.codon:410-417]()

This implementation uses the heuristic that binary files typically contain bytes outside the set of common text characters (ASCII control codes, printable characters, and newlines). While not 100% accurate, it works for the vast majority of files.

### Module-Level Functions

| Function | Location | Description |
|----------|----------|-------------|
| `open(path, mode='r')` | `stdlib/internal/file.codon:401` | Factory function for `File` |
| `gzopen(path, mode='r')` | `stdlib/internal/file.codon:404` | Factory function for `gzFile` |
| `bzopen(path, mode='r')` | `stdlib/internal/file.codon:407` | Factory function for `bzFile` |
| `gzip.open()` | Module reexport | Alias for `gzopen()` |
| `bz2.open()` | Module reexport | Alias for `bzopen()` |

The `gzip` and `bz2` modules simply reexport the file opening functions:

Sources: [stdlib/bz2.codon:1-6]()

---

## Usage Patterns and Examples

### Context Manager Pattern

All file classes support the `with` statement for automatic resource cleanup:

```
with open('data.txt', 'r') as f:
    for line in f:
        process(line)
# File automatically closed
```

### Reading Files

Common patterns for reading file contents:

| Pattern | Code | Use Case |
|---------|------|----------|
| **Read all** | `content = f.read()` | Small files |
| **Read lines** | `lines = f.readlines()` | Process all lines |
| **Iterate** | `for line in f:` | Large files, streaming |
| **Read chunk** | `chunk = f.read(1024)` | Fixed-size reads |

### Writing Files

Common patterns for writing data:

| Pattern | Code | Use Case |
|---------|------|----------|
| **Write string** | `f.write(text)` | Text output |
| **Write generator** | `f.__file_write_gen__(gen)` | Stream from generator |
| **Print to file** | `print(x, file=f)` | Formatted output |

### Compressed Files

Transparent compression with the same API:

```
# Gzip compression
with gzopen('data.txt.gz', 'w') as f:
    f.write(content)

# Bzip2 compression  
with bzopen('data.txt.bz2', 'w') as f:
    f.write(content)
```

Sources: [test/core/bltin.codon:901-970]()