<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KRLPapers · page 1 Overview · fetched 2026-11-19 -->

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

