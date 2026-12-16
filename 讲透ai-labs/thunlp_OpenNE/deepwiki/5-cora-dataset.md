<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNE · page 5 Cora Dataset · fetched 2026-11-19 -->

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