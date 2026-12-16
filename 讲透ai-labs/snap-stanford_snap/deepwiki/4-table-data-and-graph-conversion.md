<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 4 Table Data and Graph Conversion · fetched 2026-11-19 -->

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

