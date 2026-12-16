<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNE · page 4 Visualization Example · fetched 2026-11-19 -->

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

