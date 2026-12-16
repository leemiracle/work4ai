<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 13 Glossary · fetched 2026-11-19 -->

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