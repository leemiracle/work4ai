<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 13 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/commons/expressionpropagationcommons.py](decompiler/pipeline/commons/expressionpropagationcommons.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/structures/ast/ast_nodes.py](decompiler/structures/ast/ast_nodes.py)
- [decompiler/structures/ast/condition_symbol.py](decompiler/structures/ast/condition_symbol.py)
- [decompiler/structures/ast/syntaxforest.py](decompiler/structures/ast/syntaxforest.py)
- [decompiler/structures/logic/custom_logic.py](decompiler/structures/logic/custom_logic.py)
- [decompiler/structures/logic/interface_decorators.py](decompiler/structures/logic/interface_decorators.py)
- [decompiler/structures/logic/logic_condition.py](decompiler/structures/logic/logic_condition.py)
- [decompiler/structures/logic/logic_interface.py](decompiler/structures/logic/logic_interface.py)
- [decompiler/structures/pseudo/expressions.py](decompiler/structures/pseudo/expressions.py)
- [decompiler/structures/pseudo/operations.py](decompiler/structures/pseudo/operations.py)
- [decompiler/structures/pseudo/typing.py](decompiler/structures/pseudo/typing.py)
- [decompiler/task.py](decompiler/task.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [decompiler/util/iteration_util.py](decompiler/util/iteration_util.py)
- [tests/pipeline/controlflowanalysis/restructuring_commons/test_condition_aware_refinement.py](tests/pipeline/controlflowanalysis/restructuring_commons/test_condition_aware_refinement.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation.py](tests/pipeline/dataflowanalysis/test_expression_propagation.py)
- [tests/structures/logic/test_custom_logic.py](tests/structures/logic/test_custom_logic.py)
- [tests/structures/logic/test_logic_condition.py](tests/structures/logic/test_logic_condition.py)
- [tests/structures/logic/test_z3_logic.py](tests/structures/logic/test_z3_logic.py)
- [tests/structures/pseudo/test_typing.py](tests/structures/pseudo/test_typing.py)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used throughout the **dewolf** decompiler. It serves as a reference for onboarding engineers to understand the internal vocabulary and the associated code entities.

## Core Decompiler Pipeline Concepts

### DecompilerTask
The primary container for a single function's decompilation lifecycle. It holds the input (Binary Ninja function), the intermediate states (CFG, AST), and the final output (C code). If an error occurs, the task is marked as failed via `fail()`.
*   **Implementation:** `DecompilerTask` in [decompiler/task.py:20-110]()
*   **Key Attributes:** `cfg`, `ast`, `complex_types`, `options`.

### Pipeline (DecompilerPipeline)
 The engine that orchestrates the transformation of a `DecompilerTask` through successive stages. It categorizes stages into `PREPROCESSING_STAGES`, `CFG_STAGES`, `POSTPROCESSING_STAGES`, and `AST_STAGES`.
*   **Implementation:** `DecompilerPipeline` in [decompiler/pipeline/pipeline.py:15-100]()
*   **Execution Flow:** `Pipeline.run()` iterates through stages, passing the `DecompilerTask` to each.

### PipelineStage
An abstract interface representing a single transformation or analysis pass in the pipeline.
*   **Implementation:** `PipelineStage` in [decompiler/pipeline/stage.py:1-20]()

---

## Intermediate Representation (IR) Concepts

### DataflowObject
The base class for all objects participating in the IR, including expressions and instructions.
*   **Implementation:** `DataflowObject` in [decompiler/structures/pseudo/expressions.py:56-109]()
*   **Method:** `accept(visitor)` implements the visitor pattern for IR traversal.

### Expression
A `DataflowObject` that represents a value (e.g., Variable, Constant, Operation). Every expression must have a `Type`.
*   **Implementation:** `Expression` in [decompiler/structures/pseudo/expressions.py:111-131]()

### Variable
Represents a storage location, often derived from SSA (Static Single Assignment) form. It includes metadata like `ssa_name` and whether it is `is_aliased`.
*   **Implementation:** `Variable` in [decompiler/structures/pseudo/expressions.py:270-350]()

### Operation
An expression representing a transformation on one or more operands (e.g., `plus`, `minus`, `dereference`).
*   **Implementation:** `Operation` in [decompiler/structures/pseudo/operations.py:180-230]()
*   **Enum:** `OperationType` defines all valid opcodes [decompiler/structures/pseudo/operations.py:24-78]().

### Complexity
A heuristic score assigned to `DataflowObjects` to guide readability optimizations (e.g., loop recovery).
*   **Calculation:** `Operation.complexity` is the sum of its operands' complexities [decompiler/structures/pseudo/operations.py:231-234]().

**IR Hierarchy Diagram:**

```mermaid
graph TD
    subgraph "Code Entity Space"
        DFO["DataflowObject (expressions.py)"]
        EXPR["Expression (expressions.py)"]
        INSTR["Instruction (instructions.py)"]
        OP["Operation (operations.py)"]
        VAR["Variable (expressions.py)"]
        CONST["Constant (expressions.py)"]
        ASSIGN["Assignment (instructions.py)"]
    end

    DFO --> EXPR
    DFO --> INSTR
    EXPR --> OP
    EXPR --> VAR
    EXPR --> CONST
    INSTR --> ASSIGN
```
Sources: [decompiler/structures/pseudo/expressions.py:56-131](), [decompiler/structures/pseudo/operations.py:180-195]()

---

## Control Flow & Restructuring Concepts

### ControlFlowGraph (CFG)
A directed graph where nodes are `BasicBlocks` and edges represent control flow transitions.
*   **Implementation:** `ControlFlowGraph` in [decompiler/structures/graphs/cfg.py:10-150]()

### Reaching Condition (LogicCondition)
A boolean formula representing the logical requirements to reach a specific point in the code. dewolf uses logic engines (Z3 or a custom engine) to simplify these conditions.
*   **Implementation:** `LogicCondition` in [decompiler/structures/logic/logic_condition.py:10-200]()
*   **Context:** Managed by `ConditionHandler` [decompiler/structures/ast/condition_symbol.py:8-50]().

### Abstract Syntax Tree (AST)
The tree representation of the program structure (loops, conditionals, sequences) generated after restructuring the CFG.
*   **Implementation:** `AbstractSyntaxTree` in [decompiler/structures/ast/syntaxtree.py:10-100]()
*   **Nodes:** `SeqNode`, `CodeNode`, `ConditionNode`, `LoopNode`, `SwitchNode` defined in [decompiler/structures/ast/ast_nodes.py:38-180]().

### Abstract Syntax Forest
A collection of disjoint ASTs used during the restructuring process before they are merged into a single root.
*   **Implementation:** `AbstractSyntaxForest` in [decompiler/structures/ast/syntaxforest.py:25-150]()

**Restructuring Flow Diagram:**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        CFG_L["Control Flow Graph"]
        STRUCT["Restructuring"]
        AST_L["Syntax Tree"]
    end

    subgraph "Code Entity Space"
        CFG_C["ControlFlowGraph (cfg.py)"]
        PIR["PatternIndependentRestructuring (restructuring.py)"]
        ASF["AbstractSyntaxForest (syntaxforest.py)"]
        AST_C["AbstractSyntaxTree (syntaxtree.py)"]
    end

    CFG_L -- implements --> CFG_C
    STRUCT -- implements --> PIR
    AST_L -- implements --> AST_C

    CFG_C --> PIR
    PIR --> ASF
    ASF --> AST_C
```
Sources: [decompiler/structures/graphs/cfg.py:10-20](), [decompiler/structures/ast/syntaxforest.py:25-50](), [decompiler/structures/ast/syntaxtree.py:10-20]()

---

## Analysis & Optimization Terms

### Expression Propagation (EP)
The process of substituting variable uses with their definitions to simplify code and recover complex expressions.
*   **Implementation:** `ExpressionPropagation` in [decompiler/pipeline/controlflowanalysis/expressionpropagation.py:10-100]()
*   **Base Class:** `ExpressionPropagationBase` [decompiler/pipeline/commons/expressionpropagationcommons.py:30-80]().

### Condition-Aware Refinement (CAR)
A framework for refining the AST structure by using logic engines to prove implications between reaching conditions, primarily used for `SwitchNode` recovery.
*   **Implementation:** `ConditionBasedRefinement` in [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:1-50]()
*   **Utility:** `MissingCaseFinderCondition` [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py:22-44]().

### Readability-Based Refinement
Post-restructuring stages that transform low-level constructs (like `while(true) { if(c) break; ... }`) into high-level C constructs (like `for` loops).
*   **Implementation:** `ReadabilityBasedRefinement` in [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:1-30]()
*   **Logic:** `WhileLoopReplacer` [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-112]().

---

## Type System Terms

### Integer / Float / Pointer / ArrayType
Concrete implementations of the `Type` interface representing standard C-style types.
*   **Implementation:** `Integer`, `Float`, `Pointer`, `ArrayType` in [decompiler/structures/pseudo/typing.py:46-190]()

### CustomType
A type defined by a string name, used for `void`, `bool`, or user-defined structs.
*   **Implementation:** `CustomType` in [decompiler/structures/pseudo/typing.py:191-220]()

### ComplexType
Represents high-level data structures like `Struct`, `Union`, or `Enum`.
*   **Implementation:** `ComplexType` in [decompiler/structures/pseudo/complextypes.py:1-100]()

---

## Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **BN** | Binary Ninja | `decompiler/frontend/binaryninja/` |
| **MLIL** | Medium Level Intermediate Language (Binary Ninja IR) | `decompiler/frontend/binaryninja/parser.py` |
| **SSA** | Static Single Assignment | `decompiler/pipeline/ssa/` |
| **RC** | Reaching Condition | `AbstractSyntaxTreeNode.reaching_condition` |
| **CSE** | Common Subexpression Elimination | `CommonSubexpressionElimination` |
| **EPM** | Expression Propagation Memory | `ExpressionPropagationMemory` |
| **CAR** | Condition-Aware Refinement | `ConditionBasedRefinement` |

Sources: [decompiler/util/default.json:27-31](), [decompiler/structures/ast/ast_nodes.py:53-54](), [decompiler/pipeline/commons/expressionpropagationcommons.py:30-50]()