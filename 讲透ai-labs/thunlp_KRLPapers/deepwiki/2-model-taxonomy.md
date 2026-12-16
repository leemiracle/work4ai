<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KRLPapers · page 2 Model Taxonomy · fetched 2026-11-19 -->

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

