<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNE · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page introduces OpenNE, describes its purpose, enumerates all supported algorithms, and explains the design philosophy that connects them. It covers the top-level system only. For installation instructions, see [Getting Started](#1.1). For exhaustive CLI documentation, see [Command-Line Interface](#1.2). For individual algorithm documentation, see [Embedding Algorithms](#3).

---

## What is OpenNE?

OpenNE is an open-source **network embedding** toolkit. Its purpose is to produce low-dimensional vector representations of nodes in a graph (also called *network representation learning*, NRL). These embeddings can be used as features for downstream tasks such as node classification, link prediction, and visualization.

The project unifies the input/output interface across a collection of NRL algorithms. Every algorithm accepts the same `Graph` object, and every algorithm that produces an embedding exposes a `vectors` dictionary and a `save_embeddings` method. This means that swapping one algorithm for another requires only changing the `--method` flag.

OpenNE is a sub-project of OpenSKL. Its highlighted feature is **TADW**, which augments graph structure with node text attributes.

Sources: [README.md:1-14]()

---

## Supported Algorithms

OpenNE implements ten embedding methods. They are selected with the `--method` flag.

| `--method` value | Class / Module | Category | External Input Required |
|---|---|---|---|
| `deepWalk` | `node2vec.Node2vec` (with `dw=True`) | Random walk | None |
| `node2vec` | `node2vec.Node2vec` | Random walk (biased) | None |
| `line` | `line.LINE` | First/second-order proximity | None |
| `grarep` | `grarep.GraRep` | Matrix factorization | None |
| `hope` | `hope.HOPE` | Matrix factorization | None |
| `lap` | `lap.LaplacianEigenmaps` | Spectral | None |
| `lle` | `lle.LLE` | Spectral | None |
| `gf` | `gf.GraphFactorization` | Neural (TensorFlow) | None |
| `sdne` | `sdne.SDNE` | Neural autoencoder (TensorFlow) | None |
| `tadw` | `tadw.TADW` | Text-augmented | `--feature-file` |
| `gcn` | `gcnAPI.GCN` | Semi-supervised GCN (TensorFlow) | `--feature-file`, `--label-file` |

Sources: [src/openne/__main__.py:45-57](), [README.md:9-10]()

---

## Design Philosophy

OpenNE enforces a **uniform interface** at two boundaries:

1. **Input boundary** — all algorithms receive a `Graph` instance (from `graph.py`) that has already loaded nodes, edges, weights, labels, and optional features. No algorithm reads files directly.

2. **Output boundary** — all algorithms (except `gcn`) produce a `vectors` dict mapping node IDs to embedding vectors, and expose a `save_embeddings(filename)` method. The `gcn` method integrates its own evaluation loop and does not use the standard output path.

Evaluation is decoupled. After an embedding is produced, `__main__.py` optionally feeds `model.vectors` into `Classifier` from `classify.py`, which performs a train/test split and reports Micro-F1 and Macro-F1.

Sources: [src/openne/__main__.py:108-181]()

---

## High-Level Architecture

**Diagram 1: Component relationships in OpenNE**

```mermaid
graph TD
    CLI["\"python -m openne\"\nCLI entrypoint"]
    Main["\"__main__.py\"\nparse_args + main()"]
    GraphClass["\"graph.py\"\nGraph class"]
    
    subgraph Algorithms["\"Embedding Algorithm Modules\""]
        N2V["\"node2vec.py\"\nNode2vec"]
        LINE["\"line.py\"\nLINE"]
        HOPE["\"hope.py\"\nHOPE"]
        LAP["\"lap.py\"\nLaplacianEigenmaps"]
        LLE["\"lle.py\"\nLLE"]
        GF["\"gf.py\"\nGraphFactorization"]
        SDNE["\"sdne.py\"\nSDNE"]
        TADW["\"tadw.py\"\nTADW"]
        GCN["\"gcnAPI.py\"\nGCN"]
        GRAREP["\"grarep.py\"\nGraRep"]
    end
    
    Classify["\"classify.py\"\nClassifier + TopKRanker"]
    EmbFile["\"Embedding file\"\nnode_id vec1 vec2 ..."]
    F1["\"F1 Scores\"\nMicro-F1 / Macro-F1"]
    
    CLI --> Main
    Main -->|"builds"| GraphClass
    GraphClass -->|"passed to"| Algorithms
    Algorithms -->|"model.save_embeddings()"| EmbFile
    Algorithms -->|"model.vectors"| Classify
    Classify --> F1
```

Sources: [src/openne/__main__.py:108-181]()

---

**Diagram 2: Data flow from files to embeddings**

```mermaid
flowchart LR
    GraphFile["\"--input\"\n(edgelist or adjlist)"]
    FeatureFile["\"--feature-file\"\n(node attributes)"]
    LabelFile["\"--label-file\"\n(node labels)"]

    subgraph GraphObj["\"Graph object (graph.py)\""]
        ReadEdge["\"read_edgelist()\"\nor read_adjlist()"]
        ReadFeature["\"read_node_features()\""]
        ReadLabel["\"read_node_label()\""]
        G["\"Graph.G\"\n(networkx.DiGraph)"]
    end

    AlgoDisp["\"__main__.main()\"\nalgorithm dispatcher"]

    subgraph Model["\"Model instance\""]
        Vectors["\"model.vectors\"\n{node_id: np.array}"]
    end

    Output["\"--output\"\nembedding file"]
    Eval["\"Classifier\"\n(classify.py)"]

    GraphFile --> ReadEdge --> G
    FeatureFile --> ReadFeature
    LabelFile --> ReadLabel
    G --> AlgoDisp
    AlgoDisp --> Model
    Vectors -->|"save_embeddings()"| Output
    Vectors --> Eval
```

Sources: [src/openne/__main__.py:108-175](), [README.md:158-180]()

---

## Benchmark Results

OpenNE includes a bundled Cora dataset (see [Cora Dataset](#5)). The following results are from the original README.

**Wiki dataset** (2405 nodes, 17981 edges, 19 labels, directed):

| Algorithm | Time | Micro-F1 | Macro-F1 |
|---|---|---|---|
| OpenNE (DeepWalk) | 42s | 0.658 | 0.570 |
| OpenNE (LINE 2nd) | 90s | 0.661 | 0.521 |
| OpenNE (node2vec) | 33s | 0.655 | 0.538 |
| OpenNE (GraRep) | 23.7s | 0.649 | 0.507 |
| OpenNE (GraphFactorization) | 12.5s | 0.637 | 0.450 |
| OpenNE (HOPE) | 3.2s | 0.601 | 0.438 |
| OpenNE (LaplacianEigenmaps) | 4.9s | 0.277 | 0.073 |
| OpenNE (SDNE) | 39.6s | 0.643 | 0.498 |

**Cora dataset** (2708 nodes, 5429 edges, 7 labels, directed):

| Algorithm | Dropout | Weight Decay | Hidden | Accuracy |
|---|---|---|---|---|
| OpenNE (TADW) | — | — | — | 0.791 |
| OpenNE (GCN) | 0.5 | 5e-4 | 16 | 0.789 |

Sources: [README.md:36-67]()

---

## Package Structure

The package lives under `src/openne/`. The entry point is `python -m openne`, which invokes `src/openne/__main__.py`.

| File | Role |
|---|---|
| `__main__.py` | CLI parsing (`parse_args`) and algorithm dispatch (`main`) |
| `graph.py` | `Graph` class — loads all input formats, node mapping |
| `classify.py` | `Classifier`, `TopKRanker`, F1 evaluation |
| `node2vec.py` | DeepWalk and node2vec |
| `line.py` | LINE (`_LINE`, `LINE`) |
| `hope.py` | HOPE |
| `lap.py` | `LaplacianEigenmaps` |
| `lle.py` | LLE |
| `gf.py` | `GraphFactorization` |
| `sdne.py` | SDNE, SDNE2 |
| `tadw.py` | TADW |
| `grarep.py` | `GraRep` |
| `gcn/gcnAPI.py` | GCN |

Sources: [src/openne/__main__.py:1-19]()

---

