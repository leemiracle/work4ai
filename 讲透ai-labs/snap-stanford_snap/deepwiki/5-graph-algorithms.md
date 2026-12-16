<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 5 Graph Algorithms · fetched 2026-11-19 -->

# Graph Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glib-core/ssmp.cpp](glib-core/ssmp.cpp)
- [glib-core/ssmp.h](glib-core/ssmp.h)
- [glib-core/unicodestring.cpp](glib-core/unicodestring.cpp)
- [glib-core/url.cpp](glib-core/url.cpp)
- [glib-core/xmath.cpp](glib-core/xmath.cpp)
- [glib-core/xmath.h](glib-core/xmath.h)
- [glib-core/zipfl.cpp](glib-core/zipfl.cpp)
- [glib-core/zipfl.h](glib-core/zipfl.h)
- [snap-core/Snap.cpp](snap-core/Snap.cpp)
- [snap-core/Snap.h](snap-core/Snap.h)
- [snap-core/alg.h](snap-core/alg.h)
- [snap-core/bfsdfs.h](snap-core/bfsdfs.h)
- [snap-core/centr.cpp](snap-core/centr.cpp)
- [snap-core/centr.h](snap-core/centr.h)
- [snap-core/cncom.h](snap-core/cncom.h)
- [snap-core/doc/bfsdfs.h.txt](snap-core/doc/bfsdfs.h.txt)
- [snap-core/doc/cncom.h.txt](snap-core/doc/cncom.h.txt)
- [snap-core/doc/subgraph.h.txt](snap-core/doc/subgraph.h.txt)
- [snap-core/doc/triad.h.txt](snap-core/doc/triad.h.txt)
- [snap-core/gbase.cpp](snap-core/gbase.cpp)
- [snap-core/gbase.h](snap-core/gbase.h)
- [snap-core/kcore.h](snap-core/kcore.h)
- [snap-core/subgraph.cpp](snap-core/subgraph.cpp)
- [snap-core/subgraph.h](snap-core/subgraph.h)
- [snap-core/testSnap.cpp](snap-core/testSnap.cpp)
- [snap-core/triad.cpp](snap-core/triad.cpp)
- [snap-core/triad.h](snap-core/triad.h)
- [test/test-alg.cpp](test/test-alg.cpp)
- [test/test-bfsdfs.cpp](test/test-bfsdfs.cpp)
- [test/test-cncom.cpp](test/test-cncom.cpp)
- [test/test-subgraph.cpp](test/test-subgraph.cpp)
- [test/test-triad.cpp](test/test-triad.cpp)
- [tutorials/demo-TSsParser.cpp](tutorials/demo-TSsParser.cpp)
- [tutorials/demo-alg.cpp](tutorials/demo-alg.cpp)
- [tutorials/demo-bfsdfs.cpp](tutorials/demo-bfsdfs.cpp)
- [tutorials/demo-subgraph.cpp](tutorials/demo-subgraph.cpp)
- [tutorials/demo-triad.cpp](tutorials/demo-triad.cpp)
- [tutorials/parser/TestData.zip](tutorials/parser/TestData.zip)

</details>



This page covers the graph algorithm modules bundled in `snap-core`. These algorithms operate on the core graph types (`TUNGraph`, `TNGraph`, `TNEGraph`, `TNEANet`) and share a common template-based design that allows most functions to work with any valid graph pointer type (`PGraph`). For details on the graph data structures themselves, see [Core Graph Data Structures](#3). For advanced algorithms (community detection, node2vec, temporal motifs) that live in `snap-adv`, see [Advanced Algorithms](#8).

---

## Template-Based Design

All algorithm modules are implemented in the `TSnap` namespace. The dominant pattern is a free function template parameterized by `PGraph`:

```cpp
template <class PGraph> ReturnType FunctionName(const PGraph& Graph, ...);
```

At compile time, the `HasGraphFlag` macro (defined in [snap-core/gbase.h:42-49]()) tests graph capabilities such as `gfDirected`, `gfMultiGraph`, and `gfEdgeDat`. Template specializations in `TSnapDetail` select the correct implementation branch. Concrete overloads exist for specific types (e.g., `PUNGraph`, `PNGraph`) when behavior differs meaningfully.

The graph pointer types are reference-counted smart pointers (`TPt<TGraph>`). Algorithms receive `const PGraph&` and return new graph instances where applicable.

---

## Module Map

The following diagram shows the algorithm source files included in `snap-core/Snap.h` and `snap-core/Snap.cpp` and their relationship to the graph type layer.

**Algorithm Modules and Their Source Files**

```mermaid
graph TD
    subgraph "Graph Types (snap-core)"
        GT["TUNGraph / TNGraph / TNEGraph / TNEANet"]
    end

    subgraph "Algorithm Modules (snap-core)"
        SG["subgraph.h / subgraph.cpp"]
        BFS["bfsdfs.h"]
        CC["cncom.h / cncom.cpp"]
        TR["triad.h / triad.cpp"]
        CE["centr.h / centr.cpp"]
        AL["alg.h / alg.cpp"]
        FL["flow.h / flow.cpp"]
        CM["cmty.h / cmty.cpp"]
        KC["kcore.h"]
        ANF["anf.h / anf.cpp"]
    end

    GT --> SG
    GT --> BFS
    GT --> CC
    GT --> TR
    GT --> CE
    GT --> AL
    GT --> FL
    GT --> CM
    GT --> KC
    GT --> ANF
```

Sources: [snap-core/Snap.h:1-58](), [snap-core/Snap.cpp:1-51]()

---

## Module Summary

| Module | File(s) | Key Functions | Wiki Page |
|---|---|---|---|
| Subgraph Extraction | `subgraph.h`, `subgraph.cpp` | `GetSubGraph`, `GetEgonet`, `GetGraphUnion`, `GetGraphIntersection` | [5.1](#5.1) |
| BFS / DFS | `bfsdfs.h` | `GetBfsTree`, `GetShortPath`, `GetNodesAtHop`, `GetBfsEffDiam` | [5.2](#5.2) |
| Connected Components | `cncom.h`, `cncom.cpp` | `GetWccs`, `GetSccs`, `GetMxWcc`, `IsConnected` | [5.3](#5.3) |
| Triads & Clustering | `triad.h`, `triad.cpp` | `GetClustCf`, `GetTriads`, `GetNodeClustCf`, `GetTriadEdges` | [5.4](#5.4) |
| Centrality Measures | `centr.h`, `centr.cpp` | `GetPageRank`, `GetBetweennessCentr`, `GetClosenessCentr`, `GetHits` | [5.5](#5.5) |
| General Algorithms | `alg.h`, `alg.cpp` | `CntDegNodes`, `DelZeroDegNodes`, `MakeUnDir`, `IsTree` | [5.6](#5.6) |
| Network Flow | `flow.h`, `flow.cpp` | `GetMaxFlowIntEK`, `GetMaxFlowIntPR` | [5.7](#5.7) |
| Community Detection | `cmty.h`, `cmty.cpp` | `GetModularity`, `CommunityCNM`, `CommunityGirvanNewman` | [5.8](#5.8) |
| K-Core Decomposition | `kcore.h` | `GetKCoreNodes`, `GetKCoreEdges` | — |
| Approx. Neighborhood | `anf.h`, `anf.cpp` | `TGraphAnf`, `GetAnfEffDiam` | [6](#6) |

---

## Key Internal Utilities

Several data structures defined in [snap-core/gbase.h]() are shared across algorithm implementations.

**Shared Utility Classes in gbase.h**

```mermaid
classDiagram
    class TSnapQueue {
        +Push(Val)
        +Pop()
        +Top() TVal
        +Empty() bool
        +Len() int
        +Sample(num, Rnd)
    }
    class TUnionFind {
        +Add(Key) int
        +Find(Key) int
        +Union(Key1, Key2)
        +IsSameSet(Key1, Key2) bool
    }
    class THeap {
        +Push(Val)
        +Pop()
        +Top() TVal
    }
    class TBreathFS {
        +DoBfs(StartNode, FollowOut, FollowIn, TargetNId, MxDist) int
        +DoBfsHybrid(...)
        +GetHops(SrcNId, DstNId) int
        +GetRndPath(SrcNId, DstNId, PathNIdV) int
        -NIdDistH TIntH
        -Queue TSnapQueue
    }

    TBreathFS --> TSnapQueue : "uses"
    TSnap_cncom --> TUnionFind : "uses for WCC"
    TSnap_centr --> TBreathFS : "uses for shortest paths"
```

Sources: [snap-core/gbase.h:157-260](), [snap-core/bfsdfs.h:53-91]()

- **`TSnapQueue<TVal>`** — A fast queue backed by a `TVec`, used in BFS traversal and egonet construction. It avoids repeated memory allocation by compacting via `memmove`. Used in `TBreathFS`, `GetEgonetHop`, and `GetEgonetAttr`.
- **`TUnionFind`** — Disjoint-set data structure with path compression and union-by-rank. Used by the weakly connected components algorithm in `cncom.h`.
- **`TBreathFS<PGraph>`** — A reusable BFS state object. Intended for executing many BFS traversals over the same graph without reinitializing hash tables. Used internally by `GetFarnessCentr`, `GetNodeEcc`, and `GetBfsEffDiam`.
- **`THeap<TVal, TCmp>`** — A binary heap used in priority-queue-based algorithms such as Dijkstra.

---

## Template Dispatch Pattern

The subgraph module illustrates how SNAP dispatches to different implementations based on graph flags at compile time.

**Template Dispatch for GetSubGraph**

```mermaid
flowchart TD
    A["GetSubGraph(Graph, NIdV)"]
    B{"HasGraphFlag(gfMultiGraph)"}
    C["TGetSubGraph&lt;PGraph, true&gt;::Do\n(iterate all edges via BegEI/EndEI)"]
    D["TGetSubGraph&lt;PGraph, false&gt;::Do\n(iterate neighbors via GetOutDeg)"]
    E["Return new PGraph"]

    A --> B
    B -- "multigraph" --> C
    C --> E
    B -- "simple graph" --> D
    D --> E
```

Sources: [snap-core/subgraph.h:94-150]()

The `TSnapDetail` namespace holds these specialization structs (`TGetSubGraph`, `TConvertSubGraph`). The public template function delegates to `TSnapDetail::TGetSubGraph<PGraph, HasGraphFlag(...)>::Do(...)`.

---

## Graph Type Compatibility

Not all algorithms apply to all graph types. The table below summarizes which graph types are compatible with each module's primary functions.

| Function | `PUNGraph` | `PNGraph` | `PNEGraph` | `PNEANet` |
|---|---|---|---|---|
| `GetSubGraph` | ✓ | ✓ | ✓ | ✓ (via `GetEgonetAttr`) |
| `GetEgonet` | ✓ (1-hop) | ✓ (1-hop) | — | ✓ (multi-hop attr) |
| `GetBfsTree` | ✓ | ✓ | ✓ | ✓ |
| `GetWccs` / `GetSccs` | ✓ | ✓ | ✓ | ✓ |
| `GetClustCf` / `GetTriads` | ✓ | ✓ (treated as undirected) | ✓ | ✓ |
| `GetPageRank` / `GetHits` | ✓ | ✓ | ✓ | ✓ |
| `GetBetweennessCentr` | ✓ | ✓ | ✓ | ✓ |
| `GetMaxFlowIntEK` | — | — | — | ✓ |
| `GetWeightedPageRank` | — | — | — | ✓ |

For directed algorithms (`GetSccs`, directional betweenness), the `IsDir` boolean parameter controls whether edge directions are respected.

---

## Detailed Sub-pages

Each module is documented separately:

- [5.1 Subgraph Extraction and Set Operations](#5.1) — `GetSubGraph`, `GetEgonet`, `GetGraphUnion`, `GetGraphIntersection`, and attribute-preserving variants for `PNEANet`
- [5.2 Graph Traversal: BFS and DFS](#5.2) — `TBreathFS`, `GetBfsTree`, `GetShortPath`, `GetNodesAtHop`, diameter estimation
- [5.3 Connected Components](#5.3) — `GetWccs`, `GetSccs`, `GetMxWcc`, articulation points, bi-connected components
- [5.4 Triads and Clustering Coefficients](#5.4) — `GetClustCf`, `GetTriads`, `GetNodeTriads`, `GetTriangleCnt`
- [5.5 Centrality Measures](#5.5) — degree, closeness, farness, eccentricity, betweenness, eigenvector centrality, PageRank, HITS
- [5.6 General Graph Algorithms](#5.6) — degree counting, `MakeUnDir`, `DelZeroDegNodes`, tree utilities
- [5.7 Network Flow](#5.7) — Edmonds-Karp (`GetMaxFlowIntEK`), Push-Relabel (`GetMaxFlowIntPR`) on `PNEANet`
- [5.8 Community Detection Algorithms](#5.8) — modularity-based and spectral community detection in `cmty.h`

---

