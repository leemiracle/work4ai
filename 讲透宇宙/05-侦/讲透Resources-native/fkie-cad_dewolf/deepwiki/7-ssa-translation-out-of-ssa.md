<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 7 SSA Translation (Out-of-SSA) · fetched 2026-11-16 -->

# SSA Translation (Out-of-SSA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/ssa/dependency_graph.py](decompiler/pipeline/ssa/dependency_graph.py)
- [decompiler/pipeline/ssa/outofssatranslation.py](decompiler/pipeline/ssa/outofssatranslation.py)
- [decompiler/pipeline/ssa/phi_lifting.py](decompiler/pipeline/ssa/phi_lifting.py)
- [decompiler/pipeline/ssa/variable_renaming.py](decompiler/pipeline/ssa/variable_renaming.py)
- [decompiler/util/closeable_named_temporary_file.py](decompiler/util/closeable_named_temporary_file.py)
- [decompiler/util/to_dot_converter.py](decompiler/util/to_dot_converter.py)
- [tests/pipeline/SSA/test_out_of_ssa_phi_lifting.py](tests/pipeline/SSA/test_out_of_ssa_phi_lifting.py)
- [tests/pipeline/SSA/test_out_of_ssa_renaming.py](tests/pipeline/SSA/test_out_of_ssa_renaming.py)
- [tests/pipeline/SSA/test_phi_dependency_graph.py](tests/pipeline/SSA/test_phi_dependency_graph.py)
- [tests/util/test_decoration.py](tests/util/test_decoration.py)

</details>



The `OutOfSsaTranslation` stage is responsible for transforming the Intermediate Representation (IR) from Static Single Assignment (SSA) form into a form suitable for standard C-style variable representation. This process involves resolving circular dependencies between `Phi` functions, lifting assignments to predecessor blocks, and renaming variables to minimize the total count or preserve logical flow.

## Overview of the Translation Process

The translation is implemented as a `PipelineStage` [decompiler/pipeline/ssa/outofssatranslation.py:30-47](). The process generally follows four major steps:
1.  **Circular Dependency Resolution**: Breaking cycles where `Phi` functions in the same block depend on each other.
2.  **Phi Lifting**: Moving the logic of `Phi` functions into predecessor blocks as standard `Assignment` instructions.
3.  **Variable Renaming**: Mapping multiple SSA-labeled variables to a single non-SSA variable name.
4.  **CFG Update**: Applying the renaming map across all instructions in the Control Flow Graph.

### SSA Translation Strategies
The decompiler supports several strategies for Out-of-SSA translation, selectable via the `out-of-ssa-translation.mode` option [decompiler/pipeline/ssa/outofssatranslation.py:49-57]():

| Mode | Description | Class / Method |
| :--- | :--- | :--- |
| `simple` | Renames SSA variables by appending their label to the name. | `_simple_out_of_ssa` |
| `min` | Minimizes the number of variables using interference graph coloring before lifting. | `_minimization_out_of_ssa` |
| `lift_minimal` | Lifts `Phi` functions first, then renames (almost minimal). | `_lift_minimal_out_of_ssa` |
| `conditional` | Renames variables based on their dependencies. | `_conditional_out_of_ssa` |
| `sreedhar` | Implementation based on Sreedhar et al. | `_sreedhar_out_of_ssa` |

Sources: [decompiler/pipeline/ssa/outofssatranslation.py:20-57](), [decompiler/pipeline/ssa/outofssatranslation.py:109-147]()

## The Phi Function Lifecycle

The removal of `Phi` functions is handled by a sequence of specialized utility classes.

### 1. PhiFunctionCleaner
Before translation, the `PhiFunctionCleaner` removes redundant `Phi` functions where the destination variable is the same as all source variables (e.g., `a#1 = ϕ(a#1, a#1)`) [decompiler/pipeline/ssa/outofssatranslation.py:69-69]().

### 2. PhiDependencyResolver
Circular dependencies occur when the definition of one `Phi` function is used as an operand in another `Phi` function within the same basic block. The `PhiDependencyResolver` uses a `PhiDependencyGraph` to detect these cycles [decompiler/pipeline/ssa/phi_dependency_graph.py:6-10]().
- It computes a **Directed Feedback Vertex Set (DFVS)** to identify which `Phi` functions must be broken [tests/pipeline/SSA/test_phi_dependency_graph.py:142-149]().
- Cycles are broken by inserting temporary variables to store intermediate values, ensuring that lifting can occur in a linear order [decompiler/pipeline/ssa/outofssatranslation.py:116-118]().

### 3. PhiFunctionLifter
The `PhiFunctionLifter` transforms `Phi` instructions into standard `Assignment` instructions [decompiler/pipeline/ssa/phi_lifting.py:12-13]().
- **Unconditional Edges**: If the predecessor edge is unconditional, assignments are appended to the predecessor block's instruction list [decompiler/pipeline/ssa/phi_lifting.py:51-53]().
- **Conditional Edges**: If the edge is conditional (e.g., `TrueCase`), a new `BasicBlock` is inserted between the predecessor and the current block to host the assignments [decompiler/pipeline/ssa/phi_lifting.py:54-59]().
- **Interference Update**: As variables are moved, the `InterferenceGraph` is updated to reflect new local interferences created by the lifted assignments [decompiler/pipeline/ssa/phi_lifting.py:82-94]().

Sources: [decompiler/pipeline/ssa/phi_lifting.py:25-61](), [decompiler/pipeline/ssa/phi_dependency_resolver.py:10-11](), [decompiler/pipeline/ssa/phi_dependency_graph.py:40-57]()

## Variable Renaming and Interference

The `InterferenceGraph` is a critical structure that tracks which variables are "alive" at the same time and therefore cannot share the same name [decompiler/structures/interferencegraph.py:15-16]().

### Renaming Strategies
Variable renaming is handled by subclasses of `VariableRenamer` [decompiler/pipeline/ssa/variable_renaming.py:89-91]():

1.  **SimpleVariableRenamer**: Directly maps SSA variables to names like `var_label`.
2.  **MinimalVariableRenamer**: Uses graph coloring on the `InterferenceGraph`. Since SSA interference graphs are chordal, this produces an optimal (minimal) number of variables [decompiler/pipeline/ssa/outofssatranslation.py:121-129]().
3.  **ConditionalVariableRenamer**: Leverages a `dependency_graph_from_cfg` to group variables that frequently interact or are assigned to one another [decompiler/pipeline/ssa/dependency_graph.py:40-47]().

### Variable Replacement Flow
The renaming process iterates through all instructions and uses a `renaming_map` to substitute `Variable` objects [decompiler/pipeline/ssa/variable_renaming.py:115-122](). After renaming, a cleanup pass removes redundant assignments such as `var_1 = var_1` [decompiler/pipeline/ssa/variable_renaming.py:136-149]().

Sources: [decompiler/pipeline/ssa/variable_renaming.py:89-149](), [decompiler/pipeline/ssa/outofssatranslation.py:109-147]()

## Technical Architecture Diagrams

### Out-of-SSA Pipeline Flow
This diagram maps the natural language steps to the specific code entities responsible for the transformation.

```mermaid
graph TD
    subgraph "OutOfSsaTranslation Stage"
        Start["run(task)"] --> Setup["_setup()"]
        Setup --> Clean["PhiFunctionCleaner.clean_up()"]
        Clean --> StrategyChoice{"Strategy?"}
        
        StrategyChoice -- "simple" --> Simple["_simple_out_of_ssa()"]
        StrategyChoice -- "lift_minimal" --> LiftMin["_lift_minimal_out_of_ssa()"]
        
        Simple --> Resolve["PhiDependencyResolver.resolve()"]
        Resolve --> Lifter["PhiFunctionLifter.lift()"]
        Lifter --> Renamer["SimpleVariableRenamer.rename()"]
    end

    subgraph "Graph Infrastructure"
        Lifter --> CFG["ControlFlowGraph"]
        Renamer --> IG["InterferenceGraph"]
    end
```
Sources: [decompiler/pipeline/ssa/outofssatranslation.py:59-85](), [decompiler/pipeline/ssa/outofssatranslation.py:109-119]()

### Phi Lifting Logic
This diagram details how the `PhiFunctionLifter` interacts with the CFG to move instructions.

```mermaid
graph TD
    subgraph "PhiFunctionLifter._lift_phi_functions_of(block)"
        GetPreds["_get_predecessors(basic_block)"] --> LoopPreds["For each predecessor"]
        LoopPreds --> CalcInstr["_compute_instructions_for(predecessor)"]
        CalcInstr --> EdgeType{"Is UnconditionalEdge?"}
        
        EdgeType -- "Yes" --> ExtendPred["predecessor.instructions.extend()"]
        EdgeType -- "No" --> NewBlock["_insert_basic_block_before()"]
        
        ExtendPred --> UpdateIG["_update_interference_graph_after_lifting()"]
        NewBlock --> UpdateIG
    end
    
    subgraph "CFG Entities"
        ExtendPred -.-> BB["BasicBlock"]
        NewBlock -.-> CFG_API["ControlFlowGraph.create_block()"]
    end
```
Sources: [decompiler/pipeline/ssa/phi_lifting.py:37-61](), [decompiler/pipeline/ssa/phi_lifting.py:73-80]()

## Implementation Details: Dependency Scoring
The `ConditionalVariableRenamer` uses a scoring mechanism to decide which variables should be merged. The `dependency_graph_from_cfg` calculates these scores:
- **Base Score**: Direct assignments give a high dependency score.
- **Nesting Penalty**: An `OPERATION_PENALTY` (0.9) is applied to nested operations to prioritize simpler variable relationships [decompiler/pipeline/ssa/dependency_graph.py:15-16]().
- **Exclusions**: Operations like `address`, `dereference`, and `member_access` are typically excluded from direct dependency scoring to avoid incorrect aliasing during renaming [decompiler/pipeline/ssa/dependency_graph.py:91-97]().

Sources: [decompiler/pipeline/ssa/dependency_graph.py:15-115]()

---

