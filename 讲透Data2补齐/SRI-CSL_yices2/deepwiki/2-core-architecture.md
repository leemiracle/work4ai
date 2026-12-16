<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.c](src/context/context.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_simplifier.c](src/context/context_simplifier.c)
- [src/context/context_simplifier.h](src/context/context_simplifier.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/context/context_types.h](src/context/context_types.h)
- [src/context/context_utils.c](src/context/context_utils.c)
- [src/context/context_utils.h](src/context/context_utils.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_limits.h](src/include/yices_limits.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bit_term_conversion.c](src/terms/bit_term_conversion.c)
- [src/terms/bvarith64_buffer_terms.c](src/terms/bvarith64_buffer_terms.c)
- [src/terms/bvarith_buffer_terms.c](src/terms/bvarith_buffer_terms.c)
- [src/terms/bvfactor_buffers.c](src/terms/bvfactor_buffers.c)
- [src/terms/bvfactor_buffers.h](src/terms/bvfactor_buffers.h)
- [src/terms/bvlogic_buffers.c](src/terms/bvlogic_buffers.c)
- [src/terms/bvpoly_buffers.c](src/terms/bvpoly_buffers.c)
- [src/terms/bvpoly_buffers.h](src/terms/bvpoly_buffers.h)
- [src/terms/elim_subst.c](src/terms/elim_subst.c)
- [src/terms/elim_subst.h](src/terms/elim_subst.h)
- [src/terms/full_subst.c](src/terms/full_subst.c)
- [src/terms/power_products.c](src/terms/power_products.c)
- [src/terms/power_products.h](src/terms/power_products.h)
- [src/terms/rba_buffer_terms.c](src/terms/rba_buffer_terms.c)
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/term_manager.h](src/terms/term_manager.h)
- [src/terms/term_utils.c](src/terms/term_utils.c)
- [src/terms/term_utils.h](src/terms/term_utils.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This document describes the core architecture of the Yices SMT solver, focusing on the central components and their interactions. Yices is designed as a modular, extensible Satisfiability Modulo Theories (SMT) solver that implements the CDCL(T) architecture, combining a SAT solver with specialized theory solvers. For information about specific theory solvers, see [Theory Solvers](#5).

## High-Level Architecture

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
```

The architecture follows a CDCL(T) design pattern where:
- Multiple frontends provide different interfaces for users
- The **Context Manager** is the central coordination component
- The **Term Manager** and **Type System** handle term creation and type checking
- The **Solver Core** coordinates between a CDCL SAT solver and multiple theory solvers
- Two main solving architectures are supported: traditional CDCL-based and MCSAT (Model-Constructing Satisfiability)

Sources:
- [src/api/yices_api.c:18-131](): API implementation
- [src/context/context.h:19-46](: Context definitions
- [src/Makefile:103-341](): Core components and their organization

## Context Manager

The Context Manager is implemented in the `context_t` structure and serves as the central component of Yices, coordinating the solving process.

```mermaid
graph TD
    Context["Context"] --> Terms["Term Table"]
    Context --> Types["Type Table"]
    Context --> Core["SMT Core"]
    Context --> Intern["Internalization Table"]
    
    Context --> Egraph["Egraph Solver"]
    Context --> Simplex["Simplex Solver"]
    Context --> BVSolver["BitVector Solver"]
    Context --> FunSolver["Function Solver"]
    Context --> MCSAT["MCSAT Solver"]
    
    Context --> AssertStack["Assertion Stack"]
    Context --> ModelGen["Model Generator"]
    Context --> Simplifier["Simplifier"]
    
    Intern --> CodeMapping["Term to Solver Code Mapping"]
    AssertStack --> Push["Push/Pop Support"]
    AssertStack --> Backtracking["Backtracking"]
```

The `context_t` structure contains:
- References to global **term** and **type tables**
- An **internalization table** that maps terms to solver-specific representations
- References to theory solvers (egraph, simplex, BV, etc.)
- The **SMT core** that implements the SAT solving algorithm
- An **assertion stack** for managing assertions and backtracking
- **Simplification** mechanisms for formula preprocessing

The Context provides operations for:
- Assertion management (`assert_formula`)
- Satisfiability checking (`check_context`)
- Model construction (`get_model`)
- Backtracking (`push_context`/`pop_context`)

Sources:
- [src/context/context.c:19-21](): Purpose declaration
- [src/context/context.c:60-75](): Internalization functions
- [src/context/context_solver.c:19-24](): Solving procedures

## Term and Type System

Yices has a rich term and type system for representing formulas, managed by the Term Manager.

```mermaid
graph TD
    Term["Term"] --> Const["Constants"]
    Term --> Var["Variables"]
    Term --> App["Applications"]
    Term --> BVOps["BitVector Operations"]
    Term --> ArithOps["Arithmetic Operations"]
    Term --> BoolOps["Boolean Operations"]
    
    Const --> BoolConst["Boolean Constants"]
    Const --> IntConst["Integer Constants"]
    Const --> RealConst["Real Constants"]
    Const --> BVConst["BitVector Constants"]
    
    Type["Type"] --> Bool["Bool Type"]
    Type --> Int["Int Type"]
    Type --> Real["Real Type"]
    Type --> BV["BitVector Type"]
    Type --> Fun["Function Type"]
    Type --> Tuple["Tuple Type"]
    Type --> Unint["Uninterpreted Type"]
```

### Type System

The type system supports:
- Basic types: Bool, Int, Real
- Bit-vector types with sizes from 1 to MAX_BVSIZE
- Function types for functions and arrays
- Tuple types for composite data
- Uninterpreted types for abstract types

Each type is represented by a `type_t` index into the global type table.

### Term Representation

Terms are represented as a DAG (Directed Acyclic Graph) with hash-consing to share common subexpressions. Each term is identified by a `term_t` index into the global term table.

Term categories include:
- **Constants**: Boolean, integer, real, bit-vector constants
- **Variables**: Uninterpreted terms
- **Composite terms**: Function applications, arithmetic operations, etc.
- **Special terms**: Boolean operations, bit-vector operations, etc.

The Term Manager provides:
- Term construction functions
- Term simplification
- Type checking
- DAG traversal utilities

Sources:
- [src/include/yices_types.h:40-42](): Core type definitions
- [src/terms/term_manager.c:41-69](): Term manager initialization
- [src/terms/term_utils.c:19-23](): Term manipulation utilities

## CDCL(T) Framework

Yices implements the CDCL(T) framework in the `smt_core_t` structure, which extends the Conflict-Driven Clause Learning (CDCL) algorithm with theory reasoning.

```mermaid
graph TD
    Core["CDCL SAT Solver"] --> VarManager["Variable Manager"]
    Core --> ClauseDB["Clause Database"]
    Core --> PropEngine["Propagation Engine"]
    Core --> Conflict["Conflict Analysis"]
    Core --> Backtrack["Backtracking"]
    Core --> Decide["Decision Engine"]
    
    PropEngine --> UnitProp["Unit Propagation"]
    PropEngine --> TheoryProp["Theory Propagation"]
    
    Core <--> TheorySolvers["Theory Solvers"]
    
    TheorySolvers --> CheckSAT["Check Satisfiability"]
    TheorySolvers --> Explain["Generate Explanations"]
    TheorySolvers --> Propagate["Propagate Consequences"]
    TheorySolvers --> Model["Update Model"]
```

### Core Components

The CDCL(T) framework includes:

1. **Variable Management**: Creating and tracking boolean variables
2. **Clause Management**: Storing and manipulating clauses
3. **Propagation Engine**: Unit propagation and theory propagation
4. **Conflict Analysis**: Detecting and analyzing conflicts
5. **Decision Engine**: Selecting variables for decisions
6. **Backtracking**: Undoing decisions when conflicts occur

### Theory Integration

Theory solvers integrate with the CDCL core through:

- **Theory Literals**: Boolean variables representing theory constraints
- **Theory Propagation**: Theory-specific inference rules
- **Theory Conflict Detection**: Finding theory-specific conflicts
- **Theory Explanations**: Generating explanations for conflicts

This integration uses a callback interface defined in the `th_smt_interface_t` structure.

Sources:
- [src/solvers/cdcl/smt_core.h:19-47](): CDCL module description
- [src/solvers/cdcl/smt_core.c:149-195](): Core CDCL functionality
- [src/context/context_solver.c:144-188](): Search functions

## Internalization Process

Internalization is the key process that converts high-level terms into solver-specific representations. This is critical for bridging the gap between the user-level term representation and the internal solver structures.

```mermaid
flowchart TD
    Term["Term"] --> Analyze["Term Analysis"]
    Analyze --> TheorySelect["Theory Selection"]
    TheorySelect --> VarCreate["Variable Creation"]
    VarCreate --> ConstraintGen["Constraint Generation"]
    ConstraintGen --> ClauseGen["Clause Generation"]
    
    subgraph "Boolean Level"
        ClauseGen --> SAT["SAT Solver"]
    end
    
    subgraph "Theory Level"
        ConstraintGen --> TheorySolver["Theory Solver"]
    end
    
    SAT <--> TheorySolver
```

### Internalization Steps

The main internalization functions handle different term types:

```c
static occ_t internalize_to_eterm(context_t *ctx, term_t t);
static literal_t internalize_to_literal(context_t *ctx, term_t t);
static thvar_t internalize_to_arith(context_t *ctx, term_t t);
static thvar_t internalize_to_bv(context_t *ctx, term_t t);
```

These functions map a term to one of:
- An E-graph term (for uninterpreted functions and equality reasoning)
- A boolean literal (for propositional reasoning)
- An arithmetic variable (for numeric reasoning)
- A bit-vector variable (for bit-vector reasoning)

The internalization table tracks which solver is responsible for each term and maintains the mapping between terms and their internal representations.

Sources:
- [src/context/context.c:60-75](): Internalization function declarations
- [src/context/context.c:197-225](): Code to internalization mapping
- [src/context/internalization_codes.h](): Internalization mapping codes

## Solving Process

The solving process in Yices orchestrates multiple components to determine formula satisfiability.

```mermaid
flowchart TD
    Input["Input Formula"] --> Preprocess["Preprocessing"]
    Preprocess --> Intern["Internalization"]
    Intern --> Solve["SAT Solving"]
    
    Solve --> Decide["Make Decision"]
    Decide --> Propagate["Propagate"]
    Propagate --> Conflict{"Conflict?"}
    
    Conflict -->|"Yes"| Analyze["Conflict Analysis"]
    Analyze --> Learn["Learn Clause"]
    Learn --> Backtrack["Backtrack"]
    Backtrack --> Decide
    
    Conflict -->|"No"| Check{"All Assigned?"}
    Check -->|"No"| Decide
    Check -->|"Yes"| TheoryCheck["Theory Check"]
    
    TheoryCheck --> TheoryConflict{"Theory Conflict?"}
    TheoryConflict -->|"Yes"| TheoryExplain["Theory Explanation"]
    TheoryExplain --> Learn
    
    TheoryConflict -->|"No"| BuildModel["Build Model"]
    BuildModel --> Output["Output SAT + Model"]
    
    Analyze --> UNSAT{"Learned Empty?"}
    UNSAT -->|"Yes"| OutputUNSAT["Output UNSAT"]
```

### Solving Phases

1. **Preprocessing**: Simplifying formulas through:
   - Term normalization
   - Boolean simplification
   - Arithmetic simplification
   - Equality abstraction

2. **Internalization**: Converting terms to solver representations
   - Mapping terms to theory-specific variables
   - Creating clauses for boolean structure

3. **SAT Solving**: Boolean reasoning with CDCL
   - Decision making: choosing variable assignments
   - Propagation: inferring consequences
   - Conflict detection: finding contradictions
   - Learning: adding new clauses from conflicts

4. **Theory Reasoning**: Theory-specific checks
   - Consistency checking: verifying assignments
   - Propagation: inferring additional constraints
   - Explanation: justifying theory conflicts

5. **Model Construction**: Building a model when satisfiable
   - Converting internal assignments to user-level values
   - Constructing function interpretations

The solver supports different search strategies, including variations on:
- Decision heuristics (VSIDS, phase saving)
- Restart strategies (geometric, Luby sequence)
- Clause database management

Sources:
- [src/context/context_solver.c:133-242](): Search implementation
- [src/context/context_simplifier.c:19-25](): Preprocessing
- [src/solvers/cdcl/smt_core.c:383-561](): CDCL algorithm

## Context Architecture Variants

Yices supports different context architectures based on the problem domain:

| Architecture | Description | Theory Solvers |
|--------------|-------------|----------------|
| `CTX_ARCH_EG_HYBRID` | Default architecture | Egraph, Simplex, BV solver |
| `CTX_ARCH_EGFUN_HYBRID` | Support for functions | Egraph, Simplex, BV solver, Function solver |
| `CTX_ARCH_MCSAT` | Model-constructing SAT | MCSAT plugins |
| `CTX_ARCH_IFW_HYBRID` | Integer DL specialization | IDL Floyd-Warshall solver |
| `CTX_ARCH_RFW_HYBRID` | Real DL specialization | RDL Floyd-Warshall solver |

The architecture selection impacts which theory solvers are initialized and how terms are internalized. This modular approach allows Yices to be efficient across different problem domains.

Sources:
- [src/context/context_utils.h](): Architecture definitions
- [src/context/context.c:800-900](): Context initialization based on architecture

## Memory Management

Yices employs sophisticated memory management techniques to handle large formulas efficiently:

### Term Representation Optimization

- **DAG Structure**: Terms are represented as DAGs to share common subexpressions
- **Hash Consing**: Identical terms are stored only once
- **Term Tables**: Fixed-size arrays with dynamic expansion for efficient storage

### Clause Management

- **Watch Lists**: Two-watched literal scheme for efficient unit propagation
- **Activity-Based Deletion**: Learned clauses are pruned based on activity measures
- **Memory Pools**: Efficient allocation for clauses of similar sizes

### Data Structures

Core data structures include:
- **Global Tables**: Term and type tables
- **Context-Specific Tables**: Internalization and assertion tables
- **Solver-Specific Structures**: SAT solver variables, clauses, and watch lists

Sources:
- [src/terms/term_manager.c:47-68](): Term manager initialization
- [src/solvers/cdcl/smt_core.c:147-198](): SAT solver data structures
- [src/api/yices_api.c:123-146](): Global data structure management

## Summary

The Yices core architecture provides a flexible, extensible framework for SMT solving. The context manager coordinates between the term system and solver components, while the internalization process bridges the gap between high-level terms and solver-specific representations. This architecture enables Yices to handle a wide range of logical theories efficiently.

---

