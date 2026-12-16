<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 4 MCSAT Solver · fetched 2026-11-22 -->

# MCSAT Solver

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
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/mcsat/bool/bool_plugin.c](src/mcsat/bool/bool_plugin.c)
- [src/mcsat/bv/bv_plugin.c](src/mcsat/bv/bv_plugin.c)
- [src/mcsat/ite/ite_plugin.c](src/mcsat/ite/ite_plugin.c)
- [src/mcsat/nra/feasible_set_db.c](src/mcsat/nra/feasible_set_db.c)
- [src/mcsat/nra/feasible_set_db.h](src/mcsat/nra/feasible_set_db.h)
- [src/mcsat/nra/nra_plugin.c](src/mcsat/nra/nra_plugin.c)
- [src/mcsat/nra/nra_plugin_explain.c](src/mcsat/nra/nra_plugin_explain.c)
- [src/mcsat/nra/nra_plugin_explain.h](src/mcsat/nra/nra_plugin_explain.h)
- [src/mcsat/nra/nra_plugin_internal.c](src/mcsat/nra/nra_plugin_internal.c)
- [src/mcsat/nra/nra_plugin_internal.h](src/mcsat/nra/nra_plugin_internal.h)
- [src/mcsat/plugin.h](src/mcsat/plugin.h)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



The MCSAT (Model-Constructing Satisfiability) solver is an alternative solving approach in Yices2 particularly designed to handle complex theories like non-linear arithmetic. It complements the traditional CDCL (Conflict-Driven Clause Learning) approach and is activated when the problem characteristics require it. While the CDCL solver ([Core Architecture](#2) and [CDCL-based SAT Solving](#3)) focuses on boolean reasoning with theory propagation, MCSAT builds satisfying models incrementally by directly handling theory-specific reasoning through a plugin-based architecture.

## MCSAT Architecture Overview

The MCSAT solver consists of several core components that work together to determine the satisfiability of a formula. The architecture is built around a plugin system that allows specialized reasoning for different theories.

```mermaid
graph TD
    subgraph "mcsat_solver_t"
        Trail["mcsat_trail_t\n(Assignment Trail)"]
        VarDB["variable_db_t\n(Variable Database)"]
        PluginSys["Plugin System"]
        ModelBuild["Model Construction"]
        
        VarQueue["var_queue_t\n(Variable Decision Queue)"]
        Conflict["Conflict Resolution"]
        
        Trail -- "assignments" --> ModelBuild
        VarDB -- "term mapping" --> Trail
        VarQueue -- "decision variables" --> Trail
        PluginSys -- "propagations" --> Trail
        PluginSys -- "conflicts" --> Conflict
        Conflict -- "explanations" --> PluginSys
    end
    
    subgraph "Plugins"
        BoolP["bool_plugin_t\n(Boolean Logic)"]
        UFP["uf_plugin_t\n(Uninterpreted Functions)"]
        ITEP["ite_plugin_t\n(If-Then-Else)"]
        NRAP["nra_plugin_t\n(Non-linear Arithmetic)"]
        BVP["bv_plugin_t\n(Bitvectors)"]
        FFP["ff_plugin_t\n(Finite Fields)"]
    end
    
    PluginSys --- BoolP
    PluginSys --- UFP
    PluginSys --- ITEP
    PluginSys --- NRAP
    PluginSys --- BVP
    PluginSys --- FFP
    
    Context["context_t"] -- "assertions" --> VarDB
    VarDB -- "variables" --> PluginSys
    ModelBuild -- "model" --> Context
```

Sources: [src/mcsat/solver.c:119-313](). [src/mcsat/plugin.h](). [src/Makefile:340-398]().

### Core Components

1. **Assignment Trail (mcsat_trail_t)**: Manages the current partial assignment, tracking decisions and propagations in a backtrackable structure.

2. **Variable Database (variable_db_t)**: Maps between terms in the formula and internal variables used by the MCSAT solver.

3. **Plugin System**: A collection of specialized plugins for different theories that handle theory-specific reasoning.

4. **Variable Decision Queue (var_queue_t)**: Prioritizes variables for decisions based on heuristics.

5. **Conflict Resolution**: Handles conflicts detected during solving and computes explanations.

Sources: [src/mcsat/solver.c:119-313](). [src/mcsat/trail.c](). [src/mcsat/variable_db.c]().

## Plugin Architecture

The MCSAT solver relies on a plugin-based architecture to handle different theories. Each plugin implements a common interface but provides specialized reasoning for a specific theory.

```mermaid
classDiagram
    class plugin_t {
        <<interface>>
        +construct(plugin_context_t*)
        +destruct()
        +push()
        +pop()
        +propagate(trail_token_t*)
        +decide(variable_t, trail_token_t*)
        +explain_propagation(variable_t, ivector_t*)
        +explain_conflict(ivector_t*)
        +explain_evaluation(term_t, int_mset_t*, mcsat_value_t*)
        +new_term_notify(term_t, trail_token_t*)
    }

    class plugin_context_t {
        +plugin_id
        +var_db
        +tm
        +terms
        +types
        +trail
        +stats
        +request_term_notification_by_kind()
        +request_term_notification_by_type()
        +request_decision_calls()
        +request_restart()
        +request_gc()
        +bump_variable()
    }

    class bool_plugin_t {
        -clause_db_t
        -cnf_t
        -bcp_watch_manager_t
    }

    class uf_plugin_t {
        -equality_graph_t
    }

    class nra_plugin_t {
        -poly_constraint_db_t
        -feasible_set_db_t
        -lp_data_t
    }

    class bv_plugin_t {
        -bv_bdd_manager_t
        -bv_evaluator_t
        -bv_explainer_t
        -bv_feasible_set_db_t
    }

    class ff_plugin_t {
        -poly_constraint_db_t
        -ff_feasible_set_db_t
    }

    class ite_plugin_t {
    }

    plugin_t <|-- bool_plugin_t
    plugin_t <|-- uf_plugin_t
    plugin_t <|-- nra_plugin_t
    plugin_t <|-- bv_plugin_t
    plugin_t <|-- ff_plugin_t
    plugin_t <|-- ite_plugin_t

    plugin_t -- plugin_context_t : uses
```

Sources: [src/mcsat/plugin.h](). [src/mcsat/bool/bool_plugin.c](). [src/mcsat/uf/uf_plugin.c](). [src/mcsat/nra/nra_plugin.c](). [src/mcsat/bv/bv_plugin.c](). [src/mcsat/ff/ff_plugin.c](). [src/mcsat/ite/ite_plugin.c]().

### Plugin Interface

Each plugin must implement the following key functions:

1. **propagate**: Process newly assigned variables and derive logical consequences.
2. **decide**: Make decisions on unassigned variables.
3. **explain_propagation**: Explain why a value was propagated.
4. **explain_conflict**: Generate explanations for conflicts.
5. **explain_evaluation**: Explain how a term evaluates under the current assignment.
6. **new_term_notify**: Process newly introduced terms relevant to the plugin.

Sources: [src/mcsat/plugin.h:26-61]().

### Available Plugins

| Plugin | Purpose | Key Components |
|--------|---------|----------------|
| bool_plugin | Boolean reasoning | CNF conversion, BCP (Boolean Constraint Propagation) |
| uf_plugin | Uninterpreted functions and equality | Equality reasoning, congruence closure |
| nra_plugin | Non-linear real arithmetic | Polynomial constraint solving, feasible set computation |
| bv_plugin | Bitvector operations | BDD-based reasoning, specialized bitvector operations |
| ff_plugin | Finite fields | Field-specific constraint solving |
| ite_plugin | If-then-else constructs | ITE handling and propagation |

Sources: [src/mcsat/bool/bool_plugin.c](). [src/mcsat/uf/uf_plugin.c](). [src/mcsat/nra/nra_plugin.c](). [src/mcsat/bv/bv_plugin.c](). [src/mcsat/ff/ff_plugin.c](). [src/mcsat/ite/ite_plugin.c]().

## MCSAT Solving Workflow

The MCSAT solver follows a systematic workflow to find a satisfying assignment or prove unsatisfiability.

```mermaid
flowchart TD
    start(["Start"]) --> init["Initialize Solver\n(mcsat_init)"]
    init --> processAssertions["Process Assertions\n(register_assertion_term)"]
    processAssertions --> checkPending{"Pending\nRequests?"}
    
    checkPending -- "Yes" --> handleRequests["Handle Requests\n(restart/gc)"]
    handleRequests --> checkConsistent
    
    checkPending -- "No" --> checkConsistent{"Consistent?"}
    
    checkConsistent -- "No" --> processConflict["Process Conflict\n(process_conflict)"]
    processConflict --> addLemma["Add Lemma\n(mcsat_add_lemma)"]
    addLemma --> checkConsistent
    
    checkConsistent -- "Yes" --> checkComplete{"Complete\nAssignment?"}
    
    checkComplete -- "No" --> tryPropagate["Try Propagation\n(mcsat_propagate)"]
    tryPropagate --> propagateSuccess{"Propagation\nSuccessful?"}
    
    propagateSuccess -- "Yes" --> checkConsistent
    propagateSuccess -- "No" --> makeDecision["Make Decision\n(mcsat_make_decision)"]
    makeDecision --> checkConsistent
    
    checkComplete -- "Yes" --> sat["Return SAT\nBuild Model"]
    
    processConflict --> checkUnsatisfiable{"Root Level\nConflict?"}
    checkUnsatisfiable -- "Yes" --> unsat["Return UNSAT"]
```

Sources: [src/mcsat/solver.c:1423-1731](). [src/mcsat/solver.c:1856-2073]().

### Solving Steps

1. **Initialization**: The MCSAT solver is initialized with the formula to be solved.

2. **Processing Assertions**: Formulas are converted into terms and registered in the variable database.

3. **Propagation**: Plugins examine the current partial assignment and derive logical consequences.

4. **Decision**: When propagation stalls, a decision is made on an unassigned variable.

5. **Conflict Detection**: Contradictions in the current assignment are detected.

6. **Conflict Resolution**: When a conflict occurs, an explanation is generated and backtracking occurs.

7. **Model Construction**: When a complete satisfying assignment is found, a model is built.

Sources: [src/mcsat/solver.c:1423-1731](). [src/mcsat/solver.c:1856-2073]().

## Specialized Reasoning Capabilities

The MCSAT solver excels at handling complex theories, particularly those that are challenging for traditional CDCL solvers.

### Non-linear Arithmetic (NRA Plugin)

The NRA plugin handles non-linear polynomial constraints using advanced mathematical techniques:

1. **Polynomial Constraint Database**: Manages polynomial constraints and their feasible sets.
2. **Feasible Set Computation**: Determines possible values that satisfy polynomial constraints.
3. **CAD-based Reasoning**: Uses Cylindrical Algebraic Decomposition techniques for non-linear real arithmetic.

Sources: [src/mcsat/nra/nra_plugin.c](). [src/mcsat/nra/nra_plugin_explain.c](). [src/mcsat/nra/feasible_set_db.c]().

### Bitvector Operations (BV Plugin)

The BV plugin provides specialized reasoning for bit-vector operations:

1. **BDD-based Representation**: Uses Binary Decision Diagrams for efficient bitvector constraint processing.
2. **Specialized Explainers**: Includes tailored explanation algorithms for different types of bitvector constraints.
3. **Feasible Set Computation**: Efficiently computes possible values for bitvector variables.

Sources: [src/mcsat/bv/bv_plugin.c](). [src/mcsat/bv/bv_bdd_manager.c](). [src/mcsat/bv/bv_explainer.c]().

## Integration with Yices2

The MCSAT solver integrates with the rest of Yices2 through the context architecture.

```mermaid
sequenceDiagram
    participant User as "User API"
    participant Context as "context_t"
    participant CoreManage as "Context Manager"
    participant Delegate as "Delegate"
    participant MCSAT as "MCSAT Solver"
    participant CDCL as "CDCL Solver"
    
    User->>Context: yices_check_context()
    Context->>CoreManage: check_context()
    CoreManage->>Delegate: delegate_check_context()
    
    alt Complex theories (nonlinear arithmetic)
        Delegate->>MCSAT: mcsat_solver_check()
        MCSAT-->>Delegate: STATUS_SAT/STATUS_UNSAT
    else Standard theories
        Delegate->>CDCL: check_with_cdcl()
        CDCL-->>Delegate: STATUS_SAT/STATUS_UNSAT
    end
    
    Delegate-->>CoreManage: Status
    CoreManage-->>Context: Status
    Context-->>User: Status
    
    alt STATUS_SAT
        User->>Context: yices_get_model()
        Context->>MCSAT: Build Model
        MCSAT-->>Context: model_t
        Context-->>User: model_t
    end
```

Sources: [src/context/context_solver.c:2132-2236](). [src/solvers/cdcl/delegate.c](). [src/mcsat/solver.c:2225-2309]().

### Key Integration Points

1. **Context Manager**: Decides when to use MCSAT versus CDCL based on the formula characteristics.

2. **Delegate**: Handles the selection and coordination between solvers.

3. **Model Construction**: MCSAT builds models directly from its trail when a satisfying assignment is found.

4. **Theory Integration**: MCSAT plugins directly handle theory constraints rather than relying on separate theory solvers.

Sources: [src/context/context_solver.c:2132-2236](). [src/context/context.h](). [src/solvers/cdcl/delegate.c]().

## Performance Considerations

MCSAT uses several heuristics and optimizations to improve performance:

1. **Variable Decision Heuristics**: Prioritizes variables based on activity scores similar to VSIDS in CDCL.

2. **Restart Strategies**: Implements Luby-sequence based restarts to escape search space plateaus.

3. **Caching Mechanisms**: Caches evaluation results and feasible sets to avoid redundant computations.

4. **Learning and Forgetting**: Learns lemmas from conflicts and periodically forgets less useful ones.

Sources: [src/mcsat/solver.c:325-345](). [src/mcsat/solver.c:625-736](). [src/mcsat/nra/nra_plugin.c:101-150]().

## MCSAT vs. CDCL

While both MCSAT and CDCL aim to determine satisfiability, they differ in their approaches:

| Aspect | MCSAT | CDCL |
|--------|-------|------|
| Assignment Types | Theory-consistent partial assignments | Boolean assignments with theory checks |
| Conflict Resolution | Theory-specific explanations | Boolean resolution with theory lemmas |
| Theory Integration | Direct through plugins | Through separate theory solvers |
| Strength | Complex theories (e.g., nonlinear arithmetic) | Boolean reasoning with linear theories |
| Model Construction | Built incrementally during search | Constructed after search completes |

Sources: [src/context/context_solver.c](). [src/solvers/cdcl/delegate.c](). [src/mcsat/solver.c]().

## APIs and Configuration

The MCSAT solver can be configured through various options:

1. **Feature Detection**: Applications can check for MCSAT support using `yices_has_mcsat()`.

2. **Configuration Options**: MCSAT-specific options can be set using context configuration.

3. **Internal APIs**: The solver exposes internal functions for advanced usage patterns.

Sources: [src/include/yices.h:114-130](). [src/api/yices_api.c]().

---

