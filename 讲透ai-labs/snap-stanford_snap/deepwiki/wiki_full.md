# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Credits.txt](Credits.txt)
- [ReadMe.txt](ReadMe.txt)
- [Release.txt](Release.txt)
- [contrib/ReadMe.txt](contrib/ReadMe.txt)
- [doxygen/Doxyfile-dev](doxygen/Doxyfile-dev)
- [doxygen/Doxyfile-user](doxygen/Doxyfile-user)
- [doxygen/Makefile](doxygen/Makefile)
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
- [examples/snap-examples.xcodeproj/project.pbxproj](examples/snap-examples.xcodeproj/project.pbxproj)
- [examples/snap-examples.xcodeproj/project.xcworkspace/contents.xcworkspacedata](examples/snap-examples.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [snap-core/Snap.cpp](snap-core/Snap.cpp)
- [snap-core/Snap.h](snap-core/Snap.h)
- [snap-core/doc/Snap.h.txt](snap-core/doc/Snap.h.txt)
- [snap-core/doc/graphmp.h.txt](snap-core/doc/graphmp.h.txt)
- [snap-core/doc/networkmp.h.txt](snap-core/doc/networkmp.h.txt)
- [snap-exp/mmgraph-exp.cpp](snap-exp/mmgraph-exp.cpp)
- [snap-exp/mmgraph-exp.h](snap-exp/mmgraph-exp.h)
- [test/snap-test.xcodeproj/project.pbxproj](test/snap-test.xcodeproj/project.pbxproj)
- [test/test-file.cpp](test/test-file.cpp)

</details>



This page describes the top-level layout of the SNAP repository and the role each directory plays. It covers how the directories depend on one another at a build level. For detailed documentation of the content within each directory, see the relevant subsection pages: foundation libraries are covered in [9](#9), core graph types in [3](#3), algorithms in [5](#5), and advanced algorithms in [8](#8).

---

## Directory Overview

The repository is split into seven primary source directories and several support directories.

| Directory | Purpose |
|-----------|---------|
| `glib-core` | Foundation utility library: containers, strings, I/O, math, serialization |
| `snap-core` | Core graph data structures, algorithms, generators, and I/O |
| `snap-adv` | Advanced algorithms not in the core (community detection, node2vec, etc.) |
| `snap-exp` | Experimental or in-development components |
| `examples` | Standalone application programs demonstrating SNAP functionality |
| `tutorials` | Short programs demonstrating individual classes |
| `test` | Unit test suite (requires Google Test) |
| `doxygen` | Configuration and scripts for generating API reference manuals |
| `contrib` | Third-party contributions from outside institutions |

Sources: [ReadMe.txt:12-33](), [contrib/ReadMe.txt:1-10]()

---

## Dependency Graph

The directories form a strict dependency hierarchy. Arrows indicate "depends on".

**Diagram: Directory dependency hierarchy**

```mermaid
graph TD
    A["glib-core"]
    B["snap-core"]
    C["snap-adv"]
    D["snap-exp"]
    E["examples"]
    F["tutorials"]
    G["test"]

    A --> B
    B --> C
    A --> C
    B --> D
    A --> D
    C --> E
    B --> E
    A --> E
    B --> F
    A --> F
    B --> G
    A --> G
```

Sources: [examples/localmotifcluster/localmotifclustermain.vcxproj:67-79](), [ReadMe.txt:12-33]()

---

## `glib-core`

`glib-core` is an STL-like utility library originally developed at the Jozef Stefan Institute. It is a prerequisite for everything else in the repository. Nothing in `glib-core` depends on any other SNAP directory.

Key modules (each as a `.h`/`.cpp` pair):

| File | Content |
|------|---------|
| `ds.h` | `TVec`, `TVecPool` dynamic arrays; `THash`, `THashMP` hash tables |
| `dt.h` | Primitive types: `TInt`, `TFlt`, `TStr`, `TChA`, `TMem`, `TRnd` |
| `linalg.h` | Dense/sparse matrix and vector operations, SVD |
| `ss.h` | `TSsParser`, `TSsParserMP` — delimited-file parsers |
| `fl.h` / `zipfl.h` | `TSIn`/`TSOut` stream abstractions; `TZipIn`/`TZipOut` compressed I/O |
| `gnuplot.h` | `TGnuPlot` plotting interface |
| `tm.h` | `TSecTm`, `TTm` time utilities |
| `unicode.h` | `TUniCodec` UTF-8/UTF-16 encoding |
| `json.h` | `TJsonVal` JSON parsing |
| `os.h` | `TSysProc`, `TSysTm` OS interaction |

Sources: [ReadMe.txt:27-29](), [snap-core/Snap.h:9-11]()

---

## `snap-core`

`snap-core` is the primary library. It includes the graph data structures, all standard algorithms, graph generators, and I/O routines.

The single header `snap-core/Snap.h` is the canonical include for downstream code. It pulls in all of `snap-core` in a defined order:

**Diagram: `Snap.h` include structure (code-level)**

```mermaid
graph TD
    SnapH["snap-core/Snap.h"]

    subgraph "Foundation"
        base_h["base.h"]
        gnuplot_h["gnuplot.h"]
        linalg_h["linalg.h"]
        gbase_h["gbase.h"]
        util_h["util.h"]
        attr_h["attr.h"]
    end

    subgraph "Graph_Data_Structures"
        graph_h["graph.h (TUNGraph, TNGraph, TNEGraph)"]
        graphmp_h["graphmp.h (TNGraphMP)"]
        network_h["network.h (TNodeNet, TNodeEDatNet, TNodeEdgeNet)"]
        networkmp_h["networkmp.h (TNEANetMP)"]
        bignet_h["bignet.h (TBigNet)"]
        timenet_h["timenet.h"]
        mmnet_h["mmnet.h (TMMNet, TModeNet, TCrossNet)"]
    end

    subgraph "Table"
        table_h["table.h (TTable, TTableContext)"]
        conv_h["conv.h (ToGraph, ToNetwork)"]
    end

    subgraph "Algorithms"
        subgraph_h["subgraph.h"]
        anf_h["anf.h"]
        bfsdfs_h["bfsdfs.h"]
        cncom_h["cncom.h"]
        kcore_h["kcore.h"]
        alg_h["alg.h"]
        triad_h["triad.h"]
        centr_h["centr.h"]
        cmty_h["cmty.h"]
        flow_h["flow.h"]
    end

    subgraph "Generators_and_IO"
        ggen_h["ggen.h"]
        ff_h["ff.h"]
        gio_h["gio.h"]
        gviz_h["gviz.h"]
        statplot_h["statplot.h"]
    end

    SnapH --> base_h
    SnapH --> gnuplot_h
    SnapH --> linalg_h
    SnapH --> gbase_h
    SnapH --> util_h
    SnapH --> attr_h
    SnapH --> graph_h
    SnapH --> graphmp_h
    SnapH --> network_h
    SnapH --> networkmp_h
    SnapH --> bignet_h
    SnapH --> timenet_h
    SnapH --> mmnet_h
    SnapH --> table_h
    SnapH --> conv_h
    SnapH --> subgraph_h
    SnapH --> anf_h
    SnapH --> bfsdfs_h
    SnapH --> cncom_h
    SnapH --> kcore_h
    SnapH --> alg_h
    SnapH --> triad_h
    SnapH --> centr_h
    SnapH --> cmty_h
    SnapH --> flow_h
    SnapH --> ggen_h
    SnapH --> ff_h
    SnapH --> gio_h
    SnapH --> gviz_h
    SnapH --> statplot_h
```

Sources: [snap-core/Snap.h:1-58]()

The companion file `snap-core/Snap.cpp` uses `#include` directives to compile all implementation files into a single translation unit, producing the `Snap.o` object file that examples link against.

Sources: [snap-core/Snap.cpp:1-51]()

### Key source files in `snap-core`

| File | Classes / Functions |
|------|---------------------|
| `graph.h` / `graph.cpp` | `TUNGraph`, `TNGraph`, `TNEGraph` |
| `graphmp.h` / `graphmp.cpp` | `TNGraphMP`, `TUNGraphMP` (OpenMP variants) |
| `network.h` / `network.cpp` | `TNodeNet`, `TNodeEDatNet`, `TNodeEdgeNet`, `TNEANet` |
| `networkmp.h` / `networkmp.cpp` | `TNEANetMP` |
| `mmnet.h` / `mmnet.cpp` | `TMMNet`, `TModeNet`, `TCrossNet` |
| `table.h` / `table.cpp` | `TTable`, `TTableContext`, `TTableRow` |
| `conv.h` / `conv.cpp` | `ToGraph`, `ToNetwork` conversion functions |
| `alg.h` / `alg.cpp` | Degree utilities, `MakeUnDir`, `DelNodes`, `DelZeroDegNodes` |
| `bfsdfs.h` | `GetBfsTree`, `GetShortPath`, `GetNodesAtHop` |
| `cncom.h` / `cncom.cpp` | `GetWccs`, `GetSccs`, `GetMxWcc`, `IsConnected` |
| `centr.h` / `centr.cpp` | `GetPageRank`, `GetBetweennessCentr`, `GetEigenVectorCentr`, `GetHits` |
| `triad.h` / `triad.cpp` | `GetClustCf`, `GetTriads`, `GetNodeTriads` |
| `cmty.h` / `cmty.cpp` | `CommunityCNM`, `CommunityGirvanNewman` |
| `flow.h` / `flow.cpp` | `GetMaxFlowIntEK`, `GetMaxFlowIntPR` |
| `subgraph.h` / `subgraph.cpp` | `GetSubGraph`, `GetEgonet`, `GetEgonetAttr` |
| `ggen.h` / `ggen.cpp` | `GenRndGnm`, `GenPrefAttach`, `GenSmallWorld`, `GenRMat` |
| `ff.h` / `ff.cpp` | `GenForestFire` |
| `gio.h` / `gio.cpp` | `LoadEdgeList`, `SaveEdgeList`, `LoadPajek`, `LoadDyNet` |
| `gstat.h` / `gstat.cpp` | `TGStat`, `TGraphAnf` |
| `anf.h` / `anf.cpp` | `GetGraphAnf`, approximate diameter |
| `attr.h` / `attr.cpp` | `TAttr` sparse attribute store |

Sources: [snap-core/Snap.h:1-58](), [snap-core/Snap.cpp:1-51](), [ReadMe.txt:227-275]()

---

## `snap-adv`

`snap-adv` contains advanced algorithm implementations that are not part of the core library but are required by several example applications. It depends on both `glib-core` and `snap-core`.

| File | Class / Algorithm |
|------|-------------------|
| `agm.h` / `agm.cpp` | `TAGM` — Affiliation Graph Model |
| `agmfit.h` / `agmfit.cpp` | `TAGMFit` — community detection via MLE |
| `biasedrandomwalk.h` / `.cpp` | Biased random walk for node2vec |
| `word2vec.h` / `.cpp` | Skip-gram word2vec training |
| `n2v.h` / `n2v.cpp` | node2vec orchestration |
| `kronecker.h` / `.cpp` | Kronecker graph generator, KronFit |
| `cliques.h` / `.cpp` | Maximal clique detection, clique percolation |
| `motifcluster.h` / `.cpp` | Motif-based spectral clustering (requires ARPACK) |
| `localmotifcluster.h` / `.cpp` | MAPPR local motif clustering |
| `temporalmotifs.h` / `.cpp` | `TempMotifCounter` temporal motif counting |
| `hysgen.h` / `.cpp` | `THysgen` hypergraph community detection |
| `ncp.h` / `.cpp` | Network Community Profile |
| `rolx.h` / `.cpp` | Node role detection |
| `mag.h` / `.cpp` | Multiplicative Attribute Graph |

Sources: [ReadMe.txt:276-289](), [examples/localmotifcluster/Makefile.ex:6-7]()

---

## `snap-exp`

`snap-exp` holds experimental or domain-specific code that is still under development or has limited applicability. It is not compiled by default with the standard build. It depends on `snap-core` and `glib-core`.

Notable files include:

| File | Content |
|------|---------|
| `mmgraph-exp.h` / `.cpp` | Experimental `TMNet` multimodal graph with `TSVNode`, `TMVNode`, `TCVNode` node variants |
| `arxiv.h` | Arxiv dataset parsing |
| `dblp.h` | DBLP XML dump parser |
| `signnet.h` | Signed-edge networks |
| `sir.h` | SIR epidemic model |
| `wikinet.h` | Wikipedia-based networks |

Sources: [ReadMe.txt:291-304](), [snap-exp/mmgraph-exp.h:1-116]()

---

## `examples`

`examples` contains standalone C++ programs, each in its own subdirectory with its own `Makefile`. They are the primary demonstration of SNAP capabilities. Each example links against `Snap.o` (compiled from `snap-core`) and often includes headers from `snap-adv`.

The top-level `examples/Makefile` dispatches to each subdirectory:

```
$(MAKE) -C agmfit
$(MAKE) -C node2vec
$(MAKE) -C temporalmotifs
...
```

**Diagram: Example applications and primary snap-core/snap-adv dependencies**

```mermaid
graph LR
    subgraph "snap-adv"
        agm_h["agm.h / agmfit.h"]
        n2v_h["n2v.h"]
        temporal_h["temporalmotifs.h"]
        kronecker_h["kronecker.h"]
        motifcluster_h["localmotifcluster.h"]
        hysgen_h["hysgen.h"]
        rolx_h["rolx.h"]
    end

    subgraph "snap-core"
        Snap_h["Snap.h"]
    end

    subgraph "examples"
        agmfit_ex["agmfit/"]
        agmgen_ex["agmgen/"]
        node2vec_ex["node2vec/"]
        temporal_ex["temporalmotifs/"]
        kronfit_ex["kronfit/"]
        localmotif_ex["localmotifcluster/"]
        hysgen_ex["hysgen/"]
        community_ex["community/"]
        centrality_ex["centrality/"]
        flows_ex["flows/"]
        rolx_ex["rolx/"]
    end

    agmfit_ex --> agm_h
    agmgen_ex --> agm_h
    node2vec_ex --> n2v_h
    temporal_ex --> temporal_h
    kronfit_ex --> kronecker_h
    localmotif_ex --> motifcluster_h
    hysgen_ex --> hysgen_h
    rolx_ex --> rolx_h

    agmfit_ex --> Snap_h
    node2vec_ex --> Snap_h
    community_ex --> Snap_h
    centrality_ex --> Snap_h
    flows_ex --> Snap_h
```

Sources: [examples/Makefile:1-49](), [ReadMe.txt:64-165]()

The full list of examples built by default: `agmfit`, `agmgen`, `bigclam`, `cascadegen`, `cascades`, `centrality`, `cesna`, `circles`, `cliques`, `coda`, `community`, `concomp`, `flows`, `forestfire`, `graphgen`, `graphhash`, `hysgen`, `infopath`, `kcores`, `knnjaccardsim`, `kronem`, `kronfit`, `krongen`, `localmotifcluster`, `lshtest`, `magfit`, `maggen`, `mkdatasets`, `motifs`, `ncpplot`, `netevol`, `netinf`, `netstat`, `node2vec`, `randwalk`, `rolx`, `temporalmotifs`, `testgraph`. Note: `motifcluster` is excluded from the default build because it requires ARPACK.

Sources: [examples/Makefile:7-49]()

---

## `tutorials`

`tutorials` contains short, focused C++ programs that each demonstrate a single class or a narrow set of functionality. They are compiled separately via `cd tutorials; make all`. They follow the same include pattern as examples (include `Snap.h`, link `Snap.o`) but contain no production logic.

---

## `test`

`test` contains Google Test–based unit tests. Each test file is named after the class or module it tests:

- `test-TUNGraph.cpp`, `test-TNGraph.cpp`, `test-TNEGraph.cpp`
- `test-alg.cpp`, `test-bfsdfs.cpp`, `test-cncom.cpp`, `test-ggen.cpp`, `test-gio.cpp`
- `test-THash.cpp`, `test-THashSet.cpp`, `test-TStrPool.cpp`, `test-TSysTm.cpp`
- `test-subgraph.cpp`, `test-gviz.cpp`

Running `cd test; make run` compiles and executes all tests. For build system details and compiler flags see [2](#2).

Sources: [ReadMe.txt:215-219](), [.gitignore:51-52]()

---

## `doxygen`

`doxygen` holds two Doxyfile configurations and a Python helper script `doxyblock.py`:

| File | Purpose |
|------|---------|
| `Doxyfile-user` | Generates a user-facing reference manual (no internal class details) |
| `Doxyfile-dev` | Generates a developer reference (includes call graphs, collaboration diagrams, internal members) |
| `Makefile` | Runs `doxygen` on preprocessed copies of `glib-core`, `snap-core`, and `snap-adv` |
| `doxyblock.py` | Preprocesses source files to inject doxygen comment blocks before generation |

Running `cd doxygen; make all` generates both `snapdoc-user` and `snapdoc-dev` output directories.

Sources: [doxygen/Makefile:1-59](), [ReadMe.txt:199-201]()

---

## `contrib`

`contrib` contains contributions from external institutions. Each contribution lives in a subdirectory named `<institution>-<project>`. Contributions include their own `Makefile` and `ReadMe.txt`. They are not built as part of the default top-level build.

Sources: [contrib/ReadMe.txt:1-24]()

---

## How `Snap.o` Is Built and Used

Every example and tutorial follows the same two-step pattern:

1. Compile `snap-core/Snap.cpp` (which `#include`s all `.cpp` files in `snap-core`) into a single precompiled object `Snap.o`.
2. Compile the application's own `.cpp` file and link against `Snap.o`.

The include path for any application that uses `snap-adv` additionally adds `../../snap-adv` and `../../glib-core`:

```
IncludePath: ..\..\glib-core;..\..\snap-core;..\..\snap-adv
```

Sources: [snap-core/Snap.cpp:1-51](), [examples/localmotifcluster/localmotifclustermain.vcxproj:67-79]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Credits.txt](Credits.txt)
- [Makefile](Makefile)
- [Makefile.config](Makefile.config)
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
- [examples/snap-examples.xcodeproj/project.pbxproj](examples/snap-examples.xcodeproj/project.pbxproj)
- [examples/snap-examples.xcodeproj/project.xcworkspace/contents.xcworkspacedata](examples/snap-examples.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [test/Makefile](test/Makefile)
- [test/snap-test.xcodeproj/project.pbxproj](test/snap-test.xcodeproj/project.pbxproj)
- [test/test-file.cpp](test/test-file.cpp)
- [tutorials/Makefile](tutorials/Makefile)

</details>



This page explains how to compile SNAP on Linux, macOS, and Windows; describes the Makefile structure and platform-specific compiler flags; covers OpenMP handling; and explains how to run the unit test suite. For an overview of what each source directory contains, see [Repository Structure](#1.1).

---

## Prerequisites

| Dependency | Purpose | Required |
|---|---|---|
| `g++` (GCC) | C++ compiler | Yes (Linux, macOS with GCC, Cygwin) |
| Microsoft Visual Studio 2019+ | C++ compiler | Yes (Windows native) |
| Google Test (`libgtest`) | Unit test framework | Only for `test/` |
| GnuPlot | Plot generation | Some examples only |
| GraphViz | Graph visualization | Some examples only |
| ARPACK | Sparse eigenvalue routines | `motifcluster` only |

---

## Build System Architecture

All Makefiles in the repository include `Makefile.config` to share a common set of variables and compiler flags. The central library artifact is `snap-core/Snap.o`, a single compiled object file that every executable links against.

**Build dependency diagram:**

```mermaid
graph TD
    MC["Makefile.config"]
    SCMK["snap-core/Makefile"]
    TMAIN["Makefile (root)"]
    EXMK["examples/Makefile"]
    TUTMK["tutorials/Makefile"]
    TESTMK["test/Makefile"]
    SNAPO["snap-core/Snap.o"]
    EXE["example binaries\n(Release/)"]
    TUTBIN["tutorial binaries"]
    TESTBIN["test/run-all-tests"]

    MC --> SCMK
    MC --> EXMK
    MC --> TUTMK
    MC --> TESTMK
    SCMK --> SNAPO
    SNAPO --> EXE
    SNAPO --> TUTBIN
    SNAPO --> TESTBIN
    TMAIN --> SCMK
    TMAIN --> EXMK
    EXMK --> EXE
    TUTMK --> TUTBIN
    TESTMK --> TESTBIN
```

Sources: [Makefile:1-20](), [test/Makefile:1-76](), [tutorials/Makefile:1-36](), [examples/Makefile:1-106]()

---

## Global Configuration: `Makefile.config`

[Makefile.config:1-74]() is the single source of truth for all compiler flags and directory paths.

### Directory Variables

| Variable | Value | Resolved Path (from subdirectory) |
|---|---|---|
| `GLIB` | `glib-core` | — |
| `SNAP` | `snap-core` | — |
| `GLIBADV` | `glib-adv` | — |
| `SNAPADV` | `snap-adv` | — |
| `SNAPEXP` | `snap-exp` | — |
| `CGLIB` | `../$(GLIB)` | Used from `test/`, `tutorials/` |
| `CSNAP` | `../$(SNAP)` | Used from `test/`, `tutorials/` |
| `EXGLIB` | `../../$(GLIB)` | Used from `examples/*/` |
| `EXSNAP` | `../../$(SNAP)` | Used from `examples/*/` |

---

## Platform-Specific Compiler Flags

Platform is detected at build time via `$(shell uname)` in `Makefile.config`.

```mermaid
flowchart TD
    UNAME["uname result"]
    LINUX["Linux"]
    DARWIN["Darwin (macOS)"]
    CYGWIN["Cygwin"]

    UNAME --> LINUX
    UNAME --> DARWIN
    UNAME --> CYGWIN

    LINUX --> L1["-std=c++98 -Wall"]
    LINUX --> L2["-O3 -DNDEBUG -fopenmp"]
    LINUX --> L3["LIBS += -lrt"]
    LINUX --> L4["CXXOPENMP = (empty, OMP already in CXXFLAGS)"]

    DARWIN --> D_CHECK["detect clang vs GCC\nvia g++ -v | grep clang"]
    D_CHECK --> D_CLANG["LLVM or clang"]
    D_CHECK --> D_GCC["other (GCC)"]
    D_CLANG --> D1["-std=c++98 -Wall -Wno-unknown-pragmas"]
    D_CLANG --> D2["-O3 -DNDEBUG -DNOMP"]
    D_CLANG --> D3["CXXOPENMP = (empty)"]
    D_GCC --> D4["-std=c++98 -Wall -Wno-unknown-pragmas"]
    D_GCC --> D5["-O3 -DNDEBUG -fopenmp"]

    CYGWIN --> C1["-Wall -D__STDC_LIMIT_MACROS"]
    CYGWIN --> C2["-O3 -DNDEBUG"]
    CYGWIN --> C3["CXXOPENMP = -fopenmp"]
    CYGWIN --> C4["LDFLAGS += -fopenmp"]
```

Sources: [Makefile.config:22-73]()

### Key Preprocessor Flags

| Flag | Platform | Effect |
|---|---|---|
| `-DNDEBUG` | All | Disables assertions in production builds |
| `-DNOMP` | macOS with Clang | Disables all OpenMP code paths |
| `-fopenmp` | Linux, GCC on macOS, Cygwin | Enables OpenMP parallelism |
| `-D__STDC_LIMIT_MACROS` | Cygwin | Exposes integer limit macros |
| `-lrt` | Linux | Links POSIX real-time extensions |

### OpenMP Notes

On macOS, the system `g++` is typically an alias for Clang/LLVM, which does not include OpenMP support. The Makefile detects this by checking `g++ -v 2>&1 | grep clang`. When Clang is detected, `-DNOMP` is defined, which disables OpenMP `#pragma omp` directives inside the SNAP source. When a real GCC compiler is present on macOS, `-fopenmp` is included in `CXXFLAGS` directly (not in `CXXOPENMP`).

The `CXXOPENMP` variable is an optional additive flag. In `test/Makefile`, it is appended via `CXXFLAGS += $(CXXOPENMP)` [test/Makefile:15]().

---

## Building the Library

The root `Makefile` orchestrates the full build:

```
make all       # builds snap-core, then all examples
make test      # compiles and runs the unit test suite
make clean     # cleans snap-core, examples, test, and tutorials
```

[Makefile:1-20]()

The `snap-core` directory compiles all its source files into `snap-core/Snap.o`. Every other target in the repo depends on this object file.

### Building Examples

```
cd examples
make all       # builds all example binaries into Release/
make clean
```

[examples/Makefile:1-106]()

Most examples are built by default. The `motifcluster` example is excluded because it requires ARPACK [examples/Makefile:37-38]():

```
# 'motifcluster' compilation skipped by default, it requires ARPACK
#$(MAKE) -C motifcluster
```

### Building Tutorials

```
cd tutorials
make all       # builds all demo-* tutorial binaries
make clean
```

[tutorials/Makefile:1-36]()

Each tutorial binary depends on `$(CSNAP)/Snap.o`. If `snap-core/Snap.o` does not exist, the tutorials Makefile triggers its compilation automatically via the rule at [tutorials/Makefile:29-30]().

---

## Unit Test Suite

The test suite is located in `test/` and uses Google Test as its framework.

### Setup

Install Google Test and ensure `libgtest` is available for linking. The test `Makefile` links with `-lgtest` [test/Makefile:16](). On systems where Google Test is installed in a non-standard location (e.g., Anaconda), a static library path can be substituted:

```
#LIBS += $(HOME)/miniconda3/lib/libgtest.a
```

[test/Makefile:18]()

### Running Tests

```
cd test
make run       # compiles and executes run-all-tests
```

`make run` is an alias for `make test`, which builds the `run-all-tests` binary and executes it [test/Makefile:55-68]().

### Test Sources

The test binary `run-all-tests` is built from the following source files:

**Graph type tests:**

| File | Tests |
|---|---|
| `test-TUNGraph.cpp` | `TUNGraph` (undirected) |
| `test-TNGraph.cpp` | `TNGraph` (directed) |
| `test-TNEGraph.cpp` | `TNEGraph` (directed multigraph) |
| `test-TNEANet.cpp` | `TNEANet` (attributed network) |
| `test-TMMNet.cpp` | `TMMNet` (multimodal) |
| `test-TModeNet.cpp` | `TModeNet` |
| `test-TCrossNet.cpp` | `TCrossNet` |
| `test-multimodal.cpp` | Multimodal graph operations |
| `test-TNodeNet.cpp` | `TNodeNet` |
| `test-TNodeEDatNet.cpp` | `TNodeEDatNet` |
| `test-TNodeEdgeNet.cpp` | `TNodeEdgeNet` |
| `test-TUndirNet.cpp` | `TUndirNet` |
| `test-TDirNet.cpp` | `TDirNet` |

**Algorithm tests:**

| File | Tests |
|---|---|
| `test-subgraph.cpp` | Subgraph extraction |
| `test-ggen.cpp` | Graph generators |
| `test-gio.cpp` | Graph I/O |
| `test-gviz.cpp` | GraphViz output |
| `test-cncom.cpp` | Connected components |
| `test-bfsdfs.cpp` | BFS/DFS traversal |
| `test-alg.cpp` | General algorithms |
| `test-triad.cpp` | Triads and clustering |
| `test-flow.cpp` | Network flow |
| `test-randwalk.cpp` | Random walk / PageRank |

**Data structure and utility tests:**

| File | Tests |
|---|---|
| `test-TTable.cpp` | `TTable` relational data |
| `test-THash.cpp` | `THash` hash table |
| `test-THashSet.cpp` | `THashSet` |
| `test-TAttr.cpp` | `TAttr` sparse attributes |
| `test-TStrPool.cpp` | `TStrPool` string pool |
| `test-TSysTm.cpp` | System time (`TSysTm`) |
| `test-priority-queue.cpp` | `TMaxPriorityQueue` |
| `test-sim.cpp` | Similarity functions |
| `test-helper.cpp` | Shared test utilities |

[test/Makefile:23-50]()

### Test Compilation Rule

Each `.cpp` test file compiles with include paths pointing to both `snap-core` and `glib-core`:

```
$(CC) $(CXXFLAGS) -I$(CSNAP) -I$(CGLIB) -c $<
```

[test/Makefile:58-59]()

The final link step:

```
$(CC) $(CXXFLAGS) -o run-all-tests $(TEST_OBJS) $(CSNAP)/Snap.o -I$(CSNAP) -I$(CGLIB) $(LDFLAGS) $(LIBS)
```

[test/Makefile:61-62]()

### Cleaning Test Artifacts

```
make clean
```

This removes `.o` files, the `run-all-tests` binary, and generated test data files matching patterns like `test_*.dat`, `test_*.dot`, and `graphviz/test_*` [test/Makefile:70-75]().

---

## Windows (Visual Studio)

SNAP provides Visual Studio 2019 project files (`.sln` / `.vcxproj`) for building on Windows without Cygwin. Each example directory contains a `.vcxproj` file. The solution file `examples/snap-examples.xcodeproj` is the macOS/Xcode equivalent.

For Windows builds, include paths are configured to point at `..\..\glib-core`, `..\..\snap-core`, and `..\..\snap-adv` relative to each example subdirectory. An example from `examples/localmotifcluster/localmotifclustermain.vcxproj` [examples/localmotifcluster/localmotifclustermain.vcxproj:67-68]():

```xml
<IncludePath>..\..\glib-core;..\..\snap-core;..\..\snap-adv;$(IncludePath)</IncludePath>
```

Cygwin with GCC is also supported; Cygwin builds use the same Makefile infrastructure as Linux but with `CXXOPENMP = -fopenmp` and `LDFLAGS += -fopenmp` [Makefile.config:64-73]().

---

## Build Flow Summary

**How a typical program is compiled and linked:**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Config as "Makefile.config"
    participant SnapCore as "snap-core/Makefile"
    participant SnapO as "snap-core/Snap.o"
    participant TargetMk as "target Makefile\n(examples/ or test/)"
    participant Binary as "output binary"

    Dev->>Config: "include Makefile.config"
    Config-->>TargetMk: "exports CC, CXXFLAGS, LDFLAGS, LIBS, CSNAP, CGLIB"
    TargetMk->>SnapCore: "$(MAKE) -C $(CSNAP)"
    SnapCore->>SnapO: "compile all snap-core sources"
    SnapO-->>TargetMk: "Snap.o ready"
    TargetMk->>Binary: "$(CC) $(CXXFLAGS) main.o Snap.o -I$(CSNAP) -I$(CGLIB) $(LDFLAGS) $(LIBS)"
```

Sources: [Makefile.config:1-74](), [tutorials/Makefile:26-30](), [test/Makefile:57-68]()

---

# Page: Core Graph Data Structures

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

# Page: Basic Graph Types: TUNGraph, TNGraph, and TNEGraph

# Basic Graph Types: TUNGraph, TNGraph, and TNEGraph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/doc/graph.h.txt](snap-core/doc/graph.h.txt)
- [snap-core/doc/network.h.txt](snap-core/doc/network.h.txt)
- [snap-core/graph.cpp](snap-core/graph.cpp)
- [snap-core/graph.h](snap-core/graph.h)
- [snap-core/mmnet.cpp](snap-core/mmnet.cpp)
- [snap-core/mmnet.h](snap-core/mmnet.h)
- [snap-core/network.cpp](snap-core/network.cpp)
- [snap-core/network.h](snap-core/network.h)
- [test/test-TNEANet.cpp](test/test-TNEANet.cpp)
- [tutorials/demo-topology-benchmark.cpp](tutorials/demo-topology-benchmark.cpp)

</details>



## Purpose and Scope

This page documents the three foundational graph types in `snap-core`: `TUNGraph` (undirected simple graph), `TNGraph` (directed simple graph), and `TNEGraph` (directed multigraph with explicit edge IDs). It covers their internal storage layout, node and edge CRUD operations, iterators, consistency checks, and binary serialization.

These types carry no node or edge attributes. For attributed graphs, see [Attributed Networks: TNEANet](#3.2). For parallel/OpenMP-enabled variants, see [Multi-threaded Graph Variants](#3.4).

---

## Quick Reference

| Property | `TUNGraph` | `TNGraph` | `TNEGraph` |
|---|---|---|---|
| Directed | No | Yes | Yes |
| Parallel edges | No | No | Yes |
| Self loops | Yes (one per node) | Yes (one per node) | Yes |
| Explicit edge IDs | No | No | Yes |
| Pointer typedef | `PUNGraph` | `PNGraph` | `PNEGraph` |
| Defined in | [snap-core/graph.h:29-257]() | [snap-core/graph.h:261-470]() | [snap-core/graph.h:470+]() |
| `TEdgeI::GetId()` | -1 always | -1 always | actual `EId` |
| `AddEdge` return | -1 or -2 | -1 or -2 | `EId` |

Sources: [snap-core/graph.h:1-30](), [snap-core/doc/graph.h.txt:1-240]()

---

## Type Aliases and Smart Pointers

All three types use `TPt<T>`, a reference-counted smart pointer. The canonical aliases are defined in [snap-core/graph.h:11-25]():

```
PUNGraph  = TPt<TUNGraph>
PNGraph   = TPt<TNGraph>
PNEGraph  = TPt<TNEGraph>
```

Instances should always be created through the static factory methods `New()` or `Load()`, which return the appropriate pointer type.

Sources: [snap-core/graph.h:11-25]()

---

## Internal Data Layout

Each type stores nodes in a `THash<TInt, TNode>` named `NodeH`. The `TNode` inner class varies across types. `TNEGraph` additionally maintains a `THash<TInt, TEdge>` named `EdgeH`.

**Node storage per type:**

```mermaid
classDiagram
    class "TUNGraph" {
        +TCRef CRef
        +TInt MxNId
        +TInt NEdges
        +THash~TInt_TNode~ NodeH
    }
    class "TUNGraph_TNode" {
        -TInt Id
        -TIntV NIdV
    }
    class "TNGraph" {
        +TCRef CRef
        +TInt MxNId
        +THash~TInt_TNode~ NodeH
    }
    class "TNGraph_TNode" {
        -TInt Id
        -TIntV InNIdV
        -TIntV OutNIdV
    }
    class "TNEGraph" {
        +TCRef CRef
        +TInt MxNId
        +TInt MxEId
        +THash~TInt_TNode~ NodeH
        +THash~TInt_TEdge~ EdgeH
    }
    class "TNEGraph_TNode" {
        -TInt Id
        -TIntV InEIdV
        -TIntV OutEIdV
    }
    class "TNEGraph_TEdge" {
        -TInt EId
        -TInt SrcNId
        -TInt DstNId
    }
    "TUNGraph" --> "TUNGraph_TNode"
    "TNGraph" --> "TNGraph_TNode"
    "TNEGraph" --> "TNEGraph_TNode"
    "TNEGraph" --> "TNEGraph_TEdge"
```

Sources: [snap-core/graph.h:34-63](), [snap-core/graph.h:266-296](), [snap-core/graph.h:132-134](), [snap-core/graph.h:361-365]()

**Key structural differences:**

- `TUNGraph::TNode` keeps a single sorted `TIntV NIdV` (neighbor IDs). Since the graph is undirected, `GetInNId(n)`, `GetOutNId(n)`, and `GetNbrNId(n)` all index into the same list.
- `TNGraph::TNode` keeps two sorted lists: `InNIdV` and `OutNIdV`.
- `TNEGraph::TNode` keeps `InEIdV` and `OutEIdV` (edge IDs, not node IDs). Reaching a neighbor requires a lookup in `EdgeH`.

All adjacency lists are **sorted**. This means:
- `AddNode` is O(1)
- `AddEdge` is O(degree) (insertion into sorted list)
- `IsEdge` / neighbor lookup is O(log degree) via binary search

`TUNGraph` maintains an explicit `NEdges` field for O(1) `GetEdges()`. `TNGraph` computes `GetEdges()` by summing all `OutDeg` values in O(nodes).

Sources: [snap-core/graph.h:34-63](), [snap-core/graph.h:266-296](), [snap-core/graph.cpp:82-89](), [snap-core/graph.cpp:313-319](), [snap-core/doc/graph.h.txt:1-240]()

---

## Node CRUD

### `AddNode`

```
int AddNode(int NId = -1)
```

- If `NId == -1`, auto-assigns the next available ID using the `MxNId` counter and returns it.
- If `NId` is provided, `MxNId` is updated to `max(NId+1, MxNId)`.
- **Aborts** if a node with that ID already exists.

`AddNodeUnchecked(int NId = -1)` is a non-aborting variant: returns `-1` (and is a no-op) if the node already exists.

`TUNGraph` and `TNGraph` also offer bulk-neighbor overloads:

| Signature | Type | Notes |
|---|---|---|
| `AddNode(NId, NbrNIdV)` | `TUNGraph` | Creates node and edges to all neighbors in `NbrNIdV` |
| `AddNode(NId, InNIdV, OutNIdV)` | `TNGraph` | Creates node with pre-filled in/out neighbor lists |
| `AddNode(NId, Pool, NIdVId)` | both | Creates node from a `TVecPool<TInt>` |

> **Note:** The bulk variants can produce an internally inconsistent graph if referenced neighbor IDs do not yet exist. Call `IsOk()` to verify after bulk construction.

Sources: [snap-core/graph.cpp:7-46](), [snap-core/graph.cpp:236-292](), [snap-core/doc/graph.h.txt:33-64]()

### `DelNode`

```
void DelNode(const int& NId)
```

Removes the node and all its incident edges. Cleans up adjacency lists in all neighbors. **Aborts** if `NId` does not exist.

Sources: [snap-core/graph.cpp:67-80](), [snap-core/graph.cpp:294-311]()

### `IsNode`

```
bool IsNode(const int& NId) const
```

O(1) hash lookup in `NodeH`.

Sources: [snap-core/graph.h:192](), [snap-core/graph.h:423]()

---

## Edge CRUD

### `AddEdge`

**TUNGraph / TNGraph:**
```
int AddEdge(const int& SrcNId, const int& DstNId)
```
- Returns `-2` if the edge already exists (no-op).
- Returns `-1` if the edge was successfully added.
- **Aborts** if either endpoint does not exist.

**TNEGraph:**
```
int AddEdge(const int& SrcNId, const int& DstNId, int EId = -1)
```
- Returns the assigned `EId`.
- If `EId == -1`, auto-assigns using `MxEId`.
- Allows multiple parallel edges between the same pair of nodes.
- **Aborts** if either endpoint does not exist, or if `EId` already exists.

`TUNGraph` also provides `AddEdgeUnchecked` (no duplicate check; adjacency lists must be sorted and deduplicated afterwards) and `AddEdge2` (creates nodes if missing).

Sources: [snap-core/graph.cpp:92-121](), [snap-core/graph.cpp:321-335](), [snap-core/doc/graph.h.txt:71-84](), [snap-core/doc/graph.h.txt:269-280]()

### `DelEdge`

```
void DelEdge(const int& SrcNId, const int& DstNId)   // TUNGraph, TNGraph
void DelEdge(const int& EId)                          // TNEGraph (by EId)
void DelEdge(const int& SrcNId, const int& DstNId,    // TNEGraph (deletes all matching)
             const bool& IsDir = true)
```

If the edge does not exist the call completes silently. **Aborts** if either endpoint does not exist.

For `TNEGraph` with `DelEdge(SrcNId, DstNId)`, **all** parallel edges between those two nodes are removed.

Sources: [snap-core/graph.cpp:124-134](), [snap-core/doc/graph.h.txt:85-90]()

### `IsEdge`

```
bool IsEdge(const int& SrcNId, const int& DstNId) const   // TUNGraph, TNGraph
bool IsEdge(const int& EId) const                          // TNEGraph
bool IsEdge(const int& SrcNId, const int& DstNId,          // TNEGraph
            int& EId, const bool& IsDir = true) const
```

`TUNGraph::IsEdge` is symmetric. `TNGraph::IsEdge` checks only the directed edge. `TNEGraph` also provides `GetEId(SrcNId, DstNId)` to retrieve an edge ID.

Sources: [snap-core/graph.cpp:137-139](), [snap-core/graph.h:217-219]()

---

## Iterators

All three types expose the same two iterator types: `TNodeI` (node iterator) and `TEdgeI` (edge iterator). Only forward iteration (`operator++`) is supported on edge iterators. Node iterators in `TUNGraph` and `TNGraph` also support `operator--`.

**Iterator pattern diagram:**

```mermaid
flowchart LR
    BegNI["Graph->BegNI()"] --> NodeLoop{"NI < EndNI()"}
    NodeLoop -- "yes" --> NodeBody["process NI.GetId()"]
    NodeBody --> IncrN["NI++"]
    IncrN --> NodeLoop
    NodeLoop -- "no" --> Done1["done"]

    BegEI["Graph->BegEI()"] --> EdgeLoop{"EI < EndEI()"}
    EdgeLoop -- "yes" --> EdgeBody["process EI.GetSrcNId() / EI.GetDstNId()"]
    EdgeBody --> IncrE["EI++"]
    IncrE --> EdgeLoop
    EdgeLoop -- "no" --> Done2["done"]
```

### `TNodeI` Methods

| Method | Description |
|---|---|
| `GetId()` | ID of current node |
| `GetDeg()` | Total degree (in + out) |
| `GetInDeg()` | In-degree (same as `GetDeg()` for `TUNGraph`) |
| `GetOutDeg()` | Out-degree (same as `GetDeg()` for `TUNGraph`) |
| `GetInNId(n)` | ID of n-th in-neighbor; range `[0, GetInDeg())` |
| `GetOutNId(n)` | ID of n-th out-neighbor; range `[0, GetOutDeg())` |
| `GetNbrNId(n)` | Combined neighbor: out-neighbors first, then in |
| `IsInNId(NId)` | True if `NId` is an in-neighbor |
| `IsOutNId(NId)` | True if `NId` is an out-neighbor |
| `IsNbrNId(NId)` | True if `NId` is any neighbor |

For `TNEGraph::TNodeI`, `GetInNId(n)` and `GetOutNId(n)` still return **node IDs** (not edge IDs), despite the underlying storage using edge IDs. The iterator hides the `EdgeH` lookup.

### `TEdgeI` Methods

| Method | `TUNGraph` / `TNGraph` | `TNEGraph` |
|---|---|---|
| `GetId()` | Always `-1` | Actual `EId` |
| `GetSrcNId()` | Source node ID | Source node ID |
| `GetDstNId()` | Destination node ID | Destination node ID |

For `TUNGraph`, each undirected edge is visited exactly once. The iterator internally skips pairs where `GetSrcNId() > GetDstNId()`, ensuring each unordered pair appears only once (src = lower ID, dst = higher ID).

Sources: [snap-core/graph.h:64-130](), [snap-core/graph.h:297-360](), [snap-core/doc/graph.h.txt:14-28](), [snap-core/doc/graph.h.txt:133-143]()

---

## Graph-Level Utility Methods

### `IsOk`

```
bool IsOk(const bool& ThrowExcept = true) const
```

Performs a consistency check on the data structure. Checks:

1. All adjacency lists are sorted.
2. No duplicate entries in adjacency lists.
3. All referenced neighbor/edge IDs actually exist in the graph.
4. (`TUNGraph` only) Edge count matches the `NEdges` field.

If `ThrowExcept` is `true` (default), the first failure aborts. If `false`, reports via `ErrNotify` and returns `false`.

Use `IsOk` after bulk construction with `AddNode(NId, NbrNIdV)` or after loading from external data.

Sources: [snap-core/graph.cpp:170-204](), [snap-core/doc/graph.h.txt:100-103]()

### `Defrag`

```
void Defrag(const bool& OnlyNodeLinks = false)
```

After many insertions and deletions, adjacency lists and the hash table may have excess allocated capacity. `Defrag` calls `Pack()` on each adjacency list and optionally defragments `NodeH`. Reduces memory footprint without changing logical graph structure.

Sources: [snap-core/graph.cpp:160-167](), [snap-core/doc/graph.h.txt:94-98]()

### `Reserve`

```
void Reserve(const int& Nodes, const int& Edges)
```

Pre-allocates the `NodeH` hash table for `Nodes` entries. Does not pre-allocate adjacency lists. Useful when the final size is known in advance.

Sources: [snap-core/graph.h:243]()

### `Clr`

```
void Clr()
```

Removes all nodes and edges. Resets `MxNId` (and `NEdges` / `MxEId` where applicable) to zero.

### Other Helpers

| Method | Description |
|---|---|
| `GetNodes()` | Number of nodes |
| `GetEdges()` | Number of edges |
| `Empty()` | True if zero nodes |
| `GetMxNId()` | Largest node ID + 1 (next auto-assign value) |
| `GetRndNId(Rnd)` | Random node ID |
| `GetRndNI(Rnd)` | Iterator to a random node |
| `GetNIdV(NIdV)` | Fill `TIntV` with all node IDs |
| `GetNI(NId)` | Iterator to node `NId` |
| `GetEI(SrcNId, DstNId)` | Iterator to a specific edge |

Sources: [snap-core/graph.h:175-253](), [snap-core/graph.h:407-470]()

---

## Binary Serialization

All three types share the same serialization pattern, using the glib-core `TSIn` / `TSOut` stream abstractions (see [File I/O, Parsing, and Compression](#9.4)).

```mermaid
flowchart LR
    subgraph "Construction"
        A1["TUNGraph::New()"] --> A2["empty PUNGraph"]
        A3["TUNGraph::New(Nodes, Edges)"] --> A4["pre-reserved PUNGraph"]
        A5["TUNGraph::Load(TSIn&)"] --> A6["deserialized PUNGraph"]
        A7["TUNGraph::LoadShM(TShMIn&)"] --> A8["read-only PUNGraph (shared mem)"]
    end
    subgraph "Serialization"
        B1["Graph->Save(TSOut&)"] --> B2["binary stream"]
        B2 --> B3["TFOut / TMOut"]
    end
```

**Construction and serialization methods:**

| Method | Description |
|---|---|
| `T::New()` | Default empty graph |
| `T::New(Nodes, Edges)` | Empty graph with reserved capacity |
| `T::Load(TSIn& SIn)` | Deserialize from binary stream |
| `T::LoadShM(TShMIn& ShMIn)` | Map from shared memory (read-only) |
| `Graph->Save(TSOut& SOut)` | Serialize to binary stream |

The binary format serializes `MxNId` followed by `NodeH` (and `MxEId` + `EdgeH` for `TNEGraph`). The constructor `TUNGraph(TSIn& SIn)` reads this back directly.

**Typical save/load cycle:**
```
// Save
TFOut FOut("graph.bin");
Graph->Save(FOut);
FOut.Flush();

// Load
TFIn FIn("graph.bin");
PUNGraph G2 = TUNGraph::Load(FIn);
```

Shared-memory loads (`LoadShM`) produce a **read-only** object. Mutating operations (node/edge insertions, deletions, adjacency list edits) must not be called on a shared-memory graph.

Sources: [snap-core/graph.h:155-170](), [snap-core/graph.h:382-400](), [snap-core/doc/graph.h.txt:11-13](), [test/test-TNEANet.cpp:108-123]()

---

## Graph Flags

`HasFlag(const TGraphFlag& Flag)` provides runtime type introspection. The flags are set at compile time via template specializations in the `TSnap` namespace.

| Flag | `TUNGraph` | `TNGraph` | `TNEGraph` |
|---|---|---|---|
| `gfDirected` | No | **Yes** | **Yes** |
| `gfMultiGraph` | No | No | **Yes** |
| `gfNodeDat` | No | No | No |
| `gfEdgeDat` | No | No | No |

This flag system is what allows SNAP's template algorithms (see [Graph Algorithms](#5)) to select the correct code path at compile time without virtual dispatch.

Sources: [snap-core/graph.cpp:1-5](), [snap-core/graph.cpp:232-234]()

---

## Relationship Between the Three Types

```mermaid
flowchart TD
    UseCase1["one edge per node pair\nno direction"] --> TUNGraph
    UseCase2["one edge per ordered pair\ndirection matters"] --> TNGraph
    UseCase3["multiple edges\nbetween same pair\nedge IDs needed"] --> TNEGraph

    TUNGraph["TUNGraph\nTNode: Id + NIdV"]
    TNGraph["TNGraph\nTNode: Id + InNIdV + OutNIdV"]
    TNEGraph["TNEGraph\nTNode: Id + InEIdV + OutEIdV\nTEdge: EId + SrcNId + DstNId"]

    TUNGraph -- "upgrade (add direction)" --> TNGraph
    TNGraph -- "upgrade (add multi-edges)" --> TNEGraph
    TNEGraph -- "add attributes" --> TNEANet["TNEANet\n(see page 3.2)"]
```

Sources: [snap-core/graph.h:1-30](), [snap-core/doc/graph.h.txt:1-240]()

---

## Common Gotchas

- **Node IDs are arbitrary non-negative integers.** They do not need to be contiguous. `MxNId` tracks the watermark for auto-assignment, but explicit IDs can be much larger.
- **`AddEdge` is O(degree)**, not O(1), because adjacency lists are kept sorted. For bulk construction, use `AddNodeUnchecked` + `AddEdgeUnchecked` and then `SortNodeAdjV()` / `IsOk()` once at the end.
- **`DelEdge` does not fail silently on missing endpoints** — it aborts. It only completes silently if the endpoint nodes exist but the edge between them does not.
- **`TNEGraph` edge iteration via `TNodeI`** visits edge IDs in `InEIdV`/`OutEIdV`, but `GetInNId(n)` transparently resolves to node IDs via `EdgeH`. This lookup is O(log degree).
- **`TUNGraph::TEdgeI`** only reports each edge once (src < dst). When iterating edges via the node degree loop (`for e in GetOutDeg()`), each undirected edge appears twice.

Sources: [snap-core/graph.h:119](), [snap-core/graph.cpp:92-120](), [snap-core/doc/graph.h.txt:71-103]()

---

# Page: Attributed Networks: TNEANet

# Attributed Networks: TNEANet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/attr.cpp](snap-core/attr.cpp)
- [snap-core/attr.h](snap-core/attr.h)
- [snap-core/doc/graph.h.txt](snap-core/doc/graph.h.txt)
- [snap-core/doc/network.h.txt](snap-core/doc/network.h.txt)
- [snap-core/graph.cpp](snap-core/graph.cpp)
- [snap-core/graph.h](snap-core/graph.h)
- [snap-core/mmnet.cpp](snap-core/mmnet.cpp)
- [snap-core/mmnet.h](snap-core/mmnet.h)
- [snap-core/network.cpp](snap-core/network.cpp)
- [snap-core/network.h](snap-core/network.h)
- [test/test-TAttr.cpp](test/test-TAttr.cpp)
- [test/test-TNEANet.cpp](test/test-TNEANet.cpp)
- [tutorials/demo-topology-benchmark.cpp](tutorials/demo-topology-benchmark.cpp)

</details>



## Purpose and Scope

This page describes `TNEANet`, the directed attributed multigraph type in SNAP. `TNEANet` extends the basic directed multigraph structure with a named, typed attribute system that can attach scalar and vector values to nodes and edges at runtime. It is the primary graph type used when algorithms need to track properties such as weights, labels, or feature vectors alongside topology.

This page covers the internal data layout, the attribute API, default value semantics, and serialization. For the basic directed/undirected graph types without attributes, see [3.1](#3.1). For the OpenMP-parallel variant of this type, see [3.4](#3.4). For multimodal networks that subclass `TNEANet`, see [3.3](#3.3).

---

## Overview

`TNEANet` is a **directed multigraph** (multiple edges between the same pair of nodes are allowed) where every node and every edge has an explicit integer ID. On top of the topology layer, it maintains a column-oriented attribute store keyed by named attribute strings.

The managed pointer alias is `PNEANet`:

```cpp
typedef TPt<TNEANet> PNEANet;
```

Graph flags declared on `TNEANet`:

| Flag | Meaning |
|---|---|
| `gfDirected` | Directed edges |
| `gfMultiGraph` | Multiple edges permitted between the same pair of nodes |

**Sources:** [test/test-TNEANet.cpp:6-18]()

---

## Class Structure

The following diagram maps the main code entities that make up `TNEANet`.

**`TNEANet` class hierarchy and inner classes**

```mermaid
classDiagram
    class TNEANet {
        +TInt MxNId
        +TInt MxEId
        +THash~TInt_TNode~ NodeH
        +THash~TInt_TEdge~ EdgeH
        +TStrIntPrH KeyToIndexTypeN
        +TStrIntPrH KeyToIndexTypeE
        +THash~TStr_TBool~ KeyToDenseN
        +THash~TStr_TBool~ KeyToDenseE
        +TAttr SAttrN
        +TAttr SAttrE
        +AddNode(NId) int
        +AddEdge(SrcNId, DstNId, EId) int
        +DelNode(NId)
        +DelEdge(EId)
        +AddIntAttrDatN(NId, Val, Attr) int
        +GetIntAttrDatN(NId, Attr) TInt
        +AddFltAttrDatE(EId, Val, Attr) int
        +GetFltAttrDatE(EId, Attr) TFlt
        +IsOk(ThrowExcept) bool
    }
    class TNode {
        +TInt Id
        +TIntV InEIdV
        +TIntV OutEIdV
        +GetId() int
        +GetInDeg() int
        +GetOutDeg() int
        +GetInEId(EdgeN) int
        +GetOutEId(EdgeN) int
    }
    class TEdge {
        +TInt Id
        +TInt SrcNId
        +TInt DstNId
        +GetId() int
        +GetSrcNId() int
        +GetDstNId() int
    }
    class TNodeI {
        +GetId() int
        +GetInDeg() int
        +GetOutDeg() int
        +AttrNameNI(NId, NodeHI, Names)
        +IntAttrValueNI(NId, NodeHI, Values)
    }
    class TEdgeI {
        +GetId() int
        +GetSrcNId() int
        +GetDstNId() int
        +AttrNameEI(EId, EdgeHI, Names)
    }
    class TAttr {
        +TStrIntPrH AttrNameToId
        +TIntIntStrPrH AttrIdToName
        +TIntPrIntH IntAttrVals
        +TIntPrFltH FltAttrVals
        +TIntPrStrH StrAttrVals
        +AddSAttrDat(Id, AttrName, Val)
        +GetSAttrDat(Id, AttrName, Val)
        +DelSAttrDat(Id, AttrName)
        +DelSAttrId(Id)
    }
    TNEANet --> TNode : "NodeH stores"
    TNEANet --> TEdge : "EdgeH stores"
    TNEANet --> TNodeI : "BegNI / EndNI / GetNI"
    TNEANet --> TEdgeI : "BegEI / EndEI / GetEI"
    TNEANet --> TAttr : "SAttrN and SAttrE"
```

**Sources:** [snap-core/network.cpp:1-47](), [snap-core/attr.h:1-95]()

---

## Attribute Storage Architecture

`TNEANet` uses a **column-oriented** storage model. Each named attribute is backed by a flat vector indexed by the node's or edge's key ID in the hash table, not by the node/edge ID directly.

### Attribute Type Codes

Every registered attribute is recorded in `KeyToIndexTypeN` (nodes) or `KeyToIndexTypeE` (edges), which are both of type `TStrIntPrH`. The value stored is a `TIntPr(type_code, column_index)`.

| Enum constant | Integer value | C++ storage type | Column container |
|---|---|---|---|
| `IntType` | 0 | `TInt` | `VecOfIntVecsN` / `VecOfIntVecsE` |
| `StrType` | 1 | `TStr` | `VecOfStrVecsN` / `VecOfStrVecsE` |
| `FltType` | 2 | `TFlt` | `VecOfFltVecsN` / `VecOfFltVecsE` |
| `IntVType` | 3 | `TIntV` | `VecOfIntVecVecsN` / `VecOfIntHashVecsN` |
| `FltVType` | 4 | `TFltV` | `VecOfFltVecVecsN` / `VecOfFltHashVecsN` |

**Sources:** [snap-core/network.cpp:92-142](), [snap-core/network.cpp:559-629]()

### Dense vs. Sparse Storage for Vector Attributes

Scalar attributes (`Int`, `Str`, `Flt`) always use dense column vectors — one entry per node or edge slot. Vector attributes (`IntV`, `FltV`) offer a choice:

- **Dense**: stored in `VecOfIntVecVecsN` (`TVec<TIntV>`) — good when most nodes have a value.
- **Sparse**: stored in `VecOfIntHashVecsN` (`TVec<THash<TInt, TIntV>>`) — good when only a minority of nodes carry the attribute.

The choice is tracked per attribute in `KeyToDenseN` / `KeyToDenseE` (`THash<TStr, TBool>`).

**Sources:** [snap-core/network.cpp:123-142](), [snap-core/network.cpp:1-47]()

**Attribute lookup path for a node attribute read**

```mermaid
flowchart TD
    A["GetIntAttrDatN(NId, AttrName)"] --> B["KeyToIndexTypeN.GetDat(AttrName)"]
    B --> C["Returns TIntPr(type=IntType, index)"]
    C --> D["VecOfIntVecsN[index]"]
    D --> E["[NodeH.GetKeyId(NId)]"]
    E --> F["Returns TInt value"]

    G["GetIntVAttrDatN(NId, AttrName)"] --> H["KeyToIndexTypeN.GetDat(AttrName)"]
    H --> I["Returns TIntPr(type=IntVType, index)"]
    I --> J{"KeyToDenseN.GetDat(AttrName)"}
    J -- "dense=true" --> K["VecOfIntVecVecsN[index][NodeH.GetKeyId(NId)]"]
    J -- "dense=false" --> L["VecOfIntHashVecsN[index].GetDat(NodeH.GetKeyId(NId))"]
```

**Sources:** [snap-core/network.cpp:102-142]()

---

## Default Values and Deletion Semantics

`TNEANet` does not store explicit "attribute present" flags. Instead, a node or edge is considered to have its attribute **deleted** when the stored value equals the attribute's registered default value.

Defaults per type:

| Type | Sentinel when no user default | Default hash |
|---|---|---|
| `Int` | `TInt::Mn` | `IntDefaultsN` / `IntDefaultsE` |
| `Str` | `TStr::GetNullStr()` | `StrDefaultsN` / `StrDefaultsE` |
| `Flt` | `TFlt::Mn` | `FltDefaultsN` / `FltDefaultsE` |

When a node is added via `AddNode`, `AddAttributes` is called internally. It extends each existing attribute column to cover the new node's key slot, filling it with the registered default (or the sentinel if no default was set).

When a node or edge is deleted, all its attribute slots are reset to sentinels — the hash-table entry in `NodeH` or `EdgeH` is then removed.

**Sources:** [snap-core/network.cpp:559-629](), [snap-core/network.cpp:631-751]()

---

## Sparse Attribute Layer: TAttr

Alongside the column-oriented store, `TNEANet` maintains two `TAttr` objects — `SAttrN` (nodes) and `SAttrE` (edges). `TAttr` is an independent class defined in `snap-core/attr.h` that uses a hash map keyed by `(attr_id, entity_id)` pairs.

| `TAttr` internal map | Key type | Value type |
|---|---|---|
| `IntAttrVals` | `TIntPr(attr_id, entity_id)` | `TInt` |
| `FltAttrVals` | `TIntPr(attr_id, entity_id)` | `TFlt` |
| `StrAttrVals` | `TIntPr(attr_id, entity_id)` | `TStr` |

This layer is accessed through the `AddSAttrDat` / `GetSAttrDat` / `DelSAttrDat` family of methods on the network object. When a node or edge is deleted from `TNEANet`, `SAttrN.DelSAttrId(Id)` or `SAttrE.DelSAttrId(Id)` is called to clean up all associated sparse attributes.

**Sources:** [snap-core/attr.h:1-95](), [snap-core/network.cpp:631-634]()

---

## Node and Edge Operations

### Creating and Removing Nodes

```
AddNode(NId = -1) → int
AddNodeUnchecked(NId = -1) → int
DelNode(NId)
IsNode(NId) → bool
```

- `AddNode` aborts if `NId` already exists; auto-assigns an ID if `NId == -1`.
- `AddNodeUnchecked` returns `-1` silently if the node already exists.
- `DelNode` removes all edges incident to the node and resets all attribute columns for the node slot.

**Sources:** [snap-core/network.cpp:535-557](), [snap-core/network.cpp:631-751]()

### Creating and Removing Edges

```
AddEdge(SrcNId, DstNId, EId = -1) → int
DelEdge(EId)
DelEdge(SrcNId, DstNId, IsDir = true)
IsEdge(EId) → bool
IsEdge(SrcNId, DstNId, EId, IsDir) → bool
```

- Every edge gets an explicit integer ID (`EId`). Unlike `TNGraph`, the edge ID is a first-class identifier.
- `AddEdge` returns the assigned `EId`.
- `DelEdge(EId)` resets all attribute columns for that edge slot.
- `DelEdge(SrcNId, DstNId)` deletes **all** edges between the two nodes.

**Sources:** [snap-core/network.cpp:753-863]()

### Iterators

| Iterator type | `BegNI()` / `EndNI()` | `BegEI()` / `EndEI()` | `GetNI(NId)` / `GetEI(EId)` |
|---|---|---|---|
| `TNodeI` | ✓ | — | ✓ |
| `TEdgeI` | — | ✓ | ✓ |

`TNodeI` exposes `GetInDeg()`, `GetOutDeg()`, and methods to access incident edge IDs via `GetInEId(n)` and `GetOutEId(n)`.

---

## Attribute API

The attribute API is split into:
1. **Registration** — declaring that an attribute name exists and specifying its type.
2. **Read/Write** — setting and reading values for specific nodes or edges.
3. **Introspection** — querying what attributes are defined or what a node/edge currently has.

### Registration

| Method | Registers attribute on |
|---|---|
| `AddIntAttrN(attr)` | nodes, type `Int` |
| `AddStrAttrN(attr)` | nodes, type `Str` |
| `AddFltAttrN(attr)` | nodes, type `Flt` |
| `AddIntVAttrN(attr)` | nodes, type `IntV` |
| `AddFltVAttrN(attr)` | nodes, type `FltV` |
| `AddIntAttrE(attr)` | edges, type `Int` |
| `AddStrAttrE(attr)` | edges, type `Str` |
| `AddFltAttrE(attr)` | edges, type `Flt` |
| `AddIntVAttrE(attr)` | edges, type `IntV` |
| `AddFltVAttrE(attr)` | edges, type `FltV` |

Registration creates a new column in the appropriate `VecOf*Vecs` container and backfills all existing nodes/edges with the default or sentinel value.

### Read and Write

**Scalar attributes — nodes:**

| Method | Description |
|---|---|
| `AddIntAttrDatN(NId, Val, attr)` | Set integer attribute |
| `GetIntAttrDatN(NId, attr)` | Get integer attribute |
| `AddStrAttrDatN(NId, Val, attr)` | Set string attribute |
| `GetStrAttrDatN(NId, attr)` | Get string attribute |
| `AddFltAttrDatN(NId, Val, attr)` | Set float attribute |
| `GetFltAttrDatN(NId, attr)` | Get float attribute |

**Vector attributes — nodes:**

| Method | Description |
|---|---|
| `AddIntVAttrDatN(NId, Vec, attr)` | Set entire TIntV for a node |
| `GetIntVAttrDatN(NId, attr)` | Get the TIntV for a node |
| `AppendIntVAttrDatN(NId, Val, attr)` | Append one int to the TIntV |
| `DelFromIntVAttrDatN(NId, Val, attr)` | Remove one int from the TIntV |
| `DelAttrDatN(NId, attr)` | Reset attribute to its default/sentinel |

The `*E` suffix versions of all the above apply to edges (e.g., `AddIntAttrDatE`, `GetFltAttrDatE`).

**Sources:** [test/test-TNEANet.cpp:163-275](), [snap-core/network.cpp:559-629]()

### Introspection via Iterator Methods

When iterating with `TNodeI` or `TEdgeI`, the following methods on `TNEANet` (not the iterator itself) fill output vectors with attribute metadata:

```
AttrNameNI(NId, NodeHI, Names)       → TStrV of all attribute names
IntAttrNameNI(NId, NodeHI, Names)    → TStrV of Int attribute names
IntAttrValueNI(NId, NodeHI, Values)  → TIntV of Int attribute values
StrAttrNameNI(NId, NodeHI, Names)
StrAttrValueNI(NId, NodeHI, Values)
FltAttrNameNI(NId, NodeHI, Names)
FltAttrValueNI(NId, NodeHI, Values)
IntVAttrNameNI(NId, NodeHI, Names)
IntVAttrValueNI(NId, NodeHI, Values)
FltVAttrNameNI(NId, NodeHI, Names)
FltVAttrValueNI(NId, NodeHI, Values)
```

These skip attributes whose stored value equals the default (i.e., attributes that have been "deleted" via sentinel assignment).

Equivalent `*EI` methods exist for edges.

**Sources:** [snap-core/network.cpp:72-215](), [snap-core/network.cpp:308-451]()

### Deletion Detection Predicates

| Method | Returns `true` when... |
|---|---|
| `IsAttrDeletedN(NId, attr)` | any type's stored value equals its sentinel |
| `IsIntAttrDeletedN(NId, attr)` | Int value equals registered or sentinel default |
| `IsStrAttrDeletedN(NId, attr)` | Str value equals registered or sentinel default |
| `IsFltAttrDeletedN(NId, attr)` | Flt value equals registered or sentinel default |
| `IsIntVAttrDeletedN(NId, attr)` | IntV is empty |
| `IsFltVAttrDeletedN(NId, attr)` | FltV is empty |

All have `*E` equivalents for edges.

**Sources:** [snap-core/network.cpp:217-244](), [snap-core/network.cpp:453-480]()

---

## Data Member Layout

The following diagram maps every major data field in `TNEANet` to its role.

**`TNEANet` data member roles**

```mermaid
graph LR
    subgraph "Topology"
        NodeH["NodeH: THash&lt;TInt,TNode&gt;"]
        EdgeH["EdgeH: THash&lt;TInt,TEdge&gt;"]
        MxNId["MxNId: TInt"]
        MxEId["MxEId: TInt"]
    end

    subgraph "Attribute schema (nodes)"
        KeyToIndexTypeN["KeyToIndexTypeN: TStrIntPrH\nattrName → (type, colIndex)"]
        KeyToDenseN["KeyToDenseN: THash&lt;TStr,TBool&gt;\nattrName → isDense"]
        IntDefaultsN["IntDefaultsN: THash&lt;TStr,TInt&gt;"]
        StrDefaultsN["StrDefaultsN: THash&lt;TStr,TStr&gt;"]
        FltDefaultsN["FltDefaultsN: THash&lt;TStr,TFlt&gt;"]
    end

    subgraph "Attribute columns (nodes)"
        VecOfIntVecsN["VecOfIntVecsN: TVec&lt;TIntV&gt;"]
        VecOfStrVecsN["VecOfStrVecsN: TVec&lt;TStrV&gt;"]
        VecOfFltVecsN["VecOfFltVecsN: TVec&lt;TFltV&gt;"]
        VecOfIntVecVecsN["VecOfIntVecVecsN: TVec&lt;TVec&lt;TIntV&gt;&gt;"]
        VecOfFltVecVecsN["VecOfFltVecVecsN: TVec&lt;TVec&lt;TFltV&gt;&gt;"]
        VecOfIntHashVecsN["VecOfIntHashVecsN: TVec&lt;THash&lt;TInt,TIntV&gt;&gt;"]
        VecOfFltHashVecsN["VecOfFltHashVecsN: TVec&lt;THash&lt;TInt,TFltV&gt;&gt;"]
    end

    subgraph "Sparse overlay"
        SAttrN["SAttrN: TAttr"]
        SAttrE["SAttrE: TAttr"]
    end

    KeyToIndexTypeN --> VecOfIntVecsN
    KeyToIndexTypeN --> VecOfStrVecsN
    KeyToIndexTypeN --> VecOfFltVecsN
    KeyToDenseN --> VecOfIntVecVecsN
    KeyToDenseN --> VecOfIntHashVecsN
```

**Sources:** [snap-core/network.cpp:1-47](), [snap-core/network.cpp:559-629]()

---

## Binary Serialisation

`TNEANet` implements `Save(TSOut&)` and provides a static `Load(TSIn&)` constructor. The serialisation order mirrors the field order shown above:

1. `MxNId`, `MxEId`
2. `NodeH`, `EdgeH`
3. `KeyToIndexTypeN`, `KeyToIndexTypeE`
4. `KeyToDenseN`, `KeyToDenseE`
5. Default value hashes (`IntDefaultsN/E`, `StrDefaultsN/E`, `FltDefaultsN/E`)
6. Column vectors (`VecOfIntVecs*`, `VecOfStrVecs*`, `VecOfFltVecs*`)
7. Vector-of-vector columns (`VecOfIntVecVecs*`, `VecOfFltVecVecs*`)
8. Hash-based sparse columns (`VecOfIntHashVecs*`, `VecOfFltHashVecs*`)
9. `SAttrN`, `SAttrE`

A shared-memory variant `LoadShM(TShMIn&)` is also provided via `LoadNetworkShM`. Shared-memory-loaded instances are **read-only** and do not support structural modifications.

**Sources:** [snap-core/network.cpp:1-47]()

---

## Consistency Checking

`IsOk(ThrowExcept = true)` performs a structural integrity check:

- Every out-edge ID referenced by a node exists in `EdgeH`.
- Every in-edge ID referenced by a node exists in `EdgeH`.
- Every edge in `EdgeH` references valid source and destination nodes.
- In-edge and out-edge lists are sorted.

It is recommended to call `IsOk` after bulk construction.

**Sources:** [test/test-TNEANet.cpp:57]()

---

## Relation to Other Types

| Type | Inherits from | Additional capability |
|---|---|---|
| `TNEANet` | — | Core attributed directed multigraph |
| `TModeNet` | `TNEANet` | One node mode in a multimodal network; stores neighbor edge IDs as `IntV` attributes |
| `TNEANetMP` | `TNEANet` | OpenMP-parallel node/edge addition |

`TModeNet` relies directly on `TNEANet`'s `AddIntVAttrDatN` and `AppendIntVAttrDatN` to maintain per-node edge ID lists for each cross-net type. See [3.3](#3.3) and [3.4](#3.4) for details on those types.

**Sources:** [snap-core/mmnet.h:19](), [snap-core/mmnet.cpp:38-49]()

---

# Page: Multimodal Networks: TModeNet and TCrossNet

# Multimodal Networks: TModeNet and TCrossNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/doc/graph.h.txt](snap-core/doc/graph.h.txt)
- [snap-core/doc/network.h.txt](snap-core/doc/network.h.txt)
- [snap-core/graph.cpp](snap-core/graph.cpp)
- [snap-core/graph.h](snap-core/graph.h)
- [snap-core/mmnet.cpp](snap-core/mmnet.cpp)
- [snap-core/mmnet.h](snap-core/mmnet.h)
- [snap-core/network.cpp](snap-core/network.cpp)
- [snap-core/network.h](snap-core/network.h)
- [test/test-TNEANet.cpp](test/test-TNEANet.cpp)
- [tutorials/demo-topology-benchmark.cpp](tutorials/demo-topology-benchmark.cpp)

</details>



## Purpose and Scope

This page documents the **MMNet** subsystem, which models graphs where nodes have distinct types ("modes") and edges can connect nodes of different types ("cross-nets"). The three classes involved are `TMMNet` (the top-level container), `TModeNet` (one node type with its intra-mode edges), and `TCrossNet` (a set of edges between two modes).

These classes are defined and implemented in [snap-core/mmnet.h]() and [snap-core/mmnet.cpp]().

For the single-mode attributed graph that `TModeNet` extends, see the `TNEANet` documentation at [3.2](#3.2). For the basic directed graph types that underpin this stack, see [3.1](#3.1).

---

## Conceptual Model

A multimodal network represents a heterogeneous graph where:

- Each **node** belongs to exactly one **mode** (type), such as "users", "papers", or "venues".
- Edges within a single mode are stored directly on `TModeNet` (using the inherited `TNEANet` edge machinery).
- Edges **between** modes (or self-referential edges on a mode treated as cross-type) are stored in a dedicated **`TCrossNet`** object.
- A single `TMMNet` acts as the registry and coordinator for all modes and cross-nets.

**Class Hierarchy**

```mermaid
classDiagram
    class TMMNet {
        +TModeNetH : "THash(TInt, TModeNet)"
        +CrossNetH : "THash(TInt, TCrossNet)"
        +MxModeId : TInt
        +MxCrossNetId : TInt
        +AddModeNet(name) int
        +AddCrossNet(name1, name2, crossName, isDir) int
        +GetModeNetByName(name) TModeNet
        +GetCrossNetByName(name) TCrossNet
        +GetCrossName(crossNetId) TStr
        +GetModeNetById(modeId) TModeNet
    }
    class TModeNet {
        +ModeId : TInt
        +MMNet : "TMMNet*"
        +NeighborTypes : "THash(TStr, TBool)"
        +GetNeighborsByCrossNet(NId, Name, Neighbors, isOutEId)
        +GetCrossNetNames(Names)
        +DelNode(NId)
        +Clr()
    }
    class TCrossNet {
        +CrossH : "THash(TInt, TCrossEdge)"
        +Mode1 : TInt
        +Mode2 : TInt
        +IsDirect : TBool
        +CrossNetId : TInt
        +Net : "TMMNet*"
        +AddEdge(srcNId, dstNId, EId) int
        +DelEdge(EId) int
        +IsEdge(EId) bool
    }
    class TNEANet {
        <<base>>
        +NodeH
        +EdgeH
        +VecOfIntVecsN
        +VecOfStrVecsN
        +VecOfFltVecsN
    }
    TMMNet "1" --> "*" TModeNet : "TModeNetH"
    TMMNet "1" --> "*" TCrossNet : "CrossNetH"
    TModeNet --|> TNEANet
    TModeNet --> TMMNet : "MMNet*"
    TCrossNet --> TMMNet : "Net*"
```

Sources: [snap-core/mmnet.h:1-121](), [snap-core/mmnet.h:126-280]()

---

## TMMNet: The Container

`TMMNet` is the root object. It maintains a registry of all modes (as `TModeNetH`) and all cross-nets (as `CrossNetH`). Each mode and each cross-net is assigned a numeric ID internally; names are mapped to IDs for external use.

The pointer `PMMNet = TPt<TMMNet>` is the standard managed pointer type.

**Key responsibilities:**

| Responsibility | Mechanism |
|---|---|
| Mode registry | `TModeNetH : THash<TInt, TModeNet>` |
| Cross-net registry | `CrossNetH : THash<TInt, TCrossNet>` |
| Name-to-ID mapping | Internal hash maps for mode and cross-net names |
| Coordinating edge adds/deletes | `TCrossNet::AddEdge` calls back into `TMMNet` to locate mode nets by ID |
| Serialization | `Save(TSOut&)` / `Load(TSIn&)` on the whole structure |

Sources: [snap-core/mmnet.cpp:233-242](), [snap-core/mmnet.cpp:305-307]()

---

## TModeNet: Single-Mode Node Set

`TModeNet` extends `TNEANet` ([snap-core/mmnet.h:19]()). It stores all nodes belonging to one mode. Intra-mode edges (edges between two nodes of the same mode that are **not** mediated by a cross-net) are handled through the inherited `TNEANet` edge API.

In addition to its inherited structure, `TModeNet` adds:

- **`ModeId : TInt`** — the numeric ID of this mode within the parent `TMMNet`.
- **`MMNet : TMMNet*`** — a back-pointer to the parent.
- **`NeighborTypes : THash<TStr, TBool>`** — maps each `CrossNet` name that involves this mode to a boolean `hasSingleVector`. When `hasSingleVector` is `true`, one `TIntV` attribute stores all neighboring edge IDs. When `false` (directed, same-mode cross-net), two separate `TIntV` attributes are used with `:SRC` and `:DST` suffixes.

### NeighborTypes and Attribute Naming

The internal method `GetNeighborCrossName` ([snap-core/mmnet.cpp:3-12]()) determines the attribute key under which edge IDs are stored on each node:

| Cross-net type | Attribute name on source node | Attribute name on destination node |
|---|---|---|
| Undirected (any modes) | `CrossNetName` | `CrossNetName` |
| Directed, Mode1 ≠ Mode2 | `CrossNetName` | `CrossNetName` |
| Directed, Mode1 == Mode2 | `CrossNetName:SRC` | `CrossNetName:DST` |

The `hasSingleVector` flag (stored in `NeighborTypes`) encodes which case applies: `hasSingleVector = (!isDir || !sameMode)`.

Sources: [snap-core/mmnet.h:41-50](), [snap-core/mmnet.cpp:3-12](), [snap-core/mmnet.cpp:89-95]()

### TModeNet Custom Iterator

`TModeNet::TNodeI` extends `TNEANet::TNodeI` and adds convenience methods available during iteration:

- `GetNeighborsByCrossNet(Name, Neighbors, isOutEId)` — retrieves edge IDs for the named cross-net.
- `GetCrossNetNames(Names)` — lists all cross-net names this mode participates in.

[snap-core/mmnet.h:24-40]()

---

## TCrossNet: Cross-Mode Edges

`TCrossNet` stores all edges between two modes (identified by `Mode1` and `Mode2`) under a single named relationship. It does **not** inherit from any graph type; it is its own edge-store with a small set of typed attribute columns.

### Internal Data Layout

```mermaid
classDiagram
    class TCrossNet {
        +CrossH : "THash(TInt, TCrossEdge)"
        +MxEId : TInt
        +Mode1 : TInt
        +Mode2 : TInt
        +IsDirect : TBool
        +CrossNetId : TInt
        +Net : "TMMNet*"
        +KeyToIndexTypeE : TStrIntPrH
        +IntDefaultsE : "THash(TStr, TInt)"
        +StrDefaultsE : "THash(TStr, TStr)"
        +FltDefaultsE : "THash(TStr, TFlt)"
        +VecOfIntVecsE : "TVec(TIntV)"
        +VecOfStrVecsE : "TVec(TStrV)"
        +VecOfFltVecsE : "TVec(TFltV)"
    }
    class TCrossEdge {
        +EId : TInt
        +SrcNId : TInt
        +DstNId : TInt
        +GetId() int
        +GetSrcNId() int
        +GetDstNId() int
    }
    class TCrossEdgeI {
        +CrossHI : "THashIter"
        +Graph : "TCrossNet*"
        +GetId() int
        +GetSrcNId() int
        +GetDstNId() int
        +GetSrcModeId() int
        +GetDstModeId() int
        +IsDirected() bool
    }
    TCrossNet "1" --> "*" TCrossEdge : "CrossH"
    TCrossNet "1" --> "1" TCrossEdgeI : "iterator"
```

Sources: [snap-core/mmnet.h:126-280]()

### Attribute Storage on Cross-Net Edges

Edge attributes in `TCrossNet` use a columnar layout mirroring `TNEANet`'s edge attribute storage. Three typed column stores are maintained:

| Field | Type | Purpose |
|---|---|---|
| `VecOfIntVecsE` | `TVec<TIntV>` | One `TIntV` per integer attribute, indexed by edge key ID |
| `VecOfStrVecsE` | `TVec<TStrV>` | One `TStrV` per string attribute |
| `VecOfFltVecsE` | `TVec<TFltV>` | One `TFltV` per float attribute |
| `KeyToIndexTypeE` | `TStrIntPrH` | Maps attribute name → (type code, column index) |
| `IntDefaultsE` | `THash<TStr, TInt>` | Per-attribute integer defaults |

The attribute API mirrors `TNEANet`'s edge API:

- `AddIntAttrDatE(EId, value, attr)` — set integer attribute on an edge.
- `AddStrAttrDatE(EId, value, attr)` — set string attribute.
- `AddFltAttrDatE(EId, value, attr)` — set float attribute.
- `GetIntAttrDatE(EId, attr)` — retrieve integer attribute.
- Attribute column iterators: `TAIntI`, `TAStrI`, `TAFltI`.

Sources: [snap-core/mmnet.h:248-270](), [snap-core/mmnet.cpp:470-540]()

---

## Adding and Deleting Edges

`TCrossNet::AddEdge` is the primary operation that ties the whole system together. It must:

1. Reserve a new edge ID.
2. Look up `Mode1` and `Mode2` node sets via the parent `TMMNet`.
3. Validate that both endpoint nodes exist.
4. Store the `TCrossEdge` record in `CrossH`.
5. Append the new `EId` to the appropriate `TIntV` attribute on both the source node (in Mode1's `TModeNet`) and the destination node (in Mode2's `TModeNet`).
6. Initialize default values in all attribute columns.

**AddEdge data flow diagram:**

```mermaid
sequenceDiagram
    participant Caller
    participant CN as "TCrossNet"
    participant MMN as "TMMNet"
    participant M1 as "TModeNet(Mode1)"
    participant M2 as "TModeNet(Mode2)"

    Caller->>CN: "AddEdge(srcNId, dstNId)"
    CN->>MMN: "TModeNetH.GetDat(Mode1)"
    MMN-->>CN: "M1"
    CN->>MMN: "TModeNetH.GetDat(Mode2)"
    MMN-->>CN: "M2"
    CN->>M1: "IsNode(srcNId)"
    CN->>M2: "IsNode(dstNId)"
    CN->>CN: "CrossH.AddDat(EId, TCrossEdge)"
    CN->>MMN: "GetCrossName(CrossNetId)"
    MMN-->>CN: "CrossNetName"
    CN->>M1: "AddNeighbor(srcNId, EId, true, CrossNetName, ...)"
    Note over M1: "AppendIntVAttrDatN on CrossNetName or CrossNetName:SRC"
    CN->>M2: "AddNeighbor(dstNId, EId, false, CrossNetName, ...)"
    Note over M2: "AppendIntVAttrDatN on CrossNetName or CrossNetName:DST"
    CN->>CN: "Initialize attribute column slots"
    CN-->>Caller: "EId"
```

Sources: [snap-core/mmnet.cpp:233-298]()

`TCrossNet::DelEdge(EId)` reverses this: it retrieves the edge, calls `DelNeighbor` on both mode nets to remove the `EId` from their attribute vectors, clears attribute column slots, and removes the entry from `CrossH`. ([snap-core/mmnet.cpp:301-323]())

---

## GetNeighborsByCrossNet

This is the primary way to query which edges (and thus which neighboring nodes) connect a given node to nodes in another mode.

**Signature (on `TModeNet`):**

```
void GetNeighborsByCrossNet(const int& NId, TStr& Name, TIntV& Neighbors, const bool isOutEId=false) const
```

**Signature (on `TModeNet::TNodeI`):**

```
void GetNeighborsByCrossNet(TStr& Name, TIntV& Neighbors, const bool isOutEId=false)
```

**Parameters:**

| Parameter | Meaning |
|---|---|
| `NId` | Node whose neighbors to query |
| `Name` | Name of the `TCrossNet` to look up |
| `Neighbors` | Output: vector of **edge IDs** (not node IDs) |
| `isOutEId` | When the cross-net is directed and same-mode, `true` = out-edges, `false` = in-edges |

The returned `TIntV` contains edge IDs (not neighbor node IDs). To obtain the actual neighbor node ID for each edge, retrieve the `TCrossEdge` from the corresponding `TCrossNet`.

**Internal logic** ([snap-core/mmnet.cpp:113-122]()):

```mermaid
flowchart TD
    A["GetNeighborsByCrossNet(NId, Name, Neighbors, isOutEId)"]
    B{"NeighborTypes(Name) == hasSingleVector?"}
    C["GetIntVAttrDatN(NId, Name)"]
    D["GetNeighborCrossName(Name, isOutEId, true, true) → Name:SRC or Name:DST"]
    E["GetIntVAttrDatN(NId, directionalName)"]
    F["Return Neighbors"]

    A --> B
    B -- "true (undirected or cross-mode)" --> C
    B -- "false (directed, same-mode)" --> D
    D --> E
    C --> F
    E --> F
```

Sources: [snap-core/mmnet.cpp:113-122]()

---

## Deleting Nodes

`TModeNet::DelNode(NId)` ([snap-core/mmnet.cpp:64-83]()) must cascade deletions. For each cross-net associated with this mode:

1. Retrieve all out-edge IDs for the node via `GetNeighborsByCrossNet(..., isOutEId=true)`.
2. Call `TCrossNet::DelEdge` for each.
3. For directed same-mode cross-nets, also retrieve and delete in-edges.
4. Finally, call `TNEANet::DelNode(NId)` to remove the node and its intra-mode edges.

This ensures no dangling edge IDs remain in the attribute vectors of neighboring nodes.

Sources: [snap-core/mmnet.cpp:64-83]()

---

## Serialization

All three classes support binary serialization via the standard `TSIn`/`TSOut` stream interface.

| Class | Save method | Load constructor |
|---|---|---|
| `TModeNet` | `Save(TSOut&)` — calls `TNEANet::Save`, then saves `ModeId` and `NeighborTypes` | `TModeNet(TSIn&)` |
| `TCrossNet` | `Save(TSOut&)` — saves `CrossH`, `MxEId`, mode IDs, `IsDirect`, attribute columns | `TCrossNet(TSIn&)` |
| `TMMNet` | `Save(TSOut&)` | `TMMNet(TSIn&)` / `TMMNet::Load(TSIn&)` |

Shared memory loading is supported for `TModeNet` via `LoadShM(TShMIn&)`, which calls `TNEANet::LoadNetworkShM` and then loads `ModeId` and `NeighborTypes`. Parent pointers (`MMNet*` and `Net*`) are set to `NULL` after a shared-memory load and must be reconnected explicitly.

Sources: [snap-core/mmnet.h:60-69](), [snap-core/mmnet.h:279-310]()

---

## Summary of Key Types

| Symbol | File | Role |
|---|---|---|
| `TMMNet` | `snap-core/mmnet.h` | Root container; owns all modes and cross-nets |
| `PMMNet` | `snap-core/mmnet.h` | `TPt<TMMNet>` — managed pointer |
| `TModeNet` | `snap-core/mmnet.h` | One node type, extends `TNEANet`; stores neighbor edge ID lists as `TIntV` attributes |
| `TCrossNet` | `snap-core/mmnet.h` | One edge type between two modes; stores typed attribute columns |
| `TCrossEdge` | `snap-core/mmnet.h` | Single edge record: `EId`, `SrcNId`, `DstNId` |
| `TCrossEdgeI` | `snap-core/mmnet.h` | Forward iterator over `TCrossNet` edges |
| `NeighborTypes` | `snap-core/mmnet.h` | Per-mode hash: cross-net name → `hasSingleVector` flag |
| `GetNeighborsByCrossNet` | `snap-core/mmnet.cpp` | Retrieves edge IDs connecting a node to its cross-net neighbors |
| `GetNeighborCrossName` | `snap-core/mmnet.cpp` | Computes the attribute key (with optional `:SRC`/`:DST` suffix) |

---

# Page: Multi-threaded Graph Variants: TNGraphMP and TNEANetMP

# Multi-threaded Graph Variants: TNGraphMP and TNEANetMP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doxygen/Doxyfile-dev](doxygen/Doxyfile-dev)
- [doxygen/Doxyfile-user](doxygen/Doxyfile-user)
- [doxygen/Makefile](doxygen/Makefile)
- [snap-core/doc/Snap.h.txt](snap-core/doc/Snap.h.txt)
- [snap-core/doc/graphmp.h.txt](snap-core/doc/graphmp.h.txt)
- [snap-core/doc/networkmp.h.txt](snap-core/doc/networkmp.h.txt)
- [snap-core/doc/table.h.txt](snap-core/doc/table.h.txt)
- [snap-core/graphmp.cpp](snap-core/graphmp.cpp)
- [snap-core/graphmp.h](snap-core/graphmp.h)
- [snap-core/networkmp.cpp](snap-core/networkmp.cpp)
- [snap-core/networkmp.h](snap-core/networkmp.h)
- [snap-exp/graphmp-exp.h](snap-exp/graphmp-exp.h)
- [snap-exp/mmgraph-exp.cpp](snap-exp/mmgraph-exp.cpp)
- [snap-exp/mmgraph-exp.h](snap-exp/mmgraph-exp.h)
- [test/table/soc-LiveJournal1_small.txt](test/table/soc-LiveJournal1_small.txt)
- [test/test-TTable.cpp](test/test-TTable.cpp)

</details>



## Purpose and Scope

This page documents `TNGraphMP` and `TNEANetMP`, the OpenMP-enabled graph types in SNAP designed for parallel graph construction and traversal on multi-core hardware. These types mirror the single-threaded `TNGraph` and `TNEANet` (see [3.1](#3.1) and [3.2](#3.2)) but substitute standard hash maps with thread-safe hash maps from glib-core (see [9.1](#9.1)), enabling concurrent node and edge insertion.

These types are only available when the codebase is compiled with `GCC_ATOMIC` support. For build configuration details, see [2](#2).

---

## Build-time Availability

Both classes are wrapped in a preprocessor guard:

```
#ifdef GCC_ATOMIC
  // TNGraphMP and TNEANetMP defined here
#endif
```

Sources: [snap-core/graphmp.h:1-4](), [snap-core/networkmp.h:1-8]()

This guard is activated by passing `-DGCC_ATOMIC` during compilation with a GCC toolchain that supports `__sync_*` or `__atomic_*` builtins. Without this flag, neither type is defined, and code that references them will fail to compile. Test code using these types is similarly guarded — see `test/test-TTable.cpp` lines 144–166.

---

## TNGraphMP

### Overview

`TNGraphMP` is a directed graph (no edge attributes, at most one edge per directed pair) backed by a thread-safe hash map. It is defined in [snap-core/graphmp.h:13-225]().

| Property | Value |
|---|---|
| Edge type | Directed, no parallel edges |
| Edge IDs | None (always returns `-1`) |
| Node attributes | None |
| Edge attributes | None |
| Pointer type | `PNGraphMP` (`TPt<TNGraphMP>`) |
| Thread-safe hash | `THashMP<TInt, TNode>` |

Sources: [snap-core/graphmp.h:1-241](), [snap-core/doc/graphmp.h.txt:98-191]()

### Internal Structure

**Class diagram: TNGraphMP internals**

```mermaid
classDiagram
    class TNGraphMP {
        +TInt MxNId
        +THashMP~TInt_TNode~ NodeH
        +AddNode(NId) int
        +AddNodeUnchecked(NId) int
        +AddEdge(SrcNId, DstNId) int
        +AddEdgeUnchecked(SrcNId, DstNId) int
        +AddOutEdge1(SrcIdx, SrcNId, DstNId) int
        +AddInEdge1(DstIdx, SrcNId, DstNId) int
        +AddOutEdge2(SrcNId, DstNId)
        +AddInEdge2(SrcNId, DstNId)
        +AddNodeWithEdges(NId, InNIdV, OutNIdV)
        +Reserve(Nodes, Edges)
        +SetNodes(Length)
        +ReserveNodeDegs(Idx, InDeg, OutDeg)
        +SortNodeAdjV()
        +IsOk(ThrowExcept) bool
    }
    class TNode {
        +TInt Id
        +TIntV InNIdV
        +TIntV OutNIdV
        +GetId() int
        +GetInDeg() int
        +GetOutDeg() int
        +SortNIdV()
    }
    class TNodeI {
        +THashMP_TIter NodeHI
        +GetId() int
        +GetInNId(NodeN) int
        +GetOutNId(NodeN) int
        +GetNbrNId(NodeN) int
    }
    class TEdgeI {
        +TNodeI CurNode
        +TNodeI EndNode
        +int CurEdge
        +GetSrcNId() int
        +GetDstNId() int
    }
    TNGraphMP "1" --o "n" TNode : "NodeH"
    TNGraphMP ..> TNodeI
    TNGraphMP ..> TEdgeI
```

Sources: [snap-core/graphmp.h:13-225]()

Each `TNode` stores sorted `TIntV InNIdV` and `TIntV OutNIdV` (neighbor IDs, not edge IDs). The `THashMP` is the thread-safe analog of `THash`, providing atomic key insertion.

### Node and Edge API

| Method | Behavior |
|---|---|
| `AddNode(int NId = -1)` | Adds node; asserts NId is not already present; auto-assigns if `-1` |
| `AddNodeUnchecked(int NId)` | Returns existing node silently if present, no abort |
| `AddNode(NId, InNIdV, OutNIdV)` | Adds node with pre-built neighbor lists (sorted automatically) |
| `AddNode(NId, Pool, SrcVId, DstVId)` | Adds node from a `TVecPool<TInt>` (zero-copy adjacency) |
| `AddEdge(SrcNId, DstNId)` | Checks both nodes exist; returns `-2` if edge already present |
| `AddEdgeUnchecked(SrcNId, DstNId)` | Appends to adjacency lists without duplicate or existence checks |
| `AddOutEdge1(SrcIdx, SrcNId, DstNId)` | Atomically creates source node if needed (phase 1 of two-phase add) |
| `AddInEdge1(DstIdx, SrcNId, DstNId)` | Atomically creates destination node if needed (phase 1) |
| `AddOutEdge2(SrcNId, DstNId)` | Appends `DstNId` to source out-list using `AddMP` (phase 2) |
| `AddInEdge2(SrcNId, DstNId)` | Appends `SrcNId` to destination in-list using `AddMP` (phase 2) |
| `AddNodeWithEdges(NId, InNIdV, OutNIdV)` | Bulk node add using hash index (for post-partition construction) |
| `DelNode(NId)` | Declared but body is a no-op (`#if 0` block) |
| `DelEdge(SrcNId, DstNId, IsDir)` | Removes edge by binary search and deletion from sorted lists |

Sources: [snap-core/graphmp.h:135-181](), [snap-core/graphmp.cpp:10-145]()

### Consistency Check

`IsOk(bool ThrowExcept = true)` iterates over all nodes and verifies:
- In- and out-neighbor lists are sorted.
- No duplicate entries in either list.
- All referenced neighbors exist in the graph.

Sources: [snap-core/graphmp.cpp:160-204]()

---

## TNEANetMP

### Overview

`TNEANetMP` is a directed multigraph with typed node and edge attributes, backed by thread-safe hash maps. It is the parallel counterpart of `TNEANet` (see [3.2](#3.2)). Defined in [snap-core/networkmp.h:12-600+]().

| Property | Value |
|---|---|
| Edge type | Directed multigraph (parallel edges allowed) |
| Edge IDs | Explicit integer IDs |
| Node attributes | `int`, `str`, `flt` (columnar storage) |
| Edge attributes | `int`, `str`, `flt` (columnar storage) |
| Pointer type | `PNEANetMP` (`TPt<TNEANetMP>`) |
| Thread-safe hashes | `THashMP<TInt, TNode>`, `THashMP<TInt, TEdge>` |

Sources: [snap-core/networkmp.h:1-16](), [snap-core/doc/networkmp.h.txt:1-16]()

### Internal Structure

**Class diagram: TNEANetMP internals**

```mermaid
classDiagram
    class TNEANetMP {
        +TInt MxNId
        +TInt MxEId
        +THashMP~TInt_TNode~ NodeH
        +THashMP~TInt_TEdge~ EdgeH
        +TStrIntPrH KeyToIndexTypeN
        +TStrIntPrH KeyToIndexTypeE
        +THashMP~TStr_TInt~ IntDefaultsN
        +THashMP~TStr_TStr~ StrDefaultsN
        +THashMP~TStr_TFlt~ FltDefaultsN
        +TVec~TIntV~ VecOfIntVecsN
        +TVec~TStrV~ VecOfStrVecsN
        +TVec~TFltV~ VecOfFltVecsN
        +TVec~TIntV~ VecOfIntVecsE
        +TVec~TStrV~ VecOfStrVecsE
        +TVec~TFltV~ VecOfFltVecsE
        +AddNode(NId) int
        +AddNodeWithEdges(NId, InEIdV, OutEIdV)
        +AddEdge(SrcNId, DstNId, EId) int
        +AddEdgeUnchecked(EId, SrcNId, DstNId)
        +AddIntAttrDatN(NId, Val, AttrName) int
        +AddIntAttrDatE(EId, Val, AttrName) int
    }
    class TNode {
        +TInt Id
        +TIntV InEIdV
        +TIntV OutEIdV
    }
    class TEdge {
        +TInt Id
        +TInt SrcNId
        +TInt DstNId
    }
    class TAIntI {
        +TIntVecIter HI
        +bool isNode
        +TStr attr
        +GetDat() TInt
        +IsDeleted() bool
    }
    TNEANetMP "1" --o "n" TNode : "NodeH"
    TNEANetMP "1" --o "n" TEdge : "EdgeH"
    TNEANetMP ..> TAIntI
```

Sources: [snap-core/networkmp.h:17-260]()

Unlike `TNGraphMP`, where `TNode` stores neighbor IDs directly, `TNEANetMP::TNode` stores vectors of **edge IDs** (`InEIdV`, `OutEIdV`). Neighbor lookup requires a secondary `EdgeH` lookup.

Attribute data is stored in a **columnar vector-of-vectors** layout identical to `TNEANet`:
- `KeyToIndexTypeN` maps each attribute name to a `(TypeEnum, VecIndex)` pair.
- `VecOfIntVecsN[VecIndex][NodeKeyId]` holds the value for a given node.

### Node and Edge API

| Method | Behavior |
|---|---|
| `AddNode(int NId = -1)` | Adds node; initializes attribute columns to defaults |
| `AddNodeWithEdges(NId, InEIdV, OutEIdV)` | Adds node and moves pre-built edge ID lists into `TNode` (parallel-safe via `AddKey13`) |
| `AddEdge(SrcNId, DstNId, EId = -1)` | Adds edge; updates attribute columns; not parallel-safe by itself |
| `AddEdgeUnchecked(EId, SrcNId, DstNId)` | Inserts into `EdgeH` by hash index without attribute column update (use for bulk parallel construction) |
| `SetNodes(Length)` | Pre-allocates the node hash table length |
| `SetEdges(Length)` | Pre-allocates the edge hash table length |
| `Reserve(Nodes, Edges)` | Calls `NodeH.Gen` and `EdgeH.Gen` |
| `IsNode(NId)` | `NodeH.IsKey(NId)` |
| `IsEdge(EId)` | `EdgeH.IsKey(EId)` |

Sources: [snap-core/networkmp.h:306-330](), [snap-core/networkmp.cpp:271-443]()

### Attribute API

`TNEANetMP` mirrors the `TNEANet` attribute interface. Attribute names are registered with schema methods and values are accessed via typed methods.

**Node attribute methods:**

| Method | Description |
|---|---|
| `AddIntAttrN(AttrName, DefaultVal)` | Registers int attribute for nodes |
| `AddStrAttrN(AttrName, DefaultVal)` | Registers str attribute for nodes |
| `AddFltAttrN(AttrName, DefaultVal)` | Registers flt attribute for nodes |
| `AddIntAttrDatN(NId, Val, AttrName)` | Sets int attribute value on node |
| `GetIntAttrDatN(NId, AttrName)` | Gets int attribute value on node |
| `BegNAIntI(attr)` / `EndNAIntI(attr)` | Iterator over all node int attribute values |
| `GetNAIntI(attr, NId)` | Iterator positioned at node NId |

**Edge attribute methods** follow the same pattern with `E` suffix: `AddIntAttrDatE`, `GetIntAttrDatE`, `BegEAIntI`, etc.

**Attribute iterators** (`TAIntI`, `TAStrI`, `TAFltI`) expose `GetDat()` to read the current value and `IsDeleted()` to check if the value equals the registered default.

Sources: [snap-core/networkmp.h:157-224](), [snap-core/networkmp.h:329-600]()

---

## Parallel Construction Patterns

### TNGraphMP: Two-Phase Edge Insertion

The intended parallel construction pattern for `TNGraphMP` uses a two-phase approach separated by an OpenMP parallel section:

**Parallel graph construction flow for TNGraphMP**

```mermaid
flowchart TD
    A["Reserve(Nodes, Edges)"] --> B["ReserveNodeDegs(Idx, InDeg, OutDeg) for each slot"]
    B --> C["Parallel Phase 1: AddOutEdge1 + AddInEdge1\n(atomic node slot allocation in THashMP)"]
    C --> D["Parallel Phase 2: AddOutEdge2 + AddInEdge2\n(AddMP appends to adjacency lists)"]
    D --> E["SortNodeAdjV()\n(sort all InNIdV and OutNIdV)"]
    E --> F["IsOk()\n(validate consistency)"]
```

- `AddOutEdge1` and `AddInEdge1` each call `NodeH.AddKey12(Idx, NId, Found)` — an atomic operation that assigns a hash slot if the node is new.
- `AddOutEdge2` and `AddInEdge2` call `NodeH[KeyId].OutNIdV.AddMP(DstNId)` / `InNIdV.AddMP(SrcNId)` — the `AddMP` method on `TIntV` is a thread-safe append.
- After parallel insertion, adjacency lists are **not sorted**. `SortNodeAdjV()` must be called before any binary-search-based lookup.

Sources: [snap-core/graphmp.cpp:234-288](), [snap-core/graphmp.h:205-214]()

### TNGraphMP: Bulk Node-with-Edges Construction

`AddNodeWithEdges(NId, InNIdV, OutNIdV)` provides an alternative bulk path that uses `NodeH.AddKey13(NodeIdx, NId)` — direct slot insertion by pre-computed hash index — and `MoveFrom` to transfer pre-built adjacency lists with zero copies.

Sources: [snap-core/graphmp.cpp:282-288]()

### TNEANetMP: Node and Edge Parallel Add

`TNEANetMP` exposes similar bulk helpers:

```mermaid
flowchart TD
    A["Reserve(Nodes, Edges)"] --> B["AddIntAttrN / AddFltAttrN / AddStrAttrN\n(define attribute schema)"]
    B --> C["Parallel: AddNodeWithEdges(NId, InEIdV, OutEIdV)\n(NodeH.AddKey13 + MoveFrom)"]
    C --> D["Parallel: AddEdgeUnchecked(EId, SrcNId, DstNId)\n(EdgeH.AddKey13 — no attribute column update)"]
    D --> E["AddIntAttrDatN / AddIntAttrDatE\n(populate attributes after construction)"]
```

`AddEdgeUnchecked` only inserts into `EdgeH`; it does **not** update the per-edge attribute columns (`VecOfIntVecsE`, etc.). Attribute values must be populated separately. The node's `InEIdV`/`OutEIdV` lists are populated by `AddNodeWithEdges`, not by `AddEdgeUnchecked`.

Sources: [snap-core/networkmp.cpp:319-326](), [snap-core/networkmp.cpp:438-443]()

---

## Integration with TTable: ToGraphMP

A parallel table-to-graph conversion function `TSnap::ToGraphMP<PNGraphMP>` is available when `GCC_ATOMIC` is defined. It reads a `TTable` and constructs a `TNGraphMP` in parallel using multiple threads.

From `test/test-TTable.cpp`:

```
PNGraphMP Graph = TSnap::ToGraphMP<PNGraphMP>(T1, S[0].GetVal1(), S[1].GetVal1());
```

The resulting graph has the same node and edge counts as the equivalent sequential `TSnap::ToGraph<PNGraph>` call.

For details on `TTable` and the conversion pipeline, see [4.1](#4.1) and [4.3](#4.3).

Sources: [test/test-TTable.cpp:144-166]()

---

## Comparison: MP Variants vs. Standard Variants

```mermaid
flowchart LR
    subgraph "Standard (snap-core/graph.h, network.h)"
        TNGraph["TNGraph\n(THash-based)"]
        TNEANet["TNEANet\n(THash-based)"]
    end
    subgraph "MP Variants (snap-core/graphmp.h, networkmp.h)"
        TNGraphMP["TNGraphMP\n(THashMP-based)"]
        TNEANetMP["TNEANetMP\n(THashMP-based)"]
    end
    TNGraph -. "same interface" .-> TNGraphMP
    TNEANet -. "same interface" .-> TNEANetMP
```

| Feature | `TNGraph` | `TNGraphMP` | `TNEANet` | `TNEANetMP` |
|---|---|---|---|---|
| Header | `graph.h` | `graphmp.h` | `network.h` | `networkmp.h` |
| Node hash | `THash` | `THashMP` | `THash` | `THashMP` |
| Edge hash | — | — | `THash` | `THashMP` |
| `AddEdgeUnchecked` | No | Yes | No | Yes |
| `AddNodeUnchecked` | No | Yes | No | No |
| `AddNodeWithEdges` | No | Yes | No | Yes |
| `DelNode` implemented | Yes | No-op | Yes | Commented out |
| `Defrag` implemented | Yes | No-op | Yes | Partial |
| Requires `GCC_ATOMIC` | No | Yes | No | Yes |
| Edge attribute columns | No | No | Yes | Yes |

Sources: [snap-core/graphmp.h:104-240](), [snap-core/networkmp.h:245-260](), [snap-core/graphmp.cpp:68-87](), [snap-core/networkmp.cpp:328-386]()

---

## Limitations

- **No deletion**: `TNGraphMP::DelNode` body is wrapped in `#if 0` and is a no-op. `TNEANetMP::DelNode` and `DelEdge` bodies are fully commented out. These types are designed for **write-once, read-many** parallel workloads.
- **No Defrag**: `TNGraphMP::Defrag` is similarly a no-op (`#if 0` block). The hash tables do not compact.
- **Sorted order required**: After parallel edge insertion using `AddOutEdge2`/`AddInEdge2`, adjacency lists are unsorted. `SortNodeAdjV()` must be called before `IsOk()` or any `IsEdge` check.
- **Attribute columns not updated by unchecked edge add**: `TNEANetMP::AddEdgeUnchecked` bypasses attribute column updates. Only `AddEdge` (the checked version) updates attribute column vectors.
- **GCC only**: The `GCC_ATOMIC` guard makes these types unavailable on MSVC or Clang unless the macro is explicitly defined and `THashMP`'s atomic primitives are satisfied.

Sources: [snap-core/graphmp.cpp:68-87](), [snap-core/graphmp.cpp:149-157](), [snap-core/networkmp.cpp:328-386](), [snap-core/doc/graphmp.h.txt:98-191]()

---

# Page: Table Data and Graph Conversion

# Table Data and Graph Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glib-core/doc/ss.h.txt](glib-core/doc/ss.h.txt)
- [glib-core/ds.h](glib-core/ds.h)
- [glib-core/fl.cpp](glib-core/fl.cpp)
- [glib-core/fl.h](glib-core/fl.h)
- [glib-core/hash.cpp](glib-core/hash.cpp)
- [glib-core/hash.h](glib-core/hash.h)
- [glib-core/ss.cpp](glib-core/ss.cpp)
- [glib-core/ss.h](glib-core/ss.h)
- [snap-core/conv.cpp](snap-core/conv.cpp)
- [snap-core/conv.h](snap-core/conv.h)
- [snap-core/doc/table.h.txt](snap-core/doc/table.h.txt)
- [snap-core/graphmp.cpp](snap-core/graphmp.cpp)
- [snap-core/graphmp.h](snap-core/graphmp.h)
- [snap-core/networkmp.cpp](snap-core/networkmp.cpp)
- [snap-core/networkmp.h](snap-core/networkmp.h)
- [snap-core/table.cpp](snap-core/table.cpp)
- [snap-core/table.h](snap-core/table.h)
- [snap-exp/graphmp-exp.h](snap-exp/graphmp-exp.h)
- [test/table/soc-LiveJournal1_small.txt](test/table/soc-LiveJournal1_small.txt)
- [test/test-TTable.cpp](test/test-TTable.cpp)
- [test/test-shmio.cpp](test/test-shmio.cpp)

</details>



This page covers SNAP's relational table system: how tabular data is stored in memory, how rows are filtered using a predicate tree, and how a populated table is converted into one of SNAP's graph types. The material spans three cooperating subsystems—`TTable`, the predicate classes, and the conversion functions in `conv.h`/`conv.cpp`.

For a detailed reference on `TTable` internals, see [The TTable Class](#4.1). For predicate construction, see [Predicates and Row Filtering](#4.2). For conversion function signatures and aggregation policies, see [Converting Tables to Graphs](#4.3). For the graph types that are the output of conversion, see [Core Graph Data Structures](#3).

---

## System Overview

`TTable` is a column-oriented relational table. Each row represents a potential edge (or node) in a graph. Rows can be filtered using a boolean predicate tree before the table is passed to a conversion function that emits a SNAP graph object.

**Data flow diagram: Table to Graph pipeline**

```mermaid
flowchart LR
  A["Delimited file\n(.tsv/.csv)"] -->|"TTable::LoadSS"| B["TTable\n(snap-core/table.h)"]
  B -->|"Select / Filter\n(TPredicate)"| C["Filtered TTable\n(valid rows only)"]
  C -->|"TSnap::ToGraph\n(conv.h)"| D["PUNGraph / PNGraph"]
  C -->|"TSnap::ToNetwork\n(conv.h)"| E["PNEANet"]
  C -->|"TSnap::LoadMode\n(conv.cpp)"| F["TModeNet"]
  C -->|"TSnap::LoadCrossNet\n(conv.cpp)"| G["TCrossNet"]
```

Sources: [snap-core/table.h:433-476](), [snap-core/conv.h:1-60](), [snap-core/conv.cpp:1-130]()

---

## Column Types and Schema

A table's structure is defined by its `Schema`, a type alias for a vector of `(column name, column type)` pairs.

```
typedef TVec<TPair<TStr, TAttrType>> Schema;
```

`TAttrType` has three values:

| Value   | Meaning              | Storage in TTable            |
|---------|----------------------|------------------------------|
| `atInt` | 32-bit integer       | `TVec<TIntV> IntCols`        |
| `atFlt` | Double-precision float | `TVec<TFltV> FltCols`      |
| `atStr` | String (interned)    | `TVec<TIntV> StrColMaps` + `TTableContext` |

String values are stored as integer keys into a global `TTableContext::StringVals` string pool. The actual string for column `c` at row `r` is `Context->StringVals.GetKey(StrColMaps[c][r])`.

Sources: [snap-core/table.h:261-262](), [snap-core/table.h:541-553](), [snap-core/doc/table.h.txt:19-22]()

---

## Core Classes

**Class relationship diagram**

```mermaid
classDiagram
  class TTableContext {
    +TStrHash~TInt,TBigStrPool~ StringVals
    +AddStr(Key) TInt
    +GetStr(KeyId) TStr
    +Load(SIn)
    +Save(SOut)
    +LoadShM(ShMIn)
  }
  class TTable {
    +Schema Sch
    +TVec~TIntV~ IntCols
    +TVec~TFltV~ FltCols
    +TVec~TIntV~ StrColMaps
    +TIntV Next
    +TInt NumRows
    +TInt NumValidRows
    +LoadSS(Schema, InFNm, Context, ...) PTable
    +SaveSS(OutFNm)
    +Save(SOut)
    +Select(TPredicate, TIntV, RemoveNonSelect)
    +ToGraphSequence(...)
    +BuildGraph(RowIds, AggrPolicy) PNEANet
  }
  class TRowIterator {
    +TInt CurrRowIdx
    +GetIntAttr(ColIdx) TInt
    +GetFltAttr(ColIdx) TFlt
    +GetStrAttr(ColIdx) TStr
    +operator++()
  }
  class TRowIteratorWithRemove {
    +RemoveNext()
    +GetNextIntAttr(ColIdx) TInt
  }
  class TTableIterator {
    +TVec~PTable~ PTableV
    +Next() PTable
    +HasNext() bool
  }
  TTable --> TTableContext : "Context*"
  TTable --> TRowIterator : "BegRI() / EndRI()"
  TTable --> TRowIteratorWithRemove : "BegRIWR() / EndRIWR()"
  TTableIterator --> TTable
```

Sources: [snap-core/table.h:178-207](), [snap-core/table.h:326-430](), [snap-core/table.h:481-580]()

---

### TTableContext

`TTableContext` ([snap-core/table.h:180-207]()) is a shared string pool. All `TTable` instances that participate in the same session share one context. Strings are interned: adding the same string twice returns the same integer key.

```
TTableContext Context;
TInt KeyId = Context.AddStr("hello");   // returns 0 on first call
TStr s     = Context.GetStr(KeyId);     // returns "hello"
```

The context can be serialized with `Save(TSOut&)` and deserialized with `Load(TSIn&)`, or memory-mapped read-only with `LoadShM(TShMIn&)`.

---

### Row Validity and the `Next` Vector

Rows are never physically deleted; instead, a sentinel value marks them logically removed. The `Next` vector ([snap-core/table.h:549]()) stores the index of the next **valid** row, forming a linked list:

- `Next[i] >= 0` → row `i` is valid; `Next[i]` is its successor.
- `Next[i] == TTable::Last` (`-1`) → row `i` is valid and is the last row.
- `Next[i] == TTable::Invalid` (`-2`) → row `i` has been logically deleted.

`TRowIterator` follows this linked list. The conversion functions in `conv.h` iterate using a raw `for` loop over the physical `Next` array and skip `Invalid` entries.

Sources: [snap-core/table.cpp:126-127](), [snap-core/doc/table.h.txt:15-16](), [snap-core/conv.h:17-27]()

---

## Predicate System

Filtering is expressed as a binary tree of `TPredicateNode` objects evaluated by `TPredicate::Eval()`.

**Predicate class hierarchy**

```mermaid
classDiagram
  class TAtomicPredicate {
    +TAttrType Type
    +TBool IsConst
    +TPredComp Compare
    +TStr Lvar
    +TStr Rvar
    +TInt IntConst
    +TFlt FltConst
    +TStr StrConst
  }
  class TPredicateNode {
    +TPredOp Op
    +TBool Result
    +TAtomicPredicate Atom
    +TPredicateNode* Parent
    +TPredicateNode* Left
    +TPredicateNode* Right
    +AddLeftChild(Child)
    +AddRightChild(Child)
    +GetVariables(Variables)
  }
  class TPredicate {
    +THash~TStr,TInt~ IntVars
    +THash~TStr,TFlt~ FltVars
    +THash~TStr,TStr~ StrVars
    +TPredicateNode* Root
    +SetIntVal(VarName, VarVal)
    +SetFltVal(VarName, VarVal)
    +SetStrVal(VarName, VarVal)
    +Eval() TBool
    +EvalAtomicPredicate(Atom) TBool
  }
  TPredicate --> TPredicateNode : "Root*"
  TPredicateNode --> TAtomicPredicate : "Atom (at leaf)"
  TPredicateNode --> TPredicateNode : "Left*, Right*"
```

Sources: [snap-core/table.h:4-136]()

### Operators

`TPredOp` (logical): `NOT`, `AND`, `OR`, `NOP`

`TPredComp` (comparison): `LT`, `LTE`, `EQ`, `NEQ`, `GTE`, `GT`, `SUBSTR`, `SUPERSTR`

`SUBSTR` and `SUPERSTR` apply only to `atStr` columns and use `TStr::IsStrIn`.

### Evaluation

`TPredicate::Eval()` ([snap-core/table.cpp:14-100]()) does an iterative post-order traversal of the `TPredicateNode` tree. Short-circuit evaluation is applied: `AND` skips the right branch if the left is false; `OR` skips the right branch if the left is true.

Before calling `Eval()`, the caller sets variable values via `SetIntVal`, `SetFltVal`, or `SetStrVal`. The `TTable::Select` method drives this loop—for each row it calls these setters with the current row's column values, then calls `Eval()` to decide whether the row survives.

Sources: [snap-core/table.cpp:14-124]()

---

## Loading and Saving Tables

### Loading from delimited files

```
PTable TTable::LoadSS(
    const Schema& S,
    const TStr& InFNm,
    TTableContext* Context,
    const TIntV& RelevantCols,   // empty = all columns
    const char& Separator,       // default '\t'
    TBool HasTitleLine           // default false
)
```

`LoadSS` ([snap-core/table.cpp:757-793]()) dispatches to either `LoadSSSeq` (sequential) or `LoadSSPar` (parallel, Linux + OpenMP only, integer/float columns only). The parallel path uses `TSsParserMP` to divide the file into chunks and fill column arrays concurrently.

### Saving

| Method | Format |
|---|---|
| `SaveSS(OutFNm)` | Tab-delimited text with `#`-prefixed header |
| `SaveBin(OutFNm)` | Binary via `TFOut` + `Save(TSOut&)` |
| `Save(TSOut&)` | Binary stream (column arrays + `ColTypeMap`) |

Binary round-trip: `Save` serializes `IntCols`, `FltCols`, `StrColMaps`, and a `THash<TStr, TPair<TInt,TInt>>` column type map. The `TTableContext` must be separately serialized and passed to the deserialization constructor `TTable(TSIn&, TTableContext*)`.

Sources: [snap-core/table.cpp:757-885]()

---

## Converting Tables to Graphs

The conversion functions live in the `TSnap` namespace and are declared in [snap-core/table.h:433-476]() and implemented in [snap-core/conv.h:1-700]() and [snap-core/conv.cpp:1-130]().

### Function summary

| Function | Output type | Attributes supported |
|---|---|---|
| `ToGraph<PGraph>` | `PUNGraph`, `PNGraph` | None (topology only) |
| `ToNetwork<PGraph>` (full) | `PNEANet` | Edge attrs + src/dst node attrs |
| `ToNetwork<PGraph>` (edge only) | `PNEANet` | Edge attrs only |
| `ToNetwork<PGraph>` (node table) | `PNEANet` | Edge attrs + separate node table |
| `ToGraphMP<PGraphMP>` | `TNGraphMP` | None, parallel (OpenMP) |
| `ToNetworkMP<PGraphMP>` | `TNEANetMP` | Edge + node attrs, parallel |
| `LoadMode` | populates `TModeNet` | Node attrs |
| `LoadCrossNet` | populates `TCrossNet` | Edge attrs |

Sources: [snap-core/table.h:433-476](), [snap-core/conv.h:62-178](), [snap-core/conv.cpp:1-130]()

### ToGraph — sequential, topology only

`ToGraph` ([snap-core/conv.h:7-60]()) makes a single linear pass over the `Next` array (skipping `Invalid` rows). For each valid row it reads `SrcCol` and `DstCol` values and calls `AddNodeUnchecked` + `AddEdgeUnchecked`. Node IDs are:

- **`atInt` columns**: the raw integer value.
- **`atStr` columns**: the integer key in `StrColMaps` (the string pool ID).
- **`atFlt` columns**: auto-assigned integers via `CheckAndAddFltNode`, which maintains a `THash<TFlt,TInt>`.

### ToNetwork — attributed network

`ToNetwork` ([snap-core/conv.h:63-178]()) extends `ToGraph` by:

1. Adding edges with the row index as edge ID (`Graph->AddEdge(SVal, DVal, CurrRowIdx)`).
2. Immediately setting typed edge attributes (`AddIntAttrDatE`, `AddFltAttrDatE`, `AddStrAttrDatE`) from the columns named in `EdgeAttrV`.
3. Accumulating per-node attribute values for src and dst nodes into temporary hashmaps (`NodeIntAttrs`, `NodeFltAttrs`, `NodeStrAttrs`).
4. After the row loop, iterating all nodes and aggregating multi-valued attributes according to `AggrPolicy`.

### Attribute aggregation policy

When the same node appears in multiple rows with different values for a node attribute, `TTable::AggregateVector` ([snap-core/table.h:697-698]()) resolves the conflict using `TAttrAggr`:

| `TAttrAggr` | Behavior |
|---|---|
| `aaMin` | Minimum value |
| `aaMax` | Maximum value |
| `aaFirst` | First encountered |
| `aaLast` | Last encountered |
| `aaMean` | Arithmetic mean |
| `aaMedian` | Median value |
| `aaSum` | Sum |
| `aaCount` | Count of occurrences |

Sources: [snap-core/table.h:257](), [snap-core/conv.h:149-175]()

---

## Parallel Conversion (OpenMP)

When compiled with `GCC_ATOMIC`, two additional parallel conversion paths are available:

### `ToGraphMP` (sort-first algorithm)

`ToGraphMP` ([snap-core/conv.h:192-528]()) is the recommended parallel method:

1. Copy `SrcCol` and `DstCol` into two pairs of flat integer arrays.
2. Parallel sort: one copy sorted by source, one by destination.
3. Compute node-ID offsets within sorted ranges per thread.
4. Merge source and destination node lists into a single `Nodes` triple vector.
5. Parallel construction of adjacency lists (`InVV`, `OutVV`) per node.
6. Call `Graph->AddNodeWithEdges(n, InVV[m], OutVV[m])` for each node.

### `ToGraphMP3` (hash-first algorithm)

`ToGraphMP3` ([snap-core/conv.h:531-692]()) is a less efficient alternative. It hash-dispatches each edge to a bucket, counts degrees, then assigns edges. It is kept for comparison purposes.

### `ToNetworkMP`

`ToNetworkMP` ([snap-core/conv.h:694+]()) follows the same sort-first strategy and also assigns typed attributes after graph construction.

Sources: [snap-core/conv.h:190-692]()

---

## Multimodal and Crossnet Loading

For multimodal graphs (page [3.3](#3.3)):

- `LoadMode(TModeNet&, PTable, NCol, NodeAttrV)` ([snap-core/conv.cpp:14-57]()) populates a `TModeNet` with nodes from a single column, attaching node attributes.
- `LoadCrossNet(TCrossNet&, PTable, SrcCol, DstCol, EdgeAttrV)` ([snap-core/conv.cpp:69-130]()) populates a `TCrossNet` with edges between two mode layers.
- Wrapper functions `LoadModeNetToNet` and `LoadCrossNetToNet` accept a `PMMNet` and a mode/cross name, calling `AddModeNet`/`AddCrossNet` before delegating.

---

## Graph Sequence Generation

`TTable` supports generating a time-series of graphs from a single table by partitioning rows into temporal buckets:

| Method | Partitioning strategy |
|---|---|
| `FillBucketsByWindow(SplitAttr, JumpSize, WindowSize, ...)` | Sliding window over attribute values |
| `FillBucketsByInterval(SplitAttr, SplitIntervals)` | Explicit value intervals |
| `GetGraphsFromSequence(AggrPolicy)` | Returns all graphs at once |
| `GetFirstGraphFromSequence(AggrPolicy)` | Iterator-style start |
| `GetNextGraphFromSequence()` | Iterator-style advance |

Each bucket is a `TIntV` of row IDs. `BuildGraph(RowIds, AggrPolicy)` ([snap-core/table.h:682]()) constructs one `PNEANet` from a bucket, respecting node and edge attribute settings stored in `SrcNodeAttrV`, `DstNodeAttrV`, and `EdgeAttrV`.

Sources: [snap-core/table.h:683-695](), [snap-core/doc/table.h.txt:45-66]()

---

## End-to-End Example (from test suite)

The test file [test/test-TTable.cpp:13-45]() demonstrates a typical workflow:

1. Define a `Schema` with named columns and their types.
2. Call `TTable::LoadSS` with the schema and file path.
3. Access values with `GetIntVal`, `GetStrVal`.
4. Call `SaveSS` to write back to a delimited file.

The test confirms the round-trip preserves row count and individual cell values.

Sources: [test/test-TTable.cpp:1-100]()

---

# Page: The TTable Class

# The TTable Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glib-core/doc/ss.h.txt](glib-core/doc/ss.h.txt)
- [glib-core/ds.h](glib-core/ds.h)
- [glib-core/fl.cpp](glib-core/fl.cpp)
- [glib-core/fl.h](glib-core/fl.h)
- [glib-core/hash.cpp](glib-core/hash.cpp)
- [glib-core/hash.h](glib-core/hash.h)
- [glib-core/ss.cpp](glib-core/ss.cpp)
- [glib-core/ss.h](glib-core/ss.h)
- [snap-core/conv.cpp](snap-core/conv.cpp)
- [snap-core/conv.h](snap-core/conv.h)
- [snap-core/doc/table.h.txt](snap-core/doc/table.h.txt)
- [snap-core/graphmp.cpp](snap-core/graphmp.cpp)
- [snap-core/graphmp.h](snap-core/graphmp.h)
- [snap-core/networkmp.cpp](snap-core/networkmp.cpp)
- [snap-core/networkmp.h](snap-core/networkmp.h)
- [snap-core/table.cpp](snap-core/table.cpp)
- [snap-core/table.h](snap-core/table.h)
- [snap-exp/graphmp-exp.h](snap-exp/graphmp-exp.h)
- [test/table/soc-LiveJournal1_small.txt](test/table/soc-LiveJournal1_small.txt)
- [test/test-TTable.cpp](test/test-TTable.cpp)
- [test/test-shmio.cpp](test/test-shmio.cpp)

</details>



## Purpose and Scope

This page is a reference for `TTable`, SNAP's in-memory relational table with columnar storage, and its associated types: `TTableContext`, `Schema`, `TRowIterator`, `TRowIteratorWithRemove`, and `TTableRow`. It covers how to define a schema, create and populate a table, read and write delimited and binary files, load from shared memory, and iterate over rows.

For how to build predicates that filter rows, see [Predicates and Row Filtering](#4.2). For how to convert a populated `TTable` into a graph, see [Converting Tables to Graphs](#4.3).

---

## Overview

`TTable` stores data in separate per-type column arrays. All string values are deduplicated through a shared `TTableContext` string pool. Rows are linked together by a `Next` vector (not physically contiguous), enabling O(1) logical deletion without compaction.

`PTable` is the reference-counted smart pointer alias for `TTable`, defined as `typedef TPt<TTable> PTable`.

**Diagram: Key types and their relationships**

```mermaid
classDiagram
    class TTable {
        +TTableContext Context_ptr
        +Schema Sch
        +TIntV Next
        +TVecTIntV IntCols
        +TVecTFltV FltCols
        +TVecTIntV StrColMaps
        +THashTStrPair ColTypeMap
        +TInt NumRows
        +TInt NumValidRows
        +TInt FirstValidRow
        +TInt LastValidRow
        +LoadSS() PTable
        +SaveSS(OutFNm)
        +Save(TSOut)
        +SaveBin(OutFNm)
        +AddIntCol(ColName)
        +AddFltCol(ColName)
        +AddStrCol(ColName)
        +BegRI() TRowIterator
        +EndRI() TRowIterator
    }
    class TTableContext {
        +TStrHash StringVals
        +AddStr(Key) TInt
        +GetStr(KeyId) TStr
        +Load(TSIn)
        +Save(TSOut)
        +LoadShM(TShMIn)
    }
    class TRowIterator {
        +TInt CurrRowIdx
        +GetRowIdx() TInt
        +GetIntAttr(Col) TInt
        +GetFltAttr(Col) TFlt
        +GetStrAttr(Col) TStr
    }
    class TRowIteratorWithRemove {
        +TInt CurrRowIdx
        +RemoveNext()
        +GetNextIntAttr(Col) TInt
        +GetNextFltAttr(Col) TFlt
        +GetNextStrAttr(Col) TStr
    }
    class Schema {
        TVec_TPair_TStr_TAttrType
    }
    TTable --> TTableContext : "Context*"
    TTable --> Schema : "Sch"
    TTable ..> TRowIterator : "BegRI / EndRI"
    TTable ..> TRowIteratorWithRemove : "BegRIWR / EndRIWR"
```

Sources: [snap-core/table.h:140-143](), [snap-core/table.h:327-416](), [snap-core/table.h:481-579]()

---

## TTableContext — The Global String Pool

`TTableContext` holds a single `TStrHash<TInt, TBigStrPool>` named `StringVals`. Every string value stored in any `TTable` that shares this context is interned here and referenced by an integer key (`KeyId`).

Multiple tables can share one `TTableContext`, enabling cross-table string identity.

| Method | Description |
|---|---|
| `TTableContext()` | Default constructor, creates empty pool |
| `TTableContext(TSIn& SIn)` | Deserializes from binary stream |
| `AddStr(const TStr& Key) → TInt` | Interns string, returns its `KeyId` |
| `GetStr(const TInt& KeyId) → TStr` | Retrieves string by `KeyId` |
| `Load(TSIn& SIn)` | Loads pool from binary stream |
| `Save(TSOut& SOut)` | Saves pool to binary stream |
| `LoadShM(TShMIn& ShMIn)` | Loads pool from shared memory (read-only) |

**Diagram: How string column values resolve to strings**

```mermaid
flowchart LR
    row["Row r, String Column c"]
    map["StrColMaps[c][r] = KeyId"]
    pool["TTableContext::StringVals\n(TStrHash, TBigStrPool)"]
    str["String value"]

    row --> map
    map -->|"integer key"| pool
    pool -->|"GetKey(KeyId)"| str
```

A `TTable` stores string column data in `StrColMaps[colIndex][rowIndex]` as the integer `KeyId`. The actual string is retrieved via `Context->StringVals.GetKey(KeyId)`. This eliminates per-row string allocation and deduplicates repeated values.

Sources: [snap-core/table.h:180-207](), [snap-core/table.h:552](), [snap-core/doc/table.h.txt:19-22]()

---

## Schema and Column Types

A `Schema` is a `TVec<TPair<TStr, TAttrType>>` — a list of (name, type) pairs defining the columns of a table.

```
typedef TVec<TPair<TStr, TAttrType>> Schema;
```

The three supported column types are:

| `TAttrType` value | C++ type stored | Internal column array |
|---|---|---|
| `atInt` | `TInt` | `IntCols` (`TVec<TIntV>`) |
| `atFlt` | `TFlt` | `FltCols` (`TVec<TFltV>`) |
| `atStr` | `TStr` (via pool) | `StrColMaps` (`TVec<TIntV>`) |

Each schema entry maps to a position within the corresponding type's column array. `ColTypeMap` (a `THash<TStr, TPair<TAttrType, TInt>>`) maps a column name to its type and within-type index.

Sources: [snap-core/table.h:257-262](), [snap-core/table.h:549-553]()

---

## Internal Row Structure: The `Next` Vector

Rows are stored physically at fixed indices in the column arrays. The `Next` vector defines the **logical order** of valid rows as a singly linked list.

| `Next[i]` value | Meaning |
|---|---|
| Another index `j` | Row `i` is followed by row `j` |
| `TTable::Last` (= -1) | Row `i` is the last valid row |
| `TTable::Invalid` (= -2) | Row `i` has been logically deleted |

`FirstValidRow` holds the physical index of the first valid row. Iterators follow the chain: `FirstValidRow → Next[FirstValidRow] → ...` until `Last` is reached.

Logical deletion marks `Next[i] = Invalid` without touching column data. `NumValidRows` counts non-deleted rows; `NumRows` counts all physical slots ever allocated.

Sources: [snap-core/table.h:483-484](), [snap-core/table.h:545-549](), [snap-core/table.cpp:126-127](), [snap-core/doc/table.h.txt:15-17]()

---

## Constructors

| Constructor | Usage |
|---|---|
| `TTable()` | Empty table; allocates its own `TTableContext` |
| `TTable(TTableContext* Context)` | Empty table sharing an existing context |
| `TTable(const Schema& TableSchema, TTableContext* Context)` | Empty table with defined schema |
| `TTable(TSIn& SIn, TTableContext* Context)` | Deserialize from binary stream |
| `TTable(const TIntIntH& H, col1, col2, Context, IsStrKeys)` | Build from integer-keyed hash |
| `TTable(const TIntFltH& H, col1, col2, Context, IsStrKeys)` | Build from float-valued hash |
| `TTable(const TTable& Table, const TIntV& RowIDs)` | Subset of another table by row ids |

All constructors are `protected`; use the static factory `TTable::New(...)` or `TTable::LoadSS(...)` to create `PTable` instances.

Sources: [snap-core/table.cpp:302-453]()

---

## Adding Columns Dynamically

After construction, new columns can be appended with:

- `AddIntCol(const TStr& ColName)` — appends a zero-filled `TIntV` column
- `AddFltCol(const TStr& ColName)` — appends a zero-filled `TFltV` column
- `AddStrCol(const TStr& ColName)` — appends a zero-filled `TIntV` string-map column

These update both `Sch` (the schema vector) and `ColTypeMap`.

Sources: [snap-core/table.h:583-588]()

---

## Loading from Delimited Files (`LoadSS`)

`LoadSS` is the primary way to populate a `TTable` from a text file.

### Signatures

```
// Full signature
static PTable LoadSS(
    const Schema& S,
    const TStr& InFNm,
    TTableContext* Context,
    const TIntV& RelevantCols,   // empty = use all columns
    const char& Separator,       // default '\t'
    TBool HasTitleLine           // first line is header
);

// Convenience: no column selection
static PTable LoadSS(
    const Schema& S,
    const TStr& InFNm,
    TTableContext* Context,
    const char& Separator,
    TBool HasTitleLine
);
```

**Diagram: `LoadSS` dispatch**

```mermaid
flowchart TD
    A["TTable::LoadSS(Schema, InFNm, Context, ...)"]
    B{"GetMP() && NoStringCols && Linux?"}
    C["LoadSSPar\n(TSsParserMP, OpenMP, mmap)"]
    D["LoadSSSeq\n(TSsParser, single-threaded)"]
    E["PTable with IntCols / FltCols / StrColMaps populated"]
    F["InitIds() — creates '_id' column"]

    A --> B
    B -->|"yes"| C
    B -->|"no"| D
    C --> E
    D --> E
    E --> F
```

### Key behaviors

- If `HasTitleLine` is `true`, the first non-comment line is validated against the schema column names (after normalization).
- If `RelevantCols` is non-empty, only those column indices from the file are loaded; the schema `S` must match the selected columns.
- Parallel loading (`LoadSSPar`) is only available on Linux (uses `mmap`) and only when no string columns are present. The static flag `TTable::UseMP` (toggled via `SetMP()`/`GetMP()`) controls this.
- An `_id` integer column is always appended to identify rows; its name is stored in `IdColName`.
- Comment lines (starting with `#`) are skipped by `TSsParser`.

### Auto-detecting a Schema

```
static void GetSchema(
    const TStr& InFNm,
    Schema& S,
    const char& Separator
);
```

Peeks at up to 1000 data rows and assigns `atInt` if the field parses as integer, `atFlt` if float, otherwise `atStr`. Column names are read from the first non-comment line.

Sources: [snap-core/table.cpp:455-793](), [snap-core/table.h:]()

---

## Saving to Delimited Text (`SaveSS`)

```
void SaveSS(const TStr& OutFNm);
```

Writes a tab-separated text file. The first line is a comment (`# colname1\tcolname2\t...`) with schema column names (using `DenormalizeSchema()` to strip internal suffixes). Subsequent lines are the valid rows. Calls `Dump(FILE*)` internally.

`Dump(FILE*)` iterates `BegRI()` → `EndRI()`, printing each column value in schema order.

Sources: [snap-core/table.cpp:800-847](), [snap-core/table.cpp:887-919]()

---

## Binary Serialization

### Saving

| Method | Description |
|---|---|
| `Save(TSOut& SOut)` | Serializes to any `TSOut` output stream |
| `SaveBin(const TStr& OutFNm)` | Convenience: opens `TFOut(OutFNm)`, calls `Save` |

`Save` writes `NumRows`, `NumValidRows`, `FirstValidRow`, `LastValidRow`, `Next`, `IntCols`, `FltCols`, `StrColMaps`, and a `THash<TStr, TPair<TInt,TInt>>` encoding of `ColTypeMap` (type as integer: 0=Int, 1=Flt, 2=Str).

Note: `TTableContext` must be saved separately with its own `Save` method.

### Loading

```
TTable(TSIn& SIn, TTableContext* Context)
```

The binary constructor reads the same fields in the same order and calls `GenerateColTypeMap` to rebuild `ColTypeMap` and `Sch` from the saved integer-encoded map.

Sources: [snap-core/table.cpp:849-885](), [snap-core/table.cpp:378-383]()

---

## Shared Memory Loading (`LoadTableShM`)

```
void LoadTableShM(TShMIn& ShMIn, TTableContext* ContextTable);
```

Loads `Next`, `IntCols`, and `StrColMaps` directly from a memory-mapped region (avoiding copies). `FltCols` is copied conventionally. The resulting table is **read-only**: modifying edge vectors of nodes or performing deletion/swap operations on internal hashes is illegal.

`TTableContext` has a parallel `LoadShM(TShMIn& ShMIn)` that loads `StringVals` from shared memory.

Sources: [snap-core/table.cpp:360-376](), [snap-core/table.h:193-195](), [snap-core/doc/table.h.txt:11-13]()

---

## Row Iterators

### `TRowIterator`

A forward-only read iterator. Follows the `Next` chain.

| Method | Description |
|---|---|
| `operator++(int)` / `Next()` | Advance to next valid row |
| `GetRowIdx()` | Physical row index |
| `GetIntAttr(TInt ColIdx)` | Integer value by column index |
| `GetFltAttr(TInt ColIdx)` | Float value by column index |
| `GetStrAttr(TInt ColIdx)` | String value by column index |
| `GetIntAttr(const TStr& Col)` | Integer value by column name |
| `GetFltAttr(const TStr& Col)` | Float value by column name |
| `GetStrAttr(const TStr& Col)` | String value by column name |
| `GetStrMapById(TInt ColIdx)` | Raw `KeyId` in `StringVals` |

Obtain iterators via `Table->BegRI()` and `Table->EndRI()`. The standard loop pattern:

```
for (TRowIterator RI = T->BegRI(); RI < T->EndRI(); RI++) {
    TInt v = RI.GetIntAttr("ColName");
}
```

### `TRowIteratorWithRemove`

Used when rows must be deleted during iteration. Operates on the **next** row rather than the current one to handle unlinking safely.

| Method | Description |
|---|---|
| `RemoveNext()` | Logically deletes the row after the current one |
| `GetNextIntAttr(...)` | Reads attribute of the **next** row |
| `IsFirst()` | True if current row is `FirstValidRow` |

### `TTableIterator`

Iterates over a `TVec<PTable>`. Methods: `Next() → PTable`, `HasNext() → bool`.

Sources: [snap-core/table.h:327-430](), [snap-core/table.cpp:131-298]()

---

## Column Name Normalization

Internally, column names are normalized by appending a `-1` suffix (unless the name starts with `_` or already ends with `-N`). This handles name collisions after join operations.

| Function | Behavior |
|---|---|
| `NormalizeColName(ColName)` | Returns `ColName + "-1"` if not already normalized |
| `NormalizeColNameV(Cols)` | Applies normalization to a vector of names |
| `DenormalizeColName(ColName)` | Strips the `-N` suffix for display/export |
| `DenormalizeSchema()` | Returns a schema with all suffixes removed |

User-visible functions (e.g., `LoadSS`, `GetColType`, `GetIntAttr`) accept both raw and normalized names because lookups always normalize before searching `ColTypeMap`.

Sources: [snap-core/table.h:527-540](), [snap-core/table.h:647-651]()

---

## Aggregation Policies (`TAttrAggr`)

Used when converting a table to a graph where a single node appears in multiple rows with conflicting attribute values. Passed to `ToGraph` and `ToNetwork` (see [Converting Tables to Graphs](#4.3)).

| Value | Meaning |
|---|---|
| `aaMin` | Minimum value |
| `aaMax` | Maximum value |
| `aaFirst` | First value encountered |
| `aaLast` | Last value encountered |
| `aaMean` | Arithmetic mean |
| `aaMedian` | Median value |
| `aaSum` | Sum |
| `aaCount` | Count of occurrences |

Sources: [snap-core/table.h:257]()

---

## Summary: Data Flow for `LoadSS` → Access

**Diagram: From file to column access**

```mermaid
flowchart LR
    subgraph "Disk"
        file["grades.txt\n(tab-separated)"]
    end
    subgraph "TTable::LoadSS"
        parser["TSsParser\nor\nTSsParserMP"]
        schema["Schema S\nTPair-TStr-TAttrType-Vec"]
    end
    subgraph "TTable storage"
        IntCols["IntCols[c][r]\nTVec-TIntV"]
        FltCols["FltCols[c][r]\nTVec-TFltV"]
        StrColMaps["StrColMaps[c][r]\nTVec-TIntV (KeyId)"]
        Next["Next[r]\nTIntV"]
    end
    subgraph "TTableContext"
        StringVals["StringVals\nTStrHash-TBigStrPool"]
    end
    subgraph "Read back"
        RI["TRowIterator\nGetIntAttr / GetFltAttr / GetStrAttr"]
    end

    file --> parser
    schema --> parser
    parser --> IntCols
    parser --> FltCols
    parser --> StrColMaps
    parser --> Next
    StrColMaps -->|"KeyId lookup"| StringVals
    IntCols --> RI
    FltCols --> RI
    StrColMaps --> RI
    StringVals --> RI
```

Sources: [snap-core/table.cpp:669-793](), [snap-core/table.h:541-579](), [snap-core/table.h:180-207](), [snap-core/table.h:327-367]()

---

# Page: Predicates and Row Filtering

# Predicates and Row Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glib-core/doc/ss.h.txt](glib-core/doc/ss.h.txt)
- [glib-core/ds.h](glib-core/ds.h)
- [glib-core/fl.cpp](glib-core/fl.cpp)
- [glib-core/fl.h](glib-core/fl.h)
- [glib-core/hash.cpp](glib-core/hash.cpp)
- [glib-core/hash.h](glib-core/hash.h)
- [glib-core/ss.cpp](glib-core/ss.cpp)
- [glib-core/ss.h](glib-core/ss.h)
- [snap-core/conv.cpp](snap-core/conv.cpp)
- [snap-core/conv.h](snap-core/conv.h)
- [snap-core/table.cpp](snap-core/table.cpp)
- [snap-core/table.h](snap-core/table.h)
- [test/test-shmio.cpp](test/test-shmio.cpp)

</details>



## Purpose and Scope

This page describes how SNAP's `TTable` class supports row filtering through a composable predicate system. It covers the three predicate classes — `TAtomicPredicate`, `TPredicateNode`, and `TPredicate` — their associated operator enums, how predicate trees are constructed and evaluated, and how the iterators support per-row comparison operations.

For background on the `TTable` class itself (schema, column types, loading/saving), see [4.1](#4.1). For how filtered tables are converted into graphs, see [4.3](#4.3).

---

## Predicate System Architecture

The predicate system is a binary expression tree. Leaf nodes hold individual column comparisons (`TAtomicPredicate`), internal nodes hold logical operators (`TPredicateNode`), and the `TPredicate` class owns the tree, manages variable bindings, and drives evaluation.

**Predicate class relationships and their roles**

```mermaid
classDiagram
    class TAtomicPredicate {
        +TAttrType Type
        +TBool IsConst
        +TPredComp Compare
        +TStr Lvar
        +TStr Rvar
        +TInt IntConst
        +TFlt FltConst
        +TStr StrConst
    }
    class TPredicateNode {
        +TPredOp Op
        +TBool Result
        +TAtomicPredicate Atom
        +TPredicateNode* Parent
        +TPredicateNode* Left
        +TPredicateNode* Right
        +AddLeftChild(Child)
        +AddRightChild(Child)
        +GetVariables(Variables)
    }
    class TPredicate {
        +THash~TStr_TInt~ IntVars
        +THash~TStr_TFlt~ FltVars
        +THash~TStr_TStr~ StrVars
        +TPredicateNode* Root
        +SetIntVal(VarName, VarVal)
        +SetFltVal(VarName, VarVal)
        +SetStrVal(VarName, VarVal)
        +Eval() TBool
        +EvalAtomicPredicate(Atom) TBool
        +EvalAtom(Val1, Val2, Cmp) TBool
        +EvalStrAtom(Val1, Val2, Cmp) TBool
    }
    TPredicateNode "1" --> "0..1" TAtomicPredicate : "holds (leaf node)"
    TPredicateNode "1" --> "0..2" TPredicateNode : "Left / Right children"
    TPredicate "1" --> "1" TPredicateNode : "Root"
```

Sources: [snap-core/table.h:9-136]()

---

## Operator Enumerations

Two enumerations define the operators used in predicates.

### `TPredOp` — Logical (Boolean) Operators

Defined for `TPredicateNode` internal nodes:

| Value | Meaning |
|-------|---------|
| `AND` | Both children must evaluate to true |
| `OR`  | At least one child must evaluate to true |
| `NOT` | Negates its single child |
| `NOP` | No operation — marks a leaf node holding a `TAtomicPredicate` |

### `TPredComp` — Comparison Operators

Defined for `TAtomicPredicate` leaf nodes:

| Value | Meaning | Applicable types |
|-------|---------|-----------------|
| `LT` | Less than | `atInt`, `atFlt`, `atStr` |
| `LTE` | Less than or equal | `atInt`, `atFlt`, `atStr` |
| `EQ` | Equal | `atInt`, `atFlt`, `atStr` |
| `NEQ` | Not equal | `atInt`, `atFlt`, `atStr` |
| `GTE` | Greater than or equal | `atInt`, `atFlt`, `atStr` |
| `GT` | Greater than | `atInt`, `atFlt`, `atStr` |
| `SUBSTR` | Left string contains right string | `atStr` only |
| `SUPERSTR` | Right string contains left string | `atStr` only |

Sources: [snap-core/table.h:4-7]()

---

## `TAtomicPredicate` — Leaf Node

`TAtomicPredicate` represents a single comparison between either two column variables or a column variable and a constant value.

**Key fields:**

| Field | Type | Role |
|-------|------|------|
| `Type` | `TAttrType` | Column data type: `atInt`, `atFlt`, or `atStr` |
| `IsConst` | `TBool` | `true` = right-hand side is a literal constant |
| `Compare` | `TPredComp` | The comparison operator to apply |
| `Lvar` | `TStr` | Name of the left-hand column variable |
| `Rvar` | `TStr` | Name of the right-hand column variable (used when `IsConst` is false) |
| `IntConst` | `TInt` | Integer constant (used when `IsConst` is true and `Type == atInt`) |
| `FltConst` | `TFlt` | Float constant (used when `IsConst` is true and `Type == atFlt`) |
| `StrConst` | `TStr` | String constant (used when `IsConst` is true and `Type == atStr`) |

**Constant vs. variable comparison:**

```mermaid
flowchart LR
    A["TAtomicPredicate"] --> B{"IsConst?"}
    B -- "true" --> C["Compare Lvar to IntConst / FltConst / StrConst"]
    B -- "false" --> D["Compare Lvar to Rvar"]
```

Sources: [snap-core/table.h:15-47]()

---

## `TPredicateNode` — Tree Node

`TPredicateNode` forms the nodes of the predicate expression tree. A node is either:

- A **leaf node**: `Op == NOP`, holds an `TAtomicPredicate` in `Atom`.
- An **internal node**: `Op` is one of `AND`, `OR`, `NOT`, with child pointers `Left` and/or `Right`.

**Construction methods:**

| Constructor | Use |
|-------------|-----|
| `TPredicateNode(const TAtomicPredicate& A)` | Create a leaf node wrapping an atomic predicate |
| `TPredicateNode(TPredOp Opr)` | Create an internal node for AND/OR/NOT |
| `AddLeftChild(Child)` | Attach a left child and set its `Parent` |
| `AddRightChild(Child)` | Attach a right child and set its `Parent` |

`GetVariables(TStrV& Variables)` recursively collects all variable names (`Lvar`, `Rvar`) referenced anywhere in the subtree rooted at the node.

**Example tree structure for `(age > 30) AND (city == "NYC")`:**

```mermaid
graph TD
    root["TPredicateNode\n Op=AND"]
    left["TPredicateNode\n Op=NOP\n Atom: age > 30"]
    right["TPredicateNode\n Op=NOP\n Atom: city == NYC"]
    root --> left
    root --> right
```

Sources: [snap-core/table.h:50-78](), [snap-core/table.cpp:1-8]()

---

## `TPredicate` — Tree Owner and Evaluator

`TPredicate` holds the root of the predicate tree and the current values of all named variables. Before calling `Eval()`, the caller must bind values for every variable that appears in the tree using `SetIntVal`, `SetFltVal`, or `SetStrVal`.

**Variable binding maps:**

| Field | Type | Stores |
|-------|------|--------|
| `IntVars` | `THash<TStr, TInt>` | Integer column values keyed by column name |
| `FltVars` | `THash<TStr, TFlt>` | Float column values keyed by column name |
| `StrVars` | `THash<TStr, TStr>` | String column values keyed by column name |

**Core evaluation methods:**

- `Eval()` — walks the predicate tree and returns the final boolean result.
- `EvalAtomicPredicate(Atom)` — evaluates a single `TAtomicPredicate` against the current variable bindings.
- `EvalAtom<T>(Val1, Val2, Cmp)` — template static comparison for `TInt` and `TFlt`.
- `EvalStrAtom(Val1, Val2, Cmp)` — static string comparison, also handles `SUBSTR` and `SUPERSTR`.

Sources: [snap-core/table.h:82-136](), [snap-core/table.cpp:102-124]()

---

## Evaluation Algorithm

`TPredicate::Eval()` traverses the tree **iteratively** using a `Curr` pointer and a `Prev` pointer to track the direction of traversal, avoiding recursion. The traversal uses three cases:

1. **Going down** (`Prev == NULL` or `Prev == Curr->Parent`): descend to `Left`, then `Right`, or evaluate the atomic predicate if a leaf.
2. **Returning from left child** (`Prev == Curr->Left`): apply short-circuit logic — if `AND` and left is false, set result to false without visiting right; if `OR` and left is true, set result to true without visiting right.
3. **Returning from right child** (`Prev == Curr->Right`): combine left and right results for `AND`/`OR`, or negate for `NOT`.

**Short-circuit behavior:**

```mermaid
flowchart TD
    subgraph "AND node — returning from left"
        A1{"Left.Result == false?"} -- "yes" --> B1["Set Result=false\nSkip right subtree"]
        A1 -- "no" --> C1["Descend into right subtree"]
    end
    subgraph "OR node — returning from left"
        A2{"Left.Result == true?"} -- "yes" --> B2["Set Result=true\nSkip right subtree"]
        A2 -- "no" --> C2["Descend into right subtree"]
    end
```

`EvalAtomicPredicate` dispatches on `Atom.Type` (`atInt`, `atFlt`, `atStr`) and calls either `EvalAtom` (for integer and float) or `EvalAtom<TStr>` / `EvalStrAtom` (for string). When `IsConst` is true, it uses the stored constant directly; when false, it looks up both `Lvar` and `Rvar` in the appropriate variable map.

Sources: [snap-core/table.cpp:14-124]()

---

## Row Filtering in `TTable`

The predicate system integrates with `TTable` filtering through two mechanisms: full-predicate `Select` operations and per-row iterator comparisons.

**How filtering maps logically deleted rows:**

`TTable` maintains a `Next` vector where each element stores the physical index of the next valid row, or the special value `TTable::Invalid` for logically deleted rows. Filtering operates by marking rows `Invalid` rather than physically removing them.

**Connecting predicate classes to TTable operations:**

```mermaid
flowchart LR
    user["User code"] --> ap["TAtomicPredicate\n(column comparison)"]
    user --> pn["TPredicateNode\n(tree structure)"]
    pn --> pred["TPredicate\n(variable bindings + Eval)"]
    ap --> pn
    pred --> select["TTable::Select\n(marks rows Invalid)"]
    select --> next["TTable::Next vector\n(logical row order)"]
    next --> iter["TRowIterator\n(skips Invalid rows)"]
```

**`TRowIterator` comparison methods** allow lightweight per-row filtering without constructing a full `TPredicate` tree:

| Method | Description |
|--------|-------------|
| `CompareAtomicConst(ColIdx, Val, Cmp)` | Compare column at `ColIdx` to a `TPrimitive` constant using `TPredComp` operator |
| `CompareAtomicConstTStr(ColIdx, Val, Cmp)` | Compare string column at `ColIdx` to a `TStr` constant |

Both methods dispatch on the value type and call either `TPredicate::EvalAtom` or `TPredicate::EvalStrAtom` directly.

`TRowIteratorWithRemove` provides the same `CompareAtomicConst` method but evaluates against the **next** row (rather than the current row) and exposes `RemoveNext()` to logically delete that row inline during iteration.

Sources: [snap-core/table.h:327-416](), [snap-core/table.cpp:190-298]()

---

## Data Flow: Variable Binding Per Row

When `TTable::Select` is called with a `TPredicate`, the typical internal flow per row is:

```mermaid
sequenceDiagram
    participant S as "TTable::Select"
    participant P as "TPredicate"
    participant N as "TPredicateNode"
    participant A as "TAtomicPredicate"
    S->>P: "GetVariables(Variables)"
    loop "for each valid row"
        S->>P: "SetIntVal(col, IntCols[colIdx][row])"
        S->>P: "SetFltVal(col, FltCols[colIdx][row])"
        S->>P: "SetStrVal(col, GetStrVal(col, row))"
        S->>P: "Eval()"
        P->>N: "traverse tree"
        N->>A: "EvalAtomicPredicate(Atom)"
        A-->>P: "TBool result"
        P-->>S: "TBool (keep or remove)"
        alt "result == false"
            S->>S: "Next[row] = TTable::Invalid"
        end
    end
```

Sources: [snap-core/table.h:82-136](), [snap-core/table.cpp:1-124]()

---

## Summary of Key Classes and Enums

| Symbol | File | Role |
|--------|------|------|
| `TPredOp` | `snap-core/table.h:5` | Enum: `NOT`, `AND`, `OR`, `NOP` |
| `TPredComp` | `snap-core/table.h:7` | Enum: `LT`, `LTE`, `EQ`, `NEQ`, `GTE`, `GT`, `SUBSTR`, `SUPERSTR` |
| `TAtomicPredicate` | `snap-core/table.h:15-47` | Leaf node: single typed column comparison |
| `TPredicateNode` | `snap-core/table.h:50-78` | Tree node: holds atom or logical operator |
| `TPredicate` | `snap-core/table.h:82-136` | Evaluator: owns tree root, binds variable values, calls `Eval()` |
| `TRowIterator` | `snap-core/table.h:327-367` | Read-only row cursor; exposes `CompareAtomicConst` |
| `TRowIteratorWithRemove` | `snap-core/table.h:371-416` | Mutable row cursor; exposes `CompareAtomicConst` and `RemoveNext` |

---

# Page: Converting Tables to Graphs

# Converting Tables to Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glib-core/doc/ss.h.txt](glib-core/doc/ss.h.txt)
- [glib-core/ds.h](glib-core/ds.h)
- [glib-core/fl.cpp](glib-core/fl.cpp)
- [glib-core/fl.h](glib-core/fl.h)
- [glib-core/hash.cpp](glib-core/hash.cpp)
- [glib-core/hash.h](glib-core/hash.h)
- [glib-core/ss.cpp](glib-core/ss.cpp)
- [glib-core/ss.h](glib-core/ss.h)
- [snap-core/conv.cpp](snap-core/conv.cpp)
- [snap-core/conv.h](snap-core/conv.h)
- [snap-core/doc/table.h.txt](snap-core/doc/table.h.txt)
- [snap-core/graphmp.cpp](snap-core/graphmp.cpp)
- [snap-core/graphmp.h](snap-core/graphmp.h)
- [snap-core/networkmp.cpp](snap-core/networkmp.cpp)
- [snap-core/networkmp.h](snap-core/networkmp.h)
- [snap-core/table.cpp](snap-core/table.cpp)
- [snap-core/table.h](snap-core/table.h)
- [snap-exp/graphmp-exp.h](snap-exp/graphmp-exp.h)
- [test/table/soc-LiveJournal1_small.txt](test/table/soc-LiveJournal1_small.txt)
- [test/test-TTable.cpp](test/test-TTable.cpp)
- [test/test-shmio.cpp](test/test-shmio.cpp)

</details>



## Purpose and Scope

This page covers the functions in `snap-core/conv.h` and `snap-core/conv.cpp` that convert a `TTable` into a graph object. These functions interpret two table columns as the source and destination node identifiers of each row, with optional columns providing node and edge attributes.

For background on the `TTable` data structure, loading data from files, and defining schemas, see [The TTable Class](#4.1). For information about the predicate system used to filter rows before conversion, see [Predicates and Row Filtering](#4.2). For details on the graph types produced by these functions, see [Basic Graph Types](#3.1) and [Attributed Networks: TNEANet](#3.2).

---

## Conversion Function Overview

All conversion functions live in the `TSnap` namespace, declared in [snap-core/table.h:433-477]() and implemented in [snap-core/conv.h:1-900+]() and [snap-core/conv.cpp:1-120]().

**Conversion function summary:**

| Function | Output Type | Attributes | Parallel |
|---|---|---|---|
| `ToGraph<PGraph>` | `PUNGraph`, `PNGraph` | None | No |
| `ToNetwork<PGraph>` | `PNEANet` | Node + Edge | No |
| `ToGraphMP<PGraphMP>` | `TNGraphMP` | None | Yes (OpenMP) |
| `ToNetworkMP<PGraphMP>` | `TNEANetMP` | Node + Edge | Yes (OpenMP) |
| `LoadMode` | `TModeNet` | Node | No |
| `LoadCrossNet` | `TCrossNet` | Edge | No |

---

**Conversion pipeline diagram:**

```mermaid
flowchart TD
    T["TTable (PTable)"]
    SrcCol["SrcCol: column name"]
    DstCol["DstCol: column name"]
    AttrVs["SrcAttrV / DstAttrV / EdgeAttrV"]
    AggrPolicy["TAttrAggr policy"]

    subgraph "TSnap namespace (conv.h)"
        ToGraph["ToGraph&lt;PGraph&gt;()"]
        ToNetwork["ToNetwork&lt;PGraph&gt;()"]
        ToGraphMP["ToGraphMP&lt;PGraphMP&gt;() [GCC_ATOMIC]"]
        ToNetworkMP["ToNetworkMP&lt;PGraphMP&gt;() [GCC_ATOMIC]"]
        LoadMode["LoadMode()"]
        LoadCrossNet["LoadCrossNet()"]
    end

    T --> ToGraph
    T --> ToNetwork
    T --> ToGraphMP
    T --> ToNetworkMP
    T --> LoadMode
    T --> LoadCrossNet

    SrcCol --> ToGraph
    DstCol --> ToGraph
    AggrPolicy --> ToGraph

    SrcCol --> ToNetwork
    DstCol --> ToNetwork
    AttrVs --> ToNetwork
    AggrPolicy --> ToNetwork

    ToGraph --> PUNGraph["PUNGraph / PNGraph"]
    ToNetwork --> PNEANet["PNEANet"]
    ToGraphMP --> PNGraphMP["PNGraphMP"]
    ToNetworkMP --> PNEANetMP["PNEANetMP"]
    LoadMode --> TModeNet["TModeNet"]
    LoadCrossNet --> TCrossNet["TCrossNet"]
```

Sources: [snap-core/conv.h:1-60](), [snap-core/conv.cpp:1-120](), [snap-core/table.h:433-477]()

---

## `ToGraph`: Simple Conversion

**Signature** (from [snap-core/table.h:435-436]()):
```
template<class PGraph>
PGraph TSnap::ToGraph(PTable Table, const TStr& SrcCol, const TStr& DstCol, TAttrAggr AggrPolicy)
```

`ToGraph` is intended for graph types that do not carry attributes: `PUNGraph` and `PNGraph`. The `AggrPolicy` parameter is accepted for API uniformity but has no effect since no attributes are transferred.

**Algorithm** ([snap-core/conv.h:7-60]()):

1. Resolve column indices with `Table->GetColIdx(SrcCol)` and `Table->GetColIdx(DstCol)`.
2. Assert that both columns share the same `TAttrType`.
3. Iterate over all physical rows, skipping rows where `Next[rowIdx] == Table->Invalid`.
4. For each valid row, look up the source and destination node values. Add both nodes and the edge to the graph.
5. Call `Graph->SortNodeAdjV()` once after all rows are processed.

**Node ID assignment by column type:**

| `TAttrType` | Node ID source |
|---|---|
| `atInt` | The integer value directly. Uses `AddNodeUnchecked` / `AddEdgeUnchecked`. |
| `atStr` | The integer key of the string in the `TTableContext` string pool (`StrColMaps[colIdx][rowIdx]`). |
| `atFlt` | Sequential integer IDs assigned via a `THash<TFlt, TInt> FltNodeVals` map. |

---

## `ToNetwork`: Attributed Conversion

`ToNetwork` is designed for `PNEANet` and accepts up to three separate attribute vectors. There are four overloads ([snap-core/table.h:438-452]()):

```
// Full form: separate per-side node attrs + edge attrs
ToNetwork<PGraph>(Table, SrcCol, DstCol, SrcAttrV, DstAttrV, EdgeAttrV, AggrPolicy)

// Edge attributes only
ToNetwork<PGraph>(Table, SrcCol, DstCol, EdgeAttrV, AggrPolicy)

// Edge attrs + separate node table
ToNetwork<PGraph>(Table, SrcCol, DstCol, EdgeAttrV, NodeTable, NodeCol, NodeAttrV, AggrPolicy)

// No attributes (convenience wrapper)
ToNetwork<PGraph>(Table, SrcCol, DstCol, AggrPolicy)
```

### Attribute Collection and Aggregation

The full `ToNetwork` ([snap-core/conv.h:63-178]()) uses a two-phase approach for node attributes:

**Phase 1 — row scan:**
- For each valid row, add source and destination nodes if not already present.
- Add each edge via `Graph->AddEdge(SVal, DVal, CurrRowIdx)` where `CurrRowIdx` serves as the edge ID.
- Edge attributes are written immediately per-row using `Graph->AddIntAttrDatE`, `AddFltAttrDatE`, or `AddStrAttrDatE`.
- Node attribute values are accumulated into per-node hash maps: `NodeIntAttrs`, `NodeFltAttrs`, `NodeStrAttrs`. These map `NodeId → (AttributeName → vector of observed values)`.

**Phase 2 — node attribute aggregation:**
- After all rows are scanned, iterate over all nodes.
- For each node and each attribute, call `Table->AggregateVector<T>(valuesVector, AggrPolicy)` to reduce the collected vector to a single scalar.
- Write the result with `Graph->AddIntAttrDatN`, `AddFltAttrDatN`, or `AddStrAttrDatN`.

This two-phase approach is necessary because a node may appear as the source in one row and the destination in another, potentially with conflicting attribute values.

**Attribute flow diagram:**

```mermaid
flowchart LR
    subgraph "Phase 1: Row Scan"
        Row["Valid TTable row"]
        EN["AddNode(SVal) / AddNode(DVal)"]
        EE["Graph->AddEdge(SVal, DVal, CurrRowIdx)"]
        EA["AddIntAttrDatE / AddFltAttrDatE / AddStrAttrDatE"]
        NA["Accumulate into NodeIntAttrs / NodeFltAttrs / NodeStrAttrs"]
    end

    subgraph "Phase 2: Node Aggregation"
        AGG["AggregateVector&lt;T&gt;(valVec, AggrPolicy)"]
        NW["AddIntAttrDatN / AddFltAttrDatN / AddStrAttrDatN"]
    end

    Row --> EN
    Row --> EE
    EE --> EA
    Row --> NA
    NA --> AGG
    AGG --> NW
```

Sources: [snap-core/conv.h:63-178]()

---

## Attribute Aggregation Policies

When a node appears in multiple rows and has different values for the same attribute column across those rows, `TAttrAggr` controls which value is stored on the node. Defined in [snap-core/table.h:257]():

| Policy | Enum value | Behavior |
|---|---|---|
| `aaMin` | 0 | Minimum value across all observations |
| `aaMax` | 1 | Maximum value |
| `aaFirst` | 2 | Value from the first row encountered |
| `aaLast` | 3 | Value from the last row encountered |
| `aaMean` | 4 | Arithmetic mean (numeric types) |
| `aaMedian` | 5 | Median (numeric types) |
| `aaSum` | 6 | Sum (numeric types) |
| `aaCount` | 7 | Count of observations |

The aggregation is applied by `TTable::AggregateVector<T>` ([snap-core/table.h:698]()). Edge attributes are not aggregated — each row produces one edge (with `CurrRowIdx` as edge ID), so every edge attribute value is stored verbatim.

---

## Node ID Semantics

The mapping from table cell values to graph node IDs follows the same rules for both `ToGraph` and `ToNetwork`:

```mermaid
flowchart TD
    Col["Column TAttrType"]
    Int["atInt: raw integer value used as node ID"]
    Str["atStr: StrColMaps[colIdx][rowIdx] (integer key in TTableContext pool)"]
    Flt["atFlt: sequential ID assigned via THash<TFlt,TInt> FltNodeVals"]

    Col -- "atInt" --> Int
    Col -- "atStr" --> Str
    Col -- "atFlt" --> Flt

    Int --> G["Graph->AddNodeUnchecked(NId)"]
    Str --> G
    Flt --> G2["Table->CheckAndAddFltNode(Graph, FltNodeVals, fVal)"]
```

For string columns, node IDs are stable within a single `TTableContext` session but are not human-readable integers. The actual string can be recovered from the context using `Context->GetStr(nodeId)`.

Sources: [snap-core/conv.h:18-56](), [snap-core/conv.h:95-116](), [snap-core/table.h:596-603]()

---

## Parallel Variants: `ToGraphMP` and `ToNetworkMP`

These are available only when compiled with `GCC_ATOMIC` (the `#ifdef GCC_ATOMIC` guard) and produce `TNGraphMP` or `TNEANetMP` objects. They are declared in [snap-core/table.h:459-476]() and implemented in [snap-core/conv.h]().

### `ToGraphMP` — Sort-First Algorithm

`ToGraphMP` ([snap-core/conv.h:191-528]()) is the recommended parallel method. It:

1. Copies `SrcCol` and `DstCol` values into four parallel arrays: `SrcCol1`, `SrcCol2`, `DstCol1`, `DstCol2`.
2. Sorts `SrcCol1`/`DstCol1` by source and `DstCol2`/`SrcCol2` by destination (in parallel using OpenMP tasks).
3. Computes partition boundaries and unique node counts per partition.
4. Merges the sorted source and destination node ID lists to identify all unique nodes.
5. Builds per-node in/out adjacency vectors in parallel using `Graph->AddNodeWithEdges`.

### `ToGraphMP3` — Hash-First Algorithm

`ToGraphMP3` ([snap-core/conv.h:531-692]()) uses a hash-table-based approach. It estimates the number of nodes using a probabilistic sketch (linear counting), then builds the graph by hashing source and destination IDs. This method is less optimal than `ToGraphMP` for most workloads.

### `ToNetworkMP`

Multiple overloads of `ToNetworkMP` ([snap-core/conv.h:694+]()) mirror the `ToNetwork` overloads but use OpenMP-parallel loops for the row scan and node attribute aggregation phases.

---

## Multimodal Variants: `LoadMode` and `LoadCrossNet`

These functions populate `TModeNet` and `TCrossNet` objects, which are the components of the multimodal `MMNet` system. See [Multimodal Networks: TModeNet and TCrossNet](#3.3) for details on those types.

### `LoadMode`

Defined in [snap-core/conv.cpp:14-58](). Parameters: `TModeNet& Graph`, `PTable Table`, `const TStr& NCol`, `TStrV& NodeAttrV`.

- Iterates over all valid rows.
- Uses `NCol` as the node identifier column.
- Adds each distinct node to the `TModeNet` with `Graph.AddNode(NVal)`.
- Writes node attributes directly per-row (no aggregation phase; last-write-wins for repeated nodes).
- Does not accept `atFlt` node columns; returns `-1` if encountered.

### `LoadCrossNet`

Defined in [snap-core/conv.cpp:69-115](). Parameters: `TCrossNet& Graph`, `PTable Table`, `const TStr& SrcCol`, `const TStr& DstCol`, `TStrV& EdgeAttrV`.

- Mirrors `ToNetwork` structure but targets `TCrossNet`.
- Calls `Graph.AddEdge(SVal, DVal, CurrRowIdx)`.
- Writes edge attributes per-row with `Graph.AddIntAttrDatE` / etc.
- Returns `-1` on error (float node type or `AddEdge` failure).

Helper wrappers `LoadModeNetToNet` and `LoadCrossNetToNet` ([snap-core/conv.cpp:6-66]()) accept a `PMMNet` and the mode/cross-net names, delegating to `LoadMode` and `LoadCrossNet` after adding the appropriate sub-network.

---

## Key Internal Helpers Used During Conversion

These protected `TTable` methods are called by the conversion functions (declared as `friend` in `TTable`):

| Method | Purpose |
|---|---|
| `TTable::GetColType(ColName)` | Returns `TAttrType` for a named column |
| `TTable::GetColIdx(ColName)` | Returns the within-type column index |
| `TTable::GetContextKey(Val)` | Returns the C-string for a string pool integer key |
| `TTable::GetStrValIdx(ColIdx, RowIdx)` | Returns the `TStr` for a string cell |
| `TTable::CheckAndAddFltNode(Graph, FltNodeVals, FNodeVal)` | Assigns/retrieves an integer node ID for a float value |
| `TTable::AddNodeAttributes(NId, AttrV, RowId, ...)` | Appends row values into the per-node accumulator maps |
| `TTable::AggregateVector<T>(V, Policy)` | Reduces a value vector to a scalar per `TAttrAggr` |

Sources: [snap-core/table.h:596-681](), [snap-core/table.h:697-698]()

---

# Page: Graph Algorithms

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

# Page: Subgraph Extraction and Set Operations

# Subgraph Extraction and Set Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/doc/subgraph.h.txt](snap-core/doc/subgraph.h.txt)
- [snap-core/gbase.cpp](snap-core/gbase.cpp)
- [snap-core/gbase.h](snap-core/gbase.h)
- [snap-core/subgraph.cpp](snap-core/subgraph.cpp)
- [snap-core/subgraph.h](snap-core/subgraph.h)
- [test/test-subgraph.cpp](test/test-subgraph.cpp)
- [tutorials/demo-subgraph.cpp](tutorials/demo-subgraph.cpp)

</details>



This page covers the functions in `snap-core/subgraph.h` and `snap-core/subgraph.cpp` that extract subgraphs from existing graphs, compute egonets around a center node, and combine graphs with set operations (union and intersection). All functions reside in the `TSnap` namespace.

For general graph manipulation such as adding/removing nodes or edges, see [General Graph Algorithms](#5.6). For BFS-based traversal utilities, see [Graph Traversal: BFS and DFS](#5.2). For the graph types themselves (`TUNGraph`, `TNGraph`, `TNEANet`), see [Basic Graph Types](#3.1) and [Attributed Networks: TNEANet](#3.2).

---

## Function Taxonomy

The following diagram shows how the functions in this module are categorized:

**Subgraph and set operation function families**

```mermaid
graph TD
  subgraph "Node-Induced Subgraphs"
    A["GetSubGraph(Graph, NIdV)"]
    B["GetSubGraphRenumber(Graph, NIdV)"]
    C["GetRndSubGraph(Graph, NNodes)"]
  end
  subgraph "Edge-Induced Subgraphs"
    D["GetESubGraph(Graph, EIdV)"]
    E["GetESubGraph(Graph, EdgeV)"]
    F["GetEDatSubGraph(Graph, EDat, Cmp)"]
    G["GetRndESubGraph(Graph, NEdges)"]
  end
  subgraph "Egonets (1-hop)"
    H["GetEgonet(PUNGraph, CtrNId, ArndEdges)"]
    I["GetEgonet(PNGraph, CtrNId, InEdges, OutEdges)"]
  end
  subgraph "Egonets (multi-hop)"
    J["GetEgonetHop(Graph, CtrNId, Radius)"]
    K["GetInEgonetHop(Graph, CtrNId, Radius)"]
    L["GetOutEgonetHop(Graph, CtrNId, Radius)"]
    M["GetEgonetAttr(PNEANet, CtrNId, Radius)"]
    N["GetInEgonetAttr(PNEANet, CtrNId, Radius)"]
    O["GetOutEgonetAttr(PNEANet, CtrNId, Radius)"]
    P["GetInEgonetSub(Graph, CtrNId, Radius, MaxNum, percent)"]
    Q["GetInEgonetSubAttr(PNEANet, CtrNId, Radius, MaxNum, percent)"]
  end
  subgraph "Graph Type Conversion"
    R["ConvertGraph(InGraph, RenumberNodes)"]
    S["ConvertSubGraph(InGraph, NIdV, RenumberNodes)"]
    T["ConvertESubGraph(InGraph, EIdV, RenumberNodes)"]
  end
  subgraph "Set Operations"
    U["GetGraphUnion(DstGraph, SrcGraph)"]
    V["GetGraphUnionAttr(DstGraph, SrcGraph)"]
    W["GetGraphIntersection(Graph, Graph0)"]
    X["GetGraphIntersectionAttr(Graph, Graph0)"]
  end
```

Sources: [snap-core/subgraph.h:1-90]()

---

## Node-Induced Subgraphs

### `GetSubGraph`

`GetSubGraph` produces an induced subgraph containing exactly the nodes in the provided `TIntV NIdV` and all edges whose both endpoints are in that set. Nodes absent from the source graph are silently ignored.

**Signatures:**

| Overload | Graph type | Notes |
|---|---|---|
| `template<class PGraph> PGraph GetSubGraph(Graph, NIdV)` | Any `PGraph` | Template; dispatches via `TSnapDetail::TGetSubGraph` |
| `PUNGraph GetSubGraph(PUNGraph, NIdV, RenumberNodes=false)` | `PUNGraph` | Concrete; fast neighbor traversal |
| `PNGraph GetSubGraph(PNGraph, NIdV, RenumberNodes=false)` | `PNGraph` | Concrete; fast neighbor traversal |
| `PHGraph GetSubGraph(TPt<THGraph>, NIdV)` | `PHGraph` (hypergraph) | Includes hyperedges wholly inside `NIdV` |

The `RenumberNodes` flag, when `true`, remaps node IDs sequentially from `0` to `N-1` in the result. This is required by some external interfaces (such as Snap.py). When `false`, original IDs are preserved.

`GetSubGraphRenumber` is a convenience wrapper that always sets `RenumberNodes=true`:

```
template<class PGraph>
PGraph GetSubGraphRenumber(const PGraph& Graph, const TIntV& NIdV)
```

[snap-core/subgraph.h:146-155]()

**Internal template dispatch** — The generic template dispatches to one of two specializations in `TSnapDetail::TGetSubGraph`, selected at compile time by the `gfMultiGraph` graph flag:

**Template dispatch for GetSubGraph**

```mermaid
flowchart TD
  A["GetSubGraph(Graph, NIdV)"]
  B{"HasGraphFlag\ngfMultiGraph?"}
  C["TGetSubGraph<PGraph, true>::Do()\nIterates all edges (slow for small subgraphs)"]
  D["TGetSubGraph<PGraph, false>::Do()\nIterates neighbor lists (fast)"]
  A --> B
  B -- "yes" --> C
  B -- "no" --> D
```

Sources: [snap-core/subgraph.h:92-155](), [snap-core/subgraph.cpp:7-42](), [snap-core/subgraph.cpp:45-80]()

---

## Edge-Induced Subgraphs

### `GetESubGraph`

`GetESubGraph` builds a subgraph from a specified set of edges. Any node incident to at least one selected edge is included.

| Overload | Input | Notes |
|---|---|---|
| `GetESubGraph(Graph, TIntV EIdV)` | Edge-ID vector | Requires `gfMultiGraph`; uses explicit edge IDs |
| `GetESubGraph(Graph, TIntPrV EdgeV)` | Pair vector `(SrcNId, DstNId)` | For non-multigraphs |

[snap-core/subgraph.h:157-197]()

### `GetEDatSubGraph`

For networks with edge data (`gfEdgeDat` flag set), `GetEDatSubGraph` filters edges by comparing their stored data value against a threshold `EDat` using comparator `Cmp`:

| `Cmp` value | Condition |
|---|---|
| `-1` | edge data < `EDat` |
| `0` | edge data == `EDat` |
| `+1` | edge data > `EDat` |

Two overloads exist: one filters the whole graph, the other additionally restricts to a node set `NIdV`.

[snap-core/subgraph.h:199-236]()

### `GetRndSubGraph` and `GetRndESubGraph`

- `GetRndSubGraph(Graph, NNodes)` — shuffles the node ID vector and calls `GetSubGraph` on the first `NNodes` entries.
- `GetRndESubGraph(Graph, NEdges)` — collects all edges, shuffles, takes the first `NEdges`, and calls `GetESubGraph`. Requires a non-multigraph.

[snap-core/subgraph.h:393-415]()

---

## Egonets

An **egonet** centered on node `CtrNId` is a subgraph containing the center node and all nodes within a given hop distance, plus all edges among them.

### 1-Hop Egonet: `GetEgonet`

Concrete non-template implementations exist for undirected and directed graphs.

**Undirected** (`PUNGraph`):
```
PUNGraph GetEgonet(PUNGraph Graph, int CtrNId, int& ArndEdges)
```
Returns the 1-hop egonet. `ArndEdges` is set to the count of edges that touch a neighbor of `CtrNId` but land outside the egonet.

**Directed** (`PNGraph`):
```
PNGraph GetEgonet(PNGraph Graph, int CtrNId, int& InEdges, int& OutEdges)
```
`InEdges` counts edges entering the egonet from outside; `OutEdges` counts edges leaving it.

[snap-core/subgraph.cpp:105-164]()

### Multi-Hop Egonets: `GetEgonetHop`, `GetInEgonetHop`, `GetOutEgonetHop`

All three are function templates that work on any `PGraph`. They perform a BFS up to the given `Radius` using two alternating queues (`TSnapQueue<int> Queue1`, `Queue2`).

| Function | Direction |
|---|---|
| `GetEgonetHop` | Both in- and out-edges at each hop |
| `GetInEgonetHop` | Only in-edges (ancestors) at each hop |
| `GetOutEgonetHop` | Only out-edges (descendants) at each hop |

After expanding nodes at each hop, every discovered egonet node is also examined for edges to other already-included nodes, so the result always contains the full induced subgraph.

**Egonet BFS expansion (per hop)**

```mermaid
flowchart LR
  Q1["Queue1\n(frontier)"]
  Process["Dequeue NId\nExpand neighbors"]
  AddNode["AddNode(NbrNId)\nif not already present"]
  Q2["Queue2\n(next frontier)"]
  EdgeCheck["For all included\nnodes, add induced\nedges"]
  Swap["Swap Queue1 <-> Queue2"]

  Q1 --> Process
  Process --> AddNode
  AddNode --> Q2
  Process --> EdgeCheck
  Q2 --> Swap
  Swap --> Q1
```

Sources: [snap-core/subgraph.h:420-607]()

---

## Attributed Egonets (`PNEANet`)

For `PNEANet` graphs (directed multigraph with typed node/edge attributes), a separate family of functions copies node and edge attributes into the result subgraph. These are concrete functions, not templates.

| Function | Description |
|---|---|
| `GetEgonetAttr(Graph, CtrNId, Radius)` | Full egonet (in + out neighbors) up to `Radius` hops, with attributes |
| `GetInEgonetAttr(Graph, CtrNId, Radius)` | In-neighbors only, with attributes |
| `GetOutEgonetAttr(Graph, CtrNId, Radius)` | Out-neighbors only, with attributes |
| `GetInEgonetSubAttr(Graph, CtrNId, Radius, MaxNum, percent)` | In-neighbors only, randomly sampled, with attributes |

Attribute copying is handled by two internal helpers:

- `AddNodeWithAttributes(Graph1, Graph2, NId)` — copies `int`, `float`, `str`, and `intV` node attributes.
- `AddEdgeWithAttributes(Graph1, Graph2, EId)` — copies `int`, `float`, `str`, and `intV` edge attributes.

[snap-core/subgraph.cpp:166-238](), [snap-core/subgraph.cpp:278-364]()

**Attribute copy flow for GetEgonetAttr**

```mermaid
flowchart TD
  Start["GetEgonetAttr(Graph, CtrNId, Radius)"]
  AddCenter["AddNodeWithAttributes(Graph, NewGraphPt, CtrNId)"]
  BFS["BFS loop over Radius hops\nusing Queue1 / Queue2"]
  ForEachNeighbor["For each unvisited InNId / OutNId"]
  CopyNode["AddNodeWithAttributes(Graph, NewGraphPt, NbrNId)"]
  CopyEdge["AddEdgeWithAttributes(Graph, NewGraphPt, EId)\nif edge not yet in result"]
  InducedEdges["Scan neighbors-of-neighbors\nfor edges within current egonet"]

  Start --> AddCenter
  AddCenter --> BFS
  BFS --> ForEachNeighbor
  ForEachNeighbor --> CopyNode
  ForEachNeighbor --> CopyEdge
  CopyEdge --> InducedEdges
  InducedEdges --> BFS
```

Sources: [snap-core/subgraph.cpp:166-364]()

### Sampled In-Egonet

`GetInEgonetSub` (template) and `GetInEgonetSubAttr` (concrete, `PNEANet`) add a sampling step at each BFS frontier:

- If `percent != -1.0`: sample `floor(percent * |candidates|)` neighbors.
- Otherwise: sample exactly `MaxNum` neighbors (or all if fewer are available).

Sampling is performed in-place using `TSnapQueue::Sample`, which performs a partial Fisher-Yates shuffle.

[snap-core/subgraph.h:609-676](), [snap-core/subgraph.cpp:477-543]()

---

## Graph Type Conversion

These templates convert a graph from one type to another without copying node/edge data (data is shared).

| Function | Description |
|---|---|
| `ConvertGraph<POutGraph>(InGraph, RenumberNodes)` | Full graph conversion |
| `ConvertSubGraph<POutGraph>(InGraph, NIdV, RenumberNodes)` | Convert a node-induced subgraph |
| `ConvertESubGraph<POutGraph>(InGraph, EIdV, RenumberNodes)` | Convert an edge-induced subgraph; requires `gfMultiGraph` on input |

When converting from undirected to directed, each undirected edge is emitted as two directed edges.

`ConvertSubGraph` uses the same `TSnapDetail::TConvertSubGraph<POutGraph, PInGraph, IsMultiGraph>` dispatch pattern as `GetSubGraph`.

[snap-core/subgraph.h:238-391]()

---

## Set Operations

### `GetGraphUnion`

```
template<class PGraph>
PGraph GetGraphUnion(PGraph& DstGraph, const PGraph& SrcGraph)
```

Merges `SrcGraph` into `DstGraph` **in place**. Nodes in `SrcGraph` not present in `DstGraph` are added; edges not already present are added. The modified `DstGraph` is also returned.

For `PNEANet` with attribute copying:
```
PNEANet GetGraphUnionAttr(PNEANet& DstGraph, const PNEANet& SrcGraph)
```

[snap-core/subgraph.h:678-691](), [snap-core/subgraph.cpp:545-557]()

### `GetGraphIntersection`

```
template<class PGraph>
PGraph GetGraphIntersection(const PGraph& Graph, const PGraph& Graph0)
```

Returns a **new** graph containing only the nodes and edges present in both `Graph` and `Graph0`. Node membership is checked with `IsNode`; edge membership with `IsEdge(SrcNId, DstNId)`.

For `PNEANet` with attribute copying:
```
PNEANet GetGraphIntersectionAttr(const PNEANet& Graph, const PNEANet& Graph0)
```
Attributes are taken from `Graph` (the first argument).

[snap-core/subgraph.h:693-707](), [snap-core/subgraph.cpp:559-572]()

**Set operation semantics**

```mermaid
flowchart LR
  subgraph "GetGraphUnion"
    U_DST["DstGraph\n(modified in place)"]
    U_SRC["SrcGraph\n(read only)"]
    U_SRC -- "add missing nodes/edges" --> U_DST
  end
  subgraph "GetGraphIntersection"
    I_A["Graph\n(source of attributes)"]
    I_B["Graph0\n(membership check)"]
    I_OUT["New IntersectionGraph\n(nodes and edges in both)"]
    I_A -- "IsNode / IsEdge check against Graph0" --> I_OUT
  end
```

Sources: [snap-core/subgraph.h:678-707](), [snap-core/subgraph.cpp:545-572]()

---

## Quick Reference Table

| Function | Graph types | Returns new graph? | Copies attributes? |
|---|---|---|---|
| `GetSubGraph` | Any `PGraph`, `PUNGraph`, `PNGraph`, `PHGraph` | Yes | No (data shared via template) |
| `GetSubGraphRenumber` | `PUNGraph`, `PNGraph` | Yes | No |
| `GetESubGraph` | Multigraph | Yes | No |
| `GetEDatSubGraph` | Network with edge data | Yes | No |
| `GetRndSubGraph` | Any `PGraph` | Yes | No |
| `GetRndESubGraph` | Non-multigraph | Yes | No |
| `GetEgonet` | `PUNGraph`, `PNGraph` | Yes | No |
| `GetEgonetHop` / `GetInEgonetHop` / `GetOutEgonetHop` | Any `PGraph` | Yes | No |
| `GetEgonetAttr` / `GetInEgonetAttr` / `GetOutEgonetAttr` | `PNEANet` | Yes | **Yes** |
| `GetInEgonetSub` | Any `PGraph` | Yes | No |
| `GetInEgonetSubAttr` | `PNEANet` | Yes | **Yes** |
| `ConvertGraph` | Any in/out pair | Yes | No (shared) |
| `ConvertSubGraph` | Any in/out pair | Yes | No (shared) |
| `ConvertESubGraph` | Multigraph in | Yes | No (shared) |
| `GetGraphUnion` | Any `PGraph` | No (modifies dst) | No |
| `GetGraphUnionAttr` | `PNEANet` | No (modifies dst) | **Yes** |
| `GetGraphIntersection` | Any `PGraph` | Yes | No |
| `GetGraphIntersectionAttr` | `PNEANet` | Yes | **Yes** |

Sources: [snap-core/subgraph.h:1-90](), [snap-core/subgraph.cpp:1-573]()

---

## File Locations

| File | Role |
|---|---|
| `snap-core/subgraph.h` | All declarations; template implementations inline |
| `snap-core/subgraph.cpp` | Concrete overloads for `PUNGraph`, `PNGraph`, `PHGraph`, `PNEANet`; attribute helpers |
| `test/test-subgraph.cpp` | Unit tests covering all function families |
| `tutorials/demo-subgraph.cpp` | Standalone tutorial demonstrating usage |

---

# Page: Graph Traversal: BFS and DFS

# Graph Traversal: BFS and DFS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/bfsdfs.h](snap-core/bfsdfs.h)
- [snap-core/cncom.h](snap-core/cncom.h)
- [snap-core/doc/bfsdfs.h.txt](snap-core/doc/bfsdfs.h.txt)
- [snap-core/doc/cncom.h.txt](snap-core/doc/cncom.h.txt)
- [snap-core/doc/triad.h.txt](snap-core/doc/triad.h.txt)
- [snap-core/kcore.h](snap-core/kcore.h)
- [snap-core/triad.cpp](snap-core/triad.cpp)
- [snap-core/triad.h](snap-core/triad.h)
- [test/test-bfsdfs.cpp](test/test-bfsdfs.cpp)
- [test/test-cncom.cpp](test/test-cncom.cpp)
- [test/test-triad.cpp](test/test-triad.cpp)
- [tutorials/demo-bfsdfs.cpp](tutorials/demo-bfsdfs.cpp)
- [tutorials/demo-triad.cpp](tutorials/demo-triad.cpp)

</details>



This page covers the graph traversal algorithms in `snap-core/bfsdfs.h`: breadth-first search (BFS) trees, shortest paths, hop-distance queries, and graph diameter estimation. It also covers the DFS visitor framework in `snap-core/cncom.h`, which underpins connected-component analysis. For information about connected components computed using DFS, see [Connected Components](#5.3). For centrality measures that rely on shortest paths, see [Centrality Measures](#5.5).

---

## Overview

All BFS functionality is built on top of the `TBreathFS` class template. Higher-level free functions in the `TSnap` namespace wrap it for common tasks. DFS is implemented as a generic visitor pattern via `TCnCom::GetDfsVisitor`.

**Key design point:** Nearly every function accepts `FollowOut` / `FollowIn` boolean flags (or a combined `IsDir` flag) that control which edges are traversed. This single mechanism handles undirected graphs, directed graphs traversed forward, directed graphs traversed backward, and bidirectional traversal.

---

## The `TBreathFS` Class

[snap-core/bfsdfs.h:56-91]()

`TBreathFS<PGraph>` is the reusable BFS engine. It holds the graph pointer, a queue, and a hash table mapping visited node IDs to their BFS distances. Keeping these data structures alive across multiple BFS runs avoids repeated allocation.

| Member | Type | Purpose |
|---|---|---|
| `Graph` | `PGraph` | The graph being searched |
| `Queue` | `TSnapQueue<int>` | FIFO queue for BFS frontier |
| `StartNId` | `TInt` | Root node of the most recent BFS |
| `NIdDistH` | `TIntH` | Maps node ID → distance from `StartNId` |

### Construction

```cpp
TBreathFS<PGraph> BFS(Graph);           // pre-allocates for Graph->GetNodes()
TBreathFS<PGraph> BFS(Graph, false);    // minimal initial allocation
```

[snap-core/bfsdfs.h:64-65]()

`SetGraph()` allows reusing an instance on a different graph without reallocating if the new graph is smaller.

---

### `DoBfs` — Standard BFS

[snap-core/bfsdfs.h:102-139]()

Performs a standard queue-based BFS. After completion, `NIdDistH` contains all reachable nodes and their distances.

| Parameter | Meaning |
|---|---|
| `StartNode` | Root of the BFS |
| `FollowOut` | Traverse out-edges |
| `FollowIn` | Traverse in-edges |
| `TargetNId` | Stop early when this node is reached (`-1` = no early stop) |
| `MxDist` | Maximum hop depth (default `TInt::Mx`) |

Returns the maximum distance reached.

**Direction semantics:**

```
FollowOut=true,  FollowIn=false  → forward BFS on directed graph
FollowOut=false, FollowIn=true   → backward BFS (reverse reachability)
FollowOut=true,  FollowIn=true   → treat edges as undirected
FollowOut=false, FollowIn=false  → no traversal; only start node visited
```

---

### `DoBfsHybrid` — Hybrid Top-Down / Bottom-Up BFS

[snap-core/bfsdfs.h:142-202]()

A performance-optimized variant that switches between top-down and bottom-up BFS phases based on frontier size relative to unvisited nodes. It uses a `TIntV` array indexed by node ID (`NIdDistV`) instead of a hash table during traversal, then converts to `NIdDistH` at the end.

Switching thresholds are compile-time constants:

| Constant | Value | Meaning |
|---|---|---|
| `alpha` | 100 | Switch to bottom-up when `unvisited / frontier_size < alpha` |
| `beta` | 20 | Switch back to top-down when `total / frontier_size > beta` |

`TopDownStep` and `BottomUpStep` implement the two phases.

[snap-core/bfsdfs.h:205-265]()

---

### Path Reconstruction

[snap-core/bfsdfs.h:267-299]()

| Method | Returns |
|---|---|
| `GetHops(SrcNId, DstNId)` | Shortest distance; `-1` if unreachable or `SrcNId != StartNId` |
| `GetRndPath(SrcNId, DstNId, PathNIdV)` | A random shortest path as a node-ID vector; `-1` if unreachable |
| `GetNVisited()` | Count of nodes reached by BFS |
| `GetVisitedNIdV(NIdV)` | Fills `NIdV` with all visited node IDs |

---

## BFS Tree Functions

### `GetBfsTree`

[snap-core/bfsdfs.h:306-334]()

```
TSnap::GetBfsTree(Graph, StartNId, FollowOut, FollowIn) → PNGraph
```

Runs `DoBfs` on the whole graph, then reconstructs a directed tree where each edge points from parent to child (in BFS order). The returned graph is always a `PNGraph` regardless of the input graph type.

**Diagram: GetBfsTree flow**

```mermaid
flowchart TD
    A["GetBfsTree(Graph, StartNId, FollowOut, FollowIn)"] --> B["TBreathFS::DoBfs()"]
    B --> C["NIdDistH populated\n(node → BFS distance)"]
    C --> D["Sort NIdDistH by distance"]
    D --> E["For each node in BFS order"]
    E --> F{"FollowOut?"}
    F -- "Yes" --> G["Check in-neighbors\nat distance dist-1"]
    F -- "No" --> H{"FollowIn?"}
    G --> I["AddEdge(parent, node)"]
    H -- "Yes" --> J["Check out-neighbors\nat distance dist-1"]
    J --> I
    I --> K["Return PNGraph tree"]
```

Sources: [snap-core/bfsdfs.h:306-334]()

---

### `GetSubTreeSz`

[snap-core/bfsdfs.h:337-346]()

```
TSnap::GetSubTreeSz(Graph, StartNId, FollowOut, FollowIn, TreeSz, TreeDepth) → int
```

Runs `DoBfs` and computes:
- `TreeSz` — number of reachable nodes (= `NIdDistH.Len()`)
- `TreeDepth` — maximum distance in `NIdDistH`

Returns `TreeSz`.

---

## Hop-Distance Queries

### `GetNodesAtHop`

[snap-core/bfsdfs.h:349-358]()

```
TSnap::GetNodesAtHop(Graph, StartNId, Hop, NIdV, IsDir=false) → int
```

Fills `NIdV` with IDs of all nodes exactly `Hop` edges from `StartNId`. Uses `DoBfs` with `MxDist=Hop`. When `IsDir=false`, in-edges are also followed (`FollowIn=!IsDir`).

### `GetNodesAtHops`

[snap-core/bfsdfs.h:361-371]()

```
TSnap::GetNodesAtHops(Graph, StartNId, HopCntV, IsDir=false) → int
```

Returns `HopCntV`: a sorted vector of `(hop_distance, node_count)` pairs covering all hops from 0 to the maximum reachable distance.

**Example output for a directed graph (from test):**

| Hop | Count |
|---|---|
| 0 | 1 |
| 1 | 2 |
| 2 | 3 |
| ... | ... |

Sources: [snap-core/bfsdfs.h:349-371](), [test/test-bfsdfs.cpp:262-274]()

---

## Shortest Paths

### `GetShortPath` — Point to Point

[snap-core/bfsdfs.h:383-387]()

```
TSnap::GetShortPath(Graph, SrcNId, DstNId, IsDir=false) → int
```

Returns the shortest path length from `SrcNId` to `DstNId`, or `-1` if unreachable. Stops BFS as soon as `DstNId` is found.

### `GetShortPath` — Single Source

[snap-core/bfsdfs.h:374-380]()

```
TSnap::GetShortPath(Graph, SrcNId, NIdToDistH, IsDir=false, MaxDist=TInt::Mx) → int
```

Runs BFS from `SrcNId` up to `MaxDist` hops and moves the resulting distance map into `NIdToDistH`. Only reachable nodes appear as keys. Returns the maximum distance reached.

`MaxDist` is useful for limiting computation when only nearby nodes are of interest.

---

## Diameter Estimation

All diameter functions sample `NTestNodes` random starting nodes and aggregate the BFS distance distributions. They are approximations unless the graph is small enough to sample fully.

### `GetBfsFullDiam`

[snap-core/bfsdfs.h:390-395]()

```
TSnap::GetBfsFullDiam(Graph, NTestNodes, IsDir=false) → int
```

Returns the maximum observed shortest-path length across all sampled BFS runs.

### `GetBfsEffDiam` — Effective Diameter

[snap-core/bfsdfs.h:413-438]()

```
TSnap::GetBfsEffDiam(Graph, NTestNodes, IsDir, EffDiam, FullDiam, AvgSPL) → double
```

Computes the 90th-percentile shortest-path length (effective diameter), the full diameter, and the average shortest path length over all sampled node pairs.

| Output | Meaning |
|---|---|
| Return value / `EffDiam` | 90th percentile of BFS distances |
| `FullDiam` | Maximum BFS distance seen |
| `AvgSPL` | Mean BFS distance across all pairs |

Several overloads expose subsets of these outputs:

| Overload | Outputs |
|---|---|
| `GetBfsEffDiam(G, N, IsDir)` | `EffDiam` only |
| `GetBfsEffDiam(G, N, IsDir, EffDiam, FullDiam)` | `EffDiam`, `FullDiam` |
| `GetBfsEffDiam(G, N, IsDir, EffDiam, FullDiam, AvgSPL)` | all three |
| `GetBfsEffDiam(G, N, SubGraphNIdV, IsDir, EffDiam, FullDiam)` | restricted to a node subset |
| `GetBfsEffDiamAll(...)` | alias required by Snap.py |

[snap-core/bfsdfs.h:397-471]()

The effective diameter uses `TSnap::TSnapDetail::CalcEffDiamPdf` to interpolate the 0.9 quantile from the distance distribution.

---

## `IsDir` Parameter Convention

Many functions have an `IsDir` boolean instead of the separate `FollowOut`/`FollowIn` pair. The mapping is:

| `IsDir` | Equivalent `DoBfs` call |
|---|---|
| `false` | `DoBfs(start, true, true, ...)` — treat as undirected |
| `true` | `DoBfs(start, true, false, ...)` — follow out-edges only |

This is visible in the implementations of `GetNodesAtHop`, `GetNodesAtHops`, `GetShortPath`, and `GetBfsEffDiam`:

[snap-core/bfsdfs.h:349-387]()

---

## Parallel BFS Utilities

Two additional BFS functions exist for performance-critical or OpenMP-enabled workloads:

### `GetShortestDistances`

[snap-core/bfsdfs.h:475-515]()

A level-synchronous BFS using two alternating `TIntV` arrays instead of a hash table, avoiding the overhead of `TIntH`. It uses sentinel values (`INT_MAX` for non-nodes, `INT_MAX-1` for unvisited nodes). Returns the maximum depth reached.

### `GetShortestDistancesMP2`

[snap-core/bfsdfs.h:518-574]()

Available when `USE_OPENMP` is defined. Parallelizes the inner edge-expansion loop using `#pragma omp parallel for` and `__sync_bool_compare_and_swap` for lock-free distance writes.

---

## DFS Visitor Framework

DFS in SNAP is implemented as a generic visitor pattern rather than returning a tree structure. The visitor receives callbacks at key points during the traversal.

### `TCnCom::GetDfsVisitor`

[snap-core/cncom.h:89-131]()

```cpp
template <class PGraph, class TVisitor>
static void TCnCom::GetDfsVisitor(const PGraph& Graph, TVisitor& Visitor);
```

This is an iterative DFS (using `TSStack<TIntTr>`) that calls visitor methods at each event. The `TVisitor` class must implement:

| Callback | When called |
|---|---|
| `DiscoverNode(NId)` | Node first visited |
| `FinishNode(NId)` | All descendants processed |
| `ExamineEdge(U, V)` | Edge `(U,V)` about to be processed |
| `TreeEdge(U, V)` | `V` is unvisited — tree edge |
| `BackEdge(U, V)` | `V` is visited, still on stack — back edge |
| `FwdEdge(U, V)` | `V` is finished — forward/cross edge |

**Diagram: DFS visitor call sequence**

```mermaid
sequenceDiagram
    participant G as "Graph"
    participant DFS as "GetDfsVisitor"
    participant V as "TVisitor"
    DFS->>V: "DiscoverNode(U)"
    DFS->>V: "ExamineEdge(U, V)"
    alt "V unvisited"
        DFS->>V: "TreeEdge(U, V)"
        DFS->>V: "DiscoverNode(V)"
        Note over DFS: "recurse into V"
    else "V in-progress"
        DFS->>V: "BackEdge(U, V)"
    else "V finished"
        DFS->>V: "FwdEdge(U, V)"
    end
    DFS->>V: "FinishNode(U)"
```

Sources: [snap-core/cncom.h:89-131]()

### Built-in Visitor Classes

Three visitor classes ship with `cncom.h`:

| Class | Used by | Purpose |
|---|---|---|
| `TArtPointVisitor` | `GetArtPoints` | Finds articulation points via low-link values |
| `TBiConVisitor` | `GetBiCon` | Collects bi-connected components |
| `TSccVisitor<PGraph, OnlyCount>` | `GetSccs`, `GetSccSzCnt` | Tarjan-style SCC detection |

[snap-core/cncom.h:135-236]()

---

## Function Reference Summary

**Diagram: Function map from API to implementation**

```mermaid
flowchart LR
    subgraph "TSnap namespace (bfsdfs.h)"
        GB["GetBfsTree()"]
        GST["GetSubTreeSz()"]
        GNH["GetNodesAtHop()"]
        GNHS["GetNodesAtHops()"]
        GSP1["GetShortPath(src,dst)"]
        GSP2["GetShortPath(src,distH)"]
        GFD["GetBfsFullDiam()"]
        GED["GetBfsEffDiam()"]
        GSD["GetShortestDistances()"]
        GSDMP["GetShortestDistancesMP2()"]
    end

    subgraph "TBreathFS"
        DB["DoBfs()"]
        DBH["DoBfsHybrid()"]
        TDS["TopDownStep()"]
        BUS["BottomUpStep()"]
        GH["GetHops()"]
        GRP["GetRndPath()"]
    end

    GB --> DB
    GST --> DB
    GNH --> DB
    GNHS --> DB
    GSP1 --> DB
    GSP2 --> DB
    GFD --> GED
    GED --> DB
    GSD -.-> DB
    GSDMP -.-> DB

    DB --> GH
    DBH --> TDS
    DBH --> BUS

    subgraph "TCnCom (cncom.h)"
        DFV["GetDfsVisitor()"]
        APV["TArtPointVisitor"]
        BCV["TBiConVisitor"]
        SCV["TSccVisitor"]
    end

    DFV --> APV
    DFV --> BCV
    DFV --> SCV
```

Sources: [snap-core/bfsdfs.h:1-578](), [snap-core/cncom.h:83-131]()

---

## Common Usage Patterns

### Reusing `TBreathFS` for Multiple Queries

When running many BFS queries on the same graph (e.g., computing all-pairs shortest paths for a sample), construct `TBreathFS` once and call `DoBfs` repeatedly. The internal structures are cleared at the start of each call, not reallocated.

[snap-core/bfsdfs.h:413-438]() shows this pattern in `GetBfsEffDiam`, which calls `BFS.DoBfs(NId, ...)` in a loop over sampled nodes.

### Undirected BFS on Directed Graphs

Pass `FollowOut=true, FollowIn=true` to `DoBfs`, or `IsDir=false` to the higher-level functions. This is how `GetWccs` discovers weakly connected components.

[snap-core/cncom.h:342-383]()

### Subgraph-Restricted Diameter

`GetBfsEffDiam(Graph, NTestNodes, SubGraphNIdV, IsDir, EffDiam, FullDiam)` runs BFS on the full graph for reachability but only measures path lengths between nodes in `SubGraphNIdV`. This lets you estimate diameter within a community without extracting a subgraph.

[snap-core/bfsdfs.h:446-472]()

---

## Testing

The test suite for this module is in [test/test-bfsdfs.cpp](). It covers:

- Full graphs (`GenFull`) of types `PUNGraph`, `PNGraph`, `PNEGraph`
- Random undirected power-law graphs loaded from file
- Random directed graphs loaded from file
- All four `FollowOut`/`FollowIn` combinations for `GetBfsTree` and `GetSubTreeSz`
- `GetNodesAtHop`, `GetNodesAtHops`, `GetShortPath` (point-to-point and single-source)
- All `GetBfsEffDiam` overloads and the subgraph variant

[test/test-bfsdfs.cpp:1-350]()

---

# Page: Connected Components

# Connected Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/bfsdfs.h](snap-core/bfsdfs.h)
- [snap-core/cncom.h](snap-core/cncom.h)
- [snap-core/doc/bfsdfs.h.txt](snap-core/doc/bfsdfs.h.txt)
- [snap-core/doc/cncom.h.txt](snap-core/doc/cncom.h.txt)
- [snap-core/doc/triad.h.txt](snap-core/doc/triad.h.txt)
- [snap-core/kcore.h](snap-core/kcore.h)
- [snap-core/triad.cpp](snap-core/triad.cpp)
- [snap-core/triad.h](snap-core/triad.h)
- [test/test-bfsdfs.cpp](test/test-bfsdfs.cpp)
- [test/test-cncom.cpp](test/test-cncom.cpp)
- [test/test-triad.cpp](test/test-triad.cpp)
- [tutorials/demo-bfsdfs.cpp](tutorials/demo-bfsdfs.cpp)
- [tutorials/demo-triad.cpp](tutorials/demo-triad.cpp)

</details>



This page covers the connected component algorithms in SNAP, all of which reside in [snap-core/cncom.h](). It documents the `TCnCom` data structure, the full set of `TSnap`-namespace query functions (weakly connected, strongly connected, and biconnected), and the internal DFS visitor framework used to implement them.

For graph traversal primitives (BFS, DFS trees, shortest paths) that are sometimes used alongside connectivity queries, see [5.2](#5.2). For subgraph extraction operations that are called by functions like `GetMxWcc`, see [5.1](#5.1).

---

## Concepts: Weak, Strong, and Biconnected

SNAP distinguishes three component types:

| Concept | Applies to | Definition |
|---------|-----------|------------|
| **Weakly Connected Component (WCC)** | Directed or undirected graphs | Maximal set of nodes connected by an undirected path (edge directions ignored) |
| **Strongly Connected Component (SCC)** | Directed graphs | Maximal set of nodes where every node can reach every other node via directed paths |
| **Biconnected Component (BiCon)** | Undirected graphs | Maximal subgraph that remains connected after removing any single node |

For an undirected graph, WCC and SCC are equivalent. `IsConnected` delegates to `IsWeaklyConn` for this reason ([snap-core/cncom.h:271-273]()).

---

## The `TCnCom` Class

`TCnCom` ([snap-core/cncom.h:54-87]()) is the fundamental result type for all component queries. It wraps a `TIntV NIdV` — a sorted vector of node IDs belonging to one component.

**Key members:**

| Member | Signature | Description |
|--------|-----------|-------------|
| `NIdV` | `TIntV` | Sorted vector of node IDs in the component |
| `Len()` | `int` | Number of nodes in the component |
| `IsNIdIn(NId)` | `bool` | Binary-search membership test |
| `GetRndNId()` | `TInt` | Returns a random node ID from the component |
| `Sort(Asc)` | `void` | Sorts `NIdV` |
| `Dump(CnComV, Desc)` | `static void` | Prints component list to stdout |
| `SaveTxt(CnComV, FNm, Desc)` | `static void` | Saves component list to a text file |
| `GetDfsVisitor(Graph, Visitor)` | `static void` | Runs the DFS traversal framework |

`TCnComV` is a `TVec<TCnCom>` ([snap-core/cncom.h:4]()) — a vector of components, sorted descending by size in most output functions.

---

## Function Reference

All functions live in `namespace TSnap` inside [snap-core/cncom.h]().

### Connectivity Testing

| Function | Signature | Description |
|----------|-----------|-------------|
| `IsConnected` | `template<PGraph> bool IsConnected(Graph)` | Returns `true` if graph is weakly connected |
| `IsWeaklyConn` | `template<PGraph> bool IsWeaklyConn(Graph)` | Same as above; `IsConnected` delegates here |

Both perform a single BFS from the first node; if fewer nodes are visited than the graph contains, the graph is disconnected ([snap-core/cncom.h:276-300]()). Empty graphs return `true`.

---

### Weakly Connected Components

These functions treat all edges as undirected. For directed graphs, both in-edges and out-edges are followed during BFS.

| Function | Output Type | Description |
|----------|-------------|-------------|
| `GetNodeWcc` | `TIntV& CnCom` | Fills `CnCom` with all node IDs in the WCC containing node `NId` |
| `GetWccs` | `TCnComV& CnComV` | Returns all WCCs, sorted descending by size |
| `GetWccSzCnt` | `TIntPrV& WccSzCnt` | Returns pairs `(component_size, count_of_such_components)` |
| `GetMxWccSz` | `double` | Fraction of total nodes in the largest WCC |
| `GetMxWcc` | `PGraph` | Subgraph induced by nodes in the largest WCC; returns the original graph object if it is already fully connected |

`GetWccs` handles isolated (degree-0) nodes as singleton components in the first pass, then does BFS for remaining nodes ([snap-core/cncom.h:342-383]()). The resulting `CnComV` is sorted largest-first.

`GetMxWcc` calls `GetSubGraph` (see [5.1](#5.1)) on the largest component's node set ([snap-core/cncom.h:417-432]()).

---

### Strongly Connected Components

SCC computation uses Tarjan's algorithm, implemented via the `TSccVisitor` template class and the DFS visitor framework.

| Function | Output Type | Description |
|----------|-------------|-------------|
| `GetSccs` | `TCnComV& CnComV` | Returns all SCCs, sorted descending by size |
| `GetSccSzCnt` | `TIntPrV& SccSzCnt` | Returns pairs `(component_size, count_of_such_components)` |
| `GetMxSccSz` | `double` | Fraction of total nodes in the largest SCC |
| `GetMxScc` | `PGraph` | Subgraph induced by the largest SCC |

`GetSccSzCnt` instantiates `TSccVisitor<PGraph, true>` (count-only mode) while `GetSccs` uses `TSccVisitor<PGraph, false>` (full membership mode) ([snap-core/cncom.h:386-399]()).

---

### Biconnected Components (Undirected Only)

These functions accept only `PUNGraph` (not templated on a general `PGraph`).

| Function | Signature | Description |
|----------|-----------|-------------|
| `GetBiCon` | `void GetBiCon(PUNGraph, TCnComV&)` | All biconnected components |
| `GetBiConSzCnt` | `void GetBiConSzCnt(PUNGraph, TIntPrV&)` | Size distribution of biconnected components |
| `GetArtPoints` | `void GetArtPoints(PUNGraph, TIntV&)` | Articulation points (cut vertices) |
| `GetEdgeBridges` | `void GetEdgeBridges(PUNGraph, TIntPrV&)` | Bridge edges (removing either disconnects the graph) |
| `Get1CnCom` | `void Get1CnCom(PUNGraph, TCnComV&)` | 1-components (maximal components detachable by one bridge removal) |
| `Get1CnComSzCnt` | `void Get1CnComSzCnt(PUNGraph, TIntPrV&)` | Size distribution of 1-components |
| `GetMxBiCon` | `PUNGraph GetMxBiCon(PUNGraph, bool RenumberNodes)` | Subgraph of the largest biconnected component |

The `GetMxBiCon` template overload ([snap-core/cncom.h:452-466]()) converts any `PGraph` to `PUNGraph` before computing biconnectivity.

---

## DFS Visitor Framework

All SCC and biconnected-component algorithms share a common DFS engine: `TCnCom::GetDfsVisitor` ([snap-core/cncom.h:89-131]()). It is a static template method that accepts a graph and any object conforming to the visitor interface.

**Visitor interface (duck-typed):**

```
DiscoverNode(NId)      -- called when a node is first visited
FinishNode(NId)        -- called when a node's subtree is complete
ExamineEdge(NId1, NId2)
TreeEdge(NId1, NId2)   -- edge to an unvisited node
BackEdge(NId1, NId2)   -- edge to an ancestor in the DFS tree
FwdEdge(NId1, NId2)    -- edge to an already-finished node
```

The DFS uses an explicit stack (`TSStack<TIntTr>`) instead of recursion, so it does not overflow on large graphs ([snap-core/cncom.h:93-131]()).

**Visitor classes:**

| Class | Purpose | Algorithm |
|-------|---------|-----------|
| `TSccVisitor<PGraph, OnlyCount>` | SCC computation | Tarjan's SCC (discovery time + stack) |
| `TBiConVisitor` | Biconnected components | DFS with low-point values |
| `TArtPointVisitor` | Articulation points | DFS with low-point values |

`TSccVisitor` stores, for each node, a `TIntPr (discoveryTime, rootId)` in `TmRtH`. Negative `discoveryTime` means the node is not yet assigned to any SCC. When a root is identified in `FinishNode`, all stack entries down to the root are popped and recorded as one SCC ([snap-core/cncom.h:199-236]()).

---

## Architecture Diagram

**WCC, SCC, and BiCon function call paths**

```mermaid
flowchart TD
    A["IsConnected(Graph)"] --> B["IsWeaklyConn(Graph)\n[cncom.h:276]"]
    C["GetNodeWcc(Graph,NId,CnCom)\n[cncom.h:243]"] --> D["BFS over in+out edges"]
    E["GetWccs(Graph,CnComV)\n[cncom.h:342]"] --> D
    F["GetWccSzCnt(Graph,WccSzCnt)\n[cncom.h:303]"] --> D
    G["GetMxWcc(Graph)\n[cncom.h:418]"] --> E
    G --> H["TSnap::GetSubGraph(Graph,NodeSet)"]

    I["GetSccs(Graph,CnComV)\n[cncom.h:394]"] --> J["TCnCom::GetDfsVisitor\n[cncom.h:90]"]
    K["GetSccSzCnt(Graph,SzCnt)\n[cncom.h:386]"] --> J
    J --> L["TSccVisitor\n[cncom.h:200]"]
    M["GetMxScc(Graph)\n[cncom.h:435]"] --> I
    M --> H

    N["GetBiCon(PUNGraph,CnComV)"] --> J
    J --> O["TBiConVisitor\n[cncom.h:161]"]
    P["GetArtPoints(PUNGraph,NIdV)"] --> J
    J --> Q["TArtPointVisitor\n[cncom.h:135]"]
    R["GetMxBiCon(Graph)\n[cncom.h:452]"] --> N
    R --> H
```

Sources: [snap-core/cncom.h:89-131](), [snap-core/cncom.h:199-236](), [snap-core/cncom.h:342-466]()

---

## Internal Data Flow: WCC via BFS

**BFS-based WCC computation (`GetWccs`)**

```mermaid
flowchart LR
    subgraph "GetWccs [cncom.h:342]"
        A["Init VisitedNId\n(THashSet<TInt>)"]
        B["Pass 1: isolate\ndeg-0 nodes"]
        C["Pass 2: BFS from\nunvisited nodes\n(TSnapQueue<int>)"]
        D["For directed:\nfollow both\nGetInNId + GetOutNId"]
        E["For undirected:\nfollow GetOutNId only"]
        F["Collect CcNIdV,\nSort, wrap in TCnCom"]
        G["Sort CnComV\ndescending by Len()"]
    end

    A --> B --> C --> D --> F
    C --> E --> F
    F --> G
```

Sources: [snap-core/cncom.h:342-383]()

---

## Internal Data Flow: SCC via Tarjan's Algorithm

**`TSccVisitor` + `GetDfsVisitor` for SCCs**

```mermaid
flowchart TD
    subgraph "GetDfsVisitor [cncom.h:90]"
        A["Iterate all nodes\nin BegNI..EndNI"]
        B["Push unvisited nodes\nonto TSStack<TIntTr>"]
        C["Visitor.DiscoverNode(U)"]
        D["Visitor.TreeEdge(U,V)"]
        E["Visitor.BackEdge(U,V)"]
        F["Visitor.FwdEdge(U,V)"]
        G["Visitor.FinishNode(U)"]
    end

    subgraph "TSccVisitor [cncom.h:200]"
        H["DiscoverNode:\nTime++, TmRtH[NId]=(-Time,NId)\nStack.Push(NId)"]
        I["FinishNode:\nPropagate min root\nto parent via TmRtH"]
        J["If TmRtN.Val2==NId:\npop stack -> new SCC\nin CnComV or SccCntH"]
    end

    A --> B --> C --> H
    D --> H
    G --> I --> J
```

Sources: [snap-core/cncom.h:89-131](), [snap-core/cncom.h:199-236]()

---

## Usage Examples

All functions are called through the `TSnap` namespace. The graph type is deduced from the template parameter.

**Testing connectivity:**
```cpp
PNGraph G = /* ... */;
bool connected = TSnap::IsConnected(G);       // delegates to IsWeaklyConn
bool weakly    = TSnap::IsWeaklyConn(G);
```

**Getting all WCCs:**
```cpp
TCnComV WCnComV;
TSnap::GetWccs(G, WCnComV);
// WCnComV[0] is the largest WCC
int largestSz = WCnComV[0].Len();
```

**Getting WCC size distribution:**
```cpp
TIntPrV WccSzCnt;
TSnap::GetWccSzCnt(G, WccSzCnt);
// WccSzCnt[i] = (size, number_of_components_with_that_size)
```

**Getting the largest WCC as a subgraph:**
```cpp
PNGraph MxWcc = TSnap::GetMxWcc(G);
double frac   = TSnap::GetMxWccSz(G);  // fraction of total nodes
```

**Getting all SCCs (directed graphs):**
```cpp
TCnComV SCnComV;
TSnap::GetSccs(G, SCnComV);
PNGraph MxScc = TSnap::GetMxScc(G);
```

**Biconnected components (undirected only):**
```cpp
PUNGraph UG = /* ... */;
TCnComV BiCnComV;
TSnap::GetBiCon(UG, BiCnComV);

TIntV ArtPoints;
TSnap::GetArtPoints(UG, ArtPoints);

TIntPrV Bridges;
TSnap::GetEdgeBridges(UG, Bridges);
```

**Getting the WCC of a specific node:**
```cpp
TIntV NodeWcc;
TSnap::GetNodeWcc(G, startNId, NodeWcc);
// NodeWcc contains all node IDs in the same WCC as startNId
```

Sources: [snap-core/cncom.h:1-49](), [test/test-cncom.cpp:14-62]()

---

## Output Sorting

All multi-component output vectors (`TCnComV`) returned by `GetWccs`, `GetSccs`, and `GetBiCon` are sorted **descending by component size** ([snap-core/cncom.h:382](), [snap-core/cncom.h:398]()). This means index `[0]` always gives the largest component, which makes `GetMxWcc` and `GetMxScc` simply take `CnComV[0]`.

Size-count distributions (`TIntPrV`) from `GetWccSzCnt` and `GetSccSzCnt` are sorted **ascending by component size** (smallest first).

---

## Graph Type Compatibility

| Function | `PUNGraph` | `PNGraph` | `PNEGraph` | Notes |
|----------|-----------|-----------|-----------|-------|
| `IsConnected` / `IsWeaklyConn` | ✓ | ✓ | ✓ | |
| `GetNodeWcc` / `GetWccs` / `GetWccSzCnt` | ✓ | ✓ | ✓ | Directed: follows in+out |
| `GetMxWcc` / `GetMxWccSz` | ✓ | ✓ | ✓ | |
| `GetSccs` / `GetSccSzCnt` | ✓ | ✓ | ✓ | DFS on out-edges only |
| `GetMxScc` / `GetMxSccSz` | ✓ | ✓ | ✓ | |
| `GetBiCon` / `GetBiConSzCnt` | ✓ | ✗ | ✗ | `PUNGraph` only |
| `GetArtPoints` / `GetEdgeBridges` | ✓ | ✗ | ✗ | `PUNGraph` only |
| `Get1CnCom` / `Get1CnComSzCnt` | ✓ | ✗ | ✗ | `PUNGraph` only |
| `GetMxBiCon` (template) | ✓ | ✓ | ✓ | Converts to `PUNGraph` internally |

Sources: [snap-core/cncom.h:1-49](), [test/test-cncom.cpp:261-270]()

---

# Page: Triads and Clustering Coefficients

# Triads and Clustering Coefficients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/bfsdfs.h](snap-core/bfsdfs.h)
- [snap-core/cncom.h](snap-core/cncom.h)
- [snap-core/doc/bfsdfs.h.txt](snap-core/doc/bfsdfs.h.txt)
- [snap-core/doc/cncom.h.txt](snap-core/doc/cncom.h.txt)
- [snap-core/doc/triad.h.txt](snap-core/doc/triad.h.txt)
- [snap-core/kcore.h](snap-core/kcore.h)
- [snap-core/triad.cpp](snap-core/triad.cpp)
- [snap-core/triad.h](snap-core/triad.h)
- [test/test-bfsdfs.cpp](test/test-bfsdfs.cpp)
- [test/test-cncom.cpp](test/test-cncom.cpp)
- [test/test-triad.cpp](test/test-triad.cpp)
- [tutorials/demo-bfsdfs.cpp](tutorials/demo-bfsdfs.cpp)
- [tutorials/demo-triad.cpp](tutorials/demo-triad.cpp)

</details>



This page covers the triad counting and clustering coefficient functions defined in `snap-core/triad.h` and `snap-core/triad.cpp`. These functions compute local and global measures of triangle density in networks. All functions in this module treat graphs as **undirected** regardless of the underlying graph type (see [Graph Types](#3.1) for type details). For community detection methods that use triads internally, see [Community Detection](#5.8). For temporal motif counting (a related concept extended to time), see [Temporal Motif Counting](#8.2).

---

## Concepts

### Open and Closed Triads

A **triad** centered on node `v` is a pair of neighbors of `v`. Given neighbors `a` and `b` of `v`:

- **Closed triad** (triangle): an edge exists between `a` and `b`.
- **Open triad**: no edge exists between `a` and `b`.

**Triad concept diagram**

```mermaid
graph LR
  subgraph "Closed Triad (triangle)"
    A1["v"] --- B1["a"]
    A1 --- C1["b"]
    B1 --- C1
  end
  subgraph "Open Triad"
    A2["v"] --- B2["a"]
    A2 --- C2["b"]
  end
```

Sources: [snap-core/triad.h:200-243](), [snap-core/doc/triad.h.txt:32-53]()

---

### Clustering Coefficient

For a node `v` with `k` neighbors, the **local clustering coefficient** is:

```
CCf(v) = (closed triads at v) / (closed triads at v + open triads at v)
       = (closed triads at v) / (k * (k-1) / 2)
```

This is the Watts-Strogatz formulation. The **average clustering coefficient** of the graph is the mean of `CCf(v)` over all nodes (or a random sample).

The **global triangle count** divides by 3, because each triangle is counted once at each of its three vertices.

Sources: [snap-core/triad.h:67-79](), [snap-core/doc/triad.h.txt:1-17]()

---

## Function Reference

All functions live in the `TSnap` namespace and are defined as templates parameterized by `PGraph`.

### Clustering Coefficient Functions

| Function | Returns | Description |
|---|---|---|
| `GetClustCf(Graph, SampleNodes=-1)` | `double` | Average clustering coefficient over all (or sampled) nodes |
| `GetClustCf(Graph, DegToCCfV, SampleNodes=-1)` | `double` | Average CCf; also fills `DegToCCfV` (degree → avg CCf) |
| `GetClustCf(Graph, DegToCCfV, ClosedTriads, OpenTriads, SampleNodes=-1)` | `double` | As above; also returns global closed/open triad counts |
| `GetClustCfAll(...)` | `double` | Alias of the above; required by Snap.py |
| `GetNodeClustCf(Graph, NId)` | `double` | Clustering coefficient of a single node |
| `GetNodeClustCf(Graph, NIdCCfH)` | `void` | Fills a `TIntFltH` mapping node ID → CCf for every node |

Sources: [snap-core/triad.h:9-20](), [snap-core/triad.h:67-167]()

---

### Triad Counting Functions

| Function | Returns | Description |
|---|---|---|
| `GetTriads(Graph, SampleNodes=-1)` | `int64` | Number of closed triads (triangles × 3) in the graph |
| `GetTriads(Graph, ClosedTriads, OpenTriads, SampleNodes)` | `int64` | Closed triads; also fills global open/closed counts |
| `GetTriadsAll(Graph, ClosedTriads, OpenTriads, SampleNodes=-1)` | `int64` | Alias of above; required by Snap.py |
| `GetTriads(Graph, NIdCOTriadV, SampleNodes=-1)` | `void` | Fills a `TIntTrV`; each entry is `(NId, closedCount, openCount)` |
| `GetTriadEdges(Graph, SampleEdges=-1)` | `int` | Count of edges that participate in at least one triangle |
| `GetTriangleCnt(Graph)` | `int64` | Exact triangle count using a degree-ordered neighbor intersection |

Sources: [snap-core/triad.h:22-31](), [snap-core/triad.h:53-54](), [snap-core/triad.h:169-453]()

---

### Node-Level Triad Functions

| Function | Returns | Description |
|---|---|---|
| `GetNodeTriads(Graph, NId)` | `int` | Closed triad count at `NId` |
| `GetNodeTriads(Graph, NId, ClosedTriads, OpenTriads)` | `int` | Closed triads at `NId`; also fills open count |
| `GetNodeTriadsAll(Graph, NId, ClosedTriads, OpenTriads)` | `int` | Alias of above; required by Snap.py |
| `GetNodeTriads(Graph, NId, GroupSet, InGroupEdges, InOutGroupEdges, OutGroupEdges)` | `int` | Partitions triads by whether both/one/neither neighbor is in `GroupSet` |
| `GetTriadParticip(Graph, TriadCntV)` | `void` | Fills `TIntPrV` mapping triangle count → number of nodes with that count |

Sources: [snap-core/triad.h:33-43](), [snap-core/triad.h:543-635]()

---

### Neighbor Utilities

| Function | Returns | Description |
|---|---|---|
| `GetCmnNbrs(Graph, NId1, NId2)` | `int` | Number of shared (undirected) neighbors |
| `GetCmnNbrs(Graph, NId1, NId2, NbrV)` | `int` | As above; also fills `NbrV` with the common neighbor IDs |
| `GetLen2Paths(Graph, NId1, NId2)` | `int` | Count of directed length-2 paths NId1 → U → NId2 |
| `GetLen2Paths(Graph, NId1, NId2, NbrV)` | `int` | As above; fills `NbrV` with intermediate nodes U |

`GetCmnNbrs` has a specialization for `PUNGraph` that uses a sorted merge instead of hash lookups for better cache performance. [snap-core/triad.h:667-686]()

Sources: [snap-core/triad.h:45-52](), [snap-core/triad.h:637-710]()

---

## Call Graph

**Call relationships among triad functions**

```mermaid
flowchart TD
  GetClustCf_avg["GetClustCf(Graph, SampleNodes)"] --> GetTriads_vec["GetTriads(Graph, NIdCOTriadV, SampleNodes)"]
  GetClustCf_dist["GetClustCf(Graph, DegToCCfV, ...)"] --> GetTriads_vec
  GetClustCfAll["GetClustCfAll(...)"] --> GetClustCf_dist
  GetNodeClustCf_single["GetNodeClustCf(Graph, NId)"] --> GetNodeTriads_co["GetNodeTriads(Graph, NId, Closed, Open)"]
  GetNodeClustCf_map["GetNodeClustCf(Graph, NIdCCfH)"] --> GetTriads_vec
  GetTriads_int64["GetTriads(Graph, int64)"] --> GetTriads_vec
  GetTriadsAll["GetTriadsAll(...)"] --> GetTriads_int64
  GetTriads_vec --> GetUniqueNbrV["GetUniqueNbrV(Graph, NId, NbrV)"]
  GetTriads_vec --> GetCommon["GetCommon(A, B)"]
  GetTriangleCnt["GetTriangleCnt(Graph)"] --> MergeNbrs["MergeNbrs(NeighbourV, NI)"]
  GetTriangleCnt --> GetCommon
  GetNodeTriads_co --> NbrSet["TIntSet NbrH (neighborhood union)"]
  GetTriadParticip["GetTriadParticip(Graph, TriadCntV)"] --> GetNodeTriads_closed["GetNodeTriads(Graph, NId)"]
  GetCmnNbrs["GetCmnNbrs(Graph, NId1, NId2, NbrV)"] --> NSet["TIntSet NSet1/NSet2"]
```

Sources: [snap-core/triad.h:67-167](), [snap-core/triad.h:248-325](), [snap-core/triad.h:383-453]()

---

## Implementation Details

### `GetTriads(Graph, NIdCOTriadV, SampleNodes)`

This is the core function that most other functions delegate to. It operates in two phases:

[snap-core/triad.h:248-325]()

**Phase 1 — Precompute neighbor lists:**

```
For each node NId:
  If directed graph: NbrV[NId] = merged, deduplicated union of in- and out-neighbors
  If undirected graph: NbrV[NId] = out-neighbors (same as all neighbors)
```

The precomputed `NbrV` is indexed by node ID. The maximum node ID is found first to size the array. Neighbor lists for directed graphs are built using `GetUniqueNbrV`, which merges the in- and out-neighbor sorted arrays in linear time.

**Phase 2 — Count triangles per node:**

```
For each sampled node NId with degree >= 2:
  CloseCnt = 0
  For each neighbor srcNbr of NId:
    CloseCnt += GetCommon(NbrV[srcNbr], NbrV[NId])
  CloseCnt /= 2  (each pair counted twice)
  OpenCnt = deg*(deg-1)/2 - CloseCnt
  Record (NId, CloseCnt, OpenCnt)
```

`GetCommon(A, B)` counts the size of the intersection of two **sorted** integer vectors using a linear merge. [snap-core/triad.cpp:59-99]()

Node IDs are shuffled with a fixed seed (`TRnd(1)`) before sampling, ensuring reproducibility. [snap-core/triad.h:253]()

---

### `GetTriangleCnt(Graph)`

A separate, higher-performance exact triangle counter. It uses a degree-ordered adjacency list: for each node `i`, it only stores neighbors `j` where `deg(j) > deg(i)`, or `deg(j) == deg(i)` and `j > i`. This avoids double-counting without division. It supports OpenMP parallelism when compiled with `USE_OPENMP`. [snap-core/triad.h:383-453]()

---

### Directed Graph Handling

All triad/clustering functions in this module treat directed graphs as undirected by combining in- and out-neighbors into a single undirected neighborhood. The `gfDirected` flag is checked at runtime:

```cpp
const bool IsDir = Graph->HasFlag(gfDirected);
if (IsDir) {
  // add both in and out neighbors to NbrH / NbrSet
}
```

For `TNEGraph` (directed multigraph), multi-edges inflate the `GetDeg()` value used to group nodes in `DegToCCfV`, which can produce different degree-to-CCf distributions compared to simple graphs. The test confirms this:

> "TNEGraph is not treated the same! Be careful with multigraphs"

[test/test-triad.cpp:155-157](), [snap-core/triad.h:278-297]()

---

### Triad counting conventions

- **Per-node closed count** (`NIdCOTriadV[i].Val2`): the number of edges among node `i`'s neighbors. Each edge is counted once.
- **Global closed triads** (`ClosedTriads`): the sum of per-node closed counts, divided by 3, since each triangle is attributed to all three of its vertices.
- **Open triads** (`OpenTriads`): the sum of per-node open counts; these are not divided because each open triad has a unique apex.

[snap-core/triad.h:176-190](), [snap-core/triad.h:119-141]()

---

## Data Types Used

| Type | Role |
|---|---|
| `TIntTrV` | Vector of `TIntTr` triples `(NId, closedCount, openCount)` — output of `GetTriads(Graph, NIdCOTriadV)` |
| `TFltPrV` | Vector of `TFltPr` pairs `(degree, avgCCf)` — output of `GetClustCf(Graph, DegToCCfV)` |
| `TIntFltH` | Hash map `NId → CCf` — output of `GetNodeClustCf(Graph, NIdCCfH)` |
| `TIntPrV` | Vector of `TIntPr` pairs `(triangleCount, nodeCount)` — output of `GetTriadParticip` |
| `TIntSet` | Unordered integer set — used internally for neighbor deduplication |
| `TIntV` | Sorted integer vector — used for neighbor lists and `GetCommon` intersection |

Sources: [snap-core/triad.h:67-167](), [snap-core/triad.h:248-325]()

---

## Graph Type Compatibility

| Graph Type | Triads / CCf | Notes |
|---|---|---|
| `PUNGraph` | ✓ Full support | Reference behavior; sorted adjacency lists enable optimized `GetCmnNbrs` specialization |
| `PNGraph` | ✓ Treated as undirected | In + out neighbors are merged; results match `PUNGraph` for equivalent topology |
| `PNEGraph` | ⚠ Partial | Triad counts match simple graph; `DegToCCfV` degree grouping differs due to multi-edge degree inflation |

Sources: [test/test-triad.cpp:22-113](), [snap-core/triad.h:248-297]()

---

## TNetConstraint

`TNetConstraint` is a template class (also defined in `triad.h`) that computes **Burt's network constraint** for pairs of nodes. It does not directly depend on triad-counting functions but is conceptually related.

[snap-core/triad.h:782-921]()

**Structure:**

```mermaid
classDiagram
  class TNetConstraint {
    +PGraph Graph
    +THash~TIntPr_TFlt~ NodePrCH
    +TNetConstraint(GraphPt, CalcAll)
    +GetEdgeC(NId1, NId2) double
    +GetNodeC(NId) double
    +AddConstraint(NId1, NId2)
    +CalcConstraints()
    +CalcConstraints(NId)
    +Dump()
    +Test()
  }
```

**Key data:** `NodePrCH` maps a node-pair `TIntPr(NId1, NId2)` to the constraint value `TFlt`. Only pairs with non-zero constraint are stored.

**Constraint formula** (per directed edge `(NId1, NId2)`):

```
C(NId1, NId2) = (p(NId1,NId2) + Σ_{q≠NId1,NId2} p(NId1,q)*p(q,NId2))^2
```

where `p(i,j) = 1 / OutDeg(i)`.

`CalcConstraints()` iterates over all edges and all open triads (two-hop paths) to populate `NodePrCH`. `CalcConstraints(NId)` computes constraints only for the local neighborhood of a given node. The class asserts that the input graph is not a multigraph (`gfMultiGraph` flag must be absent). [snap-core/triad.h:800-806]()

Sources: [snap-core/triad.h:779-921]()

---

## Sampling

Several functions accept a `SampleNodes` parameter (default `-1`). When set to a positive integer, only that many randomly chosen nodes are included in the computation. This provides an approximate but fast estimate for large graphs.

- Node ordering is shuffled with `TRnd(1)` (fixed seed), so results are deterministic.
- With `SampleNodes == -1`, all nodes are processed.
- The returned global counts (closed/open triads) reflect only the sampled nodes and are not scaled.

Sources: [snap-core/triad.h:248-267](), [snap-core/doc/triad.h.txt:35-36]()

---

## Tests

Unit tests live in `test/test-triad.cpp`. They construct three equivalent small graphs (`PUNGraph`, `PNGraph`, `PNEGraph`) and verify expected values:

- 3 closed triads and 9 open triads globally
- Average clustering coefficient of `109/180 ≈ 0.6056`
- Per-node closed/open counts
- `GetTriadEdges` returns 7 for simple graphs and 14 for the multigraph
- `GetCmnNbrs` and `GetLen2Paths` results

[test/test-triad.cpp:22-528]()

Tutorial demos for the same functions are in `tutorials/demo-triad.cpp`.

---

# Page: Centrality Measures

# Centrality Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-core/centr.cpp](snap-core/centr.cpp)
- [snap-core/centr.h](snap-core/centr.h)
- [snap-core/testSnap.cpp](snap-core/testSnap.cpp)

</details>



This page documents the centrality measure functions defined in [`snap-core/centr.h`]() and implemented in [`snap-core/centr.cpp`](). These functions quantify node and edge importance within graphs. The measures covered include degree, farness, closeness, eccentricity, betweenness (node and edge), eigenvector centrality, PageRank, and HITS — including weighted variants and OpenMP-parallel versions where available.

For details on the BFS/shortest-path primitives these measures depend on, see [Graph Traversal: BFS and DFS](#5.2). For the graph types accepted as inputs, see [Basic Graph Types](#3.1) and [Attributed Networks: TNEANet](#3.2).

---

## Overview

All centrality functions live in the `TSnap` namespace. Most are C++ function templates parameterized on `PGraph`, allowing them to operate on `PUNGraph`, `PNGraph`, or `PNEANet` without modification. Weighted variants are restricted to `PNEANet` because edge attributes are required.

**Function family map:**

```mermaid
graph TD
    A["centr.h / centr.cpp"]
    A --> B["Degree\nGetDegreeCentr\nGetGroupDegreeCentr"]
    A --> C["Farness / Closeness\nGetFarnessCentr\nGetClosenessCentr"]
    A --> D["Eccentricity\nGetNodeEcc"]
    A --> E["Betweenness\nGetBetweennessCentr"]
    A --> F["Eigenvector\nGetEigenVectorCentr"]
    A --> G["PageRank\nGetPageRank\nGetPageRankMP"]
    A --> H["HITS\nGetHits\nGetHitsMP"]
    A --> I["Weighted variants\nGetWeightedFarnessCentr\nGetWeightedBetweennessCentr\nGetWeightedPageRank"]
```

Sources: [snap-core/centr.h:1-120]()

---

## Degree Centrality

| Function | Graph Type | Description |
|---|---|---|
| `GetDegreeCentr(Graph, NId)` | `PUNGraph` | Returns `deg(v) / (N-1)` |
| `GetGroupDegreeCentr(Graph, GroupNodes)` | `PUNGraph` | Number of non-group neighbors of a node set |
| `GetGroupClosenessCentr(Graph, GroupNodes)` | `PUNGraph` | Inverse of group farness |

`GetDegreeCentr` normalizes the degree of node `NId` by `(N-1)`, where `N` is the total node count. For a single-node graph it returns `0.0`.

`GetGroupDegreeCentr` takes a `TIntH` mapping positions to node IDs and counts the distinct non-group nodes adjacent to any group member.

Sources: [snap-core/centr.h:6-16](), [snap-core/centr.cpp:5-103](), [snap-core/centr.cpp:169-173]()

---

## Farness and Closeness Centrality

Farness of a node is the average shortest-path length to all reachable nodes in its connected component. Closeness is its reciprocal.

### Signatures

```
template <class PGraph>
double GetFarnessCentr(Graph, NId, Normalized=true, IsDir=false)

template <class PGraph>
double GetClosenessCentr(Graph, NId, Normalized=true, IsDir=false)

double GetWeightedFarnessCentr(PNEANet Graph, NId, Attr, Normalized=true, IsDir=false)
double GetWeightedClosenessCentr(PNEANet Graph, NId, Attr, Normalized=true, IsDir=false)
```

`MP`-suffixed variants (`GetFarnessCentrMP`, `GetClosenessCentrMP`) share the same logic but are intended for use in OpenMP parallel contexts.

### Normalization

When `Normalized=true`, the raw average path length is scaled by `(N-1) / (reachable_nodes - 1)` to account for disconnected graphs. This corrects for nodes that cannot reach the full network.

### Weighted variant

`GetWeightedFarnessCentr` calls `GetWeightedShortestPath` (Dijkstra) using a pre-extracted `TFltV` of edge weights (`Attr`) rather than BFS hop counts.

Sources: [snap-core/centr.h:39-53](), [snap-core/centr.h:122-174](), [snap-core/centr.cpp:726-749]()

---

## Eccentricity

```
template <class PGraph>
int GetNodeEcc(Graph, NId, IsDir=false)
```

Returns the largest BFS distance from `NId` to any reachable node. Uses `TBreathFS<PGraph>` internally. When `IsDir=false`, edge directions are ignored.

Sources: [snap-core/centr.h:56-56](), [snap-core/centr.h:176-193]()

---

## Betweenness Centrality

Betweenness centrality is computed using the Brandes algorithm (BFS-based, exact or approximate). The core implementation is the `GetBetweennessCentr` template that accepts an explicit node sample vector.

### Function overloads

| Signature | Output |
|---|---|
| `GetBetweennessCentr(Graph, NIdBtwH, NodeFrac, IsDir)` | Node betweenness only (`TIntFltH`) |
| `GetBetweennessCentr(Graph, EdgeBtwH, NodeFrac, IsDir)` | Edge betweenness only (`TIntPrFltH`) |
| `GetBetweennessCentr(Graph, NIdBtwH, EdgeBtwH, NodeFrac, IsDir)` | Both simultaneously |
| `GetBetweennessCentr(Graph, BtwNIdV, NodeBtwH, DoNodeCent, EdgeBtwH, DoEdgeCent, IsDir)` | Core implementation |

Weighted equivalents:

| Signature | Notes |
|---|---|
| `GetWeightedBetweennessCentr(PNEANet, NIdBtwH, Attr, NodeFrac, IsDir)` | Node only |
| `GetWeightedBetweennessCentr(PNEANet, EdgeBtwH, Attr, NodeFrac, IsDir)` | Edge only |
| `GetWeightedBetweennessCentr(PNEANet, NIdBtwH, EdgeBtwH, Attr, NodeFrac, IsDir)` | Both |

### Approximation

Setting `NodeFrac < 1.0` randomly samples a fraction of nodes as BFS sources. The resulting values are proportionally lower by `Graph->GetNodes() / BtwNIdV.Len()`. Full exact computation requires `NodeFrac=1.0`.

### Output types

- Node betweenness: `TIntFltH` — maps node ID → centrality value.
- Edge betweenness: `TIntPrFltH` — maps `TIntPr(SrcId, DstId)` → centrality value. For undirected graphs, the pair is stored with the smaller ID first.

Sources: [snap-core/centr.h:58-91](), [snap-core/centr.h:372-521](), [snap-core/centr.cpp:752-904]()

---

## Betweenness Algorithm Internals

**Brandes BFS-based betweenness computation (per-source):**

```mermaid
flowchart TD
    S["Start: pick source node s"]
    S --> Q["BFS from s\nusing queue Q"]
    Q --> SP["Record sigma (shortest path counts)\nd (distances)\nP (predecessor lists)"]
    SP --> BC["Back-propagation:\npop stack S in reverse BFS order\naccumulate delta (dependency)"]
    BC --> UPD["Update NodeBtwH and EdgeBtwH\nwith delta values"]
    UPD --> NEXT["Next source node"]
```

Sources: [snap-core/centr.h:372-486](), [snap-core/centr.cpp:752-868]()

---

## Eigenvector Centrality

```
void GetEigenVectorCentr(PUNGraph Graph, TIntFltH& NIdEigenH, Eps=1e-4, MaxIter=100)
```

Only available for undirected graphs (`PUNGraph`). Uses power iteration:

1. Initialize all scores to `1/N`.
2. Each iteration: for every node, sum its neighbors' current scores into a temp vector.
3. Normalize the temp vector to unit L2 norm.
4. Check L1 difference against `Eps`; stop early if converged.

Results are stored in `NIdEigenH` (node ID → score).

Sources: [snap-core/centr.h:94-94](), [snap-core/centr.cpp:11-56]()

---

## PageRank

Two serial implementations are provided plus an OpenMP-parallel version. All use the Berkhin formulation (leaked PageRank redistribution), not the iGraph formulation.

### Variants

| Function | Notes |
|---|---|
| `GetPageRank(Graph, PRankH, C, Eps, MaxIter)` | Optimized; uses index arrays for fast access |
| `GetPageRank_v1(Graph, PRankH, C, Eps, MaxIter)` | Unoptimized; uses hash table lookups per iteration |
| `GetPageRankMP(Graph, PRankH, C, Eps, MaxIter)` | OpenMP-parallel (requires `USE_OPENMP`) |
| `GetWeightedPageRank(PNEANet, PRankH, Attr, C, Eps, MaxIter)` | Uses edge weight attribute by name |
| `GetWeightedPageRankMP(PNEANet, PRankH, Attr, C, Eps, MaxIter)` | Weighted + OpenMP |

### Parameters

| Parameter | Default | Meaning |
|---|---|---|
| `C` | `0.85` | Damping factor |
| `Eps` | `1e-4` | Convergence threshold (L1 diff) |
| `MaxIter` | `100` | Maximum iterations |

### Algorithm (Berkhin)

Each iteration:
1. For each node, sum `PRankV[inNId] / OutDeg[inNId]` over all in-neighbors, scaled by `C`.
2. Compute total leaked mass: `(1 - sum) / N`.
3. Add leaked mass uniformly to all nodes.
4. Check L1 convergence.

The optimized `GetPageRank` avoids repeated hash lookups by pre-building `PRankV` (indexed by node ID) and `OutDegV`.

Sources: [snap-core/centr.h:96-109](), [snap-core/centr.h:199-370](), [snap-core/centr.cpp:396-522]()

### PageRank for Graph Sequences

`MapPageRank` runs `GetPageRank` over a `TVec<PGraph>` and converts each result to a `PTable` via `TTable::TableFromHashMap`.

```
template <class PGraph>
void MapPageRank(GraphSeq, TableSeq, Context, C, Eps, MaxIter)
```

Sources: [snap-core/centr.h:620-632]()

---

## HITS (Hubs and Authorities)

```
template<class PGraph>
void GetHits(Graph, NIdHubH, NIdAuthH, MaxIter=20)

template<class PGraph>
void GetHitsMP(Graph, NIdHubH, NIdAuthH, MaxIter=20)  // requires USE_OPENMP
```

**Algorithm per iteration:**

1. Update authority scores: `auth(v) = sum of hub(u)` for all in-neighbors `u`.
2. Normalize authority vector to L2 norm = 1.
3. Update hub scores: `hub(v) = sum of auth(w)` for all out-neighbors `w`.
4. Normalize hub vector to L2 norm = 1.

Both hub and authority vectors are renormalized to L2 = 1 after the final iteration.

Output: `NIdHubH` and `NIdAuthH` are `TIntFltH` maps from node ID to score.

`MapHits` runs HITS on a graph sequence and produces joined `PTable` objects with columns `NodeId`, `Hub`, `Authority`.

Sources: [snap-core/centr.h:110-115](), [snap-core/centr.h:523-659]()

---

## Weighted Shortest Path (Dijkstra)

```
int GetWeightedShortestPath(PNEANet Graph, SrcNId, TIntFltH& NIdDistH, TFltV& Attr)
```

Used internally by `GetWeightedFarnessCentr` and `GetWeightedBetweennessCentr`. Implements Dijkstra's algorithm with a `TIntV` frontier and a `findMinimum` linear scan helper. Edge weights are passed as a pre-extracted `TFltV` indexed by edge ID.

> **Note:** The frontier scan is O(|frontier|) per step — not a priority queue — so this is suitable for sparse graphs but not optimal for dense ones.

Sources: [snap-core/centr.cpp:685-724]()

---

## Function–Graph-Type Compatibility

```mermaid
graph LR
    PUNGraph["PUNGraph\n(undirected)"]
    PNGraph["PNGraph\n(directed)"]
    PNEANet["PNEANet\n(attributed directed)"]

    GetDegreeCentr["GetDegreeCentr"]
    GetEigenVectorCentr["GetEigenVectorCentr"]
    GetFarnessCentr["GetFarnessCentr (template)"]
    GetClosenessCentr["GetClosenessCentr (template)"]
    GetNodeEcc["GetNodeEcc (template)"]
    GetBetweennessCentr["GetBetweennessCentr (template)"]
    GetPageRank["GetPageRank (template)"]
    GetHits["GetHits (template)"]
    GetWeightedFarnessCentr["GetWeightedFarnessCentr"]
    GetWeightedBetweennessCentr["GetWeightedBetweennessCentr"]
    GetWeightedPageRank["GetWeightedPageRank"]

    PUNGraph --> GetDegreeCentr
    PUNGraph --> GetEigenVectorCentr
    PUNGraph --> GetFarnessCentr
    PUNGraph --> GetClosenessCentr
    PUNGraph --> GetNodeEcc
    PUNGraph --> GetBetweennessCentr
    PUNGraph --> GetPageRank
    PUNGraph --> GetHits

    PNGraph --> GetFarnessCentr
    PNGraph --> GetClosenessCentr
    PNGraph --> GetNodeEcc
    PNGraph --> GetBetweennessCentr
    PNGraph --> GetPageRank
    PNGraph --> GetHits

    PNEANet --> GetFarnessCentr
    PNEANet --> GetBetweennessCentr
    PNEANet --> GetPageRank
    PNEANet --> GetHits
    PNEANet --> GetWeightedFarnessCentr
    PNEANet --> GetWeightedBetweennessCentr
    PNEANet --> GetWeightedPageRank
```

Sources: [snap-core/centr.h:1-120]()

---

## OpenMP Parallel Variants

When compiled with `USE_OPENMP`, the following parallel functions are available. They are compiled conditionally using `#ifdef USE_OPENMP` guards.

| Parallel Function | Serial Equivalent |
|---|---|
| `GetPageRankMP` | `GetPageRank` |
| `GetWeightedPageRankMP` | `GetWeightedPageRank` |
| `GetHitsMP` | `GetHits` |
| `GetFarnessCentrMP` | `GetFarnessCentr` |
| `GetClosenessCentrMP` | `GetClosenessCentr` |

The `MP` variants parallelize the per-node inner loops using `#pragma omp parallel for` with `schedule(dynamic, 10000)`, and use `reduction(+:sum)` / `reduction(+:diff)` clauses for convergence checks.

Sources: [snap-core/centr.h:100-115](), [snap-core/centr.h:300-370](), [snap-core/centr.h:567-617]()

---

## Group Centrality and Greedy Maximization

Beyond individual node measures, `centr.cpp` includes group-level functions and greedy algorithms to find the size-`k` group with maximum degree centrality coverage.

| Function | Description |
|---|---|
| `GetGroupDegreeCentr(Graph, GroupNodes)` | Count distinct non-group neighbors of the group |
| `GetGroupClosenessCentr(Graph, GroupNodes)` | `1 / GetGroupFarnessCentr(...)` |
| `MaxCPGreedyBetter(Graph, k)` | Greedy group selection; stops when no improvement |
| `MaxCPGreedyBetter1(Graph, k)` | Variant that always selects `k` nodes |
| `MaxCPGreedyBetter2(Graph, k)` | Uses `TStr` for neighbor tracking (slower) |
| `MaxCPGreedyBetter3(Graph, k)` | Uses raw `int[]` for neighbor tracking (fastest) |

`MaxCPGreedyBetter` and its variants sort candidate nodes by degree, then greedily add the node with the highest marginal coverage gain over the current group. The `Intersect` helper counts how many of a node's neighbors are already covered.

Sources: [snap-core/centr.cpp:175-393](), [snap-core/centr.cpp:584-648]()

---

## Quick Reference: Output Containers

| Measure | Output Container Type | Key | Value |
|---|---|---|---|
| Degree | `double` | — | scalar |
| Farness / Closeness | `double` | — | scalar |
| Eccentricity | `int` | — | scalar |
| Node Betweenness | `TIntFltH` | node ID | centrality |
| Edge Betweenness | `TIntPrFltH` | `TIntPr(src, dst)` | centrality |
| Eigenvector | `TIntFltH` | node ID | score |
| PageRank | `TIntFltH` | node ID | rank |
| HITS Hub | `TIntFltH` | node ID | hub score |
| HITS Authority | `TIntFltH` | node ID | authority score |

Sources: [snap-core/centr.h:58-115]()

---

# Page: General Graph Algorithms

# General Graph Algorithms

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
- [snap-core/alg.h](snap-core/alg.h)
- [test/test-alg.cpp](test/test-alg.cpp)
- [tutorials/demo-TSsParser.cpp](tutorials/demo-TSsParser.cpp)
- [tutorials/demo-alg.cpp](tutorials/demo-alg.cpp)
- [tutorials/parser/TestData.zip](tutorials/parser/TestData.zip)

</details>



This page documents the general-purpose graph utility functions declared and implemented in [snap-core/alg.h](). These functions cover degree counting, degree histograms, edge counting, structural graph manipulation, and tree inspection routines. All functions are template-based and operate on any `PGraph` pointer type, including `PUNGraph`, `PNGraph`, and `PNEGraph`.

For traversal algorithms (BFS/DFS), see [Graph Traversal](#5.2). For connected-component queries, see [Connected Components](#5.3). For centrality measures, see [Centrality Measures](#5.5).

---

## Overview

All functions in this module live in the `TSnap` namespace inside [snap-core/alg.h](). The file is header-only: declarations and template implementations are co-located. There is no separate `.cpp` file. The module is divided into three logical groups:

```mermaid
graph TD
    A["snap-core/alg.h\n(TSnap namespace)"] --> B["Node Degree\nFunctions"]
    A --> C["Edge Counting\nFunctions"]
    A --> D["Graph Manipulation\nFunctions"]
    A --> E["Tree Routines"]
    B --> B1["CntInDegNodes\nCntOutDegNodes\nCntDegNodes\nCntNonZNodes\nCntEdgesToSet"]
    B --> B2["GetMxDegNId\nGetMxInDegNId\nGetMxOutDegNId"]
    B --> B3["GetInDegCnt\nGetOutDegCnt\nGetDegCnt\nGetDegSeqV\nGetNodeInDegV\nGetNodeOutDegV"]
    C --> C1["CntUniqUndirEdges\nCntUniqDirEdges\nCntUniqBiDirEdges\nCntSelfEdges"]
    D --> D1["GetUnDir\nMakeUnDir\nAddSelfEdges\nDelSelfEdges"]
    D --> D2["DelNodes\nDelZeroDegNodes\nDelDegKNodes"]
    E --> E1["IsTree\nGetTreeRootNId\nGetTreeSig"]
```

Sources: [snap-core/alg.h:1-83]()

---

## Node Degree Functions

### Counting Nodes by Degree

These functions iterate over all nodes and count those matching a specific degree value.

| Function | Signature | Description |
|---|---|---|
| `CntInDegNodes` | `(Graph, NodeInDeg) → int` | Count nodes with in-degree equal to `NodeInDeg` |
| `CntOutDegNodes` | `(Graph, NodeOutDeg) → int` | Count nodes with out-degree equal to `NodeOutDeg` |
| `CntDegNodes` | `(Graph, NodeDeg) → int` | Count nodes with total degree equal to `NodeDeg` |
| `CntNonZNodes` | `(Graph) → int` | Count nodes with degree greater than 0 |
| `CntEdgesToSet` | `(Graph, NId, NodeSet) → int` | Count edges from node `NId` to any node in `NodeSet` |

For undirected graphs, `GetInDeg()` and `GetOutDeg()` both return the same total degree. `CntEdgesToSet` handles directed graphs by taking the union of in- and out-neighbors before counting.

Sources: [snap-core/alg.h:7-15](), [snap-core/alg.h:87-140]()

### Maximum Degree Queries

These functions scan all nodes to find those with the maximum degree and return a randomly chosen node among all tied candidates.

| Function | Description |
|---|---|
| `GetMxDegNId(Graph)` | Returns a node ID with maximum total degree |
| `GetMxInDegNId(Graph)` | Returns a node ID with maximum in-degree |
| `GetMxOutDegNId(Graph)` | Returns a node ID with maximum out-degree |

When multiple nodes share the same maximum degree, the result is selected uniformly at random using `TInt::Rnd.GetUniDevInt`. The internal candidate list `MxDegV` is reset each time a new maximum is found.

Sources: [snap-core/alg.h:18-22](), [snap-core/alg.h:142-176]()

### Degree Histograms and Sequences

These functions aggregate degree information across the entire graph.

| Function | Output Type | Description |
|---|---|---|
| `GetInDegCnt(Graph, DegToCntV)` | `TIntPrV` or `TFltPrV` | Histogram: `(in-degree, node count)` pairs, sorted |
| `GetOutDegCnt(Graph, DegToCntV)` | `TIntPrV` or `TFltPrV` | Histogram: `(out-degree, node count)` pairs, sorted |
| `GetDegCnt(Graph, DegToCntV)` | `TIntPrV` or `TFltPrV` | Histogram: `(degree, node count)` pairs, sorted |
| `GetDegSeqV(Graph, DegV)` | `TIntV` | One degree value per node (total degree) |
| `GetDegSeqV(Graph, InDegV, OutDegV)` | Two `TIntV` | Separate in- and out-degree sequences |
| `GetNodeInDegV(Graph, NIdInDegV)` | `TIntPrV` | `(node id, in-degree)` pairs |
| `GetNodeOutDegV(Graph, NIdOutDegV)` | `TIntPrV` | `(node id, out-degree)` pairs |

Each histogram variant builds an internal `TIntH` hash map keyed by degree value, then converts to a sorted vector. Two overloads exist for each histogram function: one returning integer pair vectors (`TIntPrV`) and one returning float pair vectors (`TFltPrV`).

Sources: [snap-core/alg.h:26-46](), [snap-core/alg.h:178-276]()

---

## Edge Counting Functions

These functions count edges under different semantic interpretations. They are distinct from the graph's `GetEdges()` method, which counts raw stored edges (including multi-edges).

| Function | Description |
|---|---|
| `CntUniqUndirEdges(Graph)` | Counts undirected unique pairs `{u,v}` connected by at least one edge in either direction. Self-edges excluded. |
| `CntUniqDirEdges(Graph)` | Counts unique directed pairs `(u,v)` where `u≠v` and an edge `u→v` exists. |
| `CntUniqBiDirEdges(Graph)` | Counts unique pairs `{u,v}` where both `u→v` and `v→u` exist. On undirected graphs, falls back to `CntUniqUndirEdges`. |
| `CntSelfEdges(Graph)` | Counts edges `(u,u)`. |

`CntUniqUndirEdges` uses a per-node `TIntSet` to de-duplicate neighbors, then divides the total by 2 (each undirected pair is counted from both endpoints).

Sources: [snap-core/alg.h:47-54](), [snap-core/alg.h:278-342]()

---

## Graph Manipulation Functions

**Diagram: Manipulation Function Call Flow**

```mermaid
flowchart LR
    caller["Caller code"] -->|"GetUnDir(Graph)"| GetUnDir["GetUnDir\n(copies graph, calls MakeUnDir)"]
    caller -->|"MakeUnDir(Graph)"| MakeUnDir["MakeUnDir\n(asserts gfDirected flag,\nadds reverse edges)"]
    caller -->|"AddSelfEdges(Graph)"| AddSelf["AddSelfEdges\n(adds (u,u) for each node)"]
    caller -->|"DelSelfEdges(Graph)"| DelSelf["DelSelfEdges\n(dispatches via TDelSelfEdges\nbased on gfMultiGraph flag)"]
    caller -->|"DelNodes(Graph, NIdV)"| DelNodes["DelNodes\n(calls Graph->DelNode per id)"]
    caller -->|"DelZeroDegNodes(Graph)"| DelZero["DelZeroDegNodes\n(collects zero-deg nodes,\nthen deletes)"]
    caller -->|"DelDegKNodes(Graph,OutDegK,InDegK)"| DelDegK["DelDegKNodes\n(deletes nodes matching\nout or in degree)"]
```

Sources: [snap-core/alg.h:58-75](), [snap-core/alg.h:344-455]()

### Undirecting a Graph

- **`GetUnDir(Graph)`** — Returns a new graph that is a copy of `Graph` with reverse edges added for every directed edge. The original graph is not modified.
- **`MakeUnDir(Graph)`** — Modifies `Graph` in place. Requires the `gfDirected` flag (enforced via `CAssert`). Collects all `(dst, src)` pairs for which no reverse edge exists, then inserts them.

### Self-Edge Management

- **`AddSelfEdges(Graph)`** — For every node that does not already have a self-loop `(u,u)`, adds one. Collects candidates first to avoid iterator invalidation.
- **`DelSelfEdges(Graph)`** — Removes all self-edges. Uses a partial specialization `TSnapDetail::TDelSelfEdges` to handle multigraphs differently: on non-multigraphs, edges are deleted by `(src, dst)` node pair; on multigraphs (`gfMultiGraph` flag), they are deleted by explicit edge ID.

### Node Deletion

| Function | What it removes |
|---|---|
| `DelNodes(Graph, NIdV)` | Nodes listed in `NIdV` (calls `Graph->DelNode` for each) |
| `DelZeroDegNodes(Graph)` | All nodes with `GetDeg() == 0` |
| `DelDegKNodes(Graph, OutDegK, InDegK)` | Nodes where out-degree equals `OutDegK` **or** in-degree equals `InDegK` |

All three functions collect node IDs into a temporary vector before deleting, so that the node iterator is not invalidated mid-loop.

Sources: [snap-core/alg.h:424-455]()

---

## Tree Routines

These functions assume the graph encodes a rooted directed tree where children point toward the parent (i.e., edges go from child to parent). The `gfDirected` flag is required.

### `IsTree(Graph, RootNIdX)`

[snap-core/alg.h:459-480]()

Returns `true` if the graph is a valid tree, and sets `RootNIdX` to the root node ID. The checks performed are:

1. Single-node graph with zero edges is a trivial tree.
2. `|nodes| == |edges| + 1`.
3. Exactly one node with out-degree 0 (the root).
4. No isolated nodes (every node has at least one edge).
5. The graph is connected (calls `TSnap::IsConnected`).

### `GetTreeRootNId(Graph)`

[snap-core/alg.h:80]()

Calls `IsTree` and asserts success. Returns the root node ID directly.

### `GetTreeSig(Graph, RootNId, Sig)`

[snap-core/alg.h:483-507]()

Computes a canonical signature of a directed tree. Starting from `RootNId`, the function does a BFS level by level. At each level, the in-degrees of nodes at that level are sorted in descending order and appended to `Sig` (a `TIntV`). The resulting sorted, level-order degree sequence is level-invariant to node labeling within a level, enabling structural tree comparison.

### `GetTreeSig(Graph, RootNId, Sig, NodeMap)`

[snap-core/alg.h:510-542]()

Extended version that also produces `NodeMap`, a `TIntPrV` where `NodeMap[i] = (original_node_id, position_in_sig)`. This allows mapping back from signature positions to actual node IDs after canonicalization.

**Diagram: IsTree and GetTreeSig Relationship**

```mermaid
flowchart TD
    G["PGraph\n(directed)"] --> IsTree["IsTree(Graph, RootNId)\nChecks: nodes==edges+1,\none zero-out-deg node,\nno isolated nodes,\nIsConnected"]
    IsTree -->|"true + RootNId"| GetTreeRootNId["GetTreeRootNId(Graph)\nAsserts IsTree, returns RootNId"]
    IsTree -->|"true + RootNId"| GetTreeSig1["GetTreeSig(Graph, RootNId, Sig)\nBFS level-by-level,\nsort in-degrees per level,\nappend to Sig (TIntV)"]
    IsTree -->|"true + RootNId"| GetTreeSig2["GetTreeSig(Graph, RootNId, Sig, NodeMap)\nSame as above +\nNodeMap: (node_id, sig_pos) pairs"]
```

Sources: [snap-core/alg.h:79-83](), [snap-core/alg.h:457-542]()

---

## Template Design

Every function in `alg.h` is a function template parameterized on `PGraph`. This means the same code compiles against `PUNGraph`, `PNGraph`, `PNEGraph`, and other conforming pointer types without duplication. The graph flag system (`HasGraphFlag`, `gfDirected`, `gfMultiGraph`) is used at compile time (via `CAssert`) and at runtime to branch behavior.

The partial specialization `TSnapDetail::TDelSelfEdges<PGraph, IsMultiGraph>` is the only struct in this file — it exists solely to provide type-dispatch for the multigraph vs. non-multigraph case in `DelSelfEdges`.

```mermaid
classDiagram
    class TDelSelfEdges_default["TSnapDetail::TDelSelfEdges\n(IsMultiGraph=false)"] {
        +Do(Graph) void
        "deletes by (src,dst) node pair"
    }
    class TDelSelfEdges_multi["TSnapDetail::TDelSelfEdges\n(IsMultiGraph=true)"] {
        +Do(Graph) void
        "deletes by explicit edge ID"
    }
    TDelSelfEdges_default <|-- TDelSelfEdges_multi : "specialization"
```

Sources: [snap-core/alg.h:382-422]()

---

## Tests and Tutorial

Unit tests covering all functions are in [test/test-alg.cpp](). The test fixture `GraphTest` sets up several canonical graphs:

| Test Graph | Structure |
|---|---|
| `TUNLoopGraph`, `TNLoopGraph`, `TNELoopGraph` | 5-node cycle with a duplicate back-edge |
| `TUNReverseTree`, `TNReverseTree`, `TNEReverseTree` | 5-node binary-style tree `0→1,2; 1→3; 2→4` |
| `TUNComplicatedGraph`, etc. | 5 nodes (node 3 absent from edges), two parallel edges |
| `TUNComplicatedGraphWithLoop`, etc. | Complicated graph plus a self-loop on node 0 |

The `TreeTest` fixture in [test/test-alg.cpp:115-163]() tests `IsTree` and `GetTreeSig` against a 14-node binary tree, a forest (tree minus one edge), and a cycle (tree plus one extra edge).

A standalone demo showing all API calls with printed output is in [tutorials/demo-alg.cpp]().

Sources: [test/test-alg.cpp:20-163](), [tutorials/demo-alg.cpp:1-50]()

---

# Page: Network Flow

# Network Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flows/Makefile.ex](examples/flows/Makefile.ex)
- [examples/flows/ReadMe.txt](examples/flows/ReadMe.txt)
- [examples/flows/flows.cpp](examples/flows/flows.cpp)
- [examples/flows/small_sample.txt](examples/flows/small_sample.txt)
- [glib-adv/dmoz.cpp](glib-adv/dmoz.cpp)
- [glib-core/dt.cpp](glib-core/dt.cpp)
- [glib-core/dt.h](glib-core/dt.h)
- [snap-core/doc/flow.cpp.txt](snap-core/doc/flow.cpp.txt)
- [snap-core/doc/flow.h.txt](snap-core/doc/flow.h.txt)
- [snap-core/flow.cpp](snap-core/flow.cpp)
- [snap-core/flow.h](snap-core/flow.h)
- [test/flow/small_sample.txt](test/flow/small_sample.txt)
- [test/test-flow.cpp](test/test-flow.cpp)

</details>



This page covers the maximum flow algorithms available in SNAP: the Edmonds-Karp (EK) and Push-Relabel (PR) algorithms, both operating on integer-capacity networks. The implementation lives in `snap-core/flow.h` and `snap-core/flow.cpp`. These functions operate exclusively on `PNEANet` (see [Attributed Networks: TNEANet](#3.2) for details on that graph type).

---

## Overview

SNAP provides two single-commodity max-flow algorithms:

| Function | Algorithm | Best use case |
|---|---|---|
| `TSnap::GetMaxFlowIntEK` | Edmonds-Karp (BFS augmentation) | Sparse graphs |
| `TSnap::GetMaxFlowIntPR` | Push-Relabel with heuristics | Dense graphs |

Both functions are declared in `snap-core/flow.h` and return the same integer maximum flow value. The example in `examples/flows/flows.cpp` verifies they produce identical results with `IAssert(NetMaxFlowPR == NetMaxFlowEK)`.

---

## Network Representation

Both algorithms require a `PNEANet` (a `TNEANet` smart pointer) where each edge carries an integer attribute named `"capacity"`. This name is fixed by the constant:

```
TSnap::CapAttrName = "capacity"
```

[snap-core/flow.h:4]()

Edge capacities must be non-negative integers. Flow is computed on the directed edges as they exist in the graph. No reverse edges need to be added; the algorithms handle residual capacity implicitly.

**Building a flow network** involves:
1. Creating a `TNEANet` instance.
2. Adding nodes with `AddNode`.
3. Adding directed edges with `AddEdge`.
4. Storing the capacity of each edge via `AddIntAttrDatE(EId, CapVal, TSnap::CapAttrName)`.

[examples/flows/flows.cpp:6-28]()
[test/test-flow.cpp:5-25]()

---

## Public API

```
namespace TSnap {
    int GetMaxFlowIntEK(PNEANet &Net, const int &SrcNId, const int &SnkNId);
    int GetMaxFlowIntPR(PNEANet &Net, const int &SrcNId, const int &SnkNId);
}
```

[snap-core/flow.h:6-9]()

Both functions assert that `SrcNId` and `SnkNId` exist in the network and return `0` immediately if they are the same node.

---

## Edmonds-Karp Algorithm

### Algorithm summary

Edmonds-Karp is Ford-Fulkerson with BFS used to find augmenting paths. This guarantees at most O(VE) augmentations. The SNAP implementation uses **bidirectional BFS** to find the augmenting path faster in practice.

### Internal call chain

**Call chain diagram: Edmonds-Karp**

```mermaid
flowchart TD
    A["GetMaxFlowIntEK(Net, SrcNId, SnkNId)"] --> B["initialize Flow[EId] = 0 for all edges"]
    B --> C["loop: call FindAugV(...)"]
    C --> D["IntFlowBiDBFS(...)"]
    D --> E{"augmenting path\nfound?"}
    E -- "no (returns -1)" --> F["return MaxFlow"]
    E -- "yes (returns MidPtNId)" --> G["FindAugV traces paths\nvia PredEdgeH and SuccEdgeH"]
    G --> H["augment flow along\nMidToSrcAugV and MidToSnkAugV"]
    H --> C
```

Sources: [snap-core/flow.cpp:1-147]()

### Key data structures

| Variable | Type | Role |
|---|---|---|
| `Flow` | `TIntV` | Per-edge flow, indexed by edge ID |
| `FwdNodeQ` | `TIntQ` | Forward BFS queue (from source) |
| `BwdNodeQ` | `TIntQ` | Backward BFS queue (from sink) |
| `PredEdgeH` | `TIntH` | Maps NId → EId for the forward path |
| `SuccEdgeH` | `TIntH` | Maps NId → EId for the backward path |
| `MidToSrcAugV` | `TIntV` | Edge IDs from midpoint back to source |
| `MidToSnkAugV` | `TIntV` | Edge IDs from midpoint forward to sink |

### Bidirectional BFS: `IntFlowBiDBFS`

[snap-core/flow.cpp:4-64]()

Each BFS step expands one node from the forward frontier and one from the backward frontier. At each node, the function examines:

- **Forward search, out-edges**: can push flow if `capacity > current flow`
- **Forward search, in-edges**: can return flow if `current flow > 0`
- **Backward search, in-edges**: can add flow if `capacity > current flow`
- **Backward search, out-edges**: can return flow if `current flow > 0`

When a node appears in both `PredEdgeH` and `SuccEdgeH`, the two frontiers have met. The function returns that node ID as the midpoint.

### Augmentation: `FindAugV`

[snap-core/flow.cpp:67-99]()

After `IntFlowBiDBFS` finds the midpoint, `FindAugV` traces back through `PredEdgeH` to the source and through `SuccEdgeH` to the sink, collecting edge IDs and computing the minimum residual capacity (`MinAug`) along the entire path. This minimum value is the amount of flow that can be pushed along the augmenting path.

---

## Push-Relabel Algorithm

### Algorithm summary

Push-Relabel maintains a height (label) for each node. Flow is pushed only from nodes with higher labels to adjacent nodes with labels exactly one lower. When no valid push exists for a node, the node is relabeled. The SNAP implementation uses:

- **FIFO active-node queue** (highest-label is another common choice).
- **Global Relabeling heuristic**: runs a BFS from the sink every N iterations (N = number of nodes) to correct all labels at once.
- **Gap heuristic**: if a label value becomes empty, all nodes with higher labels are set to MaxLabel (= N), effectively removing them from contention.

### TPRManager: state manager class

`TPRManager` is a private class defined in `snap-core/flow.cpp` that centralizes all mutable algorithm state.

[snap-core/flow.cpp:151-266]()

**TPRManager internal state diagram**

```mermaid
classDiagram
    class TPRManager {
        +int CapIndex
        +TIntV FlowV
        +TIntV ExcessV
        +TIntV EdgeNumsV
        +TIntV LabelsV
        +TIntV LabelCounts
        +int LabelLimit
        +int MaxLabel
        +TIntQ ActiveNodeQ
        +TIntV ActiveNodeSet
        +int ActiveCount
        +Capacity(EId) int
        +Flow(EId) int
        +Label(NId) int
        +Excess(NId) int
        +EdgeNum(NId) int
        +SetLabel(NId, Label)
        +CheckGap(GapLabel)
        +HasActive() bool
        +PopActive() int
        +PushActive(NId)
        +RemoveActive(NId)
        +GetMaxLabel() int
    }
```

| Field | Indexed by | Description |
|---|---|---|
| `FlowV` | Edge ID | Current flow on each edge |
| `ExcessV` | Node ID | Excess flow at each node (in-flow minus out-flow) |
| `EdgeNumsV` | Node ID | Current edge scan pointer for each node |
| `LabelsV` | Node ID | Height label for each node |
| `LabelCounts` | Label value | Count of nodes at each label (used by gap heuristic) |
| `LabelLimit` | — | Highest active label value |
| `MaxLabel` | — | Fixed to number of nodes; marks unreachable nodes |
| `ActiveNodeQ` | — | FIFO queue of active node IDs |
| `ActiveNodeSet` | Node ID | Flag array: `1` if node is currently active |

Sources: [snap-core/flow.cpp:151-266]()

### Push-Relabel call chain

**Call chain diagram: Push-Relabel**

```mermaid
flowchart TD
    A["GetMaxFlowIntPR(Net, SrcNId, SnkNId)"] --> B["TPRManager PRM(Net)"]
    B --> C["Saturate all out-edges of SrcNId\n(set flow = capacity)"]
    C --> D["GlobalRelabel(Net, PRM, SrcNId, SnkNId)"]
    D --> E["PRM.SetLabel(SrcNId, MaxLabel)"]
    E --> F{"PRM.HasActive()?"}
    F -- "yes" --> G["NId = PRM.PopActive()"]
    G --> H["loop while Excess(NId) > 0:\ncall PushRelabel(PRM, NId, NI)"]
    H --> I{"neighbor NbrNId\nreturned?"}
    I -- "yes, NbrNId != SnkNId\nand has excess" --> J["PRM.PushActive(NbrNId)"]
    J --> H
    I -- "no push made" --> K{"RelabelCount\n% GRRate == 0?"}
    K -- "yes" --> D
    K -- "no" --> F
    F -- "no" --> L["return PRM.Excess(SnkNId)"]
```

Sources: [snap-core/flow.cpp:386-425]()

### Core operations

**`PushToOutNbr`** [snap-core/flow.cpp:269-274]() — pushes flow along a forward edge `(NId → OutNId)`:
- Pushes `min(capacity(EId) - flow(EId), excess(NId))`.

**`PushToInNbr`** [snap-core/flow.cpp:277-282]() — returns flow along a reverse edge `(NId ← InNId)`:
- Reduces `flow(EId)` by `min(flow(EId), excess(NId))`.

**`Relabel`** [snap-core/flow.cpp:285-305]() — raises `NId`'s label to `1 + min(label of admissible neighbors)`:
- Checks in-edges for those with `flow > 0` (residual reverse capacity).
- Checks out-edges for those with `capacity > flow` (residual forward capacity).

**`PushRelabel`** [snap-core/flow.cpp:308-336]() — attempts one push from `NId`. Uses `EdgeNumsV[NId]` to cycle through edges without rescanning. If no push is valid and the edge list is exhausted, triggers a `Relabel`.

### Heuristics

#### Gap Heuristic (`CheckGap`)

[snap-core/flow.cpp:201-213]()

Called from `SetLabel` whenever a label count drops to zero. If label `L` has no nodes but some nodes have labels between `L+1` and `LabelLimit`, those nodes cannot reach the sink through the residual graph. Their labels are set to `MaxLabel` (= N) to remove them from active contention. `LabelLimit` is reduced to `L - 1`.

The gap heuristic is documented in [snap-core/doc/flow.cpp.txt:31-35]().

#### Global Relabeling (`GlobalRelabel`)

[snap-core/flow.cpp:339-384]()

Runs a backward BFS over the residual graph starting from `SnkNId`. Each reached node's label is set to its BFS distance from the sink. Unreachable nodes get label `MaxLabel`. This is triggered every `GRRate = Net->GetNodes()` relabels.

The global relabeling heuristic is documented in [snap-core/doc/flow.cpp.txt:37-41]().

---

## Algorithm Selection Guide

From `snap-core/doc/flow.h.txt`:

- **Edmonds-Karp** has worse asymptotic complexity than Push-Relabel but performs better in practice on **sparse graphs** where node degree is much smaller than the number of nodes.
- **Push-Relabel** is preferred on **dense graphs** where each node's degree is on the order of the number of nodes.

---

## Input File Format

The `examples/flows` example and test suite read networks from whitespace-delimited text files:

```
# Comment lines start with #
# SrcNId  DstNId  Capacity
20 57 351
31 94 293
...
```

[examples/flows/small_sample.txt:1-4]()

---

## Usage Example

```cpp
// Build network from file
PNEANet Net = TNEANet::New();
// ... add nodes and edges, store capacity as:
Net->AddIntAttrDatE(EId, CapVal, TSnap::CapAttrName);

// Compute max flow
int FlowEK = TSnap::GetMaxFlowIntEK(Net, SrcNId, SnkNId);
int FlowPR = TSnap::GetMaxFlowIntPR(Net, SrcNId, SnkNId);
// FlowEK == FlowPR always
```

[examples/flows/flows.cpp:68-95]()

The example `examples/flows/flows.cpp` also supports multi-threaded benchmarking via OpenMP: it runs both algorithms in parallel across multiple threads and accumulates timing statistics.

---

## Testing

[test/test-flow.cpp:27-46]()

The test `FlowTest.BasicTest` loads `test/flow/small_sample.txt` (100 nodes, 1000 edges, max capacity 1000) and checks:

| Test case | Expected EK result | Expected PR result |
|---|---|---|
| Source 53 → Sink 2 | 1735 | 1735 |
| Source 86 → Sink 77 | 3959 | 3959 |
| Source 62 → Sink 81 | 2074 | 2074 |
| Source 92 → Sink 92 (same node) | 0 | 0 |

The test asserts that both algorithms always return the same value.

---

# Page: Community Detection Algorithms

# Community Detection Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agmgen/agmgen.vcxproj](examples/agmgen/agmgen.vcxproj)
- [examples/community/ReadMe.txt](examples/community/ReadMe.txt)
- [examples/community/community.cpp](examples/community/community.cpp)
- [examples/community/community.vcxproj](examples/community/community.vcxproj)
- [snap-core/cmty.cpp](snap-core/cmty.cpp)
- [snap-core/cmty.h](snap-core/cmty.h)
- [snap-core/coreper.cpp](snap-core/coreper.cpp)
- [snap-core/coreper.h](snap-core/coreper.h)
- [snap-core/numpy.cpp](snap-core/numpy.cpp)
- [snap-core/numpy.h](snap-core/numpy.h)

</details>



This page covers the community detection functions defined in [snap-core/cmty.h]() and [snap-core/cmty.cpp](). These are batch, non-overlapping community detection algorithms operating on `PUNGraph` (undirected graphs). For overlapping community detection based on the Affiliation Graph Model, see [8.1](#8.1). For motif-based local clustering, see [8.3](#8.3).

---

## Overview

The `TSnap` namespace in `snap-core` provides three complete community detection algorithms, modularity scoring utilities, an online (incremental) variant of Infomap, and a community evolution tracking pipeline. All primary algorithms operate on `PUNGraph` and return results as a `TCnComV` — a vector of connected components (`TCnCom`), where each component represents one community.

**Functions at a glance:**

| Function | Algorithm | Return value |
|---|---|---|
| `CommunityGirvanNewman` | Girvan-Newman (edge betweenness) | Best modularity `Q` |
| `CommunityCNM` | Clauset-Newman-Moore (greedy modularity) | Best modularity `Q` |
| `Infomap` | Rosvall-Bergstrom (map equation) | Minimum code length |
| `InfomapOnline` | Incremental Infomap | Current code length |
| `GetModularity` | Scoring only (template) | Modularity score |
| `GetEdgesInOut` | Scoring only (template) | Edge counts |

Sources: [snap-core/cmty.h:1-93](), [snap-core/cmty.cpp:1-440]()

---

## Function Call Structure

**Diagram: Public API and internal helpers**

```mermaid
graph TD
    A["CommunityGirvanNewman(Graph, CmtyV)"] --> B["TSnapDetail::CmtyGirvanNewmanStep(Graph, Cmty1, Cmty2)"]
    B --> C["TSnap::GetBetweennessCentr(Graph, BtwEH)"]
    B --> D["TSnap::GetNodeWcc(Graph, NId, Cmty)"]
    A --> E["TSnapDetail::_GirvanNewmanGetModularity(G, OutDegH, OrigEdges, CnComV)"]
    E --> F["TSnap::GetWccs(G, CnComV)"]

    G["Infomap(Graph, CmtyV)"] --> H["TSnapDetail::MapEquationNew2Modules(Graph, Module, Qi, a, b)"]
    G --> I["TSnapDetail::Equation(PAlpha, SumPAlphaLogPAlpha, Qi)"]

    J["InfomapOnline(Graph, n1, n2, ...)"] --> K["TSnapDetail::InfomapOnlineIncrement(Graph, n1, n2, ...)"]
    K --> H
    K --> I

    L["CommunityCNM(Graph, CmtyV)"]
```

Sources: [snap-core/cmty.cpp:15-417](), [snap-core/cmty.h:16-41]()

---

## Girvan-Newman Algorithm

**Reference:** Girvan & Newman, *Proc. Natl. Acad. Sci. USA* 99, 7821–7826 (2002)

**Function signature:**
```
double CommunityGirvanNewman(PUNGraph& Graph, TCnComV& CmtyV)
```

**Algorithm steps:**
1. Make a local copy of the graph via `ConvertGraph<PUNGraph>`.
2. Record all node degrees in `OutDegH` before any edges are removed.
3. Repeatedly call `TSnapDetail::CmtyGirvanNewmanStep`, which:
   - Computes edge betweenness centrality for all edges (`GetBetweennessCentr`).
   - Removes the highest-betweenness edge.
   - Checks via BFS (`TBreathFS`) whether the graph has split into two components.
   - When a split is detected, retrieves each component with `GetNodeWcc`.
4. After each step, compute modularity with `_GirvanNewmanGetModularity`.
5. Track the partition with the highest modularity `Q`; return it in `CmtyV`.

**Complexity note:** This is described in the source as "slow". The betweenness calculation runs after each edge removal, making this O(m²n) in the worst case. It is suitable for small graphs only.

Sources: [snap-core/cmty.cpp:312-335](), [snap-core/cmty.cpp:15-52]()

---

## Clauset-Newman-Moore (CNM) Algorithm

**Reference:** Clauset, Newman & Moore, *Finding community structure in very large networks*, 2004

**Function signature:**
```
double CommunityCNM(const PUNGraph& Graph, TCnComV& CmtyV)
```

This is a greedy agglomerative method. At each step, the pair of communities whose merge produces the largest gain in modularity `ΔQ` is merged. It is significantly faster than Girvan-Newman and suitable for large networks. The implementation is compiled into the snap-core library but its internal source is not inline in `cmty.h`; it is listed in the header as a non-template function.

Sources: [snap-core/cmty.h:20-23](), [examples/community/community.cpp:23-25]()

---

## Infomap Algorithm

**Reference:** Rosvall & Bergstrom, *Proc. Natl. Acad. Sci. USA* 105, 1118–1123 (2008)

**Function signature:**
```
double Infomap(PUNGraph& Graph, TCnComV& CmtyV)
```

Instead of maximizing modularity, Infomap minimizes a **map equation** — the expected description length of a random walk on the graph. Shorter description length implies better community structure.

**Internal state variables:**

| Variable | Type | Meaning |
|---|---|---|
| `PAlpha` | `TIntFltH` | Visit probability for each node (proportional to degree) |
| `Module` | `TIntH` | Current module assignment per node |
| `Qi` | `TIntFltH` | Exit probability for each module |
| `SumPAlphaLogPAlpha` | `double` | Running entropy term |

**Algorithm loop:**

1. Initialize: each node starts in its own module; `PAlpha[v] = deg(v) / (2|E|)`.
2. Shuffle node order randomly.
3. For each node, try moving it to the module of each neighbor; keep the move if it reduces the code length computed by `TSnapDetail::Equation`.
4. Repeat until no improvement (`MinCodeLength >= PrevIterationCodeLength`).
5. Collect modules into `CmtyV`.

The return value is the **minimum code length** (in nats), not modularity. The community example application notes this distinction [examples/community/community.cpp:35-39]().

**`TSnapDetail::Equation` formula:**

The function [snap-core/cmty.cpp:109-125]() computes:

```
L = (ΣQi)·log(ΣQi) - 2·ΣQi·log(Qi) - ΣPα·log(Pα) + Σ(Qi + Pα)·log(Qi + Pα)
```

Sources: [snap-core/cmty.cpp:337-417](), [snap-core/cmty.cpp:109-125](), [snap-core/cmty.cpp:54-107]()

---

## Online (Incremental) Infomap

**Function signatures:**
```
double InfomapOnline(PUNGraph& Graph, int n1, int n2,
    TIntFltH& PAlpha, double& SumPAlphaLogPAlpha,
    TIntFltH& Qi, TIntH& Module, int& Br, TCnComV& CmtyV)
```

`InfomapOnline` updates an existing Infomap partition when a new edge `(n1, n2)` is added to the graph. It delegates to `TSnapDetail::InfomapOnlineIncrement` which:

1. Adds nodes `n1` and/or `n2` to the graph if they are new (assigning each a fresh singleton module, incrementing `Br`).
2. Adds the edge `n1 → n2`.
3. Updates `PAlpha` for both endpoints based on new degrees.
4. Runs a local optimization loop over just the two affected nodes and their neighbors.

This avoids re-running the full Infomap algorithm on each edge insertion, making it suitable for streaming graph scenarios.

**Caller is responsible for maintaining state** across calls: `PAlpha`, `SumPAlphaLogPAlpha`, `Qi`, `Module`, and `Br` must be initialized once and passed by reference for each subsequent call.

Sources: [snap-core/cmty.cpp:214-306](), [snap-core/cmty.cpp:419-439]()

---

## Modularity Utilities

These are template functions in [snap-core/cmty.h:45-91]() and work with any `PGraph` type.

### `GetModularity`

```cpp
// For a single community (set of node IDs):
template<typename PGraph>
double GetModularity(const PGraph& G, const TIntV& NIdV, int GEdges=-1);

// For a full partition:
template<typename PGraph>
double GetModularity(const PGraph& G, const TCnComV& CmtyV, int GEdges=-1);
```

Modularity of a community `S` is:

```
Q(S) = (EdgesIn(S) - EEdgesIn(S)) / (2 * |E|)
```

Where `EdgesIn(S)` is the count of edges with both endpoints in `S`, and `EEdgesIn(S)` is the expected count under a null model. The multi-community overload sums over all communities in `CmtyV`.

Supplying `GEdges` avoids the O(|E|) call to `Graph->GetEdges()`.

### `GetEdgesInOut`

```cpp
template<typename PGraph>
void GetEdgesInOut(const PGraph& Graph, const TIntV& NIdV,
    int& EdgesIn, int& EdgesOut);
```

Counts edges whose both endpoints are in `NIdV` (`EdgesIn`) and edges crossing the boundary (`EdgesOut`). `EdgesIn` is halved at the end to avoid double-counting (since the graph is undirected).

Sources: [snap-core/cmty.h:45-91]()

---

## Community Evolution

These functions track how communities change across a sequence of graph snapshots stored in a single file.

**Diagram: Community Evolution Pipeline**

```mermaid
flowchart LR
    File["Input file (InFNm)"] --> Parse["TSsParser reads snapshots separated by # markers"]
    Parse --> Batch["CmtyEvolutionFileBatch\n(builds sizesCont, cCont, edges)"]
    Batch --> BulkGraph["PUNGraph per snapshot"]
    BulkGraph --> Alg["CommunityGirvanNewman /\nCommunityCNM /\nInfomap"]
    Alg --> Track["Track community identity\nacross time steps using alpha/beta thresholds"]
    Track --> VecForm["CmtyEvolutionFileBatchV\n(converts to TIntIntVH)"]
    VecForm --> JSON["CmtyEvolutionJson\n(serialize to D3.js-compatible JSON)"]
```

### `CmtyEvolutionFileBatch`

```
void CmtyEvolutionFileBatch(TStr InFNm, TIntIntHH& sizesCont, TIntIntHH& cCont,
    TIntIntVH& edges, double alpha, double beta, int CmtyAlg)
```

Reads a multi-snapshot graph file. Each snapshot is separated by a line starting with `#`. For each snapshot:
- Builds a `PUNGraph`, removes self-edges.
- Runs the selected community algorithm (`CmtyAlg`: 1=GN, 2=CNM, 3=Infomap).
- Tracks community identity across time using two thresholds:
  - `alpha`: minimum fraction of a previous community that must appear in a new community to preserve its label.
  - `beta`: minimum fraction of a new community that must come from a specific previous community.

### `CmtyEvolutionFileBatchV`

Wraps `CmtyEvolutionFileBatch` and converts `TIntIntHH` results to `TIntIntVH` (hash of integer vectors indexed by community ID), making it easier to iterate over time series per community.

### `CmtyEvolutionJson`

Serializes the results into a JSON string compatible with **D3.js** for visualization. The output contains two arrays:
- `"edges"`: transitions between communities across time steps (fields: `n1`, `n2`, `w`, `t0`, `t1`).
- `"communities"`: community sizes per time step (fields: `id`, `size`, `t`).

Sources: [snap-core/cmty.cpp:441-842](), [snap-core/cmty.h:31-34]()

---

## Reeb Graph Utilities

Two functions build a **Reeb graph** — a topological summary of a temporal directed graph — where nodes with a time attribute `t` are grouped into components at each focus time point.

| Function | Description |
|---|---|
| `ReebSimplify` | Uses `GetWccs` to find connected components at each time slice |
| `ReebRefine` | Uses a finer topological decomposition based on in/out degree patterns at each node |

Both functions share the same signature:

```
void ReebSimplify(PNGraph& Graph, TIntH& t, int e,
    PNGraph& gFinal, TIntH& tFinal, bool collapse)
```

- `Graph`: input directed graph where each node has a time value in `t`.
- `e`: epsilon window size around each focus time point.
- `gFinal` / `tFinal`: output Reeb graph and its node timestamps.
- `collapse`: if `true`, chains of degree-2 nodes are contracted.

These are lower-level topological tools; they do not produce a `TCnComV` partition.

Sources: [snap-core/cmty.cpp:844-982](), [snap-core/cmty.cpp:984-1250+](), [snap-core/cmty.h:35-36]()

---

## `community` Example Application

The example at [examples/community/community.cpp]() demonstrates all three algorithms on a `PUNGraph` loaded from a tab-separated edge list.

**Usage:**
```
community -i:<graph.txt> -o:<communities.txt> -a:<1|2|3>
```

| Flag | Default | Description |
|---|---|---|
| `-i:` | `graph.txt` | Input edge list file |
| `-o:` | `communities.txt` | Output file |
| `-a:` | `2` | Algorithm: 1=Girvan-Newman, 2=CNM, 3=Infomap |

**Output format:** tab-separated `NodeId` and `CommunityId`, preceded by header lines for node count, edge count, algorithm name, and modularity or code length.

For Girvan-Newman and CNM, the header prints `Modularity: <Q>`. For Infomap, it prints `Average code length: <L>`.

Sources: [examples/community/community.cpp:1-52](), [examples/community/ReadMe.txt:1-34]()

---

## Data Types Reference

| Type | Definition | Role |
|---|---|---|
| `TCnCom` | Vector of `TInt` node IDs | One community |
| `TCnComV` | Vector of `TCnCom` | Full partition output |
| `TIntFltH` | `THash<TInt, TFlt>` | Node visit probabilities (`PAlpha`), module exit probs (`Qi`) |
| `TIntH` | `THash<TInt, TInt>` | Module assignment per node, degree maps |
| `TIntIntHH` | Hash of `TIntH` | Community membership over time |
| `TIntIntVH` | Hash of `TIntV` | Time-series community data |

Sources: [snap-core/cmty.h:1-93](), [snap-core/cmty.cpp:339-358]()

---

# Page: Graph Statistics and Analysis

# Graph Statistics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cascades/cascades.cpp](examples/cascades/cascades.cpp)
- [examples/magfit/magfit.cpp](examples/magfit/magfit.cpp)
- [examples/mkdatasets/mkdatasets.cpp](examples/mkdatasets/mkdatasets.cpp)
- [examples/testgraph/testgraph.cpp](examples/testgraph/testgraph.cpp)
- [snap-adv/kronecker.h](snap-adv/kronecker.h)
- [snap-core/anf.cpp](snap-core/anf.cpp)
- [snap-core/anf.h](snap-core/anf.h)
- [snap-core/gstat.cpp](snap-core/gstat.cpp)
- [snap-core/gstat.h](snap-core/gstat.h)
- [snap-core/statplot.h](snap-core/statplot.h)
- [snap-core/timenet.cpp](snap-core/timenet.cpp)

</details>



This page covers the classes and functions in SNAP for computing, storing, and visualizing a comprehensive set of graph statistics. The primary components are `TGStat` for single-snapshot statistics, `TGStatVec` for tracking statistics over a sequence of snapshots, and `TGraphAnf` for approximate neighborhood function (ANF) computation used in diameter estimation.

For the underlying graph algorithms that feed into these statistics (BFS, connected components, clustering coefficients, centrality), see pages [5.2](#5.2), [5.3](#5.3), and [5.4](#5.4). For standalone plot functions for individual properties, the `statplot.h` functions are also described here.

---

## Overview

The statistics subsystem is implemented across three files:

| File | Role |
|---|---|
| `snap-core/gstat.h` | `TGStat` and `TGStatVec` class declarations and template implementations |
| `snap-core/gstat.cpp` | `TGStat` and `TGStatVec` non-template method implementations |
| `snap-core/anf.h` | `TGraphAnf` template class and `TSnap::GetAnf*` free functions |
| `snap-core/anf.cpp` | ANF helper functions (`CalcEffDiam`, `CalcAvgDiamPdf`, etc.) |
| `snap-core/statplot.h` | Standalone per-property plot functions (`PlotInDegDistr`, `PlotHops`, etc.) |

**Architecture overview:**

```mermaid
flowchart TD
    G["PGraph (PNGraph / PUNGraph / PNEGraph)"]
    GS["TGStat\n(single snapshot)"]
    GSV["TGStatVec\n(sequence of snapshots)"]
    ANF["TGraphAnf\n(ANF bit vectors)"]
    PLOT["TGnuPlot\n(output charts)"]
    STAT["TSnap algorithm functions\n(GetAnf, GetClustCf, GetMxWcc, etc.)"]

    G -->|"TakeStat()"| GS
    GS -->|"Add()"| GSV
    GS -->|"TakeDiam() calls"| ANF
    ANF -->|"GetGraphAnf()"| GS
    GS -->|"Plot() / PlotAll()"| PLOT
    GSV -->|"PlotAllVsX() / ImposeDistr()"| PLOT
    STAT -->|"called by TakeBasicStat, TakeClustCf, etc."| GS
```

Sources: [snap-core/gstat.h:1-214](), [snap-core/anf.h:1-64](), [snap-core/statplot.h:1-30]()

---

## Scalar Statistics: `TGStatVal`

`TGStatVal` is an enum that identifies each scalar metric a `TGStat` can store.

[snap-core/gstat.h:15-24]()

| Enum value | Meaning |
|---|---|
| `gsvNodes` | Total node count |
| `gsvZeroNodes` | Nodes with degree 0 |
| `gsvNonZNodes` | Nodes with degree > 0 |
| `gsvSrcNodes` | Nodes with out-degree > 0 |
| `gsvDstNodes` | Nodes with in-degree > 0 |
| `gsvEdges` | Total edge count |
| `gsvUniqEdges` | Unique (de-duplicated) edges |
| `gsvBiDirEdges` | Bidirectional edge count |
| `gsvWccNodes` / `gsvWccEdges` | Nodes/edges in the largest WCC |
| `gsvSccNodes` / `gsvSccEdges` | Nodes/edges in the largest SCC |
| `gsvBccNodes` / `gsvBccEdges` | Nodes/edges in the largest biconnected component |
| `gsvFullDiam` | Full (maximum) diameter (mean over runs) |
| `gsvEffDiam` | Effective (90th-percentile) diameter |
| `gsvEffWccDiam` | Effective diameter restricted to WCC |
| `gsvFullDiamDev` / `gsvEffDiamDev` | Std. deviation over diameter runs |
| `gsvClustCf` | Average clustering coefficient |
| `gsvOpenTriads` | Count of open triads |
| `gsvClosedTriads` | Count of closed triads |
| `gsvWccSize` | `WccNodes / Nodes` |
| `gsvSccSize` | `SccNodes / Nodes` |
| `gsvBccSize` | `BccNodes / Nodes` |

---

## Distribution Statistics: `TGStatDistr`

`TGStatDistr` identifies distribution-valued statistics, stored as `TFltPrV` (vector of `(x, y)` pairs).

[snap-core/gstat.h:27-32]()

| Enum value | Distribution stored |
|---|---|
| `gsdInDeg` | In-degree count distribution |
| `gsdOutDeg` | Out-degree count distribution |
| `gsdWcc` | WCC size count distribution |
| `gsdScc` | SCC size count distribution |
| `gsdHops` | ANF hop plot (reachable pairs vs. hops) |
| `gsdWccHops` | Same, restricted to WCC |
| `gsdSngVal` | Singular value rank distribution |
| `gsdSngVec` | Leading left singular vector rank distribution |
| `gsdClustCf` | Clustering coefficient vs. degree |
| `gsdTriadPart` | Triad participation distribution |

---

## `TGStat`: Single Snapshot Statistics

`TGStat` stores all computed statistics for one graph at one point in time.

```mermaid
classDiagram
    class TGStat {
        +TSecTm Time
        +TStr GraphNm
        +TIntFltH ValStatH
        +THash~TInt,TFltPrV~ DistrStatH
        +int NDiamRuns$
        +int TakeSngVals$
        +TakeStat(Graph, Time, StatFSet, GraphName)
        +TakeBasicStat(Graph, IsMxWcc)
        +TakeSccStat(Graph, StatFSet)
        +TakeBccStat(Graph, StatFSet)
        +TakeDegDistr(Graph, StatFSet)
        +TakeDiam(Graph, StatFSet, IsMxWcc)
        +TakeConnComp(Graph, StatFSet)
        +TakeClustCf(Graph, SampleNodes)
        +TakeTriadPart(Graph)
        +TakeSpectral(Graph, StatFSet, TakeSngVals)
        +GetVal(StatVal) double
        +GetDistr(Distr) TFltPrV
        +Plot(Distr, FNmPref, Desc, PowerFit)
        +PlotAll(FNmPref, Desc, PowerFit)
        +DumpValStat()
        +AvgGStat(GStatVec)
    }
    class PGStat {
        <<typedef TPt~TGStat~>>
    }
    PGStat --> TGStat
```

Sources: [snap-core/gstat.h:36-151]()

### Construction

`TGStat` can be constructed directly from any supported graph type:

```
TGStat(const PNGraph& Graph, const TSecTm& Time, TFSet StatFSet, const TStr& GraphName)
TGStat(const PUNGraph& Graph, ...)
TGStat(const PNEGraph& Graph, ...)
template<class PGraph> TGStat(const PGraph& Graph, ...)
```

The static factory `TGStat::New(...)` returns a `PGStat` (reference-counted pointer). The constructor calls `TakeStat()` to populate all metrics.

Sources: [snap-core/gstat.h:60-80](), [snap-core/gstat.cpp:25-45]()

### Controlling Which Statistics Are Computed: `TFSet`

`TakeStat()` takes a `TFSet` (a set of flag integers) that selects which statistics to compute. Preset sets are provided as static methods:

| Method | What it includes |
|---|---|
| `TGStat::NoStat()` | Nothing (`gsvNone`) — skips all computation |
| `TGStat::BasicStat()` | Empty `TFSet` — only basic counts via `TakeBasicStat()` |
| `TGStat::DegDStat()` | `gsdInDeg`, `gsdOutDeg` |
| `TGStat::NoDiamStat()` | Degrees + `gsdWcc` + `gsdScc` |
| `TGStat::NoSvdStat()` | All except singular values |
| `TGStat::AllStat()` | Everything, including SVD and full diameter |

Sources: [snap-core/gstat.cpp:376-405]()

### Computation Flow Inside `TakeStat()`

The specialized `TakeStat(PNGraph, ...)` implementation shows the full computation order:

**Diagram: TakeStat() call sequence (PNGraph specialization)**

```mermaid
flowchart TD
    TS["TakeStat(PNGraph, Time, StatFSet, Name)"]
    B1["TakeBasicStat(Graph, false)\ngsvNodes, gsvEdges, gsvBiDirEdges, ..."]
    B2["TakeDiam(Graph, StatFSet, false)\nANF on full graph"]
    B3["TakeBasicStat(WccGraph, true)\ngsvWccNodes, gsvWccEdges, ..."]
    B4["TakeDiam(WccGraph, StatFSet, true)\nANF on WCC"]
    B5["TakeSccStat(Graph, StatFSet)\ngsvSccNodes, gsvSccEdges, gsvSccSize"]
    B6["TakeBccStat(Graph, StatFSet)\ngsvBccNodes, gsvBccEdges, gsvBccSize"]
    B7["TakeDegDistr(Graph, StatFSet)\ngsdInDeg, gsdOutDeg"]
    B8["TakeConnComp(Graph, StatFSet)\ngsdWcc, gsdScc"]
    B9["TakeSpectral(Graph, StatFSet)\ngsdSngVal, gsdSngVec"]
    B10["TakeClustCf(Graph)\ngsvClustCf, gsvOpenTriads, gsvClosedTriads, gsdClustCf"]
    B11["TakeTriadPart(Graph)\ngsdTriadPart"]

    TS --> B1
    TS --> B2
    TS --> B3
    TS --> B4
    TS --> B5
    TS --> B6
    TS --> B7
    TS --> B8
    TS --> B9
    TS --> B10
    TS --> B11
```

Sources: [snap-core/gstat.cpp:105-135]()

The generic template version (`TakeStat<PGraph>`) converts the graph to `PNGraph` before invoking diameter and spectral steps, since those are implemented only for directed graphs.

[snap-core/gstat.h:218-254]()

### Diameter Computation in `TakeDiam()`

`TakeDiam()` uses ANF to estimate effective diameter. It runs `NDiamRuns` independent ANF passes (default 10) and averages the results:

```
SetVal(gsvEffDiam, DiamMom.GetMean())
SetVal(gsvEffDiamDev, DiamMom.GetSDev())
```

Full diameter (`gsvFullDiam`) uses `TSnap::GetBfsFullDiam()` with a random start node. Both means and standard deviations are stored.

[snap-core/gstat.h:331-388]()

Static variable `TGStat::NDiamRuns` (default `10`) controls how many ANF runs are averaged. `TGStat::TakeSngVals` (default `100`) controls how many singular values are computed.

[snap-core/gstat.cpp:3-4]()

### Accessing Results

```
double GetVal(const TGStatVal& StatVal) const;
const TFltPrV& GetDistr(const TGStatDistr& Distr) const;
bool HasVal(const TGStatVal& StatVal) const;
bool HasDistr(const TGStatDistr& Distr) const;
```

Scalar stats are stored in `ValStatH` (`TIntFltH`, keyed by `int(TGStatVal)`). Distribution stats are stored in `DistrStatH` (`THash<TInt, TFltPrV>`).

### Plotting

```
void Plot(const TGStatDistr& Distr, const TStr& FNmPref, ...) const;
void Plot(const TFSet& FSet, const TStr& FNmPref, ...) const;
void PlotAll(const TStr& FNmPref, ...) const;
void DumpValStat();
```

Each distribution is passed to `TGnuPlot` with axis labels and scale type from `GetPlotInfo(TGStatDistr)`.

| Distribution | File prefix | Axes | Scale |
|---|---|---|---|
| `gsdInDeg` | `inDeg` | In-degree / Count | Log-log |
| `gsdOutDeg` | `outDeg` | Out-degree / Count | Log-log |
| `gsdWcc` | `wcc` | WCC size / Count | Log-log |
| `gsdScc` | `scc` | SCC size / Count | Log-log |
| `gsdHops` | `hop` | Hops / Reachable pairs | Log-Y |
| `gsdWccHops` | `wccHop` | Hops / Reachable pairs (WCC) | Log-Y |
| `gsdSngVal` | `sval` | Rank / Singular value | Log-log |
| `gsdSngVec` | `svec` | Rank / Left singular vector | Log-log |
| `gsdClustCf` | `ccf` | Degree / Avg clustering coeff | Log-log |
| `gsdTriadPart` | `triad` | Triads per node / Node count | Log-log |

Sources: [snap-core/gstat.cpp:358-374]()

### Averaging Multiple Snapshots

```
void AvgGStat(const PGStatVec& GStatVec, const bool& ClipAt1=false);
void AvgGStat(const TGStatV& GStatV, const bool& ClipAt1=false);
```

Computes element-wise means of both scalar and distribution statistics across a collection of `TGStat` objects. Useful for averaging over multiple random graph realizations.

[snap-core/gstat.cpp:243-287]()

---

## `TGStatVec`: Sequence of Graph Snapshots

`TGStatVec` holds an ordered collection of `PGStat` objects (`TGStatV = TVec<PGStat>`), typically representing a graph growing over time.

```mermaid
classDiagram
    class TGStatVec {
        +TTmUnit TmUnit
        +TFSet StatFSet
        +TGStatV GStatV
        +uint MinNodesEdges$
        +Add(Graph, Time, GraphNm)
        +Sort(SortBy, Asc)
        +GetValV(XVal, YVal, ValV)
        +GetAvgGStat() PGStat
        +Plot(XVal, YVal, OutFNm, Desc, Scale, PowerFit)
        +PlotAllVsX(XVal, OutFNm, Desc, Scale, PowerFit)
        +ImposeDistr(Distr, FNmPref, Desc, ExpBin, PowerFit)
        +SaveTxt(FNmPref, Desc)
        +DelBefore(Tm)
        +DelAfter(Tm)
        +DelSmallNodes(MinNodes)
    }
    class PGStatVec {
        <<typedef TPt~TGStatVec~>>
    }
    PGStatVec --> TGStatVec
    TGStatVec "1" --> "*" TGStat : "GStatV"
```

Sources: [snap-core/gstat.h:153-213]()

### Adding Snapshots

```
void Add(const PNGraph& Graph, const TSecTm& Time, const TStr& GraphNm=TStr());
void Add(const PUNGraph& Graph, ...);
void Add(const PNEGraph& Graph, ...);
```

Graphs with fewer nodes than `TGStatVec::MinNodesEdges` (default `10`) are silently skipped.

[snap-core/gstat.cpp:459-481]()

### Plotting Over Time

`PlotAllVsX(XVal, OutFNm, ...)` generates one plot file per computed scalar statistic, with `XVal` on the horizontal axis. Typically `XVal = gsvNodes` or `XVal = gsvTime`.

`ImposeDistr(Distr, FNmPref, ...)` overlays the distribution from every snapshot on a single chart — useful for visualizing how degree distributions evolve.

[snap-core/gstat.cpp:548-581]()

### Usage with `TTimeNet`

`TTimeNet::TimeGrowth()` demonstrates the intended workflow: it slices the graph into temporal buckets and adds each cumulative subgraph to a `TGStatVec`:

[snap-core/timenet.cpp:88-104]()

---

## `TGraphAnf`: Approximate Neighborhood Function

`TGraphAnf<PGraph>` implements the ANF algorithm (Palmer, Gibbons, Faloutsos — KDD 2002) for approximating the number of nodes reachable from each node within `h` hops.

### Algorithm Internals

The core uses the Flajolet-Martin probabilistic counting sketch. Each node is assigned `NApprox` bit arrays (default 32). At each hop, each node's bit array is union-ed with those of its neighbors.

| Member | Type | Role |
|---|---|---|
| `NIdToBitPosH` | `THash<TInt, uint64>` | Maps node ID to byte offset in `BitV` |
| `NApprox` | `TInt` | Number of parallel approximations (must be multiple of 8) |
| `NBits` | `TInt` | `log2(nodes) + MoreBits` |
| `MoreBits` | `TInt` | Extra bits for accuracy (default 5) |
| `ApproxBytes` | `TInt` | `NApprox / 8` |

Sources: [snap-core/anf.h:33-64]()

**Diagram: TGraphAnf data flow**

```mermaid
flowchart LR
    Init["InitAnfBits(BitV)\nassign random trailing-zero positions per node"]
    GAnf["GetGraphAnf(DistNbrsV, MxDist, IsDir)"]
    Iter["For each hop dist:\nUnion(BitV, NIdOffset, LastBitsV, NId2Offset)\nfor all edges"]
    Count["GetCount(BitV, NIdOffset)\n= pow(2, AvgLstZero) / 0.77351"]
    NPairs["NPairs = sum of GetCount over all nodes"]
    Out["DistNbrsV.Add(TIntFltKd(dist, NPairs))"]
    Stop["Stop if NPairs change < 0.1%"]

    Init --> GAnf
    GAnf --> Iter
    Iter --> Count
    Count --> NPairs
    NPairs --> Out
    Out --> Stop
    Stop -->|"not converged"| Iter
```

Sources: [snap-core/anf.h:147-183]()

### Free Functions

```
// ANF for a single node:
TSnap::GetAnf(Graph, SrcNId, DistNbrsV, MxDist, IsDir, NApprox=32)

// ANF for the whole graph (all-pairs):
TSnap::GetAnf(Graph, DistNbrsV, MxDist, IsDir, NApprox=32)

// Effective diameter (single run):
double TSnap::GetAnfEffDiam(Graph, IsDir, Percentile, NApprox)

// Effective diameter (averaged over NRuns):
double TSnap::GetAnfEffDiam(Graph, NRuns=1, NApprox=-1)
```

`NApprox` is auto-scaled in the multi-run variant: 64 for graphs < 100K nodes, 32 for < 1M nodes, 16 otherwise.

[snap-core/anf.h:203-238]()

### Effective Diameter Helpers

Located in `TSnap::TSnapDetail`:

```
double CalcEffDiam(const TIntFltKdV& DistNbrsCdfV, const double& Percentile=0.9)
double CalcEffDiamPdf(const TIntFltKdV& DistNbrsPdfV, const double& Percentile=0.9)
double CalcAvgDiamPdf(const TIntFltKdV& DistNbrsPdfV)
```

`CalcEffDiam` linearly interpolates between the two CDF points that bracket `Percentile * TotalPairs`.

[snap-core/anf.cpp:7-57]()

---

## Standalone Plot Functions (`statplot.h`)

These template functions each compute one property and immediately write a PNG chart via `TGnuPlot`. They do not require a `TGStat` object.

```mermaid
flowchart LR
    PG["PGraph"]
    PlotInDeg["PlotInDegDistr(Graph, FNmPref, DescStr, PlotCCdf, PowerFit)"]
    PlotOutDeg["PlotOutDegDistr(Graph, FNmPref, ...)"]
    PlotWcc["PlotWccDistr(Graph, FNmPref, ...)"]
    PlotScc["PlotSccDistr(Graph, FNmPref, ...)"]
    PlotCCf["PlotClustCf(Graph, FNmPref, ...)"]
    PlotHops["PlotHops(Graph, FNmPref, ..., IsDir, NApprox)"]
    PlotSP["PlotShortPathDistr(Graph, FNmPref, ..., TestNodes)"]
    PlotKCN["PlotKCoreNodes(Graph, FNmPref, ...)"]
    PlotKCE["PlotKCoreEdges(Graph, FNmPref, ...)"]
    PNG["PNG file output via TGnuPlot"]

    PG --> PlotInDeg & PlotOutDeg & PlotWcc & PlotScc & PlotCCf & PlotHops & PlotSP & PlotKCN & PlotKCE
    PlotInDeg & PlotOutDeg & PlotWcc & PlotScc & PlotCCf & PlotHops & PlotSP & PlotKCN & PlotKCE --> PNG
```

Sources: [snap-core/statplot.h:1-189]()

| Function | Underlying computation | Output file prefix |
|---|---|---|
| `PlotInDegDistr` | `TSnap::GetInDegCnt` | `inDeg.` or `inDegC.` |
| `PlotOutDegDistr` | `TSnap::GetOutDegCnt` | `outDeg.` or `outDegC.` |
| `PlotWccDistr` | `TSnap::GetWccSzCnt` | `wcc.` |
| `PlotSccDistr` | `TSnap::GetSccSzCnt` | `scc.` |
| `PlotClustCf` | `TSnap::GetClustCf` | `ccf.` |
| `PlotHops` | `TSnap::GetAnf` + `CalcEffDiam` | `hop.` |
| `PlotShortPathDistr` | `TBreathFS<PGraph>::DoBfs` | `diam.` |
| `PlotKCoreNodes` | `TSnap::GetKCoreNodes` | `coreNodes.` |
| `PlotKCoreEdges` | `TSnap::GetKCoreEdges` | `coreEdges.` |

Non-template spectral functions (operating on `PUNGraph` or `PNGraph` specifically):

| Function | Notes |
|---|---|
| `PlotEigValRank(PUNGraph, EigVals, ...)` | Eigenvalue rank plot |
| `PlotEigValDistr(PUNGraph, EigVals, ...)` | Leading eigenvector distribution |
| `PlotSngValRank(PNGraph, SngVals, ...)` | Singular value rank plot |
| `PlotSngVec(PNGraph, ...)` | Leading left singular vector |

---

## Static Global Parameters

| Symbol | Location | Default | Purpose |
|---|---|---|---|
| `TGStat::NDiamRuns` | `gstat.cpp:3` | `10` | ANF runs averaged per diameter estimate |
| `TGStat::TakeSngVals` | `gstat.cpp:4` | `100` | Number of singular values in spectral analysis |
| `TGStatVec::MinNodesEdges` | `gstat.cpp:409` | `10` | Minimum nodes for a snapshot to be recorded |

These can be modified at runtime before calling `TakeStat()` or `TGStatVec::Add()`.

---

## Serialization

Both `TGStat` and `TGStatVec` support binary serialization via SNAP's stream infrastructure:

```
TGStat::Save(TSOut& SOut) const
static PGStat TGStat::Load(TSIn& SIn)

TGStatVec::Save(TSOut& SOut) const
static PGStatVec TGStatVec::Load(TSIn& SIn)
```

`TGStatVec::SaveTxt(FNmPref, Desc)` writes a tab-separated text file (`growth.<FNmPref>.tab`) with one row per snapshot, one column per scalar statistic.

Sources: [snap-core/gstat.cpp:42-45](), [snap-core/gstat.cpp:434-438](), [snap-core/gstat.cpp:584-605]()

---

# Page: Graph I/O and Generation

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

# Page: Loading and Saving Graphs

# Loading and Saving Graphs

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



This page covers the graph I/O functions in `snap-core/gio.h` and `snap-core/gio.cpp`. These functions handle reading and writing graphs in several text and structured formats. All functions live in the `TSnap` namespace and are template-based, meaning they work with any `PGraph` pointer type (`PUNGraph`, `PNGraph`, `PNEANet`, etc.). For synthetic graph generation, see [Graph Generators](#7.2). For the graph types themselves, see [Basic Graph Types](#3.1) and [Attributed Networks: TNEANet](#3.2).

---

## Function Overview

The following table summarizes all load and save functions declared in [snap-core/gio.h:17-62]():

| Function | Direction | Graph Type | Format |
|---|---|---|---|
| `LoadEdgeList` | Load | Any `PGraph` | Whitespace or custom-separator edge list (integer IDs) |
| `LoadEdgeListStr` | Load | Any `PGraph` | Whitespace edge list (string node IDs) |
| `LoadEdgeListNet` | Load | `PNEANet` | Attributed edge list with schema headers |
| `LoadConnList` | Load | Any `PGraph` | Connection list (one source + multiple destinations per line) |
| `LoadConnListStr` | Load | Any `PGraph` | Connection list (string node IDs) |
| `LoadPajek` | Load | Any `PGraph` | Pajek `.PAJ` / `.NET` format |
| `LoadDyNet` | Load | `PNGraph` | DyNetML XML format (first network only) |
| `LoadDyNetGraphV` | Load | `TVec<PNGraph>` | DyNetML XML format (all networks) |
| `SaveEdgeList` | Save | Any `PGraph` | Tab-separated edge list |
| `SaveEdgeListNet` | Save | `PNEANet` | Attributed edge list with schema headers |
| `SavePajek` | Save | Any `PGraph` | Pajek `.NET` format (four overloads) |
| `SaveMatlabSparseMtx` | Save | Any `PGraph` | MATLAB sparse matrix triplet format |
| `SaveGViz` | Save | Any `PGraph` | GraphViz `.DOT` format (two overloads) |

---

## Format and Function Map

**Diagram: File formats to I/O functions**

```mermaid
flowchart LR
  EdgeListFile["Edge list file\n(integer node IDs)"]
  EdgeListStrFile["Edge list file\n(string node IDs)"]
  AttrNetFile["Attributed edge list file\n(#NODES / #EDGES schema)"]
  ConnListFile["Connection list file\n(integer node IDs)"]
  ConnListStrFile["Connection list file\n(string node IDs)"]
  PajekFile["Pajek .NET / .PAJ file"]
  DyNetFile["DyNetML XML file"]
  MatlabFile["MATLAB sparse matrix file"]
  GVizFile["GraphViz .DOT file"]

  EdgeListFile -- "LoadEdgeList()" --> AnyPGraph["Any PGraph"]
  EdgeListStrFile -- "LoadEdgeListStr()" --> AnyPGraph
  AttrNetFile -- "LoadEdgeListNet()" --> PNEANet["PNEANet"]
  ConnListFile -- "LoadConnList()" --> AnyPGraph
  ConnListStrFile -- "LoadConnListStr()" --> AnyPGraph
  PajekFile -- "LoadPajek()" --> AnyPGraph
  DyNetFile -- "LoadDyNet()" --> PNGraph["PNGraph"]
  DyNetFile -- "LoadDyNetGraphV()" --> TVecPNGraph["TVec<PNGraph>"]

  AnyPGraph -- "SaveEdgeList()" --> EdgeListFile
  PNEANet -- "SaveEdgeListNet()" --> AttrNetFile
  AnyPGraph -- "SavePajek()" --> PajekFile
  AnyPGraph -- "SaveMatlabSparseMtx()" --> MatlabFile
  AnyPGraph -- "SaveGViz()" --> GVizFile
```

Sources: [snap-core/gio.h:17-66]()

---

## Loading Graphs

### `LoadEdgeList`

Defined at [snap-core/gio.h:71-101]().

Reads a plain text file where each line encodes a single edge as two integer node IDs separated by whitespace (or a custom separator character). Lines beginning with `#` are treated as comments and skipped. The column indices of source and destination IDs are configurable via `SrcColId` and `DstColId` (defaults: 0 and 1).

```
# Comments are ignored
# FromNodeId  ToNodeId
0  1
0  2
1  3
```

Two overloads exist:

| Signature | Separator |
|---|---|
| `LoadEdgeList(InFNm, SrcColId=0, DstColId=1)` | Any whitespace (`ssfWhiteSep`) |
| `LoadEdgeList(InFNm, SrcColId, DstColId, Separator)` | Explicit single character |

Both call `Defrag()` on the graph before returning.

Sources: [snap-core/gio.h:18-20](), [snap-core/gio.h:71-101](), [snap-core/doc/gio.h.txt:16-26]()

---

### `LoadEdgeListStr`

Defined at [snap-core/gio.h:103-134]().

Identical to `LoadEdgeList`, except node IDs in the file are arbitrary strings. The function internally maintains a `TStrHash<TInt>` (`StrToNIdH`) mapping each unique string to a consecutive integer node ID.

Two overloads:

| Signature | Behavior |
|---|---|
| `LoadEdgeListStr(InFNm, SrcColId=0, DstColId=1)` | String mapping is discarded after load |
| `LoadEdgeListStr(InFNm, SrcColId, DstColId, StrToNIdH)` | Caller receives the mapping in `StrToNIdH` |

To reverse-look up a node name from an ID after the second overload: `StrToNIdH.GetKey(NId)`. To get the ID from a name: `StrToNIdH.GetKeyId(NodeName)`.

Sources: [snap-core/gio.h:24-26](), [snap-core/gio.h:103-134](), [snap-core/doc/gio.h.txt:28-41]()

---

### `LoadConnList` and `LoadConnListStr`

Defined at [snap-core/gio.h:136-171]().

Each line in the file contains a source node ID followed by one or more destination node IDs. This format natively represents isolated nodes (a line with only one ID and no destinations).

```
# source  dest1  dest2  ...
1  2  3  4
5
6  7
```

The above encodes edges `1→2`, `1→3`, `1→4`, isolated node `5`, and edge `6→7`.

`LoadConnListStr` is the string-ID variant; it requires a caller-supplied `TStrHash<TInt>& StrToNIdH` to receive the name-to-ID mapping.

Sources: [snap-core/gio.h:28-30](), [snap-core/gio.h:136-171](), [snap-core/doc/gio.h.txt:43-55]()

---

### `LoadPajek`

Defined at [snap-core/gio.h:173-206]().

Reads Pajek's `.PAJ` or `.NET` format. The parser scans forward to the `*vertices` section to load nodes, then reads a `*arcs` (directed) or `*edges` (undirected) section for edges. Both the edge-per-line format (`<src> <dst> [weight]`) and the adjacency-list format (`*arcslist` / `*edgeslist`) are supported.

Comments beginning with `%` are skipped.

Sources: [snap-core/gio.h:32-33](), [snap-core/gio.h:173-206](), [snap-core/doc/gio.h.txt:1-3]()

---

### `LoadDyNet` and `LoadDyNetGraphV`

Defined at [snap-core/gio.cpp:296-346]().

Reads DyNetML (ORA Network Analysis Data) XML format. The XML is parsed using SNAP's `TXmlLx` lexer. Each `<network>` element in the file becomes one directed `PNGraph`; `<link source="..." target="...">` elements become edges. String node names from the XML attributes are mapped to integer IDs via a `THashSet<TStr>`.

- `LoadDyNet` returns the **first** `<network>` encountered.
- `LoadDyNetGraphV` returns a `TVec<PNGraph>` with **all** networks.

Both functions support compressed input (`.zip`, `.gz`, etc.) transparently via `TZipIn`.

Sources: [snap-core/gio.cpp:296-346]()

---

### `LoadEdgeListNet`

Defined at [snap-core/gio.cpp:138-167]().

Loads a `PNEANet` (attributed directed multigraph) from a specially formatted text file. The format uses sentinel header lines to declare schemas for nodes and edges, followed by data rows.

#### File Format

The file is structured in blocks. Each block begins with a schema header and ends with `#END`.

```
#NODES  NId  Int:age  Flt:weight  Str:name
0  25  1.5  Alice
1  30  2.0  Bob
#END
#EDGES  SrcNId  DstNId  Int:timestamp  Str:label
0  1  1000  friend
1  0  1001  friend
#END
```

**Column header conventions:**

| Header token | Meaning |
|---|---|
| `NId` | Integer node ID |
| `SrcNId` | Integer source node ID |
| `DstNId` | Integer destination node ID |
| `Int:<name>` | Integer attribute named `<name>` |
| `Flt:<name>` | Float attribute named `<name>` |
| `Str:<name>` | String attribute named `<name>` |
| `__null__` | Deleted / missing attribute value |

The constants for these tokens are defined at [snap-core/gio.h:6-15]().

Sources: [snap-core/gio.h:22](), [snap-core/gio.cpp:138-167](), [snap-core/gio.h:6-15]()

---

## Saving Graphs

### `SaveEdgeList`

Defined at [snap-core/gio.h:208-221]().

Writes a graph to a plain text file. The header block is auto-generated with node and edge counts and graph directionality. Each subsequent line is a tab-separated pair of integer node IDs.

Output example (directed graph):
```
# Directed graph: mygraph.txt
# My description
# Nodes: 4 Edges: 5
# FromNodeId	ToNodeId
0	1
0	2
...
```

For undirected graphs, each unordered pair of nodes is written exactly once.

Sources: [snap-core/gio.h:46](), [snap-core/gio.h:208-221]()

---

### `SaveEdgeListNet`

Defined at [snap-core/gio.cpp:269-292]().

Inverse of `LoadEdgeListNet`. Writes a `PNEANet` using the `#NODES` / `#EDGES` schema format. The function calls `GetAttrNNames` and `GetAttrENames` on the graph to enumerate attribute names, writes them as schema headers, then writes all nodes and edges with their attribute values. Missing attributes are written as `__null__`.

Sources: [snap-core/gio.h:48](), [snap-core/gio.cpp:269-292]()

---

### `SavePajek`

Defined at [snap-core/gio.h:223-329]().

Four overloads are available:

| Overload | Extra parameters |
|---|---|
| `SavePajek(Graph, OutFNm)` | No color or label customization |
| `SavePajek(Graph, OutFNm, NIdColorH)` | `TIntStrH` mapping node IDs to color names |
| `SavePajek(Graph, OutFNm, NIdColorH, NIdLabelH)` | Adds `TIntStrH` mapping node IDs to string labels |
| `SavePajek(Graph, OutFNm, NIdColorH, NIdLabelH, EIdColorH)` | Adds `TIntStrH` mapping edge IDs to color names; requires `gfMultiGraph` flag |

Node colors default to `Red`; edge colors default to `Black`. Color names must be valid Pajek color identifiers. Directed graphs emit `*Arcs`, undirected graphs emit `*Edges`.

Sources: [snap-core/gio.h:50-56](), [snap-core/gio.h:223-329]()

---

### `SaveMatlabSparseMtx`

Defined at [snap-core/gio.h:332-348]().

Writes the graph as a MATLAB-readable sparse matrix in triplet (COO) format. Each line contains `<row> <col> 1`. Node IDs are remapped to consecutive 1-based indices. For undirected graphs, both `(i,j,1)` and `(j,i,1)` are written for each edge (excluding self-loops).

Sources: [snap-core/gio.h:58](), [snap-core/gio.h:332-348]()

---

### `SaveGViz`

Defined at [snap-core/gio.h:350-418]().

Two overloads emit a GraphViz `.DOT` file:

| Overload | Node rendering |
|---|---|
| `SaveGViz(Graph, OutFNm, Desc, NodeLabels, NIdColorH)` | Nodes optionally labeled; color via `TIntStrH` |
| `SaveGViz(Graph, OutFNm, Desc, NIdLabelH)` | Nodes labeled via `TIntStrH` string labels |

Directed graphs produce `digraph G { ... }` with `->` edges; undirected produce `graph G { ... }` with `--` edges.

Sources: [snap-core/gio.h:60-62](), [snap-core/gio.h:350-418]()

---

## Internal Architecture of the Attributed Network I/O

The `LoadEdgeListNet` / `SaveEdgeListNet` pair uses a set of internal helper functions, all defined in [snap-core/gio.cpp]().

**Diagram: Internal call structure for attributed network I/O**

```mermaid
flowchart TD
  LoadEdgeListNet["LoadEdgeListNet()\ngio.cpp:138"]
  ReadNodeSchemaFromFile["ReadNodeSchemaFromFile()\ngio.cpp:77"]
  ReadNodesFromFile["ReadNodesFromFile()\ngio.cpp:105"]
  ReadEdgeSchemaFromFile["ReadEdgeSchemaFromFile()\ngio.cpp:6"]
  ReadEdgesFromFile["ReadEdgesFromFile()\ngio.cpp:38"]

  SaveEdgeListNet["SaveEdgeListNet()\ngio.cpp:269"]
  WriteNodeSchemaToFile["WriteNodeSchemaToFile()\ngio.cpp:171"]
  WriteNodesToFile["WriteNodesToFile()\ngio.cpp:188"]
  WriteEdgeSchemaToFile["WriteEdgeSchemaToFile()\ngio.cpp:221"]
  WriteEdgesToFile["WriteEdgesToFile()\ngio.cpp:238"]

  LoadEdgeListNet --> ReadNodeSchemaFromFile
  LoadEdgeListNet --> ReadNodesFromFile
  LoadEdgeListNet --> ReadEdgeSchemaFromFile
  LoadEdgeListNet --> ReadEdgesFromFile

  SaveEdgeListNet --> WriteNodeSchemaToFile
  SaveEdgeListNet --> WriteNodesToFile
  SaveEdgeListNet --> WriteEdgeSchemaToFile
  SaveEdgeListNet --> WriteEdgesToFile
```

Sources: [snap-core/gio.cpp:1-292]()

Each schema-reading function parses a header line to build a `TStrIntH` (attribute name → column index) map. The corresponding data-reading function then uses that map to call `AddIntAttrDatN`, `AddFltAttrDatN`, `AddStrAttrDatN` (nodes) or `AddIntAttrDatE`, `AddFltAttrDatE`, `AddStrAttrDatE` (edges) on the graph.

`ReadEdgesFromFile` and `ReadNodesFromFile` both return `true` if the current line is another schema line (enabling interleaved `#NODES` and `#EDGES` blocks), and `false` on `#END` or EOF.

Sources: [snap-core/gio.cpp:38-71](), [snap-core/gio.cpp:105-136]()

---

## String Node ID Handling

Several loaders accept string node IDs. The mapping from string to integer is handled by `TStrHash<TInt>` (`StrToNIdH`), which assigns each unique string a unique integer key ID.

**Diagram: String-to-integer node ID mapping flow**

```mermaid
flowchart LR
  StringFile["Text file\n(string node IDs)"]
  TSsParser["TSsParser\n(file tokenizer)"]
  TStrHashTInt["TStrHash&lt;TInt&gt;\nStrToNIdH\nstring → NId"]
  PGraph["PGraph\n(integer NIds only)"]

  StringFile --> TSsParser
  TSsParser -- "Ss[SrcColId]" --> TStrHashTInt
  TSsParser -- "Ss[DstColId]" --> TStrHashTInt
  TStrHashTInt -- "AddKey() → NId" --> PGraph
```

Sources: [snap-core/gio.h:103-134]()

After loading, you can use:
- `StrToNIdH.GetKey(NId)` — look up the original string for a given integer node ID
- `StrToNIdH.GetKeyId(NodeName)` — look up the integer node ID for a given string

The version without `StrToNIdH` (`LoadEdgeListStr` two-argument overload) creates the hash internally and discards it, so no reverse mapping is available after the call.

Sources: [snap-core/gio.h:120-134](), [snap-core/doc/gio.h.txt:28-41]()

---

## Format Reference Summary

| Format | Extension | Direction | Attributes | Notes |
|---|---|---|---|---|
| Edge list | `.txt` | Any | No | Integer IDs; whitespace or custom separator |
| Edge list (string IDs) | `.txt` | Any | No | String IDs mapped to integers |
| Attributed edge list | `.txt` | Directed | Yes (Int/Flt/Str) | `#NODES`/`#EDGES`/`#END` blocks |
| Connection list | `.txt` | Any | No | One source, many destinations per line |
| Pajek | `.net`, `.paj` | Any | No | `*vertices`, `*arcs`/`*edges` sections |
| DyNetML | `.xml` (optionally zipped) | Directed | No | ORA format; `<network>`/`<link>` XML |
| MATLAB sparse | `.txt` | Any | No | `row col 1` triplet format; 1-based |
| GraphViz | `.dot` | Any | No | `digraph` or `graph` syntax |

Sources: [snap-core/gio.h:1-421](), [snap-core/gio.cpp:1-349]()

---

# Page: Graph Generators

# Graph Generators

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



This page covers the synthetic graph generation functions available in SNAP, all declared in [snap-core/ggen.h]() and implemented in [snap-core/ggen.cpp](). These functions allow the creation of both deterministic structural graphs and random graph models drawn from established network science literature.

For information on loading graphs from files, see [Loading and Saving Graphs](#7.1). For information on the graph data types that generators return, see [Basic Graph Types](#3.1).

---

## Overview

All generator functions reside in the `TSnap` namespace. Deterministic generators are C++ function templates parameterized by the graph pointer type (e.g., `PUNGraph`, `PNGraph`). Random generators are mostly non-templated and return a specific graph type.

**Generators are grouped into two categories:**

| Category | Functions |
|---|---|
| Deterministic | `GenGrid`, `GenStar`, `GenCircle`, `GenFull`, `GenTree`, `GenBaraHierar` |
| Random | `GenRndGnm`, `GenRndBipart`, `GenRndDegK`, `GenRndPowerLaw`, `GenDegSeq`, `GenPrefAttach`, `GenGeoPrefAttach`, `GenSmallWorld`, `GenConfModel`, `GenForestFire`, `GenCopyModel`, `GenRMat`, `GenRMatEpinions` |
| Rewiring | `GenRewire` (overloaded for `PUNGraph`, `PNGraph`, `PBPGraph`) |

Sources: [snap-core/ggen.h:1-60]()

---

## Generator Function Map

The following diagram maps the generator names to their returned graph types and the underlying algorithm category.

**Figure: Generator functions and their return types**

```mermaid
flowchart TD
    GGen["ggen.h / ggen.cpp\n(TSnap namespace)"]

    GGen --> DET["Deterministic Generators\n(templated on PGraph)"]
    GGen --> RND["Random Generators"]
    GGen --> REW["Rewiring Utilities"]

    DET --> GenGrid["GenGrid\nreturns PGraph"]
    DET --> GenStar["GenStar\nreturns PGraph"]
    DET --> GenCircle["GenCircle\nreturns PGraph"]
    DET --> GenFull["GenFull\nreturns PGraph"]
    DET --> GenTree["GenTree\nreturns PGraph"]
    DET --> GenBaraHierar["GenBaraHierar\nreturns PGraph"]

    RND --> GenRndGnm["GenRndGnm\nreturns PGraph (templated)"]
    RND --> GenRndBipart["GenRndBipart\nreturns PBPGraph"]
    RND --> GenPrefAttach["GenPrefAttach\nreturns PUNGraph"]
    RND --> GenSmallWorld["GenSmallWorld\nreturns PUNGraph"]
    RND --> GenForestFire["GenForestFire\nreturns PNGraph"]
    RND --> GenRMat["GenRMat\nreturns PNGraph"]
    RND --> GenDegSeq["GenDegSeq\nreturns PUNGraph"]
    RND --> GenConfModel["GenConfModel\nreturns PUNGraph"]
    RND --> GenCopyModel["GenCopyModel\nreturns PNGraph"]
    RND --> GenRndPowerLaw["GenRndPowerLaw\nreturns PUNGraph"]

    REW --> GenRewireUN["GenRewire(PUNGraph)\nreturns PUNGraph"]
    REW --> GenRewireN["GenRewire(PNGraph)\nreturns PNGraph"]
    REW --> GenRewireBP["GenRewire(PBPGraph)\nreturns PBPGraph"]
```

Sources: [snap-core/ggen.h:1-60](), [snap-core/ggen.cpp:1-10]()

---

## Deterministic Graph Generators

These generators always produce the same graph for the same parameters. All are function templates — you specify the graph type you want as a template argument.

### `GenGrid`

```
template <class PGraph>
PGraph GenGrid(const int& Rows, const int& Cols, const bool& IsDir=true);
```

Generates a 2D lattice with `Rows × Cols` nodes. Nodes are numbered from `0` to `Rows*Cols - 1` in row-major order. When `IsDir=false` and the graph type is directed, reverse edges are added to simulate an undirected topology.

- **Nodes:** `Rows * Cols`
- **Edges (undirected):** `(Rows-1)*Cols + Rows*(Cols-1)`

Sources: [snap-core/ggen.h:65-88]()

---

### `GenStar`

```
template <class PGraph>
PGraph GenStar(const int& Nodes, const bool& IsDir=true);
```

Creates a star graph where node `0` is the center and connects to all other `Nodes-1` nodes. If `IsDir=false` on a directed graph type, reverse edges are added.

- **Nodes:** `Nodes`
- **Edges:** `Nodes - 1`

Sources: [snap-core/ggen.h:90-101]()

---

### `GenCircle`

```
template <class PGraph>
PGraph GenCircle(const int& Nodes, const int& NodeOutDeg=1, const bool& IsDir=true);
```

Creates a ring where each node connects to the next `NodeOutDeg` nodes by index (wrapping around). Total edges equal `Nodes * NodeOutDeg` (directed) or half that (undirected, if reverse edges are suppressed).

Sources: [snap-core/ggen.h:103-116]()

---

### `GenFull`

```
template <class PGraph>
PGraph GenFull(const int& Nodes);
```

Generates a complete graph with no self-loops. Every pair of nodes is connected.

- **Undirected edges:** `N*(N-1)/2`
- **Directed edges:** `N*(N-1)`

Sources: [snap-core/ggen.h:118-130]()

---

### `GenTree`

```
template <class PGraph>
PGraph GenTree(const int& Fanout, const int& Levels, const bool& IsDir=true,
               const bool& ChildPointsToParent=true);
```

Produces a complete `Fanout`-ary tree of depth `Levels`. When `IsDir=true`, edge direction is controlled by `ChildPointsToParent`:

- `true` — edges point from child to parent
- `false` — edges point from parent to child

Total nodes: `(Fanout^(Levels+1) - 1) / (Fanout - 1)`

Sources: [snap-core/ggen.h:132-155]()

---

### `GenBaraHierar`

```
template <class PGraph>
PGraph GenBaraHierar(const int& Levels, const bool& IsDir=true);
```

Implements the Ravasz–Barabasi deterministic hierarchical scale-free graph. Starts with a 5-node base motif and iteratively places 4 copies of it around a central hub, then reconnects them. The resulting graph has a power-law degree distribution with exponent `1 + ln(5)/ln(4)` and clustering coefficient that decays with a power-law exponent of `-1`.

- **Nodes at level L:** `5^L`

Reference: Ravasz & Barabasi, *Phys. Rev. E* 2003.

Sources: [snap-core/ggen.h:157-215]()

---

## Random Graph Generators

### `GenRndGnm` — Erdős–Rényi G(n, m)

```
template <class PGraph>
PGraph GenRndGnm(const int& Nodes, const int& Edges, const bool& IsDir=true,
                 TRnd& Rnd=TInt::Rnd);
```

Generates a random graph with exactly `Nodes` nodes and `Edges` edges, choosing each edge uniformly at random without replacement, rejecting self-loops and duplicate edges.

Sources: [snap-core/ggen.h:217-235]()

---

### `GenRndBipart` — Random Bipartite Graph

```
PBPGraph GenRndBipart(const int& LeftNodes, const int& RightNodes,
                      const int& Edges, TRnd& Rnd=TInt::Rnd);
```

Generates a random bipartite graph (`TBPGraph`) with `LeftNodes` left nodes, `RightNodes` right nodes, and `Edges` random edges between the two sides. Returns `PBPGraph`.

Sources: [snap-core/ggen.cpp:5-16]()

---

### `GenRndDegK` — Regular Random Graph

```
PUNGraph GenRndDegK(const int& Nodes, const int& NodeDeg,
                    const int& NSwitch=100, TRnd& Rnd=TInt::Rnd);
```

Generates a random graph where every node has degree exactly `NodeDeg`. Internally calls `GenDegSeq` then applies `GenRewire` with `NSwitch` switching rounds to randomize edges while preserving degrees.

Sources: [snap-core/ggen.cpp:18-29]()

---

### `GenRndPowerLaw` — Power-Law Degree Distribution

```
PUNGraph GenRndPowerLaw(const int& Nodes, const double& PowerExp,
                        const bool& ConfModel=true, TRnd& Rnd=TInt::Rnd);
```

Generates an undirected graph with a power-law degree sequence using exponent `PowerExp`. Two methods are available:

| `ConfModel` value | Method | Notes |
|---|---|---|
| `true` | Configuration model | Fast, approximately follows degree sequence |
| `false` | `GenDegSeq` + `GenRewire` | Slower, exactly follows degree sequence |

Sources: [snap-core/ggen.cpp:31-54]()

---

### `GenDegSeq` — Exact Degree Sequence

```
PUNGraph GenDegSeq(const TIntV& DegSeqV, TRnd& Rnd=TInt::Rnd);
```

Generates a graph matching a prescribed degree sequence exactly. `DegSeqV` must be sorted in **descending** order and sum to an even number. The algorithm simulates Configuration Model but resolves conflicts (self-loops, duplicate edges) by breaking and cross-connecting existing edges.

> **Note:** This function can potentially hang if the degree sequence is difficult to satisfy. The test suite marks `DISABLED_GenDegSeq` to skip it in CI.

Sources: [snap-core/ggen.cpp:56-111](), [test/test-ggen.cpp:565-628]()

---

### `GenConfModel` — Configuration Model

```
PUNGraph GenConfModel(const TIntV& DegSeqV, TRnd& Rnd=TInt::Rnd);
// Overload using existing graph's degree sequence:
PUNGraph GenConfModel(const PUNGraph& G);
```

Generates a multigraph approximation by randomly pairing half-edges (spokes). Self-loops and parallel edges are silently discarded, so the result only approximately follows the input degree sequence. This method is much faster than `GenDegSeq`.

Sources: [snap-core/ggen.cpp:113-160](), [snap-core/ggen.cpp:338-342]()

---

### `GenPrefAttach` — Barabási–Albert Preferential Attachment

```
PUNGraph GenPrefAttach(const int& Nodes, const int& NodeOutDeg,
                       TRnd& Rnd=TInt::Rnd);
```

Implements the Barabási–Albert model. At each step, a new node is added and connects to `NodeOutDeg` existing nodes chosen with probability proportional to their current degree (rich-get-richer). Produces a scale-free network with power-law degree distribution.

Reference: Barabasi & Albert, *Science* 1999.

Sources: [snap-core/ggen.cpp:309-336]()

---

### `GenGeoPrefAttach` — Geometric Preferential Attachment

```
PUNGraph GenGeoPrefAttach(const int& Nodes, const int& OutDeg,
                          const double& Beta, TRnd& Rnd=TInt::Rnd);
```

Places nodes at random positions on the surface of a 3D unit sphere of radius `1/(2π)`. Each new node connects to `OutDeg` existing neighbors within a geometric distance threshold, with probability proportional to their degree. The threshold is `R² = (ln N / N^(0.5 - β))²`.

Reference: Flexman, Frieze & Vera, WAW 2004.

Sources: [snap-core/ggen.cpp:359-408]()

---

### `GenSmallWorld` — Watts–Strogatz Small-World

```
PUNGraph GenSmallWorld(const int& Nodes, const int& NodeOutDeg,
                       const double& RewireProb, TRnd& Rnd=TInt::Rnd);
```

Starts with a ring lattice where each node connects to `NodeOutDeg` forward neighbors. Then each edge is rewired with probability `RewireProb` to a random node. The result interpolates between a regular ring (`RewireProb=0`) and a random graph (`RewireProb=1`).

Reference: Watts & Strogatz, *Nature* 1998.

Sources: [snap-core/ggen.cpp:410-443]()

---

### `GenForestFire` — Forest Fire Model

```
PNGraph GenForestFire(const int& Nodes, const double& FwdProb, const double& BckProb);
```

Delegates to `TForestFire::GenGraph`. Each new node "burns" forward neighbors with geometric probability `FwdProb` and backward neighbors with geometric probability `BckProb`, then links to all burned nodes. Produces graphs with densification and shrinking diameter.

Sources: [snap-core/ggen.cpp:445-447]()

---

### `GenCopyModel` — Copying Model

```
PNGraph GenCopyModel(const int& Nodes, const double& Beta, TRnd& Rnd=TInt::Rnd);
```

Each new node selects a random existing node `v`. With probability `Beta`, it links directly to `v`; with probability `1-Beta`, it links to a random out-neighbor of `v`. The degree exponent is `-1/(1-Beta)`.

Reference: Kumar et al., *FOCS* 2000.

Sources: [snap-core/ggen.cpp:449-474]()

---

### `GenRMat` — R-MAT Recursive Matrix Model

```
PNGraph GenRMat(const int& Nodes, const int& Edges,
                const double& A, const double& B, const double& C,
                TRnd& Rnd=TInt::Rnd);
```

Generates a directed graph by recursively partitioning the adjacency matrix into a 2×2 block:

```
[ A   B  ]
[ C   D  ]    where D = 1 - (A + B + C)
```

For each edge, the generator repeatedly selects a quadrant probabilistically until a single cell is reached, yielding a source and destination node. The resulting graph approximates the degree distribution of real-world networks. A small perturbation is applied to parameters at each recursion level to break symmetry.

Constraint: `A + B + C < 1.0`

Reference: Chakrabarti, Zhan & Faloutsos, SDM 2004.

A convenience wrapper `GenRMatEpinions()` calls `GenRMat(75888, 508837, 0.550, 0.228, 0.212)` to reproduce the Epinions social network structure.

Sources: [snap-core/ggen.cpp:476-552]()

---

## Rewiring Utilities

```
PUNGraph GenRewire(const PUNGraph& Graph, const int& NSwitch=100, TRnd& Rnd=TInt::Rnd);
PNGraph  GenRewire(const PNGraph& Graph,  const int& NSwitch=100, TRnd& Rnd=TInt::Rnd);
PBPGraph GenRewire(const PBPGraph& Graph, const int& NSwitch=100, TRnd& Rnd=TInt::Rnd);
```

Takes an existing graph and randomly rewires its edges while **preserving the degree sequence** of every node. Performs `2 * |E| * NSwitch` switching attempts. Each attempt picks two random edges and swaps one endpoint of each, rejecting the swap if it would create a self-loop, a duplicate edge, or a trivially equivalent state.

Used internally by `GenRndDegK` and `GenRndPowerLaw` (when `ConfModel=false`).

Reference: Milo et al., *arXiv* 2003.

Sources: [snap-core/ggen.cpp:162-307]()

---

## Algorithm Summary and Reference Table

| Function | Graph Type Returned | Model / Reference | Directed? |
|---|---|---|---|
| `GenGrid` | `PGraph` (template) | 2D lattice | Optional |
| `GenStar` | `PGraph` (template) | Star topology | Optional |
| `GenCircle` | `PGraph` (template) | Ring lattice | Optional |
| `GenFull` | `PGraph` (template) | Complete graph | Optional |
| `GenTree` | `PGraph` (template) | Regular tree | Optional |
| `GenBaraHierar` | `PGraph` (template) | Ravasz–Barabasi 2003 | Optional |
| `GenRndGnm` | `PGraph` (template) | Erdős–Rényi G(n,m) | Optional |
| `GenRndBipart` | `PBPGraph` | Random bipartite | No |
| `GenRndDegK` | `PUNGraph` | Regular random | No |
| `GenRndPowerLaw` | `PUNGraph` | Power-law via ConfModel or DegSeq | No |
| `GenDegSeq` | `PUNGraph` | Exact degree sequence | No |
| `GenConfModel` | `PUNGraph` | Configuration model | No |
| `GenPrefAttach` | `PUNGraph` | Barabasi–Albert 1999 | No |
| `GenGeoPrefAttach` | `PUNGraph` | Geometric PA, Flexman et al. 2004 | No |
| `GenSmallWorld` | `PUNGraph` | Watts–Strogatz 1998 | No |
| `GenForestFire` | `PNGraph` | Forest Fire model | Yes |
| `GenCopyModel` | `PNGraph` | Copying model, Kumar et al. 2000 | Yes |
| `GenRMat` | `PNGraph` | R-MAT, Chakrabarti et al. 2004 | Yes |
| `GenRMatEpinions` | `PNGraph` | R-MAT, Epinions parameters | Yes |
| `GenRewire` | Same as input | Edge switching, Milo et al. 2003 | Both |

Sources: [snap-core/ggen.h:1-60](), [snap-core/ggen.cpp:1-554]()

---

## Template Usage Pattern

**Figure: How template generators produce different graph types from the same call**

```mermaid
flowchart LR
    Call1["TSnap::GenGrid<PUNGraph>(Rows, Cols, false)"]
    Call2["TSnap::GenGrid<PNGraph>(Rows, Cols, true)"]

    GenGrid["GenGrid<PGraph>\nsnap-core/ggen.h"]

    Call1 --> GenGrid
    Call2 --> GenGrid

    GenGrid -->|"PUNGraph"| TUNGraph["TUNGraph\n(undirected)"]
    GenGrid -->|"PNGraph"| TNGraph["TNGraph\n(directed)"]

    TUNGraph --> HasFlagUn["Graph.HasFlag(gfDirected)\n→ false: skip reverse edges"]
    TNGraph --> HasFlagN["Graph.HasFlag(gfDirected)\n→ true: add forward edges only"]
```

The `IsDir` boolean parameter interacts with `Graph.HasFlag(gfDirected)` inside each templated generator. If you request a directed graph type (`PNGraph`) but pass `IsDir=false`, the generator adds both forward and reverse edges to simulate undirected connectivity. If you request `PUNGraph`, edges are inherently undirected.

Sources: [snap-core/ggen.h:65-116]()

---

## Random Number Seeding

Most random generators accept a `TRnd& Rnd` parameter, defaulting to `TInt::Rnd` (the global random number generator). For reproducible results, seed it before calling:

```cpp
TInt::Rnd.PutSeed(0);
PUNGraph G = TSnap::GenPrefAttach(1000, 5);
```

See [tutorials/demo-ggen.cpp:136]() and [tutorials/demo-ggen.cpp:155]() for examples of seeding before each generator call.

Sources: [tutorials/demo-ggen.cpp:136-144](), [snap-core/ggen.h:26]()

---

## Tutorial Reference

The file [tutorials/demo-ggen.cpp]() contains a runnable demonstration of every generator. Each generator has its own wrapper function (e.g., `GenerateGridGraph`, `GeneratePrefAttachGraph`, `GenerateRMatGraph`) that calls the generator and prints node/edge counts. This is a good starting point for verifying the output of each generator.

Sources: [tutorials/demo-ggen.cpp:1-334]()

---

# Page: Advanced Algorithms (snap-adv)

# Advanced Algorithms (snap-adv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agmgen/agmgen.cpp](examples/agmgen/agmgen.cpp)
- [examples/hysgen/.gitignore](examples/hysgen/.gitignore)
- [examples/hysgen/.idea/.gitignore](examples/hysgen/.idea/.gitignore)
- [examples/hysgen/LICENSE](examples/hysgen/LICENSE)
- [examples/hysgen/Makefile](examples/hysgen/Makefile)
- [examples/hysgen/Makefile.ex](examples/hysgen/Makefile.ex)
- [examples/hysgen/README.txt](examples/hysgen/README.txt)
- [examples/hysgen/hysgen_main.cpp](examples/hysgen/hysgen_main.cpp)
- [examples/hysgen/stdafx.cpp](examples/hysgen/stdafx.cpp)
- [examples/hysgen/stdafx.h](examples/hysgen/stdafx.h)
- [examples/hysgen/synthetic_data/ground_truth_comms.txt](examples/hysgen/synthetic_data/ground_truth_comms.txt)
- [examples/hysgen/synthetic_data/synthetic.description](examples/hysgen/synthetic_data/synthetic.description)
- [examples/node2vec/ReadMe.txt](examples/node2vec/ReadMe.txt)
- [examples/node2vec/node2vec.cpp](examples/node2vec/node2vec.cpp)
- [examples/temporalmotifs/example-temporal-graph.txt](examples/temporalmotifs/example-temporal-graph.txt)
- [examples/temporalmotifs/temporalmotifsmain.cpp](examples/temporalmotifs/temporalmotifsmain.cpp)
- [examples/temporalmotifs/temporalmotifsmain.vcxproj](examples/temporalmotifs/temporalmotifsmain.vcxproj)
- [glib-core/bd.h](glib-core/bd.h)
- [snap-adv/agm.cpp](snap-adv/agm.cpp)
- [snap-adv/agm.h](snap-adv/agm.h)
- [snap-adv/agmattr.cpp](snap-adv/agmattr.cpp)
- [snap-adv/agmattr.h](snap-adv/agmattr.h)
- [snap-adv/agmdirected.cpp](snap-adv/agmdirected.cpp)
- [snap-adv/agmfast.cpp](snap-adv/agmfast.cpp)
- [snap-adv/agmfast.h](snap-adv/agmfast.h)
- [snap-adv/agmfit.cpp](snap-adv/agmfit.cpp)
- [snap-adv/agmfit.h](snap-adv/agmfit.h)
- [snap-adv/biasedrandomwalk.cpp](snap-adv/biasedrandomwalk.cpp)
- [snap-adv/biasedrandomwalk.h](snap-adv/biasedrandomwalk.h)
- [snap-adv/hysgen.cpp](snap-adv/hysgen.cpp)
- [snap-adv/hysgen.h](snap-adv/hysgen.h)
- [snap-adv/n2v.cpp](snap-adv/n2v.cpp)
- [snap-adv/n2v.h](snap-adv/n2v.h)
- [snap-adv/temporalmotifs.cpp](snap-adv/temporalmotifs.cpp)
- [snap-adv/temporalmotifs.h](snap-adv/temporalmotifs.h)
- [snap-adv/word2vec.cpp](snap-adv/word2vec.cpp)
- [snap-adv/word2vec.h](snap-adv/word2vec.h)

</details>



The `snap-adv` directory contains algorithm implementations that go beyond the standard snap-core algorithms. It covers four major areas: community detection via the Affiliation Graph Model (AGM), temporal motif counting on time-stamped graphs, node embedding via node2vec, and hypergraph community detection via HySGen. For foundational graph algorithms (BFS, connected components, centrality, etc.) provided by snap-core, see [Graph Algorithms](#5). For community detection methods in snap-core see [Community Detection Algorithms](#5.8).

---

## Module Overview

**Module overview: snap-adv primary classes and their source files**

```mermaid
graph TD
  subgraph "AGM / Community Detection"
    TAGM["TAGM\nagm.h / agm.cpp"]
    TAGMUtil["TAGMUtil\nagm.h / agm.cpp"]
    TAGMFit["TAGMFit\nagmfit.h / agmfit.cpp"]
    TAGMFast["TAGMFast\nagmfast.h / agmfast.cpp"]
    TCesna["TCesna\nagmattr.h / agmattr.cpp"]
    TCoda["TCoda\nagmdirected.cpp"]
  end

  subgraph "Temporal Motifs"
    TempMotifCounter["TempMotifCounter\ntemporalmotifs.h / temporalmotifs.cpp"]
    ThreeTEdgeMotifCounter["ThreeTEdgeMotifCounter\ntemporalmotifs.h"]
    StarTriad3TEdgeCounter["StarTriad3TEdgeCounter&lt;T&gt;\ntemporalmotifs.h"]
    ThreeTEdgeStarCounter["ThreeTEdgeStarCounter\ntemporalmotifs.h"]
    ThreeTEdgeTriadCounter["ThreeTEdgeTriadCounter\ntemporalmotifs.h"]
    StarTriad3TEdgeCounter --> ThreeTEdgeStarCounter
    StarTriad3TEdgeCounter --> ThreeTEdgeTriadCounter
    TempMotifCounter --> ThreeTEdgeMotifCounter
    TempMotifCounter --> ThreeTEdgeStarCounter
    TempMotifCounter --> ThreeTEdgeTriadCounter
  end

  subgraph "Node Embeddings"
    node2vec_fn["node2vec()\nn2v.h / n2v.cpp"]
    PreprocessTransitionProbs["PreprocessTransitionProbs()\nbiasedrandomwalk.cpp"]
    SimulateWalk["SimulateWalk()\nbiasedrandomwalk.cpp"]
    LearnEmbeddings["LearnEmbeddings()\nword2vec.h / word2vec.cpp"]
    node2vec_fn --> PreprocessTransitionProbs
    node2vec_fn --> SimulateWalk
    node2vec_fn --> LearnEmbeddings
  end

  subgraph "Hypergraph Community Detection"
    THysgen["THysgen\nhysgen.h / hysgen.cpp"]
    THysgenUtil["THysgenUtil\nhysgen.h / hysgen.cpp"]
  end
```

Sources: [snap-adv/agm.h:1-16](), [snap-adv/agmfit.h:1-30](), [snap-adv/agmfast.h:1-25](), [snap-adv/temporalmotifs.h:92-215](), [snap-adv/n2v.h:1-48](), [snap-adv/hysgen.h:1-40]()

---

## Algorithms at a Glance

| Algorithm | Primary Classes / Functions | Input Graph Type | Output |
|---|---|---|---|
| AGM Generator | `TAGM` | Community membership lists | `PUNGraph` |
| AGM Fitting (EM) | `TAGMFit` | `PUNGraph` | Community sets, lambda parameters |
| AGM Fitting (gradient) | `TAGMFast` | `PUNGraph` | Community membership floats |
| AGM + Attributes | `TCesna` | `PUNGraph` + node attributes | Community memberships |
| Directed AGM | `TCoda` | `PNGraph` | Community memberships |
| Temporal Motifs | `TempMotifCounter` | Edge list with timestamps | Motif counts (3-edge, 2/3-node) |
| Local Motif Clustering | `MotifCluster` | `PUNGraph` + motif type | Cluster node set |
| node2vec | `node2vec()` | `PWNet`, `PNGraph`, or `PNEANet` | Node embedding vectors (`TIntFltVH`) |
| HySGen | `THysgen` | `PHGraph` (hypergraph) | Overlapping community memberships |

---

## Community Detection: Affiliation Graph Model (AGM)

The AGM family assumes each community generates edges among its members independently with a Bernoulli probability. Nodes may belong to multiple communities simultaneously (overlapping communities).

For a full technical description, see [Community Detection: Affiliation Graph Model (AGM)](#8.1).

**Class relationships in the AGM subsystem**

```mermaid
classDiagram
  class TAGM {
    +RndConnectInsideCommunity()
    +GenAGM()
  }
  class TAGMUtil {
    +GenCmtyVVFromPL()
    +GetNodeMembership()
    +GetConductance()
    +GetNbhCom()
    +FindComsByAGM()
    +LoadEdgeListStr()
    +DumpCmtyVV()
  }
  class TAGMFit {
    -PUNGraph G
    -TVec~TIntSet~ CIDNSetV
    -TFltV LambdaV
    -TFlt PNoCom
    +RandomInitCmtyVV()
    +GetEdgeJointCom()
    +Likelihood()
    +GradientForLambda()
    +MLENewton()
    +MCMCMoveOneVar()
    +RunMCMC()
  }
  class TAGMFast {
    -PUNGraph G
    -TVec~TIntFltH~ F
    -TFltV SumFV
    +RandomInit()
    +NeighborComInit()
    +Likelihood()
    +MLEGradAscent()
    +MLEGradAscentParallel()
    +GetCmtyVV()
  }
  class TCesna {
    +RandomInit()
    +MLEGradAscent()
    +Likelihood()
  }
  class TCoda {
    +RandomInit()
    +MLEGradAscent()
    +Likelihood()
  }
  TAGM --> TAGMUtil : "uses"
  TAGMFit --> TAGMUtil : "uses"
  TAGMFast --> TAGMUtil : "uses"
  TAGMFit --> TAGM : "generates samples"
```

Sources: [snap-adv/agm.h:7-16](), [snap-adv/agmfit.h:8-65](), [snap-adv/agmfast.h:7-78](), [snap-adv/agmattr.h:1-50](), [snap-adv/agmdirected.cpp:1-30]()

### TAGM — Graph Generator

`TAGM` ([snap-adv/agm.h:7-15]()) generates synthetic graphs from a given community membership structure. `GenAGM()` accepts a `TVec<TIntV>` of community member lists (`CmtyVV`) and a per-community edge probability vector (`CProbV`), then calls `RndConnectInsideCommunity()` for each community to add edges by Erdos-Renyi sampling within each community.

### TAGMFit — MCMC/Gradient Fitting

`TAGMFit` ([snap-adv/agmfit.h:8-65]()) fits the AGM to a real undirected graph by optimizing the log-likelihood over community membership and `lambda` parameters. It supports both MCMC (`RunMCMC()`) and Newton gradient ascent (`MLENewton()`).

Key internal structures:
- `CIDNSetV`: community ID → set of member node IDs
- `LambdaV`: per-community edge probability parameter (log-space)
- `EdgeComVH`: maps each edge to the set of communities shared by its endpoints

### TAGMFast — Sparse Coordinate Ascent

`TAGMFast` ([snap-adv/agmfast.h:7-78]()) is a faster alternative to `TAGMFit`. It uses a continuous membership vector `F` (sparse `TIntFltH` per node) and updates each node's community memberships one at a time via gradient ascent with a backtracking line search (`GetStepSizeByLineSearch()`). A parallel variant (`MLEGradAscentParallel()`) divides nodes into chunks for OpenMP execution.

Key fields:
- `F`: `TVec<TIntFltH>` — each element maps community ID to float membership
- `SumFV`: `TFltV` — cached column sums of `F` for efficiency
- `NegWgt`: weight applied to non-edge (negative) likelihood terms

---

## Temporal Motif Counting

`TempMotifCounter` ([snap-adv/temporalmotifs.h:94-191]()) counts the occurrences of three-edge temporal motifs in directed graphs with timestamped edges. A **temporal motif** is a sequence of edges occurring within a time window of length `delta`. For full details see [Temporal Motif Counting](#8.2).

**Data flow for temporal motif counting**

```mermaid
flowchart LR
  A["Edge list file\n(src dst timestamp)"]
  B["TempMotifCounter\nconstructor"]
  C["static_graph_\nPNGraph"]
  D["temporal_data_\nTVec&lt;THash&lt;TInt,TIntV&gt;&gt;"]
  E["Count3TEdge2Node()\ndelta, Counter2D"]
  F["Count3TEdge3NodeStars()\ndelta, pre/pos/mid Counter3D"]
  G["Count3TEdgeTriads()\ndelta, Counter3D"]
  H["Count3TEdge23Node()\nCounter2D counts(6x6)"]

  A --> B
  B --> C
  B --> D
  C --> E
  D --> E
  C --> F
  D --> F
  C --> G
  D --> G
  E --> H
  F --> H
  G --> H
```

Sources: [snap-adv/temporalmotifs.cpp:6-34](), [snap-adv/temporalmotifs.h:94-191]()

### Counter Helper Classes

| Class | Purpose |
|---|---|
| `Counter1D` | 1D array of `TUInt64` counts |
| `Counter2D` | 2D array of `TUInt64` counts |
| `Counter3D` | 3D array of `TUInt64` counts |
| `StarEdgeData` | Carries `nbr` (neighbor index) and `dir` (0=out, 1=in) for star motifs |
| `TriadEdgeData` | Carries `nbr`, `dir`, and `u_or_v` for triangle motifs |

Sources: [snap-adv/temporalmotifs.h:9-91]()

### Sub-counter Classes

`TempMotifCounter` delegates the core counting to three internal counter classes, all sharing a common sliding-window base template:

```mermaid
classDiagram
  class StarTriad3TEdgeCounter~EdgeData~ {
    +Count(events, timestamps, delta)
    #InitializeCounters()*
    #PopPre(event)*
    #PopPos(event)*
    #PushPre(event)*
    #PushPos(event)*
    #ProcessCurrent(event)*
  }
  class ThreeTEdgeMotifCounter {
    -int size_
    -Counter1D counts1_
    -Counter2D counts2_
    -Counter3D counts3_
    +Count(event_string, timestamps, delta, counts)
    -IncrementCounts(event)
    -DecrementCounts(event)
  }
  class ThreeTEdgeStarCounter {
    -int max_nodes_
    -Counter2D pre_nodes_
    -Counter2D pos_nodes_
    -Counter3D pre_counts_
    -Counter3D pos_counts_
    -Counter3D mid_counts_
    +PreCount()
    +PosCount()
    +MidCount()
  }
  class ThreeTEdgeTriadCounter {
    -int node_u_
    -int node_v_
    -Counter3D triad_counts_
    -Counter3D pre_nodes_
    -Counter3D pos_nodes_
    +Counts()
    +IsEdgeNode()
  }
  StarTriad3TEdgeCounter <|-- ThreeTEdgeStarCounter
  StarTriad3TEdgeCounter <|-- ThreeTEdgeTriadCounter
```

Sources: [snap-adv/temporalmotifs.h:195-301](), [snap-adv/temporalmotifs.cpp:567-801]()

`ThreeTEdgeMotifCounter` uses a pure sliding-window approach and counts all `size^3` orderings. The star and triad counters use a three-window approach (pre-window, current event, post-window) with O(events) complexity per center node or edge.

---

## Local Motif Clustering

The `MotifCluster` module (see [Local Motif Clustering](#8.3)) implements the MAPPR algorithm to find a cluster around a seed node by optimizing a motif-based conductance objective. It works on a `PUNGraph` and a user-specified motif type.

---

## Node Embeddings: node2vec

The node2vec algorithm ([snap-adv/n2v.h](), [snap-adv/n2v.cpp]()) produces continuous vector embeddings for nodes using biased random walks followed by Skip-gram learning. For full details see [Node Embeddings: node2vec](#8.4).

**node2vec execution pipeline**

```mermaid
sequenceDiagram
  participant Caller
  participant "node2vec()" as N2V
  participant "PreprocessTransitionProbs()" as PTP
  participant "SimulateWalk()" as SW
  participant "LearnEmbeddings()" as LE
  participant "TrainModel()" as TM

  Caller->>N2V: "node2vec(PWNet, P, Q, Dimensions, WalkLen, NumWalks, ...)"
  N2V->>PTP: "PreprocessTransitionProbs(InNet, P, Q)"
  Note over PTP: "Alias tables per node per previous node"
  N2V->>SW: "SimulateWalk(InNet, startNode, WalkLen)"
  SW-->>N2V: "TIntV WalkV"
  Note over N2V: "Fills WalksVV (NumWalks * Nodes)"
  N2V->>LE: "LearnEmbeddings(WalksVV, Dimensions, WinSize, Iter)"
  LE->>TM: "TrainModel() per walk"
  Note over TM: "SGD with negative sampling"
  LE-->>N2V: "EmbeddingsHV (TIntFltVH)"
  N2V-->>Caller: "EmbeddingsHV"
```

Sources: [snap-adv/n2v.cpp:1-43](), [snap-adv/biasedrandomwalk.cpp:58-140](), [snap-adv/word2vec.cpp:160-211]()

### Overloads of `node2vec()`

`node2vec()` is overloaded in [snap-adv/n2v.h]() to accept three input graph types:

| Signature | Graph Type | Notes |
|---|---|---|
| `node2vec(PWNet&, ...)` | `PWNet` (weighted) | Direct input; all walk and embedding parameters |
| `node2vec(PNGraph&, ...)` | `PNGraph` (directed) | Internally converts to `PWNet` with weight 1.0 |
| `node2vec(PNEANet&, ...)` | `PNEANet` (weighted attributed) | Reads edge attribute `"weight"` |

Each overload has a version with and without the `OutputWalks` flag. When `OutputWalks=true`, `WalksVV` is filled but `LearnEmbeddings()` is skipped.

### Internal components

| File | Key symbols | Role |
|---|---|---|
| `biasedrandomwalk.cpp` | `PreprocessTransitionProbs`, `PreprocessNode`, `GetNodeAlias`, `AliasDrawInt`, `SimulateWalk` | Precomputes alias tables for O(1) biased sampling; generates walk sequences |
| `word2vec.cpp` | `LearnEmbeddings`, `TrainModel`, `LearnVocab`, `InitUnigramTable`, `InitPosEmb`, `InitNegEmb` | Skip-gram with negative sampling (adapted from word2vec) |
| `n2v.cpp` | `node2vec()` | Top-level orchestration |

Sources: [snap-adv/biasedrandomwalk.cpp:58-94](), [snap-adv/word2vec.cpp:92-157](), [snap-adv/n2v.cpp:4-43]()

---

## Hypergraph Community Detection: HySGen

`THysgen` ([snap-adv/hysgen.h:37-382]()) fits a probabilistic generative model to undirected hypergraphs to detect overlapping communities. Hyperedges can involve more than two nodes. For full details see [Hypergraph Community Detection: HySGen](#8.5).

**THysgen / THysgenUtil class structure**

```mermaid
classDiagram
  class THysgenUtil {
    +LoadEdgeList(InFNm, NodeNameH) PHGraph
    +GetConductance(Graph, CmtyS, N2Edges) double
    +GetNbhCom(Graph, NID, NBCmtyS)
    +GetPhiNIdPrV(G, PhiNIdPrV, MinComSiz)
    +DumpCmtyVV(OutFNm, CmtyVV, NIDNmH)
    +DumpCmtyVH(OutFNm, CmtyVH, NIDNmH, Crit)
    +GetBinLocs(DecNum, LocsV, NodMapV)
  }
  class THysgen {
    -PHGraph G
    -TVec~TIntFltH~ S
    -THash~TInt,TIntFltH~ ProbEdgCommHH
    -THash~TInt,TFlt~ ProbNotEdgH
    -TFlt RegCoef
    -TInt NumComs
    +SetGraph(GraphPt)
    +ComInit(InitComs, MinComSiz, PerturbDens)
    +UniformComInit()
    +NeighborComInit()
    +RandomComPerturb()
    +MLEGradAscent(Thres, MaxIter, PlotNm)
    +Likelihood() double
    +LikelihoodForRow(UID) double
    +GradientForRow(UId, GradNod)
    +GetStepSizeByLineSearch()
    +GetCmtyVV(CmtyVH, CmtyVV, WckVV, Thres)
    +AddNCom()
    +DelNCom()
    +GetNCom() double
    +AddECom()
    +GetECom() double
    +PredictAllCEdgesS()
  }
  THysgenUtil --> THysgen : "used by"
```

Sources: [snap-adv/hysgen.h:9-35](), [snap-adv/hysgen.h:37-382]()

### Core data structures in THysgen

| Field | Type | Description |
|---|---|---|
| `G` | `PHGraph` | The hypergraph being fitted |
| `S` | `TVec<TIntFltH>` | `S[node][communityId]` = membership strength |
| `ProbEdgCommHH` | `THash<TInt, TIntFltH>` | Per-edge, per-community joint membership product |
| `ProbNotEdgH` | `THash<TInt, TFlt>` | Prob that no community generates edge `EId` |
| `SumPrPsblEdgesPow_nVV` | `TVec<TFltV>` | Taylor expansion coefficients for gradient computation |
| `NumCIdNV` | `TIntV` | Number of members per community |

Sources: [snap-adv/hysgen.h:39-66]()

### Initialization strategies

`THysgen::ComInit()` ([snap-adv/hysgen.cpp:221-246]()) orchestrates community initialization and can invoke:

- **`UniformComInit()`** — assigns `InitNullS` to all nodes in all communities
- **`NeighborComInit()`** — seeds communities from nodes with locally minimal conductance neighborhoods (Gleich et al., KDD'12 strategy)
- **`RandomComPerturb()`** — randomly perturbs a fraction of memberships
- **`LoadComInit()`** — seeds from a previously saved community file

The optimizer then runs `MLEGradAscent()`, which iterates over nodes in random order, computes `GradientForRow()`, clips the gradient, and performs a backtracking Armijo line search via `GetStepSizeByLineSearch()`.

---

## Example Applications

The following example programs in the `examples/` directory exercise the snap-adv algorithms:

| Example directory | Entry point | Algorithm |
|---|---|---|
| `examples/agmgen/` | `agmgen.cpp` | `TAGM::GenAGM()` — generate AGM graph from community list |
| `examples/node2vec/` | `node2vec.cpp` | `node2vec()` — learn node embeddings |
| `examples/temporalmotifs/` | `temporalmotifsmain.cpp` | `TempMotifCounter::Count3TEdge23Node()` |
| `examples/hysgen/` | `hysgen_main.cpp` | `THysgen::MLEGradAscent()` |

Sources: [examples/agmgen/agmgen.cpp:1-50](), [examples/node2vec/node2vec.cpp:104-119](), [examples/temporalmotifs/temporalmotifsmain.cpp:1-49](), [examples/hysgen/hysgen_main.cpp:1-86]()

### temporalmotifs example usage

The `temporalmotifsmain` program accepts:
- `-i:` input file (space-separated: `src dst timestamp` per line)
- `-o:` output file for the 6×6 motif count matrix
- `-delta:` time window size
- `-nt:` number of OpenMP threads

Sources: [examples/temporalmotifs/temporalmotifsmain.cpp:16-34]()

### node2vec example usage

The `node2vec` program accepts:
- `-i:` input graph edge list
- `-o:` output embeddings file
- `-d:` embedding dimensions (default 128)
- `-l:` walk length (default 80)
- `-r:` walks per source (default 10)
- `-p:`, `-q:`: return and inout hyperparameters
- `-dr`: treat graph as directed
- `-w`: treat graph as weighted (reads a third column as edge weight)
- `-ow`: output walks instead of embeddings

Sources: [examples/node2vec/node2vec.cpp:9-37](), [examples/node2vec/ReadMe.txt:15-33]()

### hysgen example usage

The `hysgen_main` program accepts:
- `-i:` hyperedge list file (each line is a whitespace-separated set of node names forming one hyperedge)
- `-o:` output file name prefix
- `-c:` number of communities to detect
- `-xi:` maximum iterations
- `-rw:` L1 regularization coefficient
- `-th:` membership threshold for final output

Sources: [examples/hysgen/hysgen_main.cpp:11-29](), [examples/hysgen/README.txt:22-50]()

---

# Page: Community Detection: Affiliation Graph Model (AGM)

# Community Detection: Affiliation Graph Model (AGM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agmgen/agmgen.cpp](examples/agmgen/agmgen.cpp)
- [snap-adv/agm.cpp](snap-adv/agm.cpp)
- [snap-adv/agm.h](snap-adv/agm.h)
- [snap-adv/agmattr.cpp](snap-adv/agmattr.cpp)
- [snap-adv/agmattr.h](snap-adv/agmattr.h)
- [snap-adv/agmdirected.cpp](snap-adv/agmdirected.cpp)
- [snap-adv/agmfast.cpp](snap-adv/agmfast.cpp)
- [snap-adv/agmfast.h](snap-adv/agmfast.h)
- [snap-adv/agmfit.cpp](snap-adv/agmfit.cpp)
- [snap-adv/agmfit.h](snap-adv/agmfit.h)

</details>



## Purpose and Scope

This page covers the Affiliation Graph Model (AGM) implementation in `snap-adv`, which provides both a **generative model** for graphs with overlapping community structure and **community detection** algorithms that invert this model. The implementation spans graph generation (`TAGM`), MCMC-based fitting (`TAGMFit`), fast coordinate-ascent fitting (`TAGMFast`/BigCLAM), and an attribute-aware variant (`TCesna`).

This page does not cover the general community detection functions in `snap-core` (modularity, spectral methods) — see [5.8](#5.8) for those. For the hypergraph community detection analog (HySGen), see [8.5](#8.5).

---

## The AGM Generative Model

The AGM defines how a graph is generated from a bipartite community-affiliation structure:

- Each community `c` has a connection probability `P_c ∈ (0, 1)`.
- Each node `u` belongs to a subset of communities (its membership).
- For a pair of nodes `u, v`, let `C_uv` be the set of communities they both belong to. Then:

```
P(edge u,v) = 1 - ∏_{c ∈ C_uv} (1 - P_c)
```

- If `C_uv = ∅` (they share no community), `P(edge u,v) = ε` (called `PNoCom`).

This allows overlapping communities: a node can belong to multiple communities, and edge probability increases with the number of shared communities.

**BigCLAM (TAGMFast)** relaxes binary membership to soft non-negative values `F_uc ≥ 0`:

```
P(edge u,v) = 1 - exp(-F_u · F_v)
```

where `F_u · F_v = Σ_c F_uc * F_vc` is the dot product of membership vectors.

---

## Class Overview

**Class hierarchy and file locations:**

```mermaid
graph TD
    A["snap-adv/agm.h"] --> B["TAGM\n(graph generator)"]
    A --> C["TAGMUtil\n(utilities + FindComsByAGM)"]
    A --> D["TLogRegFit\n(logistic regression)"]
    A --> E["TLogRegPredict"]
    F["snap-adv/agmfit.h"] --> G["TAGMFit\n(MCMC fitting)"]
    H["snap-adv/agmfast.h"] --> I["TAGMFast\n(BigCLAM, coord. ascent)"]
    H --> J["TAGMFastUtil\n(conductance helpers)"]
    K["snap-adv/agmattr.h"] --> L["TCesna\n(attributes + BigCLAM)"]
    K --> M["TCesnaUtil\n(attribute utilities)"]
```

Sources: [snap-adv/agm.h:1-219](), [snap-adv/agmfit.h:1-107](), [snap-adv/agmfast.h:1-219](), [snap-adv/agmattr.h:1-245]()

---

| Class | File | Algorithm | Membership type |
|---|---|---|---|
| `TAGM` | `agm.h/cpp` | Graph generation | Binary (hard) |
| `TAGMFit` | `agmfit.h/cpp` | MCMC + gradient ascent | Binary (hard) |
| `TAGMFast` | `agmfast.h/cpp` | Coordinate gradient ascent (BigCLAM) | Soft (F_uc ≥ 0) |
| `TCesna` | `agmattr.h/cpp` | BigCLAM + node attributes | Soft (F_uc ≥ 0) |
| `TAGMUtil` | `agm.h/cpp` | Generation utilities | — |

---

## TAGM: Graph Generation

`TAGM` generates a `PUNGraph` from a given community affiliation structure.

**Core generation flow:**

```mermaid
flowchart LR
    input["TVec<TIntV> CmtyVV\n(community membership lists)"]
    probs["TFltV CProbV\n(P_c per community)"]
    rnd["TRnd Rnd"]
    genagm["TAGM::GenAGM()"]
    rndconn["TAGM::RndConnectInsideCommunity()"]
    graph["PUNGraph\n(generated graph)"]

    input --> genagm
    probs --> genagm
    rnd --> genagm
    genagm --> rndconn
    rndconn --> graph
```

Sources: [snap-adv/agm.cpp:9-75]()

### `TAGM::GenAGM` Overloads

| Signature | Behavior |
|---|---|
| `GenAGM(CmtyVV, CProbV, Rnd, PNoCom)` | Direct per-community probabilities |
| `GenAGM(CmtyVV, DensityCoef, ScaleCoef, Rnd)` | `P_c = ScaleCoef * |c|^{-DensityCoef}` |
| `GenAGM(CmtyVV, DensityCoef, TargetEdges, Rnd)` | Scales probability to hit a target edge count |

Sources: [snap-adv/agm.h:9-15](), [snap-adv/agm.cpp:31-75]()

### `TAGM::RndConnectInsideCommunity`

Connects nodes within a single community using an Erdős–Rényi model. For small communities (`< 20` members), the edge count is drawn from a binomial distribution; otherwise it uses the expected count directly.

[snap-adv/agm.cpp:10-28]()

---

## TAGMFit: MCMC-Based Fitting

`TAGMFit` recovers hard (binary) community memberships from an observed graph using a Markov Chain Monte Carlo approach that alternates between:

1. **Sampling structural moves** (node joins, leaves, or switches a community)
2. **Optimizing P_c values** (community edge probabilities) by gradient ascent

### Key Internal Data Structures

| Member | Type | Description |
|---|---|---|
| `CIDNSetV` | `TVec<TIntSet>` | Community → member node IDs |
| `LambdaV` | `TFltV` | λ_c per community, where `P_c = 1 - exp(-λ_c)` |
| `EdgeComVH` | `THash<TIntPr,TIntSet>` | Edge → set of shared community IDs (C_uv) |
| `NIDComVH` | `THash<TInt,TIntSet>` | Node → set of community IDs |
| `ComEdgesV` | `TIntV` | Number of edges within each community |
| `PNoCom` | `TFlt` | ε: base edge probability |
| `RegCoef` | `TFlt` | Regularization coefficient for λ |
| `BaseCID` | `TInt` | ID of the ε-community (if fitted explicitly) |

Sources: [snap-adv/agmfit.h:8-105]()

### MCMC Procedure: `RunMCMC`

```mermaid
flowchart TD
    init["Initialize CIDNSetV, LambdaV\n(NeighborComInit or RandomInitCmtyVV)"]
    loop["MCMC iteration loop"]
    sample["SampleTransition()\nChoose: Join / Leave / Switch"]
    eval["SeekJoin() / SeekLeave() / SeekSwitch()\nCompute ΔL"]
    accept["Accept move?\nΔL > 0 OR rand < exp(ΔL)"]
    update["LeaveCom() / JoinCom()"]
    optlambda["Every EvalLambdaIter steps:\nMLEGradAscentGivenCAG()"]
    best["Track best likelihood\nBestCmtySetV, BestLV"]
    final["Restore best state\nFinal MLEGradAscentGivenCAG()"]

    init --> loop
    loop --> sample
    sample --> eval
    eval --> accept
    accept -->|Yes| update
    update --> optlambda
    optlambda --> best
    best --> loop
    loop --> final
```

Sources: [snap-adv/agmfit.cpp:365-448]()

### `SampleTransition` Move Types

| Option | Description | Method called |
|---|---|---|
| 0 — Join | Random node joins a random community it doesn't belong to | `SeekJoin(NID, JoinCID)` |
| 1 — Leave | Random node leaves one of its current communities | `SeekLeave(NID, LeaveCID)` |
| 2 — Switch | Node leaves one community and joins another | `SeekSwitch(NID, CurCID, NewCID)` |

Each `Seek*` function computes the change in log-likelihood `ΔL` resulting from the move, allowing acceptance/rejection without modifying state.

Sources: [snap-adv/agmfit.cpp:324-363]()

### `MLEGradAscentGivenCAG`

Optimizes `LambdaV` (i.e., `P_c` values) while the community affiliation graph (CAG) is held fixed. Uses backtracking line search (`GetStepSizeByLineSearchForLambda`).

```
GradLogLForLambda → gradient of log-likelihood w.r.t. λ_c
```

Gradient for community `c`:
```
dL/dλ_c = Σ_{(u,v) edges: c ∈ C_uv} P_c / (1 - P_{uv}) - (|C_c| choose 2 - E_c)
```

Sources: [snap-adv/agmfit.cpp:129-167]()

---

## TAGMFast: Coordinate Gradient Ascent (BigCLAM)

`TAGMFast` implements the BigCLAM algorithm, which scales to large graphs. It replaces binary memberships with a matrix `F` of non-negative soft values. The probability of an edge between `u` and `v` is:

```
P(u,v) = 1 - exp(-F_u · F_v)
```

where `F_u · F_v = Σ_c F_uc * F_vc`.

### Key Internal Data Structures

| Member | Type | Description |
|---|---|---|
| `F` | `TVec<TIntFltH>` | Sparse membership matrix: F[u][c] = F_uc |
| `SumFV` | `TFltV` | `SumFV[c] = Σ_u F_uc` (maintained incrementally) |
| `NumComs` | `TInt` | Number of communities |
| `NegWgt` | `TFlt` | Weight of negative (non-edge) log-likelihood terms |
| `PNoCom` | `TFlt` | ε base probability |
| `HOVIDSV` | `TVec<TIntSet>` | Hold-out node pairs (for cross-validation) |
| `RegCoef` | `TFlt` | Regularization: > 0 L1, < 0 L2 |

Sources: [snap-adv/agmfast.h:7-120]()

### Core Inline Operations

```mermaid
graph LR
    GetCom["GetCom(NID, CID)\nreturn F[NID][CID]"]
    AddCom["AddCom(NID, CID, Val)\nF[NID][CID] = Val\nSumFV[CID] += delta"]
    DelCom["DelCom(NID, CID)\nSumFV[CID] -= F[NID][CID]\nF[NID].DelKey(CID)"]
    DotProduct["DotProduct(FU, FV)\nΣ_c FU[c]*FV[c]"]
    Prediction["Prediction(FU, FV)\n1 - exp(-DotProduct - log(1/(1-PNoCom)))"]

    AddCom -->|"maintains"| SumFV["SumFV[c] sum"]
    DotProduct --> Prediction
```

Sources: [snap-adv/agmfast.h:57-105]()

### Optimization Loop: `MLEGradAscent`

For each node `u` (in shuffled order each epoch):
1. Identify candidate communities `CIDSet`: union of all neighbors' communities
2. Remove communities `u` belongs to but shares with no neighbor (`DelCom`)
3. Compute gradient `GradientForRow(u, GradV, CIDSet)`
4. Backtracking line search: `GetStepSizeByLineSearch`
5. Update `F[u][c]` for each community in gradient; clamp to 0 (effectively removes membership)
6. Terminate when likelihood improvement < `Thres * |PrevL|`

Sources: [snap-adv/agmfast.cpp:690-759]()

### `LikelihoodForRow` Decomposition

The log-likelihood contribution from node `u` is:

```
L_u = Σ_{v ∈ nbr(u)} [ log(1 - P(u,v)) + NegWgt * DotProduct(F_u, F_v) ]
    - NegWgt * Σ_c F_uc * (SumFV[c] - F_vc - F_uc)
    + regularization
```

The `SumFV[c]` precomputation makes this efficient by avoiding iterating over all non-neighbors explicitly.

Sources: [snap-adv/agmfast.cpp:198-248]()

### `MLEGradAscentParallel`

Processes `ChunkNum * ChunkSize` nodes concurrently per iteration using OpenMP. Gradients are computed in parallel for each chunk; then updates to `F` and `SumFV` are applied sequentially to avoid data races.

Sources: [snap-adv/agmfast.cpp:761-894]()

---

## Initialization Strategies

Both `TAGMFit` and `TAGMFast` support two initialization strategies:

**Diagram: Initialization options**

```mermaid
flowchart LR
    graph_input["PUNGraph G"]
    ri["RandomInit(InitComs)\nAssign each node to\nup to degree or 10 random coms"]
    nci["NeighborComInit(InitComs)\nCompute conductance φ for each\nneighborhood community\nSelect low-φ seed nodes greedily"]
    cagfit["SetCmtyVV(CmtyVV)\nSet from external hard communities"]

    graph_input --> ri
    graph_input --> nci
    graph_input --> cagfit
```

`NeighborComInit` implements the seeding strategy from Gleich et al. (KDD'12): it computes the conductance of each node's neighborhood (node + all neighbors), sorts ascending, and greedily selects seed neighborhoods while excluding already-covered nodes.

Sources: [snap-adv/agmfast.cpp:60-123](), [snap-adv/agmfit.cpp:186-248]()

### Conductance Computation

```
φ(S) = |{(u,v) : u ∈ S, v ∉ S}| / min(vol(S), vol(V\S))
```

- `TAGMUtil::GetConductance(Graph, CmtyS, Edges)` — for `TAGMFit`
- `TAGMFastUtil::GetConductance(Graph, CmtyS, Edges)` — for `TAGMFast`
- `TAGMUtil::GetNbhCom(Graph, NID, NBCmtyS)` — builds the neighborhood community set (node + neighbors)

Sources: [snap-adv/agm.cpp:399-425](), [snap-adv/agmfast.h:130-155]()

---

## Estimating the Number of Communities

### Via `TAGMUtil::FindComsByAGM` (for `TAGMFit`)

[snap-adv/agm.cpp:543-680]()

1. Run `TAGMFit::RunMCMC` with a large initial `InitComs`.
2. Sweep over a range of regularization coefficients `RegCoef` (L1 penalty on λ_c), causing smaller communities to be pruned.
3. At each regularization level: re-run `MLEGradAscentGivenCAG`, record `(RegCoef, NumComs, Likelihood, BIC)`.
4. Fit a logistic regression to the normalized likelihood curve.
5. Estimate the operating point from the logistic regression threshold.

### Via `TAGMFast::FindComsByCV` (for BigCLAM)

[snap-adv/agmfast.cpp:541-645]()

1. Sweep over a candidate set of community counts `ComsV`.
2. For each count: run 3-fold cross-validation, holding out 10% of edges plus equal non-edges.
3. Measure hold-out log-likelihood `LikelihoodHoldOut()`.
4. Return the community count maximizing mean hold-out likelihood.
5. For small graphs (< 50 edges), BIC is used instead of cross-validation.

---

## Extracting Communities: `GetCmtyVV`

After optimization, communities are extracted from the soft membership matrix `F`:

```cpp
// TAGMFast::GetCmtyVV(CmtyVV, Thres, MinSz)
```

- Orders communities by `SumFV[c]` (total membership mass) descending.
- For each community `c` with `SumFV[c] >= Thres`: collect all nodes `u` where `F_uc >= Thres`.
- Discard communities with fewer than `MinSz` members.
- Default threshold: `sqrt(2 * Edges / Nodes^2)`

Sources: [snap-adv/agmfast.cpp:508-538]()

For `TAGMFit`, `GetCmtyVV(CmtyVV, QMax)` returns communities whose estimated `Q_c = 1 - P_c < QMax`.

---

## TAGMUtil: Utilities

```mermaid
graph TD
    TAGMUtil --> GenPLSeq["GenPLSeq()\nPower-law sequence generation"]
    TAGMUtil --> GenCmtyVVFromPL["GenCmtyVVFromPL()\nBipartite affiliation from\npower-law size + membership dists"]
    TAGMUtil --> ConnectCmtyVV["ConnectCmtyVV()\nBipartite configuration model"]
    TAGMUtil --> GetNodeMembership["GetNodeMembership()\n(6 overloads)\nNode -> community ID map"]
    TAGMUtil --> LoadCmtyVV["LoadCmtyVV()\nLoad community file\n(one community per line)"]
    TAGMUtil --> DumpCmtyVV["DumpCmtyVV()\nSave community file"]
    TAGMUtil --> SaveGephi["SaveGephi()\nWrite .gexf for Gephi"]
    TAGMUtil --> SaveBipartiteGephi["SaveBipartiteGephi()\nBipartite view .gexf"]
    TAGMUtil --> GVizComGraph["GVizComGraph()\nWrite .dot + call Neato"]
    TAGMUtil --> RewireCmtyVV["RewireCmtyVV()\nRewire affiliation graph\n(configuration model)"]
    TAGMUtil --> FindComsByAGM["FindComsByAGM()\nEstimate K via regularization\n+ logistic regression"]
    TAGMUtil --> LoadEdgeListStr["LoadEdgeListStr()\nLoad edge list with string nodes"]
```

Sources: [snap-adv/agm.h:19-155](), [snap-adv/agm.cpp:77-680]()

### Community File Format

`LoadCmtyVV` / `DumpCmtyVV` use a plain-text format where each line contains whitespace-separated node IDs belonging to one community:

```
1 2 3 7 15
3 4 5 8 9 10
```

---

## TCesna: Community Detection with Node Attributes

`TCesna` (in `agmattr.h/cpp`) extends the BigCLAM framework to incorporate binary node attributes. The likelihood combines graph structure and attribute evidence:

```
L = (1 - WeightAttr) * L_graph(F) + WeightAttr * L_attr(F, W)
```

where `W[k][c]` is a logistic regression weight connecting attribute `k` to community `c`.

| Member | Type | Description |
|---|---|---|
| `X` | `TVec<TIntSet>` | X[u] = set of attributes node u has |
| `W` | `TVec<TFltV>` | W[k][c] = logistic weight for attr k, community c |
| `LassoCoef` | `TFlt` | L1 penalty on W |
| `WeightAttr` | `TFlt` | Balance between graph and attribute terms |

`FindComs()` performs cross-validation over both held-out edges and held-out attribute values.

Sources: [snap-adv/agmattr.h:246-530](), [snap-adv/agmattr.cpp:1-480]()

---

## The `agmgen` Example Application

`examples/agmgen/agmgen.cpp` demonstrates graph generation from a given community structure.

**Usage:**

| Flag | Default | Description |
|---|---|---|
| `-i:` | `DEMO` | Community affiliation file (one community per line) |
| `-o:` | `agm` | Output file prefix |
| `-rs:` | `10` | Random seed |
| `-a:` | `0.6` | Density power-law coefficient (density ~ N^{-a}) |
| `-c:` | `1.3` | Scaling coefficient |
| `-d:` | `false` | Draw with GraphViz (only if ≤ 50 nodes) |

**Main flow:**

```mermaid
flowchart LR
    input["Community file\nor DEMO 2-community graph"]
    parse["TSsParser\nLoad CmtyVV"]
    gen["TAGM::GenAGM(CmtyVV, DensityCoef, ScaleCoef, Rnd)"]
    save["TSnap::SaveEdgeList(AG, outfile)"]
    draw["TAGMUtil::GVizComGraph(AG, CmtyVV, giffile)\n(optional, nodes < 50)"]

    input --> parse --> gen --> save
    gen --> draw
```

Sources: [examples/agmgen/agmgen.cpp:1-54]()

The DEMO mode creates two communities: nodes 1–25 and nodes 16–40 (10 overlapping nodes).

---

## Data Flow: Community Detection with TAGMFast

The complete end-to-end flow for BigCLAM community detection:

```mermaid
flowchart TD
    G["PUNGraph G"]
    construct["TAGMFast(G, InitComs, RndSeed)\nSetGraph() + RandomInit()"]
    findk["FindComsByCV() or\nset K manually"]
    nci["NeighborComInit(K)"]
    mle["MLEGradAscent() or\nMLEGradAscentParallel()"]
    converge{"Δ likelihood\n< Thres * |PrevL|}"]
    extract["GetCmtyVV(CmtyVV, Thres, MinSz)"]
    output["TVec<TIntV> CmtyVV\n(overlapping community lists)"]

    G --> construct
    construct --> findk
    findk --> nci
    nci --> mle
    mle --> converge
    converge -->|No| mle
    converge -->|Yes| extract
    extract --> output
```

Sources: [snap-adv/agmfast.h:25-53](), [snap-adv/agmfast.cpp:38-58](), [snap-adv/agmfast.cpp:508-538]()

---

## Serialization

Both `TAGMFit` and `TAGMFast` support binary serialization via SNAP's stream API:

- `TAGMFit::Save(TSOut&)` / `TAGMFit::Load(TSIn&, RndSeed)` — saves all fields including `G`, `CIDNSetV`, `LambdaV`, `EdgeComVH`
- `TAGMFast::Save(TSOut&)` / `TAGMFast::Load(TSIn&, RndSeed)` — saves `G`, `F`, `SumFV`, `NumComs`, `HOVIDSV`

Sources: [snap-adv/agmfit.cpp:8-39](), [snap-adv/agmfast.cpp:7-36]()

---

# Page: Temporal Motif Counting

# Temporal Motif Counting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snap-adv/temporalmotifs.cpp](snap-adv/temporalmotifs.cpp)
- [snap-adv/temporalmotifs.h](snap-adv/temporalmotifs.h)

</details>



## Purpose and Scope

This page describes the temporal motif counting subsystem in `snap-adv/temporalmotifs.h` and `snap-adv/temporalmotifs.cpp`. It covers how `TempMotifCounter` identifies and counts **three-edge temporal motifs** in directed temporal graphs, subject to a time-window constraint `delta`. Motif types include two-node motifs, three-node star motifs, and three-node triad (triangle) motifs.

This page covers the algorithmic counting layer only. For general graph data structures that underpin this module, see [Core Graph Data Structures](#3). For the broader snap-adv module context, see [Advanced Algorithms (snap-adv)](#8).

---

## Background: Temporal Motifs

A **temporal motif** is a sequence of directed edges that occur in a specified order within a time window of size `delta`. This implementation follows the three-temporal-edge definition from the literature, where each motif instance consists of exactly three directed edges — each with a distinct timestamp — such that the first and last timestamps differ by at most `delta`.

Self-loops are excluded from all motif definitions.

The top-level method `Count3TEdge23Node` (see [snap-adv/temporalmotifs.h:161]()) fills a 6×6 counter matrix where `counts(i, j)` corresponds to motif M_{i+1, j+1} in the paper's naming convention.

---

## Input Format and Initialization

The constructor `TempMotifCounter(const TStr& filename)` expects a whitespace-delimited file with three columns per line:

```
source_node  destination_node  unix_timestamp
```

[snap-adv/temporalmotifs.cpp:6-34]()

Two internal data structures are built at load time:

| Field | Type | Description |
|---|---|---|
| `static_graph_` | `PNGraph` | Directed graph ignoring timestamps; used for structural queries |
| `temporal_data_` | `TVec< THash<TInt, TIntV> >` | `temporal_data_[u](v)` holds all timestamps of edges from `u` to `v` |

The static graph is loaded via `TSnap::LoadEdgeList<PNGraph>`, and the temporal data is populated by iterating over a `TTable` loaded with schema `(source: int, destination: int, time: int)`.

Sources: [snap-adv/temporalmotifs.cpp:6-34](), [snap-adv/temporalmotifs.h:186-191]()

---

## Class Hierarchy

**Class Relationships**

```mermaid
classDiagram
    class TempMotifCounter {
        -PNGraph static_graph_
        -TVec~THash~TInt_TIntV~~ temporal_data_
        +Count3TEdge2Node(delta, counts)
        +Count3TEdge3NodeStars(delta, pre, pos, mid)
        +Count3TEdgeTriads(delta, counts)
        +Count3TEdge23Node(delta, counts)
    }
    class ThreeTEdgeMotifCounter {
        -int size_
        -Counter1D counts1_
        -Counter2D counts2_
        -Counter3D counts3_
        +Count(event_string, timestamps, delta, counts)
    }
    class StarTriad3TEdgeCounter {
        <<template EdgeData>>
        +Count(events, timestamps, delta)
        #InitializeCounters()*
        #PopPre(event)*
        #PopPos(event)*
        #PushPre(event)*
        #PushPos(event)*
        #ProcessCurrent(event)*
    }
    class ThreeTEdgeStarCounter {
        -int max_nodes_
        -Counter2D pre_sum_
        -Counter2D pos_sum_
        -Counter2D mid_sum_
        -Counter3D pre_counts_
        -Counter3D pos_counts_
        -Counter3D mid_counts_
        +PreCount(dir1, dir2, dir3)
        +PosCount(dir1, dir2, dir3)
        +MidCount(dir1, dir2, dir3)
    }
    class ThreeTEdgeTriadCounter {
        -int max_nodes_
        -int node_u_
        -int node_v_
        -Counter3D triad_counts_
        +Counts(dir1, dir2, dir3)
    }
    class StarEdgeData {
        +int nbr
        +int dir
    }
    class TriadEdgeData {
        +int nbr
        +int dir
        +int u_or_v
    }
    class Counter1D
    class Counter2D
    class Counter3D

    StarTriad3TEdgeCounter <|-- ThreeTEdgeStarCounter
    StarTriad3TEdgeCounter <|-- ThreeTEdgeTriadCounter
    TempMotifCounter ..> ThreeTEdgeMotifCounter : uses
    TempMotifCounter ..> ThreeTEdgeStarCounter : uses
    TempMotifCounter ..> ThreeTEdgeTriadCounter : uses
    ThreeTEdgeStarCounter ..> StarEdgeData : processes
    ThreeTEdgeTriadCounter ..> TriadEdgeData : processes
    ThreeTEdgeMotifCounter ..> Counter1D : uses
    ThreeTEdgeMotifCounter ..> Counter2D : uses
    ThreeTEdgeMotifCounter ..> Counter3D : uses
    ThreeTEdgeStarCounter ..> Counter2D : uses
    ThreeTEdgeStarCounter ..> Counter3D : uses
    ThreeTEdgeTriadCounter ..> Counter3D : uses
```

Sources: [snap-adv/temporalmotifs.h:73-301]()

---

## Counter Utilities

Three helper classes provide fixed-size multi-dimensional integer arrays, all backed by `TUInt64V` and zero-initialized:

| Class | Indexing | Access operator |
|---|---|---|
| `Counter1D` | `(i)` | `data_[i]` |
| `Counter2D` | `(i, j)` | `data_[i + j * m_]` |
| `Counter3D` | `(i, j, k)` | `data_[i + j * m_ + k * m_ * n_]` |

[snap-adv/temporalmotifs.h:10-69]()

These are not general-purpose containers — they are sized at construction time and used exclusively within the motif counting algorithms.

---

## Motif Types

### Two-Node Motifs

All three temporal edges run between the same pair of nodes `u` and `v`. There are four distinct directed patterns. The method `Count3TEdge2Node(double delta, Counter2D& counts)` returns a 2×2 counter:

| `counts(i,j)` | Motif | Edge sequence |
|---|---|---|
| `(0, 0)` | M_{5,1} | u→v, v→u, u→v |
| `(0, 1)` | M_{5,2} | u→v, v→u, v→u |
| `(1, 0)` | M_{6,1} | u→v, u→v, u→v |
| `(1, 1)` | M_{6,2} | u→v, u→v, v→u |

Each undirected edge is processed once. OpenMP parallelism is used over the edge list.

Sources: [snap-adv/temporalmotifs.h:103-120](), [snap-adv/temporalmotifs.cpp:173-217]()

---

### Star Motifs (Three Nodes)

Three edges involve a center node `c` and exactly two distinct neighbors `u` and `v`. Motifs are categorized by which two edges share the same neighbor:

| Category | Pattern (center = c) |
|---|---|
| `pre` | {c,u}, {c,u}, {c,v} — first two edges share a neighbor |
| `pos` | {c,u}, {c,v}, {c,v} — last two edges share a neighbor |
| `mid` | {c,u}, {c,v}, {c,u} — first and last edges share a neighbor |

Each of `pre_counts`, `pos_counts`, `mid_counts` is a `Counter3D(2,2,2)`. Indices encode the direction of each edge relative to the center: `0` = outgoing from center, `1` = incoming to center.

Example: `pos_counts(0, 1, 0)` counts instances of: c→u, v→c, c→v.

The efficient implementation `Count3TEdge3NodeStars` uses `ThreeTEdgeStarCounter`, which maintains sliding-window pre/pos summaries keyed by neighbor index. The naive implementation `Count3TEdge3NodeStarsNaive` iterates over all pairs of neighbors explicitly and delegates to `ThreeTEdgeMotifCounter`.

Sources: [snap-adv/temporalmotifs.h:122-141](), [snap-adv/temporalmotifs.cpp:299-368]()

---

### Triad Motifs (Triangle)

Three edges, each on a distinct pair from three nodes `u`, `v`, `w` that form a triangle in the underlying static graph. There are eight directed patterns, indexed by three binary direction bits:

| `counts(d1,d2,d3)` | Motif | Edge sequence |
|---|---|---|
| `(0,0,0)` | M_{1,3} | u→v, w→v, u→w |
| `(0,0,1)` | M_{1,4} | u→v, w→v, w→u |
| `(0,1,0)` | M_{2,3} | u→v, v→w, u→w |
| `(0,1,1)` | M_{2,4} | u→v, v→w, w→u |
| `(1,0,0)` | M_{3,5} | u→v, w→u, v→w |
| `(1,0,1)` | M_{3,6} | u→v, w→u, w→v |
| `(1,1,0)` | M_{4,5} | u→v, u→w, v→w |
| `(1,1,1)` | M_{4,6} | u→v, u→w, w→v |

Sources: [snap-adv/temporalmotifs.h:143-157](), [snap-adv/temporalmotifs.cpp:447-563]()

---

## Data Flow: Count3TEdge23Node

The unified entry point `Count3TEdge23Node(double delta, Counter2D& counts)` returns a 6×6 counter matrix and internally dispatches to all three counting methods.

**Count3TEdge23Node dispatch flow**

```mermaid
flowchart TD
    A["Count3TEdge23Node(delta, counts)"]
    B["Count3TEdge2Node(delta, edge_counts)\n→ fills counts(4,0..1), counts(5,0..1)"]
    C["Count3TEdge3NodeStars(delta, pre, pos, mid)\n→ fills counts(0..3, 0..5)"]
    D["Count3TEdgeTriads(delta, triad_counts)\n→ fills counts(0..3, 2..5)"]
    A --> B
    A --> C
    A --> D
```

The result matrix `counts(i, j)` maps directly to motif M_{i+1, j+1} in the paper.

Sources: [snap-adv/temporalmotifs.cpp:118-169]()

---

## Algorithm Design

### Sliding Window

All counting algorithms use a two-pointer sliding window over a sorted event sequence. The invariant is that `timestamps[end] - timestamps[start] <= delta`.

The generic method `ThreeTEdgeMotifCounter::Count` [snap-adv/temporalmotifs.cpp:567-585]() maintains prefix aggregates (`counts1_`, `counts2_`, `counts3_`) and updates them as events enter or leave the window:

- **`IncrementCounts(event)`** — adds event to the right side of the window; updates `counts3_`, then `counts2_`, then `counts1_`.
- **`DecrementCounts(event)`** — removes event from the left side; updates `counts1_`, then `counts2_`.

**ThreeTEdgeMotifCounter sliding window**

```mermaid
sequenceDiagram
    participant C as "Count(event_string, timestamps, delta)"
    participant I as "IncrementCounts(event)"
    participant D as "DecrementCounts(event)"
    C->>C: "for end in 0..N"
    C->>D: "while timestamps[start]+delta < timestamps[end]"
    D-->>C: "remove start from counts1_, counts2_"
    C->>I: "add end event"
    I-->>C: "update counts3_, counts2_, counts1_"
```

### Star Counter (`ThreeTEdgeStarCounter`)

`ThreeTEdgeStarCounter` extends the template base `StarTriad3TEdgeCounter<StarEdgeData>`. It maintains two per-neighbor sliding windows (`pre_nodes_`, `pos_nodes_`) and two aggregated summary matrices (`pre_sum_`, `pos_sum_`, `mid_sum_`) to enable O(1) per-event updates.

For each center node, events are sorted by timestamp. The five virtual methods (`PopPre`, `PushPre`, `PopPos`, `PushPos`, `ProcessCurrent`) update the relevant summaries as event `j` moves through the sequence.

Sources: [snap-adv/temporalmotifs.cpp:602-689](), [snap-adv/temporalmotifs.h:219-265]()

### Triad Counter (`ThreeTEdgeTriadCounter`)

`ThreeTEdgeTriadCounter` extends `StarTriad3TEdgeCounter<TriadEdgeData>`. It is instantiated per undirected edge `(u, v)`, processing all triangle-neighbor events assigned to that edge. `TriadEdgeData` carries three fields: `nbr` (neighbor index), `dir` (0=outgoing, 1=incoming), and `u_or_v` (which endpoint of (u,v) the edge connects to).

A triangle assignment heuristic assigns each static triangle to the edge with the most temporal events, reducing redundant work:

```
if counts_uv >= max(counts_uw, counts_vw): assign triangle to (u,v)
else if counts_uw >= max(counts_uv, counts_vw): assign to (u,w)
else: assign to (v,w)
```

[snap-adv/temporalmotifs.cpp:463-493]()

Sources: [snap-adv/temporalmotifs.h:269-301](), [snap-adv/temporalmotifs.cpp:692-801]()

---

## Parallelism

The implementation uses OpenMP throughout. Parallel regions are guarded by `#pragma omp parallel for schedule(dynamic)`, and shared data updates use `#pragma omp critical` sections.

Parallelized loops include:

| Method | Parallel over |
|---|---|
| `Count3TEdge2Node` | Undirected edge list |
| `Count3TEdge3NodeStars` | Center node list |
| `Count3TEdgeTriads` | Assigned edge list |
| `GetAllStaticTriangles` | Node list |

Sources: [snap-adv/temporalmotifs.cpp:70-115](), [snap-adv/temporalmotifs.cpp:185-197](), [snap-adv/temporalmotifs.cpp:308-367](), [snap-adv/temporalmotifs.cpp:511-562]()

---

## Internal Helper Methods

| Method | Purpose |
|---|---|
| `GetAllNodes(nodes)` | Fills a `TIntV` with all node IDs from `static_graph_` |
| `GetAllNeighbors(node, nbrs)` | Returns all undirected neighbors (union of in/out) from `static_graph_` |
| `GetAllStaticTriangles(Us, Vs, Ws)` | Enumerates all triangles using a degree-ordered algorithm |
| `HasEdges(u, v)` | Returns true if `temporal_data_[u]` contains key `v` |
| `AddStarEdges(combined, u, v, key)` | Appends `(timestamp, key)` pairs for edge `u→v` to a sorted event list |
| `AddStarEdgeData(...)` | Appends `StarEdgeData` entries for efficient star counting |
| `AddTriadEdgeData(...)` | Appends `TriadEdgeData` entries for efficient triad counting |

Sources: [snap-adv/temporalmotifs.h:163-183](), [snap-adv/temporalmotifs.cpp:36-116](), [snap-adv/temporalmotifs.cpp:221-297]()

---

## File Reference

| File | Role |
|---|---|
| `snap-adv/temporalmotifs.h` | Class declarations: `TempMotifCounter`, counter helpers, edge data types |
| `snap-adv/temporalmotifs.cpp` | All algorithm implementations |

---

# Page: Local Motif Clustering

# Local Motif Clustering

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
- [examples/motifcluster/Makefile](examples/motifcluster/Makefile)
- [examples/motifcluster/Makefile.ex](examples/motifcluster/Makefile.ex)
- [examples/motifcluster/ReadMe.txt](examples/motifcluster/ReadMe.txt)
- [examples/motifcluster/stdafx.cpp](examples/motifcluster/stdafx.cpp)
- [examples/motifcluster/stdafx.h](examples/motifcluster/stdafx.h)
- [examples/motifcluster/targetver.h](examples/motifcluster/targetver.h)
- [snap-adv/motifcluster.cpp](snap-adv/motifcluster.cpp)
- [snap-adv/motifcluster.h](snap-adv/motifcluster.h)

</details>



This page describes the motif-based network clustering algorithms in `snap-adv/`, covering both the spectral global clustering method (`MotifCluster`) and the MAPPR local clustering method (`MAPPR`), along with their respective example applications. Both approaches build a motif adjacency matrix as a shared first step, then diverge in how they extract clusters.

For temporal motif counting (a distinct topic), see [Temporal Motif Counting](#8.2).

---

## Overview

Motif-based clustering identifies sets of nodes with low *motif conductance*: a partition quality measure defined over higher-order subgraph patterns (motifs) rather than individual edges. Two algorithms are provided:

| Algorithm | Class / Entry | Scope | External Dependency |
|---|---|---|---|
| Spectral motif clustering | `MotifCluster` | Global (all nodes) | ARPACK (required) |
| MAPPR local clustering | `MAPPR` | Local (from seed node) | None |

Both algorithms share the `MotifType` enum and the motif adjacency matrix construction logic defined in `snap-adv/motifcluster.h`.

---

## File Layout

Sources: [snap-adv/motifcluster.h:1-191](), [snap-adv/motifcluster.cpp:1-700](), [examples/localmotifcluster/localmotifclustermain.cpp:1-77](), [examples/localmotifcluster/Makefile.ex:1-11](), [examples/motifcluster/Makefile.ex:1-12]()

**Component map — files and their roles:**

```mermaid
graph TD
    glib["glib-core\n(TVec, THash, TFltV, ...)"]
    snap_core["snap-core\n(TUNGraph, TNGraph, TSnap, ...)"]
    linalg["snap-core/linalg.h\n(TSparseColMatrix, TFullColMatrix, TLinAlg)"]

    motif_h["snap-adv/motifcluster.h\nMotifType enum\nMotifCluster class\nTSweepCut struct\nChibaNishizekiWeighter class"]
    motif_cpp["snap-adv/motifcluster.cpp\nMotifAdjacency()\nSpectralCut()\nNFiedlerVector()\nSymeigsSmallest()"]
    arpack["ARPACK\nF77 dsaupd/dseupd"]

    lmc_h["snap-adv/localmotifcluster.h\nProcessedGraph class\nMAPPR class\nParseMotifType()"]
    lmc_cpp["snap-adv/localmotifcluster.cpp"]

    ex_motif["examples/motifcluster/\nmotifclustermain.cpp\n(global spectral, ARPACK required)"]
    ex_local["examples/localmotifcluster/\nlocalmotifclustermain.cpp\n(local MAPPR)"]

    glib --> snap_core
    snap_core --> linalg
    linalg --> motif_h
    snap_core --> motif_h
    motif_h --> motif_cpp
    arpack --> motif_cpp
    motif_cpp --> ex_motif
    motif_h --> lmc_h
    snap_core --> lmc_h
    lmc_h --> lmc_cpp
    lmc_cpp --> ex_local
```

> **Build note:** The `motifcluster` example is excluded from the default `make all` target because it requires ARPACK ([examples/Makefile:37-38]()). The `localmotifcluster` example has no such dependency and is compiled by default ([examples/Makefile:32]()).

---

## Supported Motif Types

Sources: [snap-adv/motifcluster.h:10-35](), [examples/localmotifcluster/ReadMe.txt:1-42](), [examples/motifcluster/ReadMe.txt:1-34]()

The `MotifType` enum in `snap-adv/motifcluster.h` defines all supported patterns. The table below shows which graph types and which example each motif applies to.

### Directed Graph Motifs (`PNGraph`)

| Identifier | Structure | Category |
|---|---|---|
| `M1` | u→v, v→w, w→u (directed 3-cycle) | Triangle |
| `M2` | u↔v, v→w, w→u | Triangle |
| `M3` | u↔v, v↔w, w→u | Triangle |
| `M4` | u↔v, v↔w, w↔u (all bidirectional) | Triangle |
| `M5` | u→v, v→w, u→w | Triangle |
| `M6` | u↔v, w→u, w→v | Triangle |
| `M7` | u↔v, u→w, v→w | Triangle |
| `M8` | u→v, u→w (no edge v↔w) | Wedge |
| `M9` | u→v, w→u (no edge v↔w) | Wedge |
| `M10` | v→u, w→u (no edge v↔w) | Wedge |
| `M11` | u↔v, u→w (no edge v↔w) | Wedge |
| `M12` | u↔v, w→u (no edge v↔w) | Wedge |
| `M13` | u↔v, u↔w (no edge v↔w) | Wedge |
| `bifan` | u→w, u→x, v→w, v→x; no edges (u,v) or (w,x) | 4-node |
| `edge` | Any undirected edge (u–v) | Simple |

The `localmotifcluster` example also accepts `cycle`, `FFLoop`, and `edge` via its own `ParseMotifType()` in `snap-adv/localmotifcluster.h`.

### Undirected Graph Motifs (`PUNGraph`)

| Identifier | Structure | Category |
|---|---|---|
| `triangle` / `clique3` | 3-clique | Clique |
| `clique4` … `clique9` | k-clique for k=4–9 | Clique |
| `semiclique` | 4 nodes, 5 edges (K₄ minus one edge) | Semi-clique |
| `edge` | Undirected edge | Simple |

The `localmotifcluster` example also accepts `UEdge` for undirected edges.

---

## Core Data Structures

Sources: [snap-adv/motifcluster.h:8-45](), [snap-adv/motifcluster.h:56-148](), [snap-adv/motifcluster.h:155-189]()

### `WeightVH` (type alias)

```
typedef TVec< THash<TInt, TInt> > WeightVH;
```

`WeightVH` is a vector of hash maps. `weights[i][j]` stores the number of motif instances in which nodes `i` and `j` co-occur, for `i < j`. This is the lower-triangular motif adjacency matrix in sparse form.

### `TSweepCut`

Container for the output of the spectral sweep procedure:

| Field | Type | Description |
|---|---|---|
| `cluster` | `TIntV` | Node IDs forming the identified cluster |
| `cond` | `double` | Conductance of the cluster |
| `eig` | `double` | Second smallest eigenvalue (Fiedler value) |
| `sweep_profile` | `TFltV` | Conductance at each sweep position |
| `component` | `TCnCom` | Largest connected component used for the cut |

### `MotifCluster` (static class)

All methods are static. The public interface covers three layers:

| Method | Description |
|---|---|
| `GetMotifCluster(PNGraph, MotifType, TSweepCut&, ...)` | Full pipeline: adjacency → spectral cut |
| `GetMotifCluster(PUNGraph, MotifType, TSweepCut&, ...)` | Undirected version |
| `MotifAdjacency(PNGraph, MotifType, WeightVH&)` | Build motif adjacency only |
| `MotifAdjacency(PUNGraph, MotifType, WeightVH&)` | Undirected version |
| `SpectralCut(WeightVH&, TSweepCut&, ...)` | Fiedler vector + sweep from a given adjacency |
| `NFiedlerVector(TSparseColMatrix&, TFltV&, ...)` | Compute normalized Fiedler vector |
| `ParseMotifType(TStr&)` | Parse string → `MotifType` |
| `IsMotifM1` … `IsMotifM13` | Per-triple motif membership tests |
| `DegreeOrdering(PNGraph, TIntV&)` | Compute degree-based node ordering |

### `ChibaNishizekiWeighter`

Implements the Chiba–Nishizeki clique enumeration algorithm for undirected k-clique adjacency matrix construction. Operates on a `(k-1)`-core preprocessing step.

| Method | Description |
|---|---|
| `Run(int k)` | Enumerate all k-cliques and populate `weights_` |
| `weights()` | Return the filled `WeightVH` |
| `CliqueEnum(int k, TIntV& U)` | Recursive clique enumeration |
| `UpdateWeights(TIntV& clique)` | Increment edge weights for all pairs in the clique |

---

## Motif Adjacency Matrix Construction

Sources: [snap-adv/motifcluster.cpp:29-544]()

The `MotifAdjacency()` function dispatches to one of several specialized routines based on the motif type:

**Pipeline: motif adjacency construction**

```mermaid
flowchart TD
    A["MotifAdjacency(graph, motif, weights)"]
    A --> B{"motif type?"}
    B -->|"M1–M7"| C["TriangleMotifAdjacency()\n enumerate triangles via\n DegreeOrdering()"]
    B -->|"M8–M13"| D["WedgeMotifAdjacency()\n enumerate wedges at\n each center node"]
    B -->|"bifan"| E["BifanMotifAdjacency()\n O(N²) pair enumeration\n for small networks"]
    B -->|"edge (directed)"| F["EdgeMotifAdjacency(PNGraph)\n iterate over edges"]
    B -->|"triangle/clique3–9"| G["CliqueMotifAdjacency()\n → ChibaNishizekiWeighter"]
    B -->|"semiclique"| H["SemicliqueMotifAdjacency(PUNGraph)"]
    B -->|"edge (undirected)"| I["EdgeMotifAdjacency(PUNGraph)"]
    C --> J["WeightVH populated\nweights[i][j] = count\nfor i < j"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

**Triangle motifs** use `DegreeOrdering()` to impose a direction on the undirected adjacency, then enumerate ordered neighbor pairs. Each triple is checked against the specific motif predicate (`IsMotifM1`–`IsMotifM7`), and all three participating edges have their weight incremented via the file-local `IncrementWeight()`.

**Clique motifs** delegate entirely to `ChibaNishizekiWeighter::Run(k)`, which applies the Chiba–Nishizeki algorithm with `(k-1)`-core preprocessing to enumerate all k-cliques efficiently.

---

## Spectral Motif Clustering (Global)

Sources: [snap-adv/motifcluster.cpp:699-953](), [snap-adv/motifcluster.h:47-54](), [examples/motifcluster/ReadMe.txt:1-34]()

`MotifCluster::GetMotifCluster()` implements the global spectral method from Benson, Gleich, and Leskovec (*Science*, 2016). The pipeline is:

**Pipeline: spectral clustering**

```mermaid
flowchart LR
    A["GetMotifCluster(graph, motif, sweepcut)"]
    A --> B["MotifAdjacency()\nbuild WeightVH"]
    B --> C["SpectralCut(weights, sweepcut)"]
    C --> D["UnweightedGraphRepresentation()\nget topology only"]
    D --> E["TSnap::GetWccs()\nfind largest WCC"]
    E --> F["MapIdsToFirstN()\nre-index nodes 0..N-1"]
    F --> G["TSparseColMatrix W\nbuild weighted matrix"]
    G --> H["NFiedlerVector()\nI + Ln eigenvector"]
    H --> I["SymeigsSmallest()\nARPACK dsaupd/dseupd"]
    I --> J["Sweep(W, fvec)\ncompute conductance\nat each prefix"]
    J --> K["TSweepCut filled:\ncluster, cond, eig,\nsweep_profile"]
```

### Fiedler Vector Computation

`NFiedlerVector()` computes the normalized Fiedler vector of the normalized Laplacian:

1. Compute degree vector `d` by multiplying the weight matrix by the all-ones vector.
2. Form `L = I + Lₙ` where `Lₙ` is the normalized Laplacian, shifting eigenvalues by 1.
3. Call `SymeigsSmallest(L, 2, ...)` to get the two smallest eigenpairs.
4. The Fiedler vector is `evecs.ColV[1]` scaled by `d^{-1/2}`.
5. Return `evals[1] - 1` (shift removed).

### ARPACK Interface (`SymeigsSmallest`)

`SymeigsSmallest()` wraps the Fortran77 ARPACK routines `dsaupd` and `dseupd` via the `F77_NAME` macro. The macro appends an underscore when `F77_POST` is defined (required on most Linux/macOS systems, set via `-DF77_POST` in `Makefile.ex`).

Parameters `tol` and `maxiter` default to `kDefaultTol = 1e-12` and `kMaxIter = 300` respectively.

### Sweep Cut

`Sweep()` sorts nodes by Fiedler vector value, then incrementally computes the conductance of each prefix set `S₁ ⊆ S₂ ⊆ … ⊆ Sₙ₋₁`. The prefix with the minimum conductance is selected as the cluster. If the minimum is in the second half, the complement is used instead.

---

## MAPPR Local Motif Clustering

Sources: [examples/localmotifcluster/localmotifclustermain.cpp:1-77](), [examples/localmotifcluster/ReadMe.txt:1-42](), [examples/localmotifcluster/Makefile.ex:1-11]()

The MAPPR (Motif-based Approximate Personalized PageRank) algorithm is from Yin, Benson, Leskovec, and Gleich (*KDD*, 2017). It finds a local cluster around a seed node without examining the entire graph.

### Classes

| Class / Function | Defined in | Role |
|---|---|---|
| `ProcessedGraph` | `snap-adv/localmotifcluster.h` | Holds the original graph and a transformed weighted graph based on the chosen motif |
| `MAPPR` | `snap-adv/localmotifcluster.h` | Runs the local APPR walk and sweep procedure |
| `ParseMotifType(TStr, bool)` | `snap-adv/localmotifcluster.h` | Converts string to `MotifType`; `bool` flag selects directed/undirected variants |

### Workflow

**Pipeline: MAPPR local clustering**

```mermaid
flowchart TD
    A["localmotifclustermain.cpp\nmain()"]
    A --> B{"IsDirected?"}
    B -->|"Yes"| C["TSnap::LoadEdgeList<PNGraph>()\nload directed graph"]
    B -->|"No"| D["TSnap::LoadEdgeList<PUNGraph>()\nload undirected graph"]
    C --> E["TSnap::DelSelfEdges()"]
    D --> E
    E --> F["ParseMotifType(motif, IsDirected)\nreturns MotifType"]
    F --> G["ProcessedGraph(graph, mt)\nbuild motif-weighted graph\ngetTransformedGraph()\ngetTotalVolume()"]
    G --> H["MAPPR::computeAPPR(graph_p, seed, alpha, eps)\napproximate personalized pagerank\non transformed graph"]
    H --> I["MAPPR::sweepAPPR(-1)\nsweep to find minimum\nconductance cut"]
    I --> J["MAPPR::getCluster()\nreturns TIntV of node IDs"]
    J --> K["MAPPR::printProfile()\nprint conductance profile"]
```

### Parameters

| Parameter | Flag | Default | Description |
|---|---|---|---|
| Directed | `-d:` | `N` | `Y` = directed, `N` = undirected |
| Input file | `-i:` | `C-elegans-frontal.txt` | Edge-list text file |
| Motif | `-m:` | `clique3` (undirected), `triad` (directed) | Motif type string |
| Seed node | `-s:` | `1` | Starting node ID for local search |
| Alpha | `-a:` | `0.98` | Teleportation parameter for APPR |
| Epsilon | `-e:` | `0.0001` | Approximation precision |

The effective epsilon passed to `computeAPPR` is scaled: `eps / totalVolume * numNodes` ([examples/localmotifcluster/localmotifclustermain.cpp:64]()).

### Motif Types in `localmotifcluster`

The `ParseMotifType()` in `snap-adv/localmotifcluster.h` handles a superset of the types in `MotifType`. For directed graphs it includes `cycle` and `FFLoop` (feed-forward loop) in addition to M1–M7 and `edge`. For undirected graphs it accepts `UEdge` and `clique3`–`clique9`.

---

## Example Applications

### `localmotifcluster`

Sources: [examples/localmotifcluster/ReadMe.txt:1-42](), [examples/localmotifcluster/localmotifclustermain.cpp:1-77]()

Compiled by default. The bundled sample dataset is `C-elegans-frontal.txt`, a directed graph of 131 neurons and 764 synapses from the *C. elegans* frontal connectome.

**Example invocation (directed, feed-forward loop):**

```
./localmotifclustermain -d:Y -i:C-elegans-frontal.txt -m:FFLoop -s:1
```

**Example invocation (undirected, triangle):**

```
./localmotifclustermain -d:N -i:somegraph.txt -m:clique3 -s:5
```

### `motifcluster`

Sources: [examples/motifcluster/ReadMe.txt:1-34](), [examples/motifcluster/Makefile.ex:1-12]()

Spectral global clustering. Requires ARPACK. Excluded from default build.

To enable:
1. Install ARPACK (e.g., `brew install arpack` on macOS).
2. Build with `make -C examples/motifcluster`.
3. Link flag `-larpack` is set in `examples/motifcluster/Makefile.ex`.

**Example invocation:**

```
./motifclustermain -i:../as20graph.txt -m:M4
```

Supported motif strings: `M1`–`M13`, `bifan`, `triangle`, `clique3`–`clique9`, `semiclique`, `edge`.

---

## Build Notes

Sources: [examples/Makefile:37-38](), [examples/localmotifcluster/Makefile.ex:1-11](), [examples/motifcluster/Makefile.ex:8-12]()

- Both Makefiles define `-DF77_POST` via `CXXFLAGS += -DF77_POST`, enabling the underscore-suffixed Fortran name mangling required by `F77_NAME`.
- `localmotifcluster` links only against standard SNAP and glib-core; no extra libraries are needed.
- `motifcluster` adds `LDFLAGS += -larpack` and requires the ARPACK shared library at link time.
- The `snap-adv/` directory is included via `$(EXSNAPADV)` in both Makefiles, and the `.vcxproj` includes `..\..\snap-adv` in the include path ([examples/localmotifcluster/localmotifclustermain.vcxproj:67]()).

---

# Page: Node Embeddings: node2vec

# Node Embeddings: node2vec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/node2vec/ReadMe.txt](examples/node2vec/ReadMe.txt)
- [examples/node2vec/node2vec.cpp](examples/node2vec/node2vec.cpp)
- [snap-adv/biasedrandomwalk.cpp](snap-adv/biasedrandomwalk.cpp)
- [snap-adv/biasedrandomwalk.h](snap-adv/biasedrandomwalk.h)
- [snap-adv/n2v.cpp](snap-adv/n2v.cpp)
- [snap-adv/n2v.h](snap-adv/n2v.h)
- [snap-adv/word2vec.cpp](snap-adv/word2vec.cpp)
- [snap-adv/word2vec.h](snap-adv/word2vec.h)

</details>



## Purpose and Scope

This page documents SNAP's implementation of the **node2vec** algorithm, which computes continuous vector representations (embeddings) of graph nodes. The implementation spans three source files in `snap-adv/`: the biased random walk engine (`biasedrandomwalk.cpp`), the Skip-gram learning step (`word2vec.cpp`), and the top-level orchestration layer (`n2v.cpp`).

This page covers how the algorithm works internally and how to call it programmatically or from the command line. For information about the weighted and attributed graph types used as input, see [Attributed Networks: TNEANet](#3.2). For the core graph types (`PNGraph`) accepted by the convenience overloads, see [Basic Graph Types](#3.1).

---

## Algorithm Overview

node2vec produces node embeddings in two stages:

1. **Biased random walk generation** – For each node, simulate several random walks using second-order transition probabilities controlled by parameters `p` and `q`.
2. **Skip-gram learning** – Treat the walks as sentences (nodes as words) and apply word2vec-style SGD with negative sampling to produce dense embedding vectors.

**Pipeline: node2vec end-to-end**

```mermaid
flowchart TD
    A["Input Graph\n(PWNet / PNGraph / PNEANet)"] --> B["PreprocessTransitionProbs\n(biasedrandomwalk.cpp)"]
    B --> C["Alias Tables stored in\nTWNet node data\n(TIntIntVFltVPrH)"]
    C --> D["SimulateWalk x NumWalks\n(biasedrandomwalk.cpp)"]
    D --> E["WalksVV\n(TVVec<TInt, int64>)"]
    E --> F["LearnEmbeddings\n(word2vec.cpp)"]
    F --> G["EmbeddingsHV\n(TIntFltVH)"]
```

Sources: [snap-adv/n2v.cpp:4-43](), [snap-adv/biasedrandomwalk.h:1-16](), [snap-adv/word2vec.h:1-22]()

---

## Data Types

The implementation defines a specialized network type in `biasedrandomwalk.h`:

```
TWNet  =  TNodeEDatNet<TIntIntVFltVPrH, TFlt>
PWNet  =  TPt<TWNet>
```

| Type | Role |
|---|---|
| `TWNet` | Weighted directed network; node data holds alias tables, edge data holds `TFlt` weights |
| `PWNet` | Reference-counted pointer to `TWNet` |
| `TIntIntVFltVPrH` | Per-node hash: maps predecessor node ID → alias table `(KTable, UTable)` pair |
| `TVVec<TInt, int64>` | 2-D matrix of all random walks: rows = walk index, columns = position in walk |
| `TIntFltVH` | Output embeddings: maps node ID → `TFltV` of length `Dimensions` |

Sources: [snap-adv/biasedrandomwalk.h:4-6](), [snap-adv/n2v.h:11-15]()

---

## Stage 1: Biased Random Walk

### Transition Probability Preprocessing

Before any walk is simulated, `PreprocessTransitionProbs` computes per-edge transition probability tables for every ordered pair `(t → v → x)`, where `t` is the previous node and `v` is the current node.

**Transition weight for the step `v → x` given previous node `t`:**

| Condition on `x` | Unnormalised weight |
|---|---|
| `x == t` (return to previous) | `edge_weight(v,x) / p` |
| `x` is a neighbour of `t` | `edge_weight(v,x)` |
| `x` is not a neighbour of `t` | `edge_weight(v,x) / q` |

- **`p` (return parameter)**: Large `p` → less likely to revisit `t` (DFS-like). Small `p` → more backtracking.
- **`q` (in-out parameter)**: Large `q` → walks stay local (BFS-like). Small `q` → walks explore outward (DFS-like).

The normalized probability vector for each `(t, v)` pair is then converted to an **alias table** by `GetNodeAlias`, which enables O(1) sampling at walk time.

**Data flow inside preprocessing**

```mermaid
flowchart LR
    NI["TWNet::TNodeI t"] --> PN["PreprocessNode"]
    PN --> PTable["TFltV PTable\n(raw weights for v's neighbours)"]
    PTable --> GA["GetNodeAlias\n(builds alias table)"]
    GA --> ND["TWNet node data\nGetDat(v).GetDat(t)\n= TPair<TIntV, TFltV>"]
```

Sources: [snap-adv/biasedrandomwalk.cpp:58-117]()

### Alias Sampling

The alias method allows sampling from a discrete distribution in O(1) after O(n) preprocessing. SNAP uses it in two places: walk transitions and negative sampling.

`GetNodeAlias` takes a normalized probability vector `PTblV` and fills `NTTable` (a pair of `TIntV KTbl` and `TFltV UTbl`).

`AliasDrawInt` draws a sample:

[snap-adv/biasedrandomwalk.cpp:51-56]()

```
Pick random index X in [0, N)
Draw uniform Y in [0, 1)
Return X if Y < UTbl[X], else KTbl[X]
```

Sources: [snap-adv/biasedrandomwalk.cpp:6-56]()

### Walk Simulation

`SimulateWalk` produces a single walk of length `WalkLen` starting from `StartNId`:

[snap-adv/biasedrandomwalk.cpp:131-143]()

- First step: uniform random neighbour of the start node.
- Subsequent steps: look up the alias table stored in `InNet->GetNDat(Dst).GetDat(Src)` and draw with `AliasDrawInt`.
- Walk terminates early if a node has out-degree 0.

The output is written into `WalkV` (`TIntV`).

Sources: [snap-adv/biasedrandomwalk.cpp:131-143]()

---

## Stage 2: Skip-gram Embedding Learning

All functions for this stage live in `snap-adv/word2vec.cpp` and are exposed via `snap-adv/word2vec.h`.

### Constants

| Constant | Value | Meaning |
|---|---|---|
| `MaxExp` | 6 | Clamp limit for sigmoid input |
| `ExpTablePrecision` | 10000 | Entries per unit in precomputed exp table |
| `TableSize` | 120000 | Total size of exp table |
| `NegSamN` | 5 | Number of negative samples per positive pair |
| `StartAlpha` | 0.025 | Initial SGD learning rate |

Sources: [snap-adv/word2vec.h:10-21]()

### LearnEmbeddings

`LearnEmbeddings` is the entry point for the learning stage.

[snap-adv/word2vec.cpp:160-211]()

**Steps:**

1. **Node renaming** – Remaps arbitrary node IDs to consecutive integers `[0, NNodes)` for array indexing. Reverse map (`RnmBackH`) is kept to restore original IDs in the output.
2. **Vocabulary** – `LearnVocab` counts how many times each (renamed) node appears across all walks.
3. **Embedding matrices** – `SynPos` (positive/input embeddings, random init) and `SynNeg` (negative/output embeddings, zero init), both of shape `[NNodes × Dimensions]`.
4. **Unigram table** – `InitUnigramTable` builds an alias table for negative sampling, using frequency raised to the power 0.75 (matching the original word2vec paper).
5. **Exp table** – Precomputed lookup for the sigmoid function.
6. **Training** – `Iter` epochs over all walks; each walk processed by `TrainModel`.
7. **Output** – Final `SynPos` rows are written into `EmbeddingsHV`, keyed by original node IDs.

### TrainModel

`TrainModel` implements Skip-gram with negative sampling (SGNS) for a single walk:

[snap-adv/word2vec.cpp:92-157]()

For each word position `WordI` in the walk:
- A random window offset is drawn to vary the effective window.
- For each context word `CurrWord` within `[WordI - WinSize, WordI + WinSize]`:
  - One positive sample (`Target = Word`, `Label = 1`).
  - `NegSamN` (= 5) negative samples drawn from the unigram table.
  - Gradient is computed from the sigmoid of the dot product `SynPos[CurrWord] · SynNeg[Target]`.
  - `SynPos` and `SynNeg` are updated in-place.
- Learning rate `Alpha` decays linearly to a floor of `StartAlpha * 0.0001`.

**Learning step internals**

```mermaid
flowchart TD
    W["Walk row WalkV\n(TIntV)"] --> Loop["For each WordI"]
    Loop --> Ctx["Context window\n[WordI-WinSize, WordI+WinSize]"]
    Ctx --> Pos["Positive pair\n(CurrWord, Word)\nLabel=1"]
    Ctx --> Neg["NegSamN negative pairs\nvia RndUnigramInt\nLabel=0"]
    Pos --> Grad["Sigmoid gradient\nusing ExpTable"]
    Neg --> Grad
    Grad --> SynPos["Update SynPos\n(TVVec<TFlt,int64>)"]
    Grad --> SynNeg["Update SynNeg\n(TVVec<TFlt,int64>)"]
```

Sources: [snap-adv/word2vec.cpp:92-157]()

---

## Stage 3: Orchestration (`n2v.cpp`)

`node2vec` in `n2v.cpp` ties the two stages together. Multiple overloads accept different graph types.

### Function Overloads

**Diagram: node2vec API surface**

```mermaid
flowchart TD
    PNGraph["node2vec(PNGraph, ...)"] --> Convert1["Convert edges to PWNet\nweight=1.0 for all edges"]
    PNEANet["node2vec(PNEANet, ...)"] --> Convert2["Convert edges to PWNet\nweight from FltAttr 'weight'"]
    Convert1 --> Core["node2vec(PWNet, ...)"]
    Convert2 --> Core
    Core --> PPT["PreprocessTransitionProbs"]
    Core --> Walk["SimulateWalk loop\n(OpenMP parallel)"]
    Core --> Embed["LearnEmbeddings\n(if !OutputWalks)"]
    PWNet_direct["node2vec(PWNet, ...)"] --> Core
```

| Signature | Graph type | Edge weights |
|---|---|---|
| `node2vec(PWNet, ...)` | Weighted directed (`TWNet`) | Explicit `TFlt` edge data |
| `node2vec(PNGraph, ...)` | Unweighted directed | All set to `1.0` |
| `node2vec(PNEANet, ...)` | Attributed directed multigraph | Read from `TFlt` attribute `"weight"` |

Each type has two variants: one with `OutputWalks` and `WalksVV` parameters (full control), and a legacy overload without them (sets `OutputWalks = false`).

Sources: [snap-adv/n2v.cpp:4-104](), [snap-adv/n2v.h:1-48]()

### Walk Generation Loop

[snap-adv/n2v.cpp:16-34]()

```
for i in [0, NumWalks):
    Shuffle node list NIdsV
    parallel for j in [0, NIdsV.Len()):
        SimulateWalk(InNet, NIdsV[j], WalkLen, Rnd, WalkV)
        Write WalkV into WalksVV[i * NIdsV.Len() + j]
```

- The outer loop repeats `NumWalks` times.
- The inner loop is parallelized with OpenMP (`#pragma omp parallel for schedule(dynamic)`).
- Node order is shuffled each iteration via `NIdsV.Shuffle(Rnd)`.
- Total walks = `NumWalks × |V|`, stored in a `TVVec<TInt, int64>` of shape `[AllWalks × WalkLen]`.

Sources: [snap-adv/n2v.cpp:16-34]()

---

## Command-Line Example

The standalone executable is built from `examples/node2vec/node2vec.cpp`. It uses three helper functions: `ParseArgs`, `ReadGraph`, and `WriteOutput`.

### Parameters

| Flag | Default | Description |
|---|---|---|
| `-i:` | `graph/karate.edgelist` | Input edge list file |
| `-o:` | `emb/karate.emb` | Output file |
| `-d:` | 128 | Embedding dimensions |
| `-l:` | 80 | Walk length |
| `-r:` | 10 | Number of walks per node |
| `-k:` | 10 | Context window size |
| `-e:` | 1 | SGD epochs |
| `-p:` | 1.0 | Return parameter |
| `-q:` | 1.0 | In-out parameter |
| `-v` | off | Verbose output |
| `-dr` | off | Treat graph as directed |
| `-w` | off | Treat graph as weighted (read 3rd column as weight) |
| `-ow` | off | Output raw walks instead of embeddings |

### Input Format

Edge list, one edge per line, whitespace-separated. Comments begin with `#`. For weighted graphs (`-w`), the third column is the edge weight.

### Output Format

**Embeddings** (`-ow` not set): First line is `<num_nodes> <dimensions>`. Each subsequent line is `<node_id> <f1> <f2> ... <fD>`.

**Walks** (`-ow` set): Each line is a space-separated sequence of node IDs representing one walk.

### Example Usage

```
./node2vec -i:graph/karate.edgelist -o:emb/karate.emb -l:3 -d:24 -p:0.3 -dr -v
```

Sources: [examples/node2vec/node2vec.cpp:9-119](), [examples/node2vec/ReadMe.txt:1-33]()

---

## Memory Considerations

`PredictMemoryRequirements(PWNet InNet)` in `biasedrandomwalk.cpp` estimates the bytes needed to store all alias tables before preprocessing. Each edge `(v, x)` reachable from some predecessor `t` consumes `sizeof(TInt) + sizeof(TFlt)` bytes in the alias table for node `v`.

[snap-adv/biasedrandomwalk.cpp:119-128]()

Call this before `PreprocessTransitionProbs` to check feasibility on large graphs.

Sources: [snap-adv/biasedrandomwalk.cpp:119-128]()

---

## Component Summary

```mermaid
flowchart LR
    subgraph "snap-adv/biasedrandomwalk"
        GT["GetNodeAlias"]
        AD["AliasDrawInt"]
        PN["PreprocessNode"]
        PT["PreprocessTransitionProbs"]
        SW["SimulateWalk"]
        PM["PredictMemoryRequirements"]
        PT --> PN --> GT
        SW --> AD
    end

    subgraph "snap-adv/word2vec"
        LV["LearnVocab"]
        IU["InitUnigramTable"]
        IP["InitPosEmb"]
        IN["InitNegEmb"]
        TM["TrainModel"]
        LE["LearnEmbeddings"]
        LE --> LV
        LE --> IU
        LE --> IP
        LE --> IN
        LE --> TM
    end

    subgraph "snap-adv/n2v"
        NV["node2vec (6 overloads)"]
        NV --> PT
        NV --> SW
        NV --> LE
    end

    subgraph "examples/node2vec"
        PA["ParseArgs"]
        RG["ReadGraph"]
        WO["WriteOutput"]
        main --> PA
        main --> RG
        main --> NV
        main --> WO
    end
```

Sources: [snap-adv/biasedrandomwalk.cpp:1-143](), [snap-adv/word2vec.cpp:1-211](), [snap-adv/n2v.cpp:1-104](), [examples/node2vec/node2vec.cpp:1-119]()

---

# Page: Hypergraph Community Detection: HySGen

# Hypergraph Community Detection: HySGen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hysgen/.gitignore](examples/hysgen/.gitignore)
- [examples/hysgen/.idea/.gitignore](examples/hysgen/.idea/.gitignore)
- [examples/hysgen/LICENSE](examples/hysgen/LICENSE)
- [examples/hysgen/Makefile](examples/hysgen/Makefile)
- [examples/hysgen/Makefile.ex](examples/hysgen/Makefile.ex)
- [examples/hysgen/README.txt](examples/hysgen/README.txt)
- [examples/hysgen/hysgen_main.cpp](examples/hysgen/hysgen_main.cpp)
- [examples/hysgen/stdafx.cpp](examples/hysgen/stdafx.cpp)
- [examples/hysgen/stdafx.h](examples/hysgen/stdafx.h)
- [examples/hysgen/synthetic_data/ground_truth_comms.txt](examples/hysgen/synthetic_data/ground_truth_comms.txt)
- [examples/hysgen/synthetic_data/synthetic.description](examples/hysgen/synthetic_data/synthetic.description)
- [examples/temporalmotifs/example-temporal-graph.txt](examples/temporalmotifs/example-temporal-graph.txt)
- [examples/temporalmotifs/temporalmotifsmain.cpp](examples/temporalmotifs/temporalmotifsmain.cpp)
- [examples/temporalmotifs/temporalmotifsmain.vcxproj](examples/temporalmotifs/temporalmotifsmain.vcxproj)
- [glib-core/bd.h](glib-core/bd.h)
- [snap-adv/hysgen.cpp](snap-adv/hysgen.cpp)
- [snap-adv/hysgen.h](snap-adv/hysgen.h)

</details>



## Purpose and Scope

This page documents **HySGen** (Hypergraph Simultaneous Generators), a probabilistic generative model for detecting **overlapping communities** in undirected, unweighted hypergraphs. The implementation lives in `snap-adv/hysgen.h` and `snap-adv/hysgen.cpp`, with a standalone executable in `examples/hysgen/hysgen_main.cpp`.

HySGen is specific to hypergraphs — where a single edge (hyperedge) can connect more than two nodes. For graph-based (pairwise) community detection methods, see [Community Detection Algorithms (§5.8)](#5.8) and [AGM (§8.1)](#8.1). The `THGraph` hypergraph data structure used here is distinct from the standard graph types described in [§3.1](#3.1).

The algorithm is based on: *B. Pedrood, C. Domeniconi, and K. Laskey. "Hypergraph Simultaneous Generators." AISTATS 2022.*

---

## Core Classes

Two classes implement the system:

| Class | File | Role |
|---|---|---|
| `THysgenUtil` | `snap-adv/hysgen.h` | Static helper utilities: I/O, conductance, graph loading |
| `THysgen` | `snap-adv/hysgen.h` | Main optimizer: model parameters, likelihood, MLE gradient ascent |

**Class relationship diagram:**

```mermaid
classDiagram
    class THysgenUtil {
        +LoadEdgeList(InFNm, NodeNameH, SsFmt) PHGraph
        +DumpCmtyVV(OutFNm, CmtyVV, NIDNmH)
        +DumpCmtyVH(OutFNm, CmtyVH, NIDNmH, Crit)
        +GetConductance(Graph, CmtyS, N2Edges) double
        +GetNbhCom(Graph, NID, NBCmtyS)
        +GetPhiNIdPrV(G, PhiNIdPrV, MinComSiz)
        +GetBinLocs(DecNum, LocsV, NodMapV)
        <<enum>> Criteria: Alphabetical, Value
    }
    class THysgen {
        -G: PHGraph
        -S: TVec~TIntFltH~
        -ProbEdgCommHH: THash~TInt,TIntFltH~
        -ProbNotEdgH: THash~TInt,TFlt~
        -ProbEdgH: THash~TInt,TFlt~
        -SumPrPsblEdgesPow_nVV: TVec~TFltV~
        -AuxDPEdgVV: TVec~TFltV~
        -NumComs: TInt
        -NumCIdNV: TIntV
        +SetGraph(GraphPt)
        +ComInit(InitComs, MinComSiz, PerturbDens)
        +LoadComInit(InFNm, SsFmt)
        +MLEGradAscent(Thres, MaxIter, PlotNm, ...)
        +Likelihood() double
        +LikelihoodForRow(UID) double
        +GradientForRow(UId, GradNod)
        +GetStepSizeByLineSearch(...) double
        +GetCmtyVV(CmtyVH, CmtyVV, WckVV, Thres, MinSz)
        +AddNCom(UId, CID, Val)
        +DelNCom(UID, CID)
        +GetNCom(NID, CID) double
        +GetPrE(EId) double
        +GetPrEPrecision(ECH, DPMatVV, PrENoise) double
    }
    THysgen --> THysgenUtil : uses
```

Sources: [snap-adv/hysgen.h:9-385]()

---

## Probabilistic Model

HySGen models a hypergraph as generated by `C` overlapping communities. Each node `u` has a membership vector `S[u]` mapping community IDs to non-negative real values (`S_uc`). The probability that a hyperedge `e` is generated is:

```
P(e) = 1 - (1 - noise_e) * ∏_c (1 - ∏_{u ∈ e} S_uc)
```

Where `noise_e` is a per-size noise probability computed as `SNoise^|e|`. This means a hyperedge exists if **any** community independently generates it (noisy-OR across communities), and a community generates edge `e` with probability equal to the product of all members' affiliation strengths.

The model is fitted by **maximum likelihood estimation (MLE)** via gradient ascent. Communities may overlap: a node can have nonzero `S_uc` for multiple communities `c`.

Sources: [snap-adv/hysgen.h:37-112](), [snap-adv/hysgen.cpp:602-666]()

---

## Key Data Structures

```mermaid
flowchart TD
    G["G: PHGraph\n(hypergraph)"]
    S["S: TVec~TIntFltH~\nS[node_id][community_id] = S_uc"]
    PECH["ProbEdgCommHH: THash~TInt,TIntFltH~\nProbEdgCommHH[eid][cid] = ∏_{u∈e} S_uc"]
    PNE["ProbNotEdgH: THash~TInt,TFlt~\nProbNotEdgH[eid] = P(¬e)"]
    PE["ProbEdgH: THash~TInt,TFlt~\nProbEdgH[eid] = P(e)"]
    PSI["SumPrPsblEdgesPow_nVV: TVec~TFltV~\nTaylor coefficients ψ_c(n) per community"]
    DP["AuxDPEdgVV: TVec~TFltV~\nDP matrix for P(e) precision fallback"]
    NOISE["ProbENoiseV: TFltV\nnoise_e = SNoise^|e|"]

    G --> S
    S --> PECH
    PECH --> PNE
    PECH --> PE
    S --> PSI
    PECH --> DP
    G --> NOISE
```

The two-level cache (`ProbEdgCommHH` and `ProbNotEdgH`/`ProbEdgH`) allows incremental updates: when a single `S_uc` changes, only the edges incident to node `u` in community `c` need recomputation.

When the floating-point product `1 - P(e)` underflows to zero (all community contributions are near-1), the code falls back to a dynamic-programming inclusion-exclusion calculation via `GetPrEPrecision`.

Sources: [snap-adv/hysgen.h:39-65](), [snap-adv/hysgen.cpp:549-577](), [snap-adv/hysgen.cpp:950-979]()

---

## Initialization

`ComInit` orchestrates initialization and must be called before `MLEGradAscent`. It accepts `InitComs` (number of communities), `MinComSiz`, and `PerturbDens`.

```mermaid
flowchart TD
    CI["ComInit(InitComs, MinComSiz, PerturbDens)"]
    U["UniformComInit(InitComs)\nAll nodes → all communities @ InitNullS"]
    N["NeighborComInit(MinComSiz)\nSeed from low-conductance neighborhoods\n(Gleich et al. KDD'12)"]
    EP["InitEdgeProb()\nPrecompute ProbEdgCommHH,\nProbNotEdgH, ProbEdgH,\nSumPrPsblEdgesPow_nVV"]
    R["RandomComPerturb(PerturbDens)\nRandomly perturb some memberships"]

    CI --> cond1{InitNullS > 0?}
    cond1 -->|Yes| U --> EP1["InitEdgeProb()"]
    cond1 -->|No| skip1[" "]
    EP1 --> cond2{InitNullS ≠ InitVal?}
    skip1 --> cond2
    cond2 -->|Yes| N --> cond3{InitNullS == 0?}
    cond3 -->|Yes| EP2["InitEdgeProb()"]
    cond3 -->|No| skip2[" "]
    EP2 --> R
    skip2 --> R
    cond2 -->|No| R
```

An optional call to `LoadComInit` after `ComInit` loads membership seeds from a structured text file (tab-separated, with optional `node:value` syntax).

Sources: [snap-adv/hysgen.cpp:221-246](), [snap-adv/hysgen.cpp:172-219](), [snap-adv/hysgen.cpp:266-315]()

### Initialization Strategies

| Strategy | Method | Description |
|---|---|---|
| Uniform null | `UniformComInit` | Every node gets `InitNullS` membership in every community |
| Neighbor seeding | `NeighborComInit` | Nodes with locally minimum conductance seed one community each with their neighbors |
| Random perturbation | `RandomComPerturb` | Randomly overrides some memberships with `InitVal * Uniform(0,1)` |
| File-based | `LoadComInit` | Reads explicit memberships from a text file |

Sources: [snap-adv/hysgen.cpp:248-315]()

---

## MLE Gradient Ascent

`MLEGradAscent` is the main optimization routine.

**Signature:**
```
int THysgen::MLEGradAscent(
    const double& Thres,           // convergence threshold (avg of last 5 |ΔL|)
    const int& MaxIter,            // maximum total node-update steps
    const TStr PlotNm,             // filename prefix for likelihood plot (empty = off)
    const double StepSize,         // initial backtracking step size
    const double StepCtrlParam,    // Armijo control parameter (c₁)
    const double StepReductionRatio// backtracking reduction ratio (β)
)
```

```mermaid
flowchart TD
    START["MLEGradAscent()"]
    INIT["Compute initial Likelihood()\nBuild shuffled node index NIdxV"]
    OUTER["Outer loop: epochs until MaxIter"]
    SHUFFLE["Shuffle NIdxV"]
    INNER["For each node u in NIdxV"]
    GRAD["GradientForRow(u, GradUH)"]
    NORMCHECK["Norm2(GradUH) < 1e-4?\nSkip node"]
    NORM["NormalizeIfLarge(GradUH, GradAdjustedH)"]
    RMVWEAK["RmvWeakDirections(u, GradAdjustedH)\nRemove directions at bounds"]
    LINESEARCH["GetStepSizeByLineSearch(...)\nArmijo–Goldstein backtracking"]
    UPDATE["GetUpdatedNodP(SNew, u, GradAdjustedH, LearnRate)\nApply: AddNCom / DelNCom per CID"]
    CONV["Compute Likelihood()\nTrack last-5 avg |ΔL|"]
    STOP{"avg|ΔL| < Thres\nOR NegLikPermits == 0?"}
    DONE["Return iter count"]

    START --> INIT --> OUTER --> SHUFFLE --> INNER
    INNER --> GRAD --> NORMCHECK
    NORMCHECK -->|"Yes"| INNER
    NORMCHECK -->|"No"| NORM --> RMVWEAK --> LINESEARCH --> UPDATE --> INNER
    OUTER --> CONV --> STOP
    STOP -->|"Yes"| DONE
    STOP -->|"No"| OUTER
```

Sources: [snap-adv/hysgen.cpp:817-914]()

### Gradient Computation

`GradientForRow` computes `∂L/∂S_uc` for all communities `c` for a given node `u`. For each incident edge `e`:

- If `S_uc > 0`: uses the cached ratio `GetECom(EId, CId) / GetNCom(UId, CId)` to avoid recomputing the full product over edge members.
- If `S_uc == 0`: explicitly multiplies `GetNCom(n, CId)` over all other nodes in the edge.

The negative-edge contribution uses `PredictAllCEdgesS`, which uses a Taylor series expansion stored in `SumPrPsblEdgesPow_nVV` to sum over all possible edges that could involve node `u` in community `c`.

Sources: [snap-adv/hysgen.cpp:668-726]()

### Backtracking Line Search

`GetStepSizeByLineSearch` implements the **Armijo–Goldstein condition**:

1. Reduce initial step size until all new parameter values stay in `[MinVal, MaxVal]`.
2. Further reduce while `L(x + α·d) < L(x) + c₁ · α · ‖d‖²` (Armijo rule), up to `MaxIter` reductions.
3. Returns `0.0` if no acceptable step is found.

Sources: [snap-adv/hysgen.cpp:772-815]()

### Taylor Expansion for Non-edge Likelihood

The sum over all possible edges involving node `u` in community `c` (the "non-edge" penalty) is computed using a Taylor series expansion tracked in `SumPrPsblEdgesPow_nVV[c]`. Coefficients are updated incrementally when `S_uc` changes via `UpdatePrAllEdgesS`. The expansion truncates at `TayN` terms or when a term falls below `TayThresh`.

| Parameter | Field | Default |
|---|---|---|
| Min expansion terms | `MinTayN` | 10 |
| Max expansion terms | `TayN` | 50 |
| Term truncation threshold | `TayThresh` | 0.00001 |

Sources: [snap-adv/hysgen.cpp:395-512](), [snap-adv/hysgen.h:61-64]()

---

## Community Extraction

After `MLEGradAscent` converges, `GetCmtyVV` extracts communities by thresholding membership values:

```cpp
// Nodes with S[u][c] > Thres belong to community c
void THysgen::GetCmtyVV(TVec<TIntFltH>& CmtyVH, TVec<TIntV>& CmtyVV,
                        TVec<TFltV>& WckVV, const double Thres, const int MinSz)
```

Communities with fewer than `MinSz` members are omitted from the output. The default threshold when not specified is:

```
sqrt(2.0 * G->GetEdges() / G->GetNodes() / G->GetNodes())
```

Sources: [snap-adv/hysgen.cpp:728-770](), [snap-adv/hysgen.h:184-204]()

---

## Command-Line Application

The `hysgen_main` executable in `examples/hysgen/hysgen_main.cpp` wraps the full pipeline.

**Overall flow:**

```mermaid
flowchart LR
    INPUT["Input file\n(.hyperedges or .hgraph)"]
    LOAD["THysgenUtil::LoadEdgeList()\nor THGraph::Load()"]
    LABELS["Optional label file\n(-l: flag)"]
    INIT_OBJ["THysgen(G, RndSeed, InitComS, InitNulS)"]
    COMINIT["Optimizer.ComInit(OptComs, MinComSize, PerturbDensity)"]
    FILE_INIT["Optimizer.LoadComInit(InitComFNm)\n(optional, -ci: flag)"]
    DUMP_INIT["DumpCmtyVH(..._cmtyvv_init.txt)"]
    MLE["Optimizer.MLEGradAscent(...)"]
    EXTRACT["Optimizer.GetCmtyVV(..., Threshold, MinComSize)"]
    OUT1["DumpCmtyVH(..._cmty_SrtById_IdValues.txt)"]
    OUT2["DumpCmtyVH(..._cmty_SrtByVals_IdValues.txt)"]
    OUT3["DumpCmtyVH(..._cmty_SrtByVals_NameValues.txt)"]
    OUT4["DumpCmtyVV(..._cmty_SrtByName_Names.txt)"]

    INPUT --> LOAD --> INIT_OBJ
    LABELS --> INIT_OBJ
    INIT_OBJ --> COMINIT --> FILE_INIT --> DUMP_INIT --> MLE --> EXTRACT
    EXTRACT --> OUT1
    EXTRACT --> OUT2
    EXTRACT --> OUT3
    EXTRACT --> OUT4
```

Sources: [examples/hysgen/hysgen_main.cpp:1-86]()

### Command-Line Parameters

| Flag | Default | Description |
|---|---|---|
| `-i:` | `synthetic.hyperedges` | Input hyperedge list file |
| `-o:` | `./synthetic_res` | Output file prefix |
| `-c:` | `2` | Number of communities to detect |
| `-xi:` | `1000` | Max iterations (multiplied by node count internally) |
| `-ic:` | `0.1` | Initial membership value for seeded communities (`InitVal`) |
| `-in:` | `0.0` | Default background membership for all nodes (`InitNullS`) |
| `-rp:` | `0.0` | Fraction of memberships to randomly perturb |
| `-rw:` | `0.005` | L1 regularization coefficient (`RegCoef`) |
| `-sz:` | `1.0` | Initial step size for line search |
| `-sa:` | `1.0` | Armijo control parameter |
| `-sr:` | `0.5` | Step size reduction ratio |
| `-th:` | `max(0.01, RegCoef)` | Membership cutoff threshold for output |
| `-mc:` | `3` | Minimum community size in output |
| `-rs:` | `0` | Random seed |
| `-ci:` | _(empty)_ | Community initialization file |
| `-l:` | _(empty)_ | Node label file (ID → name mapping) |
| `-op:` | _(empty)_ | Output prefix for likelihood plot |

Sources: [examples/hysgen/hysgen_main.cpp:11-27](), [examples/hysgen/README.txt:22-41]()

---

## Input File Format

**Hyperedge list** (tab-separated, one hyperedge per line):

```
node_a  node_b  node_c
node_d  node_e
# comment lines are ignored
```

Each line defines one hyperedge. Node names are strings; they are interned into integer IDs by `THysgenUtil::LoadEdgeList` using a `TStrHash<TInt>`. Lines beginning with `#` are skipped.

Alternatively, a binary `.hgraph` file (serialized `THGraph`) can be loaded directly via `THGraph::Load(TFIn)`.

Sources: [snap-adv/hysgen.cpp:55-84]()

### Output Files

Four output files are written for each run:

| File suffix | Sort | Node label | Contents |
|---|---|---|---|
| `_cmtyvv_init.txt` | — | name | Memberships before optimization |
| `_cmty_SrtById_IdValues.txt` | Alphabetical | edge-list ID | Membership values |
| `_cmty_SrtByVals_IdValues.txt` | By value ↓ | edge-list ID | Membership values |
| `_cmty_SrtByVals_NameValues.txt` | By value ↓ | label name | Membership values |
| `_cmty_SrtByName_Names.txt` | Alphabetical | label name | Node names only |

Sources: [examples/hysgen/hysgen_main.cpp:71-79]()

---

## Example Usage

```bash
# Build
cd examples/hysgen
make all

# Detect 2 communities from the included synthetic hypergraph
./hysgen_main -i:./synthetic_data/synthetic.hyperedges \
              -o:./synthetic_res \
              -c:2 -th:0.1 -rs:1
```

The synthetic dataset in `examples/hysgen/synthetic_data/` contains a hypergraph of student gatherings. Ground-truth communities are in `ground_truth_comms.txt`.

Sources: [examples/hysgen/README.txt:44-50](), [examples/hysgen/synthetic_data/ground_truth_comms.txt:1-2]()

---

## Incremental Update Architecture

A key design choice is that all cached probabilities are updated **incrementally** whenever a single membership value changes, avoiding full recomputation after each gradient step.

```mermaid
flowchart TD
    CHANGE["AddNCom(UId, CID, Val)\nor DelNCom(UID, CID)"]
    UPS["UpdatePrAllEdgesS(UID, CID, Val)\nUpdate SumPrPsblEdgesPow_nVV[CID]"]
    UPE["UpdateUEdgesProb(UId, CId, SUNew)\nFor each edge e incident to UId:\n  recompute ProbEdgCommHH[e][CId]"]
    UPN["UpdateProbNotEdgH(EId, PrECNew, PrECOld)\nUpdate ProbNotEdgH[EId] and ProbEdgH[EId]"]
    PREC["GetPrEPrecision(ECH, AuxDPEdgVV, PrENoise)\nDP inclusion-exclusion fallback\nwhen ProbNotEdgH → 0"]

    CHANGE --> UPS
    CHANGE --> UPE --> UPN
    UPN --> PREC
```

Sources: [snap-adv/hysgen.cpp:365-393](), [snap-adv/hysgen.cpp:424-457](), [snap-adv/hysgen.cpp:549-577](), [snap-adv/hysgen.h:241-255]()

---

# Page: Foundation Libraries (glib-core)

# Foundation Libraries (glib-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SnapExamples-VS10.sln](examples/SnapExamples-VS10.sln)
- [examples/cascadegen/stdafx.cpp](examples/cascadegen/stdafx.cpp)
- [examples/cascadegen/stdafx.h](examples/cascadegen/stdafx.h)
- [examples/cascadegen/targetver.h](examples/cascadegen/targetver.h)
- [examples/coda/coda.vcxproj](examples/coda/coda.vcxproj)
- [examples/flows/Makefile.ex](examples/flows/Makefile.ex)
- [examples/flows/ReadMe.txt](examples/flows/ReadMe.txt)
- [examples/flows/flows.cpp](examples/flows/flows.cpp)
- [examples/flows/small_sample.txt](examples/flows/small_sample.txt)
- [examples/infopath/infopath.vcxproj](examples/infopath/infopath.vcxproj)
- [examples/testgraph/testgraph.vcxproj](examples/testgraph/testgraph.vcxproj)
- [glib-adv/dmoz.cpp](glib-adv/dmoz.cpp)
- [glib-core/base.cpp](glib-core/base.cpp)
- [glib-core/base.h](glib-core/base.h)
- [glib-core/bd.cpp](glib-core/bd.cpp)
- [glib-core/doc/ds.h.txt](glib-core/doc/ds.h.txt)
- [glib-core/dt.cpp](glib-core/dt.cpp)
- [glib-core/dt.h](glib-core/dt.h)
- [glib-core/gnuplot.cpp](glib-core/gnuplot.cpp)
- [glib-core/gnuplot.h](glib-core/gnuplot.h)
- [glib-core/hashmp.h](glib-core/hashmp.h)
- [glib-core/http.h](glib-core/http.h)
- [glib-core/json.cpp](glib-core/json.cpp)
- [glib-core/json.h](glib-core/json.h)
- [glib-core/os.cpp](glib-core/os.cpp)
- [glib-core/os.h](glib-core/os.h)
- [glib-core/ssmp.cpp](glib-core/ssmp.cpp)
- [glib-core/ssmp.h](glib-core/ssmp.h)
- [glib-core/tm.cpp](glib-core/tm.cpp)
- [glib-core/tm.h](glib-core/tm.h)
- [glib-core/unicode.cpp](glib-core/unicode.cpp)
- [glib-core/unicode.h](glib-core/unicode.h)
- [glib-core/unicodestring.cpp](glib-core/unicodestring.cpp)
- [glib-core/url.cpp](glib-core/url.cpp)
- [glib-core/url.h](glib-core/url.h)
- [glib-core/ut.h](glib-core/ut.h)
- [glib-core/xmath.cpp](glib-core/xmath.cpp)
- [glib-core/xmath.h](glib-core/xmath.h)
- [glib-core/zipfl.cpp](glib-core/zipfl.cpp)
- [glib-core/zipfl.h](glib-core/zipfl.h)
- [snap-adv/cascdynetinf.cpp](snap-adv/cascdynetinf.cpp)
- [snap-adv/mag.cpp](snap-adv/mag.cpp)
- [snap-core/alg.h](snap-core/alg.h)
- [snap-core/bignet.h](snap-core/bignet.h)
- [snap-core/doc/flow.cpp.txt](snap-core/doc/flow.cpp.txt)
- [snap-core/doc/flow.h.txt](snap-core/doc/flow.h.txt)
- [snap-core/doc/ghash.h.txt](snap-core/doc/ghash.h.txt)
- [snap-core/doc/util.h.txt](snap-core/doc/util.h.txt)
- [snap-core/flow.cpp](snap-core/flow.cpp)
- [snap-core/flow.h](snap-core/flow.h)
- [snap-core/ghash.cpp](snap-core/ghash.cpp)
- [snap-core/ghash.h](snap-core/ghash.h)
- [snap-core/util.cpp](snap-core/util.cpp)
- [snap-core/util.h](snap-core/util.h)
- [test/flow/small_sample.txt](test/flow/small_sample.txt)
- [test/test-alg.cpp](test/test-alg.cpp)
- [test/test-flow.cpp](test/test-flow.cpp)
- [tutorials/demo-TSsParser.cpp](tutorials/demo-TSsParser.cpp)
- [tutorials/demo-alg.cpp](tutorials/demo-alg.cpp)
- [tutorials/parser/TestData.zip](tutorials/parser/TestData.zip)

</details>



## Purpose and Scope

`glib-core` is the foundational utility layer that all other SNAP subsystems build upon. It provides primitive types, containers, I/O streams, mathematical utilities, time handling, string processing, compression support, and plotting capabilities. No component of `snap-core`, `snap-adv`, or `snap-exp` compiles without it.

This page is an overview of the modules in `glib-core`. For detailed documentation on each area:
- Data structures (vectors, hash maps): see [Core Data Structures](#9.1)
- String and memory primitives: see [Strings, Memory, and Random Numbers](#9.2)
- Math and statistics: see [Mathematical and Statistical Utilities](#9.3)
- File I/O, parsing, and compression: see [File I/O, Parsing, and Compression](#9.4)
- Gnuplot integration: see [Plotting with Gnuplot](#9.5)
- Time, Unicode, OS, and JSON: see [System Utilities: Time, Unicode, OS, and JSON](#9.6)
- Linear algebra: see [Linear Algebra](#9.7)

---

## Role in the Repository

All SNAP layers include `glib-core/base.h`, which is the single umbrella header. It transitively brings in every `glib-core` module via a fixed, ordered set of `#include` directives.

**Dependency diagram: glib-core's place in SNAP**

```mermaid
graph TD
  A["snap-adv / snap-exp"] --> B["snap-core"]
  B --> C["glib-core/base.h"]
  C --> D["bd.h (assertions, base defs)"]
  C --> E["fl.h (TSIn / TSOut streams)"]
  C --> F["dt.h (TStr, TChA, TMem, TRnd)"]
  C --> G["ds.h (TVec, TVecPool)"]
  C --> H["hash.h / hashmp.h (THash, THashMP)"]
  C --> I["xmath.h (TMath, TSpecFunc)"]
  C --> J["tm.h (TSecTm, TTm)"]
  C --> K["ss.h / ssmp.h (TSsParser)"]
  C --> L["zipfl.h (TZipIn, TZipOut)"]
  C --> M["unicode.h (TUniCodec)"]
  C --> N["json.h (TJsonVal)"]
  C --> O["os.h (TSysProc, TSysTm)"]
  C --> P["gnuplot.h (TGnuPlot)"]
```

Sources: [glib-core/base.h:1-218]()

---

## Module Summary

The table below maps each source file to the classes it defines and a brief description of its role.

| Header | Key Classes / Functions | Role |
|---|---|---|
| `bd.h` / `bd.cpp` | `Assert`, `IAssert`, `EAssert`, `ExeStop`, `TOnExeStop` | Platform detection macros, assertion macros, error logging |
| `fl.h` | `TSIn`, `TSOut`, `TFIn`, `TFOut`, `TMIn`, `TMOut` | Abstract byte-stream I/O interfaces; file and memory stream implementations |
| `dt.h` / `dt.cpp` | `TRnd`, `TMem`, `TChA`, `TStr`, `TRStr`, `TStrPool`, `TStrPool64`, `TNum<>` | Core data types: RNG, raw buffers, mutable char array, ref-counted string, string pool |
| `ds.h` | `TVec<>`, `TVecPool<>` | Dynamic array (vector) and pooled vector allocator |
| `hash.h` | `THash<>`, `THashSet<>` | Open-addressing hash map and hash set |
| `hashmp.h` | `THashMP<>` | Thread-safe (GCC atomic) hash map |
| `xmath.h` / `xmath.cpp` | `TMath`, `TSpecFunc`, `TMom`, `TCorr`, `TStatTest`, `TLinReg`, `TSvd`, `THist` | Math constants, special functions (Gamma, Beta), statistical moments, regression |
| `tm.h` / `tm.cpp` | `TSecTm`, `TTm`, `TTmInfo`, `TTmProfiler`, `TJulianDate` | Unix-epoch second timestamps, structured time, profiling timers |
| `ss.h` | `TSsParser` | Delimited-file (CSV/TSV/whitespace) line parser |
| `ssmp.h` | `TSsParserMP` | Parallel multi-threaded variant of `TSsParser` |
| `zipfl.h` / `zipfl.cpp` | `TZipIn`, `TZipOut` | Compressed file streams via external 7-Zip process |
| `unicode.h` | `TUniCodec` | UTF-8 and UTF-16 encoder/decoder |
| `json.h` / `json.cpp` | `TJsonVal` | JSON value tree: parse, navigate, and serialise JSON |
| `os.h` / `os.cpp` | `TSysProc`, `TSysTm` | Process control, sleep, performance timer ticks |
| `gnuplot.h` / `gnuplot.cpp` | `TGnuPlot`, `TGUtil` | Generate gnuplot scripts, produce PNG/EPS output, data transformations |
| `linalg.h` | `TFltVV`, `TLinAlg`, `TFullMatrix` | Dense matrix ops, sparse vector ops, SVD |

Sources: [glib-core/base.h:179-218](), [glib-core/dt.h:1-900](), [glib-core/gnuplot.h:1-201](), [glib-core/zipfl.h:1-100](), [glib-core/tm.h:1-300](), [glib-core/xmath.h:1-50](), [glib-core/hashmp.h:1-50]()

---

## Key Class Map

**Diagram: Natural language concepts → glib-core class names**

```mermaid
graph LR
  RNG["Random number generation"] --> TRnd["TRnd (dt.h)"]
  RawBuffer["Raw byte buffer"] --> TMem["TMem (dt.h)"]
  MutableStr["Mutable C-string"] --> TChA["TChA (dt.h)"]
  ImmutableStr["Ref-counted string"] --> TStr["TStr (dt.h)"]
  StringPool["String intern pool"] --> TStrPool["TStrPool / TStrPool64 (dt.h)"]
  DynamicArray["Dynamic array"] --> TVec["TVec<TVal,TSizeTy> (ds.h)"]
  HashMap["Hash map"] --> THash["THash<TKey,TDat> (hash.h)"]
  ParallelMap["Thread-safe hash map"] --> THashMP["THashMP<TKey,TDat> (hashmp.h)"]
  FileRead["File input stream"] --> TFIn["TFIn (fl.h)"]
  FileWrite["File output stream"] --> TFOut["TFOut (fl.h)"]
  MemRead["Memory input stream"] --> TMIn["TMIn (fl.h)"]
  CompressedRead["Compressed file read"] --> TZipIn["TZipIn (zipfl.h)"]
  CompressedWrite["Compressed file write"] --> TZipOut["TZipOut (zipfl.h)"]
  CSVParse["Delimited file parsing"] --> TSsParser["TSsParser (ss.h)"]
  Timestamp["Unix timestamp"] --> TSecTm["TSecTm (tm.h)"]
  StructuredTime["Structured date/time"] --> TTm["TTm (tm.h)"]
  MathConst["Math constants"] --> TMath["TMath (xmath.h)"]
  SpecFuncs["Gamma/Beta/etc."] --> TSpecFunc["TSpecFunc (xmath.h)"]
  Statistics["Statistical moments"] --> TMom["TMom (xmath.h)"]
  Plotting["Chart generation"] --> TGnuPlot["TGnuPlot (gnuplot.h)"]
  DataXform["CDF/CCDF/PDF/bins"] --> TGUtil["TGUtil (snap-core/util.h)"]
  UTF["UTF-8/UTF-16 codec"] --> TUniCodec["TUniCodec (unicode.h)"]
  JSON["JSON parsing"] --> TJsonVal["TJsonVal (json.h)"]
  OSProcess["OS process/timing"] --> TSysProc["TSysProc / TSysTm (os.h)"]
```

Sources: [glib-core/dt.h:1-900](), [glib-core/gnuplot.h:1-60](), [glib-core/zipfl.h:1-65](), [glib-core/tm.h:1-100](), [glib-core/xmath.h:1-50](), [glib-core/hashmp.h:1-50]()

---

## Module Detail Summaries

### Assertions and Platform Detection (`bd.h`, `bd.cpp`)

`bd.h` is included first by every other module. It defines:
- Platform macros: `GLib_WIN`, `GLib_UNIX`, `GLib_LINUX`, `GLib_MACOSX`, `GLib_32Bit`, `GLib_64Bit`
- OpenMP detection: defines `USE_OPENMP` and `GCC_ATOMIC` when appropriate
- Assertion macros: `Assert`, `IAssert`, `EAssert`, `IAssertR`, `EAssertR`, `Fail`
- `ExeStop()` — prints an error message (and optionally logs to a `.Err` file) then calls `abort()` or `exit(1)`. On builds with `SW_NOABORT` (e.g. Snap.py), it throws `TExcept` instead.

Sources: [glib-core/base.h:6-47](), [glib-core/bd.cpp:86-141]()

---

### String and Memory Primitives (`dt.h`, `dt.cpp`)

Four classes cover most string/buffer needs:

| Class | Description |
|---|---|
| `TChA` | Mutable, null-terminated char array. `operator+=` appends; `Clr()` resets without freeing. |
| `TStr` | Immutable ref-counted string backed by `TRStr`. Copy is O(1). Supports `GetInt()`, `GetFlt()`, `Fmt()`, split/search, path manipulation. |
| `TMem` | Growable raw byte buffer with `AddBf()`, `GetSIn()` for in-place stream reading. |
| `TStrPool` | Contiguous arena allocator for C-strings; returns `uint` offsets. `TStrPool64` extends to 64-bit offsets. |

`TRnd` is also defined in `dt.h` and provides the random number generator used throughout the library. It implements a Park-Miller multiplicative LCG with distributions including uniform, normal (`GetNrmDev`), exponential (`GetExpDev`), Gamma, Poisson, Binomial, power-law (`GetPowerDev`), Rayleigh, and Weibull.

Sources: [glib-core/dt.h:10-73](), [glib-core/dt.h:77-154](), [glib-core/dt.h:200-318](), [glib-core/dt.h:407-696](), [glib-core/dt.cpp:1-222]()

---

### I/O Streams (`fl.h`)

All I/O in SNAP passes through abstract base classes `TSIn` (input) and `TSOut` (output). Concrete implementations:

| Class | Description |
|---|---|
| `TFIn` | Buffered file input |
| `TFOut` | Buffered file output |
| `TMIn` / `TMemIn` | Read from a `TMem` buffer |
| `TMOut` / `TMemOut` | Write to a `TMem` buffer |
| `TChAIn` | Read from a `TChA` |
| `TStrIn` | Read from a `TStr` |

Objects that support binary serialisation implement `Save(TSOut&)` and a `TSIn&`-taking constructor. This pattern is used by nearly every class in both `glib-core` and `snap-core`.

Sources: [glib-core/dt.h:157-198](), [glib-core/dt.h:320-342]()

---

### Containers (`ds.h`, `hash.h`, `hashmp.h`)

`TVec<TVal, TSizeTy>` is the primary dynamic array. It supports:
- Sorting (`Sort`, `SortCmp`), binary search (`SearchBin`), and shuffle
- Shared-memory loading (`LoadShM`)
- Pool-allocated variant `TVecPool` for bulk allocation of vectors

`THash<TKey, TDat, THashFunc>` is an open-addressing hash map using two hash codes for probing. Keys must implement `GetPrimHashCd()` and `GetSecHashCd()`.

`THashMP<TKey, TDat>` (defined in `hashmp.h`) is a GCC-atomic-based concurrent variant enabled only when `GCC_ATOMIC` is defined (i.e., on Linux/Mac with OpenMP). It uses segment locking for thread safety.

Sources: [glib-core/hashmp.h:1-50](), [glib-core/doc/ds.h.txt:1-50]()

---

### Mathematics (`xmath.h`, `xmath.cpp`)

| Class | Key Members |
|---|---|
| `TMath` | `Pi`, `E`, `LogOf2`; `Sqr`, `Mx`, `Mn`, `Sign`, `IsNan` |
| `TSpecFunc` | `Gamma`, `LnGamma`, `Beta`, `BetaI`, `ErF`, `ErFc`, `NormCdf`, `GammaCdf`, `PowerFit`, `LinearFit`, `LogFit`, `ExpFit` |
| `TMom` | Statistical moments: mean, variance, median, percentiles |
| `TCorr` | Pearson and Spearman correlation |
| `TStatTest` | Chi-square, T-test, Kolmogorov-Smirnov |
| `TLinReg` | Ordinary least-squares linear regression |
| `TSvd` | Singular value decomposition |
| `THist` | Fixed-bin and automatic histograms |

Sources: [glib-core/xmath.h:1-50](), [glib-core/xmath.cpp:1-50]()

---

### File Parsing (`ss.h`, `ssmp.h`)

`TSsParser` reads delimited text files line by line, splitting each line into fields. It supports whitespace (`ssfWhiteSep`), tab (`ssfTabSep`), comma (`ssfCommaSep`), and custom separators. Fields are accessed by index via `GetFld(int)`, with helpers `GetInt(int, int&)` and `GetFlt(int, double&)`.

`TSsParserMP` provides the same API but reads the file in parallel chunks using OpenMP, suitable for large files where single-threaded parsing is the bottleneck.

Sources: [glib-core/base.h:209-210]()

---

### Compressed File I/O (`zipfl.h`, `zipfl.cpp`)

`TZipIn` and `TZipOut` are `TSIn`/`TSOut` implementations that transparently decompress or compress via an external `7za` process piped to/from the stream. Supported extensions: `.gz`, `.7z`, `.rar`, `.zip`, `.cab`, `.arj`, `.bz2`.

The path to the 7-Zip executable is set via the static member `TZipIn::SevenZipPath` (defaults vary by platform: `/usr/bin` on Linux, `/usr/local/bin` on macOS, `C:\7Zip` on Windows).

`TZipIn::NewIfZip(FNm)` returns a `TZipIn` if the extension is a known archive format, or a plain `TFIn` otherwise — making it easy to write format-agnostic loading code.

Sources: [glib-core/zipfl.h:1-100](), [glib-core/zipfl.cpp:1-100]()

---

### Time Utilities (`tm.h`, `tm.cpp`)

| Class | Description |
|---|---|
| `TSecTm` | 32-bit seconds since Unix epoch (timezone-naive). Supports arithmetic, comparison, and formatting. |
| `TTm` | Structured date/time with year, month, day, hour, minute, second, millisecond fields. |
| `TTmInfo` | Static name tables for months and days-of-week in English and Slovenian. |
| `TTmUnit` | Enum for time-bucket granularities: `tmu1Sec` through `tmuYear`. |
| `TTmProfiler` | Named stopwatch for benchmarking code sections. |
| `TJulianDate` | Julian Day Number conversions. |

Sources: [glib-core/tm.h:1-200](), [glib-core/tm.cpp:1-50]()

---

### Unicode (`unicode.h`)

`TUniCodec` encodes and decodes UTF-8 and UTF-16 (LE/BE) byte sequences to/from vectors of Unicode code points (`TIntV`). Error handling is configurable via `TUnicodeErrorHandling`: `uehIgnore`, `uehThrow`, `uehReplace`, or `uehAbort`. The class is strict-mode configurable and handles BOM detection in UTF-16.

Sources: [glib-core/unicode.h:1-80]()

---

### JSON (`json.h`, `json.cpp`)

`TJsonVal` represents a JSON value as a tagged union: `jvtNull`, `jvtBool`, `jvtNum`, `jvtStr`, `jvtArr`, `jvtObj`. It supports:
- Parsing from a `TStr` via `TJsonVal::GetValFromStr()`
- Navigation: `GetArrVal(int)`, `GetObjKey(TStr)`, `IsObjKey(TStr)`
- Serialisation back to `TStr` via `TJsonVal::GetStrFromVal()`

Sources: [glib-core/json.cpp:1-50]()

---

### OS Utilities (`os.h`, `os.cpp`)

| Class | Description |
|---|---|
| `TSysProc` | `Sleep(MSecs)`, `GetExeFNm()`, `SetLowPriority()`, `ExeProc()` — cross-platform process control |
| `TSysTm` | `GetCurUniMSec()`, `GetPerfTimerTicks()` — high-resolution wall-clock timers used for RNG seeding and profiling |

Sources: [glib-core/os.cpp:1-50]()

---

### Plotting (`gnuplot.h`, `gnuplot.cpp`)

`TGnuPlot` wraps the gnuplot executable. The typical workflow:

1. Construct with file name stem: `TGnuPlot GP("output", "My Plot")`
2. Add data series: `GP.AddPlot(XYValV, gpwLinesPoints, "Series 1")`
3. Add curve fits: `GP.AddLinFit(seriesId)`, `GP.AddPwrFit(seriesId)`, `GP.AddLogFit(seriesId)`
4. Export: `GP.SavePng()` or `GP.SaveEps()`

Supported series types (`TGpSeriesTy`): `gpwLines`, `gpwPoints`, `gpwLinesPoints`, `gpwImpulses`, `gpwDots`, `gpwSteps`, `gpwBoxes`, `gpwErrBars`, `gpwFilledCurves`.

Scale types (`TGpScaleTy`): `gpsAuto`, `gpsLog`, `gpsLog10XY`, etc.

`TGUtil` (defined in `snap-core/util.h` but conceptually paired with plotting) provides `GetCdf`, `GetCCdf`, `GetPdf`, `Normalize`, and `MakeExpBins` for transforming data before plotting.

Sources: [glib-core/gnuplot.h:1-201](), [glib-core/gnuplot.cpp:1-200](), [snap-core/util.h:1-30]()

---

## Internal Include Order

`glib-core/base.h` includes its modules in a specific dependency order that must not be violated:

```mermaid
graph TD
  bd["bd.h"] --> fl["fl.h"]
  fl --> dt["dt.h"]
  dt --> ut["ut.h"]
  ut --> ds["ds.h"]
  ds --> bits["bits.h"]
  bits --> hash["hash.h"]
  hash --> hashmp["hashmp.h"]
  hashmp --> xml["xml.h"]
  xml --> xmath["xmath.h"]
  xmath --> xmlser["xmlser.h"]
  xmlser --> unicode["unicode.h"]
  unicode --> unicodestring["unicodestring.h"]
  unicodestring --> tm["tm.h"]
  tm --> shash["shash.h"]
  shash --> os["os.h"]
  os --> env["env.h"]
  env --> ss["ss.h"]
  ss --> ssmp["ssmp.h"]
  ssmp --> json["json.h"]
  json --> zipfl["zipfl.h"]
```

Sources: [glib-core/base.h:179-218]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SnapExamples-VS10.sln](examples/SnapExamples-VS10.sln)
- [examples/cascadegen/stdafx.cpp](examples/cascadegen/stdafx.cpp)
- [examples/cascadegen/stdafx.h](examples/cascadegen/stdafx.h)
- [examples/cascadegen/targetver.h](examples/cascadegen/targetver.h)
- [examples/coda/coda.vcxproj](examples/coda/coda.vcxproj)
- [examples/infopath/infopath.vcxproj](examples/infopath/infopath.vcxproj)
- [glib-core/base.cpp](glib-core/base.cpp)
- [glib-core/base.h](glib-core/base.h)
- [glib-core/doc/ds.h.txt](glib-core/doc/ds.h.txt)
- [glib-core/hashmp.h](glib-core/hashmp.h)
- [snap-adv/cascdynetinf.cpp](snap-adv/cascdynetinf.cpp)
- [snap-adv/mag.cpp](snap-adv/mag.cpp)
- [snap-core/doc/ghash.h.txt](snap-core/doc/ghash.h.txt)
- [snap-core/ghash.cpp](snap-core/ghash.cpp)
- [snap-core/ghash.h](snap-core/ghash.h)

</details>



## Purpose and Scope

This page covers the fundamental container types defined in `glib-core/ds.h`, `glib-core/hash.h`, and `glib-core/hashmp.h`: the dynamic array (`TVec`), the vector pool (`TVecPool`), the hash table (`THash`), and the thread-safe hash table (`THashMP`). These containers form the substrate of every other SNAP subsystem — graph adjacency lists, algorithm state, attribute storage, and I/O buffers are all built on top of them.

For string types (`TStr`, `TChA`) and memory buffers (`TMem`) that complement these containers, see [Strings, Memory, and Random Numbers](#9.2). For dense and sparse matrix containers, see [Linear Algebra](#9.7).

---

## Container Overview

**Primary container types and their source files:**

| Class | Header | Purpose |
|---|---|---|
| `TVec<TVal, TSizeTy>` | `glib-core/ds.h` | Generic dynamic array |
| `TVecPool<TVal, TSizeTy>` | `glib-core/ds.h` | Pool allocator for many small fixed-length vectors |
| `THash<TKey, TDat, THashFunc>` | `glib-core/hash.h` | Generic open-addressing hash table |
| `THashMP<TKey, TDat, THashFunc>` | `glib-core/hashmp.h` | Thread-safe hash table (GCC atomic, no resize) |

All four are pulled into the global SNAP namespace via `glib-core/base.h`.

**Container dependency diagram:**

```mermaid
graph TD
    A["glib-core/base.h"] --> B["glib-core/ds.h\n(TVec, TVecPool)"]
    A --> C["glib-core/hash.h\n(THash, THashSet)"]
    A --> D["glib-core/hashmp.h\n(THashMP)"]
    B --> E["snap-core graph types\n(TUNGraph, TNGraph, TNEANet, ...)"]
    C --> E
    D --> F["snap-core MP graph types\n(TNGraphMP, TNEANetMP)"]
    B --> C
    B --> D
```

Sources: [glib-core/base.h:183-187]()

---

## `TVec` — Dynamic Array

**Defined in:** `glib-core/ds.h`

`TVec<TVal, TSizeTy>` is SNAP's primary sequence container. It maintains a contiguous dynamically allocated array with a *length* (number of elements currently stored) and a *capacity* (allocated memory). Capacity grows at logarithmically spaced intervals so individual `Add` calls are O(1) amortized.

### Size Type Selection

The `TSizeTy` template parameter controls the maximum storable length:

| `TSizeTy` | Max elements |
|---|---|
| `int` (default) | ~2 billion (2³¹) |
| `int64` | ~2⁶¹ |

Use `int64` only when a single vector must exceed 2 billion elements.

### Memory Ownership Modes

`TVec` supports three memory ownership modes:

| Mode | How to enter | Behavior |
|---|---|---|
| Owned | Default construction or `Gen()` | Vector allocates and frees its own memory |
| External | `GenExt(Vals, MxVals, ValT)` | Wraps caller-owned memory; no deallocation |
| Shared memory | `LoadShM(SIn)` | Maps buffer directly; no copy, no modification |

- `IsExt()` returns `true` when the vector does not own its buffer.
- Shared-memory vectors disallow in-place editing, copying, or truncation.

Sources: [glib-core/doc/ds.h.txt:1-29]()

### Key Method Groups

**Concept-to-method mapping for `TVec`:**

```mermaid
flowchart LR
    subgraph "Insertion"
        A1["Add(Val)"]
        A2["AddSorted(Val, Asc)"]
        A3["AddMerged(Val)"]
        A4["AddUnique(Val)"]
        A5["AddMP(Val)"]
    end
    subgraph "Search"
        B1["SearchBin(Val)"]
        B2["SearchBinLeft(Val)"]
        B3["SearchForw(Val, BValN)"]
        B4["SearchBack(Val)"]
        B5["IsIn(Val, ValN)"]
        B6["IsInBin(Val)"]
    end
    subgraph "Sort"
        C1["Sort(Asc)"]
        C2["ISort(MnLValN, MxLValN, Asc)"]
        C3["BSort(MnLValN, MxLValN, Asc)"]
        C4["NextPerm()"]
        C5["PrevPerm()"]
    end
    subgraph "Memory"
        D1["Clr(DoDel, NoDelLim)"]
        D2["Trunc(_Vals)"]
        D3["MoveFrom(Vec)"]
        D4["Pack()"]
        D5["LoadShM(SIn)"]
    end
    subgraph "Set ops"
        E1["Diff(ValV)"]
        E2["Diff1(ValV, DstValV)"]
    end
```

Sources: [glib-core/doc/ds.h.txt:58-210]()

### Thread-Safe Operations

Two methods support concurrent insertion into a pre-allocated vector without locks:

- `AddMP(Val)` — atomically appends to a pre-allocated slot; **does not resize**.
- `MoveLastMP(Val, MxVals)` — similar; caller is responsible for pre-sizing via `Gen(MxVals)`.

Both methods assume the required capacity has already been reserved. They are used in the OpenMP graph construction paths (e.g., `TNGraphMP`).

Sources: [glib-core/doc/ds.h.txt:70-76]()

### Common `TVec` Instantiation Aliases

These aliases are used pervasively throughout SNAP:

| Alias | Expansion |
|---|---|
| `TIntV` | `TVec<TInt>` |
| `TFltV` | `TVec<TFlt>` |
| `TStrV` | `TVec<TStr>` |
| `TIntPrV` | `TVec<TPair<TInt,TInt>>` |
| `TIntFltKdV` | `TVec<TKeyDat<TInt,TFlt>>` |
| `TFltVV` | `TVVec<TFlt>` (2-D variant) |

---

## `TVecPool` — Vector Pool

**Defined in:** `glib-core/ds.h`

`TVecPool<TVal, TSizeTy>` stores a large number of small vectors in a single contiguous backing array. Each vector is identified by a consecutive integer ID in the range `[0, GetVecs())`.

### Constraints

- Up to **2 billion vectors**, each with up to **2 billion elements**.
- Once a vector is added, its **length is fixed** — element values can be modified, but `AddEmptyV` is the only way to change the pool's structure.
- `GetV(VId)` returns a `TVec` view with no data copy; edits are reflected in the pool.

### Constructor Parameters

| Parameter | Meaning |
|---|---|
| `ExpectVals` | Total expected element count (pre-allocates backing memory) |
| `_GrowBy` | Number of extra elements to allocate on each expansion |
| `_FastCopy` | If `true`, use `memcpy` instead of assignment operator |
| `_EmptyVal` | Default value for uninitialized elements |

### Key Methods

| Method | Description |
|---|---|
| `AddEmptyV(Vals)` | Adds a new vector of length `Vals`; returns its ID |
| `GetV(VId)` | Returns a `TVec` view of vector `VId` (no copy) |
| `CompactPool()` | Compacts backing store; empty space remains at end |
| `ShuffleAll(Rnd)` | Shuffles **all elements** ignoring vector boundaries |
| `Clr(DoDel)` | Frees or resets the pool |

Sources: [glib-core/doc/ds.h.txt:178-209]()

---

## `THash` — Hash Table

**Defined in:** `glib-core/hash.h`

`THash<TKey, TDat, THashFunc>` is a generic hash table that maps keys to data values. Every inserted key is assigned a stable integer **KeyId** that persists until the table is defragmented.

### Internal Design

- Uses separate port and key-data vectors (chained hashing).
- Deleted entries leave tombstone slots; `Defrag()` compacts them.
- `IsAutoSize()` controls automatic resizing on insertion.
- `GetMxKeyIds()` returns the total number of slots (including deleted ones).

### Key Concepts: `Key`, `KeyId`, and `Dat`

```mermaid
flowchart LR
    K["Key\n(e.g. TInt, TStr)"] -->|"AddKey(Key)"| KID["KeyId\n(stable int index)"]
    KID -->|"operator[](KeyId)"| D["Dat\n(associated value)"]
    K -->|"GetKeyId(Key)"| KID
    KID -->|"GetKey(KeyId)"| K
    K -->|"AddDat(Key)"| D
    K -->|"GetDat(Key)"| D
```

### API Reference

| Method | Return | Description |
|---|---|---|
| `AddKey(Key)` | `int` | Insert key; returns KeyId (existing or new) |
| `AddDat(Key)` | `TDat&` | Insert key and return reference to its data |
| `AddDat(Key, Dat)` | `TDat&` | Insert key and set data value |
| `GetKeyId(Key)` | `int` | Lookup KeyId; returns `-1` if absent |
| `GetKey(KeyId)` | `const TKey&` | Retrieve key by KeyId |
| `GetDat(Key)` | `TDat&` | Retrieve data by key |
| `operator[](KeyId)` | `TDat&` | Retrieve data by KeyId |
| `IsKey(Key)` | `bool` | Test key existence |
| `IsKeyId(KeyId)` | `bool` | Test whether a KeyId is valid |
| `Len()` | `int` | Number of stored key-value pairs |
| `Empty()` | `bool` | True when `Len() == 0` |
| `Clr(DoDel, NoDelLim)` | `void` | Clear entries (optionally free memory) |
| `Defrag()` | `void` | Compact deleted slots |
| `Pack()` | `void` | Shrink backing vectors to fit |
| `SortByKey(Asc)` | `void` | Sort internal storage by key |
| `SortByDat(Asc)` | `void` | Sort internal storage by data |

### Iteration Patterns

Two iteration styles are supported:

**Iterator-style:**
```
for (THash<K,D>::TIter I = H.BegI(); I != H.EndI(); I++) {
    K key = I.GetKey();
    D dat = I.GetDat();
}
```

**Index-style (for-loop with FNextKeyId):**
```
for (int KeyId = H.FFirstKeyId(); H.FNextKeyId(KeyId); ) {
    K key = H.GetKey(KeyId);
    D dat = H[KeyId];
}
```

Both patterns skip over deleted slots automatically.

### Common `THash` Instantiation Aliases

| Alias | Expansion |
|---|---|
| `TIntH` | `THash<TInt, TInt>` |
| `TStrH` | `THash<TStr, TInt>` |
| `TIntStrH` | `THash<TInt, TStr>` |
| `TIntFltH` | `THash<TInt, TFlt>` |
| `TStrIntH` | `THash<TStr, TInt>` |

Sources: [snap-core/ghash.h:63-196](), [snap-adv/cascdynetinf.cpp:281-298]()

---

## `THashMP` — Thread-Safe Hash Table

**Defined in:** `glib-core/hashmp.h`

`THashMP<TKey, TDat, THashFunc>` is a variant of `THash` for concurrent insertion under OpenMP. It is only compiled when `GCC_ATOMIC` is defined, which requires GCC with `__sync_*` atomic primitives (enabled automatically with OpenMP on Linux).

Sources: [glib-core/hashmp.h:1-10]()

### Internal Design

Unlike `THash`, `THashMP` uses a flat open-addressing table:

```mermaid
classDiagram
    class "THashMP" {
        +TVec~THashMPKeyDat~ Table
        +TInt NumVals
        +Gen(ExpectVals)
        +AddKey(Key) int
        +AddKey1(Key, Found) int
        +AddKey11(BegTableN, Key, Found) int
        +AddKey12(BegTableN, Key, Found) int
        +AddKey13(BegTableN, Key) int
        +GetKeyId(Key) int
        +GetDat(Key) TDat
        +IsKey(Key) bool
        +Len() int
        +Clr(DoDel)
    }
    class "THashMPKeyDat" {
        +TInt HashCd
        +TKey Key
        +TDat Dat
    }
    "THashMP" --> "THashMPKeyDat" : "Table entries"
```

Sources: [glib-core/hashmp.h:11-36](), [glib-core/hashmp.h:80-109]()

### `HashCd` Slot States

The `HashCd` field in each `THashMPKeyDat` encodes slot state:

| `HashCd` value | Meaning |
|---|---|
| `-1` | Empty slot |
| `1` | Claimed, key not yet written (transitional, used by `AddKey12`) |
| `2` | Occupied, key valid (used by `AddKey12`) |
| `>= 0` | Occupied, secondary hash value (used by `AddKey`) |

Slots are claimed via `__sync_bool_compare_and_swap(&Table[TableN].HashCd.Val, -1, HashCd)`.

Sources: [glib-core/hashmp.h:258-274](), [glib-core/hashmp.h:307-355]()

### `AddKey` Variants

| Method | Thread-safe | Checks existing | Notes |
|---|---|---|---|
| `AddKey(Key)` | Yes | No | Basic CAS insertion |
| `AddKey1(Key, Found)` | No | Yes | Single-threaded; sets `Found` flag |
| `AddKey11(BegTableN, Key, Found)` | Yes | Yes | CAS; may re-use existing slot |
| `AddKey12(BegTableN, Key, Found)` | Yes | Yes | Two-phase CAS; waits for key validity |
| `AddKey13(BegTableN, Key)` | Yes | No | CAS; no duplicate detection |
| `AddKey2(BegTableN, Key, Found)` | No | Yes | Single-threaded with pre-computed index |

Sources: [glib-core/hashmp.h:258-456]()

### Limitations vs `THash`

| Feature | `THash` | `THashMP` |
|---|---|---|
| Resize on insert | Yes (automatic) | No — must pre-size with `Gen()` |
| Key deletion | Yes (`DelKey`) | Not implemented |
| `Defrag` | Yes | Not implemented |
| `SortByKey`/`SortByDat` | Yes | Not implemented |
| Platform | All | GCC + `GCC_ATOMIC` only |
| Iteration | `BegI()`/`EndI()` + `FNextKeyId` | `BegI()`/`EndI()` + `FNextKeyId` |

Because `THashMP` does not resize, the caller **must** call `Gen(ExpectedKeys)` before parallel insertion begins. The table is sized to the next prime ≥ `2 * ExpectedKeys`.

Sources: [glib-core/hashmp.h:117-122](), [glib-core/hashmp.h:160-161](), [glib-core/hashmp.h:224-234]()

---

## `TGHash` — Graph Hash Table

**Defined in:** `snap-core/ghash.h`

`TGHash<TDat>` is a specialized hash table whose keys are small directed graphs (`PNGraph`), stored as `TGraphKey` objects. It is used for counting and indexing subgraph motifs.

- For graphs with ≤ `MxIsoCheck` nodes: exact isomorphism via brute-force permutation.
- For graphs with ≤ `MxSvdGraph` nodes: approximate isomorphism via SVD signature comparison.
- For larger graphs: signature-only approximate test.
- For trees: always exact isomorphism via canonical tree signatures.

`TGraphKey` pairs an edge list (`TIntPrV EdgeV`) with a numeric signature vector (`TFltV SigV`) and a `VariantId` to distinguish non-isomorphic graphs with the same signature. Internally, `TGHash` delegates to a `THash<TGraphKey, TDat>`.

Sources: [snap-core/ghash.h:1-196]()

---

## Serialization

All four primary containers support binary serialization through the `TSIn` / `TSOut` stream interface:

- Constructor `TVec(TSIn& SIn)` and `TVec::Save(TSOut& SOut)`.
- Constructor `THash(TSIn& SIn)` and `THash::Save(TSOut& SOut)`.
- Constructor `THashMP(TSIn& SIn)` and `THashMP::Save(TSOut& SOut)`.

This is used pervasively for persisting graph objects and intermediate computation results to disk. For the stream abstraction itself, see [File I/O, Parsing, and Compression](#9.4).

Sources: [glib-core/hashmp.h:123-131]()

---

# Page: Strings, Memory, and Random Numbers

# Strings, Memory, and Random Numbers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flows/Makefile.ex](examples/flows/Makefile.ex)
- [examples/flows/ReadMe.txt](examples/flows/ReadMe.txt)
- [examples/flows/flows.cpp](examples/flows/flows.cpp)
- [examples/flows/small_sample.txt](examples/flows/small_sample.txt)
- [glib-adv/dmoz.cpp](glib-adv/dmoz.cpp)
- [glib-core/doc/ds.h.txt](glib-core/doc/ds.h.txt)
- [glib-core/dt.cpp](glib-core/dt.cpp)
- [glib-core/dt.h](glib-core/dt.h)
- [snap-adv/mag.cpp](snap-adv/mag.cpp)
- [snap-core/doc/flow.cpp.txt](snap-core/doc/flow.cpp.txt)
- [snap-core/doc/flow.h.txt](snap-core/doc/flow.h.txt)
- [snap-core/doc/ghash.h.txt](snap-core/doc/ghash.h.txt)
- [snap-core/flow.cpp](snap-core/flow.cpp)
- [snap-core/flow.h](snap-core/flow.h)
- [snap-core/ghash.cpp](snap-core/ghash.cpp)
- [snap-core/ghash.h](snap-core/ghash.h)
- [test/flow/small_sample.txt](test/flow/small_sample.txt)
- [test/test-flow.cpp](test/test-flow.cpp)

</details>



This page covers the primitive string, memory, and random-number types defined in `glib-core/dt.h` and implemented in `glib-core/dt.cpp`. These types are used pervasively throughout glib-core, snap-core, and snap-adv as basic building blocks. For higher-level I/O streams built on top of `TMem` and `TStr`, see [File I/O, Parsing, and Compression](#9.4). For the container types (`TVec`, `THash`) that frequently hold these string types, see [Core Data Structures](#9.1).

---

## Overview of Types

The following table summarises the four primary types in this module:

| Class | Role | Key characteristic |
|---|---|---|
| `TRnd` | Pseudo-random number generator | Park-Miller LCG; multiple distributions |
| `TMem` | Raw byte buffer | Owns heap memory; resize-on-demand |
| `TChA` | Mutable character array | Null-terminated; append-friendly |
| `TStr` | Immutable, ref-counted string | Backed by `TRStr`; copy-on-write |

**Relationship diagram – class ownership**

```mermaid
classDiagram
    direction LR
    class TStr {
        -TRStr* RStr
        +CStr() char*
        +Len() int
        +ToUc() TStr&
        +SplitOnAllCh()
        +Fmt() TStr
    }
    class TRStr {
        +char* Bf
        +int Refs
        +MkRef()
        +UnRef()
        +ToUc()
        +ToLc()
    }
    class TChA {
        -int MxBfL
        -int BfL
        -char* Bf
        +Push(char)
        +Pop() char
        +Trunc()
        +ToUc() TChA&
    }
    class TMem {
        -int MxBfL
        -int BfL
        -char* Bf
        +Gen(int)
        +GenZeros(int)
        +AddBf()
        +GetAsStr() TStr
    }
    class TRnd {
        -int Seed
        +GetUniDev() double
        +GetNrmDev() double
        +GetExpDev() double
        +GetPoissonDev() double
        +PutSeed()
    }
    TStr --> TRStr : "owns (ref-count)"
    TChA ..> TStr : "converts to/from"
    TMem ..> TStr : "converts to/from"
```

Sources: [glib-core/dt.h:11-696]()

---

## TRnd – Random Number Generator

`TRnd` is a Park-Miller multiplicative linear congruential generator (LCG). The constants are defined in `glib-core/dt.cpp`:

- `a = 16807`, `m = 2147483647` (Mersenne prime 2³¹−1), `q = 127773`, `r = 2836`

The single piece of state is an `int Seed`. The generator passes through `GetNextSeed()` (an inline in `dt.h`) which applies the Schrage method to avoid overflow.

### Construction and Seeding

| Method | Description |
|---|---|
| `TRnd(int _Seed=1, int Steps=0)` | Create with explicit seed; optionally advance `Steps` steps |
| `PutSeed(int)` | Re-seed; passing `0` uses `TSysTm::GetPerfTimerTicks()` for a time-based seed |
| `Randomize()` | Equivalent to `PutSeed(RndSeed)` where `RndSeed=0` (time-based) |
| `Move(int Steps)` | Advance the generator `Steps` steps without consuming output |
| `Check()` | Verify correctness: after 10,000 steps from seed 1, state must equal `1043618065` |

[glib-core/dt.cpp:18-37]()

### Distributions

```mermaid
graph LR
    TRnd["TRnd"]
    TRnd --> U["GetUniDev()\n[0,1) double"]
    TRnd --> UI["GetUniDevInt(Range)\nint in [0,Range)"]
    TRnd --> N["GetNrmDev()\nBox-Muller normal"]
    TRnd --> E["GetExpDev()\n-log(U)"]
    TRnd --> G["GetGammaDev(Order)\nGamma(k)"]
    TRnd --> P["GetPoissonDev(Mean)\nPoisson"]
    TRnd --> B["GetBinomialDev(Prb, Trials)\nBinomial"]
    TRnd --> Geo["GetGeoDev(Prb)\nGeometric"]
    TRnd --> Pow["GetPowerDev(AlphaSlope)\nPower-law"]
    TRnd --> R["GetRayleigh(Sigma)\nRayleigh"]
    TRnd --> W["GetWeibull(K, Lambda)\nWeibull"]
```

Sources: [glib-core/dt.h:11-73](), [glib-core/dt.cpp:1-221]()

| Method | Algorithm |
|---|---|
| `GetUniDev()` | `GetNextSeed() / double(m)` |
| `GetUniDevInt(Range)` | `GetNextSeed() % Range` |
| `GetUniDevUInt(Range)` | Two 16-bit halves composed from `GetNextSeed()` |
| `GetUniDevInt64(Range)` | Two 32-bit halves shifted and ORed |
| `GetNrmDev()` | Box-Muller transform with rejection sampling |
| `GetExpDev()` | Inverse CDF: `-log(U)` |
| `GetGammaDev(Order)` | Direct product of uniforms (order < 6) or Kinderman-Monahan (order ≥ 6) |
| `GetPoissonDev(Mean)` | Direct (mean < 12) or rejection (mean ≥ 12) |
| `GetBinomialDev(Prb, Trials)` | Direct (trials < 25) or normal-approximation rejection |
| `GetGeoDev(Prb)` | `floor(log(1-U)/log(1-Prb)) + 1` |
| `GetPowerDev(AlphaSlope)` | Inverse CDF power-law; requires `AlphaSlope > 1.0` |

Static helpers `GetUniDevStep`, `GetNrmDevStep`, `GetExpDevStep` create a temporary `TRnd`, advance it by `Steps`, and return one value – useful for reproducible parallel sampling without shared state.

Serialization: `TRnd(TSIn&)` / `Save(TSOut&)` only persist the current `Seed` value.

---

## TMem – Raw Byte Buffer

`TMem` is a heap-owned buffer of `char` bytes. It tracks both the allocated capacity (`MxBfL`) and the current used length (`BfL`). When capacity is exceeded, `Resize` doubles the capacity or allocates exactly the requested size, whichever is larger.

[glib-core/dt.h:77-154](), [glib-core/dt.cpp:225-311]()

### Construction

| Constructor | Description |
|---|---|
| `TMem(int _MxBfL=0)` | Allocate empty buffer of `_MxBfL` bytes capacity |
| `TMem(const void* Bf, int BfL)` | Copy `BfL` bytes from `Bf` |
| `TMem(const TMem&)` | Deep copy |
| `TMem(const TStr&)` | Copy string content (without null terminator) |
| `TMem(TSIn&)` | Deserialize from a binary stream |

Static `New()` factory overloads exist for all constructors, returning `PMem` (a `TPt<TMem>` smart pointer).

### Core API

| Method | Description |
|---|---|
| `Gen(int)` | Set used length; reallocates if needed |
| `GenZeros(int)` | `Gen` then `memset` to zero |
| `Reserve(int, bool DoClr=true)` | Pre-allocate capacity without changing length |
| `Len()` / `Empty()` | Query current length |
| `Clr(bool DoDel=true)` | Reset length to 0; optionally free memory |
| `Trunc(int)` | Shrink used length without freeing memory |
| `Push(char)` / `Pop()` | Stack interface |
| `Del(int BChN, int EChN)` | Remove bytes in range via `memmove` |
| `AddBf(void*, int)` | Append raw bytes |
| `GetAsStr(char NewNullCh)` | Convert to `TStr`; optionally replace embedded null bytes |
| `operator+=(char)` | Append one byte |
| `operator+=(const TMem&)` | Append buffer |
| `operator+=(const TStr&)` | Append string bytes |
| `operator+=(const PSIn&)` | Append entire stream |
| `operator[](int)` | Indexed byte access |
| `operator()()` | Raw `char*` pointer |

### Memory-backed Streams

Two helper classes wrap `TMem` as I/O streams:

- **`TMemIn`** (`TSIn` subclass): Read-only cursor over a `TMem` or `PMem`. `GetCh()`, `PeekCh()`, `GetBf()`, and `Eof()` are supported.
- **`TMemOut`** (`TSOut` subclass): Appends bytes to a `PMem` via `PutCh` / `PutBf`.

[glib-core/dt.h:157-197]()

---

## TChA – Mutable Character Array

`TChA` is a null-terminated, dynamically-sized character buffer. It is the preferred type for building strings incrementally, avoiding the allocation overhead of `TStr`'s copy-on-write semantics.

[glib-core/dt.h:200-318]()

### Construction

| Constructor | Description |
|---|---|
| `TChA(int _MxBfL=256)` | Empty buffer with given initial capacity |
| `TChA(const char* CStr)` | Construct from C-string |
| `TChA(const char* CStr, int StrLen)` | Construct from pointer + length |
| `TChA(const TChA&)` | Copy |
| `TChA(const TStr&)` | Copy from `TStr` |
| `TChA(const TMem&)` | Copy from `TMem` bytes |

### Modification API

| Method | Description |
|---|---|
| `operator+=(char)` | Append one character (inline, triggers resize if full) |
| `operator+=(const TChA&/TStr&/char*)` | Append another string |
| `Push(char)` / `Pop()` | Stack operations |
| `Clr()` | Reset length to 0; buffer retained |
| `Trunc()` | Strip leading/trailing whitespace |
| `Trunc(int)` | Set length explicitly |
| `Ins(int BChN, const char*)` | Insert string at position |
| `Del(int ChN)` | Remove one character |
| `Reverse()` | In-place reversal |
| `ToUc()` / `ToLc()` | In-place case conversion |
| `ToTrunc()` | Strip whitespace, return `TChA&` |
| `CompressWs()` | Collapse multiple whitespace runs into single spaces |
| `ChangeCh(char, char)` | Replace all occurrences of one character |
| `Swap(TChA&)` | O(1) swap by pointer exchange |

### Search API

| Method | Description |
|---|---|
| `SearchCh(char, int BChN=0)` | First occurrence of character |
| `SearchChBack(char, int BChN=-1)` | Last occurrence of character |
| `SearchStr(const TStr&, int BChN=0)` | Substring search via `strstr` |
| `CountCh(char, int BChN=0)` | Count occurrences |
| `IsPrefix(const char*)` | Check for prefix |
| `IsSuffix(const char*)` | Check for suffix |

`GetPrimHashCd()` and `GetSecHashCd()` delegate to `TStrHashF_DJB`.

**`TChAIn`** is a `TSIn` subclass that wraps an existing `TChA` for read-only sequential access. It holds a raw pointer to the `TChA`'s buffer; the caller must ensure the `TChA` outlives the `TChAIn`.

---

## TStr – Ref-Counted String

`TStr` stores a pointer to a `TRStr` (ref-counted string) and uses `MkRef`/`UnRef` to manage the lifetime of the backing heap allocation. Mutation operations (e.g., `ToUc()`) always allocate a new `TRStr`, making `TStr` effectively copy-on-write.

[glib-core/dt.h:344-696]()

### Internal Structure

```mermaid
graph TD
    A["TStr\n-TRStr* RStr"] --> B["TRStr\n+char* Bf\n+int Refs"]
    C["TStr (copy)"] --> B
    D["TStr (copy)"] --> B
    B -- "Refs: 3" --> E["heap char[]"]
```

**`TRStr`** internals ([glib-core/dt.h:346-404]()):

- `Bf`: heap-allocated null-terminated `char[]`
- `Refs`: reference count; when it reaches 0, `delete this` is called
- `GetNullRStr()`: static singleton for the empty string; avoids per-object heap allocation for empty `TStr`
- `Optimize()` (in `TStr`): called after mutation; if string becomes empty, replaces `RStr` with the shared null singleton

### Construction and Assignment

| Form | Notes |
|---|---|
| `TStr()` | Empty string; shares the null `TRStr` singleton |
| `TStr(const char*)` | Allocates new `TRStr` via `GetRStr()` |
| `TStr(const TStr&)` | Shares the same `TRStr`; increments `Refs` |
| `TStr(const TChA&)` | Constructs from `TChA::CStr()` |
| `TStr(const TMem&)` | Copies bytes from `TMem` |
| `TStr(const PSIn&)` | Reads entire stream into new `TRStr` |
| `TStr(TSIn&, bool IsSmall=false)` | Deserialize; small=compact length prefix |

`operator=` from `TStr` is O(1): unref old, share new. `operator=` from `char*` or `TChA` allocates.

### String Operations

**Case conversion** (all return `TStr&` for chaining, mutate via new `TRStr`):

- `ToUc()`, `GetUc()`, `ToLc()`, `GetLc()`, `ToCap()`, `GetCap()`

**Trimming:**

- `ToTrunc()` / `GetTrunc()` – strip leading/trailing whitespace

**Encoding:**

- `ToHex()` / `FromHex()` – hex encoding/decoding (each byte becomes two hex digits)

**Substring:**

- `GetSubStr(int BChN, int EChN)` – inclusive range
- `Left(int EChN)` / `Right(int BChN)` – Python-style (negative indices count from end)
- `Mid(int BChN, int Chs)` – offset + count
- `Slice(int BChN, int EChNP1)` – Python-style half-open

**Splitting:**

| Method | Splits on |
|---|---|
| `SplitOnCh(LStr, SplitCh, RStr)` | First occurrence of a character |
| `SplitOnLastCh(...)` | Last occurrence of a character |
| `SplitOnAllCh(SplitCh, StrV, SkipEmpty)` | All occurrences of a character |
| `SplitOnAllAnyCh(SplitChStr, StrV, SkipEmpty)` | Any character in a set |
| `SplitOnWs(StrV)` | Whitespace runs |
| `SplitOnNonAlNum(StrV)` | Non-alphanumeric characters |
| `SplitOnStr(SplitStr, StrV)` | Substring delimiter |

**Search and replace:**

- `SearchCh`, `SearchChBack`, `SearchStr`, `CountCh`
- `ChangeCh`, `ChangeChAll`, `ChangeStr`, `ChangeStrAll`
- `IsPrefix`, `IsSuffix`, `IsChIn`, `IsStrIn`

**Parsing (type conversion):**

| Method | Type | Notes |
|---|---|---|
| `IsInt(Val)` / `GetInt()` | `int` | |
| `IsUInt(Val)` / `GetUInt()` | `uint` | |
| `IsInt64(Val)` / `GetInt64()` | `int64` | |
| `IsUInt64(Val)` / `GetUInt64()` | `uint64` | |
| `IsHexInt(Val)` / `GetHexInt()` | `int` | Hex parse |
| `IsHexInt64(Val)` / `GetHexInt64()` | `int64` | Hex parse |
| `IsFlt(Val)` / `GetFlt()` | `double` | Accepts `DecDelimCh` parameter |
| `IsBool(Val)` | `bool` | |

**Formatting:**

- `TStr::Fmt(const char* FmtStr, ...)` – `sprintf`-style static factory
- `TStr::GetStr(const TStrV&, const TStr& DelimStr)` – join a vector with delimiter
- `TStr::GetSpaceStr(int Spaces)` – string of N spaces

**File path utilities** (static):

- `GetFPath()`, `GetFBase()`, `GetFMid()`, `GetFExt()`
- `PutFExt`, `AddToFMid`, `GetNrFPath`, `GetNrFNm`, etc.

**Wildcard matching:**

- `IsWcMatch(WcStr, StarStrV, StarCh='*', QuestCh='?')` – full wildcard match with capture of `*` substrings

### TStrIn

`TStrIn` is a `TSIn` subclass that wraps a `TStr` for sequential read access. It holds a copy of the `TStr` (incrementing refcount) and a raw pointer to its buffer.

[glib-core/dt.h:699-721]()

---

## String Pools

Two string pool classes allow storing many strings in a single contiguous `malloc`-managed buffer, returning integer offsets as handles:

### TStrPool

[glib-core/dt.h:781-830]()

| Member | Description |
|---|---|
| `AddStr(const char* Str)` | Append string + null; return `uint` offset |
| `GetStr(uint Offset)` | Retrieve `TStr` by offset |
| `GetCStr(uint Offset)` | Retrieve `const char*` by offset |
| `Cmp(uint Offset, const char*)` | Compare stored string with a C-string |
| `Len()` | Current used bytes |
| `Size()` | Allocated capacity |
| `Clr(bool DoDel=false)` | Reset; optionally free memory |
| `LoadShM(TSIn&)` | Shared-memory load |

`GrowBy` defaults to 16 MB. The pool always starts with an empty string at offset 0 (offset 0 is reserved as a null-string sentinel).

### TStrPool64

[glib-core/dt.h:834-865]()

Identical interface but uses `uint64` offsets and `::TSize` (64-bit) for capacity fields. Required when the pool exceeds 4 GB.

---

## TDbStr – Pair of Strings

`TDbStr` holds two `TStr` fields (`Str1`, `Str2`) and provides comparison, hash codes, and a `GetStr(MidStr)` join. It is a minor utility type used in places that need to key on a two-part string.

[glib-core/dt.h:725-753]()

---

## Data Flow Summary

The diagram below shows the conversion relationships among all types in this module:

```mermaid
flowchart LR
    CS["const char*"]
    TS["TStr"]
    CA["TChA"]
    TM["TMem"]
    SI["TSIn / PSIn"]
    SO["TSOut / PSOut"]
    Pool["TStrPool\nTStrPool64"]

    CS -->|"TStr(char*)"| TS
    CA -->|"TStr(TChA)"| TS
    TM -->|"TStr(TMem)"| TS
    SI -->|"TStr(PSIn)"| TS
    TS -->|"TStr::SaveTxt"| SO
    TS -->|"TChA(TStr)"| CA
    TS -->|"TMem(TStr)"| TM
    TS -->|"Pool.AddStr"| Pool
    Pool -->|"Pool.GetStr"| TS

    CA -->|"TChAIn::New"| SI
    TM -->|"TMemIn::New"| SI
    TM -->|"TMemOut(PMem)"| SO
    TS -->|"TStrIn::New"| SI

    CA -->|"GetAsStr"| TS
    TM -->|"GetAsStr"| TS
    TM -->|"TChA(TMem)"| CA
```

Sources: [glib-core/dt.h:77-865](), [glib-core/dt.cpp:224-311]()

---

## Serialization Pattern

All four primary types follow the same binary serialization convention used throughout glib-core:

- **Load constructor**: `explicit TXxx(TSIn& SIn)` reads state from stream
- **Save method**: `void Save(TSOut& SOut) const` writes state to stream

For `TStr`, the `IsSmall` flag controls whether the length prefix is a compact `int` or a full `int`+`int` pair:

[glib-core/dt.h:436-441]()

`TRnd` only persists `Seed`. `TMem` persists `MxBfL`, `BfL`, and the raw bytes. `TChA` persists `MxBfL`, `BfL`, and the buffer content.

---

## Usage Examples in the Codebase

`TRnd` is used for seeded random sampling throughout SNAP. A typical pattern:

```
TRnd Random(t);  // seed with thread id for reproducibility
int SrcNId = Net->GetRndNId(Random);
```

[examples/flows/flows.cpp:80-83]()

`TStr::Fmt` is used widely for formatted output:

```
TStr::Fmt("Flow. build: %s, %s. Time: %s", __TIME__, __DATE__, TExeTm::GetCurTm())
```

[examples/flows/flows.cpp:51]()

`TChA` is used in `snap-adv/mag.cpp` for building formatted strings incrementally before converting to `TStr`:

```
TChA ChA("[");
// ... append elements ...
return TStr(ChA);
```

[snap-adv/mag.cpp:64-72]()

---

# Page: Mathematical and Statistical Utilities

# Mathematical and Statistical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/testgraph/testgraph.vcxproj](examples/testgraph/testgraph.vcxproj)
- [glib-core/gnuplot.cpp](glib-core/gnuplot.cpp)
- [glib-core/gnuplot.h](glib-core/gnuplot.h)
- [glib-core/ssmp.cpp](glib-core/ssmp.cpp)
- [glib-core/ssmp.h](glib-core/ssmp.h)
- [glib-core/unicodestring.cpp](glib-core/unicodestring.cpp)
- [glib-core/url.cpp](glib-core/url.cpp)
- [glib-core/xmath.cpp](glib-core/xmath.cpp)
- [glib-core/xmath.h](glib-core/xmath.h)
- [glib-core/zipfl.cpp](glib-core/zipfl.cpp)
- [glib-core/zipfl.h](glib-core/zipfl.h)
- [snap-core/alg.h](snap-core/alg.h)
- [snap-core/doc/util.h.txt](snap-core/doc/util.h.txt)
- [snap-core/util.cpp](snap-core/util.cpp)
- [snap-core/util.h](snap-core/util.h)
- [test/test-alg.cpp](test/test-alg.cpp)
- [tutorials/demo-TSsParser.cpp](tutorials/demo-TSsParser.cpp)
- [tutorials/demo-alg.cpp](tutorials/demo-alg.cpp)
- [tutorials/parser/TestData.zip](tutorials/parser/TestData.zip)

</details>



This page covers the mathematical and statistical utility classes defined in `glib-core/xmath.h` and implemented in `glib-core/xmath.cpp`. These classes provide foundational numeric support: mathematical constants, special functions, curve-fitting routines, statistical moment accumulation, hypothesis tests, regression, SVD, and histograms. All higher-level SNAP graph statistics and the `TGnuPlot` curve-fitting layer build on these primitives.

For plotting that consumes these utilities, see [Plotting with Gnuplot (9.5)](#9.5). For the linear algebra layer (vector/matrix operations, sparse SVD), see [Linear Algebra (9.7)](#9.7).

---

## Class Map

**Class relationship diagram – xmath.h**

```mermaid
classDiagram
    class TMath {
        +E: double
        +Pi: double
        +LogOf2: double
        +Sqr(x)
        +Sqrt(x)
        +Log(x)
        +Log2(x)
        +Round(x)
        +Fac(n)
        +Choose(N,K)
        +Mn(a,b)
        +Mx(a,b)
        +Median(a,b,c)
        +InRange(v,mn,mx)
        +Sign(v)
        +Power(base,exp)
    }
    class TSpecFunc {
        +LnGamma(x)
        +GammaQ(a,x)
        +BetaI(a,b,x)
        +LnComb(n,k)
        +LinearFit(XY,A,B,...)
        +PowerFit(XY,A,B,...)
        +LogFit(XY,A,B,...)
        +ExpFit(XY,A,B,...)
        +Entropy(ValV)
        +EntropyFracDim(ValV,...)
        +GetPowerCoef(XValV,MinX)
    }
    class TMom {
        +Add(val, wgt)
        +Def()
        +IsDef()
        +GetMean()
        +GetSDev()
        +GetSErr()
        +GetMedian()
        +GetMn()
        +GetMx()
        +GetMode()
        +GetVals()
        +GetVal(i)
        +GetQuart1()
        +GetQuart3()
    }
    class TCorr {
        +GetCorrN(XValV, YValV)
    }
    class TStatTest {
        +ChiSquare(O,E)
        +TTest(...)
        +KsTest(...)
    }
    class TLinReg {
        +Solve(...)
    }
    class TSvd {
        +Svd(...)
    }
    class THist {
        +Add(val)
        +GetBinV()
    }
    TSpecFunc ..> TMath : "uses Sqr(), Mn()"
    TMom ..> TSpecFunc : "optional"
    TStatTest ..> TSpecFunc : "uses GammaQ, BetaI"
```

Sources: [glib-core/xmath.h:1-250](), [glib-core/xmath.cpp:1-250]()

---

## TMath

`TMath` is a utility class of static constants and elementary math functions. It adds no state; all members are `static`.

### Constants

| Name | Value | Purpose |
|---|---|---|
| `TMath::E` | `2.71828…` | Base of natural logarithm |
| `TMath::Pi` | `3.14159…` | π |
| `TMath::LogOf2` | `log(2)` | Used by `Log2()` |

Defined in [glib-core/xmath.cpp:3-5]().

### Functions

| Function | Signature | Returns |
|---|---|---|
| `Sqr` | `Sqr(double x)` | x² |
| `Sqrt` | `Sqrt(double x)` | √x (asserts x ≥ 0) |
| `Log` | `Log(double x)` | ln(x) |
| `Log2` | `Log2(double x)` | log₂(x) |
| `Round` | `Round(double x)` | nearest integer |
| `Round` | `Round(double x, int Decs)` | rounded to `Decs` decimal places |
| `Fac` | `Fac(int n)` | n! (recursive, integer) |
| `Choose` | `Choose(int N, int K)` | Binomial coefficient N choose K |
| `Pow2` | `Pow2(int p)` | 2^p (via bit shift) |
| `Power` | `Power(double Base, double Exp)` | Base^Exp via `exp(log(Base)*Exp)` |
| `Sign` | `Sign(T v)` | -1, 0, or 1 |
| `Mx` | `Mx(a,b)`, `Mx(a,b,c)` | Maximum of 2 or 3 values (template) |
| `Mn` | `Mn(a,b)`, `Mn(a,b,c)` | Minimum of 2 or 3 values (template) |
| `Median` | `Median(a,b,c)` | Median of 3 values (template) |
| `InRange` | `InRange(v, Mn, Mx)` | v clamped to [Mn, Mx] |
| `IsInRange` | `IsInRange(v, Mn, Mx)` | bool: v ∈ [Mn, Mx] |
| `IsInEps` | `IsInEps(v, Eps)` | bool: |v| ≤ Eps |

All are templated where applicable to work on any comparable type.

Sources: [glib-core/xmath.h:5-85](), [glib-core/xmath.cpp:3-5]()

---

## TSpecFunc

`TSpecFunc` provides special mathematical functions drawn from *Numerical Recipes* and curve-fitting routines. All methods are `static`.

### Special Functions

**Gamma function**

- `LnGamma(x)` – ln(Γ(x)), implemented via the Lanczos approximation ([glib-core/xmath.cpp:80-93]())
- `GammaPSeries(gamser, a, x, gln)` – incomplete gamma via series expansion ([glib-core/xmath.cpp:9-36]())
- `GammaQContFrac(gammcf, a, x, gln)` – incomplete gamma via continued fraction ([glib-core/xmath.cpp:38-66]())
- `GammaQ(a, x)` – upper incomplete gamma function Q(a,x), dispatches to series or continued-fraction form ([glib-core/xmath.cpp:68-78]())

**Beta function**

- `BetaCf(a, b, x)` – beta continued fraction ([glib-core/xmath.cpp:99-135]())
- `BetaI(a, b, x)` – regularized incomplete beta function I_x(a,b) ([glib-core/xmath.cpp:137-148]())

**Combinatorics**

- `LnComb(n, k)` – ln(C(n,k)) = `LnGamma(n+1) - LnGamma(k+1) - LnGamma(n-k+1)` ([glib-core/xmath.cpp:95-97]())

**Information theory**

- `Entropy(TIntV&)` / `Entropy(TFltV&)` – Shannon entropy of a count distribution
- `EntropyFracDim(ValV, EntropyV)` – entropy at each prefix (fractal dimension helper)
- `EntropyBias(B)` – solves for p in H(p) = B

**Power-law MLE**

- `GetPowerCoef(TFltV& XValV, double MinX)` – MLE estimate of power-law exponent from sampled values
- `GetPowerCoef(TFltPrV& XValCntV, double MinX)` – same for (value, count) pairs

### Curve Fitting

All fitting functions take a vector of `(x, y)` pairs as `TVec<TFltPr>` and return coefficients plus quality metrics via output parameters.

| Function | Model | Output params |
|---|---|---|
| `LinearFit` | y = A + B·x | A, B, SigA, SigB, Chi2, R2 |
| `PowerFit` | y = A·x^B | A, B, SigA, SigB, Chi2, R2 |
| `LogFit` | y = A + B·log(x) | A, B, SigA, SigB, Chi2, R2 |
| `ExpFit` | y = A·exp(B·x) | A, B, SigA, SigB, Chi2, R2 |

`PowerFit` internally takes `log(x)` and `log(y)` and delegates to `LinearFit`. `LogFit` takes `log(x)` and delegates. `ExpFit` takes `log(y)` and delegates. ([glib-core/xmath.cpp:193-229]())

`LinearFit` itself computes the ordinary least-squares slope and intercept plus R² ([glib-core/xmath.cpp:150-191]()).

**Curve-fitting data flow**

```mermaid
flowchart LR
    A["TFltPrV\n(x,y pairs)"] --> LF["TSpecFunc::LinearFit\n→ A + B*x"]
    A --> PF["TSpecFunc::PowerFit\n→ A * x^B\n(log transform + LinearFit)"]
    A --> LGF["TSpecFunc::LogFit\n→ A + B*log(x)\n(log transform + LinearFit)"]
    A --> EF["TSpecFunc::ExpFit\n→ A * exp(B*x)\n(log transform + LinearFit)"]
    LF --> R["A, B, SigA, SigB, Chi2, R2"]
    PF --> R
    LGF --> R
    EF --> R
    R --> GP["TGnuPlot::AddLinFit\nAddPwrFit\nAddLogFit\nAddExpFit"]
```

Sources: [glib-core/xmath.h:88-125](), [glib-core/xmath.cpp:9-229](), [glib-core/gnuplot.cpp:339-579]()

---

## TMom – Statistical Moments

`TMom` (declared via `ClassTPV(TMom, PMom, TMomV)`) accumulates a set of values and computes summary statistics on demand. Values may be weighted.

### Accumulation and Finalization

Values are added before calling `Def()`. After `Def()` is called, the statistics are computed and the object is "defined" — `IsDef()` returns true. Calling `Def()` a second time on an already-defined object is supported.

```
TMom Mom;
Mom.Add(3.0);
Mom.Add(7.0);
Mom.Def();           // compute all statistics
double m = Mom.GetMean();
```

### Fields Computed by Def()

| Accessor | Statistic |
|---|---|
| `GetMean()` | Weighted arithmetic mean |
| `GetVari()` | Variance |
| `GetSDev()` | Standard deviation |
| `GetSErr()` | Standard error of the mean |
| `GetMedian()` | Median |
| `GetQuart1()` | First quartile |
| `GetQuart3()` | Third quartile |
| `GetMode()` | Mode |
| `GetMn()` | Minimum value |
| `GetMx()` | Maximum value |
| `GetVals()` | Count of values added |
| `GetVal(i)` | The i-th stored value |

Deciles are stored in `DecileV` (11 entries: min, 10th, 20th, …, 90th, max). Percentiles are in `PercentileV`.

The `UsableP` flag marks whether the object has enough data to be meaningful. `UnusableVal` is returned from accessors when the object is not usable.

`TMomV` is a `TVec<TMom>` and `PMom` is a smart pointer to `TMom`.

### Usage in TGnuPlot

`TGnuPlot::AddPlot` accepts `THash<TKey, TMom>` and plots any combination of average (with/without error bars), median, min, and max as separate series. The hash maps an x-value to a `TMom` accumulator ([glib-core/gnuplot.h:100-101](), [glib-core/gnuplot.cpp:275-313]()).

Sources: [glib-core/xmath.h:128-250](), [glib-core/gnuplot.h:100-101](), [glib-core/gnuplot.cpp:275-313]()

---

## TCorr – Correlation

`TCorr` computes Pearson correlation coefficients between paired data vectors. The primary function is:

- `GetCorrN(XValV, YValV)` – returns the Pearson r between two float vectors

Sources: [glib-core/xmath.h](), [glib-core/xmath.cpp]()

---

## TStatTest – Statistical Hypothesis Tests

`TStatTest` provides three classical hypothesis tests. Each returns a p-value or test statistic. Internally they rely on `TSpecFunc::GammaQ` and `TSpecFunc::BetaI` for the distribution CDFs.

| Method | Test | Distribution |
|---|---|---|
| `ChiSquare` | Pearson chi-squared | Incomplete gamma Q |
| `TTest` | Student's t-test | Incomplete beta I |
| `KsTest` | Kolmogorov-Smirnov | K-S distribution |

Sources: [glib-core/xmath.h](), [glib-core/xmath.cpp]()

---

## TLinReg – Linear Regression

`TLinReg` performs multivariate ordinary least-squares regression. It wraps the numerical solution for a system of the form **Xβ = y** and returns the coefficient vector. For the simpler univariate case, `TSpecFunc::LinearFit` is the lower-level entry point.

Sources: [glib-core/xmath.h](), [glib-core/xmath.cpp]()

---

## TSvd – Singular Value Decomposition

`TSvd` provides a thin-wrapper SVD interface for dense matrices. For sparse SVD used in graph embedding, see the `linalg.h`-based implementation described in [Linear Algebra (9.7)](#9.7).

Sources: [glib-core/xmath.h](), [glib-core/xmath.cpp]()

---

## THist – Histogram

`THist` maintains a fixed-bin or dynamic-bin histogram. After adding values, it provides the bin counts and bin edges.

Sources: [glib-core/xmath.h](), [glib-core/xmath.cpp]()

---

## Dependency and Consumer Map

The diagram below traces how the math utilities flow from low-level primitives into higher-level SNAP subsystems.

```mermaid
flowchart TD
    subgraph "glib-core/xmath.h"
        TM["TMath\n(constants + ops)"]
        TSF["TSpecFunc\n(special funcs + fitting)"]
        TMom2["TMom\n(statistical moments)"]
        TStat["TStatTest\n(ChiSq, TTest, KS)"]
        TLR["TLinReg"]
        TSVD["TSvd"]
        TH["THist"]
    end
    TM --> TSF
    TSF --> TStat
    TSF --> TLR
    TSF --> TMom2
    subgraph "glib-core/gnuplot.h"
        GP["TGnuPlot\nAddLinFit / AddPwrFit\nAddLogFit / AddExpFit"]
    end
    TSF --> GP
    TMom2 --> GP
    subgraph "snap-core"
        GS["TGStat\n(graph statistics)"]
        CENTR["centr.h\n(PageRank, HITS, etc.)"]
    end
    TMom2 --> GS
    TM --> CENTR
```

Sources: [glib-core/xmath.h:1-250](), [glib-core/xmath.cpp:1-250](), [glib-core/gnuplot.cpp:339-580](), [glib-core/gnuplot.h:97-102]()

---

## Quick-Reference Summary

| Class | Header | Purpose |
|---|---|---|
| `TMath` | `glib-core/xmath.h` | Constants (E, Pi, LogOf2), basic math ops (Sqr, Sqrt, Log2, Fac, Choose, Mx, Mn, Round) |
| `TSpecFunc` | `glib-core/xmath.h` | Gamma, Beta, combinatorics, entropy, power-law MLE, curve fitting (Linear, Power, Log, Exp) |
| `TMom` / `PMom` / `TMomV` | `glib-core/xmath.h` | Streaming statistical moments: mean, sdev, median, quartiles, deciles |
| `TCorr` | `glib-core/xmath.h` | Pearson correlation |
| `TStatTest` | `glib-core/xmath.h` | Chi-square, t-test, Kolmogorov-Smirnov tests |
| `TLinReg` | `glib-core/xmath.h` | Multivariate OLS linear regression |
| `TSvd` | `glib-core/xmath.h` | Singular value decomposition (dense) |
| `THist` | `glib-core/xmath.h` | Histogram accumulation and binning |

---

# Page: File I/O, Parsing, and Compression

# File I/O, Parsing, and Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flows/Makefile.ex](examples/flows/Makefile.ex)
- [examples/flows/ReadMe.txt](examples/flows/ReadMe.txt)
- [examples/flows/flows.cpp](examples/flows/flows.cpp)
- [examples/flows/small_sample.txt](examples/flows/small_sample.txt)
- [glib-adv/dmoz.cpp](glib-adv/dmoz.cpp)
- [glib-core/dt.cpp](glib-core/dt.cpp)
- [glib-core/dt.h](glib-core/dt.h)
- [glib-core/ssmp.cpp](glib-core/ssmp.cpp)
- [glib-core/ssmp.h](glib-core/ssmp.h)
- [glib-core/unicodestring.cpp](glib-core/unicodestring.cpp)
- [glib-core/url.cpp](glib-core/url.cpp)
- [glib-core/xmath.cpp](glib-core/xmath.cpp)
- [glib-core/xmath.h](glib-core/xmath.h)
- [glib-core/zipfl.cpp](glib-core/zipfl.cpp)
- [glib-core/zipfl.h](glib-core/zipfl.h)
- [snap-core/alg.h](snap-core/alg.h)
- [snap-core/doc/flow.cpp.txt](snap-core/doc/flow.cpp.txt)
- [snap-core/doc/flow.h.txt](snap-core/doc/flow.h.txt)
- [snap-core/flow.cpp](snap-core/flow.cpp)
- [snap-core/flow.h](snap-core/flow.h)
- [test/flow/small_sample.txt](test/flow/small_sample.txt)
- [test/test-alg.cpp](test/test-alg.cpp)
- [test/test-flow.cpp](test/test-flow.cpp)
- [tutorials/demo-TSsParser.cpp](tutorials/demo-TSsParser.cpp)
- [tutorials/demo-alg.cpp](tutorials/demo-alg.cpp)
- [tutorials/parser/TestData.zip](tutorials/parser/TestData.zip)

</details>



This page covers the low-level stream abstractions, delimited file parsers, and compressed file I/O facilities in the `glib-core` library. These components are foundational infrastructure used throughout SNAP — for loading graphs, serializing data structures, and reading large text datasets. For information on how graph files specifically are loaded and saved using these streams, see [Graph I/O and Generation](#7). For the `TStr`, `TChA`, and `TMem` types that these streams operate on, see [Strings, Memory, and Random Numbers](#9.2).

---

## Stream Abstraction Layer

All I/O in glib-core flows through two abstract base classes: `TSIn` (input) and `TSOut` (output), defined in `glib-core/bd.h`. Every readable or writable source — files, memory buffers, compressed archives, strings — presents the same interface to the rest of the codebase.

**`TSIn` interface:**

| Method | Description |
|---|---|
| `bool Eof()` | Returns true when no more data is available |
| `int Len() const` | Returns remaining bytes |
| `char GetCh()` | Reads and returns one character |
| `char PeekCh()` | Returns next character without advancing |
| `int GetBf(const void* LBf, TSize LBfL)` | Reads a block of bytes |
| `bool GetNextLnBf(TChA& LnChA)` | Reads the next line into a `TChA` |
| `void Load(T& Val)` | Typed load for primitives (int, double, etc.) |

**`TSOut` interface:**

| Method | Description |
|---|---|
| `int PutCh(const char& Ch)` | Writes one character |
| `int PutBf(const void* LBf, TSize LBfL)` | Writes a block of bytes |
| `void Flush()` | Flushes the write buffer |
| `void Save(const T& Val)` | Typed save for primitives |

Smart-pointer aliases `PSIn` and `PSOut` wrap reference-counted pointers to these base classes.

### Serialization Convention

Any class that participates in SNAP's binary serialization implements:
- An `explicit ClassName(TSIn& SIn)` constructor to deserialize
- A `void Save(TSOut& SOut) const` method to serialize

This pattern is used pervasively — for graph types, attribute maps, vectors, hash tables, and strings. All primitives (`int`, `double`, `TStr`, etc.) have corresponding `Load`/`Save` overloads on `TSIn`/`TSOut`.

---

## Concrete Stream Classes

**Class hierarchy diagram:**

```mermaid
graph TD
  TSIn["TSIn (abstract)"]
  TSOut["TSOut (abstract)"]

  TFIn["TFIn\n(file input)"]
  TMemIn["TMemIn\n(memory buffer)"]
  TChAIn["TChAIn\n(char array)"]
  TStrIn["TStrIn\n(TStr)"]
  TZipIn["TZipIn\n(compressed file)"]

  TFOut["TFOut\n(file output)"]
  TMemOut["TMemOut\n(memory buffer)"]
  TMOut["TMOut\n(TMem output)"]
  TZipOut["TZipOut\n(compressed file)"]

  TSIn --> TFIn
  TSIn --> TMemIn
  TSIn --> TChAIn
  TSIn --> TStrIn
  TSIn --> TZipIn

  TSOut --> TFOut
  TSOut --> TMemOut
  TSOut --> TMOut
  TSOut --> TZipOut
```

Sources: [glib-core/dt.h:158-178](), [glib-core/dt.h:182-197](), [glib-core/dt.h:322-342](), [glib-core/dt.h:700-721](), [glib-core/zipfl.h:15-64](), [glib-core/zipfl.h:74-109]()

### File Streams: `TFIn` and `TFOut`

`TFIn` and `TFOut` are the primary file-backed streams and are the most commonly used concrete types in SNAP.

```
PSIn SIn = TFIn::New(FNm);     // open a file for reading
PSOut SOut = TFOut::New(FNm);  // open a file for writing
```

They are used directly in `TStr::LoadTxt` / `TStr::SaveTxt`, `TStrPool::Save`, and in all graph binary serialization paths (e.g., `TNGraph::Load`, `TNGraph::Save`).

Sources: [glib-core/dt.h:671-676]()

### Memory Streams: `TMemIn`, `TMemOut`, `TMOut`

`TMemIn` wraps a `TMem` buffer and exposes it as a `TSIn`. Useful for deserializing from an in-memory byte array without round-tripping through a file.

`TMemOut` writes into a `PMem` (pointer to `TMem`). `TMOut` is a variant that owns its buffer and can produce a `PSIn` from its contents via `GetSIn()`.

```
PMem Mem = PMem::New();
PSOut SOut = TMemOut::New(Mem);
// write to SOut ...
PSIn SIn = TMemIn::New(*Mem);
// read back from SIn ...
```

Sources: [glib-core/dt.h:158-197]()

### String / Char-Array Streams: `TStrIn`, `TChAIn`

`TStrIn` wraps a `TStr` as a readable byte stream. `TChAIn` does the same for `TChA`. Both expose the full `TSIn` interface and are used when data already resides in a string buffer.

Sources: [glib-core/dt.h:322-342](), [glib-core/dt.h:700-721]()

---

## Delimited File Parser: `TSsParser`

`TSsParser` ("spreadsheet parser") is the primary tool for reading delimited text files line by line. It handles comment lines, whitespace, and multiple separator formats. Importantly, **it transparently decompresses files** when given a zip-formatted filename.

### Separator Formats

| Enum value | Splits on |
|---|---|
| `ssfTabSep` | Tab character |
| `ssfCommaSep` | Comma |
| `ssfSpaceSep` | Single space |
| `ssfWhiteSep` | Any whitespace (tabs, spaces) |

### Constructor

```
TSsParser Ss(FNm, SsFmt, SkipLeadBlanks, SkipCmt, SkipEmptyFld);
```

- `FNm`: file path; may be a `.zip`, `.gz`, etc. compressed file
- `SkipCmt`: if true, lines starting with `#` are skipped (default: `true`)
- `SkipEmptyFld`: if true, consecutive separators are treated as one (default: `false`)

### Usage pattern

```
TSsParser Ss(InFNm, ssfWhiteSep, true, true, true);
while (Ss.Next()) {
    int SrcNId, DstNId, CapVal;
    if (!Ss.GetInt(0, SrcNId) || !Ss.GetInt(1, DstNId)) { continue; }
    Ss.GetInt(2, CapVal);
    // ...
}
```

### Field Access Methods

| Method | Description |
|---|---|
| `bool Next()` | Advances to the next line; returns `false` at EOF |
| `int Len()` | Number of fields in the current line |
| `const char* operator[](int i)` | Returns field `i` as a raw C string |
| `bool GetInt(int FldN, int& Val)` | Parses field `i` as an integer |
| `bool GetFlt(int FldN, double& Val)` | Parses field `i` as a double |
| `TStr GetLnStr()` | Returns the full current line as a `TStr` |

### Reading compressed files

`TSsParser` transparently delegates to `TZipIn` when the filename has a recognized compressed extension. The tutorial at [tutorials/demo-TSsParser.cpp:10]() demonstrates this:

```
TSsParser Ss("parser/TestData.zip", ssfCommaSep);
```

This works without any additional code — the parser detects the `.zip` extension and routes through `TZipIn`.

Sources: [tutorials/demo-TSsParser.cpp:1-33](), [examples/flows/flows.cpp:7-28](), [test/test-flow.cpp:5-25]()

---

## Parallel File Parser: `TSsParserMP`

`TSsParserMP` ("spreadsheet parser, multi-process") provides the same interface as `TSsParser` but is designed for parallel workloads. It is declared in `glib-core/ssmp.h` and implemented in `glib-core/ssmp.cpp`.

The key implementation difference: `TSsParserMP` uses `TMIn` (a memory-mapped or fully-buffered file loader) as its backing store rather than a `TFIn` stream:

```cpp
FInPt = TMIn::New(FNm, true);  // load entire file into memory
```

This allows multiple threads to hold separate `TSsParserMP` instances over different file regions without contention on a shared file descriptor.

### Constructor variants

```
TSsParserMP(const TStr& FNm, const TSsFmt _SsFmt = ssfTabSep,
            const bool& SkipLeadBlanks = false,
            const bool& SkipCmt = true,
            const bool& SkipEmptyFld = false);

TSsParserMP(const TStr& FNm, const char& Separator, ...);
```

### `Next()` internals

`TSsParserMP::Next()` [glib-core/ssmp.cpp:17-41]() reads lines via `FInPt->GetNextLnBf(LineStr)`, then tokenizes the line in-place by replacing separator characters with null bytes and storing `char*` pointers into `FldV`. This avoids any string copying per field.

### Field parsing

`GetInt` and `GetFlt` on `TSsParserMP` implement their own fast numeric parsing directly over the `char*` field pointer [glib-core/ssmp.cpp:50-88](), bypassing `atoi`/`atof` for the common case.

### Comparison

| Feature | `TSsParser` | `TSsParserMP` |
|---|---|---|
| Backing store | `TFIn` / `TZipIn` | `TMIn` (buffered) |
| Zip support | Yes (transparent) | Indirectly via `TMIn` |
| Thread-safe concurrent read | No | Yes (separate instances) |
| Field access | C-string / typed | C-string / typed |
| Comment skipping | Yes | Yes |

Sources: [glib-core/ssmp.h:1-60](), [glib-core/ssmp.cpp:1-95]()

---

## Compressed File I/O: `TZipIn` and `TZipOut`

`TZipIn` and `TZipOut`, defined in `glib-core/zipfl.h` and implemented in `glib-core/zipfl.cpp`, wrap the external **7-Zip** (`7za`) command-line utility to provide transparent compressed stream I/O. They inherit from `TSIn` and `TSOut` respectively, so they slot directly into any SNAP code that accepts those abstract types.

### Mechanism

**Reading (`TZipIn`)**: The constructor spawns a `7za e -y -bd -so <filename>` subprocess. On Linux/macOS this is done with `popen`; on Windows, `CreateProcess` with a pipe. The decompressed bytes stream through stdout into a 32 KB read buffer. `FillBf()` refills this buffer on demand.

**Writing (`TZipOut`)**: Similarly spawns `7za a -y -bd -si<outputname>`, piping bytes from SNAP into 7-zip's stdin for compression.

**Size query**: `TZipIn::GetFLen()` runs `7za l <filename>` and parses the output to find the uncompressed file size, which is required because `TSIn::Len()` must return a meaningful value.

```mermaid
sequenceDiagram
  participant "Client Code" as Client
  participant "TZipIn" as TZipIn
  participant "7za process" as SevenZip
  participant "Compressed File" as File

  Client->>TZipIn: "TZipIn(FNm) or New(FNm)"
  TZipIn->>SevenZip: "popen(7za e -y -bd -so FNm)"
  SevenZip->>File: "reads compressed data"
  File-->>SevenZip: "compressed bytes"
  SevenZip-->>TZipIn: "decompressed stdout"
  TZipIn->>TZipIn: "FillBf() fills 32KB buffer"
  Client->>TZipIn: "GetCh() / GetBf() / GetNextLnBf()"
  TZipIn-->>Client: "decompressed data"
```

Sources: [glib-core/zipfl.cpp:18-96](), [glib-core/zipfl.cpp:296-395]()

### Supported formats

Both `TZipIn` and `TZipOut` support the same extensions, all routed to the same `7za` command:

| Extension | Format |
|---|---|
| `.gz` | gzip |
| `.7z` | 7-Zip |
| `.zip` | ZIP |
| `.bz2` / `.bzip2` | bzip2 |
| `.rar` | RAR |
| `.cab` | Cabinet |
| `.arj` | ARJ |

Sources: [glib-core/zipfl.cpp:204-221](), [glib-core/zipfl.cpp:402-419]()

### Configuration

`TZipIn::SevenZipPath` is a `static TStr` with platform-specific defaults:

| Platform | Default path |
|---|---|
| Linux | `/usr/bin` |
| macOS | `/usr/local/bin` |
| Windows | `C:\7Zip` |
| Cygwin | `/usr/bin` |

This can be overridden at runtime: `TZipIn::SevenZipPath = "/path/to/7zip";`

Sources: [glib-core/zipfl.cpp:4-12]()

### Key methods

**`TZipIn`:**

| Method | Description |
|---|---|
| `TZipIn::New(FNm)` | Factory returning `PSIn` |
| `TZipIn::New(FNm, OpenedP)` | Factory; sets `OpenedP=false` if file missing |
| `TZipIn::NewIfZip(FNm)` | Returns `TZipIn` or `TFIn` based on extension |
| `TZipIn::IsZipFNm(FNm)` | True if extension is a known compressed format |
| `TZipIn::IsZipExt(ext)` | True if the extension string matches |
| `TZipIn::GetFLen(FNm)` | Returns uncompressed file size (`uint64`) |
| `TZipIn::GetCmd(FNm)` | Returns the 7-zip command string for a file |
| `GetNextLnBf(TChA& LnChA)` | Reads next line, handles `\n` and `\r\n` |

**`TZipOut`:**

| Method | Description |
|---|---|
| `TZipOut::New(FNm)` | Factory returning `PSOut` |
| `TZipOut::NewIfZip(FNm)` | Returns `TZipOut` or `TFOut` based on extension |
| `TZipOut::IsZipFNm(FNm)` | Extension check |
| `Flush()` | Flushes write buffer to subprocess |

Sources: [glib-core/zipfl.h:39-64](), [glib-core/zipfl.h:93-108]()

### Line reading in `TZipIn`

`GetNextLnBf` [glib-core/zipfl.cpp:159-176]() uses `FindEol` [glib-core/zipfl.cpp:183-197]() to scan the internal buffer for `\n` (or `\r\n`), accumulating partial lines across buffer refills. This makes it safe to stream arbitrarily long lines from a decompressor.

---

## Component Interaction Overview

The diagram below shows how these components connect to the rest of SNAP:

```mermaid
graph LR
  subgraph "glib-core I/O Layer"
    TSIn["TSIn (abstract)"]
    TSOut["TSOut (abstract)"]
    TFIn["TFIn"]
    TFOut["TFOut"]
    TMemIn["TMemIn"]
    TMemOut["TMemOut"]
    TZipIn["TZipIn"]
    TZipOut["TZipOut"]
    TMIn["TMIn"]

    TSIn --> TFIn
    TSIn --> TMemIn
    TSIn --> TZipIn
    TSIn --> TMIn
    TSOut --> TFOut
    TSOut --> TMemOut
    TSOut --> TZipOut
  end

  subgraph "Parsers"
    TSsParser["TSsParser"]
    TSsParserMP["TSsParserMP"]
    TSsParser -->|"uses"| TZipIn
    TSsParser -->|"uses"| TFIn
    TSsParserMP -->|"uses"| TMIn
  end

  subgraph "Consumers"
    GraphIO["LoadEdgeList / SaveEdgeList\n(snap-core/gio.h)"]
    GraphSer["TUNGraph::Load\nTNGraph::Load\n(snap-core)"]
    TTable["TTable::LoadSS\n(snap-core/table.h)"]
    FlowEx["BuildCapacityNetwork\n(examples/flows)"]
  end

  TSsParser --> GraphIO
  TSsParser --> TTable
  TSsParser --> FlowEx
  TSsParserMP --> TTable
  TFIn --> GraphSer
  TFOut --> GraphSer
  TZipIn -->|"NewIfZip"| GraphIO
```

Sources: [glib-core/zipfl.h:63](), [glib-core/zipfl.h:108](), [glib-core/ssmp.cpp:5](), [examples/flows/flows.cpp:7-14](), [test/test-flow.cpp:5-24]()

---

# Page: Plotting with Gnuplot

# Plotting with Gnuplot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/testgraph/testgraph.vcxproj](examples/testgraph/testgraph.vcxproj)
- [glib-core/gnuplot.cpp](glib-core/gnuplot.cpp)
- [glib-core/gnuplot.h](glib-core/gnuplot.h)
- [snap-core/doc/util.h.txt](snap-core/doc/util.h.txt)
- [snap-core/util.cpp](snap-core/util.cpp)
- [snap-core/util.h](snap-core/util.h)

</details>



This page documents `TGnuPlot`, the gnuplot wrapper in `glib-core`, and `TGUtil`, the distribution utility class in `snap-core`. Together they support creating plots from in-memory data, fitting curves, and computing distributions (CDF, CCDF, PDF) for visualization. For statistical computation utilities such as linear regression and special functions that feed into the curve fitting, see [Mathematical and Statistical Utilities](#9.3). For string and file I/O primitives used internally, see [File I/O, Parsing, and Compression](#9.4).

---

## Overview

`TGnuPlot` works by accumulating data series and configuration into an in-memory state, then writing a `.tab` data file and a `.plt` gnuplot script, and finally invoking the gnuplot executable as a subprocess. `TGUtil` provides standalone static functions for transforming distributions that are commonly preprocessed before plotting.

**Workflow diagram:**

*Chart Generation Pipeline*

```mermaid
flowchart LR
  A["Caller code"] --> B["TGnuPlot constructor"]
  B --> C["AddPlot / AddErrBar / AddFunc"]
  C --> D["SeriesV (TVec<TGpSeries>)"]
  D --> E["CreatePlotFile()"]
  E --> F[".tab data file"]
  E --> G[".plt script file"]
  G --> H["RunGnuPlot()"]
  H --> I["gnuplot subprocess"]
  I --> J["PNG / EPS / screen"]
```

Sources: [glib-core/gnuplot.h:16-201](), [glib-core/gnuplot.cpp:768-893]()

---

## TGnuPlot Class

**File:** `glib-core/gnuplot.h`, `glib-core/gnuplot.cpp`

### Enumerations

| Enum | Values | Purpose |
|---|---|---|
| `TGpScaleTy` | `gpsNoAuto`, `gpsAuto`, `gpsLog`, `gpsLog2X`, `gpsLog2Y`, `gpsLog2XY`, `gpsLog10X`, `gpsLog10Y`, `gpsLog10XY` | Axis scale |
| `TGpSeriesTy` | `gpwLines`, `gpwPoints`, `gpwLinesPoints`, `gpwImpulses`, `gpwDots`, `gpwSteps`, `gpwFSteps`, `gpwHiSteps`, `gpwBoxes`, `gpwErrBars`, `gpwFilledCurves` | Plot style (`with` clause in gnuplot) |

Sources: [glib-core/gnuplot.h:6-14]()

### Static Configuration

The gnuplot executable location is set via static members and is platform-specific:

| Platform | `GnuPlotPath` | `GnuPlotFNm` |
|---|---|---|
| Windows | `C:\gnuplot` | `wgnuplot.exe` |
| Cygwin | `/usr/bin` | `gnuplot.exe` |
| macOS | `/usr/local/bin` | `gnuplot` |
| Linux | `/usr/bin` | `gnuplot` |

To override, set `TGnuPlot::GnuPlotPath` and `TGnuPlot::GnuPlotFNm` before calling any plotting functions.

`GetTics42()` is called once at runtime to detect whether the installed gnuplot version is ≥ 4.2, which changed the tic syntax from `set ticscale 2 1` to `set tics scale 2`. The result is cached in the static `Tics42` field.

Sources: [glib-core/gnuplot.cpp:8-60](), [glib-core/gnuplot.h:18-23]()

### Constructors

```
TGnuPlot(FileNm, PlotTitle, Grid=true)
```
Sets `DataFNm = FileNm + ".tab"` and `PlotFNm = FileNm + ".plt"`. `FileNm` must not be empty.

```
TGnuPlot(DataFileNm, PlotFileNm, PlotTitle, Grid)
```
Explicit file names. Falls back to `DefDataFNm` / `DefPlotFNm` if either is empty.

Sources: [glib-core/gnuplot.cpp:86-98]()

### Configuration Methods

| Method | Effect |
|---|---|
| `SetTitle(PlotTitle)` | Sets the plot title |
| `SetXLabel(XLabel)` | Sets the X-axis label |
| `SetYLabel(YLabel)` | Sets the Y-axis label |
| `SetXYLabel(XLabel, YLabel)` | Sets both axis labels |
| `SetScale(TGpScaleTy)` | Sets axis scale (log, auto, etc.) |
| `SetXRange(Min, Max)` | Forces X-axis range |
| `SetYRange(Min, Max)` | Forces Y-axis range |
| `ShowGrid(bool)` | Enables/disables grid lines |
| `Pause(bool)` | Controls interactive pause after plotting |
| `AddCmd(Cmd)` | Appends a raw gnuplot command to the script |
| `SetDataPlotFNm(DatFNm, PltFNm)` | Changes output file names after construction |

Sources: [glib-core/gnuplot.h:70-84]()

### Adding Data Series

All `AddPlot` overloads return an integer series ID that can be passed to curve-fitting functions. The primary internal representation is `TFltKdV` (key-datum vector of `TFltKd` pairs). All other input types are converted to this form before storage in `SeriesV`.

*AddPlot overload map*

```mermaid
flowchart TD
  A["AddPlot(TIntV)"] --> Z["AddPlot(TFltKdV)"]
  B["AddPlot(TFltV)"] --> Z
  C["AddPlot(TFltV X, TFltV Y)"] --> Z
  D["AddPlot(TIntPrV)"] --> Z
  E["AddPlot(TFltPrV)"] --> Z
  F["AddPlot(TIntKdV)"] --> Z
  G["AddPlot(TIntFltKdV)"] --> Z
  H["AddPlot(TIntFltPrV)"] --> Z
  I["AddPlot(THash<TKey,TDat>)"] --> E
  J["AddPlot(DataFNm, ColX, ColY)"] --> K["TGpSeries (file reference)"]
  Z --> L["SeriesV.Add()"]
  K --> L
```

Sources: [glib-core/gnuplot.cpp:186-263](), [glib-core/gnuplot.h:86-101]()

**Scalar-indexed Y vector** — X values are assigned as 1, 2, 3, … automatically:
```
AddPlot(TIntV& YValV, SeriesTy, Label, Style)
AddPlot(TFltV& YValV, SeriesTy, Label, Style)
```

**External file reference** — does not embed data in the `.tab` file; instructs gnuplot to read directly:
```
AddPlot(TStr DataFNm, int ColY, SeriesTy, Label, Style)
AddPlot(TStr DataFNm, int ColX, int ColY, SeriesTy, Label, Style)
```

**Hash map** (template overload) — iterates over key-value pairs, sorts by key, optionally applies exponential binning:
```
AddPlot(THash<TKey,TDat,THashFunc>& XYValH, SeriesTy, Label, Style, ExpBucket)
```

**Moment hash** (template overload) — extracts mean, median, min, max, and standard deviation from a `THash<TKey, TMom>`:
```
AddPlot(THash<TKey,TMom,THashFunc>& ValMomH, SeriesTy, Label, Style, PlotAvg, PlotMed, PlotMin, PlotMax, PlotSDev, PlotStdErr, ExpBucket)
```

**Function expression** — adds a gnuplot algebraic function rather than a data series:
```
AddFunc(FuncStr, SeriesTy, Label, Style)
```
The function is rendered as `f{N}(x) = <FuncStr>, f{N}(x)` in the plot script, where N is the series index.

Sources: [glib-core/gnuplot.cpp:154-166](), [glib-core/gnuplot.h:85-101]()

### Adding Error Bars

`AddErrBar` creates a series of type `gpwErrBars`. The data is stored in `TGpSeries.XYValV` (for X, Y) and `TGpSeries.ZValV` (for the ±delta values). The series title is suppressed in the gnuplot `notitle` directive.

| Signature | Description |
|---|---|
| `AddErrBar(TFltTrV, Label)` | Triples of (x, y, delta) |
| `AddErrBar(TFltTrV, DatLabel, ErrLabel)` | Also adds a `gpwLinesPoints` series for the mean |
| `AddErrBar(TFltV YValV, TFltV DeltaYV, Label)` | Y-only with auto-indexed X |
| `AddErrBar(TFltV XValV, TFltV YValV, TFltV DeltaYV, Label)` | Explicit X values |
| `AddErrBar(TFltPrV, TFltV DeltaYV, Label)` | Pairs plus delta vector |
| `AddErrBar(TFltKdV, TFltV DeltaYV, Label)` | Key-datum plus delta vector |

Sources: [glib-core/gnuplot.h:103-109](), [glib-core/gnuplot.cpp:265-337]()

### Curve Fitting

All fitting methods compute the fit coefficients in C++, then call `AddFunc` to generate a gnuplot function expression. The series label includes the fitted parameters and R² value. All use `TSpecFunc` for the actual numerical fitting (see [Mathematical and Statistical Utilities](#9.3)).

| Method | Fit type | Underlying computation |
|---|---|---|
| `AddLinFit(PlotId, SeriesTy, Style)` | Linear: `A + B*x` | `TSpecFunc::LinearFit` |
| `AddPwrFit1(PlotId, SeriesTy, Style)` | Power: `A * x^B` via log-log least squares | `TSpecFunc::PowerFit` |
| `AddPwrFit2(PlotId, SeriesTy, MinX, Style)` | Power: MLE coefficient | `TSpecFunc::GetPowerCoef` |
| `AddPwrFit3(PlotId, SeriesTy, MinX, Style)` | Power with tail trimming | `TSpecFunc::PowerFit` iteratively |
| `AddPwrFit(PlotId, SeriesTy, Style)` | Combines `AddPwrFit3` + `AddPwrFit2` | Both of the above |
| `AddLogFit(PlotId, SeriesTy, Style)` | Logarithmic: `A + B*log(x)` | `TSpecFunc::LogFit` |
| `AddExpFit(PlotId, SeriesTy, FitXOffset, Style)` | Exponential: `A * exp(B*(x - offset))` | `TSpecFunc::ExpFit` |

All fitting methods skip data points where x ≤ 0. `AddPwrFit3` additionally iterates, trimming points where the extrapolated value drops below `MinY`, until the fitted range converges.

Sources: [glib-core/gnuplot.cpp:339-580](), [glib-core/gnuplot.h:111-118]()

### Output Methods

```
SavePng(SizeX=1000, SizeY=800, Comment)
SavePng(FNm, SizeX, SizeY, Comment, Terminal)
SaveEps(FontSz=30, Comment)
SaveEps(FNm, FontSz, Comment)
Plot(Comment)
```

`SavePng` and `SaveEps` each:
1. Call `AddCmd` to prepend the terminal and output directives.
2. Call `Pause(false)` to suppress interactive prompts.
3. Call `CreatePlotFile` to write the `.tab` and `.plt` files.
4. Call `RunGnuPlot` to execute gnuplot.
5. Remove the two appended commands from `MoreCmds` with `DelLast` so the object is reusable.

`Plot` only calls `CreatePlotFile` + `RunGnuPlot`, leaving the terminal as the gnuplot default (interactive window, with pause).

A custom terminal string can be passed via the `Terminal` parameter to `SavePng`, bypassing the default `png font arial 10` terminal line.

Sources: [glib-core/gnuplot.cpp:582-612](), [glib-core/gnuplot.h:120-126]()

### Internal File Generation

`CreatePlotFile` is the core method that serializes all state to disk:

*CreatePlotFile data flow*

```mermaid
flowchart TD
  A["CreatePlotFile(Comment)"] --> B["Sort SeriesV by length (TGpSeriesCmp)"]
  B --> C{"Series has inline data?"}
  C -- "Yes" --> D["Assign XCol/YCol/ZCol to each TGpSeries"]
  D --> E["Write .tab data file"]
  C -- "No (file reference or function)" --> F["Skip data write"]
  E --> G["Write .plt script file"]
  F --> G
  G --> H["Emit: set title, scale, grid, ranges, labels"]
  H --> I["Emit: custom MoreCmds"]
  I --> J["Emit: plot command with GetSeriesPlotStr per series"]
  J --> K["Optionally: pause -1"]
```

The `.tab` file uses tab-separated columns. Series with identical X vectors share a single X column (checked via `IsSameXCol`). Each series gets a distinct Y column, and error-bar series get an additional Z column.

Sources: [glib-core/gnuplot.cpp:768-871]()

### Batch Plotting Templates

These static template methods encapsulate the full workflow (construct, configure, add series, save PNG) into a single call:

| Method | Input | Output |
|---|---|---|
| `PlotValV(TVec<TVal1>)` | A single vector of values | Rank plot (index vs. value) |
| `PlotValV(TVec<TPair<V1,V2>>)` | Pair vector | XY scatter or line |
| `PlotValV(TVec<TTriple<V1,V2,V3>>)` | Triple vector | XY with error bars |
| `PlotValRank(THash<TKey,TVal>)` | Hash map | Values sorted descending, rank on X |
| `PlotValCntH(THash<TKey,TVal>)` | Value-count hash | Histogram, optionally as CCDF |
| `PlotValMomH(THash<TVal1,TMom>)` | Moments hash | Avg/median/min/max/std curves |
| `PlotValOverTm(TVec<TPair<TSecTm,TVal2>>)` | Time-stamped values | Time-series with formatted X axis |
| `PlotCntOverTm(THash<TSecTm,TVal2>)` | Time-count hash | Time-series (wraps `PlotValOverTm`) |

Sources: [glib-core/gnuplot.h:149-199](), [glib-core/gnuplot.h:315-663]()

### Static Data Utilities on TGnuPlot

**Exponential binning** (`MakeExpBins`) groups sorted X values into geometrically-spaced buckets and averages the Y values within each bucket. This reduces noise in power-law plots.

```
MakeExpBins(TFltPrV XYValV, TFltPrV& ExpXYValV, BinFactor=2, MinYVal=1)
MakeExpBins(TFltKdV XYValV, TFltKdV& ExpXYValV, BinFactor=2, MinYVal=1)
```

Bucket boundaries are computed by multiplying the previous boundary by `BinFactor`, stepping by 1 if no integer progress is made.

**Tab-separated save** (`SaveTs`) writes key-datum vectors or pair/triple/tuple vectors to plain text files:

```
SaveTs(TIntKdV, FNm, HeadLn)
SaveTs(TIntFltKdV, FNm, HeadLn)
SaveTs(TVec<TPair<V1,V2>>, FNm, HeadLn)      // template
SaveTs(TVec<TTriple<V1,V2,V3>>, FNm, HeadLn) // template
SaveTs(TVec<TTuple<TVal,N>>, FNm, HeadLn)    // template
```

Sources: [glib-core/gnuplot.cpp:614-663](), [glib-core/gnuplot.h:128-145]()

---

## TGUtil Class

**File:** `snap-core/util.h`, `snap-core/util.cpp`

`TGUtil` provides static functions for computing standard distribution transforms on sorted pair/key-datum vectors. The inputs are assumed to be in `(x, count)` form, sorted by x.

### Distribution Transforms

*TGUtil transform functions*

```mermaid
flowchart LR
  PDF["PdfV (input)"]
  PDF --> GetCdf["GetCdf()"]
  PDF --> GetCCdf["GetCCdf()"]
  CDF["CdfV"] --> GetPdf["GetPdf()"]
  GetCdf --> CDF
  GetCCdf --> CCDF["CCdfV"]
  GetPdf --> PDF2["PdfV (recovered)"]
```

| Method | Description | Direction of accumulation |
|---|---|---|
| `GetCdf(PdfV, CdfV)` | Cumulative distribution function | Left to right (ascending) |
| `GetCCdf(PdfV, CCdfV)` | Complementary CDF | Right to left (descending) |
| `GetPdf(CdfV, PdfV)` | Recover PDF from CDF | Right to left (differences) |
| `Normalize(PdfV)` | Divide all Y values by their sum | — |

Each has overloads for `TIntPrV`, `TFltPrV`, and `TIntFltKdV`.

Sources: [snap-core/util.h:5-29](), [snap-core/util.cpp:1-97]()

### Exponential Binning in TGUtil

`TGUtil::MakeExpBins` is a thin wrapper around `TGnuPlot::MakeExpBins`:

```
MakeExpBins(TFltPrV, TFltPrV&, BinFactor=2, MinYVal=1)
MakeExpBins(TFltKdV, TFltKdV&, BinFactor=2, MinYVal=1)
MakeExpBins(TFltV, TFltV&, BinFactor=1.01)   // index-based, not averaged
MakeExpBins(TIntV, TIntV&, BinFactor=1.01)   // index-based
```

The index-based variants (taking `TFltV`/`TIntV`) select elements at positions `0, i, floor(i*BinFactor), ...` rather than grouping and averaging — they subsample an ordered array geometrically.

Sources: [snap-core/util.cpp:99-127]()

---

## Class Relationship Diagram

*TGnuPlot and TGUtil relationships*

```mermaid
classDiagram
  class TGnuPlot {
    +TStr DataFNm
    +TStr PlotFNm
    +TStr Title
    +TStr LblX
    +TStr LblY
    +TGpScaleTy ScaleTy
    +TVec~TGpSeries~ SeriesV
    +TStrV MoreCmds
    +AddPlot() int
    +AddErrBar() int
    +AddFunc() int
    +AddLinFit() int
    +AddPwrFit() int
    +AddLogFit() int
    +AddExpFit() int
    +SavePng()
    +SaveEps()
    +Plot()
    +CreatePlotFile()
    +RunGnuPlot()
    +MakeExpBins()$
    +PlotValV()$
    +PlotValCntH()$
    +PlotValMomH()$
  }
  class TGpSeries {
    +TGpSeriesTy SeriesTy
    +TFltKdV XYValV
    +TFltV ZValV
    +TStr Label
    +TStr WithStyle
    +TStr DataFNm
    +int XCol
    +int YCol
    +int ZCol
  }
  class TGUtil {
    +GetCdf()$
    +GetCCdf()$
    +GetPdf()$
    +Normalize()$
    +MakeExpBins()$
  }
  TGnuPlot "1" *-- "N" TGpSeries : "SeriesV"
  TGUtil ..> TGnuPlot : "delegates MakeExpBins"
```

Sources: [glib-core/gnuplot.h:16-201](), [snap-core/util.h:2-30](), [snap-core/util.cpp:99-127]()

---

## Usage Example (from TGnuPlot::Test)

The `Test()` static method [glib-core/gnuplot.cpp:736-756]() demonstrates the complete workflow:

1. Construct `TGnuPlot` with a base file name and title.
2. Call `SetXYLabel` to label axes.
3. Call `AddPlot` for each data series, keeping the returned ID.
4. Call `AddErrBar` to overlay error bars.
5. Call `AddLinFit` using a series ID to overlay a fitted line.
6. Call `Plot()` for interactive display, then `SavePng()` for a file.

The `.tab` data file and `.plt` script file are both preserved on disk after `SavePng`, allowing the gnuplot script to be re-run or edited manually.

---

## RunGnuPlot Execution Logic

`RunGnuPlot` tries to locate the gnuplot executable in this order:

1. Execute `GnuPlotFNm` directly (relies on the system `PATH`).
2. If that fails, prefix `GnuPlotPath` and execute `GnuPlotPath/GnuPlotFNm`.
3. If both fail, write a diagnostic to `stderr` with instructions to set `PATH` or `TGnuPlot::GnuPlotPath`.

No exception is thrown on failure; execution continues silently.

Sources: [glib-core/gnuplot.cpp:873-893]()

---

# Page: System Utilities: Time, Unicode, OS, and JSON

# System Utilities: Time, Unicode, OS, and JSON

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glib-core/bd.cpp](glib-core/bd.cpp)
- [glib-core/http.h](glib-core/http.h)
- [glib-core/json.cpp](glib-core/json.cpp)
- [glib-core/json.h](glib-core/json.h)
- [glib-core/os.cpp](glib-core/os.cpp)
- [glib-core/os.h](glib-core/os.h)
- [glib-core/tm.cpp](glib-core/tm.cpp)
- [glib-core/tm.h](glib-core/tm.h)
- [glib-core/unicode.cpp](glib-core/unicode.cpp)
- [glib-core/unicode.h](glib-core/unicode.h)
- [glib-core/url.h](glib-core/url.h)
- [glib-core/ut.h](glib-core/ut.h)
- [snap-core/bignet.h](snap-core/bignet.h)

</details>



This page covers four utility subsystems in `glib-core` that provide platform-portable support for time representation and measurement, character encoding conversion, OS interaction, and JSON parsing/serialisation. These are low-level building blocks consumed throughout SNAP, including by graph I/O, temporal analysis, and data table operations.

For general data containers see [Core Data Structures](#9.1). For string and memory utilities see [Strings, Memory, and Random Numbers](#9.2). For file I/O streams see [File I/O, Parsing, and Compression](#9.4).

---

## Time

SNAP provides two complementary time representations and a suite of benchmarking classes. All definitions live in [glib-core/tm.h]() with implementations in [glib-core/tm.cpp]().

### Time Representations

**Class relationship overview:**

```mermaid
classDiagram
    class TTmUnit {
        <<enum>>
        "tmuUndef, tmu1Sec, tmu1Min"
        "tmu10Min, tmu15Min, tmu30Min"
        "tmu1Hour ... tmuYear"
    }
    class TTmInfo {
        +GetMonthN(MonthNm, Loc) int
        +GetMonthNm(MonthN, Loc) TStr
        +GetDayOfWeekNm(DayOfWeekN, Loc) TStr
        +GetTmUnitSecs(TmUnit) int
        +GetTmZoneDiffStr(TmZoneStr) TStr
        +GetMinMSecs() uint64
        +GetDayMSecs() uint64
    }
    class TJulianDate {
        +GetJulianDateN(d, m, y) int
        +GetCalendarDate(jdn, dd, mm, yy)
    }
    class TSecTm {
        -TUInt AbsSecs
        +IsDef() bool
        +GetYearN() int
        +GetMonthN() int
        +GetDayN() int
        +GetHourN() int
        +GetYmdTmStr() TStr
        +AddDays(Days) TSecTm
        +Round(TmUnit) TSecTm
        +GetCurTm()$ TSecTm
        +GetDtTmFromYmdHmsStr(str)$ TSecTm
    }
    class TTm {
        -TInt Year Month Day DayOfWeek
        -TInt Hour Min Sec MSec
        +IsDef() bool
        +GetStr() TStr
        +GetYMDDashStr() TStr
        +AddTime(Hours, Mins, Secs)
        +GetCurUniTm()$ TTm
        +GetDiffMSecs(Tm1, Tm2)$ uint64
        +GetTmFromMSecs(MSecs)$ TTm
        +GetDateTimeInt(...)$ uint
    }
    TSecTm ..> TTmInfo : "uses"
    TSecTm ..> TJulianDate : "uses for week rounding"
    TTm ..> TTmInfo : "uses"
    TSecTm <--> TTm : "converts"
```

Sources: [glib-core/tm.h:81-347](), [glib-core/tm.cpp:1-650]()

#### `TSecTm` — Unix-epoch seconds

`TSecTm` stores time as a `uint` of seconds since 1970-01-01 00:00 UTC, internally held as `TUInt AbsSecs` [glib-core/tm.h:83](). The sentinel value `TUInt::Mx` means "undefined" and is tested with `IsDef()`.

| Method group | Examples |
|---|---|
| Construction | `TSecTm(Year, Month, Day, Hour, Min, Sec)`, `TSecTm::GetCurTm()`, `GetDtTmFromYmdHmsStr()`, `GetDtTmFromMdyStr()` |
| String output | `GetStr()`, `GetDtYmdStr()`, `GetYmdTmStr()`, `GetDtTmSortStr()`, `GetTmStr()` |
| Component access | `GetYearN()`, `GetMonthN()`, `GetDayN()`, `GetHourN()`, `GetMinN()`, `GetSecN()` |
| Arithmetic | `AddSecs()`, `AddMins()`, `AddHours()`, `AddDays()`, `AddWeeks()`, `SubSecs()` |
| Rounding | `Round(TTmUnit)` — snaps to the nearest unit boundary |
| Conversion | `GetAbsSecs()`, implicit `operator uint()` |

The internal conversion between a calendar date and a `uint` timestamp uses a portable `MkGmTime()` function [glib-core/tm.cpp:380-405]() that avoids platform differences with `_mkgmtime`.

#### `TTm` — Structured calendar time

`TTm` stores all fields explicitly: `Year`, `Month`, `Day`, `DayOfWeek`, `Hour`, `Min`, `Sec`, `MSec` [glib-core/tm.h:215-218](). This allows millisecond precision and is used where sub-second resolution matters.

| Static method | Purpose |
|---|---|
| `GetCurUniTm()` | Current UTC time as `TTm` |
| `GetCurLocTm()` | Current local time as `TTm` |
| `GetCurUniMSecs()` | Current UTC time as `uint64` milliseconds |
| `GetMSecsFromTm(Tm)` | Convert `TTm` to milliseconds |
| `GetTmFromMSecs(MSecs)` | Convert milliseconds back to `TTm` |
| `GetDiffMSecs(Tm1, Tm2)` | Difference in milliseconds between two `TTm` values |
| `GetDiff(Tm1, Tm2, Days, Hours, Mins, Secs, MSecs)` | Structured difference |
| `GetDateTimeInt(Year, Month, Day, ...)` | Unix timestamp as `uint` |
| `GetTmFromWebLogDateTimeStr(str)` | Parse `YYYY-MM-DD HH:MM:SS.mmm` strings |
| `GetPerfTimerTicks()` / `GetPerfTimerFq()` | High-resolution performance counter |

`TTm` and `TSecTm` inter-convert: `TSecTm` has a `TSecTm(const TTm&)` constructor [glib-core/tm.h:98](), and `TTm` has a `TTm(const TSecTm&)` constructor [glib-core/tm.h:229-232]().

#### `TTmInfo` — Calendar name tables and unit conversion

`TTmInfo` is a pure static class holding lazily-initialized name vectors for months and days of the week in English (`lUs`) and Slovenian (`lSi`) locales, plus conversion tables between `TTmUnit` enum values and seconds [glib-core/tm.h:21-65]().

**`TTmUnit` enum values** (defined in [glib-core/tm.h:11-17]()):

```
tmuUndef  tmu1Sec  tmu1Min  tmu10Min  tmu15Min  tmu30Min
tmu1Hour  tmu2Hour tmu4Hour tmu6Hour  tmu12Hour
tmuDay    tmuWeek  tmuMonth tmuYear   tmuNodes   tmuEdges
```

### Time Measurement

**Profiling class hierarchy:**

```mermaid
classDiagram
    class TExeTm {
        -double LastTick
        +Tick()
        +GetSecs() double
        +GetSecInt() int
        +GetTmStr() char*
        +GetCurTm()$ char*
    }
    class TTmStopWatch {
        -int TmSoFar
        -bool RunningP
        -TExeTm ExeTm
        +Start()
        +Stop()
        +Reset(Start)
        +GetTime() int
        +GetSec() double
        +GetMSec() double
    }
    class TTmProfiler {
        -THash~TStr_TTmStopWatch~ TimerH
        +AddTimer(TimerNm) int
        +GetTimerId(TimerNm) int
        +StartTimer(TimerNm)
        +StopTimer(TimerNm)
        +GetTimerSec(TimerId) double
        +GetTimerSumSec() double
        +PrintReport(ProfileNm)
        +ResetAll()
    }
    class TTmTimer {
        -int MxMSecs
        -TTmStopWatch StopWatch
        +Restart()
        +IsTimeUp() bool
    }
    TTmStopWatch --> TExeTm : "contains"
    TTmProfiler --> TTmStopWatch : "contains per-timer"
    TTmTimer --> TTmStopWatch : "contains"
```

Sources: [glib-core/tm.h:354-446]()

#### `TExeTm` — Elapsed time since last `Tick()`

`TExeTm` wraps `clock()`. Calling `Tick()` records the current clock value; `GetSecs()` returns elapsed wall seconds. `GetTmStr()` formats the duration as `"Xs"`, `"XmYs"`, or `"XhYm"` [glib-core/tm.h:370-374]().

#### `TTmStopWatch` — Pauseable timer

`TTmStopWatch` accumulates time across multiple `Start()`/`Stop()` cycles using a running total `TmSoFar` plus the current `TExeTm` if the watch is running. `GetMSec()` returns elapsed milliseconds [glib-core/tm.h:379-396]().

#### `TTmProfiler` — Named multi-timer profiler

`TTmProfiler` manages a `THash<TStr, TTmStopWatch>` keyed on timer names. Typical usage:

```
PTmProfiler Prof = TTmProfiler::New();
int TId = Prof->AddTimer("BFS");
Prof->StartTimer(TId);
// ... work ...
Prof->StopTimer(TId);
Prof->PrintReport("MyAlgo");
```

Timers can be addressed by name (`TStr`) or by integer id for zero-overhead lookup inside tight loops [glib-core/tm.h:416-420]().

#### `TTmTimer` — Deadline timer

`TTmTimer` starts counting at construction with a maximum millisecond budget. `IsTimeUp()` returns true once the budget is exceeded. Useful for time-bounded search loops [glib-core/tm.h:432-446]().

---

## Unicode Encoding

All Unicode support is defined in [glib-core/unicode.h]() with implementations in [glib-core/unicode.cpp]().

### Class Overview

```mermaid
classDiagram
    class TUniCodec {
        +int replacementChar
        +TUnicodeErrorHandling errorHandling
        +bool strict
        +bool skipBom
        +DecodeUtf8(src, dest) size_t
        +EncodeUtf8(src, dest) size_t
        +EncodeUtf8Str(src) TStr
        +DecodeUtf16FromBytes(src, dest, bomHandling) size_t
        +DecodeUtf16FromWords(src, dest, bomHandling) size_t
        +EncodeUtf16ToWords(src, dest, insertBom) size_t
        +EncodeUtf16ToBytes(src, dest, insertBom) size_t
        +TestUtf8()
        +TestUtf16()
    }
    class TUniCaseFolding {
        -TIntH cfCommon
        -TIntH cfSimple
        -TIntH cfTurkic
        -TIntIntVH cfFull
        +Fold(src, dest, full, turkic)
        +FoldInPlace(src, turkic)
        +LoadTxt(fileName)
    }
    class TCodecBase {
        <<abstract>>
        +GetName() TStr
        +ToUnicode(src, dest) size_t
        +FromUnicode(src, dest) size_t
    }
    class "TCodecWrapper~TCodecImpl~" {
        +TCodecImpl impl
        +ToUnicode(src, dest) size_t
        +FromUnicode(src, dest) size_t
    }
    class "T8BitCodec~TEncoding~" {
        +TUnicodeErrorHandling errorHandling
        +ToUnicode(src, dest) size_t
        +FromUnicode(src, dest) size_t
    }
    TCodecBase <|-- "TCodecWrapper~TCodecImpl~"
    "TCodecWrapper~TCodecImpl~" --> "T8BitCodec~TEncoding~" : "wraps"
    TUniCodec <-- "TUniCaseFolding" : "friend"
```

Sources: [glib-core/unicode.h:14-407]()

### `TUniCodec` — UTF-8 and UTF-16 Codec

`TUniCodec` is the central encoder/decoder. It is configured through public fields:

| Field | Default | Effect |
|---|---|---|
| `errorHandling` | `uehIgnore` | How bad input is handled: `uehIgnore`, `uehThrow`, `uehReplace`, `uehAbort` |
| `replacementChar` | `0xfffd` | Unicode replacement character (U+FFFD) inserted on error when `uehReplace` |
| `strict` | `false` | If `true`, over-long UTF-8 encodings and codepoints > `0x10ffff` are errors |
| `skipBom` | `true` | Skip BOM (`0xfeff` / `0xfffe`) at the start of the source when decoding |

All encode/decode methods are templates parameterized on source and destination vector element types, allowing use with `TIntV`, `TStr`, `TChA`, and raw byte vectors [glib-core/unicode.h:131-217]().

**UTF-8 methods:**
- `DecodeUtf8(src, dest)` — decode UTF-8 bytes to Unicode codepoints
- `EncodeUtf8(src, dest)` — encode codepoints to UTF-8 bytes
- `EncodeUtf8Str(src)` — convenience wrapper returning a `TStr`

**UTF-16 methods:**
- `DecodeUtf16FromBytes(src, dest, bomHandling, defaultByteOrder)` — decode from raw bytes
- `DecodeUtf16FromWords(src, dest, bomHandling, defaultByteOrder)` — decode from 16-bit words
- `EncodeUtf16ToBytes(src, dest, insertBom, destByteOrder)` — encode to raw bytes
- `EncodeUtf16ToWords(src, dest, insertBom, destByteOrder)` — encode to 16-bit words

BOM handling is controlled by the `TUtf16BomHandling` enum: `bomAllowed`, `bomRequired`, `bomIgnored` [glib-core/unicode.h:46-52]().

### `T8BitCodec<TEncoding>` — 8-bit Encoding Families

`T8BitCodec` is a template class for converting between 8-bit legacy encodings and Unicode. Each specialization wraps a static encoding mapping class. Available predefined typedefs [glib-core/unicode.h:649-656]():

| Typedef | Encoding class |
|---|---|
| `TCodec_ISO8859_1` | `TEncoding_ISO8859_1` (Latin-1) |
| `TCodec_ISO8859_2` | `TEncoding_ISO8859_2` (Latin-2) |
| `TCodec_ISO8859_3` | `TEncoding_ISO8859_3` |
| `TCodec_ISO8859_4` | `TEncoding_ISO8859_4` |
| `TCodec_CP852` | `TEncoding_CP852` (DOS Latin-2) |
| `TCodec_CP437` | `TEncoding_CP437` (DOS US) |
| `TCodec_CP1250` | `TEncoding_CP1250` (Windows-1250) |
| `TCodec_YuAscii` | `TEncoding_YuAscii` |

`T8BitCodec::ToUnicode()` applies the encoding's static `ToUnicode(int c)` per-character mapping. `FromUnicode()` applies the inverse, handling unmappable characters according to the `errorHandling` field [glib-core/unicode.h:594-647]().

### `TCodecBase` / `TCodecWrapper` — Runtime Polymorphism

When the encoding is not known at compile time, `TCodecBase` provides an abstract interface, and `TCodecWrapper<TCodecImpl>` adapts any concrete codec into it via virtual dispatch [glib-core/unicode.h:328-406](). The `PCodecBase` smart pointer (`TPt<TCodecBase>`) enables runtime codec selection.

### `TUniCaseFolding` — Case Folding

`TUniCaseFolding` holds Unicode case-folding maps loaded from `CaseFolding.txt`. It provides `Fold()` (output to a new vector) and `FoldInPlace()` (modify the source vector). A `turkic` flag selects Turkic-language rules for uppercase I [glib-core/unicode.h:271-322]().

---

## OS Interaction

OS interaction is split across two layers. `TTm`'s static methods delegate to `TSysTm` for platform-specific implementations. `TSysProc` wraps process management. Both are declared in [glib-core/os.h]() and implemented in [glib-core/os.cpp]().

### `TSysTm` — System Time Bridge

`TSysTm` is a pure-static class that wraps Windows API (`GetSystemTime`, `GetLocalTime`, `FILETIME`) or POSIX APIs (`gettimeofday`, `gmtime_r`) transparently [glib-core/os.h:114-132](), [glib-core/os.cpp:159-309]().

| Method | Returns | Notes |
|---|---|---|
| `GetCurUniTm()` | `TTm` | Current UTC time |
| `GetCurLocTm()` | `TTm` | Current local time |
| `GetCurUniMSecs()` | `uint64` | UTC milliseconds |
| `GetCurLocMSecs()` | `uint64` | Local milliseconds |
| `GetMSecsFromTm(Tm)` | `uint64` | Convert `TTm` to ms |
| `GetTmFromMSecs(MSecs)` | `TTm` | Convert ms to `TTm` |
| `GetMSecsFromOsStart()` | `uint` | Milliseconds since OS boot |
| `GetProcessMSecs()` | `uint64` | CPU time used by this process |
| `GetThreadMSecs()` | `uint64` | CPU time used by this thread |
| `GetPerfTimerFq()` | `uint64` | High-res timer frequency |
| `GetPerfTimerTicks()` | `uint64` | High-res timer tick count |
| `GetLocTmFromUniTm(Tm)` | `TTm` | UTC → local conversion |
| `GetUniTmFromLocTm(Tm)` | `TTm` | Local → UTC conversion |

On Linux/macOS, `Epoch2Ft()` and `Ft2Epoch()` helper functions convert between Unix epoch and Windows FILETIME 100-ns intervals [glib-core/os.cpp:576-589]().

### `TSysProc` — Process Management

`TSysProc` provides static process utilities. On Windows it uses `CreateProcess` / `SetPriorityClass`; on Unix it uses POSIX equivalents [glib-core/os.h:15-21](), [glib-core/os.h:207-213]().

| Method | Platform | Purpose |
|---|---|---|
| `Sleep(MSecs)` | Both | Sleep current thread |
| `GetExeFNm()` | Both | Path of current executable |
| `SetLowPriority()` | Windows | Set `IDLE_PRIORITY_CLASS` |
| `ExeProc(ExeFNm, ParamStr)` | Windows | Launch and wait for subprocess |

### `TSysMemStat` — Memory Status (Windows only)

`TSysMemStat` wraps `MEMORYSTATUSEX` and provides formatted strings for physical and virtual memory usage [glib-core/os.h:25-63]():

- `GetLoad()` — percent of memory in use
- `GetTotalPhys()` / `GetAvailPhys()` — physical RAM bytes
- `GetTotalPageFile()` / `GetAvailPageFile()` — page file bytes
- `GetLoadStr()`, `GetUsageStr()`, `GetInfoStr()` — formatted strings for logging

### `TStdIOPipe` — Subprocess I/O Pipes

`TStdIOPipe` creates a subprocess and provides bidirectional pipe I/O. On Windows it uses `CreatePipe` and `CreateProcess` [glib-core/os.h:176-191](); a Linux port exists [glib-core/os.h:248-262]() but is noted as incomplete.

```
TStdIOPipe Pipe("my-tool --args");
Pipe.Write("input\n");
char Buf[1024];
int N = Pipe.Read(Buf, sizeof(Buf));
```

### `TRegKey` — Windows Registry (Windows only)

`TRegKey` wraps `HKEY` handles and provides `GetKeyNmV()` and `GetValV()` to enumerate sub-keys and `REG_SZ` values [glib-core/os.h:151-173](). Factory methods include `GetClassesRootKey()`, `GetCurrentUserKey()`, `GetLocalMachineKey()`.

---

## JSON

JSON support is implemented in [glib-core/json.h]() and [glib-core/json.cpp]().

### `TJsonVal` — JSON Value Node

`TJsonVal` represents a single JSON value of any type. Each instance holds a `TJsonValType` discriminator and the appropriate payload:

| `TJsonValType` | Payload field(s) | Description |
|---|---|---|
| `jvtNull` | — | JSON `null` |
| `jvtBool` | `TBool Bool` | JSON `true` / `false` |
| `jvtNum` | `TFlt Num` | JSON number (stored as `double`) |
| `jvtStr` | `TStr Str` | JSON string |
| `jvtArr` | `TJsonValV ValV` | JSON array |
| `jvtObj` | `THash<TStr, PJsonVal> KeyValH` | JSON object |
| `jvtUndef` | — | Not yet assigned |

`TJsonVal` is always heap-allocated and accessed through the `PJsonVal` smart pointer. Objects cannot be copied (copy/assign are deleted via `UndefCopyAssign`) [glib-core/json.h:17]().

### Construction

**Factory methods for leaf types:**

```
PJsonVal v1 = TJsonVal::NewNull();
PJsonVal v2 = TJsonVal::NewBool(true);
PJsonVal v3 = TJsonVal::NewNum(3.14);
PJsonVal v4 = TJsonVal::NewStr("hello");
```

**Factory methods for arrays:**

```
PJsonVal arr = TJsonVal::NewArr();
arr->AddToArr(TJsonVal::NewNum(1));
arr->AddToArr(TJsonVal::NewStr("x"));

// Convenience overloads for homogeneous vectors:
PJsonVal fromIntV  = TJsonVal::NewArr(IntV);   // TIntV
PJsonVal fromFltV  = TJsonVal::NewArr(FltV);   // TFltV
PJsonVal fromStrV  = TJsonVal::NewArr(StrV);   // TStrV
PJsonVal fromFltPr = TJsonVal::NewArr(FltPr);  // TFltPr (two-element array)
```

**Factory methods for objects:**

```
PJsonVal obj = TJsonVal::NewObj();
obj->AddToObj("count", 42);
obj->AddToObj("label", TStr("foo"));
obj->AddToObj("flag", true);

// Single-key shorthand:
PJsonVal obj2 = TJsonVal::NewObj("key", TJsonVal::NewNum(7));
```

`AddToObj(const PJsonVal& Val)` merges all key-value pairs from another object into the current one [glib-core/json.cpp:31-37]().

### Reading Values

Type-check before reading:

```
if (val->IsObj() && val->IsObjKey("count")) {
    double n = val->GetObjNum("count");
}
```

| Accessor | Required type | Returns |
|---|---|---|
| `GetBool()` | `jvtBool` | `bool` |
| `GetNum()` | `jvtNum` | `double` |
| `GetStr()` | `jvtStr` | `TStr` |
| `GetArrVals()` | `jvtArr` | `int` element count |
| `GetArrVal(N)` | `jvtArr` | `PJsonVal` at index N |
| `GetObjKeys()` | `jvtObj` | `int` key count |
| `GetObjKeyVal(N, Key, Val)` | `jvtObj` | key/value by index |
| `GetObjKey(Key)` | `jvtObj` | `PJsonVal` by key name |
| `GetObjBool(Key, DefBool)` | `jvtObj` | `bool` with default |
| `GetObjNum(Key, DefNum)` | `jvtObj` | `double` with default |
| `GetObjStr(Key, DefStr)` | `jvtObj` | `TStr` with default |

The `GetObjBool/Num/Str(Key, Default)` overloads silently return the default when the key is absent, avoiding an assertion failure [glib-core/json.cpp:90-118]().

### Parsing and Serialisation

```mermaid
flowchart LR
    A["TStr / PSIn (JSON text)"]
    B["TILx (lexer)"]
    C["TJsonVal::GetValFromLx()"]
    D["PJsonVal (in-memory tree)"]
    E["TJsonVal::GetChAFromVal()"]
    F["TChA / TStr (JSON text)"]

    A -->|"GetValFromStr / GetValFromSIn"| B
    B --> C
    C --> D
    D -->|"GetStrFromVal / SaveStr"| E
    E --> F
```

Sources: [glib-core/json.cpp:120-285](), [glib-core/json.h:108-117]()

**Parsing:**

- `TJsonVal::GetValFromStr(JsonStr)` — parse a `TStr` containing JSON
- `TJsonVal::GetValFromSIn(SIn)` — parse from a `PSIn` stream
- `TJsonVal::GetValFromLx(Lx)` — low-level recursive-descent parse from an open `TILx` lexer

The parser handles `null`, `true`, `false`, numbers, quoted strings, arrays, and objects recursively. Errors are caught via `PExcept` and result in an undefined-type `TJsonVal` rather than propagating an exception [glib-core/json.cpp:166-181]().

**Serialisation:**

- `TJsonVal::GetStrFromVal(Val)` — serialise any `PJsonVal` tree to a `TStr`
- `Val->SaveStr()` — instance method equivalent
- `TJsonVal::GetChAFromVal(Val, ChA)` — serialise into an existing `TChA` buffer

String values are escaped using `AddEscapeChAFromStr()` [glib-core/json.cpp:188-240](), which:
- Emits `\\`, `\"`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t` for ASCII control and reserved characters
- If `TUnicodeDef` is initialised, decodes the input as UTF-8 first and emits `\uXXXX` escapes for codepoints ≥ 0x80
- Otherwise falls back to `\uXX` escapes for high bytes

**Binary serialisation:** `TJsonVal` supports SNAP's standard `TSIn`/`TSOut` binary format via its constructor `TJsonVal(TSIn& SIn)` and `Save(TSOut& SOut)` [glib-core/json.cpp:3-12]().

---

## Component Relationships

The diagram below shows how these four subsystems relate to each other and to the rest of glib-core:

```mermaid
flowchart TD
    subgraph "glib-core/tm.h + tm.cpp"
        TSecTm["TSecTm\n(uint seconds since epoch)"]
        TTm["TTm\n(structured calendar fields)"]
        TExeTm["TExeTm\n(clock-based timer)"]
        TTmStopWatch["TTmStopWatch\n(pauseable accumulator)"]
        TTmProfiler["TTmProfiler\n(named timer set)"]
        TTmInfo["TTmInfo\n(name/unit tables)"]
    end

    subgraph "glib-core/unicode.h + unicode.cpp"
        TUniCodec["TUniCodec\n(UTF-8/UTF-16 encode/decode)"]
        T8BitCodec["T8BitCodec~TEncoding~\n(ISO-8859-x, CP-xxx)"]
        TCodecBase["TCodecBase\n(abstract runtime codec)"]
        TUniCaseFolding["TUniCaseFolding\n(case folding tables)"]
    end

    subgraph "glib-core/os.h + os.cpp"
        TSysTm["TSysTm\n(platform time bridge)"]
        TSysProc["TSysProc\n(process management)"]
        TSysMemStat["TSysMemStat\n(memory status, Win)"]
        TStdIOPipe["TStdIOPipe\n(subprocess pipes)"]
    end

    subgraph "glib-core/json.h + json.cpp"
        TJsonVal["TJsonVal\n(JSON value tree)"]
    end

    TSysTm -->|"GetCurUniTm returns"| TTm
    TTm -->|"converts to/from"| TSecTm
    TTmStopWatch -->|"uses"| TExeTm
    TTmProfiler -->|"contains"| TTmStopWatch
    TJsonVal -->|"escape uses TUnicodeDef (TUniCodec)"| TUniCodec
    TCodecBase -->|"wraps"| T8BitCodec
```

Sources: [glib-core/tm.h](), [glib-core/os.h](), [glib-core/unicode.h](), [glib-core/json.h]()

---

# Page: Linear Algebra

# Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Makefile.exmain](examples/Makefile.exmain)
- [examples/lshtest/Makefile.ex](examples/lshtest/Makefile.ex)
- [glib-core/html.cpp](glib-core/html.cpp)
- [glib-core/linalg.cpp](glib-core/linalg.cpp)
- [glib-core/linalg.h](glib-core/linalg.h)
- [glib-core/lx.cpp](glib-core/lx.cpp)
- [glib-core/shash.h](glib-core/shash.h)
- [glib-core/xfl.cpp](glib-core/xfl.cpp)
- [glib-core/xfl.h](glib-core/xfl.h)
- [glib-core/xml.cpp](glib-core/xml.cpp)

</details>



This page documents the linear algebra primitives provided in `glib-core/linalg.h` and `glib-core/linalg.cpp`. These facilities cover dense and sparse vector operations, matrix abstractions, numerical decompositions (Cholesky, LU, SVD, eigendecomposition), and sigmoid fitting. They underpin algorithms elsewhere in SNAP that require numerical computation, such as the centrality measures in [Centrality Measures](#5.5), node embeddings in [node2vec](#8.4), and community detection in [AGM](#8.1).

For statistical utilities built on top of these primitives (regression, correlation, histograms), see [Mathematical and Statistical Utilities](#9.3).

---

## Core Types

The linear algebra layer is built on three fundamental types defined in `glib-core/ds.h`:

| Type | Meaning | Typical Use |
|---|---|---|
| `TFltV` | `TVec<TFlt>` — dense float vector | Dense vector storage and arithmetic |
| `TFltVV` | `TVec<TVec<TFlt>>` — dense float matrix | Dense matrix storage; indexed as `A(row,col)` |
| `TIntFltKdV` | `TVec<TKeyDat<TInt,TFlt>>` — sorted (index, value) pairs | Sparse vector representation |

A sparse vector in `TIntFltKdV` form is a sorted list of `(key, dat)` pairs where `key` is the dimension index and `dat` is the value. Only non-zero entries are stored. This representation is used throughout `TLinAlg` and all sparse matrix classes.

---

## Class Hierarchy

**Class hierarchy for matrix abstractions:**

```mermaid
classDiagram
    class TMatrix {
        -bool Transposed
        +Multiply(B, ColId, Result)
        +Multiply(Vec, Result)
        +MultiplyT(B, ColId, Result)
        +MultiplyT(Vec, Result)
        +GetRows() int
        +GetCols() int
        +Transpose()
    }
    class TSparseColMatrix {
        +int RowN
        +int ColN
        +TVec~TIntFltKdV~ ColSpVV
        +Save(SOut)
        +Load(SIn)
    }
    class TSparseRowMatrix {
        +int RowN
        +int ColN
        +TVec~TIntFltKdV~ RowSpVV
        +Save(SOut)
        +Load(SIn)
    }
    class TFullColMatrix {
        +int RowN
        +int ColN
        +TVec~TFltV~ ColV
        +Save(SOut)
        +Load(SIn)
    }
    TMatrix <|-- TSparseColMatrix
    TMatrix <|-- TSparseRowMatrix
    TMatrix <|-- TFullColMatrix
```

Sources: [glib-core/linalg.h:1-152]()

---

## TMatrix — Abstract Matrix Interface

`TMatrix` ([glib-core/linalg.h:8-50]()) is the abstract base class for all matrix types. It manages a `Transposed` flag and dispatches multiplication calls accordingly, so calling `Transpose()` on any matrix subclass swaps the roles of `Multiply` and `MultiplyT` without copying data.

Subclasses must implement four protected pure-virtual methods:

- `PMultiply(const TFltVV& B, int ColId, TFltV& Result)` — `Result = A * B(:,ColId)`
- `PMultiply(const TFltV& Vec, TFltV& Result)` — `Result = A * Vec`
- `PMultiplyT(const TFltVV& B, int ColId, TFltV& Result)` — `Result = A' * B(:,ColId)`
- `PMultiplyT(const TFltV& Vec, TFltV& Result)` — `Result = A' * Vec`

The public `Multiply` and `MultiplyT` methods check `Transposed` and delegate to the appropriate private method.

Sources: [glib-core/linalg.h:8-50]()

---

## Concrete Matrix Classes

### TSparseColMatrix

[glib-core/linalg.h:53-85]()

Stores the matrix column-by-column. `ColSpVV[j]` is a `TIntFltKdV` giving the non-zero entries in column `j`.

Construction:
```cpp
TSparseColMatrix(TVec<TIntFltKdV> ColSpVV, int RowN, int ColN)
```

The `PMultiply(Vec, Result)` iterates over each column, multiplying the sparse column entries by the corresponding scalar from `Vec` and accumulating into `Result` ([glib-core/linalg.cpp:15-25]()).

A Matlab-style sparse file (`row col val`, 1-indexed) can be loaded via `TSparseRowMatrix(const TStr& MatlabMatrixFNm)`, which the row-based variant also supports.

### TSparseRowMatrix

[glib-core/linalg.h:88-121]()

Stores the matrix row-by-row. `RowSpVV[i]` is a `TIntFltKdV` for row `i`.

Supports construction from a Matlab sparse matrix file [glib-core/linalg.cpp:53-77]():
```
row col value
```
with 1-based indexing. The file is read, sorted, and used to populate `RowSpVV`.

### TFullColMatrix

[glib-core/linalg.h:124-152]()

Stores the matrix as a vector of full dense columns: `ColV[j]` is a `TFltV`. Construction from a Matlab ASCII matrix file (saved with `save -ascii`) is supported [glib-core/linalg.cpp:125-131]().

Multiply delegates to `TLinAlg::DotProduct` and `TLinAlg::AddVec` [glib-core/linalg.cpp:133-161]().

Sources: [glib-core/linalg.h:53-152](), [glib-core/linalg.cpp:3-161]()

---

## TLinAlg — Basic Linear Algebra Operations

`TLinAlg` ([glib-core/linalg.h:156-287]()) is a purely static utility class. All methods operate on `TFltV`, `TFltVV`, or `TIntFltKdV`.

**Operation summary:**

```mermaid
graph LR
    subgraph "Dot Products"
        DP1["DotProduct(TFltV, TFltV)"]
        DP2["DotProduct(TFltVV, col, TFltVV, col)"]
        DP3["DotProduct(TIntFltKdV, TIntFltKdV)"]
        DP4["DotProduct(TFltV, TIntFltKdV)"]
    end
    subgraph "Vector Arithmetic"
        LC["LinComb(p, x, q, y, z)"]
        AV["AddVec(k, x, y, z)"]
        SV["SumVec(x)"]
        MS["MultiplyScalar(k, x, y)"]
    end
    subgraph "Norms"
        N2["Norm2(TFltV)"]
        NM["Norm(TFltV)"]
        NL1["NormL1(TFltV)"]
        NLI["NormLinf(TFltV)"]
    end
    subgraph "Matrix Operations"
        MUL["Multiply(A, x, y)"]
        MULT["MultiplyT(A, x, y)"]
        GEMM["Gemm(alpha, A, B, beta, C, D, flags)"]
        TR["Transpose(A, B)"]
        INV["Inverse(A, B, DecompType)"]
    end
    subgraph "Orthogonalization"
        GS1["GS(TVec~TFltV~)"]
        GS2["GS(TFltVV)"]
    end
```

Sources: [glib-core/linalg.h:156-287](), [glib-core/linalg.cpp:164-643]()

### Dot Products

| Signature | Description |
|---|---|
| `DotProduct(TFltV& x, TFltV& y)` | `<x, y>` for dense vectors |
| `DotProduct(TFltVV& X, ColIdX, TFltVV& Y, ColIdY)` | `<X[:,ColIdX], Y[:,ColIdY]>` |
| `DotProduct(TFltVV& X, ColId, TFltV& Vec)` | `<X[:,ColId], Vec>` |
| `DotProduct(TIntFltKdV& x, TIntFltKdV& y)` | Sparse-sparse dot product via merge |
| `DotProduct(TFltV& x, TIntFltKdV& y)` | Dense-sparse dot product |
| `DotProduct(TFltVV& X, ColId, TIntFltKdV& y)` | Matrix column vs. sparse vector |

The sparse-sparse `DotProduct` uses a two-pointer merge, assuming both vectors are sorted by key [glib-core/linalg.cpp:189-198]().

### Vector Arithmetic

- `LinComb(p, x, q, y, z)` — `z = p*x + q*y`
- `ConvexComb(p, x, y, z)` — `z = p*x + (1-p)*y`
- `AddVec(k, x, y, z)` — `z = k*x + y`, overloaded for dense and sparse `x`
- `AddVec(k, x, y)` — in-place `y += k*x` for sparse `x`
- `SumVec(x)` — sum of all elements
- `MultiplyScalar(k, x, y)` — `y = k*x`, for both dense and sparse `x`

### Norms and Normalization

| Method | Formula |
|---|---|
| `Norm2(x)` | `‖x‖²` (L2 squared) |
| `Norm(x)` | `‖x‖` (L2) |
| `Normalize(x)` | `x ← x / ‖x‖` |
| `NormL1(x)` | `Σ|xᵢ|` |
| `NormalizeL1(x)` | `x ← x / ‖x‖₁` |
| `NormLinf(x)` | `max|xᵢ|` |
| `NormalizeLinf(x)` | `x ← x / ‖x‖∞` |

All three norm types are available for both `TFltV` and `TIntFltKdV`. `Norm2` for a column of `TFltVV` delegates to the column–column dot product.

### Matrix–Vector Multiplication

- `Multiply(A, x, y)` — `y = A*x`
- `Multiply(A, x, C, ColId)` — `C[:,ColId] = A*x`
- `Multiply(A, B, ColId, y)` — `y = A*B[:,ColId]`
- `MultiplyT(A, x, y)` — `y = A'*x`
- `Multiply(A, B, C)` — full matrix product `C = A*B`

### GEMM

`Gemm(alpha, A, B, beta, C, D, TransposeFlags)` computes:

```
D = alpha * op(A) * op(B) + beta * op(C)
```

where `op()` is optionally transpose, controlled by `TransposeFlags` which is a bitfield of `TLinAlgGemmTranspose`:

| Flag | Value | Meaning |
|---|---|---|
| `GEMM_NO_T` | 0 | No transpose |
| `GEMM_A_T` | 1 | Transpose A |
| `GEMM_B_T` | 2 | Transpose B |
| `GEMM_C_T` | 4 | Transpose C |

[glib-core/linalg.cpp:492-537]()

### Matrix Inverse

`Inverse(A, B, DecompType)` computes `B = A⁻¹`. The only currently supported `DecompType` is `DECOMP_SVD`, which calls `InverseSVD`.

`InverseSVD` performs the pseudoinverse via SVD: decomposes `M = U·S·V'`, inverts each singular value, and computes `M⁻¹ = V · S⁻¹ · U'` [glib-core/linalg.cpp:555-582]().

### Gram-Schmidt Orthogonalization

Two overloads of `GS`:

- `GS(TVec<TFltV>& Q)` — orthogonalizes a list of dense vectors in-place [glib-core/linalg.cpp:584-596]()
- `GS(TFltVV& Q)` — orthogonalizes columns of a dense matrix in-place [glib-core/linalg.cpp:598-609]()

Both use classical (non-stabilized) Gram-Schmidt.

Sources: [glib-core/linalg.h:156-287](), [glib-core/linalg.cpp:164-643]()

---

## TNumericalStuff — Dense Numerical Decompositions

`TNumericalStuff` ([glib-core/linalg.h:300-398]()) provides implementations derived from *Numerical Recipes* for decompositions of dense `TFltVV` matrices.

```mermaid
graph TD
    A["TNumericalStuff"]
    A --> B["SymetricToTridiag(a, n, d, e)\nHouseholder reduction to tridiagonal"]
    A --> C["EigSymmetricTridiag(d, e, n, z)\nQL algorithm for eigenvalues/eigenvectors"]
    A --> D["CholeskyDecomposition(A, p)\nA = L L^T for symmetric positive-definite"]
    A --> E["CholeskySolve(A, p, b, x)\nSolve A x = b using Cholesky factors"]
    A --> F["SolveSymetricSystem(A, b, x)\nCholesky decompose then solve"]
    A --> G["LUDecomposition(A, indx, d)\nLU decomposition with partial pivoting"]
    A --> H["LUSolve(A, indx, b)\nForward/back-solve with LU factors"]
    A --> I["SolveLinearSystem(A, b, x)\nLU decompose then solve"]
    A --> J["InverseSymetric(A)\nInverse of symmetric positive-definite A"]
    A --> K["InverseTriagonal(A)\nInverse of upper triangular A"]
```

Sources: [glib-core/linalg.h:300-398](), [glib-core/linalg.cpp:645-1020]()

| Method Group | Key Methods |
|---|---|
| Symmetric eigendecomposition | `SymetricToTridiag`, `EigSymmetricTridiag` |
| Cholesky | `CholeskyDecomposition`, `CholeskySolve`, `SolveSymetricSystem`, `InverseSymetric`, `InverseSubstitute` |
| LU | `LUDecomposition`, `LUSolve`, `SolveLinearSystem` |
| Triangular | `InverseTriagonal` |

Errors in numerical computation throw `TNSException` (a subclass of `TExcept`) via `nrerror`.

---

## TSparseSVD — Lanczos-Based Sparse SVD

`TSparseSVD` ([glib-core/linalg.h:407-449]()) computes a partial SVD of a `TMatrix` subclass (i.e., any of the concrete matrix classes) using the Lanczos algorithm, which is appropriate for large sparse matrices where only the top-k singular values/vectors are needed.

**Data flow for sparse SVD:**

```mermaid
flowchart LR
    Input["TMatrix subclass\n(TSparseColMatrix,\nTSparseRowMatrix,\nTFullColMatrix)"]
    LSVD["TSparseSVD::LanczosSVD\n(NumSV, Iters, ReOrtoType)"]
    Out1["TFltV SgnValV\n(singular values)"]
    Out2["TFltVV LeftSgnVecVV\n(left singular vectors)"]
    Out3["TFltVV RightSgnVecVV\n(right singular vectors)"]
    ATA["MultiplyATA\n(computes A\\'*A*v internally)"]
    Input --> LSVD
    LSVD --> ATA
    ATA --> LSVD
    LSVD --> Out1
    LSVD --> Out2
    LSVD --> Out3
```

Sources: [glib-core/linalg.h:407-449](), [glib-core/linalg.cpp:1021-1400]()

### Methods

| Method | Description |
|---|---|
| `SimpleLanczos(Matrix, NumEig, EigValV, DoLocalReortoP, SvdMatrixProductP)` | Basic Lanczos for eigenvalues only |
| `Lanczos(Matrix, NumEig, Iters, ReOrtoType, EigValV, EigVecVV, SvdMatrixProductP)` | Full Lanczos with reorthogonalization |
| `Lanczos2(Matrix, MaxNumEig, MaxSecs, ReOrtoType, EigValV, EigVecVV, SvdMatrixProductP)` | Time-bounded Lanczos |
| `SimpleLanczosSVD(Matrix, CalcSV, SngValV, DoLocalReortoP)` | Singular values only |
| `LanczosSVD(Matrix, NumSV, Iters, ReOrtoType, SgnValV, LeftSgnVecVV, RightSgnVecVV)` | Full SVD |
| `OrtoIterSVD(Matrix, NumSV, IterN, SgnValV)` | Slow orthogonal iteration fallback |
| `Project(Vec, U, ProjVec)` | Project a sparse vector onto columns of U |

The `TSpSVDReOrtoType` enum controls reorthogonalization strategy:

| Value | Behavior |
|---|---|
| `ssotNoOrto` | No reorthogonalization |
| `ssotSelective` | Selective reorthogonalization |
| `ssotFull` | Full reorthogonalization at each step |

When `SvdMatrixProductP` is true, the methods operate on `A'*A` internally, enabling SVD via eigendecomposition of the product matrix.

Sources: [glib-core/linalg.h:406-449]()

---

## TSigmoid — Sigmoid Curve Fitting

`TSigmoid` ([glib-core/linalg.h:452-490]()) fits the function `y = 1 / (1 + exp(-A*x + B))` to a dataset of `(z, y)` pairs supplied as `TFltIntKdV`.

Construction:
- `TSigmoid(double A_, double B_)` — directly set parameters
- `TSigmoid(const TFltIntKdV& data)` — fit parameters using gradient descent to minimize the negative log-likelihood

Methods:
- `GetVal(double x)` — evaluate sigmoid at `x`
- `GetSigmoidAB(double& A_, double& B_)` — retrieve fitted parameters

---

## TLAMisc — Utility Functions

`TLAMisc` ([glib-core/linalg.h:492-540](), implementation in [glib-core/linalg.cpp]()) provides I/O and display helpers:

| Method | Description |
|---|---|
| `SaveMatlabTFltVV(FNm, A)` | Save `TFltVV` in Matlab ASCII format |
| `LoadMatlabTFltVV(FNm, ColV)` | Load Matlab ASCII matrix into column vector |
| `PrintTFltV(Vec, VecNm)` | Print dense vector |
| `PrintTFltVV(A, MatNm)` | Print dense matrix |
| `PrintSpMat(A, MatNm)` | Print `TSparseColMatrix` |
| `FillRnd(A)` | Fill `TFltVV` with random values |

Sources: [glib-core/linalg.h:492-540]()

---

## TSparseOpsIntFlt — Sparse Vector Set Operations

`TSparseOpsIntFlt` provides operations on two `TIntFltKdV` vectors treated as sparse vectors with sorted integer keys:

| Method | Description |
|---|---|
| `SparseMerge(x, y, z)` | `z = x + y` (merge non-zero entries) |
| `SparseLinComb(p, x, q, y, z)` | `z = p*x + q*y` for sparse vectors |

These are used internally by `TLinAlg::AddVec` for sparse-sparse addition [glib-core/linalg.cpp:275-277]().

Sources: [glib-core/linalg.cpp:275-277]()

---

## Component Map

**Mapping system names to code entities in linalg:**

```mermaid
flowchart TB
    subgraph "glib-core/linalg.h + linalg.cpp"
        TM["TMatrix\n(abstract base)"]
        SCM["TSparseColMatrix\nColSpVV: TVec~TIntFltKdV~"]
        SRM["TSparseRowMatrix\nRowSpVV: TVec~TIntFltKdV~"]
        FCM["TFullColMatrix\nColV: TVec~TFltV~"]
        TLA["TLinAlg\n(static methods)"]
        TNS["TNumericalStuff\n(dense decompositions)"]
        TSVD["TSparseSVD\n(Lanczos SVD)"]
        TSig["TSigmoid\n(curve fitting)"]
        TLAMisc["TLAMisc\n(I/O helpers)"]
        SpOps["TSparseOpsIntFlt\n(sparse merge/lincomb)"]
        TM --> SCM
        TM --> SRM
        TM --> FCM
        TSVD --> TM
        TLA --> SpOps
    end
    subgraph "Consumers"
        Centr["centr.h\n(PageRank, eigenvector centrality)"]
        N2V["word2vec.cpp\n(node2vec embeddings)"]
        AGM["agm*.cpp\n(community detection)"]
        Motif["motifcluster.cpp\n(MAPPR)"]
    end
    TLA --> Centr
    TSVD --> Centr
    TLA --> N2V
    TLA --> AGM
    TLA --> Motif
```

Sources: [glib-core/linalg.h:1-540](), [glib-core/linalg.cpp:1-1400]()