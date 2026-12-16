<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 5 LLVM Pass Plugin · fetched 2026-11-16 -->

# LLVM Pass Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/llvm/CobraPass.h](include/cobra/llvm/CobraPass.h)
- [lib/llvm/CobraPass.cpp](lib/llvm/CobraPass.cpp)
- [test/llvm/test_cost_gate.ll](test/llvm/test_cost_gate.ll)
- [test/llvm/test_var_elim.ll](test/llvm/test_var_elim.ll)

</details>



The CoBRA LLVM Pass Plugin provides an optional integration layer that allows CoBRA's simplification engine to operate directly on LLVM IR. It identifies Mixed Boolean-Arithmetic (MBA) subtrees within LLVM functions, converts them into CoBRA's internal `Expr` AST, simplifies them using the core orchestrator, and reconstructs the optimized IR.

The plugin is built as a loadable `MODULE` named `CobraPass` [lib/llvm/CMakeLists.txt:5-9](). It targets the modern LLVM New Pass Manager and can be used with `opt` or `clang` via the `-cobra-simplify` pass name [lib/llvm/CobraPass.cpp:151-167]().

### System Architecture Overview

The following diagram illustrates how the LLVM-specific components bridge the gap between LLVM IR and the CoBRA core simplification logic.

**LLVM Integration Data Flow**
```mermaid
graph TD
    subgraph "LLVM Space"
        F["llvm::Function"] --> Det["MBADetector::DetectMbaCandidates"]
        Det --> Cand["MBACandidate"]
        Recon["IRReconstructor::ReconstructIr"] --> F
    end

    subgraph "CoBRA Core Space"
        Cand -- "Expr AST + Evaluator" --> Simp["Simplifier::Simplify()"]
        Simp -- "Simplified Expr" --> Recon
    end

    subgraph "Logic Mapping"
        Cand_Logic["MBACandidate"] --- MBAC["MBACandidate (lib/llvm/MBADetector.h)"]
        Recon_Logic["ReconstructIr"] --- RIR["ReconstructIr (lib/llvm/IRReconstructor.h)"]
        Det_Logic["DetectMbaCandidates"] --- DMC["DetectMbaCandidates (lib/llvm/MBADetector.h)"]
    end
```
Sources: [lib/llvm/MBADetector.h:16-34](), [lib/llvm/CobraPass.cpp:38-55]()

### Core Components

The integration is divided into three primary functional areas:

#### 1. CobraPass: LLVM Function Pass
The `CobraPass` class implements the `run` method required by `llvm::PassInfoMixin` [include/cobra/llvm/CobraPass.h:7-14](). It manages the high-level workflow, cost gating via `IsBetter`, variable remapping, and iterative Dead Code Elimination (DCE) [lib/llvm/CobraPass.cpp:38-146]().

For details, see [CobraPass: LLVM Function Pass](#5.1).

#### 2. MBADetector
The `MBADetector` performs a post-order scan of function blocks to identify MBA expressions [lib/llvm/MBADetector.h:27-29](). It handles complex IR patterns including PHI transparency, cross-block trees, and candidate extraction into an `MBACandidate` struct [lib/llvm/MBADetector.h:16-25]().

#### 3. IRReconstructor
The `IRReconstructor` takes the simplified `Expr` tree produced by CoBRA and generates equivalent LLVM IR using `llvm::IRBuilder` [lib/llvm/CobraPass.cpp:107-108](). It maps internal variables back to original values and handles modular arithmetic semantics [lib/llvm/CobraPass.cpp:93-105]().

For details on detection and reconstruction, see [MBADetector and IRReconstructor](#5.2).

### Component Interaction

The following diagram maps the LLVM-specific classes to their roles in the transformation pipeline.

**LLVM Pass Entity Map**
```mermaid
graph LR
    subgraph "Input Analysis"
        D["DetectMbaCandidates"] -- "extracts" --> C["MBACandidate"]
    end

    subgraph "Transformation"
        P["CobraPass::run"] -- "manages" --> D
        P -- "validates" --> CG["Cost Gate (IsBetter)"]
        P -- "executes" --> S["Simplify (Core)"]
    end

    subgraph "Output Generation"
        R["ReconstructIr"] -- "emits" --> IR["LLVM IR Instructions"]
        P -- "cleans" --> DCE["Iterative DCE Loop"]
    end

    C -- "input to" --> S
    S -- "output to" --> CG
    CG -- "if better" --> R
```
Sources: [lib/llvm/CobraPass.cpp:38-146](), [lib/llvm/MBADetector.h:16-34]()

### Statistics and Monitoring
The plugin tracks its effectiveness via LLVM Statistics (`-stats`):
* `NumCandidates`: Total MBA subtrees identified [lib/llvm/CobraPass.cpp:30]().
* `NumSimplified`: Number of expressions successfully reduced and replaced [lib/llvm/CobraPass.cpp:31]().
* `NumSkippedCost`: Candidates where simplification was possible, but the result was not "better" than the original [lib/llvm/CobraPass.cpp:32]().
* `NumSkippedUnsupported`: Candidates that the core engine could not simplify [lib/llvm/CobraPass.cpp:33]().

Sources:
- [lib/llvm/CobraPass.cpp:30-33]()
- [lib/llvm/CobraPass.cpp:37-146]()
- [include/cobra/llvm/CobraPass.h:7-23]()
- [lib/llvm/MBADetector.h:16-34]()

---

