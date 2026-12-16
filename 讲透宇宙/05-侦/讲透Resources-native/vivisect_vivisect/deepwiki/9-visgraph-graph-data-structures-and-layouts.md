<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 9 visgraph: Graph Data Structures and Layouts · fetched 2026-11-16 -->

# visgraph: Graph Data Structures and Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/tests/__init__.py](envi/tests/__init__.py)
- [visgraph/graphcore.py](visgraph/graphcore.py)
- [visgraph/layouts/dynadag.py](visgraph/layouts/dynadag.py)
- [visgraph/tests/test_graphcore.py](visgraph/tests/test_graphcore.py)
- [visgraph/tests/test_layouts.py](visgraph/tests/test_layouts.py)
- [vivisect/analysis/generic/codeblocks.py](vivisect/analysis/generic/codeblocks.py)
- [vivisect/symboliks/archind.py](vivisect/symboliks/archind.py)
- [vivisect/symboliks/tests/__init__.py](vivisect/symboliks/tests/__init__.py)
- [vivisect/symboliks/tests/test_cache.py](vivisect/symboliks/tests/test_cache.py)
- [vivisect/tests/testcconvs.py](vivisect/tests/testcconvs.py)
- [vivisect/tests/testcodegraph.py](vivisect/tests/testcodegraph.py)
- [vivisect/tests/testvivgraph.py](vivisect/tests/testvivgraph.py)
- [vivisect/tools/graphutil.py](vivisect/tools/graphutil.py)

</details>



The `visgraph` library provides the foundational graph data structures, path analysis algorithms, and layout engines used throughout the Vivisect project. It is decoupled from the core analysis engine, allowing it to be used for generic graph modeling, though it contains specific optimizations for Control Flow Graphs (CFG) and hierarchical program structures.

### System Overview and Code Entities

The following diagram illustrates how the natural language concepts of "Nodes," "Edges," and "Layouts" map to specific classes and modules within the `visgraph` and `vivisect` packages.

**Graph Model Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Graph Structure"]
        B["Path Analysis"]
        C["Visual Layout"]
    end

    subgraph "Code Entity Space"
        A1["visgraph.graphcore.Graph"]
        A2["visgraph.graphcore.HierGraph"]
        B1["visgraph.pathcore"]
        B2["vivisect.tools.graphutil"]
        C1["visgraph.layouts.dynadag.DynadagLayout"]
        C2["visgraph.drawing.bezier"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B --- B2
    C --- C1
    C1 --- C2
```
**Sources:** [visgraph/graphcore.py:31-44](), [visgraph/layouts/dynadag.py:16-18](), [vivisect/tools/graphutil.py:12-13]()

---

## Graph Core and Path Analysis

The core of the library is defined in `graphcore.py`, which implements a property-graph model where both nodes and edges can store arbitrary metadata in dictionaries.

### Graph Models
*   **`Graph`**: The base class for directed graphs. Nodes are represented as `(nid, nprops)` tuples and edges as `(eid, n1, n2, eprops)` tuples [visgraph/graphcore.py:31-44]().
*   **`HierGraph`**: A subclass designed for hierarchical data, such as function CFGs, providing methods to calculate node weights (depth from roots) and identify root/leaf nodes [visgraph/graphcore.py:534-538]().
*   **Serialization**: Graphs support native JSON serialization via `toJson()` and `fromJson()` for persistence [visgraph/graphcore.py:61-69]().

### Path Analysis
The `pathcore` module and `graphutil.py` toolset provide complex traversal logic:
*   **State Management**: `visgraph.pathcore` manages path state during traversals, allowing for depth-limited searches and cycle detection [visgraph/pathcore.py:1-10]().
*   **Workspace Utilities**: `vivisect.tools.graphutil` provides high-level analysis such as `getLongPath` (finding the longest non-looping path) and `getCoveragePaths` (generating a set of paths that visit every node at least once) [vivisect/tools/graphutil.py:48-51](), [vivisect/tools/graphutil.py:124-132]().

For details, see [Graph Core and Path Analysis](#9.1).

**Sources:** [visgraph/graphcore.py:31-102](), [vivisect/tools/graphutil.py:22-132]()

---

## Dynadag Layout and Rendering

The primary layout engine in Vivisect is `DynadagLayout`, a multi-pass algorithm designed to produce clean, top-down hierarchical layouts for directed acyclic graphs (and graphs with cycles by temporary edge reversal).

### Layout Process Flow
The layout engine transforms an abstract graph into a set of coordinates and spline definitions.

**Dynadag Pipeline**
```mermaid
graph LR
    subgraph "Layout Pipeline"
        direction TB
        L1["_addGhostNodes()"]
        L2["_orderNodesByBary()"]
        L3["_bubSortNodes()"]
        L4["_scoochNodes()"]
    end

    Input["visgraph.graphcore.Graph"] --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> Output["SVG / Bezier Rendering"]
```
**Sources:** [visgraph/layouts/dynadag.py:16-27](), [visgraph/layouts/dynadag.py:166-170]()

### Key Components
*   **Layer Assignment**: Nodes are assigned to horizontal layers based on their hierarchical weight [visgraph/layouts/dynadag.py:171-175]().
*   **Ghost Nodes**: For edges that span multiple layers, "ghost nodes" are inserted to act as control points for edge routing, ensuring edges do not overlap nodes [visgraph/layouts/dynadag.py:211-216]().
*   **Barycenter Heuristic**: Nodes within a layer are ordered using the barycenter heuristic to minimize edge crossings [visgraph/layouts/dynadag.py:49-64]().
*   **Rendering Backends**: The `visgraph.drawing` package provides utilities for drawing the resulting graph, including `bezier.py` for calculating smooth edge curves [visgraph/layouts/dynadag.py:6-7]().

For details, see [Dynadag Layout and Rendering](#9.2).

**Sources:** [visgraph/layouts/dynadag.py:16-165](), [visgraph/layouts/dynadag.py:166-216]()

---

