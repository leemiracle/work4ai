<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [include/cobra/core/DecompositionEngine.h](include/cobra/core/DecompositionEngine.h)
- [lib/core/ContinuationTypes.h](lib/core/ContinuationTypes.h)
- [lib/core/DecompositionEngine.cpp](lib/core/DecompositionEngine.cpp)
- [lib/core/Orchestrator.cpp](lib/core/Orchestrator.cpp)
- [lib/core/Orchestrator.h](lib/core/Orchestrator.h)
- [lib/core/OrchestratorPasses.h](lib/core/OrchestratorPasses.h)
- [lib/core/SignaturePasses.cpp](lib/core/SignaturePasses.cpp)
- [lib/core/SignaturePasses.h](lib/core/SignaturePasses.h)
- [test/core/test_orchestrator_telemetry.cpp](test/core/test_orchestrator_telemetry.cpp)
- [test/core/test_orchestrator_types.cpp](test/core/test_orchestrator_types.cpp)
- [test/core/test_signature_passes.cpp](test/core/test_signature_passes.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



This page provides definitions for codebase-specific terms, domain concepts, abbreviations, and technical jargon used within the CoBRA (Coefficient-Based Reconstruction of Arithmetic) project, complete with code pointers to relevant classes, types, and functions.

## Core Orchestration Concepts

### WorkItem
The fundamental unit of work processed by the orchestrator. It encapsulates a `StateData` variant payload representing the expression at a given stage, alongside execution metadata such as depth, rewrite generation, and attempted passes.
*   **Implementation:** `struct WorkItem` [lib/core/Orchestrator.h:236-258]().
*   **Key Fields:**
    *   `payload`: A `StateData` variant containing phase-specific data (e.g., `AstPayload`, `SignatureStatePayload`, `CandidatePayload`) [lib/core/Orchestrator.h:194-198]().
    *   `attempted_mask`: A `uint64_t` bitmask tracking `PassId` values already attempted on this item to prevent redundant scheduling loops [lib/core/Orchestrator.h:244]().
    *   `group_id`: Optional identifier linking the work item to a `CompetitionGroup` for parallel technique racing [lib/core/Orchestrator.h:247]().

### StateKind
A discriminant enum that classifies the structural state of a `WorkItem`. The orchestrator scheduler uses `StateKind` to route items to valid transformation passes.
*   **Definition:** `enum class StateKind` [lib/core/Orchestrator.h:28-40]().
*   **Key States:**
    *   `kFoldedAst`: Initial state for raw abstract syntax trees before classification or lowering [lib/core/Orchestrator.h:29]().
    *   `kSignatureState`: Expression represented as a Boolean signature vector and variable support context [lib/core/Orchestrator.h:30]().
    *   `kSemilinearNormalizedIr`: Expression converted into the Semilinear intermediate representation (`SemilinearIR`) [lib/core/Orchestrator.h:34]().
    *   `kCoreCandidate` / `kRemainderState`: States used by the decomposition engine to separate core terms from residuals [lib/core/Orchestrator.h:32-33]().
    *   `kLiftedSkeleton`: State where complex subtrees are replaced by virtual variables for outer solving [lib/core/Orchestrator.h:37]().
    *   `kCandidateExpr`: A fully simplified expression candidate awaiting verification [lib/core/Orchestrator.h:38]().

### StateFingerprint
A hash structure computed for a work item to enable deduplication via the `PassAttemptCache`. It combines the `StateKind`, bitwidth, provenance, and payload-specific hashes (such as expression AST hashes or signature vector lengths).
*   **Implementation:** `ComputeFingerprint` [lib/core/Orchestrator.cpp:56-141]().

### CompetitionGroup
A synchronization and racing mechanism that manages multiple alternative work item branches spawned during simplification. It collects candidate solutions submitted by competing passes and selects the one with the minimal `ExprCost`.
*   **Implementation:** `struct CompetitionGroup` [lib/core/CompetitionGroup.h:38-48]().
*   **Key Functions:** `CreateGroup`, `SubmitCandidate`, `RunResolveCompetition` [lib/core/CompetitionGroup.cpp:45-71]().

### PassDescriptor
Static metadata registry entry defining a simplification pass, including its `PassId`, consumed `StateKind`, `PassTag` category, applicability check function (`ApplicabilityFn`), and execution function (`PassFn`).
*   **Definition:** `struct PassDescriptor` [lib/core/OrchestratorPasses.h:112-119]().

Sources: [lib/core/Orchestrator.h:28-258](), [lib/core/Orchestrator.cpp:56-141](), [lib/core/CompetitionGroup.h:38-48](), [lib/core/OrchestratorPasses.h:112-119]()

---

## Domain & Mathematical Concepts

### Signature Vector (Boolean Signature)
An array of $2^n$ values (where $n$ is the number of variables) representing the evaluation result of an expression across all possible Boolean (0/1) input assignments. Used as a canonical representation for linear MBA and transform techniques.
*   **Implementation:** `SignatureSubproblemContext` [lib/core/Orchestrator.h:84-91]().

### Algebraic Normal Form (ANF)
A canonical representation of Boolean functions using exclusively XOR (`^`) and AND (`&`) operations. CoBRA leverages ANF for pattern matching, term absorption, and constant-factor cleanup.
*   **Implementation:** `AnfTransform` [lib/core/AnfTransform.cpp]().

### Ghost Basis / Ghost Residual
A set of primitive multi-variable product expressions (e.g., `(x & y) * (x ^ y)`) used to resolve residual expressions that evaluate to zero over all Boolean inputs (Boolean-null) but are non-zero across wider bitwidths (e.g., 32-bit or 64-bit modular arithmetic).
*   **Implementation:** `GhostBasis` [lib/core/GhostBasis.cpp]() and `GhostResidualSolver` [lib/core/GhostResidualSolver.cpp]().

### Semilinear MBA
A class of mixed boolean-arithmetic expressions characterized by bitwise operations applied to variables combined with constant masks (e.g., `(x & 0xFF) + (y & 0xFF00)`).
*   **Classification:** `SemanticClass::kSemilinear` [include/cobra/core/Classification.h:23]().
*   **Processing:** Handled via `SemilinearIR` and associated normalizer passes [lib/core/SemilinearIR.cpp]().

Sources: [lib/core/Orchestrator.h:84-91](), [include/cobra/core/Classification.h:23]()

---

## Data Flow & Architecture Diagrams

### Orchestration Concepts to Code Entities
This diagram maps high-level orchestrator abstractions to their concrete C++ implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simplification Request"]
        B["Worklist Queue"]
        C["Deduplication Fingerprint"]
        D["Technique Competition"]
    end

    subgraph "Code Entity Space"
        A1["Simplify()"]
        B1["class Worklist"]
        C1["struct StateFingerprint"]
        D1["struct CompetitionGroup"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 font-family:monospace
    style B1 font-family:monospace
    style C1 font-family:monospace
    style D1 font-family:monospace
```
Sources: [lib/core/Orchestrator.h:236-258](), [lib/core/Orchestrator.cpp:56-141](), [lib/core/CompetitionGroup.h:38-48]()

### Decomposition Concepts to Code Entities
This diagram associates decomposition and residual-solving phases with their execution routines.

```mermaid
graph LR
    subgraph "Decomposition Concept"
        Core["Core Extraction"]
        Residual["Remainder Solver"]
        Verification["Full-Width Check"]
    end

    subgraph "Code Entity Space"
        E1["ExtractProductCore()"]
        E2["RunResidualGhost()"]
        E3["FullWidthCheckEval()"]
    end

    Core --> E1
    Residual --> E2
    Verification --> E3

    style E1 font-family:monospace
    style E2 font-family:monospace
    style E3 font-family:monospace
```
Sources: [lib/core/DecompositionEngine.cpp:127-160](), [include/cobra/core/DecompositionEngine.h:15-27]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **MBA** | Mixed Boolean-Arithmetic | Expressions combining arithmetic (`+`, `-`, `*`) with bitwise (`&`, `\|`, `^`, `~`) operators. | [README.md:3-9]() |
| **CoB** | Change of Basis | A butterfly transform used to recover AND-product basis coefficients from a signature vector. | [lib/core/CoBExprBuilder.cpp]() |
| **ANF** | Algebraic Normal Form | XOR-sum of AND-products representation for Boolean functions. | [lib/core/AnfTransform.cpp]() |
| **IR** | Intermediate Representation | Specifically `SemilinearIR` for representing masked bitwise atoms. | [lib/core/SemilinearIR.cpp]() |
| **AST** | Abstract Syntax Tree | Hierarchical expression representation via `Expr` nodes. | [lib/core/Expr.cpp]() |

Sources: [README.md:3-9]()

---

## Pass Families

The orchestrator organizes discrete passes into functional families governed by the pass registry:

*   **AST Processing Passes**: Initial structural cleanup, lowering (`LowerNotOverArith`), and semantic classification (`ClassifyAst`) [lib/core/OrchestratorPasses.h:15-16]().
*   **Signature-Based Passes**: Operates on Boolean signature vectors via pattern matching, ANF reduction, and Change-of-Basis (`kSignatureCobCandidate`) [lib/core/OrchestratorPasses.h:42-49]().
*   **Semilinear Passes**: Normalizes, checks, rewrites, and reconstructs masked bitwise expressions (`kSemilinearNormalize`) [lib/core/OrchestratorPasses.h:19-22]().
*   **Decomposition Passes**: Extracts polynomial or product cores (`kExtractProductCore`) and solves residuals using ghost bases or templates [lib/core/OrchestratorPasses.h:24-38]().
*   **Lifting Passes**: Replaces complex subexpressions with virtual variables to reduce dimensionality (`kLiftArithmeticAtoms`) [lib/core/OrchestratorPasses.h:56-58]().

Sources: [lib/core/OrchestratorPasses.h:14-61]()