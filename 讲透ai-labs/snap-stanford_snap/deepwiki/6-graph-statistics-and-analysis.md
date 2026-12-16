<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 6 Graph Statistics and Analysis · fetched 2026-11-19 -->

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

