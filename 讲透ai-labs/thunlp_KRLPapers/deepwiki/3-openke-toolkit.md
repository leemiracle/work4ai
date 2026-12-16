<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KRLPapers · page 3 OpenKE Toolkit · fetched 2026-11-19 -->

# OpenKE Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the OpenKE open-source toolkit, its purpose as a standardized training and testing framework for Knowledge Graph Embedding (KGE), the eight models it implements, and how it serves as the reference implementation for papers listed in this repository. For a broader discussion of the model families that OpenKE implements, see the Model Taxonomy ([2](#2)) and its subsections.

---

## Purpose

OpenKE (`thunlp/openKE`) is referenced in the KRLPapers repository as a canonical, standardized environment for training and evaluating KGE models. Its role is to eliminate implementation inconsistencies across papers by providing a single codebase where multiple KGE models can be trained and evaluated under identical conditions.

The repository introduction states directly:

> "We release OpenKE, an open source toolkit for KRL/KE. This repository provides a standard KRL/KE training and testing framework."

[README.md:6]()

---

## Implemented Models

OpenKE implements eight models spanning two families: translation-based and bilinear/factorization-based.

| Model | Family | Source Paper | Year | Venue |
|---|---|---|---|---|
| **TransE** | Translation | Bordes et al. | 2013 | NIPS |
| **TransH** | Translation | Wang et al. | 2014 | AAAI |
| **TransR** | Translation | Lin et al. | 2015 | AAAI |
| **TransD** | Translation | Ji et al. | 2015 | ACL |
| **RESCAL** | Factorization | Nickel et al. | 2011 | ICML |
| **DistMult** | Factorization | Yang et al. | 2015 | ICLR |
| **ComplEx** | Factorization | Trouillon et al. | 2016 | ICML |
| **HolE** | Factorization | Nickel et al. | 2016 | AAAI |

Sources: [README.md:6](), [README.md:25](), [README.md:41](), [README.md:45](), [README.md:49](), [README.md:54](), [README.md:66](), [README.md:86](), [README.md:93]()

---

## Model Coverage Relative to KRLPapers

The following diagram shows which papers in the KRLPapers reading list point to OpenKE as their reference implementation. Papers without an OpenKE link use separate code repositories.

**Diagram: Papers with OpenKE as Reference Implementation**

```mermaid
graph TD
    OKE["OpenKE\n(thunlp/OpenKE)"]

    subgraph "Translation-Based"
        TransE["TransE\nBordes 2013"]
        TransH["TransH\nWang 2014"]
        TransR["TransR / CTransR\nLin 2015"]
        TransD["TransD\nJi 2015"]
    end

    subgraph "Factorization-Based"
        RESCAL["RESCAL\nNickel 2011"]
        DistMult["DistMult\nYang 2015"]
        ComplEx["ComplEx\nTrouillon 2016"]
        ComplExExt["ComplEx Extension\nTrouillon 2017"]
        HolE["HolE\nNickel 2016"]
    end

    TransE --> OKE
    TransH --> OKE
    TransR --> OKE
    TransD --> OKE
    RESCAL --> OKE
    DistMult --> OKE
    ComplEx --> OKE
    ComplExExt --> OKE
    HolE --> OKE
```

Sources: [README.md:25](), [README.md:41](), [README.md:45](), [README.md:49](), [README.md:54](), [README.md:66](), [README.md:86](), [README.md:90](), [README.md:93]()

---

## Training and Evaluation Framework

OpenKE provides a unified pipeline for the following standard KGE tasks:

| Task | Description | Common Metrics |
|---|---|---|
| **Link Prediction** | Given a partial triple `(h, r, ?)` or `(?, r, t)`, rank the correct missing entity | MR, MRR, Hits@1, Hits@3, Hits@10 |
| **Triple Classification** | Given a complete triple `(h, r, t)`, classify it as valid or invalid | Accuracy |
| **Entity Classification** | Classify entities into semantic types using learned embeddings | Accuracy, F1 |

**Diagram: OpenKE Evaluation Pipeline**

```mermaid
flowchart LR
    KG["Knowledge Graph\n(h, r, t triples)"] --> SPLIT["Train / Valid / Test\nSplit"]
    SPLIT --> TRAIN["Embedding Training\n(score function optimization)"]
    TRAIN --> EMBEDS["Learned Embeddings\nentity vectors, relation vectors"]

    EMBEDS --> LP["Link Prediction\npredict missing h or t"]
    EMBEDS --> TC["Triple Classification\nvalid or invalid"]
    EMBEDS --> EC["Entity Classification\nentity type"]

    LP --> METRICS["Metrics\nMR, MRR, Hits@N"]
    TC --> METRICS
    EC --> METRICS

    BENCH["Benchmark Datasets\nFB15k, WN18,\nFB15k-237, WN18RR"] --> SPLIT
```

Sources: [README.md:6]()

---

## Relationship Between OpenKE and KRLPapers

The KRLPapers repository serves as a reading list; OpenKE is the associated implementation effort. Their relationship is summarized as follows:

- **KRLPapers** (`thunlp/KRLPapers`): curated list of papers with links to original author code repositories and, where applicable, to OpenKE.
- **OpenKE** (`thunlp/OpenKE`): implements a subset of those papers (the eight models above) in a single framework with consistent interfaces, data loaders, and evaluation protocols.

Several papers in KRLPapers link to **both** their original author repository **and** OpenKE. For example, TransR & CTransR link to `thunlp/KB2E` (the original author code) and to `thunlp/OpenKE` [README.md:49](). ComplEx links to `ttrouill/complex` and to `thunlp/OpenKE` [README.md:86]().

**Diagram: Dual Code Repository References in KRLPapers**

```mermaid
graph LR
    subgraph "KRLPapers README.md"
        TransR_entry["TransR / CTransR entry\n[README.md:49]"]
        TransD_entry["TransD entry\n[README.md:54]"]
        ComplEx_entry["ComplEx entry\n[README.md:86]"]
        HolE_entry["HolE entry\n[README.md:93]"]
    end

    subgraph "External Author Repos"
        KB2E["thunlp/KB2E\n(TransR, CTransR, TransD original)"]
        complex_repo["ttrouill/complex\n(ComplEx original)"]
        hole_repo["mnick/holographic-embeddings\n(HolE original)"]
    end

    subgraph "OpenKE"
        OKE["thunlp/OpenKE\n(unified implementation)"]
    end

    TransR_entry --> KB2E
    TransR_entry --> OKE
    TransD_entry --> KB2E
    TransD_entry --> OKE
    ComplEx_entry --> complex_repo
    ComplEx_entry --> OKE
    HolE_entry --> hole_repo
    HolE_entry --> OKE
```

Sources: [README.md:49](), [README.md:54](), [README.md:86](), [README.md:93]()

---

## Notes on Scope

- OpenKE does **not** implement all models in the KRLPapers reading list. Models like TransA, TransG, TranSparse, NTN, KG2E, PTransE, and all neural/convolutional/path-based models are covered only by their respective author repositories.
- The ComplEx extension paper (JMLR 2017) [README.md:90]() also cites OpenKE, sharing the same implementation as the original ComplEx entry.
- For descriptions of the mathematical formulations behind each implemented model, see Translation-Based Models ([2.1](#2.1)) and Bilinear and Tensor Factorization Models ([2.2](#2.2)).

---

