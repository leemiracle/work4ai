<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Credits.txt](Credits.txt)
- [ReadMe.txt](ReadMe.txt)
- [Release.txt](Release.txt)
- [contrib/ReadMe.txt](contrib/ReadMe.txt)
- [examples/Makefile](examples/Makefile)
- [examples/ReadMe.txt](examples/ReadMe.txt)
- [examples/localmotifcluster/C-elegans-frontal.txt](examples/localmotifcluster/C-elegans-frontal.txt)
- [examples/localmotifcluster/Makefile](examples/localmotifcluster/Makefile)
- [examples/localmotifcluster/Makefile.ex](examples/localmotifcluster/Makefile.ex)
- [examples/localmotifcluster/ReadMe.txt](examples/localmotifcluster/ReadMe.txt)
- [examples/localmotifcluster/localmotifclustermain.cpp](examples/localmotifcluster/localmotifclustermain.cpp)
- [examples/localmotifcluster/localmotifclustermain.vcxproj](examples/localmotifcluster/localmotifclustermain.vcxproj)
- [examples/localmotifcluster/stdafx.cpp](examples/localmotifcluster/stdafx.cpp)
- [examples/localmotifcluster/stdafx.h](examples/localmotifcluster/stdafx.h)
- [glib-core/doc/ds.h.txt](glib-core/doc/ds.h.txt)
- [glib-core/doc/ss.h.txt](glib-core/doc/ss.h.txt)
- [glib-core/ds.h](glib-core/ds.h)
- [glib-core/fl.cpp](glib-core/fl.cpp)
- [glib-core/fl.h](glib-core/fl.h)
- [glib-core/hash.cpp](glib-core/hash.cpp)
- [glib-core/hash.h](glib-core/hash.h)
- [glib-core/ss.cpp](glib-core/ss.cpp)
- [glib-core/ss.h](glib-core/ss.h)
- [snap-adv/mag.cpp](snap-adv/mag.cpp)
- [snap-core/Snap.cpp](snap-core/Snap.cpp)
- [snap-core/Snap.h](snap-core/Snap.h)
- [snap-core/conv.cpp](snap-core/conv.cpp)
- [snap-core/conv.h](snap-core/conv.h)
- [snap-core/doc/ghash.h.txt](snap-core/doc/ghash.h.txt)
- [snap-core/doc/graph.h.txt](snap-core/doc/graph.h.txt)
- [snap-core/doc/network.h.txt](snap-core/doc/network.h.txt)
- [snap-core/ghash.cpp](snap-core/ghash.cpp)
- [snap-core/ghash.h](snap-core/ghash.h)
- [snap-core/graph.cpp](snap-core/graph.cpp)
- [snap-core/graph.h](snap-core/graph.h)
- [snap-core/mmnet.cpp](snap-core/mmnet.cpp)
- [snap-core/mmnet.h](snap-core/mmnet.h)
- [snap-core/network.cpp](snap-core/network.cpp)
- [snap-core/network.h](snap-core/network.h)
- [snap-core/table.cpp](snap-core/table.cpp)
- [snap-core/table.h](snap-core/table.h)
- [test/test-TNEANet.cpp](test/test-TNEANet.cpp)
- [test/test-shmio.cpp](test/test-shmio.cpp)
- [tutorials/demo-topology-benchmark.cpp](tutorials/demo-topology-benchmark.cpp)

</details>



This page introduces SNAP (Stanford Network Analysis Platform): what it is, the major subsystems it provides, the principal C++ types exposed by each subsystem, and how the documentation is organized. For detailed treatment of any individual system, follow the links throughout this page to the relevant sub-pages.

---

## What is SNAP?

SNAP is a C++ library for large-scale graph and network analysis. It provides:

- Memory-efficient graph data structures for undirected, directed, and attributed graphs.
- A template-based algorithm library that operates on any compatible graph type.
- A relational table abstraction (`TTable`) for loading and transforming data before converting it into graphs.
- Advanced algorithms (community detection, temporal motifs, node embeddings, hypergraph analysis) in an optional extension layer.
- A foundational utility library (`glib-core`) supplying containers, I/O, math, and system utilities used throughout.

The single entry-point header for snap-core is [snap-core/Snap.h](), which transitively includes every subsystem.

---

## Repository Structure

For a detailed breakdown of the directory layout and inter-directory dependencies, see [Repository Structure](#1.1). The summary below is sufficient for orientation.

**Repository layout — concept to path mapping:**

```mermaid
graph TD
    GlibCore["glib-core/\n(foundation containers, I/O, math)"]
    SnapCore["snap-core/\n(graph types, algorithms, table, I/O)"]
    SnapAdv["snap-adv/\n(advanced algorithms)"]
    SnapExp["snap-exp/\n(experimental features)"]
    Examples["examples/\n(standalone applications)"]
    Tutorials["tutorials/\n(tutorial programs)"]
    Tests["test/\n(unit tests via gtest)"]

    SnapCore --> GlibCore
    SnapAdv --> SnapCore
    SnapExp --> SnapCore
    Examples --> SnapAdv
    Examples --> SnapCore
    Tutorials --> SnapCore
    Tests --> SnapCore
```

Sources: [snap-core/Snap.h](), [snap-core/Snap.cpp](), [examples/Makefile]()

---

## Major Subsystems

### 1 — Foundation Libraries (`glib-core`)

`glib-core` provides the primitive building blocks used throughout all of SNAP. It is not graph-specific.

| Module | Key Types | See |
|--------|-----------|-----|
| Containers | `TVec`, `THash`, `THashMP`, `TVecPool` | [Core Data Structures](#9.1) |
| Strings & Memory | `TStr`, `TChA`, `TMem`, `TRnd` | [Strings, Memory, and Random Numbers](#9.2) |
| Math & Statistics | `TMath`, `TSpecFunc`, `TMom`, `TLinReg`, `TSvd` | [Mathematical and Statistical Utilities](#9.3) |
| File I/O | `TSIn`, `TSOut`, `TSsParser`, `TZipIn`, `TZipOut` | [File I/O, Parsing, and Compression](#9.4) |
| Plotting | `TGnuPlot`, `TGUtil` | [Plotting with Gnuplot](#9.5) |
| System | `TTm`, `TTmProfiler`, `TUniCodec`, `TJsonVal` | [System Utilities](#9.6) |
| Linear Algebra | `TFltVV`, `TFltV`, `TIntFltKdV` | [Linear Algebra](#9.7) |

Sources: [glib-core/ds.h](), [glib-core/hash.h](), [glib-core/fl.h](), [glib-core/ss.h]()

---

### 2 — Core Graph Data Structures (`snap-core`)

All graph types are defined in [snap-core/graph.h](), [snap-core/network.h](), and [snap-core/mmnet.h](). Each type is wrapped in a reference-counted smart pointer (`TPt<T>`, aliased as `PUNGraph`, `PNGraph`, etc.) so graphs are always heap-allocated and passed by pointer.

**Graph type hierarchy — concept to class mapping:**

```mermaid
graph TD
    UndirectedSimple["Undirected simple graph"] --> TUNGraph["TUNGraph\ngraph.h"]
    DirectedSimple["Directed simple graph"] --> TNGraph["TNGraph\ngraph.h"]
    DirectedMulti["Directed multigraph"] --> TNEGraph["TNEGraph\ngraph.h"]
    AttributedNetwork["Directed multigraph\nwith typed attributes"] --> TNEANet["TNEANet\nnetwork.h"]
    MultimodalNetwork["Multimodal network\n(multiple node/edge types)"] --> TMMNet["TMMNet\nmmnet.h"]
    TMMNet --> TModeNet["TModeNet\nmmnet.h\n(node set per mode)"]
    TMMNet --> TCrossNet["TCrossNet\nmmnet.h\n(edge set per type)"]
    ParallelDirected["Parallel directed graph\n(OpenMP)"] --> TNGraphMP["TNGraphMP\ngraphmp.h"]
    ParallelAttributed["Parallel attributed network\n(OpenMP)"] --> TNEANetMP["TNEANetMP\nnetworkmp.h"]
```

Sources: [snap-core/graph.h:1-26](), [snap-core/network.h:1-20](), [snap-core/mmnet.h:1-20]()

Quick selection guide:

| Use case | Type | Pointer alias |
|----------|------|---------------|
| Undirected, no parallel edges | `TUNGraph` | `PUNGraph` |
| Directed, no parallel edges | `TNGraph` | `PNGraph` |
| Directed, parallel edges allowed | `TNEGraph` | `PNEGraph` |
| Directed, parallel edges, typed node/edge attributes | `TNEANet` | `PNEANet` |
| Heterogeneous graph (multiple node/edge types) | `TMMNet` | `PMMNet` |
| Parallel workload (OpenMP) | `TNGraphMP` / `TNEANetMP` | `PNGraphMP` / `PNEANetMP` |

For detailed documentation of each type, see [Basic Graph Types](#3.1), [Attributed Networks](#3.2), [Multimodal Networks](#3.3), and [Multi-threaded Variants](#3.4).

---

### 3 — Table Data and Graph Conversion (`snap-core`)

`TTable` ([snap-core/table.h]()) is a columnar relational table used to ingest data from delimited files before converting it to graphs. Each string column is intern-pooled via a shared `TTableContext`. The conversion functions (`ToGraph`, `ToNetwork`) in [snap-core/conv.h]() translate table rows into graph edges.

**Data ingestion pipeline — class-level view:**

```mermaid
flowchart LR
    File["Delimited file\n(.tsv / .csv)"] -->|"TTable::LoadSS()"| TTable["TTable\ntable.h"]
    TTable -->|"TPredicate\ntable.h"| FilteredTable["filtered TTable"]
    TTable -->|"TSnap::ToGraph()\nconv.h"| PGraph["PUNGraph / PNGraph"]
    TTable -->|"TSnap::ToNetwork()\nconv.h"| PNEANet["PNEANet"]
    TTableContext["TTableContext\ntable.h\n(string intern pool)"] -.->|"shared"| TTable
```

Sources: [snap-core/table.h:138-207](), [snap-core/conv.h:1-60]()

See [The TTable Class](#4.1), [Predicates and Row Filtering](#4.2), and [Converting Tables to Graphs](#4.3) for details.

---

### 4 — Graph Algorithm Modules (`snap-core`)

All algorithms are free functions in the `TSnap` namespace and are parameterised on `PGraph`, so they work uniformly across compatible graph types. The algorithm files are all compiled via [snap-core/Snap.cpp]().

| Algorithm area | Header/Source | Representative functions |
|----------------|---------------|--------------------------|
| BFS / DFS / shortest path | `bfsdfs.h` | `GetBfsTree`, `GetShortPath`, `GetNodesAtHop` |
| Connected components | `cncom.h` / `cncom.cpp` | `GetWccs`, `GetSccs`, `GetMxWcc`, `IsConnected` |
| Subgraph extraction | `subgraph.h` / `subgraph.cpp` | `GetSubGraph`, `GetEgonet`, `GetGraphUnion` |
| Triads & clustering | `triad.h` / `triad.cpp` | `GetClustCf`, `GetTriads`, `GetNodeClustCf` |
| Centrality | `centr.h` / `centr.cpp` | `GetPageRank`, `GetBetweenness`, `GetHits`, `GetEigenVectorCentr` |
| General graph ops | `alg.h` / `alg.cpp` | `DelZeroDegNodes`, `MakeUnDir`, `AddSelfEdges` |
| Network flow | `flow.h` / `flow.cpp` | `GetMaxFlowIntEK`, `GetMaxFlowIntPR` |
| Community detection | `cmty.h` / `cmty.cpp` | modularity / spectral methods |
| Graph statistics | `gstat.h` / `gstat.cpp` | `TGStat` |
| Neighborhood function | `anf.h` / `anf.cpp` | `TGraphAnf` |
| Graph generators | `ggen.h` / `ggen.cpp`, `ff.cpp` | `GenRndGnm`, `GenPrefAttach`, `GenSmallWorld`, `GenForestFire` |
| Graph I/O | `gio.h` / `gio.cpp` | `LoadEdgeList`, `SaveEdgeList`, `LoadPajek` |

See [Graph Algorithms](#5) and [Graph I/O and Generation](#7) for full references.

---

### 5 — Advanced Algorithms (`snap-adv`)

`snap-adv` contains self-contained algorithm implementations not in snap-core. Each sub-directory builds separately.

| Algorithm | Key class(es) | See |
|-----------|---------------|-----|
| Affiliation Graph Model community detection | `TAGM`, `TAGMFit` | [Community Detection: AGM](#8.1) |
| Temporal motif counting | `TempMotifCounter` | [Temporal Motif Counting](#8.2) |
| Local motif clustering | `MotifCluster` | [Local Motif Clustering](#8.3) |
| Node embeddings (node2vec) | `node2vec`, `Word2Vec` | [Node Embeddings: node2vec](#8.4) |
| Hypergraph community detection | `THysgen`, `THysgenUtil` | [Hypergraph Community Detection: HySGen](#8.5) |

---

### 6 — Examples

The `examples/` directory contains standalone programs, each in its own subdirectory with its own `Makefile`. They demonstrate real use of snap-core and snap-adv. Examples built by default include `community`, `concomp`, `centrality`, `flows`, `node2vec`, `temporalmotifs`, `graphgen`, and others — see [examples/Makefile]() for the complete list.

---

## Key Design Conventions

**Smart pointers.** Every graph object lives on the heap and is accessed through `TPt<T>` (a reference-counted pointer). The type aliases `PUNGraph`, `PNGraph`, `PNEANet`, etc. are all `TPt` specialisations. Do not stack-allocate graph objects.

**Template-based algorithms.** Most `TSnap::` algorithm functions are templated on `PGraph`. They compile for any graph type that exposes the standard node/edge iterator interface (`BegNI`, `EndNI`, `BegEI`, `EndEI`, `GetNI`, `GetEI`, `AddNode`, `AddEdge`, etc.).

**Graph flags.** The compile-time trait system (`TGraphFlag`, `HasGraphFlag`) encodes whether a type is directed, supports multi-edges, stores node/edge data, and so on. Algorithms use these flags to specialise behaviour at compile time.

**Binary serialisation.** All major types support `TSIn`/`TSOut` binary streams via a `Save(TSOut&)` constructor/method pair and a `Load(TSIn&)` static factory. Shared-memory read-only loading is supported via `LoadShM(TShMIn&)`.

Sources: [snap-core/Snap.h](), [snap-core/Snap.cpp](), [snap-core/graph.h:150-170](), [snap-core/network.h:153-172](), [glib-core/ds.h:1-30]()

---

## Documentation Map

```mermaid
graph LR
    Overview["1. Overview\n(this page)"]
    Overview --> Repo["1.1 Repository Structure"]
    Overview --> Build["2. Building and Testing"]
    Overview --> GraphDS["3. Core Graph Data Structures"]
    GraphDS --> BasicTypes["3.1 TUNGraph / TNGraph / TNEGraph"]
    GraphDS --> AttrNet["3.2 TNEANet"]
    GraphDS --> Multimodal["3.3 TModeNet / TCrossNet"]
    GraphDS --> Parallel["3.4 TNGraphMP / TNEANetMP"]
    Overview --> Table["4. Table Data and Graph Conversion"]
    Table --> TTableRef["4.1 TTable"]
    Table --> Predicates["4.2 Predicates"]
    Table --> Conv["4.3 Table-to-Graph Conversion"]
    Overview --> Algs["5. Graph Algorithms"]
    Algs --> BFS["5.2 BFS / DFS"]
    Algs --> CC["5.3 Connected Components"]
    Algs --> Triad["5.4 Triads / Clustering"]
    Algs --> Centr["5.5 Centrality"]
    Algs --> Flow["5.7 Network Flow"]
    Overview --> IO["7. Graph I/O and Generation"]
    Overview --> AdvAlgs["8. Advanced Algorithms (snap-adv)"]
    Overview --> Glib["9. Foundation Libraries (glib-core)"]
```

Sources: [snap-core/Snap.h](), [snap-core/Snap.cpp:1-51]()

---

