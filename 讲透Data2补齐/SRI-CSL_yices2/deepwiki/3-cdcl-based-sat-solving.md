<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 3 CDCL-based SAT Solving · fetched 2026-11-22 -->

# CDCL-based SAT Solving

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
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/frontend/yices_sat_new.c](src/frontend/yices_sat_new.c)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/io/term_printer.c](src/io/term_printer.c)
- [src/solvers/bv/bvbound_cache.c](src/solvers/bv/bvbound_cache.c)
- [src/solvers/cdcl/clause_pool.c](src/solvers/cdcl/clause_pool.c)
- [src/solvers/cdcl/clause_pool.h](src/solvers/cdcl/clause_pool.h)
- [src/solvers/cdcl/delegate.c](src/solvers/cdcl/delegate.c)
- [src/solvers/cdcl/delegate.h](src/solvers/cdcl/delegate.h)
- [src/solvers/cdcl/new_sat_solver.c](src/solvers/cdcl/new_sat_solver.c)
- [src/solvers/cdcl/new_sat_solver.h](src/solvers/cdcl/new_sat_solver.h)
- [src/solvers/cdcl/sat_parameters.h](src/solvers/cdcl/sat_parameters.h)
- [src/solvers/cdcl/sat_solver.h](src/solvers/cdcl/sat_solver.h)
- [src/solvers/cdcl/sat_solver_base_types.h](src/solvers/cdcl/sat_solver_base_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_base_types.h](src/solvers/cdcl/smt_core_base_types.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bv_slices.c](src/terms/bv_slices.c)
- [src/terms/bv_slices.h](src/terms/bv_slices.h)
- [src/terms/subst_cache.c](src/terms/subst_cache.c)
- [src/utils/arena.c](src/utils/arena.c)
- [src/utils/tag_map.h](src/utils/tag_map.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [tests/unit/test_pool_alloc.c](tests/unit/test_pool_alloc.c)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/show_data.c](utils/show_data.c)
- [utils/yices_version](utils/yices_version)

</details>



This page describes the Conflict-Driven Clause Learning (CDCL) SAT solver implementation in Yices2. The CDCL solver provides the boolean reasoning foundation for the SMT solver, implementing efficient propositional satisfiability checking and integrating with theory solvers to enable DPLL(T) functionality. For information about how this integrates with the overall SMT solving process, see [Core Architecture](#2) and [Theory Solvers](#5).

## CDCL Algorithm Overview

CDCL is a state-of-the-art algorithm for solving Boolean satisfiability (SAT) problems. It extends the classic DPLL algorithm with:

1. Conflict-driven learning: When a conflict is detected, the algorithm analyzes the cause and learns a new clause to avoid similar conflicts
2. Non-chronological backtracking: The algorithm can jump back multiple decision levels based on conflict analysis
3. Efficient propagation using watched literals
4. Dynamic variable selection heuristics
5. Periodic restarts and clause database management

The implementation in Yices2 follows this algorithmic pattern while adding several optimizations for performance.

```mermaid
flowchart TD
    A["Initialize"] --> B["Preprocess"]
    B --> C["Main Loop"]
    C --> D["Decision\nSelect unassigned variable"]
    D --> E["Propagation\nInfer assignments"]
    E --> F{"Conflict?"}
    F -->|"Yes"| G["Conflict Analysis\nLearn new clause"]
    G --> H{"Conflict at\nlevel 0?"}
    H -->|"Yes"| I["UNSAT"]
    H -->|"No"| J["Backtrack\nto appropriate level"]
    J --> E
    F -->|"No"| K{"All variables\nassigned?"}
    K -->|"Yes"| L["SAT"]
    K -->|"No"| D
```

Sources: [src/solvers/cdcl/new_sat_solver.c:246-399](), [src/solvers/cdcl/smt_core.c:146-242]()

## Core Data Structures

The CDCL implementation in Yices2 relies on several key data structures:

```mermaid
classDiagram
    class sat_solver_t {
        +clause_pool_t clauses
        +vector_t* watches
        +assignment_stack assignments
        +trail_t trail
        +nvar_heap_t heap
        +stats_t stats
    }
    
    class clause_pool_t {
        +uint32_t* data
        +uint32_t learned
        +uint32_t size
        +uint32_t capacity
        +uint32_t padding
    }
    
    class nclause_t {
        +uint32_t len
        +union aux
        +literal_t c[0]
    }
    
    class watch_t {
        +uint32_t capacity
        +uint32_t size
        +uint32_t data[0]
    }
    
    class assignment_stack {
        +assignment_t* stack
        +uint32_t top
        +uint32_t capacity
    }
    
    class nvar_heap_t {
        +bvar_t* heap
        +double* activity
        +uint32_t* index
        +uint32_t size
        +uint32_t capacity
    }
    
    sat_solver_t --> clause_pool_t : "stores clauses"
    sat_solver_t --> watch_t : "watched literals"
    sat_solver_t --> assignment_stack : "variable assignments"
    sat_solver_t --> nvar_heap_t : "variable ordering"
    clause_pool_t -- nclause_t : "contains"
```

### Solver Structure

The main solver structure `sat_solver_t` manages the state of the SAT solver, including:

- Pool of clauses (problem clauses and learned clauses)
- Watch lists for efficient propagation
- Variable assignments and decision levels
- Variable activity heap for decision heuristics
- Statistics and parameters

### Clause Representation

Clauses are stored in a pool (`clause_pool_t`) as arrays of literals:

- Each clause has a header containing its length and auxiliary data
- For problem clauses, the auxiliary data is used for subsumption checks
- For learned clauses, the auxiliary data stores the clause activity
- The first two literals of each clause are designated as watched literals

### Watch Lists

The solver uses a two-watched-literals scheme for efficient unit propagation:

- Each literal has a watch list containing clauses where it's a watched literal
- When a literal is assigned false, only its watch list needs to be checked
- Binary clauses receive special treatment for additional efficiency

### Variable Ordering

The variable ordering for decisions is maintained in a heap (`nvar_heap_t`) based on activity scores:

- Variables with higher activity scores are selected first
- Activity scores are updated during conflict analysis
- Periodically scaled to prevent overflow

Sources: [src/solvers/cdcl/new_sat_solver.h:73-246](), [src/solvers/cdcl/new_sat_solver.c:186-254](), [src/solvers/cdcl/smt_core.h:110-276]()

## Initialization and Configuration

The SAT solver is initialized with various parameters that control its behavior:

```c
// Initialize solver with n variables
void init_nsat_solver(sat_solver_t *solver, uint32_t n, bool preproc);

// Configure behavior
void nsat_set_randomness(sat_solver_t *solver, float random_probability);
void nsat_set_var_decay(sat_solver_t *solver, double decay);
void nsat_set_clause_decay(sat_solver_t *solver, float decay);
void nsat_set_reduce_fraction(sat_solver_t *solver, uint32_t fraction);
```

The solver supports multiple configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `VAR_DECAY_FACTOR` | 0.95 | Decay factor for variable activities |
| `CLAUSE_DECAY_FACTOR` | 0.999 | Decay factor for clause activities |
| `VAR_RANDOM_FACTOR` | 0.02 | Probability of random decisions |
| `KEEP_LBD` | 4 | LBD threshold for keeping learned clauses |
| `REDUCE_FACTOR` | 1.05 | Growth factor for clause reduction threshold |
| `RESTART_INTERVAL` | 10 | Minimal number of conflicts between restarts |

Sources: [src/solvers/cdcl/new_sat_solver.c:246-399](), [src/solvers/cdcl/delegate.c:126-136]()

## CDCL Algorithm Phases

### Decision Making

The decision phase selects an unassigned variable and assigns it a value:

```c
literal_t select_unassigned_literal(smt_core_t *core);
void decide_literal(smt_core_t *core, literal_t l);
```

The variable selection heuristic combines:
- VSIDS (Variable State Independent Decaying Sum) - variables involved in recent conflicts are preferred
- Random decisions with a small probability (controlled by `VAR_RANDOM_FACTOR`)
- Phase saving for value selection - remembers and reuses previous assignments

### Propagation

The propagation phase infers variable assignments based on current decisions:

```c
void smt_process(smt_core_t *core);
void smt_bounded_process(smt_core_t *core, uint64_t conflict_limit);
```

Propagation includes:
- Boolean constraint propagation (BCP) using watched literals
- Theory propagation when integrated with theory solvers
- Conflict detection when a clause becomes falsified

The watched literal scheme ensures efficient propagation:
- Only the watch lists of falsified literals need to be examined
- Watched literals are maintained to be either satisfied or undefined
- Binary clauses are handled specially for efficiency

### Conflict Analysis and Learning

When a conflict is detected, the solver analyzes the cause and learns a new clause:

```c
void analyze_final_conflict(sat_solver_t *solver);
void analyze_conflict(sat_solver_t *solver);
```

The conflict analysis:
1. Constructs the 1UIP (First Unique Implication Point) clause
2. Minimizes the clause when possible
3. Computes the LBD (Literal Block Distance) of the learned clause
4. Updates variable activities based on involvement in the conflict
5. Determines the backtrack level

### Backtracking

After conflict analysis, the solver backtracks to the appropriate decision level:

```c
void backtrack(sat_solver_t *solver, uint32_t level);
```

The backtracking:
1. Undoes assignments down to the target level
2. Maintains phase information for future decisions
3. Prepares for propagating the newly learned clause

Sources: [src/solvers/cdcl/new_sat_solver.c:5183-5448](), [src/solvers/cdcl/smt_core.c:969-1082](), [src/context/context_solver.c:146-188]()

## Integration with Theory Solvers (DPLL(T))

The CDCL SAT solver integrates with theory solvers to form a DPLL(T) architecture:

```mermaid
flowchart LR
    A["CDCL SAT Solver\n(Core)"] <--> B["SMT Core"]
    B <--> C["Egraph\n(UF Theory)"]
    B <--> D["Simplex\n(Arithmetic)"]
    B <--> E["BitVector\nSolver"]
    B <--> F["Function\nSolver"]
```

The integration happens through:

1. Theory propagation: Theory solvers can infer new assignments
   ```c
   void smt_th_check_and_propagate(smt_core_t *core);
   ```

2. Theory conflict handling: Theory solvers can report conflicts
   ```c
   void smt_learn_from_theory_conflict(smt_core_t *core, literal_t *conflict);
   ```

3. Theory-specific branching heuristics
   ```c
   literal_t theory_branch(smt_core_t *core, literal_t l);
   ```

This architecture allows the SAT solver to handle the boolean structure of the formula while delegating theory-specific reasoning to specialized solvers.

Sources: [src/solvers/cdcl/smt_core.c:340-409](), [src/context/context_solver.c:330-349]()

## Heuristics and Optimizations

### Variable Activity Heuristics

The VSIDS (Variable State Independent Decaying Sum) heuristic guides decision making:

- Variables involved in conflicts have their activity increased
- Activities decay over time to favor recent conflicts
- Variables with higher activity are selected first for decisions

```c
void bump_variable_activity(sat_solver_t *solver, bvar_t x);
void decay_variable_activities(sat_solver_t *solver);
```

### Restart Strategies

The solver implements several restart strategies:

- Geometric: Restart after a geometrically increasing number of conflicts
- Luby: Use the Luby sequence to determine restart intervals
- Adaptive: Adjust restart frequency based on search progress

```c
bool time_to_restart(sat_solver_t *solver);
void restart(sat_solver_t *solver);
```

### Clause Database Management

Learned clauses are periodically evaluated and some are removed:

```c
void reduce_clause_database(sat_solver_t *solver);
```

Clauses are evaluated based on:
- LBD (Literal Block Distance): Measures clause quality
- Activity: Indicates how frequently the clause has been involved in conflicts
- Size: Smaller clauses are generally more valuable

### Preprocessing Techniques

The solver includes several preprocessing techniques to simplify formulas:

```c
sat_status_t nsat_apply_preprocessing(sat_solver_t *solver);
```

Preprocessing includes:
- Subsumption: Remove clauses that are subsumed by others
- Variable elimination: Eliminate variables by resolution
- Failed literal detection: Identify literals that lead to immediate conflicts
- Binary clause simplification: Optimize handling of binary clauses

Sources: [src/solvers/cdcl/new_sat_solver.c:3890-4189](), [src/solvers/cdcl/new_sat_solver.c:4585-4849](), [src/context/context_solver.c:190-242]()

## Solver Delegation

Yices2 also supports delegating SAT solving to external solvers:

```c
void init_delegate(delegate_t *d, delegate_type_t solver_type, uint32_t nvars);
```

Supported external solvers (subject to build configuration):
- CaDiCaL
- CryptoMiniSat
- Kissat

This allows leveraging specialized external SAT solvers while maintaining the SMT integration.

Sources: [src/solvers/cdcl/delegate.c:126-136](), [src/solvers/cdcl/delegate.h:41-87]()

---

