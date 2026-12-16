<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [doc/GMP](doc/GMP)
- [doc/LINUX](doc/LINUX)
- [doc/NOTES](doc/NOTES)
- [doc/SOLARIS8](doc/SOLARIS8)
- [doc/YICES-LANGUAGE](doc/YICES-LANGUAGE)
- [doc/manual/manual.bib](doc/manual/manual.bib)
- [doc/manual/manual.tex](doc/manual/manual.tex)
- [doc/manual/toplevel-arch.pdf](doc/manual/toplevel-arch.pdf)
- [doc/manual/toplevel-arch.svg](doc/manual/toplevel-arch.svg)
- [doc/manual/yices2-arch.pdf](doc/manual/yices2-arch.pdf)
- [doc/manual/yices2-arch.svg](doc/manual/yices2-arch.svg)
- [doc/sphinx/source/_templates/layout.html](doc/sphinx/source/_templates/layout.html)
- [doc/sphinx/source/_templates/localtoc.html](doc/sphinx/source/_templates/localtoc.html)
- [doc/sphinx/source/_templates/relations.html](doc/sphinx/source/_templates/relations.html)
- [doc/sphinx/source/_templates/searchbox.html](doc/sphinx/source/_templates/searchbox.html)
- [etc/NOTICES](etc/NOTICES)
- [etc/README.source](etc/README.source)
- [etc/lgpl-3.0.txt](etc/lgpl-3.0.txt)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



Yices2 is an SMT (Satisfiability Modulo Theories) solver developed by SRI International's Computer Science Laboratory. It determines the satisfiability of logical formulas in various theories including arithmetic, bitvectors, uninterpreted functions, and arrays. This document provides a high-level overview of Yices2's architecture, components, and capabilities. For more detailed information about installation, see [Installation and Build Process](#1.1), and for supported logics, see [Supported Logics and Theories](#1.2).

## Architecture Overview

Yices2 employs a layered architecture that integrates multiple solving approaches. At a high level, it consists of:

1. **Frontend interfaces** - API, parsers for different input formats
2. **Context management** - handling assertions, contexts, and solver configuration
3. **Core solvers** - CDCL-based SAT solving and MCSAT (Model-Constructing Satisfiability)
4. **Theory solvers** - specialized solvers for different theories
5. **Model construction** - generating and representing models for satisfiable formulas

Here's a diagram showing the high-level architecture:

```mermaid
graph TD
    User["User/Application"] --> API["Yices API"]
    User --> SMT2["SMT-LIB 2.0 Frontend"]
    User --> SMT1["SMT-LIB 1.2 Frontend"]
    User --> YicesLang["Yices Language Frontend"]
    
    API --> Context["Context Manager"]
    SMT2 --> Context
    SMT1 --> Context
    YicesLang --> Context
    
    Context --> TermManager["Term Manager"]
    Context --> TypeSystem["Type System"]
    Context --> SolverCore["Solver Core"]
    
    SolverCore --> CDCL["CDCL SAT Solver"]
    SolverCore --> MCSAT["MCSAT Solver"]
    
    CDCL <--> TheorySolvers["Theory Solvers"]
    MCSAT <--> Plugins["MCSAT Plugins"]
    
    TheorySolvers --> Egraph["Egraph/UF Solver"]
    TheorySolvers --> Simplex["Simplex/Arithmetic"]
    TheorySolvers --> BVSolver["BitVector Solver"]
    TheorySolvers --> FunSolver["Function/Array Solver"]
    
    Plugins --> BoolPlugin["Boolean Plugin"]
    Plugins --> UFPlugin["UF Plugin"]
    Plugins --> BVPlugin["BitVector Plugin"]
    Plugins --> NRAPlugin["Non-linear Arithmetic"]
    Plugins --> ITEPlugin["ITE Plugin"]
```

Sources:
- [src/Makefile:87-98](src/Makefile:87-98)
- [doc/NOTES:22-56](doc/NOTES:22-56)
- [doc/manual/manual.tex:63-79](doc/manual/manual.tex:63-79)

## Core Components

### Term and Type System

The term and type system is the foundation of Yices2, providing the internal representation for all formulas. It includes:

- **Term Manager**: Handles creation, normalization, and management of terms
- **Type System**: Supports a rich type language including boolean, integer, real, bitvector, tuple, and function types
- **Term Operations**: Provides term manipulation, substitution, and simplification

```mermaid
flowchart LR
    User(["User Input"]) --> Parser["Parser"]
    Parser --> Terms["Term Representation"]
    Terms --> Context["Context"]
    Context --> Internalize["Internalization"]
    Internalize --> SAT["SAT Solver Core"]
    Internalize --> Theories["Theory Solvers"]
    
    SAT <--> Theories
    SAT --> Result["Result: SAT/UNSAT"]
    Theories --> Model["Model Construction"]
    
    subgraph "Term Processing"
        Parser
        Terms
    end
    
    subgraph "Solving Process"
        Context
        Internalize
        SAT
        Theories
    end
    
    subgraph "Results"
        Result
        Model
    end
```

Sources:
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/types.c](src/terms/types.c)
- [src/terms/terms.c](src/terms/terms.c)
- [src/api/yices_api.c:1073-1076](src/api/yices_api.c:1073-1076)

### Context Management

The context is the central component that coordinates the entire solving process:

- **Assertion Management**: Handles adding and tracking assertions
- **Push/Pop Operations**: Supports backtracking through nested scopes
- **Solver Coordination**: Manages communication between the core SAT solver and theory solvers
- **Preprocessing and Simplification**: Applies simplifications to assertions before solving

Sources:
- [src/context/context.h:22-66](src/context/context.h:22-66)
- [src/context/context_solver.c:19-25](src/context/context_solver.c:19-25)
- [src/api/yices_api.c:1117-1127](src/api/yices_api.c:1117-1127)

## Solving Approaches

Yices2 implements two main solving approaches:

### CDCL-based SAT Solving

The Conflict-Driven Clause Learning (CDCL) approach is the traditional SMT solving method:

- **SAT Core**: Manages boolean reasoning and conflict resolution
- **Theory Solvers Integration**: Communicates with theory solvers using the DPLL(T) framework
- **Conflict Analysis**: Learns new clauses from conflicts to prune the search space

```mermaid
graph TD
    Context["context_t"] --> Core["smt_core_t"]
    
    Core <--> Egraph["egraph_t"]
    Core <--> Simplex["simplex_solver_t"]
    Core <--> BVSolver["bv_solver_t"]
    Core <--> FunSolver["fun_solver_t"]
    
    Egraph --> UFTheory["Uninterpreted Functions"]
    Egraph <--> Simplex
    Egraph <--> BVSolver
    Egraph <--> FunSolver
    
    Simplex --> LRA["Linear Real Arithmetic"]
    Simplex --> LIA["Linear Integer Arithmetic"]
    
    BVSolver --> BitBlaster["Bit Blaster"]
    BVSolver --> BVPolyCompiler["BV Poly Compiler"]
    BVSolver --> BVCDAG["BV DAG Representation"]
    
    FunSolver --> ArrayTheory["Array Theory"]
    
    Context --> ModelGen["Model Generation"]
```

Sources:
- [src/solvers/cdcl/smt_core.h:19-43](src/solvers/cdcl/smt_core.h:19-43)
- [src/solvers/cdcl/smt_core.c:19-22](src/solvers/cdcl/smt_core.c:19-22)
- [src/context/context_solver.c:362-447](src/context/context_solver.c:362-447)

### MCSAT Solver

The Model-Constructing Satisfiability (MCSAT) solver is a newer approach particularly effective for non-linear arithmetic:

- **Plugin-Based Architecture**: Different theories are handled by specialized plugins
- **Assignment Trail**: Maintains a trail of assignments to both boolean and theory variables
- **Explanation Generation**: Creates explanations for conflicts in theory-specific ways
- **Model Construction**: Builds models incrementally during the search process

```mermaid
graph TD
    MCSAT["MCSAT Solver"] --> Trail["Assignment Trail"]
    MCSAT --> VarDB["Variable Database"]
    MCSAT --> Plugins["Plugin System"]
    
    VarDB --> Terms["Term Manager"]
    
    Plugins --> BoolPlugin["Boolean Plugin"]
    Plugins --> UFPlugin["UF Plugin"]
    Plugins --> BVPlugin["BitVector Plugin"]
    Plugins --> NRAPlugin["Non-linear Arithmetic"]
    
    BoolPlugin --> Propagation["Boolean Propagation"]
    UFPlugin --> EQGraph["Equality Graph"]
    BVPlugin --> BVExplainer["BV Explainer"]
    NRAPlugin --> PolyConstraint["Polynomial Constraints"]
    
    Trail --> Decision["Decision Making"]
    Trail --> Conflict["Conflict Detection"]
    Trail --> Explanation["Explanation Generation"]
    
    BVExplainer --> ArithExp["Arithmetic Explainer"]
    BVExplainer --> EqExtCon["Equality+Congruence"]
    BVExplainer --> FullBVSAT["Full BV SAT"]
    
    NRAPlugin --> FeasibleSetDB["Feasible Set DB"]
    NRAPlugin --> LibPoly["LibPoly Integration"]
```

Sources:
- [src/Makefile:340-398](src/Makefile:340-398)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [doc/manual/manual.tex:569-588](doc/manual/manual.tex:569-588)

## Interfaces and API

Yices2 provides multiple interfaces for users:

- **C API**: The primary programmatic interface
- **SMT-LIB 2.0**: Support for the standard SMT-LIB 2.0 input format
- **SMT-LIB 1.2**: Support for the older SMT-LIB 1.2 format
- **Yices Language**: A custom input language with extended features
- **Language Bindings**: Wrappers for Python, Java, Go, and OCaml

The C API is organized into functions for:
- Type construction and manipulation
- Term construction and manipulation
- Context operations
- Model construction and querying

Sources:
- [src/include/yices.h:133-1172](src/include/yices.h:133-1172)
- [src/api/yices_api.c:19-28](src/api/yices_api.c:19-28)
- [doc/manual/manual.tex:206-224](doc/manual/manual.tex:206-224)
- [doc/manual/manual.tex:232-259](doc/manual/manual.tex:232-259)

## Supported Logics and Theories

Yices2 supports a wide range of SMT-LIB logics:

| Logic | Description | Support |
|-------|-------------|---------|
| QF_UF | Quantifier-free uninterpreted functions | Yes |
| QF_LIA | Quantifier-free linear integer arithmetic | Yes |
| QF_LRA | Quantifier-free linear real arithmetic | Yes |
| QF_NIA | Quantifier-free non-linear integer arithmetic | Yes (MCSAT) |
| QF_NRA | Quantifier-free non-linear real arithmetic | Yes (MCSAT) |
| QF_BV | Quantifier-free bitvectors | Yes |
| QF_ABV | Quantifier-free arrays and bitvectors | Yes |
| QF_AUFBV | Quantifier-free arrays, uninterpreted functions, bitvectors | Yes |
| UF | Uninterpreted functions with quantifiers | Yes |

Additionally, Yices2 supports:
- Tuple types and operations
- Enumeration types
- Extended array operations beyond the SMT-LIB standard

Sources:
- [doc/manual/manual.tex:261-388](doc/manual/manual.tex:261-388)
- [doc/YICES-LANGUAGE:22-104](doc/YICES-LANGUAGE:22-104)
- [src/Makefile:93-98](src/Makefile:93-98)

## Build System and Configuration

Yices2 uses a modular build system that allows selecting different compilation options:

- Optional MCSAT support (required for non-linear arithmetic)
- Thread-safe API option
- Support for third-party SAT solvers
- Cross-platform support (Linux, macOS, Windows)

The build system is based on GNU Make and autoconf, with platform-specific configurations.

Sources:
- [Makefile:38-62](Makefile:38-62)
- [Makefile.build:21-45](Makefile.build:21-45)
- [configure.ac:18-34](configure.ac:18-34)
- [doc/manual/manual.tex:497-569](doc/manual/manual.tex:497-569)

---

