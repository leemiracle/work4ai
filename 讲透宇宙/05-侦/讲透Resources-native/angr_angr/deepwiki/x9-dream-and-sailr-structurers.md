<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page DREAM and SAILR Structurers · fetched 2026-11-16 -->

# DREAM and SAILR Structurers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [angr/analyses/decompiler/condition_processor.py](angr/analyses/decompiler/condition_processor.py)
- [angr/analyses/decompiler/node_replacer.py](angr/analyses/decompiler/node_replacer.py)
- [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py](angr/analyses/decompiler/optimization_passes/const_prop_reverter.py)
- [angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py](angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py)
- [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py](angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py](angr/analyses/decompiler/optimization_passes/return_duplicator_base.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_high.py](angr/analyses/decompiler/optimization_passes/return_duplicator_high.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_low.py](angr/analyses/decompiler/optimization_passes/return_duplicator_low.py)
- [angr/analyses/decompiler/region_identifier.py](angr/analyses/decompiler/region_identifier.py)
- [angr/analyses/decompiler/structuring/dream.py](angr/analyses/decompiler/structuring/dream.py)
- [angr/analyses/decompiler/structuring/phoenix.py](angr/analyses/decompiler/structuring/phoenix.py)
- [angr/analyses/decompiler/structuring/recursive_structurer.py](angr/analyses/decompiler/structuring/recursive_structurer.py)
- [angr/analyses/decompiler/structuring/structurer_base.py](angr/analyses/decompiler/structuring/structurer_base.py)
- [angr/analyses/decompiler/utils.py](angr/analyses/decompiler/utils.py)
- [tests/analyses/decompiler/test_lowered_switch_simplifier.py](tests/analyses/decompiler/test_lowered_switch_simplifier.py)
- [tests/analyses/decompiler/test_return_duplicator_statementless_graph.py](tests/analyses/decompiler/test_return_duplicator_statementless_graph.py)

</details>



This page documents alternative control flow structuring algorithms available in angr's decompiler: the **DREAM Structurer** and **Phoenix Structurer**, as well as the **SAILR deoptimization passes** that work in conjunction with these structurers. These algorithms convert unstructured control flow graphs (with arbitrary gotos) into structured code constructs (loops, conditionals, switch-cases).

For information about the general structuring pipeline and region identification, see [Control Flow Structuring](#6.4). For optimization passes that run after structuring, see [Optimization Passes](#6.3.4).

## Overview

angr provides three main structuring algorithms:

- **DREAM Structurer**: Based on the "No More Gotos" paper's Dream decompiler algorithm. Uses reaching conditions and refinement for structuring. [angr/analyses/decompiler/structuring/dream.py:54-64]()
- **Phoenix Structurer**: Based on the Phoenix decompiler paper. Uses schema-based matching for loop and conditional recovery. [angr/analyses/decompiler/structuring/phoenix.py:93-100]()
- **SAILR Structurer**: Extends the Phoenix structurer with Structure-Aware Intermediate Language Rewriter optimizations. This is the default structurer in angr. [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:68]()

**SAILR** (Structure-Aware Intermediate Language Rewriter) is both a structuring algorithm (subclass of Phoenix) and a collection of deoptimization passes that revert compiler optimizations to improve decompilation quality. The SAILR structurer combines Phoenix-style schema matching with specialized deoptimization passes including `DuplicationReverter`, `LoweredSwitchSimplifier`, and `CrossJumpReverter`.

Sources: [angr/analyses/decompiler/structuring/dream.py:54-64](), [angr/analyses/decompiler/structuring/phoenix.py:93-100](), [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:68]()

## Structurer Architecture

### Class Hierarchy

Title: Structurer Class Hierarchy

```mermaid
classDiagram
    class StructurerBase {
        <<abstract>>
        +RegionOverlay _region
        +ConditionProcessor cond_proc
        +Function function
        +BaseNode result
        +set virtualized_edges
        +_analyze()
        +_has_cycle()
    }
    
    class DreamStructurer {
        +NAME "dream"
        +_analyze()
        +_analyze_cyclic()
        +_analyze_acyclic()
        +_make_endless_loop()
        +_refine_loop()
        +_walk_region()
    }
    
    class PhoenixStructurer {
        +NAME "phoenix"
        +set whitelist_edges
        +set switch_case_known_heads
        +_analyze()
        +_analyze_cyclic()
        +_analyze_acyclic()
        +_match_cyclic_schemas()
        +_match_cyclic_while()
        +_match_cyclic_dowhile()
        +_refine_cyclic()
        +_last_resort_refinement()
    }
    
    class SAILRStructurer {
        +NAME "sailr"
        +inherits Phoenix methods
    }
    
    class RecursiveStructurer {
        +type structurer_cls
        +BaseNode result
        +bool result_incomplete
        +_analyze()
        +_structure_overlay_tree()
        +_get_switch_case_entries()
    }
    
    StructurerBase <|-- DreamStructurer
    StructurerBase <|-- PhoenixStructurer
    PhoenixStructurer <|-- SAILRStructurer
    RecursiveStructurer ..> SAILRStructurer : uses by default
    RecursiveStructurer ..> DreamStructurer : can use
    RecursiveStructurer ..> PhoenixStructurer : can use
```

Sources: [angr/analyses/decompiler/structuring/structurer_base.py:48-89](), [angr/analyses/decompiler/structuring/dream.py:54-65](), [angr/analyses/decompiler/structuring/phoenix.py:93-162](), [angr/analyses/decompiler/structuring/recursive_structurer.py:18-48]()

### Structuring Pipeline

Title: Control Flow Structuring Pipeline

```mermaid
flowchart TB
    Start["GraphRegion<br/>(from RegionIdentifier)"]
    RecStruct["RecursiveStructurer"]
    Choice{"Choose Structurer<br/>(structurer_cls param)"}
    
    Dream["DreamStructurer"]
    Phoenix["PhoenixStructurer"]
    SAILR["SAILRStructurer<br/>(default)"]
    
    DreamCyclic["_analyze_cyclic()<br/>Endless loop + refinement"]
    DreamAcyclic["_analyze_acyclic()<br/>Reaching conditions + sequencing"]
    
    PhoenixCyclic["_analyze_cyclic()<br/>Schema matching"]
    PhoenixAcyclic["_analyze_acyclic()<br/>Schema matching"]
    
    SAILRCyclic["_analyze_cyclic()<br/>Phoenix schemas + deopt"]
    SAILRAcyclic["_analyze_acyclic()<br/>Phoenix schemas + deopt"]
    
    Result["Structured Node<br/>(LoopNode, ConditionNode, etc.)"]
    
    Start --> RecStruct
    RecStruct --> Choice
    Choice -->|"NAME='dream'"| Dream
    Choice -->|"NAME='phoenix'"| Phoenix
    Choice -->|"NAME='sailr' (default)"| SAILR
    
    Dream --> DreamCyclic
    Dream --> DreamAcyclic
    Phoenix --> PhoenixCyclic
    Phoenix --> PhoenixAcyclic
    SAILR --> SAILRCyclic
    SAILR --> SAILRAcyclic
    
    DreamCyclic --> Result
    DreamAcyclic --> Result
    PhoenixCyclic --> Result
    PhoenixAcyclic --> Result
    SAILRCyclic --> Result
    SAILRAcyclic --> Result
```

Sources: [angr/analyses/decompiler/structuring/recursive_structurer.py:65-117](), [angr/analyses/decompiler/structuring/dream.py:88-134](), [angr/analyses/decompiler/structuring/phoenix.py:176-253]()

## DREAM Structurer

The `DreamStructurer` class implements a structuring algorithm similar to the Dream decompiler described in the "No More Gotos" paper. It focuses on simplicity and correctness through reaching conditions. [angr/analyses/decompiler/structuring/dream.py:54-64]()

### Algorithm Overview

DREAM handles cyclic and acyclic regions separately:

**Cyclic Regions** (Loops):
1. Create an endless loop containing all nodes in the cyclic region via `_make_endless_loop`. [angr/analyses/decompiler/structuring/dream.py:110-120]()
2. Refine the loop by identifying break conditions and inserting `BreakNode` and `ContinueNode` constructs using `_refine_loop`. [angr/analyses/decompiler/structuring/dream.py:122-127]()
3. Determine loop type (while, do-while) based on exit conditions.

**Acyclic Regions** (Straight-line and Conditionals):
1. Compute reaching conditions for all nodes using `ConditionProcessor.recover_reaching_conditions()`. [angr/analyses/decompiler/condition_processor.py:327-335]()
2. Build a sequence of nodes ordered by reaching conditions.
3. Convert nodes with shared predecessors into `ConditionNode` constructs.
4. Identify switch-case patterns and create `SwitchCaseNode` constructs.

Sources: [angr/analyses/decompiler/structuring/dream.py:88-134](), [angr/analyses/decompiler/condition_processor.py:327-335]()

### Key Methods and Workflow

Title: DREAM Structurer Workflow

```mermaid
flowchart TD
    Analyze["_analyze()"]
    HasCycle{Has Cycle?}
    
    AnalyzeCyclic["_analyze_cyclic()"]
    MakeEndless["_make_endless_loop()"]
    RefineLoop["_refine_loop()"]
    LoopResult["LoopNode result"]
    
    AnalyzeAcyclic["_analyze_acyclic()"]
    RecoverCond["cond_proc.recover_reaching_conditions()"]
    MakeSequence["_make_sequence()"]
    StructureSequence["_structure_sequence()"]
    UnpackSequence["_unpack_sequence()"]
    SequenceResult["SequenceNode result"]
    
    Analyze --> HasCycle
    HasCycle -->|Yes| AnalyzeCyclic
    HasCycle -->|No| AnalyzeAcyclic
    
    AnalyzeCyclic --> MakeEndless
    MakeEndless --> RefineLoop
    RefineLoop --> LoopResult
    
    AnalyzeAcyclic --> RecoverCond
    RecoverCond --> MakeSequence
    MakeSequence --> StructureSequence
    StructureSequence --> UnpackSequence
    UnpackSequence --> SequenceResult
```

Sources: [angr/analyses/decompiler/structuring/dream.py:88-134]()

### Cyclic Region Processing

The DREAM structurer processes loops in three stages:

1. **Endless Loop Creation** (`_make_endless_loop`): Wraps the entire loop body in a `while(true)` construct. [angr/analyses/decompiler/structuring/dream.py:110-120]()
2. **Loop Refinement** (`_refine_loop`): Identifies break and continue points within the loop. [angr/analyses/decompiler/structuring/dream.py:122-127]()
3. **Condition Recovery**: Determines actual loop conditions by analyzing exit edges.

Sources: [angr/analyses/decompiler/structuring/dream.py:110-127]()

### Acyclic Region Processing

For acyclic regions, DREAM uses a reaching-condition-based approach:

1. **Condition Recovery**: Use `ConditionProcessor` to compute reaching conditions for each node. [angr/analyses/decompiler/condition_processor.py:327-404]()
2. **Sequence Building** (`_make_sequence`): Creates an initial `SequenceNode` from the region. [angr/analyses/decompiler/structuring/dream.py:140]()
3. **Sequence Structuring** (`_structure_sequence`): Iteratively structures the sequence, identifying conditionals and switches. [angr/analyses/decompiler/structuring/dream.py:148]()
4. **Unpacking** (`_unpack_sequence`): Removes `CodeNode` wrappers and simplifies the final sequence. [angr/analyses/decompiler/structuring/dream.py:153]()

Sources: [angr/analyses/decompiler/structuring/dream.py:129-153](), [angr/analyses/decompiler/condition_processor.py:327-404]()

## Phoenix Structurer

The `PhoenixStructurer` implements a schema-based structuring algorithm similar to the Phoenix decompiler paper. [angr/analyses/decompiler/structuring/phoenix.py:93-100]()

### Schema Matching Approach

Phoenix uses a library of control flow "schemas" (patterns) that it attempts to match against the CFG:

**Cyclic Schemas**:
- `_match_cyclic_while`: Standard while loops. [angr/analyses/decompiler/structuring/phoenix.py:279-285]()
- `_match_cyclic_dowhile`: Do-while loops. [angr/analyses/decompiler/structuring/phoenix.py:287-293]()
- `_match_cyclic_while_with_single_successor`: While loops with single exit. [angr/analyses/decompiler/structuring/phoenix.py:295-301]()
- `_match_cyclic_natural_loop`: Generic loop pattern (last resort). [angr/analyses/decompiler/structuring/phoenix.py:315-323]()

**Acyclic Schemas**:
- Sequence patterns (straight-line code).
- If-then-else patterns.
- Switch-case patterns.

Sources: [angr/analyses/decompiler/structuring/phoenix.py:279-323]()

### Cyclic Refinement

Phoenix includes a sophisticated cyclic refinement process (`_refine_cyclic`) that modifies the CFG to make it more structurable: [angr/analyses/decompiler/structuring/phoenix.py:771-775]()

1. **Identify Loop Heads**: Find back edges using DFS. [angr/analyses/decompiler/structuring/phoenix.py:780-785]()
2. **Remove Edges**: Temporarily remove certain edges to break cycles. [angr/analyses/decompiler/structuring/phoenix.py:790-800]()
3. **Re-attempt Structuring**: Try schema matching again.
4. **Last Resort**: `_last_resort_refinement()` will ensure not to remove edges in the whitelist. [angr/analyses/decompiler/structuring/phoenix.py:127-129]()

Sources: [angr/analyses/decompiler/structuring/phoenix.py:771-840](), [angr/analyses/decompiler/structuring/phoenix.py:127-129]()

## SAILR Structurer

The `SAILRStructurer` extends `PhoenixStructurer` with additional deoptimization capabilities. It is the default structurer in angr. [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:68]()

### Comparison

| Aspect | DREAM | Phoenix | SAILR |
|--------|-------|---------|-------|
| **Approach** | Reaching conditions | Schema matching | Schema matching + deoptimization |
| **Base Class** | StructurerBase | StructurerBase | PhoenixStructurer |
| **Default** | No | No | Yes |

Sources: [angr/analyses/decompiler/structuring/dream.py:54-64](), [angr/analyses/decompiler/structuring/phoenix.py:93-162](), [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:68]()

## SAILR Deoptimization Passes

SAILR includes a system of deoptimization passes that revert compiler optimizations. These passes are designed to improve the quality of decompiled code by undoing transformations made by optimizing compilers.

### Overview of SAILR Optimization Passes

Title: SAILR Deoptimization Pass Pipeline

```mermaid
flowchart LR
    Input["AIL Graph<br/>(from Clinic)"]
    
    subgraph "SAILR Deoptimization Passes"
        DupRev["DuplicationReverter<br/>(ISD)"]
        SwitchSimp["LoweredSwitchSimplifier"]
        ConstPropRev["ConstPropOptReverter"]
    end
    
    Struct["Structuring<br/>(SAILRStructurer/Phoenix/DREAM)"]
    Output["Structured Code"]
    
    Input --> DupRev
    DupRev --> SwitchSimp
    SwitchSimp --> ConstPropRev
    ConstPropRev --> Struct
    Struct --> Output
```

These passes are registered in `ALL_OPTIMIZATION_PASSES`:

- `DuplicationReverter`: Reverts code duplication.
- `LoweredSwitchSimplifier`: Reverts switch lowering. [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:139-158]()
- `ConstPropOptReverter`: Reverts constant propagation. [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:47-72]()

Sources: [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:139-158](), [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:47-72]()

### Duplication Reverter (ISD)

The `DuplicationReverter` implements the **Iterative Statement Duplication (ISD)** deoptimization.

**Algorithm Workflow**:

Title: Duplication Reverter Algorithm

```mermaid
flowchart TD
    Search["AILDuplicationFinder.search()<br/>Find semantically similar blocks"]
    Found{"Found<br/>candidate?"}
    BuildMerge["AILMergeGraph.build()<br/>Construct merged blocks"]
    CheckSem{"Semantic<br/>equivalence<br/>check?"}
    Reinsert["Reinsert merged blocks<br/>Update jump targets"]
    Done["Return: True (changed)"]
    NoDone["Return: False (no change)"]
    
    Search --> Found
    Found -->|"Yes"| BuildMerge
    Found -->|"No"| NoDone
    BuildMerge --> CheckSem
    CheckSem -->|"Pass"| Reinsert
    CheckSem -->|"Fail"| Search
    Reinsert --> Done
```

Sources: [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py:124-166]() (The `ReturnDuplicatorBase` provides the core logic for identifying and duplicating regions, which is then specialized by `ReturnDuplicatorLow` and `ReturnDuplicatorHigh` for different scenarios of code duplication.)

### Lowered Switch Simplifier

The `LoweredSwitchSimplifier` reverts **Switch Lowering**. This optimization, discussed in the USENIX 2024 paper SAILR, aims to undo the compiler optimization known as "Switch Lowering", present in both GCC and Clang. [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:139-158]()

**Detection Rules**:
1. **Case Threshold**: Switches with fewer cases than `default_case_values_threshold` (default: 6) are lowered. [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:170-175]()
2. **Distinct Cases**: Minimum distinct case bodies required (default: 2). [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:159-165]()

Sources: [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py:139-280]()

### Constant Propagation Optimization Reverter

The `ConstPropOptReverter` reverts the effects of constant propagation done by the compiler. This pass converts two statements with a difference of a constant and a symbolic variable into two statements with the symbolic variables. [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:47-72]()

**Example**:
```c
x = 75;
puts(x);
puts(75);
```
will be converted to:
```c
x = 75;
puts(x);
puts(x);
```

This pass is enabled for `SAILRStructurer` and `DreamStructurer`. [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:68]()

Sources: [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:47-72](), [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:68]()

## Configuration and Usage

### Selecting a Structurer

The structurer is selected via the `RecursiveStructurer` analysis. [angr/analyses/decompiler/structuring/recursive_structurer.py:65-75]()

```python
# Using DREAM explicitly
from angr.analyses.decompiler.decompilation_options import get_structurer_option
dec = project.analyses.Decompiler(
    func, 
    cfg=cfg,
    options=[(get_structurer_option(), "dream")]
)
```

Sources: [angr/analyses/decompiler/structuring/recursive_structurer.py:65-75]()

### Phoenix-Specific Options

Phoenix supports additional configuration options: [angr/analyses/decompiler/structuring/phoenix.py:102-113]()

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `improve_algorithm` | `bool` | `False` | Enable algorithm improvements. [angr/analyses/decompiler/structuring/phoenix.py:110]() |
| `use_multistmtexprs` | `MultiStmtExprMode` | `MAX_ONE_CALL` | Control multi-stmt expressions. [angr/analyses/decompiler/structuring/phoenix.py:111]() |

Sources: [angr/analyses/decompiler/structuring/phoenix.py:102-162]()

### Implementation Details: Structured Node Types

Output nodes are defined in `structurer_nodes.py`:

| Node Type | Description |
|-----------|-------------|
| `SequenceNode` | Sequential execution. |
| `LoopNode` | Loop constructs. |
| `ConditionNode` | If-then-else. |
| `SwitchCaseNode` | Switch-case. |

Sources: [angr/analyses/decompiler/structurer_nodes.py:20-32]()

---

