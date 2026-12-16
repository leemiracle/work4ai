<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/Orchestrator.cpp](lib/core/Orchestrator.cpp)
- [lib/core/Orchestrator.h](lib/core/Orchestrator.h)
- [lib/core/OrchestratorPasses.cpp](lib/core/OrchestratorPasses.cpp)
- [lib/core/VerifyCandidate.cpp](lib/core/VerifyCandidate.cpp)
- [test/core/test_orchestrator_telemetry.cpp](test/core/test_orchestrator_telemetry.cpp)
- [test/core/test_orchestrator_types.cpp](test/core/test_orchestrator_types.cpp)
- [test/core/test_residual_solver_passes.cpp](test/core/test_residual_solver_passes.cpp)

</details>



The CoBRA architecture is built around a non-linear, worklist-based orchestration system that treats Mixed Boolean-Arithmetic (MBA) simplification as a state-space search problem. Unlike traditional compilers that use fixed pass pipelines, CoBRA dynamically schedules passes based on the evolving state of an expression, allowing for multi-technique racing and complex recursive decompositions.

### System Overview

The system consists of four major components:
1. **The Orchestrator**: Manages the `Worklist` and coordinates the execution of passes (`cobra::Orchestrator`) [lib/core/Orchestrator.cpp]().
2. **The Pass Registry**: A collection of specialized transformation and analysis passes retrieved via `cobra::GetPassRegistry()` [lib/core/OrchestratorPasses.h]().
3. **WorkItem State Machine**: Represents the current stage of a subproblem via `cobra::StateKind` and `cobra::StateData` (`AstPayload`, `SignatureStatePayload`, `RemainderStatePayload`, etc.) [lib/core/Orchestrator.h]().
4. **Competition Groups**: A mechanism for managing parallel simplification attempts (`cobra::CompetitionGroup`) where the first successful result wins.

### High-Level Component Interaction

The following diagram illustrates how an input expression moves through the core system entities, mapping natural language concepts to code symbols.

**System Entity Flow**
```mermaid
graph TD
    Input["Input Expr"] --> Simplify["cobra::Simplify() [cobra/core/Simplifier.h]"]
    Simplify --> Orch["cobra::Orchestrator [lib/core/Orchestrator.cpp]"]
    
    subgraph "Execution Loop"
        Orch --> WL["cobra::Worklist [lib/core/Orchestrator.h]"]
        WL -- "Pop()" --> Item["cobra::WorkItem [lib/core/Orchestrator.h]"]
        Item --> Scheduler["cobra::SelectNextPass() [lib/core/Orchestrator.cpp]"]
        Scheduler -- "PassId" --> Registry["cobra::GetPassRegistry() [lib/core/OrchestratorPasses.h]"]
        Registry -- "Execute" --> PassFn["cobra::PassFn [lib/core/OrchestratorPasses.h]"]
        PassFn -- "PassResult" --> Dispatcher["cobra::HandlePassResult() [lib/core/Orchestrator.cpp]"]
        Dispatcher -- "Push New Items" --> WL
    end

    Dispatcher -- "Success" --> Best["cobra::CandidatePayload"]
    Best --> Output["Simplified Expr"]
```
Sources: [lib/core/Orchestrator.cpp:20-49](), [lib/core/Orchestrator.h:28-40](), [lib/core/OrchestratorPasses.h:14-61]()

---

### WorkItem State Machine

The `cobra::WorkItem` is the primary unit of work. It carries a `payload` (`cobra::StateData`, a `std::variant` of state types) and metadata that tracks history and depth [lib/core/Orchestrator.h:194-198](). The `cobra::StateKind` of the payload determines which passes are applicable [lib/core/Orchestrator.h:28-40]().

| StateKind | Payload Type | Description |
| :--- | :--- | :--- |
| `kFoldedAst` | `cobra::AstPayload` | The standard AST representation, often after initial simplification. |
| `kSignatureState` | `cobra::SignatureStatePayload` | A subproblem defined by its boolean signature vector. |
| `kRemainderState` | `cobra::RemainderStatePayload` | The leftover part of an expression after a core has been extracted. |
| `kSemilinearNormalizedIr` | `cobra::NormalizedSemilinearPayload` | A specialized IR for expressions composed of weighted bitwise atoms. |
| `kCandidateExpr` | `cobra::CandidatePayload` | A potential final solution awaiting cost comparison and verification. |

For details on state transitions and scheduling logic, see **[Orchestrator and Worklist Scheduler](#2.1)**.

Sources: [lib/core/Orchestrator.h:28-40](), [lib/core/Orchestrator.h:76-192](), [lib/core/Orchestrator.cpp:25-54]()

---

### Pass Registry and Dispatch

All simplification logic is encapsulated in passes identified by `cobra::PassId` [lib/core/OrchestratorPasses.h](). Each pass is described by a `cobra::PassDescriptor` which includes an `ApplicabilityFn` (to check if the pass should run on a `WorkItem`) and a `PassFn` (the execution logic) [lib/core/OrchestratorPasses.h]().

**Pass Family Architecture**
```mermaid
graph LR
    subgraph "Pass Registry [cobra::GetPassRegistry]"
        P1["AST Family (cobra::PassId::kClassifyAst)"]
        P2["Signature Family (cobra::PassId::kSignatureAnf)"]
        P3["Decomposition Family (cobra::PassId::kExtractPolyCore)"]
        P4["Semilinear Family (cobra::PassId::kSemilinearRewrite)"]
        P5["Lifting Family (cobra::PassId::kLiftArithmeticAtoms)"]
    end

    WorkItem -- "cobra::StateKind" --> ApplicabilityCheck["ApplicabilityFn"]
    ApplicabilityCheck -- "True" --> Run["PassFn"]
    Run -- "Returns" --> PassResult["cobra::PassResult [lib/core/Orchestrator.h]"]
```
For a complete list of passes and their dependencies, see **[Pass Registry and Pass Descriptors](#2.2)**.

Sources: [lib/core/OrchestratorPasses.h:14-61](), [lib/core/OrchestratorPasses.cpp:125-150]()

---

### Competition and Continuations

CoBRA launches multiple competing strategies for the same subproblem (e.g., trying both `cobra::PassId::kSignatureAnf` and `cobra::PassId::kSignatureCobCandidate`) using `cobra::CompetitionGroup` [lib/core/CompetitionGroup.h](). 

When a subproblem is solved, the system uses `cobra::ContinuationData` variants to recombine the result into the parent expression [lib/core/ContinuationTypes.h]().

*   **`cobra::CompetitionGroup`**: Tracks handles to pending work; resolves when a candidate is submitted or all paths fail.
*   **Continuations**: Objects like `cobra::BitwiseComposeCont` or `cobra::LiftedSubstituteCont` that act as callbacks for the orchestrator to rebuild expressions across worklist boundaries [lib/core/ContinuationTypes.h]().

For details on racing and joins, see **[Competition Groups and Continuations](#2.3)**.

Sources: [lib/core/CompetitionGroup.h](), [lib/core/ContinuationTypes.h:27-109](), [lib/core/Orchestrator.h:189-192]()

---

### Expression Representation and Cost

The fundamental data structure is the `cobra::Expr` AST [cobra/core/Expr.h](). Simplification is driven by the `cobra::ExprCost` metric, which prioritizes expressions with smaller sizes and fewer non-linear multiplications.

*   **`cobra::Expr`**: A recursive AST node structure with kinds like `kAdd`, `kMul`, `kAnd`, etc. [cobra/core/Expr.h]()
*   **`cobra::ExprCost`**: A weighted metric vector used by `cobra::IsBetter` to decide if a new candidate is an improvement [lib/core/Orchestrator.h:108]().
*   **`cobra::Evaluator`**: A component used to compute signatures and verify results by executing the AST against input vectors [cobra/core/SignatureEval.h]().

For details on AST nodes and the cost model, see **[Expression Representation (Expr, ExprCost, Evaluator)](#2.4)**.

Sources: [cobra/core/Expr.h](), [lib/core/Orchestrator.h:104-111](), [cobra/core/SignatureEval.h]()

---

### Diagnostics and Contracts

Every pass execution returns a `cobra::Result<cobra::PassResult>`. If a pass fails or is blocked, it provides a `cobra::PassOutcome` containing a diagnostic `cause_chain` (`cobra::ReasonFrame`) [lib/core/Orchestrator.h:217-230](). This diagnostic information is crucial for the orchestrator to decide whether to backtrack or try a different priority band in the worklist.

For details on failure propagation and diagnostics, see **[Pass Contracts and Diagnostic Framework](#2.5)**.

Sources: [lib/core/Orchestrator.h:217-230](), [lib/core/OrchestratorPasses.h]()

---

