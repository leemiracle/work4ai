<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 5 Theory Solvers · fetched 2026-11-22 -->

# Theory Solvers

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



This page provides an overview of the theory solvers in Yices2, explaining their architecture, purpose, and how they integrate with the core CDCL SAT solver. Theory solvers are specialized modules that handle constraints expressed in specific logical theories, such as linear arithmetic, bit-vectors, or uninterpreted functions.

In the DPLL(T) architecture used by Yices, the "T" stands for Theory, and these theory solvers are responsible for checking the satisfiability of formulas in their respective theories when the CDCL SAT solver assigns truth values to theory atoms.

For information about the MCSAT-based approach for complex theories like non-linear arithmetic, see [MCSAT Solver](#4).

## Theory Solver Architecture

Yices implements a traditional DPLL(T) architecture where a CDCL SAT solver core is coupled with various theory solvers. This architecture follows the Nelson-Oppen approach for combining theories, with the E-graph solver playing a central role in equality sharing.

### Theory Solver Framework

```mermaid
graph TD
    Core["CDCL SAT Core"]
    Core <--> TheorySolvers["Theory Solvers Framework"]
    TheorySolvers <--> Egraph["E-graph Solver"]
    TheorySolvers <--> Simplex["Simplex Solver"]
    TheorySolvers <--> BVSolver["BitVector Solver"]
    TheorySolvers <--> FunSolver["Function Solver"]
    TheorySolvers <--> FloydWarshall["Floyd-Warshall Solvers"]
    
    Egraph <--> Simplex
    Egraph <--> BVSolver
    Egraph <--> FunSolver
    
    subgraph "Interface"
        CoreInterface["- Propagation\n- Conflict Explanation\n- Backtracking\n- Final Check"]
    end
    
    TheorySolvers --- CoreInterface
    
    class Core,TheorySolvers,CoreInterface primary;
    class Egraph,Simplex,BVSolver,FunSolver,FloydWarshall secondary;
```

Sources:
- [src/solvers/cdcl/smt_core.h:23-47]()
- [src/context/context.c:60-75]()
- [src/context/context.h:33-45]()

### Term Internalization Process

The internalization process converts high-level Yices terms to the internal representations used by theory solvers:

```mermaid
flowchart LR
    Term["User-level Term"] --> Context["Context"]
    Context --> InternTable["Internalization Table"]
    InternTable --> Classifier["Term Classifier"]
    
    Classifier -->|"Boolean"| Literal["Literals\n(SMT Core)"]
    Classifier -->|"Arithmetic"| ArithVar["Arithmetic Variables\n(Simplex Solver)"]
    Classifier -->|"BitVector"| BVVar["BitVector Variables\n(BV Solver)"]
    Classifier -->|"UF/Tuple/Function"| ETerm["E-terms\n(E-graph Solver)"]
    
    subgraph "Theory-Specific Representation"
        Literal
        ArithVar
        BVVar
        ETerm
    end
```

The context contains methods for internalizing terms to each theory solver:
- `internalize_to_eterm`: For E-graph terms (equality, UF, tuples, functions)
- `internalize_to_literal`: For boolean terms
- `internalize_to_arith`: For integer/real terms
- `internalize_to_bv`: For bit-vector terms

Sources:
- [src/context/context.c:71-74]()
- [src/context/context.c:83-220]()
- [src/context/context_utils.h:226-235]()

## Core Theory Solvers

Yices implements several specialized theory solvers to handle different logical theories:

### E-graph Solver (Egraph)

The E-graph solver is responsible for reasoning about equality and uninterpreted functions. It plays a central role in the theory combination framework by handling shared equalities between theories.

Key features:
- Maintains equivalence classes of terms
- Implements congruence closure
- Provides explanations for derived equalities
- Handles disequality constraints
- Serves as the communication hub between different theory solvers

Sources:
- [src/solvers/egraph/egraph.c]()
- [src/solvers/egraph/egraph_explanations.c]()
- [src/solvers/egraph/theory_explanations.c]()

### Simplex Solver (Linear Arithmetic)

The Simplex solver handles linear arithmetic constraints over real and integer variables. It implements a variant of the Simplex algorithm specialized for SMT solving.

Key features:
- Supports both real and integer arithmetic
- Handles linear equations and inequalities
- Provides integer solutions through Gomory cuts
- Implements specialized algorithms for bounds propagation
- Generates conflict explanations for unsatisfiable constraints

Sources:
- [src/solvers/simplex/simplex.c]()
- [src/solvers/simplex/gomory_cuts.c]()
- [src/solvers/simplex/integrality_constraints.c]()

### Floyd-Warshall Solvers (Difference Logic)

Yices includes specialized solvers for difference logic constraints of the form x - y ≤ c, implemented using the Floyd-Warshall algorithm:

- **IDL Solver**: For Integer Difference Logic (x - y ≤ c where x, y are integers)
- **RDL Solver**: For Real Difference Logic (x - y ≤ c where x, y are reals)

These solvers are more efficient than the general Simplex solver for problems that only involve difference constraints.

Sources:
- [src/solvers/floyd_warshall/idl_floyd_warshall.c]()
- [src/solvers/floyd_warshall/rdl_floyd_warshall.c]()

### BitVector Solver

The BitVector solver handles constraints over fixed-width bit-vectors. It supports a wide range of bit-vector operations including arithmetic, logical, and comparison operations.

Key components:
- **Bit-blaster**: Converts bit-vector operations to boolean constraints
- **BV Polynomial Compiler**: Handles arithmetic operations efficiently
- **BV DAG Representation**: Internal representation of bit-vector terms
- **BV Atom Table**: Manages bit-vector atoms for the SMT core

Sources:
- [src/solvers/bv/bit_blaster.c]()
- [src/solvers/bv/bvpoly_compiler.c]()
- [src/solvers/bv/bvpoly_dag.c]()
- [src/solvers/bv/bvsolver.c]()

### Function/Array Solver

The Function solver handles constraints involving arrays and uninterpreted functions. It implements the theory of arrays with extensionality and supports high-order reasoning.

Key features:
- Array reads and writes
- Function application
- Function extensionality
- Array extensionality
- Lambda terms

Sources:
- [src/solvers/funs/fun_solver.c]()
- [src/solvers/funs/stratification.c]()

## Theory Solver Interfaces

The theory solvers in Yices implement a standard interface to interact with the SMT core. This interface is defined through a set of function pointers in the SMT core data structure.

### Theory Interface Functions

| Function | Purpose |
|----------|---------|
| `assert_lit` | Assert a literal to the theory solver |
| `increase_decision_level` | Notify the theory solver that the decision level has increased |
| `push` | Push a backtracking point |
| `pop` | Backtrack to a previous state |
| `propagate` | Perform theory propagation |
| `final_check` | Perform a full consistency check when all variables are assigned |
| `explain_literal` | Explain why a literal was propagated |
| `explain_conflict` | Provide an explanation for a conflict |
| `get_model` | Build a model if the constraints are satisfiable |

Sources:
- [src/solvers/cdcl/smt_core.h:399-416]()
- [src/context/context.c:4067-4106]()

### Theory Propagation and Conflict Handling

When a theory solver detects that a constraint must be satisfied or that the current partial assignment leads to a conflict:

1. For propagation: The theory solver notifies the SMT core about a propagated literal
2. For conflicts: The theory solver provides an explanation (in the form of a clause)
3. The SMT core uses these explanations for conflict-driven clause learning

```mermaid
sequenceDiagram
    participant Core as CDCL Core
    participant Theory as Theory Solver
    
    Core->>Theory: assert_lit(l)
    Theory->>Theory: Process constraint
    
    alt Propagation
        Theory->>Core: theory_propagate(l')
        Core->>Theory: explain_literal(l')
        Theory->>Core: Returns explanation clause
    else Conflict
        Theory->>Core: theory_conflict()
        Core->>Theory: explain_conflict()
        Theory->>Core: Returns conflict clause
    end
    
    Core->>Core: Conflict analysis & backtracking
```

Sources:
- [src/solvers/cdcl/smt_core.c:3950-4020]()
- [src/context/context_solver.c:117-133]()

## Theory Combination

Yices implements the Nelson-Oppen approach for combining theory solvers, with the E-graph solver playing a central role in managing equality sharing between theories.

### Theory Communication Architecture

```mermaid
graph TD
    Core["CDCL SAT Core"]
    Core <--> Egraph["E-graph Solver"]
    
    Egraph <--> Simplex["Simplex Solver"]
    Egraph <--> BVSolver["BitVector Solver"]
    Egraph <--> FunSolver["Function Solver"]
    
    subgraph "Equality Sharing"
        Egraph -->|"x = y"| Simplex
        Egraph -->|"a = b"| BVSolver
        Simplex -->|"v1 = v2"| Egraph
        BVSolver -->|"bv1 = bv2"| Egraph
    end
    
    class Core,Egraph primary;
    class Simplex,BVSolver,FunSolver secondary;
```

In this architecture:
1. Each theory solver reasons about constraints in its theory
2. When a theory solver derives an equality between variables, it notifies the E-graph
3. The E-graph shares relevant equalities with other theory solvers
4. This process continues until a fixed point is reached or a conflict is detected

Sources:
- [src/solvers/egraph/egraph.c]()
- [src/solvers/egraph/theory_explanations.c]()
- [src/context/context.c:3066-3098]()

### Theory Combination Workflow

The theory combination process follows these steps:

1. The SMT core assigns truth values to theory atoms
2. Each theory solver processes its constraints
3. Theory-specific reasoning produces equalities or conflicts
4. The E-graph propagates derived equalities to other theories
5. If a conflict is detected, an explanation is generated and returned to the core
6. If no conflict is found and all variables are assigned, the problem is satisfiable

Sources:
- [src/context/context_solver.c:390-433]()
- [src/solvers/cdcl/smt_core.c:4570-4620]()

## Implementation Structure

Yices organizes its theory solvers in a modular way, with each solver implemented in its own directory under `src/solvers/`:

| Directory | Theory Solver |
|-----------|---------------|
| `solvers/egraph/` | E-graph solver for equality and uninterpreted functions |
| `solvers/simplex/` | Simplex solver for linear arithmetic |
| `solvers/bv/` | BitVector solver |
| `solvers/funs/` | Function/array solver |
| `solvers/floyd_warshall/` | Floyd-Warshall solvers for difference logic |
| `solvers/quant/` | Quantifier solver |

The SMT core in `solvers/cdcl/` coordinates these theory solvers during the search process.

Sources:
- [src/Makefile:87-93]()
- [Makefile.build:89-93]()

## Theory Solver Initialization and Configuration

The context initializes and configures theory solvers based on the context architecture, which specifies which theory solvers are needed:

```mermaid
flowchart TD
    Config["Context Configuration"] --> Context["Context Initialization"]
    Context --> DetectArchitecture["Detect Required Architecture"]
    DetectArchitecture --> InitSolvers["Initialize Theory Solvers"]
    
    InitSolvers -->|"If needed"| InitEgraph["Initialize E-graph"]
    InitSolvers -->|"If needed"| InitSimplex["Initialize Simplex"]
    InitSolvers -->|"If needed"| InitBV["Initialize BV Solver"]
    InitSolvers -->|"If needed"| InitFuns["Initialize Function Solver"]
    
    InitEgraph --> SetupTheoryCombo["Setup Theory Combination"]
```

The context configuration determines which theory solvers are created based on the logical theories used in the formulas being solved.

Sources:
- [src/context/context.c:3550-3620]()
- [src/context/context.h:37-45]()
- [src/api/context_config.c]()

---

