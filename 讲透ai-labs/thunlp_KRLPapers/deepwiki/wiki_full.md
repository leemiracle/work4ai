# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



This page describes the purpose, structure, and primary files of the **KRLPapers** repository (`thunlp/KRLPapers`). It covers what the repository contains and how its two constituent files relate to each other and to the external OpenKE toolkit. For detailed coverage of the models listed here, see the [Model Taxonomy](#2) page. For the OpenKE toolkit specifically, see [OpenKE Toolkit](#3).

---

## Purpose

KRLPapers is a curated reading list of must-read research papers on **Knowledge Representation Learning (KRL)** and **Knowledge Graph Embedding (KGE)**. It does not contain runnable code; instead, it serves as a structured bibliography and entry point for researchers and engineers working on knowledge graph tasks.

The repository was contributed by Shulin Cao and Xu Han at Tsinghua University's Natural Language Processing Lab (THUNLP) [README.md:4]().

---

## Repository Contents

The repository consists of exactly two files:

| File | Format | Purpose |
|---|---|---|
| `README.md` | Markdown | Human-readable paper list, organized by category, with paper links and short descriptions |
| `krl.bib` | BibTeX | Machine-readable bibliography entries for citing listed papers in LaTeX documents |

**Repository structure diagram:**

```mermaid
graph TD
    repo["thunlp/KRLPapers"]
    readme["README.md\n(curated paper list)"]
    bib["krl.bib\n(BibTeX bibliography)"]
    survey["Survey Papers\n(4 entries)"]
    journal["Journal & Conference Papers\n(~60 entries)"]
    openke["OpenKE Toolkit\n(external repo: thunlp/OpenKE)"]

    repo --> readme
    repo --> bib
    readme --> survey
    readme --> journal
    readme --> openke
    bib -->|"mirrors entries from"| readme
```

Sources: [README.md:1-7](), [krl.bib:1-318]()

---

## README.md Structure

`README.md` is organized into two top-level sections [README.md:8-241]():

**1. Survey Papers** [README.md:8-21]()

Four survey papers that provide broad overviews of KRL and KGE research. These are listed first as recommended entry points for newcomers. For detailed coverage of these surveys, see [Survey Papers](#4).

**2. Journal and Conference Papers** [README.md:22-241]()

Approximately 60 individual research papers, listed in roughly chronological order from 2011 through 2020. Each entry includes:

- Paper title and authors
- Venue and year
- Link to the paper PDF
- Links to code repositories where available (many link to `github.com/thunlp/OpenKE`, `github.com/thunlp/KB2E`, or third-party repos)
- A short block-quoted description of the model's core contribution

Example entry format from `README.md`:

```
1. **TransE: Translating Embeddings for Modeling Multi-relational Data.**
   *Antoine Bordes, ...* NIPS 2013. [paper](...) [code](...)
   > TransE is the first model to introduce translation-based embedding...
```

[README.md:40-43]()

---

## krl.bib Structure

`krl.bib` contains BibTeX entries that correspond to papers listed in `README.md`. Each entry uses a citation key derived from the author's last name and year (e.g., `Bordes2013TranslatingEF`, `nickel2011three`, `trouillon2016complex`).

The file covers entries from 2011 through 2019 and uses standard BibTeX entry types (`@inproceedings`, `@article`). For complete documentation of the bibliography file format and usage, see [Bibliography File Reference](#5).

**Mapping between README.md and krl.bib:**

| README.md Entry | krl.bib Citation Key | BibTeX Type |
|---|---|---|
| TransE (Bordes 2013) | `Bordes2013TranslatingEF` | `@inproceedings` |
| RESCAL (Nickel 2011) | `nickel2011three` | `@inproceedings` |
| ComplEx (Trouillon 2016) | `trouillon2016complex` | `@inproceedings` |
| RUGE (Guo 2018) | `guo2018:RUGE` | `@inproceedings` |
| TransA (Xiao 2015) | `Xiao2015TransAAA` | `@article` |

Sources: [krl.bib:1-318](), [README.md:40-241]()

---

## Paper Coverage by Year and Model Family

The papers span 2011–2020 and cover five broad model families. The diagram below maps the major model families to the files and external code repositories that represent them.

**Model families and their primary file references:**

```mermaid
graph LR
    readme["README.md"]
    bib["krl.bib"]

    readme --> trans["Translation-Based\n(TransE, TransH, TransR,\nTransD, TransA, TransG,\nTranSparse, STransE, RotatE)"]
    readme --> factor["Factorization-Based\n(RESCAL, SE, LFM,\nDistMult, ComplEx, HolE,\nANALOGY, SimplE, TuckER)"]
    readme --> neural["Neural / Convolutional\n(NTN, KG2E, ConvE,\nConvKB, CapsE, R-GCN,\nProjE, InteractE)"]
    readme --> path["Path & Graph-Based\n(PTransE, RTransE,\nGAKE, RSN)"]
    readme --> multi["Multi-Source\n(DKRL, IKRL, TKRL,\nSSP, KR-EAR, HAKE)"]

    bib -->|"cites same papers"| trans
    bib -->|"cites same papers"| factor
    bib -->|"cites same papers"| neural
    bib -->|"cites same papers"| path
    bib -->|"cites same papers"| multi
```

Sources: [README.md:22-241](), [krl.bib:1-318]()

**Paper count by publication year:**

| Year | Notable Papers |
|---|---|
| 2011 | RESCAL, SE |
| 2012 | LFM |
| 2013 | NTN, TransE |
| 2014 | TransH |
| 2015 | TransR, CTransR, TransD, TransA, KG2E, DistMult, PTransE, RTransE |
| 2016 | ManifoldE, TransG, ComplEx, HolE, KR-EAR, TranSparse, TKRL, TEKE, STransE, GAKE, DKRL, ProPPR |
| 2017 | SSP, ProjE, ANALOGY, IKRL, ITransF, ComplEx extension |
| 2018 | RUGE, ConMask, TorusE, ConvE, ConvKB, R-GCN, Canonical Tensor Decomp, ComplEx-NNE-AER, TransC, SimplE, KBGAN |
| 2019 | RotatE, TuckER, CrossE, Attention-based, RSN, DihEdral, CapsE, CaRe |
| 2020 | InteractE, HAKE |

Sources: [README.md:22-241]()

---

## Connection to OpenKE

`README.md` explicitly references the **OpenKE** toolkit in its introduction [README.md:6]():

> "We release OpenKE, an open source toolkit for KRL/KE. This repository provides a standard KRL/KE training and testing framework."

OpenKE is a separate repository (`thunlp/OpenKE`) and is not part of the KRLPapers source tree. Several papers in `README.md` link to OpenKE as their code reference (e.g., TransE, TransH, TransR, TransD, RESCAL, DistMult, ComplEx, HolE). OpenKE implements eight of the listed models and provides standardized evaluation for link prediction, triple classification, and entity classification tasks.

For full documentation of OpenKE and the models it implements, see [OpenKE Toolkit](#3).

---

## Key Relationships at a Glance

```mermaid
graph TD
    KRLPapers["KRLPapers Repo\n(thunlp/KRLPapers)"]
    README_md["README.md\n- survey section\n- journal/conference section\n- OpenKE reference"]
    krl_bib["krl.bib\n- BibTeX entries\n- citation keys\n- @inproceedings / @article"]
    OpenKE["OpenKE\n(thunlp/OpenKE)\nexternal repo"]
    KB2E["KB2E\n(thunlp/KB2E)\nexternal repo"]
    ThirdParty["30+ third-party\ncode repos"]

    KRLPapers --> README_md
    KRLPapers --> krl_bib
    krl_bib -->|"mirrors"| README_md
    README_md -->|"links to code"| OpenKE
    README_md -->|"links to code"| KB2E
    README_md -->|"links to code"| ThirdParty
```

Sources: [README.md:1-7](), [krl.bib:1-318]()

---

# Page: Model Taxonomy

# Model Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



## Purpose and Scope

This page presents the complete taxonomy of Knowledge Graph Embedding (KGE) model families documented in the KRLPapers repository. It defines the core task framing that all models share and organizes the ~60 papers into five primary families based on their core mechanism. For detail on any individual family, follow the links to the corresponding sub-pages: [Translation-Based Models](#2.1), [Bilinear and Tensor Factorization Models](#2.2), [Neural Network and Convolutional Models](#2.3), [Path and Graph-Based Models](#2.4), [Multi-Source Information Models](#2.5), and [Advanced Training Methods](#2.6). For background on the repository structure and the OpenKE toolkit, see the [Overview](#1).

---

## Core Task Framing

All KGE models operate on a shared input structure. A knowledge graph is defined as a set of triples `(h, r, t)` where `h` is the head entity, `r` is the relation, and `t` is the tail entity. The goal of embedding is to assign a continuous vector representation to each entity and relation such that valid triples receive high scores and invalid triples receive low scores.

| Concept | Notation | Description |
|---|---|---|
| Head entity | `h` | Source node of a triple |
| Relation | `r` | Edge type connecting `h` to `t` |
| Tail entity | `t` | Target node of a triple |
| Score function | `f(h, r, t)` | Model-specific scalar measuring plausibility |
| Embedding dimension | `d` | Size of entity/relation vectors |

**Standard evaluation tasks** defined across the literature:

| Task | Description | Common Metrics |
|---|---|---|
| Link Prediction | Predict missing `h` or `t` given the other two elements | MR, MRR, Hits@1, Hits@3, Hits@10 |
| Triple Classification | Classify a candidate triple as valid or invalid | Accuracy |
| Entity Classification | Predict the type of an entity | Accuracy |

**Standard benchmark datasets** referenced across papers:

| Dataset | Source | Notes |
|---|---|---|
| FB15k | Freebase subset | ~15k entities, ~1.3k relations |
| WN18 | WordNet subset | ~41k entities, 18 relations |
| FB15k-237 | FB15k with inverse relations removed | More realistic evaluation |
| WN18RR | WN18 with inverse relations removed | More realistic evaluation |

Sources: [README.md:1-241]()

---

## Taxonomy Overview

The ~60 papers in the repository fall into five primary model families plus a category of training-level improvements that can be applied across families.

**Taxonomy of KGE Model Families**

```mermaid
graph TD
    ROOT["Knowledge Graph Embedding Models"]

    ROOT --> T["Translation-Based\n(§2.1)"]
    ROOT --> F["Bilinear / Tensor Factorization\n(§2.2)"]
    ROOT --> N["Neural Network & Convolutional\n(§2.3)"]
    ROOT --> P["Path & Graph-Based\n(§2.4)"]
    ROOT --> M["Multi-Source Information\n(§2.5)"]
    ROOT --> A["Advanced Training Methods\n(§2.6)"]

    T --> T1["TransE"]
    T --> T2["TransH"]
    T --> T3["TransR / CTransR"]
    T --> T4["TransD"]
    T --> T5["TransA"]
    T --> T6["TransG"]
    T --> T7["TranSparse"]
    T --> T8["STransE"]
    T --> T9["RotatE"]
    T --> T10["TorusE"]
    T --> T11["ManifoldE"]

    F --> F1["RESCAL"]
    F --> F2["SE / LFM"]
    F --> F3["DistMult"]
    F --> F4["ComplEx"]
    F --> F5["HolE"]
    F --> F6["ANALOGY"]
    F --> F7["SimplE"]
    F --> F8["TuckER"]
    F --> F9["Canonical Tensor Decomp"]
    F --> F10["DihEdral"]

    N --> N1["NTN"]
    N --> N2["KG2E"]
    N --> N3["ProjE"]
    N --> N4["ConvE"]
    N --> N5["ConvKB"]
    N --> N6["CapsE"]
    N --> N7["InteractE"]
    N --> N8["R-GCN"]
    N --> N9["KGAT"]
    N --> N10["CrossE"]

    P --> P1["PTransE"]
    P --> P2["RTransE"]
    P --> P3["GAKE"]
    P --> P4["RSN"]
    P --> P5["CaRe"]

    M --> M1["DKRL - text"]
    M --> M2["IKRL - images"]
    M --> M3["TKRL - type hierarchy"]
    M --> M4["KR-EAR - attributes"]
    M --> M5["SSP - semantic space"]
    M --> M6["TEKE - text"]
    M --> M7["TransC - concepts"]
    M --> M8["HAKE - hierarchy"]

    A --> A1["KBGAN - adversarial"]
    A --> A2["RUGE - soft rules"]
    A --> A3["ComplEx-NNE-AER - constraints"]
    A --> A4["ITransF - attention"]
    A --> A5["ProPPR - first-order logic"]
```

Sources: [README.md:24-241]()

---

## Model Family Summary

The table below maps each family to its distinguishing mechanism, the core score function form, and the primary limitation it addresses.

| Family | Core Mechanism | Score Function Form | Key Limitation Addressed |
|---|---|---|---|
| Translation-Based | `h + r ≈ t` in some space | Distance-based: `‖h + r − t‖` | Scalability; compositionality of relations |
| Bilinear / Tensor Factorization | Bilinear product over embeddings | `h⊤ W_r t` or tensor product | Expressiveness; asymmetric relations |
| Neural Network / Convolutional | Deep feature extraction | Neural `f(h, r, t)` | Capacity to capture interaction patterns |
| Path & Graph-Based | Multi-hop relational paths or graph context | Path composition via translation or RNN | Single-hop limitation; graph structure |
| Multi-Source Information | Additional modalities (text, image, type) | Hybrid structure + auxiliary encoder | KG sparsity; zero-shot generalization |
| Advanced Training Methods | Improved training signal | Applied to any base model | Negative sampling quality; rule integration |

Sources: [README.md:24-241]()

---

## Paper-to-Family Mapping

The table below lists all papers in the repository with their venue, year, and assigned family. Citation keys refer to entries in [krl.bib]().

| Model | Citation Key | Venue | Year | Family |
|---|---|---|---|---|
| RESCAL | `nickel2011three` | ICML | 2011 | Bilinear / Tensor Factorization |
| SE | `bordes2011learning` | AAAI | 2011 | Bilinear / Tensor Factorization |
| LFM | `jenatton2012latent` | NIPS | 2012 | Bilinear / Tensor Factorization |
| NTN | `socher2013reasoning` | NIPS | 2013 | Neural Network |
| TransE | `Bordes2013TranslatingEF` | NIPS | 2013 | Translation-Based |
| TransH | `wang2014knowledge` | AAAI | 2014 | Translation-Based |
| TransR / CTransR | `lin2015learning` | AAAI | 2015 | Translation-Based |
| TransD | `Ji2015KnowledgeGE` | ACL | 2015 | Translation-Based |
| TransA | `Xiao2015TransAAA` | arXiv | 2015 | Translation-Based |
| KG2E | `he2015learning` | CIKM | 2015 | Neural Network |
| DistMult | `yang2015embedding` | ICLR | 2015 | Bilinear / Tensor Factorization |
| PTransE | `lin2015modeling` | EMNLP | 2015 | Path-Based |
| RTransE | `GarcaDurn2015ComposingRW` | EMNLP | 2015 | Path-Based |
| ManifoldE | `Xiao2016FromOP` | IJCAI | 2016 | Translation-Based |
| TransG | `xiao2016transg` | ACL | 2016 | Translation-Based |
| ComplEx | `trouillon2016complex` | ICML | 2016 | Bilinear / Tensor Factorization |
| HolE | `nickel2016holographic` | AAAI | 2016 | Bilinear / Tensor Factorization |
| KR-EAR | — | IJCAI | 2016 | Multi-Source |
| TranSparse | `ji2016knowledge` | AAAI | 2016 | Translation-Based |
| TKRL | `Xie2016RepresentationLO` | IJCAI | 2016 | Multi-Source |
| TEKE | — | IJCAI | 2016 | Multi-Source |
| STransE | `Nguyen2016STransEAN` | NAACL | 2016 | Translation-Based |
| GAKE | `Feng2016GAKEGA` | COLING | 2016 | Path & Graph-Based |
| DKRL | `Xie2016RepresentationLO` | AAAI | 2016 | Multi-Source |
| ProPPR | `Wang2016LearningFL` | IJCAI | 2016 | Advanced Training |
| SSP | `xiao2017ssp` | AAAI | 2017 | Multi-Source |
| ProjE | `shi2017proje` | AAAI | 2017 | Neural Network |
| ANALOGY | `Liu2017AnalogicalIF` | ICML | 2017 | Bilinear / Tensor Factorization |
| IKRL | `Xie2017ImageembodiedKR` | IJCAI | 2017 | Multi-Source |
| ITransF | — | ACL | 2017 | Advanced Training |
| RUGE | `guo2018:RUGE` | AAAI | 2018 | Advanced Training |
| ConMask | — | AAAI | 2018 | Multi-Source |
| TorusE | — | AAAI | 2018 | Translation-Based |
| Bilinear ensemble | — | AAAI | 2018 | Bilinear / Tensor Factorization |
| ConvE | — | AAAI | 2018 | Neural Network |
| Accurate Text-KGR | — | NAACL | 2018 | Multi-Source |
| KBGAN | `cai2017kbgan` | NAACL | 2018 | Advanced Training |
| ConvKB | — | NAACL | 2018 | Neural Network |
| R-GCN | `schlichtkrull2018modeling` | ESWC | 2018 | Neural Network |
| Canonical Tensor Decomp | — | ICML | 2018 | Bilinear / Tensor Factorization |
| ComplEx-NNE-AER | — | ACL | 2018 | Advanced Training |
| TransC | — | EMNLP | 2018 | Multi-Source |
| SimplE | — | NeurIPS | 2018 | Bilinear / Tensor Factorization |
| RotatE | — | ICLR | 2019 | Translation-Based |
| TuckER | — | arXiv | 2019 | Bilinear / Tensor Factorization |
| CrossE | `DBLP:conf/wsdm/ZhangPZBC19` | WSDM | 2019 | Neural Network |
| KGAT | — | ACL | 2019 | Neural Network |
| RSN | — | ICML | 2019 | Path & Graph-Based |
| DihEdral | — | ACL | 2019 | Bilinear / Tensor Factorization |
| CapsE | — | NAACL | 2019 | Neural Network |
| CaRe | — | EMNLP | 2019 | Path & Graph-Based |
| InteractE | — | AAAI | 2020 | Neural Network |
| HAKE | — | AAAI | 2020 | Multi-Source |

Sources: [README.md:24-241](), [krl.bib:1-318]()

---

## Translation-Based Family: Score Function Comparison

Translation-based models all derive from a common geometric intuition. The table below compares score functions across the main variants. For full details see [Translation-Based Models](#2.1).

| Model | Space | Score Function | Key Innovation |
|---|---|---|---|
| TransE | Real vectors | `‖h + r − t‖` | Baseline translation |
| TransH | Hyperplane | `‖h⊥ + r − t⊥‖` | Projects to relation-specific hyperplane |
| TransR | Relation space | `‖M_r h + r − M_r t‖` | Separate entity and relation embedding spaces |
| CTransR | Relation space (clustered) | `‖M_r h_c + r_c − M_r t_c‖` | Cluster-specific relation vectors |
| TransD | Dynamic mapping | `‖(I + r_p h_p⊤)h + r − (I + r_p t_p⊤)t‖` | Per-pair projection matrix |
| TransA | Elliptical | `(h + r − t)⊤ W_r (h + r − t)` | Weighted Mahalanobis distance |
| TransG | Generative mixture | `∑ π_i · ‖h + r_i − t‖` | Bayesian non-parametric mixture |
| TranSparse | Sparse matrix | `‖M_r(h) h + r − M_r(t) t‖` | Sparse adaptive transfer matrices |
| STransE | Two matrices | `‖W_r1 h + r − W_r2 t‖` | Combined SE + TransE projection |
| RotatE | Complex vectors | `‖h ∘ r − t‖` | Rotation in complex space |
| TorusE | Torus (Lie group) | Distance on torus | Avoids regularization artifacts |

Sources: [README.md:40-203]()

---

## Bilinear Family: Structural Relationships

Several bilinear models are provably related. This diagram shows containment and subsumption relationships established in the literature.

**Bilinear Model Containment Hierarchy**

```mermaid
graph TD
    ANALOGY["ANALOGY\n(Liu 2017)"]
    ComplEx["ComplEx\n(Trouillon 2016)"]
    HolE["HolE\n(Nickel 2016)"]
    DistMult["DistMult\n(Yang 2015)"]
    RESCAL["RESCAL\n(Nickel 2011)"]
    TuckER["TuckER\n(Balazevic 2019)"]
    SimplE["SimplE\n(Kazemi 2018)"]
    CP["CP decomposition"]

    ANALOGY -->|"subsumes"| ComplEx
    ANALOGY -->|"subsumes"| HolE
    ANALOGY -->|"subsumes"| DistMult
    ComplEx -->|"subsumes as special case"| HolE
    TuckER -->|"generalizes"| DistMult
    TuckER -->|"generalizes"| RESCAL
    TuckER -->|"generalizes"| ComplEx
    SimplE -->|"extends"| CP
```

> Note: The ComplEx–HolE subsumption is stated in the README entry for ComplEx ([README.md:87]()) and the ANALOGY entry notes that DistMult, HolE, and ComplEx are special cases of ANALOGY ([README.md:139]()).

Sources: [README.md:85-139](), [krl.bib:159-176]()

---

## OpenKE Model Coverage

The [OpenKE toolkit](#3) implements a subset of the models listed in this taxonomy. The table below shows which families and models have a standardized OpenKE implementation.

| Model | Family | OpenKE |
|---|---|---|
| TransE | Translation-Based | ✓ |
| TransH | Translation-Based | ✓ |
| TransR | Translation-Based | ✓ |
| TransD | Translation-Based | ✓ |
| RESCAL | Bilinear / Tensor Factorization | ✓ |
| DistMult | Bilinear / Tensor Factorization | ✓ |
| ComplEx | Bilinear / Tensor Factorization | ✓ |
| HolE | Bilinear / Tensor Factorization | ✓ |
| All others | Various | — |

Sources: [README.md:6]()

---

## Chronological Distribution by Family

The histogram below shows how model publications are distributed by year and family, illustrating the evolution of dominant research directions.

**Publication Timeline by Model Family**

```mermaid
gantt
    title "KGE Model Publication Timeline"
    dateFormat YYYY
    axisFormat %Y

    section "Translation-Based"
    "TransE"                :milestone, 2013, 0d
    "TransH"                :milestone, 2014, 0d
    "TransR/CTransR/TransD/TransA" :milestone, 2015, 0d
    "TranSparse/TransG/STransE/ManifoldE" :milestone, 2016, 0d
    "TorusE"                :milestone, 2018, 0d
    "RotatE"                :milestone, 2019, 0d

    section "Bilinear/Factorization"
    "RESCAL/SE"             :milestone, 2011, 0d
    "LFM"                   :milestone, 2012, 0d
    "DistMult"              :milestone, 2015, 0d
    "HolE/ComplEx"          :milestone, 2016, 0d
    "ANALOGY"               :milestone, 2017, 0d
    "SimplE/CanTD"          :milestone, 2018, 0d
    "TuckER/DihEdral"       :milestone, 2019, 0d

    section "Neural/Conv"
    "NTN/KG2E"              :milestone, 2013, 0d
    "ProjE"                 :milestone, 2017, 0d
    "ConvE/ConvKB/R-GCN"    :milestone, 2018, 0d
    "CrossE/KGAT/CapsE"     :milestone, 2019, 0d
    "InteractE"             :milestone, 2020, 0d

    section "Path/Graph"
    "PTransE/RTransE"       :milestone, 2015, 0d
    "GAKE"                  :milestone, 2016, 0d
    "RSN/CaRe"              :milestone, 2019, 0d

    section "Multi-Source"
    "DKRL/TKRL/KR-EAR/TEKE" :milestone, 2016, 0d
    "SSP/IKRL"              :milestone, 2017, 0d
    "ConMask/TransC"        :milestone, 2018, 0d
    "HAKE"                  :milestone, 2020, 0d
```

Sources: [README.md:24-241]()

---

# Page: Translation-Based Models

# Translation-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



## Purpose and Scope

This page documents the translation-based family of Knowledge Graph Embedding (KGE) models listed in the KRLPapers repository. It covers TransE as the foundational model, and the lineage of variants that address its limitations: TransH, TransR, CTransR, TransD, TransA, TransG, TranSparse, STransE, and RotatE.

For the general taxonomy of KGE model families and the core task framing (entities, relations, triples, link prediction), see [Model Taxonomy](#2). For factorization-based alternatives to translation models, see [Bilinear and Tensor Factorization Models](#2.2). For path-based extensions of TransE, see [Path and Graph-Based Models](#2.4). For the OpenKE toolkit that implements several of these models, see [OpenKE Toolkit](#3).

---

## The Translation Paradigm

All translation-based models share a common geometric intuition: a **relation** is an operation that maps a **head entity** to a **tail entity** in some embedding space. The simplest statement of this is:

```
h + r ≈ t
```

where `h`, `r`, and `t` are vectors. Training minimizes a margin-based loss that pushes valid triples `(h, r, t)` to low score and corrupted triples to high score. The **score function** for a triple is the distance between the translated head and the tail — lower distance means higher plausibility.

Each model in this family either refines the space in which translations happen, the structure of the projection that maps entities into that space, or the form of the distance function used.

Sources: [README.md:40-42]()

---

## Evolution Lineage

**Translation-Based Model Evolution**

```mermaid
graph TD
    TransE["TransE (Bordes 2013)\nh + r ≈ t\nReal vector space"] --> TransH["TransH (Wang 2014)\nProjects to relation hyperplane\nFixes 1-N/N-1/N-N"]
    TransE --> TransR["TransR (Lin 2015)\nSeparate entity & relation spaces\nRelation-specific matrix Mr"]
    TransR --> CTransR["CTransR (Lin 2015)\nClusters entity pairs\nDistinct r vector per cluster"]
    TransE --> TransD["TransD (Ji 2015)\nDynamic per-pair mapping matrix\nFewer params than TransR"]
    TransE --> TransA["TransA (Xiao 2015)\nMahalanobis distance\nElliptical equipotential"]
    TransE --> TransG["TransG (Xiao 2016)\nBayesian mixture model\nMultiple r components"]
    TransE --> TranSparse["TranSparse (Ji 2016)\nSparse transfer matrix\nTwo matrices per relation"]
    TransE --> STransE["STransE (Nguyen 2016)\nSE + TransE combination\nTwo projection matrices"]
    TransE --> RotatE["RotatE (Sun 2019)\nComplex space rotation\nModels symmetry/inversion/composition"]
```

Sources: [README.md:40-203](), [krl.bib:74-79](), [krl.bib:81-88](), [krl.bib:90-97]()

---

## Model Reference Table

| Model | Venue | Score Function | Key Mechanism | Code |
|---|---|---|---|---|
| TransE | NIPS 2013 | `‖h + r − t‖` | Translation in real vector space | OpenKE |
| TransH | AAAI 2014 | `‖h⊥ + r − t⊥‖` | Projection onto relation hyperplane | OpenKE |
| TransR | AAAI 2015 | `‖Mrh + r − Mrt‖` | Relation-specific projection matrix | KB2E, OpenKE |
| CTransR | AAAI 2015 | Per-cluster `r` vector | Clustered entity pairs, variant of TransR | KB2E |
| TransD | ACL 2015 | Dynamic `Mrp` per entity-pair | Two vectors per entity/relation, dynamic matrix | KB2E, OpenKE |
| TransA | arXiv 2015 | Mahalanobis distance | Weighted, elliptical loss surface | — |
| TransG | ACL 2016 | Mixture of Gaussian components | Bayesian non-parametric, multi-component `r` | BookmanHan/Embedding |
| TranSparse | AAAI 2016 | `‖Mhr(θrh)h + r − Mtr(θrt)t‖` | Sparse transfer matrices per relation-end | Fast-TransX |
| STransE | NAACL 2016 | `‖W1rh + r − W2rt‖` | SE + TransE, two full projection matrices | datquocnguyen/STransE |
| RotatE | ICLR 2019 | `‖h ∘ r − t‖` (complex) | Element-wise rotation in complex space | DeepGraphLearning/KGE |

Sources: [README.md:40-203](), [krl.bib:74-206]()

---

## Model-by-Model Documentation

### TransE

**Paper:** *Translating Embeddings for Modeling Multi-relational Data*, Bordes et al., NIPS 2013
**Code:** [OpenKE](https://github.com/thunlp/OpenKE)

TransE is the foundational translation-based model. Every entity and relation is represented as a vector in the same real-valued space ℝ^d. For a valid triple `(h, r, t)`, the model asserts:

```
h + r ≈ t
```

The score function is the L1 or L2 norm of `h + r − t`. Training uses a max-margin loss with corrupted negative triples.

**Limitation:** TransE assigns a single vector to every entity. For a relation where one head maps to many tails (1-N), all tails must share the same representation, which forces them to collapse to the same point. This makes TransE unsuitable for 1-N, N-1, and N-N relations.

Sources: [README.md:40-42](), [krl.bib:74-79]()

---

### TransH

**Paper:** *Knowledge Graph Embedding by Translating on Hyperplanes*, Wang et al., AAAI 2014
**Code:** [OpenKE](https://github.com/thunlp/OpenKE)

TransH addresses 1-N/N-1/N-N relations by interpreting each relation `r` as a translation on a **relation-specific hyperplane** with normal vector `w_r`. Entities are projected onto this hyperplane before translation:

```
h⊥ = h − (w_r^T h) w_r
t⊥ = t − (w_r^T t) w_r
score = ‖h⊥ + r − t⊥‖
```

Because the projection is entity-dependent, different tail entities for the same head can now occupy distinct positions on the hyperplane.

TransH also introduces the **"bern." negative sampling strategy**, which samples replacement entities with a probability proportional to the average number of tails per head (or heads per tail), reducing false negatives during training.

Sources: [README.md:44-46](), [krl.bib:81-88]()

---

### TransR and CTransR

**Paper:** *Learning Entity and Relation Embeddings for Knowledge Graph Completion*, Lin et al., AAAI 2015
**Code:** [KB2E](https://github.com/thunlp/KB2E), [OpenKE](https://github.com/thunlp/OpenKE)

**TransR** motivates the observation that entities have multiple semantic aspects, and different relations focus on different aspects. Rather than projecting within the same space, TransR introduces a **relation-specific projection matrix** `M_r ∈ ℝ^{d×k}` that maps entities from entity space ℝ^d into relation space ℝ^k:

```
h_r = h M_r
t_r = t M_r
score = ‖h_r + r − t_r‖
```

**CTransR** extends TransR by clustering the head-tail entity pairs for each relation into groups using k-means, and learning a **distinct relation vector** for each group. This captures the internal diversity within a single relation type — for example, the relation `bornIn` might connect persons to cities differently from connecting corporations to countries.

Sources: [README.md:48-51](), [krl.bib:90-97]()

---

### TransD

**Paper:** *Knowledge Graph Embedding via Dynamic Mapping Matrix*, Ji et al., ACL 2015
**Code:** [KB2E](https://github.com/thunlp/KB2E), [OpenKE](https://github.com/thunlp/OpenKE)

TransD reduces the parameter cost of TransR by replacing the shared relation matrix `M_r` with a **dynamic projection matrix** computed per entity-relation pair. Each entity `e` and relation `r` is given two vectors: a semantic vector (e, r) and a projection vector (e_p, r_p). The projection matrix is:

```
M_rh = r_p h_p^T + I
M_rt = r_p t_p^T + I
score = ‖M_rh h + r − M_rt t‖
```

**Compared to TransR/CTransR:**
- No explicit matrix storage per relation (matrix is constructed on the fly)
- No matrix-vector multiplication in the traditional sense — the projection is a rank-1 update of the identity
- The entity's own projection vector influences the mapping, making it entity-specific

Sources: [README.md:53-55](), [krl.bib:99-104]()

---

### TransA

**Paper:** *TransA: An Adaptive Approach for Knowledge Graph Embedding*, Xiao et al., arXiv 2015

TransA replaces the L1/L2 norm used in TransE with a **Mahalanobis distance**, effectively using an elliptical equipotential hypersurface instead of a sphere. This allows the model to weight specific feature dimensions differently per relation:

```
score = (h + r − t)^T W_r (h + r − t)
```

where `W_r` is a symmetric positive semi-definite weighting matrix for relation `r`. The shape of the loss surface adapts to each relation's geometry.

No public code repository is linked for TransA.

Sources: [README.md:57-59](), [krl.bib:106-112]()

---

### TransG

**Paper:** *A Generative Mixture Model for Knowledge Graph Embedding*, Xiao et al., ACL 2016
**Code:** [BookmanHan/Embedding](https://github.com/BookmanHan/Embedding)

TransG observes that a single relation can have **multiple semantic meanings** depending on the entity pair. For example, `hasPart` can mean physical containment, organizational membership, or conceptual inclusion. TransG models this by generating **multiple translation components** for each relation using a Bayesian non-parametric infinite mixture model (CRP-based):

```
p(t | h, r) = Σ_i π_i · N(t; h + μ_ri, σ^2 I)
```

At scoring time, the component that best fits the given entity pair is selected. The number of components grows automatically as more diverse entity pairs are observed.

Sources: [README.md:81-83](), [krl.bib:150-157]()

---

### TranSparse

**Paper:** *Knowledge Graph Completion with Adaptive Sparse Transfer Matrix*, Ji et al., AAAI 2016
**Code:** [Fast-TransX](https://github.com/thunlp/Fast-TransX)

TranSparse addresses two structural problems in knowledge graphs:
- **Heterogeneity**: Some relations are simple (e.g., `hasGender`) while others are semantically complex (e.g., `worksFor`)
- **Imbalance**: Relations differ dramatically in frequency and the number of entity pairs they connect

TranSparse uses **sparse transfer matrices** where the sparsity `θ_r` is inversely proportional to the number of entity pairs in a relation — a simpler relation gets a sparser matrix. Each relation has **two separate sparse matrices**, one for the head entity and one for the tail entity:

```
score = ‖M_r^h(θ_r^h) h + r − M_r^t(θ_r^t) t‖
```

Sources: [README.md:100-102](), [krl.bib:186-192]()

---

### STransE

**Paper:** *A Novel Embedding Model of Entities and Relationships in Knowledge Bases*, Nguyen et al., NAACL-HLT 2016
**Code:** [datquocnguyen/STransE](https://github.com/datquocnguyen/STransE)

STransE is a direct combination of the SE model (which uses two projection matrices per relation, one for head and one for tail) and TransE (which uses a translation vector). The score function is:

```
score = ‖W1_r h + r − W2_r t‖
```

where `W1_r` and `W2_r` are full (dense) relation-specific projection matrices. Unlike TransD, these matrices are not dynamically constructed — they are learned parameters directly. STransE is described as a simple, competitive baseline that consolidates prior ideas rather than introducing a new mechanism.

Sources: [README.md:112-114](), [krl.bib:201-206]()

---

### RotatE

**Paper:** *Knowledge Graph Embedding by Relational Rotation in Complex Space*, Sun et al., ICLR 2019
**Code:** [DeepGraphLearning/KnowledgeGraphEmbedding](https://github.com/DeepGraphLearning/KnowledgeGraphEmbedding)

RotatE departs from the additive translation paradigm by embedding entities in **complex vector space** ℂ^d and defining each relation as an **element-wise rotation**:

```
t = h ∘ r
where |r_i| = 1 (each component is a unit complex number)
```

The score function is the distance `‖h ∘ r − t‖`.

By constraining each element of `r` to lie on the unit circle, the relation acts as a rotation of each embedding dimension. This geometric formulation allows RotatE to natively infer three classes of relation patterns that TransE and its variants struggle with:

| Pattern | Definition | Example |
|---|---|---|
| Symmetry | `r(h,t) ⟹ r(t,h)` | `isMarriedTo` |
| Antisymmetry | `r(h,t) ⟹ ¬r(t,h)` | `isParentOf` |
| Inversion | `r1(h,t) ⟺ r2(t,h)` | `hypernym` / `hyponym` |
| Composition | `r1(h,x) ∧ r2(x,t) ⟹ r3(h,t)` | `fatherOf ∘ siblingOf` |

Sources: [README.md:201-203]()

---

## Code Repository and Implementation Map

The following diagram maps each model to its external code repository and notes which models are implemented in the OpenKE framework.

**Model-to-Repository Mapping**

```mermaid
graph TD
    subgraph "OpenKE (thunlp/OpenKE)"
        OKE_TransE["TransE"]
        OKE_TransH["TransH"]
        OKE_TransR["TransR"]
        OKE_TransD["TransD"]
    end

    subgraph "KB2E (thunlp/KB2E)"
        KB_TransR["TransR"]
        KB_TransD["TransD"]
    end

    subgraph "Fast-TransX (thunlp/Fast-TransX)"
        FTX_TranSparse["TranSparse"]
    end

    subgraph "BookmanHan/Embedding"
        BH_TransG["TransG"]
    end

    subgraph "datquocnguyen/STransE"
        STE_STransE["STransE"]
    end

    subgraph "DeepGraphLearning/KnowledgeGraphEmbedding"
        DGL_RotatE["RotatE"]
    end

    subgraph "No public code"
        NONE_TransA["TransA"]
    end
```

Sources: [README.md:41-203]()

---

## Comparison of Projection Mechanisms

Each model's core architectural choice can be summarized by how it constructs the projection from entity space to the space where translation is evaluated.

**Projection Mechanism per Model**

```mermaid
graph LR
    Input["Entity vector h or t\n(learned embedding)"] --> TransE_P["TransE:\nNo projection\nSame space"]
    Input --> TransH_P["TransH:\nProject to hyperplane\nh⊥ = h - (w_r^T h) w_r"]
    Input --> TransR_P["TransR:\nMatrix multiply\nh_r = h * Mr"]
    Input --> TransD_P["TransD:\nDynamic rank-1 update\nM_rh = r_p h_p^T + I"]
    Input --> TransA_P["TransA:\nWeighted norm\nW_r (h+r-t)"]
    Input --> TranSparse_P["TranSparse:\nSparse matrix\nM_r(theta) * h"]
    Input --> STransE_P["STransE:\nTwo dense matrices\nW1_r * h, W2_r * t"]
    Input --> RotatE_P["RotatE:\nComplex rotation\nh in C^d, t = h circle r"]
```

Sources: [README.md:40-203](), [krl.bib:74-206]()

---

## Relation Pattern Coverage

A key way to compare these models is whether they can model specific relation patterns. TransE handles basic translation but fails on certain structural patterns that appear frequently in real knowledge graphs.

| Model | Symmetry | Antisymmetry | Inversion | Composition | 1-N / N-N |
|---|---|---|---|---|---|
| TransE | ✗ | ✓ | ✗ | ✓ (limited) | ✗ |
| TransH | ✗ | ✓ | ✗ | ✗ | ✓ |
| TransR | ✗ | ✓ | ✗ | ✗ | ✓ |
| TransD | ✗ | ✓ | ✗ | ✗ | ✓ |
| TransG | ✗ | ✓ | ✗ | ✗ | ✓ (via mixture) |
| STransE | ✗ | ✓ | ✗ | ✗ | ✓ |
| RotatE | ✓ | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:44-203]()

---

## BibTeX Keys

For referencing these models in LaTeX using the `krl.bib` file:

| Model | BibTeX Key |
|---|---|
| TransE | `Bordes2013TranslatingEF` |
| TransH | `wang2014knowledge` |
| TransR / CTransR | `lin2015learning` |
| TransD | `Ji2015KnowledgeGE` |
| TransA | `Xiao2015TransAAA` |
| TransG | `xiao2016transg` |
| STransE | `Nguyen2016STransEAN` |

Sources: [krl.bib:74-206]()

---

# Page: Bilinear and Tensor Factorization Models

# Bilinear and Tensor Factorization Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



## Purpose and Scope

This page documents the bilinear and tensor factorization family of Knowledge Graph Embedding (KGE) models listed in the KRLPapers repository. These models frame the knowledge graph completion task as matrix or tensor factorization, where the plausibility of a triple `(h, r, t)` is scored using bilinear products or tensor contractions over learned entity and relation embeddings.

This family includes: **RESCAL**, **SE**, **LFM**, **DistMult**, **ComplEx**, **HolE**, **ANALOGY**, **SimplE**, **TuckER**, and the **Canonical Tensor Decomposition** approach. For translation-based models such as TransE and its variants, see [Translation-Based Models](#2.1). For neural network and convolutional approaches, see [Neural Network and Convolutional Models](#2.3).

---

## Model Hierarchy and Mathematical Relationships

The factorization models in this family are not independent — several are provably special cases of more general frameworks. The diagram below maps these containment relationships.

**Diagram: Mathematical Containment / Generalization Among Factorization Models**

```mermaid
graph TD
    ANALOGY["ANALOGY\n(Liu et al., ICML 2017)"]
    ComplEx["ComplEx\n(Trouillon et al., ICML 2016)"]
    HolE["HolE\n(Nickel et al., AAAI 2016)"]
    DistMult["DistMult\n(Yang et al., ICLR 2015)"]
    RESCAL["RESCAL\n(Nickel et al., ICML 2011)"]
    SE["SE\n(Bordes et al., AAAI 2011)"]
    LFM["LFM\n(Jenatton et al., NIPS 2012)"]
    SimplE["SimplE\n(Kazemi & Poole, NeurIPS 2018)"]
    CP["CP Decomposition\n(Canonical Polyadic)"]
    TuckER["TuckER\n(Balazevic et al., 2019)"]
    CTD["Canonical Tensor Decomp\n(Lacroix et al., ICML 2018)"]

    ANALOGY -->|"generalizes"| ComplEx
    ANALOGY -->|"generalizes"| HolE
    ANALOGY -->|"generalizes"| DistMult
    ComplEx -->|"subsumes"| HolE
    DistMult -->|"special case of"| RESCAL
    SimplE -->|"extends"| CP
    CTD -->|"regularized form of"| CP
    TuckER -->|"generalizes"| DistMult
    TuckER -->|"generalizes"| ComplEx
    TuckER -->|"generalizes"| RESCAL
    LFM -->|"bilinear, related to"| RESCAL
    SE -->|"bilinear precursor to"| RESCAL
```

Sources: [README.md:85-88](), [README.md:92-94](), [README.md:137-139](), [README.md:197-199](), [README.md:205-207]()

---

## Scoring Functions at a Glance

The table below summarizes the scoring function, relation parameterization, and key properties for each model.

| Model | Scoring Function `f(h, r, t)` | Relation Parameterized As | Handles Asymmetric Relations | Parameters per Relation |
|---|---|---|---|---|
| **RESCAL** | `h^T M_r t` | Full `d × d` matrix | ✓ | O(d²) |
| **SE** | `-∥W_{r,1} h − W_{r,2} t∥` | Two `d × d` matrices | ✓ | O(d²) |
| **LFM** | Bilinear with sparse shared factors | Sparse bilinear form | Partial | O(d) sparse |
| **DistMult** | `⟨h, r, t⟩ = Σᵢ hᵢ rᵢ tᵢ` | Diagonal vector | ✗ | O(d) |
| **ComplEx** | `Re(⟨h, r, t̄⟩)` over ℂ | Complex vector | ✓ | O(d) complex |
| **HolE** | `r^T (h ★ t)` | Vector, circular correlation | ✓ | O(d) |
| **ANALOGY** | Analogical inference objective | Normal + commuting matrices | ✓ | O(d) |
| **SimplE** | `½(⟨hₑ, r, tₑ'⟩ + ⟨hₑ', r⁻¹, tₑ⟩)` | Two vectors (forward/inverse) | ✓ | O(d) |
| **TuckER** | `𝒲 ×₁ h ×₂ r ×₃ t` | Vector in Tucker core space | ✓ | Shared core tensor |
| **Canonical TD** | Nuclear p-norm regularized CP | CP factor vectors | ✓ | O(d) |

Sources: [README.md:24-26](), [README.md:28-30](), [README.md:32-34](), [README.md:65-67](), [README.md:85-87](), [README.md:92-94](), [README.md:137-139](), [README.md:197-199](), [README.md:205-207](), [README.md:185-187]()

---

## Individual Model Descriptions

### RESCAL

**Paper:** *A Three-Way Model for Collective Learning on Multi-Relational Data* — Nickel, Tresp, Kriegel. ICML 2011.

RESCAL is the foundational tensor factorization model for knowledge graphs. It represents the knowledge graph as a 3rd-order adjacency tensor **X** and performs a rank-*r* decomposition:

```
X_k ≈ A M_k A^T
```

where **A** is the `n × r` entity embedding matrix shared across all relations, and **M_k** is a `r × r` relation-specific matrix for the *k*-th relation slice.

The triple scoring function is:

```
f(h, r, t) = h^T M_r t
```

Because **M_r** is a full matrix, RESCAL can capture arbitrary pairwise interactions between entity feature dimensions. This makes it expressive but expensive: O(d²) parameters per relation.

**Key characteristic:** Collective learning — all relation slices share the same entity embedding matrix, allowing facts across different relations to inform each other.

**Implementation:** Available in OpenKE. See [README.md:24-26]().

---

### SE — Structured Embeddings

**Paper:** *Learning Structured Embeddings of Knowledge Bases* — Bordes, Weston, Collobert, Bengio. AAAI 2011.

SE assumes head and tail entities are similar in a relation-dependent subspace. Each relation is represented by **two** projection matrices:

```
f(h, r, t) = -∥W_{r,1} h − W_{r,2} t∥
```

where `W_{r,1}` and `W_{r,2}` are both `d × d` matrices. This is an early bilinear precursor: head and tail entities are projected separately before comparison. SE motivated later work on asymmetric relation modeling.

Sources: [README.md:28-30]()

---

### LFM — Latent Factor Model

**Paper:** *A Latent Factor Model for Highly Multi-Relational Data* — Jenatton, Roux, Bordes, Obozinski. NIPS 2012.

LFM uses a bilinear structure where relation matrices are composed of sparse shared latent factors. Rather than a fully independent matrix per relation (as in RESCAL), LFM shares latent components across relations:

- Captures various orders of interaction in the data.
- Reduces parameter count through sparse factor sharing.
- Bridges the gap between fully independent per-relation matrices and fully shared embeddings.

Sources: [README.md:32-34]()

---

### DistMult

**Paper:** *Embedding Entities and Relations for Learning and Inference in Knowledge Bases* — Yang, Yih, He, Gao, Deng. ICLR 2015.

DistMult simplifies RESCAL by restricting the relation matrix to a **diagonal**:

```
f(h, r, t) = ⟨h, r, t⟩ = Σᵢ hᵢ rᵢ tᵢ
```

This reduces parameters from O(d²) to O(d) per relation. The model is equivalent to computing the Hadamard product `h ⊙ r` followed by a dot product with `t`.

**Limitation:** Because the scoring function is symmetric (`f(h, r, t) = f(t, r, h)`), DistMult **cannot model asymmetric relations** (e.g., `isParentOf`).

**Implementation:** Available in OpenKE. See [README.md:65-67]().

---

### ComplEx — Complex Embeddings

**Paper:** *Complex Embeddings for Simple Link Prediction* — Trouillon, Welbl, Riedel, Gaussier, Bouchard. ICML 2016.
**Extension:** *Knowledge Graph Completion via Complex Tensor Factorization* — Trouillon et al. JMLR 2017.

ComplEx extends DistMult by embedding entities and relations into **complex vector space** (ℂ^d):

```
f(h, r, t) = Re(⟨h, r, t̄⟩)
```

where `t̄` denotes the complex conjugate of `t`, and `Re(·)` extracts the real part. This asymmetric conjugation allows ComplEx to model **asymmetric and antisymmetric relations** while retaining the efficiency of a diagonal bilinear model (O(d) parameters per relation).

**Key theoretical result:** HolE is provably subsumed by ComplEx as a special case.

**Implementation:** Available in OpenKE and at the external repository linked from README. See [README.md:85-90]().

---

### HolE — Holographic Embeddings

**Paper:** *Holographic Embeddings of Knowledge Graphs* — Nickel, Rosasco, Poggio. AAAI 2016.

HolE uses **circular cross-correlation** (★) to compose entity pairs:

```
f(h, r, t) = r^T (h ★ t)
```

where the circular correlation is:

```
[h ★ t]_k = Σᵢ hᵢ t_{(i+k) mod d}
```

This operation is efficiently computed via the Fast Fourier Transform (FFT). HolE captures rich compositional interactions between entity embeddings while remaining computationally efficient.

**Key theoretical result:** HolE is a special case of ComplEx (proved in [README.md:86-87]()).

**Implementation:** Available in OpenKE and at the external `holographic-embeddings` repository. See [README.md:92-94]().

---

### ANALOGY — Analogical Inference

**Paper:** *Analogical Inference for Multi-relational Embeddings* — Liu, Wu, Yang. ICML 2017.

ANALOGY formalizes the notion of analogical structure in knowledge bases and derives a scoring model from it. The key constraint is that relation matrices should be **normal** and **mutually commuting**, which makes the model capable of capturing analogy patterns.

**Key theoretical result:** DistMult, HolE, and ComplEx are all provably **special cases** of ANALOGY. This establishes ANALOGY as the most general bilinear model in this group.

**External code:** `github.com/mana-ysh/knowledge-graph-embeddings`. See [README.md:137-139]().

---

### SimplE — Simple Enhancement of CP

**Paper:** *SimplE Embedding for Link Prediction in Knowledge Graphs* — Kazemi, Poole. NeurIPS 2018.

SimplE is a simple but fully expressive enhancement of the **Canonical Polyadic (CP)** tensor decomposition. Standard CP learns two independent embedding vectors per entity (`hₑ` for head role, `hₑ'` for tail role); SimplE ties them together in the scoring function:

```
f(h, r, t) = ½(⟨hₑ, r, tₑ'⟩ + ⟨hₑ', r⁻¹, tₑ⟩)
```

where `r⁻¹` is a separate inverse relation vector. This averaging makes the two entity embeddings **interdependent** during learning.

**Properties:**
- Complexity grows linearly with embedding dimension.
- Fully expressive: can represent any ground truth over a finite domain.
- Certain background knowledge (e.g., symmetry, antisymmetry) can be encoded via weight tying.

**External code:** `github.com/Mehran-k/SimplE`. See [README.md:197-199]().

---

### TuckER — Tucker Decomposition

**Paper:** *TuckER: Tensor Factorization for Knowledge Graph Completion* — Balazevic, Allen, Hospedales. arXiv 2019.

TuckER applies **Tucker decomposition** of the 3rd-order binary tensor of knowledge graph triples. The score is:

```
f(h, r, t) = 𝒲 ×₁ h ×₂ r ×₃ t
```

where `𝒲 ∈ ℝ^{d_e × d_r × d_e}` is a shared **core tensor**, `h, t ∈ ℝ^{d_e}` are entity embeddings, and `r ∈ ℝ^{d_r}` is a relation embedding. The mode-*n* products (`×ₙ`) contract each mode of the core with the corresponding embedding.

**Key properties:**
- Fully expressive model.
- Subsumes RESCAL (when `d_r = d_e²`), DistMult, and ComplEx as special cases.
- Achieves full expressiveness with far smaller embedding dimensionality than ComplEx or SimplE.
- State-of-the-art performance at time of publication.

**External code:** `github.com/ibalazevic/TuckER`. See [README.md:205-207]().

---

### Canonical Tensor Decomposition

**Paper:** *Canonical Tensor Decomposition for Knowledge Base Completion* — Lacroix, Usunier, Obozinski. ICML 2018.

This work formalizes knowledge graph completion as a **3rd-order binary tensor completion** problem using the CP (Canonical Polyadic) decomposition, and introduces a novel regularizer based on **tensor nuclear p-norms**:

```
Regularizer: ∥X∥_{p,*} = inf{ Σ_r ∥a_r∥^p · ∥b_r∥^p · ∥c_r∥^p : X = Σ_r a_r ⊗ b_r ⊗ c_r }
```

The nuclear p-norm regularizer is applied to the factor matrices and tightens the bounds compared to L2 or L1 regularization. The approach uses complex-valued CP factors (equivalent to ComplEx) combined with this principled regularization scheme.

**External code:** `github.com/facebookresearch/kbc`. See [README.md:185-187]().

---

### On Multi-Relational Link Prediction with Bilinear Models (Survey)

**Paper:** *On Multi-Relational Link Prediction with Bilinear Models* — Wang, Gemulla, Li. AAAI 2018.

This paper is not a new model but a systematic analysis of **expressiveness and connections** between bilinear models. Key findings:

- Maps the formal relationship between RESCAL, DistMult, ComplEx, and HolE.
- Shows that **relation-level ensembles** of multiple bilinear models achieve state-of-the-art link prediction.

**External code:** `dws.informatik.uni-mannheim.de/en/resources/software/tf/`. See [README.md:161-163]().

---

## Relation Parameterization Complexity

**Diagram: Relation Matrix Structure by Model**

```mermaid
graph LR
    subgraph "Full Matrix O(d^2)"
        RESCAL_n["RESCAL\nM_r: full d×d"]
        SE_n["SE\nW_r1, W_r2: full d×d (×2)"]
    end

    subgraph "Shared/Sparse O(d) sparse"
        LFM_n["LFM\nSparse shared factors"]
    end

    subgraph "Diagonal / Vector O(d)"
        DistMult_n["DistMult\nr: diagonal vector"]
        ComplEx_n["ComplEx\nr: complex vector"]
        HolE_n["HolE\nr: real vector"]
        ANALOGY_n["ANALOGY\nnormal commuting blocks"]
        SimplE_n["SimplE\nr, r_inv: two real vectors"]
    end

    subgraph "Shared Core Tensor"
        TuckER_n["TuckER\nW: d_e × d_r × d_e core"]
    end
```

Sources: [README.md:24-34](), [README.md:65-67](), [README.md:85-94](), [README.md:137-139](), [README.md:197-207]()

---

## OpenKE Implementation Coverage

OpenKE (linked from [README.md:6]()) provides a standardized training and testing framework. Among the factorization models, it implements the following:

**Diagram: Factorization Models — README Entries to OpenKE Implementation**

```mermaid
graph LR
    subgraph "README.md entries"
        R1["nickel2011three\nRESCAL ICML 2011"]
        R2["yang2015embedding\nDistMult ICLR 2015"]
        R3["trouillon2016complex\nComplEx ICML 2016"]
        R4["nickel2016holographic\nHolE AAAI 2016"]
        R5["Liu2017AnalogicalIF\nANALOGY ICML 2017"]
        R6["Kazemi_Poole_SimplE\nSimplE NeurIPS 2018"]
        R7["ibalazevic_TuckER\nTuckER 2019"]
        R8["Lacroix_CTD\nCanonical TD ICML 2018"]
    end

    subgraph "OpenKE (thunlp/OpenKE)"
        OKE_RESCAL["RESCAL"]
        OKE_DM["DistMult"]
        OKE_CE["ComplEx"]
        OKE_HE["HolE"]
    end

    subgraph "External Repos"
        EXT_ANALOGY["mana-ysh/knowledge-graph-embeddings"]
        EXT_SimplE["Mehran-k/SimplE"]
        EXT_TuckER["ibalazevic/TuckER"]
        EXT_CTD["facebookresearch/kbc"]
        EXT_ComplEx["ttrouill/complex"]
        EXT_HolE["mnick/holographic-embeddings"]
    end

    R1 --> OKE_RESCAL
    R2 --> OKE_DM
    R3 --> OKE_CE
    R3 --> EXT_ComplEx
    R4 --> OKE_HE
    R4 --> EXT_HolE
    R5 --> EXT_ANALOGY
    R6 --> EXT_SimplE
    R7 --> EXT_TuckER
    R8 --> EXT_CTD
```

Sources: [README.md:6](), [README.md:24-26](), [README.md:65-67](), [README.md:85-94](), [README.md:137-139](), [README.md:197-207]()

---

## Summary: Key Mathematical Relationships

| Relationship | Description | Source |
|---|---|---|
| HolE ⊆ ComplEx | ComplEx subsumes HolE as a special case | [README.md:86-87]() |
| DistMult ⊆ ANALOGY | DistMult is a special case of ANALOGY | [README.md:138-139]() |
| HolE ⊆ ANALOGY | HolE is a special case of ANALOGY | [README.md:138-139]() |
| ComplEx ⊆ ANALOGY | ComplEx is a special case of ANALOGY | [README.md:138-139]() |
| CP → SimplE | SimplE extends CP by coupling the two entity embeddings | [README.md:197-199]() |
| CP → Canonical TD | Canonical TD applies nuclear p-norm regularization to CP | [README.md:185-187]() |
| DistMult ⊆ RESCAL | RESCAL with diagonal M_r reduces to DistMult | — |
| TuckER ⊇ {RESCAL, DistMult, ComplEx} | Tucker decomposition generalizes all three | [README.md:205-207]() |

For the BibTeX citation keys corresponding to each paper, see [Bibliography File Reference](#5). For the OpenKE toolkit's implementation details, see [OpenKE Toolkit](#3).

---

# Page: Neural Network and Convolutional Models

# Neural Network and Convolutional Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



This page documents knowledge graph embedding (KGE) models in the KRLPapers repository that use neural network architectures—including feedforward networks, convolutional layers, capsule networks, and graph convolutional networks—as their primary modeling mechanism. The emphasis here is on what each architecture contributes compared to simpler linear or translation-based methods.

For translation-based models (TransE, TransR, etc.), see [Translation-Based Models](#2.1). For bilinear and tensor factorization models (DistMult, ComplEx, etc.), see [Bilinear and Tensor Factorization Models](#2.2). For adversarial training methods such as KBGAN, see [Advanced Training and Constraint-Based Methods](#2.6).

---

## Model Landscape

The models in this section form a rough progression from early feedforward designs to deep convolutional and graph-based architectures.

**Architectural evolution of neural KGE models:**

```mermaid
graph TD
    NTN["NTN (2013)\nNeural Tensor Network\nBilinear tensor layer"]
    KG2E["KG2E (2015)\nGaussian Embedding\nProbabilistic representation"]
    ProjE["ProjE (2017)\nEmbedding Projection\nShared-variable NN"]
    ConvE["ConvE (2018)\n2D Convolutional\nReshape + conv2d"]
    ConvKB["ConvKB (2018)\n1D Convolutional\nGlobal feature capture"]
    RGCN["R-GCN (2018)\nGraph Convolutional\nMessage passing"]
    CapsE["CapsE (2019)\nCapsule Network\nDynamic routing"]
    AttE["Attention-based (2019)\nGraph Attention + ConvKB\nEncoder-decoder"]
    InteractE["InteractE (2020)\nCircular Convolution\nFeature permutation"]

    NTN --> ProjE
    ProjE --> ConvE
    ConvE --> ConvKB
    ConvKB --> CapsE
    ConvE --> InteractE
    ConvKB --> AttE
    RGCN --> AttE
```

Sources: [README.md:36-38](), [README.md:133-135](), [README.md:165-167](), [README.md:177-179](), [README.md:181-183](), [README.md:225-227](), [README.md:213-215](), [README.md:233-235]()

---

## Summary Table

| Model | Venue | Key Architecture | Code Repository |
|---|---|---|---|
| NTN | NIPS 2013 | Bilinear tensor + standard NN layers | — |
| KG2E | CIKM 2015 | Gaussian distributions; KL / EL scoring | External zip |
| ProjE | AAAI 2017 | Shared-variable NN with combination + projection | `bxshi/ProjE` |
| ConvE | AAAI 2018 | 2D convolution over reshaped embeddings | `TimDettmers/ConvE` |
| ConvKB | NAACL 2018 | 1D convolution across same-dim entries | `daiquocnguyen/ConvKB` |
| R-GCN | ESWC 2018 | Relation-specific graph conv. encoder | `tkipf/relational-gcn`, `MichSchli/RelationPrediction` |
| CapsE | NAACL 2019 | Capsule network with dynamic routing | `daiquocnguyen/CapsE` |
| Attention-based | ACL 2019 | Graph attention encoder + ConvKB decoder | `deepakn97/relationPrediction` |
| InteractE | AAAI 2020 | Circular convolution + feature permutation | `malllabiisc/InteractE` |
| ConMask | AAAI 2018 | Fully convolutional NN over entity text | — |

Sources: [README.md:36-241]()

---

## Code Repository Map

The diagram below maps each model to its authoritative external code repository, bridging model names to repository identifiers that appear in the README.

**Model-to-repository mapping:**

```mermaid
graph LR
    subgraph "Paper Models"
        NTN["NTN"]
        KG2E["KG2E"]
        ProjE["ProjE"]
        ConvE["ConvE"]
        ConvKB["ConvKB"]
        RGCN["R-GCN"]
        CapsE["CapsE"]
        AttE["Attention-based"]
        InteractE["InteractE"]
    end

    subgraph "Code Repositories"
        R1["bxshi/ProjE"]
        R2["TimDettmers/ConvE"]
        R3["daiquocnguyen/ConvKB"]
        R4["tkipf/relational-gcn"]
        R5["MichSchli/RelationPrediction"]
        R6["daiquocnguyen/CapsE"]
        R7["deepakn97/relationPrediction"]
        R8["malllabiisc/InteractE"]
        R9["cikm15_he_code.zip (NLPR)"]
    end

    ProjE --> R1
    ConvE --> R2
    ConvKB --> R3
    RGCN --> R4
    RGCN --> R5
    CapsE --> R6
    AttE --> R7
    InteractE --> R8
    KG2E --> R9
    NTN -.->|"no code linked"| NTN
```

Sources: [README.md:61-63](), [README.md:133-134](), [README.md:165-167](), [README.md:177-178](), [README.md:181-182](), [README.md:213-215](), [README.md:225-226](), [README.md:233-234]()

---

## NTN — Neural Tensor Network

**Paper:** *Reasoning With Neural Tensor Networks for Knowledge Base Completion*
Socher et al., NIPS 2013. [README.md:36-38]()

NTN was one of the earliest neural models applied to knowledge base completion. Its scoring function allows entity vectors to interact through a bilinear tensor:

```
f(h, r, t) = u_r^T · tanh(h^T W_r t + V_r [h; t] + b_r)
```

Where `W_r` is a relation-specific 3rd-order tensor, `V_r` is a standard weight matrix, and `u_r` is a relation-specific output vector. This makes NTN the most expressive model of its era, but also computationally expensive and difficult to scale to large knowledge graphs.

> "NTN is a neural network which allows mediated interaction of entity vectors via a tensor. NTN might be the most expressive model to date, but it is not sufficiently simple and efficient to handle large-scale KGs."

No code repository is linked in the README for NTN directly.

Sources: [README.md:36-38]()

---

## KG2E — Gaussian Embedding

**Paper:** *Learning to Represent Knowledge Graphs with Gaussian Embedding*
He et al., CIKM 2015. [README.md:61-63]()

KG2E departs from the point-vector embedding paradigm by representing each entity and relation as a **Gaussian distribution** `N(μ_e, Σ_e)`, where:

- `μ_e` is the mean vector, encoding the entity's position in embedding space.
- `Σ_e` is a covariance matrix (typically diagonal), encoding the entity's **uncertainty** or semantic breadth.

This allows entities that appear in many contexts to have higher covariance (less certainty), while specific entities have tighter distributions. Two scoring functions are used:

| Scoring Function | Description |
|---|---|
| **KL divergence** | Measures asymmetric divergence between predicted and actual distributions |
| **Expected Likelihood (EL)** | Computes likelihood under the model's distributional assumptions |

> "Different entities and relations may contain different certainties, which represent the confidence for indicating the semantic when scoring a triple."

Code is provided as an external zip file linked from the NLPR lab page.

Sources: [README.md:61-63]()

---

## ProjE — Embedding Projection

**Paper:** *ProjE: Embedding Projection for Knowledge Graph Completion*
Shi and Weninger, AAAI 2017. [README.md:133-135]()

ProjE frames KGC as a **ranking problem** rather than a classification problem. Given known parts of a triple (entity + relation), it projects candidate entities onto a combined embedding to produce a ranking over all entities.

The model uses a **shared-variable neural network** with two key operators:

- **Combination operator**: merges the known entity and relation embeddings.
- **Projection operator**: maps the combined embedding into the entity candidate space.

ProjE is described as a simplified version of NTN, retaining the neural interaction structure while being more computationally tractable. It optimizes a list-wise ranking loss over all candidate entities simultaneously rather than scoring each triple independently.

**Code:** `bxshi/ProjE`

Sources: [README.md:133-135]()

---

## Convolutional Models

This group of models all use convolutional neural network layers to score triples, but differ significantly in how they apply convolution.

### ConvE — 2D Convolutional Embeddings

**Paper:** *Convolutional 2D Knowledge Graph Embeddings*
Dettmers et al., AAAI 2018. [README.md:165-167]()

ConvE is the foundational convolutional KGE model. Its key innovation is **2D reshaping**: entity and relation embeddings are reshaped into 2D matrices and stacked before convolution is applied.

**Architecture:**

```mermaid
graph LR
    h["h (entity embedding)"]
    r["r (relation embedding)"]
    reshape["Reshape to 2D\n(w x d/w matrices)"]
    stack["Stack and concat"]
    conv2d["Conv2D\n(multiple filters)"]
    flatten["Flatten + Dense"]
    score["Score vs. all entities\n(1-N scoring trick)"]

    h --> reshape
    r --> reshape
    reshape --> stack
    stack --> conv2d
    conv2d --> flatten
    flatten --> score
```

The 1-N scoring trick evaluates a single `(h, r, ?)` query against all candidate tail entities in one forward pass, which significantly speeds up both training and evaluation.

ConvE uses **batch normalization** and **dropout** at multiple points and was the first convolutional KGE model to report state-of-the-art results across multiple established datasets.

**Code:** `TimDettmers/ConvE`

Sources: [README.md:165-167]()

---

### ConvKB — 1D Convolutional Embeddings

**Paper:** *A Novel Embedding Model for Knowledge Base Completion Based on Convolutional Neural Network*
Nguyen et al., NAACL-HLT 2018. [README.md:177-179]()

ConvKB differs from ConvE in that it operates on **columns** of the triple embedding matrix rather than 2D patches. The triple `(h, r, t)` is represented as a matrix where each column is the element-wise concatenation of `h`, `r`, and `t` at each dimension.

Convolution is then applied across **all positions simultaneously**, capturing global relationships at each embedding dimension. The intuition is that this generalizes the translational property of TransE: if `h + r ≈ t`, then `(h_i, r_i, t_i)` should be a consistent feature at every dimension `i`.

Key characteristics:
- Uses multiple convolutional filters, each producing a scalar per filter.
- Concatenates filter outputs and applies a dense layer for final scoring.
- Evaluated on **WN18RR** and **FB15K-237**, which are filtered variants with test leakage removed.

**Code:** `daiquocnguyen/ConvKB`

Sources: [README.md:177-179]()

---

### CapsE — Capsule Network Embeddings

**Paper:** *A Capsule Network-based Embedding Model for Knowledge Graph Completion and Search Personalization*
Nguyen et al., NAACL 2019. [README.md:225-227]()

CapsE extends ConvKB by replacing the final dense layer with a **capsule network**. Each capsule in the output layer is hypothesized to capture a different variant of a relation-specific attribute of the entity pair.

The **length of the output capsule vector** serves as the plausibility score of a triple, rather than a scalar dot product.

Dynamic routing is used between the primary capsule layer (derived from convolution) and the output capsule layer, allowing the model to learn which lower-level features combine into higher-level relational attributes.

**Code:** `daiquocnguyen/CapsE`

Sources: [README.md:225-227]()

---

### InteractE — Improving Convolution via Feature Interactions

**Paper:** *InteractE: Improving Convolution-based Knowledge Graph*
Vashishth et al., AAAI 2020. [README.md:233-235]()

InteractE identifies a key limitation of ConvE: the number of interactions between entity and relation features is constrained by the fixed 2D reshaping. InteractE introduces three techniques to increase feature interactions:

| Technique | Description |
|---|---|
| **Feature permutation** | Multiple permutations of entity and relation features are generated to create diverse input views |
| **Checkered reshaping** | A novel feature reshaping that interleaves entity and relation features rather than simply concatenating them |
| **Circular convolution** | Convolution is applied in a circular (wrap-around) manner, so features at the borders also interact |

The result is a higher density of cross-feature interactions within each convolutional operation compared to ConvE.

**Code:** `malllabiisc/InteractE`

Sources: [README.md:233-235]()

---

### ConvE vs. ConvKB vs. CapsE vs. InteractE Comparison

```mermaid
graph TD
    subgraph "Input Representation"
        A1["ConvE: Stack h_2d and r_2d\n(2D reshaping)"]
        A2["ConvKB: Column-wise\n(h_i, r_i, t_i) per dim"]
        A3["CapsE: Same as ConvKB"]
        A4["InteractE: Checkered interleave\n(h, r permuted)"]
    end

    subgraph "Convolution Type"
        B1["ConvE: conv2d\n(2D patches)"]
        B2["ConvKB: conv1d\n(global across dims)"]
        B3["CapsE: conv1d\n(same as ConvKB)"]
        B4["InteractE: circular conv2d\n(wrap-around)"]
    end

    subgraph "Output / Scoring"
        C1["ConvE: Dense -> dot all entities\n1-N scoring"]
        C2["ConvKB: Dense -> scalar"]
        C3["CapsE: Capsule routing\n-> capsule length"]
        C4["InteractE: Dense -> dot all entities\n1-N scoring"]
    end

    A1 --> B1 --> C1
    A2 --> B2 --> C2
    A3 --> B3 --> C3
    A4 --> B4 --> C4
```

Sources: [README.md:165-167](), [README.md:177-179](), [README.md:225-227](), [README.md:233-235]()

---

## R-GCN — Relational Graph Convolutional Networks

**Paper:** *Modeling Relational Data with Graph Convolutional Networks*
Schlichtkrull et al., ESWC 2018. [README.md:181-183]()

R-GCN adapts Graph Convolutional Networks (GCNs) to handle the **multi-relational** setting of knowledge graphs. Standard GCNs perform message passing between neighbors without distinguishing relation types; R-GCN introduces **relation-specific transformations** in the message passing step:

```
h_i^(l+1) = σ( Σ_r Σ_{j∈N_r(i)} (1/c_{i,r}) W_r^(l) h_j^(l) + W_0^(l) h_i^(l) )
```

Where `N_r(i)` is the set of neighbors of entity `i` under relation `r`, `W_r^(l)` is the relation-specific weight matrix at layer `l`, and `c_{i,r}` is a normalization constant.

R-GCN operates as an **encoder** that produces entity representations from the graph structure. These representations are then fed into a decoder (such as DistMult or ComplEx) for link prediction, forming a full **encoder-decoder** architecture.

R-GCN supports two tasks:
- **Link prediction**: encoder produces entity embeddings, decoder scores triples.
- **Entity classification**: encoder produces entity embeddings, dense softmax classifier assigns types.

**Code:**
- Encoder/decoder framework: `tkipf/relational-gcn`
- Relation prediction extension: `MichSchli/RelationPrediction`

Sources: [README.md:181-183]()

---

## Attention-Based Graph Embedding

**Paper:** *Learning Attention-based Embeddings for Relation Prediction in Knowledge Graphs*
Nathani et al., ACL 2019. [README.md:213-215]()

This model combines a **graph attention encoder** with a **ConvKB decoder** in an explicit encoder-decoder architecture. The encoder uses a generalized graph attention model (GAT variant) that attends over both entity neighbors and the relations connecting them, producing entity embeddings that incorporate neighborhood context.

The decoder is ConvKB, applied to the attention-weighted embeddings for final triple scoring.

Key design point: the attention weights are computed per neighbor, per relation type, and are used to weight the contribution of each neighbor entity to the current entity's representation.

**Code:** `deepakn97/relationPrediction`

Sources: [README.md:213-215]()

---

## ConMask — Open-World Convolutional Model

**Paper:** *Open-World Knowledge Graph Completion*
Shi and Weninger, AAAI 2018. [README.md:153-155]()

ConMask targets the **open-world** setting where entities unseen during training must be handled. It uses three components:

1. **Relationship-dependent content masking**: given a relation, the model selects the relevant portions of an entity's textual description.
2. **Fully convolutional neural networks**: applied to the masked text to produce relation-conditioned entity embeddings.
3. **Semantic averaging**: aggregates word-level representations into a single entity embedding.

No code repository is linked in the README for ConMask.

Sources: [README.md:153-155]()

---

## Architectural Feature Summary

The table below maps each model to the specific neural architecture component that defines it.

| Model | Defining Component | Evaluation Datasets |
|---|---|---|
| NTN | Bilinear tensor `W_r` + MLP | FB15k, WordNet |
| KG2E | Gaussian `N(μ, Σ)`; KL / EL score | FB15k, WN18 |
| ProjE | Combination op + projection op | FB15k |
| ConvE | `conv2d` over stacked 2D embeddings | FB15k, WN18, FB15k-237, WN18RR |
| ConvKB | `conv1d` over column-wise `(h, r, t)` | WN18RR, FB15K-237 |
| R-GCN | Relation-specific GCN message passing | FB15k, WN18 |
| CapsE | Primary capsules → dynamic routing → output capsule length | WN18RR, FB15K-237 |
| Attention-based | GAT encoder + ConvKB decoder | FB15k-237, WN18RR |
| InteractE | Checkered reshape + circular `conv2d` + permutation | FB15k-237, WN18RR |
| ConMask | Relation-conditioned masking + fully conv NN | Open-world FB, DBpedia |

Sources: [README.md:36-241]()

---

## Relationship to Other Model Families

Neural and convolutional models complement rather than replace translation-based and factorization-based methods. Several of the models here are explicitly described in terms of their relationship to those families:

- **ProjE** is described as a simplified NTN; the projection operator generalizes the bilinear scoring of NTN.
- **ConvKB** is described as generalizing the translational characteristic of **TransE** via global convolution over same-dimension entries.
- **R-GCN** is a pure encoder and requires a factorization-based decoder (DistMult, ComplEx) to complete the pipeline.
- **Attention-based** uses **ConvKB** directly as its decoder.

For the factorization decoders used with R-GCN, see [Bilinear and Tensor Factorization Models](#2.2). For the translation-based models that ConvKB generalizes, see [Translation-Based Models](#2.1).

Sources: [README.md:133-135](), [README.md:177-179](), [README.md:181-183](), [README.md:213-215]()

---

# Page: Path and Graph-Based Models

# Path and Graph-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



## Purpose and Scope

This page documents KGE models that go beyond individual triples to incorporate **multi-hop relational paths** and **graph-level structural context**. The models covered here — PTransE, RTransE, GAKE, and RSN — explicitly reason over paths between entities or use the surrounding graph topology as additional signal during embedding training.

For triple-only translation models (TransE, TransH, TransR, etc.), see [Translation-Based Models](#2.1). For neural architectures that use graph convolution without explicit path enumeration (e.g., R-GCN), see [Neural Network and Convolutional Models](#2.3).

---

## Why Path-Based Modeling Matters

Standard KGE models score each triple `(h, r, t)` in isolation. This means two facts like `(Barack Obama, bornIn, Hawaii)` and `(Hawaii, locatedIn, USA)` are learned independently, with no mechanism to infer `(Barack Obama, nationality, USA)`.

Path-based models address this by treating sequences of relations connecting two entities as additional evidence. If a path `h →r₁→ e₁ →r₂→ t` exists in the graph, it carries compositional semantic content that can supplement or reinforce direct triples.

The key challenges these models solve are:

| Challenge | Description |
|---|---|
| **Reliability assessment** | Not all paths are equally informative; longer or less-frequent paths may be noisy |
| **Path composition** | How to combine multiple relation vectors into a single path representation |
| **Scalability** | Path enumeration in large graphs can be computationally expensive |
| **Graph-level context** | Neighbor structure and edge context beyond linear paths |

---

## Model Overview

| Model | Venue | Core Mechanism | Code |
|---|---|---|---|
| **PTransE** | EMNLP 2015 | Path reliability-weighted translations | [KB2E](https://github.com/thunlp/KB2E) |
| **RTransE** | EMNLP 2015 | Additive composition of translation vectors | No public repo |
| **GAKE** | COLING 2016 | Graph context (neighbor/path/edge) with attention | [JuneFeng/GAKE](https://github.com/JuneFeng/GAKE) |
| **RSN** | ICML 2019 | RNN + residual learning over relational sequences | [nju-websoft/RSN](https://github.com/nju-websoft/RSN) |

Sources: [README.md:69-76](), [README.md:116-119](), [README.md:217-220]()

---

## Model Architecture Comparison

**Diagram: Path Encoding Strategies**

```mermaid
graph TD
    subgraph "PTransE"
        P1["Triple (h,r,t)"] --> P2["Enumerate paths h→...→t"]
        P2 --> P3["Score path reliability\n(path confidence)"]
        P3 --> P4["Compose: ADD / MUL / RNN"]
        P4 --> P5["Joint training with\ndirect triple score"]
    end
    subgraph "RTransE"
        R1["Triple (h,r,t)"] --> R2["Find relation chains\nr1 ∘ r2 ∘ ... ∘ rL"]
        R2 --> R3["Compose via vector addition\nr_path = r1+r2+...+rL"]
        R3 --> R4["Score composed path\nas translation"]
    end
    subgraph "GAKE"
        G1["Entity e"] --> G2["Neighbor context\nN(e)"]
        G1 --> G3["Path context\nP(e)"]
        G1 --> G4["Edge context\nE(e)"]
        G2 --> G5["Attention-weighted\nrepresentation"]
        G3 --> G5
        G4 --> G5
    end
    subgraph "RSN"
        S1["Random walk sequence\nh,r1,e1,r2,e2,...,t"] --> S2["Recurrent network\n(GRU/LSTM)"]
        S2 --> S3["Residual connection\nfor entity shortcut"]
        S3 --> S4["Predict next\nentity or relation"]
    end
```

Sources: [README.md:69-76](), [README.md:116-119](), [README.md:217-220]()

---

## PTransE — Modeling Relation Paths

**Paper:** *Modeling Relation Paths for Representation Learning of Knowledge Bases*
**Authors:** Yankai Lin, Zhiyuan Liu, Huanbo Luan, Maosong Sun, Siwei Rao, Song Liu
**Venue:** EMNLP 2015
**Code:** KB2E — `https://github.com/thunlp/KB2E`
**BibTeX key:** `lin2015modeling` ([krl.bib:129-134]())

### Core Idea

PTransE treats relation paths between two entities as additional translational evidence. A **path** `p = (r₁, r₂, ..., rL)` connecting `h` to `t` via intermediate entities is treated as a composed relation vector, alongside the direct relation `r`.

The model must solve two sub-problems:
1. **Path representation** — how to compose a sequence of relation vectors into a single path vector `p(e₁, e₂, ..., eL)`
2. **Path reliability** — how to weight a path's contribution based on how frequently it co-occurs with valid triples

### Path Composition Operations

PTransE proposes three composition operations, each producing a path vector from individual relation vectors:

| Operation | Formula | Notes |
|---|---|---|
| **ADD** | `p = r₁ + r₂ + ... + rL` | Simple, fast |
| **MUL** | `p = r₁ ⊙ r₂ ⊙ ... ⊙ rL` | Element-wise product |
| **RNN** | `p = RNN(r₁, r₂, ..., rL)` | Captures order; highest accuracy |

### Path Reliability

PTransE assigns a reliability score to a path based on a ratio involving the number of entity pairs connected by the path that are also linked by a direct relation. Less frequent or less predictive paths receive lower weights during training, reducing noise from spurious multi-hop chains.

### Training Objective

PTransE augments the standard TransE margin-based loss with additional path-based scoring terms, training the entity and relation vectors jointly over both direct triples and path-derived pseudo-triples.

### Evaluation

PTransE is evaluated on **FB15k** for both:
- **Knowledge base completion** (link prediction): Mean Rank (MR), Hits@10
- **Relation extraction** (RE)

The paper reports substantial improvements over TransE, particularly on many-to-many relations where indirect evidence is abundant.

Sources: [README.md:69-72](), [krl.bib:129-134]()

---

## RTransE — Composing Relationships with Translations

**Paper:** *Composing Relationships with Translations*
**Authors:** Alberto García-Durán, Antoine Bordes, Nicolas Usunier
**Venue:** EMNLP 2015
**BibTeX key:** `GarcaDurn2015ComposingRW` ([krl.bib:136-141]())

### Core Idea

RTransE explicitly models the **composition** of two or more relations via the addition of their translation vectors. If relation `r₃` is the composition of `r₁` followed by `r₂`, then `r₁ + r₂ ≈ r₃` in the embedding space.

This is a simpler, more focused formulation compared to PTransE: no path reliability weighting, no RNN composition — only vector addition.

### Evaluation Protocol

RTransE introduces an evaluation protocol specific to compositional reasoning: models are directly asked to answer questions about **compositions of relations**, e.g., given `(h, r₁, ?)` and `(?, r₂, t)`, can the model recover `t`? This tests whether learned embeddings encode composable structure.

### Relationship to PTransE

Both RTransE and PTransE appeared at EMNLP 2015 and address the same compositional gap in TransE. The distinction is:

- **RTransE** is simpler and focuses on evaluating compositional generalization directly
- **PTransE** adds path reliability scoring and multiple composition strategies; more engineering-heavy

Sources: [README.md:73-76](), [krl.bib:136-141]()

---

## GAKE — Graph Aware Knowledge Embedding

**Paper:** *Graph Aware Knowledge Embedding*
**Authors:** Jun Feng, Minlie Huang, Yang Yang, Xiaoyan Zhu
**Venue:** COLING 2016
**Code:** `https://github.com/JuneFeng/GAKE`
**BibTeX key:** `Feng2016GAKEGA` ([krl.bib:208-213]())

### Core Idea

GAKE treats the knowledge base as a **directed graph** rather than a bag of independent triples. It defines three types of graph context for each subject entity `s`:

| Context Type | Definition |
|---|---|
| **Neighbor context** | Entities directly connected to `s` via any relation |
| **Path context** | Entities reachable from `s` via multi-hop relational paths |
| **Edge context** | Relations incident on `s` |

Each context type provides a different signal: neighbor context captures local topology, path context provides distant relational information, and edge context captures what roles an entity plays across the graph.

### Attention Mechanism

GAKE uses an **attention mechanism** to weight the contribution of different graph context elements when constructing an entity's representation. This allows the model to learn which neighbors, paths, or edges are most representative for each entity, rather than treating all context uniformly.

This makes GAKE one of the earlier KGE works to incorporate attention — a design pattern later expanded in models like KGAT (see [Neural Network and Convolutional Models](#2.3)).

### Distinguishing Feature

Unlike PTransE and RTransE, which focus exclusively on paths between a specific `(h, t)` pair, GAKE considers the full local graph topology around each entity. A triple is scored using the graph-aware representations of both `h` and `t`.

Sources: [README.md:116-119](), [krl.bib:208-213]()

---

## RSN — Recurrent Skipping Networks

**Paper:** *Learning to Exploit Long-term Relational Dependencies in Knowledge Graphs*
**Authors:** Lingbing Guo, Zequn Sun, Wei Hu
**Venue:** ICML 2019
**Code:** `https://github.com/nju-websoft/RSN`
**Supplementary:** available at ICML 2019 proceedings

### Core Idea

RSN integrates **recurrent neural networks** (specifically with residual connections) into KGE to capture long-term sequential dependencies in the graph. Rather than treating paths as sets of relation vectors to compose, RSN models the entire entity-relation sequence generated by a **random walk** over the graph.

A random walk produces sequences of the form:
```
h, r₁, e₁, r₂, e₂, r₃, ..., rL, t
```

RSN processes this sequence through a recurrent network, learning to predict the next token (entity or relation) from the history.

### Residual Learning

The key architectural contribution is a **residual (skip) connection** that bypasses the recurrent layers and connects entity embeddings more directly. This combats the tendency of RNNs to forget long-range entity dependencies in long walks, allowing the model to leverage both the sequential relation structure (via the RNN path) and direct entity co-occurrence (via the shortcut path).

```mermaid
graph LR
    E0["h (entity embedding)"] --> RNN["Recurrent Layer\n(GRU/LSTM)"]
    R0["r1 (relation embedding)"] --> RNN
    RNN --> RNN2["Recurrent Layer"]
    E0 -->|"Residual skip"| RNN2
    RNN2 --> PRED["Next-token\nprediction"]
```

Sources: [README.md:217-220]()

### Tasks

RSN is evaluated on two tasks:
1. **Link prediction** — standard KGC evaluation on benchmark datasets
2. **Entity alignment** — matching equivalent entities across two different KGs (a cross-graph task not addressed by PTransE, RTransE, or GAKE)

This dual-task capability makes RSN distinctive among path-based models.

---

## Code Repository Map

**Diagram: Models, Code Repositories, and Key Code Artifacts**

```mermaid
graph TD
    PTransE["PTransE\n(Lin et al., EMNLP 2015)"] --> KB2E["github: thunlp/KB2E\n(shared with TransR, TransD)"]
    RTransE["RTransE\n(Garcia-Duran et al., EMNLP 2015)"] --> NOREP["No public repository\nlisted in README"]
    GAKE["GAKE\n(Feng et al., COLING 2016)"] --> GAKEREPO["github: JuneFeng/GAKE"]
    RSN["RSN\n(Guo et al., ICML 2019)"] --> RSNREPO["github: nju-websoft/RSN"]

    KB2E --> KB2E_DETAIL["Implements:\nTransE, TransH,\nTransR, PTransE"]
    GAKEREPO --> GAKE_DETAIL["Implements:\ngraph context extraction,\nattention weighting"]
    RSNREPO --> RSN_DETAIL["Implements:\nRSN encoder,\nresidual skip connections,\nlink prediction + entity alignment"]
```

Sources: [README.md:69-72](), [README.md:73-76](), [README.md:116-119](), [README.md:217-220]()

---

## Benchmarks and Evaluation

The models in this family use the following standard benchmarks:

| Dataset | Description | Used By |
|---|---|---|
| **FB15k** | Subset of Freebase; ~15,000 entities, ~1,345 relations | PTransE, RTransE |
| **WN18** | Subset of WordNet; ~41,000 entities, 18 relations | General baseline |
| **FB15k-237** | FB15k with inverse relations removed | Later works |
| **WN18RR** | WN18 with inverse relations removed | Later works |

Standard metrics reported across all models:

| Metric | Description |
|---|---|
| **MR** | Mean Rank of the correct entity among all candidates |
| **MRR** | Mean Reciprocal Rank |
| **Hits@N** | Fraction of correct answers ranked in the top N (N = 1, 3, 10) |

The "filtered" evaluation setting (removing other known-correct triples from the candidate pool before ranking) is standard and used by all models here.

Sources: [README.md:69-76](), [README.md:116-119](), [README.md:217-220]()

---

## Comparative Summary

```mermaid
graph LR
    subgraph "Input Signal"
        A["Direct triples\n(h, r, t)"]
        B["Multi-hop paths\nh→e1→...→t"]
        C["Full graph topology\n(neighbors, edges)"]
        D["Random walk sequences\nover KG"]
    end
    subgraph "Model"
        PT["PTransE"]
        RT["RTransE"]
        GK["GAKE"]
        RS["RSN"]
    end
    subgraph "Key Output"
        OPT["Path-reliability weighted\ntranslation training"]
        ORT["Compositional relation\nvector: r1+r2+...+rL"]
        OGK["Attention-weighted\ngraph-aware embeddings"]
        ORS["RNN hidden state +\nresidual entity embedding"]
    end

    A --> PT
    B --> PT
    PT --> OPT

    A --> RT
    B --> RT
    RT --> ORT

    A --> GK
    C --> GK
    GK --> OGK

    D --> RS
    RS --> ORS
```

Sources: [README.md:69-119](), [README.md:217-220]()

| Feature | PTransE | RTransE | GAKE | RSN |
|---|---|---|---|---|
| Multi-hop paths | ✓ | ✓ | ✓ | ✓ (via walks) |
| Path reliability scoring | ✓ | ✗ | ✗ | ✗ |
| Attention mechanism | ✗ | ✗ | ✓ | ✗ |
| Recurrent sequence model | Optional (RNN compose) | ✗ | ✗ | ✓ (core) |
| Neighbor context | ✗ | ✗ | ✓ | Implicit |
| Entity alignment task | ✗ | ✗ | ✗ | ✓ |
| Public code | ✓ (KB2E) | ✗ | ✓ | ✓ |

Sources: [README.md:69-76](), [README.md:116-119](), [README.md:217-220](), [krl.bib:129-141](), [krl.bib:208-213]()

---

# Page: Multi-Source Information Models

# Multi-Source Information Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



## Purpose and Scope

This page documents the subset of KGE models in KRLPapers that augment the graph triple structure `(h, r, t)` with additional external information sources: **entity text descriptions**, **images**, **type hierarchies**, and **entity attributes**. These models address a fundamental limitation of structure-only embedding methods — sparse or missing links cannot be compensated for using graph topology alone.

This page covers: DKRL, SSP, TEKE, ConMask, Accurate Text-Enhanced KGR (text), IKRL (images), TKRL, TransC, HAKE (type hierarchies), and KR-EAR (attributes).

For structure-only translation-based models (TransE, TransH, TransR, etc.), see [2.1](#2.1). For path and graph-context approaches, see [2.4](#2.4). For training improvement methods such as soft rule guidance (RUGE), see [2.6](#2.6).

---

## Motivation

Standard KGE models learn embeddings solely from the set of observed triples. This creates two practical problems:

1. **Sparsity**: Many entities appear in very few triples, so their embeddings are under-constrained.
2. **Zero-shot entities**: New or unseen entities have no triples at all, making embedding initialization impossible.

Multi-source models resolve this by encoding signals from *outside* the graph into the embedding space.

Sources: [README.md:120-122](), [README.md:141-143](), [README.md:104-106]()

---

## Model Taxonomy

**Multi-Source Information Model Taxonomy by External Signal Type**

```mermaid
graph TD
    ROOT["Multi-Source Information Models"]
    ROOT --> TEXT["Text Description Models"]
    ROOT --> IMAGE["Image Models"]
    ROOT --> TYPE["Type Hierarchy Models"]
    ROOT --> ATTR["Attribute Models"]

    TEXT --> DKRL["DKRL\n(AAAI 2016)\ngithub: thunlp/DKRL"]
    TEXT --> SSP["SSP\n(AAAI 2017)"]
    TEXT --> TEKE["TEKE\n(IJCAI 2016)"]
    TEXT --> ConMask["ConMask\n(AAAI 2018)"]
    TEXT --> AccText["Accurate Text-Enhanced KGR\n(NAACL-HLT 2018)"]

    IMAGE --> IKRL["IKRL\n(IJCAI 2017)\ngithub: xrb92/IKRL"]

    TYPE --> TKRL["TKRL\n(IJCAI 2016)\ngithub: thunlp/TKRL"]
    TYPE --> TransC["TransC\n(EMNLP 2018)\ngithub: davidlvxin/TransC"]
    TYPE --> HAKE["HAKE\n(AAAI 2020)\ngithub: MIRALab-USTC/KGE-HAKE"]

    ATTR --> KREAR["KR-EAR\n(IJCAI 2016)\ngithub: thunlp/KR-EAR"]
```

Sources: [README.md:96-143](), [README.md:169-171](), [README.md:193-195](), [README.md:237-240]()

---

## Summary Comparison Table

| Model | Venue | External Signal | Key Mechanism | Code |
|---|---|---|---|---|
| DKRL | AAAI 2016 | Text descriptions | Dual encoder (BOW + CNN) builds description-based entity embeddings | `thunlp/DKRL` |
| TEKE | IJCAI 2016 | Text corpus | Enriches KG neighbors using co-occurrence statistics from text | — |
| KR-EAR | IJCAI 2016 | Attributes | Separates KG relations into *attributes* and *relations*; encodes entity descriptions | `thunlp/KR-EAR` |
| TKRL | IJCAI 2016 | Type hierarchy | Projects entity embeddings through type-specific matrices derived from type tree | `thunlp/TKRL` |
| SSP | AAAI 2017 | Text descriptions | Semantic space projection aligns triple embeddings with a topic-model-derived semantic space | — |
| IKRL | IJCAI 2017 | Images | CNN encodes entity images; image-based and structure-based representations fused via attention | `xrb92/IKRL` |
| Accurate Text-Enhanced KGR | NAACL-HLT 2018 | Entity descriptions + relation mentions | Mutual attention between relation mentions and entity descriptions | — |
| ConMask | AAAI 2018 | Entity/relation text | Relationship-dependent content masking + FCN extracts relation-specific entity embeddings | — |
| TransC | EMNLP 2018 | Concept-instance hierarchy | Concepts → spheres, instances → vectors; sphere containment models `isA` transitivity | `davidlvxin/TransC` |
| HAKE | AAAI 2020 | Semantic hierarchies | Polar coordinate system: modulus encodes depth in hierarchy, phase encodes peer distinction | `MIRALab-USTC/KGE-HAKE` |

Sources: [README.md:96-143](), [README.md:153-171](), [README.md:193-195](), [README.md:237-240]()

---

## Text Description Models

### DKRL — Representation Learning of Knowledge Graphs with Entity Descriptions

**Paper**: Xie et al., AAAI 2016. **Code**: `thunlp/DKRL`

DKRL is the foundational text-augmented KGE model. It builds two types of entity representations:

- **Structure-based representation**: learned from triples, identical in spirit to TransE.
- **Description-based representation**: derived from free-text entity descriptions using either a Bag-of-Words (BOW) encoder or a Convolutional Neural Network (CNN) encoder.

Both representations are trained jointly. The training objectives include:
1. Structure-based loss (triple plausibility using structure vectors).
2. Description-based loss (triple plausibility using description vectors).
3. Cross-representation loss (alignment between the two representations for the same entity).

A notable property is that DKRL can produce embeddings for **zero-shot entities** — entities that appear in no training triples — by using their description alone. The description encoder generates a valid vector in the shared embedding space.

Sources: [README.md:120-122]()

---

### SSP — Semantic Space Projection for Knowledge Graph Embedding with Text Descriptions

**Paper**: Xiao et al., AAAI 2017.

SSP models the strong correlation between triples and their associated textual descriptions by performing embedding in a **semantic space** derived from topic modeling. Where DKRL treats description-based and structure-based embeddings as two parallel channels, SSP projects triple embeddings directly into a semantically coherent space informed by the text. This tighter coupling between the semantic space and the embedding space is the key distinction from DKRL.

Sources: [README.md:128-130]()

---

### TEKE — Text-Enhanced Representation Learning for Knowledge Graph

**Paper**: Wang and Li, IJCAI 2016.

TEKE does not use per-entity descriptions. Instead, it uses a **text corpus** to expand the semantic neighbourhood of KG entities. Entity and relation context vectors are derived from co-occurrence statistics in the text, and these context vectors augment the structural neighbourhood in the embedding. A key benefit is that TEKE gives each relation a distinct representation per head-tail entity pair, which improves performance on 1-N, N-1, and N-N relations.

Sources: [README.md:108-110]()

---

### Accurate Text-Enhanced KGR

**Paper**: An et al., NAACL-HLT 2018.

This model uses **mutual attention** between *relation mentions* (how a relation is expressed in text) and *entity descriptions*. The attention mechanism selects the parts of the entity description most relevant to the specific relation being modeled. This addresses the ambiguity problem: a single entity description is relevant in different ways for different relations.

Sources: [README.md:169-171]()

---

### ConMask — Open-World Knowledge Graph Completion

**Paper**: Shi and Weninger, AAAI 2018.

ConMask is focused on the **open-world** scenario, where entities and relations not seen during training must be handled at inference time. It uses:

- **Relationship-dependent content masking**: the text of an entity or relation is filtered to select the portion relevant to the query relation before encoding.
- **Fully convolutional neural networks**: extract embeddings from the masked text.
- **Semantic averaging**: aggregates multiple text mentions into a single embedding.

ConMask does not require pre-learned entity-specific embedding vectors, making it applicable to entities with no prior triples.

Sources: [README.md:153-155]()

---

## Image Models

### IKRL — Image-embodied Knowledge Representation Learning

**Paper**: Xie et al., IJCAI 2017. **Code**: `xrb92/IKRL`

IKRL is the first model to incorporate visual information into KGE. For each entity, one or more images are available. IKRL produces:

- **Structure-based representation**: learned from triples (TransE-style).
- **Image-based representation**: a CNN encodes entity images. When multiple images exist per entity, an **attention mechanism** selects the most informative ones.

Both representation types interact during training. Image-based representations can substitute for structure-based ones in the triple scoring function, providing a signal even for entities with sparse triples. The attention over images is a notable design choice that prevents noisy images from polluting the entity vector.

Sources: [README.md:141-143]()

---

## Type Hierarchy Models

### TKRL — Representation Learning of Knowledge Graphs with Hierarchical Types

**Paper**: Xie et al., IJCAI 2016. **Code**: `thunlp/TKRL`

Entities in real-world KGs have **types** organized in a hierarchy (e.g., `Person` → `Athlete` → `BasketballPlayer`). TKRL proposes that an entity should have **multiple representations** depending on which type is contextually relevant.

TKRL constructs type-specific projection matrices using the type hierarchy. When scoring a triple `(h, r, t)`, the head and tail entity vectors are projected through type-specific matrices derived from the type tree path. The deeper the type in the hierarchy, the more specialized the projection. This is the first model to explicitly capture hierarchical type information for KRL.

Sources: [README.md:104-106]()

---

### TransC — Differentiating Concepts and Instances for Knowledge Graph Embedding

**Paper**: Lv et al., EMNLP 2018. **Code**: `davidlvxin/TransC`

TransC makes a structural distinction between **concepts** (abstract categories) and **instances** (concrete entities):

- **Concepts** are encoded as **spheres** in the embedding space (center + radius).
- **Instances** are encoded as **vectors** (points).

The sphere geometry models containment (`isA`) naturally: if an instance vector lies inside a concept sphere, the `isA` relation holds. Nested spheres model concept-subconcept hierarchies. This approach allows the transitivity of `isA` relations to be captured geometrically without additional constraints.

Sources: [README.md:193-195]()

---

### HAKE — Hierarchy-Aware Knowledge Graph Embeddings

**Paper**: Zhang et al., AAAI 2020. **Code**: `MIRALab-USTC/KGE-HAKE`

HAKE uses the **polar coordinate system** to encode semantic hierarchies:

- The **modulus component** captures hierarchy depth. Entities at the same semantic level share similar moduli; entities lower in the hierarchy have smaller moduli.
- The **phase component** captures distinctions between entities at the same level of the hierarchy. Entities at the same depth but in different semantic groups have different phases.

This two-component design allows HAKE to model both *vertical* (parent-child) and *horizontal* (sibling) relationships in a hierarchy within a single embedding space, without requiring explicit type annotations.

Sources: [README.md:237-240]()

---

## Attribute Models

### KR-EAR — Knowledge Representation Learning with Entities, Attributes and Relations

**Paper**: Lin et al., IJCAI 2016. **Code**: `thunlp/KR-EAR`

Standard KGE models treat all edges in a KG as **relations** between two entities. KR-EAR observes that KG edges fall into two structurally distinct categories:

- **Attributes**: predicate-value pairs describing a property of a single entity (e.g., `birthDate`, `nationality`). Their values are not themselves entities.
- **Relations**: genuine links between two entity nodes.

KR-EAR uses separate model components for attributes and relations. The attribute component encodes entity descriptions (essentially the concatenation of attribute values as text). The relation component is similar to a standard translation-based model. The two components interact via a correlation term that ensures attribute representations and relational representations of the same entity are consistent.

Sources: [README.md:96-98]()

---

## Information Flow Architecture

The diagram below shows how external information is integrated into the KGE training pipeline across model families covered in this page.

**External Information Integration Patterns**

```mermaid
graph LR
    KGTriples["KG Triples\n(h, r, t)"] --> StructEmb["Structure-Based\nEmbedding\n(TransE-style)"]

    TextDesc["Entity Text\nDescriptions"] --> TextEnc["Text Encoder\n(BOW or CNN)"]
    TextEnc --> TextEmb["Text-Based\nEntity Embedding"]

    Images["Entity Images"] --> ImgEnc["Image Encoder\n(CNN + Attention)"]
    ImgEnc --> ImgEmb["Image-Based\nEntity Embedding"]

    TypeTree["Type Hierarchy\nTree"] --> TypeProj["Type Projection\nMatrix"]
    TypeProj --> TypeEmb["Type-Projected\nEntity Embedding"]

    AttrVals["Entity Attributes\n(predicate-value pairs)"] --> AttrComp["Attribute\nComponent"]
    AttrComp --> AttrEmb["Attribute\nEntity Embedding"]

    StructEmb --> Joint["Joint\nScoring &\nLoss"]
    TextEmb --> Joint
    ImgEmb --> Joint
    TypeEmb --> Joint
    AttrEmb --> Joint

    Joint --> FinalVec["Final Entity &\nRelation Vectors"]
```

Sources: [README.md:96-143](), [README.md:193-195](), [README.md:237-240]()

---

## Code Repository Map

The following diagram maps each model to its external code repository as cited in `README.md`.

**Model-to-Repository Mapping**

```mermaid
graph TD
    subgraph "thunlp Organization"
        DKRL_repo["thunlp/DKRL\n(DKRL model)"]
        TKRL_repo["thunlp/TKRL\n(TKRL model)"]
        KREAR_repo["thunlp/KR-EAR\n(KR-EAR model)"]
        OpenKE_repo["thunlp/OpenKE\n(base framework)"]
    end

    subgraph "Other Organizations"
        IKRL_repo["xrb92/IKRL\n(IKRL model)"]
        TransC_repo["davidlvxin/TransC\n(TransC model)"]
        HAKE_repo["MIRALab-USTC/KGE-HAKE\n(HAKE model)"]
    end

    DKRL["DKRL"] --> DKRL_repo
    TKRL["TKRL"] --> TKRL_repo
    KREAR["KR-EAR"] --> KREAR_repo
    IKRL["IKRL"] --> IKRL_repo
    TransC["TransC"] --> TransC_repo
    HAKE["HAKE"] --> HAKE_repo

    SSP["SSP\n(no code linked)"] -.-> OpenKE_repo
    TEKE["TEKE\n(no code linked)"] -.-> OpenKE_repo
```

Sources: [README.md:96-98](), [README.md:104-106](), [README.md:120-122](), [README.md:141-143](), [README.md:193-195](), [README.md:237-240]()

---

## Key Properties Comparison

| Model | Handles Zero-Shot Entities | Multiple Representations per Entity | External Encoder Type |
|---|---|---|---|
| DKRL | ✓ (via description encoder) | ✓ (structure + description) | BOW, CNN |
| SSP | ✗ | ✗ | Topic model projection |
| TEKE | ✗ | ✓ (per head-tail pair) | Text co-occurrence |
| IKRL | Partial (via images) | ✓ (structure + image) | CNN + attention |
| TKRL | ✗ | ✓ (per type context) | Type hierarchy matrix |
| KR-EAR | ✗ | ✓ (attribute + relational) | Text encoder (attributes) |
| TransC | ✗ | ✗ | None (geometric) |
| HAKE | ✗ | ✗ | None (geometric) |
| ConMask | ✓ (open-world) | ✗ | FCN on masked text |
| Accurate Text-Enhanced KGR | ✗ | ✓ (relation-conditioned) | Mutual attention |

Sources: [README.md:96-171](), [README.md:193-195](), [README.md:237-240]()

---

## BibTeX Keys

The following citation keys in `krl.bib` correspond to papers covered on this page.

| Model | BibTeX Key in `krl.bib` |
|---|---|
| DKRL | `Xie2016RepresentationLO` (second entry with that key) |
| TKRL | `Xie2016RepresentationLO` (first entry with that key) |
| KR-EAR | — (listed in README but not in the excerpt of `krl.bib`) |
| SSP | `xiao2017ssp` |
| IKRL | `Xie2017ImageembodiedKR` |

Note: `krl.bib` contains two entries using the key `Xie2016RepresentationLO` — one for TKRL (Hierarchical Types, IJCAI 2016) and one for DKRL (Entity Descriptions, AAAI 2016). See [krl.bib:194-220]() for the duplicate key entries. This is a known formatting issue in the file.

Sources: [krl.bib:194-260](), [README.md:104-122](), [README.md:128-143]()

---

# Page: Advanced Training and Constraint-Based Methods

# Advanced Training and Constraint-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



## Purpose and Scope

This page covers KGE approaches that improve the **training process** itself rather than proposing new scoring functions or model architectures. The methods documented here address three distinct failure modes in standard KGE training:

1. **Low-quality negative samples** — most randomly sampled negatives are trivially easy and provide weak learning signal.
2. **Ignoring available logical structure** — soft rules and entailment patterns in the KG are not exploited during training.
3. **Unconstrained embedding spaces** — embeddings are not regularized to reflect known logical properties of entities and relations.

For model architectures built on neural networks, see [2.3](#2.3). For factorization models whose mathematical properties are relevant to constraint design, see [2.2](#2.2). For multi-source methods that augment training with external text or type data, see [2.5](#2.5).

Sources: [README.md:149-191]()

---

## Background: The Standard KGE Training Loop

All KGE models follow a common training pattern: for each observed triple `(h, r, t)`, one or more *negative triples* are generated by corrupting either `h` or `t` with a random entity. The model is trained to score positive triples higher than negative ones via a margin-based or cross-entropy loss.

This approach has well-known weaknesses:

- Randomly corrupted triples are often semantically distant and non-informative (the **easy negative problem**).
- Known logical rules (e.g., symmetry, transitivity, entailment) are not directly injected into the objective.
- Embedding vectors are unconstrained, so they may not satisfy logical properties implied by the relation structure.

**Standard training loop (simplified):**

```
For each epoch:
  For each positive triple (h, r, t):
    Sample negative triple (h', r, t') by random corruption
    Update model: score(h,r,t) >> score(h',r,t')
```

Sources: [README.md:40-55](), [README.md:149-175]()

---

## Methods Overview

**Training method taxonomy diagram:**

```mermaid
graph TD
    ROOT["KGE Training Improvement Methods"]
    ROOT --> ADV["Adversarial Negative Sampling"]
    ROOT --> RULE["Rule-Guided Training"]
    ROOT --> CONSTR["Embedding Constraints"]
    ROOT --> LOGIC["First-Order Logic Embeddings"]
    ROOT --> SPARSE["Sparse Attention / Concept Sharing"]

    ADV --> KBGAN["KBGAN\n(Cai & Wang, NAACL 2018)\ncai2017kbgan"]
    RULE --> RUGE["RUGE\n(Guo et al., AAAI 2018)\nguo2018:RUGE"]
    CONSTR --> NNE["ComplEx-NNE-AER\n(Ding et al., ACL 2018)"]
    LOGIC --> ProPPR["ProPPR\n(Wang & Cohen, IJCAI 2016)\nWang2016LearningFL"]
    SPARSE --> ITransF["ITransF\n(Xie et al., ACL 2017)"]
```

Sources: [README.md:124-127](), [README.md:145-148](), [README.md:149-152](), [README.md:173-176](), [README.md:189-192](), [krl.bib:222-227](), [krl.bib:275-280](), [krl.bib:282-287]()

---

## KBGAN — Adversarial Negative Sampling

**Paper:** *KBGAN: Adversarial Learning for Knowledge Graph Embeddings*, Cai & Wang, NAACL-HLT 2018.
**Code:** `github.com/cai-lw/KBGAN`
**BibTeX key:** `cai2017kbgan`

### Problem Addressed

Random negative sampling produces triples that are semantically obvious (e.g., replacing the tail entity of `(Paris, capitalOf, France)` with a random entity rarely produces a plausible negative). The model learns quickly on these but stops improving.

### Mechanism

KBGAN introduces a **generator-discriminator** framework adapted from GANs:

- The **generator** is a pre-trained KGE model whose task is to produce *plausible* negative triples that are hard to distinguish from positives.
- The **discriminator** is the KGE model being trained; it learns to correctly score positives above the hard negatives produced by the generator.

The generator is rewarded for producing negatives that fool the discriminator. The discriminator is trained with these harder negatives, improving its accuracy.

**Key property:** KBGAN is model-agnostic. The generator and discriminator can be any KGE models (e.g., TransE as generator, DistMult as discriminator).

**KBGAN training loop diagram:**

```mermaid
sequenceDiagram
    participant KG as "Knowledge Graph"
    participant GEN as "Generator (KGE model G)"
    participant DISC as "Discriminator (KGE model D)"

    KG->>GEN: "Positive triple (h, r, t)"
    GEN->>GEN: "Score candidate negatives"
    GEN->>DISC: "Hard negative triple (h', r, t')"
    KG->>DISC: "Positive triple (h, r, t)"
    DISC->>DISC: "score(h,r,t) >> score(h',r,t')"
    DISC->>GEN: "Reward signal (how well negative fooled D)"
    GEN->>GEN: "Update to generate harder negatives"
```

Sources: [README.md:173-175](), [krl.bib:275-280]()

---

## RUGE — Iterative Guidance from Soft Rules

**Paper:** *Knowledge Graph Embedding with Iterative Guidance from Soft Rules*, Guo et al., AAAI 2018.
**Code:** `github.com/iieir-km/RUGE`
**BibTeX key:** `guo2018:RUGE`

### Problem Addressed

Standard KGE treats each triple independently and ignores logical rules that hold approximately (soft rules) in the KG — for example, `bornIn(x, y) → livesIn(x, y)` may hold for most entities but not all.

### Mechanism

RUGE operates in three data regimes simultaneously:

| Data Type | Description | Role in RUGE |
|---|---|---|
| **Labeled triples** | Observed facts in the KG | Direct supervision |
| **Unlabeled triples** | Potential facts not yet confirmed | Soft-labeled by rules |
| **Soft rules** | Probabilistic inference rules (e.g., mined by AMIE) | Guide labeling of unlabeled triples |

The training alternates between two steps:

1. **Soft labeling:** Use current embeddings and soft rules to assign confidence labels to unlabeled triples.
2. **Embedding update:** Re-train the KGE model on labeled and soft-labeled triples.

This is an **expectation-maximization-style** procedure. RUGE is described as the first work to model interactions between embedding learning and logical inference in a principled framework.

**RUGE iteration diagram:**

```mermaid
flowchart LR
    A["Labeled Triples\n(observed KG facts)"]
    B["Soft Rules\n(probabilistic, e.g. from AMIE)"]
    C["Unlabeled Triples\n(candidate facts)"]

    B --> D["Soft Labeling Step:\nAssign confidence scores\nto unlabeled triples"]
    C --> D
    A --> E["Embedding Update Step:\nTrain KGE model on\nlabeled + soft-labeled triples"]
    D --> E
    E --> D
    E --> F["Final Embeddings"]
```

Sources: [README.md:149-151](), [krl.bib:282-287]()

---

## ComplEx-NNE-AER — Simple Embedding Constraints

**Paper:** *Improving Knowledge Graph Embedding Using Simple Constraints*, Ding et al., ACL 2018.
**Code:** `github.com/iieir-km/ComplEx-NNE_AER`

### Problem Addressed

KGE models typically place no constraints on the geometry of learned embeddings. Known logical properties of relations — such as entailment between relations — are not enforced.

### Mechanism

This work applies two constraint types to the **ComplEx** model (see [2.2](#2.2)):

#### 1. Non-Negativity Constraints (NNE)

Entity embedding values are constrained to be non-negative (i.e., components ≥ 0). This is analogous to non-negative matrix factorization and improves interpretability because each component corresponds to a non-negative "feature."

#### 2. Approximate Entailment Constraints (AER)

If relation `r1` entails relation `r2` (e.g., `fatherOf` entails `parentOf`), then the relation embedding for `r1` should be "close to" the embedding for `r2` in a way that respects the entailment direction. The constraint is *approximate* because entailment in real KGs is rarely perfect.

**Constraint summary table:**

| Constraint | Applied To | Logical Basis | Effect |
|---|---|---|---|
| NNE | Entity embeddings | Non-negativity | Interpretable, part-based representations |
| AER | Relation embeddings | Relation entailment | Encodes known relation hierarchy |

**Key finding:** These very simple constraints consistently improve link prediction performance across benchmark datasets without architectural changes.

**Constraint integration diagram:**

```mermaid
flowchart TD
    BASE["ComplEx base model\n(complex-valued embeddings)"]
    NNE["NNE constraint:\nentity embedding components >= 0"]
    AER["AER constraint:\nif r1 entails r2, embeddings reflect this"]
    LOSS["Combined training objective:\nComplEx loss + NNE penalty + AER penalty"]
    OUT["ComplEx-NNE-AER\n(github: iieir-km/ComplEx-NNE_AER)"]

    BASE --> LOSS
    NNE --> LOSS
    AER --> LOSS
    LOSS --> OUT
```

Sources: [README.md:189-191]()

---

## ProPPR — First-Order Logic Embeddings

**Paper:** *Learning First-Order Logic Embeddings via Matrix Factorization*, Wang & Cohen, IJCAI 2016.
**BibTeX key:** `Wang2016LearningFL`

### Problem Addressed

Probabilistic logic systems (e.g., Markov Logic Networks) reason with first-order logic formulas but struggle to scale to large KGs. Embedding methods scale well but typically ignore explicit logical structure. ProPPR bridges this gap.

### Mechanism

ProPPR is described as the first formal study to learn low-dimensional first-order logic embeddings from scratch. Key aspects:

- Scales formula embeddings based on **probabilistic logic reasoning** over large KGs.
- Uses **matrix factorization** as the underlying representation, making it compatible with existing KGE infrastructure.
- Formula embeddings capture logical rules directly in the embedding space rather than as post-hoc constraints.

Sources: [README.md:124-126](), [krl.bib:222-227]()

---

## ITransF — Sparse Attention and Concept Sharing

**Paper:** *An Interpretable Knowledge Transfer Model for Knowledge Base Completion*, Xie et al., ACL 2017.

### Problem Addressed

Relations in a KG are heterogeneous and often sparse — many relation types have few observed triples to learn from. Related relations may share underlying semantic concepts that could transfer statistical strength between them.

### Mechanism

ITransF introduces a **sparse attention mechanism** over a set of shared "concept" matrices:

- Rather than one projection matrix per relation (as in TransR), ITransF maintains a global pool of concept matrices.
- Each relation selects a sparse weighted combination of these concept matrices via learned attention weights.
- Sparsity encourages concept sharing: relations with few examples borrow statistical strength from conceptually similar relations.
- The attention vectors are interpretable: inspecting them reveals which concepts a relation relies on.

Sources: [README.md:145-147]()

---

## Comparison of Methods

| Method | Venue | Problem Addressed | Mechanism | Model-Agnostic | Code Available |
|---|---|---|---|---|---|
| **ProPPR** | IJCAI 2016 | Logic not in embeddings | Matrix factorization of FOL formulas | Partially | No |
| **ITransF** | ACL 2017 | Relation sparsity | Sparse attention over shared concept matrices | No (translation-based) | No |
| **RUGE** | AAAI 2018 | Ignoring soft rules | EM-style iterative rule guidance | Yes | Yes (`iieir-km/RUGE`) |
| **KBGAN** | NAACL 2018 | Easy negative samples | GAN-style generator-discriminator | Yes | Yes (`cai-lw/KBGAN`) |
| **ComplEx-NNE-AER** | ACL 2018 | Unconstrained embeddings | NNE + AER constraints on ComplEx | No (ComplEx only) | Yes (`iieir-km/ComplEx-NNE_AER`) |

Sources: [README.md:124-192](), [krl.bib:222-287]()

---

## How These Methods Fit into the Training Pipeline

The diagram below maps each method to the stage of the standard KGE training pipeline it modifies, using the repository's code artifact names.

```mermaid
flowchart TD
    KG["Input: Knowledge Graph\n(h, r, t triples)"]
    NEG["Negative Sampling"]
    SCORE["Score Function\n(model-specific)"]
    LOSS["Loss Computation"]
    UPDATE["Parameter Update"]

    KG --> NEG
    NEG --> SCORE
    KG --> SCORE
    SCORE --> LOSS
    LOSS --> UPDATE
    UPDATE --> SCORE

    KBGAN["KBGAN\ngithub: cai-lw/KBGAN\nReplaces random negative\nsampling with GAN generator"]
    RUGE["RUGE\ngithub: iieir-km/RUGE\nAugments training data\nwith soft-rule-labeled triples"]
    NNE_AER["ComplEx-NNE-AER\ngithub: iieir-km/ComplEx-NNE_AER\nAdds constraint penalties\nto loss function"]
    ProPPR_box["ProPPR\ncitation: Wang2016LearningFL\nEncodes FOL rules\nin score function"]
    ITransF_box["ITransF\nModifies score function\nwith sparse attention\nover concept matrices"]

    KBGAN -.-> NEG
    RUGE -.-> KG
    NNE_AER -.-> LOSS
    ProPPR_box -.-> SCORE
    ITransF_box -.-> SCORE
```

Sources: [README.md:124-192](), [krl.bib:222-287]()

---

## BibTeX Reference Keys

For citing these methods in LaTeX documents using [krl.bib](krl.bib):

| Method | BibTeX Key |
|---|---|
| ProPPR | `Wang2016LearningFL` |
| KBGAN | `cai2017kbgan` |
| RUGE | `guo2018:RUGE` |

ITransF and ComplEx-NNE-AER appear in [README.md:145-148]() and [README.md:189-191]() respectively, but do not have entries in the current [krl.bib]() file.

Sources: [krl.bib:222-227](), [krl.bib:275-287]()

---

# Page: OpenKE Toolkit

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

# Page: Survey Papers

# Survey Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [krl.bib](krl.bib)

</details>



This page documents the survey papers listed at the top of [README.md:8-21]() in the KRLPapers repository. These papers serve as entry points into the field of Knowledge Representation Learning (KRL) and Knowledge Graph Embedding (KGE), providing context for the model-specific papers documented in other sections. For details on specific model families, see the Model Taxonomy page (page 2).

---

## Overview

The repository lists four survey papers before the main journal and conference paper collection. Their BibTeX entries appear at the top of [krl.bib:1-37](). These surveys collectively span foundational representation learning theory (2013) through a systematic review of KGE approaches and applications (2017), making them useful prerequisite reading before engaging with the individual model papers.

---

## Survey Papers at a Glance

| # | Title | Authors | Venue | Year | BibTeX Key |
|---|-------|---------|-------|------|------------|
| 1 | Representation Learning: A Review and New Perspectives | Bengio, Courville, Vincent | TPAMI | 2013 | `Bengio2013RepresentationLA` |
| 2 | Knowledge Representation Learning: A Review *(In Chinese)* | Liu, Sun, Lin, Xie | 计算机研究与发展 | 2016 | `刘知远2016知识表示学习研究进展` |
| 3 | A Review of Relational Machine Learning for Knowledge Graphs | Nickel, Murphy, Tresp, Gabrilovich | Proceedings of the IEEE | 2016 | `Nickel2016ARO` |
| 4 | Knowledge Graph Embedding: A Survey of Approaches and Applications | Wang, Mao, Wang, Guo | TKDE | 2017 | `Wang2017KnowledgeGE` |

Sources: [README.md:8-21](), [krl.bib:1-37]()

---

## Individual Paper Summaries

### 1. Representation Learning: A Review and New Perspectives

**Citation key:** `Bengio2013RepresentationLA`  
**Authors:** Yoshua Bengio, Aaron C. Courville, Pascal Vincent  
**Venue:** IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI), vol. 35, pp. 1798–1828  
**Year:** 2013

This paper is the broadest in scope of the four. It reviews representation learning as a general problem in machine learning — covering unsupervised feature learning, deep architectures, probabilistic models, and manifold learning. It predates the KGE-specific literature and provides the theoretical grounding for why learned vector representations (embeddings) are useful.

**Relevance to the repository:** KGE models such as TransE, DistMult, and ComplEx all rely on the principle of mapping symbolic entities and relations into continuous embedding spaces. This survey explains the motivation and mechanics of that paradigm at a foundational level.

Sources: [README.md:10-11](), [krl.bib:2-9]()

---

### 2. Knowledge Representation Learning: A Review *(In Chinese)*

**Citation key:** `刘知远2016知识表示学习研究进展`  
**Authors:** Zhiyuan Liu (刘知远), Maosong Sun (孙茂松), Yankai Lin (林衍凯), Ruobing Xie (谢若冰)  
**Venue:** 计算机研究与发展 (Journal of Computer Research and Development), vol. 53, no. 2, pp. 247–261  
**Year:** 2016

This is the only non-English survey in the list. It provides a Chinese-language review of the KRL field, focusing on translation-based models and factorization-based approaches that were current as of 2016. Several of the authors (Liu, Lin, Xie) are also authors of primary papers in the repository (e.g., TransR, TKRL, DKRL).

**Relevance to the repository:** Acts as a structured Chinese-language companion to the model papers listed in the repository, many of which are from the same research group at Tsinghua University (THUNLP).

Sources: [README.md:13-14](), [krl.bib:11-19]()

---

### 3. A Review of Relational Machine Learning for Knowledge Graphs

**Citation key:** `Nickel2016ARO`  
**Authors:** Maximilian Nickel, Kevin Murphy, Volker Tresp, Evgeniy Gabrilovich  
**Venue:** Proceedings of the IEEE, vol. 104, pp. 11–33  
**Year:** 2016

This survey focuses specifically on statistical relational learning applied to knowledge graphs. It covers latent feature models (tensor factorization, matrix factorization), graph feature models (path-based methods), and Markov logic networks. Nickel is also the primary author of RESCAL, listed as the first journal/conference paper in the repository.

**Relevance to the repository:** This is the most technically precise of the four surveys with respect to KGE specifically. It frames the task as a statistical modeling problem and provides formal definitions of link prediction and entity classification — the same evaluation tasks described throughout the repository's model papers.

Sources: [README.md:16-17](), [krl.bib:21-28]()

---

### 4. Knowledge Graph Embedding: A Survey of Approaches and Applications

**Citation key:** `Wang2017KnowledgeGE`  
**Authors:** Quan Wang, Zhendong Mao, Bin Wang, Li Guo  
**Venue:** IEEE Transactions on Knowledge and Data Engineering (TKDE), vol. 29, pp. 2724–2743  
**Year:** 2017

This is the most recent and most directly applicable survey. It systematically categorizes KGE models into translation-based (TransE and variants), semantic matching (RESCAL, DistMult, ComplEx, HolE), and additional information-augmented approaches (text, type, visual). It also covers evaluation protocols and benchmark datasets such as FB15k, WN18, and FB15k-237.

**Relevance to the repository:** The taxonomy this survey uses closely mirrors the organization of the repository itself. It covers models that were published up to roughly 2017, meaning the majority of the repository's model papers fall within its scope.

Sources: [README.md:19-20](), [krl.bib:30-37]()

---

## Coverage Timeline

The diagram below shows which survey covers which period, relative to the model papers in the repository.

**Survey Coverage Timeline vs. Model Paper Publication Years**

```mermaid
gantt
    title "Survey and Model Paper Coverage by Year"
    dateFormat YYYY
    axisFormat %Y

    section "Surveys"
    "Bengio2013RepresentationLA (TPAMI 2013)" : 2013, 2014
    "Nickel2016ARO (IEEE 2016)"               : 2011, 2017
    "Liu et al. 2016 (Chinese)"               : 2011, 2017
    "Wang2017KnowledgeGE (TKDE 2017)"         : 2011, 2018

    section "Model Papers (range)"
    "SE, RESCAL"                              : 2011, 2012
    "NTN, TransE"                             : 2013, 2014
    "TransH, TransR, TransD, DistMult, PTransE" : 2014, 2016
    "ComplEx, HolE, DKRL, GAKE, TranSparse"  : 2016, 2017
    "ConvE, R-GCN, KBGAN, RUGE"              : 2018, 2019
    "RotatE, TuckER, CapsE, HAKE"            : 2019, 2021
```

Sources: [README.md:8-241](), [krl.bib:1-318]()

---

## Relationship Between Surveys and Repository Contents

The diagram below maps each survey's BibTeX key (as it appears in `krl.bib`) to the model families it covers, which correspond to the model taxonomy in the repository.

**Survey-to-Model-Family Coverage Map**

```mermaid
graph TD
    S1["Bengio2013RepresentationLA"] --> C1["General representation learning theory"]
    S1 --> C2["Distributed representations"]
    S1 --> C3["Deep architectures"]

    S2["Nickel2016ARO"] --> F1["Latent feature models (tensor factorization)"]
    S2 --> F2["Graph feature models (path-based)"]
    S2 --> F3["Markov logic networks"]
    S2 --> F4["Link prediction task framing"]

    S3["Liu2016Chinese"] --> T1["Translation-based: TransE, TransH, TransR, TransD"]
    S3 --> T2["Tensor factorization: RESCAL, DistMult"]
    S3 --> T3["Multi-source: DKRL, TKRL"]

    S4["Wang2017KnowledgeGE"] --> M1["Translation-based models"]
    S4 --> M2["Semantic matching models"]
    S4 --> M3["Text/type/image augmented models"]
    S4 --> M4["Evaluation: FB15k, WN18, FB15k-237"]
```

Sources: [README.md:8-21](), [krl.bib:1-37]()

---

## BibTeX Keys and File Locations

Each survey has a corresponding entry in `krl.bib`. The keys and their line ranges are:

| BibTeX Key | File Location |
|---|---|
| `Bengio2013RepresentationLA` | [krl.bib:2-9]() |
| `刘知远2016知识表示学习研究进展` | [krl.bib:11-19]() |
| `Nickel2016ARO` | [krl.bib:21-28]() |
| `Wang2017KnowledgeGE` | [krl.bib:30-37]() |

To cite any of these papers in a LaTeX document using the `krl.bib` file:

```latex
\bibliography{krl}
\cite{Bengio2013RepresentationLA}
\cite{Nickel2016ARO}
\cite{Wang2017KnowledgeGE}
```

Note that the Chinese-language survey uses a non-ASCII BibTeX key (`刘知远2016知识表示学习研究进展`). Verify that your LaTeX toolchain handles UTF-8 BibTeX keys before using it directly. For details on the full structure and usage of `krl.bib`, see the Bibliography File Reference page (page 5).

Sources: [krl.bib:1-37]()

---

# Page: Bibliography File Reference

# Bibliography File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [krl.bib](krl.bib)

</details>



This page documents the `krl.bib` BibTeX file in the KRLPapers repository: its structure, citation key conventions, entry type distribution, and how to use it in LaTeX documents. For descriptions of the papers themselves, see the model-family pages under [Model Taxonomy](#2). For the OpenKE toolkit, see [OpenKE Toolkit](#3).

---

## Purpose and Location

`krl.bib` is a self-contained BibTeX bibliography that mirrors the full paper list in `README.md`. It enables direct citation of KRL/KGE papers in LaTeX documents without manual transcription of metadata.

- **File:** `krl.bib`
- **Total entries:** 38 (including one duplicate key)
- **Entry types used:** `@article`, `@inproceedings`

---

## File Structure

The file is a flat sequence of BibTeX entries — no sections, no comments, no `@string` macros. Each entry is either a journal article (`@article`) or a conference paper (`@inproceedings`).

**Entry type distribution:**

| Type | Count | Typical venues |
|---|---|---|
| `@inproceedings` | 29 | NIPS, AAAI, ICML, ACL, IJCAI, EMNLP, COLING, NAACL, CIKM, ESWC, WSDM |
| `@article` | 9 | IEEE TPAMI, IEEE TKDE, IEEE Proceedings, JMLR, CoRR (arXiv), 计算机研究与发展 |

Sources: [krl.bib:1-318]()

---

## Citation Key Naming Conventions

Five distinct naming conventions are used across the file, reflecting different entry origins (manual authoring, auto-generation from DBLP, etc.).

**Citation key patterns in `krl.bib`:**

```mermaid
graph TD
    ROOT["Citation Key Styles in krl.bib"]

    ROOT --> UC["UpperCamelCase\nAuthorYearAbbreviation"]
    ROOT --> LC["lowerCamelCase\nauthorYearkeyword"]
    ROOT --> UNI["Unicode\n(Chinese characters)"]
    ROOT --> DBLP["DBLP Format\nDBLP:conf/venue/AuthorYear"]
    ROOT --> ACRO["acronym:year"]

    UC --> UC1["Bordes2013TranslatingEF"]
    UC --> UC2["Wang2017KnowledgeGE"]
    UC --> UC3["Ji2015KnowledgeGE"]
    UC --> UC4["Xie2016RepresentationLO"]
    UC --> UC5["Nguyen2016STransEAN"]

    LC --> LC1["nickel2011three"]
    LC --> LC2["lin2015learning"]
    LC --> LC3["xiao2016transg"]
    LC --> LC4["trouillon2016complex"]
    LC --> LC5["schlichtkrull2018modeling"]

    UNI --> UNI1["刘知远2016知识表示学习研究进展"]

    DBLP --> DBLP1["DBLP:conf/wsdm/ZhangPZBC19"]

    ACRO --> ACRO1["guo2018:RUGE"]
```

Sources: [krl.bib:1-318]()

The `UpperCamelCase` keys appear to be generated by semantic scholar or similar tools (they include a two-letter abbreviation suffix such as `EF`, `GE`, `LA`). The `lowerCamelCase` keys were likely authored by hand.

---

## Known Issues

**Duplicate citation key:** The key `Xie2016RepresentationLO` is assigned to two different papers:

| Line | Actual paper | Venue |
|---|---|---|
| [krl.bib:194-199]() | "Representation Learning of Knowledge Graphs with Hierarchical Types" (TKRL) | IJCAI 2016 |
| [krl.bib:215-220]() | "Representation Learning of Knowledge Graphs with Entity Descriptions" (DKRL) | AAAI 2016 |

Both papers share the same first author (Ruobing Xie) and year. BibTeX processors will typically use whichever entry they encounter last (or first, depending on the implementation), silently ignoring the other. When citing either paper, manually assign a unique key.

Sources: [krl.bib:194-199](), [krl.bib:215-220]()

---

## Complete Entry Reference

The table below maps every citation key to its model name, venue, and year, allowing cross-reference with the model taxonomy pages.

**Citation key → model/paper mapping:**

```mermaid
graph LR
    BIB["krl.bib entries"]

    BIB --> S["Survey Papers"]
    BIB --> TBM["Translation-Based Models"]
    BIB --> FBM["Factorization-Based Models"]
    BIB --> NNM["Neural Network Models"]
    BIB --> PBM["Path-Based Models"]
    BIB --> MSM["Multi-Source Models"]
    BIB --> ADV["Advanced Training"]

    S --> S1["Bengio2013RepresentationLA"]
    S --> S2["刘知远2016知识表示学习研究进展"]
    S --> S3["Nickel2016ARO"]
    S --> S4["Wang2017KnowledgeGE"]

    TBM --> T1["Bordes2013TranslatingEF\n(TransE)"]
    TBM --> T2["wang2014knowledge\n(TransH)"]
    TBM --> T3["lin2015learning\n(TransR/CTransR)"]
    TBM --> T4["Ji2015KnowledgeGE\n(TransD)"]
    TBM --> T5["Xiao2015TransAAA\n(TransA)"]
    TBM --> T6["xiao2016transg\n(TransG)"]
    TBM --> T7["ji2016knowledge\n(TranSparse)"]
    TBM --> T8["Nguyen2016STransEAN\n(STransE)"]

    FBM --> F1["nickel2011three\n(RESCAL)"]
    FBM --> F2["bordes2011learning\n(SE)"]
    FBM --> F3["jenatton2012latent\n(LFM)"]
    FBM --> F4["yang2015embedding\n(DistMult)"]
    FBM --> F5["trouillon2016complex\n(ComplEx)"]
    FBM --> F6["trouillon2017knowledge\n(ComplEx JMLR)"]
    FBM --> F7["nickel2016holographic\n(HolE)"]
    FBM --> F8["Liu2017AnalogicalIF\n(ANALOGY)"]
    FBM --> F9["Hayashi2017OnTE\n(HolE=ComplEx)"]

    NNM --> N1["socher2013reasoning\n(NTN)"]
    NNM --> N2["he2015learning\n(KG2E)"]
    NNM --> N3["shi2017proje\n(ProjE)"]
    NNM --> N4["schlichtkrull2018modeling\n(R-GCN)"]
    NNM --> N5["DBLP:conf/wsdm/ZhangPZBC19\n(RotatE-adjacent)"]

    PBM --> P1["lin2015modeling\n(PTransE)"]
    PBM --> P2["GarcaDurn2015ComposingRW\n(RTransE)"]
    PBM --> P3["Feng2016GAKEGA\n(GAKE)"]

    MSM --> M1["Xie2016RepresentationLO\n(DKRL or TKRL - duplicate key)"]
    MSM --> M2["Xie2017ImageembodiedKR\n(IKRL)"]
    MSM --> M3["xiao2017ssp\n(SSP)"]
    MSM --> M4["Zhu2017IterativeEA\n(Entity Alignment)"]
    MSM --> M5["Wang2016LearningFL\n(First-Order Logic)"]
    MSM --> M6["Xiao2016FromOP\n(Manifold/TransG)"]

    ADV --> A1["cai2017kbgan\n(KBGAN)"]
    ADV --> A2["guo2018:RUGE\n(RUGE)"]
```

Sources: [krl.bib:1-318]()

---

### Full Entry Table

| Citation Key | Model / Paper | Entry Type | Venue | Year |
|---|---|---|---|---|
| `Bengio2013RepresentationLA` | Representation Learning (survey) | `@article` | IEEE TPAMI | 2013 |
| `刘知远2016知识表示学习研究进展` | KRL progress survey (Chinese) | `@article` | 计算机研究与发展 | 2016 |
| `Nickel2016ARO` | Review of Relational ML for KGs | `@article` | Proceedings of IEEE | 2016 |
| `Wang2017KnowledgeGE` | KGE Survey | `@article` | IEEE TKDE | 2017 |
| `nickel2011three` | RESCAL | `@inproceedings` | ICML | 2011 |
| `bordes2011learning` | SE (Structured Embeddings) | `@inproceedings` | AAAI | 2011 |
| `jenatton2012latent` | LFM | `@inproceedings` | NIPS | 2012 |
| `socher2013reasoning` | NTN | `@inproceedings` | NIPS | 2013 |
| `Bordes2013TranslatingEF` | TransE | `@inproceedings` | NIPS | 2013 |
| `wang2014knowledge` | TransH | `@inproceedings` | AAAI | 2014 |
| `lin2015learning` | TransR / CTransR | `@inproceedings` | AAAI | 2015 |
| `Ji2015KnowledgeGE` | TransD | `@inproceedings` | ACL | 2015 |
| `Xiao2015TransAAA` | TransA | `@article` | CoRR | 2015 |
| `he2015learning` | KG2E | `@inproceedings` | CIKM | 2015 |
| `yang2015embedding` | DistMult | `@article` | — | 2015 |
| `lin2015modeling` | PTransE | `@article` | arXiv | 2015 |
| `GarcaDurn2015ComposingRW` | RTransE | `@inproceedings` | EMNLP | 2015 |
| `Xiao2016FromOP` | TransG (manifold) | `@inproceedings` | IJCAI | 2016 |
| `xiao2016transg` | TransG | `@inproceedings` | ACL | 2016 |
| `trouillon2016complex` | ComplEx | `@inproceedings` | ICML | 2016 |
| `trouillon2017knowledge` | ComplEx (journal) | `@article` | JMLR | 2017 |
| `nickel2016holographic` | HolE | `@inproceedings` | AAAI | 2016 |
| `ji2016knowledge` | TranSparse | `@inproceedings` | AAAI | 2016 |
| `Xie2016RepresentationLO` | TKRL *(see duplicate note)* | `@inproceedings` | IJCAI | 2016 |
| `Nguyen2016STransEAN` | STransE | `@inproceedings` | HLT-NAACL | 2016 |
| `Feng2016GAKEGA` | GAKE | `@inproceedings` | COLING | 2016 |
| `Xie2016RepresentationLO` | DKRL *(see duplicate note)* | `@inproceedings` | AAAI | 2016 |
| `Wang2016LearningFL` | First-Order Logic Embeddings | `@inproceedings` | IJCAI | 2016 |
| `xiao2017ssp` | SSP | `@inproceedings` | AAAI | 2017 |
| `shi2017proje` | ProjE | `@inproceedings` | AAAI | 2017 |
| `Liu2017AnalogicalIF` | ANALOGY | `@inproceedings` | ICML | 2017 |
| `Xie2017ImageembodiedKR` | IKRL | `@inproceedings` | IJCAI | 2017 |
| `Zhu2017IterativeEA` | Iterative Entity Alignment | `@inproceedings` | IJCAI | 2017 |
| `Hayashi2017OnTE` | HolE–ComplEx equivalence | `@inproceedings` | ACL | 2017 |
| `cai2017kbgan` | KBGAN | `@article` | arXiv | 2017 |
| `guo2018:RUGE` | RUGE | `@inproceedings` | AAAI | 2018 |
| `DBLP:conf/wsdm/ZhangPZBC19` | Interaction Embeddings | `@inproceedings` | WSDM | 2019 |
| `schlichtkrull2018modeling` | R-GCN | `@inproceedings` | ESWC | 2018 |

Sources: [krl.bib:1-318]()

---

## Temporal Coverage

| Year range | Entry count |
|---|---|
| 2011–2012 | 3 |
| 2013–2014 | 3 |
| 2015 | 8 |
| 2016 | 13 |
| 2017 | 8 |
| 2018–2019 | 3 |

Sources: [krl.bib:1-318]()

---

## Using the File in LaTeX

Place `krl.bib` in your project directory (or a path known to your BibTeX processor) and add the following to your `.tex` file:

```latex
\bibliography{krl}
\bibliographystyle{plain}   % or acl, aaai, neurips, etc.
```

Then cite entries using their keys:

```latex
% TransE
\cite{Bordes2013TranslatingEF}

% DistMult
\cite{yang2015embedding}

% RUGE
\cite{guo2018:RUGE}

% Chinese-language survey (key contains Unicode)
\cite{刘知远2016知识表示学习研究进展}
```

> **Note on the Unicode key:** Most modern BibTeX engines (Biber with biblatex) handle Unicode keys correctly. Classic BibTeX (`bibtex`) may fail on the key `刘知远2016知识表示学习研究进展`. If you encounter errors, rename the key to an ASCII equivalent such as `liu2016krl` in a local copy of the file.

> **Note on the duplicate key** `Xie2016RepresentationLO`: assign distinct local keys (e.g., `Xie2016TKRL` and `Xie2016DKRL`) when citing both papers in the same document.

Sources: [krl.bib:11-18](), [krl.bib:194-220]()

---

## Fields Present Per Entry

Not all fields are consistently present. The table below summarizes field availability:

| BibTeX field | Present in `@article` | Present in `@inproceedings` | Notes |
|---|---|---|---|
| `title` | ✓ | ✓ | Always present |
| `author` | ✓ | ✓ | Always present |
| `year` | ✓ | ✓ | Always present |
| `journal` | ✓ | — | e.g., `IEEE Transactions on Pattern Analysis and Machine Intelligence` |
| `booktitle` | — | ✓ | e.g., `NIPS`, `AAAI` |
| `volume` | sometimes | sometimes | Present in about half of entries |
| `pages` | sometimes | sometimes | Absent in several entries |
| `number` | rarely | rarely | e.g., `trouillon2017knowledge` [krl.bib:168-176]() |
| `organization` | — | rarely | e.g., `he2015learning` [krl.bib:114-121]() |
| `url` / `doi` | — | rarely | Only `DBLP:conf/wsdm/ZhangPZBC19` [krl.bib:289-308]() |
| `crossref` | — | rarely | Only `DBLP:conf/wsdm/ZhangPZBC19` [krl.bib:302]() |
| `biburl` / `bibsource` | — | rarely | Only `DBLP:conf/wsdm/ZhangPZBC19` [krl.bib:306-307]() |
| `timestamp` | — | rarely | Only `DBLP:conf/wsdm/ZhangPZBC19` [krl.bib:305]() |

Sources: [krl.bib:1-318]()