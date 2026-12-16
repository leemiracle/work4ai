<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 4 Verification and Correctness · fetched 2026-11-16 -->

# Verification and Correctness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/SelfCheck.h](include/cobra/core/SelfCheck.h)
- [lib/core/OrchestratorPasses.cpp](lib/core/OrchestratorPasses.cpp)
- [lib/core/VerifyCandidate.cpp](lib/core/VerifyCandidate.cpp)
- [test/core/test_residual_solver_passes.cpp](test/core/test_residual_solver_passes.cpp)

</details>



Verification is a critical phase in the CoBRA pipeline that ensures simplified expressions are semantically equivalent to the original input. Because MBA simplification often involves complex transformations—such as Change of Basis (CoB) butterfly transforms, polynomial recovery, and meet-in-the-middle template searches—CoBRA employs a multi-tiered verification strategy ranging from probabilistic sampling to formal equivalence proofs.

The verification state of any `WorkItem` is tracked via the `VerificationState` enum, which transitions from `kUnverified` to either `kVerified` or `kRejected` based on the outcome of the verification passes [lib/core/VerifyCandidate.cpp:47-47]().

### Verification Overview

CoBRA uses three primary mechanisms to validate correctness:
1.  **Signature Checking**: Comparing the 1-bit boolean signature vectors of the original and simplified expressions.
2.  **Spot-Check/Full-Width Verification**: Sampling random 64-bit inputs to detect arithmetic discrepancies that 1-bit signatures might miss.
3.  **Formal Verification (Optional)**: Using the Z3 SMT solver to prove equivalence across the entire bitvector space.

### System Architecture for Verification

The following diagram illustrates how verification entities interact within the `Orchestrator` and `DecompositionEngine`.

**Verification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Expression"]
        Candidate["Simplification Candidate"]
        Result["Verified Result"]
    end

    subgraph "Code Entity Space"
        Evaluator["Evaluator Class"]
        VerifyPass["RunVerifyCandidate()"]
        FullWidth["FullWidthCheckEval()"]
        SigCheck["SignatureCheck()"]
        Z3Verify["Z3Verify()"]
        
        Input --> SigCheck
        SigCheck --> Candidate
        Candidate --> VerifyPass
        VerifyPass --> FullWidth
        FullWidth -- "Optional" --> Z3Verify
        Z3Verify --> Result
    end

    style Input stroke-dasharray: 5 5
    style Candidate stroke-dasharray: 5 5
    style Result stroke-dasharray: 5 5
```
Sources: [lib/core/VerifyCandidate.cpp:7-16]()

---

### Spot-Check and Full-Width Verification
This is the default verification path enabled via `Options::spot_check` [include/cobra/core/Simplifier.h:20-20](). It handles cases where an expression was simplified in a reduced variable space (after `EliminateAuxVars`) and must be validated against the original high-dimensional input.

Key components include:
*   **`FullWidthCheckEval`**: Performs random 64-bit input sampling to find counter-examples.
*   **`VerifyInOriginalSpace`**: Maps variables from the simplified "real" space back to the original input indices to ensure global correctness [lib/core/VerifyCandidate.cpp:32-34]().
*   **`RunVerifyCandidate`**: An orchestrator pass that consumes `CandidatePayload` items and promotes them to `kVerified` state if they pass full-width checks [lib/core/VerifyCandidate.cpp:36-58]().
*   **`SelfCheckSemilinear`**: Validates semilinear reconstructed structures against original IR [include/cobra/core/SelfCheck.h:15-18]().

For details, see [Spot-Check and Full-Width Verification](#4.1).

Sources: [lib/core/VerifyCandidate.cpp:7-70](), [include/cobra/core/SelfCheck.h:1-20]()

### Z3 Formal Equivalence Verification
For users requiring absolute certainty, CoBRA integrates with the Z3 SMT solver. This path is used to prove that two expressions are equivalent for all possible inputs of a given bitwidth.

Key components include:
*   **`Z3Verify`**: The primary entry point for coefficient-based equivalence proofs.
*   **`Z3VerifyExprs`**: Directly converts two `Expr` ASTs into Z3 bitvector expressions for comparison.
*   **`cobra-verify` library**: A dedicated library for managing SMT solver interactions and timeouts.

For details, see [Z3 Formal Equivalence Verification](#4.2).

Sources: [lib/core/VerifyCandidate.cpp:7-70]()

### Signature and Evaluator Mechanics
The `Evaluator` class is the workhorse of the verification system. It can evaluate expressions using either a lambda-based functional approach or a `CompiledExpr` for high-performance stack-based execution [include/cobra/core/Evaluator.h:33-75]().

**Verification Logic Flow**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NLStart["Simplify Request"]
        NLCand["Candidate Generated"]
        NLDone["Verified Candidate"]
    end

    subgraph "Code Entity Space"
        Classify["ClassifyAst"] --> Sig["Evaluate Signature"]
        Sig --> Aux["EliminateAuxVars()"]
        Aux --> Simplify["Simplification Passes"]
        Simplify --> Verify["RunVerifyCandidate()"]
        Verify -- "needs_original_space == true" --> FullWidth["VerifyInOriginalSpace()"]
        Verify -- "needs_original_space == false" --> Mark["Mark kVerified"]
        FullWidth -- "Passed" --> Mark
        FullWidth -- "Failed" --> Reject["Mark kRejected"]
    end
```
Sources: [lib/core/VerifyCandidate.cpp:7-70]()

### Verification States
The orchestrator uses the `VerificationState` enum to manage the lifecycle of a candidate:
*   `kUnverified`: The initial state of a newly generated candidate.
*   `kVerified`: The candidate has passed either `FullWidthCheckEval` or Z3 verification.
*   `kRejected`: A counter-example was found; the candidate is discarded [lib/core/VerifyCandidate.cpp:61-67]().

Sources: [lib/core/VerifyCandidate.cpp:47-67]()

---

