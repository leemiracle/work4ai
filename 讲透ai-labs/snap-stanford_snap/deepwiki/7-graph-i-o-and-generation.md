<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 7 Graph I/O and Generation · fetched 2026-11-19 -->

# Graph I/O and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/doc/gio.h.txt](snap-core/doc/gio.h.txt)
- [snap-core/ggen.cpp](snap-core/ggen.cpp)
- [snap-core/ggen.h](snap-core/ggen.h)
- [snap-core/gio.cpp](snap-core/gio.cpp)
- [snap-core/gio.h](snap-core/gio.h)
- [test/test-ggen.cpp](test/test-ggen.cpp)
- [tutorials/demo-ggen.cpp](tutorials/demo-ggen.cpp)

</details>



This page covers the two primary mechanisms for obtaining graph objects in SNAP: reading and writing graphs from/to external files, and programmatically generating synthetic graphs. The relevant source files are `snap-core/gio.h`, `snap-core/gio.cpp`, `snap-core/ggen.h`, and `snap-core/ggen.cpp`. All functions described here reside in the `TSnap` namespace.

For details on the graph types returned by these functions (`PUNGraph`, `PNGraph`, `PNEANet`, etc.), see [Core Graph Data Structures](#3). For converting tabular data into graphs, see [Table Data and Graph Conversion](#4).

---

## Graph I/O Overview

All I/O functions operate on a template graph pointer type (`PGraph`). The template parameter determines whether the loaded graph is directed, undirected, or a multigraph with attributes. The loaders use the `TSsParser` stream utility internally (see [File I/O, Parsing, and Compression](#9.4)).

**I/O capability overview**

| Format | Load Function | Save Function | Notes |
|---|---|---|---|
| Edge list (int IDs) | `LoadEdgeList` | `SaveEdgeList` | One edge per line, whitespace or custom separator |
| Edge list (string IDs) | `LoadEdgeListStr` | — | Maps string names to integer node IDs |
| Edge list with attributes | `LoadEdgeListNet` | `SaveEdgeListNet` | `PNEANet` only; includes node/edge attributes |
| Adjacency/connectivity list | `LoadConnList` | — | One source node + all its neighbors per line |
| Adjacency list (string IDs) | `LoadConnListStr` | — | Same but with string node IDs |
| Pajek `.NET`/`.PAJ` | `LoadPajek` | `SavePajek` | Supports arc/edge and arcslist/edgeslist sections |
| DyNetML XML | `LoadDyNet` / `LoadDyNetGraphV` | — | Loads first or all networks from the XML file |
| MATLAB sparse matrix | — | `SaveMatlabSparseMtx` | Three-column `src dst 1` format |
| GraphViz `.DOT` | — | `SaveGViz` | Optional node colors and labels |

---

## Loading Graphs

### LoadEdgeList

**Function signatures** ([snap-core/gio.h:18-20]()):

```
template <class PGraph>
PGraph LoadEdgeList(const TStr& InFNm, const int& SrcColId=0, const int& DstColId=1);

template <class PGraph>
PGraph LoadEdgeList(const TStr& InFNm, const int& SrcColId, const int& DstColId, const char& Separator);
```

Reads one edge per line. Column indices `SrcColId` and `DstColId` (0-based) identify which whitespace-separated tokens on each line are the source and destination node IDs. Lines beginning with `#` are treated as comments and skipped. The second overload accepts an explicit single-character separator instead of whitespace.

Nodes are added on-demand: if a node ID is not yet present in the graph, it is added before the edge ([snap-core/gio.h:79-81]()). After all lines are read, `Graph->Defrag()` is called to compact internal storage.

### LoadEdgeListStr

**Function signatures** ([snap-core/gio.h:24-26]()):

```
template <class PGraph>
PGraph LoadEdgeListStr(const TStr& InFNm, const int& SrcColId=0, const int& DstColId=1);

template <class PGraph>
PGraph LoadEdgeListStr(const TStr& InFNm, const int& SrcColId, const int& DstColId, TStrHash<TInt>& StrToNIdH);
```

Identical to `LoadEdgeList` except node IDs may be arbitrary strings. Internally a `TStrHash<TInt>` maps each unique string to a sequential integer node ID. The second overload takes an external hash so the caller can later reverse-map integer IDs back to the original names.

### LoadConnList / LoadConnListStr

**Format**: each line encodes one source node followed by all its destination nodes:
```
<source> <dest1> <dest2> <dest3> ...
```

This permits isolated nodes (a line with a single token and no destinations). `LoadConnListStr` does the same with string node IDs and a caller-supplied `TStrHash<TInt>` ([snap-core/gio.h:28-30]()).

### LoadEdgeListNet

**Function signature** ([snap-core/gio.h:22]()):

```
PNEANet LoadEdgeListNet(const TStr& InFNm, const char& Separator);
```

Loads a `PNEANet` (directed attributed multigraph) from a custom structured text format that carries typed node and edge attributes. The file format uses two sentinel markers:

- `#NODES` — begins a node section
- `#EDGES` — begins an edge section
- `#END` — terminates a section

Schema lines immediately follow the section header and describe attribute columns using a `<Type>:<Name>` notation, where `Type` is one of `Int`, `Flt`, or `Str`. Data lines follow the schema line until the `#END` sentinel or a new section header.

**Constants used in the format** ([snap-core/gio.h:6-15]()):

| Constant | Value |
|---|---|
| `EDGES_START` | `#EDGES` |
| `NODES_START` | `#NODES` |
| `END_SENTINEL` | `#END` |
| `SRC_ID_NAME` | `SrcNId` |
| `DST_ID_NAME` | `DstNId` |
| `NID_NAME` | `NId` |
| `NULL_VAL` | `__null__` |

**LoadEdgeListNet parsing flow:**

```mermaid
flowchart TD
    A["TSsParser reads next line"] --> B{"First token?"}
    B -->|"#NODES"| C["ReadNodeSchemaFromFile\n(parse column definitions)"]
    C --> D["ReadNodesFromFile\n(add nodes + attributes until #END)"]
    D --> A
    B -->|"#EDGES"| E["ReadEdgeSchemaFromFile\n(parse column definitions)"]
    E --> F["ReadEdgesFromFile\n(add edges + attributes until #END)"]
    F --> A
    B -->|"EOF"| G["Return PNEANet"]
```

Sources: [snap-core/gio.cpp:1-167](), [snap-core/gio.h:1-16]()

### LoadPajek

**Function signature** ([snap-core/gio.h:33]()):

```
template <class PGraph>
PGraph LoadPajek(const TStr& InFNm);
```

Parses the Pajek `.PAJ`/`.NET` format. The parser skips to the `*vertices` section to read node IDs, then reads the `*arcs` (directed) or `*edges` (undirected) section for edges. Both `<source> <destination>` (one edge per line) and `<source> <dest1> <dest2> ...` (adjacency list) sub-formats are supported, distinguished by the presence of `*arcslist` or `*edgeslist` keywords ([snap-core/gio.h:173-206]()).

### LoadDyNet / LoadDyNetGraphV

These functions read the DyNetML XML format (used by ORA Network Analysis Data). `LoadDyNet` returns the first `<network>` found; `LoadDyNetGraphV` returns all networks as a `TVec<PNGraph>`. Node identifiers in the XML are strings; they are mapped to integer IDs using a `THashSet<TStr>` ([snap-core/gio.cpp:296-346]()).

---

## Saving Graphs

### SaveEdgeList

Writes one tab-separated `<src>\t<dst>` pair per line. A comment header records the graph type, optional description, and node/edge counts. Undirected graphs note that each pair is stored only once ([snap-core/gio.h:208-221]()).

### SaveEdgeListNet

Writes a `PNEANet` in the structured format consumed by `LoadEdgeListNet`. The function calls `GetAttrNNames` and `GetAttrENames` to enumerate all attribute names, writes a `#NODES` section followed by a `#END`, then a `#EDGES` section followed by a `#END` ([snap-core/gio.cpp:269-292]()). Deleted (null) attribute values are written as `__null__`.

### SavePajek (four overloads)

All overloads write a Pajek `.NET` file. The four overloads add progressively more decoration:

1. Basic: nodes in red, edges in black ([snap-core/gio.h:223-244]())
2. `NIdColorH`: per-node color map ([snap-core/gio.h:248-270]())
3. `NIdColorH` + `NIdLabelH`: per-node color and label ([snap-core/gio.h:275-298]())
4. `NIdColorH` + `NIdLabelH` + `EIdColorH`: color and label for nodes, color for edges. Requires the graph to have the `gfMultiGraph` flag (i.e., `TNEGraph` or `TNEANet`) ([snap-core/gio.h:304-329]())

Node IDs are remapped to 1-based sequential integers required by the Pajek format, with a `TIntH NIdToIdH` hash tracking the mapping.

### SaveMatlabSparseMtx

Writes each edge as `<src>\t<dst>\t1`. For undirected graphs, both directions are written. Node IDs are remapped to 1-based indices via `TIntSet NIdSet` ([snap-core/gio.h:332-348]()).

### SaveGViz (two overloads)

Outputs a GraphViz `.DOT` file. The graph type controls whether the output header is `digraph G` or `graph G`. The first overload accepts a `TIntStrH NIdColorH` for per-node fill colors; the second accepts a `TIntStrH NIdLabelH` for custom node labels ([snap-core/gio.h:350-418]()).

---

**Summary of I/O function signatures**

```mermaid
classDiagram
    class "TSnap (gio.h)" {
        +LoadEdgeList(InFNm, SrcColId, DstColId) PGraph
        +LoadEdgeList(InFNm, SrcColId, DstColId, Separator) PGraph
        +LoadEdgeListStr(InFNm, SrcColId, DstColId) PGraph
        +LoadEdgeListStr(InFNm, SrcColId, DstColId, StrToNIdH) PGraph
        +LoadEdgeListNet(InFNm, Separator) PNEANet
        +LoadConnList(InFNm) PGraph
        +LoadConnListStr(InFNm, StrToNIdH) PGraph
        +LoadPajek(InFNm) PGraph
        +LoadDyNet(FNm) PNGraph
        +LoadDyNetGraphV(FNm) TVec~PNGraph~
        +SaveEdgeList(Graph, OutFNm, Desc)
        +SaveEdgeListNet(Graph, OutFNm, Desc)
        +SavePajek(Graph, OutFNm)
        +SavePajek(Graph, OutFNm, NIdColorH)
        +SavePajek(Graph, OutFNm, NIdColorH, NIdLabelH)
        +SavePajek(Graph, OutFNm, NIdColorH, NIdLabelH, EIdColorH)
        +SaveMatlabSparseMtx(Graph, OutFNm)
        +SaveGViz(Graph, OutFNm, Desc, NodeLabels, NIdColorH)
        +SaveGViz(Graph, OutFNm, Desc, NIdLabelH)
    }
```

Sources: [snap-core/gio.h:17-65](), [snap-core/gio.cpp:1-348]()

---

## Graph Generators

All generator functions are defined in `snap-core/ggen.h` and `snap-core/ggen.cpp` within the `TSnap` namespace. Deterministic generators are template functions that work with any `PGraph` type. Most random generators produce a specific graph type (`PUNGraph` or `PNGraph`) because their algorithms are inherently typed.

### Deterministic Generators

These produce the same graph every time for the same parameters.

| Function | Signature | Output Type | Description |
|---|---|---|---|
| `GenGrid` | `(Rows, Cols, IsDir)` | `PGraph` | 2-D grid, edges between horizontally/vertically adjacent nodes |
| `GenStar` | `(Nodes, IsDir)` | `PGraph` | Star: node 0 connects to all others |
| `GenCircle` | `(Nodes, NodeOutDeg, IsDir)` | `PGraph` | Ring: each node links to next `NodeOutDeg` nodes forward |
| `GenFull` | `(Nodes)` | `PGraph` | Complete graph, no self-loops |
| `GenTree` | `(Fanout, Levels, IsDir, ChildPointsToParent)` | `PGraph` | Regular fanout tree |
| `GenBaraHierar` | `(Levels, IsDir)` | `PGraph` | Ravasz-Barabasi deterministic scale-free (hierarchical) |

`GenGrid` computes `Rows × Cols` nodes with horizontal and vertical adjacency edges. The total node count is `Rows*Cols` and each interior node has up to 4 neighbors ([snap-core/ggen.h:65-88]()).

`GenTree` computes the exact node count as `(Fanout^(Levels+1) - 1) / (Fanout - 1)` and pre-allocates the graph accordingly ([snap-core/ggen.h:132-155]()).

### Random Generators

#### Erdős–Rényi: `GenRndGnm`

```
template <class PGraph>
PGraph GenRndGnm(Nodes, Edges, IsDir, Rnd)
```

Generates a random graph with exactly `Nodes` nodes and `Edges` edges. Edges are chosen uniformly at random; self-loops and duplicate edges are rejected and retried ([snap-core/ggen.h:217-235]()). Requires `Nodes` to be sufficient for the requested `Edges`.

#### Preferential Attachment: `GenPrefAttach`

Implements the Barabási-Albert model. Nodes are added one at a time; each new node selects `NodeOutDeg` existing neighbors proportionally to their current degree (stored in a flat array `NIdV` for O(1) sampling) ([snap-core/ggen.cpp:313-336]()). Returns `PUNGraph`.

#### Small World: `GenSmallWorld`

Implements the Watts-Strogatz model. Starts with a ring lattice where each node connects to `NodeOutDeg` forward neighbors. Each edge is independently rewired with probability `RewireProb` to a uniformly random target ([snap-core/ggen.cpp:415-443]()). Returns `PUNGraph`.

#### Forest Fire: `GenForestFire`

Delegates to `TForestFire::GenGraph(Nodes, FwdProb, BckProb)` ([snap-core/ggen.cpp:445-447]()). Returns `PNGraph`. The forward and backward burning probabilities control the degree distribution and densification exponent.

#### R-MAT: `GenRMat`

Generates a directed scale-free graph using recursive descent into a 2×2 probability matrix `[A, B; C, 1-(A+B+C)]`. Each edge is placed by recursively partitioning the adjacency matrix, using perturbed per-level probabilities stored in `sumA`, `sumAB`, `sumAC`, `sumABC` vectors of length 128 ([snap-core/ggen.cpp:481-543]()). Returns `PNGraph`.

`GenRMatEpinions()` is a convenience wrapper that calls `GenRMat(75888, 508837, 0.550, 0.228, 0.212)` to reproduce the Epinions social network topology ([snap-core/ggen.cpp:550-552]()).

#### Degree-Sequence Generators

| Function | Returns | Description |
|---|---|---|
| `GenDegSeq(DegSeqV, Rnd)` | `PUNGraph` | Exact degree sequence; `DegSeqV` must be sorted descending. Breaks/reconnects edges when duplicates occur |
| `GenConfModel(DegSeqV, Rnd)` | `PUNGraph` | Configuration model: fast but only approximates the degree sequence; discards self-loops and multi-edges |
| `GenConfModel(G)` | `PUNGraph` | Extracts degree sequence from existing graph `G`, then calls `GenConfModel(DegSeqV)` |
| `GenRndDegK(Nodes, NodeDeg, NSwitch, Rnd)` | `PUNGraph` | Regular random graph: builds a k-regular graph via `GenDegSeq` then randomizes with `GenRewire` |
| `GenRndPowerLaw(Nodes, PowerExp, ConfModel, Rnd)` | `PUNGraph` | Power-law degree distribution; uses either the configuration model (fast) or exact degree sequence + rewire (slow) |

#### Additional Generators

| Function | Returns | Description |
|---|---|---|
| `GenRndBipart(LeftNodes, RightNodes, Edges, Rnd)` | `PBPGraph` | Random bipartite graph |
| `GenGeoPrefAttach(Nodes, OutDeg, Beta, Rnd)` | `PUNGraph` | Geometric preferential attachment (Flexman-Frieze-Vera) |
| `GenCopyModel(Nodes, Beta, Rnd)` | `PNGraph` | Copying model; power-law exponent is `-1/(1-Beta)` |

### Edge Rewiring: `GenRewire`

Three overloads for `PUNGraph`, `PNGraph`, and `PBPGraph`. Keeps the degree sequence of the input graph exactly intact but randomizes which pairs of nodes are connected. The algorithm performs `2 × Edges × NSwitch` attempted edge swaps; each swap picks two edges `(u1,v1)` and `(u2,v2)` and reconnects them as `(u1,v2)` and `(u2,v1)` if neither new edge already exists and neither is a self-loop ([snap-core/ggen.cpp:168-307]()). A time limit of 2 hours is enforced.

---

**Generator taxonomy diagram**

```mermaid
flowchart TD
    subgraph "Deterministic (ggen.h)"
        GenGrid["GenGrid(Rows,Cols)"]
        GenStar["GenStar(Nodes)"]
        GenCircle["GenCircle(Nodes,NodeOutDeg)"]
        GenFull["GenFull(Nodes)"]
        GenTree["GenTree(Fanout,Levels)"]
        GenBaraHierar["GenBaraHierar(Levels)"]
    end
    subgraph "Random (ggen.cpp)"
        GenRndGnm["GenRndGnm(Nodes,Edges)"]
        GenPrefAttach["GenPrefAttach(Nodes,NodeOutDeg)"]
        GenSmallWorld["GenSmallWorld(Nodes,NodeOutDeg,RewireProb)"]
        GenForestFire["GenForestFire(Nodes,FwdProb,BckProb)"]
        GenRMat["GenRMat(Nodes,Edges,A,B,C)"]
        GenDegSeq["GenDegSeq(DegSeqV)"]
        GenConfModel["GenConfModel(DegSeqV)"]
        GenRndPowerLaw["GenRndPowerLaw(Nodes,PowerExp)"]
        GenRndBipart["GenRndBipart(L,R,Edges)"]
        GenCopyModel["GenCopyModel(Nodes,Beta)"]
        GenGeoPrefAttach["GenGeoPrefAttach(Nodes,OutDeg,Beta)"]
    end
    subgraph "Rewiring (ggen.cpp)"
        GenRewire_UN["GenRewire(PUNGraph)"]
        GenRewire_N["GenRewire(PNGraph)"]
        GenRewire_BP["GenRewire(PBPGraph)"]
    end
    GenDegSeq -->|"used by"| GenRndDegK["GenRndDegK"]
    GenConfModel -->|"used by"| GenRndPowerLaw
    GenRewire_UN -->|"used by"| GenRndDegK
    GenRewire_UN -->|"used by"| GenRndPowerLaw
```

Sources: [snap-core/ggen.h:1-267](), [snap-core/ggen.cpp:1-554]()

---

## Template Compatibility

Most I/O and generator functions are C++ function templates parameterized on the graph pointer type. The template parameter must satisfy the SNAP `PGraph` concept: the pointed-to type must expose `AddNode`, `AddEdge`, `IsNode`, `BegNI`/`EndNI`, `BegEI`/`EndEI`, `HasFlag`, and `Defrag`.

`LoadEdgeListNet` and `SaveEdgeListNet` are non-template: they always operate on `PNEANet` because the attributed format requires typed attribute storage.

```mermaid
flowchart LR
    PUNGraph["PUNGraph\n(TUNGraph*)"] -->|"compatible"| GenFunctions["Template\nGen/Load/Save\nfunctions"]
    PNGraph["PNGraph\n(TNGraph*)"] -->|"compatible"| GenFunctions
    PNEGraph["PNEGraph\n(TNEGraph*)"] -->|"compatible"| GenFunctions
    PNEANet["PNEANet\n(TNEANet*)"] -->|"compatible"| GenFunctions
    PNEANet -->|"required"| AttrFunctions["LoadEdgeListNet\nSaveEdgeListNet"]
    PBPGraph["PBPGraph\n(TBPGraph*)"] -->|"bipartite-only"| GenRndBipart2["GenRndBipart\nGenRewire(BP)"]
```

Sources: [snap-core/gio.h:1-66](), [snap-core/ggen.h:1-51]()

---

## Usage Notes

- All load functions skip comment lines beginning with `#`.
- `LoadEdgeList` and similar functions auto-add nodes when first encountered on an edge line; there is no need to pre-declare nodes.
- For `GenDegSeq`, the input `TIntV DegSeqV` **must be sorted in descending order** or the function will assert-fail ([snap-core/ggen.cpp:68]()).
- `GenRMat` requires `A + B + C < 1.0`; the fourth probability `D = 1 - (A+B+C)` is computed implicitly.
- The random generators accept a `TRnd& Rnd` parameter (defaulting to `TInt::Rnd`) for reproducible results; set the seed with `TInt::Rnd.PutSeed(seed)` before calling.
- See [tutorials/demo-ggen.cpp:1-334]() for runnable examples of every generator.

---

