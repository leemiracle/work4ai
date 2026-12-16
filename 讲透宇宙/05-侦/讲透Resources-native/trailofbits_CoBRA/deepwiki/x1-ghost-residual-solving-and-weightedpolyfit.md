<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · extra page Ghost Residual Solving and WeightedPolyFit · fetched 2026-11-16 -->

# Ghost Residual Solving and WeightedPolyFit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/BasisTransform.h](include/cobra/core/BasisTransform.h)
- [include/cobra/core/GhostBasis.h](include/cobra/core/GhostBasis.h)
- [include/cobra/core/GhostResidualSolver.h](include/cobra/core/GhostResidualSolver.h)
- [include/cobra/core/MultivarPolyRecovery.h](include/cobra/core/MultivarPolyRecovery.h)
- [include/cobra/core/NullPolyGenerator.h](include/cobra/core/NullPolyGenerator.h)
- [include/cobra/core/WeightedPolyFit.h](include/cobra/core/WeightedPolyFit.h)
- [lib/core/GhostBasis.cpp](lib/core/GhostBasis.cpp)
- [lib/core/GhostResidualSolver.cpp](lib/core/GhostResidualSolver.cpp)
- [lib/core/MultivarPolyRecovery.cpp](lib/core/MultivarPolyRecovery.cpp)
- [lib/core/WeightedPolyFit.cpp](lib/core/WeightedPolyFit.cpp)
- [test/core/test_ghost_basis.cpp](test/core/test_ghost_basis.cpp)
- [test/core/test_ghost_residual_solver.cpp](test/core/test_ghost_residual_solver.cpp)
- [test/core/test_multivar_poly_recovery.cpp](test/core/test_multivar_poly_recovery.cpp)
- [test/core/test_null_poly_generator.cpp](test/core/test_null_poly_generator.cpp)
- [test/core/test_weighted_poly_fit.cpp](test/core/test_weighted_poly_fit.cpp)

</details>



## Purpose and Scope

This section documents the specialized algebraic solvers used by the **Decomposition Engine** to resolve "Ghost" residuals—non-polynomial arithmetic artifacts that manifest when bitwise and arithmetic operations interact (e.g., $x \cdot y - (x \land y)$). It details the ghost primitive basis (`GhostBasis`), the boolean-null classifiers and solvers (`GhostResidualSolver`), the 2-adic weighted linear solver (`WeightedPolyFit`), multivariate polynomial recovery (`MultivarPolyRecovery`), and auxiliary polynomial tools (`NullPolyGenerator`, `PolyNormalizer`).

## GhostBasis and Primitives

The `GhostBasis` module defines a collection of ghost primitives: expressions that evaluate identically to zero over the boolean hypercube $\{0,1\}^n$ but take non-zero values in full-width $\mathbb{Z}/2^w\mathbb{Z}$ space `[include/cobra/core/GhostBasis.h:1-28]`, `[lib/core/GhostBasis.cpp:7-77]()`.

| Primitive Name | Arity | Implementation / Evaluation | Semantic Role |
| :--- | :--- | :--- | :--- |
| `mul_sub_and` | 2 | `(x * y) - (x & y)` | Primary MBA ghost; relates product to bitwise intersection `[lib/core/GhostBasis.cpp:24-36]()`. |
| `mul3_sub_and3` | 3 | `(x * y * z) - (x & y & z)` | Ternary extension of the product ghost `[lib/core/GhostBasis.cpp:39-59]()`. |

Sources:
- `[include/cobra/core/GhostBasis.h:1-28]()`
- `[lib/core/GhostBasis.cpp:7-77]()`

## GhostResidualSolver

The `GhostResidualSolver` classifies and solves residuals remaining after core extraction. It identifies "Boolean-null" residuals—expressions evaluating to zero on all boolean assignments while remaining non-zero on general integers `[include/cobra/core/GhostResidualSolver.h:27-53]`, `[lib/core/GhostResidualSolver.cpp:73-104]()`.

### Key Functions and Data Flow
- **`IsBooleanNullResidual`**: Verifies that a residual $r$ vanishes on $\{0,1\}^n$ and evaluates to non-zero on a deterministic probe bank `[lib/core/GhostResidualSolver.cpp:73-104]()`.
- **`SolveGhostResidual`**: Solves for a single scaled ghost primitive $r = c \cdot g(\text{vars})$ using 2-adic coefficient inference `[lib/core/GhostResidualSolver.cpp:106-180]()`.
- **`SolveFactoredGhostResidual`**: Solves for a factored residual $r = q(\text{vars}) \cdot g(\text{vars})$ where $q$ is a low-degree polynomial, invoking `RecoverWeightedPoly` `[include/cobra/core/GhostResidualSolver.h:50-53]`, `[lib/core/GhostResidualSolver.cpp:182-240]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R["ResidualEvaluator"]
        BN["BooleanNullCheck"]
        GS["GhostSearch"]
        FS["FactoredSearch"]
    end

    subgraph "CodeEntitySpace"
        Evaluator["Evaluator (include/cobra/core/Simplifier.h)"]
        IsBN["IsBooleanNullResidual (include/cobra/core/GhostResidualSolver.h)"]
        SolveGR["SolveGhostResidual (lib/core/GhostResidualSolver.cpp)"]
        SolveFGR["SolveFactoredGhostResidual (lib/core/GhostResidualSolver.cpp)"]
        WPolyFit["RecoverWeightedPoly (include/cobra/core/WeightedPolyFit.h)"]
        GBasis["GetGhostBasis (include/cobra/core/GhostBasis.h)"]
    end

    Evaluator --> IsBN
    IsBN -- "Returns True" --> SolveGR
    SolveGR -- "Iterate Basis" --> GBasis
    SolveGR -- "If Single Fails" --> SolveFGR
    SolveFGR --> WPolyFit
```

Sources:
- `[include/cobra/core/GhostResidualSolver.h:12-55]()`
- `[lib/core/GhostResidualSolver.cpp:73-240]()`

## WeightedPolyFit

`WeightedPolyFit` solves the equation $r(x) = q(x) \cdot w(x)$ where $w(x)$ is a known weight function (such as a ghost primitive) `[include/cobra/core/WeightedPolyFit.h:22-43]()`.

### Implementation Details
- **Basis Enumeration (`EnumerateBasis`)**: Generates multivariate falling-factorial basis components up to `max_degree`, sorted by total degree `[lib/core/WeightedPolyFit.cpp:36-68]()`.
- **2-Adic Linear Solver (`Solve2Adic`)**: Performs Gaussian elimination with pivot selection based on 2-adic valuation ($\text{countr\_zero}$). Computes modular inverses in $\mathbb{Z}/2^k\mathbb{Z}$ via `ModInverseOdd` `[lib/core/WeightedPolyFit.cpp:73-143]()`.
- **Grid Probing (`TrySolve`)**: Evaluates target and weight functions on an interpolation grid to assemble the system matrix $M\mathbf{c} = \mathbf{y}$ `[lib/core/WeightedPolyFit.cpp:145-210]()`.

Sources:
- `[include/cobra/core/WeightedPolyFit.h:1-45]()`
- `[lib/core/WeightedPolyFit.cpp:1-210]()`

## MultivarPolyRecovery and Auxiliary Solvers

Multivariate polynomial recovery and helper passes deal with standard polynomial structures and zero-equivalent forms.

### MultivarPolyRecovery
Recovers polynomials from black-box evaluations using falling-factorial interpolation and forward differences `[lib/core/MultivarPolyRecovery.cpp:36-138]()`.
- **`RecoverMultivarPoly`**: Computes tensor-product forward differences and applies divisibility checks to extract falling-factorial coefficients `[lib/core/MultivarPolyRecovery.cpp:142-156]()`.
- **`RecoverAndVerifyPoly`**: Iterates over degrees from `min_degree` to `max_degree_cap`, verifying candidate expressions via `FullWidthCheckEval` `[include/cobra/core/MultivarPolyRecovery.h:40-44]()`.

### NullPolyGenerator and PolyNormalizer
- **`NullPolyGenerator`**: Generates null polynomials that evaluate to zero across $\mathbb{Z}/2^k\mathbb{Z}$ domains `[include/cobra/core/NullPolyGenerator.h:1-25]()`.
- **`PolyNormalizer`**: Reduces polynomial expressions into canonical monomial form to facilitate cost reductions and equivalence checks `[lib/core/PolyNormalizer.cpp:1-40]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TargetEval["TargetEvaluator"]
        PolyRec["MultivariatePolynomialRecovery"]
        DegEsc["DegreeEscalation"]
        Norm["PolynomialNormalization"]
    end

    subgraph "CodeEntitySpace"
        Eval["Evaluator (include/cobra/core/Simplifier.h)"]
        RecMultivar["RecoverMultivarPoly (include/cobra/core/MultivarPolyRecovery.h)"]
        RecVerify["RecoverAndVerifyPoly (include/cobra/core/MultivarPolyRecovery.h)"]
        NormPoly["NormalizedPoly (include/cobra/core/PolyIR.h)"]
        NullGen["NullPolyGenerator (include/cobra/core/NullPolyGenerator.h)"]
    end

    Eval --> RecMultivar
    RecMultivar --> RecVerify
    RecVerify --> NormPoly
    NormPoly --> NullGen
```

Sources:
- `[include/cobra/core/MultivarPolyRecovery.h:1-46]()`
- `[lib/core/MultivarPolyRecovery.cpp:1-156]()`
- `[include/cobra/core/NullPolyGenerator.h:1-25]()`

---

