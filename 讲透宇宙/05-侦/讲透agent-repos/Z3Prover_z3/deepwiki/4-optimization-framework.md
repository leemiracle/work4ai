<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 4 Optimization Framework · fetched 2026-11-19 -->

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

