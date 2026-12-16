<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 1 CoBRA Overview · fetched 2026-11-16 -->

# CoBRA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [include/cobra/core/Simplifier.h](include/cobra/core/Simplifier.h)
- [lib/core/Simplifier.cpp](lib/core/Simplifier.cpp)
- [test/core/test_decomposition_engine.cpp](test/core/test_decomposition_engine.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [test/verify/test_qsynth_diagnostic.cpp](test/verify/test_qsynth_diagnostic.cpp)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



**Co**efficient-**B**ased **Re**construction of **A**rithmetic (CoBRA) is a high-performance Mixed Boolean-Arithmetic (MBA) expression simplifier [README.md:1-3](). It is designed to deobfuscate expressions that interleave arithmetic operators (`+`, `-`, `*`) with bitwise operators (`&`, `|`, `^`, `~`) and shifts (`<<`, `>>`), a technique frequently employed in software obfuscation to hide program logic [README.md:1-9]().

CoBRA transforms complex, opaque MBA expressions into their simplest algebraic equivalents by combining signature-based analysis, semilinear reconstruction, decomposition engines, and subexpression lifting [README.md:52-54]().

### System Capabilities

CoBRA provides a comprehensive suite of deobfuscation features:
*   **Linear MBA Simplification**: Recovers weighted sums of bitwise atoms using signature vectors and Change of Basis (CoB) transforms [README.md:94-95]().
*   **Semilinear Reconstruction**: Handles constant-masked atoms (e.g., `x & 0xFF`) through bit-partitioning and structure recovery [README.md:96-97]().
*   **Polynomial Recovery**: Detects multilinear terms and singleton powers via coefficient splitting [README.md:97-98]().
*   **Mixed Product Handling**: A dedicated decomposition engine extracts polynomial cores and solves complex residuals [README.md:98-99]().
*   **Subexpression Lifting**: Reduces problem dimensionality by replacing complex subtrees with virtual variables [README.md:99-100]().
*   **Formal Verification**: Supports both random spot-checking and Z3-based formal equivalence proofs [README.md:106-107]().

Sources: [README.md:1-9](), [README.md:52-54](), [README.md:94-107]()

### High-Level Architecture

CoBRA operates as a worklist-based orchestrator [README.md:52-54](). Input expressions are parsed into an `Expr` AST and wrapped in a `WorkItem` tagged with a `StateKind` [docs/methodology/README.md:13-16](). A scheduler selects from 36 discrete passes to transform the expression through various stages of simplification [README.md:52-54](), [docs/methodology/README.md:13-16]().

#### Simplified Flow of Information

Simplification State Machine
```mermaid
graph TD
    Input["InputString"] -->|ParseToAst| kFoldedAst["kFoldedAst"]
    subgraph Worklist ["Orchestrator Worklist"]
        kFoldedAst -->|ClassifyAst| Class["ClassificationFlags"]
        Class -->|LinearOrPolynomial| kSignatureState["kSignatureState"]
        Class -->|Semilinear| kSemilinearNormalizedIr["kSemilinearNormalizedIr"]
        Class -->|MixedOrNonPoly| kCoreCandidate["kCoreCandidate"]
        Class -->|ComplexOrNested| kLiftedSkeleton["kLiftedSkeleton"]
        kSignatureState --> kCandidateExpr["kCandidateExpr"]
        kSemilinearNormalizedIr --> kCandidateExpr
        kCoreCandidate --> kCandidateExpr
        kLiftedSkeleton --> kCandidateExpr
    end
    kCandidateExpr -->|VerifyCandidate| Success["SimplifiedExpr"]
    kCandidateExpr -->|Reject| kFoldedAst
```
Sources: [README.md:56-82](), [docs/methodology/README.md:17-35](), [include/cobra/core/SimplifyOutcome.h:35-46]()

### Key Components and Code Entities

The system is divided into a core engine and several specialized technique families. The orchestrator manages the lifecycle of a simplification attempt, while the `DecompositionEngine` and various `Pass` implementations perform the heavy lifting [README.md:52-54](), [docs/methodology/README.md:13-47]().

Core Entity Map
```mermaid
graph LR
    subgraph Execution ["Execution and State Subsystem"]
        Orch["Orchestrator.cpp"]
        Work["WorkItem"]
        State["StateKind"]
    end
    subgraph Logic ["AST and Logic Subsystem"]
        Expr["Expr.h"]
        Eval["Evaluator.h"]
        Cost["ExprCost.h"]
    end
    subgraph Engines ["Technique Engines"]
        Decomp["DecompositionEngine.cpp"]
        Semilin["SemilinearNormalizer.cpp"]
        CoB["CoeffInterpolator.cpp"]
        Lifting["LiftingPasses.cpp"]
    end
    Orch --> Work
    Work --> State
    Work --> Expr
    Decomp --> Eval
    Expr --> Cost
```
Sources: [README.md:172-185](), [docs/methodology/techniques.md:1-150](), [include/cobra/core/SimplifyOutcome.h:14-33]()

### Performance and Validation

CoBRA is validated against a massive corpus of expressions from diverse sources (SiMBA, GAMBA, OSES, QSynth, LOKI) [DATASETS.md:1-6](). It achieves high overall simplification rates across standard benchmark suites [DATASETS.md:1-111]().

| Metric | Detail |
| :--- | :--- |
| **Overall Evaluated** | 75,023 / 75,126 parsed expressions [DATASETS.md:1-5]() |
| **Simplification Rate** | 99.86% [DATASETS.md:1-5]() |

Sources: [DATASETS.md:1-111]()

### Navigating the Wiki

This documentation is structured to guide you from basic usage to deep technical internals:

*   **[Getting Started: Building and Usage](#1.1)**: Step-by-step guide to building CoBRA from source (superbuild, main project, optional LLVM/Z3), running the CLI tool, and understanding available options (`--mba`, `--bitwidth`, `--max-vars`, `--verify`, `--verbose`). Covers the CMake superbuild system and dependency management.
*   **[MBA Expression Classes and Classification](#1.2)**: Explains the four MBA semantic classes (Linear, Semilinear, Polynomial, Mixed/NonPolynomial) and structural flags (`kSfHasMixedProduct`, `kSfHasBitwiseOverArith`, etc.) that drive pass selection. Covers the `ClassifyAst` pass and `Classification`/`SemanticClass` types.
*   **[Build System, Dependencies, and CI](#1.3)**: Documents the CMake superbuild in `dependencies/` (`abseil.cmake`, `highway.cmake`, GTest), `cmake/` config templates (`CobraConfig.cmake.in`, `Tracy.cmake` profiling), the `cobra-core` library target in `lib/core/CMakeLists.txt`, and GitHub Actions CI workflows.

Sources: [README.md:110-160](), [DATASETS.md:1-20](), [docs/methodology/README.md:49-62]()

---

