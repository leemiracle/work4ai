<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 8 Advanced Algorithms (snap-adv) · fetched 2026-11-19 -->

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

