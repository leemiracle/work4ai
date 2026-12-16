# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/openne/hope.py](src/openne/hope.py)
- [src/setup.py](src/setup.py)

</details>



This page covers the steps to install OpenNE and run it for the first time. It includes dependency requirements, the two-step installation procedure, and a minimal command-line example using the bundled Cora dataset.

For a full reference of all CLI arguments, see [Command-Line Interface](#1.2). For details on input and output file formats, see [Input and Output Formats](#1.3).

---

## Prerequisites

OpenNE requires Python 3 and the following packages, pinned to specific versions:

| Package | Version | Role |
|---|---|---|
| `numpy` | 1.14 | Numeric arrays and matrix operations |
| `networkx` | 2.0 | Graph data structure (used by `graph.py`) |
| `scipy` | 0.19.1 | Sparse matrices, SVD (used by HOPE, LLE, etc.) |
| `tensorflow` | ≥ 1.12.1 | Training GF, SDNE, LINE, GCN |
| `gensim` | 3.0.1 | Word2Vec backend for DeepWalk/node2vec |
| `scikit-learn` | 0.19.0 | Classifier evaluation in `classify.py` |

Sources: [requirements.txt:1-6]()

> **Note:** `tensorflow>=1.12.1` means TensorFlow 1.x is required. TensorFlow 2.x is not supported without compatibility shims.

---

## Installation

The installation is a two-step process: install Python dependencies, then install the `openne` package itself.

**Installation Flow**

```mermaid
flowchart TD
    A["1. Clone the repository"] --> B["2. pip install -r requirements.txt"]
    B --> C["3. cd src"]
    C --> D["4. python setup.py install\n(registers openne package)"]
    D --> E["5. python -m openne --help\n(verify install)"]
```

Sources: [README.md:72-79](), [src/setup.py:1-13]()

### Step 1: Clone the repository

```bash
git clone https://github.com/thunlp/OpenNE
cd OpenNE
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-6]()

### Step 3: Install the package

```bash
cd src
python setup.py install
```

This registers the `openne` package so that `python -m openne` works from any directory. The `setup.py` is located at [src/setup.py:1-13]().

### Step 4: Verify

```bash
python -m openne --help
```

A list of available CLI options should be printed. If an `ImportError` appears, check that all packages in `requirements.txt` are installed at the correct versions.

---

## Minimal Working Example

The following example runs **node2vec** on the bundled Cora dataset and evaluates embeddings via node classification. Cora is included in the repository at `data/cora/` and requires no additional downloads.

```bash
python -m openne \
  --method node2vec \
  --input data/cora/cora_edgelist.txt \
  --graph-format edgelist \
  --output vec_all.txt \
  --label-file data/cora/cora_labels.txt \
  --representation-size 128
```

**What this does:**

| Argument | Value | Effect |
|---|---|---|
| `--method` | `node2vec` | Selects the node2vec algorithm module |
| `--input` | `data/cora/cora_edgelist.txt` | Graph file (edge list format) |
| `--graph-format` | `edgelist` | Tells the parser to use `Graph.read_edgelist()` |
| `--output` | `vec_all.txt` | Path to write the embedding file |
| `--label-file` | `data/cora/cora_labels.txt` | Enables F1 evaluation after embedding |
| `--representation-size` | `128` | Embedding dimension per node |

The output will be the embedding file at `vec_all.txt`, followed by Micro-F1 and Macro-F1 scores printed to stdout.

Sources: [README.md:99-108]()

---

## How a Command Executes

This diagram maps the CLI invocation to the specific code entities that execute.

**Runtime Dispatch: `python -m openne` → modules**

```mermaid
flowchart TD
    CLI["python -m openne (CLI args)"] --> Main["src/openne/__main__.py\n(parses args, dispatches)"]

    Main --> GraphLoad["graph.py : Graph\n.read_edgelist()\n.read_adjlist()"]
    GraphLoad --> InputFile["--input\n(edgelist or adjlist file)"]

    Main --> AlgoMod["Algorithm module\ne.g. node2vec.py : Node2vec\nline.py : LINE\ngf.py : GraphFactorization\nsdne.py : SDNE"]
    AlgoMod --> OutputFile["--output\n(embedding file)"]

    Main --> EvalMod["classify.py : Classifier\n.split_train_evaluate()"]
    EvalMod --> LabelFile["--label-file\n(node labels)"]
    EvalMod --> F1["stdout: Micro-F1 / Macro-F1"]

    GraphLoad --> AlgoMod
```

Sources: [README.md:81-108](), [src/setup.py:1-13]()

---

## Second Example: GCN on Cora

GCN requires node features in addition to graph structure and labels. All three files for Cora are bundled in the repository.

```bash
python -m openne \
  --method gcn \
  --input data/cora/cora_edgelist.txt \
  --graph-format edgelist \
  --feature-file data/cora/cora.features \
  --label-file data/cora/cora_labels.txt \
  --epochs 200 \
  --output vec_all.txt \
  --clf-ratio 0.1
```

> GCN uses `--clf-ratio 0.1` here because it is a semi-supervised method — only 10% of labeled nodes are used during training. See [GCN](#3.10) for details on its unique behavior.

Sources: [README.md:105-107]()

---

## Available Methods at a Glance

| `--method` value | Algorithm | Extra inputs required |
|---|---|---|
| `deepwalk` | DeepWalk | — |
| `node2vec` | node2vec | — |
| `line` | LINE | — |
| `hope` | HOPE | — |
| `lap` | Laplacian Eigenmaps | — |
| `lle` | LLE | — |
| `gf` | Graph Factorization | — |
| `grarep` | GraRep | — |
| `sdne` | SDNE | — |
| `tadw` | TADW | `--feature-file` |
| `gcn` | GCN | `--feature-file`, `--label-file` |

Sources: [README.md:81-98]()

For complete documentation of each algorithm's parameters, see [Embedding Algorithms](#3).

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page is the primary reference for every argument accepted by `python -m openne`. It covers how arguments are parsed, which arguments apply globally to all methods, and which are specific to individual algorithms.

For the input and output file formats that arguments like `--input`, `--output`, and `--label-file` point to, see [Input and Output Formats](#1.3). For installation steps and a minimal working example, see [Getting Started](#1.1). For algorithm internals, see [Embedding Algorithms](#3).

---

## Entry Point

Running `python -m openne` invokes `src/openne/__main__.py`. All argument parsing is handled by the `parse_args` function [src/openne/__main__.py:22-105](), which uses Python's `ArgumentParser`. The `main` function [src/openne/__main__.py:108-175]() then dispatches to the appropriate algorithm based on `--method`.

**Argument flow diagram:**

```mermaid
flowchart TD
    CLI["python -m openne (CLI args)"]
    parse_args["parse_args()"]
    main["main(args)"]
    GraphLoad["Graph loading\n(read_adjlist / read_edgelist)"]
    MethodDispatch{"args.method"}
    EmbSave["model.save_embeddings(args.output)"]
    Classify["Classifier.split_train_evaluate()"]

    CLI --> parse_args
    parse_args --> main
    main --> GraphLoad
    GraphLoad --> MethodDispatch
    MethodDispatch -->|"node2vec / deepWalk"| N2V["node2vec.Node2vec"]
    MethodDispatch -->|"line"| LINE["line.LINE"]
    MethodDispatch -->|"tadw"| TADW["tadw.TADW"]
    MethodDispatch -->|"gcn"| GCN["gcnAPI.GCN"]
    MethodDispatch -->|"grarep"| GRAREP["GraRep"]
    MethodDispatch -->|"lle"| LLE["lle.LLE"]
    MethodDispatch -->|"hope"| HOPE["hope.HOPE"]
    MethodDispatch -->|"lap"| LAP["lap.LaplacianEigenmaps"]
    MethodDispatch -->|"gf"| GF["gf.GraphFactorization"]
    MethodDispatch -->|"sdne"| SDNE["sdne.SDNE"]
    N2V --> EmbSave
    LINE --> EmbSave
    TADW --> EmbSave
    GCN -->|"skips save"| Classify
    GRAREP --> EmbSave
    LLE --> EmbSave
    HOPE --> EmbSave
    LAP --> EmbSave
    GF --> EmbSave
    SDNE --> EmbSave
    EmbSave --> Classify
```

Sources: [src/openne/__main__.py:108-175]()

---

## General Options

These arguments apply regardless of which `--method` is selected.

| Argument | Type | Default | Required | Description |
|---|---|---|---|---|
| `--input` | `str` | — | **Yes** | Path to the input graph file |
| `--output` | `str` | — | Yes (except `gcn`) | Path to write the output embedding file |
| `--method` | `str` | — | **Yes** | Algorithm to run (see valid values below) |
| `--graph-format` | `str` | `adjlist` | No | Input format: `adjlist` or `edgelist` |
| `--directed` | flag | `False` | No | Treat the graph as directed (store_true) |
| `--weighted` | flag | `False` | No | Treat the graph as weighted (store_true) |
| `--representation-size` | `int` | `128` | No | Number of embedding dimensions per node |
| `--label-file` | `str` | `''` | No | Path to node label file; enables F1 evaluation |
| `--feature-file` | `str` | `''` | No | Path to node feature file (required by `tadw` and `gcn`) |
| `--clf-ratio` | `float` | `0.5` | No | Fraction of labeled nodes used for classifier training |
| `--epochs` | `int` | `5` | No | Training epochs for `line`, `gcn`, `gf`, and `sdne` |

Sources: [src/openne/__main__.py:22-105]()

### Notes on General Options

- `--output` is **not required** when `--method gcn` is used, because GCN does not call `model.save_embeddings()`. For all other methods, omitting `--output` causes an immediate exit with an error message [src/openne/__main__.py:101-104]().
- `--directed` and `--weighted` are boolean flags (`action='store_true'`). They are only passed through to `g.read_edgelist()`; `read_adjlist` does not use them [src/openne/__main__.py:113-117]().
- `--label-file` triggers node classification evaluation after embedding. If omitted, no F1 scores are printed. For `line`, providing `--label-file` also enables the auto-save behavior unless `--no-auto-save` is set [src/openne/__main__.py:122-128]().

### Valid `--method` Values

```
node2vec  deepWalk  line  gcn  grarep  tadw  lle  hope  lap  gf  sdne
```

Sources: [src/openne/__main__.py:45-57]()

---

## Method-Specific Options

The following sections document arguments that are only consumed by specific algorithms. Passing these arguments when using a different method has no effect — they are simply ignored.

### DeepWalk and node2vec

Both `deepWalk` and `node2vec` are dispatched to `node2vec.Node2vec` [src/openne/__main__.py:119-132](). DeepWalk is `node2vec` with `p=1.0` and `q=1.0` (the `dw=True` flag is set internally).

| Argument | Type | Default | Description |
|---|---|---|---|
| `--number-walks` | `int` | `10` | Number of random walks started per node |
| `--walk-length` | `int` | `80` | Number of steps in each random walk |
| `--window-size` | `int` | `10` | Skip-gram context window size |
| `--workers` | `int` | `8` | Number of parallel worker processes |
| `--p` | `float` | `1.0` | Return parameter (node2vec only; DeepWalk ignores this) |
| `--q` | `float` | `1.0` | In-out parameter (node2vec only; DeepWalk ignores this) |

> **Note:** `--p` and `--q` only affect behavior when `--method node2vec`. For `--method deepWalk`, the `dw=True` flag bypasses biased walk logic.

Sources: [src/openne/__main__.py:29-44](), [src/openne/__main__.py:119-132]()

---

### LINE

Dispatched to `line.LINE` [src/openne/__main__.py:122-128]().

| Argument | Type | Default | Description |
|---|---|---|---|
| `--epochs` | `int` | `5` | Training epochs |
| `--negative-ratio` | `int` | `5` | Number of negative samples per positive edge |
| `--order` | `int` | `3` | Proximity order: `1` = first-order, `2` = second-order, `3` = first + second |
| `--no-auto-save` | flag | `False` | Disables saving best embeddings during training |

> When `--label-file` is provided and `--no-auto-save` is **not** set, LINE evaluates F1 each epoch and saves the embedding if the current epoch achieves the best F1 so far [src/openne/__main__.py:122-128]().

Sources: [src/openne/__main__.py:64-73](), [src/openne/__main__.py:122-128]()

---

### GraRep

Dispatched to `GraRep` [src/openne/__main__.py:148-149]().

| Argument | Type | Default | Description |
|---|---|---|---|
| `--kstep` | `int` | `4` | Number of transition probability matrix steps |

> **Constraint:** `--representation-size` must be divisible by `--kstep`. The final embedding concatenates `kstep` sub-embeddings each of size `representation-size / kstep`.

Sources: [src/openne/__main__.py:80-81](), [src/openne/__main__.py:148-149]()

---

### TADW

Dispatched to `tadw.TADW` [src/openne/__main__.py:133-139](). Requires both `--feature-file` and (optionally) `--label-file`.

| Argument | Type | Default | Description |
|---|---|---|---|
| `--feature-file` | `str` | — | **Required.** Node text feature file |
| `--lamb` | `float` | `0.2` | Regularization weight hyperparameter |

> TADW asserts that `--feature-file` is non-empty at runtime [src/openne/__main__.py:135]().

Sources: [src/openne/__main__.py:82-83](), [src/openne/__main__.py:133-139]()

---

### GCN

Dispatched to `gcnAPI.GCN` [src/openne/__main__.py:140-147](). Requires both `--feature-file` and `--label-file`.

| Argument | Type | Default | Description |
|---|---|---|---|
| `--feature-file` | `str` | — | **Required.** Node feature file |
| `--label-file` | `str` | — | **Required.** Node label file |
| `--epochs` | `int` | `5` | Training epochs |
| `--dropout` | `float` | `0.5` | Dropout rate (1 - keep probability) |
| `--weight-decay` | `float` | `5e-4` | L2 regularization weight on embedding matrix |
| `--hidden` | `int` | `16` | Number of units in the first hidden layer |
| `--clf-ratio` | `float` | `0.5` | Fraction of nodes used for training inside GCN |

> GCN does **not** write to `--output`. It handles evaluation internally and skips the `model.save_embeddings()` call [src/openne/__main__.py:166-168]().

Sources: [src/openne/__main__.py:74-79](), [src/openne/__main__.py:140-147]()

---

### Graph Factorization (`gf`)

Dispatched to `gf.GraphFactorization` [src/openne/__main__.py:162-163]().

| Argument | Type | Default | Description |
|---|---|---|---|
| `--epochs` | `int` | `5` | Training epochs |
| `--weight-decay` | `float` | `5e-4` | L2 regularization weight |
| `--lr` | `float` | `0.01` | Learning rate |

Sources: [src/openne/__main__.py:41-42](), [src/openne/__main__.py:84-85](), [src/openne/__main__.py:162-163]()

---

### SDNE

Dispatched to `sdne.SDNE` [src/openne/__main__.py:154-158]().

| Argument | Type | Default | Description |
|---|---|---|---|
| `--encoder-list` | `str` | `'[1000, 128]'` | JSON-style list of neuron counts per encoder layer |
| `--alpha` | `float` | `1e-6` | Weight of first-order proximity loss (`L_1st`) |
| `--beta` | `float` | `5.0` | Weight for constructing matrix B in second-order loss |
| `--nu1` | `float` | `1e-5` | L1 regularization weight on autoencoder weights |
| `--nu2` | `float` | `1e-4` | L2 regularization weight on autoencoder weights |
| `--bs` | `int` | `200` | Batch size |
| `--lr` | `float` | `0.01` | Learning rate |
| `--epochs` | `int` | `5` | Training epochs |

> `--encoder-list` is parsed using `ast.literal_eval` [src/openne/__main__.py:155](). The last number in the list defines the output embedding dimension and **overrides** `--representation-size` for SDNE. Example: `--encoder-list '[1000, 256, 128]'`.

Sources: [src/openne/__main__.py:86-98](), [src/openne/__main__.py:154-158]()

---

### HOPE, LLE, and Laplacian Eigenmaps

These three methods have no algorithm-specific arguments beyond the general options.

| Method | Class dispatched | Relevant general args |
|---|---|---|
| `hope` | `hope.HOPE` | `--representation-size` |
| `lle` | `lle.LLE` | `--representation-size` |
| `lap` | `lap.LaplacianEigenmaps` | `--representation-size` |

Sources: [src/openne/__main__.py:150-160]()

---

## Argument-to-Method Mapping

The diagram below shows which arguments are consumed by which method, using the exact identifiers from `parse_args` in `__main__.py`.

```mermaid
graph LR
    subgraph "General (all methods)"
        A1["--input"]
        A2["--output"]
        A3["--representation-size"]
        A4["--graph-format"]
        A5["--directed"]
        A6["--weighted"]
        A7["--label-file"]
        A8["--clf-ratio"]
    end

    subgraph "node2vec / deepWalk"
        B1["--number-walks"]
        B2["--walk-length"]
        B3["--window-size"]
        B4["--workers"]
        B5["--p"]
        B6["--q"]
    end

    subgraph "line"
        C1["--epochs"]
        C2["--negative-ratio"]
        C3["--order"]
        C4["--no-auto-save"]
    end

    subgraph "gcn"
        D1["--feature-file"]
        D2["--epochs"]
        D3["--dropout"]
        D4["--weight-decay"]
        D5["--hidden"]
        D6["--clf-ratio"]
    end

    subgraph "tadw"
        E1["--feature-file"]
        E2["--lamb"]
    end

    subgraph "grarep"
        F1["--kstep"]
    end

    subgraph "gf"
        G1["--epochs"]
        G2["--weight-decay"]
        G3["--lr"]
    end

    subgraph "sdne"
        H1["--encoder-list"]
        H2["--alpha"]
        H3["--beta"]
        H4["--nu1"]
        H5["--nu2"]
        H6["--bs"]
        H7["--lr"]
        H8["--epochs"]
    end
```

Sources: [src/openne/__main__.py:22-105]()

---

## Full Argument Reference

The table below lists every argument defined in `parse_args`, its type, default, and the methods that use it.

| Argument | Type | Default | Used by |
|---|---|---|---|
| `--input` | `str` | required | All |
| `--output` | `str` | — | All except `gcn` |
| `--method` | `str` | required | — |
| `--graph-format` | `str` | `adjlist` | All |
| `--directed` | flag | `False` | `edgelist` loading |
| `--weighted` | flag | `False` | `edgelist` loading |
| `--representation-size` | `int` | `128` | `node2vec`, `deepWalk`, `grarep`, `tadw`, `lle`, `hope`, `lap`, `gf` |
| `--label-file` | `str` | `''` | All (evaluation); required by `gcn`, `tadw` |
| `--feature-file` | `str` | `''` | `tadw`, `gcn` |
| `--clf-ratio` | `float` | `0.5` | All (evaluation), `gcn` |
| `--epochs` | `int` | `5` | `line`, `gcn`, `gf`, `sdne` |
| `--number-walks` | `int` | `10` | `node2vec`, `deepWalk` |
| `--walk-length` | `int` | `80` | `node2vec`, `deepWalk` |
| `--window-size` | `int` | `10` | `node2vec`, `deepWalk` |
| `--workers` | `int` | `8` | `node2vec`, `deepWalk` |
| `--p` | `float` | `1.0` | `node2vec` |
| `--q` | `float` | `1.0` | `node2vec` |
| `--negative-ratio` | `int` | `5` | `line` |
| `--order` | `int` | `3` | `line` |
| `--no-auto-save` | flag | `False` | `line` |
| `--dropout` | `float` | `0.5` | `gcn` |
| `--weight-decay` | `float` | `5e-4` | `gcn`, `gf` |
| `--hidden` | `int` | `16` | `gcn` |
| `--kstep` | `int` | `4` | `grarep` |
| `--lamb` | `float` | `0.2` | `tadw` |
| `--lr` | `float` | `0.01` | `gf`, `sdne` |
| `--alpha` | `float` | `1e-6` | `sdne` |
| `--beta` | `float` | `5.0` | `sdne` |
| `--nu1` | `float` | `1e-5` | `sdne` |
| `--nu2` | `float` | `1e-4` | `sdne` |
| `--bs` | `int` | `200` | `sdne` |
| `--encoder-list` | `str` | `'[1000, 128]'` | `sdne` |

Sources: [src/openne/__main__.py:22-105](), [README.md:82-156]()

---

## Example Commands

**node2vec on BlogCatalog (adjlist, biased walks):**
```
python -m openne --method node2vec \
  --input data/blogCatalog/bc_adjlist.txt \
  --graph-format adjlist \
  --output vec_all.txt \
  --label-file data/blogCatalog/bc_labels.txt \
  --p 0.25 --q 0.25
```

**GCN on Cora (edgelist, with features, 10% training split):**
```
python -m openne --method gcn \
  --input data/cora/cora_edgelist.txt \
  --graph-format edgelist \
  --feature-file data/cora/cora.features \
  --label-file data/cora/cora_labels.txt \
  --epochs 200 \
  --output vec_all.txt \
  --clf-ratio 0.1
```

**LINE second-order on a weighted directed graph:**
```
python -m openne --method line \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --directed --weighted \
  --output line_embeddings.txt \
  --order 2 \
  --epochs 10 \
  --label-file data/wiki/Wiki_category.txt
```

**SDNE with custom encoder architecture:**
```
python -m openne --method sdne \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --output sdne_embeddings.txt \
  --encoder-list '[2000, 500, 128]' \
  --alpha 1e-5 --beta 5 \
  --epochs 30 --bs 100 --lr 0.001
```

Sources: [README.md:99-156](), [src/openne/__main__.py:108-175]()

---

# Page: Input and Output Formats

# Input and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/graph.py](src/openne/graph.py)

</details>



This page documents every file format that OpenNE reads and writes: graph topology files, node feature files, node label files, and output embedding files. It includes concrete examples and maps each format to the specific parsing code that handles it.

For the CLI arguments that reference these files (`--input`, `--output`, `--feature-file`, `--label-file`, `--graph-format`), see [Command-Line Interface](#1.2). For a description of the bundled Cora dataset files, see [Cora Dataset](#5).

---

## Format Overview

The diagram below shows which files flow into which parts of the system, and which code methods handle each format.

**File Format to Code Entity Map**

```mermaid
graph TD
    subgraph "Input Files"
        GF["Graph File\n(--input)"]
        FF["Feature File\n(--feature-file)"]
        LF["Label File\n(--label-file)"]
    end

    subgraph "graph.py: Graph class"
        RA["read_adjlist()"]
        RE["read_edgelist()"]
        RNF["read_node_features()"]
        RNL["read_node_label()"]
    end

    subgraph "Algorithms"
        ALG["Embedding\nAlgorithm"]
    end

    subgraph "Output Files"
        EF["Embedding File\n(--output)"]
    end

    GF -- "--graph-format adjlist" --> RA
    GF -- "--graph-format edgelist" --> RE
    FF --> RNF
    LF --> RNL

    RA --> ALG
    RE --> ALG
    RNF --> ALG
    RNL --> ALG

    ALG -- "save_embeddings()" --> EF
```

Sources: [src/openne/__main__.py:108-168](), [src/openne/graph.py:33-98]()

---

## Graph File Formats

OpenNE supports two graph input formats, selected with `--graph-format`. The graph is treated as **undirected** and **unweighted** by default.

| Flag | Effect |
|---|---|
| `--directed` | Edges are not mirrored; parsed as one-directional |
| `--weighted` | A third column is read as the edge weight (edgelist only) |

---

### Edgelist Format

**Selected with:** `--graph-format edgelist`  
**Parsed by:** `read_edgelist()` in [src/openne/graph.py:43-80]()

Each line represents one edge. The third column (weight) is optional and only read when `--weighted` is passed.

```
node1 node2
node1 node3
node2 node4 0.75
```

**Parsing behavior:**

| Mode | Line format | What happens |
|---|---|---|
| Unweighted, undirected | `src dst` | Adds both `src→dst` and `dst→src` with weight `1.0` |
| Weighted, undirected | `src dst w` | Adds both directions with weight `float(w)` |
| Unweighted, directed | `src dst` | Adds only `src→dst` with weight `1.0` |
| Weighted, directed | `src dst w` | Adds only `src→dst` with weight `float(w)` |

**Concrete example (unweighted, undirected):**

```
1 2
1 3
2 4
3 4
```

This produces 4 nodes and 8 directed edges internally (each undirected edge becomes two directed edges in the `networkx.DiGraph`).

Sources: [src/openne/graph.py:43-80]()

---

### Adjacency List Format

**Selected with:** `--graph-format adjlist`  
**Parsed by:** `read_adjlist()` in [src/openne/graph.py:33-41]()

Each line starts with a node identifier followed by all its neighbors. This format is always **unweighted**; all edges are assigned weight `1.0` automatically.

```
node n1 n2 n3 ... nk
```

**Concrete example:**

```
1 2 3
2 1 4
3 1 4
4 2 3
```

Node `1` is connected to nodes `2` and `3`. Node `4` is connected to `2` and `3`.

> **Note:** The `--weighted` flag has no effect when using adjlist format. Weight assignment (`1.0`) is hardcoded in `read_adjlist`.

Sources: [src/openne/graph.py:33-41]()

---

### Format Comparison

```mermaid
graph LR
    subgraph "adjlist (read_adjlist)"
        A1["\"1 2 3\""]
        A2["\"2 1 4\""]
    end

    subgraph "edgelist (read_edgelist)"
        E1["\"1 2\""]
        E2["\"1 3\""]
        E3["\"2 4\"  (optional: weight)"]
    end

    subgraph "Internal: nx.DiGraph"
        G["G with edge weights\nand encoded nodes"]
    end

    A1 --> G
    A2 --> G
    E1 --> G
    E2 --> G
    E3 --> G
```

Sources: [src/openne/graph.py:33-80]()

---

## Node Feature File Format

**CLI argument:** `--feature-file`  
**Parsed by:** `read_node_features()` in [src/openne/graph.py:92-98]()  
**Required by:** `tadw`, `gcn` methods

Each line contains a node ID followed by its feature vector. All feature values must be **floats**.

```
node feature_1 feature_2 ... feature_n
```

**Concrete example:**

```
1 0.0 1.5 0.3 2.1
2 1.2 0.0 0.8 0.0
3 0.5 0.5 1.0 0.9
```

The feature vector for each node is stored as a `numpy` array (`np.array([float(x) for x in vec[1:]])`) on the node attribute `feature` in the internal `networkx.DiGraph`.

> The number of features per node must be consistent across all lines. There is no header line.

Sources: [src/openne/graph.py:92-98](), [src/openne/__main__.py:136-137](), [src/openne/__main__.py:143-144]()

---

## Node Label File Format

**CLI argument:** `--label-file`  
**Parsed by:** `read_node_label()` in [src/openne/graph.py:82-90]()  
**Used for:** evaluation (node classification), and as required input by `tadw` and `gcn`

Each line contains a node ID followed by one or more label strings. Multi-label nodes are supported by listing multiple labels separated by spaces.

```
node label1 label2 label3 ...
```

**Single-label example (most common):**

```
1 ClassA
2 ClassB
3 ClassA
4 ClassC
```

**Multi-label example:**

```
1 ClassA ClassB
2 ClassC
3 ClassA ClassC ClassD
```

Labels are stored as a list of strings on the `label` attribute of each node in the internal `networkx.DiGraph`. The same format is also read by `read_node_label()` in `classify.py` for evaluation purposes.

Sources: [src/openne/graph.py:82-90](), [src/openne/__main__.py:136](), [src/openne/__main__.py:143](), [src/openne/__main__.py:171]()

---

## Output Embedding File Format

**CLI argument:** `--output`  
**Written by:** `save_embeddings()` method on each algorithm model  
**Note:** The `gcn` method does **not** use this output path.

The output file has exactly `n + 1` lines for a graph with `n` nodes.

**Line 1 — Header:**

```
num_of_nodes dim_of_representation
```

**Lines 2 through n+1 — Per-node vectors:**

```
node_id dim1 dim2 ... dimd
```

Each value is a float. The `node_id` corresponds to the original node identifiers from the input graph file.

**Concrete example** (4 nodes, 3-dimensional embeddings):

```
4 3
1 0.231 -0.847 0.412
2 -0.103 0.558 0.992
3 0.764 0.210 -0.331
4 -0.589 -0.021 0.743
```

### Embedding File Format Diagram

```mermaid
graph TD
    subgraph "output file (--output)"
        H["Line 1: \"num_nodes dim\""]
        N1["Line 2: \"node_id v1 v2 ... vd\""]
        N2["Line 3: \"node_id v1 v2 ... vd\""]
        ND["..."]
        NN["Line n+1: \"node_id v1 v2 ... vd\""]
    end

    H --> N1 --> N2 --> ND --> NN
```

Sources: [README.md:171-180](), [src/openne/__main__.py:166-168]()

---

## Per-Algorithm Format Requirements

Not all algorithms require all input files. The table below summarizes which formats each method uses.

| Method | Graph file | Feature file | Label file | Output file |
|---|:---:|:---:|:---:|:---:|
| `deepWalk` | ✓ | — | optional | ✓ |
| `node2vec` | ✓ | — | optional | ✓ |
| `line` | ✓ | — | optional | ✓ |
| `grarep` | ✓ | — | optional | ✓ |
| `hope` | ✓ | — | optional | ✓ |
| `lap` | ✓ | — | optional | ✓ |
| `lle` | ✓ | — | optional | ✓ |
| `gf` | ✓ | — | optional | ✓ |
| `sdne` | ✓ | — | optional | ✓ |
| `tadw` | ✓ | **required** | **required** | ✓ |
| `gcn` | ✓ | **required** | **required** | ✗ |

- "optional" for label file means it is used to run classification evaluation after embedding; the embedding is still produced without it.
- `gcn` skips the `save_embeddings()` call entirely ([src/openne/__main__.py:166-168]()).

Sources: [src/openne/__main__.py:118-163](), [README.md:158-188]()

---

# Page: Core Architecture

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

# Page: Graph Data Model

# Graph Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/graph.py](src/openne/graph.py)

</details>



This page documents the `Graph` class in [src/openne/graph.py](), which is the central data container used by every embedding algorithm in OpenNE. It covers internal data structures, the node mapping system, and all methods for loading graph topology and node/edge attributes.

For information about how the CLI populates a `Graph` instance and dispatches it to algorithms, see the Core Architecture page ([2]()). For the supported file formats themselves (with concrete examples), see Input and Output Formats ([1.3]()).

---

## Role of the `Graph` Class

The `Graph` class serves as the single unified interface between raw input files and the embedding algorithms. Every algorithm receives a fully populated `Graph` object rather than raw file paths. This decoupling means algorithm code never needs to handle file parsing.

**Class location:** [src/openne/graph.py:13-118]()

```
src/openne/graph.py  →  Graph class
```

The class wraps a `networkx.DiGraph` and adds a bidirectional integer-index mapping over node identifiers, which is required because most numerical algorithms need nodes addressed by dense integer indices rather than arbitrary string IDs.

Sources: [src/openne/graph.py:1-18]()

---

## Internal Data Structure

**Diagram: Graph class internal state**

```mermaid
classDiagram
    class Graph {
        +G : nx.DiGraph
        +look_up_dict : dict
        +look_back_list : list
        +node_size : int
        +encode_node()
        +read_g(g)
        +read_adjlist(filename)
        +read_edgelist(filename, weighted, directed)
        +read_node_label(filename)
        +read_node_features(filename)
        +read_node_status(filename)
        +read_edge_label(filename)
    }
```

| Field | Type | Description |
|---|---|---|
| `G` | `nx.DiGraph` | The underlying NetworkX directed graph. Holds all nodes, edges, and their attributes. |
| `look_up_dict` | `dict` | Maps a node identifier (string) → integer index. |
| `look_back_list` | `list` | Maps an integer index → node identifier (string). Inverse of `look_up_dict`. |
| `node_size` | `int` | Running count of nodes; also the next available index. |

Sources: [src/openne/graph.py:13-18]()

---

## Node Mapping System

Because node IDs in input files are arbitrary strings (e.g., `"3541"`, `"node_A"`), but algorithms work with dense 0-based integer indices, the `Graph` class maintains a bidirectional mapping.

### `encode_node()`

[src/openne/graph.py:20-27]()

Iterates over all nodes in `self.G` and:

1. Assigns each node a unique integer index stored in `look_up_dict[node]`.
2. Appends the node to `look_back_list` so the index can be resolved back to the original ID.
3. Increments `node_size`.
4. Initializes each node's `status` attribute to `''`.

This method is called automatically at the end of every `read_*` graph-loading method, so callers never need to invoke it directly.

**Diagram: Bidirectional node mapping**

```mermaid
flowchart LR
    subgraph "Input file node IDs"
        n1["\"101\""]
        n2["\"205\""]
        n3["\"307\""]
    end

    subgraph "Graph.look_up_dict (str → int)"
        d1["\"101\" → 0"]
        d2["\"205\" → 1"]
        d3["\"307\" → 2"]
    end

    subgraph "Graph.look_back_list (int → str)"
        b0["[0] = \"101\""]
        b1["[1] = \"205\""]
        b2["[2] = \"307\""]
    end

    n1 --> d1
    n2 --> d2
    n3 --> d3
    d1 --> b0
    d2 --> b1
    d3 --> b2
```

Sources: [src/openne/graph.py:20-27]()

---

## Graph Loading Methods

### `read_g(g)`

[src/openne/graph.py:29-31]()

Accepts a pre-built `networkx` graph object directly, assigns it to `self.G`, then calls `encode_node()`. Used when the caller constructs the graph programmatically rather than from a file.

---

### `read_adjlist(filename)`

[src/openne/graph.py:33-41]()

Reads an **adjacency list** file using `nx.read_adjlist` with `create_using=nx.DiGraph()`. Every edge is assigned a weight of `1.0`. Unweighted format only.

**Expected file format per line:**
```
v1 n1 n2 n3 ... nk
```
where `v1` is the source node and `n1..nk` are its neighbors.

After loading, calls `encode_node()`.

---

### `read_edgelist(filename, weighted=False, directed=False)`

[src/openne/graph.py:43-80]()

Reads an **edge list** file line by line. The behavior varies by two boolean flags:

| `directed` | `weighted` | Behavior |
|---|---|---|
| `False` | `False` | Adds both `(src, dst)` and `(dst, src)` edges, weight `1.0` |
| `False` | `True` | Adds both directions, weight parsed from third column |
| `True` | `False` | Adds only `(src, dst)`, weight `1.0` |
| `True` | `True` | Adds only `(src, dst)`, weight from third column |

**Unweighted line format:** `src dst`  
**Weighted line format:** `src dst weight`

The graph is always stored internally as a `nx.DiGraph` regardless of the `directed` flag. Undirected graphs are represented by adding edges in both directions.

After loading, calls `encode_node()`.

**Diagram: read_edgelist control flow**

```mermaid
flowchart TD
    start["read_edgelist(filename, weighted, directed)"]
    init["self.G = nx.DiGraph()"]
    dir_check{"directed?"}
    w_check_d{"weighted?"}
    w_check_u{"weighted?"}
    fn_du["read_unweighted: add src→dst, weight=1.0"]
    fn_dw["read_weighted: add src→dst, weight=w"]
    fn_uu["read_unweighted: add src→dst AND dst→src, weight=1.0"]
    fn_uw["read_weighted: add src→dst AND dst→src, weight=w"]
    loop["read each line, apply func(l)"]
    encode["encode_node()"]

    start --> init --> dir_check
    dir_check -- "True" --> w_check_d
    dir_check -- "False" --> w_check_u
    w_check_d -- "True" --> fn_dw --> loop
    w_check_d -- "False" --> fn_du --> loop
    w_check_u -- "True" --> fn_uw --> loop
    w_check_u -- "False" --> fn_uu --> loop
    loop --> encode
```

Sources: [src/openne/graph.py:43-80]()

---

## Node Attribute Methods

These methods attach additional data to nodes in `self.G` after the graph topology has been loaded. They do **not** call `encode_node()`.

### `read_node_label(filename)`

[src/openne/graph.py:82-90]()

Reads a label file and stores one or more label strings on each node as `G.nodes[node_id]['label']`.

**File format per line:** `node_id label1 [label2 ...]`

Used by `tadw` and `gcn` methods (and optionally for evaluation by others). In `__main__.py`, called as `g.read_node_label(args.label_file)` before model construction.

---

### `read_node_features(filename)`

[src/openne/graph.py:92-98]()

Reads a feature file and stores a `numpy.ndarray` of floats on each node as `G.nodes[node_id]['feature']`.

**File format per line:** `node_id f1 f2 f3 ... fk`

Required by `tadw` and `gcn`. Called in `__main__.py` as `g.read_node_features(args.feature_file)`.

---

### `read_node_status(filename)`

[src/openne/graph.py:100-108]()

Reads a status file and assigns a split indicator string (`train`, `test`, or `valid`) to `G.nodes[node_id]['status']`.

**File format per line:** `node_id status`

This supplements the `status` field initialized to `''` by `encode_node()`. It is not called by the main CLI dispatcher but is available for external use (e.g., transductive learning scenarios).

---

## Edge Attribute Methods

### `read_edge_label(filename)`

[src/openne/graph.py:110-118]()

Attaches labels to edges rather than nodes, storing them as `G[src][dst]['label']`.

**File format per line:** `src dst label1 [label2 ...]`

This is not invoked by the main CLI and is available for link-prediction or edge-classification use cases.

---

## Node Attribute Summary

The following table lists all node-level attributes that may be present on `G.nodes[node_id]` after various loading steps:

| Attribute key | Type | Set by | Always present? |
|---|---|---|---|
| `'weight'` | `float` | `read_adjlist`, `read_edgelist` | Yes (on edges, not nodes) |
| `'status'` | `str` | `encode_node()`, `read_node_status()` | Yes — defaults to `''` |
| `'label'` | `list[str]` | `read_node_label()` | Only if label file provided |
| `'feature'` | `np.ndarray` | `read_node_features()` | Only if feature file provided |

---

## How Algorithms Consume the Graph

All embedding algorithms receive the `Graph` object and access it through the three main interfaces:

**Diagram: Graph consumption by algorithm modules**

```mermaid
flowchart TD
    G["Graph object"]

    subgraph "Topology access"
        nx_graph["graph.G  (nx.DiGraph)"]
    end

    subgraph "Index lookup"
        lu["graph.look_up_dict[node_id]"]
        lb["graph.look_back_list[index]"]
        ns["graph.node_size"]
    end

    subgraph "Node attributes"
        lbl["G.nodes[n]['label']"]
        feat["G.nodes[n]['feature']"]
        stat["G.nodes[n]['status']"]
    end

    subgraph "Algorithm modules"
        n2v["node2vec.py"]
        line["line.py"]
        sdne["sdne.py"]
        tadw["tadw.py"]
        gcn["gcnAPI.py"]
        others["hope.py / lap.py / lle.py / gf.py / grarep.py"]
    end

    G --> nx_graph
    G --> lu
    G --> lb
    G --> ns
    G --> lbl
    G --> feat
    G --> stat

    nx_graph --> n2v
    nx_graph --> line
    nx_graph --> sdne
    nx_graph --> others

    nx_graph --> tadw
    lbl --> tadw
    feat --> tadw

    nx_graph --> gcn
    lbl --> gcn
    feat --> gcn
    stat --> gcn

    lu --> sdne
    ns --> sdne
    lu --> line
    ns --> line
```

Sources: [src/openne/__main__.py:108-164](), [src/openne/graph.py:1-119]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/classify.py](src/openne/classify.py)

</details>



This page documents the node classification evaluation system in OpenNE, located in [src/openne/classify.py](). It covers the `TopKRanker` and `Classifier` classes, the `load_embeddings` and `read_node_label` utility functions, and how evaluation is triggered from the main pipeline.

For details on how the graph and embeddings are produced prior to evaluation, see the Graph Data Model ([2.1](#2.1)) and the Core Architecture ([2](#2)) pages. For command-line flags that control evaluation behavior (`--label-file`, `--clf-ratio`), see the CLI reference ([1.2](#1.2)).

---

## Role in the Pipeline

After an embedding algorithm produces a mapping from node IDs to vectors, OpenNE optionally runs a multi-label node classification task to measure embedding quality. This is the primary quantitative evaluation mechanism in the toolkit.

**Evaluation flow:**

```mermaid
flowchart TD
    EmbeddingAlgo["Embedding Algorithm\n(e.g. node2vec, LINE)"]
    VectorsDict["model.vectors\n(dict: node_id -> float[])"]
    LabelFile["--label-file\n(node_id label1 label2 ...)"]
    ReadLabel["read_node_label(filename)\nreturns X, Y lists"]
    ClassifierInit["Classifier(vectors, LogisticRegression())"]
    SplitEval["clf.split_train_evaluate(X, Y, clf_ratio)"]
    Results["F1 Scores printed\n(micro, macro, samples, weighted)"]

    EmbeddingAlgo --> VectorsDict
    LabelFile --> ReadLabel
    ReadLabel --> SplitEval
    VectorsDict --> ClassifierInit
    ClassifierInit --> SplitEval
    SplitEval --> Results
```

Sources: [src/openne/__main__.py:169-175](), [src/openne/classify.py:1-99]()

---

## Module-Level Functions

### `read_node_label(filename)`

[src/openne/classify.py:86-98]()

Parses a node label file into two parallel lists.

**Input format** (space-separated):
```
node_id  label1  label2  ...
```

**Returns:**
| Variable | Type | Description |
|---|---|---|
| `X` | `list[str]` | Node IDs, one per line |
| `Y` | `list[list[str]]` | Labels for each node (multi-label supported) |

Each line is split on whitespace. The first token becomes a node ID in `X`; all remaining tokens become the label list for that node in `Y`.

---

### `load_embeddings(filename)`

[src/openne/classify.py:70-83]()

Reads an embedding file in the standard OpenNE output format and returns a dictionary.

**Input format:**
```
num_nodes  embedding_dim
node_id  dim1  dim2  ...  dimD
```

**Returns:** `dict[str, list[float]]` — maps node ID strings to their embedding vectors.

The function asserts that:
- Each vector line has exactly `embedding_dim + 1` tokens.
- The total number of parsed nodes equals `num_nodes`.

> Note: `load_embeddings` is a standalone utility. The main pipeline does **not** call it during normal operation — the `model.vectors` dict is passed directly to `Classifier`. `load_embeddings` is available for external scripts that evaluate saved embedding files.

Sources: [src/openne/classify.py:70-83]()

---

## Classes

### `TopKRanker`

[src/openne/classify.py:9-19]()

A subclass of `sklearn.multiclass.OneVsRestClassifier` that overrides `predict` to support **per-sample top-k label selection**.

In multi-label classification, each node may have a different number of ground-truth labels. Standard threshold-based prediction does not account for this. `TopKRanker` solves this by accepting a `top_k_list` — one integer per test sample — and for each sample selects exactly the top-`k` highest-probability classes.

**`predict(X, top_k_list)` logic:**

1. Call `super().predict_proba(X)` to get a probability matrix of shape `(n_samples, n_classes)`.
2. For each sample `i`, get `k = top_k_list[i]`.
3. Select the indices of the `k` largest probabilities via `argsort()[-k:]`.
4. Zero out the probability row and set selected indices to `1`.
5. Return a binary label matrix.

```mermaid
flowchart LR
    ProbMatrix["probs\n(n_samples x n_classes)"]
    TopK["argsort()[-k:]\nper sample i"]
    BinaryMatrix["all_labels\nbinary (n_samples x n_classes)"]

    ProbMatrix --> TopK --> BinaryMatrix
```

Sources: [src/openne/classify.py:9-19]()

---

### `Classifier`

[src/openne/classify.py:22-67]()

The main evaluation class. It wraps `TopKRanker` and `MultiLabelBinarizer` to provide a complete train/evaluate pipeline over a pre-computed embedding dictionary.

**Constructor:**

```python
Classifier(vectors, clf)
```

| Parameter | Type | Description |
|---|---|---|
| `vectors` | `dict[str, list[float]]` | Node ID → embedding vector |
| `clf` | sklearn estimator | Base classifier (e.g., `LogisticRegression()`) |

Internally stores:
- `self.embeddings` — the `vectors` dict
- `self.clf` — a `TopKRanker` wrapping the base classifier
- `self.binarizer` — a `MultiLabelBinarizer(sparse_output=True)`

---

#### `train(X, Y, Y_all)`

[src/openne/classify.py:29-33]()

| Parameter | Description |
|---|---|
| `X` | List of training node IDs |
| `Y` | List of label-lists for training nodes |
| `Y_all` | Full label set (used to fit the `MultiLabelBinarizer`) |

Steps:
1. Fit `self.binarizer` on `Y_all` to establish the full label vocabulary.
2. Look up embedding vectors for each node in `X`.
3. Transform `Y` into a sparse binary matrix via `self.binarizer.transform(Y)`.
4. Call `self.clf.fit(X_train, Y)`.

---

#### `predict(X, top_k_list)`

[src/openne/classify.py:49-52]()

Looks up embeddings for each node ID in `X`, stacks them into a numpy array, then delegates to `self.clf.predict(X_, top_k_list=top_k_list)` (the `TopKRanker` predict).

---

#### `evaluate(X, Y)`

[src/openne/classify.py:35-46]()

Runs prediction on test set `X` and computes F1 scores against ground-truth `Y`.

| Step | Detail |
|---|---|
| Build `top_k_list` | `[len(l) for l in Y]` — use the true label count per node as `k` |
| Predict | Call `self.predict(X, top_k_list)` |
| Binarize ground truth | `self.binarizer.transform(Y)` |
| Score | `sklearn.metrics.f1_score` with four averaging modes |

**Reported averages:**

| Average | Description |
|---|---|
| `micro` | Global TP/FP/FN across all labels |
| `macro` | Unweighted mean of per-label F1 |
| `samples` | Mean of per-sample F1 |
| `weighted` | Label-frequency-weighted mean F1 |

The results dict is printed to stdout and returned.

---

#### `split_train_evaluate(X, Y, train_precent, seed=None)`

[src/openne/classify.py:54-67]()

The primary entry point called by `__main__.py`. Splits the full labeled dataset into train and test sets, trains, evaluates, and returns the results dict.

**Splitting logic:**
1. Saves the current NumPy random state.
2. Seeds NumPy with `seed` (default `0` from `__main__.py`).
3. Generates a shuffled permutation of indices.
4. Splits at `int(train_precent * len(X))`.
5. Calls `self.train(X_train, Y_train, Y)` using the full `Y` for binarizer fitting.
6. Restores the original random state.
7. Calls and returns `self.evaluate(X_test, Y_test)`.

> The full label list `Y` (not just `Y_train`) is passed to `train` to ensure the binarizer is aware of all possible labels, even those that may not appear in the training split.

---

## End-to-End Evaluation Call (from `__main__.py`)

[src/openne/__main__.py:169-175]()

```python
vectors = model.vectors
X, Y = read_node_label(args.label_file)
clf = Classifier(vectors=vectors, clf=LogisticRegression())
clf.split_train_evaluate(X, Y, args.clf_ratio, seed=0)
```

This is triggered only when `--label-file` is provided and the method is not `gcn` (GCN handles its own evaluation internally).

**Class and data interaction diagram:**

```mermaid
classDiagram
    class Classifier {
        +embeddings : dict
        +clf : TopKRanker
        +binarizer : MultiLabelBinarizer
        +train(X, Y, Y_all)
        +evaluate(X, Y) dict
        +predict(X, top_k_list) ndarray
        +split_train_evaluate(X, Y, train_precent, seed) dict
    }

    class TopKRanker {
        +predict(X, top_k_list) ndarray
        +predict_proba(X) ndarray
    }

    class MultiLabelBinarizer {
        +fit(Y_all)
        +transform(Y) sparse_matrix
    }

    class LogisticRegression {
    }

    Classifier --> TopKRanker : "self.clf wraps"
    Classifier --> MultiLabelBinarizer : "self.binarizer"
    TopKRanker --> LogisticRegression : "base estimator"
```

Sources: [src/openne/classify.py:22-67](), [src/openne/__main__.py:169-175]()

---

## Summary of Public API

| Symbol | Type | File | Purpose |
|---|---|---|---|
| `TopKRanker` | class | `classify.py` | `OneVsRestClassifier` with per-sample top-k prediction |
| `Classifier` | class | `classify.py` | Wraps embeddings + classifier for train/evaluate |
| `Classifier.split_train_evaluate` | method | `classify.py` | Main evaluation entry point |
| `Classifier.train` | method | `classify.py` | Fit binarizer and classifier |
| `Classifier.evaluate` | method | `classify.py` | Compute and print F1 scores |
| `Classifier.predict` | method | `classify.py` | Look up embeddings and classify |
| `load_embeddings` | function | `classify.py` | Parse an embedding file into a dict |
| `read_node_label` | function | `classify.py` | Parse a label file into `X`, `Y` lists |

Sources: [src/openne/classify.py:1-99](), [src/openne/__main__.py:1-182]()

---

# Page: Embedding Algorithms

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

# Page: DeepWalk and node2vec

# DeepWalk and node2vec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page documents the DeepWalk and node2vec embedding algorithms as implemented in OpenNE. Both are random-walk-based methods and share a single implementation in `src/openne/node2vec.py`. For the overall architecture of how algorithms are invoked, see the Core Architecture page ([2](#2)). For the full list of CLI flags, see the Command-Line Interface page ([1.2](#1.2)).

---

## Conceptual Overview

Both algorithms learn node embeddings by treating random walks over a graph as "sentences" and applying Word2Vec's skip-gram model to the resulting sequences.

**DeepWalk** (Perozzi et al., 2014) generates uniform random walks: at each step, the walker moves to a uniformly sampled neighbor. The resulting sequences are fed into a skip-gram model to produce embeddings.

**node2vec** (Grover & Leskovec, 2016) generalizes DeepWalk by introducing two parameters that bias the random walk:

- **p** (return parameter) — controls the likelihood of revisiting the previous node. Higher `p` makes the walk less likely to backtrack.
- **q** (in-out parameter) — controls the balance between BFS-like (local) and DFS-like (global) exploration. `q < 1` biases toward DFS; `q > 1` biases toward BFS.

**DeepWalk is exactly node2vec with `p=1.0` and `q=1.0`**, which produces unbiased random walks.

---

## Implementation

Both methods share the `Node2vec` class in [src/openne/node2vec.py]().

The `dw` constructor argument is the key switch:

- When `dw=True` → DeepWalk mode (unbiased walks, `p` and `q` are ignored).
- When `dw=False` (default) → node2vec mode (biased walks using `p` and `q`).

This is reflected directly in `__main__.py`:

[src/openne/__main__.py:118-132]()

```
# node2vec dispatch
model = node2vec.Node2vec(graph=g, path_length=args.walk_length,
                          num_paths=args.number_walks, dim=args.representation_size,
                          workers=args.workers, p=args.p, q=args.q, window=args.window_size)

# DeepWalk dispatch
model = node2vec.Node2vec(graph=g, path_length=args.walk_length,
                          num_paths=args.number_walks, dim=args.representation_size,
                          workers=args.workers, window=args.window_size, dw=True)
```

Note that the DeepWalk dispatch does not pass `p` or `q`, and sets `dw=True`.

---

## Processing Pipeline

**Pipeline: From Graph to Embeddings**

```mermaid
flowchart TD
    G["Graph\n(graph.Graph object)"]
    RW["Random Walk Generation\n(Node2vec internals)"]
    SG["Skip-gram / Word2Vec\n(gensim Word2Vec)"]
    VEC["node vectors\n(Node2vec.vectors dict)"]
    OUT["Embedding File\n(Node2vec.save_embeddings)"]

    G -->|"adjacency + weights"| RW
    RW -->|"walk sequences\n(lists of node IDs)"| SG
    SG -->|"trained model"| VEC
    VEC -->|"node_id → vector"| OUT
```

Sources: [src/openne/node2vec.py](), [src/openne/__main__.py:118-132]()

---

## DeepWalk vs node2vec: Key Differences

**Walk Bias Decision**

```mermaid
flowchart TD
    START["Node2vec constructor called"]
    DW{"dw=True?"}
    UNIFORM["Uniform neighbor sampling\n(standard random walk)"]
    BIASED["Biased neighbor sampling\nusing p and q\n(second-order Markov walk)"]
    WORD2VEC["gensim Word2Vec\nskip-gram training"]

    START --> DW
    DW -- "Yes (DeepWalk mode)" --> UNIFORM
    DW -- "No (node2vec mode)" --> BIASED
    UNIFORM --> WORD2VEC
    BIASED --> WORD2VEC
```

Sources: [src/openne/__main__.py:118-132]()

---

## Parameters

The following parameters apply to both DeepWalk and node2vec unless noted.

| CLI Flag | Type | Default | Applies To | Description |
|---|---|---|---|---|
| `--number-walks` | int | 10 | Both | Number of random walks started per node |
| `--walk-length` | int | 80 | Both | Number of steps in each random walk |
| `--window-size` | int | 10 | Both | Context window size for the skip-gram model |
| `--workers` | int | 8 | Both | Number of parallel worker processes |
| `--representation-size` | int | 128 | Both | Dimensionality of the output embedding vectors |
| `--p` | float | 1.0 | node2vec only | Return parameter (backtrack likelihood) |
| `--q` | float | 1.0 | node2vec only | In-out parameter (local vs. global exploration) |

> **Note:** When `--method deepWalk` is used, `--p` and `--q` are not passed to the constructor and have no effect, even if specified on the command line.

Sources: [src/openne/__main__.py:29-44](), [README.md:111-118]()

---

## CLI Usage Examples

**Run DeepWalk on an adjacency list:**

```bash
python -m openne \
  --method deepWalk \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --output embeddings.txt \
  --number-walks 10 \
  --walk-length 80 \
  --window-size 10 \
  --workers 8
```

**Run node2vec with biased walks on BlogCatalog:**

```bash
python -m openne \
  --method node2vec \
  --label-file data/blogCatalog/bc_labels.txt \
  --input data/blogCatalog/bc_adjlist.txt \
  --graph-format adjlist \
  --output vec_all.txt \
  --q 0.25 \
  --p 0.25
```

Sources: [README.md:99-118]()

---

## Relationship to Other Modules

```mermaid
flowchart LR
    MAIN["__main__.py\nparse_args / main"]
    N2V["node2vec.Node2vec\n(src/openne/node2vec.py)"]
    GRAPH["graph.Graph\n(src/openne/graph.py)"]
    CLF["classify.Classifier\n(src/openne/classify.py)"]
    OUT["embeddings file\n(node_id vec...)"]

    MAIN -->|"Graph object"| N2V
    GRAPH -->|"constructed from\n--input file"| MAIN
    N2V -->|"Node2vec.vectors"| MAIN
    MAIN -->|"save_embeddings"| OUT
    MAIN -->|"vectors + label_file"| CLF
```

- `graph.Graph` is described in detail on page [2.1](#2.1).
- `classify.Classifier` evaluation is described on page [2.2](#2.2).
- The `--output` file format (header line + per-node vectors) is described on page [1.3](#1.3).

Sources: [src/openne/__main__.py:1-182]()

---

## Benchmark Results

The following results were measured on the Wiki dataset (2405 nodes, 17981 edges, 19 labels, directed), using `--representation-size 128`.

| Method | Time | Micro-F1 | Macro-F1 |
|---|---|---|---|
| Original DeepWalk | 52s | 0.669 | 0.560 |
| OpenNE (DeepWalk) | 42s | 0.658 | 0.570 |
| Original node2vec | 32s | 0.651 | 0.541 |
| OpenNE (node2vec) | 33s | 0.655 | 0.538 |

Sources: [README.md:39-54]()

---

# Page: LINE

# LINE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/line.py](src/openne/line.py)
- [src/openne/lle.py](src/openne/lle.py)

</details>



This page documents the LINE (Large-scale Information Network Embedding) algorithm as implemented in OpenNE. It covers first-order and second-order proximity objectives, the internal training pipeline in the `_LINE` class, negative sampling mechanics, and the outer `LINE` wrapper including the auto-save feature. For general information on how all algorithms are invoked from the command line, see [1.2](#1.2). For the graph data model that LINE receives as input, see [2.1](#2.1).

---

## Algorithm Overview

LINE learns node embeddings by optimizing two proximity objectives independently, then optionally concatenating their results.

| Proximity Order | What it Captures | Loss Used |
|---|---|---|
| 1st-order | Direct edge weight between two nodes | `first_loss` (dot product of both nodes' primary embeddings) |
| 2nd-order | Shared neighborhood structure | `second_loss` (dot product of source's primary embedding and target's **context** embedding) |
| Combined (order=3) | Both simultaneously | Trains two separate models, concatenates embeddings |

Both objectives are optimized using noise-contrastive estimation: for every real edge (positive sample), `negative_ratio` randomly drawn node pairs (negative samples) are generated. The sigmoid of the dot product is maximized for positive pairs and minimized for negative pairs.

Sources: [src/openne/line.py:1-272]()

---

## Class Structure

**Training pipeline diagram (`line.py`):**

```mermaid
graph TD
    LINEClass["LINE\n(public wrapper)"]
    _LINEClass["_LINE\n(single-order trainer)"]
    model1["model1: _LINE\n(order=1, rep_size/2)"]
    model2["model2: _LINE\n(order=2, rep_size/2)"]
    modelSingle["model: _LINE\n(order=1 or 2, rep_size)"]
    genSampling["gen_sampling_table()"]
    buildGraph["build_graph()"]
    trainEpoch["train_one_epoch()"]
    batchIter["batch_iter()"]
    getEmb["get_embeddings()"]
    saveEmb["save_embeddings()"]

    LINEClass -->|"order==3"| model1
    LINEClass -->|"order==3"| model2
    LINEClass -->|"order==1 or 2"| modelSingle
    model1 --> _LINEClass
    model2 --> _LINEClass
    modelSingle --> _LINEClass
    _LINEClass --> genSampling
    _LINEClass --> buildGraph
    _LINEClass --> trainEpoch
    trainEpoch --> batchIter
    LINEClass --> getEmb
    LINEClass --> saveEmb
```

Sources: [src/openne/line.py:10-272]()

---

## `_LINE`: Internal Single-Order Trainer

`_LINE` handles a single proximity order. It is never called directly by users; it is instantiated by the `LINE` wrapper.

### Constructor

[src/openne/line.py:10-28]()

| Parameter | Default | Description |
|---|---|---|
| `graph` | — | `Graph` object (see [2.1](#2.1)) |
| `rep_size` | 128 | Dimension of the embedding for this model |
| `batch_size` | 1000 | Number of positive edges per batch step |
| `negative_ratio` | 5 | Number of negative samples per positive edge |
| `order` | 3 | 1 = first-order, 2 = second-order (3 is handled at the `LINE` level) |

On construction, `gen_sampling_table()` is called first, then a TensorFlow session is opened, and `build_graph()` constructs the computation graph using Xavier initialization.

### TensorFlow Graph (`build_graph`)

[src/openne/line.py:30-56]()

Two embedding matrices are created as TensorFlow variables:

- `embeddings` — primary node embeddings, shape `[node_size, rep_size]`
- `context_embeddings` — context node embeddings, shape `[node_size, rep_size]`, used only for second-order proximity

Three placeholders drive each training step:

| Placeholder | Type | Role |
|---|---|---|
| `h` | `int32 [None]` | Head node indices |
| `t` | `int32 [None]` | Tail node indices |
| `sign` | `float32 [None]` | `+1.0` for positive samples, `-1.0` for negative samples |

Loss functions:

```
first_loss  = -mean( log_sigmoid( sign * sum(h_e  · t_e) ) )
second_loss = -mean( log_sigmoid( sign * sum(h_e  · t_e_context) ) )
```

When `order == 1`, `self.loss = self.first_loss`. Otherwise, `self.loss = self.second_loss`. The optimizer is `tf.train.AdamOptimizer(0.001)`.

### Batch Generation (`batch_iter`)

[src/openne/line.py:75-120]()

Each call to `batch_iter()` is a generator that yields `(h, t, sign)` tuples. Edges are shuffled at the start of each epoch. The generator cycles through a `mod` counter from `0` to `negative_ratio` (inclusive):

- **mod == 0** → positive batch: real edges are sampled from the shuffled edge list using alias sampling (`edge_prob`, `edge_alias`), `sign = +1.0`
- **mod > 0** → negative batch: head nodes (`h`) are reused from the previous positive batch; tail nodes (`t`) are drawn uniformly from `sampling_table`, `sign = -1.0`

**Batch generation flow:**

```mermaid
sequenceDiagram
    participant "train_one_epoch()" as trainer
    participant "batch_iter()" as batchiter
    participant "sampling_table" as stable
    participant "edge_alias / edge_prob" as alias

    trainer->>batchiter: "iterate"
    loop "for each edge window"
        batchiter->>alias: "alias sample edges (mod==0)"
        alias-->>batchiter: "(h, t) positive pairs"
        batchiter-->>trainer: "yield h, t, sign=+1"
        loop "negative_ratio times"
            batchiter->>stable: "random lookup for negative t"
            stable-->>batchiter: "sampled node indices"
            batchiter-->>trainer: "yield h, t_neg, sign=-1"
        end
    end
```

Sources: [src/openne/line.py:75-120]()

### Negative Sampling Table (`gen_sampling_table`)

[src/openne/line.py:122-189]()

Two data structures are precomputed before training:

**1. `sampling_table`** — array of size `1e8` (`uint32`). Populated proportional to `degree^0.75` for each node (the unigram distribution raised to the 3/4 power, following the word2vec negative sampling convention). A random index into this table gives a negatively-sampled node.

**2. Edge alias tables** (`edge_alias`, `edge_prob`) — implement the alias method for weighted edge sampling. Each edge is assigned a probability proportional to its weight relative to total edge weight. This enables O(1) weighted sampling from the edge distribution during positive batch construction.

```mermaid
flowchart LR
    subgraph "gen_sampling_table()"
        D["compute node_degree\n(sum of edge weights)"]
        N["normalize by degree^0.75"]
        ST["fill sampling_table\n(size=1e8)"]
        EW["compute norm_prob\nper edge (weight/total)"]
        AM["alias method\n→ edge_prob, edge_alias"]
        D --> N --> ST
        EW --> AM
    end
```

Sources: [src/openne/line.py:122-189]()

### `get_embeddings`

[src/openne/line.py:191-198]()

Evaluates the `embeddings` variable (not `context_embeddings`) in the TensorFlow session and returns a `dict` mapping node IDs (via `look_back_list`) to numpy arrays.

---

## `LINE`: Public Wrapper

[src/openne/line.py:201-271]()

`LINE` is the entry point used by `__main__.py`. It manages one or two `_LINE` instances, the training loop, and optional auto-save behavior.

### Constructor Parameters

| Parameter | Default | Description |
|---|---|---|
| `graph` | — | `Graph` object |
| `rep_size` | 128 | Total embedding dimension |
| `batch_size` | 1000 | Passed to `_LINE` |
| `epoch` | 10 | Number of training epochs |
| `negative_ratio` | 5 | Passed to `_LINE` |
| `order` | 3 | 1, 2, or 3 (see below) |
| `label_file` | `None` | If provided, evaluate F1 after each epoch |
| `clf_ratio` | 0.5 | Fraction of labeled nodes used to train the classifier |
| `auto_save` | `True` | If `True`, save the embedding from the epoch with the best Macro-F1 |

### Order Behavior

```mermaid
flowchart TD
    start["LINE.__init__()"]
    order3{"order == 3?"}
    two["Create model1 (_LINE, order=1, rep_size/2)\nCreate model2 (_LINE, order=2, rep_size/2)"]
    one["Create model (_LINE, order=1 or 2, rep_size)"]
    loop1["for epoch in range(epoch):\n  model1.train_one_epoch()\n  model2.train_one_epoch()"]
    loop2["for epoch in range(epoch):\n  model.train_one_epoch()"]
    eval["if label_file:\n  evaluate Macro-F1\n  if best: save vectors (auto_save)"]
    concat["get_embeddings():\n  concatenate vectors1 + vectors2"]
    single["get_embeddings():\n  use model.get_embeddings()"]

    start --> order3
    order3 -->|"yes"| two --> loop1 --> eval --> concat
    order3 -->|"no"| one --> loop2 --> eval --> single
```

Sources: [src/openne/line.py:201-262]()

### Auto-Save Behavior

When `label_file` is provided and `auto_save=True` (i.e., `--no-auto-save` is **not** set), after each epoch:

1. `get_embeddings()` is called to merge current model state into `self.vectors`.
2. A `Classifier` (logistic regression) is trained on `clf_ratio` of labeled nodes.
3. If the resulting `macro` F1 exceeds `self.best_result`, `self.best_vector` is updated.

After all epochs, if `auto_save` and `label_file` are both set, `self.vectors` is replaced with `self.best_vector` — the checkpoint from the highest-scoring epoch.

If `--no-auto-save` is passed on the command line, `auto_save=False` is effectively disabled and the final epoch's embeddings are always used.

Sources: [src/openne/line.py:216-251](), [src/openne/__main__.py:122-128]()

### `get_embeddings` (LINE-level)

[src/openne/line.py:253-262]()

- **order == 3**: calls `model1.get_embeddings()` and `model2.get_embeddings()`, then uses `np.append` to concatenate the two `rep_size/2` vectors into a single `rep_size` vector per node.
- **order == 1 or 2**: directly returns `model.get_embeddings()`.

### `save_embeddings`

[src/openne/line.py:264-271]()

Writes the standard OpenNE embedding file format (see [1.3](#1.3)):
- Line 1: `node_count rep_size`
- Lines 2–N+1: `node_id dim1 dim2 ... dimD`

---

## CLI Usage

LINE is invoked via `--method line`. The relevant arguments are:

| Argument | Default | Description |
|---|---|---|
| `--order` | 3 | `1` = first-order only, `2` = second-order only, `3` = concatenate both |
| `--negative-ratio` | 5 | Number of negative samples per positive edge |
| `--epochs` | 5 | Number of training epochs |
| `--representation-size` | 128 | Total embedding dimension (split evenly between models when `--order 3`) |
| `--no-auto-save` | (flag) | Disable best-epoch checkpointing; always use final epoch's embeddings |
| `--label-file` | `''` | Required for auto-save; used to evaluate F1 after each epoch |
| `--clf-ratio` | 0.5 | Fraction of labeled nodes used during per-epoch evaluation |

**Example — second-order LINE with auto-save disabled:**
```
python -m openne --method line \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --output vec_line.txt \
  --order 2 \
  --epochs 10 \
  --negative-ratio 5 \
  --no-auto-save
```

**Example — combined LINE with auto-save enabled:**
```
python -m openne --method line \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --output vec_line.txt \
  --order 3 \
  --epochs 10 \
  --label-file data/wiki/Wiki_category.txt \
  --clf-ratio 0.5
```

Sources: [src/openne/__main__.py:64-128](), [README.md:120-124]()

---

## Key Implementation Notes

- The TensorFlow `embeddings` variable name is `"embeddings" + str(order)` and context embeddings are `"context_embeddings" + str(order)`. When order=3, two separate `tf.variable_scope("model")` scopes are used, each with distinct variable names, allowing both models to coexist in one session. [src/openne/line.py:36-39]()
- The Adam optimizer learning rate is hardcoded to `0.001` inside `_LINE.build_graph`. It is not exposed as a CLI parameter. [src/openne/line.py:55]()
- Edge weights are read from `self.g.G[edge[0]][edge[1]]["weight"]`. All graphs in OpenNE assign a default weight even for unweighted inputs (see [2.1](#2.1)).
- When `order == 3`, `rep_size` is passed as `rep_size/2` to each `_LINE` instance. In Python 2 this is integer division; in Python 3 this produces a `float`, which may cause shape issues depending on TensorFlow version. [src/openne/line.py:209-210]()

---

# Page: HOPE

# HOPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/hope.py](src/openne/hope.py)
- [src/setup.py](src/setup.py)

</details>



This page documents the HOPE (High-Order Proximity preserved Embedding) algorithm as implemented in OpenNE. It covers the mathematical pipeline, the `HOPE` class interface, embedding dimension mechanics, and how to invoke it from the command line.

For general information on how all algorithms fit into the OpenNE framework, see the overview at [3](). For the graph data model that feeds into HOPE, see [2.1](). For the output file format that `save_embeddings` produces, see [1.3]().

---

## Algorithm Overview

HOPE approximates a high-order graph similarity matrix using truncated SVD and produces asymmetric embeddings that capture directional proximity. Each node receives two partial vectors — a "source" embedding and a "target" embedding — that are concatenated into a single fixed-length vector.

The implementation in OpenNE uses the **second-order adjacency similarity** variant: the similarity matrix S is defined as A², where A is the adjacency matrix of the graph. Commented-out code in `hope.py` shows an alternative Katz-index variant, but the active path uses the identity/A² formulation.

Sources: [src/openne/hope.py:25-45]()

---

## Mathematical Pipeline

**Diagram: HOPE Computation Pipeline**

```mermaid
flowchart TD
    G["Graph G\n(networkx DiGraph)"]
    A["A\nnx.to_numpy_matrix(G)"]
    Mg["M_g\nnp.eye(n)"]
    Ml["M_l\nnp.dot(A, A)"]
    S["S = inv(M_g) · M_l\n= A²"]
    SVD["Truncated SVD\nlg.svds(S, k=d//2)\n→ u, s, vt"]
    Sigma["sigma\nnp.diagflat(sqrt(s))"]
    X1["X1 = u · sigma\n(source embeddings, shape n × d/2)"]
    X2["X2 = vt.T · sigma\n(target embeddings, shape n × d/2)"]
    X["self._X\nnp.concatenate([X1, X2], axis=1)\n(shape n × d)"]

    G --> A
    A --> Mg
    A --> Ml
    Mg --> S
    Ml --> S
    S --> SVD
    SVD --> Sigma
    Sigma --> X1
    Sigma --> X2
    X1 --> X
    X2 --> X
```

Sources: [src/openne/hope.py:25-45]()

Each step in detail:

| Step | Operation | Notes |
|------|-----------|-------|
| **A** | `nx.to_numpy_matrix(graph)` | Full dense adjacency matrix, shape n×n |
| **M_g** | `np.eye(n)` | Identity matrix; simplifies S = M_g⁻¹·M_l to just M_l |
| **M_l** | `np.dot(A, A)` | A² captures 2-hop neighborhood structure |
| **S** | `np.linalg.inv(M_g) @ M_l` | Since M_g = I, this is equivalent to S = A² |
| **SVD** | `lg.svds(S, k=d//2)` | Truncated SVD; only the top `d//2` singular values/vectors |
| **sigma** | `np.diagflat(np.sqrt(s))` | Square root of singular values, shape (d/2)×(d/2) |
| **X1** | `u @ sigma` | Left singular vectors scaled by √σ, shape n×(d/2) |
| **X2** | `vt.T @ sigma` | Right singular vectors scaled by √σ, shape n×(d/2) |
| **_X** | `np.concatenate((X1, X2), axis=1)` | Final embedding, shape n×d |

Sources: [src/openne/hope.py:25-45]()

> **Note on the commented-out Katz variant:** Lines 30–32 in `hope.py` contain an alternative formulation using `self._beta = 0.0728`, `M_g = I - β·A`, and `M_l = β·A`. This produces a Katz-index similarity matrix. It is not active in the current implementation.

Sources: [src/openne/hope.py:30-32]()

---

## Embedding Dimension Split

Because `svds` is called with `k=d//2`, the output dimension is always `d` (the requested representation size), composed of two halves:

- **First `d/2` dimensions** — derived from left singular vectors `u` (source side)
- **Last `d/2` dimensions** — derived from right singular vectors `vt.T` (target side)

If `d` is odd, `d//2` rounds down, and the concatenation yields `2*(d//2)` dimensions, which may be less than `d`. It is safest to use an even value for `--representation-size` with HOPE.

Sources: [src/openne/hope.py:40-45]()

---

## Class Interface

**Diagram: HOPE Class Structure**

```mermaid
classDiagram
    class HOPE {
        +_d : int
        +_graph : DiGraph
        +g : Graph
        +_node_num : int
        +_X : ndarray
        +__init__(graph, d)
        +learn_embedding()
        +vectors : dict
        +save_embeddings(filename)
    }

    class Graph {
        +G : DiGraph
        +node_size : int
        +look_back_list : list
    }

    HOPE --> Graph : "reads .G, .node_size,\n.look_back_list"
```

Sources: [src/openne/hope.py:14-62]()

### Constructor

```
HOPE(graph, d)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `graph` | `Graph` | OpenNE `Graph` object (see [2.1]()) |
| `d` | `int` | Target embedding dimension; internally uses `d//2` singular values |

The constructor immediately calls `learn_embedding()`, so embeddings are computed at instantiation time.

Sources: [src/openne/hope.py:15-23]()

### `learn_embedding()`

Executes the full mathematical pipeline described above. Stores the result in `self._X`, a NumPy array of shape `(n, d)`.

Sources: [src/openne/hope.py:25-45]()

### `vectors` property

Returns a `dict` mapping original node IDs (from `look_back_list`) to their embedding vectors (NumPy arrays of length `d`).

```python
# Internal mapping:
for i, embedding in enumerate(self._X):
    vectors[look_back[i]] = embedding
```

The `look_back_list` from the `Graph` object is the authoritative mapping from integer matrix indices back to original node identifiers. See [2.1]() for details.

Sources: [src/openne/hope.py:47-53]()

### `save_embeddings(filename)`

Writes embeddings to a text file in the standard OpenNE format (see [1.3]()):

```
<node_count> <d>
<node_id> <dim1> <dim2> ... <dimd>
...
```

Sources: [src/openne/hope.py:55-62]()

---

## Invocation

### Command-Line

HOPE has no algorithm-specific parameters beyond the shared `--representation-size`. Invoke it as:

```bash
python -m openne --method hope \
    --input data/wiki/Wiki_edgelist.txt \
    --graph-format edgelist \
    --output embeddings.txt \
    --representation-size 128
```

HOPE accepts `--directed` and `--weighted` flags, which affect how the `Graph` object reads the edge list, but the HOPE algorithm itself is agnostic to these — it operates directly on the adjacency matrix.

Sources: [src/openne/__main__.py:152-153]()

### In `__main__.py`

```python
elif args.method == 'hope':
    model = hope.HOPE(graph=g, d=args.representation_size)
```

Sources: [src/openne/__main__.py:152-153]()

---

## Dependencies

| Library | Usage |
|---------|-------|
| `networkx` | `nx.to_numpy_matrix()` — converts graph to dense adjacency matrix |
| `numpy` | `np.eye`, `np.dot`, `np.linalg.inv`, `np.diagflat`, `np.sqrt`, `np.concatenate` |
| `scipy.sparse.linalg` | `lg.svds()` — truncated SVD |

> Despite `scipy.sparse.linalg` being used for `svds`, the matrix `S` passed into it is a **dense** NumPy matrix, not a sparse matrix. For large graphs, this is the primary memory bottleneck.

Sources: [src/openne/hope.py:1-8]()

---

## Benchmark Performance

From the Wiki dataset benchmark (2405 nodes, 17981 edges):

| Algorithm | Time | Micro-F1 | Macro-F1 |
|-----------|------|----------|----------|
| OpenNE (HOPE) | 3.2s | 0.601 | 0.438 |
| OpenNE (DeepWalk) | 42s | 0.658 | 0.570 |
| OpenNE (GraRep) | 23.7s | 0.649 | 0.507 |
| OpenNE (GraphFactorization) | 12.5s | 0.637 | 0.450 |

HOPE is the fastest algorithm in the benchmark, at 3.2 seconds, at the cost of lower F1 scores compared to random-walk-based methods.

Sources: [README.md:41-54]()

---

# Page: Laplacian Eigenmaps

# Laplacian Eigenmaps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/lap.py](src/openne/lap.py)

</details>



This page documents the Laplacian Eigenmaps algorithm as implemented in OpenNE, covering the mathematical pipeline, the specific class and methods in `src/openne/lap.py`, and how it integrates with the rest of the framework. For the general embedding algorithm overview, see [3](). For the CLI arguments used to invoke this method, see [1.2]().

---

## Overview

Laplacian Eigenmaps (LE) is a spectral graph embedding method. It maps each node to a low-dimensional vector by computing eigenvectors of the **normalized graph Laplacian**. Nodes that are connected by edges (or share neighbors) end up with similar embeddings, because the Laplacian's eigenvectors vary smoothly over the graph structure.

In OpenNE, LE is invoked with `--method lap`. It has no algorithm-specific CLI parameters beyond `--representation-size`.

---

## Mathematical Pipeline

The algorithm operates in three stages:

1. **Adjacency matrix construction** — the graph is converted to a dense `n × n` NumPy array.
2. **Normalized Laplacian construction** — the standard combinatorial Laplacian is symmetrically normalized by the degree matrix.
3. **Eigendecomposition and eigenvector selection** — eigenvectors corresponding to the smallest positive eigenvalues are selected as the node embeddings.

### Normalized Laplacian

Given:
- **A** — the adjacency matrix
- **D** — the diagonal degree matrix, where `D[i,i] = sum of row i of A`
- **L = D − A** — the unnormalized Laplacian

The normalized Laplacian is:

```
L_norm = D^{-1/2} · L · D^{-1/2}
```

`L_norm` has eigenvalues in `[0, 2]`. The smallest eigenvalue is always 0 (or near 0 for disconnected graphs), corresponding to a trivial constant eigenvector that carries no structural information.

### Eigenvalue Selection

After eigendecomposition, eigenvectors paired with eigenvalues **≤ 1e-10** are discarded. The next `rep_size` eigenvectors (i.e., columns `start` through `start + rep_size`) form the embedding matrix.

| Eigenvalue range | Treatment |
|---|---|
| `w[i] <= 1e-10` | Skipped (near-zero / trivial) |
| Next `rep_size` values | Selected as node embeddings |

Sources: [src/openne/lap.py:40-51]()

---

## Class Structure

**Module:** `src/openne/lap.py`  
**Class:** `LaplacianEigenmaps`

```
LaplacianEigenmaps
├── __init__(graph, rep_size=128)
├── getAdj()
├── getLap()
├── get_train()
└── save_embeddings(filename)
```

### Method Reference

| Method | Purpose |
|---|---|
| `__init__` | Initializes, builds adjacency matrix, runs `get_train()`, populates `self.vectors` |
| `getAdj()` | Alternative adjacency builder iterating over edges (not used in the main pipeline) |
| `getLap()` | Constructs the normalized Laplacian `D^{-1/2} L D^{-1/2}` |
| `get_train()` | Calls `getLap()`, runs `np.linalg.eigh`, filters eigenvalues, returns embedding matrix |
| `save_embeddings(filename)` | Writes node vectors to a text file in the standard OpenNE output format |

Sources: [src/openne/lap.py:9-59]()

---

## Code Pipeline Diagram

**Diagram: Laplacian Eigenmaps execution flow**

```mermaid
flowchart TD
    A["LaplacianEigenmaps.__init__\n(graph, rep_size)"] --> B["nx.to_numpy_array(g.G)\n→ self.adj_mat"]
    A --> C["get_train()"]
    C --> D["getLap()"]
    D --> D1["degree_mat = diag(sum(adj_mat, axis=1))"]
    D1 --> D2["deg_trans = diag(1 / sqrt(degree))"]
    D2 --> D3["L = degree_mat - adj_mat"]
    D3 --> D4["norm_lap_mat = deg_trans @ L @ deg_trans"]
    D4 --> E["np.linalg.eigh(norm_lap_mat)\n→ w (eigenvalues), vec (eigenvectors)"]
    E --> F["Filter: find first i where w[i] > 1e-10\n→ start index"]
    F --> G["vec[:, start : start + rep_size]\n→ embedding matrix"]
    G --> H["self.embeddings"]
    H --> I["Populate self.vectors\n{node_id: embedding_vector}\nusing g.look_back_list"]
    I --> J["save_embeddings(filename)"]
```

Sources: [src/openne/lap.py:9-59]()

---

## Key Implementation Details

### Adjacency Matrix

`__init__` uses `nx.to_numpy_array(self.g.G)` to produce the adjacency matrix directly from the NetworkX graph object. The class also contains `getAdj()`, which manually iterates over `self.g.G.edges()` to build the matrix using `self.g.look_up_dict` for index mapping — but `getAdj()` is **not called** anywhere in the current pipeline; `nx.to_numpy_array` is used instead.

Sources: [src/openne/lap.py:13-27]()

### Degree and Normalization

In `getLap()`:
- `np.sum(self.adj_mat, axis=1)` computes per-node degrees (row sums).
- `np.reciprocal(np.sqrt(...))` computes `D^{-1/2}`.
- `np.nan_to_num(deg_trans)` ensures isolated nodes (degree 0) do not produce `inf` values.

Sources: [src/openne/lap.py:30-38]()

### Eigendecomposition

`np.linalg.eigh` is used rather than `np.linalg.eig`. `eigh` is appropriate here because the normalized Laplacian is **real and symmetric**, and `eigh` returns eigenvalues in ascending sorted order, which is required for the filtering step to work correctly.

Sources: [src/openne/lap.py:41-42]()

### Near-zero Eigenvalue Threshold

The threshold `1e-10` is hardcoded. For a connected graph there will be exactly one zero eigenvalue; for disconnected graphs there will be one per connected component. All are skipped.

Sources: [src/openne/lap.py:44-48]()

### Node-to-Vector Mapping

After `get_train()` returns the embedding matrix, `__init__` iterates over the rows and maps each row index back to a node ID using `self.g.look_back_list` (see [2.1]() for documentation of this mapping). The result is stored in `self.vectors`, a `dict` of the form `{node_id: numpy_array}`.

Sources: [src/openne/lap.py:17-20]()

---

## Data Flow: Graph to Embedding

**Diagram: Data entities and code symbols**

```mermaid
flowchart LR
    G["Graph object\n(self.g)"] -->|"g.G (nx.DiGraph)"| NX["nx.to_numpy_array\n→ self.adj_mat\n(numpy ndarray, n×n)"]
    G -->|"g.look_back_list"| LB["Index-to-node mapping"]
    NX --> LAP["getLap()\n→ norm_lap_mat"]
    LAP --> EIG["np.linalg.eigh\n→ w, vec"]
    EIG --> SEL["vec[:, start:start+rep_size]\n→ self.embeddings"]
    SEL --> VEC["self.vectors\n{node_id → ndarray of shape (rep_size,)}"]
    LB --> VEC
    VEC --> SAVE["save_embeddings(filename)\n→ text file"]
```

Sources: [src/openne/lap.py:9-59](), [src/openne/__main__.py:159-160]()

---

## CLI Invocation

Laplacian Eigenmaps is invoked by passing `--method lap` to the CLI. The only algorithm-relevant parameter is `--representation-size`.

```
python -m openne \
    --method lap \
    --input data/cora/cora_edgelist.txt \
    --graph-format edgelist \
    --output embeddings.txt \
    --representation-size 128 \
    --label-file data/cora/cora_labels.txt
```

In `__main__.py`, the dispatch is:

```python
elif args.method == 'lap':
    model = lap.LaplacianEigenmaps(g, rep_size=args.representation_size)
```

Sources: [src/openne/__main__.py:159-160]()

---

## Output Format

`save_embeddings` writes a plain-text file in the standard OpenNE format:

```
<num_nodes> <rep_size>
<node_id> <dim_1> <dim_2> ... <dim_rep_size>
...
```

The first line is a header. Each subsequent line is a node ID followed by `rep_size` space-separated floats. See [1.3]() for the full output format specification.

Sources: [src/openne/lap.py:53-59]()

---

## Known Limitations

| Concern | Detail |
|---|---|
| Dense matrix only | `nx.to_numpy_array` produces a full `n × n` dense matrix. Memory usage is O(n²), making this unsuitable for very large graphs. |
| Full eigendecomposition | `np.linalg.eigh` computes **all** eigenvectors, not just the needed `rep_size`. For large graphs, a truncated solver (e.g., `scipy.sparse.linalg.eigsh`) would be more efficient. |
| `getAdj()` is unused | The manual edge-iteration method exists but is dead code. `nx.to_numpy_array` is used instead. |
| Disconnected graphs | Multiple zero eigenvalues are all skipped, which is correct behavior, but the available embedding dimensions are silently reduced if `rep_size` exceeds the number of non-trivial eigenvalues. |

Sources: [src/openne/lap.py:9-59]()

---

## Benchmark Performance

On the Wiki dataset (2405 nodes, 17981 edges), as reported in `README.md`:

| Method | Time | Micro-F1 | Macro-F1 |
|---|---|---|---|
| OpenNE(LaplacianEigenmaps) | 4.9s | 0.277 | 0.073 |
| OpenNE(HOPE) | 3.2s | 0.601 | 0.438 |
| OpenNE(GraphFactorization) | 12.5s | 0.637 | 0.450 |

LE's low F1 scores on the Wiki dataset are expected: the algorithm only captures the immediate neighborhood structure encoded in the Laplacian, without multi-hop or global structural information.

Sources: [README.md:53]()

---

# Page: Locally Linear Embedding (LLE)

# Locally Linear Embedding (LLE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/line.py](src/openne/line.py)
- [src/openne/lle.py](src/openne/lle.py)

</details>



This page documents the LLE algorithm as implemented in OpenNE: how the graph is converted into a matrix, how the embedding is computed, and how the result is saved. For context on the overall algorithm landscape, see the [Embedding Algorithms overview](#3). For information on Laplacian Eigenmaps, which follows a related spectral approach, see [Laplacian Eigenmaps](#3.4).

---

## Overview

LLE (Locally Linear Embedding) adapts the classic manifold-learning algorithm to graph-structured data. The core idea is to treat the row-normalized adjacency matrix as a linear reconstruction operator — each node should be reconstructable as a linear combination of its neighbors. The embedding is derived by finding the low-dimensional space that best preserves this local reconstruction.

The implementation lives entirely in [src/openne/lle.py]().

---

## Algorithm Pipeline

**Algorithm: LLE Computation Pipeline**

```mermaid
flowchart TD
    G["Graph\n(graph.Graph object)"]
    UG["Undirected graph\n(graph.to_undirected)"]
    A["Sparse adjacency matrix A\n(nx.to_scipy_sparse_matrix)"]
    AN["Row-normalized A\n(normalize, norm='l1', axis=1)"]
    IminA["I - A\n(sp.eye - A)"]
    SVD["Truncated SVD\n(lg.svds, k=d+1, which='SM')"]
    VT["Right singular vectors vt.T\n(shape: n x (d+1))"]
    X["Embedding matrix _X\n(columns 1..d, skip column 0)"]
    OUT["vectors dict\n(node_id -> embedding)"]

    G --> UG
    UG --> A
    A --> AN
    AN --> IminA
    IminA --> SVD
    SVD --> VT
    VT --> X
    X --> OUT
```

Sources: [src/openne/lle.py:32-46]()

### Step-by-Step Breakdown

| Step | Operation | Code Construct |
|------|-----------|---------------|
| 1 | Convert directed graph to undirected | `graph.to_undirected()` |
| 2 | Build sparse adjacency matrix | `nx.to_scipy_sparse_matrix(graph)` |
| 3 | L1-normalize each row | `normalize(A, norm='l1', axis=1, copy=False)` |
| 4 | Compute `I - A` | `sp.eye(n) - A` |
| 5 | Truncated SVD for `d+1` smallest singular values | `lg.svds(I_min_A, k=d+1, which='SM')` |
| 6 | Take right singular vectors, skip first | `vt.T[:, 1:]` |

**Why `I - A`?** After row-normalizing `A`, each row sums to 1, encoding a local reconstruction. The matrix `I - A` captures the residual — how much each node deviates from being a perfect weighted average of its neighbors. The eigenvectors of this matrix with near-zero eigenvalues correspond to directions of minimal reconstruction error, i.e., the best low-dimensional embedding.

**Why skip the first singular vector?** The smallest singular value is near zero and corresponds to a trivial, constant eigenvector (analogous to the DC component in spectral methods). Columns `1` through `d` carry the meaningful embedding dimensions.

Sources: [src/openne/lle.py:32-46]()

---

## Class and Method Reference

**Diagram: LLE Code Entity Map**

```mermaid
classDiagram
    class LLE {
        +int _d
        +str _method_name
        +Graph g
        +int _node_num
        +ndarray _X
        +__init__(graph, d)
        +learn_embedding()
        +vectors
        +save_embeddings(filename)
    }

    class Graph {
        +DiGraph G
        +list look_back_list
        +dict look_up_dict
        +int node_size
    }

    LLE --> Graph : "reads g.G, g.look_back_list,\ng.node_size"
```

Sources: [src/openne/lle.py:14-64]()

### `__init__(graph, d)`

[src/openne/lle.py:16-30]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `graph` | `Graph` | The OpenNE `Graph` object wrapping a `networkx.DiGraph` |
| `d` | `int` | Target embedding dimensionality |

Stores `d` as `self._d`, stores the graph, reads `node_size`, then immediately calls `learn_embedding()`.

---

### `learn_embedding()`

[src/openne/lle.py:32-46]()

Executes the full pipeline described above. Stores the result in `self._X` as a NumPy array of shape `(n_nodes, d)`. Returns the tuple `(self._X, elapsed_time)`, though the return value is not used by the caller.

**Note:** The method calls `graph.to_undirected()` before processing. Any directional information in the input graph is discarded.

---

### `vectors` (property)

[src/openne/lle.py:49-55]()

Returns a `dict` mapping original node IDs (strings or integers, as stored in `look_back_list`) to their NumPy embedding vectors. The mapping is constructed by iterating over `self._X` rows in order and looking up the original node ID at each index via `self.g.look_back_list`.

---

### `save_embeddings(filename)`

[src/openne/lle.py:57-64]()

Writes the embedding to a text file in the standard OpenNE format:

```
<num_nodes> <dim>
<node_id> <v1> <v2> ... <vd>
...
```

The first line contains node count and dimensionality. Each subsequent line contains a node ID followed by its `d` floating-point embedding values, space-separated.

---

## Parameters and CLI

LLE has no algorithm-specific CLI flags beyond the shared `--representation-size` parameter. It is invoked via:

```
python -m openne --method lle --input <graph_file> --output <output_file> [--representation-size 128]
```

| CLI Argument | Default | Description |
|---|---|---|
| `--method` | *(required)* | Set to `lle` to select this algorithm |
| `--input` | *(required)* | Path to graph file |
| `--output` | *(required)* | Path to write embedding file |
| `--graph-format` | `adjlist` | `adjlist` or `edgelist` |
| `--representation-size` | `128` | Embedding dimensionality `d` |
| `--directed` | `False` | Graph direction flag — **ignored internally** (always converted to undirected) |
| `--label-file` | `''` | Optional; enables post-hoc F1 evaluation |

The dispatcher in `__main__.py` instantiates LLE as:

```python
model = lle.LLE(graph=g, d=args.representation_size)
```

[src/openne/__main__.py:150-151]()

After the model is constructed, `__main__.py` calls `model.save_embeddings(args.output)` and optionally runs the classifier evaluation if `--label-file` is provided.

Sources: [src/openne/__main__.py:150-151](), [src/openne/__main__.py:166-175]()

---

## Data Flow in Context

**Diagram: LLE Data Flow within OpenNE**

```mermaid
flowchart LR
    CLI["CLI\n--method lle\n--representation-size d"]
    Main["__main__.py\nmain()"]
    GraphObj["graph.Graph\ng.G, g.look_back_list"]
    LLEInit["lle.LLE.__init__\n(graph, d)"]
    LearnEmb["lle.LLE.learn_embedding\nnx, scipy.sparse, sklearn"]
    Vectors["lle.LLE.vectors\ndict: node_id -> ndarray"]
    SaveEmb["lle.LLE.save_embeddings\n(filename)"]
    OutFile["Output file\nnode embeddings"]
    Classify["classify.Classifier\nF1 evaluation (optional)"]

    CLI --> Main
    Main --> GraphObj
    Main --> LLEInit
    GraphObj --> LLEInit
    LLEInit --> LearnEmb
    LearnEmb --> Vectors
    Vectors --> SaveEmb
    SaveEmb --> OutFile
    Vectors --> Classify
```

Sources: [src/openne/__main__.py:108-175](), [src/openne/lle.py:14-64]()

---

## Dependencies

| Library | Usage in LLE |
|---------|-------------|
| `networkx` | `nx.to_scipy_sparse_matrix` to build sparse adjacency |
| `scipy.sparse` | `sp.eye` for identity matrix construction |
| `scipy.sparse.linalg` | `lg.svds` for truncated SVD |
| `sklearn.preprocessing` | `normalize` for L1 row normalization |
| `numpy` | Array operations on `vt` |

Sources: [src/openne/lle.py:1-9]()

---

## Limitations and Notes

- **Directionality is discarded.** The graph is always converted to undirected before processing, regardless of the `--directed` flag. Directed graph structure is lost.
- **No iteration or training.** LLE is a closed-form, single-pass computation. There are no `--epochs` or learning rate parameters.
- **Sparse solver dependency.** `lg.svds` with `which='SM'` (smallest magnitude) can be numerically sensitive on poorly connected graphs. Disconnected graphs may produce unexpected results.
- **Embedding dimension must be less than `n_nodes - 1`**, since `svds` requires `k < min(matrix dimensions)` and one dimension is discarded.

---

# Page: Graph Factorization

# Graph Factorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/gf.py](src/openne/gf.py)

</details>



This page documents the **Graph Factorization** (GF) algorithm implementation in OpenNE, covering its mathematical formulation, TensorFlow training pipeline, cost function design, and CLI parameters. For a broader overview of all supported algorithms, see [Embedding Algorithms](#3). For the Graph data model that feeds the adjacency matrix, see [Graph Data Model](#2.1).

---

## Overview

Graph Factorization learns a low-dimensional embedding for each node by factorizing the graph's weighted adjacency matrix. The objective is to find an embedding matrix **V** (shape `[N, d]`) such that `V @ V^T ≈ A`, where **A** is the adjacency matrix. A key design choice is that the reconstruction error is only computed over **existing edges** — non-edges do not contribute to the loss, which is enforced by the `AdjMask` tensor.

The implementation is located in [src/openne/gf.py]() and is invoked via `--method gf` in the CLI.

---

## Algorithm: Mathematical Formulation

The optimization objective is:

```
cost = Σ [ (A_ij - V_i · V_j)² × Mask_ij ] + λ × Σ ||V_i||²
```

Where:
- **A** is the `N × N` weighted adjacency matrix
- **V** is the `N × d` embedding matrix (the learned variable)
- **Mask_ij = 1** if edge `(i, j)` exists, **0** otherwise
- **λ** (`weight_decay`) is the L2 regularization coefficient

The mask restricts gradient flow to only the observed edges; pairs of nodes with no edge are excluded from the squared reconstruction loss. This is essential for tractability — computing the full `N × N` dot product but only penalizing edges.

---

## Class and Method Reference

**Class:** `GraphFactorization` in [src/openne/gf.py:11-74]()

### Constructor

```
GraphFactorization(graph, rep_size=128, epoch=120, learning_rate=0.003, weight_decay=1.)
```

| Parameter | Internal Name | Default | Description |
|---|---|---|---|
| `graph` | `self.g` | — | `Graph` object from `graph.py` |
| `rep_size` | `self.rep_size` | `128` | Dimension `d` of each node embedding |
| `epoch` | `self.max_iter` | `120` | Number of gradient descent steps |
| `learning_rate` | `self.lr` | `0.003` | Adam optimizer learning rate |
| `weight_decay` | `self.lamb` | `1.0` | L2 regularization weight λ |

The constructor immediately runs the full pipeline:
1. Builds the adjacency matrix via `getAdj()`
2. Trains the TensorFlow graph via `get_train()`
3. Populates `self.vectors` (a `dict` mapping node ID → embedding array)

Sources: [src/openne/gf.py:12-29]()

---

### `getAdj()`

[src/openne/gf.py:31-37]()

Builds a dense `numpy` adjacency matrix of shape `[node_size, node_size]`. It uses `self.g.look_up_dict` to map node IDs to matrix row/column indices, and reads the `'weight'` edge attribute from the underlying `networkx.DiGraph`.

- Unweighted graphs (default) will have edge weights of `1.0`
- The resulting matrix is a plain `numpy` float array, not sparse

Sources: [src/openne/gf.py:31-37]()

---

### `get_train()`

[src/openne/gf.py:39-66]()

Defines and runs the TensorFlow computation graph. Steps:

1. **Compute `mat_mask`**: a binary `numpy` array where `mat_mask[i][j] = 1.0` if the adjacency value is positive, else `0.0`
2. **Define `_embeddings`**: a `tf.Variable` of shape `[node_size, rep_size]`, initialized with Xavier initialization via `tf.contrib.layers.xavier_initializer()`
3. **Define placeholders**: `Adj` and `AdjMask`, both `float32` tensors of shape `[node_size, node_size]`
4. **Define `cost`**: the masked reconstruction loss + L2 penalty (see formula above)
5. **Define `train_op`**: `tf.train.AdamOptimizer(self.lr).minimize(cost)`
6. **Run the training loop** for `self.max_iter` steps, printing cost every 50 steps
7. **Return** `self.sess.run(_embeddings)` — the final embedding matrix

The entire adjacency matrix is fed as a `feed_dict` on every step. This means GF operates in **full-batch mode**, making it suitable only for graphs that fit in memory.

Sources: [src/openne/gf.py:39-66]()

---

### `save_embeddings(filename)`

[src/openne/gf.py:68-74]()

Writes embeddings to a text file in the standard OpenNE output format:

```
<num_nodes> <rep_size>
<node_id> <dim1> <dim2> ... <dimd>
...
```

Uses `self.vectors`, which is keyed by original node IDs (via `self.g.look_back_list`).

Sources: [src/openne/gf.py:68-74]()

---

## Data Flow Diagram

**Diagram: GraphFactorization Internal Pipeline**

```mermaid
flowchart TD
    G["graph.Graph\n(input)"]
    A["getAdj()\nnumpy adj matrix\n[N x N]"]
    M["mat_mask\nbinary numpy array\n(adj > 0)"]
    V["_embeddings\ntf.Variable\n[N x rep_size]"]
    Adj["Adj\ntf.placeholder\n[N x N]"]
    AdjMask["AdjMask\ntf.placeholder\n[N x N]"]
    Cost["cost\nmasked reconstruction\n+ L2 regularization"]
    Opt["train_op\nAdamOptimizer"]
    Out["self.embeddings\nnumpy array\n[N x rep_size]"]
    Vec["self.vectors\ndict: node_id -> embedding"]

    G --> A
    A --> M
    A --> Adj
    M --> AdjMask
    V --> Cost
    Adj --> Cost
    AdjMask --> Cost
    Cost --> Opt
    Opt --> Out
    Out --> Vec
```

Sources: [src/openne/gf.py:11-66]()

---

## Cost Function Diagram

**Diagram: Cost Function Components**

```mermaid
flowchart LR
    subgraph "Reconstruction Term"
        Adj2["Adj\n(N x N)"]
        Emb["_embeddings @ _embeddings^T\n(N x N)"]
        Diff["element-wise square\nof (Adj - product)"]
        Mask["multiply by AdjMask\n(zero out non-edges)"]
        Sum1["tf.reduce_sum"]
    end

    subgraph "Regularization Term"
        EmbSq["tf.square(_embeddings)"]
        Sum2["tf.reduce_sum"]
        Lamb["multiply by lamb\n(weight_decay)"]
    end

    Total["total cost\n(sum of both terms)"]

    Adj2 --> Diff
    Emb --> Diff
    Diff --> Mask
    Mask --> Sum1
    Sum1 --> Total
    EmbSq --> Sum2
    Sum2 --> Lamb
    Lamb --> Total
```

Sources: [src/openne/gf.py:51-53]()

---

## CLI Integration

GF is dispatched in [src/openne/__main__.py:161-163]() when `--method gf` is passed:

```
model = gf.GraphFactorization(g, rep_size=args.representation_size,
                              epoch=args.epochs, learning_rate=args.lr,
                              weight_decay=args.weight_decay)
```

### CLI Parameters for GraphFactorization

| CLI Argument | Type | Default | Passed As |
|---|---|---|---|
| `--representation-size` | `int` | `128` | `rep_size` |
| `--epochs` | `int` | `5` | `epoch` |
| `--lr` | `float` | `0.01` | `learning_rate` |
| `--weight-decay` | `float` | `5e-4` | `weight_decay` |

> **Note:** The class-level defaults (`epoch=120`, `learning_rate=0.003`, `weight_decay=1.0`) differ from the CLI defaults. When invoked from the command line, the CLI defaults take precedence. Tune `--epochs` upward (e.g., 120+) for better convergence.

Sources: [src/openne/__main__.py:84-85](), [src/openne/__main__.py:161-163](), [src/openne/gf.py:12]()

---

## AdjMask Design

The `AdjMask` placeholder is a key design decision. The full reconstruction term `(A - V V^T)^2` would penalize all `N^2` entries — including node pairs with no edge, where the target value is `0`. This would aggressively push all embeddings toward zero for non-adjacent nodes, conflicting with the goal of capturing graph structure.

By multiplying by `AdjMask`, the loss only measures how well the model reconstructs the **existing** adjacency values (edge weights). The L2 term `λ ||V||²` then serves as the only force preventing the embeddings from growing unboundedly.

This is computed in [src/openne/gf.py:43]() as:

```python
mat_mask = 1. * (adj_mat > 0)
```

---

## Benchmark Results

From the Wiki dataset benchmark (2405 nodes, 17981 edges, directed):

| Metric | Value |
|---|---|
| Time | 12.5s |
| Micro-F1 | 0.637 |
| Macro-F1 | 0.450 |

Sources: [README.md:51]()

---

## Implementation Notes

- **TensorFlow version**: Uses `tf.contrib.layers.xavier_initializer()` and `tf.Session()`, which are TF 1.x APIs. This will not work with TF 2.x without compatibility shims.
- **Full-batch training**: The entire adjacency matrix is fed to the session on every step. This limits scalability to graphs where `N × N` floats fit in GPU/CPU memory.
- **Directed graphs**: `getAdj()` only sets `adj[i][j]` for edges `(i, j)` as returned by `G.edges()`. For undirected graphs loaded via `read_adjlist`, both directions will be present in the `DiGraph`, so both `adj[i][j]` and `adj[j][i]` will be set.
- **Session lifecycle**: `self.sess` is created in `__init__` and never explicitly closed.

Sources: [src/openne/gf.py:20](), [src/openne/gf.py:31-37](), [src/openne/gf.py:45]()

---

# Page: SDNE

# SDNE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)
- [src/openne/sdne.py](src/openne/sdne.py)

</details>



This page documents the Structural Deep Network Embedding (SDNE) implementation in OpenNE. It covers both the `SDNE` and `SDNE2` classes in `src/openne/sdne.py`, including the autoencoder architecture, loss formulation, hyperparameters, and the training pipeline. For information on how SDNE fits into the broader algorithm landscape, see [Embedding Algorithms](#3). For CLI argument definitions shared across all methods, see [Command-Line Interface](#1.2).

---

## Overview

SDNE learns node embeddings by training a deep autoencoder whose input and reconstruction target is each node's adjacency row — a vector encoding direct connectivity to all other nodes. The loss function simultaneously optimizes two structural objectives:

- **L_2nd (Second-order proximity)**: The reconstructed adjacency row should match the original, preserving neighborhood structure.
- **L_1st (First-order proximity)**: Nodes connected by an edge should have similar embeddings in the latent space.

The middle layer of the autoencoder (the bottleneck) is extracted as the final node embedding.

---

## Architecture

### `fc_op` — Fully Connected Layer Builder

[src/openne/sdne.py:9-20]()

`fc_op` is a standalone function that creates a single fully connected (dense) layer. It is used as a building block for both the encoder and decoder.

| Parameter | Description |
|---|---|
| `input_op` | The incoming tensor |
| `name` | TF name scope for the layer |
| `n_out` | Number of output neurons |
| `layer_collector` | A list that accumulates `[kernel, biases]` pairs for regularization |
| `act_func` | Activation function; defaults to `tf.nn.leaky_relu` |

Weights are initialized with Xavier initialization (`tf.contrib.layers.xavier_initializer`). Each call appends the `[kernel, biases]` pair to `layer_collector` so that the training loop can apply L1/L2 regularization across all weights.

Sources: [src/openne/sdne.py:9-20]()

---

### Autoencoder Network Shape

The `encoder_layer_list` argument defines the sizes of the encoder's hidden layers. The decoder mirrors the encoder in reverse. The full network topology for a graph with `N` nodes and `encoder_layer_list=[1000, 128]` is:

**Network Topology Diagram**

```mermaid
graph LR
    input["Input\nAdjRow (N)"]
    enc1["Encoder Layer 1\n(1000)"]
    enc2["Encoder Layer 2 / Bottleneck\n(128) = embedding"]
    dec1["Decoder Layer 1\n(1000)"]
    dec2["Decoder Output\nReconstruction (N)"]

    input --> enc1
    enc1 --> enc2
    enc2 --> dec1
    dec1 --> dec2
```

The `encoder_layer_list` is prepended with `self.node_size` internally, making `self.encoder_layer_list = [N] + encoder_layer_list`. The embedding dimension (`self.dim`) is always `encoder_layer_list[-1]`.

Sources: [src/openne/sdne.py:23-47]()

---

### Class Structure Diagram

**SDNE Class and Function Relationships**

```mermaid
graph TD
    fcop["fc_op(input_op, name, n_out, layer_collector, act_func)"]
    SDNE["class SDNE"]
    SDNE2["class SDNE2"]
    getAdj["SDNE.getAdj()"]
    train["SDNE.train()"]
    saveEmb["SDNE.save_embeddings(filename)"]
    getAdj2["SDNE2.getAdj()"]
    model_fn["SDNE2.model(node, layer_collector, scope_name)"]
    gen_batch["SDNE2.generate_batch(shuffle)"]
    get_train["SDNE2.get_train()"]
    saveEmb2["SDNE2.save_embeddings(filename)"]

    SDNE --> getAdj
    SDNE --> train
    SDNE --> saveEmb
    train --> fcop

    SDNE2 --> getAdj2
    SDNE2 --> model_fn
    SDNE2 --> gen_batch
    SDNE2 --> get_train
    SDNE2 --> saveEmb2
    get_train --> model_fn
    model_fn --> fcop
```

Sources: [src/openne/sdne.py:1-306]()

---

## SDNE Class

[src/openne/sdne.py:23-155]()

### Constructor

```
SDNE(graph, encoder_layer_list, alpha, beta, nu1, nu2, batch_size, epoch, learning_rate)
```

On construction, the class:
1. Builds the full adjacency matrix via `getAdj()`.
2. Calls `train()`, which defines the TF computation graph, runs the training loop, and returns the final embedding matrix.
3. Populates `self.vectors` by mapping each node's index back to its original ID using `look_back_list`.

### `getAdj`

[src/openne/sdne.py:65-71]()

Constructs a dense `(node_size, node_size)` NumPy adjacency matrix. Edge weights are read directly from `self.g.G[edge[0]][edge[1]]['weight']`. Node-to-index mapping uses `self.g.look_up_dict`.

### `train`

[src/openne/sdne.py:73-147]()

Defines and runs the full TF training graph. The key steps are:

1. **Placeholders**: `AdjBatch` (the adjacency rows for the current mini-batch), `Adj` (the submatrix for first-order loss), `B` (the beta weight matrix).
2. **Encoder**: Applies `fc_op` from layer 1 to `encoder_layer_num - 1`.
3. **Decoder**: Applies `fc_op` in reverse, ending at the input dimension.
4. **Loss computation**: L_1st, L_2nd, and regularization terms.
5. **Optimizer**: `tf.train.AdamOptimizer`.
6. **Training loop**: Runs for `max_iter = (epoch * node_size) // batch_size` steps, sampling random mini-batches.
7. **Embedding extraction**: After training, runs the full adjacency matrix through the encoder to obtain all node embeddings.

### Training Loop Detail

At each step:
- A random index set of size `batch_size` is drawn.
- `adj_batch_train = adj_mat[index, :]` — rows of the adjacency matrix for sampled nodes.
- `adj_mat_train = adj_batch_train[:, index]` — the sub-adjacency for first-order proximity.
- `b_mat_train` starts as all-ones; entries where `adj_batch_train != 0` are set to `self.beta`.

Every 50 steps, total loss, L_1st, and L_2nd are printed.

Sources: [src/openne/sdne.py:73-147]()

---

## Loss Functions

Both `SDNE` and `SDNE2` share the same two-term structural loss, plus regularization.

### L_2nd — Second-Order Proximity

$$L_{2nd} = \sum_{i} \| (\hat{x}_i - x_i) \odot b_i \|^2$$

In code: `tf.reduce_sum(tf.square((AdjBatch - fc) * B))`

Where `fc` is the decoder output and `B` is the beta weight matrix. Non-zero entries in the adjacency row are penalized `beta` times more heavily than zero entries, forcing the model to prioritize accurate reconstruction of actual edges.

### L_1st — First-Order Proximity

$$L_{1st} = \sum_{(i,j) \in E} s_{ij} \| y_i - y_j \|^2$$

In code: `tf.reduce_sum(Adj * (_embeddings_norm - 2 * tf.matmul(_embeddings, tf.transpose(_embeddings)) + tf.transpose(_embeddings_norm)))`

Where `_embeddings` are the encoder outputs and `Adj` is the edge-weight submatrix for the current batch. This penalizes connected nodes that have dissimilar latent representations.

### Regularization

For every `[kernel, biases]` pair in `layer_collector`:

- L1 term: `nu1 * tf.reduce_sum(tf.abs(param[0]))`
- L2 term: `nu2 * tf.reduce_sum(tf.square(param[0]))`

### Combined Loss

$$L = L_{2nd} + \alpha \cdot L_{1st} + \nu_1 \sum_k \|W_k\|_1 + \nu_2 \sum_k \|W_k\|_2^2$$

In code: [src/openne/sdne.py:117-120]()

Sources: [src/openne/sdne.py:105-124]()

---

## SDNE2 Class

[src/openne/sdne.py:158-306]()

`SDNE2` is an alternative implementation with a different training strategy. The key differences from `SDNE` are:

| Aspect | SDNE | SDNE2 |
|---|---|---|
| Batch sampling | Random node indices | Edge-based: samples pairs `(node_a, node_b)` from non-zero adjacency entries |
| First-order loss | Pairwise within batch using sub-adjacency | Weighted directly by edge weight: `Weights * ||emb_a - emb_b||^2` |
| `max_iter` | Derived from `epoch` and `batch_size` | Passed explicitly as `max_iter` |
| Default LR decay | from 0.03 | from 0.1 |
| Embedding extraction | Full adjacency matrix forward pass | Uses `NodeA=adj_mat[0:1,:]`, `NodeB=adj_mat[1:,:]` (concatenated and split) |
| Encoder/decoder | Built inline in `train()` | Separated into `model()` method |

### `generate_batch`

[src/openne/sdne.py:220-249]()

Yields tuples of `(nodes_a, nodes_b, beta_mask_a, beta_mask_b, weights)` by iterating over all non-zero edges in the adjacency matrix. Each batch contains `batch_size` edges. Shuffles at the start and after each full pass through the edge list.

### `model`

[src/openne/sdne.py:200-218]()

Builds the encoder and decoder graph within a given `scope_name`. Returns `(_embeddings, fc)` — the bottleneck tensor and the decoder output.

> **Note:** `SDNE2` is not exposed through the CLI (`__main__.py` only instantiates `SDNE`). It is available for programmatic use only.

Sources: [src/openne/sdne.py:158-306]()

---

## Hyperparameters

| Parameter | CLI Flag | Default | Description |
|---|---|---|---|
| `encoder_layer_list` | `--encoder-list` | `[1000, 128]` | Hidden layer sizes. Last value is the embedding dimension. Parsed via `ast.literal_eval`. |
| `alpha` | `--alpha` | `1e-6` | Weight of the L_1st (first-order proximity) term in the total loss. |
| `beta` | `--beta` | `5.0` | Penalty multiplier for non-zero adjacency entries in the reconstruction loss (B matrix). |
| `nu1` | `--nu1` | `1e-5` | L1 regularization coefficient for autoencoder weights. |
| `nu2` | `--nu2` | `1e-4` | L2 regularization coefficient for autoencoder weights. |
| `batch_size` | `--bs` | `200` | Number of nodes sampled per mini-batch. |
| `epoch` | `--epochs` | `5` | Number of training epochs; combined with `node_size` and `batch_size` to set `max_iter`. |
| `learning_rate` | `--lr` | `0.01` | If not set, uses `tf.train.inverse_time_decay` starting at 0.03 (SDNE) or 0.1 (SDNE2). |

Sources: [src/openne/__main__.py:86-98](), [src/openne/sdne.py:24-52]()

---

## Invocation from CLI

[src/openne/__main__.py:154-158]()

When `--method sdne` is used, `__main__.py` parses `--encoder-list` with `ast.literal_eval` and passes all parameters to the `SDNE` constructor:

```
encoder_layer_list = ast.literal_eval(args.encoder_list)
model = sdne.SDNE(g, encoder_layer_list=encoder_layer_list,
                  alpha=args.alpha, beta=args.beta, nu1=args.nu1, nu2=args.nu2,
                  batch_size=args.bs, epoch=args.epochs, learning_rate=args.lr)
```

After training, `model.save_embeddings(args.output)` and optional classifier evaluation proceed in the standard way shared by all non-GCN methods.

**Data Flow Diagram**

```mermaid
graph TD
    CLI["CLI: python -m openne --method sdne"]
    parse["parse_args()\nast.literal_eval(--encoder-list)"]
    Graph["Graph object\ng.G, g.look_up_dict, g.look_back_list"]
    SDNEinit["SDNE.__init__()"]
    getAdj["SDNE.getAdj()\nBuilds dense adj_mat (N x N)"]
    train["SDNE.train()\nBuilds TF graph, runs Adam optimizer"]
    vectors["self.vectors\n{node_id: embedding_vector}"]
    save["SDNE.save_embeddings(filename)"]
    classify["Classifier.split_train_evaluate()"]

    CLI --> parse
    parse --> SDNEinit
    Graph --> SDNEinit
    SDNEinit --> getAdj
    SDNEinit --> train
    train --> vectors
    vectors --> save
    vectors --> classify
```

Sources: [src/openne/__main__.py:154-168](), [src/openne/sdne.py:57-64]()

---

## `save_embeddings`

[src/openne/sdne.py:149-155]()

Writes the standard OpenNE embedding format (see [Input and Output Formats](#1.3)):

```
<num_nodes> <dim>
<node_id> <f1> <f2> ... <fd>
...
```

The `SDNE2.save_embeddings` method at [src/openne/sdne.py:300-306]() is identical in structure but uses `self.rep_size` instead of `self.dim` for the header.

Sources: [src/openne/sdne.py:149-155](), [src/openne/sdne.py:300-306]()

---

## Example Command

```bash
python -m openne \
  --method sdne \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --output sdne_embeddings.txt \
  --label-file data/wiki/Wiki_category.txt \
  --encoder-list "[1000, 128]" \
  --alpha 1e-6 \
  --beta 5 \
  --nu1 1e-5 \
  --nu2 1e-4 \
  --bs 200 \
  --epochs 100 \
  --lr 0.01
```

The embedding dimension will be 128 (the last element of `--encoder-list`).

Sources: [README.md:148-156](), [src/openne/__main__.py:86-98]()

---

# Page: TADW

# TADW

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page documents the TADW (Text-Associated DeepWalk) algorithm implementation in OpenNE: its mathematical basis, required inputs, configuration parameters, and how it integrates with the rest of the pipeline. For background on the `Graph` data model used as input, see [2.1](#2.1). For the evaluation framework used after embeddings are produced, see [2.2](#2.2). For the Cora dataset that TADW is typically benchmarked on, see [5](#5).

---

## Overview

TADW incorporates node text features into the network embedding process using matrix factorization. It is one of the primary motivations for OpenNE's existence (the toolkit describes TADW as its key feature) and is the only pure matrix-factorization method in OpenNE that requires a feature file as a mandatory input.

The method is based on the paper *"Network Representation Learning with Rich Text Information"* (Yang et al., IJCAI 2015). It factorizes a graph structure matrix jointly with a node text feature matrix, producing embeddings that capture both topology and content.

---

## Mathematical Background

TADW models the following matrix factorization problem:

$$M \approx W \cdot H \cdot T$$

| Symbol | Shape | Description |
|--------|-------|-------------|
| `M` | `n × n` | Graph structure matrix (squared transition probability matrix) |
| `W` | `k × n` | Left factor matrix (one column per node) |
| `H` | `k × f` | Text projection matrix |
| `T` | `f × n` | Node text feature matrix (columns are per-node feature vectors) |
| `n` | — | Number of nodes in the graph |
| `f` | — | Dimension of input text features |
| `k` | — | `dim / 2` (half the requested embedding size) |

The objective function minimizes reconstruction error with L2 regularization on both factor matrices:

$$\min_{W, H} \; \|M - W \cdot H \cdot T\|_F^2 + \lambda \left( \|W\|_F^2 + \|H\|_F^2 \right)$$

The final embedding for a node `i` is the concatenation of:
- Column `i` of `W` (graph-structural component, `k`-dimensional)
- Column `i` of `H·T` (text-augmented component, `k`-dimensional)

Total output embedding size is therefore `dim`, split evenly between the two components.

---

## Data Flow

**TADW data flow through OpenNE:**

```mermaid
flowchart TD
    GF["Graph file\n(edgelist or adjlist)"] --> G["graph.py: Graph\n.read_edgelist / .read_adjlist"]
    LF["--label-file\n(optional for evaluation)"] --> G
    FF["--feature-file\n(required)\nnode feature vectors"] --> G
    G -->|"g.G (DiGraph)\ng.look_up_dict\ng.look_back_list"| TADW["tadw.py: TADW\n__init__(graph, dim, lamb)"]
    G -->|"g.features\n(node text feature matrix T)"| TADW
    TADW -->|"alternating least squares\nW, H optimization"| VEC["model.vectors\n(node_id -> embedding dict)"]
    VEC --> SE["TADW.save_embeddings(output)"]
    VEC --> CLF["classify.py: Classifier\n.split_train_evaluate(X, Y, clf_ratio)"]
```

Sources: [src/openne/__main__.py:133-175]()

---

## Integration with `__main__.py`

When `--method tadw` is specified, the dispatcher in `__main__.py` performs the following steps:

[src/openne/__main__.py:133-139]()

```
assert args.feature_file != ''
g.read_node_label(args.label_file)
g.read_node_features(args.feature_file)
model = tadw.TADW(graph=g, dim=args.representation_size, lamb=args.lamb)
```

Key behaviors:
- `--feature-file` is **required** — the assertion will fail without it.
- `--label-file` is optional but recommended if you want classification evaluation. The commented-out assertion (`# assert args.label_file != ''`) confirms this was intentionally relaxed.
- The model is constructed in a single call; training runs inside `__init__`.
- After construction, `model.save_embeddings(args.output)` writes the result to disk in the standard format.

Sources: [src/openne/__main__.py:133-175]()

---

## Parameters

### Required Inputs

| CLI Argument | Mapped Field | Description |
|---|---|---|
| `--input` | `args.input` | Graph file (edgelist or adjlist) |
| `--feature-file` | `args.feature_file` | Node text feature file; passed to `g.read_node_features()` |
| `--output` | `args.output` | Destination for the embedding file |

### Optional Inputs

| CLI Argument | Mapped Field | Default | Description |
|---|---|---|---|
| `--label-file` | `args.label_file` | `''` | Node labels for evaluation; passed to `g.read_node_label()` |
| `--clf-ratio` | `args.clf_ratio` | `0.5` | Fraction of labeled nodes used for classifier training |

### Algorithm-Specific Parameters

| CLI Argument | Constructor Argument | Default | Description |
|---|---|---|---|
| `--representation-size` | `dim` | `128` | Total embedding dimension. Internally split as `k = dim / 2` per factor matrix. |
| `--lamb` | `lamb` | `0.2` | Regularization weight λ applied to both `‖W‖²` and `‖H‖²`. Higher values increase regularization. |

Sources: [src/openne/__main__.py:82-83](), [src/openne/__main__.py:133-139](), [README.md:131-132]()

---

## Class and Module Structure

**TADW module entities and their roles:**

```mermaid
classDiagram
    class TADW {
        +graph: Graph
        +dim: int
        +lamb: float
        +vectors: dict
        +__init__(graph, dim, lamb)
        +save_embeddings(filename)
    }
    class Graph {
        +G: DiGraph
        +look_up_dict: dict
        +look_back_list: list
        +features: ndarray
        +read_node_features(filename)
        +read_node_label(filename)
    }
    TADW --> Graph : "reads .G, .features,\n.look_back_list"
```

- `tadw.TADW` is instantiated once with the `Graph` object and hyperparameters.
- Training (the alternating least squares loop) runs inside `__init__`.
- `vectors` is a dictionary mapping node IDs to their final embedding vectors.
- `save_embeddings` writes the standard OpenNE output format (see [1.3](#1.3)).

Sources: [src/openne/__main__.py:133-139](), [README.md:2-3]()

---

## Input File Formats

TADW requires two data files beyond the graph file.

### Feature File (`--feature-file`)

Each line corresponds to one node:

```
node_id feature_1 feature_2 ... feature_f
```

All feature values must be floats. The number of features `f` determines one dimension of matrix `H` (shape `k × f`).

### Label File (`--label-file`)

Used only for downstream evaluation, not for embedding training:

```
node_id label1 label2 ...
```

Multi-label nodes are supported.

Sources: [README.md:158-172]()

---

## Example Usage

Running TADW on the bundled Cora dataset:

```bash
python -m openne \
  --method tadw \
  --input data/cora/cora_edgelist.txt \
  --graph-format edgelist \
  --feature-file data/cora/cora.features \
  --label-file data/cora/cora_labels.txt \
  --output vec_tadw.txt \
  --representation-size 160 \
  --lamb 0.2
```

This produces a 160-dimensional embedding (80 from `W`, 80 from `H·T`) for each of the 2708 Cora nodes.

Sources: [README.md:99-108](), [README.md:131-132]()

---

## Benchmark Results

The following results are from the Cora benchmark (2708 nodes, 5429 edges, 7 classes, directed graph). TADW's accuracy is measured as classification accuracy, not F1, because the Cora evaluation uses single-label classification.

| Method | Dimension | Time | Accuracy |
|---|---|---|---|
| DeepWalk (original) | 160 | 33.5s | 0.713 |
| TADW (original) | 80×2 | 13.9s | 0.780 |
| **OpenNE (TADW)** | **80×2** | **20.8s** | **0.791** |
| OpenNE (GCN) | — | 5.5s | 0.789 |

OpenNE's TADW implementation meets or exceeds the accuracy of the original paper's implementation.

Sources: [README.md:56-65]()

---

## Comparison to Other Feature-Aware Methods

| Method | Requires Features | Training Approach | Text Usage |
|---|---|---|---|
| TADW | Yes (mandatory) | Matrix factorization (ALS) | Factorized jointly with adjacency |
| GCN | Yes (mandatory) | Neural network (TF) | Graph convolutional layers |
| DeepWalk / node2vec | No | Random walk + Word2Vec | None |
| LINE | No | Negative sampling | None |

Both TADW and GCN require `--feature-file`. GCN additionally requires `--label-file` (see [3.10](#3.10)).

Sources: [src/openne/__main__.py:133-148](), [README.md:16-18]()

---

# Page: GraRep

# GraRep

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page documents the GraRep algorithm as implemented in OpenNE. It covers the mathematical pipeline, the `GraRep` class interface, parameters, and the divisibility constraint on `--representation-size`. For a broader overview of all supported algorithms, see [Embedding Algorithms](#3). For the command-line options that apply to all methods, see [Command-Line Interface](#1.2).

---

## Overview

GraRep (*Graph Representations with Global Structural Information*) is a matrix factorization-based network embedding algorithm introduced by Cao, Lu, and Xu (CIKM 2015). Its distinguishing feature is the use of **k-step transition probability matrices**: instead of only capturing direct neighbors (1-hop structure), it explicitly models graph structure at multiple scales (1-hop, 2-hop, …, k-hop) and produces a separate low-dimensional representation for each step. These per-step representations are concatenated to form the final node embedding.

Unlike random-walk methods such as DeepWalk or node2vec (see [DeepWalk and node2vec](#3.1)), GraRep operates entirely on the adjacency matrix through matrix algebra and SVD, with no stochastic sampling.

---

## Mathematical Pipeline

**Step 1: Transition matrix**

Compute the row-normalized transition matrix from the adjacency matrix **A** and degree matrix **D**:

```
T = D⁻¹ · A
```

Each row of **T** is a probability distribution over direct neighbors.

**Step 2: Per-step probability matrices**

For each step `s` from `1` to `K`, raise **T** to the `s`-th power:

```
T^s  (s = 1, 2, …, K)
```

`T^s[i, j]` is the probability of reaching node `j` from node `i` in exactly `s` steps.

A log-transformed version of `T^s` is used as the target matrix (following the paper's formulation), with negative entries clipped to zero.

**Step 3: Per-step SVD**

For each step `s`, apply truncated SVD to the processed `T^s` to obtain a `d/K`-dimensional representation:

```
d_step = dim / Kstep
```

This yields matrices `W_s` (one per step), each of shape `(n_nodes, d_step)`.

**Step 4: Concatenation**

The final embedding for each node is the horizontal concatenation of all K sub-representations:

```
Embedding = [W_1 | W_2 | … | W_K]   (shape: n_nodes × dim)
```

---

## Divisibility Constraint

Because the total embedding dimension `dim` is split evenly across `K` steps, the following must hold:

```
dim % Kstep == 0
```

If this condition is violated, the sub-embedding dimension `d/K` is not an integer and the algorithm cannot proceed. The README explicitly states this: [README.md:128]()

| Parameter | Must satisfy |
|-----------|-------------|
| `--representation-size` | divisible by `--kstep` |

---

## Class and Module

GraRep is implemented in `src/openne/grarep.py` and exposed as the `GraRep` class. It is imported and instantiated in the main dispatcher:

[src/openne/__main__.py:17]()
[src/openne/__main__.py:148-149]()

**Instantiation signature (from dispatcher):**

```python
model = GraRep(graph=g, Kstep=args.kstep, dim=args.representation_size)
```

| Argument | Source | Description |
|----------|--------|-------------|
| `graph` | `Graph` object | Loaded graph (see [Graph Data Model](#2.1)) |
| `Kstep` | `--kstep` CLI arg | Number of transition steps K (default: `4`) |
| `dim` | `--representation-size` CLI arg | Total embedding dimension (default: `128`) |

After construction, the object exposes a `vectors` dict and a `save_embeddings` method, consistent with all other OpenNE algorithm classes.

---

## Execution Flow Diagram

**Diagram: GraRep execution pipeline (code entities)**

```mermaid
flowchart TD
    A["__main__.py\nparse_args()"] --> B["Graph\ngraph.py"]
    B --> C["GraRep.__init__\ngrarep.py\nKstep, dim"]
    C --> D["Compute T = D^-1 * A\n(transition matrix)"]
    D --> E["Loop s = 1 to Kstep"]
    E --> F["Compute T^s\n(matrix power)"]
    F --> G["Log-transform & clip\n(negative entries -> 0)"]
    G --> H["Truncated SVD\ndim_step = dim / Kstep"]
    H --> I["Store W_s\n(n_nodes x dim_step)"]
    I --> E
    E --> J["Concatenate W_1...W_K\n(n_nodes x dim)"]
    J --> K["GraRep.vectors\n(node_id -> vector)"]
    K --> L["save_embeddings\noutput file"]
```

Sources: [src/openne/__main__.py:17](), [src/openne/__main__.py:148-149]()

---

## Parameter Reference

The `--kstep` argument is registered in `parse_args` with a default of `4`:

[src/openne/__main__.py:80-81]()

| CLI Argument | Default | Type | Description |
|---|---|---|---|
| `--kstep` | `4` | `int` | Number of k-step transition matrices to compute and concatenate |
| `--representation-size` | `128` | `int` | Total embedding dimension; **must be divisible by `--kstep`** |

The recommended configuration from the project's evaluation benchmarks is `kstep=4` with `representation-size=128`, giving `32` dimensions per step.

---

## Integration with the OpenNE Pipeline

**Diagram: GraRep within the OpenNE dispatch flow**

```mermaid
flowchart LR
    CLI["CLI: --method grarep\n--kstep K\n--representation-size D"] --> Main["__main__.py\nmain()"]
    Main --> GraphLoad["Graph()\nread_adjlist / read_edgelist"]
    GraphLoad --> GraRepInit["GraRep\n(graph, Kstep, dim)"]
    GraRepInit --> Vectors["model.vectors\ndict: node_id -> ndarray"]
    Vectors --> SaveEmb["model.save_embeddings\n(args.output)"]
    Vectors --> Classify["Classifier\nclassify.py\nMicro-F1 / Macro-F1"]
```

Sources: [src/openne/__main__.py:108-175]()

The flow is standard across all non-GCN methods: graph loading → model construction → `save_embeddings` → optional classifier evaluation. GraRep does not require a `--feature-file` or `--label-file` to run (labels are only needed for evaluation).

---

## Benchmark Results

From the Wiki dataset evaluation (2405 nodes, 17981 edges, 19 labels, directed) with `kstep=4`, `representation-size=128`:

| Implementation | Time | Micro-F1 | Macro-F1 |
|---|---|---|---|
| Original GraRep | 19.6s | 0.633 | 0.476 |
| OpenNE (GraRep) | 23.7s | 0.649 | 0.507 |

Sources: [README.md:41-54]()

---

## Example Command

```bash
python -m openne \
  --method grarep \
  --input data/wiki/Wiki_edgelist.txt \
  --graph-format edgelist \
  --label-file data/wiki/Wiki_category.txt \
  --output embeddings.txt \
  --representation-size 128 \
  --kstep 4
```

Note that `128 % 4 == 0` satisfies the divisibility constraint.

Sources: [README.md:126-128](), [src/openne/__main__.py:80-81](), [src/openne/__main__.py:148-149]()

---

# Page: GCN

# GCN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page documents the Graph Convolutional Network (GCN) method as implemented in OpenNE. It covers the required inputs, available parameters, how the method fits into the `__main__.py` dispatch loop, and where it diverges from the standard algorithm interface. For background on the shared evaluation framework used by all other methods, see [2.2](#2.2). For the general command-line interface, see [1.2](#1.2).

---

## Overview

GCN is the only semi-supervised algorithm in OpenNE. Unlike other methods (which learn an unsupervised embedding and then pass it to an external classifier), GCN incorporates node labels directly into its training loop. Consequently, it also **does not follow the standard output and evaluation path** used by the other nine algorithms.

The implementation is a wrapper around Kipf and Welling's original GCN (arXiv:1609.02907). The entry point in OpenNE is the class `GCN` inside `src/openne/gcn/gcnAPI.py`, imported in `__main__.py` as:

```python
from .gcn import gcnAPI
```

[src/openne/__main__.py:11]()

---

## Required Inputs

GCN is the only algorithm in OpenNE that makes **both** `--feature-file` and `--label-file` mandatory. The dispatcher enforces this with hard assertions before the model is constructed:

[src/openne/__main__.py:140-147]()

```
assert args.label_file != ''
assert args.feature_file != ''
g.read_node_label(args.label_file)
g.read_node_features(args.feature_file)
```

| Input | CLI Flag | Description |
|---|---|---|
| Graph file | `--input` | Edge list or adjacency list |
| Graph format | `--graph-format` | `edgelist` or `adjlist` |
| Node features | `--feature-file` | Per-node float feature vectors |
| Node labels | `--label-file` | Per-node class label(s) |

For the format of each of these files, see [1.3](#1.3). The Cora dataset bundled with the repo provides all three files and is the standard benchmark used for GCN evaluation — see [5](#5).

---

## Parameters

These parameters are specific to GCN (or shared only with GCN and one other method). They are passed directly to the `gcnAPI.GCN` constructor.

| CLI Flag | Constructor Argument | Default | Description |
|---|---|---|---|
| `--dropout` | `dropout` | `0.5` | Dropout rate (1 − keep probability) |
| `--weight-decay` | `weight_decay` | `5e-4` | L2 regularization on the embedding matrix |
| `--hidden` | `hidden1` | `16` | Number of units in the first hidden layer |
| `--epochs` | `epochs` | `5` | Training epochs |
| `--clf-ratio` | `clf_ratio` | `0.5` | Fraction of labeled nodes used for training |

[src/openne/__main__.py:74-79](), [src/openne/__main__.py:145-147]()

---

## Deviation from the Standard Interface

All other OpenNE algorithms follow a three-step lifecycle after training:

1. `model.save_embeddings(args.output)` — write vectors to a file
2. `model.vectors` — expose the embedding dictionary
3. External `Classifier` evaluation via `classify.py`

GCN skips all three steps. The dispatcher uses explicit `!= 'gcn'` guards to exclude it:

**Output guard** — `--output` is optional when method is `gcn`:

[src/openne/__main__.py:101-103]()

**Save and evaluate guard** — neither `save_embeddings` nor `Classifier` are called:

[src/openne/__main__.py:166-175]()

This means GCN handles its own internal train/test split and classification reporting, driven by the `clf_ratio` parameter passed at construction time.

---

## Data Flow Diagram

**Diagram: GCN Dispatch and Data Flow**

```mermaid
flowchart TD
    CLI["python -m openne --method gcn"] --> parseArgs["parse_args()"]
    parseArgs --> assertLabels["assert args.label_file != ''"]
    assertLabels --> assertFeatures["assert args.feature_file != ''"]
    assertFeatures --> graphLoad["Graph.read_edgelist / read_adjlist"]
    graphLoad --> readLabel["g.read_node_label(args.label_file)"]
    readLabel --> readFeatures["g.read_node_features(args.feature_file)"]
    readFeatures --> gcnInit["gcnAPI.GCN(graph, dropout, weight_decay, hidden1, epochs, clf_ratio)"]
    gcnInit --> internalTrain["Internal GCN training loop\n(uses clf_ratio for train/test split)"]
    internalTrain --> internalEval["Internal classification evaluation\n(accuracy reported inside GCN)"]

    outputGuard{"args.method != 'gcn'?"}
    gcnInit --> outputGuard
    outputGuard -- "False (GCN)" --> skip["No save_embeddings call\nNo external Classifier call"]
    outputGuard -- "True (other methods)" --> saveEmb["model.save_embeddings(args.output)"]
```

Sources: [src/openne/__main__.py:101-175]()

---

## Code Entity Map

**Diagram: GCN Module Relationships**

```mermaid
graph TD
    mainPy["__main__.py"] -->|"imports"| gcnAPImod["gcn/gcnAPI.py"]
    mainPy -->|"builds Graph with"| graphPy["graph.py :: Graph"]
    graphPy -->|"read_node_label"| labelFile["cora_labels.txt"]
    graphPy -->|"read_node_features"| featureFile["cora.features"]
    graphPy -->|"read_edgelist"| edgeFile["cora_edgelist.txt"]
    gcnAPImod -->|"class"| GCNclass["gcnAPI.GCN"]
    GCNclass -->|"constructor args"| params["dropout, weight_decay,\nhidden1, epochs, clf_ratio"]
    GCNclass -->|"runs internal train/eval"| result["Accuracy reported to stdout"]
    mainPy -->|"explicitly skips"| saveEmb["model.save_embeddings()"]
    mainPy -->|"explicitly skips"| classifyPy["classify.py :: Classifier"]
```

Sources: [src/openne/__main__.py:1-19](), [src/openne/__main__.py:140-175]()

---

## Example Command

The following command runs GCN on the bundled Cora dataset with 10% of labeled nodes used for training:

```bash
python -m openne \
  --method gcn \
  --label-file data/cora/cora_labels.txt \
  --input data/cora/cora_edgelist.txt \
  --graph-format edgelist \
  --feature-file data/cora/cora.features \
  --epochs 200 \
  --output vec_all.txt \
  --clf-ratio 0.1
```

Note: `--output` is accepted but silently ignored for GCN — neither `save_embeddings` nor any file write occurs via the `--output` path.

Sources: [README.md:105-107]()

---

## Benchmark Results (Cora)

Results reported in `README.md` for the Cora dataset, comparing the original GCN paper against OpenNE's implementation under various hyperparameter settings:

| Implementation | Dropout | Weight Decay | Hidden | Accuracy |
|---|---|---|---|---|
| GCN (original paper) | 0.5 | 5e-4 | 16 | 0.790 |
| OpenNE(GCN) | 0.5 | 5e-4 | 16 | **0.789** |
| OpenNE(GCN) | 0 | 5e-4 | 16 | 0.779 |
| OpenNE(GCN) | 0.5 | 1e-4 | 16 | 0.783 |
| OpenNE(GCN) | 0.5 | 5e-4 | 64 | 0.779 |

All runs use 10% labeled data for training (`--clf-ratio 0.1`), consistent with the semi-supervised evaluation setup described in the original paper.

Sources: [README.md:56-67]()

---

# Page: Visualization Example

# Visualization Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/openne/lap.py](src/openne/lap.py)
- [visualization_example/20newsgroup.py](visualization_example/20newsgroup.py)
- [visualization_example/data/.nothing](visualization_example/data/.nothing)
- [visualization_example/log/.nothing](visualization_example/log/.nothing)
- [visualization_example/tSNE-PCA.pptx](visualization_example/tSNE-PCA.pptx)

</details>



This page documents the end-to-end visualization example in `visualization_example/20newsgroup.py`. It demonstrates how to build a graph from raw text data, generate node embeddings with OpenNE, and inspect those embeddings interactively in TensorBoard Projector. For documentation on the `LaplacianEigenmaps` algorithm itself, see [3.4](#3.4). For the core `Graph` data model, see [2.1](#2.1).

---

## Overview

The script in `visualization_example/20newsgroup.py` connects three independent systems:

1. **scikit-learn** — fetches and vectorizes the 20 newsgroups text corpus.
2. **OpenNE** — loads the resulting graph and produces node embeddings.
3. **TensorBoard Projector** — visualizes the embeddings with t-SNE or PCA in a browser.

The script is self-contained and produces all required output files inside the `log/` directory.

Sources: [visualization_example/20newsgroup.py:1-83]()

---

## Pipeline

**Diagram: End-to-End Data Flow**

```mermaid
flowchart TD
    A["fetch_20newsgroups\n(sklearn.datasets)"] -->|"raw text documents\n+ integer labels"| B["TfidfVectorizer\n(sklearn)"]
    B -->|"sparse TF-IDF matrix"| C["kneighbors_graph\n(sklearn.neighbors)"]
    C -->|"cosine distance graph"| D["mat.data = 1 - mat.data\n(distance -> similarity)"]
    D -->|"networkx.Graph"| E["nx.write_edgelist\nlog/network.edgelist"]
    E -->|"weighted directed edgelist"| F["Graph.read_edgelist\n(openne.graph)"]
    F -->|"Graph object"| G["LaplacianEigenmaps\n(openne.lap)"]
    G -->|"model.vectors dict"| H["numpy embeddings array\n(N x 128)"]
    H --> I["embeddings.tsv\n(tab-separated floats)"]
    H --> J["model.ckpt\n(TF Variable)"]
    A -->|"dataset.target"| K["node_labels.tsv\n(integer class per line)"]
    I & J & K --> L["TensorBoard Projector\ntensorboard --logdir=log/"]
```

Sources: [visualization_example/20newsgroup.py:1-83]()

---

## Step-by-Step Breakdown

### 1. Fetch the Dataset

The `fetch_data` function [visualization_example/20newsgroup.py:9-13]() calls `sklearn.datasets.fetch_20newsgroups` restricted to three categories:

| Category | Description |
|---|---|
| `comp.graphics` | Computer graphics newsgroup |
| `rec.sport.baseball` | Baseball sports newsgroup |
| `talk.politics.guns` | Guns politics newsgroup |

The returned `dataset` object provides `dataset.data` (list of raw text strings) and `dataset.target` (integer class labels 0–2).

### 2. Build the k-NN Similarity Graph

The `text_to_graph` function [visualization_example/20newsgroup.py:16-32]() converts text to a graph in three steps:

1. **TF-IDF vectorization** — `TfidfVectorizer` transforms each document into a sparse float vector.
2. **k-NN graph construction** — `kneighbors_graph` with `metric='cosine'` and `mode='distance'` builds a fully-connected similarity graph (`N` neighbors = total document count).
3. **Distance-to-similarity conversion** — `mat.data = 1 - mat.data` flips cosine distances into cosine similarities, making higher weight mean more similar.

The resulting `networkx.Graph` is then converted to a directed graph and written to `log/network.edgelist` using `nx.write_edgelist` with the `weight` attribute [visualization_example/20newsgroup.py:36-40]().

This file is only generated once; if `log/network.edgelist` already exists, this step is skipped.

### 3. Load Graph into OpenNE

[visualization_example/20newsgroup.py:48-50]()

A `Graph` object (from `openne.graph`) is instantiated and populated via `read_edgelist`, passing `weighted=True` and `directed=True` to correctly reflect the similarity weights and directed edges.

### 4. Generate Embeddings

[visualization_example/20newsgroup.py:52-56]()

`LaplacianEigenmaps(g)` is called with default `rep_size=128`. The resulting `model.vectors` is a dictionary mapping node ID strings to 128-dimensional numpy arrays. The script then assembles these into a dense matrix `embeddings` of shape `(N, 128)`, using `int(i)` as the row index.

> **Swappable algorithm block.** The section between the `CHANGE YOUR CODE HERE` and `END` comments [visualization_example/20newsgroup.py:44-58]() is explicitly designed to be replaced with any other OpenNE algorithm. The only contract is that the replacement must produce an `embeddings` numpy array of shape `(N, 128)`.

### 5. Save Output Files

Three files are written to the `log/` directory:

| File | Format | Content |
|---|---|---|
| `log/embeddings.tsv` | Tab-separated, no header | One row per node, 128 float columns |
| `log/node_labels.tsv` | Single column, no header | Integer class label per node |
| `log/model.ckpt` | TensorFlow checkpoint | `embeddings` saved as a `tf.Variable` named `"embeddings"` |

The TSV files are written with `pandas.DataFrame.to_csv` [visualization_example/20newsgroup.py:61-65](). The TensorFlow checkpoint is produced by `tf.train.Saver` [visualization_example/20newsgroup.py:68-73]().

### 6. Configure TensorBoard Projector

[visualization_example/20newsgroup.py:76-81]()

A `projector.ProjectorConfig` is created and the embedding tensor is linked to `node_labels.tsv` as its metadata file. `projector.visualize_embeddings` writes the projector configuration alongside the TF summary writer targeting `log/`.

---

## Running the Example

Execute these commands from the repository root:

```
cd visualization_example
python 20newsgroup.py
tensorboard --logdir=log/
```

Then open `localhost:6006` in a browser. Navigate to the **Projector** tab to access t-SNE and PCA visualizations. Node colors correspond to the three newsgroup class labels encoded in `node_labels.tsv`.

**Required directories** (both exist in the repo as placeholders via `.nothing` files):

| Directory | Purpose |
|---|---|
| `visualization_example/data/` | Download cache for `fetch_20newsgroups` |
| `visualization_example/log/` | All output files and TF summaries |

Sources: [README.md:191-198](), [visualization_example/20newsgroup.py:34-83](), [visualization_example/log/.nothing:1-1](), [visualization_example/data/.nothing:1-1]()

---

## Component Relationships

**Diagram: Code Entities and Their Roles**

```mermaid
graph LR
    subgraph "visualization_example/20newsgroup.py"
        fetch_data["fetch_data()"]
        text_to_graph["text_to_graph()"]
        main["script body\n(lines 34-83)"]
    end

    subgraph "openne"
        Graph["graph.Graph\nread_edgelist()"]
        LaplacianEigenmaps["lap.LaplacianEigenmaps\n.vectors dict"]
    end

    subgraph "log/ outputs"
        edgelist["network.edgelist"]
        emb_tsv["embeddings.tsv"]
        lab_tsv["node_labels.tsv"]
        ckpt["model.ckpt"]
        projector_config["projector_config.pbtxt"]
    end

    fetch_data -->|"dataset.data, dataset.target"| main
    text_to_graph -->|"networkx.Graph"| edgelist
    main --> text_to_graph
    edgelist --> Graph
    Graph -->|"Graph object"| LaplacianEigenmaps
    LaplacianEigenmaps -->|"model.vectors"| emb_tsv
    LaplacianEigenmaps -->|"model.vectors"| ckpt
    main -->|"dataset.target"| lab_tsv
    ckpt & lab_tsv -->|"projector.visualize_embeddings"| projector_config
```

Sources: [visualization_example/20newsgroup.py:1-83](), [src/openne/lap.py:9-59]()

---

## Swapping the Embedding Algorithm

The block marked `CHANGE YOUR CODE HERE` [visualization_example/20newsgroup.py:44-58]() shows how to substitute a different algorithm. The pattern to follow is:

1. Import the desired algorithm class from `openne`.
2. Instantiate it with the `Graph` object.
3. Populate the `embeddings` numpy array of shape `(N, 128)` from the result.

For example, the `node2vec` import on line 47 is present but unused in the default configuration — it is a placeholder indicating this substitution point. Any algorithm documented in [3](#3) that exposes a `.vectors` dictionary (or equivalent) can be dropped in here.

Sources: [visualization_example/20newsgroup.py:44-58]()

---

# Page: Cora Dataset

# Cora Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/cora/cora.features](data/cora/cora.features)
- [data/cora/cora_edgelist.txt](data/cora/cora_edgelist.txt)
- [data/cora/cora_labels.txt](data/cora/cora_labels.txt)
- [src/openne/__main__.py](src/openne/__main__.py)

</details>



This page describes the bundled Cora benchmark dataset included in the OpenNE repository at `data/cora/`. It covers the contents and format of each file, and how they map to CLI arguments and `Graph` class methods at runtime. For documentation on the `Graph` class methods that consume these files, see the Graph Data Model page (page 2.1). For CLI argument reference, see the Command-Line Interface page (page 1.2).

---

## Overview

Cora is a citation network dataset where nodes are academic papers and edges are citation links. It is the standard benchmark used by OpenNE for algorithms that require node text features, specifically TADW and GCN, which cannot be evaluated on purely structural datasets.

| Property | Value |
|---|---|
| Nodes | 2708 |
| Edges | 5429 |
| Labels (classes) | 7 |
| Graph type | Directed |
| Node features | Binary bag-of-words, 1433 dimensions |
| Source | [LINQS](https://linqs.soe.ucsc.edu/data) |

The three files bundled in `data/cora/` are:

| File | CLI Argument | Role |
|---|---|---|
| `cora_edgelist.txt` | `--input` | Graph topology |
| `cora_labels.txt` | `--label-file` | Node class labels |
| `cora.features` | `--feature-file` | Node text features |

---

## File Formats

### `cora_edgelist.txt` — Graph Topology

Used with `--graph-format edgelist`. Each line encodes a directed edge between two paper nodes identified by integer IDs.

```
node1 node2
node1 node2
...
```

Consumed by `Graph.read_edgelist()`. The graph is treated as directed (pass `--directed`), unweighted by default.

---

### `cora_labels.txt` — Node Labels

One line per node. Each line contains a node ID followed by one or more label tokens. In Cora's case each node has exactly one label from 7 categories (the 7 research areas in the original dataset).

```
node_id label
node_id label
...
```

Consumed by `Graph.read_node_label()` and also independently by `read_node_label()` in `classify.py` during evaluation.

---

### `cora.features` — Node Text Features

One line per node. Each line begins with the node ID, followed by 1433 binary values (0 or 1) representing the presence or absence of words from a fixed vocabulary in that paper's content.

```
node_id f_0 f_1 f_2 ... f_1432
node_id f_0 f_1 f_2 ... f_1432
...
```

Example (first three lines of `data/cora/cora.features`):

[data/cora/cora.features:1-3]()

Node `0` has features at specific vocabulary positions (e.g., positions 119, 127, 177, ...) set to `1`; all others are `0`. This is a standard binary bag-of-words representation.

Consumed by `Graph.read_node_features()`.

---

## File-to-Code Mapping Diagram

**Diagram: Cora file loading pipeline**

```mermaid
graph TD
  CLI["python -m openne"]

  CLI -->|"--input data/cora/cora_edgelist.txt\n--graph-format edgelist\n--directed"| readEdge["Graph.read_edgelist()"]
  CLI -->|"--label-file data/cora/cora_labels.txt"| readLabel["Graph.read_node_label()"]
  CLI -->|"--feature-file data/cora/cora.features"| readFeature["Graph.read_node_features()"]

  readEdge --> G["Graph.G\n(networkx.DiGraph)"]
  readLabel --> NodeLabel["Graph.node_labels\n(per-node label list)"]
  readFeature --> NodeFeature["Graph.features\n(per-node feature matrix)"]

  NodeFeature --> TADW["tadw.TADW"]
  NodeFeature --> GCN["gcnAPI.GCN"]
  NodeLabel --> GCN
  NodeLabel --> Classifier["classify.Classifier\n(evaluation)"]
  G --> TADW
  G --> GCN
```

Sources: [src/openne/__main__.py:133-147](), [README.md:25-29]()

---

## Algorithms That Use Cora

The Cora dataset is the only bundled dataset that exercises all three file types. TADW and GCN both assert that `--feature-file` is provided; neither will run without it.

**Diagram: Cora data dependency per algorithm**

```mermaid
graph LR
  edgelist["cora_edgelist.txt\n(--input)"]
  labels["cora_labels.txt\n(--label-file)"]
  features["cora.features\n(--feature-file)"]

  edgelist --> TADW["tadw.TADW\n(--method tadw)"]
  labels --> TADW
  features --> TADW

  edgelist --> GCN["gcnAPI.GCN\n(--method gcn)"]
  labels --> GCN
  features --> GCN

  edgelist --> structOnly["All other methods\n(deepWalk, node2vec, line,\nhope, lap, lle, gf, sdne, grarep)"]
  labels --> structOnly
```

Sources: [src/openne/__main__.py:133-147](), [README.md:56-68]()

In `__main__.py`, the assertion gates are:

[src/openne/__main__.py:133-139]()

---

## Reference Command

The canonical command to run GCN on Cora, as given in the README:

```bash
python -m openne \
  --method gcn \
  --label-file data/cora/cora_labels.txt \
  --input data/cora/cora_edgelist.txt \
  --graph-format edgelist \
  --feature-file data/cora/cora.features \
  --epochs 200 \
  --output vec_all.txt \
  --clf-ratio 0.1
```

The `--clf-ratio 0.1` reflects the standard GCN evaluation protocol of using 10% of nodes as labeled training data.

Sources: [README.md:105-107]()

---

## Benchmark Results on Cora

Results from the README, run on an Intel Core i5-7267U @ 3.10GHz:

| Algorithm | Dropout | Weight Decay | Hidden | Dimension | Time | Accuracy |
|---|---|---|---|---|---|---|
| DeepWalk (original) | — | — | — | 160 | 33.5s | 0.713 |
| TADW (original) | — | — | — | 80×2 | 13.9s | 0.780 |
| GCN (original) | 0.5 | 5e-4 | 16 | — | 4.0s | 0.790 |
| OpenNE (TADW) | — | — | — | 80×2 | 20.8s | 0.791 |
| OpenNE (GCN) | 0.5 | 5e-4 | 16 | — | 5.5s | 0.789 |
| OpenNE (GCN) | 0 | 5e-4 | 16 | — | 6.1s | 0.779 |
| OpenNE (GCN) | 0.5 | 1e-4 | 16 | — | 5.4s | 0.783 |
| OpenNE (GCN) | 0.5 | 5e-4 | 64 | — | 6.5s | 0.779 |

Sources: [README.md:56-68]()