<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 5 Control Flow Graph (CFG) Structures · fetched 2026-11-16 -->

# Control Flow Graph (CFG) Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py)
- [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py](decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py)
- [decompiler/structures/graphs/basicblock.py](decompiler/structures/graphs/basicblock.py)
- [decompiler/structures/graphs/cfg.py](decompiler/structures/graphs/cfg.py)
- [decompiler/structures/graphs/restructuring_graph/transition_cfg.py](decompiler/structures/graphs/restructuring_graph/transition_cfg.py)
- [tests/structures/graphs/test_basicblock.py](tests/structures/graphs/test_basicblock.py)
- [tests/structures/graphs/test_transition_cfg.py](tests/structures/graphs/test_transition_cfg.py)

</details>



The Control Flow Graph (CFG) layer is the primary structural representation used during the middle and late stages of the dewolf decompilation pipeline. It bridges the gap between the initial IR lifting and the final high-level Abstract Syntax Tree (AST). This layer manages the relationships between code blocks, tracks dataflow dependencies, and provides the infrastructure for both optimization and structural restructuring.

## Core Graph Hierarchy

The CFG system is built upon a layered inheritance model designed to provide both generic graph algorithms (via NetworkX) and domain-specific semantics for decompilation.

*   **`NxGraph`**: The base wrapper for a NetworkX `DiGraph`, providing basic node and edge management [decompiler/structures/graphs/classifiedgraph.py:20-22]().
*   **`ClassifiedGraph`**: Extends the base graph to support edge classification (e.g., back-edges, tree-edges) and dominator analysis, which are essential for loop detection and restructuring [decompiler/structures/graphs/classifiedgraph.py:22-24]().
*   **`ControlFlowGraph`**: The standard CFG used during the optimization phase. It contains `BasicBlock` nodes and `BasicBlockEdge` connections [decompiler/structures/graphs/cfg.py:25-35]().
*   **`TransitionCFG`**: A specialized graph used during the restructuring process. It wraps AST nodes within `TransitionBlock` objects to facilitate the transformation from a graph of instructions to a tree of control structures [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:131-146]().

### Graph Entity Mapping

The following diagram associates the conceptual graph components with their specific implementation classes in the codebase.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CFG["ControlFlowGraph (cfg.py)"]
        BB["BasicBlock (basicblock.py)"]
        BBE["BasicBlockEdge (branches.py)"]
        TCFG["TransitionCFG (transition_cfg.py)"]
        TB["TransitionBlock (transition_cfg.py)"]
    end

    subgraph "Natural Language Concepts"
        Function["Function Flow"]
        Block["Code Block"]
        Jump["Control Transfer"]
        Region["Structural Region"]
    end

    Function -.-> CFG
    Block -.-> BB
    Jump -.-> BBE
    Region -.-> TCFG
    TB -.-> Block
```
Sources: [decompiler/structures/graphs/cfg.py:25-35](), [decompiler/structures/graphs/basicblock.py:16-23](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:131-146]().

## BasicBlock and Edges

A `BasicBlock` is a sequence of pseudo-IR instructions that execute atomically (no jumps into or out of the middle) [decompiler/structures/graphs/basicblock.py:16-30](). It maintains internal maps for variable definitions and usages to support fast dataflow queries [decompiler/structures/graphs/basicblock.py:33-37]().

Edges in the CFG are "rich" objects that carry semantic meaning about the branch type:
*   **`UnconditionalEdge`**: A simple fall-through or direct jump.
*   **`TrueCase` / `FalseCase`**: The two outcomes of a conditional `Branch` instruction.
*   **`SwitchCase`**: Represents one or more constant values targeting a specific block in a switch statement [decompiler/structures/graphs/branches.py:12-21]().
*   **`IndirectEdge`**: Used for computed jumps where the target is not a single static address.

For a deep dive into block internals and edge semantics, see **[BasicBlock, Edges, and Graph Interfaces](#5.1)**.

## Preprocessing and Optimization

Before the CFG can be restructured into C code, it undergoes a series of transformations. These are divided into two primary categories:

1.  **Preprocessing Stages**: These stages clean up compiler-specific idioms and prepare the IR for analysis. Examples include `RemoveStackCanary`, `RemoveGoPrologue`, and `MemPhiConversion` [decompiler/pipeline/pipeline.py:PREPROCESSING_STAGES]().
2.  **CFG Optimization Stages**: These stages perform standard compiler optimizations like `DeadCodeElimination`, `ExpressionPropagation`, and `TypePropagation` to improve the readability of the recovered logic [decompiler/pipeline/pipeline.py:CFG_STAGES]().

For details on the initial cleanup passes, see **[Preprocessing Pipeline Stages](#5.2)**.

## Transition to AST

The `TransitionCFG` serves as the bridge between the graph-based IR and the tree-based AST. It allows the decompiler to "collapse" regions of the graph into single nodes containing partial AST structures (like loops or if-statements) [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:175-180]().

### Restructuring Flow

```mermaid
graph LR
    subgraph "Optimization Phase"
        CFG["ControlFlowGraph"]
        BB["BasicBlock"]
    end

    subgraph "Restructuring Phase"
        TCFG["TransitionCFG"]
        TB["TransitionBlock"]
        AST["AbstractSyntaxTree"]
    end

    CFG -- "generate()" --> TCFG
    BB -- "Lifts to" --> TB
    TCFG -- "collapse_region()" --> AST
```
Sources: [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:149-162](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:175-180]().

The restructuring process often involves handling "abnormal" control flow, such as loops with multiple entries or exits. The `AbnormalLoopRestructurer` manages these by introducing synthetic state variables and dispatcher blocks to normalize the graph into a structure that can be expressed in standard C [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py:13-16]().

---

### Related Pages
*   **[BasicBlock, Edges, and Graph Interfaces](#5.1)**: Detailed API reference for graph components.
*   **[Preprocessing Pipeline Stages](#5.2)**: Explanation of the initial IR cleanup passes.
*   **[CFG Analysis and Optimization Stages](#6)**: How the graph is optimized for readability.
*   **[Control Flow Restructuring (CFG → AST)](#8)**: The logic behind converting graphs into structured code.

---

