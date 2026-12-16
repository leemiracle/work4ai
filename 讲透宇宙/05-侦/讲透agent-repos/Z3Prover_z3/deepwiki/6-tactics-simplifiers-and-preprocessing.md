<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 6 Tactics, Simplifiers, and Preprocessing · fetched 2026-11-19 -->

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

