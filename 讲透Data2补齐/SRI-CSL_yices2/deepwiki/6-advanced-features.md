<!-- source: DeepWiki mcp.deepwiki.com · repo SRI-CSL/yices2 · page 6 Advanced Features · fetched 2026-11-22 -->

# Advanced Features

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
- [src/exists_forall/ef_analyze.c](src/exists_forall/ef_analyze.c)
- [src/exists_forall/ef_analyze.h](src/exists_forall/ef_analyze.h)
- [src/exists_forall/ef_skolemize.c](src/exists_forall/ef_skolemize.c)
- [src/exists_forall/ef_skolemize.h](src/exists_forall/ef_skolemize.h)
- [src/exists_forall/ef_values.c](src/exists_forall/ef_values.c)
- [src/exists_forall/ef_values.h](src/exists_forall/ef_values.h)
- [src/exists_forall/efsolver.c](src/exists_forall/efsolver.c)
- [src/exists_forall/efsolver.h](src/exists_forall/efsolver.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/solvers/quant/ef_problem.c](src/solvers/quant/ef_problem.c)
- [src/solvers/quant/ef_problem.h](src/solvers/quant/ef_problem.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This page provides an overview of Yices' advanced solving capabilities beyond its core SAT, SMT, and theory solver functionalities. The features documented here represent Yices' support for handling quantified formulas and more complex problem domains that go beyond standard SMT solving. For information about the core architecture and theory solvers, see [Core Architecture](#2) and [Theory Solvers](#5).

## Overview of Advanced Features

Yices supports several advanced features that extend its solving capabilities:

1. **Exists-Forall Solving** - For handling quantified formulas of the form ∃x∀y.φ(x,y)
2. **Quantifier Handling and E-matching** - For dealing with arbitrary quantified formulas
3. **Model-Based Quantifier Elimination** - For eliminating quantifiers using model-based techniques

These advanced features build on top of Yices' core architecture and theory solvers to handle more complex logical formulations.

Sources: [src/exists_forall/efsolver.h](), [src/exists_forall/ef_analyze.h](), [src/solvers/quant/quant_solver.c]()

## Exists-Forall Solver

The Exists-Forall (EF) solver handles formulas of the form ∃x∀y.φ(x,y), where the goal is to find values for the existential variables x such that the formula φ(x,y) holds for all possible values of the universal variables y. This type of formula appears in many applications, including synthesis problems, game solving, and verification.

### Architecture of the Exists-Forall Solver

```mermaid
graph TD
    Client["EF Client (ef_client_t)"] --> Analyzer["Formula Analyzer (ef_analyzer_t)"]
    Client --> Solver["EF Solver (ef_solver_t)"]
    
    Analyzer --> Problem["Problem Representation (ef_prob_t)"]
    Analyzer --> Skolemizer["Skolemizer (ef_skolemize_t)"]
    
    Problem --> EVars["Existential Variables"]
    Problem --> UVars["Universal Variables"]
    Problem --> Constraints["Constraints/Assertions"]
    
    Solver --> ExistsContext["Exists Context"]
    Solver --> ForallContext["Forall Context"]
    Solver --> ValueTable["Value Table (ef_table_t)"]
    
    ExistsContext --> CoreSolvers["Core SMT Solvers"]
    ForallContext --> CoreSolvers
    
    Solver --> Skolemizer
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Client,Analyzer,Solver,Problem,Skolemizer,ExistsContext,ForallContext,ValueTable component;
```

The EF solver operates through a Counter-Example Guided Inductive Synthesis (CEGIS) loop:

1. **Problem Analysis**: The `ef_analyzer_t` examines the formula to identify existential and universal variables
2. **Initial Candidate**: The solver proposes candidate values for existential variables
3. **Counter-Example Search**: It searches for counter-examples (values of universal variables) that falsify the formula
4. **Refinement**: If counter-examples are found, the solver refines the candidate solution
5. **Skolemization**: When appropriate, universal quantifiers are eliminated via skolemization

Sources: [src/exists_forall/efsolver.c:192-260](), [src/exists_forall/ef_client.c](), [src/exists_forall/ef_analyze.c:128-187]()

### EF Solver Workflow

```mermaid
sequenceDiagram
    participant User
    participant EFClient as "EF Client"
    participant EFSolver as "EF Solver"
    participant ExistsCtx as "Exists Context"
    participant ForallCtx as "Forall Context"
    
    User->>EFClient: exists_forall_api call
    EFClient->>EFSolver: init_ef_solver()
    
    loop CEGIS Loop
        EFSolver->>ExistsCtx: Solve for existentials
        ExistsCtx-->>EFSolver: Candidate solution
        
        EFSolver->>ForallCtx: Check universal validity
        ForallCtx-->>EFSolver: Counter-example or valid
        
        alt Counter-example found
            EFSolver->>EFSolver: Refine candidate
        else Valid solution
            EFSolver-->>EFClient: SAT + model
        end
    end
    
    alt No solution exists
        EFSolver-->>EFClient: UNSAT
    end
    
    EFClient-->>User: Result
```

The EF solver maintains two separate SMT contexts:
- **Exists Context**: For finding candidate solutions for existential variables
- **Forall Context**: For checking if the formula is valid for all values of universal variables

Sources: [src/exists_forall/efsolver.c:609-747](), [src/exists_forall/ef_client.c:268-357]()

## Quantifier Handling and E-matching

Yices supports handling of arbitrary quantified formulas through E-matching, a technique for quantifier instantiation based on pattern matching.

### E-matching Architecture

```mermaid
graph TD
    QSolver["Quantifier Solver (quant_solver_t)"] --> Patterns["Pattern Matcher"]
    QSolver --> EMatchCompiler["E-matching Compiler"]
    QSolver --> EMatchExecutor["E-matching Executor"]
    QSolver --> TermLearner["Term Learner"]
    QSolver --> CnstrLearner["Constraint Learner"]
    
    Patterns --> MatchInstr["Matching Instructions"]
    EMatchCompiler --> MatchInstr
    
    MatchInstr --> EMatchExecutor
    
    EMatchExecutor --> Instances["Quantifier Instances"]
    
    Instances --> TermLearner
    Instances --> CnstrLearner
    
    TermLearner --> CoreSolvers["Core SMT Solvers"]
    CnstrLearner --> CoreSolvers
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class QSolver,Patterns,EMatchCompiler,EMatchExecutor,TermLearner,CnstrLearner,MatchInstr,Instances component;
```

The quantifier solving process involves:

1. **Pattern Selection**: Identifying terms or subterms as triggers for instantiation
2. **Instruction Compilation**: Converting patterns into matching instructions
3. **E-matching Execution**: Finding matches in the current context
4. **Instance Generation**: Creating ground instances of quantified formulas
5. **Learning**: Adding learned instances to the context

Sources: [src/solvers/quant/quant_ematching.c](), [src/solvers/quant/quant_solver.c](), [src/solvers/quant/ematch_compile.c]()

### Pattern-Based E-matching Process

```mermaid
flowchart LR
    subgraph "Input"
        QFormula["Quantified Formula"]
        Patterns["Pattern Selection"]
    end
    
    subgraph "Compilation"
        Instructions["Matching Instructions"]
    end
    
    subgraph "Execution"
        EGraph["E-graph Search"]
        Instances["Generated Instances"]
    end
    
    subgraph "Learning"
        TermLearn["Term Learning"]
        CnstrLearn["Constraint Learning"]
    end
    
    QFormula --> Patterns
    Patterns --> Instructions
    Instructions --> EGraph
    EGraph --> Instances
    Instances --> TermLearn
    Instances --> CnstrLearn
    TermLearn --> Results["Solver Results"]
    CnstrLearn --> Results
```

Yices implements E-matching with several optimizations:
- Efficient pattern selection to minimize the number of instances
- Incremental matching to avoid redundant work
- Instance prioritization based on relevance

Sources: [src/solvers/quant/ematch_execute.c](), [src/solvers/quant/term_learner.c](), [src/solvers/quant/cnstr_learner.c]()

## Model-Based Quantifier Elimination

Yices also supports model-based quantifier elimination, which eliminates quantifiers by constructing explicit models and projections.

### Model-Based Elimination Process

```mermaid
graph TD
    Model["Model Construction"] --> Implicant["Literal Collection/Implicant"]
    Implicant --> Projection["Model Projection"]
    Projection --> QElimination["Quantifier Elimination"]
    
    Model --> ArithProjection["Arithmetic Projection"]
    ArithProjection --> QElimination
    
    QElimination --> QFFormula["Quantifier-Free Formula"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Model,Implicant,Projection,QElimination,ArithProjection,QFFormula component;
```

The model-based approach works as follows:

1. **Model Construction**: Build a model for the quantifier-free body of the formula
2. **Implicant Extraction**: Extract literals from the model that imply the formula
3. **Projection**: Project the model to eliminate quantified variables
4. **Substitution**: Replace quantified variables with model values or functions

For arithmetic theories, Yices implements specialized projection techniques based on:
- Fourier-Motzkin elimination for linear real arithmetic
- Cooper's method for linear integer arithmetic
- Virtual substitution for non-linear arithmetic when available

Sources: [src/model/projection.c](), [src/model/literal_collector.c](), [src/model/arith_projection.c]()

## Integration with the Core Solver

The advanced features in Yices integrate with the core SAT/SMT solving infrastructure through various interfaces.

```mermaid
graph TD
    API["Yices API"] --> ContextMgr["Context Manager"]
    
    ContextMgr --> EFClient["EF Client"]
    ContextMgr --> QuantContext["Quantifier Context"]
    ContextMgr --> CoreContext["Core Context"]
    
    EFClient --> EFSolver["EF Solver"]
    QuantContext --> QuantSolver["Quantifier Solver"]
    
    EFSolver --> CoreSolvers["Core Solvers"]
    QuantSolver --> CoreSolvers
    CoreContext --> CoreSolvers
    
    CoreSolvers --> CDCL["CDCL SAT Solver"]
    CoreSolvers --> EGraph["E-graph"]
    CoreSolvers --> Simplex["Simplex"]
    CoreSolvers --> BVSolver["BV Solver"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class API,ContextMgr,EFClient,QuantContext,CoreContext,EFSolver,QuantSolver,CoreSolvers,CDCL,EGraph,Simplex,BVSolver component;
```

The integration provides:
- A unified API for both quantified and quantifier-free problems
- Shared term and type management
- Common model representation
- Coordinated solving strategies

Sources: [src/api/yices_api.c:64-131](), [src/context/context_solver.c:357-743]()

## Usage and Configuration

Advanced features in Yices can be configured through parameters and options.

### Exists-Forall Solver Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `ef_gen_mode` | Generation mode for EF solver | `EF_GEN_BY_SUBST_OPTION` |
| `ef_max_samples` | Maximum number of samples to try | 0 (unlimited) |
| `ef_max_iters` | Maximum number of CEGIS iterations | 0 (unlimited) |
| `max_ematching` | Whether to use E-matching | `false` |

### Quantifier Solver Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `inst_threshold` | Instance threshold | 1000 |
| `max_inst_rounds` | Maximum number of instantiation rounds | 2 |
| `max_ematch_rounds` | Maximum number of E-matching rounds | 1 |
| `ematching_multipattern` | Whether to use multi-patterns | `true` |

Sources: [src/solvers/quant/quant_parameters.c](), [src/exists_forall/ef_parameters.c](), [src/context/context_solver.c:468-519]()

## Limitations and Considerations

When using Yices' advanced features, keep in mind the following limitations:

1. **Completeness**: Quantifier handling is generally incomplete (semi-decision procedure)
2. **Performance**: Quantified formulas can significantly increase solving time
3. **Pattern Selection**: E-matching performance depends heavily on good pattern selection
4. **Skolemization**: May introduce function symbols that complicate the problem

For optimal performance:
- Use the exists-forall solver for ∃∀ formulas rather than the general quantifier solver
- Provide explicit patterns for E-matching when possible
- Consider quantifier-free approximations when appropriate

Sources: [src/exists_forall/efsolver.c:192-228](), [src/solvers/quant/quant_solver.c]()

---

