<!-- source: DeepWiki mcp.deepwiki.com · repo root-project/cling · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/CIFactory.h](include/cling/Interpreter/CIFactory.h)
- [include/cling/Interpreter/Interpreter.h](include/cling/Interpreter/Interpreter.h)
- [lib/Interpreter/CIFactory.cpp](lib/Interpreter/CIFactory.cpp)
- [lib/Interpreter/IncrementalParser.cpp](lib/Interpreter/IncrementalParser.cpp)
- [lib/Interpreter/IncrementalParser.h](lib/Interpreter/IncrementalParser.h)
- [lib/Interpreter/Interpreter.cpp](lib/Interpreter/Interpreter.cpp)

</details>



Cling is an interactive C++ interpreter built on top of the LLVM/Clang infrastructure. It provides a REPL (Read-Eval-Print Loop) environment for C++ that enables developers to execute C++ code incrementally without the traditional compile-link-run cycle. This page introduces the high-level architecture and core components of Cling.

## What is Cling?

Cling extends the Clang compiler with capabilities for incremental code interpretation. It processes C++ code on-the-fly, compiling it to machine code via LLVM's JIT (Just-In-Time) compilation infrastructure, while maintaining the full language compatibility and performance of compiled C++.

```mermaid
flowchart TD
    subgraph "Cling High-Level View"
        User["User/Client"] --> |"inputs C++ code"| UI["UserInterface"]
        UI --> MetaProc["MetaProcessor"]
        MetaProc --> |"processes"| Interpreter["Interpreter"]
        Interpreter --> |"parses"| IncrParser["IncrementalParser"]
        Interpreter --> |"executes"| IncrExec["IncrementalExecutor"]
        IncrParser --> |"creates"| Transaction["Transaction"]
        IncrExec --> |"uses"| IncrJIT["IncrementalJIT"]
        IncrJIT --> |"compiles to machine code"| LLVM["LLVM Backend"]
    end

    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Interpreter,IncrParser,IncrExec,Transaction,IncrJIT core;
```

Sources: [lib/Interpreter/Interpreter.h:88-92](), [lib/Interpreter/Interpreter.cpp:10-38](), [lib/Interpreter/IncrementalParser.h:50-56]()

## Core Architecture

Cling's architecture is organized around several key components that work together to process and execute C++ code interactively:

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["UserInterface"]
        MetaProc["MetaProcessor"]
    end

    subgraph "Core Interpreter Engine"
        Interp["Interpreter"]
        IncrParser["IncrementalParser"]
        IncrExec["IncrementalExecutor"]
        TransSys["Transaction System"]
        DeclColl["DeclCollector"]
    end

    subgraph "Code Transformation"
        ASTTrans["ASTTransformer"]
        ValPrint["ValuePrinterSynthesizer"]
        NullDeref["NullDerefProtectionTransformer"]
        DynLookup["DynamicLookup"]
    end

    subgraph "Execution"
        IncrJIT["IncrementalJIT"]
        ValSys["Value System"]
    end

    subgraph "Support Systems"
        LibMgr["DynamicLibraryManager"]
        LookupHelp["LookupHelper"]
    end

    UI --> MetaProc
    MetaProc --> Interp
    Interp --> IncrParser
    Interp --> IncrExec
    Interp --> LibMgr
    Interp --> LookupHelp
    IncrParser --> TransSys
    IncrParser --> DeclColl
    IncrParser --> ASTTrans
    ASTTrans --> ValPrint
    ASTTrans --> NullDeref
    ASTTrans --> DynLookup
    IncrExec --> IncrJIT
    IncrExec --> ValSys
```

Sources: [lib/Interpreter/Interpreter.h:88-92](), [lib/Interpreter/Interpreter.cpp:89-107](), [lib/Interpreter/IncrementalParser.h:50-56]()

## Key Components

### Interpreter

The `Interpreter` class serves as the central hub in Cling's architecture. It manages the incremental compilation process and provides high-level interfaces for code evaluation, declaration, and execution.

Key responsibilities include:
- Setting up the compilation environment 
- Processing user input
- Managing transactions
- Coordinating between parsing and execution

Sources: [lib/Interpreter/Interpreter.h:88-92](), [lib/Interpreter/Interpreter.cpp:203-246](), [lib/Interpreter/Interpreter.cpp:401-574]()

### IncrementalParser

The `IncrementalParser` handles the parsing and compilation of incremental C++ code input. It creates and manages transactions that represent units of compilation.

Key responsibilities include:
- Creating transactions for code units
- Collecting declarations through DeclCollector
- Managing the AST transformations
- Committing transactions for execution

Sources: [lib/Interpreter/IncrementalParser.h:50-56](), [lib/Interpreter/IncrementalParser.cpp:290-342](), [lib/Interpreter/IncrementalParser.cpp:487-502]()

### Transaction System

Transactions in Cling represent units of compilation. A transaction contains code that is parsed, compiled, and executed as a single unit.

```mermaid
stateDiagram-v2
    [*] --> "kCollecting": "beginTransaction()"
    "kCollecting" --> "kCompleted": "endTransaction()"
    "kCompleted" --> "kCommitted": "commitTransaction()"
    "kCompleted" --> "kRolledBack": "rollback request"
    "kCompleted" --> "kRolledBackWithErrors": "errors detected"
    
    "kCommitted" --> [*]
    "kRolledBack" --> [*]
    "kRolledBackWithErrors" --> [*]
```

Transaction states:
- **kCollecting**: Actively collecting declarations
- **kCompleted**: Ready for code generation 
- **kCommitted**: Successfully executed
- **kRolledBack**: Transaction undone (can be due to user request or errors)

Sources: [lib/Interpreter/IncrementalParser.cpp:487-553](), [lib/Interpreter/IncrementalParser.cpp:565-693]()

### IncrementalExecutor

The `IncrementalExecutor` is responsible for executing the compiled code using LLVM's JIT compilation infrastructure. It interfaces with the LLVM JIT system to generate and execute machine code.

Sources: [lib/Interpreter/Interpreter.cpp:268-275]()

## Execution Flow

This diagram shows how code flows through the Cling system, from user input to execution:

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["User Input"] --> UI["UserInterface"]
        UI --> MetaProc["MetaProcessor"]
        MetaProc --> |"meta commands"| MetaSema["MetaSema"]
        MetaProc --> |"C++ code"| Interpreter["Interpreter::process()"]
    end
    
    subgraph "Parsing Phase"
        Interpreter --> |"calls"| Parse["parse() or declare()"]
        Parse --> IncrParser["IncrementalParser"]
        IncrParser --> |"creates"| Trans["Transaction"]
        IncrParser --> |"collects"| Decls["Declarations"]
        Trans --> |"stores"| AST["Abstract Syntax Tree"]
    end
    
    subgraph "Transformation Phase"
        AST --> ASTTrans["ASTTransformer"]
        ASTTrans --> |"applies"| NullProt["NullDerefProtection"]
        ASTTrans --> |"applies"| ValPrint["ValuePrinting"]
        ASTTrans --> |"applies"| DynLook["DynamicLookup"]
    end
    
    subgraph "Execution Phase"
        Trans --> |"committed to"| IncrExec["IncrementalExecutor"]
        IncrExec --> |"uses"| JIT["IncrementalJIT"]
        JIT --> |"generates"| LLVMIR["LLVM IR"]
        LLVMIR --> |"compiles to"| Machine["Machine Code"]
        Machine --> |"execution produces"| Result["Execution Result"]
        Result --> |"stored in"| Value["Value object"]
    end
```

Sources: [lib/Interpreter/Interpreter.cpp:816-852](), [lib/Interpreter/IncrementalParser.cpp:565-693]()

## Integration Capabilities

Cling can be integrated into other applications as a library, providing C++ interpretation capabilities. This is demonstrated by the demo application that shows how to:

1. Use Cling as a library in a compiled application
2. Pass values between compiled and interpreted code
3. Call compiled functions from interpreted code and vice versa

```mermaid
graph TD
    subgraph "Using Cling as a Library"
        App["Host Application"] --> |"creates"| Interp["cling::Interpreter"]
        App --> |"calls"| Process["Interpreter::process()"]
        App --> |"calls"| Declare["Interpreter::declare()"]
        App --> |"retrieves"| Value["cling::Value"]
        Interp --> |"uses"| CI["clang::CompilerInstance"]
        Process --> |"executes"| Code["C++ Code"]
        Code --> |"produces"| Result["Result"]
        Result --> Value
    end
```

Sources: [tools/demo/cling-demo.cpp:10-82]()

## Build System

Cling is built using CMake, which generates either a standalone application or libraries that can be integrated into other projects.

Main components that can be built:
- **cling executable**: The standalone REPL application
- **libcling**: The shared library providing Cling's functionality
- **clingInterpreter**: Core interpreter functionality
- **clingUserInterface**: User interface components
- **clingUtils**: Utility functions

Sources: [CMakeLists.txt:99-101](), [tools/driver/CMakeLists.txt:10-110](), [cmake/modules/CMakeLists.txt:1-70]()

## Table of Core Libraries

| Library | Purpose | Key Components |
|---------|---------|----------------|
| clingInterpreter | Core interpreter functionality | Interpreter, IncrementalParser, Transaction |
| clingUserInterface | User interaction | UserInterface, MetaProcessor |
| clingMetaProcessor | Command processing | MetaProcessor, MetaSema |
| clingUtils | Support utilities | AST utilities, path handling, output formatting |

Sources: [tools/driver/CMakeLists.txt:14-22](), [CMakeLists.txt:481-482]()

## APIs and Entry Points

The main entry points for using Cling programmatically are:

| Method | Purpose | Location |
|--------|---------|----------|
| `Interpreter::process()` | Compiles and executes C++ code | [lib/Interpreter/Interpreter.h:528-530]() |
| `Interpreter::declare()` | Compiles declarations without execution | [lib/Interpreter/Interpreter.h:601]() |
| `Interpreter::evaluate()` | Evaluates expressions | [lib/Interpreter/Interpreter.h:615]() |
| `Interpreter::loadLibrary()` | Loads shared libraries | [lib/Interpreter/Interpreter.h:670-671]() |

Sources: [lib/Interpreter/Interpreter.h:519-680]()

For more detailed information about specific components:
- For code compilation and execution details, see the Core Interpreter Engine [page](#2)
- For transaction management, see the Transaction System [page](#3)
- For meta commands, see the Meta Command System [page](#4)
- For library management, see the Library Management [page](#5)

---

