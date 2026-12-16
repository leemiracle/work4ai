<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 6 CFG Analysis and Optimization Stages · fetched 2026-11-16 -->

# CFG Analysis and Optimization Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/commons/expressionpropagationcommons.py](decompiler/pipeline/commons/expressionpropagationcommons.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [decompiler/util/iteration_util.py](decompiler/util/iteration_util.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation.py](tests/pipeline/dataflowanalysis/test_expression_propagation.py)

</details>



After the initial lifting and preprocessing, the decompiler enters the `CFG_STAGES` phase. These stages perform dataflow analysis and graph transformations on the internal IR to simplify expressions, resolve types, and eliminate redundant control flow before the graph is restructured into an Abstract Syntax Tree (AST).

The `DecompilerPipeline` executes these stages in a specific sequence to ensure that optimizations like Expression Propagation can feed into Dead Code Elimination, and Type Propagation can inform later simplification rules [decompiler/pipeline/pipeline.py:15-40]().

## High-Level Workflow

The CFG optimization process is generally iterative. Some stages, like `ExpressionPropagationBase`, utilize a fixed-point iteration approach where the stage repeats until no further changes are detected in the graph [decompiler/pipeline/commons/expressionpropagationcommons.py:43-49]().

### Code Entity Relationship
The following diagram illustrates how the core CFG optimization classes interact with the `DecompilerTask` and the `ControlFlowGraph`.

**CFG Optimization Architecture**
```mermaid
graph TD
    subgraph "Pipeline Execution"
        Task["DecompilerTask"]
        CFG["ControlFlowGraph"]
        Task --> CFG
    end

    subgraph "CFG_STAGES (Examples)"
        EP["ExpressionPropagation"]
        DCE["DeadCodeElimination"]
        TP["TypePropagation"]
        CSE["CommonSubexpressionElimination"]
    end

    CFG --> EP
    EP --> DCE
    DCE --> TP
    TP --> CSE
    CSE --> CFG

    EP -.->|"substitute()"| Instr["Instruction"]
    DCE -.->|"remove_node() / remove_instruction()"| CFG
    TP -.->|"set_type()"| Var["Variable"]
```
Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:30-49](), [decompiler/task.py:10-30](), [decompiler/pipeline/pipeline.py:15-40]().

---

## 6.1 Expression Propagation
Expression Propagation (EP) is a fundamental optimization that replaces variable usages with their assigned definitions. This reduces the number of intermediate variables and collapses complex calculations into single instructions.

*   **Fixed-Point Iteration:** The `ExpressionPropagationBase` class manages a `DefMap` and `UseMap` to track where variables are defined and used [decompiler/pipeline/commons/expressionpropagationcommons.py:9-15]().
*   **Safety Constraints:** Propagation is restricted for aliased variables or "dangerous" memory operations to prevent incorrect reordering of side effects [decompiler/pipeline/commons/expressionpropagationcommons.py:144-165]().
*   **Specializations:** Includes `ExpressionPropagationMemory` (EPM) for memory-specific logic and `ExpressionPropagationFunctionCall` for handling return values.

For details, see [Expression Propagation](#6.1).

## 6.2 Dead Code, Dead Loop, and Dead Path Elimination
These stages remove unreachable or non-functional parts of the code to produce a cleaner output.

*   **Dead Code Elimination (DCE):** Performs a backward pass from "sinks" (like `Return` or `Call`) to identify variables that are defined but never used [decompiler/pipeline/dataflowanalysis/dead_code_elimination.py:10-40]().
*   **Dead Path Elimination:** Uses logic engines (Z3 or Delogic) to determine if certain branch conditions are mathematically impossible, allowing the removal of "dead" edges [decompiler/util/default.json:7-15]().
*   **Identity Elimination:** Removes trivial assignments like `x = x` that may result from earlier propagation rounds.

For details, see [Dead Code, Dead Loop, and Dead Path Elimination](#6.2).

## 6.3 Type Propagation, CSE, and Other Optimizations
This category covers specialized refinements that improve the quality of the IR and the accuracy of the final C representation.

*   **Type Propagation:** Constructs a `TypeGraph` to resolve types for SSA variables by propagating constraints from function signatures, global variables, and operator requirements.
*   **Common Subexpression Elimination (CSE):** Identifies identical sub-calculations and replaces them with a single temporary variable to improve readability [decompiler/util/default.json:27-35]().
*   **Array Access Detection:** Analyzes pointer arithmetic to recover high-level array indexing (`ptr[i]`) from low-level address offsets [decompiler/structures/pseudo/operations.py:10-25]().
*   **Graph Expression Folding:** Simplifies the graph structure by merging blocks or folding simple expressions across basic block boundaries.

For details, see [Type Propagation, CSE, and Other CFG Optimizations](#6.3).

---

### System Integration Map
This diagram maps the configuration settings found in `default.json` to the specific logic components they control within the CFG stages.

**Configuration to Logic Mapping**
```mermaid
graph LR
    subgraph "default.json (Options)"
        DPE_TO["dead-path-elimination.timeout_satisfiable"]
        CSE_TH["common-subexpression-elimination.threshold"]
        CANARY["remove-stack-canary.remove_canary"]
    end

    subgraph "Code Logic"
        DPE["DeadPathElimination Stage"]
        CSE_Logic["CommonSubexpressionElimination"]
        RSC["RemoveStackCanary Stage"]
    end

    DPE_TO --> DPE
    CSE_TH --> CSE_Logic
    CANARY --> RSC
```
Sources: [decompiler/util/default.json:7-35](), [decompiler/util/default.json:103-111]().

**Sources:**
* [decompiler/pipeline/commons/expressionpropagationcommons.py:1-125]()
* [decompiler/util/default.json:1-130]()
* [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-74]()
* [decompiler/pipeline/pipeline.py:15-40]()

---

