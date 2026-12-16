<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 1 Z3 Overview · fetched 2026-11-19 -->

# Z3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/JAVA_IDE_SETUP.md](doc/JAVA_IDE_SETUP.md)
- [examples/c++/example.cpp](examples/c++/example.cpp)
- [examples/java/PolymorphicDatatypeExample.java](examples/java/PolymorphicDatatypeExample.java)
- [examples/java/README](examples/java/README)
- [src/api/api_ast.cpp](src/api/api_ast.cpp)
- [src/api/api_context.cpp](src/api/api_context.cpp)
- [src/api/api_context.h](src/api/api_context.h)
- [src/api/api_seq.cpp](src/api/api_seq.cpp)
- [src/api/api_solver.cpp](src/api/api_solver.cpp)
- [src/api/api_util.h](src/api/api_util.h)
- [src/api/c++/z3++.h](src/api/c++/z3++.h)
- [src/api/dotnet/Context.cs](src/api/dotnet/Context.cs)
- [src/api/java/Context.java](src/api/java/Context.java)
- [src/api/java/README](src/api/java/README)
- [src/api/java/TypeVarSort.java](src/api/java/TypeVarSort.java)
- [src/api/java/manifest](src/api/java/manifest)
- [src/api/python/z3/z3.py](src/api/python/z3/z3.py)
- [src/api/z3_api.h](src/api/z3_api.h)
- [src/ast/ast.cpp](src/ast/ast.cpp)
- [src/ast/ast.h](src/ast/ast.h)
- [src/ast/recfun_decl_plugin.cpp](src/ast/recfun_decl_plugin.cpp)
- [src/ast/recfun_decl_plugin.h](src/ast/recfun_decl_plugin.h)
- [src/sat/smt/recfun_solver.cpp](src/sat/smt/recfun_solver.cpp)
- [src/sat/smt/recfun_solver.h](src/sat/smt/recfun_solver.h)
- [src/smt/theory_recfun.cpp](src/smt/theory_recfun.cpp)
- [src/smt/theory_recfun.h](src/smt/theory_recfun.h)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Z3 Theorem Prover architecture, its purpose as an SMT (Satisfiability Modulo Theories) solver, and an overview of its major architectural components and subsystems. Z3 is designed to solve decision problems over various logical theories, producing models for satisfiable formulas and proofs for unsatisfiable ones.

This overview covers:
- High-level system architecture and component organization.
- Data flow from Abstract Syntax Trees (ASTs) to the SAT/SMT engines.
- The relationship between the core CDCL SAT solver and SMT theory orchestration.
- API layers and language bindings.

## What is Z3?

Z3 is a high-performance SMT solver developed at Microsoft Research [src/api/python/z3/z3.py:9-13](). It determines the satisfiability of logical formulas and is used in software/hardware verification, constraint solving, and analysis of hybrid systems [src/api/python/z3/z3.py:11-13](). It supports a wide range of theories including:
- **Boolean Logic**: The foundation for all reasoning in Z3.
- **Arithmetic**: Linear and non-linear integer and real arithmetic [examples/c++/example.cpp:45-67]().
- **Bit-Vectors**: Fixed-width machine integers [examples/c++/example.cpp:206-219]().
- **Arrays and Sets**: Functional arrays and finite sets.
- **Sequences and Strings**: Reasoning about variable-length sequences and strings [src/api/java/Context.java:178-185]().
- **Floating-Point**: IEEE 754 floating-point arithmetic.
- **Recursive Functions**: Support for user-defined recursive definitions [src/api/api_ast.cpp:128-140]().

Sources: [src/api/python/z3/z3.py:9-45](), [examples/c++/example.cpp:1-240](), [src/api/z3_api.h:138-156]()

## High-Level Architecture

Z3's architecture is structured in layers, moving from user-facing APIs through a solver abstraction layer down to the core engines and theory plugins.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "API_Layer"
        C_API["z3_api.h (C API)"]
        Python_API["z3.py (Python)"]
        CPP_API["z3++.h (C++)"]
        Java_API["Context.java (Java)"]
        DotNet_API["Context.cs (.NET)"]
    end
    
    subgraph "Solver_Abstraction"
        Z3_Solver_Ref["Z3_solver_ref (api_solver.cpp)"]
        Solver_IF["solver (Interface)"]
    end
    
    subgraph "Core_Engines"
        SMT_Context["smt::context (Orchestrator)"]
        SAT_Core["sat::solver (CDCL Engine)"]
        RecFun_Plugin["recfun::decl::plugin"]
    end
    
    subgraph "Foundation"
        AST_Manager["ast_manager (Expression Factory)"]
        Param_System["parameter / decl_info"]
    end

    Python_API --> C_API
    CPP_API --> C_API
    Java_API --> C_API
    DotNet_API --> C_API
    C_API --> Z3_Solver_Ref
    
    Z3_Solver_Ref --> Solver_IF
    Solver_IF --> SMT_Context
    Solver_IF --> SAT_Core
    
    SMT_Context --> AST_Manager
    SAT_Core --> AST_Manager
    AST_Manager --> Param_System
    SMT_Context --> RecFun_Plugin
```

Sources: [src/api/api_solver.cpp:183-205](), [src/api/api_context.cpp:125-157](), [src/api/c++/z3++.h:191-235](), [src/api/python/z3/z3.py:190-221]()

## Key Components

### AST Manager (`ast_manager`)
The `ast_manager` is the central repository for all expressions, sorts, and function declarations. It implements **hash-consing** to ensure that structurally identical expressions share the same memory address, and uses reference counting for memory management [src/api/api_context.cpp:71-80](). It also supports **parameterized declarations** where sorts or functions can carry extra data (e.g., bit-vector width) via the `parameter` class [src/ast/ast.h:103-120]().

### SAT Solver Core (`sat::solver`)
The SAT core is a high-performance CDCL engine. It is integrated into the SMT solving process and can also be used directly for Boolean problems. The `Z3_mk_simple_solver` function typically initializes a solver that leverages these core SAT capabilities [src/api/api_solver.cpp:183-193]().

### SMT Context (`api::context`)
The `api::context` manages the lifecycle of all Z3 objects and global configuration [src/api/api_context.cpp:125-157](). It tracks allocated objects, handles error codes, and manages plugins for different theories like bit-vectors (`m_bv_fid`), arrays (`m_array_fid`), and recursive functions (`m_recfun`) [src/api/api_context.cpp:145-155]().

Sources: [src/ast/ast.h:1-204](), [src/api/api_context.cpp:43-108](), [src/api/api_solver.cpp:145-181]()

## Formula Processing and Data Flow

Z3 processes formulas through a pipeline that transforms high-level expressions into a form suitable for the core engines.

### AST to Solver Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        User_Code["User Logic (Python/C++)"]
    end

    subgraph "Code Entity Space"
        MK_INT["Z3_mk_int_symbol"]
        MK_APP["Z3_mk_app"]
        AST_TRAIL["save_ast_trail"]
        SOLVER_ASSERT["Z3_solver_assert"]
    end

    User_Code --> MK_INT
    MK_INT --> MK_APP
    MK_APP --> AST_TRAIL
    AST_TRAIL --> SOLVER_ASSERT
```

1. **Symbol Creation**: Users create symbols (integer or string based) via `Z3_mk_int_symbol` or `Z3_mk_string_symbol` [src/api/api_ast.cpp:51-76]().
2. **Expression Construction**: Applications of functions are created via `Z3_mk_app`, which performs type checking and substitution for polymorphic functions [src/api/api_ast.cpp:183-205]().
3. **Tracking**: Created ASTs are stored in the `ast_trail` within the context to manage their lifetime [src/api/api_ast.cpp:88-89]().
4. **Assertion**: Formulas are asserted into a `Z3_solver`, which routes them to the underlying engine (e.g., `smt::solver` or `sat::solver`) [src/api/api_solver.cpp:135-143]().

Sources: [src/api/api_ast.cpp:51-205](), [src/api/api_solver.cpp:135-159](), [src/api/api_context.cpp:219-233]()

## API Architecture and Bindings

Z3 exposes its functionality through a multi-layered API. The foundation is a stable **C API** (`z3_api.h`), which defines opaque pointers for all Z3 objects such as `Z3_context`, `Z3_ast`, and `Z3_solver` [src/api/z3_api.h:7-35]().

- **C++ API**: A thin layer (`z3++.h`) providing smart pointers, operator overloading, and exception handling [src/api/c++/z3++.h:4-15]().
- **Python API**: The `z3.py` module provides a "Pythonic" interface, using a global default context for convenience [src/api/python/z3/z3.py:190-200]().
- **Java and .NET**: These bindings wrap the C API using JNI and P/Invoke respectively, providing object-oriented access to Z3's features [src/api/java/Context.java:36-82](), [src/api/dotnet/Context.cs:33-83]().

### API Mapping Example

| Feature | C API | C++ API | Python API |
| :--- | :--- | :--- | :--- |
| Create Context | `Z3_mk_context_rc` | `z3::context` | `z3.Context()` |
| Create Integer | `Z3_mk_int` | `c.int_val(n)` | `z3.IntVal(n)` |
| Assert | `Z3_solver_assert` | `s.add(expr)` | `s.add(expr)` |
| Check | `Z3_solver_check` | `s.check()` | `s.check()` |

Sources: [src/api/z3_api.h:7-91](), [src/api/c++/z3++.h:1-235](), [src/api/python/z3/z3.py:1-240](), [src/api/java/Context.java:1-260]()

---

