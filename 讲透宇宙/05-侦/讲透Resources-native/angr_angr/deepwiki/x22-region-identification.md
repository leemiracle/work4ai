<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Region Identification · fetched 2026-11-16 -->

# Region Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/condition_processor.py](angr/analyses/decompiler/condition_processor.py)
- [angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py](angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py)
- [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py](angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py)
- [angr/analyses/decompiler/region_identifier.py](angr/analyses/decompiler/region_identifier.py)
- [angr/analyses/decompiler/region_overlay.py](angr/analyses/decompiler/region_overlay.py)
- [angr/analyses/decompiler/structuring/dream.py](angr/analyses/decompiler/structuring/dream.py)
- [angr/analyses/decompiler/structuring/phoenix.py](angr/analyses/decompiler/structuring/phoenix.py)
- [angr/analyses/decompiler/structuring/recursive_structurer.py](angr/analyses/decompiler/structuring/recursive_structurer.py)
- [angr/analyses/decompiler/structuring/structurer_base.py](angr/analyses/decompiler/structuring/structurer_base.py)
- [angr/analyses/decompiler/utils.py](angr/analyses/decompiler/utils.py)
- [angr/rust/mixins/cfg_transformation_mixin.py](angr/rust/mixins/cfg_transformation_mixin.py)
- [angr/rust/structuring/structurer_nodes.py](angr/rust/structuring/structurer_nodes.py)
- [angr/utils/graph.py](angr/utils/graph.py)
- [tests/analyses/decompiler/test_lowered_switch_simplifier.py](tests/analyses/decompiler/test_lowered_switch_simplifier.py)
- [tests/analyses/decompiler/test_phoenix_goto_successors.py](tests/analyses/decompiler/test_phoenix_goto_successors.py)
- [tests/analyses/decompiler/test_phoenix_last_resort_isolation.py](tests/analyses/decompiler/test_phoenix_last_resort_isolation.py)
- [tests/analyses/decompiler/test_region_overlay.py](tests/analyses/decompiler/test_region_overlay.py)
- [tests/analyses/decompiler/test_rust_cfg_transformation.py](tests/analyses/decompiler/test_rust_cfg_transformation.py)
- [tests/analyses/decompiler/test_structurer_nodes.py](tests/analyses/decompiler/test_structurer_nodes.py)
- [tests/utils/__init__.py](tests/utils/__init__.py)
- [tests/utils/test_graph.py](tests/utils/test_graph.py)
- [tests/utils/test_graph_node_hashes.py](tests/utils/test_graph_node_hashes.py)

</details>



## Purpose and Scope

Region Identification is the process of recursively partitioning a function's control flow graph (CFG) into single-entry-single-exit (SESE) subgraphs called **regions**. This analysis is a critical preprocessing step for control flow structuring algorithms, which convert unstructured control flow into structured constructs like if-else statements and loops.

This document covers:
- The `RegionIdentifier` analysis and its algorithm.
- `RegionOverlay` data structures that represent identified regions.
- Loop detection and refinement techniques.
- The distinction between cyclic and acyclic regions.

**Sources:** [angr/analyses/decompiler/region_identifier.py:36-45]()

---

## Overview

Region Identification transforms a flat control flow graph into a hierarchical structure of nested regions. Each region is a subgraph with a single entry point (head) and one or more exit points. The process works recursively, identifying the innermost regions first (particularly loops) and progressively building outward until the entire function is represented as a tree of regions.

The primary output is a `RegionOverlay` object whose nodes may themselves be `RegionOverlay` objects, creating a recursive hierarchy. This hierarchical representation enables structuring algorithms to apply transformation schemas at each level without concern for the complexity of nested subregions.

### System Mapping: Data Flow and Component Interaction

The following diagram bridges the high-level decompilation concepts to the specific code entities in the `angr` decompiler pipeline.

**Decompilation Pipeline Mapping:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["Binary Function"]
        AIL["Intermediate Representation"]
        Regions["SESE Regions"]
        Code["Structured C Code"]
    end

    subgraph "Code Entity Space"
        Clinic["Clinic (Analysis)"]
        RI["RegionIdentifier (Analysis)"]
        RO["RegionOverlay (Data Structure)"]
        Struct["PhoenixStructurer / RecursiveStructurer"]
        CodeGen["CStructuredCodeGenerator"]
    end

    Binary --> Clinic
    Clinic -- "Produces ailment.Block graph" --> RI
    RI -- "Constructs hierarchy of" --> RO
    RO -- "Consumed by" --> Struct
    Struct -- "Produces SequenceNode tree" --> CodeGen
    CodeGen --> Code

    linkStyle 0,1,2,3,4,5 stroke-width:2px;
```

**Sources:** [angr/analyses/decompiler/region_identifier.py:36-90]()

---

## Core Concepts

### Single-Entry-Single-Exit (SESE) Regions

A **region** is a connected subgraph with the following properties:
- **Single Entry (Head):** All paths into the region pass through one designated head node.
- **Single or Multiple Exits:** Paths leaving the region may exit through one or more nodes.
- **Dominance:** The head dominates all nodes within the region.

### RegionOverlay Data Structure

The `RegionOverlay` class encapsulates a region. It is defined in `angr/analyses/decompiler/region_overlay.py`. It acts as a view over a larger, complete graph managed by `OverlayManager`.

| Field | Type | Description |
|-------|------|-------------|
| `head` | `Tx[T]` | Entry point of the region. `Tx` can be a base node or another `RegionOverlay`. |
| `graph` | `networkx.DiGraph[Tx[T]]` | The view of the complete graph, filtered to only show nodes and edges within this region. |
| `successors` | `set[Tx[T]]` | Nodes immediately outside the region that are reachable from region nodes. |
| `cyclic` | `bool` | True if the region contains a back edge (loop). |
| `manager` | `OverlayManager[T]` | The manager responsible for the complete graph and overlay bookkeeping. |

**Sources:** [angr/analyses/decompiler/region_overlay.py:27-87]()

### Cyclic vs Acyclic Regions

- **Cyclic Regions (Loops):** Contain at least one back edge identified by DFS. These are structured as loop constructs (while, do-while, for).
- **Acyclic Regions:** Directed acyclic graphs with no back edges. These are structured using conditional schemas (if-else, switch-case).

**Sources:** [angr/analyses/decompiler/region_identifier.py:421-498]()

---

## The RegionIdentifier Analysis

### Class: `RegionIdentifier`

**Location:** [angr/analyses/decompiler/region_identifier.py:36-45]()

The `RegionIdentifier` is an `Analysis` subclass that performs region identification on a function's AIL graph.

**Key Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `func` | `Function` | Required | Function object to analyze. |
| `graph` | `networkx.DiGraph[Block]` | None | AIL graph (if None, runs `Clinic`). |
| `force_loop_single_exit` | `bool` | True | Attempt to refine loops to single exit. |
| `refine_loops_with_single_successor` | `bool` | False | Further refine loops with a single successor. |
| `expose_loop_head_backedges` | `bool` | False | Keep back-edges to loop heads visible in the overlay. |
| `entry_node_addr` | `tuple[int, int | None]` | `(func.addr, None)` | Address and optional index of the entry node. |

**Sources:** [angr/analyses/decompiler/region_identifier.py:46-90]()

---

## Region Identification Algorithm

The `_analyze` method orchestrates the region identification process.

**Algorithm Flow:**

```mermaid
graph TD
    A[Start _analyze] --> B{Pick one connected component};
    B --> C[Make supergraph];
    C --> D[Initialize OverlayManager with supergraph];
    D --> E[Compute node order];
    E --> F[Call _make_regions to recursively identify regions];
    F --> G[Convert regions to block address lists];
    G --> H[Return graph];

    subgraph _make_regions
        F_start[Start _make_regions] --> F1{Identify loop headers via DFS back-edges};
        F1 --> F2{For each loop header, identify and refine loop body};
        F2 --> F3{Create RegionOverlay for each loop};
        F3 --> F4{Collapse loops into single nodes in the working graph};
        F4 --> F5{Identify acyclic regions};
        F5 --> F6{Create RegionOverlay for each acyclic region};
        F6 --> F_end[Return root RegionOverlay];
    end
```

**Sources:** [angr/analyses/decompiler/region_identifier.py:98-115]()

### Phase 1: Graph Preparation - Supergraph Construction

The graph is transformed into a **supergraph** where call edges and fake return edges are absorbed into their predecessor blocks. This simplifies the graph for region identification.

**Implementation:** `_make_supergraph` [angr/analyses/decompiler/region_identifier.py:243-269]()

### Phase 2: Loop Detection

Loop headers are identified using **DFS back edges**. The target of a back edge is a loop header. The `dfs_back_edges` utility function is used for this purpose.

**Implementation:** `_find_all_cycles` [angr/analyses/decompiler/region_identifier.py:271-274]()
**Utility:** `dfs_back_edges` [angr/utils/graph.py:104-142]()

### Phase 3: Loop Body Identification

For each loop header, the initial loop body is identified by finding all nodes reachable from the header without leaving the subgraph bounded by the header and its latching nodes. This involves computing dominators and post-dominators.

**Implementation:** `_find_loop_body` [angr/analyses/decompiler/region_identifier.py:276-301]()

### Phase 4: Loop Refinement

Loop refinement adjusts loop boundaries to create cleaner single-exit loops when possible. This involves several heuristics:
- Adding single-in-degree successors to the loop body.
- Expanding the loop body if the head dominates potential exit nodes.
- Selecting the exit with the largest successor tree outside the loop.

**Key Function:** `_refine_loop` [angr/analyses/decompiler/region_identifier.py:303-419]()

```mermaid
graph TB
    Start["Input: Initial loop nodes"]
    
    QuickOpt["Add single-in-degree successors"]
    CheckExit{"<= 1 exit?"}
    
    DomAnalysis["Compute Dominators (idom)"]
    ExpandLoop["If head dominates exit E, add E"]
    
    TreeHeuristic["Heuristic: Select exit with largest tree"]
    SelectExit["Finalize Loop Exit"]
    
    Done["Output: Refined loop"]
    
    Start --> QuickOpt
    QuickOpt --> CheckExit
    CheckExit -->|Yes| Done
    CheckExit -->|No| DomAnalysis
    
    DomAnalysis --> ExpandLoop
    ExpandLoop --> TreeHeuristic
    TreeHeuristic --> SelectExit
    SelectExit --> Done
```

**Sources:** [angr/analyses/decompiler/region_identifier.py:303-419]()

---

## Node Ordering and Quasi-Topological Sort

Region identification maintains a consistent node ordering using quasi-topological sorting, which respects the partial order of the DAG formed by removing back edges. This ordering is crucial for deterministic region identification and structuring.

**Implementation:**

The `_node_order` dictionary maps each node to a tuple `(order, sub_order)` computed via `GraphUtils.quasi_topological_sort_nodes()`.

```python
# From RegionIdentifier._compute_node_order
sorted_nodes = GraphUtils.quasi_topological_sort_nodes(graph)
node_order = {}
for i, n in enumerate(sorted_nodes):
    node_order[n] = i, 0
```

**Sources:** [angr/analyses/decompiler/region_identifier.py:141-147](), [angr/utils/graph.py:544-618]()

---

## Integration with Structuring Algorithms

The `RegionIdentifier` output is consumed by structuring algorithms. The process is recursive, managed by `RecursiveStructurer`.

**Structuring Flow:**

```mermaid
graph LR
    RI["RegionIdentifier"] -- "RegionOverlay hierarchy" --> RS["RecursiveStructurer"]
    RS -- "Iterates over regions" --> PS["PhoenixStructurer"]
    PS -- "Schema Matching" --> SN["SequenceNode tree"]

    subgraph "angr.analyses.decompiler.structuring"
        RS
        PS
    end
```

**Key Classes:**
- `RecursiveStructurer`: Orchestrates recursive structuring [angr/analyses/decompiler/structuring/recursive_structurer.py:26-159](). It uses `RegionOverlay.snapshot_successors()` and `RegionOverlay.finalize()` or `RegionOverlay.collapse_to()` to manage the graph state during recursive structuring.
- `PhoenixStructurer`: Structures individual regions using schema matching [angr/analyses/decompiler/structuring/phoenix.py:93-163](). It operates on `RegionOverlay` objects and can mutate the underlying graph via the `OverlayManager`.
- `ConditionProcessor`: Simplifies boolean expressions used in region conditions [angr/analyses/decompiler/condition_processor.py:69-183]().

**Sources:** [angr/analyses/decompiler/structuring/recursive_structurer.py:50-117](), [angr/analyses/decompiler/structuring/phoenix.py:93-163]()

---

