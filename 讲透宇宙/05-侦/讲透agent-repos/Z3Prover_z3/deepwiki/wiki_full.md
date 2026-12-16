# Page: Z3 Overview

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

# Page: Core Solver Architecture

# Core Solver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/ast.cpp](src/ast/ast.cpp)
- [src/ast/ast.h](src/ast/ast.h)
- [src/ast/recfun_decl_plugin.cpp](src/ast/recfun_decl_plugin.cpp)
- [src/ast/recfun_decl_plugin.h](src/ast/recfun_decl_plugin.h)
- [src/sat/sat_config.cpp](src/sat/sat_config.cpp)
- [src/sat/sat_config.h](src/sat/sat_config.h)
- [src/sat/sat_lookahead.cpp](src/sat/sat_lookahead.cpp)
- [src/sat/sat_lookahead.h](src/sat/sat_lookahead.h)
- [src/sat/sat_model_converter.cpp](src/sat/sat_model_converter.cpp)
- [src/sat/sat_model_converter.h](src/sat/sat_model_converter.h)
- [src/sat/sat_simplifier.cpp](src/sat/sat_simplifier.cpp)
- [src/sat/sat_solver.cpp](src/sat/sat_solver.cpp)
- [src/sat/sat_solver.h](src/sat/sat_solver.h)
- [src/sat/sat_solver/inc_sat_solver.cpp](src/sat/sat_solver/inc_sat_solver.cpp)
- [src/sat/smt/recfun_solver.cpp](src/sat/smt/recfun_solver.cpp)
- [src/sat/smt/recfun_solver.h](src/sat/smt/recfun_solver.h)
- [src/sat/tactic/goal2sat.cpp](src/sat/tactic/goal2sat.cpp)
- [src/sat/tactic/goal2sat.h](src/sat/tactic/goal2sat.h)
- [src/sat/tactic/sat_tactic.cpp](src/sat/tactic/sat_tactic.cpp)
- [src/shell/dimacs_frontend.cpp](src/shell/dimacs_frontend.cpp)
- [src/smt/smt_conflict_resolution.cpp](src/smt/smt_conflict_resolution.cpp)
- [src/smt/smt_conflict_resolution.h](src/smt/smt_conflict_resolution.h)
- [src/smt/smt_consequences.cpp](src/smt/smt_consequences.cpp)
- [src/smt/smt_context.cpp](src/smt/smt_context.cpp)
- [src/smt/smt_context.h](src/smt/smt_context.h)
- [src/smt/smt_context_pp.cpp](src/smt/smt_context_pp.cpp)
- [src/smt/smt_internalizer.cpp](src/smt/smt_internalizer.cpp)
- [src/smt/smt_kernel.cpp](src/smt/smt_kernel.cpp)
- [src/smt/smt_kernel.h](src/smt/smt_kernel.h)
- [src/smt/smt_solver.cpp](src/smt/smt_solver.cpp)
- [src/smt/theory_recfun.cpp](src/smt/theory_recfun.cpp)
- [src/smt/theory_recfun.h](src/smt/theory_recfun.h)
- [src/solver/combined_solver.cpp](src/solver/combined_solver.cpp)
- [src/solver/solver.cpp](src/solver/solver.cpp)
- [src/solver/solver.h](src/solver/solver.h)
- [src/solver/solver_pool.cpp](src/solver/solver_pool.cpp)
- [src/solver/tactic2solver.cpp](src/solver/tactic2solver.cpp)

</details>



## Purpose and Scope

This document provides an overview of Z3's core solver architecture, covering the foundational components from Abstract Syntax Tree (AST) representation through Boolean satisfiability (SAT) solving and Satisfiability Modulo Theories (SMT) integration. It describes the layered architecture that enables Z3 to solve complex logical formulas by combining efficient SAT solving with theory-specific reasoning.

For details on specific subsystems:
- AST management and expression representation: see [AST and Expression Management](#2.1)
- SAT solver implementation: see [SAT Solver Core](#2.2)  
- SMT context and theory plugins: see [SMT Context and Theory Integration](#2.3)
- Solver configuration and logic detection: see [Solver Configuration and Setup](#2.4)

## Architectural Layers

Z3's solver architecture is organized into distinct layers, each with specific responsibilities. The layering enables modularity, facilitates incremental solving, and allows different solving strategies to be combined.

### Layer Overview

```mermaid
graph TB
    subgraph "Solver Abstraction Layer"
        SolverIF["solver interface<br/>(solver.h)"]
        SMTSolver["smt_solver"]
        TacticSolver["tactic2solver"]
        CombinedSolver["combined_solver"]
        IncSATSolver["inc_sat_solver<br/>(inc_sat_solver.cpp)"]
    end
    
    subgraph "SMT Frontend Layer"
        SMTKernel["smt::kernel<br/>(smt_kernel.h)"]
        Setup["smt::setup<br/>(smt_setup.h)"]
    end
    
    subgraph "SMT Core Layer"
        SMTContext["smt::context<br/>(smt_context.h)"]
        Internalize["internalization<br/>(smt_internalizer.cpp)"]
        ConflictRes["smt::conflict_resolution<br/>(smt_conflict_resolution.h)"]
    end
    
    subgraph "SAT Core Layer"
        SATSolver["sat::solver<br/>(sat_solver.h)"]
        Lookahead["sat::lookahead<br/>(sat_lookahead.h)"]
        Simplifier["sat::simplifier<br/>(sat_simplifier.h)"]
    end
    
    subgraph "Theory Layer"
        TheoryBase["theory base class<br/>(smt_theory.h)"]
        TheoryPlugins["theory plugins<br/>arithmetic, arrays, etc"]
    end
    
    subgraph "AST Layer"
        ASTManager["ast_manager<br/>(ast.h)"]
        Expr["expr, app, quantifier<br/>AST nodes"]
        DeclPlugin["decl_plugin<br/>(ast.h)"]
    end
    
    SolverIF --> SMTSolver
    SolverIF --> TacticSolver
    SolverIF --> CombinedSolver
    SolverIF --> IncSATSolver
    
    SMTSolver --> SMTKernel
    IncSATSolver --> SATSolver
    
    SMTKernel --> SMTContext
    SMTContext --> Internalize
    SMTContext --> ConflictRes
    SMTContext --> SATSolver
    SMTContext --> TheoryBase
    
    TheoryBase --> TheoryPlugins
    
    SATSolver --> Lookahead
    SATSolver --> Simplifier
    
    SMTContext --> ASTManager
    ASTManager --> Expr
    ASTManager --> DeclPlugin
```
Sources: [src/smt/smt_context.h:83-192](), [src/solver/solver.h:50-100](), [src/sat/sat_solver.h:89-180](), [src/ast/ast.h:68-70](), [src/sat/sat_solver/inc_sat_solver.cpp:50-102]()

### Layer Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **Solver Abstraction** | `solver`, `smt_solver`, `inc_sat_solver` | Unified interface for external APIs, incremental solving, strategy selection [src/solver/solver.h:50-98]() |
| **SMT Frontend** | `smt::kernel`, `smt::setup` | Logic detection, theory registration, parameter configuration [src/smt/smt_setup.h:20-50]() |
| **SMT Core** | `smt::context` | Formula internalization, theory orchestration, congruence closure [src/smt/smt_context.h:83-180]() |
| **SAT Core** | `sat::solver` | CDCL algorithm, clause learning, boolean constraint propagation [src/sat/sat_solver.h:89-150]() |
| **Theory** | `theory` plugins | Domain-specific reasoning (arithmetic, arrays, bit-vectors, etc.) [src/smt/smt_theory.h:20-100]() |
| **AST** | `ast_manager`, `expr`, `decl_plugin` | Expression representation, hash-consing, reference counting [src/ast/ast.h:68-70]() |

## AST Layer

The AST layer provides the foundation for representing logical formulas. It implements hash-consing for structural sharing and a plugin-based type system.

- **`ast_manager`**: Central factory for creating AST nodes and managing their lifecycle via reference counting.
- **`expr`**: Base class for expressions including applications (`app`), variables (`var`), and quantifiers. [src/ast/ast.h:68-70]()
- **`parameter`**: Used to decorate sorts and declarations with extra information such as integers, symbols, or rationals. [src/ast/ast.h:103-133]()
- **`decl_plugin`**: Plugin interface for extending Z3 with new function symbols and sorts, such as those for arithmetic or arrays. [src/ast/ast.cpp:68-72]()

Sources: [src/ast/ast.h:103-204](), [src/ast/ast.cpp:44-73](), [src/ast/ast.cpp:158-164]()

## SAT Solver Core

The `sat::solver` implements a high-performance CDCL engine. It is used both as a standalone SAT solver and as the boolean foundation for the new SMT engine (`euf::solver`).

### Core SAT Components
- **CDCL Engine**: The main solver loop, managing variable activity, restarts, and conflict analysis. [src/sat/sat_solver.cpp:43-87]()
- **Simplifier**: Performs advanced preprocessing and inprocessing including subsumption, variable elimination, and blocked clause removal. [src/sat/sat_simplifier.cpp:187-227]()
- **Lookahead**: Implements a lookahead SAT solver for hard combinatorial problems using heuristics like March. [src/sat/sat_lookahead.cpp:209-225]()
- **Internalizer**: The `goal2sat` component compiles AST goals into SAT literals and clauses, maintaining a map between the two. [src/sat/tactic/goal2sat.cpp:49-88]()

Sources: [src/sat/sat_solver.h:89-180](), [src/sat/sat_simplifier.h:62-115](), [src/sat/sat_lookahead.h:67-150](), [src/sat/tactic/goal2sat.cpp:79-110]()

## SMT Context and Theory Integration

The `smt::context` orchestrates the interaction between boolean reasoning, equality reasoning (E-graph), and theory plugins.

### Internalization Process
Internalization converts AST expressions into internal `bool_var` and `enode` structures. This is managed by `smt::context` and often involves a topological sort to prevent stack overflows on deep formulas.

```mermaid
graph LR
    Expr["expr* (AST)"]
    Context["smt::context"]
    Internalizer["smt_internalizer.cpp"]
    
    Expr -->|top_sort_expr| Context
    Context -->|ts_visit_children| Internalizer
    Internalizer -->|create| BoolVar["bool_var"]
    Internalizer -->|create| Enode["enode"]
    Internalizer -->|update_generation| Context
```
Sources: [src/smt/smt_internalizer.cpp:104-115](), [src/smt/smt_internalizer.cpp:218-221](), [src/smt/smt_context.h:126-131]()

### Theory Orchestration
The `smt::context` manages a set of theory plugins via `m_theories`. Theories communicate back to the context via propagation queues for equalities (`m_eq_propagation_queue`) and theory-specific literals.

Sources: [src/smt/smt_context.h:158-172](), [src/smt/smt_context.cpp:51-100]()

## Solver Abstraction Layer

The `solver` class provides the high-level API for interacting with Z3. 

- **`smt_solver`**: Wraps the legacy SMT context (`smt::context`) for general SMT solving. [src/smt/smt_solver.cpp:33-112]()
- **`inc_sat_solver`**: An incremental solver based on the SAT core, capable of handling theories like EUF via the `sat::extension` mechanism. [src/sat/sat_solver/inc_sat_solver.cpp:50-107]()
- **`combined_solver`**: Combines multiple solver strategies to handle different logics efficiently. [src/solver/combined_solver.cpp:46-154]()

Sources: [src/solver/solver.h:57-224](), [src/sat/sat_solver/inc_sat_solver.cpp:125-155]()

## Summary

Z3's architecture is built on a foundation of shared ASTs, orchestrated by an SMT context that delegates boolean reasoning to a SAT solver and domain-specific reasoning to theory plugins. The solver interface abstracts these complexities, providing a unified way to assert formulas and check satisfiability.

Sources: [src/smt/smt_context.h:83-280](), [src/sat/sat_solver.h:89-180](), [src/ast/ast.h:68-91]()

---

# Page: AST and Expression Management

# AST and Expression Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_solver.h](src/api/api_solver.h)
- [src/ast/act_cache.cpp](src/ast/act_cache.cpp)
- [src/ast/act_cache.h](src/ast/act_cache.h)
- [src/ast/ast.cpp](src/ast/ast.cpp)
- [src/ast/ast.h](src/ast/ast.h)
- [src/ast/ast_pp_util.cpp](src/ast/ast_pp_util.cpp)
- [src/ast/ast_pp_util.h](src/ast/ast_pp_util.h)
- [src/ast/ast_smt2_pp.cpp](src/ast/ast_smt2_pp.cpp)
- [src/ast/ast_smt2_pp.h](src/ast/ast_smt2_pp.h)
- [src/ast/ast_smt_pp.cpp](src/ast/ast_smt_pp.cpp)
- [src/ast/ast_smt_pp.h](src/ast/ast_smt_pp.h)
- [src/ast/converters/converter.h](src/ast/converters/converter.h)
- [src/ast/decl_collector.cpp](src/ast/decl_collector.cpp)
- [src/ast/decl_collector.h](src/ast/decl_collector.h)
- [src/ast/expr_delta_pair.h](src/ast/expr_delta_pair.h)
- [src/ast/expr_stat.h](src/ast/expr_stat.h)
- [src/ast/normal_forms/elim_term_ite.cpp](src/ast/normal_forms/elim_term_ite.cpp)
- [src/ast/pattern/pattern_inference.cpp](src/ast/pattern/pattern_inference.cpp)
- [src/ast/pattern/pattern_inference.h](src/ast/pattern/pattern_inference.h)
- [src/ast/recfun_decl_plugin.cpp](src/ast/recfun_decl_plugin.cpp)
- [src/ast/recfun_decl_plugin.h](src/ast/recfun_decl_plugin.h)
- [src/ast/rewriter/rewriter.cpp](src/ast/rewriter/rewriter.cpp)
- [src/ast/rewriter/rewriter.h](src/ast/rewriter/rewriter.h)
- [src/ast/rewriter/rewriter_def.h](src/ast/rewriter/rewriter_def.h)
- [src/ast/substitution/expr_offset_map.h](src/ast/substitution/expr_offset_map.h)
- [src/ast/substitution/var_offset_map.h](src/ast/substitution/var_offset_map.h)
- [src/ast/well_sorted.cpp](src/ast/well_sorted.cpp)
- [src/cmd_context/parametric_cmd.h](src/cmd_context/parametric_cmd.h)
- [src/sat/smt/recfun_solver.cpp](src/sat/smt/recfun_solver.cpp)
- [src/sat/smt/recfun_solver.h](src/sat/smt/recfun_solver.h)
- [src/smt/theory_recfun.cpp](src/smt/theory_recfun.cpp)
- [src/smt/theory_recfun.h](src/smt/theory_recfun.h)
- [src/test/bits.cpp](src/test/bits.cpp)
- [src/test/chashtable.cpp](src/test/chashtable.cpp)
- [src/test/memory.cpp](src/test/memory.cpp)
- [src/test/mpfx.cpp](src/test/mpfx.cpp)
- [src/test/prime_generator.cpp](src/test/prime_generator.cpp)
- [src/util/bit_util.cpp](src/util/bit_util.cpp)
- [src/util/bit_util.h](src/util/bit_util.h)
- [src/util/env_params.cpp](src/util/env_params.cpp)
- [src/util/hash.h](src/util/hash.h)
- [src/util/memory_manager.cpp](src/util/memory_manager.cpp)
- [src/util/memory_manager.h](src/util/memory_manager.h)
- [src/util/mutex.h](src/util/mutex.h)
- [src/util/prime_generator.cpp](src/util/prime_generator.cpp)
- [src/util/prime_generator.h](src/util/prime_generator.h)
- [src/util/rational.cpp](src/util/rational.cpp)
- [src/util/rlimit.cpp](src/util/rlimit.cpp)
- [src/util/rlimit.h](src/util/rlimit.h)
- [src/util/sign.h](src/util/sign.h)
- [src/util/symbol.cpp](src/util/symbol.cpp)
- [src/util/top_sort.h](src/util/top_sort.h)
- [src/util/tptr.h](src/util/tptr.h)
- [src/util/util.cpp](src/util/util.cpp)
- [src/util/util.h](src/util/util.h)

</details>



This page documents Z3's Abstract Syntax Tree (AST) implementation, which provides the foundational data structures for representing logical formulas and terms. It covers the AST node hierarchy, hash-consing for structural sharing, reference counting for memory management, the declaration plugin system for extensibility, and the parameter system for encoding additional information in sorts and function declarations.

For information about how ASTs are rewritten and simplified, see section 6.2 (Simplifier Pipeline). For theory-specific AST construction, see section 3 (Theory Solvers).

---

## AST Node Type Hierarchy

Z3's AST nodes form a class hierarchy rooted at the `ast` base class. All AST nodes are allocated and managed by `ast_manager`, which ensures hash-consing and proper reference counting.

**AST Node Class Hierarchy**

```mermaid
graph TD
    ast["ast<br/>(base class)"]
    decl["decl<br/>(declarations)"]
    expr["expr<br/>(expressions)"]
    
    sort["sort"]
    func_decl["func_decl"]
    
    app["app<br/>(application)"]
    var["var<br/>(variable)"]
    quantifier["quantifier"]
    
    ast --> decl
    ast --> expr
    
    decl --> sort
    decl --> func_decl
    
    expr --> app
    expr --> var
    expr --> quantifier
```

The `ast_kind` enumeration distinguishes the five concrete AST node types:

| AST Kind | Class | Purpose |
|----------|-------|---------|
| `AST_APP` | `app` | Function application `f(arg₁, ..., argₙ)` |
| `AST_VAR` | `var` | Bound variable (de Bruijn indexed) |
| `AST_QUANTIFIER` | `quantifier` | Quantified formula `∀x. φ` or `∃x. φ` |
| `AST_SORT` | `sort` | Type/sort declaration |
| `AST_FUNC_DECL` | `func_decl` | Function/predicate declaration |

**Sources:** [src/ast/ast.h:454-455](), [src/ast/ast.h:459-539](), [src/ast/ast.h:581-611](), [src/ast/ast.h:618-634](), [src/ast/ast.h:641-674](), [src/ast/ast.h:684-695](), [src/ast/ast.h:714-725](), [src/ast/ast.cpp:288-292]()

---

## Core AST Classes and Their Roles

**Key AST Infrastructure Components**

```mermaid
graph LR
    subgraph "AST Creation & Management"
        ast_manager["ast_manager<br/>Factory for all AST nodes"]
        ast_table["ast_table<br/>Hash-consing table"]
    end
    
    subgraph "AST Base Infrastructure"
        ast["ast<br/>m_id, m_ref_count, m_hash"]
        parameter["parameter<br/>Extra info (int, rational, AST, etc)"]
        family_manager["family_manager<br/>Maps family names to IDs"]
    end
    
    subgraph "Declaration System"
        decl_info["decl_info<br/>family_id, decl_kind, parameters"]
        sort_info["sort_info<br/>extends decl_info with sort_size"]
        func_decl_info["func_decl_info<br/>extends decl_info with properties"]
        decl_plugin["decl_plugin<br/>Abstract plugin interface"]
    end
    
    ast_manager --> ast_table
    ast_manager --> family_manager
    ast_manager --> decl_plugin
    
    decl_info --> parameter
    sort_info --> decl_info
    func_decl_info --> decl_info
    
    ast --> decl_info
```

**Sources:** [src/ast/ast.h:459-539](), [src/ast/ast.h:100-201](), [src/ast/ast.h:220-246](), [src/ast/ast.h:265-295](), [src/ast/ast.h:357-383](), [src/ast/ast.h:395-444]()

### The `ast` Base Class

Every AST node inherits from `ast` and contains:

- **`m_id`**: Unique identifier assigned by `ast_manager`.
- **`m_ref_count`**: Reference count for memory management.
- **`m_hash`**: Cached hash value for hash-consing.
- **`m_kind`**: AST node type (app, var, quantifier, sort, func_decl).
- **Marks**: Two general-purpose marks (`m_mark1`, `m_mark2`) for traversal algorithms.

**Sources:** [src/ast/ast.h:459-539]()

### Declarations: `sort` and `func_decl`

The `decl` class is a common base for `sort` (type declarations) and `func_decl` (function/predicate declarations):

- **`m_name`**: Symbol name.
- **`m_info`**: Pointer to `decl_info` containing family ID, kind, and parameters.
- **`m_id`**: Unique ID (in a separate range from expression IDs).

Function declarations additionally store:
- **`m_arity`**: Number of parameters.
- **`m_range`**: Return sort.
- **`m_domain`**: Array of parameter sorts.

**Sources:** [src/ast/ast.h:581-611](), [src/ast/ast.h:618-634](), [src/ast/ast.h:641-674]()

### Expressions: `app`, `var`, `quantifier`

The `expr` class is the base for all expression nodes:

- **`app`** (application): Represents `f(arg₁, ..., argₙ)` with a `func_decl` and argument array.
- **`var`** (variable): Bound variable with de Bruijn index and sort.
- **`quantifier`**: Forall/exists quantifier with bound variables, body, patterns, and weight.

Applications track additional metadata in `app_flags`:
- **`m_depth`**: Nesting depth of the expression.
- **`m_ground`**: True if no free variables.
- **`m_has_quantifiers`**: True if contains nested quantifiers.

**Sources:** [src/ast/ast.h:714-795](), [src/ast/ast.h:797-828](), [src/ast/ast.h:830-915]()

---

## Hash-Consing and Structural Sharing

Z3 uses **hash-consing** to ensure that structurally equivalent AST nodes share the same memory representation. This provides several benefits:
- **Memory efficiency**: Identical subterms are stored only once.
- **Fast equality checking**: Pointer equality implies structural equality.
- **Canonical representation**: Each distinct term has exactly one representation.

**Hash-Consing Process Flow**

```mermaid
graph TD
    Request["mk_app(f, args)"]
    ComputeHash["Compute hash from<br/>f and args"]
    LookupTable["Lookup in ast_table"]
    
    Found{Found?}
    CreateNew["Allocate new app node<br/>Set m_id, m_hash"]
    InsertTable["Insert into ast_table"]
    IncRef["Increment ref count"]
    Return["Return AST node"]
    
    Request --> ComputeHash
    ComputeHash --> LookupTable
    LookupTable --> Found
    Found -->|Yes| IncRef
    Found -->|No| CreateNew
    CreateNew --> InsertTable
    InsertTable --> IncRef
    IncRef --> Return
```

**Sources:** [src/ast/ast.cpp:411-476](), [src/ast/ast.cpp:478-548](), [src/ast/ast.cpp:550-608]()

### The `ast_table` Hash Table

The `ast_table` class implements a custom hash table for AST nodes:

- Uses open addressing with chaining for collision resolution.
- Hash function combines node kind, declaration, and children hashes.
- Nodes are compared using `compare_nodes()` which performs deep structural comparison.
- Table is automatically resized when load factor exceeds threshold.

**Key functions:**
- `get_node_hash()`: Computes hash value for an AST node [src/ast/ast.cpp:516-548]().
- `compare_nodes()`: Deep structural comparison [src/ast/ast.cpp:411-476]().
- `push_erase()`: Removes node during deletion [src/ast/ast.cpp:550-588]().

**Sources:** [src/ast/ast.h:1117-1198](), [src/ast/ast.cpp:411-548]()

---

## Reference Counting and Memory Management

Z3 uses **reference counting** to manage AST node lifetimes. Each AST node has a `m_ref_count` field that tracks how many references exist to it.

**Reference Counting Operations**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Increment | `ast_manager::inc_ref(ast*)` | Add a new reference |
| Decrement | `ast_manager::dec_ref(ast*)` | Remove a reference |
| Array increment | `ast_manager::inc_array_ref(n, ast**)` | Increment array of ASTs |
| Array decrement | `ast_manager::dec_array_ref(n, ast**)` | Decrement array of ASTs |

When `m_ref_count` reaches zero, the node is:
1. Removed from the `ast_table`.
2. Recursively decrements references to children.
3. Deallocated (or cached for reuse).

**Smart Pointer Wrappers**

Z3 provides RAII wrappers for automatic reference management:

- **`obj_ref<T>`**: Generic smart pointer template.
- **`ast_ref`**: Smart pointer for AST nodes.
- **`expr_ref`**: Smart pointer for expressions.
- **`sort_ref`**: Smart pointer for sorts.
- **`func_decl_ref`**: Smart pointer for function declarations.
- **`ref_vector<T>`**: Vector of smart pointers.
- **`ref_buffer<T>`**: Buffer of smart pointers.

**Sources:** [src/ast/ast.h:2149-2177](), [src/ast/ast.h:2275-2337](), [src/ast/ast.h:2339-2418](), [src/util/obj_ref.h:14-118]()

---

## The Parameter System

The `parameter` class encodes additional information that can be attached to sorts and function declarations. Parameters support multiple types stored in a `std::variant`:

**Parameter Types**

| Type | Usage Example |
|------|---------------|
| `PARAM_INT` | Bit-vector size: `(_ BitVec 32)` |
| `PARAM_RATIONAL` | Numeric literals |
| `PARAM_AST` | Nested AST references |
| `PARAM_SYMBOL` | Symbolic names |
| `PARAM_ZSTRING` | String literals |
| `PARAM_DOUBLE` | Floating-point values |
| `PARAM_EXTERNAL` | Plugin-specific data (e.g., algebraic numbers) |

**Sources:** [src/ast/ast.h:100-201](), [src/ast/ast.cpp:42-125]()

### Parameter Lifecycle Management

Parameters have lifecycle hooks that integrate with the AST manager:

```mermaid
graph LR
    Create["Parameter created"]
    Attach["Attached to decl_info"]
    InitEH["init_eh() called<br/>Inc ref if PARAM_AST"]
    Use["Used in declarations"]
    DelEH["del_eh() called<br/>Dec ref or plugin cleanup"]
    Destroy["Parameter destroyed"]
    
    Create --> Attach
    Attach --> InitEH
    InitEH --> Use
    Use --> DelEH
    DelEH --> Destroy
```

- **`init_eh()`**: Called when parameter is attached to a declaration; increments AST references [src/ast/ast.cpp:56-60]().
- **`del_eh()`**: Called before declaration is deleted; decrements AST references or invokes plugin cleanup [src/ast/ast.cpp:62-73]().

**Sources:** [src/ast/ast.cpp:42-77]()

---

## Declaration Plugins and Extensibility

Z3's type system is **extensible** through the declaration plugin mechanism. Each theory (arithmetic, bit-vectors, arrays, etc.) implements a `decl_plugin` that defines:

1. How to create sorts for that theory.
2. How to create function declarations for theory-specific operations.
3. Value checking and semantic operations.

**Declaration Plugin Architecture**

```mermaid
graph TD
    subgraph "Plugin Management"
        ast_manager["ast_manager"]
        family_manager["family_manager<br/>Symbol → family_id"]
    end
    
    subgraph "Abstract Interface"
        decl_plugin["decl_plugin<br/>Abstract base class"]
    end
    
    subgraph "Concrete Theory Plugins"
        basic_plugin["basic_decl_plugin<br/>Bool, equality, ITE"]
        arith_plugin["arith_decl_plugin<br/>Int, Real, +, *, /, etc"]
        bv_plugin["bv_decl_plugin<br/>BitVec, bvadd, bvmul, etc"]
        array_plugin["array_decl_plugin<br/>Array, select, store"]
        seq_plugin["seq_decl_plugin<br/>Seq, String, RegEx"]
        recfun_plugin["recfun_decl_plugin<br/>Recursive functions"]
        Other["...other plugins"]
    end
    
    ast_manager --> family_manager
    ast_manager --> decl_plugin
    
    decl_plugin --> basic_plugin
    decl_plugin --> arith_plugin
    decl_plugin --> bv_plugin
    decl_plugin --> array_plugin
    decl_plugin --> seq_plugin
    decl_plugin --> recfun_plugin
    decl_plugin --> Other
```

**Sources:** [src/ast/ast.h:989-1114](), [src/ast/ast.h:1319-1456]()

### The `decl_plugin` Interface

Each plugin must implement:

```cpp
class decl_plugin {
    virtual sort* mk_sort(decl_kind k, unsigned num_params, 
                          parameter const* params) = 0;
    
    virtual func_decl* mk_func_decl(decl_kind k, unsigned num_params,
                                    parameter const* params,
                                    unsigned arity, sort* const* domain,
                                    sort* range) = 0;
    
    virtual bool is_value(app* e) const = 0;
    virtual bool is_unique_value(app* e) const = 0;
    virtual bool are_equal(app* a, app* b) const = 0;
    virtual bool are_distinct(app* a, app* b) const = 0;
    
    virtual void del(parameter const& p) { }
    virtual parameter translate(parameter const& p, decl_plugin& target) = 0;
};
```

**Sources:** [src/ast/ast.h:989-1114]()

### Built-in Declaration Plugins

**`basic_decl_plugin`** (family_id = 0): Provides Boolean logic primitives.
- Sorts: `Bool`, `Proof`.
- Operations: `true`, `false`, `and`, `or`, `not`, `=>`, `=`, `distinct`, `ite`.
- Proof constructors: Various proof rule applications.

**Sources:** [src/ast/ast.cpp:617-951](), [src/ast/ast.h:1319-1456]()

**`arith_decl_plugin`**: Arithmetic theory.
- Sorts: `Int`, `Real`.
- Operations: `+`, `-`, `*`, `/`, `div`, `mod`, `rem`, `<=`, `<`, `>=`, `>`.
- Special values: `pi`, `euler`, algebraic numbers.
- Parameters: Numeric values (using `PARAM_RATIONAL` or `PARAM_EXTERNAL` for algebraic numbers).

**Sources:** [src/ast/arith_decl_plugin.h:90-235](), [src/ast/arith_decl_plugin.cpp:120-232]()

**`bv_decl_plugin`**: Bit-vector theory.
- Sorts: `(_ BitVec n)` parameterized by bit-width.
- Operations: `bvadd`, `bvmul`, `bvand`, `bvor`, `bvnot`, `concat`, `extract`, etc.
- Caching: Pre-allocates sorts for bit-widths 1-64 [src/ast/bv_decl_plugin.cpp:48-49]().

**Sources:** [src/ast/bv_decl_plugin.h:23-311](), [src/ast/bv_decl_plugin.cpp:26-152]()

**`recfun_decl_plugin`**: Recursive and mutually recursive functions.
- Provides case expansion predicates for controlling unfolding depth.
- Manages definition storage and case analysis.
- Defines `OP_FUN_DEFINED` and `OP_FUN_CASE_PRED` [src/ast/recfun_decl_plugin.h:34-38]().

**Sources:** [src/ast/recfun_decl_plugin.h:20-233](), [src/ast/recfun_decl_plugin.cpp:32-418]()

---

## Family Management

The `family_manager` maintains a bidirectional mapping between symbolic family names and numeric `family_id` values.

**Family ID Assignment**

```mermaid
graph LR
    SymbolRequest["Register family<br/>symbol('arith')"]
    CheckExists{Already<br/>registered?}
    ReturnExisting["Return existing ID"]
    AssignNew["Assign new ID<br/>m_next_id++"]
    InsertMap["Insert into<br/>m_families map"]
    ReturnNew["Return new ID"]
    
    SymbolRequest --> CheckExists
    CheckExists -->|Yes| ReturnExisting
    CheckExists -->|No| AssignNew
    AssignNew --> InsertMap
    InsertMap --> ReturnNew
```

**Predefined Family IDs:**

| Family ID | Name | Purpose |
|-----------|------|---------|
| `null_family_id` | -1 | Uninterpreted symbols |
| `basic_family_id` | 0 | Boolean logic |
| `label_family_id` | 1 | Labels for interpolation |
| `pattern_family_id` | 2 | Quantifier patterns |
| `model_value_family_id` | 3 | Model values |
| `user_sort_family_id` | 4 | User-defined sorts |
| `arith_family_id` | 5 | Arithmetic |

**Sources:** [src/ast/ast.h:78-86](), [src/ast/ast.h:220-246](), [src/ast/ast.cpp:132-155]()

---

## The `ast_manager` Factory

The `ast_manager` is the central factory for all AST construction. It coordinates:
- Hash-consing via `ast_table`.
- Reference counting.
- Declaration plugin management.
- Memory allocation and recycling.

**Core AST Construction Methods**

```mermaid
graph TD
    subgraph "AST Manager Interface"
        mk_sort["mk_sort(name, sort_info)"]
        mk_func_decl["mk_func_decl(name, domain,<br/>range, func_decl_info)"]
        mk_app["mk_app(func_decl, args)"]
        mk_const["mk_const(func_decl)"]
        mk_var["mk_var(idx, sort)"]
        mk_quantifier["mk_quantifier(kind, vars,<br/>body, patterns)"]
    end
    
    subgraph "Internal Operations"
        hash_cons["Hash-consing"]
        alloc["Allocate node"]
        register["Register in ast_table"]
        init_ref["Set ref_count = 0"]
    end
    
    mk_sort --> hash_cons
    mk_func_decl --> hash_cons
    mk_app --> hash_cons
    mk_const --> hash_cons
    mk_var --> hash_cons
    mk_quantifier --> hash_cons
    
    hash_cons --> alloc
    alloc --> register
    register --> init_ref
```

**Key Responsibilities:**

1. **Plugin Management**: Registers and retrieves declaration plugins [src/ast/ast.h:2011-2021]().
2. **Hash-Consing**: Ensures structural sharing [src/ast/ast.h:2068-2090]().
3. **Memory Management**: Allocates nodes from pools [src/ast/ast.h:1989-2009]().
4. **Reference Counting**: Manages `inc_ref`/`dec_ref` [src/ast/ast.h:2149-2177]().
5. **ID Assignment**: Monotonically assigns unique IDs [src/ast/ast.h:1976-1987]().

**Sources:** [src/ast/ast.h:1963-2337](), [src/ast/ast.cpp:1334-2566]()

### Memory Allocation Strategy

The `ast_manager` uses a **small object allocator** for efficient memory management:
- Small objects (<= 1KB) are allocated from size-specific pools.
- Larger objects use standard allocation.
- Deleted nodes may be cached for reuse (controlled by `RECYCLE_FREE_AST_INDICES`) [src/ast/ast.h:54]().

**Sources:** [src/ast/ast.h:52](), [src/ast/ast.h:1989-2009]()

---

## Declaration Info Classes

The `decl_info` hierarchy stores metadata about sorts and function declarations:

**Declaration Info Hierarchy**

```mermaid
graph TD
    decl_info["decl_info<br/>family_id<br/>decl_kind<br/>parameters"]
    sort_info["sort_info<br/>+ sort_size"]
    func_decl_info["func_decl_info<br/>+ properties flags"]
    
    decl_info --> sort_info
    decl_info --> func_decl_info
```

### `decl_info`

Base class containing:
- **`m_family_id`**: Which plugin owns this declaration.
- **`m_kind`**: Plugin-specific kind (e.g., `OP_ADD`, `OP_MUL`).
- **`m_parameters`**: Vector of parameters.
- **`m_private_parameters`**: Whether parameters should be hidden in pretty-printing.

**Sources:** [src/ast/ast.h:265-295](), [src/ast/ast.cpp:159-165]()

### `sort_info`

Extends `decl_info` with:
- **`m_num_elements`**: Sort cardinality (finite, very-big, or infinite).

**Sources:** [src/ast/ast.h:357-383](), [src/ast/ast.cpp:223-226]()

### `func_decl_info`

Extends `decl_info` with Boolean properties:
- **`m_left_assoc`**, **`m_right_assoc`**: Associativity.
- **`m_flat_associative`**: Can be flattened (e.g., `(a+b)+c` = `a+b+c`).
- **`m_commutative`**: Arguments can be reordered.
- **`m_chainable`**: Can be chained (e.g., `a <= b <= c`).
- **`m_pairwise`**: Applies pairwise (e.g., `distinct`).
- **`m_injective`**: One-to-one function.
- **`m_idempotent`**: `f(x, x)` = `x`.
- **`m_skolem`**: Skolem function.
- **`m_lambda`**: Lambda abstraction.
- **`m_polymorphic`**: Polymorphic declaration.

**Sources:** [src/ast/ast.h:395-444](), [src/ast/ast.cpp:234-247]()

---

## Recursive Function Management

The `recfun` system allows defining recursive functions that the solver can unroll during search.

**Recfun Entity Relationship**

```mermaid
graph LR
    def["recfun::def<br/>Function definition"]
    case_def["recfun::case_def<br/>One path in the definition"]
    case_pred["recfun::case_pred<br/>Predicate for the path"]
    plugin["recfun::decl::plugin<br/>Manages recfun ASTs"]
    theory["smt::theory_recfun<br/>Handles unrolling logic"]
    
    def -->|contains| case_def
    case_def -->|guarded by| case_pred
    plugin -->|stores| def
    theory -->|uses| plugin
```

- **`recfun::def`**: Stores the signature, variables, and the collection of `case_def` objects representing the function's branches [src/ast/recfun_decl_plugin.h:105-145]().
- **`recfun::case_def`**: Represents a single control path. It includes a guard (conjunction of conditions) and a Right-Hand Side (RHS) [src/ast/recfun_decl_plugin.h:58-97]().
- **`smt::theory_recfun`**: Implements the unrolling strategy. It uses `relevant_eh` to detect when a recursive call becomes relevant and `push_case_expand` to initiate unrolling [src/smt/theory_recfun.cpp:102-107]().

**Sources:** [src/ast/recfun_decl_plugin.h:27-145](), [src/ast/recfun_decl_plugin.cpp:35-91](), [src/smt/theory_recfun.cpp:31-107]()

---

## Summary

Z3's AST management provides a robust foundation for symbolic reasoning:

1. **Unified Hierarchy**: Five core AST node types (`app`, `var`, `quantifier`, `sort`, `func_decl`) cover all formula representations.
2. **Hash-Consing**: Structural sharing via `ast_table` ensures memory efficiency and fast equality checks.
3. **Reference Counting**: Automatic memory management with smart pointer wrappers.
4. **Extensible Plugins**: Declaration plugin system allows adding new theories without modifying core code.
5. **Rich Metadata**: Parameters and declaration info encode theory-specific information.
6. **Central Factory**: `ast_manager` coordinates all AST operations and maintains invariants.

This architecture enables Z3 to efficiently represent and manipulate complex logical formulas while maintaining a clean separation between core infrastructure and theory-specific extensions.

**Sources:** [src/ast/ast.h](), [src/ast/ast.cpp]()

---

# Page: SAT Solver Core

# SAT Solver Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_log.cpp](src/api/api_log.cpp)
- [src/sat/dimacs.cpp](src/sat/dimacs.cpp)
- [src/sat/dimacs.h](src/sat/dimacs.h)
- [src/sat/sat_asymm_branch.cpp](src/sat/sat_asymm_branch.cpp)
- [src/sat/sat_asymm_branch.h](src/sat/sat_asymm_branch.h)
- [src/sat/sat_clause.cpp](src/sat/sat_clause.cpp)
- [src/sat/sat_clause.h](src/sat/sat_clause.h)
- [src/sat/sat_cleaner.cpp](src/sat/sat_cleaner.cpp)
- [src/sat/sat_cleaner.h](src/sat/sat_cleaner.h)
- [src/sat/sat_config.cpp](src/sat/sat_config.cpp)
- [src/sat/sat_config.h](src/sat/sat_config.h)
- [src/sat/sat_drat.cpp](src/sat/sat_drat.cpp)
- [src/sat/sat_drat.h](src/sat/sat_drat.h)
- [src/sat/sat_elim_eqs.cpp](src/sat/sat_elim_eqs.cpp)
- [src/sat/sat_elim_eqs.h](src/sat/sat_elim_eqs.h)
- [src/sat/sat_integrity_checker.cpp](src/sat/sat_integrity_checker.cpp)
- [src/sat/sat_local_search.cpp](src/sat/sat_local_search.cpp)
- [src/sat/sat_local_search.h](src/sat/sat_local_search.h)
- [src/sat/sat_lookahead.cpp](src/sat/sat_lookahead.cpp)
- [src/sat/sat_lookahead.h](src/sat/sat_lookahead.h)
- [src/sat/sat_model_converter.cpp](src/sat/sat_model_converter.cpp)
- [src/sat/sat_model_converter.h](src/sat/sat_model_converter.h)
- [src/sat/sat_parallel.cpp](src/sat/sat_parallel.cpp)
- [src/sat/sat_parallel.h](src/sat/sat_parallel.h)
- [src/sat/sat_probing.cpp](src/sat/sat_probing.cpp)
- [src/sat/sat_probing.h](src/sat/sat_probing.h)
- [src/sat/sat_scc.cpp](src/sat/sat_scc.cpp)
- [src/sat/sat_scc.h](src/sat/sat_scc.h)
- [src/sat/sat_simplifier.cpp](src/sat/sat_simplifier.cpp)
- [src/sat/sat_simplifier.h](src/sat/sat_simplifier.h)
- [src/sat/sat_simplifier_params.pyg](src/sat/sat_simplifier_params.pyg)
- [src/sat/sat_solver.cpp](src/sat/sat_solver.cpp)
- [src/sat/sat_solver.h](src/sat/sat_solver.h)
- [src/sat/sat_solver/inc_sat_solver.cpp](src/sat/sat_solver/inc_sat_solver.cpp)
- [src/sat/sat_types.h](src/sat/sat_types.h)
- [src/sat/sat_watched.cpp](src/sat/sat_watched.cpp)
- [src/sat/sat_watched.h](src/sat/sat_watched.h)
- [src/sat/tactic/goal2sat.cpp](src/sat/tactic/goal2sat.cpp)
- [src/sat/tactic/goal2sat.h](src/sat/tactic/goal2sat.h)
- [src/sat/tactic/sat_tactic.cpp](src/sat/tactic/sat_tactic.cpp)
- [src/shell/dimacs_frontend.cpp](src/shell/dimacs_frontend.cpp)
- [src/shell/drat_frontend.cpp](src/shell/drat_frontend.cpp)
- [src/test/diff_logic.cpp](src/test/diff_logic.cpp)
- [src/test/ext_numeral.cpp](src/test/ext_numeral.cpp)
- [src/test/heap_trie.cpp](src/test/heap_trie.cpp)
- [src/test/hilbert_basis.cpp](src/test/hilbert_basis.cpp)
- [src/test/karr.cpp](src/test/karr.cpp)
- [src/test/sat_local_search.cpp](src/test/sat_local_search.cpp)

</details>



This page documents Z3's high-performance CDCL (Conflict-Driven Clause Learning) SAT solver. The solver serves as the foundational Boolean reasoning engine for Z3, supporting standalone SAT solving, incremental solving, and theory integration via an extension interface.

## Core Architecture

The SAT solver is centered around the `sat::solver` class, which implements the CDCL algorithm. It manages variables, clauses, and the search state, coordinating between propagation, conflict analysis, and decision heuristics.

### System to Code Entity Mapping
The following diagram maps high-level CDCL components to their respective implementations in the Z3 codebase.

```mermaid
graph TD
    subgraph "sat::solver Core [src/sat/sat_solver.h]"
        Main["sat::solver"] --> Prop["propagate() [sat_solver.cpp]"]
        Main --> Conflict["resolve_conflict() [sat_solver.cpp]"]
        Main --> Decide["decide() [sat_solver.cpp]"]
        
        subgraph "Memory & Clauses"
            Main --> Alloc["clause_allocator [sat_clause.h]"]
            Main --> DB["m_clauses / m_learned"]
        end

        subgraph "Heuristics & Subsystems"
            Main --> Simp["simplifier [sat_simplifier.h]"]
            Main --> Look["lookahead [sat_lookahead.h]"]
            Main --> Local["local_search [sat_local_search.h]"]
            Main --> Drat["drat [sat_drat.h]"]
        end
    end
```
Sources: [src/sat/sat_solver.h:89-180](), [src/sat/sat_solver.cpp:43-87]()

## Core Data Structures

### Variable Management
Variables are identified by `bool_var` (unsigned integers). The solver maintains several parallel vectors to track variable state:

| Member | Type | Description |
| :--- | :--- | :--- |
| `m_assignment` | `svector<lbool>` | Current assignment: `l_true`, `l_false`, or `l_undef`. |
| `m_justification`| `svector<justification>` | The reason (clause or binary) why a variable was assigned. |
| `m_activity` | `svector<unsigned>` | VSIDS/CHB activity scores for branching. |
| `m_phase` | `bool_vector` | Preferred phase (true/false) for the next decision. |
| `m_eliminated` | `bool_vector` | Tracks variables removed during preprocessing/inprocessing. |

Sources: [src/sat/sat_solver.h:126-144](), [src/sat/sat_solver.cpp:154-168]()

### Clause Representation
Z3 distinguishes between binary and n-ary clauses for performance.
*   **Binary Clauses**: Optimized using `watched` objects in `m_watches` [src/sat/sat_watched.h:40-60](). They do not require explicit `clause` objects.
*   **N-ary Clauses**: Represented by the `clause` class [src/sat/sat_clause.h:35-60](). These use a "Two-Watched Literals" scheme where only two literals are monitored for changes.

Sources: [src/sat/sat_solver.h:121-125](), [src/sat/sat_clause.h:35-80]()

## Preprocessing and Inprocessing

The `sat::simplifier` class handles formula reduction. It is invoked both before the search starts and periodically during the search (inprocessing).

### Simplification Strategies
*   **Subsumption**: Removing clauses that are logically implied by shorter clauses [src/sat/sat_simplifier.cpp:187-210]().
*   **Variable Elimination**: Resolving out variables that appear in few clauses [src/sat/sat_simplifier.cpp:113-116]().
*   **Blocked Clause Elimination (BCE)**: Removing clauses whose literals satisfy specific redundancy criteria [src/sat/sat_simplifier.cpp:101-112]().
*   **Asymmetric Branching**: Using the `asymm_branch` class to prune literals by temporarily assuming their negation and checking for unit propagation [src/sat/sat_asymm_branch.cpp:28-36]().

Sources: [src/sat/sat_simplifier.cpp:62-116](), [src/sat/sat_asymm_branch.cpp:157-196]()

## Lookahead and Local Search

Beyond standard CDCL, Z3 incorporates alternative search strategies:

### Lookahead Solver
The `sat::lookahead` class implements a "March-style" lookahead solver [src/sat/sat_lookahead.h:10-15](). It is particularly effective for hard combinatorial problems where decision quality is more important than decision speed. It performs "Double Lookahead" to detect failed literals and necessary assignments.
Sources: [src/sat/sat_lookahead.h:67-138](), [src/sat/sat_lookahead.cpp:209-225]()

### Local Search
The `sat::local_search` engine provides a stochastic local search (SLS) capability, often used for finding models in large, satisfiable instances or for cardinality/pseudo-boolean constraints [src/sat/sat_local_search.h:9-14](). It includes implementations for WSAT and GSAT modes [src/sat/sat_config.cpp:102-107]().
Sources: [src/sat/sat_local_search.h:72-164](), [src/sat/sat_local_search.cpp:27-52]()

## Incremental SAT and SMT Integration

### inc_sat_solver
The `inc_sat_solver` class facilitates incremental solving by managing `push` and `pop` operations and mapping AST expressions to Boolean variables via `atom2bool_var`.

```mermaid
graph LR
    AST["AST Expressions"] -- "goal2sat" --> SATVars["SAT Variables"]
    SATVars -- "sat2goal" --> AST
    
    subgraph "inc_sat_solver [src/sat/sat_solver/inc_sat_solver.cpp]"
        Map["m_map (atom2bool_var)"]
        Core["m_solver (sat::solver)"]
        Scopes["m_fmls_lim (Push/Pop)"]
    end
    
    AST --> Map
    Map --> Core
```
Sources: [src/sat/sat_solver/inc_sat_solver.cpp:50-107](), [src/sat/tactic/goal2sat.cpp:49-85]()

### Theory Extensions
The SAT solver can be extended using `sat::extension`. This allows theories (like EUF or Arithmetic) to participate in the SAT search by providing:
1.  **Theory Propagation**: Deducing new literal assignments from theory axioms [src/sat/sat_extension.h:65-139]().
2.  **Conflict Explanation**: Providing a set of SAT literals that explain a theory-level contradiction.
Sources: [src/sat/sat_extension.h:65-139](), [src/sat/sat_solver.cpp:107-116]()

## Conflict Resolution and Learning

When `propagate()` detects an inconsistency (a clause where all literals are false), the solver enters `resolve_conflict()`.

1.  **Conflict Analysis**: The solver traverses the implication graph backwards from the conflict using the trail.
2.  **UIP Discovery**: It identifies the First Unique Implication Point (1-UIP).
3.  **Clause Learning**: A new clause is created from the literals at the conflict boundary.
4.  **Backtracking**: The solver backtracks to the highest decision level of the literals in the learned clause (excluding the UIP).
5.  **DRAT Proofs**: If enabled, the learned clause is logged via `m_drat` for proof validation [src/sat/sat_solver.h:100](). The `drat` class supports both text and binary formats [src/sat/sat_drat.cpp:32-37]().

Sources: [src/sat/sat_solver.h:119-122](), [src/sat/sat_drat.cpp:29-57]()

## Configuration Parameters

The solver is highly configurable via `sat::config`. Key parameters include:
*   **Restart Strategies**: Includes `RS_LUBY`, `RS_EMA`, `RS_GEOMETRIC`, and `RS_STATIC` [src/sat/sat_config.h:36-41]().
*   **Branching Heuristics**: Choice between `VSIDS` and `CHB` [src/sat/sat_config.h:51-54]().
*   **Phase Selection**: Strategies like `PS_ALWAYS_TRUE`, `PS_SAT_CACHING`, and `PS_LOCAL_SEARCH` [src/sat/sat_config.h:26-34]().
*   **Garbage Collection**: Strategies for learned clauses such as `GC_GLUE` and `GC_PSM` [src/sat/sat_config.h:43-49]().

Sources: [src/sat/sat_config.h:26-85](), [src/sat/sat_config.cpp:33-140]()

---

# Page: SMT Context and Theory Integration

# SMT Context and Theory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/euf/euf_ac_plugin.cpp](src/ast/euf/euf_ac_plugin.cpp)
- [src/ast/euf/euf_ac_plugin.h](src/ast/euf/euf_ac_plugin.h)
- [src/ast/euf/euf_arith_plugin.cpp](src/ast/euf/euf_arith_plugin.cpp)
- [src/ast/euf/euf_arith_plugin.h](src/ast/euf/euf_arith_plugin.h)
- [src/ast/euf/euf_egraph.cpp](src/ast/euf/euf_egraph.cpp)
- [src/ast/euf/euf_egraph.h](src/ast/euf/euf_egraph.h)
- [src/ast/euf/euf_enode.h](src/ast/euf/euf_enode.h)
- [src/ast/euf/euf_plugin.cpp](src/ast/euf/euf_plugin.cpp)
- [src/ast/euf/euf_plugin.h](src/ast/euf/euf_plugin.h)
- [src/ast/euf/ho_matcher.cpp](src/ast/euf/ho_matcher.cpp)
- [src/ast/euf/ho_matcher.h](src/ast/euf/ho_matcher.h)
- [src/ast/rewriter/pb_rewriter_def.h](src/ast/rewriter/pb_rewriter_def.h)
- [src/ast/rewriter/seq_range_collapse.cpp](src/ast/rewriter/seq_range_collapse.cpp)
- [src/ast/rewriter/seq_range_collapse.h](src/ast/rewriter/seq_range_collapse.h)
- [src/ast/simplifiers/euf_completion.cpp](src/ast/simplifiers/euf_completion.cpp)
- [src/ast/simplifiers/euf_completion.h](src/ast/simplifiers/euf_completion.h)
- [src/ast/simplifiers/randomizer.h](src/ast/simplifiers/randomizer.h)
- [src/cmd_context/CMakeLists.txt](src/cmd_context/CMakeLists.txt)
- [src/cmd_context/extra_cmds/CMakeLists.txt](src/cmd_context/extra_cmds/CMakeLists.txt)
- [src/cmd_context/tptp_frontend.cpp](src/cmd_context/tptp_frontend.cpp)
- [src/cmd_context/tptp_frontend.h](src/cmd_context/tptp_frontend.h)
- [src/params/CMakeLists.txt](src/params/CMakeLists.txt)
- [src/params/smt_params.cpp](src/params/smt_params.cpp)
- [src/params/smt_params.h](src/params/smt_params.h)
- [src/params/tactic_params.pyg](src/params/tactic_params.pyg)
- [src/params/tptp.pyg](src/params/tptp.pyg)
- [src/sat/smt/CMakeLists.txt](src/sat/smt/CMakeLists.txt)
- [src/sat/smt/bv_delay_internalize.cpp](src/sat/smt/bv_delay_internalize.cpp)
- [src/sat/smt/bv_internalize.cpp](src/sat/smt/bv_internalize.cpp)
- [src/sat/smt/bv_solver.cpp](src/sat/smt/bv_solver.cpp)
- [src/sat/smt/bv_solver.h](src/sat/smt/bv_solver.h)
- [src/sat/smt/euf_internalize.cpp](src/sat/smt/euf_internalize.cpp)
- [src/sat/smt/euf_model.cpp](src/sat/smt/euf_model.cpp)
- [src/sat/smt/euf_proof.cpp](src/sat/smt/euf_proof.cpp)
- [src/sat/smt/euf_relevancy.cpp](src/sat/smt/euf_relevancy.cpp)
- [src/sat/smt/euf_solver.cpp](src/sat/smt/euf_solver.cpp)
- [src/sat/smt/euf_solver.h](src/sat/smt/euf_solver.h)
- [src/sat/smt/sat_th.cpp](src/sat/smt/sat_th.cpp)
- [src/sat/smt/sat_th.h](src/sat/smt/sat_th.h)
- [src/smt/smt_conflict_resolution.cpp](src/smt/smt_conflict_resolution.cpp)
- [src/smt/smt_conflict_resolution.h](src/smt/smt_conflict_resolution.h)
- [src/smt/smt_consequences.cpp](src/smt/smt_consequences.cpp)
- [src/smt/smt_context.cpp](src/smt/smt_context.cpp)
- [src/smt/smt_context.h](src/smt/smt_context.h)
- [src/smt/smt_context_pp.cpp](src/smt/smt_context_pp.cpp)
- [src/smt/smt_internalizer.cpp](src/smt/smt_internalizer.cpp)
- [src/smt/smt_kernel.cpp](src/smt/smt_kernel.cpp)
- [src/smt/smt_kernel.h](src/smt/smt_kernel.h)
- [src/smt/smt_lookahead.cpp](src/smt/smt_lookahead.cpp)
- [src/smt/smt_parallel.cpp](src/smt/smt_parallel.cpp)
- [src/smt/smt_parallel.h](src/smt/smt_parallel.h)
- [src/smt/smt_relevancy.cpp](src/smt/smt_relevancy.cpp)
- [src/smt/smt_solver.cpp](src/smt/smt_solver.cpp)
- [src/smt/smt_statistics.h](src/smt/smt_statistics.h)
- [src/solver/combined_solver.cpp](src/solver/combined_solver.cpp)
- [src/solver/parallel_tactical.cpp](src/solver/parallel_tactical.cpp)
- [src/solver/solver.cpp](src/solver/solver.cpp)
- [src/solver/solver.h](src/solver/solver.h)
- [src/solver/solver_pool.cpp](src/solver/solver_pool.cpp)
- [src/solver/tactic2solver.cpp](src/solver/tactic2solver.cpp)
- [src/tactic/portfolio/euf_completion_tactic.cpp](src/tactic/portfolio/euf_completion_tactic.cpp)
- [src/tactic/portfolio/euf_completion_tactic.h](src/tactic/portfolio/euf_completion_tactic.h)
- [src/test/cnf_backbones.cpp](src/test/cnf_backbones.cpp)
- [src/test/egraph.cpp](src/test/egraph.cpp)
- [src/test/euf_arith_plugin.cpp](src/test/euf_arith_plugin.cpp)
- [src/test/euf_bv_plugin.cpp](src/test/euf_bv_plugin.cpp)
- [src/test/ho_matcher.cpp](src/test/ho_matcher.cpp)
- [src/test/psmt.cpp](src/test/psmt.cpp)
- [src/test/sat_lookahead.cpp](src/test/sat_lookahead.cpp)
- [src/test/tptp.cpp](src/test/tptp.cpp)
- [src/util/search_tree.h](src/util/search_tree.h)

</details>



## Purpose and Scope

The SMT context (`smt::context`) is the central orchestration engine for Z3's legacy SMT solver. It manages the lifecycle of a logical context, including formula internalization, Boolean constraint propagation (BCP), congruence closure (E-graph), and the integration of various theory solvers. This page details the data structures and control flow that enable these components to cooperate during search and conflict resolution. It also covers the newer `euf::solver` which provides similar orchestration for the SAT-based SMT core.

## SMT Context Architecture

The `smt::context` class coordinates several sub-components that handle different aspects of the SMT problem. It maintains the assignment stack, the E-graph, and the interface to theory plugins.

### Core Components and Data Flow

The following diagram maps the high-level SMT orchestration to the specific code entities in `smt_context.h` and `smt_context.cpp`.

**SMT Context Entity Map**
```mermaid
graph TD
    subgraph "smt::context [smt_context.h]"
        AF["m_asserted_formulas (asserted_formulas)"]
        Setup["m_setup (smt::setup)"]
        Rewriter["m_rewriter (th_rewriter)"]
        QM["m_qmanager (quantifier_manager)"]
        MG["m_model_generator (model_generator)"]
        EGraph["E-Graph Components"]
        BoolEngine["Boolean Engine"]
    end

    subgraph "E-Graph Components"
        App2Enode["m_app2enode (app2enode_t)"]
        CGTable["m_cg_table (cg_table)"]
        Enodes["m_enodes (ptr_vector<enode>)"]
    end

    subgraph "Boolean Engine"
        Expr2Var["m_bool_var2expr (ptr_vector<expr>)"]
        Watches["m_watches (vector<watch_list>)"]
        Assignment["m_assigned_literals (svector<literal>)"]
    end

    AF -->|Internalize| BoolEngine
    AF -->|Internalize| EGraph
    Setup -->|Logic/Theories| AF
    EGraph -->|Propagate| BoolEngine
    BoolEngine -->|Conflict| ConflictRes["m_conflict_resolution"]
```
Sources: [src/smt/smt_context.h:95-170](), [src/smt/smt_context.cpp:51-83]()

## Formula Internalization

Internalization transforms AST expressions into solver-specific data structures: `bool_var` for propositional logic and `enode` for equality and theory reasoning.

### The Internalization Pipeline
The context performs a topological sort on deep expressions to prevent stack overflows during recursive internalization [src/smt/smt_internalizer.cpp:218-220]().

1.  **Boolean Internalization**: Maps an `expr` to a `bool_var`. The mapping is maintained in `m_bool_var2expr` [src/smt/smt_context.h:189]().
2.  **Enode Generation**: Creates an `enode` for terms, managing congruence via `m_cg_table` [src/smt/smt_context.h:162]().
3.  **Theory Delegation**: If an expression belongs to a theory (e.g., Arithmetic), the context checks if the theory uses a default internalizer or requires specialized handling [src/smt/smt_internalizer.cpp:189-198]().

### Internalization State
| Structure | Type | Purpose |
| :--- | :--- | :--- |
| `m_b_internalized_stack` | `expr_ref_vector` | Tracks internalized Boolean expressions [src/smt/smt_context.h:126]() |
| `m_e_internalized_stack` | `expr_ref_vector` | Tracks expressions internalized as enodes [src/smt/smt_context.h:130]() |
| `m_app2enode` | `app2enode_t` | Mapping from `app` to its corresponding `enode` [src/smt/smt_context.h:156]() |

Sources: [src/smt/smt_internalizer.cpp:161-216](), [src/smt/smt_context.h:126-162]()

## Congruence Closure and E-Graph

The E-graph manages equivalence classes of terms. In the modern SAT/SMT core, this is handled by `euf::egraph`.

### Equality Propagation
The context maintains queues for pending equalities that need to be processed:
- `m_eq_propagation_queue`: Equalities between enodes [src/smt/smt_context.h:172]().
- `m_th_eq_propagation_queue`: Equalities between theory variables [src/smt/smt_context.h:179]().

**Modern EUF Solver Logic**
The `euf::solver` acts as an extension to the SAT solver, managing its own `egraph`.

```mermaid
graph TD
    subgraph "euf::solver [euf_solver.h]"
        EG["m_egraph (euf::egraph)"]
        SI["si (sat::sat_internalizer)"]
        Solvers["m_solvers (scoped_ptr_vector<th_solver>)"]
    end

    subgraph "euf::egraph [euf_egraph.h]"
        Table["m_table (cg_table)"]
        Nodes["m_nodes (ptr_vector<enode>)"]
    end

    SI -->|Internalize| EG
    EG -->|Merge| Table
    EG -->|Notify| Solvers
```
Sources: [src/sat/smt/euf_solver.h:118-147](), [src/ast/euf/euf_egraph.cpp:121-145]()

## Theory Integration and Extension System

Z3 supports an extensible theory system. Each theory (Arithmetic, Bit-vectors, Arrays, etc.) implements a theory interface and is registered with the solver.

### Theory Interaction Points
The solver interacts with theories at specific stages:
1.  **Internalization**: Theories create internal variables (`theory_var`) for expressions [src/sat/smt/euf_internalize.cpp:42-43]().
2.  **Propagation**: Theories can assign Boolean literals or equate enodes. In `euf::egraph`, theories register as `plugin` objects to receive `merge_eh` and `diseq_eh` callbacks [src/ast/euf/euf_egraph.cpp:163-182]().
3.  **Model Building**: Theories are responsible for providing values for their specific sorts during model construction [src/sat/smt/euf_model.cpp:86-97]().

### Theory Management in EUF
The `euf::solver` maintains a mapping from theory family IDs to specific solvers.

| Method | Role |
| :--- | :--- |
| `get_solver(fid, f)` | Retrieves or allocates a theory solver (e.g., `arith::solver`, `bv::solver`) [src/sat/smt/euf_solver.cpp:120-168]() |
| `add_solver(th)` | Registers a new theory solver and pushes current scopes to it [src/sat/smt/euf_solver.cpp:170-178]() |
| `internalize(e)` | Entry point for transforming an expression into solver-internal structures [src/sat/smt/euf_internalize.cpp:37-47]() |

Sources: [src/sat/smt/euf_solver.cpp:120-178](), [src/sat/smt/euf_internalize.cpp:37-47]()

## Parallel SMT and Portfolio Solving

Z3 supports parallel SMT through a portfolio approach, where multiple worker threads run solvers, potentially with different configurations or performing backbone analysis.

### Parallel Coordination
The `parallel` class in `smt_parallel.cpp` manages worker threads.
- **SLS Worker**: Runs Stochastic Local Search to find models quickly [src/smt/smt_parallel.cpp:73-107]().
- **Backbones Worker**: Identifies literals that must be true in all models (backbones) and shares them across threads [src/smt/smt_parallel.cpp:109-156]().

**Parallel Worker Architecture**
```mermaid
graph LR
    subgraph "parallel [smt_parallel.cpp]"
        BB["backbones_worker"]
        SLS["sls_worker"]
    end

    subgraph "Contexts"
        Ctx1["smt::context"]
        Ctx2["smt::context"]
    end

    BB -->|Probe| Ctx1
    SLS -->|Check| Ctx2
    BB -->|Share Backbones| SLS
```
Sources: [src/smt/smt_parallel.cpp:73-156](), [src/smt/smt_parallel.h:19-30]()

## Summary of Key Classes

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `smt::context` | `smt_context.h` | Main legacy SMT engine coordinating BCP, E-graph, and Theories. |
| `euf::solver` | `euf_solver.h` | Modern SAT/SMT extension managing EUF and theory plugins. |
| `euf::egraph` | `euf_egraph.h` | Modern E-graph implementation used in the SAT/SMT core. |
| `smt::parallel`| `smt_parallel.h`| Orchestrates multi-threaded portfolio SMT and backbone analysis. |
| `smt::kernel` | `smt_kernel.h` | A wrapper around `smt::context` providing a cleaner interface for solvers. |

Sources: [src/smt/smt_context.h:89-110](), [src/sat/smt/euf_solver.h:87-148](), [src/smt/smt_parallel.h:19-30](), [src/smt/smt_kernel.h:25-50]()

---

# Page: Solver Configuration and Setup

# Solver Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_config_params.cpp](src/api/api_config_params.cpp)
- [src/ast/for_each_expr.cpp](src/ast/for_each_expr.cpp)
- [src/ast/for_each_expr.h](src/ast/for_each_expr.h)
- [src/ast/rewriter/bool_rewriter.cpp](src/ast/rewriter/bool_rewriter.cpp)
- [src/ast/rewriter/bool_rewriter.h](src/ast/rewriter/bool_rewriter.h)
- [src/ast/static_features.cpp](src/ast/static_features.cpp)
- [src/ast/static_features.h](src/ast/static_features.h)
- [src/params/bit_blaster_params.h](src/params/bit_blaster_params.h)
- [src/params/bool_rewriter_params.pyg](src/params/bool_rewriter_params.pyg)
- [src/params/pattern_inference_params.cpp](src/params/pattern_inference_params.cpp)
- [src/params/pattern_inference_params.h](src/params/pattern_inference_params.h)
- [src/params/pattern_inference_params_helper.pyg](src/params/pattern_inference_params_helper.pyg)
- [src/sat/sat_big.cpp](src/sat/sat_big.cpp)
- [src/sat/sat_big.h](src/sat/sat_big.h)
- [src/shell/datalog_frontend.cpp](src/shell/datalog_frontend.cpp)
- [src/shell/main.cpp](src/shell/main.cpp)
- [src/shell/opt_frontend.cpp](src/shell/opt_frontend.cpp)
- [src/shell/smtlib_frontend.cpp](src/shell/smtlib_frontend.cpp)
- [src/smt/smt_setup.cpp](src/smt/smt_setup.cpp)
- [src/smt/smt_setup.h](src/smt/smt_setup.h)
- [src/tactic/portfolio/CMakeLists.txt](src/tactic/portfolio/CMakeLists.txt)
- [src/tactic/portfolio/default_tactic.cpp](src/tactic/portfolio/default_tactic.cpp)
- [src/tactic/portfolio/smt_strategic_solver.cpp](src/tactic/portfolio/smt_strategic_solver.cpp)
- [src/tactic/portfolio/solver_subsumption_tactic.cpp](src/tactic/portfolio/solver_subsumption_tactic.cpp)
- [src/tactic/portfolio/solver_subsumption_tactic.h](src/tactic/portfolio/solver_subsumption_tactic.h)
- [src/tactic/sls/sls_tactic.cpp](src/tactic/sls/sls_tactic.cpp)
- [src/tactic/smtlogics/CMakeLists.txt](src/tactic/smtlogics/CMakeLists.txt)
- [src/tactic/smtlogics/qfbv_tactic.cpp](src/tactic/smtlogics/qfbv_tactic.cpp)
- [src/tactic/smtlogics/qfbv_tactic.h](src/tactic/smtlogics/qfbv_tactic.h)
- [src/tactic/smtlogics/qfuf_tactic.cpp](src/tactic/smtlogics/qfuf_tactic.cpp)
- [src/tactic/ufbv/ufbv_tactic.cpp](src/tactic/ufbv/ufbv_tactic.cpp)
- [src/tactic/ufbv/ufbv_tactic.h](src/tactic/ufbv/ufbv_tactic.h)
- [src/util/gparams.cpp](src/util/gparams.cpp)
- [src/util/gparams.h](src/util/gparams.h)
- [src/util/params.cpp](src/util/params.cpp)
- [src/util/params.h](src/util/params.h)

</details>



## Purpose and Scope

This document describes Z3's solver configuration and setup system, which determines which theory solvers to instantiate and how to tune solver parameters before solving begins. The `smt::setup` class orchestrates this process by detecting the problem's logic (either explicitly specified or automatically inferred), analyzing formula characteristics via the `static_features` system, and registering appropriate theory plugins with optimized parameter settings.

For information about the SMT context's runtime operation after setup, see [SMT Context and Theory Integration](2.3). For details on individual theory solver implementations, see [Theory Solvers](3).

## Configuration Overview

The setup system operates at scope level 0, before any formulas have been internalized into the SMT context. It supports three configuration modes that determine how theories and parameters are selected.

### Configuration Modes

**Sources:** [src/smt/smt_setup.h:27-31]()

The `config_mode` enumeration defines three approaches to solver configuration:

| Mode | Description | Use Case |
|------|-------------|----------|
| `CFG_BASIC` | Install theories based on user-provided parameters only | Manual configuration via API |
| `CFG_LOGIC` | Configure based on SMT-LIB logic string (e.g., "QF_BV", "AUFLIA") | Standard SMT-LIB benchmark solving |
| `CFG_AUTO` | Automatically detect theories by analyzing formula structure | Unknown or mixed logics |

The configuration mode is selected when invoking the setup operator: [src/smt/smt_setup.cpp:55-74]()

```mermaid
graph TB
    ["Start: setup::operator(config_mode)"] --> ["Check config_mode"]
    ["Check config_mode"] -->|"CFG_BASIC"| ["setup_unknown()"]
    ["Check config_mode"] -->|"CFG_LOGIC"| ["setup_default()"]
    ["Check config_mode"] -->|"CFG_AUTO"| ["setup_auto_config()"]
    
    ["setup_unknown()"] --> ["setup_card_and_sls"]
    ["setup_default()"] --> ["setup_card_and_sls"]
    ["setup_auto_config()"] --> ["setup_card_and_sls"]
    
    ["setup_card_and_sls"] --> ["Set m_already_configured = true"]
```

**Sources:** [src/smt/smt_setup.cpp:55-74]()

## The Setup Class Architecture

**Sources:** [src/smt/smt_setup.h:41-125](), [src/smt/smt_setup.cpp:48-53]()

The `smt::setup` class maintains configuration state and provides logic-specific setup methods. It acts as a bridge between high-level logic symbols and low-level theory plugins.

### Logic-Code Association

```mermaid
graph LR
    subgraph "smt::setup Entity Space"
        Context["m_context (smt::context&)"]
        Params["m_params (smt_params&)"]
        Logic["m_logic (symbol)"]
    end
    
    subgraph "Logic-Specific Handlers"
        QFUF["setup_QF_UF()"]
        QFBV["setup_QF_BV()"]
        QFLRA["setup_QF_LRA()"]
        AUFLIA["setup_AUFLIA()"]
    end
    
    subgraph "Theory Instantiation"
        Arith["setup_arith()"]
        BV["setup_bv()"]
        Arrays["setup_arrays()"]
    end
    
    Logic -- "dispatch" --> QFUF
    Logic -- "dispatch" --> QFBV
    Logic -- "dispatch" --> AUFLIA
    
    QFUF --> Arith
    QFBV --> BV
    AUFLIA --> Arith
    AUFLIA --> Arrays
```

**Sources:** [src/smt/smt_setup.h:41-125](), [src/smt/smt_setup.cpp:76-141]()

### Key Constraints

The setup system has important operational constraints:

- Setup can only occur at scope level 0 (checked via assertion at [src/smt/smt_setup.cpp:57]()).
- Configuration happens before any formula internalization.
- Setup is a one-time operation; the `m_already_configured` flag prevents re-configuration [src/smt/smt_setup.cpp:58-65]().

## Static Feature Analysis

**Sources:** [src/ast/static_features.h:24-196](), [src/ast/static_features.cpp:24-105]()

The `static_features` class analyzes formula structure to guide auto-configuration decisions. It collects statistics by traversing the AST of asserted formulas using the `collect` method [src/ast/static_features.cpp:158-160]().

### Feature Categories

```mermaid
graph TB
    SF["static_features"]
    
    subgraph "Structural Features"
        CNF["m_cnf"]
        Depth["m_max_depth"]
        Quant["m_num_quantifiers"]
    end
    
    subgraph "Theory Detection"
        HasInt["m_has_int"]
        HasReal["m_has_real"]
        HasBV["m_has_bv"]
        HasArray["m_has_arrays"]
    end
    
    subgraph "Arithmetic Analysis"
        ArithTerms["m_num_arith_terms"]
        DiffTerms["m_num_diff_terms"]
        NonLinear["m_num_non_linear"]
    end
    
    SF --> CNF
    SF --> Depth
    SF --> HasInt
    SF --> HasBV
    SF --> NonLinear
```

**Sources:** [src/ast/static_features.h:42-105]()

### Key Feature Detection Methods

**Difference Logic Detection** [src/ast/static_features.cpp:115-152]():
The system identifies difference logic constraints (atoms of form $x - y \leq k$) to enable specialized solvers. The method `is_diff_atom()` checks whether an atom matches this pattern.

**Density Analysis** [src/ast/static_features.cpp:669-673]():
Dense problems (many arithmetic constraints relative to variables) benefit from specialized data structures.
```cpp
bool is_dense() const {
    return 
        (m_num_uninterpreted_constants < 1000) &&
        (m_num_arith_eqs + m_num_arith_ineqs) > m_num_uninterpreted_constants * 9;
}
```

## Logic-Specific Configuration

**Sources:** [src/smt/smt_setup.cpp:76-141]()

The `setup_default()` method dispatches to logic-specific configuration based on the `m_logic` symbol.

### Quantifier-Free Logics

| Logic | Description | Setup Method |
|-------|-------------|--------------|
| QF_UF | Uninterpreted functions | `setup_QF_UF()` [src/smt/smt_setup.cpp:217-219]() |
| QF_IDL | Integer difference logic | `setup_QF_IDL()` [src/smt/smt_setup.cpp:317-321]() |
| QF_BV | Bit-vectors | `setup_QF_BV()` [src/smt/smt_setup.cpp:473-477]() |
| QF_FP | Floating-point | `setup_QF_FP()` [src/smt/smt_setup.cpp:552-555]() |
| QF_S | Strings | `setup_QF_S()` [src/smt/smt_setup.cpp:562-583]() |

### Example: Arithmetic Setup Logic

**Sources:** [src/smt/smt_setup.cpp:589-689]()

The arithmetic setup demonstrates multi-level decision-making based on the `m_arith_mode` parameter:

```mermaid
graph TB
    ["setup_arith()"] --> ["Mode: m_arith_mode"]
    ["Mode: m_arith_mode"] -->|"AS_DIFF_LOGIC"| ["theory_diff_logic / theory_fidl"]
    ["Mode: m_arith_mode"] -->|"AS_DENSE_DIFF_LOGIC"| ["theory_dense_diff_logic"]
    ["Mode: m_arith_mode"] -->|"AS_UTVPI"| ["theory_utvpi"]
    ["Mode: m_arith_mode"] -->|"AS_NEW_ARITH"| ["theory_lra (Modern LAR solver)"]
```

**Sources:** [src/smt/smt_setup.cpp:619-689]()

## Auto-Configuration Process

**Sources:** [src/smt/smt_setup.cpp:143-210]()

The auto-configuration system (`CFG_AUTO` mode) analyzes formula features to determine the logic, then applies optimized settings.

### Auto-Configuration Flow

```mermaid
graph TB
    ["Start: setup_auto_config()"] --> ["Special Logic Hack (QF_BV/QF_AUFBV)"]
    ["Special Logic Hack (QF_BV/QF_AUFBV)"] -->|"Skip Features"| ["setup_QF_BV() / setup_QF_AUFBV()"]
    ["Special Logic Hack (QF_BV/QF_AUFBV)"] -->|"Normal"| ["static_features::collect()"]
    
    ["static_features::collect()"] --> ["m_logic check"]
    ["m_logic check"] -->|"QF_UF"| ["setup_QF_UF(st)"]
    ["m_logic check"] -->|"Unknown"| ["setup_unknown(st)"]
    
    ["setup_unknown(st)"] --> ["Analyze num_theories() and m_has_int/real"]
```

**Sources:** [src/smt/smt_setup.cpp:143-210]()

## Parameter Configuration

**Sources:** [src/smt/smt_setup.cpp:242-436]()

The setup system modifies `smt_params` to tune solver behavior. Common parameter configurations for specific logics help performance:

- **Relevancy Propagation**: Controlled via `m_relevancy_lvl` [src/smt/smt_setup.cpp:272]().
- **Equality Conversion**: `m_arith_eq2ineq` determines if arithmetic equalities are split [src/smt/smt_setup.cpp:274]().
- **Theory Reflection**: `m_arith_reflect` controls literal reflection back to theories [src/smt/smt_setup.cpp:275]().

**Sources:** [src/smt/smt_setup.cpp:272-281]()

## Integration with SMT Context

The setup process bridges user configuration to the operational SMT context. 

- **Theory Registration**: The `setup` class calls `m_context.register_plugin()` to add theory solvers [src/smt/smt_setup.cpp:639]().
- **Plugin Registry**: Sort and function declaration plugins are registered with the `ast_manager` before theory instantiation to handle internalization correctly.

**Sources:** [src/smt/smt_setup.cpp:630-650](), [src/smt/smt_setup.h:48-53]()

---

# Page: Theory Solvers

# Theory Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/arith_decl_plugin.cpp](src/ast/arith_decl_plugin.cpp)
- [src/ast/arith_decl_plugin.h](src/ast/arith_decl_plugin.h)
- [src/ast/bv_decl_plugin.cpp](src/ast/bv_decl_plugin.cpp)
- [src/ast/bv_decl_plugin.h](src/ast/bv_decl_plugin.h)
- [src/ast/rewriter/arith_rewriter.cpp](src/ast/rewriter/arith_rewriter.cpp)
- [src/ast/rewriter/arith_rewriter.h](src/ast/rewriter/arith_rewriter.h)
- [src/ast/rewriter/bv_rewriter.cpp](src/ast/rewriter/bv_rewriter.cpp)
- [src/ast/rewriter/bv_rewriter.h](src/ast/rewriter/bv_rewriter.h)
- [src/ast/rewriter/poly_rewriter.h](src/ast/rewriter/poly_rewriter.h)
- [src/ast/rewriter/poly_rewriter_def.h](src/ast/rewriter/poly_rewriter_def.h)
- [src/ast/rewriter/seq_rewriter.cpp](src/ast/rewriter/seq_rewriter.cpp)
- [src/ast/rewriter/seq_rewriter.h](src/ast/rewriter/seq_rewriter.h)
- [src/ast/seq_decl_plugin.cpp](src/ast/seq_decl_plugin.cpp)
- [src/ast/seq_decl_plugin.h](src/ast/seq_decl_plugin.h)
- [src/math/lp/bound_analyzer_on_row.h](src/math/lp/bound_analyzer_on_row.h)
- [src/math/lp/implied_bound.h](src/math/lp/implied_bound.h)
- [src/math/lp/lar_solver.cpp](src/math/lp/lar_solver.cpp)
- [src/math/lp/lar_solver.h](src/math/lp/lar_solver.h)
- [src/math/lp/lp_bound_propagator.h](src/math/lp/lp_bound_propagator.h)
- [src/math/lp/monomial_bounds.cpp](src/math/lp/monomial_bounds.cpp)
- [src/math/lp/monomial_bounds.h](src/math/lp/monomial_bounds.h)
- [src/math/lp/nla_core.cpp](src/math/lp/nla_core.cpp)
- [src/math/lp/nla_core.h](src/math/lp/nla_core.h)
- [src/math/lp/nla_divisions.cpp](src/math/lp/nla_divisions.cpp)
- [src/math/lp/nla_divisions.h](src/math/lp/nla_divisions.h)
- [src/math/lp/nla_powers.cpp](src/math/lp/nla_powers.cpp)
- [src/math/lp/nla_solver.cpp](src/math/lp/nla_solver.cpp)
- [src/math/lp/nla_solver.h](src/math/lp/nla_solver.h)
- [src/math/lp/nla_types.h](src/math/lp/nla_types.h)
- [src/nlsat/tactic/nlsat_tactic.cpp](src/nlsat/tactic/nlsat_tactic.cpp)
- [src/params/bv_rewriter_params.pyg](src/params/bv_rewriter_params.pyg)
- [src/params/smt_params_helper.pyg](src/params/smt_params_helper.pyg)
- [src/smt/seq_eq_solver.cpp](src/smt/seq_eq_solver.cpp)
- [src/smt/seq_regex.cpp](src/smt/seq_regex.cpp)
- [src/smt/seq_regex.h](src/smt/seq_regex.h)
- [src/smt/smt_justification.cpp](src/smt/smt_justification.cpp)
- [src/smt/smt_justification.h](src/smt/smt_justification.h)
- [src/smt/theory_lra.cpp](src/smt/theory_lra.cpp)
- [src/smt/theory_seq.cpp](src/smt/theory_seq.cpp)
- [src/smt/theory_seq.h](src/smt/theory_seq.h)
- [src/smt/theory_seq_empty.h](src/smt/theory_seq_empty.h)
- [src/tactic/arith/purify_arith_tactic.cpp](src/tactic/arith/purify_arith_tactic.cpp)

</details>



This page describes the theory solvers in Z3, which are specialized decision procedures for different logical theories. Theory solvers are a core component of Z3's SMT (Satisfiability Modulo Theories) framework. Each theory solver implements efficient decision procedures for a specific domain, such as linear arithmetic, strings, sequences, arrays, or floating-point arithmetic.

For information about the core SMT architecture that uses these theory solvers, see [Core Solver Architecture](#2).

## Theory Solver Architecture

Theory solvers in Z3 follow a common interface pattern through which they interact with the rest of the system. Each solver is responsible for internalizing expressions, detecting conflicts, propagating consequences, and constructing models.

### Class Hierarchy and Integration

The primary interface for theories is defined in `smt_theory.h`. Modern solvers often use the `euf::solver` architecture which integrates theories directly into the SAT core. The `smt::context` orchestrates these solvers, handling the lifecycle of theory variables and internalization.

```mermaid
graph TD
    subgraph "Core Solver [src/smt/smt_context.h]"
        C["smt::context"]
        SAT["sat::solver"]
        EUF["euf::solver"]
    end
    
    subgraph "Theory Solvers [src/smt/smt_theory.h]"
        TS_BASE["smt::theory (Base Class)"]
        TS_BASE --> LRA["theory_lra<br>Linear Arithmetic"]
        TS_BASE --> SEQ["theory_seq<br>Sequences/Strings"]
        TS_BASE --> BV["theory_bv<br>Bit-Vectors"]
    end
    
    C --- TS_BASE
    EUF --- TS_BASE
    LRA --> LAR["lp::lar_solver"]
    SEQ --> REW["seq_rewriter"]
    LRA --> NLA["nla::core"]
```

Sources: [src/smt/smt_theory.h:1-100](), [src/smt/theory_lra.cpp:59-83](), [src/smt/theory_seq.h:41-43]()

### Theory Interface

All theory solvers implement a set of core callbacks to interact with the SMT context. Key methods include:

*   **Internalization**: `internalize_atom` and `internalize_term` convert AST expressions into theory-specific internal data structures, such as `lpvar` for arithmetic [src/smt/theory_lra.cpp:88-104]().
*   **Assignment Handlers**: `new_eq_eh` and `new_diseq_eh` are called when the core solver assigns an equality or disequality [src/smt/theory_seq.h:148-160]().
*   **Final Check**: `final_check_eh` is invoked when the SAT solver finds a full assignment, allowing the theory to perform complete but potentially expensive checks [src/smt/theory_seq.cpp:18-97]().

Sources: [src/smt/theory_seq.h:41-100](), [src/smt/theory_lra.cpp:59-150]()

## Linear and Non-Linear Arithmetic

The arithmetic theory solver handles constraints over real and integer variables. It is centered around a dual simplex core (`lar_solver`) and extended with modules for non-linear and integer reasoning.

For details, see [Linear and Non-Linear Arithmetic](#3.1).

### Arithmetic Solver Components

```mermaid
graph LR
    subgraph "theory_lra [src/smt/theory_lra.cpp]"
        IMP["theory_lra::imp"]
        LAR["lp::lar_solver (Simplex)"]
        NLA["nla::core (Non-Linear)"]
        LIA["lp::int_solver (Integer)"]
    end
    
    IMP --> LAR
    IMP --> NLA
    IMP --> LIA
    NLA --> NLSAT["nlsat::solver"]
```

*   **Linear Arithmetic**: Managed by `lar_solver`, which maintains a tableau and performs pivoting to find feasible solutions [src/math/lp/lar_solver.h:51-100](). It tracks `columns_with_changed_bounds` to trigger propagation [src/math/lp/lar_solver.h:76-77]().
*   **Non-Linear Arithmetic**: Handled by `nla::core`, which uses lemma generation (tangent planes, monotonicity, Horner's rule) and Gröbner bases to refine linear approximations [src/math/lp/nla_core.cpp:25-54]().
*   **Integer Arithmetic**: Managed by `lp::int_solver`, which implements Gomory cuts and branch-and-bound techniques [src/math/lp/lar_solver.cpp:57-57]().

Sources: [src/smt/theory_lra.cpp:177-185](), [src/math/lp/lar_solver.cpp:18-52](), [src/math/lp/nla_core.cpp:25-44](), [src/math/lp/nla_core.h:51-68]()

## Sequences and Strings

The sequence theory solver handles strings, regular expressions, and general sequences. It relies heavily on term rewriting, skolemization, and axiom instantiation.

For details, see [Sequences and Strings](#3.2).

### Sequence Solving Pipeline

The `theory_seq` solver applies a cascading sequence of sub-solvers during the `final_check` phase:

1.  **Equality Solving**: Uses `solution_map` to track and simplify word equations [src/smt/theory_seq.h:87-125]().
2.  **Regex Propagation**: Managed by `seq_regex`, which utilizes `seq_monadic` for deciding membership constraints using derivatives or bisimulation [src/smt/seq_regex.cpp:48-60]().
3.  **Rewriting**: The `seq_rewriter` applies rules for `OP_SEQ_CONCAT`, `OP_SEQ_LENGTH`, and regular expression operators like `OP_RE_STAR` [src/ast/rewriter/seq_rewriter.cpp:153-180]().

Sources: [src/smt/theory_seq.cpp:18-97](), [src/ast/rewriter/seq_rewriter.cpp:201-210](), [src/smt/seq_regex.h:48-60]()

## Bit-Vectors and Rewriting

Bit-vector reasoning in Z3 is handled by `theory_bv` and an extensive rewriting framework.

For details, see [Bit-Vectors and Rewriting](#3.3).

*   **Bit-Blasting**: Translates bit-vector operations into SAT clauses.
*   **Rewriting**: The `bv_rewriter` applies algebraic simplifications (e.g., bitwise identities) before bit-blasting [src/ast/rewriter/bv_rewriter.h:1-50]().
*   **Plugin System**: The `bv_decl_plugin` defines the bit-vector sorts and operators (e.g., `concat`, `extract`) [src/ast/bv_decl_plugin.h:1-50]().

Sources: [src/ast/rewriter/bv_rewriter.cpp:1-100](), [src/ast/bv_decl_plugin.cpp:1-50]()

## Recursive Functions

The recursive function theory handles user-defined functions with recursive definitions.

For details, see [Recursive Functions](#3.4).

*   **Definition Management**: Tracks function bodies and termination properties.
*   **Unrolling**: Performs depth-limited expansion of recursive calls during the search process.
*   **Axiom Generation**: Dynamically adds clauses representing function unfoldings to the solver context.

## Floating-Point, Arrays, and Other Theories

Z3 supports several other theories including IEEE floating-point, arrays, and datatypes.

For details, see [Floating-Point, Arrays, and Other Theories](#3.5).

*   **Floating-Point**: Typically reduces floating-point constraints to bit-vectors using the `fpa2bv_converter`. It handles special values like NaN and Infinity according to IEEE 754.
*   **Arrays**: Implements the theory of functional arrays with extensionality, using on-demand lemma generation for `select` and `store` operations.
*   **Special Relations**: Handled via specific plugins, such as `seq_decl_plugin` for sequence-specific relations like `OP_SEQ_PREFIX` and `OP_SEQ_SUFFIX` [src/ast/seq_decl_plugin.h:43-44]().

Sources: [src/ast/seq_decl_plugin.cpp:176-200](), [src/ast/seq_decl_plugin.h:32-115]()

## Theory Combination

Z3 implements theory combination primarily via **equality sharing** (Nelson-Oppen style). The `euf::solver` or `smt::context` acts as the central hub, maintaining the congruence closure of terms. When a theory (like `theory_lra`) discovers an equality, it notifies the context via `m_arith_eq_adapter` [src/smt/theory_lra.cpp:83-85]().

```mermaid
sequenceDiagram
    participant Context as smt::context
    participant EUF as euf::solver
    participant T1 as theory_lra
    participant T2 as theory_seq

    Context->>EUF: Assign literal
    EUF->>T1: new_eq_eh(x, y)
    T1->>T1: Internalize & Solve
    T1->>EUF: Propagate equality
    EUF->>T2: new_eq_eh(y, z)
```

Sources: [src/smt/smt_context.h:1-100](), [src/smt/theory_lra.cpp:83-85](), [src/smt/theory_seq.h:148-160]()

---

# Page: Linear and Non-Linear Arithmetic

# Linear and Non-Linear Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/rewriter/bv2int_translator.cpp](src/ast/rewriter/bv2int_translator.cpp)
- [src/math/dd/pdd_interval.h](src/math/dd/pdd_interval.h)
- [src/math/grobner/grobner.cpp](src/math/grobner/grobner.cpp)
- [src/math/grobner/grobner.h](src/math/grobner/grobner.h)
- [src/math/interval/CMakeLists.txt](src/math/interval/CMakeLists.txt)
- [src/math/interval/dep_intervals.cpp](src/math/interval/dep_intervals.cpp)
- [src/math/interval/dep_intervals.h](src/math/interval/dep_intervals.h)
- [src/math/lp/bound_analyzer_on_row.h](src/math/lp/bound_analyzer_on_row.h)
- [src/math/lp/cross_nested.h](src/math/lp/cross_nested.h)
- [src/math/lp/dioph_eq.cpp](src/math/lp/dioph_eq.cpp)
- [src/math/lp/dioph_eq.h](src/math/lp/dioph_eq.h)
- [src/math/lp/emonics.cpp](src/math/lp/emonics.cpp)
- [src/math/lp/emonics.h](src/math/lp/emonics.h)
- [src/math/lp/factorization.cpp](src/math/lp/factorization.cpp)
- [src/math/lp/factorization.h](src/math/lp/factorization.h)
- [src/math/lp/general_matrix.h](src/math/lp/general_matrix.h)
- [src/math/lp/gomory.cpp](src/math/lp/gomory.cpp)
- [src/math/lp/gomory.h](src/math/lp/gomory.h)
- [src/math/lp/hnf_cutter.cpp](src/math/lp/hnf_cutter.cpp)
- [src/math/lp/hnf_cutter.h](src/math/lp/hnf_cutter.h)
- [src/math/lp/horner.cpp](src/math/lp/horner.cpp)
- [src/math/lp/horner.h](src/math/lp/horner.h)
- [src/math/lp/implied_bound.h](src/math/lp/implied_bound.h)
- [src/math/lp/int_branch.cpp](src/math/lp/int_branch.cpp)
- [src/math/lp/int_branch.h](src/math/lp/int_branch.h)
- [src/math/lp/int_cube.cpp](src/math/lp/int_cube.cpp)
- [src/math/lp/int_gcd_test.cpp](src/math/lp/int_gcd_test.cpp)
- [src/math/lp/int_gcd_test.h](src/math/lp/int_gcd_test.h)
- [src/math/lp/int_solver.cpp](src/math/lp/int_solver.cpp)
- [src/math/lp/int_solver.h](src/math/lp/int_solver.h)
- [src/math/lp/lar_core_solver.h](src/math/lp/lar_core_solver.h)
- [src/math/lp/lar_core_solver_def.h](src/math/lp/lar_core_solver_def.h)
- [src/math/lp/lar_solver.cpp](src/math/lp/lar_solver.cpp)
- [src/math/lp/lar_solver.h](src/math/lp/lar_solver.h)
- [src/math/lp/lar_term.h](src/math/lp/lar_term.h)
- [src/math/lp/lp_bound_propagator.h](src/math/lp/lp_bound_propagator.h)
- [src/math/lp/lp_core_solver_base.cpp](src/math/lp/lp_core_solver_base.cpp)
- [src/math/lp/lp_core_solver_base.h](src/math/lp/lp_core_solver_base.h)
- [src/math/lp/lp_core_solver_base_def.h](src/math/lp/lp_core_solver_base_def.h)
- [src/math/lp/lp_params_helper.pyg](src/math/lp/lp_params_helper.pyg)
- [src/math/lp/lp_primal_core_solver.h](src/math/lp/lp_primal_core_solver.h)
- [src/math/lp/lp_primal_core_solver_def.h](src/math/lp/lp_primal_core_solver_def.h)
- [src/math/lp/lp_primal_core_solver_tableau_def.h](src/math/lp/lp_primal_core_solver_tableau_def.h)
- [src/math/lp/lp_settings.cpp](src/math/lp/lp_settings.cpp)
- [src/math/lp/lp_settings.h](src/math/lp/lp_settings.h)
- [src/math/lp/lp_utils.h](src/math/lp/lp_utils.h)
- [src/math/lp/monic.h](src/math/lp/monic.h)
- [src/math/lp/monomial_bounds.cpp](src/math/lp/monomial_bounds.cpp)
- [src/math/lp/monomial_bounds.h](src/math/lp/monomial_bounds.h)
- [src/math/lp/nex.h](src/math/lp/nex.h)
- [src/math/lp/nex_creator.cpp](src/math/lp/nex_creator.cpp)
- [src/math/lp/nex_creator.h](src/math/lp/nex_creator.h)
- [src/math/lp/nla_basics_lemmas.cpp](src/math/lp/nla_basics_lemmas.cpp)
- [src/math/lp/nla_basics_lemmas.h](src/math/lp/nla_basics_lemmas.h)
- [src/math/lp/nla_coi.cpp](src/math/lp/nla_coi.cpp)
- [src/math/lp/nla_coi.h](src/math/lp/nla_coi.h)
- [src/math/lp/nla_common.cpp](src/math/lp/nla_common.cpp)
- [src/math/lp/nla_common.h](src/math/lp/nla_common.h)
- [src/math/lp/nla_core.cpp](src/math/lp/nla_core.cpp)
- [src/math/lp/nla_core.h](src/math/lp/nla_core.h)
- [src/math/lp/nla_divisions.cpp](src/math/lp/nla_divisions.cpp)
- [src/math/lp/nla_divisions.h](src/math/lp/nla_divisions.h)
- [src/math/lp/nla_grobner.cpp](src/math/lp/nla_grobner.cpp)
- [src/math/lp/nla_grobner.h](src/math/lp/nla_grobner.h)
- [src/math/lp/nla_intervals.cpp](src/math/lp/nla_intervals.cpp)
- [src/math/lp/nla_intervals.h](src/math/lp/nla_intervals.h)
- [src/math/lp/nla_monotone_lemmas.cpp](src/math/lp/nla_monotone_lemmas.cpp)
- [src/math/lp/nla_monotone_lemmas.h](src/math/lp/nla_monotone_lemmas.h)
- [src/math/lp/nla_order_lemmas.cpp](src/math/lp/nla_order_lemmas.cpp)
- [src/math/lp/nla_order_lemmas.h](src/math/lp/nla_order_lemmas.h)
- [src/math/lp/nla_powers.cpp](src/math/lp/nla_powers.cpp)
- [src/math/lp/nla_pp.cpp](src/math/lp/nla_pp.cpp)
- [src/math/lp/nla_solver.cpp](src/math/lp/nla_solver.cpp)
- [src/math/lp/nla_solver.h](src/math/lp/nla_solver.h)
- [src/math/lp/nla_tangent_lemmas.cpp](src/math/lp/nla_tangent_lemmas.cpp)
- [src/math/lp/nla_types.h](src/math/lp/nla_types.h)
- [src/math/lp/nra_solver.cpp](src/math/lp/nra_solver.cpp)
- [src/math/lp/nra_solver.h](src/math/lp/nra_solver.h)
- [src/math/lp/static_matrix.cpp](src/math/lp/static_matrix.cpp)
- [src/math/lp/static_matrix.h](src/math/lp/static_matrix.h)
- [src/math/lp/static_matrix_def.h](src/math/lp/static_matrix_def.h)
- [src/math/lp/var_eqs.h](src/math/lp/var_eqs.h)
- [src/math/lp/var_register.h](src/math/lp/var_register.h)
- [src/params/smt_params_helper.pyg](src/params/smt_params_helper.pyg)
- [src/qe/lite/qe_lite_tactic.cpp](src/qe/lite/qe_lite_tactic.cpp)
- [src/sat/smt/arith_axioms.cpp](src/sat/smt/arith_axioms.cpp)
- [src/sat/smt/arith_diagnostics.cpp](src/sat/smt/arith_diagnostics.cpp)
- [src/sat/smt/arith_internalize.cpp](src/sat/smt/arith_internalize.cpp)
- [src/sat/smt/arith_solver.cpp](src/sat/smt/arith_solver.cpp)
- [src/sat/smt/arith_solver.h](src/sat/smt/arith_solver.h)
- [src/sat/smt/intblast_solver.cpp](src/sat/smt/intblast_solver.cpp)
- [src/sat/smt/intblast_solver.h](src/sat/smt/intblast_solver.h)
- [src/smt/theory_arith.h](src/smt/theory_arith.h)
- [src/smt/theory_arith_aux.h](src/smt/theory_arith_aux.h)
- [src/smt/theory_arith_core.h](src/smt/theory_arith_core.h)
- [src/smt/theory_arith_eq.h](src/smt/theory_arith_eq.h)
- [src/smt/theory_arith_int.h](src/smt/theory_arith_int.h)
- [src/smt/theory_arith_inv.h](src/smt/theory_arith_inv.h)
- [src/smt/theory_arith_nl.h](src/smt/theory_arith_nl.h)
- [src/smt/theory_arith_pp.h](src/smt/theory_arith_pp.h)
- [src/smt/theory_intblast.cpp](src/smt/theory_intblast.cpp)
- [src/smt/theory_intblast.h](src/smt/theory_intblast.h)
- [src/smt/theory_lra.cpp](src/smt/theory_lra.cpp)
- [src/test/lp/lp.cpp](src/test/lp/lp.cpp)
- [src/test/smt_context.cpp](src/test/smt_context.cpp)

</details>



## Purpose and Scope

This document describes Z3's arithmetic theory solver, which handles both linear and non-linear constraints over real and integer variables. The system consists of three main components: the linear arithmetic solver (`lar_solver`), the non-linear arithmetic solver (`nla::solver`), and the non-linear real arithmetic solver (`nra::solver`). These solvers are integrated into the SMT framework through the `theory_lra` theory plugin and the `arith::solver` for the new SAT/SMT engine.

## Architecture Overview

The arithmetic subsystem is organized in layers, with the SMT theory at the top interfacing with specialized solvers below:

```mermaid
graph TB
    subgraph "SMT Theory Layer"
        TheoryLRA["theory_lra (Legacy SMT Plugin)"]
        ArithSolver["arith::solver (New SAT/SMT Plugin)"]
    end
    
    subgraph "Linear Arithmetic Solver"
        LARSolver["lp::lar_solver (Main Linear Solver)"]
        CoreSolver["lp::lar_core_solver (Simplex Core)"]
        BoundProp["lp::lp_bound_propagator (Bound Propagation)"]
        IntSolver["lp::int_solver (Integer Cuts/GCD)"]
    end
    
    subgraph "Non-Linear Arithmetic Solver"
        NLACore["nla::core (NLA Orchestrator)"]
        Tangents["nla::tangents (Tangent Plane Lemmas)"]
        Basics["nla::basics (Sign & Zero Lemmas)"]
        Order["nla::order (Inequality Lemmas)"]
        Monotone["nla::monotone (Monotonicity Lemmas)"]
        Grobner["nla::grobner (PDD/Gröbner Basis)"]
        Horner["nla::horner (Horner Expansion)"]
    end
    
    subgraph "Non-Linear Real Arithmetic"
        NRASolver["nra::solver (Real NL Wrapper)"]
        NLSAT["nlsat::solver (CAD Algorithm)"]
    end
    
    TheoryLRA --> LARSolver
    TheoryLRA --> NLACore
    ArithSolver --> LARSolver
    
    LARSolver --> CoreSolver
    LARSolver --> BoundProp
    LARSolver --> IntSolver
    
    NLACore --> Tangents
    NLACore --> Basics
    NLACore --> Order
    NLACore --> Monotone
    NLACore --> Grobner
    NLACore --> Horner
    NLACore --> LARSolver
    NLACore --> NRASolver
    
    NRASolver --> NLSAT
```

**Sources:** [src/smt/theory_lra.cpp:59-184](), [src/math/lp/lar_solver.h:51-70](), [src/math/lp/nla_core.h:48-108](), [src/sat/smt/arith_solver.cpp:24-42]()

## Linear Arithmetic Solver (lar_solver)

### Core Architecture

The `lar_solver` class is the main entry point for linear arithmetic solving. It maintains a tableau representation of linear constraints and uses the simplex algorithm to find feasible solutions. The internal implementation is hidden in `lar_solver::imp`.

```mermaid
graph TB
    subgraph "lp::lar_solver::imp Components"
        IMP["lp::lar_solver::imp (Implementation)"]
        VarReg["lp::var_register (Variable Mapping)"]
        Columns["m_columns (vector<column>)"]
        CoreSolver["lp::lar_core_solver (Simplex Engine)"]
        Constraints["lp::constraint_set (Constraint DB)"]
        Trail["lp::trail_stack (Backtracking)"]
    end
    
    subgraph "Simplex Core (lp::lar_core_solver)"
        RSolver["lp::lar_core_solver::m_r_solver (Rational Simplex)"]
        Tableau["lp::static_matrix A_r (Constraint Matrix)"]
        Basis["m_r_basis (Basic Variables)"]
        NBasis["m_r_nbasis (Non-Basic Variables)"]
    end
    
    IMP --> VarReg
    IMP --> Columns
    IMP --> CoreSolver
    IMP --> Constraints
    IMP --> Trail
    
    CoreSolver --> RSolver
    RSolver --> Tableau
    RSolver --> Basis
    RSolver --> NBasis
```

**Key Classes:**
- `lar_solver`: Main solver interface [src/math/lp/lar_solver.h:51-53]().
- `lar_solver::imp`: Internal implementation managing variables, columns, and the trail [src/math/lp/lar_solver.cpp:18-95]().
- `lar_core_solver`: Implementation of the core simplex algorithm [src/math/lp/lar_core_solver.h:33]().

**Sources:** [src/math/lp/lar_solver.h:51-157](), [src/math/lp/lar_solver.cpp:18-113]()

### Variable Management and Constraints

Variables in `lar_solver` are tracked through a `var_register` and associated with columns that store bounds and dependency information:

| Component | Purpose |
|-----------|---------|
| `var_register` | Maps external variables to internal `lpvar` indices [src/math/lp/lar_solver.cpp:49](). |
| `column` | Stores bounds, witnesses, and variable types (int/real) [src/math/lp/lar_solver.cpp:50](). |
| `constraint_set` | Database of linear constraints with dependency tracking [src/math/lp/lar_solver.cpp:60](). |
| `u_dependency_manager` | Manages proof dependencies for conflict explanation [src/math/lp/lar_solver.cpp:64](). |

The solver supports variable bounds and linear terms represented by `lar_term`, which consists of a set of variable-coefficient pairs [src/math/lp/lar_solver.cpp:21-35]().

**Sources:** [src/math/lp/lar_solver.cpp:43-100](), [src/math/lp/lar_solver.h:240-280]()

### Bound Propagation

The `lp_bound_propagator` class implements bound propagation to derive implied bounds from constraints. It uses `bound_analyzer_on_row` to process rows in the tableau and find tighter bounds for variables.

**Key Features:**
- Derives bounds from equations by fixing all but one variable at their extreme values [src/math/lp/lar_solver.h:111-120]().
- Uses `indexed_uint_set` to track columns with changed bounds for incremental processing [src/math/lp/lar_solver.cpp:61]().
- Maintains maps for improved lower and upper bounds to avoid redundant propagations [src/math/lp/lp_bound_propagator.h:18-22]().

**Sources:** [src/math/lp/lar_solver.h:111-120](), [src/math/lp/lar_solver.cpp:56-61](), [src/math/lp/lp_bound_propagator.h:18-45]()

### Integer Solving

For integer constraints, the `int_solver` class adds Gomory cuts, GCD tests, and branch-and-bound techniques.

| Technique | Code Entity | Purpose |
|-----------|----------------|---------|
| Gomory cuts | `lp::gomory` | Generate cutting planes from fractional basic variables [src/math/lp/int_solver.cpp:9](). |
| GCD test | `lp::int_gcd_test` | Check for integer infeasibility using GCD analysis [src/math/lp/int_solver.cpp:45](). |
| Diophantine | `lp::dioph_eq` | Solve systems of Diophantine equations [src/math/lp/dioph_eq.cpp:47-145](). |
| Patching | `patch_basic_column` | Attempt to fix fractional values without branching [src/math/lp/int_solver.cpp:91-126](). |
| HNF Cuts | `lp::hnf_cutter` | Hermite Normal Form based cuts for integer systems [src/math/lp/int_solver.cpp:42](). |

**Sources:** [src/math/lp/int_solver.cpp:32-60](), [src/math/lp/dioph_eq.cpp:1-46]()

## Non-Linear Arithmetic Solver (nla::solver)

### Core Structure

The `nla::core` class orchestrates non-linear arithmetic solving through a collection of specialized lemma generators. It maintains a database of monomials (`emonics`) and variable equivalences (`var_eqs`).

```mermaid
graph TB
    NLACore["nla::core (Controller)"]
    
    subgraph "nla::core Members"
        Tangents["m_tangents (nla::tangents)"]
        Basics["m_basics (nla::basics)"]
        Order["m_order (nla::order)"]
        Monotone["m_monotone (nla::monotone)"]
        Grobner["m_grobner (nla::grobner)"]
        Horner["m_horner (nla::horner)"]
        Intervals["m_intervals (nla::intervals)"]
        MonBounds["m_monomial_bounds (nla::monomial_bounds)"]
    end
    
    Emonics["m_emons (nla::emonics)"]
    VarEqs["m_evars (nla::var_eqs)"]
    ToRefine["m_to_refine (indexed_uint_set)"]
    
    NLACore --> Tangents
    NLACore --> Basics
    NLACore --> Order
    NLACore --> Monotone
    NLACore --> Grobner
    NLACore --> Horner
    NLACore --> Intervals
    NLACore --> MonBounds
    
    NLACore --> Emonics
    NLACore --> VarEqs
    NLACore --> ToRefine
```

**Sources:** [src/math/lp/nla_core.h:48-108](), [src/math/lp/nla_core.cpp:25-54]()

### Monic Representation

A **monic** represents a product of variables. The `emonics` class manages the database of monics and their canonical forms.

**Key Properties:**
- `m_evars`: Tracks variable equivalences and signs using a union-find structure [src/math/lp/nla_core.h:75]().
- `m_emons`: Stores the actual monic definitions [src/math/lp/nla_core.h:105]().
- `canonize_sign`: Determines the relationship between a monic variable and the product of its factors by following the equivalence tree [src/math/lp/nla_core.cpp:106-132]().

**Sources:** [src/math/lp/nla_core.cpp:134-142](), [src/math/lp/nla_core.h:71-95]()

### Gröbner Basis and PDDs

The `nla::grobner` class uses Polynomial Decision Diagrams (PDDs) to reason about non-linear polynomial equalities.

- `pdd_manager`: Manages PDD nodes and operations, indexed by variable count [src/math/lp/nla_grobner.cpp:27]().
- `pdd_solver`: Saturates a set of polynomial equations to find consequences or conflicts [src/math/lp/nla_grobner.cpp:28]().
- `propagate_fixed`: Detects when a variable must take a specific value based on PDD reduction to a unary or offset polynomial [src/math/lp/nla_grobner.cpp:185-221]().

**Sources:** [src/math/lp/nla_grobner.cpp:23-40](), [src/math/lp/nla_grobner.cpp:185-221]()

## Non-Linear Real Arithmetic (nra::solver)

The `nra::solver` provides a wrapper around the `nlsat::solver` for complete non-linear real arithmetic reasoning using Cylindrical Algebraic Decomposition (CAD).

- **NLSAT Integration**: When heuristic NLA methods fail, the solver can invoke `bounded_nlsat` to search for a model or conflict [src/math/lp/nla_core.h:73]().
- **Backoff Strategy**: `m_nlsat_backoff` controls the frequency of calling the expensive NLSAT solver [src/math/lp/nla_core.h:69]().

**Sources:** [src/math/lp/nla_core.h:69-73](), [src/math/lp/nla_core.cpp:44-47]()

## Theory Integration

### SMT Integration (theory_lra)

The `theory_lra` class integrates arithmetic solving into the legacy SMT framework. It handles internalization, where AST expressions are converted into `lar_term` and `lpvar` indices [src/smt/theory_lra.cpp:88-101]().

### SAT/SMT Integration (arith::solver)

The new `arith::solver` integrates with the `euf::solver`. It manages bounds via `api_bound` objects mapped to SAT literals [src/sat/smt/arith_solver.cpp:24-42]().

**Key Functions:**
- `unit_propagate`: Orchestrates bound propagation and makes the linear system feasible [src/sat/smt/arith_solver.cpp:82-119]().
- `propagate_bound`: Implements basic bound propagation (e.g., $x \le 5 \implies x \le 10$) [src/sat/smt/arith_solver.cpp:137-196]().

**Sources:** [src/sat/smt/arith_solver.cpp:24-42](), [src/sat/smt/arith_solver.cpp:82-119](), [src/smt/theory_arith_core.h:100-138]()

## Data Flow Summary

| Component | Input | Output |
|-----------|-------|--------|
| `theory_lra` / `arith::solver` | SMT/SAT Literals | Internal `lpvar` indices and `lar_term` definitions |
| `lp::lar_solver` | Bounds & Rows | Feasible Assignment or Infeasibility Explanation |
| `lp::int_solver` | Fractional Assignment | Gomory Cuts, HNF Cuts, or Branching |
| `nla::core` | Linear Assignment | Non-linear Lemmas (Linear Cuts to LRA) |
| `nra::solver` | Polynomial Constraints | CAD-based SAT/UNSAT result |

**Sources:** [src/smt/theory_lra.cpp:59-184](), [src/math/lp/lar_solver.cpp:18-95](), [src/math/lp/nla_core.cpp:25-54](), [src/sat/smt/arith_solver.cpp:82-119]()

---

# Page: Sequences and Strings

# Sequences and Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/hs.py](examples/python/hs.py)
- [examples/python/rc2.py](examples/python/rc2.py)
- [src/ast/char_decl_plugin.cpp](src/ast/char_decl_plugin.cpp)
- [src/ast/char_decl_plugin.h](src/ast/char_decl_plugin.h)
- [src/ast/normal_forms/name_exprs.h](src/ast/normal_forms/name_exprs.h)
- [src/ast/reg_decl_plugins.cpp](src/ast/reg_decl_plugins.cpp)
- [src/ast/rewriter/guard_set.cpp](src/ast/rewriter/guard_set.cpp)
- [src/ast/rewriter/guard_set.h](src/ast/rewriter/guard_set.h)
- [src/ast/rewriter/seq_axioms.cpp](src/ast/rewriter/seq_axioms.cpp)
- [src/ast/rewriter/seq_axioms.h](src/ast/rewriter/seq_axioms.h)
- [src/ast/rewriter/seq_derive.cpp](src/ast/rewriter/seq_derive.cpp)
- [src/ast/rewriter/seq_derive.h](src/ast/rewriter/seq_derive.h)
- [src/ast/rewriter/seq_eq_solver.cpp](src/ast/rewriter/seq_eq_solver.cpp)
- [src/ast/rewriter/seq_eq_solver.h](src/ast/rewriter/seq_eq_solver.h)
- [src/ast/rewriter/seq_monadic.cpp](src/ast/rewriter/seq_monadic.cpp)
- [src/ast/rewriter/seq_monadic.h](src/ast/rewriter/seq_monadic.h)
- [src/ast/rewriter/seq_regex_live.h](src/ast/rewriter/seq_regex_live.h)
- [src/ast/rewriter/seq_rewriter.cpp](src/ast/rewriter/seq_rewriter.cpp)
- [src/ast/rewriter/seq_rewriter.h](src/ast/rewriter/seq_rewriter.h)
- [src/ast/rewriter/seq_skolem.cpp](src/ast/rewriter/seq_skolem.cpp)
- [src/ast/rewriter/seq_skolem.h](src/ast/rewriter/seq_skolem.h)
- [src/ast/rewriter/seq_view.cpp](src/ast/rewriter/seq_view.cpp)
- [src/ast/rewriter/seq_view.h](src/ast/rewriter/seq_view.h)
- [src/ast/seq_decl_plugin.cpp](src/ast/seq_decl_plugin.cpp)
- [src/ast/seq_decl_plugin.h](src/ast/seq_decl_plugin.h)
- [src/ast/sls/CMakeLists.txt](src/ast/sls/CMakeLists.txt)
- [src/math/hilbert/heap_trie.h](src/math/hilbert/heap_trie.h)
- [src/math/hilbert/hilbert_basis.cpp](src/math/hilbert/hilbert_basis.cpp)
- [src/model/char_factory.h](src/model/char_factory.h)
- [src/model/seq_factory.h](src/model/seq_factory.h)
- [src/params/theory_seq_params.cpp](src/params/theory_seq_params.cpp)
- [src/params/theory_seq_params.h](src/params/theory_seq_params.h)
- [src/sat/smt/pb_constraint.h](src/sat/smt/pb_constraint.h)
- [src/smt/seq_axioms.cpp](src/smt/seq_axioms.cpp)
- [src/smt/seq_axioms.h](src/smt/seq_axioms.h)
- [src/smt/seq_eq_solver.cpp](src/smt/seq_eq_solver.cpp)
- [src/smt/seq_regex.cpp](src/smt/seq_regex.cpp)
- [src/smt/seq_regex.h](src/smt/seq_regex.h)
- [src/smt/smt_justification.cpp](src/smt/smt_justification.cpp)
- [src/smt/smt_justification.h](src/smt/smt_justification.h)
- [src/smt/theory_char.cpp](src/smt/theory_char.cpp)
- [src/smt/theory_char.h](src/smt/theory_char.h)
- [src/smt/theory_seq.cpp](src/smt/theory_seq.cpp)
- [src/smt/theory_seq.h](src/smt/theory_seq.h)
- [src/smt/theory_seq_empty.h](src/smt/theory_seq_empty.h)
- [src/solver/check_logic.cpp](src/solver/check_logic.cpp)
- [src/test/seq_monadic.cpp](src/test/seq_monadic.cpp)
- [src/test/seq_monadic_bench.cpp](src/test/seq_monadic_bench.cpp)
- [src/test/zstring.cpp](src/test/zstring.cpp)
- [src/util/zstring.cpp](src/util/zstring.cpp)
- [src/util/zstring.h](src/util/zstring.h)

</details>



This page documents the sequence and string theory implementation in Z3. It covers the core theory solvers, expression rewriting, regular expression handling via symbolic automata, and the generation of axioms and Skolem constants.

## 1. Overview

Z3 provides a native theory solver for sequences and strings (`theory_seq`). This solver handles constraints involving generic sequences, character strings, and regular expressions. The implementation relies on a cascading architecture of specialized sub-solvers and a robust rewriting engine.

Key capabilities include:
- **Sequence/String Equations**: Solving equalities and disequalities over concatenations.
- **Regular Expressions**: Membership constraints (`str.in_re`) using symbolic derivatives and monadic decomposition.
- **Axiomatization**: Reducing high-level operations (like `str.extract`, `str.indexof`) to more basic constraints.
- **Length Reasoning**: Integration with the arithmetic theory to handle sequence lengths.

## 2. Architecture and Data Flow

The sequence theory is orchestrated by `theory_seq`, which coordinates several specialized components.

Title: Sequence Theory Component Architecture
```mermaid
graph TD
    Context["smt::context"] -- "Internalizes" --> TheorySeq["theory_seq"]
    
    subgraph "Core Logic"
        TheorySeq --> SeqRewriter["seq_rewriter"]
        TheorySeq --> SeqRegex["seq_regex"]
        TheorySeq --> SeqAxioms["seq_axioms"]
        TheorySeq --> SeqSkolem["seq::skolem"]
        TheorySeq --> SeqEqSolver["seq::eq_solver"]
    end

    subgraph "Support Structures"
        TheorySeq --> SolMap["solution_map"]
        TheorySeq --> ExclTable["exclusion_table"]
    end

    SeqRegex --> SeqMonadic["seq_monadic"]
    SeqMonadic --> GuardSet["guard_set"]
    SeqAxioms --> AxiomsBase["seq::axioms"]
```

### 2.1. Component Roles
*   **`theory_seq`**: The main theory solver class that implements the SMT theory interface [src/smt/theory_seq.h:41-41]().
*   **`seq_rewriter`**: Implements simplification rules for sequence and regex terms [src/ast/rewriter/seq_rewriter.h:44-44]().
*   **`seq_regex`**: Specifically handles regular expression membership and derivative-based propagation [src/smt/seq_regex.h:80-80]().
*   **`seq_monadic`**: Implements whole-language monadic decomposition for regex membership [src/ast/rewriter/seq_monadic.h:84-84]().
*   **`seq::axioms`**: Generates foundational clauses for operations like `extract`, `at`, and `indexof` [src/ast/rewriter/seq_axioms.h:31-31]().
*   **`solution_map`**: Manages a mapping from variables to their substituted representatives during solving [src/smt/theory_seq.h:87-125]().

Sources:
- [src/smt/theory_seq.h:41-125]()
- [src/smt/seq_regex.h:80-142]()
- [src/ast/rewriter/seq_rewriter.h:44-93]()
- [src/ast/rewriter/seq_monadic.h:84-108]()

## 3. Sequence Declaration Plugin

The `seq_decl_plugin` defines the sorts and operators for the theory.

### 3.1. Sorts and Operators
Z3 distinguishes between generic sequences (`SEQ_SORT`) and regular expressions (`RE_SORT`). Strings are represented as sequences of characters [src/ast/seq_decl_plugin.h:32-37]().

| Decl Kind | Operation | Description |
| :--- | :--- | :--- |
| `OP_SEQ_UNIT` | `seq.unit` | Creates a singleton sequence from an element [src/ast/seq_decl_plugin.h:40-40](). |
| `OP_SEQ_CONCAT` | `seq.++` | Concatenates two or more sequences [src/ast/seq_decl_plugin.h:42-42](). |
| `OP_SEQ_LENGTH` | `seq.len` | Returns the integer length of a sequence [src/ast/seq_decl_plugin.h:52-52](). |
| `OP_SEQ_IN_RE` | `str.in_re` | Membership test for regular expressions [src/ast/seq_decl_plugin.h:56-56](). |
| `OP_RE_STAR` | `re.*` | Kleene star operator for regex [src/ast/seq_decl_plugin.h:66-66](). |
| `OP_STRING_ITOS` | `str.from_int` | Converts integer to string [src/ast/seq_decl_plugin.h:87-87](). |

Sources:
- [src/ast/seq_decl_plugin.h:32-115]()
- [src/ast/seq_decl_plugin.cpp:177-203]()

## 4. Solving Strategy (theory_seq)

The solver uses a "cascading" approach, where different solving phases are invoked during `final_check`.

Title: theory_seq Solving Pipeline
```mermaid
flowchart TD
    Start["theory_seq::check"] --> Simplify["simplify_and_solve_eqs"]
    Simplify --> Regex["seq_regex::propagate_in_re"]
    Regex --> NQs["solve_nqs (Disequalities)"]
    NQs --> FixedLen["fixed_length (Length-based splitting)"]
    FixedLen --> LenSplit["len_based_split"]
    LenSplit --> Branch["branch_variable (Case analysis)"]
    Branch --> Coherence["check_length_coherence"]
```

### 4.1. Key Solving Phases
*   **`simplify_and_solve_eqs`**: Canonizes equalities, solves unit equations (e.g., $x = t$), and handles binary equations like $xa = bx$ [src/smt/theory_seq.cpp:20-25]().
*   **`solve_nqs`**: Handles disequalities $s \neq t$ by attempting to find a point of difference or creating literals for $s_i = t_i$ [src/smt/theory_seq.cpp:46-50]().
*   **`len_based_split`**: Uses length offsets from the arithmetic theory to decompose concatenations [src/smt/seq_eq_solver.cpp:187-237]().
*   **`branch_variable`**: When direct solving is stuck, the solver branches on possible decompositions of sequence variables based on their lengths [src/smt/theory_seq.cpp:77-88]().

Sources:
- [src/smt/theory_seq.cpp:18-97]()
- [src/smt/seq_eq_solver.cpp:30-90]()
- [src/smt/theory_seq.h:149-183]()

## 5. Regular Expression Handling

Regular expressions are handled primarily in `seq_regex.cpp`. The solver utilizes a modern monadic decomposition approach alongside legacy unfolding.

### 5.1. Monadic Decomposition
The `seq_monadic` engine decomposes membership constraints of the form $x \cdot u \in R$ into a disjunction of conjunctions of per-variable views [src/ast/rewriter/seq_monadic.h:22-34]().
*   **Reach View**: The variable's value drives the derivative automaton from state $q_0$ to $q_1$ [src/ast/rewriter/seq_monadic.h:29-31]().
*   **Membership View**: The variable's value is in the language of state $q_0$ [src/ast/rewriter/seq_monadic.h:32-32]().

The search is explored as a depth-first search tree with per-variable emptiness pruning to avoid DNF explosion [src/ast/rewriter/seq_monadic.h:37-42]().

### 5.2. Symbolic Derivatives
The solver uses symbolic derivative cofactors as Brzozowski states or light-weight Antimirov states [src/ast/rewriter/seq_monadic.h:18-20]().
*   **`der_elem`**: Computes the derivative of a regex with respect to an element [src/ast/rewriter/seq_monadic.cpp:97-112]().
*   **`interval_cofactors`**: Translates cofactor guards into the range algebra, producing a minimal ordered-ITE representation of the transition relation [src/ast/rewriter/seq_monadic.cpp:153-158]().

Sources:
- [src/smt/seq_regex.cpp:48-60]()
- [src/ast/rewriter/seq_monadic.cpp:97-158]()
- [src/ast/rewriter/seq_monadic.h:10-62]()

## 6. Rewriting and Simplification

The `seq_rewriter` provides cheap, local simplifications before the theory solver sees the constraints.

### 6.1. Component Interactions
Title: seq_rewriter Internal Logic
```mermaid
graph LR
    Rewriter["seq_rewriter"] --> SeqUtil["seq_util"]
    Rewriter --> ArithUtil["arith_util"]
    Rewriter --> SeqDerive["seq::derive"]
    Rewriter --> OpCache["op_cache"]

    subgraph "Simplification Methods"
        Rewriter -- "Flattening" --> mk_seq_concat["mk_seq_concat"]
        Rewriter -- "Regex Opt" --> mk_bool_app["mk_bool_app"]
        Rewriter -- "Length Calc" --> mk_seq_length["mk_seq_length"]
    end
```

### 6.2. Rewriting Rules
*   **`mk_bool_app`**: Simplifies boolean combinations of regex memberships, merging intersections: `(s in R1) && (s in R2)` $\rightarrow$ `s in (R1 & R2)` [src/ast/rewriter/seq_rewriter.cpp:61-129]().
*   **`mk_seq_concat`**: Flattens nested concatenations and removes empty sequences [src/ast/rewriter/seq_rewriter.h:117-117]().
*   **`mk_re_derivative`**: Computes symbolic derivatives for regular expressions during rewriting [src/ast/rewriter/seq_rewriter.cpp:180-183]().

Sources:
- [src/ast/rewriter/seq_rewriter.cpp:46-235]()
- [src/ast/rewriter/seq_rewriter.h:81-185]()

## 7. Axiomatization and Skolemization

Complex operations are reduced to basic ones via `seq::axioms`.

### 7.1. Reduction Axioms
For `(str.extract s i l)`, the solver generates axioms covering boundary cases and decomposition [src/ast/rewriter/seq_axioms.cpp:196-235]():
*   **Empty Cases**: If $i < 0$ or $i \ge |s|$ or $l \le 0$, the result is empty.
*   **Decomposition**: $0 \le i < |s| \land l > 0 \implies s = x \cdot e \cdot y$ where $|x| = i$ and $|e| = \min(l, |s|-i)$.

### 7.2. Skolem Functions
The `seq::skolem` class creates internal constants to witness properties [src/ast/rewriter/seq_skolem.h:23-30]():
*   **`mk_pre` / `mk_post`**: Used in decomposition axioms to represent segments before/after a substring.
*   **`mk_align`**: Used in length-based splitting to align two sequences with a specific offset [src/smt/seq_eq_solver.cpp:209-217]().

Sources:
- [src/ast/rewriter/seq_axioms.cpp:196-240]()
- [src/ast/rewriter/seq_axioms.h:31-65]()
- [src/ast/rewriter/seq_skolem.h:23-50]()
- [src/smt/seq_eq_solver.cpp:205-220]()

---

# Page: Bit-Vectors and Rewriting

# Bit-Vectors and Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_datatype.cpp](src/api/api_datatype.cpp)
- [src/ast/arith_decl_plugin.cpp](src/ast/arith_decl_plugin.cpp)
- [src/ast/arith_decl_plugin.h](src/ast/arith_decl_plugin.h)
- [src/ast/array_decl_plugin.cpp](src/ast/array_decl_plugin.cpp)
- [src/ast/array_decl_plugin.h](src/ast/array_decl_plugin.h)
- [src/ast/ast_pp.h](src/ast/ast_pp.h)
- [src/ast/bv_decl_plugin.cpp](src/ast/bv_decl_plugin.cpp)
- [src/ast/bv_decl_plugin.h](src/ast/bv_decl_plugin.h)
- [src/ast/datatype_decl_plugin.cpp](src/ast/datatype_decl_plugin.cpp)
- [src/ast/datatype_decl_plugin.h](src/ast/datatype_decl_plugin.h)
- [src/ast/dl_decl_plugin.cpp](src/ast/dl_decl_plugin.cpp)
- [src/ast/dl_decl_plugin.h](src/ast/dl_decl_plugin.h)
- [src/ast/rewriter/arith_rewriter.cpp](src/ast/rewriter/arith_rewriter.cpp)
- [src/ast/rewriter/arith_rewriter.h](src/ast/rewriter/arith_rewriter.h)
- [src/ast/rewriter/array_rewriter.cpp](src/ast/rewriter/array_rewriter.cpp)
- [src/ast/rewriter/array_rewriter.h](src/ast/rewriter/array_rewriter.h)
- [src/ast/rewriter/bit_blaster/bit_blaster.cpp](src/ast/rewriter/bit_blaster/bit_blaster.cpp)
- [src/ast/rewriter/bit_blaster/bit_blaster.h](src/ast/rewriter/bit_blaster/bit_blaster.h)
- [src/ast/rewriter/bit_blaster/bit_blaster_rewriter.cpp](src/ast/rewriter/bit_blaster/bit_blaster_rewriter.cpp)
- [src/ast/rewriter/bit_blaster/bit_blaster_rewriter.h](src/ast/rewriter/bit_blaster/bit_blaster_rewriter.h)
- [src/ast/rewriter/bit_blaster/bit_blaster_tpl.h](src/ast/rewriter/bit_blaster/bit_blaster_tpl.h)
- [src/ast/rewriter/bit_blaster/bit_blaster_tpl_def.h](src/ast/rewriter/bit_blaster/bit_blaster_tpl_def.h)
- [src/ast/rewriter/bv_rewriter.cpp](src/ast/rewriter/bv_rewriter.cpp)
- [src/ast/rewriter/bv_rewriter.h](src/ast/rewriter/bv_rewriter.h)
- [src/ast/rewriter/datatype_rewriter.cpp](src/ast/rewriter/datatype_rewriter.cpp)
- [src/ast/rewriter/poly_rewriter.h](src/ast/rewriter/poly_rewriter.h)
- [src/ast/rewriter/poly_rewriter_def.h](src/ast/rewriter/poly_rewriter_def.h)
- [src/ast/rewriter/th_rewriter.cpp](src/ast/rewriter/th_rewriter.cpp)
- [src/ast/rewriter/th_rewriter.h](src/ast/rewriter/th_rewriter.h)
- [src/model/model_smt2_pp.cpp](src/model/model_smt2_pp.cpp)
- [src/nlsat/tactic/nlsat_tactic.cpp](src/nlsat/tactic/nlsat_tactic.cpp)
- [src/params/array_rewriter_params.pyg](src/params/array_rewriter_params.pyg)
- [src/params/bv_rewriter_params.pyg](src/params/bv_rewriter_params.pyg)
- [src/qe/qe_dl_plugin.cpp](src/qe/qe_dl_plugin.cpp)
- [src/sat/smt/array_axioms.cpp](src/sat/smt/array_axioms.cpp)
- [src/sat/smt/array_internalize.cpp](src/sat/smt/array_internalize.cpp)
- [src/sat/smt/array_model.cpp](src/sat/smt/array_model.cpp)
- [src/sat/smt/array_solver.cpp](src/sat/smt/array_solver.cpp)
- [src/sat/smt/array_solver.h](src/sat/smt/array_solver.h)
- [src/smt/smt_theory.cpp](src/smt/smt_theory.cpp)
- [src/smt/smt_theory.h](src/smt/smt_theory.h)
- [src/smt/theory_bv.cpp](src/smt/theory_bv.cpp)
- [src/smt/theory_bv.h](src/smt/theory_bv.h)
- [src/smt/theory_datatype.cpp](src/smt/theory_datatype.cpp)
- [src/smt/theory_datatype.h](src/smt/theory_datatype.h)
- [src/smt/theory_dl.cpp](src/smt/theory_dl.cpp)
- [src/tactic/arith/purify_arith_tactic.cpp](src/tactic/arith/purify_arith_tactic.cpp)
- [src/tactic/bv/bit_blaster_model_converter.h](src/tactic/bv/bit_blaster_model_converter.h)

</details>



This page documents Z3's bit-vector theory implementation, its polynomial rewriting framework, and the theory solver integration. It covers bit-vector sorts, operators, simplification rules, and the declaration plugin system that bridges AST expressions to the solver core.

## Overview

Z3's bit-vector and arithmetic support is structured into several layers:

1.  **Declaration Plugins**: Define bit-vector, arithmetic, and datatype sorts and operators ([src/ast/bv_decl_plugin.cpp:27-43](), [src/ast/arith_decl_plugin.cpp:120-138](), [src/ast/datatype_decl_plugin.cpp:110-123]()).
2.  **Polynomial Rewriting Framework**: A generic template-based system for algebraic simplification of bit-vectors and arithmetic ([src/ast/rewriter/poly_rewriter.h](), [src/ast/rewriter/poly_rewriter_def.h]()).
3.  **Domain Rewriters**: Specialized rules for bit-vector ([src/ast/rewriter/bv_rewriter.cpp]()), arithmetic ([src/ast/rewriter/arith_rewriter.cpp]()), and array ([src/ast/rewriter/array_rewriter.cpp]()) logic.
4.  **Theory Solvers**: Legacy SMT solvers like `theory_bv` ([src/smt/theory_bv.cpp]()) and `theory_datatype` ([src/smt/theory_datatype.cpp]()), and new SAT-based SMT engine solvers.

## System Architecture: From AST to Rewriter

The following diagram illustrates the flow of a bit-vector expression from its declaration to its simplification via the rewriter subsystem.

```mermaid
graph TD
    subgraph "AST & Declaration Space"
        BVPlugin["bv_decl_plugin"]
        ArithPlugin["arith_decl_plugin"]
        Expr["expr (Bit-Vector/Arith)"]
    end

    subgraph "Rewriting Orchestration"
        ThRW["th_rewriter"]
        BVRW["bv_rewriter"]
        ArithRW["arith_rewriter"]
        PolyRW["poly_rewriter&lt;Config&gt;"]
    end

    subgraph "Internalization (Legacy SMT)"
        SMTContext["smt::context"]
        ThBV["smt::theory_bv"]
        ThDT["smt::theory_datatype"]
    end

    Expr --> ThRW
    ThRW -->|"fid == bv_fid"| BVRW
    ThRW -->|"fid == arith_fid"| ArithRW
    BVRW --> PolyRW
    ArithRW --> PolyRW
    
    Expr --> SMTContext
    SMTContext -->|"internalize"| ThBV
    SMTContext -->|"internalize"| ThDT
    ThBV -->|"mk_bits"| ThBV
```

**Diagram: Expression Processing and Theory Integration**

Sources: [src/ast/rewriter/th_rewriter.cpp:47-84](), [src/ast/rewriter/th_rewriter.cpp:117-130](), [src/smt/theory_bv.cpp:48-74](), [src/smt/theory_datatype.cpp:112-134]()

## Polynomial Rewriting Framework

The `poly_rewriter` template provides a foundation for rewriting polynomial-like expressions. It is instantiated by `bv_rewriter` and `arith_rewriter` to provide consistent algebraic normalization.

### Template Configuration and Dispatch

The framework relies on a `Config` class (like `bv_rewriter_core` or `arith_rewriter_core`) to define domain-specific constants and operator kinds.

| Rewriter Core | Addition Kind | Multiplication Kind | Numeral Kind |
| :--- | :--- | :--- | :--- |
| `bv_rewriter_core` | `OP_BADD` | `OP_BMUL` | `OP_BIT0` / `OP_BIT1` |
| `arith_rewriter_core` | `OP_ADD` | `OP_MUL` | `OP_NUM` |

Sources: [src/ast/rewriter/bv_rewriter.cpp:93-100](), [src/ast/rewriter/arith_rewriter.cpp:69-70](), [src/ast/rewriter/poly_rewriter_def.h:150-205]()

## Bit-Vector Rewriter Implementation

The `bv_rewriter` class implements specialized simplification rules for bit-vector operators. The main entry point is `mk_app_core`, which dispatches based on the `decl_kind` defined in the `bv_decl_plugin`.

### Key Rewriting Rules

| Operator Category | Key Simplifications | File Reference |
| :--- | :--- | :--- |
| **Comparisons** | `mk_ule`, `mk_slt`, etc. Constant folding and range reduction. | [src/ast/rewriter/bv_rewriter.cpp:61-92]() |
| **Arithmetic** | `mk_bv_add`, `mk_bv_mul`, `mk_sub`, `mk_uminus`. | [src/ast/rewriter/bv_rewriter.cpp:93-112]() |
| **Shifts** | `mk_bv_shl`, `mk_bv_lshr`, `mk_bv_ashr`. Constant shift amounts are folded. | [src/ast/rewriter/bv_rewriter.cpp:113-124]() |
| **Conversions** | `mk_zero_extend`, `mk_sign_extend`, `mk_int2bv`. | [src/ast/rewriter/bv_rewriter.cpp:166-171, 205-207]() |
| **Bitwise** | `mk_bv_or`, `mk_bv_xor`, `mk_bv_not`, `mk_bv_and`. | [src/ast/rewriter/bv_rewriter.cpp:172-186]() |

### Extraction and Concatenation
- **Concatenation**: `mk_concat` simplifies nested concatenations and folds adjacent constants ([src/ast/rewriter/bv_rewriter.cpp:155-157]()).
- **Extraction**: `mk_extract` simplifies `(extract (extract x))` and `(extract (concat ...))` ([src/ast/rewriter/bv_rewriter.cpp:158-161]()).

Sources: [src/ast/rewriter/bv_rewriter.cpp:54-220](), [src/ast/rewriter/th_rewriter.cpp:147-167]()

## Arithmetic and Array Rewriting

### Arithmetic Rewriting
`arith_rewriter` handles `Int` and `Real` sorts. It performs:
- **Polynomial Normalization**: Sum-of-monomials via `poly_rewriter` ([src/ast/rewriter/arith_rewriter.cpp:49-52]()).
- **GCD Simplification**: `get_coeffs_gcd` and `div_polynomial` are used to simplify integer linear equations ([src/ast/rewriter/arith_rewriter.cpp:108-133, 135-171]()).
- **Transcendental Functions**: Basic folding for `sin`, `cos`, `tan`, etc. ([src/ast/rewriter/arith_rewriter.cpp:85-93]()).

### Array Rewriting
`array_rewriter` simplifies `select` and `store` operations:
- **Select-over-Store**: `select(store(a, i, v), i) -> v` and `select(store(a, i, v), j) -> select(a, j)` if `i != j` ([src/ast/rewriter/array_rewriter.cpp:198-202]()).
- **Store-over-Store**: `store(store(a, i, v), i, w) -> store(a, i, w)` ([src/ast/rewriter/array_rewriter.cpp:148-157]()).
- **Constant Arrays**: `store(const(v), i, v) -> const(v)` ([src/ast/rewriter/array_rewriter.cpp:187-191]()).

Sources: [src/ast/rewriter/arith_rewriter.cpp:59-106](), [src/ast/rewriter/array_rewriter.cpp:44-118](), [src/ast/rewriter/array_rewriter.cpp:142-205]()

## Theory Solver Integration (Legacy SMT)

The legacy `smt::theory_bv` and `smt::theory_datatype` solvers handle internalization and bit-blasting within the `smt::context`.

### Bit-Vector Internalization
1.  **Variable Creation**: `mk_var` creates a theory variable for a bit-vector enode ([src/smt/theory_bv.cpp:32-40]()).
2.  **Bit Blasting**: `mk_bits` creates a boolean variable (SAT literal) for every bit of the bit-vector ([src/smt/theory_bv.cpp:48-74]()).
3.  **Bit2Bool**: `mk_bit2bool` creates atoms that link a bit-vector bit to a boolean variable ([src/smt/theory_bv.cpp:88-151]()).

### Datatype Internalization
1.  **Accessor Axioms**: Generates axioms like `(= (acc_i (mk_c ... v_i ...)) v_i)` ([src/smt/theory_datatype.cpp:167-195]()).
2.  **Constructor Axioms**: Generates axioms for the "is-constructor" predicate ([src/smt/theory_datatype.cpp:140-159]()).
3.  **Equality Propagation**: Uses `dt_eq_justification` to propagate equalities inferred by the theory ([src/smt/theory_datatype.cpp:33-40]()).

Sources: [src/smt/theory_bv.cpp:32-74, 88-151](), [src/smt/theory_datatype.cpp:87-134, 167-195](), [src/sat/smt/array_axioms.cpp:132-143]()

## Declaration Plugin System

Plugins define the vocabulary of Z3 theories.

```mermaid
graph TB
    subgraph "bv_decl_plugin"
        BV_Sort["mk_bv_sort(sz)"]
        BV_Ops["mk_binary / mk_unary"]
        BV_Kinds["OP_BADD, OP_BAND, OP_CONCAT..."]
    end

    subgraph "arith_decl_plugin"
        Arith_Sort["mk_sort(REAL_SORT/INT_SORT)"]
        Arith_Nums["mk_numeral (rational/algebraic)"]
        Arith_Kinds["OP_ADD, OP_MUL, OP_LE..."]
    end

    subgraph "datatype_decl_plugin"
        DT_Sort["instantiate(sort_params)"]
        DT_Acc["accessor::instantiate"]
        DT_Kinds["OP_DT_CONSTRUCTOR, OP_DT_ACCESSOR"]
    end
```

**Diagram: Declaration Plugin Entity Space**

- **Bit-Vectors**: `bv_decl_plugin` manages bit-vector sorts indexed by size ([src/ast/bv_decl_plugin.cpp:154-170]()).
- **Arithmetic**: `arith_decl_plugin` supports rational and irrational algebraic numbers via `algebraic_numbers::manager` ([src/ast/arith_decl_plugin.cpp:26-63, 75-98]()).
- **Datatypes**: `datatype::def` and `datatype::constructor` handle recursive sort definitions ([src/ast/datatype_decl_plugin.cpp:79-99, 110-123]()).

Sources: [src/ast/bv_decl_plugin.cpp:48-66](), [src/ast/arith_decl_plugin.cpp:120-157](), [src/ast/datatype_decl_plugin.cpp:39-54]()

---

# Page: Recursive Functions

# Recursive Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/ast.cpp](src/ast/ast.cpp)
- [src/ast/ast.h](src/ast/ast.h)
- [src/ast/recfun_decl_plugin.cpp](src/ast/recfun_decl_plugin.cpp)
- [src/ast/recfun_decl_plugin.h](src/ast/recfun_decl_plugin.h)
- [src/sat/smt/recfun_solver.cpp](src/sat/smt/recfun_solver.cpp)
- [src/sat/smt/recfun_solver.h](src/sat/smt/recfun_solver.h)
- [src/smt/theory_recfun.cpp](src/smt/theory_recfun.cpp)
- [src/smt/theory_recfun.h](src/smt/theory_recfun.h)

</details>



Z3's recursive function theory enables defining and reasoning about functions that call themselves directly or indirectly. The implementation provides definition management through the `recfun::decl::plugin`, case expansion to split conditional definitions into multiple paths, body unrolling to instantiate function bodies with concrete arguments, and depth-limited exploration to prevent infinite recursion during solving.

## Definition Management

The recursive function declaration plugin manages function definitions and their metadata. The core data structures are `recfun::def` for function definitions and `recfun::case_def` for individual execution paths.

### Definition Structure

**Diagram: Recursive Function Definition Components**
```mermaid
graph TB
    subgraph "recfun::def"
        DefFields["m_name: symbol<br/>m_domain: sort_ref_vector<br/>m_range: sort_ref<br/>m_vars: vars<br/>m_decl: func_decl_ref<br/>m_rhs: expr_ref<br/>m_is_macro: bool"]
        Cases["m_cases: vector&lt;case_def&gt;"]
    end
    
    subgraph "recfun::case_def"
        CaseFields["m_pred: func_decl_ref<br/>m_guards: expr_ref_vector<br/>m_rhs: expr_ref<br/>m_def: def*<br/>m_immediate: bool"]
    end
    
    DefFields --> Cases
    Cases --> CaseFields
    CaseFields --> DefFields
```

A `recfun::def` [src/ast/recfun_decl_plugin.h:105-145]() represents a complete function definition:
- `m_name`: Function symbol [src/ast/recfun_decl_plugin.h:111-111]().
- `m_domain`/`m_range`: Function signature (argument sorts and return sort) [src/ast/recfun_decl_plugin.h:112-113]().
- `m_vars`: Formal parameters as `var` expressions [src/ast/recfun_decl_plugin.h:114-114]().
- `m_decl`: The `func_decl` with family_id `OP_FUN_DEFINED` [src/ast/recfun_decl_plugin.h:116-116]().
- `m_rhs`: The original right-hand side expression [src/ast/recfun_decl_plugin.h:117-117]().
- `m_cases`: Vector of case definitions (execution paths) [src/ast/recfun_decl_plugin.h:115-115]().
- `m_is_macro`: True if non-recursive (single case, no self-reference) [src/ast/recfun_decl_plugin.h:119-119]().

Each `recfun::case_def` [src/ast/recfun_decl_plugin.h:58-97]() represents one execution path:
- `m_pred`: Case predicate declaration (family_id `OP_FUN_CASE_PRED`) [src/ast/recfun_decl_plugin.h:60-60]().
- `m_guards`: Conjunction of conditions for this case [src/ast/recfun_decl_plugin.h:61-61]().
- `m_rhs`: Right-hand side expression for this case [src/ast/recfun_decl_plugin.h:62-62]().
- `m_immediate`: True if RHS contains no recursive calls [src/ast/recfun_decl_plugin.h:64-64]().

### Plugin Management

**Diagram: Declaration Plugin and Definition Registry**
```mermaid
graph LR
    Plugin["recfun::decl::plugin"]
    
    DefMap["m_defs<br/>obj_map&lt;func_decl, def*&gt;"]
    CaseMap["m_case_defs<br/>obj_map&lt;func_decl, case_def*&gt;"]
    
    Util["recfun::util"]
    
    Plugin --> DefMap
    Plugin --> CaseMap
    Plugin --> Util
    
    DefMap --> Def1["def"]
    DefMap --> Def2["def"]
    CaseMap --> Case1["case_def"]
    CaseMap --> Case2["case_def"]
```

The `recfun::decl::plugin` [src/ast/recfun_decl_plugin.h:161-224]() maintains:
- `m_defs`: Map from `func_decl` to `def*` for defined functions [src/ast/recfun_decl_plugin.h:167-167]().
- `m_case_defs`: Map from case predicate `func_decl` to `case_def*` [src/ast/recfun_decl_plugin.h:168-168]().
- `m_has_rec_defs`: Flag indicating presence of truly recursive definitions [src/ast/recfun_decl_plugin.h:169-169]().

Key operations:
- `mk_def`: Create a new function definition [src/ast/recfun_decl_plugin.h:189-189]().
- `set_definition`: Complete a `promise_def` by computing cases from RHS [src/ast/recfun_decl_plugin.h:151-152]().
- `has_def`/`get_def`: Query and retrieve definitions [src/ast/recfun_decl_plugin.h:191-192]().
- `has_case_def`/`get_case_def`: Query and retrieve case definitions [src/ast/recfun_decl_plugin.h:193-194]().

Sources: [src/ast/recfun_decl_plugin.h:58-224](), [src/ast/recfun_decl_plugin.cpp:35-91]()

## Case Expansion

Case expansion converts a function definition with conditional expressions into multiple execution paths. The algorithm analyzes `ite` (if-then-else) expressions in the RHS to generate a case for each distinct control flow path.

### ITE Analysis and Case Generation

**Diagram: Case Expansion Algorithm**
```mermaid
graph TB
    Start["def::compute_cases"]
    
    CheckITE{"contains_ite(u, rhs)?"}
    SingleCase["Add single case<br/>guards=empty<br/>rhs=original"]
    
    AnalyzeITE["Analyze ITE structure<br/>case_state"]
    
    Branch["Branch on ITE expression"]
    TrueBranch["Path with condition=true<br/>substitute then-branch"]
    FalseBranch["Path with condition=false<br/>substitute else-branch"]
    
    Leaf["Leaf path reached"]
    GenCase["Generate case_def<br/>with accumulated guards"]
    
    Start --> CheckITE
    CheckITE -->|No| SingleCase
    CheckITE -->|Yes| AnalyzeITE
    AnalyzeITE --> Branch
    Branch --> TrueBranch
    Branch --> FalseBranch
    TrueBranch --> Leaf
    FalseBranch --> Leaf
    Leaf --> GenCase
```

The `def::compute_cases` method [src/ast/recfun_decl_plugin.cpp:354-408]() performs:

1. **ITE Detection**: Checks if RHS contains `ite` expressions where the test or branches contain defined functions using `contains_ite` [src/ast/recfun_decl_plugin.cpp:111-125]().
2. **Backtracking Search**: Uses `case_state` [src/ast/recfun_decl_plugin.cpp:168-201]() with branches stored in a `region` allocator [src/ast/recfun_decl_plugin.cpp:169-170]().
3. **Path Construction**: For each ITE encountered, creates two branches (True/False) and accumulates conditions into `choice_lst` [src/ast/recfun_decl_plugin.cpp:136-141]().
4. **Case Generation**: When a leaf is reached, creates `case_def` with accumulated guards [src/ast/recfun_decl_plugin.cpp:400-405]().

### Case Predicate Creation

Each generated case gets a unique predicate symbol:

```mermaid
graph LR
    Def["def<br/>fact(n)"]
    
    Case0["case_def[0]<br/>guards: n≤1"]
    Case1["case_def[1]<br/>guards: n&gt;1"]
    
    Pred0["C_fact_0<br/>OP_FUN_CASE_PRED<br/>parameters: [0, fact_decl]"]
    Pred1["C_fact_1<br/>OP_FUN_CASE_PRED<br/>parameters: [1, fact_decl]"]
    
    Def --> Case0
    Def --> Case1
    Case0 --> Pred0
    Case1 --> Pred1
```

The `case_def` constructor [src/ast/recfun_decl_plugin.cpp:35-50]() creates:
- A `func_decl` with `decl_kind` `OP_FUN_CASE_PRED` [src/ast/recfun_decl_plugin.cpp:48-48]().
- Parameters: case index (PARAM_INT) and parent `def`'s `func_decl` (PARAM_AST) [src/ast/recfun_decl_plugin.cpp:47-47]().
- Range: Boolean sort [src/ast/recfun_decl_plugin.cpp:49-49]().

Sources: [src/ast/recfun_decl_plugin.cpp:35-201](), [src/ast/recfun_decl_plugin.cpp:354-408](), [src/ast/recfun_decl_plugin.h:34-46]()

## Body Unrolling

Body unrolling instantiates a function's RHS by substituting formal parameters with concrete argument expressions.

### Variable Substitution

**Diagram: Body Expansion Process**
```mermaid
graph LR
    App["f(args)<br/>Application"]
    
    CasePred["C_f_i(args)<br/>Case predicate"]
    
    Guards["guards[vars/args]<br/>Instantiated guards"]
    
    RHS["rhs[vars/args]<br/>Instantiated body"]
    
    Axiom["guards ⇒ f(args)=rhs<br/>Body axiom"]
    
    App --> CasePred
    CasePred --> Guards
    CasePred --> RHS
    Guards --> Axiom
    RHS --> Axiom
```

The substitution process [src/smt/theory_recfun.cpp:223-233](), [src/sat/smt/recfun_solver.cpp:52-58]():

1. **Variable Ordering**: Checks for standard index ordering using `is_standard_order` [src/sat/smt/recfun_solver.h:80-82]().
2. **Substitution**: Uses `var_subst` to replace variables with argument expressions [src/sat/smt/recfun_solver.cpp:54-55]().
3. **Simplification**: Applies rewriter to simplify the instantiated expression [src/sat/smt/recfun_solver.cpp:56-56]().

### Macro Expansion

Macros (non-recursive functions) receive special treatment:

**Diagram: Macro vs Recursive Expansion**
```mermaid
graph TB
    subgraph "Macro Expansion"
        M1["f(args) where f is macro"]
        M2["Single case<br/>no guard"]
        M3["Unit clause:<br/>f(args) = rhs[vars/args]"]
    end
    
    subgraph "Recursive Expansion"
        R1["f(args) where f is recursive"]
        R2["Multiple cases<br/>guarded"]
        R3["Case axioms +<br/>Body axioms"]
    end
    
    M1 --> M2
    M2 --> M3
    R1 --> R2
    R2 --> R3
```

The `assert_macro_axiom` methods [src/smt/theory_recfun.cpp:282-295](), [src/sat/smt/recfun_solver.cpp:66-77]() directly assert `f(args) = rhs[vars/args]` as a unit clause or unit equality.

Sources: [src/smt/theory_recfun.cpp:223-233](), [src/smt/theory_recfun.cpp:282-295](), [src/sat/smt/recfun_solver.cpp:52-77]()

## Depth-Limited Exploration

To prevent infinite recursion, Z3 uses guards to disable case predicate expansions beyond a depth limit.

### Guard Mechanism

**Diagram: Guard States and Transitions**
```mermaid
stateDiagram-v2
    [*] --> Disabled: Case predicate created<br/>depth > limit
    
    Disabled --> Enabled: Unsat core contains<br/>depth_limit ∨ ¬guard
    
    Enabled --> [*]: Guard asserted
    
    note right of Disabled
        m_disabled_guards
        Axiom: depth_limit ⇒ ¬guard
    end note
    
    note right of Enabled
        m_enabled_guards
        Axioms: guard ⇔ ⋀guards_i
    end note
```

The guard system uses:
- `m_disabled_guards`: Case predicates blocked by depth limit [src/smt/theory_recfun.h:41](), [src/sat/smt/recfun_solver.h:44]().
- `m_enabled_guards`: Case predicates allowed to expand [src/smt/theory_recfun.h:42](), [src/sat/smt/recfun_solver.h:45]().
- `m_num_rounds`: Current recursion depth limit [src/smt/theory_recfun.h:47](), [src/sat/smt/recfun_solver.h:50]().

### Depth Assignment

In `theory_recfun`, the `set_depth_rec` method [src/smt/theory_recfun.cpp:188-199]() traverses subterms and assigns depth to defined function applications and case predicates using `for_each_expr` [src/smt/theory_recfun.cpp:198-198]().

### Incremental Deepening

The `should_research` methods [src/smt/theory_recfun.cpp:428-465](), [src/sat/smt/recfun_solver.cpp:300-346]() handle the logic for increasing the recursion depth when the solver hits a limit. It increments `m_num_rounds` [src/smt/theory_recfun.cpp:443-443]() and selects guards to enable from `m_disabled_guards`.

Sources: [src/smt/theory_recfun.h:41-47](), [src/smt/theory_recfun.cpp:188-207](), [src/smt/theory_recfun.cpp:428-465](), [src/sat/smt/recfun_solver.cpp:300-346]()

## Theory Solver Integration

Z3 provides recursive function support through two theory solvers: `theory_recfun` for the legacy SMT core and `recfun::solver` for the newer SAT-based SMT engine.

### Propagation Queue

**Diagram: Propagation Item Types and Processing**
```mermaid
graph TB
    Queue["m_propagation_queue<br/>scoped_ptr_vector&lt;propagation_item&gt;"]
    
    CaseItem["propagation_item<br/>m_case: case_expansion*"]
    BodyItem["propagation_item<br/>m_body: body_expansion*"]
    GuardItem["propagation_item<br/>m_guard: expr*"]
    CoreItem["propagation_item<br/>m_core: expr_ref_vector*"]
    
    CaseProc["assert_case_axioms<br/>Generate case predicates"]
    BodyProc["assert_body_axiom<br/>Expand function body"]
    GuardProc["activate_guard/assert_guard<br/>Assert guard equivalences"]
    CoreProc["block_core<br/>Block invalid path"]
    
    Queue --> CaseItem
    Queue --> BodyItem
    Queue --> GuardItem
    Queue --> CoreItem
    
    CaseItem --> CaseProc
    BodyItem --> BodyProc
    GuardItem --> GuardProc
    CoreItem --> CoreProc
```

Processing occurs in `propagate` [src/smt/theory_recfun.cpp:135-150]() or `unit_propagate` [src/sat/smt/recfun_solver.cpp:210-228](), which iterate through the `m_propagation_queue` [src/smt/theory_recfun.h:51](), [src/sat/smt/recfun_solver.h:52]().

### Internalization and Expansion Triggers

**Diagram: Term Internalization Flow**
```mermaid
sequenceDiagram
    participant Ctx as smt::context / euf::solver
    participant Th as theory_recfun / recfun::solver
    participant U as recfun::util
    
    Ctx->>Th: internalize_term(f(args))
    Th->>U: is_defined(f)?
    U-->>Th: true
    
    alt Has definitions
        Th->>Th: push_case_expand(f(args))
    end
    
    Note over Ctx,Th: Later during propagation...
    
    Th->>Th: propagate()
    Th->>Th: assert_case_axioms(case_expansion)
    
    Note over Ctx,Th: When case predicate assigned true...
    
    Ctx->>Th: assign_eh(case_pred, true)
    Th->>Th: push_body_expand(case_pred)
```

Internalization triggers:
- `internalize_term` [src/smt/theory_recfun.cpp:68-84](), [src/sat/smt/recfun_solver.cpp:273-281](): Queues case expansion if a defined function is found.
- `assign_eh` [src/smt/theory_recfun.cpp:212-219](): Queues body expansion when a case predicate is assigned true.
- `relevant_eh` [src/smt/theory_recfun.cpp:102-107](): Triggers expansion when a term becomes relevant in the SMT context.
- `asserted` [src/sat/smt/recfun_solver.cpp:186-190](): In the SAT solver, queues body expansion when a case predicate literal is asserted.

Sources: [src/smt/theory_recfun.cpp:50-107](), [src/smt/theory_recfun.cpp:212-219](), [src/sat/smt/recfun_solver.cpp:186-191](), [src/sat/smt/recfun_solver.cpp:273-281]()

---

# Page: Floating-Point, Arrays, and Other Theories

# Floating-Point, Arrays, and Other Theories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_fpa.cpp](src/api/api_fpa.cpp)
- [src/api/api_numeral.cpp](src/api/api_numeral.cpp)
- [src/api/api_opt.cpp](src/api/api_opt.cpp)
- [src/api/api_special_relations.cpp](src/api/api_special_relations.cpp)
- [src/api/dotnet/Optimize.cs](src/api/dotnet/Optimize.cs)
- [src/api/java/Optimize.java](src/api/java/Optimize.java)
- [src/api/z3_ast_containers.h](src/api/z3_ast_containers.h)
- [src/api/z3_fixedpoint.h](src/api/z3_fixedpoint.h)
- [src/api/z3_fpa.h](src/api/z3_fpa.h)
- [src/api/z3_optimization.h](src/api/z3_optimization.h)
- [src/api/z3_polynomial.h](src/api/z3_polynomial.h)
- [src/api/z3_spacer.h](src/api/z3_spacer.h)
- [src/ast/finite_set_decl_plugin.cpp](src/ast/finite_set_decl_plugin.cpp)
- [src/ast/finite_set_decl_plugin.h](src/ast/finite_set_decl_plugin.h)
- [src/ast/fpa/bv2fpa_converter.cpp](src/ast/fpa/bv2fpa_converter.cpp)
- [src/ast/fpa/bv2fpa_converter.h](src/ast/fpa/bv2fpa_converter.h)
- [src/ast/fpa/fpa2bv_converter.cpp](src/ast/fpa/fpa2bv_converter.cpp)
- [src/ast/fpa/fpa2bv_converter.h](src/ast/fpa/fpa2bv_converter.h)
- [src/ast/fpa/fpa2bv_rewriter.cpp](src/ast/fpa/fpa2bv_rewriter.cpp)
- [src/ast/fpa/fpa2bv_rewriter.h](src/ast/fpa/fpa2bv_rewriter.h)
- [src/ast/fpa_decl_plugin.cpp](src/ast/fpa_decl_plugin.cpp)
- [src/ast/fpa_decl_plugin.h](src/ast/fpa_decl_plugin.h)
- [src/ast/rewriter/finite_set_axioms.cpp](src/ast/rewriter/finite_set_axioms.cpp)
- [src/ast/rewriter/finite_set_axioms.h](src/ast/rewriter/finite_set_axioms.h)
- [src/ast/rewriter/finite_set_rewriter.cpp](src/ast/rewriter/finite_set_rewriter.cpp)
- [src/ast/rewriter/finite_set_rewriter.h](src/ast/rewriter/finite_set_rewriter.h)
- [src/ast/rewriter/fpa_rewriter.cpp](src/ast/rewriter/fpa_rewriter.cpp)
- [src/ast/rewriter/fpa_rewriter.h](src/ast/rewriter/fpa_rewriter.h)
- [src/ast/rewriter/pb2bv_rewriter.cpp](src/ast/rewriter/pb2bv_rewriter.cpp)
- [src/ast/special_relations_decl_plugin.cpp](src/ast/special_relations_decl_plugin.cpp)
- [src/ast/special_relations_decl_plugin.h](src/ast/special_relations_decl_plugin.h)
- [src/opt/maxlex.cpp](src/opt/maxlex.cpp)
- [src/opt/sortmax.cpp](src/opt/sortmax.cpp)
- [src/opt/wmax.cpp](src/opt/wmax.cpp)
- [src/opt/wmax.h](src/opt/wmax.h)
- [src/smt/CMakeLists.txt](src/smt/CMakeLists.txt)
- [src/smt/diff_logic.h](src/smt/diff_logic.h)
- [src/smt/theory_array.cpp](src/smt/theory_array.cpp)
- [src/smt/theory_array.h](src/smt/theory_array.h)
- [src/smt/theory_array_base.cpp](src/smt/theory_array_base.cpp)
- [src/smt/theory_array_base.h](src/smt/theory_array_base.h)
- [src/smt/theory_array_full.cpp](src/smt/theory_array_full.cpp)
- [src/smt/theory_array_full.h](src/smt/theory_array_full.h)
- [src/smt/theory_dense_diff_logic.h](src/smt/theory_dense_diff_logic.h)
- [src/smt/theory_dense_diff_logic_def.h](src/smt/theory_dense_diff_logic_def.h)
- [src/smt/theory_diff_logic.h](src/smt/theory_diff_logic.h)
- [src/smt/theory_diff_logic_def.h](src/smt/theory_diff_logic_def.h)
- [src/smt/theory_finite_set.cpp](src/smt/theory_finite_set.cpp)
- [src/smt/theory_finite_set.h](src/smt/theory_finite_set.h)
- [src/smt/theory_finite_set_size.cpp](src/smt/theory_finite_set_size.cpp)
- [src/smt/theory_finite_set_size.h](src/smt/theory_finite_set_size.h)
- [src/smt/theory_fpa.cpp](src/smt/theory_fpa.cpp)
- [src/smt/theory_fpa.h](src/smt/theory_fpa.h)
- [src/smt/theory_opt.h](src/smt/theory_opt.h)
- [src/smt/theory_pb.cpp](src/smt/theory_pb.cpp)
- [src/smt/theory_pb.h](src/smt/theory_pb.h)
- [src/smt/theory_special_relations.cpp](src/smt/theory_special_relations.cpp)
- [src/smt/theory_special_relations.h](src/smt/theory_special_relations.h)
- [src/smt/theory_utvpi.cpp](src/smt/theory_utvpi.cpp)
- [src/smt/theory_utvpi.h](src/smt/theory_utvpi.h)
- [src/smt/theory_utvpi_def.h](src/smt/theory_utvpi_def.h)
- [src/smt/theory_wmaxsat.cpp](src/smt/theory_wmaxsat.cpp)
- [src/smt/theory_wmaxsat.h](src/smt/theory_wmaxsat.h)
- [src/tactic/fpa/fpa2bv_model_converter.cpp](src/tactic/fpa/fpa2bv_model_converter.cpp)
- [src/tactic/fpa/fpa2bv_model_converter.h](src/tactic/fpa/fpa2bv_model_converter.h)
- [src/tactic/fpa/fpa2bv_tactic.cpp](src/tactic/fpa/fpa2bv_tactic.cpp)
- [src/test/finite_set.cpp](src/test/finite_set.cpp)
- [src/test/finite_set_rewriter.cpp](src/test/finite_set_rewriter.cpp)
- [src/test/sorting_network.cpp](src/test/sorting_network.cpp)
- [src/util/mpf.cpp](src/util/mpf.cpp)
- [src/util/mpf.h](src/util/mpf.h)
- [src/util/sorting_network.h](src/util/sorting_network.h)
- [src/util/trail.h](src/util/trail.h)

</details>



This section documents Z3's implementation of specialized theory solvers, including Floating-Point arithmetic, Array theory, Pseudo-Boolean constraints, and Special Relations. These theories are integrated into the SMT core through the theory plugin architecture.

## Floating-Point Theory (FPA)

Z3 implements the SMT-LIB Floating-Point theory by converting floating-point operations into bit-vector (BV) operations, a process known as bit-blasting.

### FPA to BV Conversion
The core of the floating-point solver is the `fpa2bv_converter` class [src/ast/fpa/fpa2bv_converter.cpp:34-46](). It translates floating-point sorts (composed of exponent and significand bits) into triple-bit-vector representations: sign, biased exponent, and significand [src/ast/fpa/fpa2bv_converter.cpp:158-185]().

Key conversion routines include:
*   **Equality (`mk_eq`)**: Handles the distinction between IEEE 754 bitwise equality and SMT-LIB FPA equality. It ensures that all NaN representations are treated as equal in the SMT theory, even if their bit-vector representations differ [src/ast/fpa/fpa2bv_converter.cpp:53-84]().
*   **Numerals**: Converts `mpf` (multi-precision floats) into bit-vector numerals. The exponent is biased according to IEEE 754 standards [src/ast/fpa/fpa2bv_converter.cpp:158-186]().
*   **Rounding Modes**: Maps rounding mode constants (RNE, RNA, RTP, RTN, RTZ) to 3-bit bit-vector constants [src/smt/theory_fpa.cpp:153-161]().

### Theory FPA Plugin
The `theory_fpa` class manages the interaction between the SMT context and the FPA rewriter [src/smt/theory_fpa.cpp:28-38](). It lazily converts FPA expressions to BV expressions as they are internalized by the solver via `theory_fpa::convert` [src/smt/theory_fpa.cpp:169-195]().

### Multi-Precision Floating Point (`mpf`)
The `mpf_manager` handles the underlying mathematical operations on floating-point numbers, including support for specialized rounding modes and handling subnormal numbers, infinities, and NaNs [src/util/mpf.cpp:59-62](). It supports conversion from `double`, `float`, and `mpq` (multi-precision rationals) [src/util/mpf.cpp:109-181]().

**Diagram: FPA to BV Conversion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Floating Point Addition"]
        B["Rounding Mode"]
    end

    subgraph "Code Entity Space"
        C["theory_fpa"]
        D["fpa2bv_converter"]
        E["fpa_rewriter"]
        F["theory_bv"]
    end

    A --> C
    B --> C
    C -- "convert()" --> D
    D -- "mk_add()" --> E
    E -- "mk_app_core()" --> F
```
Sources: [src/smt/theory_fpa.cpp:28-38](), [src/ast/fpa/fpa2bv_converter.cpp:34-46](), [src/smt/theory_fpa.cpp:169-195](), [src/ast/rewriter/fpa_rewriter.cpp:39-61]()

## Array Theory

The array theory in Z3 implements the theory of functional arrays with extensionality, primarily through `theory_array_base` and its specialized descendants like `theory_array_full`.

### Core Axiomatization
The solver generates "Array Axioms" on demand to maintain the semantics of `select` and `store` [src/smt/theory_array_base.cpp:50-73]():
*   **Axiom 1 (Store-Select Hit)**: `select(store(a, i, v), i) = v` [src/smt/theory_array_base.cpp:110-137]().
*   **Axiom 2 (Store-Select Miss)**: `i != j => select(store(a, i, v), j) = select(a, j)` [src/smt/theory_array_base.cpp:149-190]().
*   **Extensionality**: For two arrays $a$ and $b$, if the solver cannot prove $a = b$, it introduces a "witness" index $k$ such that $select(a, k) \neq select(b, k)$.

### Upward Propagation
The `theory_array` uses an upward propagation mechanism (`set_prop_upward`) to ensure that relevant `select` operations are instantiated for new `store` terms in the same equivalence class [src/smt/theory_array.cpp:136-152]().

### Full Array Theory
`theory_array_full` extends the base theory to handle `map`, `const`, and `default` array operations [src/smt/theory_array_full.cpp:30-33](). It manages `instantiate_select_map_axiom` to handle the interaction between array maps and selections [src/smt/theory_array_full.cpp:65-78]().

Sources: [src/smt/theory_array_base.cpp:110-190](), [src/smt/theory_array.cpp:136-152](), [src/smt/theory_array_full.cpp:43-63]()

## Pseudo-Boolean Constraints

The `theory_pb` solver handles constraints of the form $\sum c_i \cdot l_i \sim k$, where $l_i$ are literals and $c_i, k$ are integer constants [src/smt/theory_pb.cpp:136-154]().

### Normalization and Propagation
*   **Normalization**: The `arg_t::normalize` function simplifies PB constraints by merging duplicate literals and handling negations [src/smt/theory_pb.cpp:102-106]().
*   **Rewriting to BV**: Z3 can rewrite PB constraints into bit-vector circuits using the `pb2bv_rewriter`. This supports different encodings like `totalizer` or `sorting networks` [src/ast/rewriter/pb2bv_rewriter.cpp:184-200]().
*   **Watch Literals**: The solver uses a watch literal scheme to detect when a constraint becomes unit or is violated [src/smt/theory_pb.cpp:156-168]().

Sources: [src/smt/theory_pb.cpp:82-112](), [src/ast/rewriter/pb2bv_rewriter.cpp:153-209]()

## Special Relations Theory

The `theory_special_relations` plugin implements support for properties like partial orders, linear orders, and tree orders [src/smt/theory_special_relations.cpp:93-97]().

### Graph-Based Reasoning
*   **Relation Management**: Each special relation is managed as a `relation` object containing a graph of nodes representing variables [src/smt/theory_special_relations.cpp:35-43]().
*   **Edge Propagation**: When equalities or relation atoms are asserted, the solver adds edges to the graph and checks for cycles that violate the relation's properties (e.g., antisymmetry) [src/smt/theory_special_relations.cpp:70-76]().
*   **Internalization**: The solver internalizes `next` operations for relations that support successor semantics [src/smt/theory_special_relations.cpp:114-130]().

**Diagram: Special Relations Solver Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Partial Order (<=)"]
        B["Transitivity"]
    end

    subgraph "Code Entity Space"
        C["theory_special_relations"]
        D["theory_special_relations::relation"]
        E["theory_special_relations::relation::m_graph"]
        F["ctx.mk_th_axiom"]
    end

    A --> C
    C --> D
    B -- "Enforced by" --> E
    E -- "Cycle detected" --> F
```
Sources: [src/smt/theory_special_relations.cpp:35-76](), [src/smt/theory_special_relations.cpp:114-130]()

## Difference Logic (DL)

Z3 provides highly optimized solvers for Difference Logic (e.g., $x - y \leq k$), which is a subset of linear arithmetic.

*   **Implementation**: Implemented in `theory_diff_logic` using a graph-based Bellman-Ford or similar algorithm to detect negative cycles [src/smt/theory_diff_logic_def.h:37-56]().
*   **Internalization**: It decomposes linear expressions to identify source and target variables for the difference constraints [src/smt/theory_diff_logic_def.h:180-233]().
*   **Binary Bounds**: Optionally adds binary bounds axioms to speed up reasoning about inequalities [src/smt/theory_diff_logic_def.h:244-259]().

Sources: [src/smt/theory_diff_logic_def.h:37-56](), [src/smt/theory_diff_logic_def.h:180-233]()

---

# Page: Optimization Framework

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [README-CMake.md](README-CMake.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [cmake/target_arch_detect.cmake](cmake/target_arch_detect.cmake)
- [cmake/z3_add_component.cmake](cmake/z3_add_component.cmake)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [examples/python/CMakeLists.txt](examples/python/CMakeLists.txt)
- [scripts/mk_project.py](scripts/mk_project.py)
- [scripts/tests/test_update_api.py](scripts/tests/test_update_api.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/api/CMakeLists.txt](src/api/CMakeLists.txt)
- [src/api/java/CMakeLists.txt](src/api/java/CMakeLists.txt)
- [src/api/julia/CMakeLists.txt](src/api/julia/CMakeLists.txt)
- [src/api/ml/CMakeLists.txt](src/api/ml/CMakeLists.txt)
- [src/api/python/CMakeLists.txt](src/api/python/CMakeLists.txt)
- [src/ast/pattern/CMakeLists.txt](src/ast/pattern/CMakeLists.txt)
- [src/opt/CMakeLists.txt](src/opt/CMakeLists.txt)
- [src/opt/maxcore.cpp](src/opt/maxcore.cpp)
- [src/opt/maxcore.h](src/opt/maxcore.h)
- [src/opt/maxsmt.cpp](src/opt/maxsmt.cpp)
- [src/opt/maxsmt.h](src/opt/maxsmt.h)
- [src/opt/opt_context.cpp](src/opt/opt_context.cpp)
- [src/opt/opt_context.h](src/opt/opt_context.h)
- [src/opt/opt_lns.cpp](src/opt/opt_lns.cpp)
- [src/opt/opt_lns.h](src/opt/opt_lns.h)
- [src/opt/opt_params.pyg](src/opt/opt_params.pyg)
- [src/opt/opt_pareto.cpp](src/opt/opt_pareto.cpp)
- [src/opt/opt_pareto.h](src/opt/opt_pareto.h)
- [src/opt/opt_solver.cpp](src/opt/opt_solver.cpp)
- [src/opt/opt_solver.h](src/opt/opt_solver.h)
- [src/opt/optsmt.cpp](src/opt/optsmt.cpp)
- [src/opt/optsmt.h](src/opt/optsmt.h)
- [src/opt/totalizer.cpp](src/opt/totalizer.cpp)
- [src/opt/totalizer.h](src/opt/totalizer.h)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)
- [src/test/totalizer.cpp](src/test/totalizer.cpp)

</details>



The Z3 Optimization Framework provides capabilities for finding optimal solutions to logical constraints. Unlike standard SMT solving, which only determines satisfiability, optimization finds the best solution according to one or more objective functions. This page describes the architecture and operation of Z3's optimization components.

## Overview

The optimization framework extends Z3's core SMT solving capabilities by adding support for:

1.  **Objective functions** - Expressions to minimize or maximize [src/opt/opt_context.h:89-91]().
2.  **Soft constraints** - Assertions that can be violated with a penalty weight [src/opt/opt_context.h:165-165]().
3.  **Multi-objective optimization** - Handling multiple objectives with strategies like lexicographic, Pareto, or box [src/opt/opt_params.pyg:4-6]().
4.  **MaxSMT solving** - Finding assignments that satisfy the maximum weight of constraints [src/opt/maxsmt.h:134-170]().

### Architecture Bridge: From API to Solver Core

The following diagram illustrates how high-level optimization concepts map to specific classes and interfaces in the Z3 codebase.

**Diagram: Optimization System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserObj["Objective Function"]
        SoftConstr["Soft Constraint"]
        OptStrategy["Optimization Strategy"]
    end

    subgraph "Code Entity Space (opt/)"
        Context["opt::context"]
        OptSolver["opt::opt_solver"]
        MaxSMT["opt::maxsmt"]
        OptSMT["opt::optsmt"]
        
        Context -- "manages" --> OptSolver
        Context -- "delegates MaxSAT" --> MaxSMT
        Context -- "delegates Arithmetic" --> OptSMT
    end
    
    subgraph "Solver Core (smt/)"
        SMTKernel["smt::kernel"]
        TheoryArith["smt::theory_arith"]
        TheoryWMax["smt::theory_wmaxsat"]
        
        OptSolver -- "wraps" --> SMTKernel
        SMTKernel -- "contains" --> TheoryArith
        SMTKernel -- "contains" --> TheoryWMax
    end
    
    UserObj --> Context
    SoftConstr --> Context
    OptStrategy --> Context
```
Sources:
- [src/opt/opt_context.h:81-122]()
- [src/opt/opt_solver.h:23-49]()
- [src/opt/maxsmt.h:134-146]()
- [src/opt/optsmt.h:29-35]()

## Core Components

### Optimization Context (`opt::context`)
The `opt::context` is the primary entry point. It inherits from `maxsat_context` and `opt_wrapper` [src/opt/opt_context.h:81-84](). It maintains a `scoped_state` to handle `push` and `pop` operations for hard constraints, soft constraints, and objectives [src/opt/opt_context.cpp:55-87](). It also manages the translation of optimization problems between different AST managers [src/opt/opt_context.cpp:159-208]().

For details, see [Optimization Context and Architecture](#4.1).

### Optimization Solver (`opt::opt_solver`)
The `opt_solver` class wraps an `smt::kernel` (referred to as `m_context` in the implementation) [src/opt/opt_solver.h:43](). It acts as a bridge between the optimization logic and the underlying SMT solver, providing access to theory-specific optimizers via the `get_optimizer()` method which identifies the appropriate arithmetic theory plugin (e.g., `theory_lra`, `theory_mi_arith`) [src/opt/opt_solver.cpp:112-156]().

### Objective Optimization (`opt::optsmt`)
`opt::optsmt` handles the optimization of arithmetic (Real/Int) and Bit-Vector objectives [src/opt/optsmt.h:29-35](). It implements several search strategies:
- **Basic**: Iterative improvement using a fresh boolean constant as a blocker to find better solutions until fixedpoint [src/opt/optsmt.cpp:67-96]().
- **Geometric**: Increases step sizes exponentially to find bounds faster, particularly useful for large ranges [src/opt/optsmt.cpp:101-193]().

For details, see [Objective Optimization](#4.3).

### MaxSMT Solver (`opt::maxsmt`)
The `maxsmt` class manages collections of soft constraints [src/opt/maxsmt.h:134-146](). It dispatches the problem to various engines based on the `maxsat_engine` parameter, including `maxres`, `maxresw`, `rc2`, and `wmax` [src/opt/maxsmt.cpp:181-210](). It also supports stochastic local search (SLS) tuning [src/opt/maxsmt.cpp:117-119]().

For details, see [MaxSMT Solvers](#4.2).

## Optimization Strategies

Z3 supports different ways to prioritize and combine multiple objectives, controlled by the `priority` parameter [src/opt/opt_params.pyg:6-6]().

| Strategy | Implementation Logic | Description |
| :--- | :--- | :--- |
| **Lexicographic** | `priority: 'lex'` | Optimizes objectives one-by-one in the order they were added [src/opt/opt_params.pyg:6-6](). |
| **Pareto** | `priority: 'pareto'` | Finds the Pareto front using `opt::pareto_base` [src/opt/opt_context.h:179-180](). |
| **Box** | `priority: 'box'` | Independently finds the optimal value for each objective [src/opt/opt_params.pyg:6-6](). |

## Theory Integration

Optimization is offloaded to theory solvers that implement the `theory_opt` interface. The `opt_solver` identifies the active arithmetic plugin in the SMT context and casts it to a `theory_opt` reference to register objectives [src/opt/opt_solver.cpp:112-156]().

**Diagram: Objective Internalization**
```mermaid
graph LR
    subgraph "Objective Flow"
        AddObj["opt_solver::assert_expr_core"]
        Internalize["opt_context::assert_expr"]
        GetOpt["opt_solver::get_optimizer"]
        TheoryOpt["smt::theory_opt implementation"]
    end

    subgraph "Theory Entities"
        TA["smt::theory_mi_arith"]
        TLRA["smt::theory_lra"]
        TW["smt::theory_wmaxsat"]
    end

    AddObj --> Internalize
    Internalize --> GetOpt
    GetOpt --> TA
    GetOpt --> TLRA
    Internalize -- "MaxSAT Path" --> TW
```
Sources:
- [src/opt/opt_solver.cpp:83-89]()
- [src/opt/opt_solver.cpp:112-156]()
- [src/opt/maxsmt.cpp:127-155]()

## Child Pages
- [Optimization Context and Architecture](#4.1) — Detailed view of `opt::context`, constraint management, and preprocessing.
- [MaxSMT Solvers](#4.2) — Deep dive into MaxSAT engines like `maxres`, `rc2`, and `wmax`.
- [Objective Optimization](#4.3) — Technical details of arithmetic optimization and multi-objective strategies.

Sources:
- [src/opt/opt_context.cpp:1-210]()
- [src/opt/opt_solver.cpp:39-201]()
- [src/opt/optsmt.cpp:1-210]()
- [src/opt/maxsmt.cpp:1-210]()
- [src/opt/opt_params.pyg:1-33]()

---

# Page: Optimization Context and Architecture

# Optimization Context and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd_context/extra_cmds/dbg_cmds.cpp](src/cmd_context/extra_cmds/dbg_cmds.cpp)
- [src/math/simplex/model_based_opt.cpp](src/math/simplex/model_based_opt.cpp)
- [src/math/simplex/model_based_opt.h](src/math/simplex/model_based_opt.h)
- [src/opt/maxcore.cpp](src/opt/maxcore.cpp)
- [src/opt/maxcore.h](src/opt/maxcore.h)
- [src/opt/maxsmt.cpp](src/opt/maxsmt.cpp)
- [src/opt/maxsmt.h](src/opt/maxsmt.h)
- [src/opt/opt_cmds.cpp](src/opt/opt_cmds.cpp)
- [src/opt/opt_context.cpp](src/opt/opt_context.cpp)
- [src/opt/opt_context.h](src/opt/opt_context.h)
- [src/opt/opt_params.pyg](src/opt/opt_params.pyg)
- [src/opt/opt_pareto.cpp](src/opt/opt_pareto.cpp)
- [src/opt/opt_pareto.h](src/opt/opt_pareto.h)
- [src/opt/opt_solver.cpp](src/opt/opt_solver.cpp)
- [src/opt/opt_solver.h](src/opt/opt_solver.h)
- [src/opt/optsmt.cpp](src/opt/optsmt.cpp)
- [src/opt/optsmt.h](src/opt/optsmt.h)
- [src/opt/totalizer.cpp](src/opt/totalizer.cpp)
- [src/opt/totalizer.h](src/opt/totalizer.h)
- [src/qe/qe_mbi.cpp](src/qe/qe_mbi.cpp)
- [src/qe/qe_mbi.h](src/qe/qe_mbi.h)
- [src/qe/qe_mbp.cpp](src/qe/qe_mbp.cpp)
- [src/qe/qe_mbp.h](src/qe/qe_mbp.h)
- [src/qe/qsat.cpp](src/qe/qsat.cpp)
- [src/qe/qsat.h](src/qe/qsat.h)
- [src/test/model_based_opt.cpp](src/test/model_based_opt.cpp)
- [src/test/totalizer.cpp](src/test/totalizer.cpp)

</details>



## Purpose and Scope

This document describes the architecture of Z3's optimization framework, centered around the `opt::context` class. This includes how hard and soft constraints are managed, how different objective types are represented, and how the optimization context coordinates multiple solving strategies including MaxSMT and arithmetic optimization.

## Architecture Overview

The optimization framework is organized around `opt::context`, which serves as the main orchestrator. It manages constraints and objectives, dispatches to specialized solvers, and coordinates different optimization strategies.

Title: Optimization System Components
```mermaid
graph TB
    subgraph "User Interface Layer"
        API["C API Functions<br/>Z3_optimize_*"]
        OptWrapper["opt_wrapper<br/>abstract base"]
    end
    
    subgraph "Context Management"
        OptContext["opt::context<br/>Main Orchestrator"]
        ScopedState["context::scoped_state<br/>Push/Pop State"]
        Objectives["vector&lt;objective&gt;<br/>O_MAXIMIZE<br/>O_MINIMIZE<br/>O_MAXSMT"]
    end
    
    subgraph "Solver Layer"
        OptSolver["opt_solver<br/>SMT kernel wrapper"]
        SatSolver["inc_sat_solver<br/>SAT core"]
        ModelConverter["generic_model_converter<br/>m_fm"]
    end
    
    subgraph "Optimization Engines"
        OptSMT["optsmt<br/>Arithmetic Objectives"]
        MaxSMT["maxsmt<br/>Soft Constraints"]
        Pareto["pareto_base<br/>Multi-objective"]
    end
    
    subgraph "MaxSMT Solvers"
        MaxRes["maxres"]
        WMax["wmax"]
        RC2["rc2"]
    end
    
    subgraph "Theory Integration"
        TheoryOpt["theory_opt interface"]
        TheoryWMaxSAT["theory_wmaxsat"]
        SMTContext["smt::context"]
    end
    
    API --> OptWrapper
    OptWrapper --> OptContext
    OptContext --> ScopedState
    OptContext --> Objectives
    OptContext --> OptSolver
    OptContext --> SatSolver
    OptContext --> ModelConverter
    
    OptContext --> OptSMT
    OptContext --> MaxSMT
    OptContext --> Pareto
    
    MaxSMT --> MaxRes
    MaxSMT --> WMax
    MaxSMT --> RC2
    
    OptSolver --> SMTContext
    OptSolver --> TheoryOpt
    WMax --> TheoryWMaxSAT
    TheoryWMaxSAT --> SMTContext
    OptSMT --> OptSolver
    
    ScopedState -.stores.-> Objectives
```
**Sources:** [src/opt/opt_context.h:81-209](), [src/opt/opt_context.cpp:131-154](), [src/opt/opt_solver.h:68-196](), [src/opt/maxsmt.h:134-170](), [src/opt/optsmt.h:31-94]()

## The opt::context Class

The `opt::context` class is the central component of the optimization framework. It inherits from `opt_wrapper` (providing the abstract interface) and `maxsat_context` (required by MaxSMT solvers), and implements `pareto_callback` for multi-objective optimization [src/opt/opt_context.h:81-84]().

### Core Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `m_scoped_state` | `scoped_state` | Manages objectives and constraints with push/pop [src/opt/opt_context.h:187]() |
| `m_objectives` | `vector<objective>` | Working copy of objectives for current solve [src/opt/opt_context.h:188]() |
| `m_opt_solver` | `ref<opt_solver>` | Wraps SMT kernel for optimization [src/opt/opt_context.h:176]() |
| `m_sat_solver` | `ref<solver>` | Alternative SAT core for finite domain MaxSAT [src/opt/opt_context.h:178]() |
| `m_optsmt` | `optsmt` | Handler for arithmetic objective optimization [src/opt/opt_context.h:185]() |
| `m_maxsmts` | `map_t` | MaxSMT solver instances indexed by objective ID [src/opt/opt_context.h:186]() |
| `m_fm` | `generic_model_converter_ref` | Eliminates auxiliary variables [src/opt/opt_context.h:192]() |
| `m_model` | `model_ref` | Current best model [src/opt/opt_context.h:189]() |

**Sources:** [src/opt/opt_context.h:170-209](), [src/opt/opt_context.cpp:131-154]()

### Objective Types

Z3 supports three types of objectives, represented by the `objective_t` enumeration [src/opt/opt_context.h:88-92]():

Title: Objective Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        OMAX["Maximize term"]
        OMIN["Minimize term"]
        OMAXSMT["MaxSMT / Soft Constraints"]
    end
    
    subgraph "Code Entity Space (opt_context.h)"
        MaxObj["objective struct<br/>m_type=O_MAXIMIZE<br/>m_term: app_ref"]
        MinObj["objective struct<br/>m_type=O_MINIMIZE<br/>m_term: app_ref"]
        MaxSMTObj["objective struct<br/>m_type=O_MAXSMT<br/>m_terms: expr_ref_vector<br/>m_weights: vector&lt;rational&gt;"]
    end
    
    OMAX -.-> MaxObj
    OMIN -.-> MinObj
    OMAXSMT -.-> MaxSMTObj
```
**Sources:** [src/opt/opt_context.h:88-122](), [src/opt/opt_context.cpp:103-129]()

The `objective` struct stores the objective specification, including an `adjust_value` member used to transform internal solver values back to user-space values (e.g., negating for maximization) [src/opt/opt_context.h:99]().

## Scoped State and Incremental Solving

The `context::scoped_state` inner class manages objectives and constraints in a backtrackable manner, supporting push/pop operations [src/opt/opt_context.h:135-168]().

Title: Scoped State and Trail Management
```mermaid
graph TB
    subgraph "scoped_state (opt_context.h)"
        SS["scoped_state"]
        Hard["m_hard: expr_ref_vector<br/>Hard constraints"]
        Asms["m_asms: expr_ref_vector<br/>Assumption tracking"]
        Objs["m_objectives: vector&lt;objective&gt;<br/>All objectives"]
    end
    
    subgraph "Trail Management (Trail Limits)"
        HardLim["m_hard_lim: unsigned_vector"]
        AsmsLim["m_asms_lim: unsigned_vector"]
        ObjsLim["m_objectives_lim: unsigned_vector"]
        ObjTermTrail["m_objectives_term_trail<br/>Track soft constraint additions"]
    end
    
    SS --> Hard
    SS --> Asms
    SS --> Objs
    SS --> HardLim
    SS --> AsmsLim
    SS --> ObjsLim
    SS --> ObjTermTrail
```
**Sources:** [src/opt/opt_context.h:135-168](), [src/opt/opt_context.cpp:55-129]()

Push/pop operations maintain trail limits:
- **Push** ([src/opt/opt_context.cpp:55-61]()): Records current sizes of all constraint and objective vectors.
- **Pop** ([src/opt/opt_context.cpp:63-87]()): Restores vectors to sizes recorded at trail limits. It specifically handles the `m_objectives_term_trail` to unwind soft constraints added to existing MaxSMT objectives [src/opt/opt_context.cpp:68-73]().

## Solver Integration and opt_solver

The `opt_solver` class wraps `smt::kernel` to provide optimization-specific functionality [src/opt/opt_solver.cpp:10-15](). It acts as a bridge between the optimization context and the SMT solver core.

### Theory Integration

The `opt_solver` interacts with arithmetic theory solvers through the `smt::theory_opt` interface [src/opt/opt_solver.cpp:112](). It dynamically casts arithmetic theories to the optimization interface to perform objective-specific tasks [src/opt/opt_solver.cpp:112-156]().

Supported theory optimizers include:
- `theory_mi_arith` (Mixed Integer Arithmetic) [src/opt/opt_solver.cpp:123]()
- `theory_inf_arith` (Infinite Precision Arithmetic) [src/opt/opt_solver.cpp:129]()
- `theory_lra` (Linear Real Arithmetic) [src/opt/opt_solver.cpp:149]()
- `theory_idl` / `theory_rdl` (Difference Logic) [src/opt/opt_solver.cpp:131-134]()

**Sources:** [src/opt/opt_solver.cpp:112-156](), [src/opt/opt_solver.h:68-196]()

### Objective Management in opt_solver

The `opt_solver` manages objectives through interaction with theory solvers:
1. **maximize_objectives1** ([src/opt/opt_solver.cpp:202-230]()): Optimizes objectives by calling the underlying theory's optimization methods.
2. **get_optimizer** ([src/opt/opt_solver.cpp:112-156]()): Retrieves the optimization interface from the registered arithmetic theory.

**Sources:** [src/opt/opt_solver.cpp:112-156](), [src/opt/opt_solver.cpp:202-230]()

## MaxSMT Architecture

MaxSMT solving is handled by the `maxsmt` class and specialized solver implementations derived from `maxsmt_solver_base` [src/opt/maxsmt.h:80-127]().

### MaxSMT Solver Strategies
Z3 supports multiple engines selected via `maxsat_engine` parameter [src/opt/opt_params.pyg:5]():
- **MaxRes**: Core-guided MaxSAT [src/opt/maxsmt.cpp:192-193]().
- **WMax**: Theory-based weighted MaxSAT using `theory_wmaxsat` [src/opt/maxsmt.cpp:202-203]().
- **RC2**: Implementation of the RC2 algorithm [src/opt/maxsmt.cpp:196-197]().

### Theory-Based MaxSAT (WMax)
The `wmax` solver uses a custom theory plugin, `smt::theory_wmaxsat`, to find optimal assignments within the SMT core. The `maxsmt_solver_base` class provides utilities to ensure this theory is registered in the SMT context [src/opt/maxsmt.cpp:138-155]().

**Sources:** [src/opt/maxsmt.cpp:181-210](), [src/opt/maxsmt.h:80-127](), [src/opt/opt_params.pyg:1-33]()

## Objective Optimization (OptSMT)

The `optsmt` class handles arithmetic optimization [src/opt/optsmt.h:31](). It implements several strategies:
- **Basic Optimization** ([src/opt/optsmt.cpp:67-96]()): Enumerates locally optimal assignments until a fixed point.
- **Geometric Optimization** ([src/opt/optsmt.cpp:101-194]()): Uses a geometric search (doubling steps) to find bounds faster.
- **Lexicographic Optimization** ([src/opt/optsmt.cpp:205-260]()): Optimizes objectives in sequence.

**Sources:** [src/opt/optsmt.cpp:67-260](), [src/opt/optsmt.h:31-94]()

## Preprocessing and Model-Based Optimization

The `model_based_opt` class provides specialized linear arithmetic optimization and projection [src/math/simplex/model_based_opt.h:42](). It works on a row-based representation of linear constraints and can compute definitions for variables to satisfy inequalities [src/math/simplex/model_based_opt.cpp:47-88]().

Title: Model Based Optimization Logic
```mermaid
graph LR
    subgraph "Linear System (model_based_opt.h)"
        Rows["vector&lt;row&gt;<br/>m_rows"]
        VarVal["vector&lt;rational&gt;<br/>m_var2value"]
    end
    
    subgraph "Operations (model_based_opt.cpp)"
        Elim["eliminate(v, def)"]
        Proj["project(vars)"]
        DefRow["def::from_row(row, x)"]
    end
    
    Rows --> DefRow
    DefRow --> Elim
    Elim --> Proj
```
**Sources:** [src/math/simplex/model_based_opt.h:42-205](), [src/math/simplex/model_based_opt.cpp:47-190]()

## Configuration Parameters

Optimization behavior is controlled by the `opt` parameter module [src/opt/opt_params.pyg:1]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `maxsat_engine` | SYMBOL | `maxres` | Select engine for MaxSAT (e.g., `rc2`, `wmax`, `maxres`) [src/opt/opt_params.pyg:5]() |
| `priority` | SYMBOL | `lex` | Objective prioritization: `lex`, `pareto`, `box` [src/opt/opt_params.pyg:6]() |
| `enable_sat` | BOOL | `true` | Enable the new SAT core for propositional constraints [src/opt/opt_params.pyg:16]() |
| `incremental` | BOOL | `false` | Disable preprocessing and enable incremental constraint adding [src/opt/opt_params.pyg:18]() |
| `enable_sls` | BOOL | `false` | Enable Stochastic Local Search during MaxSAT [src/opt/opt_params.pyg:12]() |

**Sources:** [src/opt/opt_params.pyg:1-33]()

---

# Page: MaxSMT Solvers

# MaxSMT Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/rewriter/pb2bv_rewriter.cpp](src/ast/rewriter/pb2bv_rewriter.cpp)
- [src/opt/maxcore.cpp](src/opt/maxcore.cpp)
- [src/opt/maxcore.h](src/opt/maxcore.h)
- [src/opt/maxlex.cpp](src/opt/maxlex.cpp)
- [src/opt/maxsmt.cpp](src/opt/maxsmt.cpp)
- [src/opt/maxsmt.h](src/opt/maxsmt.h)
- [src/opt/opt_context.cpp](src/opt/opt_context.cpp)
- [src/opt/opt_context.h](src/opt/opt_context.h)
- [src/opt/opt_params.pyg](src/opt/opt_params.pyg)
- [src/opt/opt_pareto.cpp](src/opt/opt_pareto.cpp)
- [src/opt/opt_pareto.h](src/opt/opt_pareto.h)
- [src/opt/opt_solver.cpp](src/opt/opt_solver.cpp)
- [src/opt/opt_solver.h](src/opt/opt_solver.h)
- [src/opt/optsmt.cpp](src/opt/optsmt.cpp)
- [src/opt/optsmt.h](src/opt/optsmt.h)
- [src/opt/sortmax.cpp](src/opt/sortmax.cpp)
- [src/opt/totalizer.cpp](src/opt/totalizer.cpp)
- [src/opt/totalizer.h](src/opt/totalizer.h)
- [src/opt/wmax.cpp](src/opt/wmax.cpp)
- [src/opt/wmax.h](src/opt/wmax.h)
- [src/smt/theory_pb.cpp](src/smt/theory_pb.cpp)
- [src/smt/theory_pb.h](src/smt/theory_pb.h)
- [src/smt/theory_wmaxsat.cpp](src/smt/theory_wmaxsat.cpp)
- [src/smt/theory_wmaxsat.h](src/smt/theory_wmaxsat.h)
- [src/test/sorting_network.cpp](src/test/sorting_network.cpp)
- [src/test/totalizer.cpp](src/test/totalizer.cpp)
- [src/util/sorting_network.h](src/util/sorting_network.h)
- [src/util/trail.h](src/util/trail.h)

</details>



## Purpose and Scope

MaxSMT solvers in Z3 handle optimization problems where the goal is to find assignments that satisfy all hard constraints while minimizing violations of weighted soft constraints. This page documents the MaxSMT solver architecture, the various solving engines available (including `maxres`, `wmax`, `rc2`, and `maxlex`), and their integration with Z3's optimization framework.

For information about arithmetic objective optimization (minimizing/maximizing arithmetic expressions), see [Objective Optimization](#4.3). For the overall optimization context that coordinates both MaxSMT and objective optimization, see [Optimization Context and Architecture](#4.1).

## MaxSMT Problem Formulation

A MaxSMT problem consists of:
- **Hard constraints**: Boolean formulas that must be satisfied.
- **Soft constraints**: Weighted Boolean formulas `(f_i, w_i)` where violations are penalized.
- **Objective**: Minimize `Σ w_i` for all falsified soft constraints `f_i`.

The `maxsmt` class represents this problem internally using the `soft` structure, which contains the formula, weight, and satisfaction status.

**Sources:** [src/opt/maxsmt.h:70-78](), [src/opt/maxsmt.cpp:297-310]()

## Architecture Overview

The MaxSMT system is organized as a hierarchy of solvers, where `maxsmt` acts as a coordinator for specialized engines inheriting from `maxsmt_solver_base`.

```mermaid
graph TB
    subgraph "Orchestration Layer"
        OptContext["opt::context<br/>(opt_context.h)"]
        MaxSMT["opt::maxsmt<br/>(maxsmt.h)"]
    end
    
    subgraph "Solver Engines (maxsmt_solver_base)"
        MaxRes["maxres/maxresw<br/>Core-guided MaxRes"]
        RC2["rc2/rc2bin<br/>Hitting set"]
        WMax["wmax<br/>Theory-based"]
        SortMax["sortmax<br/>Sorting networks"]
        MaxLex["maxlex<br/>Lexicographic"]
        PDSMT["pd-maxres<br/>Primal-dual"]
    end
    
    subgraph "Theory Integration"
        TheoryWMaxSAT["smt::theory_wmaxsat<br/>(theory_wmaxsat.h)"]
        SMTContext["smt::context<br/>(smt_context.h)"]
    end
    
    subgraph "Auxiliary Components"
        Preprocess["opt::preprocess<br/>(opt_preprocess.h)"]
        PB_SLS["pb_sls<br/>Stochastic local search"]
    end
    
    OptContext -->|"add_soft_constraint"| MaxSMT
    MaxSMT -->|"mk_maxres()"| MaxRes
    MaxSMT -->|"mk_rc2()"| RC2
    MaxSMT -->|"mk_wmax()"| WMax
    MaxSMT -->|"mk_sortmax()"| SortMax
    MaxSMT -->|"mk_maxlex()"| MaxLex
    MaxSMT -->|"mk_primal_dual_maxres()"| PDSMT
    
    WMax -->|"ensure_wmax_theory()"| TheoryWMaxSAT
    TheoryWMaxSAT -->|"register_plugin()"| SMTContext
    
    MaxRes -->|"init() calls"| Preprocess
    MaxSMT -->|"enable_sls"| PB_SLS
```

**Sources:** [src/opt/maxsmt.cpp:178-236](), [src/opt/opt_context.cpp:919-923](), [src/opt/maxsmt.h:50-63]()

## Core MaxSMT Classes

### maxsmt Class

The `maxsmt` class is the main interface for MaxSMT solving. It maintains the collection of soft constraints and manages the lifecycle of specific solver engines.

| Member | Type | Purpose |
|--------|------|---------|
| `m_soft` | `vector<soft>` | Collection of soft constraints with weights [src/opt/maxsmt.h:139]() |
| `m_msolver` | `scoped_ptr<maxsmt_solver_base>` | Active solver engine instance [src/opt/maxsmt.h:138]() |
| `m_lower`/`m_upper` | `rational` | Bounds on objective value [src/opt/maxsmt.h:142-143]() |
| `m_model` | `model_ref` | Current best model [src/opt/maxsmt.h:144]() |

Key methods:
- `add(expr* f, rational const& w)` [src/opt/maxsmt.cpp:297-310]() - Adds a weighted soft constraint.
- `operator()(bool committed)` [src/opt/maxsmt.cpp:181-236]() - Entry point that selects an engine based on `maxsat_engine` parameter.

### maxsmt_solver_base Class

The abstract base class `maxsmt_solver_base` [src/opt/maxsmt.h:80]() provides common functionality for all engines, including access to the SMT solver and theory management.

```mermaid
classDiagram
    class maxsmt_solver_base {
        #ast_manager& m
        #maxsat_context& m_c
        #vector~soft~& m_soft
        #rational m_lower
        #rational m_upper
        +init() bool
        +commit_assignment() void
        +ensure_wmax_theory() theory_wmaxsat*
        +trace_bounds(char* solver) void
    }
    class maxlex {
        +operator()() lbool
    }
    class wmax {
        +operator()() lbool
    }
    maxsmt_solver_base <|-- maxlex
    maxsmt_solver_base <|-- wmax
```

**Sources:** [src/opt/maxsmt.h:80-127](), [src/opt/maxsmt.cpp:38-167]()

## Solver Engine Selection

The `maxsmt::operator()` method selects a solver engine based on the `maxsat_engine` configuration parameter [src/opt/maxsmt.cpp:185]().

| Parameter Value | Function Call | Description |
|-----------------|---------------|-------------|
| `maxres` | `mk_maxres()` | Core-guided MaxRes (Default) [src/opt/maxsmt.cpp:193]() |
| `maxresw` | `mk_maxresw()` | Weighted MaxRes [src/opt/maxsmt.cpp:191]() |
| `rc2` | `mk_rc2()` | RC2 algorithm (Hitting Set) [src/opt/maxsmt.cpp:197]() |
| `wmax` | `mk_wmax()` | Theory-based weighted MaxSAT [src/opt/maxsmt.cpp:203]() |
| `maxlex` | `mk_maxlex()` | Lexicographic MaxSAT [src/opt/maxsmt.cpp:189]() |
| `sortmax` | `mk_sortmax()` | Sorting network based solver [src/opt/maxsmt.cpp:205]() |

**Sources:** [src/opt/maxsmt.cpp:181-236](), [src/opt/opt_params.pyg:5]()

## Lexicographic MaxSAT (MaxLex)

`maxlex` [src/opt/maxlex.cpp:43]() solves problems where weights impose a lexicographic order (i.e., satisfying the highest weight constraint is more important than satisfying all lower weight constraints combined).

- **Condition**: `is_maxlex()` [src/opt/maxlex.cpp:29]() checks if `weight[i] > Σ weight[j]` for all `j < i`.
- **Strategy**: It iteratively checks if the highest-weight remaining soft constraint can be satisfied. If so, it is asserted; otherwise, its negation is asserted [src/opt/maxlex.cpp:152-184]().

**Sources:** [src/opt/maxlex.cpp:10-211]()

## Theory-Based Solver (WMax)

The `wmax` solver uses Z3's SMT theory infrastructure via `theory_wmaxsat` to track costs and propagate bounds directly within the SMT kernel.

### WMax Algorithm Flow

1. **Initialization**: Calls `ensure_wmax_theory()` [src/opt/maxsmt.cpp:138]() to register the `theory_wmaxsat` plugin with the SMT context.
2. **Weight Assertion**: Soft constraints are asserted to the theory using `assert_weighted(expr* f, rational const& w)` [src/smt/theory_wmaxsat.h:81]().
3. **Propagation**: The theory plugin tracks the current cost of violated constraints. If the cost exceeds the current upper bound, a conflict is generated [src/smt/theory_wmaxsat.cpp:156-177]().

### theory_wmaxsat Implementation

The theory plugin [src/smt/theory_wmaxsat.h:27]() maintains:
- `m_zcost`: Normalized integer cost of current violations [src/smt/theory_wmaxsat.h:51]().
- `m_zmin_cost`: Current cost threshold (upper bound) [src/smt/theory_wmaxsat.h:52]().
- `m_zweights`: Normalized weights (rational weights converted to integers via LCM of denominators) [src/smt/theory_wmaxsat.h:50]().

**Sources:** [src/smt/theory_wmaxsat.cpp:337-364](), [src/smt/theory_wmaxsat.h:27-136]()

## Pseudo-Boolean and Sorting Networks

Some MaxSMT engines rely on converting soft constraints into pseudo-Boolean (PB) constraints or sorting networks.

- **PB2BV Rewriter**: `pb2bv_rewriter` [src/ast/rewriter/pb2bv_rewriter.cpp:37]() converts pseudo-Boolean constraints into bit-vector circuits. It supports different encodings via `m_pb_solver` parameter, including `totalizer`, `sorting`, and `segmented` [src/ast/rewriter/pb2bv_rewriter.cpp:184-209]().
- **Sorting Networks**: `sorting_network` [src/util/sorting_network.h:55]() and `psort_nw` [src/util/sorting_network.h:148]() are used to encode cardinality constraints (e.g., "at most K soft constraints are violated") into SAT.

**Sources:** [src/ast/rewriter/pb2bv_rewriter.cpp:154-210](), [src/util/sorting_network.h:55-143]()

## Integration with opt_context

`opt::context` [src/opt/opt_context.h:81]() is the primary container for optimization objectives. It manages hard constraints in `m_hard_constraints` and soft constraints within `objective` structures.

```mermaid
graph LR
    subgraph "opt::context (opt_context.h)"
        State["m_scoped_state"]
        Solver["m_solver (opt_solver)"]
        MaxSMTMap["m_maxsmts (map_t)"]
    end
    
    subgraph "opt::scoped_state"
        Hard["m_hard: expr_ref_vector"]
        Objs["m_objectives: vector~objective~"]
    end
    
    State --> Hard
    State --> Objs
    MaxSMTMap -->|"manages"| MS["opt::maxsmt"]
```

**Sources:** [src/opt/opt_context.h:135-188](), [src/opt/opt_context.cpp:103-130]()

## Summary of Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `opt.maxsat_engine` | `maxres` | Selects the MaxSAT algorithm [src/opt/opt_params.pyg:5](). |
| `opt.enable_sls` | `false` | Enables Stochastic Local Search for MaxSAT [src/opt/opt_params.pyg:12](). |
| `opt.maxres.hill_climb` | `true` | Prefer large weight cores in MaxRes [src/opt/opt_params.pyg:24](). |
| `opt.rc2.totalizer` | `true` | Use totalizer encoding for RC2 [src/opt/opt_params.pyg:23](). |

**Sources:** [src/opt/opt_params.pyg:1-33]()

---

# Page: Objective Optimization

# Objective Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd_context/extra_cmds/dbg_cmds.cpp](src/cmd_context/extra_cmds/dbg_cmds.cpp)
- [src/math/simplex/model_based_opt.cpp](src/math/simplex/model_based_opt.cpp)
- [src/math/simplex/model_based_opt.h](src/math/simplex/model_based_opt.h)
- [src/opt/maxcore.cpp](src/opt/maxcore.cpp)
- [src/opt/maxcore.h](src/opt/maxcore.h)
- [src/opt/maxsmt.cpp](src/opt/maxsmt.cpp)
- [src/opt/maxsmt.h](src/opt/maxsmt.h)
- [src/opt/opt_cmds.cpp](src/opt/opt_cmds.cpp)
- [src/opt/opt_context.cpp](src/opt/opt_context.cpp)
- [src/opt/opt_context.h](src/opt/opt_context.h)
- [src/opt/opt_params.pyg](src/opt/opt_params.pyg)
- [src/opt/opt_pareto.cpp](src/opt/opt_pareto.cpp)
- [src/opt/opt_pareto.h](src/opt/opt_pareto.h)
- [src/opt/opt_solver.cpp](src/opt/opt_solver.cpp)
- [src/opt/opt_solver.h](src/opt/opt_solver.h)
- [src/opt/optsmt.cpp](src/opt/optsmt.cpp)
- [src/opt/optsmt.h](src/opt/optsmt.h)
- [src/opt/totalizer.cpp](src/opt/totalizer.cpp)
- [src/opt/totalizer.h](src/opt/totalizer.h)
- [src/qe/qe_mbi.cpp](src/qe/qe_mbi.cpp)
- [src/qe/qe_mbi.h](src/qe/qe_mbi.h)
- [src/qe/qe_mbp.cpp](src/qe/qe_mbp.cpp)
- [src/qe/qe_mbp.h](src/qe/qe_mbp.h)
- [src/qe/qsat.cpp](src/qe/qsat.cpp)
- [src/qe/qsat.h](src/qe/qsat.h)
- [src/test/model_based_opt.cpp](src/test/model_based_opt.cpp)
- [src/test/totalizer.cpp](src/test/totalizer.cpp)

</details>



This document describes the implementation of arithmetic objective optimization in Z3, focusing on the `opt::optsmt` engine, the various multi-objective strategies (lexicographic, box, and Pareto), and the integration with the `theory_opt` interface.

## Overview of the Optimization Framework

The optimization framework in Z3 is centered around the `opt::context`. It manages hard constraints, soft constraints (MaxSMT), and arithmetic objectives (Maximize/Minimize). For arithmetic objectives, Z3 primarily uses the `optsmt` engine, which interacts with theory solvers that implement the `theory_opt` interface.

```mermaid
graph TD
    subgraph "opt Namespace"
        OC["opt::context"]
        OS["opt_solver"]
        OSMT["opt::optsmt"]
    end

    subgraph "smt Namespace"
        SK["smt::context"]
        TO["smt::theory_opt (Interface)"]
        TA["smt::theory_arith"]
    end

    OC -->|"owns"| OS
    OS -->|"contains"| SK
    OC -->|"uses"| OSMT
    OSMT -->|"calls"| OS
    OS -->|"queries"| TO
    TA --|> TO
```

Sources: [src/opt/opt_context.h:81-122](), [src/opt/opt_solver.h:39-58](), [src/opt/optsmt.h:32-45](), [src/opt/opt_solver.cpp:112-156]()

## The optsmt Engine

The `opt::optsmt` class implements the core logic for optimizing one or more arithmetic objectives. It supports different search strategies to find the optimal value for bit-vector, integer, and real expressions.

### Key Functions and Data Flow
- `basic_opt()`: A basic search that improves the lower bound by asserting `t > k` in a loop [src/opt/optsmt.cpp:67-96]().
- `geometric_opt()`: An accelerated search that uses a geometric progression to jump towards the optimum [src/opt/optsmt.cpp:101-194]().
- `geometric_lex()`: Specialized version for lexicographic optimization, committing previous objectives before moving to the next [src/opt/optsmt.cpp:204-250]().

### Integration with theory_opt
The `opt::opt_solver` acts as a bridge between the optimization context and the SMT core. It provides the `get_optimizer()` method, which retrieves the `theory_opt` interface from the internalized arithmetic theory. Z3 supports multiple arithmetic theories including `theory_mi_arith`, `theory_lra`, `theory_idl`, and `theory_rdl` [src/opt/opt_solver.cpp:112-156]().

```mermaid
sequenceDiagram
    participant OSMT as opt::optsmt
    participant OS as opt::opt_solver
    participant TO as smt::theory_opt
    
    OSMT->>OS: check_sat(assumptions)
    OS->>TO: maximize/minimize(var)
    Note over TO: Theory solver (Simplex/LP) <br/> updates internal bounds
    TO-->>OS: optimal value (inf_eps)
    OS-->>OSMT: l_true + model
```

Sources: [src/opt/opt_solver.cpp:112-156](), [src/opt/optsmt.cpp:32-42](), [src/opt/opt_context.h:185]()

## Multi-Objective Strategies

Z3 supports three primary strategies for handling multiple objectives, configured via the `opt.priority` parameter [src/opt/opt_params.pyg:6]().

### 1. Lexicographic Optimization (`lex`)
This is the default strategy. Objectives are optimized sequentially according to their declaration order. Once an objective $O_i$ is optimized to value $V_i$, a hard constraint $O_i \ge V_i$ (for maximization) is added before optimizing $O_{i+1}$.

- **Implementation**: Managed within `opt::context`.
- **Data Trail**: The `opt::context::scoped_state` tracks the limits of objectives and constraints to support `push` and `pop` operations [src/opt/opt_context.cpp:55-87]().

### 2. Box Optimization (`box`)
Box optimization finds the independent optimum for each objective. It produces a set of models, one for each objective's individual maximum/minimum.

- **Implementation**: Managed by the context, storing results in `m_box_models` [src/opt/opt_context.h:182]().

### 3. Pareto Optimization (`pareto`)
Pareto optimization finds solutions on the Pareto front, where no objective can be improved without degrading another.

- **Implementation**: Uses the `opt::pareto_base` and implementations like `opt::gia_pareto` [src/opt/opt_context.h:179]().
- **Callback**: `opt::context` implements `opt::pareto_callback` to receive non-dominated points found during search [src/opt/opt_context.h:81-84]().

Sources: [src/opt/opt_params.pyg:6](), [src/opt/opt_context.h:135-168](), [src/opt/opt_context.cpp:55-87]()

## Implementation of Arithmetic Objectives

Arithmetic objectives are represented as `app*` terms within the `opt::context::objective` structure [src/opt/opt_context.h:94-122]().

### Objective Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `m_type` | `objective_t` | `O_MAXIMIZE`, `O_MINIMIZE`, or `O_MAXSMT` [src/opt/opt_context.h:88-92]() |
| `m_term` | `app_ref` | The arithmetic expression to optimize [src/opt/opt_context.h:96]() |
| `m_adjust_value` | `adjust_value` | Handles negation for minimization and constant offsets [src/opt/opt_context.h:99]() |

### Theory-Level Optimization
The arithmetic solvers implement the `smt::theory_opt` interface. When optimization is triggered:
1. The solver uses its internal Simplex tableau or difference logic engine to find the optimal value.
2. It handles infinitesimals ($\epsilon$) for strict inequalities using the `inf_eps` type [src/math/simplex/model_based_opt.h:40]().
3. The `opt::opt_solver` queries the theory for the current optimal value during the SMT check [src/opt/opt_solver.cpp:182-200]().

Sources: [src/opt/opt_context.h:94-122](), [src/opt/opt_solver.cpp:112-156](), [src/math/simplex/model_based_opt.h:40]()

## Model-Based Optimization (MBO)
Z3 includes a standalone `opt::model_based_opt` utility for linear real and integer arithmetic. It performs projection and optimization directly on linear rows using a Simplex-like approach [src/math/simplex/model_based_opt.h:42]().

- **Rows**: Represented as `model_based_opt::row`, containing variables, coefficients, and inequality types [src/math/simplex/model_based_opt.h:64-77]().
- **Definitions**: The engine can eliminate variables by creating `model_based_opt::def` objects, which are linear terms [src/math/simplex/model_based_opt.h:86-116]().
- **Variable Elimination**: Used in quantifier elimination and interpolation via `model_based_opt::eliminate` [src/math/simplex/model_based_opt.cpp:200]().

Sources: [src/math/simplex/model_based_opt.h:42-116](), [src/math/simplex/model_based_opt.cpp:47-88]()

## Summary Diagram: From Objective to Theory

The following diagram illustrates how a user-defined objective travels through the system components.

```mermaid
graph LR
    User["User (SMT-LIB)"] -- "(maximize t)" --> OC["opt::context"]
    OC -- "add_objective(t)" --> SS["opt::context::scoped_state"]
    OC -- "execute_lex()" --> OSMT["opt::optsmt"]
    OSMT -- "check_sat()" --> OS["opt::opt_solver"]
    OS -- "get_optimizer()" --> TA["smt::theory_arith (theory_opt)"]
    TA -- "Simplex Tableau" --> Result["Optimal Value (inf_eps)"]
    Result -- "Model" --> User
```

Sources: [src/opt/opt_context.cpp:121-129](), [src/opt/opt_solver.cpp:112-156](), [src/opt/optsmt.cpp:67-96](), [src/opt/opt_context.h:185]()

---

# Page: API Architecture and Language Bindings

# API Architecture and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/example.cpp](examples/c++/example.cpp)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/update_api.py](scripts/update_api.py)
- [src/api/api_ast.cpp](src/api/api_ast.cpp)
- [src/api/api_context.cpp](src/api/api_context.cpp)
- [src/api/api_context.h](src/api/api_context.h)
- [src/api/api_seq.cpp](src/api/api_seq.cpp)
- [src/api/api_solver.cpp](src/api/api_solver.cpp)
- [src/api/api_util.h](src/api/api_util.h)
- [src/api/c++/z3++.h](src/api/c++/z3++.h)
- [src/api/dotnet/Context.cs](src/api/dotnet/Context.cs)
- [src/api/java/Context.java](src/api/java/Context.java)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/python/z3/z3.py](src/api/python/z3/z3.py)
- [src/api/z3_api.h](src/api/z3_api.h)

</details>



**Purpose**: This document describes Z3's multi-language API architecture, including the stable C API foundation, language-specific bindings (Python, C++, Java, .NET, OCaml, JavaScript/TypeScript), context management, memory models, and the automated API generation system.

## Overview of API Architecture

Z3 employs a layered API architecture with the C API (`z3_api.h`) serving as the stable, version-controlled foundation. All language bindings either wrap the C API directly or provide higher-level abstractions over it. This design ensures API stability while allowing each language binding to provide idiomatic interfaces.

### System Mapping: API to Code Entities

The following diagram bridges the high-level language bindings to the specific C++ implementation files that handle their logic.

```mermaid
graph TB
    subgraph "User Applications"
        UserPython["Python Application"]
        UserCPP["C++ Application"]
        UserJS["JS/TS Application"]
        UserJava["Java Application"]
    end
    
    subgraph "Language Bindings Layer"
        PyAPI["z3.py<br/>High-level wrapper"]
        CPPAPI["z3++.h<br/>RAII + Smart pointers"]
        JSAPI["high-level.ts<br/>TypeScript Wrapper"]
        JavaAPI["Context.java<br/>JNI wrapper"]
    end
    
    subgraph "Core C API Layer (src/api/)"
        CAPI["z3_api.h<br/>Opaque Handles"]
        
        subgraph "API Implementation"
            APIContext["api_context.cpp<br/>api::context"]
            APISolver["api_solver.cpp<br/>Z3_solver_ref"]
            APIAST["api_ast.cpp<br/>AST creation"]
            APIModel["api_model.cpp<br/>Z3_model_ref"]
        end
    end
    
    UserPython --> PyAPI
    UserCPP --> CPPAPI
    UserJS --> JSAPI
    UserJava --> JavaAPI
    
    PyAPI --> CAPI
    CPPAPI --> CAPI
    JSAPI --> CAPI
    JavaAPI --> CAPI
    
    CAPI --> APIContext
    CAPI --> APISolver
    CAPI --> APIAST
    CAPI --> APIModel
```

**Sources**: [src/api/z3_api.h:1-74](), [src/api/c++/z3++.h:1-30](), [src/api/python/z3/z3.py:46-50](), [src/api/api_solver.cpp:27-34]()

## The C API Layer

The C API defined in `z3_api.h` provides the stable foundation for all Z3 interactions. It uses opaque pointer types and a procedural interface to ensure ABI stability across versions.

### Core Opaque Types

The C API defines several opaque pointer types that represent Z3 objects via the `DEFINE_TYPE` macro [src/api/z3_api.h:7-35]().

| Type | Description | Internal Representation |
|------|-------------|------------------------|
| `Z3_context` | Global context managing all Z3 objects | `api::context*` |
| `Z3_solver` | Incremental solver instance | `Z3_solver_ref*` |
| `Z3_ast` | Abstract syntax tree node (term/formula/type) | `ast*` |
| `Z3_sort` | Type/sort | `sort*` |
| `Z3_func_decl` | Function declaration | `func_decl*` |
| `Z3_model` | Satisfying assignment | `Z3_model_ref*` |
| `Z3_params` | Parameter configuration | `Z3_params_ref*` |

**Sources**: [src/api/z3_api.h:7-36](), [src/api/api_solver.cpp:145-159](), [src/api/api_ast.cpp:113-126]()

### Context Management

The `api::context` class (implemented in `api_context.cpp`) manages the lifecycle of all Z3 objects. It provides an `ast_manager` for expression hash-consing, theory plugins (arithmetic, bit-vectors, etc.), and error handling [src/api/api_context.cpp:125-157](). For details on the C API design, see [API Design and C API](#5.1).

**Sources**: [src/api/api_context.h:62-100](), [src/api/api_ast.cpp:18-26](), [src/api/api_context.cpp:35-69]()

## Language Bindings

### Python API

The Python API (`z3.py`) provides a high-level interface using `ctypes` to call the C API. It offers operator overloading and automatic type coercion.

*   **Context**: Manages the underlying `Z3_context` [src/api/python/z3/z3.py:190-221]().
*   **Solver**: Wraps `Z3_solver` for assertion and checking [src/api/python/z3/z3.py:23-28]().
*   **Reference Counting**: Python objects like `Context` handle `Z3_del_context` in their `__del__` method [src/api/python/z3/z3.py:222-227]().

For details, see [Python API](#5.2).

### C++ and Other Language Bindings

Z3 supports a wide range of languages, each using different wrapping strategies:

*   **C++**: Header-only RAII wrapper in `z3++.h` providing smart pointers and operator overloading [src/api/c++/z3++.h:4-13]().
*   **Java**: JNI-based wrapper with classes like `Context` [src/api/java/Context.java:36-82]() and `Solver`.
*   ** .NET**: P/Invoke wrapper in `Microsoft.Z3` namespace [src/api/dotnet/Context.cs:33-83]().
*   **OCaml**: FFI-based interface in `z3.ml` with a high-level module structure [src/api/ml/z3.ml:1-13]().

For details, see [C++ and Other Language Bindings](#5.3).

## API Generation and Build System

Z3 uses an automated system to maintain consistency across its many APIs.

### Automated Binding Generation

The script `update_api.py` parses C API headers to auto-generate parts of the Python, Java, .NET, and OCaml bindings. It defines type mappings for primitive types like `INT`, `STRING`, and `BOOL` [scripts/update_api.py:46-64]().

```mermaid
graph LR
    subgraph "Build Process (scripts/)"
        MK["mk_util.py<br/>Build orchestration"]
        UA["update_api.py<br/>API Parser"]
    end
    
    subgraph "Input"
        H["z3_api.h<br/>Source of Truth"]
    end
    
    subgraph "Generated Outputs"
        PY["z3core.py"]
        JV["Native.java"]
        CS["Native.cs"]
        ML["z3native.ml"]
    end
    
    H --> UA
    UA --> PY
    UA --> JV
    UA --> CS
    UA --> ML
    MK --> UA
```

**Sources**: [scripts/update_api.py:10-17](), [scripts/update_api.py:75-95](), [scripts/mk_util.py:57-66]()

### Build System Components

The build system (driven by `mk_util.py`) organizes the API into specific components:
*   `api`: The core C API implementation [scripts/mk_util.py:60]().
*   `api_dll`: The shared library/DLL wrapper [scripts/mk_util.py:57]().
*   `python`, `cpp`, `java`, `dotnet`, `ml`: Language-specific binding components [scripts/mk_util.py:61-66]().

**Sources**: [scripts/mk_util.py:57-66](), [scripts/mk_util.py:91-98]()

## Memory and Object Management

Z3 uses a reference-counting scheme to manage memory for ASTs and other objects.
*   **Context Ownership**: The `api::context` manages a set of `allocated_objects` and `free_object_ids` to track object lifecycles [src/api/api_context.cpp:43-69]().
*   **Manual vs Auto RC**: The C API requires explicit `Z3_inc_ref` calls, while high-level wrappers like Java [src/api/java/Context.java:42]() and OCaml [src/api/ml/z3.ml:45]() use `Z3_mk_context_rc` to enable automatic reference counting.
*   **Concurrent GC**: The API supports `Z3_enable_concurrent_dec_ref` to safely decrement references from garbage collection threads [src/api/ml/z3.ml:49](), [src/api/dotnet/Context.cs:45]().

**Sources**: [src/api/api_context.cpp:35-108](), [src/api/c++/z3++.h:191-235](), [src/api/java/Context.java:42-45](), [src/api/ml/z3.ml:41-51]()

---

# Page: API Design and C API

# API Design and C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/example.cpp](examples/c++/example.cpp)
- [examples/c/test_capi.c](examples/c/test_capi.c)
- [examples/maxsat/maxsat.c](examples/maxsat/maxsat.c)
- [src/api/api_arith.cpp](src/api/api_arith.cpp)
- [src/api/api_array.cpp](src/api/api_array.cpp)
- [src/api/api_ast.cpp](src/api/api_ast.cpp)
- [src/api/api_bv.cpp](src/api/api_bv.cpp)
- [src/api/api_context.cpp](src/api/api_context.cpp)
- [src/api/api_context.h](src/api/api_context.h)
- [src/api/api_model.cpp](src/api/api_model.cpp)
- [src/api/api_quant.cpp](src/api/api_quant.cpp)
- [src/api/api_seq.cpp](src/api/api_seq.cpp)
- [src/api/api_solver.cpp](src/api/api_solver.cpp)
- [src/api/api_util.h](src/api/api_util.h)
- [src/api/c++/z3++.h](src/api/c++/z3++.h)
- [src/api/dotnet/Context.cs](src/api/dotnet/Context.cs)
- [src/api/java/Context.java](src/api/java/Context.java)
- [src/api/python/z3/z3.py](src/api/python/z3/z3.py)
- [src/api/z3.h](src/api/z3.h)
- [src/api/z3_api.h](src/api/z3_api.h)
- [src/api/z3_macros.h](src/api/z3_macros.h)
- [src/api/z3_private.h](src/api/z3_private.h)

</details>



This page documents Z3's stable C API layer, the `api::context` implementation, the `api_solver` subsystem, memory management mechanisms, and the solver abstraction hierarchy. The C API serves as the foundation for all language bindings and provides a version-stable interface to Z3's core functionality.

## Overview

Z3's C API is designed as a stable, low-level interface that provides:
- **Opaque pointer types** for all Z3 objects [src/api/z3_api.h:45-74]()
- **Manual memory management** through reference counting [src/api/api_context.cpp:39-42]()
- **Error handling** via error codes and callbacks [src/api/api_context.cpp:197-212]()
- **Version stability** to maintain backwards compatibility [src/api/z3_api.h:1-5]()

All language bindings (Python, C++, Java, .NET, OCaml) wrap this C API, ensuring consistent behavior across platforms and languages.

Sources: [src/api/z3_api.h:1-79](), [src/api/api_context.h:1-223]()

## C API Design Principles

### Opaque Type System

The C API uses opaque pointer types defined via the `DEFINE_TYPE` macro in `z3_api.h`.

Title: C API Type Definitions
```mermaid
flowchart TD
    DefType["DEFINE_TYPE macro"]
    
    DefType --> Z3_symbol["Z3_symbol"]
    DefType --> Z3_config["Z3_config"]
    DefType --> Z3_context["Z3_context"]
    DefType --> Z3_sort["Z3_sort"]
    DefType --> Z3_func_decl["Z3_func_decl"]
    DefType --> Z3_ast["Z3_ast"]
    DefType --> Z3_app["Z3_app"]
    DefType --> Z3_pattern["Z3_pattern"]
    DefType --> Z3_model["Z3_model"]
    DefType --> Z3_solver["Z3_solver"]
    DefType --> Z3_params["Z3_params"]
    DefType --> Z3_goal["Z3_goal"]
    DefType --> Z3_tactic["Z3_tactic"]
    DefType --> Z3_optimize["Z3_optimize"]
    
    Z3_ast --> Z3_sort
    Z3_ast --> Z3_func_decl
    Z3_ast --> Z3_app
```

All these types are opaque pointers—users cannot directly access the underlying structures, ensuring internal implementation can change without breaking users and maintaining memory safety.

Sources: [src/api/z3_api.h:7-35]()

### API Function Naming Convention

C API functions follow consistent naming patterns:

| Pattern | Purpose | Examples |
|---------|---------|----------|
| `Z3_mk_*` | Create/construct objects | `Z3_mk_context`, `Z3_mk_solver` |
| `Z3_*_inc_ref` | Increment reference count | `Z3_inc_ref`, `Z3_solver_inc_ref` |
| `Z3_*_dec_ref` | Decrement reference count | `Z3_dec_ref`, `Z3_solver_dec_ref` |
| `Z3_get_*` | Query object properties | `Z3_get_ast_kind`, `Z3_get_sort_kind` |
| `Z3_is_*` | Type checking predicates | `Z3_is_eq_ast`, `Z3_is_app` |

Sources: [src/api/z3_api.h:1-200](), [src/api/api_ast.cpp:51-126]()

## The api::context Implementation

The `api::context` class is the C++ implementation behind the `Z3_context` opaque pointer. It manages all Z3 objects and provides infrastructure for error handling and memory management.

Title: api::context Internal Structure
```mermaid
flowchart TD
    context["api::context"]
    
    subgraph "Core Managers"
        m_manager["ast_manager m_manager"]
        m_plugins["add_plugins registers decl plugins"]
    end
    
    subgraph "Utilities"
        m_arith_util["arith_util"]
        m_bv_util["bv_util"]
        m_fpa_util["fpa_util"]
        m_recfun["recfun::util"]
    end
    
    subgraph "Memory Management"
        m_ast_trail["ast_ref_vector m_ast_trail"]
        m_allocated_objects["u_map object* m_allocated_objects"]
        m_free_object_ids["unsigned_vector m_free_object_ids"]
    end
    
    subgraph "Error Handling"
        m_error_code["Z3_error_code"]
        m_error_handler["Z3_error_handler*"]
    end
    
    context --> m_manager
    context --> m_plugins
    context --> m_arith_util
    context --> m_bv_util
    context --> m_ast_trail
    context --> m_allocated_objects
    context --> m_error_code
```

Sources: [src/api/api_context.h:63-116](), [src/api/api_context.cpp:125-157]()

### Key Responsibilities

#### 1. AST Management
The context maintains an AST trail to prevent premature garbage collection when objects are returned to the API layer [src/api/api_context.h:92]().

#### 2. API Object Lifecycle
The context tracks all API objects (solvers, models, etc.) through `m_allocated_objects` [src/api/api_context.cpp:43-52]().

#### 3. Error Handling
The context provides centralized error management, allowing users to register a custom `Z3_error_handler` [src/api/api_context.cpp:197-212]().

Sources: [src/api/api_context.cpp:43-108](), [src/api/api_context.h:165-170]()

## Memory Management

Z3 uses reference counting for memory management. The C API requires manual reference count manipulation.

### Reference Counting Mechanism

Title: Reference Counting Logic
```mermaid
flowchart TD
    Create["Object Created ref_count = 0"]
    
    Create --> IncRef["Z3_inc_ref ref_count++"]
    IncRef --> InUse["Object in Use ref_count > 0"]
    
    InUse --> DecRef["Z3_dec_ref ref_count--"]
    DecRef --> Check{ref_count == 0?}
    
    Check -->|Yes| GC["Mark for GC"]
    Check -->|No| InUse
    
    GC --> Delete["Delete Object"]
```

#### AST Reference Counting
ASTs use the `ast_manager`'s reference counting [src/api/api_context.cpp:71-80]().

#### API Object Reference Counting
API objects (solvers, models, etc.) inherit from `api::object` [src/api/api_context.h:37-41](), which manages their lifecycle within a specific context.

Sources: [src/api/api_context.cpp:37-70](), [src/api/api_context.cpp:71-80]()

### Concurrent Reference Counting
Z3 supports concurrent reference counting for multi-threaded scenarios [src/api/api_context.cpp:87-108](). When `m_concurrent_dec_ref` is enabled, decrements are queued and flushed in the main thread via `flush_objects()` [src/api/api_context.cpp:87-108]().

Sources: [src/api/api_context.cpp:71-108](), [src/api/api_context.h:171-181]()

## The Solver API

The solver API provides functions for creating solvers, asserting constraints, and checking satisfiability.

### Z3_solver_ref Structure

The `Z3_solver_ref` struct wraps the internal solver interface.

Title: Z3_solver_ref Components
```mermaid
flowchart TD
    Z3_solver_ref["Z3_solver_ref"]
    
    subgraph "Core Components"
        m_solver["solver_ref m_solver"]
        m_solver_factory["solver_factory*"]
    end
    
    subgraph "Configuration"
        m_params["params_ref m_params"]
        m_logic["symbol m_logic"]
    end
    
    Z3_solver_ref --> m_solver
    Z3_solver_ref --> m_solver_factory
    Z3_solver_ref --> m_params
```

Sources: [src/api/api_solver.h:20-60](), [src/api/api_solver.cpp:144-158]()

### Solver Factory Pattern

Z3 uses the factory pattern to create different solver types.
- `Z3_mk_solver`: Creates a strategic solver using `mk_smt_strategic_solver_factory()` [src/api/api_solver.cpp:195-205]().
- `Z3_mk_simple_solver`: Creates a basic SMT solver using `mk_smt_solver_factory()` [src/api/api_solver.cpp:183-193]().

Sources: [src/api/api_solver.cpp:183-205]()

## Solver Abstraction Hierarchy

Z3 provides multiple solver implementations through a common `solver` interface.

Title: Solver Hierarchy and Delegation
```mermaid
flowchart TD
    solver_interface["solver interface"]
    
    solver_interface --> smt_solver["smt_solver wraps smt::kernel"]
    solver_interface --> tactic_solver["tactic2solver wraps tactic"]
    solver_interface --> combined_solver["combined_solver strategy-based dispatch"]
    solver_interface --> simplifier_solver["simplifier_solver preprocessing + solver"]
    
    smt_solver --> smt_kernel["smt::kernel"]
    tactic_solver --> tactic["tactic instance"]
    simplifier_solver --> wrapped["wrapped solver"]
```

Sources: [src/api/api_solver.cpp:35-48](), [src/api/api_solver.h:20-60]()

### Key Solver Operations

| Function | Description | Implementation Pointer |
|----------|-------------|------------------------|
| `Z3_solver_assert` | Add constraint | [src/api/api_solver.cpp:135-144]() |
| `Z3_solver_check` | Check satisfiability | [src/api/api_solver.cpp:85-96]() |
| `Z3_solver_push` | Push scope | [src/api/api_solver.cpp:67-71]() |
| `Z3_solver_pop` | Pop scope | [src/api/api_solver.cpp:73-78]() |
| `Z3_solver_get_model` | Get model | [src/api/api_solver.cpp:32-33]() |

Sources: [src/api/api_solver.cpp:67-144]()

## API Implementation Details

### Error Handling Macros
The C API implementation uses macros like `Z3_TRY` and `Z3_CATCH` to handle exceptions and convert them to error codes [src/api/api_util.h:25-29]().

### Type Conversion Helpers
Inline helpers provide zero-cost conversions between C API types and internal C++ types:
- `to_ast(Z3_ast a)`: [src/api/api_util.h:51]()
- `to_expr(Z3_ast a)`: [src/api/api_util.h:54]()
- `to_sort(Z3_sort a)`: [src/api/api_util.h:57]()

Sources: [src/api/api_util.h:51-86]()

### C++ API Layer
The C++ API (`z3++.h`) is a thin wrapper providing:
- Smart pointers for Z3 objects [src/api/c++/z3++.h:6]()
- Operator overloading for expression construction [src/api/c++/z3++.h:8]()
- Exception-based error signaling [src/api/c++/z3++.h:9]()

Sources: [src/api/c++/z3++.h:1-20]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyodide-pypi.yml](.github/workflows/pyodide-pypi.yml)
- [.gitignore](.gitignore)
- [cmake/modules/DotnetImports.props.in](cmake/modules/DotnetImports.props.in)
- [cmake/modules/FindDotnet.cmake](cmake/modules/FindDotnet.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/c++/example.cpp](examples/c++/example.cpp)
- [examples/dotnet/CMakeLists.txt](examples/dotnet/CMakeLists.txt)
- [examples/dotnet/README](examples/dotnet/README)
- [examples/dotnet/dotnet.csproj](examples/dotnet/dotnet.csproj)
- [src/api/api_ast.cpp](src/api/api_ast.cpp)
- [src/api/api_context.cpp](src/api/api_context.cpp)
- [src/api/api_context.h](src/api/api_context.h)
- [src/api/api_seq.cpp](src/api/api_seq.cpp)
- [src/api/api_solver.cpp](src/api/api_solver.cpp)
- [src/api/api_util.h](src/api/api_util.h)
- [src/api/c++/z3++.h](src/api/c++/z3++.h)
- [src/api/dotnet/CMakeLists.txt](src/api/dotnet/CMakeLists.txt)
- [src/api/dotnet/Context.cs](src/api/dotnet/Context.cs)
- [src/api/dotnet/Microsoft.Z3.Sharp.pc.in](src/api/dotnet/Microsoft.Z3.Sharp.pc.in)
- [src/api/dotnet/Microsoft.Z3.csproj.in](src/api/dotnet/Microsoft.Z3.csproj.in)
- [src/api/dotnet/Microsoft.Z3.props](src/api/dotnet/Microsoft.Z3.props)
- [src/api/dotnet/Microsoft.Z3.targets](src/api/dotnet/Microsoft.Z3.targets)
- [src/api/java/Context.java](src/api/java/Context.java)
- [src/api/python/pyproject.toml](src/api/python/pyproject.toml)
- [src/api/python/setup.py](src/api/python/setup.py)
- [src/api/python/z3/z3.py](src/api/python/z3/z3.py)
- [src/api/z3_api.h](src/api/z3_api.h)

</details>



The Python API provides a high-level, user-friendly interface to Z3. It wraps the C API and offers a Pythonic interface, making it easier to create and manipulate Z3 expressions, solve constraints, and interpret models.

## API Structure

The Python API is primarily implemented in `z3.py`, which serves as a high-level wrapper around the low-level `z3core.py` (the direct ctypes mapping to the C API) [[src/api/python/z3/z3.py:46-50]]().

### Component Architecture
The following diagram bridges the Python user space to the underlying C++ entities through the API layers.

**Python to C Entity Mapping**
```mermaid
graph TD
    subgraph "Python Space (z3.py)"
        PyCtx["Context class"]
        PySolver["Solver class"]
        PyExpr["ExprRef / BoolRef"]
        PyModel["ModelRef"]
    end

    subgraph "C API Layer (z3_api.h)"
        CCtx["Z3_context"]
        CSolver["Z3_solver"]
        CAST["Z3_ast"]
        CModel["Z3_model"]
    end

    subgraph "C++ Core Entity Space"
        CoreCtx["api::context"]
        CoreSolver["Z3_solver_ref"]
        CoreAST["ast / expr"]
        CoreModel["model"]
    end

    PyCtx --> CCtx
    PySolver --> CSolver
    PyExpr --> CAST
    PyModel --> CModel

    CCtx --> CoreCtx
    CSolver --> CoreSolver
    CAST --> CoreAST
    CModel --> CoreModel
```
Sources: [[src/api/python/z3/z3.py:190-230]](), [[src/api/z3_api.h:44-74]](), [[src/api/api_context.h:63-116]](), [[src/api/api_solver.cpp:124-150]]()

### Core Classes Hierarchy
The Python API uses an inheritance hierarchy to provide specific functionality based on the Z3 Sort (type) of an expression. The base class for all Z3 objects in Python is `AstRef`.

```mermaid
graph TD
    subgraph "Base Wrappers"
        Base["AstRef"]
        Sort["SortRef"]
        Func["FuncDeclRef"]
    end

    subgraph "Expression Hierarchy"
        Expr["ExprRef"]
        Bool["BoolRef"]
        Arith["ArithRef"]
        BV["BitVecRef"]
        Array["ArrayRef"]
        Seq["SeqRef"]
    end

    Base --> Sort
    Base --> Func
    Base --> Expr
    Expr --> Bool
    Expr --> Arith
    Expr --> BV
    Expr --> Array
    Expr --> Seq
```
Sources: [[src/api/python/z3/z3.py:352-462]](), [[src/api/python/z3/z3.py:573-703]](), [[src/api/python/z3/z3.py:997-1161]]()

## Context and Memory Management

The `Context` class manages global configuration and the lifetime of Z3 objects [[src/api/python/z3/z3.py:190-201]](). 

- **Global Context**: By default, Z3Py initializes a global context. Most high-level functions like `Int()`, `Solver()`, or `And()` use this context if none is provided.
- **Reference Counting**: The Python API handles reference counting automatically. When a Python wrapper object (like `AstRef`) is garbage collected, it calls the corresponding `Z3_dec_ref` via the `__del__` method or through the `z3core` cleanup logic [[src/api/python/z3/z3.py:378-382]]().
- **Thread Safety**: Objects created in one context cannot be used in another. The `Context.interrupt()` method is the only thread-safe way to stop a long-running computation from a different thread [[src/api/python/z3/z3.py:232-239]]().
- **Error Handling**: The API sets a custom error handler `z3_error_handler` which allows the `z3core` wrappers to raise `Z3Exception` instead of exiting the process [[src/api/python/z3/z3.py:184-187]]().

Sources: [[src/api/python/z3/z3.py:190-280]](), [[src/api/api_context.cpp:71-108]](), [[src/api/api_context.h:178-182]]()

## Expressions and Operator Overloading

Z3Py heavily utilizes Python's operator overloading to allow natural mathematical syntax for formula construction.

| Python Operator | Z3 Operation | C API Equivalent |
| :--- | :--- | :--- |
| `+`, `-`, `*`, `/` | Arithmetic | `Z3_mk_add`, `Z3_mk_sub`, etc. |
| `==`, `!=` | Equality | `Z3_mk_eq`, `Z3_mk_distinct` |
| `<`, `<=`, `>`, `>=` | Comparison | `Z3_mk_lt`, `Z3_mk_le`, etc. |
| `&`, `\|`, `~`, `^` | Bitwise/Logic | `Z3_mk_bvand`, `Z3_mk_not`, etc. |
| `>>`, `<<` | Shifts | `Z3_mk_bvashr`, `Z3_mk_bvshl` |

**Implementation Detail**: Overloading is implemented in the base `ExprRef` and specialized subclasses like `ArithRef` [[src/api/python/z3/z3.py:1036-1074]](). When an operation like `x + y` is performed, the API checks the sorts of both operands and dispatches to the correct C API function. For example, `Z3_mk_app` is used for general function applications [[src/api/api_ast.cpp:183-205]]().

Sources: [[src/api/python/z3/z3.py:1036-1161]](), [[src/api/api_ast.cpp:183-205]]()

## Solver and Models

The `Solver` class provides the primary interface for asserting constraints and checking satisfiability.

### Solving Workflow
1. **Assertion**: Constraints are added via `Solver.add()`. Internally, this calls `Z3_solver_assert` [[src/api/api_solver.cpp:135-143]]().
2. **Check**: `Solver.check()` returns `sat`, `unsat`, or `unknown`.
3. **Model Extraction**: If `sat`, `Solver.model()` returns a `ModelRef` containing the interpretation of constants and functions.

**Data Flow: From Assertion to Model**
```mermaid
sequenceDiagram
    participant User as Python User
    participant PyS as Solver (Python)
    participant CS as Z3_solver (C)
    participant Core as Z3_solver_ref (C++)

    User->>PyS: add(x > 0)
    PyS->>CS: Z3_solver_assert(ctx, s, ast)
    CS->>Core: m_solver->assert_expr(e)
    User->>PyS: check()
    PyS->>CS: Z3_solver_check(ctx, s)
    CS->>Core: init_solver(c, s)
    Core-->>PyS: sat
    User->>PyS: model()
    PyS->>CS: Z3_solver_get_model(ctx, s)
    CS-->>PyS: Z3_model
    PyS-->>User: ModelRef object
```
Sources: [[src/api/python/z3/z3.py:6410-6750]](), [[src/api/api_solver.cpp:134-163]](), [[src/api/api_solver.cpp:195-205]]()

## Pythonic Conveniences

Z3Py includes several features to make the library feel like native Python:

- **Automatic Type Conversion**: Python integers, doubles, and Booleans are automatically converted to Z3 numerals or constants when used in expressions [[src/api/python/z3/z3.py:1000-1030]](), [[src/api/python/z3/z3.py:178-182]]().
- **Formatting and Printing**: The API defaults to SMT-LIB2 compliant printing for ASTs [[src/api/python/z3/z3.py:219]]().
- **Sequence/List Support**: Functions like `And()`, `Or()`, and `Sum()` can take Python lists or multiple arguments using `_get_args` [[src/api/python/z3/z3.py:152-164]]().
- **Symbols**: The `to_symbol` helper converts Python strings or integers into `Z3_symbol` types [[src/api/python/z3/z3.py:132-138]]().

Sources: [[src/api/python/z3/z3.py:152-164]](), [[src/api/python/z3/z3.py:1000-1030]](), [[src/api/api_ast.cpp:51-76]]()

## Advanced Theory Support

The Python API covers all major Z3 theories by wrapping specific C API endpoints:

- **Recursive Functions**: `Z3_mk_rec_func_decl` and `Z3_add_rec_def` allow defining recursive functions directly from Python [[src/api/api_ast.cpp:128-181]]().
- **Strings and Sequences**: Supports sequence sorts and string operations via the `seq` family of C API functions [[src/api/api_context.h:149-160]]().
- **Special Relations**: Support for partial orders, linear orders, and other special relations [[src/api/api_context.h:153-163]]().

Sources: [[src/api/api_ast.cpp:128-181]](), [[src/api/api_context.h:149-163]](), [[src/api/python/z3/z3.py:945-989]]()

---

# Page: C++ and Other Language Bindings

# C++ and Other Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/README](examples/c++/README)
- [examples/c/README](examples/c/README)
- [examples/dotnet/Program.cs](examples/dotnet/Program.cs)
- [examples/go/advanced_example.go](examples/go/advanced_example.go)
- [examples/go/basic_example.go](examples/go/basic_example.go)
- [examples/go/go.mod](examples/go/go.mod)
- [examples/go/new_api_example.go](examples/go/new_api_example.go)
- [examples/java/JavaExample.java](examples/java/JavaExample.java)
- [examples/maxsat/README](examples/maxsat/README)
- [examples/ml/README](examples/ml/README)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [examples/python/example.py](examples/python/example.py)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/update_api.py](scripts/update_api.py)
- [src/api/dotnet/Expr.cs](src/api/dotnet/Expr.cs)
- [src/api/dotnet/Global.cs](src/api/dotnet/Global.cs)
- [src/api/dotnet/Lambda.cs](src/api/dotnet/Lambda.cs)
- [src/api/dotnet/Solver.cs](src/api/dotnet/Solver.cs)
- [src/api/go/CMakeLists.txt](src/api/go/CMakeLists.txt)
- [src/api/go/datatype.go](src/api/go/datatype.go)
- [src/api/go/fixedpoint.go](src/api/go/fixedpoint.go)
- [src/api/go/log.go](src/api/go/log.go)
- [src/api/go/optimize.go](src/api/go/optimize.go)
- [src/api/go/simplifier.go](src/api/go/simplifier.go)
- [src/api/go/solver.go](src/api/go/solver.go)
- [src/api/go/spacer.go](src/api/go/spacer.go)
- [src/api/go/tactic.go](src/api/go/tactic.go)
- [src/api/go/z3.go](src/api/go/z3.go)
- [src/api/java/AST.java](src/api/java/AST.java)
- [src/api/java/ASTMap.java](src/api/java/ASTMap.java)
- [src/api/java/ASTVector.java](src/api/java/ASTVector.java)
- [src/api/java/Expr.java](src/api/java/Expr.java)
- [src/api/java/Fixedpoint.java](src/api/java/Fixedpoint.java)
- [src/api/java/FuncDecl.java](src/api/java/FuncDecl.java)
- [src/api/java/FuncInterp.java](src/api/java/FuncInterp.java)
- [src/api/java/Global.java](src/api/java/Global.java)
- [src/api/java/Goal.java](src/api/java/Goal.java)
- [src/api/java/Lambda.java](src/api/java/Lambda.java)
- [src/api/java/Model.java](src/api/java/Model.java)
- [src/api/java/Solver.java](src/api/java/Solver.java)
- [src/api/java/Sort.java](src/api/java/Sort.java)
- [src/api/java/Statistics.java](src/api/java/Statistics.java)
- [src/api/java/Symbol.java](src/api/java/Symbol.java)
- [src/api/js/README.md](src/api/js/README.md)
- [src/api/js/examples/high-level/miracle-sudoku.ts](src/api/js/examples/high-level/miracle-sudoku.ts)
- [src/api/js/examples/high-level/using_smtlib2.ts](src/api/js/examples/high-level/using_smtlib2.ts)
- [src/api/js/examples/low-level/example-raw.ts](src/api/js/examples/low-level/example-raw.ts)
- [src/api/js/examples/low-level/test-ts-api.ts](src/api/js/examples/low-level/test-ts-api.ts)
- [src/api/js/package-lock.json](src/api/js/package-lock.json)
- [src/api/js/package.json](src/api/js/package.json)
- [src/api/js/scripts/build-wasm.ts](src/api/js/scripts/build-wasm.ts)
- [src/api/js/scripts/make-cc-wrapper.ts](src/api/js/scripts/make-cc-wrapper.ts)
- [src/api/js/scripts/make-ts-wrapper.ts](src/api/js/scripts/make-ts-wrapper.ts)
- [src/api/js/src/high-level/high-level.test.ts](src/api/js/src/high-level/high-level.test.ts)
- [src/api/js/src/high-level/high-level.ts](src/api/js/src/high-level/high-level.ts)
- [src/api/js/src/high-level/types.ts](src/api/js/src/high-level/types.ts)
- [src/api/ml/META.in](src/api/ml/META.in)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/ml/z3native.ml.pre](src/api/ml/z3native.ml.pre)
- [src/api/ml/z3native_stubs.c.pre](src/api/ml/z3native_stubs.c.pre)
- [src/api/ml/z3native_stubs.h](src/api/ml/z3native_stubs.h)
- [src/api/python/README.txt](src/api/python/README.txt)

</details>



This document describes Z3's high-level language bindings for C++, Java, .NET, OCaml, Go, and JavaScript/WebAssembly. These bindings provide idiomatic interfaces for their respective languages while wrapping the stable C API foundation. For information about the underlying C API design, see [API Design and C API](). For Python-specific bindings, see [Python API]().

## Overview of Language Binding Strategy

Z3 supports multiple programming languages through different wrapping strategies, ranging from thin C++ headers to complex auto-generated JNI and P/Invoke layers.

### Language Binding Architecture

```mermaid
graph TB
    subgraph "C/C++ Core"
        CAPI["z3_api.h<br/>Stable C API"]
        CPPAPI["z3++.h<br/>C++ API"]
    end
    
    subgraph "Generated Bindings"
        JavaAPI["Native.java<br/>Java JNI"]
        DotNetAPI["Native.cs<br/>.NET P/Invoke"]
        OCamlAPI["z3native.ml<br/>OCaml FFI"]
    end

    subgraph "High-Level Wrappers"
        JavaHL["Context.java<br/>Java Object API"]
        DotNetHL["Context.cs<br/>.NET Object API"]
        OCamlHL["z3.ml<br/>OCaml Module API"]
        GoAPI["z3.go<br/>Go Bindings"]
        JSAPI["high-level.ts<br/>JS/Wasm API"]
    end
    
    UpdateAPI["update_api.py<br/>API Generator"]
    
    CAPI --> CPPAPI
    CAPI --> JavaAPI
    CAPI --> DotNetAPI
    CAPI --> OCamlAPI
    CAPI --> GoAPI
    
    UpdateAPI -->|"Generates"| JavaAPI
    UpdateAPI -->|"Generates"| DotNetAPI
    UpdateAPI -->|"Generates"| OCamlAPI
    
    JavaAPI --> JavaHL
    DotNetAPI --> DotNetHL
    OCamlAPI --> OCamlHL
    
    JSAPI -->|"Wasm/Emscripten"| CAPI
```

**Sources:** [scripts/update_api.py:10-17](), [src/api/ml/z3.ml:1-13](), [src/api/java/Context.java:36-45](), [src/api/dotnet/Context.cs:33-48]()

---

## C++ API (z3++.h)

The C++ API is a header-only wrapper (`z3++.h`) that provides a thin, object-oriented layer on top of the C API using RAII (Resource Acquisition Is Initialization) and operator overloading.

### Core Classes and RAII

The C++ API maps C API handles (like `Z3_ast`) to C++ objects (like `z3::expr`). Every Z3 object in C++ inherits from `z3::object`, which manages reference counting automatically.

| C++ Class | Wrapped C Handle | Purpose |
|-----------|------------------|---------|
| `z3::context` | `Z3_context` | Primary entry point, manages memory and configuration |
| `z3::solver` | `Z3_solver` | Core solving engine interface |
| `z3::expr` | `Z3_ast` | Represents terms, formulas, and constants |
| `z3::sort` | `Z3_sort` | Represents types (Int, Bool, BitVec, etc.) |
| `z3::model` | `Z3_model` | Represents a satisfying assignment |

### Smart Pointer Implementation
Reference counting is handled in the base class constructors and destructors:
- **Increment**: Constructors call `Z3_inc_ref` for the specific object type.
- **Decrement**: Destructors call `Z3_dec_ref`.

**Sources:** [src/api/c++/z3++.h:485-515](), [src/api/c++/z3++.h:568-585]()

---

## Java API

The Java API provides JNI (Java Native Interface) bindings. It consists of a low-level `Native` class containing `native` methods and a high-level object-oriented layer.

### Memory Management and Context
The `com.microsoft.z3.Context` class is the primary interface. It uses `Native.mkContextRc` to create a reference-counted C context.

```mermaid
graph LR
    subgraph "Java Space"
        JCtx["Context.java"]
        JExpr["Expr.java"]
        JSolver["Solver.java"]
    end
    subgraph "JNI Bridge"
        JNative["Native.java (generated)"]
        CNative["Native.cpp (generated)"]
    end
    subgraph "C++ Space"
        CCtx["api_context"]
        CAst["api_ast"]
    end

    JCtx --> JNative
    JNative --> CNative
    CNative --> CCtx
```

**Key Implementation Details:**
- **Initialization**: The context sets the print mode to `Z3_PRINT_SMTLIB2_COMPLIANT` by default [src/api/java/Context.java:84-87]().
- **Thread Safety**: Context creation is guarded by a static `creation_lock` [src/api/java/Context.java:38-45]().
- **AutoCloseable**: `Context` implements `AutoCloseable` to ensure predictable resource release in try-with-resources blocks [src/api/java/Context.java:36]().
- **Expressions**: The `Expr` class provides high-level methods like `simplify()` [src/api/java/Expr.java:41-68]() and `substitute()` [src/api/java/Expr.java:149-171](), wrapping native calls like `Native.simplify` and `Native.substitute`.

**Sources:** [src/api/java/Context.java:36-87](), [src/api/java/Expr.java:34-213](), [examples/java/JavaExample.java:24-204]()

---

## .NET API

The .NET API uses P/Invoke to interface with `libz3.dll`. It follows a similar pattern to Java but adheres to .NET idioms like the `IDisposable` pattern.

### Context and Native Interface
The `Microsoft.Z3.Context` class manages the `Z3_context` pointer (as an `IntPtr`).

- **P/Invoke**: Low-level declarations are generated in `Native.cs` using `DllImport` [scripts/update_api.py:408-461]().
- **Reference Counting**: Uses `Z3_enable_concurrent_dec_ref` to support multi-threaded garbage collection of Z3 objects [src/api/dotnet/Context.cs:45]().
- **Solver Interface**: The `Solver` class provides `Assert` and `Check` methods, managing backtracking points via `Push()` and `Pop()` [src/api/dotnet/Solver.cs:170-186]().

**Sources:** [src/api/dotnet/Context.cs:33-83](), [src/api/dotnet/Solver.cs:30-248](), [scripts/update_api.py:87-90]()

---

## OCaml API

The OCaml API provides a functional interface. It is divided into `Z3native` (raw FFI stubs) and the high-level `Z3` module.

### Module Structure
The OCaml API uses a recursive module structure to handle the interdependencies between ASTs, Sorts, and Expressions [src/api/ml/z3.ml:77-206]().

| Module | Purpose | Source |
|--------|---------|--------|
| `Z3.Symbol` | Names for constants and functions | [src/api/ml/z3.ml:55-75]() |
| `Z3.AST` | Base type for all Z3 terms and sorts | [src/api/ml/z3.ml:77-206]() |
| `Z3.Solver` | Logic for checking satisfiability | [src/api/ml/z3.mli:994-1112]() |

**Custom Runtime Integration:**
- **Exceptions**: Registers `Z3EXCEPTION` with the OCaml runtime to allow native C++ exceptions to be caught as OCaml exceptions [src/api/ml/z3.ml:10-11]().
- **Context Creation**: `mk_context` handles configuration, error handlers, and reference counting enablement [src/api/ml/z3.ml:41-50]().

**Sources:** [src/api/ml/z3.ml:1-123](), [src/api/ml/z3.mli:1-56](), [examples/ml/ml_example.ml:27-162]()

---

## JavaScript and WebAssembly Bindings

The JavaScript bindings allow Z3 to run in browsers and Node.js via WebAssembly (Wasm). It provides a high-level TypeScript API.

### Wasm Bridge Architecture

```mermaid
graph TD
    TSApp["TypeScript Application"]
    HLAPI["high-level.ts<br/>(Context, Solver, Expr)"]
    LLAPI["low-level.ts<br/>(Z3Core interface)"]
    Wasm["z3.wasm<br/>(Emscripten compiled)"]

    TSApp --> HLAPI
    HLAPI --> LLAPI
    LLAPI -->|"Async Call"| Wasm
```

**Implementation Highlights:**
- **Context Creation**: Uses a `Mutex` to ensure thread-safe access to the underlying Wasm instance [src/api/js/src/high-level/high-level.ts:134]().
- **Cleanup**: Uses `FinalizationRegistry` to automatically decrement reference counts when JS objects are garbage collected [src/api/js/src/high-level/high-level.ts:158]().
- **Type System**: Defines complex mapped types like `SortToExprMap` and `CoercibleToExpr` to provide a "Pythonic" feel in TypeScript [src/api/js/src/high-level/types.ts:62-112]().

**Sources:** [src/api/js/src/high-level/high-level.ts:155-230](), [src/api/js/src/high-level/types.ts:1-200](), [src/api/js/src/high-level/high-level.test.ts:91-141]()

---

## API Generation System (`update_api.py`)

Z3 uses a sophisticated Python script, `update_api.py`, to maintain consistency across all these bindings.

### The Generation Pipeline
The script parses `z3_api.h` and several other header files to identify functions, their parameters (IN, OUT, IN_ARRAY), and their types.

| Stage | Action | Logic |
|-------|--------|-------|
| **Parsing** | Scans for `def_Type` and `Z3_DECLARE_CLOSURE` | [scripts/update_api.py:119-132]() |
| **Mapping** | Translates C types to target types (Dotnet, ML, Py) | [scripts/update_api.py:75-95]() |
| **Parameter Handling** | Detects array capacities and output pointers | [scripts/update_api.py:171-210]() |

**Type Marshalling Example:**
- **C `Z3_bool`**: Maps to `ctypes.c_bool` (Python), `boolean` (Java), `byte` (.NET), and `bool` (OCaml) [scripts/update_api.py:80-95]().
- **Object Handles**: All `Z3_ast`, `Z3_context`, etc., are treated as unique IDs starting at `FIRST_OBJ_ID` (100) [scripts/update_api.py:67-70]().

**Sources:** [scripts/update_api.py:1-100](), [scripts/update_api.py:104-150](), [scripts/update_api.py:151-220]()

---

## Build System Integration

The build system (`mk_util.py`) detects the availability of compilers for different languages and configures the binding generation accordingly.

| Language | Build Variable | Detection Logic |
|----------|----------------|-----------------|
| Java | `JAVA_ENABLED` | Checks for `javac` and `jar` [scripts/mk_util.py:49-50]() |
| .NET | `DOTNET_CORE_ENABLED` | Checks for `dotnet` CLI [scripts/mk_util.py:40]() |
| OCaml | `ML_ENABLED` | Checks for `ocamlc` and `ocamlfind` [scripts/mk_util.py:36-39]() |
| Go | `GO_ENABLED` | Configured via environment [scripts/mk_util.py:96]() |

**Sources:** [scripts/mk_util.py:28-115](), [scripts/mk_make.py:1-21]()

---

# Page: Tactics, Simplifiers, and Preprocessing

# Tactics, Simplifiers, and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_ast_map.cpp](src/api/api_ast_map.cpp)
- [src/api/api_ast_vector.cpp](src/api/api_ast_vector.cpp)
- [src/api/api_goal.cpp](src/api/api_goal.cpp)
- [src/api/api_params.cpp](src/api/api_params.cpp)
- [src/cmd_context/eval_cmd.cpp](src/cmd_context/eval_cmd.cpp)
- [src/cmd_context/simplify_cmd.cpp](src/cmd_context/simplify_cmd.cpp)
- [src/math/subpaving/tactic/subpaving_tactic.cpp](src/math/subpaving/tactic/subpaving_tactic.cpp)
- [src/sat/smt/user_solver.cpp](src/sat/smt/user_solver.cpp)
- [src/sat/smt/user_solver.h](src/sat/smt/user_solver.h)
- [src/smt/dyn_ack.cpp](src/smt/dyn_ack.cpp)
- [src/smt/tactic/smt_tactic_core.cpp](src/smt/tactic/smt_tactic_core.cpp)
- [src/smt/theory_user_propagator.cpp](src/smt/theory_user_propagator.cpp)
- [src/smt/theory_user_propagator.h](src/smt/theory_user_propagator.h)
- [src/solver/solver2tactic.cpp](src/solver/solver2tactic.cpp)
- [src/tactic/arith/diff_neq_tactic.cpp](src/tactic/arith/diff_neq_tactic.cpp)
- [src/tactic/arith/fm_tactic.cpp](src/tactic/arith/fm_tactic.cpp)
- [src/tactic/core/pb_preprocess_tactic.cpp](src/tactic/core/pb_preprocess_tactic.cpp)
- [src/tactic/goal.cpp](src/tactic/goal.cpp)
- [src/tactic/goal.h](src/tactic/goal.h)
- [src/tactic/tactic.cpp](src/tactic/tactic.cpp)
- [src/tactic/tactic.h](src/tactic/tactic.h)
- [src/tactic/tactical.cpp](src/tactic/tactical.cpp)
- [src/tactic/user_propagator_base.h](src/tactic/user_propagator_base.h)

</details>



Z3 employs a powerful and flexible architecture for formula transformation, simplification, and solving strategy orchestration. This system is built on the concepts of **Tactics**, **Goals**, and **Simplifiers**, allowing Z3 to decompose complex problems into simpler sub-goals or apply logic-specific preprocessing pipelines before invoking a core solver.

## Tactic Framework

The tactic framework is the primary abstraction for defining high-level solving strategies. A `tactic` is an object that transforms a `goal` (a collection of formulas) into a set of sub-goals.

### Core Abstractions
- **Goal**: A container for a set of formulas, along with metadata like proof objects, model converters, and unsat cores [src/tactic/goal.h:44-52](). Goals track their "precision" (precise, under-approximated, or over-approximated) and can be "decided" if they are shown to be inconsistent (unsat) [src/tactic/goal.cpp:27-42](), [src/tactic/goal.cpp:117-130]().
- **Tactic**: An abstract class inheriting from `user_propagator::core` [src/tactic/tactic.h:34](). Its primary entry point is `operator()`, which takes a `goal` and produces a `goal_ref_buffer` containing the resulting sub-goals [src/tactic/tactic.h:61]().
- **Tacticals**: Combinators used to build complex tactics from simpler ones. Examples include `and_then_tactical` for sequencing [src/tactic/tactical.cpp:104-110](), `binary_tactical` for branching [src/tactic/tactical.cpp:29-35](), and support for parallel execution.

### Tactic Architecture
The following diagram illustrates the relationship between goals and tactics:

**Tactic and Goal Interaction**
```mermaid
graph TD
    subgraph "Goal Management [src/tactic/goal.cpp]"
        G1["goal (Goal)"]
        GRB["goal_ref_buffer"]
    end

    subgraph "Tactic Execution [src/tactic/tactic.h]"
        T["tactic::operator()"]
        AND["and_then_tactical"]
        SOLVE["smt_tactic"]
    end

    G1 --> T
    T --> GRB
    AND -->|Sequence| T
    SOLVE -->|Invoke Kernel| SMT["smt::kernel"]
```
Sources: [src/tactic/tactic.h:34-65](), [src/tactic/tactical.cpp:104-110](), [src/smt/tactic/smt_tactic_core.cpp:40-54]()

For details on combinators and adapters, see [Tactic Framework](#6.1).

## Simplifier Pipeline

Simplifiers provide a modular way to perform AST-to-AST transformations. Unlike the legacy rewriters, the new simplifier infrastructure supports sophisticated features like model reconstruction and dependency tracking.

### Key Components
- **dependent_expr_state**: Manages the state of expressions during simplification, tracking dependencies and variable usage.
- **model_reconstruction_trail**: Records transformations so that a model for the original formula can be reconstructed from a model of the simplified formula.
- **Specific Simplifiers**:
    - **solve_eqs**: Eliminates variables by solving equations (e.g., replacing $x$ with $t$ if $x=t$ is present).
    - **pb_preprocess**: Specifically handles pseudo-Boolean constraints using resolution-like techniques to eliminate variables [src/tactic/core/pb_preprocess_tactic.cpp:27-38](). It uses a `generic_model_converter` to preserve satisfiability-equivalent model mappings [src/tactic/core/pb_preprocess_tactic.cpp:102-106]().

**Simplifier Pipeline Flow**
```mermaid
graph LR
    Input["goal"] --> PB["pb_preprocess"]
    PB --> SE["solve_eqs"]
    SE --> MRT["model_reconstruction_trail"]
    MRT --> Output["Simplified goal"]
```
Sources: [src/tactic/core/pb_preprocess_tactic.cpp:95-109](), [src/tactic/goal.cpp:98-115]()

For details on the AST simplifier infrastructure, see [Simplifier Pipeline](#6.2).

## User Propagator Interface

Z3 allows users to extend the solver's reasoning via the `user_propagator` framework. This interface enables external code to participate in the CDCL(T) loop by monitoring fixed variables, asserting consequences, and providing custom case splits.

- **theory_user_propagator**: A specialized theory solver within the `smt::context` that bridges the solver core to user-defined callbacks [src/smt/theory_user_propagator.h:29-30]().
- **Callbacks**: Users register callbacks for events like `fixed` (variable assigned a value) [src/smt/theory_user_propagator.cpp:180-185](), `eq` (two terms equated) [src/smt/theory_user_propagator.cpp:151](), and `final_check` [src/smt/theory_user_propagator.cpp:160-165]().
- **SAT Integration**: A similar architecture exists for the new SAT core via `user_solver::solver` [src/sat/smt/user_solver.h:29]().

**User Propagator Mapping**
```mermaid
graph TD
    subgraph "API Space (user_propagator::core)"
        UPC["user_propagate_register_fixed"]
        UPD["user_propagate_register_decide"]
    end

    subgraph "Solver Space (smt::theory_user_propagator)"
        TUP["theory_user_propagator::new_fixed_eh"]
        TUD["theory_user_propagator::decide"]
    end

    subgraph "SAT Space (user_solver::solver)"
        USS["user_solver::solver::asserted"]
    end

    UPC -.-> TUP
    UPD -.-> TUD
    UPC -.-> USS
```
Sources: [src/tactic/user_propagator_base.h:55-112](), [src/smt/theory_user_propagator.cpp:180-195](), [src/sat/smt/user_solver.cpp:148-155]()

## Stochastic Local Search (SLS)

For certain logics, particularly Bit-Vectors and Arithmetic, Z3 includes Stochastic Local Search engines. These are often used as "sub-tactics" to quickly find models for satisfiable instances where CDCL(T) might struggle.

- **bv_sls**: Specialized SLS for bit-vector formulas.
- **Integration**: SLS engines can be invoked via specific tactics or integrated into the SAT/SMT core as a phase of solving. Z3 also uses Dynamic Ackermannization to handle uninterpreted functions during search [src/smt/dyn_ack.cpp:28-40]().

For details on SLS engines and the DDFW algorithm, see [Stochastic Local Search (SLS)](#6.3).

## Relationship Between Components

The tactics framework acts as the "glue" that connects the simplifiers and solvers. A typical pipeline might look like this:
1. **Preprocessing**: Apply `simplify` and `solve-eqs` tactics.
2. **Global Search**: Use `smt_tactic` to invoke the core SMT kernel [src/smt/tactic/smt_tactic_core.cpp:166-180]().
3. **Model Management**: If a result is found, use the `model_converter` trail stored in the `goal` to produce a model for the user's original formula.

**Component Interaction Diagram**
```mermaid
sequenceDiagram
    participant U as User/API
    participant T as Tactic (and_then)
    participant S as Simplifier/Preprocess
    participant K as SMT Kernel (smt_tactic)

    U->>T: Execute Strategy
    T->>S: Apply Preprocessing (e.g., pb_preprocess)
    S-->>T: Return Simplified Goal
    T->>K: Invoke Solver [src/smt/tactic/smt_tactic_core.cpp]
    K-->>T: Result (Sat/Unsat)
    T-->>U: Final Answer
```
Sources: [src/tactic/tactical.cpp:110-128](), [src/smt/tactic/smt_tactic_core.cpp:166-180](), [src/tactic/core/pb_preprocess_tactic.cpp:95-109]()

---

# Page: Tactic Framework

# Tactic Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_ast_map.cpp](src/api/api_ast_map.cpp)
- [src/api/api_ast_vector.cpp](src/api/api_ast_vector.cpp)
- [src/api/api_goal.cpp](src/api/api_goal.cpp)
- [src/api/api_params.cpp](src/api/api_params.cpp)
- [src/api/api_tactic.cpp](src/api/api_tactic.cpp)
- [src/api/api_tactic.h](src/api/api_tactic.h)
- [src/ast/expr_substitution.cpp](src/ast/expr_substitution.cpp)
- [src/ast/expr_substitution.h](src/ast/expr_substitution.h)
- [src/ast/simplifiers/injectivity_simplifier.h](src/ast/simplifiers/injectivity_simplifier.h)
- [src/cmd_context/eval_cmd.cpp](src/cmd_context/eval_cmd.cpp)
- [src/cmd_context/simplify_cmd.cpp](src/cmd_context/simplify_cmd.cpp)
- [src/cmd_context/tactic_cmds.cpp](src/cmd_context/tactic_cmds.cpp)
- [src/cmd_context/tactic_manager.cpp](src/cmd_context/tactic_manager.cpp)
- [src/cmd_context/tactic_manager.h](src/cmd_context/tactic_manager.h)
- [src/math/subpaving/tactic/subpaving_tactic.cpp](src/math/subpaving/tactic/subpaving_tactic.cpp)
- [src/sat/smt/user_solver.cpp](src/sat/smt/user_solver.cpp)
- [src/sat/smt/user_solver.h](src/sat/smt/user_solver.h)
- [src/shell/smtlib_frontend.h](src/shell/smtlib_frontend.h)
- [src/smt/dyn_ack.cpp](src/smt/dyn_ack.cpp)
- [src/smt/tactic/smt_tactic_core.cpp](src/smt/tactic/smt_tactic_core.cpp)
- [src/smt/theory_user_propagator.cpp](src/smt/theory_user_propagator.cpp)
- [src/smt/theory_user_propagator.h](src/smt/theory_user_propagator.h)
- [src/solver/solver2tactic.cpp](src/solver/solver2tactic.cpp)
- [src/tactic/arith/add_bounds_tactic.cpp](src/tactic/arith/add_bounds_tactic.cpp)
- [src/tactic/arith/degree_shift_tactic.cpp](src/tactic/arith/degree_shift_tactic.cpp)
- [src/tactic/arith/diff_neq_tactic.cpp](src/tactic/arith/diff_neq_tactic.cpp)
- [src/tactic/arith/eq2bv_tactic.cpp](src/tactic/arith/eq2bv_tactic.cpp)
- [src/tactic/arith/fix_dl_var_tactic.cpp](src/tactic/arith/fix_dl_var_tactic.cpp)
- [src/tactic/arith/fm_tactic.cpp](src/tactic/arith/fm_tactic.cpp)
- [src/tactic/arith/lia2card_tactic.cpp](src/tactic/arith/lia2card_tactic.cpp)
- [src/tactic/arith/lia2pb_tactic.cpp](src/tactic/arith/lia2pb_tactic.cpp)
- [src/tactic/arith/nla2bv_tactic.cpp](src/tactic/arith/nla2bv_tactic.cpp)
- [src/tactic/arith/normalize_bounds_tactic.cpp](src/tactic/arith/normalize_bounds_tactic.cpp)
- [src/tactic/arith/pb2bv_tactic.cpp](src/tactic/arith/pb2bv_tactic.cpp)
- [src/tactic/arith/recover_01_tactic.cpp](src/tactic/arith/recover_01_tactic.cpp)
- [src/tactic/bv/bit_blaster_tactic.cpp](src/tactic/bv/bit_blaster_tactic.cpp)
- [src/tactic/bv/bv_bounds_tactic.cpp](src/tactic/bv/bv_bounds_tactic.cpp)
- [src/tactic/bv/bv_bounds_tactic.h](src/tactic/bv/bv_bounds_tactic.h)
- [src/tactic/bv/bvarray2uf_simplifier.h](src/tactic/bv/bvarray2uf_simplifier.h)
- [src/tactic/bv/bvarray2uf_tactic.h](src/tactic/bv/bvarray2uf_tactic.h)
- [src/tactic/bv/elim_small_bv_tactic.cpp](src/tactic/bv/elim_small_bv_tactic.cpp)
- [src/tactic/bv/elim_small_bv_tactic.h](src/tactic/bv/elim_small_bv_tactic.h)
- [src/tactic/core/CMakeLists.txt](src/tactic/core/CMakeLists.txt)
- [src/tactic/core/ctx_simplify_tactic.cpp](src/tactic/core/ctx_simplify_tactic.cpp)
- [src/tactic/core/ctx_simplify_tactic.h](src/tactic/core/ctx_simplify_tactic.h)
- [src/tactic/core/dom_simplify_tactic.h](src/tactic/core/dom_simplify_tactic.h)
- [src/tactic/core/elim_term_ite_tactic.cpp](src/tactic/core/elim_term_ite_tactic.cpp)
- [src/tactic/core/fold_unfold_tactic.h](src/tactic/core/fold_unfold_tactic.h)
- [src/tactic/core/injectivity_tactic.h](src/tactic/core/injectivity_tactic.h)
- [src/tactic/core/occf_tactic.cpp](src/tactic/core/occf_tactic.cpp)
- [src/tactic/core/pb_preprocess_tactic.cpp](src/tactic/core/pb_preprocess_tactic.cpp)
- [src/tactic/core/reduce_args_tactic.cpp](src/tactic/core/reduce_args_tactic.cpp)
- [src/tactic/dependency_converter.cpp](src/tactic/dependency_converter.cpp)
- [src/tactic/dependency_converter.h](src/tactic/dependency_converter.h)
- [src/tactic/fd_solver/CMakeLists.txt](src/tactic/fd_solver/CMakeLists.txt)
- [src/tactic/fd_solver/smtfd_solver.cpp](src/tactic/fd_solver/smtfd_solver.cpp)
- [src/tactic/fd_solver/smtfd_solver.h](src/tactic/fd_solver/smtfd_solver.h)
- [src/tactic/goal.cpp](src/tactic/goal.cpp)
- [src/tactic/goal.h](src/tactic/goal.h)
- [src/tactic/smtlogics/qflia_tactic.cpp](src/tactic/smtlogics/qflia_tactic.cpp)
- [src/tactic/smtlogics/qflia_tactic.h](src/tactic/smtlogics/qflia_tactic.h)
- [src/tactic/smtlogics/qfnia_tactic.cpp](src/tactic/smtlogics/qfnia_tactic.cpp)
- [src/tactic/tactic.cpp](src/tactic/tactic.cpp)
- [src/tactic/tactic.h](src/tactic/tactic.h)
- [src/tactic/tactical.cpp](src/tactic/tactical.cpp)
- [src/tactic/user_propagator_base.h](src/tactic/user_propagator_base.h)
- [src/util/statistics.cpp](src/util/statistics.cpp)
- [src/util/statistics.h](src/util/statistics.h)

</details>



The Tactic Framework provides a high-level abstraction for transforming, simplifying, and solving formulas. It allows Z3 to decompose complex problems into simpler sub-goals through a sequence of transformations (tactics). These tactics can be composed using combinators (tacticals) to create sophisticated solving pipelines tailored to specific logics or problem structures.

## Core Abstractions: Goal and Tactic

The framework is built around two primary classes: `goal` and `tactic`.

### Goal
A `goal` represents a set of formulas that Z3 needs to show are satisfiable or unsatisfiable. It manages the assertions, proofs (if enabled), models, and unsat cores.
- **Assertions**: Stored as a collection of expressions in `m_forms` [src/tactic/goal.h:54-55]().
- **Inconsistency**: A goal is marked as inconsistent (`m_inconsistent = true`) if a contradiction (e.g., `false`) is asserted [src/tactic/goal.cpp:121-135]().
- **Precision**: Goals track whether transformations are precise, under-approximations, or over-approximations via the `precision` enum [src/tactic/goal.cpp:27-42]().
- **Processing**: The `goal` class provides `quick_process` to decompose `AND` nodes and `slow_process` to handle proof generation during formula decomposition [src/tactic/goal.cpp:146-225]().

### Tactic
A `tactic` is an executable object that takes a `goal` as input and produces a list of sub-goals [src/tactic/tactic.h:157](). If the list of sub-goals is empty, the original goal has been proven unsatisfiable.
- **Execution**: The `operator()` is the entry point for applying a tactic to a goal [src/tactic/tactic.h:157]().
- **Translation**: Tactics support `translate(ast_manager & m)` to be moved between different manager instances, facilitating parallel execution [src/tactic/tactic.cpp:125-125]().
- **Special Tactics**: `skip_tactic` simply passes the goal through [src/tactic/tactic.cpp:91-93](), while `fail_tactic` throws an exception to signal a dead end in a tactical composition [src/tactic/tactic.cpp:139-150]().

### Data Flow and Transformation
The following diagram illustrates the relationship between the `goal` and the `tactic` execution loop.

**Goal Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Formula"]
        Trans["Transformation"]
        SubG["Sub-problems"]
    end

    subgraph "Code Entity Space"
        Input --> G1["goal class"]
        Trans --> T1["tactic::operator()"]
        G1 --> T1
        T1 --> R1["goal_ref_buffer"]
        R1 --> G2["goal (Sub-goal 1)"]
        R1 --> G3["goal (Sub-goal 2)"]
    end
    
    style G1 stroke-dasharray: 5 5
    style G2 stroke-dasharray: 5 5
```
Sources: [src/tactic/goal.h:44-92](), [src/tactic/tactic.h:157](), [src/tactic/tactic.cpp:202-214]()

## Tactic Combinators (Tacticals)

Tacticals are higher-order tactics used to compose simpler tactics into complex strategies. They are defined in `src/tactic/tactical.cpp`.

| Tactical | Class | Description |
| :--- | :--- | :--- |
| `and_then` | `and_then_tactical` | Executes $T_1$ then $T_2$ on all sub-goals produced by $T_1$ [src/tactic/tactical.cpp:104-106](). |
| `or_else` | `or_else_tactical` | Tries $T_1$; if it fails or is undecided, tries $T_2$. |
| `par` | `parallel_tactical` | Executes multiple tactics in parallel [src/solver/parallel_tactical.h:1-20](). |
| `try_for` | `try_for_tactical` | Executes a tactic with a timeout using `scoped_timer` [src/tactic/tactical.cpp:19-22](). |
| `using_params` | `using_params_tactical` | Overrides parameters for a specific tactic execution. |

### The `and_then` Combinator
The `and_then_tactical` (derived from `binary_tactical`) pipes the output of one tactic into the next. If $T_1$ produces multiple sub-goals, $T_2$ is applied to every sub-goal [src/tactic/tactical.cpp:131-150](). If $T_2$ finds a sub-goal is SAT, the tactical can terminate early and return the solution [src/tactic/tactical.cpp:137-141]().

Sources: [src/tactic/tactical.cpp:29-96](), [src/tactic/tactical.cpp:104-170]()

## Solver and Tactic Adapters

Z3 provides bridge components to convert between the `solver` interface (used by APIs) and the `tactic` interface.

1.  **Solver-to-Tactic (`solver2tactic`)**: Wraps a `solver` object (like `smt::kernel`) so it can be used as a `tactic` within a larger pipeline [src/solver/solver2tactic.cpp:74-95]().
2.  **Tactic-to-Solver (`tactic2solver`)**: Wraps a `tactic` so it behaves like a `solver` (supporting `check_sat`, `push`, `pop`). This is often used to expose a custom tactic pipeline to the SMT-LIB frontend [src/solver/solver2tactic.cpp:105-130]().
3.  **SMT Tactic**: The `smt_tactic` class directly wraps the `smt::kernel` to provide a tactic that invokes the full SMT solver engine [src/smt/tactic/smt_tactic_core.cpp:40-54]().

### Logic-Specific Tactics
Tactics are often bundled for specific logics. For example, `mk_qfnia_tactic` composes a preamble (simplification, equation solving, `lia2card`) followed by a choice of SAT, SMT, or NLSAT solvers [src/tactic/smtlogics/qfnia_tactic.cpp:126-134]().

**QF_NIA Tactic Pipeline Example**
```mermaid
graph LR
    Start["Goal"] --> Pre["qfnia_preamble"]
    Pre --> Choice{"or_else"}
    Choice --> SAT["qfnia_sat_solver"]
    Choice --> SMT["qfnia_smt_solver"]
    Choice --> NLSAT["qfnia_nlsat_solver"]
```
Sources: [src/tactic/smtlogics/qfnia_tactic.cpp:61-92](), [src/tactic/smtlogics/qfnia_tactic.cpp:126-134]()

## User Propagator Interface

The Tactic Framework supports the **User Propagator**, allowing external code to intervene in the SMT solver's decision process. This is primarily managed via `theory_user_propagator` within the SMT context.

### Key Mechanisms
- **Registration**: Tactics can register user propagator callbacks using `user_propagate_init` and `register_on_clause` [src/tactic/tactical.cpp:175-185]().
- **Callbacks**: The `theory_user_propagator` triggers user-defined functions for `fixed_eh` (variable assignment), `final_check_eh` (before concluding SAT), and `eq_eh` (equality discovery) [src/smt/theory_user_propagator.cpp:141-158]().
- **Dynamic Ackermann**: The framework also supports internal propagators like `dyn_ack_manager`, which performs dynamic Ackermann's reduction to handle functional congruences [src/smt/dyn_ack.cpp:162-166]().

**User Propagator Data Flow**
```mermaid
sequenceDiagram
    participant K as smt::kernel
    participant UP as theory_user_propagator
    participant Ext as User Callback

    K->>UP: new_fixed_eh(var, value)
    UP->>Ext: m_fixed_eh(context, var, value)
    Note over Ext: External Logic
    Ext->>UP: propagate_cb(consequence)
    UP->>K: m_prop.push_back(prop_info)
```
Sources: [src/smt/theory_user_propagator.cpp:88-104](), [src/smt/theory_user_propagator.cpp:180-195](), [src/smt/theory_user_propagator.h:20-45]()

## Implementation Details

### Command Context Integration
Tactics are exposed to the SMT-LIB 2.0 interface via the `check-sat-using` and `declare-tactic` commands [src/cmd_context/tactic_cmds.cpp:41-64](). The `sexpr2tactic` function parses S-expressions into tactic objects [src/cmd_context/tactic_cmds.cpp:61-62]().

### Performance Monitoring
- **Tactic Report**: The `tactic_report` class logs the time, memory, and expression count for each tactic execution [src/tactic/tactic.cpp:26-60]().
- **Statistics**: Tactics implement `collect_statistics` to report internal metrics to the `statistics` object [src/tactic/tactic.cpp:104-113]().

Sources: [src/tactic/tactic.cpp:26-88](), [src/cmd_context/tactic_cmds.cpp:166-180](), [src/tactic/tactical.cpp:49-57]()

---

# Page: Simplifier Pipeline

# Simplifier Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/compiler_warnings.cmake](cmake/compiler_warnings.cmake)
- [src/api/z3_logger.h](src/api/z3_logger.h)
- [src/api/z3_replayer.cpp](src/api/z3_replayer.cpp)
- [src/api/z3_replayer.h](src/api/z3_replayer.h)
- [src/ast/ast_lt.cpp](src/ast/ast_lt.cpp)
- [src/ast/ast_pp_dot.cpp](src/ast/ast_pp_dot.cpp)
- [src/ast/ast_pp_dot.h](src/ast/ast_pp_dot.h)
- [src/ast/converters/expr_inverter.cpp](src/ast/converters/expr_inverter.cpp)
- [src/ast/converters/expr_inverter.h](src/ast/converters/expr_inverter.h)
- [src/ast/euf/euf_ac_plugin.cpp](src/ast/euf/euf_ac_plugin.cpp)
- [src/ast/euf/euf_ac_plugin.h](src/ast/euf/euf_ac_plugin.h)
- [src/ast/euf/euf_arith_plugin.cpp](src/ast/euf/euf_arith_plugin.cpp)
- [src/ast/euf/euf_arith_plugin.h](src/ast/euf/euf_arith_plugin.h)
- [src/ast/euf/euf_plugin.cpp](src/ast/euf/euf_plugin.cpp)
- [src/ast/euf/euf_plugin.h](src/ast/euf/euf_plugin.h)
- [src/ast/euf/ho_matcher.cpp](src/ast/euf/ho_matcher.cpp)
- [src/ast/euf/ho_matcher.h](src/ast/euf/ho_matcher.h)
- [src/ast/macros/macro_finder.cpp](src/ast/macros/macro_finder.cpp)
- [src/ast/macros/macro_finder.h](src/ast/macros/macro_finder.h)
- [src/ast/macros/macro_manager.cpp](src/ast/macros/macro_manager.cpp)
- [src/ast/macros/macro_manager.h](src/ast/macros/macro_manager.h)
- [src/ast/macros/macro_util.cpp](src/ast/macros/macro_util.cpp)
- [src/ast/macros/macro_util.h](src/ast/macros/macro_util.h)
- [src/ast/macros/quasi_macros.cpp](src/ast/macros/quasi_macros.cpp)
- [src/ast/macros/quasi_macros.h](src/ast/macros/quasi_macros.h)
- [src/ast/normal_forms/nnf.cpp](src/ast/normal_forms/nnf.cpp)
- [src/ast/pp_params.pyg](src/ast/pp_params.pyg)
- [src/ast/rewriter/bv2int_translator.h](src/ast/rewriter/bv2int_translator.h)
- [src/ast/simplifiers/CMakeLists.txt](src/ast/simplifiers/CMakeLists.txt)
- [src/ast/simplifiers/bv_divrem_bounds.cpp](src/ast/simplifiers/bv_divrem_bounds.cpp)
- [src/ast/simplifiers/bv_divrem_bounds.h](src/ast/simplifiers/bv_divrem_bounds.h)
- [src/ast/simplifiers/dependent_expr.h](src/ast/simplifiers/dependent_expr.h)
- [src/ast/simplifiers/dependent_expr_state.h](src/ast/simplifiers/dependent_expr_state.h)
- [src/ast/simplifiers/elim_unconstrained.cpp](src/ast/simplifiers/elim_unconstrained.cpp)
- [src/ast/simplifiers/elim_unconstrained.h](src/ast/simplifiers/elim_unconstrained.h)
- [src/ast/simplifiers/euf_completion.cpp](src/ast/simplifiers/euf_completion.cpp)
- [src/ast/simplifiers/euf_completion.h](src/ast/simplifiers/euf_completion.h)
- [src/ast/simplifiers/extract_eqs.cpp](src/ast/simplifiers/extract_eqs.cpp)
- [src/ast/simplifiers/extract_eqs.h](src/ast/simplifiers/extract_eqs.h)
- [src/ast/simplifiers/model_reconstruction_trail.cpp](src/ast/simplifiers/model_reconstruction_trail.cpp)
- [src/ast/simplifiers/model_reconstruction_trail.h](src/ast/simplifiers/model_reconstruction_trail.h)
- [src/ast/simplifiers/solve_context_eqs.cpp](src/ast/simplifiers/solve_context_eqs.cpp)
- [src/ast/simplifiers/solve_context_eqs.h](src/ast/simplifiers/solve_context_eqs.h)
- [src/ast/simplifiers/solve_eqs.cpp](src/ast/simplifiers/solve_eqs.cpp)
- [src/ast/simplifiers/solve_eqs.h](src/ast/simplifiers/solve_eqs.h)
- [src/ast/simplifiers/then_simplifier.h](src/ast/simplifiers/then_simplifier.h)
- [src/muz/spacer/spacer_farkas_learner.cpp](src/muz/spacer/spacer_farkas_learner.cpp)
- [src/params/smt_params.cpp](src/params/smt_params.cpp)
- [src/params/smt_params.h](src/params/smt_params.h)
- [src/sat/smt/pb_card.cpp](src/sat/smt/pb_card.cpp)
- [src/sat/smt/pb_pb.cpp](src/sat/smt/pb_pb.cpp)
- [src/smt/expr_context_simplifier.cpp](src/smt/expr_context_simplifier.cpp)
- [src/smt/smt_relevancy.cpp](src/smt/smt_relevancy.cpp)
- [src/solver/simplifier_solver.cpp](src/solver/simplifier_solver.cpp)
- [src/solver/solver_preprocess.cpp](src/solver/solver_preprocess.cpp)
- [src/solver/solver_preprocess.h](src/solver/solver_preprocess.h)
- [src/tactic/aig/aig.cpp](src/tactic/aig/aig.cpp)
- [src/tactic/bv/CMakeLists.txt](src/tactic/bv/CMakeLists.txt)
- [src/tactic/bv/bv_divrem_bounds_tactic.h](src/tactic/bv/bv_divrem_bounds_tactic.h)
- [src/tactic/core/elim_uncnstr_tactic.cpp](src/tactic/core/elim_uncnstr_tactic.cpp)
- [src/tactic/dependent_expr_state_tactic.h](src/tactic/dependent_expr_state_tactic.h)
- [src/tactic/portfolio/euf_completion_tactic.cpp](src/tactic/portfolio/euf_completion_tactic.cpp)
- [src/tactic/portfolio/euf_completion_tactic.h](src/tactic/portfolio/euf_completion_tactic.h)
- [src/tactic/ufbv/macro_finder_tactic.cpp](src/tactic/ufbv/macro_finder_tactic.cpp)
- [src/tactic/ufbv/quasi_macros_tactic.cpp](src/tactic/ufbv/quasi_macros_tactic.cpp)
- [src/tactic/ufbv/ufbv_rewriter_tactic.cpp](src/tactic/ufbv/ufbv_rewriter_tactic.cpp)
- [src/tactic/ufbv/ufbv_rewriter_tactic.h](src/tactic/ufbv/ufbv_rewriter_tactic.h)
- [src/test/egraph.cpp](src/test/egraph.cpp)
- [src/test/euf_arith_plugin.cpp](src/test/euf_arith_plugin.cpp)
- [src/test/euf_bv_plugin.cpp](src/test/euf_bv_plugin.cpp)
- [src/test/ho_matcher.cpp](src/test/ho_matcher.cpp)

</details>



The Simplifier Pipeline in Z3 is a modular infrastructure for formula preprocessing and simplification. It operates on a set of dependent expressions, maintaining logical consistency while applying transformations such as equation solving, unconstrained variable elimination, and equality saturation. Unlike basic rewriters, the simplifier pipeline tracks dependencies for proof generation and manages a model reconstruction trail to ensure that models for simplified formulas can be mapped back to the original input.

## Core Infrastructure

The pipeline is built around the `dependent_expr_state` and `model_reconstruction_trail` classes, which provide the state management necessary for incremental and destructive simplifications.

### Dependent Expression State
The `dependent_expr_state` class is an abstract interface to a collection of formulas (`dependent_expr`) that include tracking for justifications or proof hints [src/ast/simplifiers/dependent_expr_state.h:45-67](). It manages:
*   **Logical Scoping**: Supports `push()` and `pop()` operations using a `trail_stack` [src/ast/simplifiers/dependent_expr_state.h:81-87]().
*   **Freezing**: Prevents certain symbols or sub-terms from being eliminated or modified, which is critical for incremental solving where symbols might appear in future constraints [src/ast/simplifiers/dependent_expr_state.h:92-99]().
*   **Consistency Tracking**: Monitors if any simplification results in `false`, marking the state as inconsistent [src/ast/simplifiers/dependent_expr_state.h:151-154]().

### Model Reconstruction Trail
When a simplifier eliminates a variable (e.g., via equation solving) or hides a declaration, the `model_reconstruction_trail` records these changes [src/ast/simplifiers/model_reconstruction_trail.h:36-138](). 
*   **Replay Mechanism**: The `replay()` function ensures that if new constraints are added that involve eliminated variables, the relevant substitutions or removed assertions are reintroduced to maintain soundness [src/ast/simplifiers/model_reconstruction_trail.cpp:39-195]().
*   **Model Converters**: It can generate a `model_converter` to transform a model of the simplified formula back into a model for the original variables [src/ast/simplifiers/model_reconstruction_trail.h:195-195]().

### Code Entity Relationship: State Management

```mermaid
graph TD
    subgraph "State_Management"
        DES["dependent_expr_state"] -->|manages| DE["dependent_expr"]
        DES -->|uses| MRT["model_reconstruction_trail"]
        DES -->|uses| TS["trail_stack"]
    end

    subgraph "Simplifiers"
        EQS["solve_eqs"] -->|updates| DES
        EUC["elim_unconstrained"] -->|updates| DES
        EFC["euf::completion"] -->|updates| DES
    end

    MRT -->|records| SUBST["expr_substitution"]
    MRT -->|generates| MC["model_converter"]
```
Sources: [src/ast/simplifiers/dependent_expr_state.h:45-104](), [src/ast/simplifiers/model_reconstruction_trail.h:36-140]()

---

## Equation Solving (`solve_eqs`)

The `solve_eqs` simplifier identifies and eliminates variables that are defined by equations of the form $x = t$, where $x$ does not occur in $t$.

### Implementation Details
1.  **Extraction**: It uses `extract_eq` plugins to find candidate equations across different theories [src/ast/simplifiers/solve_eqs.cpp:54-58]().
2.  **Dependency Graph**: It builds a graph mapping variables to their definitions (`m_var2id`, `m_next`) and calculates levels to avoid cyclic substitutions [src/ast/simplifiers/solve_eqs.cpp:61-80]().
3.  **Substitution Normalization**: The simplifier sorts variables by level (`m_id2level`) and applies substitutions iteratively to ensure that a variable's definition does not contain other variables that are also being eliminated [src/ast/simplifiers/solve_eqs.cpp:180-195]().
4.  **Model Tracking**: Eliminated variables are pushed to the `model_reconstruction_trail` so they can be reconstructed during model generation [src/ast/simplifiers/solve_eqs.cpp:211-215]().

Sources: [src/ast/simplifiers/solve_eqs.cpp:54-210](), [src/ast/simplifiers/solve_eqs.h:18-40]()

---

## Unconstrained Elimination (`elim_unconstrained`)

This component eliminates variables that are "unconstrained"—meaning they appear in the formula in a way that their value can always be chosen to satisfy the constraints [src/ast/simplifiers/elim_unconstrained.cpp:10-20]().

### Algorithm and Data Flow
The `elim_unconstrained` class maintains a representation of terms as nodes in a graph with reference counts [src/ast/simplifiers/elim_unconstrained.cpp:23-34]().
*   **Invertibility**: It uses an `expr_inverter` to determine if a function application $f(x, \dots) = y$ can be inverted to solve for $x$ [src/ast/converters/expr_inverter.cpp:27-148]().
*   **Heap-based Processing**: Eligible variables are stored in a heap (`m_heap`) ordered by reference count. Variables with a reference count of 1 are checked for invertibility against their parent term [src/ast/simplifiers/elim_unconstrained.cpp:139-150]().
*   **Modular Inversion**: The `expr_inverter` handles standard boolean operators (NOT, AND, OR, ITE) and arithmetic operations (ADD, MUL) [src/ast/converters/expr_inverter.cpp:149-240]().

### Natural Language to Code Mapping: Inversion

| Logic Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Unconstrained Variable** | `is_uninterp_const(e) && !m_fmls.frozen(e)` | [src/ast/simplifiers/elim_unconstrained.cpp:123-125]() |
| **Inversion Logic** | `basic_expr_inverter::operator()` | [src/ast/converters/expr_inverter.cpp:87-140]() |
| **Arithmetic Inversion** | `arith_expr_inverter::process_add` | [src/ast/converters/expr_inverter.cpp:181-210]() |
| **Heap Management** | `m_heap.erase_min()` | [src/ast/simplifiers/elim_unconstrained.cpp:142-143]() |

Sources: [src/ast/simplifiers/elim_unconstrained.cpp:122-196](), [src/ast/converters/expr_inverter.cpp:27-240]()

---

## EUF Completion (`euf::completion`)

The `euf::completion` class performs ground equality saturation and E-matching to transform expressions into a canonical normal form [src/ast/simplifiers/euf_completion.h:10-18]().

### Components
*   **E-Graph Integration**: It maintains an internal `egraph` (`m_egraph`) to compute the congruence closure of the current set of formulas [src/ast/simplifiers/euf_completion.cpp:67-75]().
*   **Canonicalization**: It maps every term to the "simplest" representative in its equivalence class, effectively performing rewriting modulo equalities [src/ast/simplifiers/euf_completion.cpp:19-35]().
*   **Conditional Rules**: Supports conditional saturation where `conditional_rule` objects are triggered when the body is merged with `True` in the E-graph [src/ast/simplifiers/euf_completion.cpp:38-44]().
*   **Higher-Order Matching**: Utilizes `ho_matcher` for matching patterns during saturation, supporting second and higher-order matching goals [src/ast/euf/ho_matcher.cpp:10-25]().
*   **MAM (Matching Abstract Machine)**: Uses the `mam` class for efficient E-matching on quantified axioms during the simplification process [src/ast/simplifiers/euf_completion.cpp:68-95]().

Sources: [src/ast/simplifiers/euf_completion.h:104-180](), [src/ast/simplifiers/euf_completion.cpp:63-141](), [src/ast/euf/ho_matcher.cpp:10-43]()

---

## Simplifier Solver Adapter

The `simplifier_solver` acts as a wrapper that integrates the simplification pipeline into Z3's solver interface. It ensures that preprocessing steps are applied before the core SMT engine is invoked.

### Pipeline Orchestration
```mermaid
sequenceDiagram
    participant S as "simplifier_solver"
    participant P as "dependent_expr_simplifier"
    participant DES as "dependent_expr_state"
    participant MRT as "model_reconstruction_trail"

    S->>P: reduce()
    activate P
    P->>DES: get_expressions()
    P->>P: apply solve_eqs
    P->>MRT: push_subst(x, t)
    P->>P: apply elim_unconstrained
    P->>P: apply euf::completion
    P->>DES: update_expressions()
    deactivate P
    S->>S: internal_solver::check_sat()
```
Sources: [src/solver/simplifier_solver.cpp:1-50](), [src/ast/simplifiers/dependent_expr_state.h:196-200]()

### Macro Utilities
The pipeline often utilizes `macro_util` to identify potential definitions within formulas.
*   **Macro Head Detection**: `is_macro_head` checks if a term is an uninterpreted function applied to distinct variables [src/ast/macros/macro_util.cpp:139-158]().
*   **Simple Macros**: `is_left_simple_macro` and `is_right_simple_macro` identify equations that can be treated as direct definitions [src/ast/macros/macro_util.cpp:177-237]().

Sources: [src/ast/macros/macro_util.cpp:139-237](), [src/ast/macros/macro_manager.cpp:116-153]()

---

# Page: Stochastic Local Search (SLS)

# Stochastic Local Search (SLS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/simplifiers/bv_bounds_simplifier.cpp](src/ast/simplifiers/bv_bounds_simplifier.cpp)
- [src/ast/sls/sat_ddfw.cpp](src/ast/sls/sat_ddfw.cpp)
- [src/ast/sls/sat_ddfw.h](src/ast/sls/sat_ddfw.h)
- [src/ast/sls/sls_arith_base.cpp](src/ast/sls/sls_arith_base.cpp)
- [src/ast/sls/sls_arith_base.h](src/ast/sls/sls_arith_base.h)
- [src/ast/sls/sls_arith_clausal.cpp](src/ast/sls/sls_arith_clausal.cpp)
- [src/ast/sls/sls_arith_clausal.h](src/ast/sls/sls_arith_clausal.h)
- [src/ast/sls/sls_arith_lookahead.cpp](src/ast/sls/sls_arith_lookahead.cpp)
- [src/ast/sls/sls_arith_lookahead.h](src/ast/sls/sls_arith_lookahead.h)
- [src/ast/sls/sls_arith_plugin.h](src/ast/sls/sls_arith_plugin.h)
- [src/ast/sls/sls_array_plugin.cpp](src/ast/sls/sls_array_plugin.cpp)
- [src/ast/sls/sls_array_plugin.h](src/ast/sls/sls_array_plugin.h)
- [src/ast/sls/sls_basic_plugin.cpp](src/ast/sls/sls_basic_plugin.cpp)
- [src/ast/sls/sls_basic_plugin.h](src/ast/sls/sls_basic_plugin.h)
- [src/ast/sls/sls_bv_engine.cpp](src/ast/sls/sls_bv_engine.cpp)
- [src/ast/sls/sls_bv_eval.cpp](src/ast/sls/sls_bv_eval.cpp)
- [src/ast/sls/sls_bv_eval.h](src/ast/sls/sls_bv_eval.h)
- [src/ast/sls/sls_bv_evaluator.h](src/ast/sls/sls_bv_evaluator.h)
- [src/ast/sls/sls_bv_fixed.cpp](src/ast/sls/sls_bv_fixed.cpp)
- [src/ast/sls/sls_bv_lookahead.cpp](src/ast/sls/sls_bv_lookahead.cpp)
- [src/ast/sls/sls_bv_lookahead.h](src/ast/sls/sls_bv_lookahead.h)
- [src/ast/sls/sls_bv_plugin.cpp](src/ast/sls/sls_bv_plugin.cpp)
- [src/ast/sls/sls_bv_plugin.h](src/ast/sls/sls_bv_plugin.h)
- [src/ast/sls/sls_bv_terms.cpp](src/ast/sls/sls_bv_terms.cpp)
- [src/ast/sls/sls_bv_terms.h](src/ast/sls/sls_bv_terms.h)
- [src/ast/sls/sls_bv_valuation.cpp](src/ast/sls/sls_bv_valuation.cpp)
- [src/ast/sls/sls_bv_valuation.h](src/ast/sls/sls_bv_valuation.h)
- [src/ast/sls/sls_context.cpp](src/ast/sls/sls_context.cpp)
- [src/ast/sls/sls_context.h](src/ast/sls/sls_context.h)
- [src/ast/sls/sls_datatype_plugin.cpp](src/ast/sls/sls_datatype_plugin.cpp)
- [src/ast/sls/sls_datatype_plugin.h](src/ast/sls/sls_datatype_plugin.h)
- [src/ast/sls/sls_euf_plugin.cpp](src/ast/sls/sls_euf_plugin.cpp)
- [src/ast/sls/sls_euf_plugin.h](src/ast/sls/sls_euf_plugin.h)
- [src/ast/sls/sls_seq_plugin.cpp](src/ast/sls/sls_seq_plugin.cpp)
- [src/ast/sls/sls_seq_plugin.h](src/ast/sls/sls_seq_plugin.h)
- [src/ast/sls/sls_smt_plugin.cpp](src/ast/sls/sls_smt_plugin.cpp)
- [src/ast/sls/sls_smt_plugin.h](src/ast/sls/sls_smt_plugin.h)
- [src/ast/sls/sls_smt_solver.cpp](src/ast/sls/sls_smt_solver.cpp)
- [src/math/simplex/network_flow.h](src/math/simplex/network_flow.h)
- [src/math/simplex/network_flow_def.h](src/math/simplex/network_flow_def.h)
- [src/params/sls_params.pyg](src/params/sls_params.pyg)
- [src/sat/smt/sls_solver.cpp](src/sat/smt/sls_solver.cpp)
- [src/sat/smt/sls_solver.h](src/sat/smt/sls_solver.h)
- [src/smt/theory_sls.cpp](src/smt/theory_sls.cpp)
- [src/smt/theory_sls.h](src/smt/theory_sls.h)
- [src/tactic/portfolio/CMakeLists.txt](src/tactic/portfolio/CMakeLists.txt)
- [src/tactic/portfolio/default_tactic.cpp](src/tactic/portfolio/default_tactic.cpp)
- [src/tactic/portfolio/smt_strategic_solver.cpp](src/tactic/portfolio/smt_strategic_solver.cpp)
- [src/tactic/portfolio/solver_subsumption_tactic.cpp](src/tactic/portfolio/solver_subsumption_tactic.cpp)
- [src/tactic/portfolio/solver_subsumption_tactic.h](src/tactic/portfolio/solver_subsumption_tactic.h)
- [src/tactic/sls/sls_tactic.cpp](src/tactic/sls/sls_tactic.cpp)
- [src/tactic/smtlogics/CMakeLists.txt](src/tactic/smtlogics/CMakeLists.txt)
- [src/tactic/smtlogics/qfbv_tactic.cpp](src/tactic/smtlogics/qfbv_tactic.cpp)
- [src/tactic/smtlogics/qfbv_tactic.h](src/tactic/smtlogics/qfbv_tactic.h)
- [src/tactic/smtlogics/qfuf_tactic.cpp](src/tactic/smtlogics/qfuf_tactic.cpp)
- [src/tactic/ufbv/ufbv_tactic.cpp](src/tactic/ufbv/ufbv_tactic.cpp)
- [src/tactic/ufbv/ufbv_tactic.h](src/tactic/ufbv/ufbv_tactic.h)
- [src/test/sls_test.cpp](src/test/sls_test.cpp)

</details>



Stochastic Local Search (SLS) in Z3 provides a non-systematic approach to solving SMT formulas, primarily targeting bit-vectors (QF_BV), arithmetic (QF_NIA/LIA), and strings. Unlike CDCL-based engines, SLS moves through a space of complete assignments by iteratively flipping variable values to minimize a cost function (distance to satisfaction). Z3 implements several state-of-the-art SLS algorithms, including the **DDFW** (Divide and Distribute Fixed Weights) algorithm for Boolean structures and specialized plugins for theory reasoning.

## Architecture and Plugin System

The SLS framework is centered around a `sls::context` which orchestrates various theory plugins. This architecture allows Z3 to combine Boolean local search with theory-specific heuristics.

### Core Components
*   **`sls::context`**: The main coordinator that manages subterms, truth assignments, and the main search loop [src/ast/sls/sls_context.h:20-50]().
*   **`sls::plugin`**: An abstract base class for theory-specific SLS logic (e.g., `bv_plugin`, `arith_base`, `seq_plugin`) [src/ast/sls/sls_context.h:114-118]().
*   **`sat::ddfw`**: Implements the "Divide and Distribute Fixed Weights" algorithm, which manages clause weights and selects Boolean variables to flip [src/ast/sls/sat_ddfw.h:25-40]().

### System Architecture Diagram
The following diagram illustrates how the SLS context interacts with theory plugins and the Boolean DDFW core.

```mermaid
graph TD
    subgraph "SLS Engine Core"
        SLS_CTX["sls::context"]
        DDFW["sat::ddfw (Boolean Core)"]
    end

    subgraph "Theory Plugins (sls::plugin)"
        BV_PLUG["bv_plugin / bv_eval"]
        ARITH_PLUG["arith_base"]
        SEQ_PLUG["seq_plugin"]
    end

    SLS_CTX -->|Manages| DDFW
    SLS_CTX -->|Orchestrates| BV_PLUG
    SLS_CTX -->|Orchestrates| ARITH_PLUG
    SLS_CTX -->|Orchestrates| SEQ_PLUG

    BV_PLUG -.->|Cost/Repair| SLS_CTX
    ARITH_PLUG -.->|Distance to True| SLS_CTX
    SEQ_PLUG -.->|Edit Distance| SLS_CTX
```
Sources: [src/ast/sls/sls_context.h:20-118](), [src/ast/sls/sat_ddfw.h:25-40](), [src/ast/sls/sls_arith_base.h:36-40]()

---

## Bit-Vector SLS (bv_sls)

The bit-vector SLS engine uses a sophisticated evaluation and lookahead mechanism. It is often invoked via the `qfbv_tactic` [src/tactic/smtlogics/qfbv_tactic.cpp:126-132]() or the standalone `sls` tactic [src/tactic/sls/sls_tactic.cpp:135-145]().

### Key Classes
*   **`bv_eval`**: Responsible for bit-precise evaluation of BV expressions [src/ast/sls/sls_bv_eval.h:35-50]().
*   **`bv_lookahead`**: Implements a lookahead solver that periodically attempts moves (flip, add1, sub1) to reduce the cost of false literals [src/ast/sls/sls_bv_lookahead.h:26-50]().
*   **`bv_valuation`**: Stores the current bit-vector values and provides utilities for random variants [src/ast/sls/sls_bv_valuation.h:25-45]().

### Search Heuristics
The `bv_lookahead::search` loop follows these steps [src/ast/sls/bv_lookahead.cpp:53-89]():
1.  **Candidate Selection**: Selects variables involved in false assertions using `get_candidate_uninterp()`, which can use a UCB (Upper Confidence Bound) strategy [src/ast/sls/sls_bv_lookahead.cpp:197-218]().
2.  **Random Walk**: With probability `wp`, it applies random moves (flip, add1, sub1) via `apply_random_move` [src/ast/sls/sls_bv_lookahead.cpp:161-191]().
3.  **Guided Moves**: Greedily applies updates that reduce the weighted cost of false literals via `apply_guided_move` [src/ast/sls/sls_bv_lookahead.cpp:125-134]().
4.  **Random Update**: If no progress is made, it applies a random update to a variable [src/ast/sls/sls_bv_lookahead.cpp:139-155]().

Sources: [src/ast/sls/sls_bv_lookahead.cpp:53-218](), [src/ast/sls/sls_bv_eval.h:35-50](), [src/ast/sls/sls_bv_valuation.h:25-45]()

---

## Arithmetic SLS

Arithmetic local search handles both linear and non-linear constraints (LIA/NIA). It is implemented in `sls::arith_base` and supports two main search modes: Clausal and Lookahead.

### Distance to True (DTT)
The core of arithmetic SLS is the `dtt` function, which calculates how "far" an inequality is from being satisfied [src/ast/sls/sls_arith_base.cpp:111-144]().
*   **LE (<=)**: If `args + coeff > 0`, the distance is `args + coeff` [src/ast/sls/sls_arith_base.cpp:119-121]().
*   **EQ (==)**: If `args + coeff != 0`, the distance is `1` [src/ast/sls/sls_arith_base.cpp:128-130]().

### Clausal Search (`sls_arith_clausal`)
This mode reuses the `DDFW` logic for Boolean structure while performing theory moves on arithmetic variables [src/ast/sls/sls_arith_clausal.cpp:38-85]().
*   **Boolean Mode**: Flips Boolean variables using `ctx.bool_flip()` [src/ast/sls/sls_arith_clausal.cpp:63]().
*   **Arithmetic Mode**: Moves arithmetic variables using `move_arith_variable()`, which identifies "critical moves" based on quadratic and linear solving [src/ast/sls/sls_arith_clausal.cpp:92-122]().

### Implementation Mapping
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Quadratic Solving** | `find_quadratic_moves` | [src/ast/sls/sls_arith_base.cpp:217-234]() |
| **Variable Info** | `var_info` | [src/ast/sls/sls_arith_base.h:101-178]() |
| **Search Dispatch** | `arith_clausal::search` | [src/ast/sls/sls_arith_clausal.cpp:38-89]() |

Sources: [src/ast/sls/sls_arith_base.cpp:111-234](), [src/ast/sls/sls_arith_clausal.cpp:38-122](), [src/ast/sls/sls_arith_base.h:36-178]()

---

## Sequence and String SLS

The `seq_plugin` handles string constraints and regular expressions using edit-distance heuristics [src/ast/sls/sls_seq_plugin.h:27-50]().

### Repair Strategies
*   **`repair_down_str_eq`**: Attempts to satisfy string equalities by unifying prefixes or calculating edit distances [src/ast/sls/sls_seq_plugin.cpp:83-87]().
*   **Regex Repair (`repair_down_in_re`)**: For constraints like `x in R`, the solver samples strings from the regex `R` that are close to the current value of `x` [src/ast/sls/sls_seq_plugin.cpp:18-48]().
*   **Length Coherence**: Ensures that `str.len(x)` is consistent with the actual length of the string assigned to `x`. If inconsistent, it updates either the length or the string value [src/ast/sls/sls_seq_plugin.cpp:154-177]().

### Edit Distance Updates
The plugin calculates edit distances between string instances and generates updates (add, delete, copy) to reconcile differences [src/ast/sls/sls_seq_plugin.h:106-135]().

Sources: [src/ast/sls/sls_seq_plugin.cpp:10-180](), [src/ast/sls/sls_seq_plugin.h:27-190]()

---

## Integration and Tactic Flow

Z3 integrates SLS as a "theory plugin" within the main SMT solver or as a sub-solver in the SAT engine. The `sls_tactic` provides a bridge to the AST manager and goal structures.

### SLS Tactic Flow
The `sls_tactic` runs the engine on a goal and, if successful, converts the SLS assignment into a Z3 model.

```mermaid
sequenceDiagram
    participant T as sls_tactic
    participant E as sls_engine
    participant C as sls::context
    participant P as sls::plugin

    T->>E: assert_expr(goal) [src/tactic/sls/sls_tactic.cpp:173]
    E->>C: register_term(expr)
    C->>P: register_term(expr)
    T->>E: operator() [src/tactic/sls/sls_tactic.cpp:175]
    loop Search
        E->>C: propagate()
        C->>P: repair_down()
        P-->>C: updated_values
    end
    E-->>T: l_true (SAT) [src/tactic/sls/sls_tactic.cpp:177]
    T->>E: get_model() [src/tactic/sls/sls_tactic.cpp:188]
    E-->>T: model_ref
```

### Literal Propagation
When SLS finds a satisfying assignment for a theory literal, it notifies the context via `ctx.new_value_eh(e)` to update the Boolean state [src/ast/sls/sls_seq_plugin.cpp:122-131]().

Sources: [src/tactic/sls/sls_tactic.cpp:135-223](), [src/ast/sls/sls_seq_plugin.cpp:122-131](), [src/ast/sls/sls_context.h:20-118]()

---

# Page: Quantifier Reasoning and Model-Based Projection

# Quantifier Reasoning and Model-Based Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/euf/euf_mam.cpp](src/ast/euf/euf_mam.cpp)
- [src/ast/euf/euf_mam.h](src/ast/euf/euf_mam.h)
- [src/ast/rewriter/term_enumeration.cpp](src/ast/rewriter/term_enumeration.cpp)
- [src/ast/rewriter/term_enumeration.h](src/ast/rewriter/term_enumeration.h)
- [src/model/model_macro_solver.cpp](src/model/model_macro_solver.cpp)
- [src/sat/smt/q_clause.cpp](src/sat/smt/q_clause.cpp)
- [src/sat/smt/q_clause.h](src/sat/smt/q_clause.h)
- [src/sat/smt/q_ematch.cpp](src/sat/smt/q_ematch.cpp)
- [src/sat/smt/q_ematch.h](src/sat/smt/q_ematch.h)
- [src/sat/smt/q_eval.cpp](src/sat/smt/q_eval.cpp)
- [src/sat/smt/q_eval.h](src/sat/smt/q_eval.h)
- [src/sat/smt/q_mbi.cpp](src/sat/smt/q_mbi.cpp)
- [src/sat/smt/q_mbi.h](src/sat/smt/q_mbi.h)
- [src/sat/smt/q_queue.cpp](src/sat/smt/q_queue.cpp)
- [src/sat/smt/q_solver.cpp](src/sat/smt/q_solver.cpp)
- [src/sat/smt/q_solver.h](src/sat/smt/q_solver.h)
- [src/smt/fingerprints.cpp](src/smt/fingerprints.cpp)
- [src/smt/fingerprints.h](src/smt/fingerprints.h)
- [src/smt/mam.cpp](src/smt/mam.cpp)
- [src/smt/qi_queue.cpp](src/smt/qi_queue.cpp)
- [src/smt/smt_case_split_queue.cpp](src/smt/smt_case_split_queue.cpp)
- [src/smt/smt_case_split_queue.h](src/smt/smt_case_split_queue.h)
- [src/smt/smt_enode.cpp](src/smt/smt_enode.cpp)
- [src/smt/smt_enode.h](src/smt/smt_enode.h)
- [src/smt/smt_model_checker.cpp](src/smt/smt_model_checker.cpp)
- [src/smt/smt_model_checker.h](src/smt/smt_model_checker.h)
- [src/smt/smt_model_finder.cpp](src/smt/smt_model_finder.cpp)
- [src/smt/smt_model_finder.h](src/smt/smt_model_finder.h)
- [src/smt/smt_quantifier.cpp](src/smt/smt_quantifier.cpp)
- [src/smt/smt_quantifier.h](src/smt/smt_quantifier.h)
- [src/test/deep_api_bugs.cpp](src/test/deep_api_bugs.cpp)
- [src/test/term_enumeration.cpp](src/test/term_enumeration.cpp)

</details>



Z3 provides a comprehensive suite of engines for reasoning about first-order logic quantifiers. These range from heuristic instantiation methods like E-matching to complete procedures for specific fragments via Model-Based Quantifier Instantiation (MBQI) and Quantifier Elimination (QE).

## Architecture Overview

Quantifier reasoning is distributed across several subsystems depending on the solver engine being used: the legacy SMT solver (`smt::context`) or the new SAT/SMT engine (`euf::solver`). The high-level flow typically involves detecting universal quantifiers and attempting to find ground instances that constrain the search space or refute the current model.

### System Components and Code Entities
The following diagram maps the logical components of quantifier reasoning to their primary implementation classes in the Z3 codebase.

**Quantifier Reasoning Architecture**
```mermaid
graph TD
    subgraph "Quantifier Management"
        QS["q::solver [src/sat/smt/q_solver.cpp]"]
        QM["smt::quantifier_manager [src/smt/smt_quantifier.cpp]"]
    end

    subgraph "Instantiation Engines"
        EM["q::ematch [src/sat/smt/q_ematch.cpp]"]
        MBI["q::mbqi [src/sat/smt/q_mbi.cpp]"]
        MAM["euf::mam [src/smt/mam.cpp]"]
        QI["smt::qi_queue [src/smt/qi_queue.cpp]"]
    end

    subgraph "Model Checking & Projection"
        MC["smt::model_checker [src/smt/smt_model_checker.cpp]"]
        MF["smt::model_finder [src/smt/smt_model_finder.cpp]"]
        MBP["mbp::project_plugin [src/sat/smt/q_mbi.cpp]"]
    end

    QM --> MAM
    QM --> MC
    QM --> QI
    QS --> EM
    QS --> MBI
    MC --> MF
    MBI --> MBP
```
**Sources:** [src/sat/smt/q_solver.cpp:32-39](), [src/smt/smt_quantifier.cpp:129-148](), [src/sat/smt/q_mbi.cpp:34-46](), [src/smt/smt_model_checker.cpp:41-53]()

---

## E-Matching and Quantifier Instantiation

E-matching is a heuristic technique used to instantiate universal quantifiers by finding terms in the current E-graph that match the "patterns" (or triggers) associated with the quantifier.

- **Matching Abstract Machine (MAM):** Z3 uses a specialized virtual machine to efficiently find matches in the E-graph. It uses instructions like `BIND`, `CHECK`, and `YIELD` to navigate equivalence classes [src/smt/mam.cpp:112-121]().
- **Trigger Inference:** If patterns are not provided by the user, Z3 automatically infers them using `pattern_inference_rw` based on the structure of the quantifier body [src/sat/smt/q_ematch.h:77-78]().
- **Instantiation Queue:** Found matches are placed in a priority queue (`qi_queue`) and throttled based on a cost function involving "generations" to prevent "matching loops" that lead to infinite instantiations [src/smt/qi_queue.cpp:46-64](), [src/smt/smt_quantifier.cpp:131-133]().
- **SAT/SMT Integration:** The newer `q::ematch` plugin integrates with the `euf::solver` to handle quantifier instantiation within the CDCL(T) loop [src/sat/smt/q_ematch.cpp:52-80]().

For details, see [E-Matching and Quantifier Instantiation](#7.1).

**Sources:** [src/smt/mam.cpp:112-121](), [src/sat/smt/q_ematch.cpp:52-80](), [src/smt/smt_quantifier.cpp:129-148](), [src/smt/qi_queue.cpp:46-64]()

---

## Model-Based Quantifier Instantiation (MBQI)

MBQI is a more exhaustive approach than E-matching. When the solver finds a candidate model for the ground part of the formula, it uses a Model Checker to verify if the model satisfies the universal quantifiers.

- **Model Checking:** The `smt::model_checker` attempts to find a counter-example to a quantifier by asserting the negation of the quantifier body under the current model interpretation [src/smt/smt_model_checker.cpp:165-195]().
- **Instantiation Sets:** The `smt::mf::instantiation_set` manages the sets of terms used to build finite interpretations for quantifiers [src/smt/smt_model_finder.cpp:70-82]().
- **Counter-example Guided Refinement:** In the SAT/SMT engine, `q::mbqi` specializes the quantifier body and uses a sub-solver to find counter-examples. If one is found, it adds a new instance (lemma) to the main solver [src/sat/smt/q_mbi.cpp:48-83]().
- **Completeness:** For certain fragments, such as those with finite universes or specific arithmetic structures, MBQI provides a complete decision procedure.

For details, see [E-Matching and Quantifier Instantiation](#7.1).

**Sources:** [src/smt/smt_model_checker.cpp:165-195](), [src/sat/smt/q_mbi.cpp:48-83](), [src/smt/smt_model_finder.cpp:70-82]()

---

## Quantifier Elimination and Model-Based Projection

Quantifier Elimination (QE) transforms a formula with quantifiers into an equivalent quantifier-free formula. Model-Based Projection (MBP) is a specialized form of QE that computes a projection of a formula relative to a specific model.

### Subsystems and Plugins
The `q::mbqi` class utilizes various theory-specific projection plugins to eliminate variables while preserving satisfiability under the current model [src/sat/smt/q_mbi.cpp:34-46]().

| Theory | Implementation Class | File |
| :--- | :--- | :--- |
| Arithmetic | `mbp::arith_project_plugin` | [src/qe/mbp/mbp_arith.h]() |
| Arrays | `mbp::array_project_plugin` | [src/qe/mbp/mbp_arrays.h]() |
| Datatypes | `mbp::datatype_project_plugin` | [src/qe/mbp/mbp_datatypes.h]() |

### Projection Workflow
When a counter-example is found, Z3 uses MBP to generalize the counter-example into a lemma that rules out a larger class of invalid models.

**Projection Logic Flow**
```mermaid
graph LR
    subgraph "Input"
        F["Quantified Formula (q)"]
        M["Candidate Model (mdl)"]
    end

    subgraph "Processing [src/sat/smt/q_mbi.cpp]"
        MBQI_EXEC["mbqi::check_forall"]
        PROJ["solver_project"]
        PLUGINS["Theory Plugins (Arith, Array, DT)"]
    end

    subgraph "Output"
        INST["Instantiation Lemma"]
    end

    F --> MBQI_EXEC
    M --> MBQI_EXEC
    MBQI_EXEC --> PROJ
    PROJ <--> PLUGINS
    PROJ --> INST
```
**Sources:** [src/sat/smt/q_mbi.cpp:153-194](), [src/sat/smt/q_mbi.cpp:34-46](), [src/sat/smt/q_solver.cpp:122-141]()

For details, see [Quantifier Elimination and Model-Based Projection](#7.2).

---

## Quantifier Preprocessing and Flattening

Before instantiation, quantifiers often undergo transformation to simplify the reasoning task.

- **Flattening:** The `q::solver::flatten` method pulls quantifiers out and simplifies injective axioms to ensure the core engines work on a canonical representation [src/sat/smt/q_solver.cpp:179-206]().
- **Skolemization:** Existential quantifiers (or universal quantifiers under negation) are replaced by Skolem constants or functions using `q::solver::skolemize` [src/sat/smt/q_solver.cpp:143-148]().
- **NNF Transformation:** The `nnf` and `defined_names` classes are used to convert formulas to Negation Normal Form, which is a prerequisite for many quantifier reasoning tactics [src/sat/smt/q_ematch.cpp:147-162]().

**Sources:** [src/sat/smt/q_solver.cpp:143-206](), [src/sat/smt/q_ematch.cpp:147-162]()

---

# Page: E-Matching and Quantifier Instantiation

# E-Matching and Quantifier Instantiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/euf/euf_mam.cpp](src/ast/euf/euf_mam.cpp)
- [src/ast/euf/euf_mam.h](src/ast/euf/euf_mam.h)
- [src/ast/rewriter/term_enumeration.cpp](src/ast/rewriter/term_enumeration.cpp)
- [src/ast/rewriter/term_enumeration.h](src/ast/rewriter/term_enumeration.h)
- [src/model/model_macro_solver.cpp](src/model/model_macro_solver.cpp)
- [src/sat/smt/q_clause.cpp](src/sat/smt/q_clause.cpp)
- [src/sat/smt/q_clause.h](src/sat/smt/q_clause.h)
- [src/sat/smt/q_ematch.cpp](src/sat/smt/q_ematch.cpp)
- [src/sat/smt/q_ematch.h](src/sat/smt/q_ematch.h)
- [src/sat/smt/q_eval.cpp](src/sat/smt/q_eval.cpp)
- [src/sat/smt/q_eval.h](src/sat/smt/q_eval.h)
- [src/sat/smt/q_mbi.cpp](src/sat/smt/q_mbi.cpp)
- [src/sat/smt/q_mbi.h](src/sat/smt/q_mbi.h)
- [src/sat/smt/q_queue.cpp](src/sat/smt/q_queue.cpp)
- [src/sat/smt/q_solver.cpp](src/sat/smt/q_solver.cpp)
- [src/sat/smt/q_solver.h](src/sat/smt/q_solver.h)
- [src/smt/fingerprints.cpp](src/smt/fingerprints.cpp)
- [src/smt/fingerprints.h](src/smt/fingerprints.h)
- [src/smt/mam.cpp](src/smt/mam.cpp)
- [src/smt/qi_queue.cpp](src/smt/qi_queue.cpp)
- [src/smt/smt_case_split_queue.cpp](src/smt/smt_case_split_queue.cpp)
- [src/smt/smt_case_split_queue.h](src/smt/smt_case_split_queue.h)
- [src/smt/smt_enode.cpp](src/smt/smt_enode.cpp)
- [src/smt/smt_enode.h](src/smt/smt_enode.h)
- [src/smt/smt_model_checker.cpp](src/smt/smt_model_checker.cpp)
- [src/smt/smt_model_checker.h](src/smt/smt_model_checker.h)
- [src/smt/smt_model_finder.cpp](src/smt/smt_model_finder.cpp)
- [src/smt/smt_model_finder.h](src/smt/smt_model_finder.h)
- [src/smt/smt_quantifier.cpp](src/smt/smt_quantifier.cpp)
- [src/smt/smt_quantifier.h](src/smt/smt_quantifier.h)
- [src/test/deep_api_bugs.cpp](src/test/deep_api_bugs.cpp)
- [src/test/term_enumeration.cpp](src/test/term_enumeration.cpp)

</details>



This page documents the architectural components responsible for quantifier reasoning in Z3. It covers the E-matching engine, model-based quantifier instantiation (MBQI), and the integration of these techniques into both the legacy SMT engine and the new SAT/SMT (EUF-based) solver.

## Architectural Overview

Z3 employs two primary engines for quantifier instantiation:
1.  **Legacy SMT Engine**: Uses `smt::quantifier_manager` to coordinate E-matching via the Matching Abstract Machine (MAM) and model checking via `smt::model_checker`.
2.  **New SAT/SMT Engine**: Uses `q::solver`, which orchestrates `q::ematch` (E-matching) and `q::mbqi` (Model-Based Quantifier Instantiation).

### Component Interaction Diagram

The following diagram illustrates how the quantifier solver interacts with the core EUF (Equality and Uninterpreted Functions) solver and the E-matching machinery.

**Title: Quantifier Solver Component Interaction**
```mermaid
graph TD
    subgraph "SAT/SMT Engine (q namespace)"
        QS["q::solver"]
        EM["q::ematch"]
        MBQI["q::mbqi"]
        EVAL["q::eval"]
        MAM["euf::mam"]
        IQ["q::queue"]
    end

    subgraph "Core Solver"
        EUF["euf::solver"]
        EGRAPH["euf::egraph"]
    end

    EUF -->|"asserted()"| QS
    QS -->|"check()"| EM
    QS -->|"check()"| MBQI
    EM -->|"on_binding()"| IQ
    EM -->|"calls"| MAM
    MAM -->|"notifies"| EM
    IQ -->|"evaluates"| EVAL
    EVAL -->|"queries"| EGRAPH
    IQ -->|"instantiate()"| QS
    QS -->|"add_clause()"| EUF
```
Sources: [src/sat/smt/q_solver.cpp:32-40](), [src/sat/smt/q_ematch.cpp:52-80](), [src/sat/smt/q_mbi.cpp:34-46](), [src/sat/smt/q_eval.cpp:34-37]()

---

## E-Matching and the Matching Abstract Machine (MAM)

E-matching is the process of finding substitutions for the variables of a quantified formula such that the resulting terms already exist in the E-graph (up to congruence).

### The MAM Execution Model
The `mam` (Matching Abstract Machine) implements a compiler-like approach to E-matching. Patterns are compiled into a sequence of instructions (opcodes) that are executed against the E-graph.

*   **Opcodes**: Includes `INIT`, `BIND`, `COMPARE`, `CHECK`, `FILTER`, and `YIELD`. [src/smt/mam.cpp:112-120]()
*   **Instruction Stream**: Patterns are converted into `instruction` objects. For example, `BINDN` handles n-ary applications, while `YIELD` signals a successful match. [src/smt/mam.cpp:133-140](), [src/smt/mam.cpp:228-233]()
*   **Joints**: The MAM uses `joint2` structures to represent depth-2 joints (e.g., `(f ... (g ... X ...) ...)`) during the execution of `CONTINUE` instructions. [src/smt/mam.cpp:183-188]()
*   **Incremental Matching**: The MAM reacts to E-graph changes. The `on_merge` function triggers new match attempts when two equivalence classes are merged. [src/sat/smt/q_ematch.cpp:193-211]()

### Data Flow in E-Matching
**Title: E-Matching Data Flow**
```mermaid
sequenceDiagram
    participant QS as q::solver
    participant EM as q::ematch
    participant MAM as euf::mam
    participant IQ as q::queue

    QS->>EM: add(quantifier)
    EM->>EM: clausify(q)
    EM->>MAM: add_pattern(pat)
    Note over MAM: Pattern Compilation
    MAM->>EM: on_binding(subst)
    EM->>IQ: insert(binding)
    Note over IQ: Cost-based Prioritization
    IQ->>QS: instantiate(clause, subst)
```
Sources: [src/sat/smt/q_ematch.cpp:143-162](), [src/sat/smt/q_ematch.cpp:152-157](), [src/sat/smt/q_solver.cpp:70-72](), [src/smt/mam.cpp:79-89]()

---

## Model-Based Quantifier Instantiation (MBQI)

MBQI is a complete technique for quantifier instantiation that uses a candidate model to find counterexamples.

### MBQI Loop in `q::mbqi`
The `mbqi::operator()` performs the following steps:
1.  **Model Retrieval**: Fetches the current model from the EUF solver using `ctx.save_model(m_model)`. [src/sat/smt/q_mbi.cpp:51]()
2.  **Check Quantifiers**: For each relevant universal quantifier, it calls `check_forall(q)`. [src/sat/smt/q_mbi.cpp:58]()
3.  **Counterexample Search**: It creates an auxiliary solver and asserts the negation of the quantifier's body, specialized with the current model's interpretation. [src/sat/smt/q_mbi.cpp:168-187]()
4.  **Projection**: If the auxiliary solver finds a counterexample, Z3 uses Model-Based Projection (MBP) via plugins like `mbp::arith_project_plugin` to generalize the counterexample into a new instantiation. [src/sat/smt/q_mbi.cpp:39-44](), [src/sat/smt/q_mbi.cpp:196-205]()

### Key Classes and Functions
| Class/Function | Role |
| :--- | :--- |
| `q::mbqi` | Main plugin for MBQI in the new solver. [src/sat/smt/q_mbi.cpp:34]() |
| `smt::model_checker` | Legacy model checker for quantifiers. [src/smt/smt_model_checker.cpp:41]() |
| `smt::model_finder` | Responsible for finding finite universes and managing instantiation sets. [src/smt/smt_model_finder.cpp:38]() |
| `instantiation_set` | Represents the $S_{k,j}$ sets in complete quantifier instantiation. [src/smt/smt_model_finder.cpp:70]() |
| `restrict_to_universe` | Constrains Skolem constants to the known universe of a sort. [src/sat/smt/q_mbi.cpp:90-111]() |

Sources: [src/sat/smt/q_mbi.cpp:34-83](), [src/smt/smt_model_finder.cpp:70-180](), [src/smt/smt_model_checker.cpp:165-195]()

---

## Quantifier Instantiation Queue (QI Queue)

Instantiations are not always added immediately to the solver. They are managed by a priority queue to prevent "matching loops" and control search depth.

### Cost and Generation
*   **Generation**: Every `enode` tracks its "generation"—the number of instantiation steps taken to create it. [src/smt/smt_enode.h:67]()
*   **Cost Function**: The `qi_queue` calculates a cost for each instantiation based on weight, generation, and number of instances. [src/smt/qi_queue.cpp:120-125]()
*   **Eager Threshold**: Instantiations with cost below `m_eager_cost_threshold` are added immediately; others are delayed. [src/smt/qi_queue.cpp:163-167]()

### Implementation Details
The `qi_queue` uses a parser to allow users to define custom cost functions via the `qi_cost` and `qi_new_gen` parameters. [src/smt/qi_queue.cpp:46-64]() The parser supports variables such as `cost`, `generation`, `weight`, and `instances`. [src/smt/qi_queue.cpp:67-97]()

---

## Solver Integration

### New SAT/SMT Solver (`q::solver`)
The `q::solver` is a `euf::th_solver` plugin. It handles:
*   **Skolemize**: Converts `exists` quantifiers (or negated `forall`) into ground terms using fresh constants. [src/sat/smt/q_solver.cpp:143-148]()
*   **Flatten**: Simplifies nested quantifiers and applies injection axioms via `simplify_inj_axiom`. [src/sat/smt/q_solver.cpp:179-206]()
*   **Internalize**: Connects quantifier expressions to boolean variables in the SAT core via `ctx.get_si().add_bool_var(e)`. [src/sat/smt/q_solver.cpp:165-173]()

### Legacy SMT Solver (`smt::quantifier_manager`)
In the legacy engine, the `quantifier_manager` acts as the central hub:
*   **Stat Management**: Tracks `quantifier_stat` for each quantifier (size, depth, instances) via `m_qstat_gen`. [src/smt/smt_quantifier.cpp:127-146]()
*   **Justification Logging**: Provides mechanisms to explain why an equivalence was established, including `EQUATION`, `AXIOM`, and `CONGRUENCE` steps. [src/smt/smt_quantifier.cpp:84-127]()
*   **Log Justification to Root**: Ensures all relevant proof steps for an `enode`'s equality to its root are logged. [src/smt/smt_quantifier.cpp:46-72]()

Sources: [src/smt/smt_quantifier.cpp:41-146](), [src/sat/smt/q_solver.cpp:143-206](), [src/smt/qi_queue.cpp:30-167](), [src/smt/smt_enode.h:61-105]()

---

# Page: Quantifier Elimination and Model-Based Projection

# Quantifier Elimination and Model-Based Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/pp.cpp](src/ast/pp.cpp)
- [src/ast/rewriter/bv_bounds.cpp](src/ast/rewriter/bv_bounds.cpp)
- [src/ast/sls/bvsls_opt_engine.cpp](src/ast/sls/bvsls_opt_engine.cpp)
- [src/ast/sls/bvsls_opt_engine.h](src/ast/sls/bvsls_opt_engine.h)
- [src/cmd_context/extra_cmds/dbg_cmds.cpp](src/cmd_context/extra_cmds/dbg_cmds.cpp)
- [src/math/polynomial/polynomial_cache.h](src/math/polynomial/polynomial_cache.h)
- [src/math/simplex/model_based_opt.cpp](src/math/simplex/model_based_opt.cpp)
- [src/math/simplex/model_based_opt.h](src/math/simplex/model_based_opt.h)
- [src/muz/rel/aig_exporter.cpp](src/muz/rel/aig_exporter.cpp)
- [src/muz/spacer/spacer_legacy_mbp.cpp](src/muz/spacer/spacer_legacy_mbp.cpp)
- [src/muz/spacer/spacer_legacy_mev.cpp](src/muz/spacer/spacer_legacy_mev.cpp)
- [src/muz/spacer/spacer_legacy_mev.h](src/muz/spacer/spacer_legacy_mev.h)
- [src/muz/spacer/spacer_mev_array.cpp](src/muz/spacer/spacer_mev_array.cpp)
- [src/muz/spacer/spacer_qe_project.cpp](src/muz/spacer/spacer_qe_project.cpp)
- [src/muz/spacer/spacer_qe_project.h](src/muz/spacer/spacer_qe_project.h)
- [src/nlsat/levelwise.cpp](src/nlsat/levelwise.cpp)
- [src/nlsat/levelwise.h](src/nlsat/levelwise.h)
- [src/nlsat/nlsat_common.cpp](src/nlsat/nlsat_common.cpp)
- [src/nlsat/nlsat_common.h](src/nlsat/nlsat_common.h)
- [src/nlsat/nlsat_evaluator.cpp](src/nlsat/nlsat_evaluator.cpp)
- [src/nlsat/nlsat_evaluator.h](src/nlsat/nlsat_evaluator.h)
- [src/nlsat/nlsat_explain.cpp](src/nlsat/nlsat_explain.cpp)
- [src/nlsat/nlsat_explain.h](src/nlsat/nlsat_explain.h)
- [src/nlsat/nlsat_interval_set.cpp](src/nlsat/nlsat_interval_set.cpp)
- [src/nlsat/nlsat_interval_set.h](src/nlsat/nlsat_interval_set.h)
- [src/nlsat/nlsat_params.pyg](src/nlsat/nlsat_params.pyg)
- [src/nlsat/nlsat_solver.cpp](src/nlsat/nlsat_solver.cpp)
- [src/nlsat/nlsat_solver.h](src/nlsat/nlsat_solver.h)
- [src/opt/opt_cmds.cpp](src/opt/opt_cmds.cpp)
- [src/qe/mbp/mbp_arith.cpp](src/qe/mbp/mbp_arith.cpp)
- [src/qe/mbp/mbp_arith.h](src/qe/mbp/mbp_arith.h)
- [src/qe/mbp/mbp_arrays.cpp](src/qe/mbp/mbp_arrays.cpp)
- [src/qe/mbp/mbp_arrays.h](src/qe/mbp/mbp_arrays.h)
- [src/qe/mbp/mbp_datatypes.cpp](src/qe/mbp/mbp_datatypes.cpp)
- [src/qe/mbp/mbp_datatypes.h](src/qe/mbp/mbp_datatypes.h)
- [src/qe/mbp/mbp_plugin.cpp](src/qe/mbp/mbp_plugin.cpp)
- [src/qe/mbp/mbp_plugin.h](src/qe/mbp/mbp_plugin.h)
- [src/qe/mbp/mbp_solve_plugin.cpp](src/qe/mbp/mbp_solve_plugin.cpp)
- [src/qe/qe.cpp](src/qe/qe.cpp)
- [src/qe/qe.h](src/qe/qe.h)
- [src/qe/qe_arith_plugin.cpp](src/qe/qe_arith_plugin.cpp)
- [src/qe/qe_mbi.cpp](src/qe/qe_mbi.cpp)
- [src/qe/qe_mbi.h](src/qe/qe_mbi.h)
- [src/qe/qe_mbp.cpp](src/qe/qe_mbp.cpp)
- [src/qe/qe_mbp.h](src/qe/qe_mbp.h)
- [src/qe/qsat.cpp](src/qe/qsat.cpp)
- [src/qe/qsat.h](src/qe/qsat.h)
- [src/sat/smt/fpa_solver.cpp](src/sat/smt/fpa_solver.cpp)
- [src/sat/smt/fpa_solver.h](src/sat/smt/fpa_solver.h)
- [src/sat/smt/q_model_fixer.cpp](src/sat/smt/q_model_fixer.cpp)
- [src/sat/smt/q_model_fixer.h](src/sat/smt/q_model_fixer.h)
- [src/test/api_datalog.cpp](src/test/api_datalog.cpp)
- [src/test/model_based_opt.cpp](src/test/model_based_opt.cpp)
- [src/test/nlsat.cpp](src/test/nlsat.cpp)
- [src/util/index_sort_with_mutations.h](src/util/index_sort_with_mutations.h)

</details>



This section documents Z3's infrastructure for Quantifier Elimination (QE) and Model-Based Projection (MBP). These components are critical for transforming formulas with quantifiers into equivalent quantifier-free forms and for generating interpolants or inductive invariants in solvers like SPACER.

## Quantifier Elimination Tactics

Z3 provides several specialized engines for quantifier elimination, ranging from lightweight syntactic transformations to heavy-weight semantic procedures for specific theories.

### qe_lite
`qe_lite` is a lightweight preprocessing tactic designed to eliminate variables that occur in "easy" positions (e.g., as part of an equality $x = t$ where $x$ does not occur in $t$). It performs cheap Fourier-Motzkin elimination and substitution before more expensive solvers are invoked [src/qe/qe_mbp.cpp:36-37]().

### nlqsat
The `nlqsat` engine implements a quantifier satisfiability solver specifically for non-linear real arithmetic (NRA) [src/qe/nlqsat.cpp:10-15](). It leverages the `nlsat` solver core to perform elimination via Cylindrical Algebraic Decomposition (CAD).

*   **Implementation**: It maps Z3 expressions to `nlsat` variables using `expr2var` [src/qe/nlqsat.cpp:88-89]().
*   **Workflow**: It abstracts atoms into Boolean variables and uses `nlsat::solver` to find satisfying assignments or generate explanations for unsat cores [src/nlsat/nlsat_solver.cpp:125-135]().
*   **Levelwise Projection**: The `nlsat::levelwise` module implements advanced CAD projection strategies, including spanning tree optimizations to reduce the number of polynomials produced [src/nlsat/levelwise.cpp:37-45]().

### qsat
`qsat` is a general-purpose Quantifier Satisfiability solver [src/qe/qsat.cpp:10-14](). It uses a propositional abstraction of the formula where atoms are replaced by Boolean variables.

*   **Predicate Abstraction**: The `pred_abs` class manages the mapping between original theory atoms and Boolean literals [src/qe/qsat.cpp:46-52]().
*   **Model-Based Instantiation**: It uses models to guide the selection of literals to include in the abstraction [src/qe/qsat.cpp:153-157]().

**Quantifier Elimination Flow**

```mermaid
graph TD
    subgraph "Input Space"
        F["Formula with Quantifiers"]
    end

    subgraph "Tactic Orchestration"
        QEL["qe_lite (Lightweight Elimination)"]
        QSAT["qsat (General QSAT)"]
        NLQSAT["nlqsat (Non-linear NRA)"]
    end

    subgraph "Core Engines"
        NLSAT["nlsat::solver"]
        SMT["smt::kernel"]
        MBP["Model-Based Projection"]
    end

    F --> QEL
    QEL --> QSAT
    QEL --> NLQSAT
    NLQSAT --> NLSAT
    QSAT --> SMT
    QSAT --> MBP
    NLQSAT --> MBP
```
**Sources:** [src/qe/qsat.cpp:38-40](), [src/qe/nlqsat.cpp:32-37](), [src/qe/qe_mbp.cpp:36-42](), [src/nlsat/nlsat_solver.cpp:83-112]()

---

## Model-Based Projection (MBP)

Model-Based Projection is a technique to eliminate a set of variables from a formula relative to a specific model. Given a formula $\phi(\vec{x}, \vec{y})$ and a model $M$, MBP computes a quantifier-free formula $\psi(\vec{y})$ such that $M \models \psi$ and $\psi \implies \exists \vec{x} . \phi$.

### Linear Arithmetic Projection (mbp_arith)
The arithmetic projection uses a model-based version of Loos-Weispfenning or Fourier-Motzkin elimination [src/qe/mbp/mbp_arith.cpp:10-14]().

*   **Key Class**: `arith_project_plugin` [src/qe/mbp/mbp_arith.h:22]().
*   **Mechanism**: It linearizes constraints relative to the model using `opt::model_based_opt` [src/qe/mbp/mbp_arith.cpp:59-64](). It converts rows of inequalities into definitions for the variables being eliminated using `def::from_row` [src/math/simplex/model_based_opt.cpp:47-50]().
*   **Linearization**: The `linearize` function extracts linear inequalities from literals by evaluating sub-expressions in the model [src/qe/mbp/mbp_arith.cpp:59-80]().

### Array Projection (mbp_arrays)
Handles the elimination of array variables by reducing array operations (select/store) based on model values [src/qe/mbp/mbp_arrays.cpp:24]().

*   **Read-over-Write**: The `rd_over_wr_rewriter` simplifies `select(store(a, i, v), j)` to $v$ if $M \models i=j$, or `select(a, j)` if $M \models i \neq j$ [src/qe/qe_mbp.cpp:49-53]().

### Datatype Projection (mbp_datatypes)
Eliminates variables of algebraic datatype sorts [src/qe/mbp/mbp_datatypes.cpp:23](). It uses the model to determine which constructor was used and replaces the variable with its corresponding accessors [src/qe/qe_mbp.cpp:99-105]().

**MBP Implementation Components**

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `mbproj` | [src/qe/qe_mbp.cpp:151]() | Main entry point for model-based projection. |
| `model_based_opt` | [src/math/simplex/model_based_opt.cpp:192]() | Core simplex-based engine for linear arithmetic projection. |
| `project_plugin` | [src/qe/mbp/mbp_plugin.h:28]() | Interface for theory-specific projection logic. |
| `rd_over_wr_rewriter` | [src/qe/qe_mbp.cpp:49]() | Specialized rewriter for array projection. |
| `def::substitute` | [src/math/simplex/model_based_opt.cpp:158]() | Substitutes a variable definition back into the row system. |

**Sources:** [src/qe/qe_mbp.cpp:151-160](), [src/qe/mbp/mbp_arith.cpp:22-30](), [src/math/simplex/model_based_opt.cpp:41-47](), [src/math/simplex/model_based_opt.h:42-86]()

---

## Interpolation and MBI Infrastructure

Z3 utilizes Model-Based Instantiation (MBI) for interpolation and quantifier reasoning in higher-level engines like SPACER.

### qe_mbi Interpolation
The `qe_mbi` module provides utilities for model-based interpolation [src/qe/qe_mbi.cpp:10-14](). It works by finding shared symbols between two formulas $A$ and $B$ and projecting $A$ onto those shared symbols [src/qe/qe_mbi.cpp:49-54]().

*   **Shared Symbols**: `mbi_plugin::set_shared` identifies `func_decl` objects that appear in both formulas [src/qe/qe_mbi.cpp:49-52]().
*   **Interpolant Validation**: `validate_interpolant` ensures the generated formula only contains symbols marked as shared [src/qe/qe_mbi.cpp:121-125]().

### Theory-Specific MBI
*   **prop_mbi_plugin**: Handles propositional interpolation by extracting literals from the solver's unsat core [src/qe/qe_mbi.cpp:131-135]().
*   **uflia_mbi**: Handles Uninterpreted Functions and Linear Integer Arithmetic [src/qe/qe_mbi.cpp:167-168](). It collects atoms from the formulas and uses a dual solver to check for contradictions [src/qe/qe_mbi.cpp:207-213]().

**Interpolation Logic Bridge**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        ITP["Interpolant (I)"]
        SH["Shared Symbols"]
    end

    subgraph "Code Entity Space"
        MBI["qe::mbi_plugin"]
        SET_SH["mbi_plugin::set_shared()"]
        VALID["mbi_plugin::validate_interpolant()"]
        CORE["solver::get_unsat_core()"]
    end

    ITP -- "Generated by" --> MBI
    SH -- "Computed by" --> SET_SH
    MBI -- "Uses" --> CORE
    VALID -- "Checks" --> ITP
```
**Sources:** [src/qe/qe_mbi.cpp:49-54](), [src/qe/qe_mbi.cpp:121-126](), [src/qe/qe_mbi.cpp:131-140](), [src/qe/qe_mbi.h:25-45]()

---

## Non-Linear Explain and Levelwise Projection

For non-linear real arithmetic, Z3 implements a sophisticated explanation mechanism to justify why a set of constraints is infeasible in a given model.

### nlsat_explain
The `nlsat::explain` functor implements the explanation procedure based on CAD [src/nlsat/nlsat_explain.cpp:6-14]().

*   **Projection**: It computes the projection of polynomials using PSC (Principal Subresultant Coefficient) chains [src/nlsat/nlsat_explain.cpp:138-143]().
*   **Core Construction**: It builds a set of literals that explain the conflict by collecting polynomials and performing levelwise projection [src/nlsat/nlsat_explain.cpp:148-162]().

### Levelwise Projection
The `levelwise` module provides an optimized projection engine that attempts to minimize the size of the resulting formula by selecting a subset of boundaries in the CAD cell [src/nlsat/levelwise.cpp:37-45]().

*   **Projection Modes**: It supports different modes such as `section_biggest_cell` and `sector_spanning_tree` [src/nlsat/levelwise.cpp:42-46]().
*   **Spanning Tree Optimization**: When many polynomials bound a cell, Z3 uses a spanning tree approach to select a minimal set of resultant/discriminant constraints [src/nlsat/levelwise.cpp:129-150]().

**Non-Linear System Entities**

```mermaid
graph TD
    subgraph "nlsat::solver"
        SLV["solver::imp"]
        EXP["nlsat::explain"]
        LW["nlsat::levelwise"]
    end

    subgraph "math/polynomial"
        PM["pmanager"]
        AM["anum_manager"]
        PSC["psc_chain"]
    end

    SLV -- "Calls" --> EXP
    EXP -- "Uses" --> LW
    LW -- "Manipulates" --> PM
    LW -- "Evaluates with" --> AM
    EXP -- "Computes" --> PSC
```
**Sources:** [src/nlsat/nlsat_explain.cpp:35-77](), [src/nlsat/levelwise.cpp:49-75](), [src/nlsat/nlsat_solver.cpp:83-112](), [src/nlsat/nlsat_params.pyg:2-30]()

---

# Page: Fixedpoint and Horn Clause Solving

# Fixedpoint and Horn Clause Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_datalog.cpp](src/api/api_datalog.cpp)
- [src/api/api_qe.cpp](src/api/api_qe.cpp)
- [src/math/polynomial/algebraic_params.pyg](src/math/polynomial/algebraic_params.pyg)
- [src/muz/base/dl_context.cpp](src/muz/base/dl_context.cpp)
- [src/muz/base/dl_context.h](src/muz/base/dl_context.h)
- [src/muz/base/fp_params.pyg](src/muz/base/fp_params.pyg)
- [src/muz/base/rule_properties.cpp](src/muz/base/rule_properties.cpp)
- [src/muz/base/rule_properties.h](src/muz/base/rule_properties.h)
- [src/muz/fp/dl_cmds.cpp](src/muz/fp/dl_cmds.cpp)
- [src/muz/fp/horn_tactic.cpp](src/muz/fp/horn_tactic.cpp)
- [src/muz/rel/dl_base.cpp](src/muz/rel/dl_base.cpp)
- [src/muz/rel/dl_base.h](src/muz/rel/dl_base.h)
- [src/muz/rel/dl_compiler.cpp](src/muz/rel/dl_compiler.cpp)
- [src/muz/rel/dl_compiler.h](src/muz/rel/dl_compiler.h)
- [src/muz/rel/dl_finite_product_relation.cpp](src/muz/rel/dl_finite_product_relation.cpp)
- [src/muz/rel/dl_instruction.cpp](src/muz/rel/dl_instruction.cpp)
- [src/muz/rel/dl_instruction.h](src/muz/rel/dl_instruction.h)
- [src/muz/rel/dl_relation_manager.cpp](src/muz/rel/dl_relation_manager.cpp)
- [src/muz/rel/dl_relation_manager.h](src/muz/rel/dl_relation_manager.h)
- [src/muz/rel/dl_table.cpp](src/muz/rel/dl_table.cpp)
- [src/muz/rel/dl_table.h](src/muz/rel/dl_table.h)
- [src/muz/rel/dl_table_relation.cpp](src/muz/rel/dl_table_relation.cpp)
- [src/muz/rel/dl_table_relation.h](src/muz/rel/dl_table_relation.h)
- [src/muz/rel/rel_context.cpp](src/muz/rel/rel_context.cpp)
- [src/muz/rel/rel_context.h](src/muz/rel/rel_context.h)
- [src/muz/spacer/spacer_context.cpp](src/muz/spacer/spacer_context.cpp)
- [src/muz/spacer/spacer_context.h](src/muz/spacer/spacer_context.h)
- [src/muz/spacer/spacer_generalizers.cpp](src/muz/spacer/spacer_generalizers.cpp)
- [src/muz/spacer/spacer_generalizers.h](src/muz/spacer/spacer_generalizers.h)
- [src/muz/spacer/spacer_pdr.cpp](src/muz/spacer/spacer_pdr.cpp)
- [src/muz/spacer/spacer_pdr.h](src/muz/spacer/spacer_pdr.h)
- [src/muz/spacer/spacer_quant_generalizer.cpp](src/muz/spacer/spacer_quant_generalizer.cpp)
- [src/muz/spacer/spacer_util.cpp](src/muz/spacer/spacer_util.cpp)
- [src/muz/spacer/spacer_util.h](src/muz/spacer/spacer_util.h)
- [src/solver/parallel_params.pyg](src/solver/parallel_params.pyg)

</details>



This section covers Z3's fixedpoint engine and its specialized solvers for Constrained Horn Clauses (CHC). The engine, primarily housed within the `muz` (mu-Z) directory, provides infrastructure for Datalog-style relational reasoning and modern property-directed reachability (PDR) algorithms.

## Overview

Z3's fixedpoint capabilities are centered around the `datalog::context` class, which manages rules, relations, and the transformation pipeline. It serves as the entry point for both traditional Datalog queries and complex CHC solving using the SPACER engine.

### System Architecture
The following diagram illustrates the relationship between the fixedpoint context, the rule management system, and the underlying solvers.

```mermaid
graph TD
    subgraph "Fixedpoint Infrastructure"
        DC["datalog::context"]
        RM["rule_manager"]
        RT["rule_transformer"]
        RS["rule_set"]
    end

    subgraph "Solving Engines"
        SPACER["spacer::context"]
        REL["rel_context_base"]
    end

    DC["datalog::context"] --> RM["rule_manager"]
    DC["datalog::context"] --> RT["rule_transformer"]
    RT["rule_transformer"] --> RS["rule_set"]
    DC["datalog::context"] --> SPACER["spacer::context"]
    DC["datalog::context"] --> REL["rel_context_base"]

    linkStyle 0,1,2,3,4 stroke-width:2px;
```
Sources: [src/muz/base/dl_context.h:132-201](), [src/muz/base/dl_rule.h:51-61](), [src/muz/spacer/spacer_context.h:43-58]()

## Datalog and Fixedpoint Engine

The Datalog engine provides the foundation for relational reasoning. It processes Horn clauses of the form `Head :- Body`, where the head is a predicate and the body consists of a conjunction of predicates and constraints.

*   **Context Management**: `datalog::context` coordinates the registration of predicates, addition of rules, and execution of queries [src/muz/base/dl_context.cpp:201-226](). It maintains a `trail_stack` for backtracking [src/muz/base/dl_context.h:177]().
*   **Rule Representation**: Rules are managed by `datalog::rule_manager` and stored in `datalog::rule_set` [src/muz/base/dl_context.h:173-184](). Properties of rules, such as monotonicity and sort checks, are analyzed by `rule_properties` [src/muz/base/rule_properties.cpp:29-32]().
*   **Transformations**: Before solving, rules undergo various transformations (e.g., slicing, inlining, and NNF conversion) handled by the `rule_transformer` [src/muz/base/dl_context.h:176]().
*   **Relation Backends**: For finite domains, Z3 uses specialized relation representations like `sparse_table`, `hashtable_table`, and `bitvector_table` [src/muz/rel/rel_context.cpp:107-109](). These are orchestrated by the `relation_manager` [src/muz/rel/dl_relation_manager.cpp:85-95]().
*   **Compilation**: The engine can compile rules into a custom instruction set for efficient execution [src/muz/rel/dl_compiler.cpp:39-51]().

For details, see [Datalog and Fixedpoint Engine](#8.1).

Sources: [src/muz/base/dl_context.cpp:201-226](), [src/muz/base/dl_context.h:173-184](), [src/muz/rel/rel_context.cpp:107-109](), [src/muz/rel/dl_compiler.cpp:39-51](), [src/muz/base/rule_properties.cpp:29-32]()

## SPACER: Property-Directed Reachability

SPACER is Z3's primary solver for Constrained Horn Clauses over infinite domains (e.g., Arithmetic, Arrays). It implements a variant of the Property-Directed Reachability (PDR) algorithm, also known as IC3.

### SPACER Search Context
The core of SPACER's search is the Proof Obligation (POB) system and Predicate Transformers.

```mermaid
graph LR
    subgraph "SPACER Search State"
        SC["spacer::context"]
        POB["spacer::pob"]
        PT["pred_transformer"]
        LEM["spacer::lemma"]
    end

    SC["spacer::context"] --> PT["pred_transformer"]
    PT["pred_transformer"] --> LEM["spacer::lemma"]
    SC["spacer::context"] --> POB["spacer::pob"]
    POB["spacer::pob"] --> PT["pred_transformer"]
```
Sources: [src/muz/spacer/spacer_context.h:58-70](), [src/muz/spacer/spacer_context.h:214-232]()

*   **spacer::context**: Orchestrates the PDR search, managing predicate transformers for each relation and maintaining the search queue [src/muz/spacer/spacer_context.cpp:49-57]().
*   **Proof Obligations (POBs)**: Represent reachability targets that SPACER attempts to block or prove reachable. They track levels, depths, and parent-child relationships in the search tree [src/muz/spacer/spacer_context.cpp:63-81]().
*   **Lemmas and Generalization**: When a state is found to be unreachable, SPACER generates a `lemma` [src/muz/spacer/spacer_context.h:121-148](). It uses generalizers like `lemma_quantifier_generalizer` to find candidates for existential abstraction [src/muz/spacer/spacer_quant_generalizer.cpp:132-136]().
*   **Model-Based Projection (MBP)**: Used to eliminate variables during the search, often utilizing theory-specific projection like `qe_project_spacer` [src/muz/spacer/spacer_util.cpp:166-180]().

For details, see [SPACER: Property-Directed Reachability](#8.2).

Sources: [src/muz/spacer/spacer_context.cpp:63-81](), [src/muz/spacer/spacer_context.h:121-148](), [src/muz/spacer/spacer_util.cpp:166-180](), [src/muz/spacer/spacer_quant_generalizer.cpp:132-136]()

## Interface and Commands

Fixedpoint solving is exposed via the SMT-LIB 2 interface through specialized commands and tactics.

| Command/Class | Role | File Reference |
| :--- | :--- | :--- |
| `(rule ...)` | Adds a Horn clause to the current context | [src/api/api_datalog.cpp:103-105]() |
| `(query ...)` | Initiates a search for a predicate's reachability | [src/muz/rel/rel_context.cpp:128-132]() |
| `horn_tactic` | A tactic that converts goals into Horn clauses for solving | [src/muz/fp/horn_tactic.cpp:34-48]() |
| `fp_params` | Parameters governing fixedpoint engine behavior | [src/muz/base/dl_context.h:166-170]() |
| `fixedpoint_context` | API-level wrapper for the datalog context | [src/api/api_datalog.cpp:40-47]() |

Sources: [src/api/api_datalog.cpp:40-105](), [src/muz/fp/horn_tactic.cpp:34-48](), [src/muz/base/dl_context.h:166-170](), [src/muz/rel/rel_context.cpp:128-132]()

---

# Page: Datalog and Fixedpoint Engine

# Datalog and Fixedpoint Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_datalog.cpp](src/api/api_datalog.cpp)
- [src/ast/rewriter/ast_counter.cpp](src/ast/rewriter/ast_counter.cpp)
- [src/ast/rewriter/ast_counter.h](src/ast/rewriter/ast_counter.h)
- [src/muz/base/bind_variables.cpp](src/muz/base/bind_variables.cpp)
- [src/muz/base/dl_context.cpp](src/muz/base/dl_context.cpp)
- [src/muz/base/dl_context.h](src/muz/base/dl_context.h)
- [src/muz/base/dl_rule.cpp](src/muz/base/dl_rule.cpp)
- [src/muz/base/dl_rule.h](src/muz/base/dl_rule.h)
- [src/muz/base/dl_rule_set.cpp](src/muz/base/dl_rule_set.cpp)
- [src/muz/base/dl_rule_set.h](src/muz/base/dl_rule_set.h)
- [src/muz/base/dl_util.cpp](src/muz/base/dl_util.cpp)
- [src/muz/base/dl_util.h](src/muz/base/dl_util.h)
- [src/muz/base/hnf.cpp](src/muz/base/hnf.cpp)
- [src/muz/base/rule_properties.cpp](src/muz/base/rule_properties.cpp)
- [src/muz/base/rule_properties.h](src/muz/base/rule_properties.h)
- [src/muz/bmc/dl_bmc_engine.cpp](src/muz/bmc/dl_bmc_engine.cpp)
- [src/muz/bmc/dl_bmc_engine.h](src/muz/bmc/dl_bmc_engine.h)
- [src/muz/clp/clp_context.cpp](src/muz/clp/clp_context.cpp)
- [src/muz/fp/dl_cmds.cpp](src/muz/fp/dl_cmds.cpp)
- [src/muz/fp/horn_tactic.cpp](src/muz/fp/horn_tactic.cpp)
- [src/muz/rel/check_relation.cpp](src/muz/rel/check_relation.cpp)
- [src/muz/rel/check_relation.h](src/muz/rel/check_relation.h)
- [src/muz/rel/dl_base.cpp](src/muz/rel/dl_base.cpp)
- [src/muz/rel/dl_base.h](src/muz/rel/dl_base.h)
- [src/muz/rel/dl_bound_relation.cpp](src/muz/rel/dl_bound_relation.cpp)
- [src/muz/rel/dl_compiler.cpp](src/muz/rel/dl_compiler.cpp)
- [src/muz/rel/dl_compiler.h](src/muz/rel/dl_compiler.h)
- [src/muz/rel/dl_finite_product_relation.cpp](src/muz/rel/dl_finite_product_relation.cpp)
- [src/muz/rel/dl_instruction.cpp](src/muz/rel/dl_instruction.cpp)
- [src/muz/rel/dl_instruction.h](src/muz/rel/dl_instruction.h)
- [src/muz/rel/dl_mk_explanations.cpp](src/muz/rel/dl_mk_explanations.cpp)
- [src/muz/rel/dl_mk_similarity_compressor.cpp](src/muz/rel/dl_mk_similarity_compressor.cpp)
- [src/muz/rel/dl_product_relation.cpp](src/muz/rel/dl_product_relation.cpp)
- [src/muz/rel/dl_relation_manager.cpp](src/muz/rel/dl_relation_manager.cpp)
- [src/muz/rel/dl_relation_manager.h](src/muz/rel/dl_relation_manager.h)
- [src/muz/rel/dl_sparse_table.cpp](src/muz/rel/dl_sparse_table.cpp)
- [src/muz/rel/dl_sparse_table.h](src/muz/rel/dl_sparse_table.h)
- [src/muz/rel/dl_table.cpp](src/muz/rel/dl_table.cpp)
- [src/muz/rel/dl_table.h](src/muz/rel/dl_table.h)
- [src/muz/rel/dl_table_relation.cpp](src/muz/rel/dl_table_relation.cpp)
- [src/muz/rel/dl_table_relation.h](src/muz/rel/dl_table_relation.h)
- [src/muz/rel/doc.cpp](src/muz/rel/doc.cpp)
- [src/muz/rel/doc.h](src/muz/rel/doc.h)
- [src/muz/rel/karr_relation.h](src/muz/rel/karr_relation.h)
- [src/muz/rel/rel_context.cpp](src/muz/rel/rel_context.cpp)
- [src/muz/rel/rel_context.h](src/muz/rel/rel_context.h)
- [src/muz/rel/udoc_relation.cpp](src/muz/rel/udoc_relation.cpp)
- [src/muz/rel/udoc_relation.h](src/muz/rel/udoc_relation.h)
- [src/muz/tab/tab_context.cpp](src/muz/tab/tab_context.cpp)
- [src/muz/transforms/dl_mk_karr_invariants.cpp](src/muz/transforms/dl_mk_karr_invariants.cpp)
- [src/muz/transforms/dl_mk_rule_inliner.cpp](src/muz/transforms/dl_mk_rule_inliner.cpp)
- [src/test/doc.cpp](src/test/doc.cpp)
- [src/test/parray.cpp](src/test/parray.cpp)
- [src/test/tbv.cpp](src/test/tbv.cpp)
- [src/test/udoc_relation.cpp](src/test/udoc_relation.cpp)
- [src/test/vector.cpp](src/test/vector.cpp)
- [src/util/approx_set.h](src/util/approx_set.h)

</details>



The Datalog and Fixedpoint engine in Z3 provides infrastructure for solving Horn clauses and fixedpoint queries. It supports multiple backends, including a relational engine for finite-domain Datalog and the SPACER PDR engine for infinite-domain Horn clauses.

## Fixedpoint Context (dl_context)

The `datalog::context` is the central orchestrator for the fixedpoint engine. It manages the lifecycle of Horn rules, predicate declarations, and the selection of the underlying solving engine.

### Core Components and Data Flow
The context maintains a `rule_set` of user-defined Horn clauses and applies a series of `rule_transformer` passes before handing them to an execution engine. It also manages `sort_domain` objects to map symbols and large integers to finite elements for the relational backends [src/muz/base/dl_context.cpp:43-64]().

| Class | Responsibility |
| :--- | :--- |
| `datalog::context` | Main entry point for adding rules, facts, and managing solving state [src/muz/base/dl_context.h:132-150](). |
| `datalog::rule_manager` | Handles creation, normalization, and variable management for Horn rules [src/muz/base/dl_rule.cpp:51-61](). |
| `datalog::rule_set` | A collection of rules, indexed by their head predicates for efficient retrieval [src/muz/base/dl_rule_set.h:130-150](). |
| `datalog::rel_context_base` | Abstract base for relational (Datalog) execution contexts [src/muz/base/dl_context.h:105-130](). |
| `datalog::engine_base` | Interface for different fixedpoint engines (e.g., Datalog, SPACER, BMC) [src/muz/base/dl_engine_base.h:20-40](). |

### Code Entity Map: Context and Rules
The following diagram shows how high-level Datalog concepts map to specific classes in `src/muz/base`.

```mermaid
graph TD
    subgraph "Datalog Logic"
        R["Horn Rule"]
        P["Predicate"]
        F["Fact"]
    end

    subgraph "Code Entity Space"
        RC["datalog::context"]
        RM["datalog::rule_manager"]
        RS["datalog::rule_set"]
        RD["datalog::rule"]
        FD["func_decl"]
    end

    RC -->|"manages"| RS
    RS -->|"contains"| RD
    RD -->|"created by"| RM
    P -->|"represented by"| FD
    R -->|"represented by"| RD
    F -->|"stored in"| RC
```
Sources: [src/muz/base/dl_context.h:132-225](), [src/muz/base/dl_context.cpp:201-230]()

## Rule Management and Properties

Rules are represented by the `datalog::rule` class. A rule consists of a head (an application) and a tail (a list of applications representing the body). The `rule_manager` provides methods like `mk_horn_rule` to parse expressions into internal rule structures [src/muz/base/dl_rule.cpp:185-230]().

### Rule Properties
The `rule_properties` class analyzes rule sets to determine if they are suitable for specific engines. It checks for:
- **Monotonicity**: Ensuring no negated predicates are used in the body [src/muz/base/rule_properties.cpp:46-49]().
- **Infinite Sorts**: Identifying if rules involve sorts like `Int` or `Real` that require infinite-domain solvers [src/muz/base/rule_properties.cpp:120-128]().
- **Quantifiers**: Detecting nested quantifiers within rule bodies [src/muz/base/rule_properties.cpp:64-72]().
- **Datatype Accessors**: Checking for constructors and accessors within rules [src/muz/base/rule_properties.cpp:212-230]().

### Transformation Pipeline
Before saturation, rules undergo transformations via `datalog::rule_transformer`. Common passes include:
- **Inlining**: Replacing predicate calls with their definitions via `rule_unifier` [src/muz/transforms/dl_mk_rule_inliner.cpp:70-87]().
- **Simplification**: Using `th_rewriter` to simplify interpreted expressions in the tail [src/muz/transforms/dl_mk_rule_inliner.cpp:136-139]().
- **Horn Tactic**: A tactic that normalizes formulas into Horn fragment for the engine [src/muz/fp/horn_tactic.cpp:137-172]().

Sources: [src/muz/base/dl_rule.h:100-150](), [src/muz/base/rule_properties.cpp:29-62](), [src/muz/transforms/dl_mk_rule_inliner.cpp:55-147](), [src/muz/fp/horn_tactic.cpp:34-52]()

## Relational Engine and Backends

The relational engine solves Datalog queries by representing predicates as relations and applying relational algebra operations (Join, Project, Union).

### Relational Algebra Compilation
The `datalog::compiler` transforms a set of rules into an `instruction_block`. These instructions are then executed by an `execution_context`.

| Instruction | Code Implementation |
| :--- | :--- |
| **Join** | `instruction::mk_join` [src/muz/rel/dl_compiler.cpp:53-60]() |
| **Project** | `instruction::mk_projection` [src/muz/rel/dl_compiler.cpp:117-125]() |
| **Union** | `instruction::mk_union` [src/muz/rel/dl_compiler.cpp:104-115]() |
| **Load** | `instruction::mk_load` [src/muz/rel/dl_compiler.cpp:39-51]() |
| **Filter** | `instruction::mk_filter_interpreted_and_project` [src/muz/rel/dl_compiler.cpp:77-87]() |

### Relation Backends
Z3 supports several relation implementations managed by `relation_manager`:
1. **Sparse Tables**: Efficient for relations with few populated entries [src/muz/rel/rel_context.cpp:107-110]().
2. **Bitvector Tables**: Used for small, dense finite domains [src/muz/rel/rel_context.cpp:109]().
3. **UDOC (Union of DOCs)**: Represents relations as a union of "Difference of Cubes", particularly useful for bit-vector constraints [src/muz/rel/udoc_relation.cpp:32-41]().

### UDOC Implementation
The `udoc_relation` uses a `doc_manager` to manage bit-vector cubes (`tbv`). It supports efficient `contains_fact` and `add_fact` operations by manipulating ternary bit-vectors (0, 1, or X/don't-care). The `fold_neg` function is used to simplify the representation by removing redundant negative cubes [src/muz/rel/doc.cpp:146-171]().

```mermaid
graph LR
    subgraph "Relational Backend"
        REL["udoc_relation"]
        DM["doc_manager"]
        TBV["tbv (Ternary Bit-Vector)"]
    end

    REL -->|"uses"| DM
    DM -->|"manages"| TBV
    TBV -->|"bits"| B["{0, 1, X}"]
```
Sources: [src/muz/rel/udoc_relation.cpp:68-84](), [src/muz/rel/doc.cpp:30-61](), [src/muz/rel/rel_context.cpp:93-120]()

## Fixedpoint Command Interface

The engine is exposed via the SMT-LIB2 `(declare-rel)`, `(rule)`, and `(query)` commands, as well as the Z3 C API.

### API Integration
The `api::fixedpoint_context` wraps the internal `datalog::context` for external language bindings. It implements `datalog::external_relation_context` to allow custom plugins [src/api/api_datalog.cpp:40-53]().

- **Rule Addition**: `Z3_fixedpoint_add_rule` maps to `fixedpoint_context::add_rule` [src/api/api_datalog.cpp:103-105]().
- **Querying**: Queries trigger the `saturate()` method of the selected engine [src/muz/rel/rel_context.cpp:128-132]().
- **Callback Mechanism**: Users can provide custom relation implementations via `reduce_app_callback_fptr` and `reduce_assign_callback_fptr` [src/api/api_datalog.cpp:70-101]().

### Saturation Loop
The `rel_context::saturate` method implements the core fixpoint iteration:
1. **Transform**: Apply rule transformations like magic sets or similarity compression [src/muz/rel/rel_context.cpp:150]().
2. **Compile**: Generate relational algebra instructions via `compiler::compile` [src/muz/rel/rel_context.cpp:170]().
3. **Execute**: Run instructions using `m_code.perform(m_ectx)` until no new facts are produced (saturation) or a timeout occurs [src/muz/rel/rel_context.cpp:180-185]().

Sources: [src/api/api_datalog.cpp:38-144](), [src/muz/rel/rel_context.cpp:133-200](), [src/muz/rel/dl_compiler.cpp:35-51]()

---

# Page: SPACER: Property-Directed Reachability

# SPACER: Property-Directed Reachability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_qe.cpp](src/api/api_qe.cpp)
- [src/ast/expr_abstract.cpp](src/ast/expr_abstract.cpp)
- [src/ast/expr_abstract.h](src/ast/expr_abstract.h)
- [src/math/polynomial/algebraic_params.pyg](src/math/polynomial/algebraic_params.pyg)
- [src/muz/base/fp_params.pyg](src/muz/base/fp_params.pyg)
- [src/muz/spacer/CMakeLists.txt](src/muz/spacer/CMakeLists.txt)
- [src/muz/spacer/spacer_context.cpp](src/muz/spacer/spacer_context.cpp)
- [src/muz/spacer/spacer_context.h](src/muz/spacer/spacer_context.h)
- [src/muz/spacer/spacer_generalizers.cpp](src/muz/spacer/spacer_generalizers.cpp)
- [src/muz/spacer/spacer_generalizers.h](src/muz/spacer/spacer_generalizers.h)
- [src/muz/spacer/spacer_iuc_proof.cpp](src/muz/spacer/spacer_iuc_proof.cpp)
- [src/muz/spacer/spacer_iuc_proof.h](src/muz/spacer/spacer_iuc_proof.h)
- [src/muz/spacer/spacer_legacy_frames.cpp](src/muz/spacer/spacer_legacy_frames.cpp)
- [src/muz/spacer/spacer_manager.cpp](src/muz/spacer/spacer_manager.cpp)
- [src/muz/spacer/spacer_manager.h](src/muz/spacer/spacer_manager.h)
- [src/muz/spacer/spacer_pdr.cpp](src/muz/spacer/spacer_pdr.cpp)
- [src/muz/spacer/spacer_pdr.h](src/muz/spacer/spacer_pdr.h)
- [src/muz/spacer/spacer_proof_utils.cpp](src/muz/spacer/spacer_proof_utils.cpp)
- [src/muz/spacer/spacer_proof_utils.h](src/muz/spacer/spacer_proof_utils.h)
- [src/muz/spacer/spacer_prop_solver.cpp](src/muz/spacer/spacer_prop_solver.cpp)
- [src/muz/spacer/spacer_prop_solver.h](src/muz/spacer/spacer_prop_solver.h)
- [src/muz/spacer/spacer_quant_generalizer.cpp](src/muz/spacer/spacer_quant_generalizer.cpp)
- [src/muz/spacer/spacer_sym_mux.cpp](src/muz/spacer/spacer_sym_mux.cpp)
- [src/muz/spacer/spacer_sym_mux.h](src/muz/spacer/spacer_sym_mux.h)
- [src/muz/spacer/spacer_unsat_core_learner.cpp](src/muz/spacer/spacer_unsat_core_learner.cpp)
- [src/muz/spacer/spacer_unsat_core_learner.h](src/muz/spacer/spacer_unsat_core_learner.h)
- [src/muz/spacer/spacer_unsat_core_plugin.cpp](src/muz/spacer/spacer_unsat_core_plugin.cpp)
- [src/muz/spacer/spacer_unsat_core_plugin.h](src/muz/spacer/spacer_unsat_core_plugin.h)
- [src/muz/spacer/spacer_util.cpp](src/muz/spacer/spacer_util.cpp)
- [src/muz/spacer/spacer_util.h](src/muz/spacer/spacer_util.h)
- [src/solver/parallel_params.pyg](src/solver/parallel_params.pyg)
- [src/tactic/arith/pb2bv_tactic.h](src/tactic/arith/pb2bv_tactic.h)
- [src/tactic/arith/propagate_ineqs_tactic.h](src/tactic/arith/propagate_ineqs_tactic.h)
- [src/tactic/arith/purify_arith_tactic.h](src/tactic/arith/purify_arith_tactic.h)

</details>



SPACER is Z3's primary engine for solving Constrained Horn Clauses (CHC) and performing unbounded model checking. It is an extension of the Property-Directed Reachability (PDR) algorithm (also known as IC3) that supports non-linear Horn clauses and performs model-based interpolation. SPACER maintains a set of reached states and a set of property-preserving lemmas, structured in a frame-based architecture to prove or disprove reachability properties.

## Architecture and Core Context

The central coordinator for the SPACER engine is the `spacer::context` class. It manages the search for counterexamples, the propagation of lemmas, and the maintenance of predicate transformers for each relation in the Horn system.

### Key Components

| Class | Role |
| :--- | :--- |
| `spacer::context` | Main entry point for the solver; manages search strategies and global state [src/muz/spacer/spacer_context.h:50](). |
| `spacer::pred_transformer` | Manages the state for a single predicate, including its frames of lemmas and reached facts [src/muz/spacer/spacer_context.h:214-232](). |
| `spacer::pob` | Represents a Proof Obligation; a goal to reach a certain state at a specific level [src/muz/spacer/spacer_context.cpp:63-72](). |
| `spacer::prop_solver` | A wrapper around the underlying SAT/SMT solver used for reachability queries [src/muz/spacer/spacer_prop_solver.cpp:43-75](). |
| `spacer::iuc_solver` | Specialized solver for generating interpolants to refine the search space [src/muz/spacer/spacer_prop_solver.cpp:63-74](). |

### Search Flow
The search process is driven by proof obligations (`pob`). When a query is made, SPACER attempts to either block the obligation by finding a lemma (an inductive invariant) or expand it by deriving new sub-obligations from the rules' premises.

**Data Flow: POB Processing**
```mermaid
graph TD
    A["spacer::context::solve()"] --> B["pob_queue::top()"]
    B --> C{"Check Reachability"}
    C -- "Unreachable" --> D["Create Lemma & Generalize"]
    C -- "Reachable" --> E["Create Child POBs via Derivation"]
    D --> F["pred_transformer::add_lemma()"]
    E --> G["pob_queue::push()"]
    F --> H["Lemma Propagation"]
```
Sources: [src/muz/spacer/spacer_context.h:43-60](), [src/muz/spacer/spacer_context.cpp:153-164](), [src/muz/spacer/spacer_context.cpp:206-213]()

## Proof Obligations (POB) and Derivations

A `pob` represents a state that needs to be checked for reachability at a specific level [src/muz/spacer/spacer_context.cpp:63-72](). 

*   **Derivations:** When a POB is found to be reachable within a single step of a Horn rule, a `derivation` object is created to track the premises and the substitution (skolemization) required to satisfy the rule's body [src/muz/spacer/spacer_context.cpp:206-215]().
*   **Queue Management:** The `pob_queue` prioritizes obligations based on their level and depth to ensure a balanced search between depth-first and breadth-first exploration [src/muz/spacer/spacer_context.cpp:153-178]().
*   **Skolemization:** The `pob::get_skolems` function creates unique constants (`mk_zk_const`) for variables in the proof obligation to ground them for the SMT solver [src/muz/spacer/spacer_context.cpp:132-138]().

Sources: [src/muz/spacer/spacer_context.h:58-62](), [src/muz/spacer/spacer_context.cpp:63-81](), [src/muz/spacer/spacer_manager.cpp:180-184]()

## Propositional and Interpolation Solvers

SPACER abstracts the underlying SMT solving via `prop_solver` and `iuc_solver` (Interpolation-based Unsat Core).

### prop_solver
The `prop_solver` manages the interaction with the SMT core. It handles:
*   **Level Atoms:** Tracking which lemmas are active at which level using activation literals (`m_pos_level_atoms`, `m_neg_level_atoms`) [src/muz/spacer/spacer_prop_solver.cpp:77-94]().
*   **Model Generation:** Extracting models from the solver to guide the search for new POBs [src/muz/spacer/spacer_prop_solver.cpp:153-160]().
*   **MaxSMT/MSS:** Includes specialized logic for finding Maximal Satisfiable Subsets (MSS) to prioritize blocking stronger lemmas [src/muz/spacer/spacer_prop_solver.cpp:141-228]().

### itp_solver and Unsat Cores
SPACER uses an interpolation-based approach to learn general lemmas. When a reachability query is UNSAT, the `unsat_core_learner` uses various plugins to extract a minimal set of literals (an unsat core) that explain the unreachability [src/muz/spacer/spacer_unsat_core_learner.cpp:37-71]().

**Solver Interaction Diagram**
```mermaid
graph LR
    subgraph "SPACER Engine"
        CTX["spacer::context"]
        POB["spacer::pob"]
    end
    subgraph "Solver Wrappers"
        PS["spacer::prop_solver"]
        IUC["spacer::iuc_solver"]
    end
    subgraph "Z3 Core"
        SMT["smt::solver"]
    end

    CTX --> PS
    PS --> IUC
    IUC --> SMT
    SMT -- "Model" --> PS
    SMT -- "Proof/Core" --> IUC
```
Sources: [src/muz/spacer/spacer_prop_solver.h:30-75](), [src/muz/spacer/spacer_prop_solver.cpp:43-75](), [src/muz/spacer/spacer_unsat_core_learner.cpp:29-36]()

## Lemma Generalization

Once a lemma is found, it is generalized to cover more states, which is critical for the convergence of the PDR algorithm. SPACER implements several `lemma_generalizer` subclasses:

1.  **Inductive Generalizer:** `lemma_bool_inductive_generalizer` attempts to drop literals from a lemma while maintaining its inductive property [src/muz/spacer/spacer_generalizers.cpp:62-142]().
2.  **Quantifier Generalizer:** `lemma_quantifier_generalizer` abstracts ground terms into universally quantified variables, allowing SPACER to prove properties over unbounded arrays [src/muz/spacer/spacer_quant_generalizer.cpp:132-156]().
3.  **Farkas Generalizer:** `unsat_core_plugin_farkas_lemma` uses Farkas' Lemma for linear arithmetic to find a linear combination of constraints that proves unreachability [src/muz/spacer/spacer_unsat_core_plugin.cpp:94-133]().
4.  **Array Equality Generalizer:** `lemma_array_eq_generalizer` specifically targets equalities between array terms [src/muz/spacer/spacer_generalizers.cpp:219-230]().

### Quantifier Generalization
The `lemma_quantifier_generalizer` identifies "candidate" terms (typically array indices) that are suitable for abstraction [src/muz/spacer/spacer_quant_generalizer.cpp:157-192](). It replaces these terms with variables and checks if the resulting quantified formula remains an invariant.

Sources: [src/muz/spacer/spacer_generalizers.h:22-40](), [src/muz/spacer/spacer_quant_generalizer.cpp:132-156](), [src/muz/spacer/spacer_unsat_core_plugin.cpp:40-52]()

## Implementation Details

### Predicate Transformers and Frames
Each Horn predicate is associated with a `pred_transformer`. This object stores:
*   **Frames:** The `frames` inner class manages sets of lemmas indexed by level [src/muz/spacer/spacer_context.h:234-245]().
*   **Reach Facts:** `reach_fact` objects represent states proven reachable from the initial state, used for forward propagation [src/muz/spacer/spacer_context.h:71-118]().

### Utility Functions
SPACER relies on specialized utilities for model-based projection (MBP) and proof manipulation:
*   `qe_project_spacer`: Performs model-based quantifier elimination to project out variables during the expansion of POBs [src/muz/spacer/spacer_util.cpp:168-240]().
*   `theory_axiom_reducer`: Simplifies theory axioms in proofs to make them more suitable for interpolation [src/muz/spacer/spacer_proof_utils.cpp:205-221]().
*   `hypothesis_reducer`: Reduces the number of active hypotheses in a proof to produce cleaner interpolants [src/muz/spacer/spacer_proof_utils.h:49-57]().

**Entity Association Map**
```mermaid
classDiagram
    class context {
        +solve()
        +pob_queue m_queue
    }
    class pred_transformer {
        +frames m_frames
        +reach_fact_ref_vector m_reachable
    }
    class pob {
        +unsigned m_level
        +expr_ref m_post
        +derivation* m_derivation
    }
    class prop_solver {
        +iuc_solver* m_contexts[2]
        +assert_expr()
    }
    context "1" *-- "n" pred_transformer : manages
    context "1" *-- "1" prop_solver : uses
    context "1" *-- "1" pob_queue : schedules
    pob "n" -- "1" pred_transformer : targets
    pob "1" *-- "0..1" derivation : expanded_by
```

Sources: [src/muz/spacer/spacer_context.h:214-233](), [src/muz/spacer/spacer_util.cpp:1-26](), [src/muz/spacer/spacer_proof_utils.h:28-46](), [src/muz/spacer/spacer_manager.cpp:155-175]()

---

# Page: Mathematical Libraries

# Mathematical Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/math/hilbert/hilbert_basis.h](src/math/hilbert/hilbert_basis.h)
- [src/math/polynomial/algebraic_numbers.cpp](src/math/polynomial/algebraic_numbers.cpp)
- [src/math/polynomial/algebraic_numbers.h](src/math/polynomial/algebraic_numbers.h)
- [src/math/polynomial/polynomial.cpp](src/math/polynomial/polynomial.cpp)
- [src/math/polynomial/polynomial.h](src/math/polynomial/polynomial.h)
- [src/math/polynomial/upolynomial.cpp](src/math/polynomial/upolynomial.cpp)
- [src/math/polynomial/upolynomial.h](src/math/polynomial/upolynomial.h)
- [src/nlsat/nlsat_scoped_literal_vector.h](src/nlsat/nlsat_scoped_literal_vector.h)
- [src/nlsat/tactic/goal2nlsat.cpp](src/nlsat/tactic/goal2nlsat.cpp)
- [src/qe/nlqsat.cpp](src/qe/nlqsat.cpp)
- [src/smt/proto_model/proto_model.cpp](src/smt/proto_model/proto_model.cpp)
- [src/smt/proto_model/proto_model.h](src/smt/proto_model/proto_model.h)
- [src/smt/smt_model_generator.cpp](src/smt/smt_model_generator.cpp)
- [src/smt/smt_model_generator.h](src/smt/smt_model_generator.h)
- [src/tactic/tactic_exception.h](src/tactic/tactic_exception.h)
- [src/util/checked_int64.h](src/util/checked_int64.h)
- [src/util/mpff.cpp](src/util/mpff.cpp)
- [src/util/mpff.h](src/util/mpff.h)
- [src/util/mpfx.cpp](src/util/mpfx.cpp)
- [src/util/mpfx.h](src/util/mpfx.h)
- [src/util/mpn.cpp](src/util/mpn.cpp)
- [src/util/mpn.h](src/util/mpn.h)
- [src/util/mpq.cpp](src/util/mpq.cpp)
- [src/util/mpq.h](src/util/mpq.h)
- [src/util/mpq_inf.cpp](src/util/mpq_inf.cpp)
- [src/util/mpq_inf.h](src/util/mpq_inf.h)
- [src/util/mpz.cpp](src/util/mpz.cpp)
- [src/util/mpz.h](src/util/mpz.h)
- [src/util/rational.h](src/util/rational.h)
- [src/util/s_integer.cpp](src/util/s_integer.cpp)

</details>



Z3 relies on a robust set of standalone mathematical libraries to perform precise reasoning over various numeric and algebraic domains. These libraries are designed to be independent of the core SMT solver logic, providing a foundation for multi-precision arithmetic, linear programming, and non-linear algebraic computation.

### System Overview and Code Entities

The following diagram illustrates how high-level mathematical concepts map to specific classes and managers within the Z3 codebase.

**Mathematical Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-precision Integers"]
        B["Arbitrary Rationals"]
        C["Polynomial Expressions"]
        D["Real Algebraic Numbers"]
        E["Univariate Polynomials"]
    end

    subgraph "Code Entity Space"
        A --> A1["mpz / mpz_manager"]
        B --> B1["mpq / mpq_manager"]
        C --> C1["polynomial::manager"]
        D --> D1["algebraic_numbers::anum"]
        E --> E1["upolynomial::manager"]
    end

    A1 -- "src/util/mpz.h" --> A1
    B1 -- "src/util/mpq.h" --> B1
    C1 -- "src/math/polynomial/polynomial.h" --> C1
    D1 -- "src/math/polynomial/algebraic_numbers.h" --> D1
    E1 -- "src/math/polynomial/upolynomial.h" --> E1
```
Sources: [src/util/mpz.h:81-128](), [src/util/mpq.h:24-38](), [src/math/polynomial/polynomial.h:116-120](), [src/math/polynomial/algebraic_numbers.cpp:41-53](), [src/math/polynomial/upolynomial.h:137-140]()

---

### Numeric Primitives and LP Core
The foundation of Z3's mathematical capabilities is its multi-precision numeric library. Z3 can be configured to use either an internal implementation (`_MP_INTERNAL`) or the GNU Multiple Precision (GMP) library (`_MP_GMP`) [src/util/mpz.cpp:28-34]().

*   **Multi-precision Arithmetic**: Managed by `mpz_manager` for integers [src/util/mpz.h:145-146]() and `mpq_manager` for rationals [src/util/mpq.h:40-41](). These managers handle memory allocation via a `small_object_allocator` [src/util/mpz.h:147]() and provide thread-safe operations when `SYNCH` is enabled.
*   **Rational Wrapper**: The `rational` class [src/util/rational.h:23-37]() provides a high-level, reference-counted interface to `mpq` objects, simplifying expression management throughout the solver.
*   **Low-level Naturals**: The `mpn_manager` [src/util/mpn.h:27]() provides raw algorithms for multi-precision natural numbers, including division [src/util/mpn.h:46-49]() and multiplication [src/util/mpn.h:42-44]().

For details, see [Numeric Primitives and LP Core](#9.2).

Sources: [src/util/mpz.cpp:28-34](), [src/util/mpz.h:145-160](), [src/util/mpq.h:40-50](), [src/util/rational.h:23-71](), [src/util/mpn.h:27-49]()

---

### Polynomial Arithmetic and Algebraic Numbers
For non-linear reasoning, Z3 implements advanced libraries for polynomial manipulation and real algebraic number computation.

*   **Multivariate Polynomials**: The `polynomial::manager` [src/math/polynomial/polynomial.h:116]() handles multivariate polynomials, supporting operations like factorization [src/math/polynomial/polynomial.cpp:41-63]() and variable-to-degree mapping [src/math/polynomial/polynomial.h:64-71]().
*   **Univariate Polynomials**: The `upolynomial::manager` [src/math/polynomial/upolynomial.h:137]() provides a dense representation optimized for root isolation and factorization [src/math/polynomial/upolynomial.cpp:11-16](). It includes specialized support for square-free factorization and Greatest Common Divisor (GCD) [src/math/polynomial/upolynomial.cpp:142-154]().
*   **Real Algebraic Numbers**: Managed by `algebraic_numbers::manager` [src/math/polynomial/algebraic_numbers.cpp:65-67](), these represent real roots of univariate polynomials using isolating intervals [src/math/polynomial/algebraic_numbers.cpp:41-45](). The implementation uses Sturm sequences and refinement to compare algebraic numbers [src/math/polynomial/algebraic_numbers.cpp:95-98]().

For details, see [Polynomial Arithmetic and Algebraic Numbers](#9.1).

Sources: [src/math/polynomial/polynomial.h:116-193](), [src/math/polynomial/upolynomial.cpp:11-154](), [src/math/polynomial/algebraic_numbers.cpp:41-100]()

---

### Library Interdependencies

The mathematical libraries are layered, with basic numeric types serving as the building blocks for more complex algebraic structures.

**Library Dependency Hierarchy**
```mermaid
graph BT
    subgraph "Algebraic Layers"
        AN["algebraic_numbers (Real Roots)"]
        UP["upolynomial (Univariate)"]
        POLY["polynomial (Multivariate)"]
    end

    subgraph "Numeric Core"
        RAT["rational / mpq"]
        MPZ["mpz (BigInt)"]
        MPN["mpn (Natural Core)"]
    end

    AN --> UP
    UP --> MPZ
    POLY --> MPZ
    RAT --> MPZ
    MPZ --> MPN
```
Sources: [src/math/polynomial/algebraic_numbers.cpp:72-73](), [src/math/polynomial/upolynomial.h:137-140](), [src/math/polynomial/polynomial.h:118-122](), [src/util/mpz.h:28-29](), [src/util/mpq.h:21-25]()

---

### Performance Considerations
*   **Small Integer Optimization**: `mpz` uses a `mpz_kind` [src/util/mpz.h:78]() to distinguish between `mpz_small` (stored directly in the class) and `mpz_large` (requiring heap allocation) [src/util/mpz.h:101-128]().
*   **GCD Algorithms**: Z3 implements multiple GCD strategies including Euclid, Binary, and Lehmer algorithms, selected based on the configuration and platform [src/util/mpz.cpp:36-47]().
*   **Memory Management**: The `mpz_manager` utilizes a `small_object_allocator` [src/util/mpz.h:147]() to reduce heap fragmentation for the high volume of small multi-precision integers generated during solving.

Sources: [src/util/mpz.h:78-128](), [src/util/mpz.cpp:36-47](), [src/util/mpz.h:147-150]()

---

# Page: Polynomial Arithmetic and Algebraic Numbers

# Polynomial Arithmetic and Algebraic Numbers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_rcf.cpp](src/api/api_rcf.cpp)
- [src/api/julia/z3jl.cpp](src/api/julia/z3jl.cpp)
- [src/api/z3_rcf.h](src/api/z3_rcf.h)
- [src/ast/rewriter/enum2bv_rewriter.cpp](src/ast/rewriter/enum2bv_rewriter.cpp)
- [src/math/dd/dd_pdd.cpp](src/math/dd/dd_pdd.cpp)
- [src/math/dd/dd_pdd.h](src/math/dd/dd_pdd.h)
- [src/math/grobner/CMakeLists.txt](src/math/grobner/CMakeLists.txt)
- [src/math/grobner/pdd_simplifier.cpp](src/math/grobner/pdd_simplifier.cpp)
- [src/math/grobner/pdd_simplifier.h](src/math/grobner/pdd_simplifier.h)
- [src/math/grobner/pdd_solver.cpp](src/math/grobner/pdd_solver.cpp)
- [src/math/grobner/pdd_solver.h](src/math/grobner/pdd_solver.h)
- [src/math/interval/interval.h](src/math/interval/interval.h)
- [src/math/interval/interval_def.h](src/math/interval/interval_def.h)
- [src/math/polynomial/algebraic_numbers.cpp](src/math/polynomial/algebraic_numbers.cpp)
- [src/math/polynomial/algebraic_numbers.h](src/math/polynomial/algebraic_numbers.h)
- [src/math/polynomial/polynomial.cpp](src/math/polynomial/polynomial.cpp)
- [src/math/polynomial/polynomial.h](src/math/polynomial/polynomial.h)
- [src/math/polynomial/upolynomial.cpp](src/math/polynomial/upolynomial.cpp)
- [src/math/polynomial/upolynomial.h](src/math/polynomial/upolynomial.h)
- [src/math/realclosure/mpz_matrix.cpp](src/math/realclosure/mpz_matrix.cpp)
- [src/math/realclosure/mpz_matrix.h](src/math/realclosure/mpz_matrix.h)
- [src/math/realclosure/realclosure.cpp](src/math/realclosure/realclosure.cpp)
- [src/math/realclosure/realclosure.h](src/math/realclosure/realclosure.h)
- [src/math/simplex/CMakeLists.txt](src/math/simplex/CMakeLists.txt)
- [src/math/simplex/bit_matrix.cpp](src/math/simplex/bit_matrix.cpp)
- [src/math/simplex/bit_matrix.h](src/math/simplex/bit_matrix.h)
- [src/nlsat/nlsat_scoped_literal_vector.h](src/nlsat/nlsat_scoped_literal_vector.h)
- [src/nlsat/tactic/goal2nlsat.cpp](src/nlsat/tactic/goal2nlsat.cpp)
- [src/qe/nlqsat.cpp](src/qe/nlqsat.cpp)
- [src/smt/proto_model/proto_model.cpp](src/smt/proto_model/proto_model.cpp)
- [src/smt/proto_model/proto_model.h](src/smt/proto_model/proto_model.h)
- [src/smt/smt_model_generator.cpp](src/smt/smt_model_generator.cpp)
- [src/smt/smt_model_generator.h](src/smt/smt_model_generator.h)
- [src/tactic/core/collect_statistics_tactic.cpp](src/tactic/core/collect_statistics_tactic.cpp)
- [src/tactic/core/collect_statistics_tactic.h](src/tactic/core/collect_statistics_tactic.h)
- [src/test/pdd.cpp](src/test/pdd.cpp)
- [src/test/pdd_solver.cpp](src/test/pdd_solver.cpp)
- [src/test/rational.cpp](src/test/rational.cpp)
- [src/test/rcf.cpp](src/test/rcf.cpp)
- [src/util/array.h](src/util/array.h)
- [src/util/s_integer.cpp](src/util/s_integer.cpp)

</details>



This module provides the mathematical foundation for reasoning about non-linear arithmetic. It encompasses low-level polynomial representations, univariate and multivariate polynomial manipulation, Polynomial Decision Diagrams (PDD), Gröbner basis computation, and the theory of Real Closed Fields (RCF) via algebraic numbers.

## Polynomial Representation and Management

Z3 handles polynomials through several specialized interfaces depending on the context (e.g., SMT solving vs. pure algebraic manipulation). The core `polynomial` namespace manages multivariate polynomials as sums of monomials.

### Monomials and Power Products
A `monomial` is represented as a unique, hash-consed power product. Each `power` consists of a variable and an unsigned exponent [src/math/polynomial/polynomial.cpp:93-101](). Monomials are stored in a canonical sorted order to facilitate efficient equality testing and multiplication [src/math/polynomial/polynomial.cpp:166-168](). Monomials are uniquely identified by an `m_id` and cached in a `monomial_table` [src/math/polynomial/polynomial.cpp:159-162]().

### Polynomial Manager
The `polynomial::manager` (often referred to as `pm`) is the central authority for creating and caching polynomials. It manages:
*   **Variable Ordering:** Essential for Gröbner basis and PDD efficiency.
*   **Monomial Table:** A `chashtable` that ensures power products are unique [src/math/polynomial/polynomial.cpp:21]().
*   **Factorization:** Support for factoring polynomials over integers and finite fields, controlled by `factor_params` [src/math/polynomial/polynomial.cpp:41-63]().

### Univariate Polynomials
The `upolynomial` module provides optimized routines for polynomials in a single variable using a dense representation, which is critical for isolating roots of algebraic numbers [src/math/polynomial/upolynomial.cpp:1-20](). The `core_manager` handles operations like GCD, square-free factorization, and primitivity tests [src/math/polynomial/upolynomial.cpp:137-211]().

| Entity | Role |
| :--- | :--- |
| `monomial` | Represents $x_1^{a_1} \cdot x_2^{a_2} \dots$ [src/math/polynomial/polynomial.cpp:157]() |
| `manager` | Factory for creating and simplifying polynomials [src/math/polynomial/polynomial.h:1-30]() |
| `factors` | Container for irreducible factors and their multiplicities [src/math/polynomial/upolynomial.cpp:32-35]() |

**Sources:** [src/math/polynomial/polynomial.cpp:90-210](), [src/math/polynomial/polynomial.h:1-50](), [src/math/polynomial/upolynomial.cpp:1-211]()

---

## Polynomial Decision Diagrams (PDD)

PDDs are a diagrammatic representation of polynomials, similar to BDDs but for algebraic expressions. They provide a canonical form for polynomials given a fixed variable ordering.

### PDD Architecture
The `pdd_manager` handles the creation of nodes. A PDD node represents a polynomial $p$ as $x \cdot H + L$, where $x$ is the high-level variable, $H$ is the "high" part, and $L$ is the "low" part [src/math/dd/dd_pdd.h:15-19](). PDDs support multiple semantics: `free_e` (standard), `mod2_e`, `zero_one_vars_e`, and `mod2N_e` [src/math/dd/dd_pdd.h:53]().

### PDD Solver and Gröbner Basis
The `dd::solver` uses PDDs to compute Gröbner bases.
*   **Saturation:** The `saturate()` function performs completion by computing S-polynomials and reducing them until no new information is found [src/math/grobner/pdd_solver.cpp:92-109]().
*   **Simplification:** The solver maintains sets of `m_processed`, `m_solved`, and `m_to_simplify` equations to systematically reduce the system [src/math/grobner/pdd_solver.h:126-128]().
*   **S-Polynomials:** `try_spoly` checks if leading monomials overlap and generates the resolvent [src/math/dd/dd_pdd.h:24]().

### PDD Data Flow
The following diagram illustrates how the `dd::solver` manages the Gröbner basis computation.

**PDD Solver Equation State Machine**
```mermaid
graph TD
    subgraph "dd::solver::equation States"
        TS["to_simplify"] -- "dd::solver::step()" --> PR["processed"]
        PR -- "superpose()" --> TS
        TS -- "degree == 1" --> SV["solved"]
        SV -- "back-substitution" --> TS
        TS -- "poly().is_val() && !is_zero()" --> CF["m_conflict"]
    end

    subgraph "PDD Manager Operations"
        TS --> RED["dd::pdd_manager::reduce()"]
        PR --> SP["dd::pdd_manager::try_spoly()"]
    end
```
**Sources:** [src/math/dd/dd_pdd.h:15-80](), [src/math/dd/dd_pdd.cpp:106-115](), [src/math/grobner/pdd_solver.h:65-90](), [src/math/grobner/pdd_solver.cpp:92-109]()

---

## Algebraic Numbers and Real Closure

Z3 implements the theory of Real Closed Fields (RCF) to reason about transcendental and irrational real numbers.

### Algebraic Number Representation
An algebraic number is represented by an `algebraic_cell`, containing its minimal polynomial and an isolating interval [src/math/polynomial/algebraic_numbers.cpp:41-53]().
*   **Isolating Intervals:** Use binary rational (`mpbq`) endpoints to bound the root [src/math/realclosure/realclosure.cpp:54-60]().
*   **Refinement:** The system can refine intervals to arbitrary precision using interval arithmetic and Sturm sequences [src/math/realclosure/realclosure.cpp:160-164]().

### Real Closure Library (`rcf`)
The `realclosure` namespace provides a complete package for computing with:
1.  **Rationals:** Standard `mpq` values wrapped in `rational_value` [src/math/realclosure/realclosure.cpp:171]().
2.  **Infinitesimals:** Used for handling strict inequalities ($<$) by treating them as $\epsilon$ offsets [src/math/realclosure/realclosure.cpp:10-15]().
3.  **Transcendental Constants:** Support for numbers like $\pi$ and $e$ [src/math/realclosure/realclosure.cpp:11-12]().

| Class | Functionality |
| :--- | :--- |
| `realclosure::manager` | Orchestrates operations on RCF values [src/math/realclosure/realclosure.h:20]() |
| `algebraic_numbers::manager::imp` | Implementation of algebraic root isolation and arithmetic [src/math/polynomial/algebraic_numbers.cpp:65-100]() |
| `mpbq_manager` | Handles binary rationals (numbers of form $a/2^k$) [src/math/realclosure/realclosure.cpp:56]() |

**Sources:** [src/math/realclosure/realclosure.cpp:10-180](), [src/math/polynomial/algebraic_numbers.cpp:33-100](), [src/math/polynomial/algebraic_numbers.h:1-50]()

---

## Quantifier Satisfiability (nlqsat)

For formulas with quantifiers over non-linear real arithmetic, the `nlqsat` tactic uses `nlsat` as a backend.

### Solver State and Mapping
The `solver_state` class manages the translation between AST expressions and `nlsat` internal variables:
*   **Mapping:** `m_a2b` maps boolean expressions to `nlsat::bool_var`, while `m_t2x` maps terms to `nlsat::var` [src/qe/nlqsat.cpp:88-89]().
*   **Goal Translation:** `g2s` uses `goal2nlsat` to internalize the goal into the `nlsat::solver` [src/qe/nlqsat.cpp:96-99]().
*   **Model Reconstruction:** `save_model` extracts values from the `nlsat` assignment to build a model for the quantified formula [src/qe/nlqsat.cpp:130-143]().

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Space"
        Poly["Polynomial: x² + y > 0"]
        Quant["Quantifier: ∃x. P(x)"]
    end

    subgraph "nlqsat Entities"
        Poly --> G2N["qe::goal2nlsat"]
        G2N --> NLS["nlsat::solver"]
        
        Quant --> SS["qe::solver_state"]
        SS --> T2X["qe::expr2var m_t2x"]
        T2X --> RVAR["nlsat::var"]
        
        NLS --> RMOD["nlsat::assignment m_rmodel"]
    end
```
**Sources:** [src/qe/nlqsat.cpp:48-156](), [src/nlsat/tactic/goal2nlsat.cpp:1-50]()

---

## Implementation Details

### PDD Node Management
The `pdd_manager` uses a `node_table` for hash-consing and a `free_nodes` list to recycle memory [src/math/dd/dd_pdd.cpp:52-60](). It performs garbage collection when the node count exceeds `m_max_num_nodes` [src/math/dd/dd_pdd.cpp:28]().

### Polynomial Iterators
PDDs can be traversed using several iterators:
*   **`pdd_iterator`:** Standard iterator for monomials [src/math/dd/dd_pdd.h:47]().
*   **`pdd_linear_iterator`:** Optimized for polynomials where variables have degree at most 1 [src/math/dd/dd_pdd.h:48]().
*   **`pdd_coeff_iterator`:** Iterates over coefficients of a specific variable [src/math/dd/dd_pdd.h:49]().

**Sources:** [src/math/dd/dd_pdd.cpp:26-96](), [src/math/dd/dd_pdd.h:45-60](), [src/math/grobner/pdd_solver.cpp:130-133]()

---

# Page: Numeric Primitives and LP Core

# Numeric Primitives and LP Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/math/hilbert/hilbert_basis.h](src/math/hilbert/hilbert_basis.h)
- [src/math/lp/lar_core_solver.h](src/math/lp/lar_core_solver.h)
- [src/math/lp/lar_core_solver_def.h](src/math/lp/lar_core_solver_def.h)
- [src/math/lp/lp_core_solver_base.cpp](src/math/lp/lp_core_solver_base.cpp)
- [src/math/lp/lp_core_solver_base.h](src/math/lp/lp_core_solver_base.h)
- [src/math/lp/lp_core_solver_base_def.h](src/math/lp/lp_core_solver_base_def.h)
- [src/math/lp/lp_primal_core_solver.h](src/math/lp/lp_primal_core_solver.h)
- [src/math/lp/lp_primal_core_solver_def.h](src/math/lp/lp_primal_core_solver_def.h)
- [src/math/lp/lp_primal_core_solver_tableau_def.h](src/math/lp/lp_primal_core_solver_tableau_def.h)
- [src/muz/transforms/dl_mk_quantifier_instantiation.h](src/muz/transforms/dl_mk_quantifier_instantiation.h)
- [src/sat/smt/bv_invariant.cpp](src/sat/smt/bv_invariant.cpp)
- [src/sat/smt/dt_solver.cpp](src/sat/smt/dt_solver.cpp)
- [src/sat/smt/dt_solver.h](src/sat/smt/dt_solver.h)
- [src/smt/old_interval.cpp](src/smt/old_interval.cpp)
- [src/smt/old_interval.h](src/smt/old_interval.h)
- [src/tactic/tactic_exception.h](src/tactic/tactic_exception.h)
- [src/test/memory.cpp](src/test/memory.cpp)
- [src/test/mpfx.cpp](src/test/mpfx.cpp)
- [src/test/permutation.cpp](src/test/permutation.cpp)
- [src/test/prime_generator.cpp](src/test/prime_generator.cpp)
- [src/util/buffer.h](src/util/buffer.h)
- [src/util/checked_int64.h](src/util/checked_int64.h)
- [src/util/memory_manager.cpp](src/util/memory_manager.cpp)
- [src/util/memory_manager.h](src/util/memory_manager.h)
- [src/util/mpff.cpp](src/util/mpff.cpp)
- [src/util/mpff.h](src/util/mpff.h)
- [src/util/mpfx.cpp](src/util/mpfx.cpp)
- [src/util/mpfx.h](src/util/mpfx.h)
- [src/util/mpn.cpp](src/util/mpn.cpp)
- [src/util/mpn.h](src/util/mpn.h)
- [src/util/mpq.cpp](src/util/mpq.cpp)
- [src/util/mpq.h](src/util/mpq.h)
- [src/util/mpq_inf.cpp](src/util/mpq_inf.cpp)
- [src/util/mpq_inf.h](src/util/mpq_inf.h)
- [src/util/mpz.cpp](src/util/mpz.cpp)
- [src/util/mpz.h](src/util/mpz.h)
- [src/util/mutex.h](src/util/mutex.h)
- [src/util/permutation.h](src/util/permutation.h)
- [src/util/prime_generator.cpp](src/util/prime_generator.cpp)
- [src/util/prime_generator.h](src/util/prime_generator.h)
- [src/util/rational.cpp](src/util/rational.cpp)
- [src/util/rational.h](src/util/rational.h)
- [src/util/ref.h](src/util/ref.h)
- [src/util/ref_vector.h](src/util/ref_vector.h)
- [src/util/rlimit.cpp](src/util/rlimit.cpp)
- [src/util/rlimit.h](src/util/rlimit.h)
- [src/util/scoped_numeral_vector.h](src/util/scoped_numeral_vector.h)
- [src/util/symbol.cpp](src/util/symbol.cpp)
- [src/util/uint_set.h](src/util/uint_set.h)
- [src/util/union_find.h](src/util/union_find.h)
- [src/util/vector.h](src/util/vector.h)

</details>



This section documents the foundational mathematical and data structure libraries of Z3. These include the multi-precision numeric types (integers, rationals, and hardware floats) and the core linear programming (LP) solver components that implement the Simplex algorithm.

## Multi-Precision Numerics

Z3 relies on a robust set of numeric primitives to ensure precision across different theories. The library supports both an internal implementation and a GMP-backed implementation for multi-precision arithmetic.

### Integer and Rational Management (`mpz`, `mpq`, `rational`)

The core numeric types are managed by specialized manager classes that handle memory allocation, synchronization, and arithmetic operations.

*   **`mpz` (Multi-Precision Integer):** Represents arbitrary-precision integers. If the number is small, the value is stored directly in `m_val`. Large values are heap-allocated in an `mpz_cell` [src/util/mpz.h:71-79]().
*   **`mpq` (Multi-Precision Rational):** Composed of two `mpz` instances, `m_num` and `m_den`, representing the numerator and denominator respectively [src/util/mpq.h:24-26]().
*   **`rational`:** A high-level wrapper around `mpq`. It utilizes a global `synch_mpq_manager` for operations and handles initialization and finalization of the rational subsystem [src/util/rational.h:23-40]().

### Numeric Manager Architecture

The `mpz_manager` and `mpq_manager` templates can be instantiated with a `SYNCH` boolean parameter to determine thread-safety using recursive mutexes.

| Entity | Role | Key Functions |
| :--- | :--- | :--- |
| `mpz_manager` | Manages `mpz` lifetime and arithmetic | `add`, `sub`, `mul`, `gcd` [src/util/mpz.cpp:237-246]() |
| `mpq_manager` | Manages `mpq` normalization and arithmetic | `normalize`, `rat_add`, `rat_mul` [src/util/mpq.h:54-75]() |
| `mpn_manager` | Low-level "Natural Number" arithmetic core | Low-level array-based math [src/util/mpz.h:156]() |

**Sources:** [src/util/mpz.h:44-100](), [src/util/mpq.h:24-48](), [src/util/rational.h:23-40](), [src/util/mpz.cpp:131-169]()

---

## Linear Programming Core

The LP core provides the Simplex tableau and solver logic used by the arithmetic theories. It is generic over numeric types (typically `mpq` for coefficients and `numeric_pair<mpq>` for values).

### Solver Hierarchy and Data Flow

The LP solver is structured into a base class handling the tableau data and a derived class implementing the primal Simplex algorithm.

#### LP Solver Class Relationships
Title: LP Solver Class Relationships
```mermaid
classDiagram
    class lp_core_solver_base {
        <<template>>
        +static_matrix m_A
        +vector m_basis
        +vector m_x
        +lpvar_heap m_inf_heap
        +get_var_value(j)
        +current_x_is_feasible()
    }
    class lp_primal_core_solver {
        <<template>>
        +choose_entering_column_tableau()
        +find_beneficial_entering_tableau_rows()
        +m_bland_mode_tableau : bool
    }
    class lar_core_solver {
        +m_r_solver : lp_primal_core_solver
        +m_r_A : static_matrix
        +m_r_x : vector<impq>
        +solve()
    }

    lp_core_solver_base <|-- lp_primal_core_solver
    lar_core_solver *-- lp_primal_core_solver
```
**Sources:** [src/math/lp/lp_core_solver_base.h:50-134](), [src/math/lp/lp_primal_core_solver.h:42-45](), [src/math/lp/lar_core_solver.h:18-42]()

### Key Components

1.  **Tableau (`m_A`):** A `static_matrix` representing the constraint matrix $A$ where $Ax = b$. The tableau rows are accessed via `m_A.m_rows` [src/math/lp/lp_core_solver_base.h:78-80](), [src/math/lp/lp_primal_core_solver.h:194]().
2.  **Infeasibility Heap (`m_inf_heap`):** A `lpvar_heap` that tracks variables currently violating bounds. Feasibility is determined by `m_inf_heap.empty()` [src/math/lp/lp_core_solver_base.h:57-70]().
3.  **Variable Values (`m_x`):** A vector of current assignments. Assignments are updated during pivots via `add_delta_to_entering` [src/math/lp/lp_core_solver_base.h:83](), [src/math/lp/lp_core_solver_base_def.h:117-125]().

### Data Structure to Simplex Mapping
Title: Simplex Algorithm to Code Entities
```mermaid
graph TD
    subgraph SimplexConcept [Simplex Concept]
        Tableau["Tableau (Matrix A)"]
        BasicVars["Basic Variables"]
        Assignment["Current Assignment (x)"]
        ReducedCosts["Reduced Costs (d)"]
    end

    subgraph CodeEntity [Code Entity]
        m_A["m_A (static_matrix)"]
        m_basis["m_basis (vector<unsigned>)"]
        m_x["m_x (vector<X>)"]
        m_d["m_d (vector<T>)"]
    end

    Tableau --> m_A
    BasicVars --> m_basis
    Assignment --> m_x
    ReducedCosts --> m_d
```
**Sources:** [src/math/lp/lp_core_solver_base.h:78-90]()

---

## Supporting Data Structures

### Vector and Buffer Management
*   **`vector<T>`:** A dynamic array with optimization to consume only `sizeof(T*)` when empty. It allows disabling destructors via the `CallDestructors` template parameter [src/util/vector.h:51-55]().
*   **Memory Layout:** The size and capacity are stored at `m_data[-1]` and `m_data[-2]` respectively to keep the object size minimal [src/util/vector.h:53-54]().

### Union-Find and Intervals
*   **`union_find`:** Provides the `find` and `merge` operations for disjoint set forests, supporting backtracking through an event log [src/util/union_find.h:20-50]().
*   **`old_interval`:** Implements interval arithmetic, including `add`, `sub`, `mul`, and `div`. It uses a `manager` to coordinate arithmetic across bounds [src/smt/old_interval.h:20-40]().

---

## Resource and Memory Management

### Memory Manager
The `memory` namespace provides centralized heap management.
*   **Out of Memory:** Throws `out_of_memory_error` or exits based on `g_exit_when_out_of_memory` [src/util/memory_manager.cpp:69-85]().
*   **Counters:** Tracks `g_memory_alloc_size` and `g_memory_max_used_size` to monitor and limit solver footprint [src/util/memory_manager.cpp:60-63]().

### Resource Limits (`reslimit`)
Z3 uses the `reslimit` class to track resource consumption (e.g., "rlimit").
*   **Cancellation:** Modules check `not_canceled()` which returns `m_count <= m_limit` and checks `m_cancel` flag [src/util/rlimit.cpp:41-44]().
*   **Scoped Limits:** Supports `push()` and `pop()` to set local resource limits for specific tactics [src/util/rlimit.cpp:51-68]().

**Sources:** [src/util/memory_manager.cpp:1-121](), [src/util/rlimit.cpp:34-77]()

---

# Page: Models and Proof Infrastructure

# Models and Proof Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/func_interp.cpp](src/model/func_interp.cpp)
- [src/model/func_interp.h](src/model/func_interp.h)
- [src/model/model.cpp](src/model/model.cpp)
- [src/model/model.h](src/model/model.h)
- [src/model/model_core.cpp](src/model/model_core.cpp)
- [src/model/model_core.h](src/model/model_core.h)
- [src/model/model_evaluator.cpp](src/model/model_evaluator.cpp)
- [src/model/model_evaluator.h](src/model/model_evaluator.h)
- [src/model/model_evaluator_params.pyg](src/model/model_evaluator_params.pyg)
- [src/model/model_smt2_pp.h](src/model/model_smt2_pp.h)
- [src/sat/dimacs.cpp](src/sat/dimacs.cpp)
- [src/sat/dimacs.h](src/sat/dimacs.h)
- [src/sat/sat_drat.cpp](src/sat/sat_drat.cpp)
- [src/sat/sat_drat.h](src/sat/sat_drat.h)
- [src/shell/drat_frontend.cpp](src/shell/drat_frontend.cpp)

</details>



This section provides an overview of Z3's infrastructure for representing satisfying assignments (models) and justifying unsatisfiability (proofs). These components bridge the gap between the solver's internal logical state and the external requirements for verifiable results and model-based reasoning.

## Model Representation and Evaluation

Z3 represents a model as a collection of interpretations for uninterpreted constants, functions, and sorts. The core architecture separates the storage of these interpretations from the logic required to evaluate complex expressions against them.

### Key Components
- **`model_core`**: The base class that maintains the mapping from function declarations (`func_decl`) to their interpretations. It manages constant interpretations (stored as `expr*` via `decl2expr`) and function interpretations (stored as `func_interp*` via `decl2finterp`) [[src/model/model_core.h:25-37](), [src/model/model_core.cpp:22-33]()].
- **`model`**: Inherits from `model_core` and adds high-level features such as uninterpreted sort universes (`m_usort2universe`) and a `plugin_manager` for `value_factory` objects, which generate concrete values for different theories like Arithmetic, Bit-vectors, and Arrays [[src/model/model.h:32-42](), [src/model/model.cpp:104-120]()].
- **`func_interp`**: Represents the behavior of a function using a set of discrete entries (`func_entry`) and a default "else" value (`m_else`) [[src/model/func_interp.h:90-104](), [src/model/func_interp.cpp:73-80]()].
- **`model_evaluator`**: A specialized rewriter (implementing `mev::evaluator_cfg`) that reduces an arbitrary expression to a value based on the assignments in a model. It supports "model completion," which assigns arbitrary values to symbols not explicitly present in the model [[src/model/model_evaluator.h:31-40](), [src/model/model_evaluator.cpp:46-68]()].

### Model Structure Diagram

```mermaid
graph TD
    subgraph "Model Storage [model/model.h]"
        Model["class model"] -- "inherits" --> MC["class model_core"]
        MC -- "m_finterp" --> FI["class func_interp"]
        FI -- "m_entries" --> FE["class func_entry"]
    end

    subgraph "Evaluation Logic [model/model_evaluator.cpp]"
        ME["class model_evaluator"] -- "uses" --> MC
        ME -- "configures" --> ECFG["struct evaluator_cfg"]
        ECFG -- "wraps" --> RW["Theory Rewriters (arith_rewriter, bv_rewriter, etc.)"]
    end

    subgraph "Value Generation [model/value_factory.h]"
        Model -- "m_factories" --> VF["class value_factory"]
        VF -- "impl" --> AF["array_factory"]
        VF -- "impl" --> DF["datatype_factory"]
    end
```
Sources: [src/model/model.h:32-60](), [src/model/model_core.h:25-50](), [src/model/model_evaluator.cpp:46-91]()

For details on model reconstruction and optimization, see [Model Representation and Evaluation](#10.1).

---

## Proof Generation and DRAT Checking

When a formula is unsatisfiable, Z3 can produce a proof to justify this claim. Z3's modern proof infrastructure focuses on "Checkable Proofs," utilizing formats like DRAT (Deletion Resolution Asymmetric Tautology) for propositional logic and theory-specific justifications for SMT-level inferences.

### Proof Infrastructure Overview
- **`sat::drat`**: Implements DRAT/DRUP proof generation for the SAT solver. It tracks added and deleted clauses and can output proofs in both text and binary formats [[src/sat/sat_drat.h:36-65](), [src/sat/sat_drat.cpp:29-57]()].
- **`drup_checker`**: A helper class within the `drat_frontend` that validates lemmas by checking if they are propositional DRUP (Delete Reverse Unit Propagation) [[src/shell/drat_frontend.cpp:18-55]()].
- **`dimacs::drat_parser`**: Parses proof logs containing input clauses, theory lemmas, and deletions [[src/sat/dimacs.cpp:162-227]()].
- **`drat_frontend`**: A shell component used to validate proofs against an input DIMACS file or theory-extended proof logs, facilitating external verification [[src/shell/drat_frontend.cpp:67-99]()].

### Proof Validation Workflow

```mermaid
graph LR
    subgraph "Solver Execution [sat/sat_drat.cpp]"
        Z3["sat::solver"] -- "add/del" --> DRAT["sat::drat"]
        DRAT -- "dump" --> ProofLog["Proof Log (DRAT/DRUP)"]
    end

    subgraph "Verification [shell/drat_frontend.cpp]"
        ProofLog -- "parse" --> DP["dimacs::drat_parser"]
        DP -- "records" --> DC["class drup_checker"]
        DC -- "is_drup" --> Result["Validated Proof Status"]
    end

    subgraph "Theory Extension"
        DC -- "add_units" --> Units["sat::literal_vector m_units"]
    end
```
Sources: [src/sat/sat_drat.h:100-143](), [src/shell/drat_frontend.cpp:18-65](), [src/sat/dimacs.cpp:229-266]()

### Proof Formats and Statuses
Z3 uses statuses to distinguish between different types of proof steps in the log:
1. **`input`**: Original clauses from the input problem [[src/sat/dimacs.cpp:248]()].
2. **`deleted`**: Clauses removed during simplification or solver execution [[src/sat/sat_drat.cpp:77-80]()].
3. **`redundant`**: Learned clauses that are justified by resolution or other inferences [[src/sat/sat_drat.cpp:86-89]()].
4. **`th` (Theory)**: Clauses representing theory-specific axioms or lemmas [[src/sat/dimacs.cpp:257]()].

For details on proof formats and the trimming process, see [Proof Generation and DRAT Checking](#10.2).

---

## Related Pages
- [Model Representation and Evaluation](#10.1) — Detailed documentation of the model and evaluator classes.
- [Proof Generation and DRAT Checking](#10.2) — Deep dive into proof production, trimming, and validation.
- [AST and Expression Management](#2.1) — Foundations for the expressions used in models and proofs.
- [SMT Context and Theory Integration](#2.3) — How theories produce the lemmas that require proofs.

---

# Page: Model Representation and Evaluation

# Model Representation and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_arith.cpp](src/api/api_arith.cpp)
- [src/api/api_array.cpp](src/api/api_array.cpp)
- [src/api/api_bv.cpp](src/api/api_bv.cpp)
- [src/api/api_model.cpp](src/api/api_model.cpp)
- [src/api/api_quant.cpp](src/api/api_quant.cpp)
- [src/api/z3.h](src/api/z3.h)
- [src/api/z3_macros.h](src/api/z3_macros.h)
- [src/api/z3_private.h](src/api/z3_private.h)
- [src/model/func_interp.cpp](src/model/func_interp.cpp)
- [src/model/func_interp.h](src/model/func_interp.h)
- [src/model/model.cpp](src/model/model.cpp)
- [src/model/model.h](src/model/model.h)
- [src/model/model_core.cpp](src/model/model_core.cpp)
- [src/model/model_core.h](src/model/model_core.h)
- [src/model/model_evaluator.cpp](src/model/model_evaluator.cpp)
- [src/model/model_evaluator.h](src/model/model_evaluator.h)
- [src/model/model_evaluator_params.pyg](src/model/model_evaluator_params.pyg)
- [src/model/model_smt2_pp.h](src/model/model_smt2_pp.h)

</details>



Z3 provides a robust infrastructure for representing, manipulating, and evaluating models produced by SMT and SAT solvers. A model in Z3 is essentially an interpretation that assigns values to constant symbols, functions to function symbols, and universes to uninterpreted sorts.

## Core Model Classes

The model infrastructure is built around a hierarchy of classes that separate the raw storage of interpretations from the logic required to evaluate expressions.

### `model_core`
`model_core` is the base class for model representations. It manages the mapping from declarations (`func_decl`) to their interpretations.
- **Constant Interpretations**: Mapped via `m_interp`, storing a pair of an index and an expression [src/model/model_core.h:27-33]().
- **Function Interpretations**: Mapped via `m_finterp`, storing a pointer to a `func_interp` object [src/model/model_core.h:30-34]().
- **Key Methods**:
    - `register_decl(func_decl * d, expr * v)`: Registers a constant interpretation [src/model/model_core.cpp:50-77]().
    - `register_decl(func_decl * d, func_interp * fi)`: Registers a function interpretation [src/model/model_core.cpp:79-82]().
    - `eval(func_decl * f, expr_ref & r)`: Retrieves the interpretation for a symbol [src/model/model_core.cpp:35-48]().

### `model`
The `model` class extends `model_core` and adds high-level functionality, including expression evaluation and universe management for uninterpreted sorts [src/model/model.cpp:46-51]().
- **Universes**: Manages sets of elements for uninterpreted sorts via `m_usort2universe` [src/model/model.cpp:54-59]().
- **Factories**: Uses `value_factory` objects (e.g., `array_factory`, `datatype_factory`, `arith_factory`) to generate values for different theories [src/model/model.cpp:104-120]().
- **Evaluation**: The `operator()` and `eval_expr` methods provide the primary interface for users to evaluate terms [src/model/model.cpp:91-102]().

### `func_interp` and `func_entry`
Function interpretations are represented by the `func_interp` class.
- **Entries**: A function interpretation consists of a set of `func_entry` objects, which represent specific input-output mappings [src/model/func_interp.h:93]().
- **Else Case**: A default "else" expression is used when no entry matches the provided arguments [src/model/func_interp.h:94]().
- **Optimization**: For large interpretations (over 500 entries), Z3 uses a hash table (`m_entry_table`) to speed up entry lookups [src/model/func_interp.cpp:233-242]().

### Model Structure Diagram
This diagram illustrates the relationship between the natural language concept of a "Model" and the specific code entities in Z3.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelConcept["SMT Model"]
        FuncInterpConcept["Function Mapping"]
        ConstInterpConcept["Constant Assignment"]
    end

    subgraph "Code Entity Space"
        ModelClass["class model"]
        ModelCoreClass["class model_core"]
        FuncInterpClass["class func_interp"]
        FuncEntryClass["class func_entry"]
        Decl["class func_decl"]
    end

    ModelConcept --> ModelClass
    ModelClass -- inherits --> ModelCoreClass
    ModelCoreClass -- "m_finterp map" --> Decl
    ModelCoreClass -- "contains" --> FuncInterpClass
    FuncInterpClass -- "m_entries vector" --> FuncEntryClass
    ConstInterpConcept -- "m_interp map" --> ModelCoreClass
```
Sources: [src/model/model.h:32-42](), [src/model/model_core.h:25-38](), [src/model/func_interp.h:37-113]()

## Model Evaluation

The `model_evaluator` class is the primary engine for computing the value of an expression given a model. It is implemented as a rewriter that replaces symbols with their interpretations from the model.

### `mev::evaluator_cfg`
The internal configuration for the evaluator uses Z3's rewriter framework. It integrates various theory-specific rewriters:
- `arith_rewriter` for numbers [src/model/model_evaluator.cpp:51]().
- `bv_rewriter` for bit-vectors [src/model/model_evaluator.cpp:52]().
- `array_rewriter` for array select/store operations [src/model/model_evaluator.cpp:53]().
- `datatype_rewriter` for constructors and accessors [src/model/model_evaluator.cpp:54]().
- `recfun_rewriter` for recursive functions [src/model/model_evaluator.cpp:58]().

### Evaluation Flow
1. **Model Completion**: If enabled, the evaluator assigns "arbitrary" values to symbols not explicitly defined in the model to ensure a total interpretation [src/model/model_evaluator.cpp:110]().
2. **Function Application**: When evaluating `f(args)`, it first tries to match `args` against the `func_entry` list in the `func_interp` using `eval_fi` [src/model/model_evaluator.cpp:125-146]().
3. **Array Evaluation**: The evaluator handles array equality and representation (e.g., as `store` chains) based on parameters like `m_array_as_stores` [src/model/model_evaluator.cpp:111-112]().

### Evaluation Process Diagram

```mermaid
sequenceDiagram
    participant User as "API / Tactic"
    participant MEV as "model_evaluator"
    participant MC as "model_core"
    participant RW as "theory_rewriters"

    User->>MEV: eval(expression)
    MEV->>MC: get_const_interp(decl)
    MC-->>MEV: return expr_ref (value)
    MEV->>MC: get_func_interp(decl)
    MC-->>MEV: return func_interp
    MEV->>RW: reduce_app(f, args)
    RW-->>MEV: return simplified result
    MEV-->>User: return final value
```
Sources: [src/model/model_evaluator.cpp:115-166](), [src/model/model_core.cpp:35-48](), [src/model/model.cpp:91-102]()

## API Integration

The C API provides a stable interface to interact with models. These functions bridge the internal `model` class with external language bindings.

- **Creation**: `Z3_mk_model` allocates a new model object [src/api/api_model.cpp:32-41]().
- **Access**: `Z3_model_get_const_interp` and `Z3_model_get_func_interp` retrieve interpretations for specific declarations [src/api/api_model.cpp:62-99]().
- **Evaluation**: `Z3_model_eval` is the entry point for evaluating arbitrary ASTs against a model [src/api/api_model.cpp:154-171]().
- **Sorts**: `Z3_model_get_sort_universe` returns the elements assigned to an uninterpreted sort [src/api/api_model.cpp:194-210]().

| Class | Responsibility |
| :--- | :--- |
| `model_evaluator` | High-level expression evaluation and simplification [src/model/model_evaluator.cpp:6-10]() |
| `model_core` | Base storage for symbol interpretations [src/model/model_core.h:25-38]() |
| `func_interp` | Stores the mapping for a single function symbol [src/model/func_interp.h:90-113]() |
| `value_factory` | Interface for generating theory-specific values [src/model/model.cpp:104-120]() |

Sources: [src/model/model_evaluator.cpp](), [src/model/model.cpp](), [src/model/func_interp.cpp](), [src/model/model_core.cpp](), [src/api/api_model.cpp]()

---

# Page: Proof Generation and DRAT Checking

# Proof Generation and DRAT Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/rewriter/cached_var_subst.cpp](src/ast/rewriter/cached_var_subst.cpp)
- [src/ast/rewriter/cached_var_subst.h](src/ast/rewriter/cached_var_subst.h)
- [src/cmd_context/extra_cmds/proof_cmds.cpp](src/cmd_context/extra_cmds/proof_cmds.cpp)
- [src/sat/dimacs.cpp](src/sat/dimacs.cpp)
- [src/sat/dimacs.h](src/sat/dimacs.h)
- [src/sat/sat_drat.cpp](src/sat/sat_drat.cpp)
- [src/sat/sat_drat.h](src/sat/sat_drat.h)
- [src/sat/sat_integrity_checker.h](src/sat/sat_integrity_checker.h)
- [src/sat/sat_proof_trim.cpp](src/sat/sat_proof_trim.cpp)
- [src/sat/sat_proof_trim.h](src/sat/sat_proof_trim.h)
- [src/sat/smt/euf_proof_checker.cpp](src/sat/smt/euf_proof_checker.cpp)
- [src/sat/smt/euf_proof_checker.h](src/sat/smt/euf_proof_checker.h)
- [src/shell/drat_frontend.cpp](src/shell/drat_frontend.cpp)

</details>



Z3 provides a robust infrastructure for generating and validating proofs of unsatisfiability. The primary mechanism for modern proof production in Z3 is based on the **DRAT** (Delete Resolution Asymmetric Tautology) format, which has been extended to support SMT reasoning through theory-specific hints. This infrastructure allows external tools to verify the correctness of Z3's results.

## Proof Production Infrastructure

The proof generation system is integrated into the SAT solver and the EUF (Equality Following Uninterpreted Functions) core. When proof generation is enabled, Z3 tracks the creation, deletion, and derivation of clauses.

### Key Components
*   **`sat::drat`**: The core class responsible for producing DRUP/DRAT proofs. It manages the output stream (text or binary) and provides methods to append clauses with different statuses (input, redundant, deleted) [src/sat/sat_drat.cpp:29-38]().
*   **`sat::status`**: A structure used to tag clauses with their origin. It distinguishes between input clauses, learned redundant clauses, and theory-specific lemmas [src/sat/sat_types.h:130-150]().
*   **`sat::solver`**: The SAT engine that invokes `drat` methods during clause learning (`add_clause`) and deletion (`del_clause`) [src/sat/sat_solver.h:58-65]().

### Data Flow for Proof Logging
The following diagram illustrates how a conflict or lemma is transformed into a DRAT entry.

**Proof Logging Data Flow**
```mermaid
graph TD
    subgraph "Inference Engines"
        CDCL["sat::solver (CDCL Core)"]
        EUF["euf::solver (SMT/EUF)"]
    end

    subgraph "Proof Generation [sat_drat.cpp]"
        DRAT["sat::drat"]
        BUF["Buffer Management"]
        TEXT["Text Output (DRAT)"]
        BIN["Binary Output (BDRAT)"]
    end

    CDCL -- "add(clause, status)" --> DRAT
    EUF -- "theory lemmas" --> DRAT
    DRAT -- "st.is_binary()" --> BIN
    DRAT -- "else" --> TEXT
    BIN -- "m_bout->write()" --> FILE[".drat / .bdrat file"]
    TEXT -- "m_out->write()" --> FILE
```
Sources: [src/sat/sat_drat.cpp:29-50](), [src/sat/sat_drat.cpp:129-157](), [src/sat/sat_drat.h:105-112]()

## DRAT Proof Format and Hints

Z3 extends the standard DRAT format to handle SMT reasoning by using "hints." These hints provide the necessary context for an external checker to verify that a theory lemma is valid without needing to re-implement the entire SMT solver logic.

### Implementation in `sat::drat`
The `sat::drat` class supports both text-based and binary formats. The binary format is more compact and faster for large proofs, using variable-length encoding for literals to minimize disk I/O [src/sat/sat_drat.cpp:129-157](). 

*   **DRUP Support**: Reverse Unit Propagation is the baseline for learned clauses [src/sat/sat_drat.cpp:213-220]().
*   **DRAT Support**: Extension to DRUP that allows introducing new variables or reasoning about asymmetric tautologies [src/sat/sat_drat.h:36-40]().

Sources: [src/sat/sat_drat.cpp:65-120](), [src/sat/sat_drat.h:36-65]()

## The EUF Proof Checker

The `euf::theory_checker` (and its plugins) is an internal component designed to validate proofs generated by the SMT core. It ensures that steps in the solver (merges, theory axioms) follow valid inference rules.

### Proof Checking Strategy
1.  **RUP Checking**: For standard propositional inferences, the checker uses `sat::drat::is_drup` to verify that the negation of a clause leads to a conflict via unit propagation [src/sat/smt/euf_proof_checker.h:133-136]().
2.  **Plugin-based Theory Checking**: For theory lemmas (e.g., Arithmetic, EUF, Bit-Vectors), the `theory_checker` delegates to specific `theory_checker_plugin` implementations [src/sat/smt/euf_proof_checker.cpp:33-63]().
3.  **EUF/Congruence**: The `eq_theory_checker` uses a `basic_union_find` to verify congruence proofs. It checks that if $x_i = y_i$ for all $i$, then $f(x_1, \dots) = f(y_1, \dots)$ [src/sat/smt/euf_proof_checker.cpp:65-118]().

### Checker Architecture
```mermaid
graph TD
    subgraph "Proof Command Context [proof_cmds.cpp]"
        PT["class proof_trim"]
        PC["euf::theory_checker"]
    end

    subgraph "Theory Plugins [euf_proof_checker.cpp]"
        EQC["eq_theory_checker (EUF)"]
        ARC["arith_theory_checker"]
        BVC["bv_theory_checker"]
    end

    PC -- "register_plugin()" --> EQC
    PC -- "register_plugin()" --> ARC
    PC -- "check(hint)" --> EQC
    EQC -- "uses" --> UF["basic_union_find"]
```
Sources: [src/sat/smt/euf_proof_checker.cpp:141-186](), [src/sat/smt/euf_proof_checker.h:32-53](), [src/cmd_context/extra_cmds/proof_cmds.cpp:60-68]()

## Proof Trimming

Proof trimming is the process of reducing a proof to its "core" by removing clauses that were learned but not actually used to derive the final empty clause (contradiction).

### `sat::proof_trim`
The `sat::proof_trim` class performs a backward pass over the proof trail. It starts from the final conflict and traces dependencies back to the input assumptions [src/sat/sat_proof_trim.cpp:30-65]().
*   **Cone of Influence**: It maintains a set of "in-core" clauses and literals that contributed to the conflict [src/sat/sat_proof_trim.cpp:85-147]().
*   **Dependency Tracking**: For each literal on the trail, the checker identifies the justification (clause or binary clause) that forced its assignment [src/sat/sat_proof_trim.cpp:118-135]().

Sources: [src/sat/sat_proof_trim.cpp:176-210](), [src/sat/sat_proof_trim.h:31-62]()

## External Validation and Frontends

Z3 provides entry points for external verification of proofs, allowing users to verify Z3's output without trusting the entire codebase.

### `drat_frontend`
The `drat_frontend` is a standalone tool that reads DIMACS and DRAT files to perform verification.
1.  **Parsing**: It uses `dimacs::drat_parser` to stream records from the proof file [src/shell/drat_frontend.cpp:67-75]().
2.  **Forward Checking**: It replays the solver's actions, adding and deleting clauses in its own internal `sat::solver` state [src/shell/drat_frontend.cpp:82-97]().
3.  **DRUP Verification**: It verifies each added redundant clause against the current clause database [src/shell/drat_frontend.cpp:43-52]().

### `proof_cmds`
The `proof_cmds.cpp` file provides SMT-LIB2 commands to interact with the proof system:
*   **`assume`**: Adds a clause to the proof tracker as an input assumption [src/cmd_context/extra_cmds/proof_cmds.cpp:99-104]().
*   **`infer`**: Notifies the checker of a derived clause, potentially providing a theory hint for non-propositional steps [src/cmd_context/extra_cmds/proof_cmds.cpp:125-149]().

Sources: [src/shell/drat_frontend.cpp:18-65](), [src/cmd_context/extra_cmds/proof_cmds.cpp:1-41](), [src/sat/dimacs.cpp:229-266]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [README-CMake.md](README-CMake.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [cmake/target_arch_detect.cmake](cmake/target_arch_detect.cmake)
- [cmake/z3_add_component.cmake](cmake/z3_add_component.cmake)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [examples/python/CMakeLists.txt](examples/python/CMakeLists.txt)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_project.py](scripts/mk_project.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/tests/test_update_api.py](scripts/tests/test_update_api.py)
- [scripts/update_api.py](scripts/update_api.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/api/CMakeLists.txt](src/api/CMakeLists.txt)
- [src/api/java/CMakeLists.txt](src/api/java/CMakeLists.txt)
- [src/api/julia/CMakeLists.txt](src/api/julia/CMakeLists.txt)
- [src/api/ml/CMakeLists.txt](src/api/ml/CMakeLists.txt)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/python/CMakeLists.txt](src/api/python/CMakeLists.txt)
- [src/ast/pattern/CMakeLists.txt](src/ast/pattern/CMakeLists.txt)
- [src/opt/CMakeLists.txt](src/opt/CMakeLists.txt)
- [src/opt/opt_lns.cpp](src/opt/opt_lns.cpp)
- [src/opt/opt_lns.h](src/opt/opt_lns.h)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)

</details>



This document describes Z3's build infrastructure, component system, API generation pipeline, and CI/CD workflows. It covers the build orchestration scripts, component dependency management, cross-platform compilation, and automated testing and packaging infrastructure.

For information about the generated API bindings themselves, see [API Architecture and Language Bindings](#5). For the core solver architecture, see [Core Solver Architecture](#2).

## Build System Overview

Z3 provides two primary build systems: a legacy Python-based build system and a modern CMake-based system. The Python build system (`mk_util.py`, `mk_project.py`, `mk_make.py`) offers fine-grained control and is required for building OCaml bindings. The CMake system is recommended for most use cases and provides better IDE integration.

Both systems share:
- Component-based architecture with explicit dependencies [scripts/mk_project.py:27-102]()
- Cross-platform support (Windows, Linux, macOS, BSD, Emscripten) [scripts/mk_util.py:68-79]()
- Cross-architecture support (x86, x64, ARM64, WASM) [scripts/mk_util.py:83-85]()
- Automated API binding generation [scripts/update_api.py:11-17]()
- Multi-language support (C, C++, Python, Java, .NET, OCaml, Julia, Go, JS) [scripts/mk_util.py:91-97]()

The build infrastructure is maintained by scripts in the `scripts/` directory and uses `update_api.py` to auto-generate language bindings from C API headers.

**Key Components:**
| Component | File | Purpose |
|-----------|------|---------|
| Build Utilities | `mk_util.py` | Compiler detection, platform detection, file operations [scripts/mk_util.py:28-267]() |
| Project Definition | `mk_project.py` | Component hierarchy and dependencies [scripts/mk_project.py:27-109]() |
| Python Build | `mk_make.py` | Entry point for Python build system [scripts/mk_make.py:1-21]() |
| CMake Build | `CMakeLists.txt` | Modern declarative build configuration [CMakeLists.txt:1-163]() |
| API Generator | `update_api.py` | Binding generation from C headers [scripts/update_api.py:117-149]() |

Sources: [scripts/mk_util.py:1-267](), [scripts/mk_project.py:1-109](), [scripts/mk_make.py:1-21](), [CMakeLists.txt:1-163](), [scripts/update_api.py:1-149]()

## Build System Architecture (Python-Based)

```mermaid
graph TB
    subgraph "Build Entry Points"
        MkMake["mk_make.py<br/>Entry point"]
        MkWinDist["mk_win_dist.py<br/>Windows packaging"]
        MkUnixDist["mk_unix_dist.py<br/>Unix packaging"]
    end
    
    subgraph "Core Build Infrastructure"
        MkUtil["mk_util.py<br/>Build utilities"]
        MkProject["mk_project.py<br/>Component definitions"]
        
        subgraph "MkUtil Functions"
            CompilerDetect["Compiler Detection<br/>test_cxx_compiler()<br/>test_c_compiler()"]
            PlatformDetect["Platform Detection<br/>is_windows()<br/>is_linux()<br/>is_osx()"]
            VersionMgmt["Version Management<br/>init_version()<br/>set_version()"]
            TestingFns["Testing Functions<br/>test_cxx_compiler()<br/>test_gmp()"]
        end
        
        subgraph "Component System"
            InitProjectDef["init_project_def()"]
            AddLib["add_lib()<br/>add_exe()<br/>add_dll()"]
        end
    end
    
    subgraph "Build Outputs"
        Makefile["Makefile<br/>(Unix)"]
        VSProj["Visual Studio<br/>Project Files"]
        APIBindings["API Bindings<br/>Generated Code"]
    end
    
    MkMake --> MkUtil
    MkMake --> MkProject
    
    MkUtil --> CompilerDetect
    MkUtil --> PlatformDetect
    MkUtil --> VersionMgmt
    MkUtil --> TestingFns
    
    MkProject --> InitProjectDef
    InitProjectDef --> AddLib
    
    MkMake --> Makefile
    MkMake --> VSProj
    MkMake --> APIBindings
```

The Python build system is orchestrated by `mk_make.py`, which imports `mk_util.py` for build utilities and `mk_project.py` for component definitions. The system performs:

1. **Platform Detection**: [scripts/mk_util.py:143-175]() detects the operating system using helper functions like `is_windows()` and `is_osx()`.
2. **Compiler Detection**: [scripts/mk_util.py:260-275]() tests C++ and C compilers using `test_cxx_compiler()` and `test_c_compiler()`.
3. **Dependency Resolution**: [scripts/mk_project.py:27-102]() explicitly defines the library hierarchy using `add_lib()`.
4. **Build Generation**: Creates Makefiles or Visual Studio projects based on platform configuration.

**Version Management**: [scripts/mk_project.py:10-25]() reads the version from `scripts/VERSION.txt` and initializes it via `init_version()`.

For details, see [Build System Architecture](#11.1).

Sources: [scripts/mk_util.py:143-275](), [scripts/mk_project.py:10-102](), [scripts/mk_make.py:1-21]()

## CMake Build System

```mermaid
graph TB
    subgraph "CMake Entry Points"
        RootCMake["CMakeLists.txt<br/>Root configuration"]
        SrcCMake["src/CMakeLists.txt<br/>Component traversal"]
    end
    
    subgraph "CMake Modules"
        Z3AddComponent["cmake/z3_add_component.cmake<br/>z3_add_component()"]
        GitUtils["cmake/git_utils.cmake<br/>get_git_head_hash()"]
    end
    
    subgraph "Version Management"
        VersionFile["scripts/VERSION.txt<br/>4.15.4.0"]
        GitHash["Git Hash<br/>Z3GITHASH"]
    end
    
    subgraph "Component CMakeLists"
        UtilCMake["src/util/CMakeLists.txt"]
        APICMake["src/api/CMakeLists.txt"]
    end
    
    subgraph "Build Targets"
        LibZ3["libz3<br/>Shared/Static Library"]
        Z3Exe["z3<br/>Command-line tool"]
        Bindings["Language Bindings<br/>Python, Java, .NET, ML"]
    end
    
    RootCMake --> VersionFile
    RootCMake --> Z3AddComponent
    RootCMake --> GitUtils
    
    RootCMake --> SrcCMake
    SrcCMake --> UtilCMake
    SrcCMake --> APICMake
    
    APICMake --> LibZ3
    APICMake --> Z3Exe
    APICMake --> Bindings
```

The CMake build system provides a modern, declarative approach to building Z3. Key features:

**Version Management**: [CMakeLists.txt:6-16]() reads the version from `scripts/VERSION.txt` and sets `Z3_VERSION`. Git integration [CMakeLists.txt:46-106]() optionally includes git hash and description in the version string.

**Build Configuration**: [CMakeLists.txt:126-152]() supports multiple build types including `Debug`, `Release`, and `RelWithDebInfo`.

**Component System**: The `add_subdirectory` calls in `src/CMakeLists.txt` mirror the dependency order in `mk_project.py` [src/CMakeLists.txt:4-79]().

**Library Versioning**: The `libz3` target sets `VERSION` and `SOVERSION` properties for proper shared library naming [src/CMakeLists.txt:126-127]().

For details, see [Build System Architecture](#11.1).

Sources: [CMakeLists.txt:6-152](), [src/CMakeLists.txt:4-127](), [README-CMake.md:1-74]()

## Component System and Dependencies

The component system is defined in `init_project_def()` [scripts/mk_project.py:27-109](). Each component is added using helper functions:

**Component Types**:
- `add_lib(name, deps, path)`: Creates a library component.
- `add_exe(name, deps, exe_name)`: Creates an executable like `z3` shell [scripts/mk_project.py:102]().
- `add_dll(name, deps, path, dll_name)`: Creates a shared library like `libz3` [scripts/mk_project.py:104]().

**Core Component Hierarchy**:

| Layer | Components | Dependencies |
|-------|------------|--------------|
| Foundation | `util`, `polynomial`, `interval` | Minimal [scripts/mk_project.py:29-31]() |
| AST | `ast`, `params`, `rewriter`, `model` | Foundation [scripts/mk_project.py:37-45]() |
| SAT | `sat`, `nlsat` | AST, params [scripts/mk_project.py:48-49]() |
| SMT | `smt`, `sat_smt` | SAT, AST, Model [scripts/mk_project.py:71-73]() |
| Muz (Fixedpoint) | `muz`, `spacer`, `fp` | SMT, SAT, QE [scripts/mk_project.py:83-92]() |
| API | `api`, `api_dll` | Portfolio, Opt, Solver [scripts/mk_project.py:100-104]() |

Sources: [scripts/mk_project.py:27-109]()

## API Generation System

The API generation system is implemented in `update_api.py` [scripts/update_api.py:1-35](). It parses C API header files to generate bindings for multiple languages.

**Type Mapping**: [scripts/update_api.py:75-96]() defines how C types map to Python (`Type2PyStr`), .NET (`Type2Dotnet`), and ML (`Type2ML`).

**Function Metadata**: [scripts/update_api.py:37-44]() uses constants like `IN`, `OUT`, and `IN_ARRAY` to describe parameter directions and types for the generator.

**Language Specific Generation**:
- **Java**: Generates `Native.java` and bridge `Native.cpp` code [src/api/java/CMakeLists.txt:16-34]().
- **ML/OCaml**: Generates native wrappers used in `z3.ml` and `z3.mli` [src/api/ml/z3.ml:13-206]().

For details, see [API Generation System](#11.3).

Sources: [scripts/update_api.py:11-149](), [src/api/java/CMakeLists.txt:16-34](), [src/api/ml/z3.ml:1-206]()

## CI/CD and Testing

Z3 maintains extensive CI/CD pipelines for cross-platform validation and release management.

**Testing Infrastructure**:
- **Native Tests**: The `test` executable [scripts/mk_project.py:103]() exercises core logic.
- **API Examples**: Multi-language examples like `ml_example.ml` [examples/ml/ml_example.ml:27-201]() serve as integration tests.
- **GitHub Actions**: Workflows handle multi-platform builds and testing strategies.

**Release Process**:
- **Release Notes**: Maintained in `RELEASE_NOTES.md` [RELEASE_NOTES.md:1-100]().
- **Artifact Generation**: Packaging scripts for Windows and Unix distributions.

For details, see [CI/CD Pipeline](#11.2).

Sources: [scripts/mk_project.py:103](), [examples/ml/ml_example.ml:1-201](), [RELEASE_NOTES.md:1-100]()

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [README-CMake.md](README-CMake.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [cmake/target_arch_detect.cmake](cmake/target_arch_detect.cmake)
- [cmake/z3_add_component.cmake](cmake/z3_add_component.cmake)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [examples/python/CMakeLists.txt](examples/python/CMakeLists.txt)
- [scripts/build-win-signed-cmake.yml](scripts/build-win-signed-cmake.yml)
- [scripts/build-win-signed.yml](scripts/build-win-signed.yml)
- [scripts/mk_consts_files.py](scripts/mk_consts_files.py)
- [scripts/mk_copyright.py](scripts/mk_copyright.py)
- [scripts/mk_def_file.py](scripts/mk_def_file.py)
- [scripts/mk_genfile_common.py](scripts/mk_genfile_common.py)
- [scripts/mk_gparams_register_modules_cpp.py](scripts/mk_gparams_register_modules_cpp.py)
- [scripts/mk_install_tactic_cpp.py](scripts/mk_install_tactic_cpp.py)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_mem_initializer_cpp.py](scripts/mk_mem_initializer_cpp.py)
- [scripts/mk_nuget_task.py](scripts/mk_nuget_task.py)
- [scripts/mk_pat_db.py](scripts/mk_pat_db.py)
- [scripts/mk_project.py](scripts/mk_project.py)
- [scripts/mk_unix_dist.py](scripts/mk_unix_dist.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/mk_win_dist.py](scripts/mk_win_dist.py)
- [scripts/mk_win_dist_cmake.py](scripts/mk_win_dist_cmake.py)
- [scripts/pyg2hpp.py](scripts/pyg2hpp.py)
- [scripts/tests/test_update_api.py](scripts/tests/test_update_api.py)
- [scripts/update_api.py](scripts/update_api.py)
- [scripts/update_header_guards.py](scripts/update_header_guards.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/api/CMakeLists.txt](src/api/CMakeLists.txt)
- [src/api/java/CMakeLists.txt](src/api/java/CMakeLists.txt)
- [src/api/julia/CMakeLists.txt](src/api/julia/CMakeLists.txt)
- [src/api/ml/CMakeLists.txt](src/api/ml/CMakeLists.txt)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/python/CMakeLists.txt](src/api/python/CMakeLists.txt)
- [src/ast/pattern/CMakeLists.txt](src/ast/pattern/CMakeLists.txt)
- [src/ast/scoped_proof.h](src/ast/scoped_proof.h)
- [src/muz/ddnf/ddnf.cpp](src/muz/ddnf/ddnf.cpp)
- [src/muz/ddnf/ddnf.h](src/muz/ddnf/ddnf.h)
- [src/muz/fp/dl_register_engine.cpp](src/muz/fp/dl_register_engine.cpp)
- [src/opt/CMakeLists.txt](src/opt/CMakeLists.txt)
- [src/opt/opt_lns.cpp](src/opt/opt_lns.cpp)
- [src/opt/opt_lns.h](src/opt/opt_lns.h)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)
- [src/test/ddnf.cpp](src/test/ddnf.cpp)

</details>



This page documents the internal architecture of Z3's build infrastructure, focusing on the Python-based component system (`mk_util.py`, `mk_project.py`), the CMake build system, and the mechanisms for cross-platform and cross-architecture builds.

## Overview

Z3 employs two primary build systems that coexist in the codebase:

1.  **Python-based Build System**: The original system using `mk_make.py` and `mk_util.py` to generate platform-specific build files (Makefiles or Visual Studio projects). This system is used for official releases and NuGet/Python packaging [scripts/mk_util.py:1-8]().
2.  **CMake Build System**: A modern, cross-platform system using `CMakeLists.txt` for better integration with IDEs and standardized C++ toolchains [CMakeLists.txt:1-10]().

Sources: [scripts/mk_util.py:1-8](), [CMakeLists.txt:1-10]()

## Python Build System Architecture

The Python build system is organized into a core utility layer (`mk_util.py`), a project definition layer (`mk_project.py`), and a generation entry point (`mk_make.py`).

**Build System Component Interaction**

```mermaid
graph TD
    subgraph "Entry Point"
        MK_MAKE["mk_make.py<br/>Entry Point"]
    end

    subgraph "Core Utilities (mk_util.py)"
        PLATFORM["Platform Detection<br/>IS_WINDOWS, IS_LINUX, IS_OSX"]
        COMPILER["Compiler Detection<br/>test_cxx_compiler(), test_fpmath()"]
        COMP_CLASS["Component Class<br/>Dependency Tracking"]
        GEN_MAKE["mk_makefile()<br/>Makefile Generation"]
        GEN_VS["mk_vs_proj()<br/>VS Project Generation"]
    end

    subgraph "Project Definition (mk_project.py)"
        INIT_PROJ["init_project_def()<br/>Component Registry"]
        ADD_LIB["add_lib()<br/>Library Registration"]
        ADD_EXE["add_exe()<br/>Executable Registration"]
    end

    MK_MAKE --> PLATFORM
    MK_MAKE --> INIT_PROJ
    INIT_PROJ --> ADD_LIB
    INIT_PROJ --> ADD_EXE
    ADD_LIB --> COMP_CLASS
    ADD_EXE --> COMP_CLASS
    COMP_CLASS --> GEN_MAKE
    COMP_CLASS --> GEN_VS
```

Sources: [scripts/mk_util.py:68-79](), [scripts/mk_util.py:259-315](), [scripts/mk_project.py:27-109]()

### Component Management (`mk_util.py`)

The `Component` class is the fundamental unit of the build system. It tracks source files, dependencies, and installation requirements.

*   **Dependency Resolution**: The `find_all_deps()` function recursively flattens the dependency graph to ensure correct linking order.
*   **File Discovery**: `Component.find_file()` implements a search strategy to locate headers within the component's own directory or its dependencies' directories.

Sources: [scripts/mk_util.py:1023-1102]()

### Project Definition (`mk_project.py`)

The `init_project_def()` function [scripts/mk_project.py:27-109]() defines the entire Z3 architecture by registering libraries and executables. It also initializes the version by reading from `VERSION.txt` [scripts/mk_project.py:10-24]().

| Component Type | Registration Function | Purpose |
| :--- | :--- | :--- |
| **Library** | `add_lib(name, deps, path)` | Defines a static or shared C++ library [scripts/mk_project.py:29-101]() |
| **Executable** | `add_exe(name, deps, exe_name)` | Defines a standalone binary like `z3` or `test-z3` [scripts/mk_project.py:102-103]() |
| **DLL/Shared Lib** | `add_dll(name, deps, path, ...)` | Defines the main `libz3` shared object [scripts/mk_project.py:104-109]() |

Sources: [scripts/mk_project.py:10-109]()

## CMake Build System

The CMake system provides a standardized alternative to the Python scripts. It uses a root `CMakeLists.txt` [CMakeLists.txt:1-161]() and component-specific `CMakeLists.txt` files (e.g., `src/api/CMakeLists.txt`).

**CMake Build Data Flow**

```mermaid
graph LR
    subgraph "Input Space"
        VERSION["VERSION.txt"]
        GIT["Git Repository"]
    end

    subgraph "CMake Configuration"
        ROOT_C["CMakeLists.txt<br/>project(Z3)"]
        GIT_U["git_utils.cmake<br/>get_git_head_hash()"]
        COMP_M["z3_add_component.cmake<br/>Macro Definition"]
    end

    subgraph "Output Space"
        LIBZ3["libz3 (Shared/Static)"]
        SHELL["z3 Executable"]
    end

    VERSION --> ROOT_C
    GIT --> GIT_U
    GIT_U --> ROOT_C
    ROOT_C --> COMP_M
    COMP_M --> LIBZ3
    COMP_M --> SHELL
```

Sources: [CMakeLists.txt:1-10](), [CMakeLists.txt:45-107]()

### Key CMake Features
*   **Version Detection**: Automatically reads version components from `scripts/VERSION.txt` [CMakeLists.txt:6-10]().
*   **Git Integration**: Uses `git_utils.cmake` to embed the git hash and description into the binary version string [CMakeLists.txt:45-107]().
*   **Pollution Check**: Enforces out-of-source builds to prevent cluttering the source tree with Python build artifacts [CMakeLists.txt:19-37]().
*   **Library Versioning**: Sets `SOVERSION` and `VERSION` properties for proper shared library naming on ELF and Darwin platforms [src/CMakeLists.txt:118-127]().

Sources: [CMakeLists.txt:6-107](), [src/CMakeLists.txt:118-127]()

## Cross-Platform and Cross-Architecture Builds

Z3 is designed to build on Windows, Linux, macOS, FreeBSD, and specialized environments like WebAssembly (via Emscripten).

### Platform Detection Logic
`mk_util.py` detects the host platform using `os.name` and `os.uname()` [scripts/mk_util.py:644-679]().

*   **Windows**: Detected via `os.name == 'nt'` [scripts/mk_util.py:644](). Sets `IS_WINDOWS = True`.
*   **Linux/macOS**: Detected via `os.uname()` [scripts/mk_util.py:652-675](). Sets `IS_LINUX` or `IS_OSX`.
*   **ARM64**: Specifically detected to handle Apple Silicon and ARM servers [scripts/mk_util.py:678-679]().

Sources: [scripts/mk_util.py:68-79](), [scripts/mk_util.py:644-679]()

### Architecture-Specific Optimizations
The build system tests for hardware features during the configuration phase:
*   **Floating-Point Math**: `test_fpmath()` [scripts/mk_util.py:285-315]() checks for SSE, SSE2, and ARM VFP support by attempting to compile small test snippets.
*   **Control Flow Guard (CFG)**: On Windows, `GUARD_CF` [scripts/mk_util.py:115]() is enabled for security, and `validate_guard_cf_compatibility()` ensures it doesn't conflict with incompatible flags.

Sources: [scripts/mk_util.py:285-315](), [scripts/mk_util.py:115]()

## Language Bindings and Packaging

The build system orchestrates the generation and compilation of multiple language bindings.

### API Generation (`update_api.py`)
The `update_api.py` script is a critical utility that parses Z3 API headers to generate glue code for various bindings [scripts/update_api.py:1-17](). It maps C types to Python, .NET, and ML equivalents [scripts/update_api.py:75-95]().

Sources: [scripts/update_api.py:1-95]()

### NuGet Packaging
`scripts/mk_nuget_task.py` [scripts/mk_nuget_task.py:1-191]() automates the creation of .NET NuGet packages.
*   **Multi-Runtime Support**: It collects `libz3` binaries for `win-x64`, `linux-x64`, `osx-arm64`, etc., and places them in the appropriate `runtimes/` directory of the package [scripts/mk_nuget_task.py:24-35](), [scripts/mk_nuget_task.py:89-124]().
*   **Spec Generation**: Dynamically creates `.nuspec` files with metadata including git repository information [scripts/mk_nuget_task.py:136-170]().

Sources: [scripts/mk_nuget_task.py:24-170]()

### OCaml Bindings
The OCaml (ML) interface [src/api/ml/z3.ml:1-50]() provides a native wrapper for the Z3 API. The build system detects the OCaml environment and generates the `z3native` stubs required for the FFI.

Sources: [src/api/ml/z3.ml:1-50](), [src/api/ml/z3.mli:1-102]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Windows.yml](.github/workflows/Windows.yml)
- [.github/workflows/a3-python.lock.yml](.github/workflows/a3-python.lock.yml)
- [.github/workflows/academic-citation-tracker.lock.yml](.github/workflows/academic-citation-tracker.lock.yml)
- [.github/workflows/agentics-maintenance.yml](.github/workflows/agentics-maintenance.yml)
- [.github/workflows/android-build.yml](.github/workflows/android-build.yml)
- [.github/workflows/api-coherence-checker.lock.yml](.github/workflows/api-coherence-checker.lock.yml)
- [.github/workflows/build-z3-cache.yml](.github/workflows/build-z3-cache.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-conventions-analyzer.lock.yml](.github/workflows/code-conventions-analyzer.lock.yml)
- [.github/workflows/code-conventions-analyzer.md](.github/workflows/code-conventions-analyzer.md)
- [.github/workflows/code-simplifier.lock.yml](.github/workflows/code-simplifier.lock.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/cross-build.yml](.github/workflows/cross-build.yml)
- [.github/workflows/csa-analysis.lock.yml](.github/workflows/csa-analysis.lock.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/issue-backlog-processor.lock.yml](.github/workflows/issue-backlog-processor.lock.yml)
- [.github/workflows/memory-safety-report.lock.yml](.github/workflows/memory-safety-report.lock.yml)
- [.github/workflows/memory-safety.yml](.github/workflows/memory-safety.yml)
- [.github/workflows/msvc-static-build-clang-cl.yml](.github/workflows/msvc-static-build-clang-cl.yml)
- [.github/workflows/msvc-static-build.yml](.github/workflows/msvc-static-build.yml)
- [.github/workflows/nightly-validation.yml](.github/workflows/nightly-validation.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/ocaml.yaml](.github/workflows/ocaml.yaml)
- [.github/workflows/release-notes-updater.lock.yml](.github/workflows/release-notes-updater.lock.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tactic-to-simplifier.lock.yml](.github/workflows/tactic-to-simplifier.lock.yml)
- [.github/workflows/wasm-release.yml](.github/workflows/wasm-release.yml)
- [.github/workflows/wasm.yml](.github/workflows/wasm.yml)
- [.github/workflows/workflow-suggestion-agent.lock.yml](.github/workflows/workflow-suggestion-agent.lock.yml)
- [MODULE.bazel](MODULE.bazel)
- [scripts/VERSION.txt](scripts/VERSION.txt)
- [scripts/update_version.py](scripts/update_version.py)
- [src/ast/rewriter/CMakeLists.txt](src/ast/rewriter/CMakeLists.txt)
- [src/math/lp/lar_constraints.h](src/math/lp/lar_constraints.h)
- [src/math/lp/lp_api.h](src/math/lp/lp_api.h)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/api.cpp](src/test/api.cpp)
- [src/test/main.cpp](src/test/main.cpp)
- [src/test/seq_rewriter.cpp](src/test/seq_rewriter.cpp)

</details>



This page documents Z3's Continuous Integration and Continuous Deployment (CI/CD) infrastructure, including GitHub Actions workflows, nightly builds, release processes, test suites, and agentic automation workflows.

## Purpose and Scope

Z3's CI/CD pipeline automates the building, testing, and distribution of the solver across a wide array of platforms and architectures. The system is designed to handle:

- **Nightly Builds**: Automated daily builds that track the `master` branch and publish pre-releases.
- **Release Builds**: Manually triggered workflows for versioned releases to GitHub, NuGet, and PyPI.
- **Multi-platform support**: Windows (x86, x64, ARM64), Linux (x64, ARM64), macOS (x64, ARM64), and WebAssembly (Wasm/JS).
- **Automated Testing**: Execution of unit tests and regression benchmarks (`z3test`) on every build.
- **Agentic Workflows**: LLM-powered agents that perform code analysis, maintain release notes, and suggest architectural improvements.

## Pipeline Architecture Overview

Z3 has migrated its primary CI/CD infrastructure to **GitHub Actions**. The architecture consists of several specialized workflows defined in `.github/workflows/`.

```mermaid
graph TB
    subgraph "Triggers"
        Cron["Scheduled (Cron)"]
        Dispatch["workflow_dispatch (Manual)"]
        ReleaseEvent["Release Published"]
    end
    
    subgraph "Primary Workflows"
        Nightly["nightly.yml<br/>Nightly Build"]
        Release["release.yml<br/>Release Build"]
        Docs["docs.yml<br/>Documentation"]
        Maint["agentics-maintenance.yml<br/>Cleanup"]
    end
    
    subgraph "Build & Test Matrix"
        MacBuild["Mac Build (x64/ARM64)<br/>mk_unix_dist.py"]
        UbuntuBuild["Ubuntu Build (x64/ARM64)<br/>mk_unix_dist.py"]
        WinBuild["Windows Build<br/>MSVC / CMake"]
        WasmBuild["Wasm/JS Build<br/>Emscripten"]
    end
    
    subgraph "Validation"
        Z3Test["z3test<br/>test_benchmarks.py"]
        HeaderPad["macOS Headerpad<br/>install_name_tool"]
    end
    
    subgraph "Publishing"
        GHRelease["GitHub Releases"]
        NuGet["NuGet.org"]
        PyPI["PyPI"]
        GHPages["GitHub Pages (Docs)"]
    end

    Cron --> Nightly
    Dispatch --> Nightly
    Dispatch --> Release
    ReleaseEvent --> Docs
    
    Nightly --> MacBuild
    Nightly --> UbuntuBuild
    Release --> MacBuild
    Release --> UbuntuBuild
    Release --> WinBuild
    
    MacBuild --> HeaderPad
    UbuntuBuild --> Z3Test
    
    HeaderPad --> GHRelease
    Z3Test --> GHRelease
    
    Release --> NuGet
    Release --> PyPI
    Docs --> GHPages
    Nightly --> Maint
```

Sources: [.github/workflows/nightly.yml:1-7](), [.github/workflows/release.yml:1-20](), [.github/workflows/docs.yml:1-6](), [.github/workflows/agentics-maintenance.yml:36-41]()

## Version Management

Z3 maintains versioning through a combination of static files and dynamic script updates.

| Component | Source/Mechanism | Implementation |
|-----------|------------------|----------------|
| **Master Version** | `scripts/VERSION.txt` | Central source for all build systems. |
| **Nightly Version** | `nightly.yml` ENV | Uses `MAJOR`, `MINOR`, `PATCH` env vars. [.github/workflows/nightly.yml:27-29]() |
| **Release Version** | `release.yml` ENV | Uses `RELEASE_VERSION` env var. [.github/workflows/release.yml:26]() |
| **Update Script** | `update_version.py` | Synchronizes version strings across the codebase. |

## Build and Validation Strategy

### Multi-Platform Distribution
Z3 uses `scripts/mk_unix_dist.py` to package Unix-like distributions. This script handles the compilation of the C++ core, generation of API wrappers, and zipping of the final artifacts.

- **macOS Validation**: A specific validation step ensures that the `libz3.dylib` has sufficient `headerpad` for `install_name_tool`. This is critical for tools like `setup-z3` that relocate the library. [.github/workflows/nightly.yml:149-174]()
- **macOS Architecture**: The pipeline explicitly validates that artifacts for x64 are `x86_64` and ARM64 are `arm64` using `lipo -archs`. [.github/workflows/nightly.yml:54-65]()
- **Ubuntu ARM64**: Uses the `arm-gnu-toolchain` for cross-compilation on `ubuntu-latest` runners.

### Test Suites
Z3 employs two primary testing mechanisms during CI:

1.  **Internal Unit Tests**: Defined in `src/test/main.cpp`. These tests are categorized using X-macros into `FOR_EACH_ALL_TEST` (standard tests) and `FOR_EACH_EXTRA_TEST` (explicitly named tests). [src/test/main.cpp:47-211]()
2.  **External Regressions (`z3test`)**: The pipeline clones the `Z3Prover/z3test` repository and runs `test_benchmarks.py` against the freshly built binary using SMT-LIB2 benchmarks. [.github/workflows/release.yml:64-68]()

```mermaid
graph LR
    subgraph "Validation Logic"
        direction TB
        UT["Unit Tests<br/>tst_ast(), tst_smt_context()"]
        RT["Regression Tests<br/>test_benchmarks.py"]
    end
    
    subgraph "Code Entities"
        MainTest["src/test/main.cpp"]
        Z3Binary["build-dist/z3"]
        CmakeTest["src/test/CMakeLists.txt"]
    end
    
    MainTest -- "defines" --> UT
    CmakeTest -- "builds" --> MainTest
    Z3Binary -- "input to" --> RT
```

Sources: [src/test/main.cpp:47-211](), [.github/workflows/release.yml:64-68](), [src/test/CMakeLists.txt:12-174]()

## Documentation Pipeline

The `docs.yml` workflow automates the generation and deployment of Z3's API documentation.

1.  **Go Documentation**: Built using `doc/mk_go_doc.py`. [.github/workflows/docs.yml:34]()
2.  **Multi-Language API**: Built using `doc/mk_api_doc.py`, covering Python and C++. [.github/workflows/docs.yml:91]()
3.  **OCaml**: Generated via `ocamldoc` after a native build with OCaml bindings enabled. [.github/workflows/docs.yml:94]()
4.  **WebAssembly/JS**: Uses `emsdk` to build the TypeScript and Wasm components, followed by documentation generation. [.github/workflows/docs.yml:108-125]()

The final artifacts are deployed to the `z3prover.github.io` repository. [.github/workflows/docs.yml:133-140]()

Sources: [.github/workflows/docs.yml:34-140]()

## Agentic Automation Workflows

Z3 utilizes LLM-powered agents (via `gh-aw`) to perform high-level maintenance tasks. These agents run on schedules and interact with the repository via Issues and Discussions.

### Core Agents

| Agent Name | Workflow File | Primary Responsibility |
|------------|---------------|------------------------|
| **Code Conventions Analyzer** | `code-conventions-analyzer.lock.yml` | Identifies opportunities for refactoring to `std::initializer_list<T>`. [.github/workflows/code-conventions-analyzer.md:41-48]() |
| **API Coherence Checker** | `api-coherence-checker.lock.yml` | Ensures consistency across multi-language bindings including Rust. [.github/workflows/api-coherence-checker.lock.yml:26]() |
| **Release Notes Updater** | `release-notes-updater.lock.yml` | Generates weekly updates based on changes since the last release. [.github/workflows/release-notes-updater.lock.yml:26]() |
| **Workflow Suggestion Agent** | `workflow-suggestion-agent.lock.yml` | Suggests new agentic workflows to add to the repository. [.github/workflows/workflow-suggestion-agent.lock.yml:26]() |
| **Python Code Analysis** | `a3-python.lock.yml` | Analyzes Python code using the `a3-python` tool to identify bugs. [.github/workflows/a3-python.lock.yml:26]() |

### Maintenance Workflow
The `agentics-maintenance.yml` workflow handles cleanup for expiring "safe outputs" and repository maintenance features like closing expired issues or discussions. [.github/workflows/agentics-maintenance.yml:24-36]()

```mermaid
graph TD
    subgraph "Agentic Logic"
        LLM["LLM Agent Context"]
        Tools["Safe Output Tools<br/>create-issue, create-discussion"]
    end
    
    subgraph "Z3 Source"
        CPP["src/**/*.cpp"]
        H["src/**/*.h"]
    end
    
    subgraph "Refactoring Targets"
        InitList["std::initializer_list"]
    end

    CPP --> LLM
    H --> LLM
    LLM -- "Analyze Patterns" --> InitList
    InitList -- "Propose Change" --> Tools
```

Sources: [.github/workflows/code-conventions-analyzer.md:85-110](), [.github/workflows/agentics-maintenance.yml:90-146]()

## Release Process

The `release.yml` workflow is the definitive process for creating a Z3 release. It is manually triggered via `workflow_dispatch`.

- **Publishing Options**: Supports publishing to GitHub Releases, NuGet.org, and PyPI. [.github/workflows/release.yml:4-20]()
- **Artifact Retention**: Release artifacts are kept for 7 days (vs 2 days for nightly). [.github/workflows/release.yml:75]()
- **Validation**: Includes macOS headerpad validation and benchmark testing against the `z3test` regression suite. [.github/workflows/release.yml:68, 155-179]()

Sources: [.github/workflows/release.yml:1-26](), [.github/workflows/release.yml:68-75]()

---

# Page: API Generation System

# API Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyodide-pypi.yml](.github/workflows/pyodide-pypi.yml)
- [.gitignore](.gitignore)
- [cmake/modules/DotnetImports.props.in](cmake/modules/DotnetImports.props.in)
- [cmake/modules/FindDotnet.cmake](cmake/modules/FindDotnet.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/dotnet/CMakeLists.txt](examples/dotnet/CMakeLists.txt)
- [examples/dotnet/README](examples/dotnet/README)
- [examples/dotnet/dotnet.csproj](examples/dotnet/dotnet.csproj)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [scripts/mk_consts_files.py](scripts/mk_consts_files.py)
- [scripts/mk_def_file.py](scripts/mk_def_file.py)
- [scripts/mk_genfile_common.py](scripts/mk_genfile_common.py)
- [scripts/mk_gparams_register_modules_cpp.py](scripts/mk_gparams_register_modules_cpp.py)
- [scripts/mk_install_tactic_cpp.py](scripts/mk_install_tactic_cpp.py)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_mem_initializer_cpp.py](scripts/mk_mem_initializer_cpp.py)
- [scripts/mk_pat_db.py](scripts/mk_pat_db.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/pyg2hpp.py](scripts/pyg2hpp.py)
- [scripts/update_api.py](scripts/update_api.py)
- [src/api/dotnet/CMakeLists.txt](src/api/dotnet/CMakeLists.txt)
- [src/api/dotnet/Microsoft.Z3.Sharp.pc.in](src/api/dotnet/Microsoft.Z3.Sharp.pc.in)
- [src/api/dotnet/Microsoft.Z3.csproj.in](src/api/dotnet/Microsoft.Z3.csproj.in)
- [src/api/dotnet/Microsoft.Z3.props](src/api/dotnet/Microsoft.Z3.props)
- [src/api/dotnet/Microsoft.Z3.targets](src/api/dotnet/Microsoft.Z3.targets)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/python/pyproject.toml](src/api/python/pyproject.toml)
- [src/api/python/setup.py](src/api/python/setup.py)

</details>



## Purpose and Scope

The API Generation System is responsible for automatically generating language bindings for Z3's stable C API. It parses the C API header files and produces idiomatic bindings for Python, .NET, Java, and OCaml. This system ensures consistency across language bindings while minimizing manual maintenance overhead.

The primary entry point for this system is `update_api.py`, which acts as the orchestrator for parsing headers and invoking language-specific generators [scripts/update_api.py:1-17]().

## Architecture Overview

The API generation system follows a parse-and-generate architecture where a single source of truth (`z3_api.h` and other headers) is transformed into multiple language-specific outputs.

Title: API Generation System Architecture
```mermaid
graph TB
    subgraph "Input Space"
        z3_api_h["z3_api.h<br/>(C API Headers)"]
        z3_fpa_h["z3_fpa.h<br/>(Theory Headers)"]
    end
    
    subgraph "Code Entity Space: update_api.py"
        APITypes["class APITypes<br/>(Type ID Management)"]
        def_Types["APITypes.def_Types()<br/>(Regex Parser)"]
        Type2Str["Type2Str Map<br/>(C Type Mapping)"]
        Type2PyStr["Type2PyStr Map<br/>(Python Mapping)"]
        Type2Dotnet["Type2Dotnet Map<br/>(.NET Mapping)"]
    end
    
    subgraph "Code Entity Space: mk_genfile_common.py"
        mk_z3consts_py["mk_z3consts_py_internal()<br/>(Enum Generator)"]
        mk_z3consts_dotnet["mk_z3consts_dotnet_internal()<br/>(C# Enum Generator)"]
    end
    
    subgraph "Generated Bindings"
        z3core_py["z3core.py<br/>(Python ctypes)"]
        z3consts_py["z3consts.py<br/>(Python Constants)"]
        Native_cs["Native.cs<br/>(.NET P/Invoke)"]
        Enumerations_cs["Enumerations.cs<br/>(.NET Enums)"]
        z3native_ml["z3native.ml<br/>(OCaml Interface)"]
    end
    
    z3_api_h --> def_Types
    z3_fpa_h --> def_Types
    def_Types --> APITypes
    APITypes --> Type2Str
    APITypes --> Type2PyStr
    APITypes --> Type2Dotnet
    
    z3_api_h --> mk_z3consts_py
    z3_api_h --> mk_z3consts_dotnet
    
    Type2PyStr --> z3core_py
    mk_z3consts_py --> z3consts_py
    Type2Dotnet --> Native_cs
    mk_z3consts_dotnet --> Enumerations_cs
    APITypes --> z3native_ml
```
Sources: [scripts/update_api.py:99-148](), [scripts/mk_genfile_common.py:89-109](), [scripts/mk_make.py:14-18]()

## Type System

### Type Categories
The API generation system categorizes types into three groups, each with distinct numeric ranges used for internal tracking during the generation process [scripts/update_api.py:47-67]():
*   **Primitive Types (0-49)**: Basic types like `VOID`, `INT`, `BOOL`, and `STRING` [scripts/update_api.py:47-63]().
*   **Function Types (50-99)**: Callback and closure types, starting at `FIRST_FN_ID = 50` [scripts/update_api.py:65]().
*   **Object Types (100+)**: Opaque Z3 handles (e.g., `Z3_context`, `Z3_ast`), starting at `FIRST_OBJ_ID = 100` [scripts/update_api.py:67]().

### Type Mappings
The system maintains global mapping dictionaries to translate C types into target language types:

| C Type | Python (ctypes) | .NET | OCaml |
| :--- | :--- | :--- | :--- |
| `int` | `ctypes.c_int` | `int` | `int` |
| `unsigned` | `ctypes.c_uint` | `uint` | `int` |
| `int64_t` | `ctypes.c_longlong` | `Int64` | `int64` |
| `Z3_string` | `ctypes.c_char_p` | `string` | `string` |
| `Z3_symbol` | `Symbol` | `IntPtr` | `z3_symbol` |

Sources: [scripts/update_api.py:75-96]()

### Parameter Kinds
Function parameters are classified by directionality to automate pointer handling and array marshaling [scripts/update_api.py:37-44]():
*   `IN` (0): Input scalar.
*   `OUT` (1): Output pointer.
*   `IN_ARRAY` (3): Input array (requires a size parameter).
*   `OUT_ARRAY` (4): Output array (requires capacity and size parameters).
*   `OUT_MANAGED_ARRAY` (6): Array allocated by Z3 that the client must manage.

## API Parsing Process

### Type Definition Extraction
The class `APITypes` handles the registration of new Z3 types found in headers [scripts/update_api.py:99-102](). It uses two primary regex patterns:
1.  `def_Type`: Matches definitions like `def_Type('Z3_ast', 'Z3_ast', 'Ast')` [scripts/update_api.py:119]().
2.  `Z3_DECLARE_CLOSURE`: Matches callback definitions to generate functional types [scripts/update_api.py:120]().

### Constant Generation (`mk_genfile_common.py`)
Constants and enumerations are generated by parsing C headers for `typedef enum` blocks. 

Title: Enum Extraction Data Flow
```mermaid
graph LR
    subgraph "Parser State: mk_genfile_common.py"
        SEARCHING["SEARCHING<br/>(Looking for 'typedef enum')"]
        FOUND_ENUM["FOUND_ENUM<br/>(Found start, looking for '{')"]
        IN_ENUM["IN_ENUM<br/>(Parsing members)"]
    end
    
    z3_api_h["z3_api.h"] --> SEARCHING
    SEARCHING -- "typedef enum" --> FOUND_ENUM
    FOUND_ENUM -- "{" --> IN_ENUM
    IN_ENUM -- "member = value" --> IN_ENUM
    IN_ENUM -- "}" --> SEARCHING
    
    IN_ENUM -- "Output" --> z3consts_py["z3consts.py"]
    IN_ENUM -- "Output" --> Enumerations_cs["Enumerations.cs"]
```
Sources: [scripts/mk_genfile_common.py:113-117](), [scripts/mk_genfile_common.py:150-167]()

## Language Binding Generation

### Python Binding Generation
The Python generator produces `z3core.py` and `z3consts.py`.
*   **`z3core.py`**: Contains the `ctypes` function prototypes. It automates error checking by wrapping calls to check `Z3_get_error_code` [scripts/update_api.py:11-17]().
*   **`z3consts.py`**: Contains all enumeration values exported from the C API [scripts/mk_genfile_common.py:107-109]().

### .NET Binding Generation
The .NET generator produces `Native.cs` and `Enumerations.cs`.
*   **`Native.cs`**: Uses `[DllImport]` to link to `libz3.dll`. It maps `OUT` parameters to C# `out` or `ref` keywords [scripts/update_api.py:223-231]().
*   **`Enumerations.cs`**: Generated via `mk_z3consts_dotnet_internal`, creating C# `enum` types [scripts/mk_genfile_common.py:173-180]().
*   **Build Integration**: The `src/api/dotnet/CMakeLists.txt` file defines the custom commands that trigger `update_api.py` and `mk_consts_files.py` [src/api/dotnet/CMakeLists.txt:11-39]().

### OCaml Binding Generation
The OCaml bindings (`z3native.ml`, `z3enums.ml`) handle the transition between the OCaml GC and Z3's reference counting.
*   **Context Management**: `mk_context` in OCaml handles configuration, internal error handlers, and reference counting [src/api/ml/z3.ml:41-50]().
*   **Type Mapping**: C types are mapped to OCaml equivalents (e.g., `Z3_ast` to `Z3native.ast`) [src/api/ml/z3.ml:124-125]().

## Build System Integration

The API generation is a prerequisite for compiling the language-specific components.
1.  **Initialization**: `mk_make.py` calls `init_project_def()` to locate API headers [scripts/mk_make.py:14]().
2.  **Binding Generation**: `mk_bindings(API_files)` is called to run the generation scripts [scripts/mk_make.py:18]().
3.  **Python Packaging**: The `setup.py` script for Python bindings identifies the location of generated headers and libraries to build the `z3-solver` package [src/api/python/setup.py:36-40]().

Sources: [scripts/mk_make.py:9-21](), [scripts/mk_util.py:57-66](), [src/api/python/setup.py:150-177]()

---

# Page: Command Context and SMT-LIB Interface

# Command Context and SMT-LIB Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_config_params.cpp](src/api/api_config_params.cpp)
- [src/api/api_parsers.cpp](src/api/api_parsers.cpp)
- [src/cmd_context/basic_cmds.cpp](src/cmd_context/basic_cmds.cpp)
- [src/cmd_context/cmd_context.cpp](src/cmd_context/cmd_context.cpp)
- [src/cmd_context/cmd_context.h](src/cmd_context/cmd_context.h)
- [src/cmd_context/pdecl.cpp](src/cmd_context/pdecl.cpp)
- [src/cmd_context/pdecl.h](src/cmd_context/pdecl.h)
- [src/parsers/smt2/smt2parser.cpp](src/parsers/smt2/smt2parser.cpp)
- [src/sat/sat_big.cpp](src/sat/sat_big.cpp)
- [src/sat/sat_big.h](src/sat/sat_big.h)
- [src/shell/datalog_frontend.cpp](src/shell/datalog_frontend.cpp)
- [src/shell/main.cpp](src/shell/main.cpp)
- [src/shell/opt_frontend.cpp](src/shell/opt_frontend.cpp)
- [src/shell/smtlib_frontend.cpp](src/shell/smtlib_frontend.cpp)
- [src/util/gparams.cpp](src/util/gparams.cpp)
- [src/util/gparams.h](src/util/gparams.h)
- [src/util/params.cpp](src/util/params.cpp)
- [src/util/params.h](src/util/params.h)

</details>



The **Command Context and SMT-LIB Interface** subsystem provides the high-level management for Z3's interactive sessions and its primary textual interface, SMT-LIB 2. This layer bridges the gap between raw logical engines (solvers, tactics) and the user-facing command-line interface or SMT-LIB parser.

## High-Level Architecture

The architecture centers around the `cmd_context` class, which maintains the state of a Z3 session, including declared symbols, sorts, tactics, and the current solver state.

### System Entity Map

The following diagram maps the logical components of the command interface to their primary implementation classes in the codebase.

Title: Command Context and Interface Architecture
```mermaid
graph TD
    subgraph "Interface Layer"
        Shell["z3 Shell (main.cpp)"]
        Parser["smt2::parser (smt2parser.cpp)"]
        API["api_parsers.cpp"]
    end

    subgraph "Session Management"
        CCtx["cmd_context (cmd_context.h)"]
        PMgr["pdecl_manager (pdecl.h)"]
        TMgr["tactic_manager (tactic_manager.h)"]
    end

    subgraph "Execution Engines"
        Solver["solver (solver.h)"]
        Tactic["tactic (tactic.h)"]
        Opt["opt_wrapper (cmd_context.h)"]
    end

    Shell --> Parser
    API --> Parser
    Parser --> CCtx
    CCtx --> PMgr
    CCtx --> TMgr
    CCtx --> Solver
    CCtx --> Tactic
    CCtx --> Opt
    
    CCtx -- "manages" --> FDecls["func_decls (cmd_context.h)"]
    CCtx -- "manages" --> SDecls["psort_decl (pdecl.h)"]
```
Sources: [src/cmd_context/cmd_context.h:199-218](), [src/parsers/smt2/smt2parser.cpp:39-45](), [src/shell/main.cpp:145-167](), [src/api/api_parsers.cpp:39-52]()

## Session Management: `cmd_context`

The `cmd_context` class is the central repository for an interactive session. It tracks:
*   **Declarations**: Functions and sorts defined by the user [src/cmd_context/cmd_context.h:48-70]().
*   **State**: The current check-sat state (SAT, UNSAT, UNKNOWN) [src/cmd_context/cmd_context.h:201-207]().
*   **Output Streams**: Management of regular and diagnostic output via `stream_ref` [src/cmd_context/cmd_context.h:142-156]().
*   **Parametric Declarations**: Support for polymorphic/parametric sorts and functions via the `pdecl` system, which uses `psort_inst_cache` for managing instantiations [src/cmd_context/pdecl.cpp:25-31]().

### Command Execution Flow

Title: SMT-LIB Command Execution
```mermaid
sequenceDiagram
    participant S as smt2::scanner
    participant P as smt2::parser
    participant C as cmd_context
    participant CMD as cmd (basic_cmds.cpp)
    participant SOL as solver

    P->>S: scan next token
    P->>P: identify command (e.g., "check-sat")
    P->>C: find_cmd("check-sat")
    C-->>P: return check_sat_cmd object
    P->>CMD: prepare(C)
    P->>CMD: execute(C)
    CMD->>SOL: check_sat()
    SOL-->>CMD: lbool result
    CMD->>C: set_status(result)
```
Sources: [src/parsers/smt2/smt2parser.cpp:40-45](), [src/cmd_context/cmd_context.cpp:53-54](), [src/cmd_context/basic_cmds.cpp:112-122]()

## SMT-LIB 2 Parser and Commands

Z3 implements the SMT-LIB 2.6 standard through a dedicated parser and a command-plugin architecture.

*   **Parser**: The `smt2::parser` handles S-expressions and maps them to Z3 internal `cmd` objects. It maintains an environment `m_env` for local bindings like `let` and `match` [src/parsers/smt2/smt2parser.cpp:39-53]().
*   **Basic Commands**: Implements standard SMT-LIB commands like `(assert ...)`, `(check-sat)`, and `(get-model)`. For example, `get_model_cmd` retrieves the model from the current solver or optimization context [src/cmd_context/basic_cmds.cpp:100-126]().
*   **Parametric Sorts**: The `psort` class hierarchy (e.g., `psort_app`, `psort_var`) handles sort templates that can be instantiated with concrete sorts [src/cmd_context/pdecl.cpp:163-190]().

For details on the command implementation and the parametric declaration system, see [Command Context and SMT-LIB 2 Parser](#12.1).

## Shell Frontends and External Input

The Z3 executable (`z3`) supports multiple frontends beyond SMT-LIB 2, determined by command-line flags or file extensions [src/shell/main.cpp:47-52]().

| Frontend | Flag | Implementation | Purpose |
| :--- | :--- | :--- | :--- |
| SMT-LIB 2 | `-smt2` | `smtlib_frontend.cpp` | Standard SMT solving and script execution [src/shell/smtlib_frontend.cpp:157-192]() |
| Datalog | `-dl` | `datalog_frontend.cpp` | Fixedpoint and Horn clause solving |
| DIMACS | `-dimacs` | `dimacs_frontend.cpp` | Direct SAT solving for CNF files |
| Optimization | `-lp` / `-opb` / `-wcnf` | `opt_frontend.cpp` | MaxSMT and Objective optimization using `opt::context` [src/shell/opt_frontend.cpp:92-109]() |

For details on the shell entry point and specific frontend implementations, see [Shell Frontends and DIMACS Support](#12.2).

## Global Parameters and Configuration

Z3 uses a centralized parameter management system that interacts heavily with the command context.
*   **Global Parameters**: `gparams` manages settings that affect all modules, such as `timeout` or `model` [src/util/gparams.cpp:44-73]().
*   **Normalization**: Parameter names are normalized (e.g., converting `:` or `-` to `_`) to ensure consistency across the API and SMT-LIB interface [src/util/params.cpp:27-43]().
*   **Description**: `param_descrs` provides metadata and default values for parameters, used to generate help messages [src/util/params.cpp:51-71]().

Sources: [src/shell/main.cpp:145-182](), [src/util/gparams.cpp:44-73](), [src/cmd_context/cmd_context.h:211-216](), [src/util/params.cpp:27-49]()

---

# Page: Command Context and SMT-LIB 2 Parser

# Command Context and SMT-LIB 2 Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_parsers.cpp](src/api/api_parsers.cpp)
- [src/api/api_tactic.cpp](src/api/api_tactic.cpp)
- [src/api/api_tactic.h](src/api/api_tactic.h)
- [src/ast/pb_decl_plugin.cpp](src/ast/pb_decl_plugin.cpp)
- [src/ast/pb_decl_plugin.h](src/ast/pb_decl_plugin.h)
- [src/ast/rewriter/pb_rewriter.cpp](src/ast/rewriter/pb_rewriter.cpp)
- [src/cmd_context/basic_cmds.cpp](src/cmd_context/basic_cmds.cpp)
- [src/cmd_context/cmd_context.cpp](src/cmd_context/cmd_context.cpp)
- [src/cmd_context/cmd_context.h](src/cmd_context/cmd_context.h)
- [src/cmd_context/pdecl.cpp](src/cmd_context/pdecl.cpp)
- [src/cmd_context/pdecl.h](src/cmd_context/pdecl.h)
- [src/cmd_context/tactic_cmds.cpp](src/cmd_context/tactic_cmds.cpp)
- [src/cmd_context/tactic_manager.cpp](src/cmd_context/tactic_manager.cpp)
- [src/cmd_context/tactic_manager.h](src/cmd_context/tactic_manager.h)
- [src/parsers/smt2/smt2parser.cpp](src/parsers/smt2/smt2parser.cpp)
- [src/parsers/smt2/smt2parser.h](src/parsers/smt2/smt2parser.h)
- [src/parsers/smt2/smt2scanner.cpp](src/parsers/smt2/smt2scanner.cpp)
- [src/parsers/smt2/smt2scanner.h](src/parsers/smt2/smt2scanner.h)
- [src/parsers/util/cost_parser.h](src/parsers/util/cost_parser.h)
- [src/parsers/util/simple_parser.cpp](src/parsers/util/simple_parser.cpp)
- [src/parsers/util/simple_parser.h](src/parsers/util/simple_parser.h)
- [src/shell/smtlib_frontend.h](src/shell/smtlib_frontend.h)
- [src/solver/smt_logics.cpp](src/solver/smt_logics.cpp)
- [src/solver/smt_logics.h](src/solver/smt_logics.h)
- [src/test/smt2print_parse.cpp](src/test/smt2print_parse.cpp)
- [src/util/statistics.cpp](src/util/statistics.cpp)
- [src/util/statistics.h](src/util/statistics.h)

</details>



This section documents the infrastructure responsible for managing the interactive state of the solver, parsing SMT-LIB 2 commands, and executing tactics and declarations. The primary components are the `cmd_context`, the `smt2::parser`, and the parametric declaration system (`pdecl`).

## Command Context (cmd_context)

The `cmd_context` class is the central orchestrator for the Z3 command-line interface and interactive sessions. It manages the lifecycle of the `ast_manager`, the current `solver`, global parameters, and the symbol tables for sorts and functions.

### Key Responsibilities
- **Symbol Management**: Maps SMT-LIB symbols to internal Z3 objects like `sort` and `func_decl`. It uses `func_decls` to manage overloaded function declarations [src/cmd_context/cmd_context.h:11-12](), [src/cmd_context/cmd_context.h:48-70]().
- **State Tracking**: Maintains the current logic, assertion stack (push/pop), and the result of the last `check-sat` command [src/cmd_context/cmd_context.h:201-207]().
- **Plugin Infrastructure**: Allows registration of custom commands and tactics via the `tactic_manager` base class [src/cmd_context/cmd_context.h:10-12](), [src/cmd_context/cmd_context.h:199]().
- **Resource Management**: Integrates with `scoped_timer` and `cancel_eh` to handle timeouts and interrupts during command execution [src/cmd_context/cmd_context.cpp:21-24]().

### Data Flow: From Command to Execution

The following diagram illustrates how a command string is processed through the `cmd_context`.

**Command Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["(assert (> x 0))"]
    end

    subgraph "Code Entity Space"
        Parser["smt2::parser"]
        CmdCtx["cmd_context"]
        CmdObj["cmd (e.g., assert_cmd)"]
        Solver["solver"]
        
        Input --> Parser
        Parser -- "calls" --> CmdCtx
        CmdCtx -- "looks up" --> CmdObj
        CmdObj -- "execute(ctx)" --> Solver
    end
    
    Parser -- "internalize expr" --> CmdCtx
    CmdCtx -- "m_manager" --> AST["ast_manager"]
```
Sources: [src/cmd_context/cmd_context.h:199-220](), [src/parsers/smt2/smt2parser.cpp:39-45](), [src/cmd_context/cmd_context.cpp:124-142]()

## SMT-LIB 2 Parser (smt2::parser)

The SMT-LIB 2 parser is implemented in the `smt2` namespace. It is a recursive descent parser that interacts heavily with the `cmd_context` to resolve symbols and internalize expressions.

### Parser Architecture
- **Scanner**: The `scanner` performs lexical analysis, identifying tokens like symbols, numerals, strings, and bit-vector literals [src/parsers/smt2/smt2parser.cpp:43](), [src/parsers/smt2/smt2scanner.cpp:89-221]().
- **Symbol Tables**: The parser maintains a local environment (`m_env`) for bound variables (e.g., inside `let` or quantifiers) which shadows the global symbol table in `cmd_context` [src/parsers/smt2/smt2parser.cpp:52-53]().
- **Internalization**: As it parses terms, it uses the `ast_manager` (via `cmd_context`) to create Z3 expressions [src/parsers/smt2/smt2parser.cpp:125-126]().

### Recursive Descent Frames
The parser uses a stack-based approach to handle nested SMT-LIB expressions without deep C++ recursion, using specialized frame structures:
- `app_frame`: For function applications and sort applications [src/parsers/smt2/smt2parser.cpp:154-165]().
- `quant_frame`: For `forall`, `exists`, and `lambda` expressions [src/parsers/smt2/smt2parser.cpp:167-182]().
- `let_frame`: For `let` bindings, tracking symbol and expression stacks [src/parsers/smt2/smt2parser.cpp:189-192]().
- `match_frame`: For pattern matching in algebraic datatypes [src/parsers/smt2/smt2parser.cpp:184-186]().

Sources: [src/parsers/smt2/smt2parser.cpp:39-120](), [src/parsers/smt2/smt2scanner.cpp:24-51]()

## Parametric Declarations (pdecl)

The `pdecl` system provides support for parametric sorts and functions, which are essential for SMT-LIB 2.6 and inductive datatypes.

### Core Classes
- **`pdecl`**: Base class for parametric declarations [src/cmd_context/pdecl.h:60]().
- **`psort`**: Represents a parametric sort. It uses a `psort_inst_cache` to store and reuse sort instantiations for specific concrete sorts to ensure hash-consing [src/cmd_context/pdecl.cpp:25-31](), [src/cmd_context/pdecl.cpp:113-123]().
- **`psort_app`**: Represents the application of a parametric sort constructor to arguments (e.g., `(List Int)`) [src/cmd_context/pdecl.cpp:187-200]().
- **`pdecl_manager`**: Manages the allocation, reference counting, and instantiation of parametric objects [src/cmd_context/pdecl.cpp:35-40]().

**Parametric Sort Instantiation Flow**
```mermaid
graph LR
    subgraph "Entity Mapping"
        S_SMT["SMT: (List T)"]
        C_PDecl["psort_decl"]
        C_PSort["psort_app"]
        C_Cache["psort_inst_cache"]
        C_Sort["sort (Concrete)"]
        
        S_SMT --> C_PDecl
        C_PDecl --> C_PSort
        C_PSort -- "check cache" --> C_Cache
        C_Cache -- "miss: instantiate" --> C_Sort
    end
```
Sources: [src/cmd_context/pdecl.cpp:25-30](), [src/cmd_context/pdecl.cpp:113-120](), [src/cmd_context/pdecl.cpp:163-185]()

## Commands and Tactics

Z3 separates basic SMT-LIB commands from tactic-based commands.

### Basic Commands (`basic_cmds.cpp`)
These implement the standard SMT-LIB 2.0 commands and Z3 extensions:
- `help_cmd`: Displays usage and descriptions for registered commands [src/cmd_context/basic_cmds.cpp:35-48]().
- `get_model_cmd`: Retrieves the model if available, supporting box-objective indices for optimization [src/cmd_context/basic_cmds.cpp:100-126]().
- `get_proof_cmd`: Retrieves the proof object if proof generation is enabled [src/cmd_context/basic_cmds.cpp:176-194]().
- `get_assignment_cmd`: Retrieves the current boolean assignment for named assertions [src/cmd_context/basic_cmds.cpp:129-161]().

### Tactic Commands (`tactic_cmds.cpp`)
Z3 extends SMT-LIB with a tactic language for manual orchestration of the solving process.
- **`declare-tactic`**: Allows users to define a new tactic by providing an S-expression [src/cmd_context/tactic_cmds.cpp:41-64]().
- **`check-sat-using`**: Executes a specific tactic expression to solve the current goal [src/cmd_context/tactic_cmds.cpp:166-188]().
- **Combinators**: The system supports combinators like `and-then`, `or-else`, `try-for`, and `using-params` [src/cmd_context/tactic_cmds.cpp:81-92]().

Sources: [src/cmd_context/basic_cmds.cpp:35-126](), [src/cmd_context/tactic_cmds.cpp:18-105](), [src/api/api_tactic.cpp:58-72]()

## API and Parser Integration

The parser is also exposed via the Z3 C API to allow external tools to parse SMT-LIB strings or files into Z3 ASTs.

| Function | Description |
| :--- | :--- |
| `Z3_mk_parser_context` | Creates a new parser context associated with a Z3 context [src/api/api_parsers.cpp:57-66](). |
| `Z3_parser_context_add_sort` | Registers an existing sort in the parser's symbol table [src/api/api_parsers.cpp:107-116](). |
| `Z3_parser_context_from_string` | Parses an SMT-LIB string and returns a vector of assertions [src/api/api_parsers.cpp:162-170](). |
| `Z3_eval_smtlib2_string` | Executes SMT-LIB commands directly and returns the output as a string [src/test/smt2print_parse.cpp:73-89](). |

Sources: [src/api/api_parsers.cpp:39-52](), [src/api/api_parsers.cpp:129-160](), [src/test/smt2print_parse.cpp:92-121]()

---

# Page: Shell Frontends and DIMACS Support

# Shell Frontends and DIMACS Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_config_params.cpp](src/api/api_config_params.cpp)
- [src/sat/dimacs.cpp](src/sat/dimacs.cpp)
- [src/sat/dimacs.h](src/sat/dimacs.h)
- [src/sat/sat_big.cpp](src/sat/sat_big.cpp)
- [src/sat/sat_big.h](src/sat/sat_big.h)
- [src/sat/sat_drat.cpp](src/sat/sat_drat.cpp)
- [src/sat/sat_drat.h](src/sat/sat_drat.h)
- [src/shell/datalog_frontend.cpp](src/shell/datalog_frontend.cpp)
- [src/shell/drat_frontend.cpp](src/shell/drat_frontend.cpp)
- [src/shell/main.cpp](src/shell/main.cpp)
- [src/shell/opt_frontend.cpp](src/shell/opt_frontend.cpp)
- [src/shell/smtlib_frontend.cpp](src/shell/smtlib_frontend.cpp)
- [src/util/gparams.cpp](src/util/gparams.cpp)
- [src/util/gparams.h](src/util/gparams.h)
- [src/util/params.cpp](src/util/params.cpp)
- [src/util/params.h](src/util/params.h)

</details>



The Z3 shell serves as the primary command-line entry point for the solver, orchestrating various frontends based on the input format. It manages resource limits (timeouts, memory), global parameters, and provides specialized parsing and execution paths for SMT-LIB 2, Datalog, DIMACS (SAT/MaxSAT), and other formats like CPLEX LP and PB optimization.

## 1. The Z3 Shell Entry Point

The main entry point for the Z3 executable is located in `src/shell/main.cpp`. It is responsible for parsing command-line arguments, setting global parameters via `gparams`, and dispatching to the appropriate frontend.

### Input Kind Detection
Z3 supports multiple input formats, identified by the `input_kind` enum [src/shell/main.cpp:47-47](). The selection is determined either by explicit flags (e.g., `-smt2`, `-dimacs`, `-dl`, `-wcnf`, `-lp`, `-drat`) or by file extension [src/shell/main.cpp:80-89]().

### Parameter Management
Global parameters are managed via the `gparams` singleton.
*   **Global Set**: `Z3_global_param_set` calls `gparams::set` to update the global configuration [src/api/api_config_params.cpp:29-41]().
*   **Renaming**: Z3 maintains a mapping for legacy parameter names to their new hierarchical names (e.g., `soft_timeout` to `timeout`) [src/util/gparams.cpp:44-73]().
*   **Normalization**: Parameter names are normalized by converting to lowercase and replacing hyphens/colons with underscores [src/util/params.cpp:27-43]().

### Main Dispatch Logic
The `main` function initializes the environment and calls `parse_cmd_line_args` [src/shell/main.cpp:145-145](). Based on the detected `input_kind`, it invokes specific frontend functions:
*   `read_smtlib2_commands` [src/shell/smtlib_frontend.cpp:157-192]()
*   `read_datalog` [src/shell/datalog_frontend.cpp:122-235]()
*   `parse_opt` (for WCNF, OPB, LP) [src/shell/opt_frontend.cpp:146-162]()
*   `read_drat` [src/shell/drat_frontend.cpp:67-99]()

**Sources:** [src/shell/main.cpp:47-162](), [src/shell/smtlib_frontend.cpp:157-192](), [src/shell/datalog_frontend.cpp:122-235](), [src/api/api_config_params.cpp:29-41](), [src/util/gparams.cpp:44-73](), [src/util/params.cpp:27-43]().

---

## 2. SMT-LIB 2 Frontend

The SMT-LIB 2 frontend is the most common path for Z3 usage. It utilizes the `cmd_context` to manage the solver state, including declarations, assertions, and the tactic library.

### Execution Flow
1.  **Initialization**: Creates a `cmd_context` and installs command sets (Datalog, Debug, Optimization, Proof, and Polynomial commands) [src/shell/smtlib_frontend.cpp:161-170]().
2.  **Parsing**: Uses `parse_smt2_commands` to process the input stream [src/shell/smtlib_frontend.cpp:182-185]().
3.  **Command Execution**: Commands are executed against the `cmd_context`. If a `check-sat` is encountered, the context uses the configured `solver_factory` to instantiate a solver [src/shell/smtlib_frontend.cpp:163-163]().

### Tactic and Simplifier Help
The frontend provides specialized help functions to list and describe available tactics and simplifiers by querying the `cmd_context` registry [src/shell/smtlib_frontend.cpp:75-105]().

**Sources:** [src/shell/smtlib_frontend.cpp:75-192](), [src/parsers/smt2/smt2parser.h]().

---

## 3. DIMACS and Optimization Frontends

Z3 provides high-performance parsing for DIMACS CNF (SAT) and Weighted CNF (MaxSAT).

### DIMACS Parsing
The DIMACS parser (defined in `src/sat/dimacs.h`) is used for pure propositional logic. When `-dimacs` is specified, Z3 bypasses the SMT-LIB overhead and feeds clauses directly into the `sat::solver`.

### Optimization Frontend (`opt_frontend`)
This frontend handles optimization-specific formats:
*   **WCNF**: Weighted CNF for MaxSAT [src/shell/opt_frontend.cpp:100-102]().
*   **OPB**: Pseudo-Boolean optimization [src/shell/opt_frontend.cpp:103-105]().
*   **LP**: A subset of the CPLEX LP format [src/shell/opt_frontend.cpp:106-108]().

The `parse_opt` function initializes an `opt::context`, updates parameters from the `opt` module, and invokes `opt.optimize(asms)` [src/shell/opt_frontend.cpp:92-117](). It also handles result display, including objectives and models [src/shell/opt_frontend.cpp:139-141]().

**Sources:** [src/shell/opt_frontend.cpp:92-162](), [src/sat/dimacs.h](), [src/opt/opt_context.h]().

---

## 4. Datalog Frontend

The Datalog frontend (`src/shell/datalog_frontend.cpp`) provides an interface to the MuZ fixedpoint engine.

### Data Flow
1.  **Parsing**: Supports standard Datalog files and WPA (Worklist-based Program Analysis) directories [src/shell/datalog_frontend.cpp:142-156]().
2.  **Compilation**: Rules are compiled into an `instruction_block` using `datalog::compiler::compile` [src/shell/datalog_frontend.cpp:194-194]().
3.  **Saturation**: The engine runs a saturation loop, executing instructions until a fixed point is reached or a timeout occurs [src/shell/datalog_frontend.cpp:191-232]().

**Sources:** [src/shell/datalog_frontend.cpp:122-235]().

---

## 5. DRAT Proof Production and Checking

Z3 includes support for generating and checking DRAT (Delete Resolution Asymmetric Tautology) proofs, primarily for SAT solving.

### DRAT Production
The `sat::drat` class manages proof production [src/sat/sat_drat.h:36-143]().
*   **Output**: Proofs can be dumped in text or binary format based on configuration [src/sat/sat_drat.cpp:32-37]().
*   **Tracing**: Inferences (additions/deletions) are traced via `append` and `dump` methods [src/sat/sat_drat.cpp:65-120]().
*   **Activity**: Solver variable activity can be dumped into the proof stream [src/sat/sat_drat.cpp:122-127]().

### DRAT Frontend and Checking
The `read_drat` function [src/shell/drat_frontend.cpp:67-99]() reads a DRAT proof file and validates it. It uses `drup_checker` to verify propositional RUP (Reverse Unit Propagation) steps using the `sat::drat::is_drup` method [src/shell/drat_frontend.cpp:43-52]().

### System Component Association

```mermaid
graph TD
    subgraph "Shell Entry (main.cpp)"
        Main["main()"]
        Args["parse_cmd_line_args"]
    end

    subgraph "Frontends (shell/)"
        SMT2["smtlib_frontend.cpp"]
        Opt["opt_frontend.cpp"]
        DL["datalog_frontend.cpp"]
        DRAT_F["drat_frontend.cpp"]
    end

    subgraph "Core Contexts & Solvers"
        CmdCtx["cmd_context"]
        OptCtx["opt::context"]
        DLCtx["datalog::context"]
        SAT["sat::solver"]
        DRAT_C["sat::drat"]
    end

    Main --> Args
    Args -->|"-smt2"| SMT2
    Args -->|"-wcnf / -lp"| Opt
    Args -->|"-dl"| DL
    Args -->|"-drat"| DRAT_F

    SMT2 --> CmdCtx
    Opt --> OptCtx
    DL --> DLCtx
    DRAT_F --> SAT
    DRAT_F --> DRAT_C
    SAT --> DRAT_C
```

### Logical Data Flow: DRAT Verification

```mermaid
graph LR
    Input["DRAT File"] --> Parser["dimacs::drat_parser"]
    Parser --> Checker["drup_checker::add"]
    Checker --> DRAT_Core["sat::drat::is_drup"]
    DRAT_Core --> Solver["sat::solver (Unit Propagation)"]
    Solver --> Result["Verification Status"]
```

**Sources:** [src/shell/main.cpp:47-51](), [src/shell/drat_frontend.cpp:18-99](), [src/sat/sat_drat.cpp:29-157](), [src/sat/sat_drat.h:36-143]().

---

## 6. Global Parameter Infrastructure

The `gparams` and `params` modules provide the configuration backbone for the shell.

| Class | Role | Code Entity |
| :--- | :--- | :--- |
| `gparams` | Global parameter singleton | `src/util/gparams.cpp` |
| `params_ref` | Reference-counted parameter set | `src/util/params.h:32-105` |
| `param_descrs` | Metadata/descriptions for parameters | `src/util/params.cpp:51-234` |

### Parameter Renaming and Mapping
Z3 maps legacy names to new hierarchies during global setup:
*   `arith_random_initial_value` → `smt.arith.random_initial_value` [src/util/gparams.cpp:56-56]().
*   `proof_mode` → `proof` [src/util/gparams.cpp:45-45]().

**Sources:** [src/util/params.cpp:51-234](), [src/util/params.h:32-138](), [src/util/gparams.cpp:31-73]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/example.cpp](examples/c++/example.cpp)
- [src/api/api_ast.cpp](src/api/api_ast.cpp)
- [src/api/api_context.cpp](src/api/api_context.cpp)
- [src/api/api_context.h](src/api/api_context.h)
- [src/api/api_seq.cpp](src/api/api_seq.cpp)
- [src/api/api_solver.cpp](src/api/api_solver.cpp)
- [src/api/api_util.h](src/api/api_util.h)
- [src/api/c++/z3++.h](src/api/c++/z3++.h)
- [src/api/dotnet/Context.cs](src/api/dotnet/Context.cs)
- [src/api/java/Context.java](src/api/java/Context.java)
- [src/api/python/z3/z3.py](src/api/python/z3/z3.py)
- [src/api/z3_api.h](src/api/z3_api.h)
- [src/ast/ast.cpp](src/ast/ast.cpp)
- [src/ast/ast.h](src/ast/ast.h)
- [src/ast/recfun_decl_plugin.cpp](src/ast/recfun_decl_plugin.cpp)
- [src/ast/recfun_decl_plugin.h](src/ast/recfun_decl_plugin.h)
- [src/math/lp/bound_analyzer_on_row.h](src/math/lp/bound_analyzer_on_row.h)
- [src/math/lp/dioph_eq.cpp](src/math/lp/dioph_eq.cpp)
- [src/math/lp/dioph_eq.h](src/math/lp/dioph_eq.h)
- [src/math/lp/general_matrix.h](src/math/lp/general_matrix.h)
- [src/math/lp/gomory.cpp](src/math/lp/gomory.cpp)
- [src/math/lp/gomory.h](src/math/lp/gomory.h)
- [src/math/lp/hnf_cutter.cpp](src/math/lp/hnf_cutter.cpp)
- [src/math/lp/hnf_cutter.h](src/math/lp/hnf_cutter.h)
- [src/math/lp/implied_bound.h](src/math/lp/implied_bound.h)
- [src/math/lp/int_branch.cpp](src/math/lp/int_branch.cpp)
- [src/math/lp/int_branch.h](src/math/lp/int_branch.h)
- [src/math/lp/int_cube.cpp](src/math/lp/int_cube.cpp)
- [src/math/lp/int_gcd_test.cpp](src/math/lp/int_gcd_test.cpp)
- [src/math/lp/int_gcd_test.h](src/math/lp/int_gcd_test.h)
- [src/math/lp/int_solver.cpp](src/math/lp/int_solver.cpp)
- [src/math/lp/int_solver.h](src/math/lp/int_solver.h)
- [src/math/lp/lar_solver.cpp](src/math/lp/lar_solver.cpp)
- [src/math/lp/lar_solver.h](src/math/lp/lar_solver.h)
- [src/math/lp/lar_term.h](src/math/lp/lar_term.h)
- [src/math/lp/lp_bound_propagator.h](src/math/lp/lp_bound_propagator.h)
- [src/math/lp/lp_params_helper.pyg](src/math/lp/lp_params_helper.pyg)
- [src/math/lp/lp_settings.cpp](src/math/lp/lp_settings.cpp)
- [src/math/lp/lp_settings.h](src/math/lp/lp_settings.h)
- [src/math/lp/lp_utils.h](src/math/lp/lp_utils.h)
- [src/math/lp/monomial_bounds.cpp](src/math/lp/monomial_bounds.cpp)
- [src/math/lp/monomial_bounds.h](src/math/lp/monomial_bounds.h)
- [src/math/lp/nla_core.cpp](src/math/lp/nla_core.cpp)
- [src/math/lp/nla_core.h](src/math/lp/nla_core.h)
- [src/math/lp/nla_divisions.cpp](src/math/lp/nla_divisions.cpp)
- [src/math/lp/nla_divisions.h](src/math/lp/nla_divisions.h)
- [src/math/lp/nla_powers.cpp](src/math/lp/nla_powers.cpp)
- [src/math/lp/nla_solver.cpp](src/math/lp/nla_solver.cpp)
- [src/math/lp/nla_solver.h](src/math/lp/nla_solver.h)
- [src/math/lp/nla_types.h](src/math/lp/nla_types.h)
- [src/math/lp/static_matrix.cpp](src/math/lp/static_matrix.cpp)
- [src/math/lp/static_matrix.h](src/math/lp/static_matrix.h)
- [src/math/lp/static_matrix_def.h](src/math/lp/static_matrix_def.h)
- [src/math/lp/var_register.h](src/math/lp/var_register.h)
- [src/params/smt_params_helper.pyg](src/params/smt_params_helper.pyg)
- [src/sat/sat_config.cpp](src/sat/sat_config.cpp)
- [src/sat/sat_config.h](src/sat/sat_config.h)
- [src/sat/sat_lookahead.cpp](src/sat/sat_lookahead.cpp)
- [src/sat/sat_lookahead.h](src/sat/sat_lookahead.h)
- [src/sat/sat_model_converter.cpp](src/sat/sat_model_converter.cpp)
- [src/sat/sat_model_converter.h](src/sat/sat_model_converter.h)
- [src/sat/sat_simplifier.cpp](src/sat/sat_simplifier.cpp)
- [src/sat/sat_solver.cpp](src/sat/sat_solver.cpp)
- [src/sat/sat_solver.h](src/sat/sat_solver.h)
- [src/sat/sat_solver/inc_sat_solver.cpp](src/sat/sat_solver/inc_sat_solver.cpp)
- [src/sat/smt/recfun_solver.cpp](src/sat/smt/recfun_solver.cpp)
- [src/sat/smt/recfun_solver.h](src/sat/smt/recfun_solver.h)
- [src/sat/tactic/goal2sat.cpp](src/sat/tactic/goal2sat.cpp)
- [src/sat/tactic/goal2sat.h](src/sat/tactic/goal2sat.h)
- [src/sat/tactic/sat_tactic.cpp](src/sat/tactic/sat_tactic.cpp)
- [src/shell/dimacs_frontend.cpp](src/shell/dimacs_frontend.cpp)
- [src/smt/smt_conflict_resolution.cpp](src/smt/smt_conflict_resolution.cpp)
- [src/smt/smt_conflict_resolution.h](src/smt/smt_conflict_resolution.h)
- [src/smt/smt_consequences.cpp](src/smt/smt_consequences.cpp)
- [src/smt/smt_context.cpp](src/smt/smt_context.cpp)
- [src/smt/smt_context.h](src/smt/smt_context.h)
- [src/smt/smt_context_pp.cpp](src/smt/smt_context_pp.cpp)
- [src/smt/smt_internalizer.cpp](src/smt/smt_internalizer.cpp)
- [src/smt/smt_kernel.cpp](src/smt/smt_kernel.cpp)
- [src/smt/smt_kernel.h](src/smt/smt_kernel.h)
- [src/smt/smt_solver.cpp](src/smt/smt_solver.cpp)
- [src/smt/theory_lra.cpp](src/smt/theory_lra.cpp)
- [src/smt/theory_recfun.cpp](src/smt/theory_recfun.cpp)
- [src/smt/theory_recfun.h](src/smt/theory_recfun.h)
- [src/solver/combined_solver.cpp](src/solver/combined_solver.cpp)
- [src/solver/solver.cpp](src/solver/solver.cpp)
- [src/solver/solver.h](src/solver/solver.h)
- [src/solver/solver_pool.cpp](src/solver/solver_pool.cpp)
- [src/solver/tactic2solver.cpp](src/solver/tactic2solver.cpp)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used throughout the Z3 codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level logic concepts and their concrete implementation in C++.

## Core AST and Expression Terms

### AST (Abstract Syntax Tree)
The foundational data structure in Z3. Every expression, sort, and function declaration is an `ast` object managed by the `ast_manager`. Z3 uses **hash-consing** to ensure that structurally identical ASTs are represented by the same pointer.
*   **Implementation**: `ast` class in [src/ast/ast.h:111-130]().
*   **Management**: `ast_manager` handles reference counting and allocation [src/ast/ast.h:472-500]().
*   **Kinds**: ASTs are categorized into `Z3_NUMERAL_AST`, `Z3_APP_AST`, `Z3_VAR_AST`, `Z3_QUANTIFIER_AST`, `Z3_SORT_AST`, and `Z3_FUNC_DECL_AST` [src/api/z3_api.h:170-179]().

### Family ID / Decl Plugin
Z3 is extensible via "plugins". Each theory (Arithmetic, Bit-vectors, etc.) registers a `decl_plugin` and receives a unique `family_id`. This ID is used to identify applications of functions belonging to that theory.
*   **Implementation**: `decl_plugin` in [src/ast/ast.h:218-240]().
*   **Mapping**: `family_manager` maps symbols to IDs [src/ast/ast.cpp:128-140]().

### Internalization
The process of translating a high-level AST expression into the solver's internal data structures (e.g., creating solver variables, adding constraints to a tableau, or creating SAT literals).
*   **Context**: `smt::context::internalize_assertions` [src/smt/smt_context.cpp:184-184]().
*   **Theory-specific**: `theory_lra::imp::push_internalize` [src/smt/theory_lra.cpp:109-116]().

### Parameter
AST nodes and function declarations can be parameterized (e.g., bit-vector width, array indices). Z3 uses a `parameter` class to store these values, which can be integers, symbols, rationals, or other ASTs.
*   **Implementation**: `parameter` class in [src/ast/ast.cpp:44-110]().
*   **Kinds**: `PARAM_INT`, `PARAM_SYMBOL`, `PARAM_RATIONAL`, `PARAM_AST`, etc. [src/ast/ast.cpp:87-94]().

## SAT and SMT Solver Jargon

### CDCL (Conflict-Driven Clause Learning)
The algorithm used by the SAT solver core. It involves decision making, Boolean Constraint Propagation (BCP), and conflict resolution through lemma learning.
*   **Core Solver**: `sat::solver` [src/sat/sat_solver.cpp:43-87]().
*   **Conflict Resolution**: Handled via `m_conflict_resolution` in the SMT context [src/smt/smt_context.cpp:76-76]().

### Literal / BoolVar
In the SAT engine, a `bool_var` is an unsigned integer representing a Boolean variable. A `literal` is a variable with a sign (positive or negative).
*   **Definition**: `literal` in [src/sat/sat_types.h]().
*   **Internalization**: The SMT context maintains a stack of internalized Boolean expressions `m_b_internalized_stack` [src/smt/smt_context.h:126-126]().

### Theory Propagator
A mechanism where a theory solver (like Arithmetic) informs the SMT core about new implications or conflicts derived from the current partial assignment.
*   **Example**: `theory_lra` propagating bounds to the `smt::context` [src/smt/theory_lra.cpp:168-168]().
*   **User Propagator**: A specialized theory that allows external code to participate in the propagation loop [src/smt/smt_context.h:117-117]().

### Logical Entity Mapping
The following diagram illustrates how Z3 bridges the gap between a user-defined formula and the internal solver entities.

**Entity Mapping: From AST to Solver**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        Formula["Logical Formula (e.g., x + 1 > y)"]
        Sort["Type (e.g., Int, String)"]
    end

    subgraph "Code Entity Space (AST)"
        Expr["ast/ast.h: app"]
        FDecl["ast/ast.h: func_decl"]
        TSort["ast/ast.h: sort"]
    end

    subgraph "Solver Space"
        SVar["smt/smt_theory.h: theory_var"]
        SLit["sat/sat_types.h: literal"]
        ENode["smt/smt_enode.h: enode"]
    end

    Formula --> Expr
    Sort --> TSort
    Expr --> FDecl
    Expr -- "Internalization" --> SVar
    Expr -- "Boolean Abstraction" --> SLit
    Expr -- "Equality Tracking" --> ENode
```
**Sources**: [src/ast/ast.h:111-130](), [src/smt/smt_theory.h:40-60](), [src/sat/sat_solver.h:30-50]()

## Arithmetic (LRA/NLA) Concepts

### Tableau
A matrix structure used in the Simplex-based linear arithmetic solver to represent equalities. It maintains the relationship between basic and non-basic variables.
*   **Implementation**: `lp::lar_solver` [src/math/lp/lar_solver.cpp:18-50]().
*   **Core Logic**: `lar_core_solver` manages the primal/dual Simplex iterations [src/math/lp/lar_solver.h:33-33]().

### Monic (Monomial)
In Non-Linear Arithmetic (NLA), a `monic` represents a product of variables (e.g., $x \cdot y \cdot z$).
*   **Definition**: `nla::monic` in [src/math/lp/nla_core.h]().
*   **Tracking**: `nla::core` tracks monic variables and their bounds [src/math/lp/nla_core.cpp:46-53]().

### LarVar / LpVar
An internal variable index used specifically within the Linear Programming (LP) and Arithmetic modules.
*   **Definition**: `lpvar` [src/smt/theory_lra.cpp:50-50]().
*   **Mapping**: `var_register` maps between theory variables and LP variables [src/math/lp/lar_solver.cpp:49-49]().

### Diophantine Equation Solver
A specialized component within the integer solver that handles pure integer linear equations using GCD and substitution methods.
*   **Implementation**: `lp::dioph_eq` [src/math/lp/dioph_eq.cpp:47-61]().

## API and Binding Terms

### Context (API Level)
A wrapper around the internal `smt::context` that manages object lifecycles and global configuration for language bindings (Python, C++, Java, etc.).
*   **Python**: `z3.py: Context` [src/api/python/z3/z3.py:190-221]().
*   **C++**: `z3++.h: context` [src/api/c++/z3++.h:191-210]().
*   **C API**: `Z3_context` [src/api/z3_api.h:48-48]().

### Reference Counting (RC)
The mechanism Z3 uses to manage memory for ASTs, Models, and Solvers. Objects created via the C API must be explicitly incremented/decremented or managed by smart pointers in high-level bindings.
*   **Internal**: `ast_manager::inc_ref` and `dec_ref` [src/ast/ast.h:472-500]().
*   **C API**: `Z3_mk_context_rc` [src/api/python/z3/z3.py:216-216]().

## System Data Flow

The following diagram traces the flow of a constraint from the API down to the Arithmetic Theory solver.

**Data Flow: API to Theory Solver**
```mermaid
graph TD
    subgraph "Language Binding (Python/C++)"
        PySolver["z3.py: Solver"]
        PyExpr["z3.py: ExprRef"]
    end

    subgraph "SMT Core"
        SMTCtx["smt/smt_context.h: context"]
        Internalizer["smt/smt_internalizer.cpp"]
    end

    subgraph "Arithmetic Theory"
        LRA["smt/theory_lra.h: theory_lra"]
        LPSolver["math/lp/lar_solver.h: lar_solver"]
    end

    PySolver -- "add(constraint)" --> SMTCtx
    PyExpr -- "Z3_ast" --> SMTCtx
    SMTCtx -- "internalize()" --> Internalizer
    Internalizer -- "mk_var()" --> LRA
    LRA -- "add_row()" --> LPSolver
```
**Sources**: [src/api/python/z3/z3.py:190-221](), [src/smt/smt_context.cpp:132-160](), [src/math/lp/lar_solver.cpp:92-110]()

## Miscellaneous Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Fingerprint** | A hash-based mechanism to avoid redundant quantifier instantiations. | `smt::context::m_fingerprints` [src/smt/smt_context.cpp:69-69]() |
| **Model** | An assignment of values to variables that satisfies the input formulas. | `model` class [src/smt/smt_context.h:53-53]() |
| **Tactic** | A primitive transformation or solver invocation that can be composed using combinators. | `tactic` class [src/api/c++/z3++.h:66-66]() |
| **Trail** | A stack-based undo log used to revert solver state during backtracking. | `trail_stack` in [src/math/lp/lar_solver.cpp:52-52]() |
| **Enode** | An equivalence node used in the E-graph to represent a term and its equivalence class. | `enode` class [src/smt/smt_enode.h:26-26]() |
| **Rewriter** | A component that applies simplification rules to ASTs (e.g., $x + 0 \to x$). | `th_rewriter` [src/smt/smt_context.h:113-113]() |

**Sources**:
- [src/smt/theory_lra.cpp:50-185]()
- [src/ast/ast.cpp:44-250]()
- [src/smt/smt_context.cpp:51-115]()
- [src/math/lp/lar_solver.cpp:18-115]()
- [src/math/lp/nla_core.cpp:25-54]()
- [src/api/python/z3/z3.py:190-221]()
- [src/api/c++/z3++.h:191-235]()
- [src/api/z3_api.h:40-180]()
- [src/math/lp/dioph_eq.cpp:47-150]()