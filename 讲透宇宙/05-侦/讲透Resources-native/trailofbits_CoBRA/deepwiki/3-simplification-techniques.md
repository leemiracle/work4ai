<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 3 Simplification Techniques · fetched 2026-11-16 -->

# Simplification Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/ast-processing.md](docs/methodology/ast-processing.md)
- [docs/methodology/decomposition.md](docs/methodology/decomposition.md)
- [docs/methodology/lifting.md](docs/methodology/lifting.md)
- [docs/methodology/orchestrator.md](docs/methodology/orchestrator.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



CoBRA simplifies Mixed Boolean-Arithmetic (MBA) expressions by treating deobfuscation as a state-space search problem. An input expression is transformed through a series of **State Kinds** by a worklist-based orchestrator (`Orchestrator.cpp`), which schedules 36 discrete passes across five major technique families. 

This page provides a high-level overview of CoBRA's simplification technique families. For deep technical details, implementations, and algorithmic descriptions, refer to the dedicated child pages linked throughout.

### Technique Orchestration and Code Mapping

The orchestrator manages the transition of expressions from their raw AST form into specialized intermediate representations (IRs) optimized for different mathematical properties.

| Technique Family | Entry State Kind | Primary Goal | Child Page Link |
|:---|:---|:---|:---|
| **AST Processing** | `kFoldedAst` | Structural normalization and preliminary rewrites. | See [AST Processing Passes](#3.1) |
| **Signature-Based** | `kSignatureState` | Boolean-domain analysis and Change-of-Basis reconstruction. | See [Signature-Based Techniques](#3.2) |
| **Semilinear** | `kSemilinearNormalizedIr` | Solving expressions with constant masks in bitwise ops. | See [Semilinear Techniques](#3.3) |
| **Decomposition** | `kCoreCandidate` | Extracting polynomial cores from mixed-product terms. | See [Decomposition Engine](#3.4) |
| **Lifting** | `kLiftedSkeleton` | Reducing complexity by abstracting subexpressions into variables. | See [Lifting Passes](#3.5) |

The following diagram bridges the high-level simplification states to CoBRA's core scheduling infrastructure and execution entrypoints:

**Pipeline State Machine & Execution Entrypoints**
```mermaid
graph TD
    Input["Input Expression"] --> Simplify["cobra::Simplify (Simplifier.cpp)"]
    Simplify --> Orchestrator["Orchestrator Worklist Scheduler (Orchestrator.cpp)"]
    
    Orchestrator --> kFoldedAst["kFoldedAst (AstPayload)"]
    
    kFoldedAst -->|kBuildSignatureState| kSignatureState["kSignatureState (SignatureStatePayload)"]
    kFoldedAst -->|kSemilinearNormalize| kSemilinear["kSemilinearNormalizedIr (NormalizedSemilinearPayload)"]
    kFoldedAst -->|kExtract*Core| kCore["kCoreCandidate (CoreCandidatePayload)"]
    kFoldedAst -->|kLift*| kLifted["kLiftedSkeleton (LiftedSkeletonPayload)"]
    
    kSignatureState --> kCandidate["kCandidateExpr (CandidatePayload)"]
    kSemilinear --> kCandidate
    kCore --> kRemainder["kRemainderState (RemainderStatePayload)"]
    kRemainder --> kCandidate
    kLifted --> kFoldedAst
    
    kCandidate --> Verify["Verification (FullWidthCheckEval / Z3Verifier)"]
    Verify --> Final["Simplified Expression"]
```
**Sources:** [docs/methodology/README.md:13-35](), [docs/methodology/orchestrator.md:20-35](), [tools/cobra-cli/main.cpp:103-110]()

---

### 3.1 AST Processing Passes

These passes operate on the `kFoldedAst` state (`AstPayload`). They perform structural analysis via `ClassifyAst` (`Classifier.cpp`) to determine which technique families are applicable by setting flags like `kSfHasMixedProduct` or `kSfHasBitwiseOverArith`. Key transformations include:
*   **NOT-over-Arithmetic Lowering:** Converting `~e` to `-e + (2^w - 1)` via `kLowerNotOverArith` to expose arithmetic structure.
*   **XOR Lowering:** Rewriting `x ^ y` as `x + y - 2 * (x & y)` via `kXorLowering` (`MixedProductRewriter.cpp`) to enable polynomial recovery.
*   **Operand Simplify:** Breaking down mixed products into independent sub-problems using `kOperandSimplify`.

For details, see [AST Processing Passes](#3.1).

**Sources:** [docs/methodology/ast-processing.md:1-5](), [lib/core/Classifier.cpp:27-56]()

---

### 3.2 Signature-Based Techniques

Signature techniques rely on the observation that linear MBA expressions over $n$ variables are determined by their values on the $2^n$ Boolean inputs (`kSignatureState`).
*   **Change of Basis (CoB):** Uses a butterfly transform (`CoeffInterpolator.cpp`) to recover AND-product coefficients (`kPrepareCoeffModel`).
*   **Algebraic Normal Form (ANF):** Computes a unique GF(2) polynomial representation (`AnfTransform.cpp`).
*   **Shannon Decomposition:** Splits complex Boolean functions into simpler cofactors (`BitwiseDecomposer.cpp`).

For details, see [Signature-Based Techniques](#3.2).

**Sources:** [docs/methodology/techniques.md:17-23](), [docs/methodology/techniques.md:82-88]()

---

### 3.3 Semilinear Techniques

Semilinear expressions contain constants inside bitwise operations (e.g., `(x & 0xFF) + y`), which prevents standard linear solving (`kSemilinearNormalizedIr`). This pipeline uses:
*   **Bit Partitioning:** Grouping bit positions that share the same constant mask behavior (`BitPartitioner.cpp`).
*   **Structure Recovery:** Reconstructing high-level bitwise operators (XOR, OR) from the bit-level IR (`SemilinearNormalizer.cpp`).
*   **Term Refinement:** Merging redundant atoms and reducing dead-bit masks.

For details, see [Semilinear Techniques](#3.3).

**Sources:** [docs/methodology/techniques.md:54-60](), [docs/methodology/techniques.md:120-125]()

---

### 3.4 Decomposition Engine

This family handles "Mixed Products" where bitwise subexpressions are multiplied together (`kCoreCandidate`). It uses an **Extract-Solve** architecture:
1.  **Core Extraction:** Identifies a polynomial core using AST structure, tensor-product forward differences, or template matching (`DecompositionEngine.cpp`).
2.  **Residual Solving:** Computes the remainder $R = Target - Core$ (`RemainderStatePayload`) and solves it using specialized "Ghost" solvers for Boolean-null residuals (`GhostResidualSolver.cpp`).

For details, see [Decomposition Engine](#3.4).

**Sources:** [docs/methodology/decomposition.md:1-5](), [docs/methodology/decomposition.md:18-21]()

---

### 3.5 Lifting Passes

Lifting reduces the problem dimension by replacing complex subexpressions with virtual variables (`kLiftedSkeleton`).
*   **Arithmetic Atom Lifting:** Replaces pure arithmetic subtrees under bitwise parents (`LiftingPasses.cpp`).
*   **Repeated Subexpression Lifting:** Identifies and abstracts identical subtrees to simplify the outer skeleton.
*   **Verification:** The solved skeleton is substituted back (`ResolveLiftedSubstitute` in `SignaturePasses.cpp`) and verified against the original variables at full bit-width.

For details, see [Lifting Passes](#3.5).

**Sources:** [docs/methodology/lifting.md:1-12](), [lib/core/LiftingPasses.cpp:17-45]()

---

### Technique-to-Code Mapping

The following diagram bridges natural language technique family descriptors to the specific C++ classes and source files that implement them in CoBRA's codebase.

**Code Entity Relationship Diagram**
Data structures and pass executors implementing technique families:
```mermaid
graph LR
    subgraph "AST Processing Space"
        ClassifyAst["ClassifyAst (Classifier.cpp)"]
        XorLowering["XorLowering (MixedProductRewriter.cpp)"]
    end

    subgraph "Signature Logic Space"
        CoB["CoeffInterpolator (CoeffInterpolator.cpp)"]
        ANF["AnfTransform (AnfTransform.cpp)"]
    end

    subgraph "Semilinear IR Space"
        SN["SemilinearNormalizer (SemilinearNormalizer.cpp)"]
        BP["BitPartitioner (BitPartitioner.cpp)"]
    end

    subgraph "Decomposition Space"
        DE["DecompositionEngine (DecompositionEngine.cpp)"]
        GS["GhostResidualSolver (GhostResidualSolver.cpp)"]
    end

    subgraph "Lifting Space"
        LP["LiftingPasses (LiftingPasses.cpp)"]
        RS["ResolveLiftedSubstitute (SignaturePasses.cpp)"]
    end

    kFoldedAst["StateKind::kFoldedAst"] --> ClassifyAst
    kSignatureState["StateKind::kSignatureState"] --> CoB
    kSemilinearNormalizedIr["StateKind::kSemilinearNormalizedIr"] --> SN
    kCoreCandidate["StateKind::kCoreCandidate"] --> DE
    kLiftedSkeleton["StateKind::kLiftedSkeleton"] --> LP
```
**Sources:** [docs/methodology/orchestrator.md:71-120](), [docs/methodology/techniques.md:1-150]()

---

