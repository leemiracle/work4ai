<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNE · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/classify.py](src/openne/classify.py)
- [src/openne/graph.py](src/openne/graph.py)

</details>



This page describes the internal structure of the `openne` Python package: how execution flows from the CLI entry point through graph loading, algorithm dispatch, and optional evaluation. It focuses on the three foundational modules — `__main__.py`, `graph.py`, and `classify.py` — and explains how they connect to the algorithm modules.

- For details on individual algorithm implementations, see [Embedding Algorithms](#3).
- For the user-facing CLI reference, see [Command-Line Interface](#1.2).
- For the `Graph` class internals, see [Graph Data Model](#2.1).
- For the evaluation framework internals, see [Evaluation Framework](#2.2).

---

## Package Structure

The `openne` package lives under `src/openne/`. The table below lists the roles of every module:

| Module | Role |
|---|---|
| `__main__.py` | Entry point, argument parsing, algorithm dispatch, evaluation trigger |
| `graph.py` | Graph data model and file I/O |
| `classify.py` | Node classification evaluation utilities |
| `node2vec.py` | DeepWalk / node2vec algorithm |
| `line.py` | LINE algorithm |
| `hope.py` | HOPE algorithm |
| `lap.py` | Laplacian Eigenmaps |
| `lle.py` | LLE algorithm |
| `gf.py` | Graph Factorization |
| `sdne.py` | SDNE algorithm |
| `tadw.py` | TADW algorithm |
| `grarep.py` | GraRep algorithm |
| `gcn/gcnAPI.py` | GCN algorithm |

Sources: [src/openne/__main__.py:1-20]()

---

## Module Dependency Diagram

**Figure 1: Module imports and ownership in `openne`**

```mermaid
graph TD
    main["__main__.py\n(entry point)"]

    subgraph data["Data Layer"]
        graph["graph.py\nGraph"]
    end

    subgraph eval["Evaluation Layer"]
        classify["classify.py\nClassifier, TopKRanker,\nread_node_label"]
    end

    subgraph algos["Algorithm Modules"]
        n2v["node2vec.py\nNode2vec"]
        lineMod["line.py\nLINE"]
        hopeMod["hope.py\nHOPE"]
        lapMod["lap.py\nLaplacianEigenmaps"]
        lleMod["lle.py\nLLE"]
        gfMod["gf.py\nGraphFactorization"]
        sdneMod["sdne.py\nSDNE"]
        tadwMod["tadw.py\nTADW"]
        gcnMod["gcn/gcnAPI.py\nGCN"]
        grarepMod["grarep.py\nGraRep"]
    end

    main --> graph
    main --> classify
    main --> n2v
    main --> lineMod
    main --> hopeMod
    main --> lapMod
    main --> lleMod
    main --> gfMod
    main --> sdneMod
    main --> tadwMod
    main --> gcnMod
    main --> grarepMod

    n2v --> graph
    lineMod --> graph
    hopeMod --> graph
    lapMod --> graph
    lleMod --> graph
    gfMod --> graph
    sdneMod --> graph
    tadwMod --> graph
    gcnMod --> graph
    grarepMod --> graph
```

Sources: [src/openne/__main__.py:1-20]()

---

## End-to-End Execution Flow

When invoked as `python -m openne`, Python executes `__main__.py`. The `parse_args()` function builds the argument namespace, and `main(args)` orchestrates the full pipeline.

**Figure 2: Runtime execution flow through code entities**

```mermaid
sequenceDiagram
    participant CLI as "python -m openne"
    participant main as "__main__.main()"
    participant parseArgs as "__main__.parse_args()"
    participant Graph as "graph.Graph"
    participant AlgoModule as "Algorithm (e.g. Node2vec, LINE, ...)"
    participant Classifier as "classify.Classifier"
    participant readLabel as "classify.read_node_label()"

    CLI->>parseArgs: "parse CLI arguments"
    parseArgs-->>CLI: "args namespace"
    CLI->>main: "main(args)"
    main->>Graph: "Graph()"
    main->>Graph: "read_adjlist() or read_edgelist()"
    Note over Graph: "Builds nx.DiGraph,\npopulates look_up_dict / look_back_list"
    main->>Graph: "read_node_label() [optional]"
    main->>Graph: "read_node_features() [optional: tadw, gcn]"
    main->>AlgoModule: "Instantiate with graph=g"
    AlgoModule-->>main: "model (has .vectors and .save_embeddings)"
    main->>AlgoModule: "model.save_embeddings(args.output)"
    main->>readLabel: "read_node_label(args.label_file)"
    readLabel-->>main: "X, Y"
    main->>Classifier: "Classifier(vectors=model.vectors, clf=LogisticRegression())"
    main->>Classifier: "clf.split_train_evaluate(X, Y, args.clf_ratio)"
    Classifier-->>main: "F1 results dict"
```

Sources: [src/openne/__main__.py:108-181]()

---

## The `main()` Function: Dispatcher Logic

The `main()` function in [src/openne/__main__.py:108-181]() is the central dispatcher. Its logic follows three sequential phases:

### Phase 1: Graph Loading

```
g = Graph()
if args.graph_format == 'adjlist':  → g.read_adjlist(filename)
elif args.graph_format == 'edgelist': → g.read_edgelist(filename, weighted, directed)
```

Optionally, for methods that need them:
- `g.read_node_label(args.label_file)` — attaches label attributes to nodes
- `g.read_node_features(args.feature_file)` — attaches feature vectors to nodes

Sources: [src/openne/__main__.py:109-117]()

### Phase 2: Algorithm Dispatch

The `--method` argument selects the algorithm. Each branch instantiates the corresponding class, passing the `Graph` object and method-specific hyperparameters. The full dispatch table is:

| `--method` value | Class instantiated | Module |
|---|---|---|
| `node2vec` | `node2vec.Node2vec` | `node2vec.py` |
| `deepWalk` | `node2vec.Node2vec` (with `dw=True`) | `node2vec.py` |
| `line` | `line.LINE` | `line.py` |
| `tadw` | `tadw.TADW` | `tadw.py` |
| `gcn` | `gcnAPI.GCN` | `gcn/gcnAPI.py` |
| `grarep` | `GraRep` | `grarep.py` |
| `lle` | `lle.LLE` | `lle.py` |
| `hope` | `hope.HOPE` | `hope.py` |
| `sdne` | `sdne.SDNE` | `sdne.py` |
| `lap` | `lap.LaplacianEigenmaps` | `lap.py` |
| `gf` | `gf.GraphFactorization` | `gf.py` |

Sources: [src/openne/__main__.py:118-163]()

### Phase 3: Save and Evaluate

After the model is trained:

1. **Save** — `model.save_embeddings(args.output)` is called for all methods **except** `gcn`. GCN does not use the standard output path.
2. **Evaluate** — If `--label-file` is provided and the method is not `gcn`, a `Classifier` is constructed using `model.vectors` and `LogisticRegression`, then `split_train_evaluate()` is called with `args.clf_ratio`.

Sources: [src/openne/__main__.py:164-175]()

---

## The Algorithm Contract

All algorithm modules follow an implicit interface that `__main__.py` depends on:

| Attribute / Method | Type | Description |
|---|---|---|
| `model.vectors` | `dict` | Maps node ID (string) → embedding vector (list of floats) |
| `model.save_embeddings(filename)` | method | Writes embeddings to disk in standard format |

The `Graph` object passed at construction gives each algorithm access to the underlying `nx.DiGraph` via `graph.G`, the integer index via `graph.look_up_dict`, the reverse mapping via `graph.look_back_list`, and `graph.node_size`.

Sources: [src/openne/__main__.py:166-168](), [src/openne/graph.py:13-27]()

---

## `Graph` Class: Role in the Architecture

The `Graph` class in `graph.py` is the single data container shared across all components. It wraps a `networkx.DiGraph` and provides:

- **File readers** — `read_adjlist`, `read_edgelist`, `read_node_label`, `read_node_features`, `read_node_status`, `read_edge_label`
- **Node index mapping** — `encode_node()` populates `look_up_dict` (node ID → integer index) and `look_back_list` (integer index → node ID)

Every algorithm receives the same `Graph` instance. Node attributes (`label`, `feature`, `status`) are stored directly on the `nx.DiGraph` node data dictionaries.

See [Graph Data Model](#2.1) for full API documentation.

Sources: [src/openne/graph.py:13-119]()

---

## `classify.py`: Role in the Architecture

`classify.py` provides two standalone utilities and two classes used only for post-training evaluation — it is never imported by any algorithm module.

**Figure 3: `classify.py` code entity relationships**

```mermaid
graph LR
    mainPy["__main__.main()"]
    readLabel["read_node_label(filename)"]
    loadEmbed["load_embeddings(filename)"]
    ClassifierCls["Classifier"]
    TopKRankerCls["TopKRanker\n(extends OneVsRestClassifier)"]
    LogReg["sklearn.LogisticRegression"]

    mainPy -->|"calls"| readLabel
    mainPy -->|"instantiates"| ClassifierCls
    ClassifierCls -->|"wraps"| TopKRankerCls
    ClassifierCls -->|"receives"| LogReg
    TopKRankerCls -->|"extends"| LogReg
    loadEmbed -.->|"standalone utility\n(not used by main)"| ClassifierCls
```

- `read_node_label(filename)` — returns `(X, Y)` lists of node IDs and label lists; used in `main()` for evaluation.
- `Classifier` — wraps `TopKRanker(LogisticRegression())`, exposes `split_train_evaluate()` which internally calls `train()` then `evaluate()`.
- `load_embeddings(filename)` — reads a saved embedding file into a dict; available as a standalone utility, not used by `main()` directly.

See [Evaluation Framework](#2.2) for full API documentation.

Sources: [src/openne/classify.py:1-99](), [src/openne/__main__.py:169-175]()

---

## Data Flow Summary

**Figure 4: Data flow from files to F1 output**

```mermaid
flowchart LR
    gfile["Graph file\n(adjlist or edgelist)"]
    lfile["Label file"]
    ffile["Feature file\n(tadw, gcn only)"]

    Graph["graph.Graph\n.G (nx.DiGraph)\n.look_up_dict\n.look_back_list"]

    algo["Algorithm instance\n.vectors (dict)\n.save_embeddings()"]

    embfile["Embedding file\n(node_id vec...)"]

    Classifier["classify.Classifier\n.split_train_evaluate()"]

    f1["F1 scores\n(micro, macro, ...)"]

    gfile -->|"read_adjlist / read_edgelist"| Graph
    lfile -->|"read_node_label"| Graph
    ffile -->|"read_node_features"| Graph
    Graph -->|"passed as graph=g"| algo
    algo -->|"save_embeddings(output)"| embfile
    algo -->|"model.vectors"| Classifier
    lfile -->|"read_node_label()"| Classifier
    Classifier --> f1
```

Sources: [src/openne/__main__.py:108-181](), [src/openne/graph.py:13-119](), [src/openne/classify.py:22-99]()

---

