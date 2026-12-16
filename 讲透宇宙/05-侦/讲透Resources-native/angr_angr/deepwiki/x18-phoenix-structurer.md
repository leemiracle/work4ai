<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Phoenix Structurer · fetched 2026-11-16 -->

# Phoenix Structurer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/condition_processor.py](angr/analyses/decompiler/condition_processor.py)
- [angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py](angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py)
- [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py](angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py)
- [angr/analyses/decompiler/region_identifier.py](angr/analyses/decompiler/region_identifier.py)
- [angr/analyses/decompiler/structuring/dream.py](angr/analyses/decompiler/structuring/dream.py)
- [angr/analyses/decompiler/structuring/phoenix.py](angr/analyses/decompiler/structuring/phoenix.py)
- [angr/analyses/decompiler/structuring/recursive_structurer.py](angr/analyses/decompiler/structuring/recursive_structurer.py)
- [angr/analyses/decompiler/structuring/structurer_base.py](angr/analyses/decompiler/structuring/structurer_base.py)
- [angr/analyses/decompiler/utils.py](angr/analyses/decompiler/utils.py)
- [tests/analyses/decompiler/test_lowered_switch_simplifier.py](tests/analyses/decompiler/test_lowered_switch_simplifier.py)
- [tests/analyses/decompiler/test_structurer.py](tests/analyses/decompiler/test_structurer.py)

</details>



## Overview

The **Phoenix Structurer** is one of angr's primary control flow structuring algorithms, responsible for recovering high-level control flow constructs (loops, conditionals, switch-cases) from AIL (Angr Intermediate Language) graphs. It implements an algorithm based on the Phoenix decompiler with significant improvements and enhancements developed within the angr project [angr/analyses/decompiler/structuring/phoenix.py:93-100](). The Phoenix structurer is the default structuring algorithm in angr and is designed to handle complex, real-world binaries with irregular control flow patterns [angr/analyses/decompiler/decompiler.py:22-22]().

For alternative structuring algorithms, see [DREAM and SAILR Structurers](#6.4.3). For the region identification process that precedes structuring, see [Region Identification](#6.4.1). For condition processing and boolean simplification, see [Condition Processing](#6.4.4).

Sources: [angr/analyses/decompiler/structuring/phoenix.py:93-100](), [angr/analyses/decompiler/decompiler.py:22-22]()

## Architecture and Design

The Phoenix structurer operates through an iterative refinement process that alternates between acyclic and cyclic analysis until the entire region is structured into a single node. The algorithm maintains several key data structures to track structuring progress and prevent destructive transformations [angr/analyses/decompiler/structuring/phoenix.py:129-152]().

### Data Flow and System Entities

The following diagram bridges the high-level structuring logic to the specific code entities in the `PhoenixStructurer` class.

Title: Phoenix Structurer Data Flow and Entity Mapping
```mermaid
graph TB
    Input["RegionOverlay<br/>(from RegionIdentifier)"]
    Phoenix["PhoenixStructurer<br/>_analyze()"]
    
    subgraph "State Tracking"
        WL["whitelist_edges<br/>(set[tuple[int, int]])"]
        SCH["switch_case_known_heads<br/>(set[Block|BaseNode])"]
        NO["_node_order<br/>(dict[Any, tuple[int, int]])"]
        MISCA["_matched_incomplete_switch_case_addrs<br/>(set[int])"]
        DWKTN["dowhile_known_tail_nodes<br/>(set)"]
    end
    
    subgraph "Main Logic Flow"
        CheckCycle{"_has_cycle()"}
        AnalyzeAcyclic["_analyze_acyclic()<br/>Match acyclic schemas"]
        AnalyzeCyclic["_analyze_cyclic()<br/>Match cyclic schemas"]
        Refine["_refine_cyclic()<br/>Remove back edges"]
        LastResort["_last_resort_refinement()<br/>Edge virtualization"]
    end
    
    subgraph "Construct Recovery"
        CondProc["ConditionProcessor<br/>recover_reaching_conditions()"]
        LoopNode["LoopNode<br/>(while/do-while)"]
        SeqNode["SequenceNode<br/>(sequential blocks)"]
        SwitchCaseNode["SwitchCaseNode<br/>(switch-case)"]
        IncompleteSwitchCaseNode["IncompleteSwitchCaseNode<br/>(partial switch-case)"]
    end
    
    Input --> Phoenix
    Phoenix --> WL
    Phoenix --> SCH
    Phoenix --> NO
    Phoenix --> MISCA
    Phoenix --> DWKTN
    
    Phoenix --> CheckCycle
    CheckCycle -->|No| AnalyzeAcyclic
    CheckCycle -->|Yes| AnalyzeCyclic
    
    AnalyzeAcyclic --> CondProc
    AnalyzeCyclic --> CondProc
    
    AnalyzeAcyclic --> SeqNode
    AnalyzeAcyclic --> SwitchCaseNode
    AnalyzeAcyclic --> IncompleteSwitchCaseNode
    AnalyzeAcyclic --> CondNode
    AnalyzeCyclic --> LoopNode
    
    AnalyzeCyclic -->|Stalled| Refine
    Refine -->|Stalled| LastResort
```
Sources: [angr/analyses/decompiler/structuring/phoenix.py:129-152](), [angr/analyses/decompiler/structuring/phoenix.py:158-158](), [angr/analyses/decompiler/structuring/phoenix.py:168-168](), [angr/analyses/decompiler/structuring/phoenix.py:279-323](), [angr/analyses/decompiler/structuring/structurer_base.py:106-111]()

### Key Design Properties

The `PhoenixStructurer` class maintains several critical data structures to ensure algorithm stability:

| Property | Type | Purpose |
|----------|------|---------|
| `whitelist_edges` | `set[tuple[int, int]]` | Edges that must not be removed during refinement to preserve critical schemas [angr/analyses/decompiler/structuring/phoenix.py:129-129]() |
| `switch_case_known_heads` | `set[Block \| BaseNode]` | Nodes identified as switch headers that should not be merged prematurely [angr/analyses/decompiler/structuring/phoenix.py:132-132]() |
| `dowhile_known_tail_nodes` | `set` | Nodes that terminate do-while loops, protected from absorption into `SequenceNodes` [angr/analyses/decompiler/structuring/phoenix.py:136-136]() |
| `_matched_incomplete_switch_case_addrs` | `set[int]` | Prevents infinite loops of creating/unpacking `IncompleteSwitchCaseNode` (e.g., when the entire switch-case construct is not yet ready to be structured) [angr/analyses/decompiler/structuring/phoenix.py:148-152]() |
| `_graph_helper` | `DirectedGraphHelper[Block \| BaseNode]` | A helper object for graph operations, initialized during analysis [angr/analyses/decompiler/structuring/phoenix.py:149-149]() |
| `_node_order` | `dict[TNode, tuple[int, int]]` | Quasi-topological sort order used for deterministic graph traversal [angr/analyses/decompiler/region_identifier.py:94-95]() |

Sources: [angr/analyses/decompiler/structuring/phoenix.py:129-152](), [angr/analyses/decompiler/region_identifier.py:94-95]()

## Schema Matching System

The Phoenix structurer uses **schema matching** to identify and structure control flow patterns. A schema is a specific graph pattern that corresponds to a high-level construct (while loop, if-else, etc.). The structurer walks the graph in quasi-topological order and attempts to match schemas at each node [angr/analyses/decompiler/structuring/phoenix.py:279-323]().

Title: Schema Matching Logic and Construct Creation
```mermaid
graph TB
    subgraph "Cyclic Schema Matchers"
        While["_match_cyclic_while()"]
        DoWhile["_match_cyclic_dowhile()"]
        WhileSingle["_match_cyclic_while_with_single_successor()"]
        Natural["_match_cyclic_natural_loop()"]
    end
    
    subgraph "Acyclic Schema Matchers"
        Seq["_match_acyclic_seq_node()"]
        Cond["_match_acyclic_cond_node()"]
        Switch["_match_acyclic_switch_cases()"]
        IncompleteSwitch["_match_acyclic_incomplete_switch_cases()"]
    end
    
    subgraph "AIL Entities Produced"
        LN["LoopNode<br/>(angr.analyses.decompiler.structurer_nodes)"]
        SN["SequenceNode<br/>(angr.analyses.decompiler.structurer_nodes)"]
        CN["ConditionNode<br/>(angr.analyses.decompiler.structurer_nodes)"]
        SCN["SwitchCaseNode<br/>(angr.analyses.decompiler.structurer_nodes)"]
        ISCN["IncompleteSwitchCaseNode<br/>(angr.analyses.decompiler.structurer_nodes)"]
    end
    
    While --> LN
    DoWhile --> LN
    WhileSingle --> LN
    Natural --> LN
    
    Seq --> SN
    Cond --> CN
    Switch --> SCN
    IncompleteSwitch --> ISCN
```
Sources: [angr/analyses/decompiler/structuring/phoenix.py:279-323](), [angr/analyses/decompiler/structuring/phoenix.py:977-1078](), [angr/analyses/decompiler/structurer_nodes.py:24-33]()

### Schema Matching Order

The schemas are attempted in a specific order to maximize matching success:

1. **While Loop** (`_match_cyclic_while`): Matches head-controlled loops where the condition is evaluated before the body [angr/analyses/decompiler/structuring/phoenix.py:325-499]().
2. **Do-While Loop** (`_match_cyclic_dowhile`): Matches tail-controlled loops where the condition is evaluated after the body [angr/analyses/decompiler/structuring/phoenix.py:600-695]().
3. **While with Single Successor** (`_match_cyclic_while_with_single_successor`): Optional improvement for while loops that always return [angr/analyses/decompiler/structuring/phoenix.py:501-598]().
4. **Natural Loop** (`_match_cyclic_natural_loop`): Matches endless loops (`while(true)`) with internal breaks [angr/analyses/decompiler/structuring/phoenix.py:697-769]().

Sources: [angr/analyses/decompiler/structuring/phoenix.py:279-323]()

## Cyclic Refinement and Virtualization

### Cyclic Refinement

When schema matching fails to make progress on a cyclic graph, the Phoenix structurer enters **cyclic refinement mode** via `_refine_cyclic()` [angr/analyses/decompiler/structuring/phoenix.py:771-784](). This process identifies back edges using `dfs_back_edges()` and marks them for removal by setting the `cyclic_refinement_outgoing` flag on the edge data [angr/analyses/decompiler/structuring/phoenix.py:786-975]().

The `GraphEdgeFilter` class is used to create a subgraph view that hides these marked edges, effectively converting the cyclic graph into an acyclic one for further structuring [angr/analyses/decompiler/structuring/phoenix.py:76-90]().

Sources: [angr/analyses/decompiler/structuring/phoenix.py:76-90](), [angr/analyses/decompiler/structuring/phoenix.py:786-975](), [angr/utils/graph.py:52-55]()

### Last Resort Refinement (Edge Virtualization)

If cyclic refinement fails to resolve the graph, `_last_resort_refinement()` is invoked [angr/analyses/decompiler/structuring/phoenix.py:1391-1728](). This method performs **edge virtualization**:
1. It selects an edge that is not in `whitelist_edges` [angr/analyses/decompiler/structuring/phoenix.py:1400-1410]().
2. It removes the edge from the graph.
3. It adds a `goto` statement (AIL `Jump`) to the source node [angr/analyses/decompiler/structuring/phoenix.py:1420-1430]().
4. The edge is tracked in `virtualized_edges` [angr/analyses/decompiler/structuring/structurer_base.py:89-89]().

Sources: [angr/analyses/decompiler/structuring/phoenix.py:1391-1728](), [angr/analyses/decompiler/structuring/structurer_base.py:89-89]()

## Switch-Case Detection

Switch-case detection involves multiple heuristics implemented in `_match_acyclic_switch_cases()` [angr/analyses/decompiler/structuring/phoenix.py:1080-1389]():

1. **Out-degree Analysis**: Identifies nodes with out-degree > 2 [angr/analyses/decompiler/structuring/phoenix.py:1085-1090]().
2. **Indirect Jump Resolution**: Checks the knowledge base for `IndirectJump` information associated with the node [angr/analyses/decompiler/structuring/phoenix.py:1100-1110]().
3. **Comparison Bounds**: Uses `switch_extract_cmp_bounds()` and `switch_extract_cmp_bounds_from_condition()` to recover switch variable ranges [angr/analyses/decompiler/utils.py:173-189]().
4. **Bitwise AND Analysis**: Uses `switch_extract_bitwiseand_jumptable_info()` to identify mask-based jump tables [angr/analyses/decompiler/utils.py:41-45]()

The resulting `SwitchCaseNode` contains a mapping of case values to their respective `BaseNode` implementations [angr/analyses/decompiler/structurer_nodes.py:32-32]().

Sources: [angr/analyses/decompiler/structuring/phoenix.py:1080-1389](), [angr/analyses/decompiler/utils.py:41-45](), [angr/analyses/decompiler/utils.py:173-189](), [angr/analyses/decompiler/structurer_nodes.py:32-32]()

## Integration with Decompilation Pipeline

The Phoenix structurer is typically invoked through the `Decompiler` analysis [angr/analyses/decompiler/decompiler.py:47-49]().

1. **Clinic Stage**: AIL is generated and simplified [angr/analyses/decompiler/clinic.py:126-128]().
2. **Region Identification**: `RegionIdentifier` identifies single-entry-single-exit (SESE) regions [angr/analyses/decompiler/region_identifier.py:36-44]().
3. **Recursive Structuring**: `RecursiveStructurer` walks the region tree and applies `PhoenixStructurer` to each region [angr/analyses/decompiler/structuring/recursive_structurer.py:26-28]().
4. **Condition Processing**: `ConditionProcessor` is used throughout to recover boolean conditions for `ConditionNode` and `LoopNode` [angr/analyses/decompiler/condition_processor.py:68-75]().

Sources: [angr/analyses/decompiler/decompiler.py:47-165](), [angr/analyses/decompiler/clinic.py:126-128](), [angr/analyses/decompiler/region_identifier.py:36-44](), [angr/analyses/decompiler/structuring/recursive_structurer.py:26-28](), [angr/analyses/decompiler/condition_processor.py:68-75]()

---

