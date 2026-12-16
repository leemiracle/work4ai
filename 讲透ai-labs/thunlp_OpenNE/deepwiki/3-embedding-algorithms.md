<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNE · page 3 Embedding Algorithms · fetched 2026-11-19 -->

# Embedding Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page is an overview of all ten network embedding algorithms implemented in OpenNE. It describes what each algorithm does, how they are categorized, what inputs they require, and which code module implements them. For details on CLI parameters, see [Command-Line Interface](#1.2). For the data model that all algorithms consume, see [Graph Data Model](#2.1). For evaluation of the learned embeddings, see [Evaluation Framework](#2.2).

---

## Purpose

Each algorithm takes a `Graph` object (see [Graph Data Model](#2.1)) and produces a set of per-node embedding vectors stored in `model.vectors`. The vectors are then written to disk via a uniform `save_embeddings` interface and optionally evaluated using the classifier framework.

---

## Algorithm Registry

The method is selected at runtime via the `--method` argument. The dispatch logic in [src/openne/__main__.py:118-163]() maps each method name to its corresponding class.

| `--method` value | Class | Module File |
|---|---|---|
| `deepWalk` | `Node2vec` (with `dw=True`) | `src/openne/node2vec.py` |
| `node2vec` | `Node2vec` | `src/openne/node2vec.py` |
| `line` | `LINE` | `src/openne/line.py` |
| `hope` | `HOPE` | `src/openne/hope.py` |
| `lap` | `LaplacianEigenmaps` | `src/openne/lap.py` |
| `lle` | `LLE` | `src/openne/lle.py` |
| `gf` | `GraphFactorization` | `src/openne/gf.py` |
| `sdne` | `SDNE` | `src/openne/sdne.py` |
| `tadw` | `TADW` | `src/openne/tadw.py` |
| `gcn` | `GCN` | `src/openne/gcn/gcnAPI.py` |
| `grarep` | `GraRep` | `src/openne/grarep.py` |

Sources: [src/openne/__main__.py:45-57](), [src/openne/__main__.py:118-163]()

---

## Categories

The algorithms fall into four broad families based on their core mathematical approach.

**Algorithm Categories Diagram**

```mermaid
graph TD
    subgraph "Random Walk"
        DW["deepWalk\nNode2vec(dw=True)"]
        N2V["node2vec\nNode2vec"]
        LINE["line\nLINE"]
    end

    subgraph "Matrix Factorization"
        HOPE["hope\nHOPE"]
        LAP["lap\nLaplacianEigenmaps"]
        LLE["lle\nLLE"]
        GF["gf\nGraphFactorization"]
        GRAREP["grarep\nGraRep"]
    end

    subgraph "Deep Neural Network"
        SDNE["sdne\nSDNE"]
        GCN["gcn\nGCN"]
    end

    subgraph "Text-Augmented"
        TADW["tadw\nTADW"]
    end
```

Sources: [src/openne/__main__.py:118-163]()

---

## Shared Interface

**How algorithms plug into the system**

```mermaid
graph LR
    GraphFile["Graph File\n(edgelist / adjlist)"]
    GraphClass["graph.Graph"]
    AlgoClass["Algorithm Class\ne.g. Node2vec, LINE, HOPE ..."]
    Vectors["model.vectors\ndict: node_id -> numpy array"]
    SaveEmb["model.save_embeddings(output)"]
    EmbFile["Embedding File\n(node_id vec1 vec2 ...)"]
    Classifier["classify.Classifier"]
    F1["Micro-F1 / Macro-F1"]

    GraphFile --> GraphClass
    GraphClass --> AlgoClass
    AlgoClass --> Vectors
    Vectors --> SaveEmb
    SaveEmb --> EmbFile
    Vectors --> Classifier
    Classifier --> F1
```

All non-GCN algorithms expose a `save_embeddings(filename)` method and populate `self.vectors`. GCN is the one exception: it does not use `--output` and handles its own training/evaluation loop internally.

Sources: [src/openne/__main__.py:166-175]()

---

## Algorithm Summaries

### Random Walk Methods

**DeepWalk / node2vec** — `Node2vec` in `src/openne/node2vec.py`

Both methods generate node sequences via random walks over the graph, then train a skip-gram (Word2Vec) model on the sequences. DeepWalk uses uniform random walks; node2vec introduces return parameter `p` and in-out parameter `q` to bias the walk toward BFS- or DFS-like exploration. DeepWalk is equivalent to node2vec with `p=1, q=1`.

Key parameters: `--number-walks`, `--walk-length`, `--window-size`, `--workers`, `--p`, `--q`.

See [DeepWalk and node2vec](#3.1).

---

**LINE** — `LINE` + `_LINE` in `src/openne/line.py`

LINE optimizes two objective functions: first-order proximity (direct edge weights) and second-order proximity (shared neighborhood structure). The `--order` parameter selects which to use: `1`, `2`, or `3` (concatenation of both). Training uses noise-contrastive estimation with alias sampling for efficient negative sampling.

Key parameters: `--order`, `--negative-ratio`, `--no-auto-save`, `--epochs`.

See [LINE](#3.2).

---

### Matrix Factorization Methods

**HOPE** — `HOPE` in `src/openne/hope.py`

HOPE approximates high-order proximity by factorizing a similarity matrix. It uses the Katz similarity measure, expressed as `M_g^{-1} * M_l` where `M_g` is an identity matrix and `M_l = A²`. Truncated SVD decomposes the result; the source and target embedding halves are concatenated to form the final vectors.

See [HOPE](#3.3).

---

**Laplacian Eigenmaps** — `LaplacianEigenmaps` in `src/openne/lap.py`

Constructs the normalized graph Laplacian `D^{-½} L D^{-½}`, then computes a full eigendecomposition via `numpy.linalg.eigh`. Eigenvectors corresponding to the smallest non-trivial eigenvalues (above a near-zero threshold) are selected as the embedding.

Key parameter: `--representation-size`.

See [Laplacian Eigenmaps](#3.4).

---

**LLE** — `LLE` in `src/openne/lle.py`

Locally Linear Embedding converts the graph to a sparse adjacency matrix, normalizes it, and applies `scipy` SVD to extract low-dimensional structure-preserving coordinates.

See [Locally Linear Embedding](#3.5).

---

**Graph Factorization** — `GraphFactorization` in `src/openne/gf.py`

A TensorFlow-based approach that minimizes a masked reconstruction error between the inner product of node embeddings and the actual adjacency matrix, plus L2 regularization. An `AdjMask` is used to only penalize observed edges.

Key parameters: `--epochs`, `--weight-decay`, `--lr`.

See [Graph Factorization](#3.6).

---

**GraRep** — `GraRep` in `src/openne/grarep.py`

Computes k-step transition probability matrices for k = 1…K and derives a separate low-dimensional embedding at each step via SVD. The per-step embeddings are concatenated into a final representation. The total dimension is split evenly, so `--representation-size` must be divisible by `--kstep`.

Key parameters: `--kstep`, `--representation-size`.

See [GraRep](#3.9).

---

### Deep Neural Network Methods

**SDNE** — `SDNE` / `SDNE2` in `src/openne/sdne.py`

A deep autoencoder that treats each node's adjacency row as input. The network is trained with two losses: `L_2nd` (reconstruction of the adjacency vector, weighted by `--beta` for non-zero entries) and `L_1st` (first-order proximity between neighboring node embeddings, weighted by `--alpha`). The encoder architecture is configurable via `--encoder-list`.

Key parameters: `--encoder-list`, `--alpha`, `--beta`, `--nu1`, `--nu2`, `--bs`, `--lr`, `--epochs`.

See [SDNE](#3.7).

---

**GCN** — `GCN` in `src/openne/gcn/gcnAPI.py`

A semi-supervised Graph Convolutional Network. Unlike all other methods, GCN requires both `--feature-file` and `--label-file` at training time and does not write to `--output`. It reads node features and labels from the `Graph` object's `features` and `labels` attributes.

Key parameters: `--feature-file`, `--label-file`, `--dropout`, `--weight-decay`, `--hidden`, `--epochs`.

See [GCN](#3.10).

---

### Text-Augmented Methods

**TADW** — `TADW` in `src/openne/tadw.py`

Text-Associated DeepWalk incorporates node text features alongside graph structure via matrix factorization. It requires both a graph and a feature file. The `--lamb` parameter controls the weight of the regularization term balancing the graph-structure and text-feature reconstruction objectives.

Key parameters: `--feature-file`, `--label-file`, `--lamb`.

See [TADW](#3.8).

---

## Input Requirements by Algorithm

| Algorithm | Graph | Node Features | Node Labels |
|---|---|---|---|
| `deepWalk` | ✓ | — | optional (eval only) |
| `node2vec` | ✓ | — | optional (eval only) |
| `line` | ✓ | — | optional (auto-save) |
| `hope` | ✓ | — | optional (eval only) |
| `lap` | ✓ | — | optional (eval only) |
| `lle` | ✓ | — | optional (eval only) |
| `gf` | ✓ | — | optional (eval only) |
| `grarep` | ✓ | — | optional (eval only) |
| `sdne` | ✓ | — | optional (eval only) |
| `tadw` | ✓ | **required** | optional |
| `gcn` | ✓ | **required** | **required** |

Sources: [src/openne/__main__.py:118-163]()

---

## Benchmark Results

The following are representative Micro-F1 results on the Wiki dataset (2405 nodes, 17981 edges, 19 labels, directed), with `--representation-size=128`:

| Algorithm | Time | Micro-F1 | Macro-F1 |
|---|---|---|---|
| `deepWalk` | 42s | 0.658 | 0.570 |
| `node2vec` | 33s | 0.655 | 0.538 |
| `line` (2nd order) | 90s | 0.661 | 0.521 |
| `grarep` | 23.7s | 0.649 | 0.507 |
| `gf` | 12.5s | 0.637 | 0.450 |
| `hope` | 3.2s | 0.601 | 0.438 |
| `sdne` | 39.6s | 0.643 | 0.498 |
| `lap` | 4.9s | 0.277 | 0.073 |

For GCN and TADW results on the Cora dataset (which requires node features), see [Cora Dataset](#5).

Sources: [README.md:40-54]()

---

