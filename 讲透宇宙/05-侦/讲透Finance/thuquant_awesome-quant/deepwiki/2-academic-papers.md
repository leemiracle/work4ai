<!-- source: DeepWiki mcp.deepwiki.com · repo thuquant/awesome-quant · page 2 Academic Papers · fetched 2026-11-12 -->

# Academic Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [papers.md](papers.md)

</details>



This page documents `papers.md`, the academic research collection within the awesome-quant repository. It covers the file's purpose, collaborative structure, top-level taxonomy, and contribution model. For detailed listings of individual papers within each category, see [Machine Learning in Finance](#2.1) and [Portfolio Management Research](#2.2).

---

## Purpose and Scope

`papers.md` [papers.md:1-4]() is a collaboratively maintained index of academic papers directly relevant to quantitative finance. Its stated goal is to collect recent research in the field, with an open invitation for community contributions via GitHub fork-and-PR.

The file is separate from the main `README.md` resource index. `README.md` [README.md:194-195]() links to `papers.md` under its `论文` (Papers) section, treating it as a standalone sub-document rather than embedding paper listings inline.

---

## File Structure

`papers.md` uses a two-level Markdown heading hierarchy to organize papers:

| Level | Markdown Syntax | Sections |
|---|---|---|
| Top category | `##` | `Machine Learning Related`, `Portfolio Management` |
| Sub-category | `###` | `Low Frequency Prediction`, `Reinforcement Learning`, `Natual Language Processing Related`, `High Frequency Trading` |

**Taxonomy diagram — `papers.md` section hierarchy:**

```mermaid
graph TD
    F["papers.md"]
    F --> ML["## Machine Learning Related"]
    F --> PM["## Portfolio Management"]

    ML --> INTRO["(survey paper, no sub-heading)"]
    ML --> LFP["### Low Frequency Prediction"]
    ML --> RL["### Reinforcement Learning"]
    ML --> NLP["### Natual Language Processing Related"]
    ML --> HFT["### High Frequency Trading"]

    LFP --> LFP1["8 papers"]
    RL --> RL1["4 papers"]
    NLP --> NLP1["5 papers"]
    HFT --> HFT1["7 papers"]
    PM --> PM1["2 papers"]
```

Sources: [papers.md:1-86]()

---

## Top-Level Categories

### Machine Learning Related

[papers.md:5-79]()

The `## Machine Learning Related` section is the primary body of `papers.md`. It opens with a single survey paper at the top level (not placed under any sub-heading), then divides into four sub-categories.

| Sub-category | Heading in File | Paper Count | Core Topics |
|---|---|---|---|
| Survey | (none, top-level) | 1 | Computational intelligence survey |
| Low Frequency Prediction | `### Low Frequency Prediction` | 8 | Stock forecasting, deep learning, SVR, boosting, RBM |
| Reinforcement Learning | `### Reinforcement Learning` | 4 | Automated trading agents, ANFIS, adaptive RL |
| NLP | `### Natual Language Processing Related` | 5 | Twitter, Google Trends, Wikipedia, event-driven prediction |
| High Frequency Trading | `### High Frequency Trading` | 7 | Trade execution, dark pools, LOB, microstructure |

**Paper technique distribution diagram:**

```mermaid
graph LR
    ML["## Machine Learning Related"]

    ML --> LFP["### Low Frequency Prediction"]
    ML --> RL["### Reinforcement Learning"]
    ML --> NLP["### Natual Language Processing Related"]
    ML --> HFT["### High Frequency Trading"]

    LFP --> RBM["Restricted Boltzmann Machine\n(Cai and Lin 2012)"]
    LFP --> ICA["ICA + SVR\n(Lu et al. 2009)"]
    LFP --> BOOST["Boosting\n(Creamer and Freund 2010)"]
    LFP --> DL1["Deep Learning\n(Batres-Estrada 2015)"]
    LFP --> FUZZY["Decision Tree + Neuro-Fuzzy\n(Nair et al. 2010)"]

    RL --> ARL["Adaptive RL\n(Dempster and Leemans 2006)"]
    RL --> ANFIS["ANFIS + RL\n(Tan et al. 2011)"]
    RL --> DDR["Deep Direct RL\n(Deng et al. 2016)"]

    NLP --> TWIT["Twitter Sentiment\n(Bollen et al. 2011)"]
    NLP --> GTREND["Google Trends\n(Preis et al. 2013)"]
    NLP --> WIKI["Wikipedia Patterns\n(Moat et al. 2013)"]
    NLP --> EVENT["Event-Driven DL\n(Ding et al. 2015)"]

    HFT --> EXEC["RL for Trade Execution\n(Nevmyvaka et al. 2006)"]
    HFT --> DARK["Dark Pool Problem\n(Ganchev et al. 2010)"]
    HFT --> LOB["Limit Order Books DL\n(Sirignano 2016)"]
    HFT --> JUMP["Jump and Volatility\n(Ait-Sahalia and Jacod 2012)"]
```

Sources: [papers.md:5-79]()

---

### Portfolio Management

[papers.md:80-85]()

The `## Portfolio Management` section contains two papers covering online portfolio optimization and deep learning approaches to portfolio construction.

| Paper | Year | Technique |
|---|---|---|
| Li and Hoi, "Online portfolio selection", *ACM Comput. Surv.* | 2014 | Online Portfolio Selection |
| Heaton, Polson, and Witte, "Deep Portfolio Theory" | 2016 | Deep Portfolio Theory |

Sources: [papers.md:80-85]()

---

## Paper Count Summary

| Section in `papers.md` | Papers |
|---|---|
| `## Machine Learning Related` (survey, top-level) | 1 |
| `### Low Frequency Prediction` | 8 |
| `### Reinforcement Learning` | 4 |
| `### Natual Language Processing Related` | 5 |
| `### High Frequency Trading` | 7 |
| `## Portfolio Management` | 2 |
| **Total** | **27** |

Sources: [papers.md:1-86]()

---

## Contribution Model

The file header at [papers.md:3]() states:

> "This is a joint effort on collecting latest papers related to quantitative finance. Please fork to add your wisdom!"

The contribution workflow follows the standard GitHub fork-and-pull-request model. Each entry in the file follows a consistent citation format: author(s), title, publication venue, year, and a `[(link)](url)` anchor for the source.

**Contribution workflow diagram:**

```mermaid
flowchart LR
    FORK["Fork\nthuquant/awesome-quant"]
    EDIT["Edit papers.md\n(add citation under correct ## or ### heading)"]
    PR["Open Pull Request"]
    MERGE["Merged into\npapers.md"]

    FORK --> EDIT --> PR --> MERGE
```

Sources: [papers.md:1-4](), [README.md:194-195]()

---

## Entry Format

Each paper entry in `papers.md` follows this pattern:

```
* Author(s). "Title." Journal/Conference, Year. [(link)](url)
```

Some entries omit quotation marks around the title and vary slightly in punctuation, but all entries include at minimum: author names, title text, publication year, and an external link.

Sources: [papers.md:7-84]()

---

## Relationship to README.md

`README.md` does not list any papers directly. Its `## 论文` section [README.md:194-195]() contains a single entry pointing to `papers.md` on GitHub. This design keeps the main index lean while allowing `papers.md` to grow independently as a collaborative document.

For detailed per-paper documentation of the Machine Learning section, see [Machine Learning in Finance](#2.1). For the Portfolio Management section, see [Portfolio Management Research](#2.2).

---

