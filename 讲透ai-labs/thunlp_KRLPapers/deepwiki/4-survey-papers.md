<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KRLPapers · page 4 Survey Papers · fetched 2026-11-19 -->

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

