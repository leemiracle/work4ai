<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 2 Core Solver Architecture · fetched 2026-11-19 -->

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

