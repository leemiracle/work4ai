<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 3 Theory Solvers · fetched 2026-11-19 -->

# Theory Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast/arith_decl_plugin.cpp](src/ast/arith_decl_plugin.cpp)
- [src/ast/arith_decl_plugin.h](src/ast/arith_decl_plugin.h)
- [src/ast/bv_decl_plugin.cpp](src/ast/bv_decl_plugin.cpp)
- [src/ast/bv_decl_plugin.h](src/ast/bv_decl_plugin.h)
- [src/ast/rewriter/arith_rewriter.cpp](src/ast/rewriter/arith_rewriter.cpp)
- [src/ast/rewriter/arith_rewriter.h](src/ast/rewriter/arith_rewriter.h)
- [src/ast/rewriter/bv_rewriter.cpp](src/ast/rewriter/bv_rewriter.cpp)
- [src/ast/rewriter/bv_rewriter.h](src/ast/rewriter/bv_rewriter.h)
- [src/ast/rewriter/poly_rewriter.h](src/ast/rewriter/poly_rewriter.h)
- [src/ast/rewriter/poly_rewriter_def.h](src/ast/rewriter/poly_rewriter_def.h)
- [src/ast/rewriter/seq_rewriter.cpp](src/ast/rewriter/seq_rewriter.cpp)
- [src/ast/rewriter/seq_rewriter.h](src/ast/rewriter/seq_rewriter.h)
- [src/ast/seq_decl_plugin.cpp](src/ast/seq_decl_plugin.cpp)
- [src/ast/seq_decl_plugin.h](src/ast/seq_decl_plugin.h)
- [src/math/lp/bound_analyzer_on_row.h](src/math/lp/bound_analyzer_on_row.h)
- [src/math/lp/implied_bound.h](src/math/lp/implied_bound.h)
- [src/math/lp/lar_solver.cpp](src/math/lp/lar_solver.cpp)
- [src/math/lp/lar_solver.h](src/math/lp/lar_solver.h)
- [src/math/lp/lp_bound_propagator.h](src/math/lp/lp_bound_propagator.h)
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
- [src/nlsat/tactic/nlsat_tactic.cpp](src/nlsat/tactic/nlsat_tactic.cpp)
- [src/params/bv_rewriter_params.pyg](src/params/bv_rewriter_params.pyg)
- [src/params/smt_params_helper.pyg](src/params/smt_params_helper.pyg)
- [src/smt/seq_eq_solver.cpp](src/smt/seq_eq_solver.cpp)
- [src/smt/seq_regex.cpp](src/smt/seq_regex.cpp)
- [src/smt/seq_regex.h](src/smt/seq_regex.h)
- [src/smt/smt_justification.cpp](src/smt/smt_justification.cpp)
- [src/smt/smt_justification.h](src/smt/smt_justification.h)
- [src/smt/theory_lra.cpp](src/smt/theory_lra.cpp)
- [src/smt/theory_seq.cpp](src/smt/theory_seq.cpp)
- [src/smt/theory_seq.h](src/smt/theory_seq.h)
- [src/smt/theory_seq_empty.h](src/smt/theory_seq_empty.h)
- [src/tactic/arith/purify_arith_tactic.cpp](src/tactic/arith/purify_arith_tactic.cpp)

</details>



This page describes the theory solvers in Z3, which are specialized decision procedures for different logical theories. Theory solvers are a core component of Z3's SMT (Satisfiability Modulo Theories) framework. Each theory solver implements efficient decision procedures for a specific domain, such as linear arithmetic, strings, sequences, arrays, or floating-point arithmetic.

For information about the core SMT architecture that uses these theory solvers, see [Core Solver Architecture](#2).

## Theory Solver Architecture

Theory solvers in Z3 follow a common interface pattern through which they interact with the rest of the system. Each solver is responsible for internalizing expressions, detecting conflicts, propagating consequences, and constructing models.

### Class Hierarchy and Integration

The primary interface for theories is defined in `smt_theory.h`. Modern solvers often use the `euf::solver` architecture which integrates theories directly into the SAT core. The `smt::context` orchestrates these solvers, handling the lifecycle of theory variables and internalization.

```mermaid
graph TD
    subgraph "Core Solver [src/smt/smt_context.h]"
        C["smt::context"]
        SAT["sat::solver"]
        EUF["euf::solver"]
    end
    
    subgraph "Theory Solvers [src/smt/smt_theory.h]"
        TS_BASE["smt::theory (Base Class)"]
        TS_BASE --> LRA["theory_lra<br>Linear Arithmetic"]
        TS_BASE --> SEQ["theory_seq<br>Sequences/Strings"]
        TS_BASE --> BV["theory_bv<br>Bit-Vectors"]
    end
    
    C --- TS_BASE
    EUF --- TS_BASE
    LRA --> LAR["lp::lar_solver"]
    SEQ --> REW["seq_rewriter"]
    LRA --> NLA["nla::core"]
```

Sources: [src/smt/smt_theory.h:1-100](), [src/smt/theory_lra.cpp:59-83](), [src/smt/theory_seq.h:41-43]()

### Theory Interface

All theory solvers implement a set of core callbacks to interact with the SMT context. Key methods include:

*   **Internalization**: `internalize_atom` and `internalize_term` convert AST expressions into theory-specific internal data structures, such as `lpvar` for arithmetic [src/smt/theory_lra.cpp:88-104]().
*   **Assignment Handlers**: `new_eq_eh` and `new_diseq_eh` are called when the core solver assigns an equality or disequality [src/smt/theory_seq.h:148-160]().
*   **Final Check**: `final_check_eh` is invoked when the SAT solver finds a full assignment, allowing the theory to perform complete but potentially expensive checks [src/smt/theory_seq.cpp:18-97]().

Sources: [src/smt/theory_seq.h:41-100](), [src/smt/theory_lra.cpp:59-150]()

## Linear and Non-Linear Arithmetic

The arithmetic theory solver handles constraints over real and integer variables. It is centered around a dual simplex core (`lar_solver`) and extended with modules for non-linear and integer reasoning.

For details, see [Linear and Non-Linear Arithmetic](#3.1).

### Arithmetic Solver Components

```mermaid
graph LR
    subgraph "theory_lra [src/smt/theory_lra.cpp]"
        IMP["theory_lra::imp"]
        LAR["lp::lar_solver (Simplex)"]
        NLA["nla::core (Non-Linear)"]
        LIA["lp::int_solver (Integer)"]
    end
    
    IMP --> LAR
    IMP --> NLA
    IMP --> LIA
    NLA --> NLSAT["nlsat::solver"]
```

*   **Linear Arithmetic**: Managed by `lar_solver`, which maintains a tableau and performs pivoting to find feasible solutions [src/math/lp/lar_solver.h:51-100](). It tracks `columns_with_changed_bounds` to trigger propagation [src/math/lp/lar_solver.h:76-77]().
*   **Non-Linear Arithmetic**: Handled by `nla::core`, which uses lemma generation (tangent planes, monotonicity, Horner's rule) and Gröbner bases to refine linear approximations [src/math/lp/nla_core.cpp:25-54]().
*   **Integer Arithmetic**: Managed by `lp::int_solver`, which implements Gomory cuts and branch-and-bound techniques [src/math/lp/lar_solver.cpp:57-57]().

Sources: [src/smt/theory_lra.cpp:177-185](), [src/math/lp/lar_solver.cpp:18-52](), [src/math/lp/nla_core.cpp:25-44](), [src/math/lp/nla_core.h:51-68]()

## Sequences and Strings

The sequence theory solver handles strings, regular expressions, and general sequences. It relies heavily on term rewriting, skolemization, and axiom instantiation.

For details, see [Sequences and Strings](#3.2).

### Sequence Solving Pipeline

The `theory_seq` solver applies a cascading sequence of sub-solvers during the `final_check` phase:

1.  **Equality Solving**: Uses `solution_map` to track and simplify word equations [src/smt/theory_seq.h:87-125]().
2.  **Regex Propagation**: Managed by `seq_regex`, which utilizes `seq_monadic` for deciding membership constraints using derivatives or bisimulation [src/smt/seq_regex.cpp:48-60]().
3.  **Rewriting**: The `seq_rewriter` applies rules for `OP_SEQ_CONCAT`, `OP_SEQ_LENGTH`, and regular expression operators like `OP_RE_STAR` [src/ast/rewriter/seq_rewriter.cpp:153-180]().

Sources: [src/smt/theory_seq.cpp:18-97](), [src/ast/rewriter/seq_rewriter.cpp:201-210](), [src/smt/seq_regex.h:48-60]()

## Bit-Vectors and Rewriting

Bit-vector reasoning in Z3 is handled by `theory_bv` and an extensive rewriting framework.

For details, see [Bit-Vectors and Rewriting](#3.3).

*   **Bit-Blasting**: Translates bit-vector operations into SAT clauses.
*   **Rewriting**: The `bv_rewriter` applies algebraic simplifications (e.g., bitwise identities) before bit-blasting [src/ast/rewriter/bv_rewriter.h:1-50]().
*   **Plugin System**: The `bv_decl_plugin` defines the bit-vector sorts and operators (e.g., `concat`, `extract`) [src/ast/bv_decl_plugin.h:1-50]().

Sources: [src/ast/rewriter/bv_rewriter.cpp:1-100](), [src/ast/bv_decl_plugin.cpp:1-50]()

## Recursive Functions

The recursive function theory handles user-defined functions with recursive definitions.

For details, see [Recursive Functions](#3.4).

*   **Definition Management**: Tracks function bodies and termination properties.
*   **Unrolling**: Performs depth-limited expansion of recursive calls during the search process.
*   **Axiom Generation**: Dynamically adds clauses representing function unfoldings to the solver context.

## Floating-Point, Arrays, and Other Theories

Z3 supports several other theories including IEEE floating-point, arrays, and datatypes.

For details, see [Floating-Point, Arrays, and Other Theories](#3.5).

*   **Floating-Point**: Typically reduces floating-point constraints to bit-vectors using the `fpa2bv_converter`. It handles special values like NaN and Infinity according to IEEE 754.
*   **Arrays**: Implements the theory of functional arrays with extensionality, using on-demand lemma generation for `select` and `store` operations.
*   **Special Relations**: Handled via specific plugins, such as `seq_decl_plugin` for sequence-specific relations like `OP_SEQ_PREFIX` and `OP_SEQ_SUFFIX` [src/ast/seq_decl_plugin.h:43-44]().

Sources: [src/ast/seq_decl_plugin.cpp:176-200](), [src/ast/seq_decl_plugin.h:32-115]()

## Theory Combination

Z3 implements theory combination primarily via **equality sharing** (Nelson-Oppen style). The `euf::solver` or `smt::context` acts as the central hub, maintaining the congruence closure of terms. When a theory (like `theory_lra`) discovers an equality, it notifies the context via `m_arith_eq_adapter` [src/smt/theory_lra.cpp:83-85]().

```mermaid
sequenceDiagram
    participant Context as smt::context
    participant EUF as euf::solver
    participant T1 as theory_lra
    participant T2 as theory_seq

    Context->>EUF: Assign literal
    EUF->>T1: new_eq_eh(x, y)
    T1->>T1: Internalize & Solve
    T1->>EUF: Propagate equality
    EUF->>T2: new_eq_eh(y, z)
```

Sources: [src/smt/smt_context.h:1-100](), [src/smt/theory_lra.cpp:83-85](), [src/smt/theory_seq.h:148-160]()

---

