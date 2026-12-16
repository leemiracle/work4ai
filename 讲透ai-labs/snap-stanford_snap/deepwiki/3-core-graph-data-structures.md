<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 3 Core Graph Data Structures · fetched 2026-11-19 -->

# Core Graph Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/Snap.cpp](snap-core/Snap.cpp)
- [snap-core/Snap.h](snap-core/Snap.h)
- [snap-core/doc/graph.h.txt](snap-core/doc/graph.h.txt)
- [snap-core/doc/network.h.txt](snap-core/doc/network.h.txt)
- [snap-core/doc/table.h.txt](snap-core/doc/table.h.txt)
- [snap-core/graph.cpp](snap-core/graph.cpp)
- [snap-core/graph.h](snap-core/graph.h)
- [snap-core/graphmp.cpp](snap-core/graphmp.cpp)
- [snap-core/graphmp.h](snap-core/graphmp.h)
- [snap-core/mmnet.cpp](snap-core/mmnet.cpp)
- [snap-core/mmnet.h](snap-core/mmnet.h)
- [snap-core/network.cpp](snap-core/network.cpp)
- [snap-core/network.h](snap-core/network.h)
- [snap-core/networkmp.cpp](snap-core/networkmp.cpp)
- [snap-core/networkmp.h](snap-core/networkmp.h)
- [snap-exp/graphmp-exp.h](snap-exp/graphmp-exp.h)
- [test/table/soc-LiveJournal1_small.txt](test/table/soc-LiveJournal1_small.txt)
- [test/test-TNEANet.cpp](test/test-TNEANet.cpp)
- [test/test-TTable.cpp](test/test-TTable.cpp)
- [tutorials/demo-topology-benchmark.cpp](tutorials/demo-topology-benchmark.cpp)

</details>



## Purpose and Scope

This page provides an overview of all graph and network data structures in `snap-core`. It covers what each type stores, how they relate to each other, and when to use each one. Detailed reference for individual types is split across sub-pages: for `TUNGraph`, `TNGraph`, and `TNEGraph` see [Basic Graph Types](#3.1); for `TNEANet` see [Attributed Networks](#3.2); for `TModeNet`, `TCrossNet`, and `TMMNet` see [Multimodal Networks](#3.3); for `TNGraphMP` and `TNEANetMP` see [Multi-threaded Graph Variants](#3.4). For algorithms that operate on these types, see [Graph Algorithms](#5). For loading graphs from files or generating them synthetically, see [Graph I/O and Generation](#7).

---

## Type Overview

All concrete graph types are in `snap-core`. Each type pairs with a smart pointer alias of the form `PXxx = TPt<TXxx>`.

| Class | Pointer Alias | Directed | Multigraph | Node Attrs | Edge Attrs | Thread-Safe | Header |
|-------|--------------|----------|------------|------------|------------|-------------|--------|
| `TUNGraph` | `PUNGraph` | No | No | No | No | No | `graph.h` |
| `TNGraph` | `PNGraph` | Yes | No | No | No | No | `graph.h` |
| `TNEGraph` | `PNEGraph` | Yes | Yes | No | No | No | `graph.h` |
| `TNEANet` | `PNEANet` | Yes | Yes | int/str/flt | int/str/flt | No | `network.h` |
| `TNodeNet<T>` | `TPt<TNodeNet<T>>` | Yes | No | template `T` | No | No | `network.h` |
| `TNodeEDatNet<N,E>` | `TPt<TNodeEDatNet<N,E>>` | Yes | No | template `N` | template `E` | No | `network.h` |
| `TModeNet` | — | Yes | Yes | int/str/flt + neighbor vecs | int/str/flt | No | `mmnet.h` |
| `TCrossNet` | — | Optional | Yes | — | int/str/flt | No | `mmnet.h` |
| `TMMNet` | `PMMNet` | — | — | — | — | No | `mmnet.h` |
| `TNGraphMP` | `PNGraphMP` | Yes | No | No | No | Yes | `graphmp.h` |
| `TNEANetMP` | `PNEANetMP` | Yes | Yes | int/str/flt | int/str/flt | Yes | `networkmp.h` |
| `TBPGraph` | `PBPGraph` | No | No | No | No | No | `graph.h` |

Sources: [snap-core/graph.h:1-30](), [snap-core/network.h:1-20](), [snap-core/mmnet.h:1-20](), [snap-core/graphmp.h:1-15](), [snap-core/networkmp.h:1-15]()

---

## Common Design Conventions

All graph types share a set of design patterns.

### Smart Pointer Handles

Every graph type is heap-allocated and managed via `TPt<T>`, a reference-counted pointer. Each type defines its alias inline:

```
typedef TPt<TUNGraph> PUNGraph;
typedef TPt<TNGraph>  PNGraph;
typedef TPt<TNEGraph> PNEGraph;
typedef TPt<TNEANet>  PNEANet;
```

Use the static `New()` factory to construct a graph, and `Load(TSIn&)` to deserialize from a binary stream:

```
PUNGraph G = TUNGraph::New();
PNGraph  G = TNGraph::New(Nodes, Edges);   // pre-reserved
PNEANet  G = TNEANet::Load(FIn);
```

### Iterator Pattern

Every type exposes `TNodeI` and `TEdgeI` inner classes. The canonical iteration pattern is:

```cpp
for (TUNGraph::TNodeI NI = G->BegNI(); NI < G->EndNI(); NI++) {
    int id   = NI.GetId();
    int deg  = NI.GetDeg();
}
for (TUNGraph::TEdgeI EI = G->BegEI(); EI < G->EndEI(); EI++) {
    int src  = EI.GetSrcNId();
    int dst  = EI.GetDstNId();
}
```

Only forward iteration (`operator++`) is supported; `BegNI()`/`EndNI()` and `BegEI()`/`EndEI()` follow the standard half-open convention.

### `TGraphFlag` and `HasFlag`

Runtime type queries use the `TGraphFlag` enum and `HasFlag()`:

```cpp
G->HasFlag(gfDirected)    // directed graph?
G->HasFlag(gfMultiGraph)  // multiple parallel edges allowed?
G->HasFlag(gfNodeDat)     // nodes carry typed data?
G->HasFlag(gfEdgeDat)     // edges carry typed data?
```

The flags are compiled in via template specializations of `TSnap::IsDirected<T>`, `TSnap::IsNodeDat<T>`, etc., which `HasGraphFlag` reads at compile time and exposes through `HasFlag` at runtime.

### Binary Serialization

All types support reading and writing via `TSIn`/`TSOut` streams:

```cpp
{ TFOut FOut("graph.bin"); G->Save(FOut); }
{ TFIn  FIn("graph.bin");  PNGraph G2 = TNGraph::Load(FIn); }
```

Shared-memory (read-only, zero-copy) loading is available via `LoadShM(TShMIn&)` on types that support it.

Sources: [snap-core/graph.h:149-172](), [snap-core/graph.h:380-401](), [snap-core/network.h:153-175](), [snap-core/mmnet.h:60-70](), [snap-core/networkmp.h:1-15]()

---

## Diagram: Type Relationships and File Locations

**Figure 1 — Graph Type Hierarchy and Source Files**

```mermaid
classDiagram
    class TUNGraph["TUNGraph\ngraph.h"] {
        "+PUNGraph New()"
        "+AddNode(NId)"
        "+AddEdge(SrcNId, DstNId)"
        "+TNodeI BegNI()"
        "+TEdgeI BegEI()"
    }
    class TNGraph["TNGraph\ngraph.h"] {
        "+PNGraph New()"
        "+AddNode(NId)"
        "+AddEdge(SrcNId, DstNId)"
        "+TNodeI BegNI()"
        "+TEdgeI BegEI()"
    }
    class TNEGraph["TNEGraph\ngraph.h"] {
        "+PNEGraph New()"
        "+AddNode(NId)"
        "+AddEdge(SrcNId, DstNId)"
        "+TNodeI BegNI()"
        "+TEdgeI BegEI()"
    }
    class TNEANet["TNEANet\nnetwork.h"] {
        "+PNEANet New()"
        "+AddIntAttrDatN(NId, val, attr)"
        "+AddIntAttrDatE(EId, val, attr)"
        "+GetIntAttrDatN(NId, attr)"
        "+GetFltAttrDatE(EId, attr)"
    }
    class TModeNet["TModeNet\nmmnet.h"] {
        "+GetNeighborsByCrossNet(NId, Name, Nbrs)"
        "+GetCrossNetNames(Names)"
    }
    class TCrossNet["TCrossNet\nmmnet.h"] {
        "+AddEdge(srcNId, dstNId, EId)"
        "+DelEdge(EId)"
        "+AddIntAttrDatE(EId, val, attr)"
    }
    class TMMNet["TMMNet\nmmnet.h"] {
        "+PMMNet New()"
        "+AddModeNet(Name)"
        "+AddCrossNet(ModeName1, ModeName2, Name)"
    }
    class TNGraphMP["TNGraphMP\ngraphmp.h"] {
        "+PNGraphMP New()"
        "+AddNode(NId)"
        "+AddEdge(SrcNId, DstNId)"
    }
    class TNEANetMP["TNEANetMP\nnetworkmp.h"] {
        "+PNEANetMP New()"
        "+AddNode(NId)"
        "+AddEdge(SrcNId, DstNId, EId)"
    }

    TNEANet <|-- TModeNet : "extends"
    TMMNet *-- TModeNet : "contains many"
    TMMNet *-- TCrossNet : "contains many"
```

Sources: [snap-core/graph.h:29-258](), [snap-core/graph.h:261-460](), [snap-core/network.h:1-260](), [snap-core/mmnet.h:17-122](), [snap-core/mmnet.h:126-350](), [snap-core/graphmp.h:13-200](), [snap-core/networkmp.h:12-200]()

---

## Diagram: Internal Node Storage

The three fundamental types differ in what each `TNode` object stores. This determines which operations are supported and at what cost.

**Figure 2 — Internal TNode Structures by Type**

```mermaid
classDiagram
    class TUNGraph_TNode["TUNGraph::TNode\ngraph.h"] {
        "TInt Id"
        "TIntV NIdV [sorted neighbor IDs]"
    }
    class TNGraph_TNode["TNGraph::TNode\ngraph.h"] {
        "TInt Id"
        "TIntV InNIdV [sorted in-neighbor IDs]"
        "TIntV OutNIdV [sorted out-neighbor IDs]"
    }
    class TNEGraph_TNode["TNEGraph::TNode\ngraph.h"] {
        "TInt Id"
        "TIntV InEIdV [sorted in-edge IDs]"
        "TIntV OutEIdV [sorted out-edge IDs]"
    }
    class TNEGraph_TEdge["TNEGraph::TEdge\ngraph.h"] {
        "TInt Id"
        "TInt SrcNId"
        "TInt DstNId"
    }
    class TNEANet_TNode["TNEANet::TNode\nnetwork.h"] {
        "TInt Id"
        "TIntV InEIdV [sorted in-edge IDs]"
        "TIntV OutEIdV [sorted out-edge IDs]"
    }
    class TNEANet_TEdge["TNEANet::TEdge\nnetwork.h"] {
        "TInt Id"
        "TInt SrcNId"
        "TInt DstNId"
    }
    class TNEANet_AttrStore["TNEANet attribute store\nnetwork.h"] {
        "TStrIntPrH KeyToIndexTypeN"
        "TStrIntPrH KeyToIndexTypeE"
        "TVec~TIntV~ VecOfIntVecsN"
        "TVec~TStrV~ VecOfStrVecsN"
        "TVec~TFltV~ VecOfFltVecsN"
        "TVec~TIntV~ VecOfIntVecsE"
    }
    TNEGraph_TNode -- TNEGraph_TEdge : "EIds index into EdgeH"
    TNEANet_TNode -- TNEANet_TEdge : "EIds index into EdgeH"
    TNEANet_TNode -- TNEANet_AttrStore : "KeyId indexes column vecs"
```

Key implications of this storage layout:

- `TUNGraph` and `TNGraph` nodes store neighbor IDs directly — no separate edge table. Edges have no IDs and `GetId()` on an edge iterator always returns `-1`.
- `TNEGraph` and `TNEANet` nodes store edge IDs; a separate `EdgeH` hash table maps each `EId` to its source and destination. This makes parallel edges between the same node pair possible.
- `TNEANet` adds columnar attribute storage: each named attribute owns a dense `TVec` of values indexed by the node's or edge's key ID in the hash table.

Sources: [snap-core/graph.h:34-63](), [snap-core/graph.h:265-296](), [snap-core/graph.h:476-530](), [snap-core/network.h:1-50]()

---

## Basic Graph Types: `TUNGraph`, `TNGraph`, `TNEGraph`

These three types cover the fundamental graph representations with no attached data.

| Type | Use when… |
|------|-----------|
| `TUNGraph` | Edges are symmetric (social networks, co-authorship, infrastructure). Lowest memory per node. |
| `TNGraph` | Edges are directed with at most one edge per ordered pair (web graphs, citation networks). |
| `TNEGraph` | Directed graphs needing multiple parallel edges between the same pair of nodes, or explicit per-edge IDs. |

All three are in [snap-core/graph.h]() and implemented in [snap-core/graph.cpp](). Full API reference is in [Basic Graph Types](#3.1).

---

## Attributed Networks: `TNEANet`

`TNEANet` (Typed Node/Edge Attribute Network) is a directed multigraph that adds named, typed attributes to both nodes and edges. It extends the `TNEGraph` edge-ID structure with columnar attribute storage.

Attribute types supported: `TInt`, `TFlt`, `TStr`, and vector variants (`TIntV`, `TFltV`). Each attribute column is a dense `TVec` indexed by the node or edge key ID inside the internal hash table.

```cpp
PNEANet G = TNEANet::New();
G->AddNode(1); G->AddNode(2);
int eid = G->AddEdge(1, 2);
G->AddIntAttrDatE(eid, 42, "weight");
TInt w = G->GetIntAttrDatE(eid, "weight");
```

Full API reference is in [Attributed Networks](#3.2). Defined in [snap-core/network.h](), implemented in [snap-core/network.cpp]().

---

## Templated Network Types: `TNodeNet` and `TNodeEDatNet`

These are compile-time parametric alternatives to `TNEANet` for use when attribute types are known statically.

- **`TNodeNet<TNodeData>`** — directed simple graph where each node stores a value of type `TNodeData`. Convenience typedefs: `TIntNNet` (`TNodeData=TInt`), `TFltNNet`, `TStrNNet`.
- **`TNodeEDatNet<TNodeData, TEdgeData>`** — directed simple graph with per-node and per-edge data of arbitrary C++ types.

Both expose the same iterator API as `TNGraph`. Neither supports multigraph edges. Defined in [snap-core/network.h:16-260]() and [snap-core/network.h:447-716]() respectively.

---

## Multimodal Networks: `TModeNet`, `TCrossNet`, `TMMNet`

These types model heterogeneous graphs with multiple node types ("modes") and multiple edge types ("cross-nets").

- **`TMMNet`** — the container. Holds a named collection of `TModeNet` objects and a named collection of `TCrossNet` objects.
- **`TModeNet`** — a subgraph for one node type. Extends `TNEANet` with neighbor-list attributes that record which cross-net edges touch each node.
- **`TCrossNet`** — a collection of directed (or undirected) edges between two modes, with optional typed attributes on the edges.

Defined in [snap-core/mmnet.h](), implemented in [snap-core/mmnet.cpp](). Full reference is in [Multimodal Networks](#3.3).

---

## Multi-threaded Variants: `TNGraphMP` and `TNEANetMP`

`TNGraphMP` and `TNEANetMP` are OpenMP-enabled counterparts of `TNGraph` and `TNEANet`. They replace `THash` with `THashMP` (a hash table with atomic operations) to allow concurrent node and edge insertion.

These types are only compiled when the `GCC_ATOMIC` macro is defined (enabled via the OpenMP build path). Defined in [snap-core/graphmp.h:1-15]() and [snap-core/networkmp.h:1-15](), implemented in [snap-core/graphmp.cpp]() and [snap-core/networkmp.cpp](). Full reference is in [Multi-threaded Graph Variants](#3.4).

---

## Additional Specialized Types

| Type | Header | Notes |
|------|--------|-------|
| `TBPGraph` | `graph.h` | Bipartite graph; nodes partitioned into two disjoint sets (left/right). |
| `THGraph` | `graph.h` | Undirected hypergraph; edges connect sets of nodes. |

These are less commonly used and most algorithms in `snap-core` do not directly template on them.

---

## Choosing the Right Type

```mermaid
flowchart TD
    A["Need parallel edges\nor per-edge IDs?"]
    A -->|"No"| B["Need attributes on\nnodes or edges?"]
    A -->|"Yes"| C["Need named attributes\n(TNEANet style)?"]
    B -->|"No"| D["Directed?"]
    B -->|"Yes"| E["Compile-time\nor runtime types?"]
    C -->|"Runtime (string-keyed)"| F["TNEANet\n(PNEANet)"]
    C -->|"Compile-time"| G["TNodeEDatNet or TNodeNet"]
    D -->|"Yes"| H["TNGraph\n(PNGraph)"]
    D -->|"No"| I["TUNGraph\n(PUNGraph)"]
    E -->|"Runtime"| F
    E -->|"Compile-time"| G
    F --> J["Multiple node types?"]
    J -->|"Yes"| K["TMMNet + TModeNet + TCrossNet"]
    J -->|"No"| F
    H --> L["Parallel workload?"]
    L -->|"Yes"| M["TNGraphMP\n(PNGraphMP)"]
    L -->|"No"| H
    F --> N["Parallel workload?"]
    N -->|"Yes"| O["TNEANetMP\n(PNEANetMP)"]
    N -->|"No"| F
```

Sources: [snap-core/graph.h:1-30](), [snap-core/network.h:1-20](), [snap-core/mmnet.h:1-20](), [snap-core/graphmp.h:1-15](), [snap-core/networkmp.h:1-15](), [snap-core/Snap.h:1-59]()

---

