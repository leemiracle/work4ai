# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the purpose, structure, paper entry format, and contribution model of the **awesome-offline-rl** repository. All content resides in a single file, `README.md`.

For details on specific content sections, see:
- [Offline Reinforcement Learning](#2) — theory, methods, benchmarks, and applications of offline RL
- [Off-Policy Evaluation and Learning](#3) — OPE/OPL estimators, contextual bandit and full RL settings
- [Resources](#4) — open-source software, blogs, podcasts, workshops, and tutorials

## What This Repository Is

`awesome-offline-rl` is a manually maintained reference index for research on two related problems:

| Field | Core Problem |
|-------|-------------|
| **Offline Reinforcement Learning (offline RL)** | Learn a policy from a fixed historical dataset; the agent cannot interact with the environment during training |
| **Off-Policy Evaluation and Learning (OPE/OPL)** | Estimate the value of a target policy — or learn an improved one — using data collected by a different behavior policy |

Both fields share a core challenge: distribution shift between the data-collection policy and the target policy. The repository spans papers from 2001 through 2024, covering foundational theory, practical algorithms, benchmark datasets, and real-world applications across healthcare, robotics, recommender systems, and autonomous driving.

**Maintainers** ([README.md:5-7]()):

| Name | Affiliation |
|------|------------|
| Haruka Kiyohara | Cornell University |
| Yuta Saito | Hanjuku-kaso Co., Ltd. / Cornell University |

Contact: `hk844@cornell.edu` ([README.md:17]()). Community contributions are accepted via GitHub pull requests ([README.md:9]()).

Sources: [README.md:1-17]()

---

## File Organization

The repository contains a single content file with no build system, application code, or database:

| File | Role |
|------|------|
| `README.md` | The entire collection: Table of Contents, all paper entries, and all resource links |

`README.md` is both the navigation index and the full content body. GitHub renders the anchored headings as navigation targets.

Sources: [README.md:1-end]()

---

## `README.md` Section Structure

`README.md` opens with a **Table of Contents** ([README.md:19-39]()) that provides GitHub anchor links to each heading. The content is divided into a **Papers** block and four **Resource** blocks.

**Figure 1: `README.md` Internal Section Hierarchy**

This diagram maps natural-language descriptions to actual markdown heading labels as they appear in `README.md`, including approximate line numbers for navigation.

```mermaid
graph TD
    README["README.md"]
    TOC["Table of Contents (lines 19-39)"]
    PAPERS["## Papers (line 41)"]
    REVIEWS["### Review/Survey/Position Papers (line 43)"]
    ORL_REV["#### Offline RL (line 44)"]
    OPE_REV["#### Off-Policy Evaluation and Learning (line 56)"]
    REL_REV["#### Related Reviews (line 60)"]
    ORL_TM["### Offline RL: Theory/Methods (line 80)"]
    ORL_BE["### Offline RL: Benchmarks/Experiments (line 1314)"]
    ORL_APP["### Offline RL: Applications (line 1392)"]
    OPE_TM["### Off-Policy Evaluation and Learning: Theory/Methods (line 1648)"]
    OPE_CB["#### Off-Policy Evaluation: Contextual Bandits (line 1649)"]
    OPE_RL["#### Off-Policy Evaluation: Reinforcement Learning (line 1779)"]
    OPL["#### Off-Policy Learning"]
    OPE_BE["### Off-Policy Evaluation and Learning: Benchmarks/Experiments"]
    OPE_APP["### Off-Policy Evaluation and Learning: Applications"]
    OSS["## Open Source Software/Implementations"]
    BLOG["## Blog/Podcast"]
    WORKSHOPS["## Related Workshops"]
    TUTORIALS["## Tutorials/Talks/Lectures"]

    README --> TOC
    README --> PAPERS
    README --> OSS
    README --> BLOG
    README --> WORKSHOPS
    README --> TUTORIALS

    PAPERS --> REVIEWS
    PAPERS --> ORL_TM
    PAPERS --> ORL_BE
    PAPERS --> ORL_APP
    PAPERS --> OPE_TM
    PAPERS --> OPE_BE
    PAPERS --> OPE_APP

    REVIEWS --> ORL_REV
    REVIEWS --> OPE_REV
    REVIEWS --> REL_REV

    OPE_TM --> OPE_CB
    OPE_TM --> OPE_RL
    OPE_TM --> OPL
```

Sources: [README.md:19-39](), [README.md:41](), [README.md:43-44](), [README.md:56](), [README.md:60](), [README.md:80](), [README.md:1314](), [README.md:1392](), [README.md:1648-1649](), [README.md:1779]()

---

## Paper Entry Format

Every paper uses a consistent two-line markdown format declared at the top of `README.md` ([README.md:11-15]()):

```
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

**Figure 2: Anatomy of a Paper Entry in `README.md`**

This diagram maps each field in the two-line format to its role. The mapping bridges the raw format string in `README.md` to its semantic components.

```mermaid
graph TD
    ENTRY["Paper Entry in README.md"]
    L1["Markdown line 1 (starts with hyphen)"]
    L2["Markdown line 2 (indented two spaces)"]
    TITLE["Hyperlinked title text"]
    SUPP["Optional supplementary links"]
    AUTHORS["Author name list"]
    VENUE["Publication venue"]
    YEAR["Publication year"]

    ENTRY --> L1
    ENTRY --> L2
    L1 --> TITLE
    L1 --> SUPP
    L2 --> AUTHORS
    L2 --> VENUE
    L2 --> YEAR
```

Supplementary link types found across entries in `README.md`:

| Link token | Meaning |
|------------|---------|
| `[[code](...)]` | Source code repository |
| `[[blog](...)]` | Blog post about the paper |
| `[[website](...)]` | Project website |
| `[[video](...)]` | Video recording of a talk |
| `[[podcast](...)]` | Podcast episode discussing the paper |
| `[[talk](...)]` | Slide deck or talk page |
| `[[software](...)]` | Software package |
| `[[dataset](...)]` | Dataset download link |

Not all entries include supplementary links; only the title and author/venue/year fields are required.

A concrete entry from [README.md:1227-1228]():

```markdown
- [Conservative Q-Learning for Offline Reinforcement Learning](https://papers.nips.cc/...) [[website](...)] [[code](https://github.com/aviralkumar2907/CQL)] [[blog](...)]
  - Aviral Kumar, Aurick Zhou, George Tucker, and Sergey Levine. NeurIPS, 2020.
```

Sources: [README.md:11-15](), [README.md:1227-1228]()

---

## Contribution Workflow

New paper entries and corrections are submitted as GitHub pull requests that modify `README.md`. The maintainers review and merge accepted contributions.

**Figure 3: Contribution and Maintenance Flow**

```mermaid
flowchart TD
    CONTRIBUTOR["Community Contributor"]
    PR["Pull Request modifying README.md"]
    MAINTAINERS["Maintainers: Kiyohara and Saito"]
    README["README.md on main branch"]
    USERS["Researchers and Practitioners"]
    EXTERNAL["External Resources: arXiv, GitHub repos, conference pages, blogs"]

    CONTRIBUTOR -->|"submits new paper or correction"| PR
    PR -->|"reviewed and merged"| MAINTAINERS
    MAINTAINERS -->|"update"| README
    USERS -->|"browse and navigate"| README
    README -->|"hyperlinks out to"| EXTERNAL
```

Pull requests are opened at `https://github.com/usaito/awesome-offline-rl/pulls` ([README.md:9]()).

Sources: [README.md:9]()

---

## Section Coverage Summary

The table below maps each major `README.md` section to its subject matter and the kinds of papers it contains.

| `README.md` Section | Subject Area | Representative Content |
|---------------------|-------------|----------------------|
| `#### Offline RL` (under Reviews) | Offline RL surveys | Levine et al. 2020 tutorial; taxonomy papers; RLHF open problems |
| `#### Off-Policy Evaluation and Learning` (under Reviews) | OPE/OPL surveys | Uehara et al. 2022 review of OPE in RL |
| `#### Related Reviews` | Adjacent fields | Surveys on transformers in RL, model-based RL, recommender systems |
| `### Offline RL: Theory/Methods` | Core offline RL algorithms | Conservative Q-learning (CQL), IQL, diffusion model planners, Decision Transformer, MOPO — the largest section |
| `### Offline RL: Benchmarks/Experiments` | Empirical evaluation | D4RL, RL Unplugged, NeoRL, CORL library, real-robot hardware datasets |
| `### Offline RL: Applications` | Domain-specific offline RL | Healthcare (sepsis treatment), robotics, dialogue systems, autonomous driving, recommender systems |
| `#### Off-Policy Evaluation: Contextual Bandits` | Bandit-setting OPE | IPS, doubly robust estimators, slate/ranking OPE, large action spaces |
| `#### Off-Policy Evaluation: Reinforcement Learning` | Full-RL OPE | Marginal importance weighting, value-based OPE, confounded/POMDP settings |
| `#### Off-Policy Learning` | OPL methods | Policy optimization and selection using off-policy data |
| `### OPE...: Benchmarks/Experiments` | OPE empirical work | Benchmark comparisons and evaluation toolkits |
| `### OPE...: Applications` | Applied OPE/OPL | Real-world off-policy evaluation deployments |
| `## Open Source Software/Implementations` | Code resources | Libraries and tools implementing offline RL and OPE algorithms |
| `## Blog/Podcast` | Informal resources | Blog posts from BAIR and others; podcast episodes |
| `## Related Workshops` | Academic events | Workshops co-located with NeurIPS, ICML, ICLR |
| `## Tutorials/Talks/Lectures` | Educational content | Video lectures and tutorial talks |

Sources: [README.md:19-39](), [README.md:41-end]()

---

# Page: How to Use This Repository

# How to Use This Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains how to navigate `README.md`, how to read each paper entry, and how to locate papers by research topic. For information on submitting new papers or corrections, see [Contributing](#1.2). For a high-level description of the two core topic areas covered, see [Overview](#1).

---

## The Single Source of Truth

The entire repository is a single curated file: `README.md`. It contains all paper listings, supplementary resource links, and navigation anchors. There is no separate database or configuration — everything a reader needs is in that one file.

Sources: [README.md:1-3]()

---

## Paper Entry Format

Every paper in the repository follows a strict two-line format defined at the top of `README.md`:

[README.md:11-15]()

```
format:
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

**Anatomy of an Entry**

Each entry has up to four components:

| Field | Location in entry | Description |
|---|---|---|
| `title` | Line 1, linked text | Full paper title, hyperlinked to paper URL |
| `[links]` | Line 1, after title | Optional bracketed links: `[code]`, `[website]`, `[blog]`, `[video]`, `[podcast]`, `[software]`, `[dataset]` |
| `authors` | Line 2, before venue | Comma-separated author list |
| `venue, year` | Line 2, after authors | Publication venue (arXiv / conference abbreviation / journal) followed by 4-digit year |

**Entry Format Diagram**

Paper Entry Structure in `README.md`

```mermaid
graph TD
    ENTRY["Paper Entry\n(README.md bullet)"]
    LINE1["Line 1"]
    LINE2["Line 2 (indented)"]

    ENTRY --> LINE1
    ENTRY --> LINE2

    LINE1 --> TITLE["[title](paper_url)\nMarkdown hyperlink"]
    LINE1 --> OPTLINKS["[links] block\n(optional)"]

    OPTLINKS --> CODE["[code](url)"]
    OPTLINKS --> WEBSITE["[website](url)"]
    OPTLINKS --> BLOG["[blog](url)"]
    OPTLINKS --> VIDEO["[video](url)"]
    OPTLINKS --> PODCAST["[podcast](url)"]
    OPTLINKS --> DATASET["[dataset](url)"]
    OPTLINKS --> SOFTWARE["[software](url)"]

    LINE2 --> AUTHORS["author1, author2, and authorN."]
    LINE2 --> VENUE["arXiv / Conference / Journal, Year."]
```

Sources: [README.md:11-15]()

**Concrete Example**

```
- [Conservative Q-Learning for Offline Reinforcement Learning](...) [[website](...)] [[code](...)] [[blog](...)]
  - Aviral Kumar, Aurick Zhou, George Tucker, and Sergey Levine. NeurIPS, 2020.
```

[README.md:1227-1228]()

---

## Table of Contents Structure

The Table of Contents at the top of `README.md` provides anchor-linked navigation to each section. All links are absolute GitHub URLs pointing into the repository's `main` branch.

[README.md:19-39]()

**README.md Section Hierarchy**

```mermaid
graph TD
    TOC["README.md\nTable of Contents\n[README.md:19-39]"]

    TOC --> PAPERS["## Papers\n[README.md:41]"]
    TOC --> OSS["## Open Source Software/Implementations"]
    TOC --> BLOG["## Blog/Podcast"]
    TOC --> WORKSHOPS["## Related Workshops"]
    TOC --> TUTORIALS["## Tutorials/Talks/Lectures"]

    PAPERS --> RSP["### Review/Survey/Position Papers"]
    PAPERS --> TM["### Offline RL: Theory/Methods\n[README.md:80]"]
    PAPERS --> BE["### Offline RL: Benchmarks/Experiments\n[README.md:1314]"]
    PAPERS --> APP["### Offline RL: Applications\n[README.md:1392]"]
    PAPERS --> OPETM["### Off-Policy Evaluation and Learning:\nTheory/Methods\n[README.md:1648]"]
    PAPERS --> OPEBE["### Off-Policy Evaluation and Learning:\nBenchmarks/Experiments"]
    PAPERS --> OPEAPP["### Off-Policy Evaluation and Learning:\nApplications"]

    RSP --> ORL_R["#### Offline RL\n[README.md:44]"]
    RSP --> OPE_R["#### Off-Policy Evaluation and Learning\n[README.md:56]"]
    RSP --> REL_R["#### Related Reviews\n[README.md:60]"]

    OPETM --> CB["#### Off-Policy Evaluation:\nContextual Bandits\n[README.md:1649]"]
    OPETM --> RL["#### Off-Policy Evaluation:\nReinforcement Learning\n[README.md:1779]"]
    OPETM --> OPL["#### Off-Policy Learning"]

    BLOG --> BLOGP["##### Blog"]
    BLOG --> PODCASTP["##### Podcast"]
```

Sources: [README.md:19-39](), [README.md:41-42](), [README.md:80](), [README.md:1314](), [README.md:1392](), [README.md:1648-1649](), [README.md:1779]()

---

## Locating Papers by Topic

Use the table below to go directly to the section relevant to your research need.

| Research Need | README Section Heading | Line Reference |
|---|---|---|
| High-level offline RL overviews | `#### Offline RL` (under Review/Survey) | [README.md:44]() |
| OPE/OPL survey papers | `#### Off-Policy Evaluation and Learning` (under Review/Survey) | [README.md:56]() |
| Algorithm papers, policy constraints, pessimism | `### Offline RL: Theory/Methods` | [README.md:80]() |
| Datasets and evaluation benchmarks for offline RL | `### Offline RL: Benchmarks/Experiments` | [README.md:1314]() |
| Real-world offline RL deployments | `### Offline RL: Applications` | [README.md:1392]() |
| Bandit OPE methods (IPS, DR, etc.) | `#### Off-Policy Evaluation: Contextual Bandits` | [README.md:1649]() |
| RL OPE methods (value estimation, PDIS) | `#### Off-Policy Evaluation: Reinforcement Learning` | [README.md:1779]() |
| Libraries and implementations | `## Open Source Software/Implementations` | [README.md:34]() |
| Blog posts and podcasts | `## Blog/Podcast` | [README.md:35-38]() |
| Workshops and tutorials | `## Related Workshops`, `## Tutorials/Talks/Lectures` | [README.md:38-39]() |

---

## Filtering by Venue or Year

Entries are **not sorted** by year within sections; they are grouped by topic section. To find papers from a specific venue or year, use your browser or editor's search function (`Ctrl+F` / `Cmd+F`) and search for the venue abbreviation (e.g., `NeurIPS, 2023`, `ICML, 2022`, `arXiv, 2024`) within the relevant section.

Common venue abbreviations used in entries:

| Abbreviation | Venue |
|---|---|
| `arXiv` | arXiv preprint |
| `NeurIPS` | Neural Information Processing Systems |
| `ICML` | International Conference on Machine Learning |
| `ICLR` | International Conference on Learning Representations |
| `AAAI` | AAAI Conference on Artificial Intelligence |
| `AISTATS` | Artificial Intelligence and Statistics |
| `CoRL` | Conference on Robot Learning |
| `KDD` | ACM SIGKDD Knowledge Discovery and Data Mining |
| `WSDM` | Web Search and Data Mining |
| `JMLR` | Journal of Machine Learning Research |

Sources: [README.md:41-1648]()

---

## Supplementary Link Types

When a paper includes supplementary materials, they appear as bracketed labels immediately after the title on line 1 of the entry. These are the labels used throughout the file:

| Label | Meaning |
|---|---|
| `[code]` | Source code repository (typically GitHub) |
| `[website]` | Project page |
| `[blog]` | Blog post (e.g., BAIR blog) |
| `[video]` | Talk or presentation recording |
| `[podcast]` | Podcast episode |
| `[dataset]` | Dataset download link |
| `[software]` | Software library |

Example entries with multiple supplementary links:

[README.md:1227-1228]() — `[[website](...)] [[code](...)] [[blog](...)]`

[README.md:1269-1270]() — `[[website](...)] [[blog](...)] [[code](...)]`

Sources: [README.md:537-538](), [README.md:773-774](), [README.md:1167-1168](), [README.md:1680-1681]()

---

## Contact

For questions about the repository, contact is listed at the top of `README.md`:

> For any questions, feel free to contact: hk844@cornell.edu

[README.md:17]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers how to submit new papers or corrections to the `awesome-offline-rl` repository, what criteria determine whether a paper qualifies for inclusion, and how to reach the maintainers. For information on how the repository is organized and how to navigate it as a reader, see [How to Use This Repository](#1.1).

---

## Maintainers

The repository is actively maintained by two researchers. Questions and correspondence should be directed to them.

| Maintainer | Affiliation | Contact |
|---|---|---|
| Haruka Kiyohara | Cornell University | hk844@cornell.edu |
| Yuta Saito | Hanjuku-kaso Co., Ltd. / Cornell University | — |

Sources: [README.md:5-8]()

The maintainers review incoming pull requests and curate `README.md`, the single source of truth for all listed resources. The `README.md` explicitly invites additional contributors and maintainers.

Sources: [README.md:9]()

---

## Contribution Workflow

All contributions flow through GitHub pull requests targeting `README.md`. There is no automated validation pipeline; review is manual.

**Contributor Workflow:**

```mermaid
flowchart TD
    C["Contributor"]
    PR["Pull Request\n(github.com/usaito/awesome-offline-rl/pulls)"]
    README["README.md\n(single source of truth)"]
    M["Maintainers\n(Haruka Kiyohara / Yuta Saito)"]
    USERS["Readers\n(Researchers & Practitioners)"]

    C -->|"formats entry per schema\nin README.md lines 11-15"| PR
    PR -->|"reviewed & merged"| M
    M -->|"curates section\nin README.md"| README
    README -->|"navigated via\nTable of Contents"| USERS
```

Sources: [README.md:9](), [README.md:11-15](), [README.md:19-39]()

---

## Qualifying Criteria

The repository covers two core topic areas. A paper generally qualifies for inclusion if it falls into one of the following categories defined by the `README.md` section structure:

| Section in `README.md` | Scope |
|---|---|
| `Review/Survey/Position Papers > Offline RL` | Surveys and position papers on offline RL |
| `Review/Survey/Position Papers > Off-Policy Evaluation and Learning` | Surveys on OPE/OPL |
| `Review/Survey/Position Papers > Related Reviews` | Adjacent topics (recommender systems, transformers in RL, model-based RL, etc.) |
| `Offline RL: Theory/Methods` | Algorithms, policy constraints, conservatism, pessimism-based approaches |
| `Offline RL: Benchmarks/Experiments` | Datasets, environments, comparative empirical studies |
| `Offline RL: Applications` | Domain applications (robotics, healthcare, recommender systems, traffic, etc.) |
| `Off-Policy Evaluation and Learning: Theory/Methods > Contextual Bandits` | OPE methods in the bandit setting |
| `Off-Policy Evaluation and Learning: Theory/Methods > Reinforcement Learning` | OPE in the full RL setting |
| `Off-Policy Evaluation and Learning: Theory/Methods > Off-Policy Learning` | Learning a new policy from logged data |
| `Off-Policy Evaluation and Learning: Benchmarks/Experiments` | OPE/OPL benchmarks and applications |
| `Open Source Software/Implementations` | Libraries and codebases implementing relevant algorithms |
| `Blog/Podcast` | Informal written or audio explanations of relevant work |
| `Related Workshops` | Academic workshops on offline RL or OPE |
| `Tutorials/Talks/Lectures` | Educational video or written tutorials |

Sources: [README.md:19-39](), [README.md:41-44](), [README.md:80](), [README.md:1314](), [README.md:1392](), [README.md:1648-1649](), [README.md:1779]()

---

## Paper Entry Format

Every paper entry in `README.md` follows a strict two-line schema defined at [README.md:11-15](). Deviations from this format are a common reason for a pull request to need revision before merging.

```
format:
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

**Entry Format Anatomy:**

```mermaid
graph LR
    E["Entry\n(one paper)"]
    T["[title](paper_link)"]
    L["[links]\n(optional: code, blog, website, talk, video, podcast, software)"]
    A["author1, author2, and author3."]
    V["arXiv / conference / journal name,"]
    Y["year."]

    E --> T
    E --> L
    E --> A
    E --> V
    E --> Y
```

Sources: [README.md:11-15]()

**Field rules** derived from examining existing entries in `README.md`:

| Field | Format | Notes |
|---|---|---|
| `title` | Markdown hyperlink: `[Title Text](URL)` | Required |
| `paper link` | URL to arXiv, conference page, or journal | Required |
| `[links]` | Space-separated list of bracketed labels: e.g. `[[code](URL)]` `[[blog](URL)]` `[[website](URL)]` `[[video](URL)]` | Optional; include any available supplementary links |
| `author list` | Comma-separated, last author preceded by `and` | Required |
| `venue` | Short name: `arXiv`, `NeurIPS`, `ICML`, `ICLR`, `KDD`, `WSDM`, etc. | Required |
| `year` | Four-digit year | Required |

**Example entry** (from [README.md:1227-1228]()):

```
- [Conservative Q-Learning for Offline Reinforcement Learning](https://papers.nips.cc/paper/2020/hash/0d2b2061826a5df3221116a5085a6052-Abstract.html) [[website](https://sites.google.com/view/cql-offline-rl)] [[code](https://github.com/aviralkumar2907/CQL)] [[blog](https://bair.berkeley.edu/blog/2020/12/07/offline/)]
  - Aviral Kumar, Aurick Zhou, George Tucker, and Sergey Levine. NeurIPS, 2020.
```

Sources: [README.md:11-15](), [README.md:1227-1228]()

---

## Placement of New Entries

New paper entries should be inserted into the correct section of `README.md`. The correct section is determined by topic (see the table in [Qualifying Criteria](#qualifying-criteria) above) and by publication year — entries within each section are generally ordered from most recent to oldest.

**Section-to-Line Mapping in `README.md`:**

```mermaid
graph TD
    README["README.md"]
    S1["Papers\n(line 41)"]
    S2["Review / Survey / Position Papers\n(line 43)"]
    S3["Offline RL: Theory/Methods\n(line 80)"]
    S4["Offline RL: Benchmarks/Experiments\n(line 1314)"]
    S5["Offline RL: Applications\n(line 1392)"]
    S6["OPE and Learning: Theory/Methods\n(line 1648)"]
    S7["OPE: Contextual Bandits\n(line 1649)"]
    S8["OPE: Reinforcement Learning\n(line 1779)"]
    S9["Off-Policy Learning\n(within OPE section)"]
    S10["OPE and Learning: Benchmarks/Experiments\n(end of OPE section)"]
    S11["Open Source Software/Implementations"]
    S12["Blog/Podcast"]
    S13["Related Workshops"]
    S14["Tutorials/Talks/Lectures"]

    README --> S1
    S1 --> S2
    S1 --> S3
    S1 --> S4
    S1 --> S5
    S1 --> S6
    S6 --> S7
    S6 --> S8
    S6 --> S9
    S6 --> S10
    README --> S11
    README --> S12
    README --> S13
    README --> S14
```

Sources: [README.md:19-39](), [README.md:41](), [README.md:80](), [README.md:1314](), [README.md:1392](), [README.md:1648-1649](), [README.md:1779]()

---

## Submitting a Pull Request

1. Fork the repository at `https://github.com/hanjuku-kaso/awesome-offline-rl`.
2. Edit `README.md` to add or correct entries following the format defined at [README.md:11-15]().
3. Insert the new entry in the appropriate section (see section list above), maintaining reverse-chronological order within the section.
4. Open a pull request against the main branch at `https://github.com/usaito/awesome-offline-rl/pulls`.

Sources: [README.md:9]()

---

## Contact

For questions that are not suitable for a pull request — such as questions about scope, eligibility, or the curation policy — contact the maintainers directly:

- **Email:** hk844@cornell.edu (Haruka Kiyohara)

Sources: [README.md:17]()

---

# Page: Offline Reinforcement Learning

# Offline Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the **Offline Reinforcement Learning** section of the `awesome-offline-rl` repository. It explains what offline RL is, describes the structure of the four offline RL sub-sections in `README.md`, and summarizes the algorithmic themes catalogued under each. For background on the repository structure itself (entry format, contribution process), see [Overview](#1). For the companion topic of evaluating and improving policies from logged data without full offline RL training, see [Off-Policy Evaluation and Learning](#3).

---

## What Is Offline Reinforcement Learning?

Offline RL (also called **batch RL**) is the problem of learning a policy exclusively from a **fixed historical dataset** of transitions, without any further interaction with the environment during training.

| Property | Online RL | Offline RL |
|---|---|---|
| Environment access during training | Yes | No |
| Data collection | Adaptive (agent explores) | Fixed (pre-collected) |
| Core challenge | Exploration–exploitation | Distribution shift / OOD actions |
| Common data sources | Simulator rollouts | Human demonstrations, system logs, prior deployments |

The fundamental difficulty is **distributional shift**: the learned policy may query action-values at state–action pairs that are absent from the training dataset, causing value function overestimation and policy degradation. Most methods in this collection address this through some form of conservatism, pessimism, or behavior regularization.

---

## Structure in the Repository

The offline RL papers in `README.md` are organized under four sub-sections. The table below maps each sub-section to its README anchor and approximate line range.

| Sub-section | README Header | Location | Wiki Page |
|---|---|---|---|
| Review / Survey Papers | `#### Offline RL` | [README.md:44-54]() | [Offline RL: Review and Survey Papers](#2.1) |
| Theory / Methods | `### Offline RL: Theory/Methods` | [README.md:80-1312]() | [Offline RL: Theory and Methods](#2.2) |
| Benchmarks / Experiments | `### Offline RL: Benchmarks/Experiments` | [README.md:1314-1390]() | [Offline RL: Benchmarks and Experiments](#2.3) |
| Applications | `### Offline RL: Applications` | [README.md:1392-1646]() | [Offline RL: Applications](#2.4) |

The paper entry format used throughout all four sub-sections is defined at [README.md:11-15]():

```
format:
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

Sources: [README.md:19-27]()

---

## Diagram: README Section Hierarchy for Offline RL

**README.md Offline RL Section Hierarchy**

```mermaid
graph TD
    README["README.md"]
    PAPERS["## Papers\n[README.md:41]"]
    REVIEWS["### Review/Survey/Position Papers\n[README.md:43]"]
    ORL_REVIEWS["#### Offline RL\n[README.md:44-54]"]
    TM["### Offline RL: Theory/Methods\n[README.md:80-1312]"]
    BE["### Offline RL: Benchmarks/Experiments\n[README.md:1314-1390]"]
    APP["### Offline RL: Applications\n[README.md:1392-1646]"]

    README --> PAPERS
    PAPERS --> REVIEWS
    PAPERS --> TM
    PAPERS --> BE
    PAPERS --> APP
    REVIEWS --> ORL_REVIEWS
```

Sources: [README.md:41-1646]()

---

## Problem Setting

The offline RL problem is formally defined as follows. A fixed dataset `D = {(s, a, r, s')}` is collected under some behavior policy `β`. The learner must extract a policy `π` from `D` alone. Key challenges:

- **Out-of-distribution (OOD) actions**: `π` may select actions not covered by `D`, producing unreliable Q-value estimates.
- **Bootstrapping error amplification**: Bellman updates compound errors from OOD queries.
- **Dataset quality and coverage**: Performance depends heavily on how `β` covered the state–action space.

---

## Algorithmic Taxonomy

The Theory/Methods sub-section ([README.md:80-1312]()) spans papers from 2005 through early 2024. The following diagram maps the major algorithmic families represented in the collection to their defining characteristics.

**Offline RL Algorithm Families in the Collection**

```mermaid
graph LR
    DATASET["Fixed Dataset D"]

    DATASET --> BC["Behavior Constraint\n(BCQ, TD3+BC, BRAC, BEAR)"]
    DATASET --> CONS["Conservative Value Estimation\n(CQL, CSVE, MILDLY-CQL)"]
    DATASET --> MB["Model-Based\n(MOPO, MOReL, COMBO, MBOP)"]
    DATASET --> SEQ["Sequence Modeling\n(Decision Transformer, Trajectory Transformer)"]
    DATASET --> DIFF["Diffusion-Based\n(Diffuser, IDQL, SfBC)"]
    DATASET --> SAFE["Safe / Constrained\n(CPO, COptiDICE, CDT)"]
    DATASET --> MULTI["Multi-Agent\n(AlberDICE, OMAR, ICQL)"]
    DATASET --> META["Meta-RL\n(MAML-offline, FOCAL, MACAW)"]
    DATASET --> O2O["Offline-to-Online\n(IQL, Cal-QL, PEX, AWAC)"]

    BC --> POLICY["Learned Policy π"]
    CONS --> POLICY
    MB --> POLICY
    SEQ --> POLICY
    DIFF --> POLICY
    SAFE --> POLICY
    MULTI --> POLICY
    META --> POLICY
    O2O --> POLICY
```

Sources: [README.md:80-1312]()

---

## Diagram: Key Paper Entries Mapped to README Format Fields

The following diagram shows how the standardized paper entry format (`README.md` lines 11–15) maps to each metadata component, using concrete representative papers as examples.

**Paper Entry Format → Metadata Fields**

```mermaid
graph LR
    ENTRY["Paper Entry\n[README.md:11-15]"]

    ENTRY --> TITLE["Title + Hyperlink\ne.g. Conservative Q-Learning\n[README.md:1227]"]
    ENTRY --> SUPPLINKS["Supplementary Links\ne.g. website, code, blog\n[README.md:1227]"]
    ENTRY --> AUTHORS["Authors\ne.g. Aviral Kumar et al.\n[README.md:1228]"]
    ENTRY --> VENUE["Venue\ne.g. NeurIPS, ICML, arXiv\n[README.md:1228]"]
    ENTRY --> YEAR["Year\ne.g. 2020\n[README.md:1228]"]
```

Sources: [README.md:11-15](), [README.md:1227-1228]()

---

## Sub-section Summaries

### Review and Survey Papers

[README.md:44-54]() lists five foundational survey texts. The most-cited is:

- **"Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems"** — Levine, Kumar, Tucker, Fu. arXiv, 2020. This is the canonical entry-point reference for the field.
- **"A Survey on Offline Reinforcement Learning: Taxonomy, Review, and Open Problems"** — Prudencio et al. arXiv, 2022. A systematic taxonomy covering problem formulations and method families.

For the full annotated list, see [Offline RL: Review and Survey Papers](#2.1).

Sources: [README.md:44-54]()

---

### Theory and Methods

The largest sub-section, spanning [README.md:80-1312](), contains several hundred papers. Coverage spans:

| Theme | Representative Papers |
|---|---|
| Conservative Q-Learning | CQL [README.md:1227-1228](), IQL [README.md:897-898]() |
| Model-Based Pessimism | MOPO [README.md:1231-1232](), MOReL [README.md:1233-1234](), COMBO [README.md:1089-1090]() |
| Sequence / Transformer Models | Decision Transformer [README.md:1023-1024](), Trajectory Transformer [README.md:1069-1070]() |
| Behavior Constraint | BCQ [README.md:1271-1272](), TD3+BC [README.md:1057-1058](), BEAR [README.md:1269-1270]() |
| Diffusion Policies | Diffuser [README.md:521-522](), IDQL [README.md:285-286]() |
| Safe Offline RL | COptiDICE [README.md:883-884](), VOCE [README.md:435-436]() |
| Offline-to-Online | AWAC [README.md:1169-1170](), Cal-QL [README.md:383-384](), IQL [README.md:897-898]() |
| Distributional Robustness | RAMBO-RL [README.md:797-798](), DROMO [README.md:985-986]() |

For the full annotated list, see [Offline RL: Theory and Methods](#2.2).

Sources: [README.md:80-1312]()

---

### Benchmarks and Experiments

[README.md:1314-1390]() catalogs papers that introduce standardized datasets and evaluation environments. Key entries:

| Name | Description | README Lines |
|---|---|---|
| D4RL | Standard offline RL dataset suite (MuJoCo, AntMaze, Adroit) | [README.md:1385-1386]() |
| RL Unplugged | DeepMind offline benchmark suite | [README.md:1387-1388]() |
| NeoRL | Near real-world offline RL benchmark | [README.md:1361-1362]() |
| d3rlpy | Offline deep RL library with standard comparisons | [README.md:1371-1372]() |
| CORL | Research-oriented offline RL library | [README.md:1331-1332]() |

For the full annotated list, see [Offline RL: Benchmarks and Experiments](#2.3).

Sources: [README.md:1314-1390]()

---

### Applications

[README.md:1392-1646]() covers applied offline RL across many domains. The table below summarizes the application areas represented.

| Domain | Example Papers |
|---|---|
| Robotics / Manipulation | Pre-training for robots [README.md:1503-1504](), Real Robot Challenge [README.md:1433-1434]() |
| Healthcare | Sepsis treatment [README.md:1579-1580](), Blood glucose control [README.md:1529-1530]() |
| Dialogue Systems | CHAI chatbot [README.md:1527-1528](), Human-centric dialog [README.md:1625-1626]() |
| Recommender Systems | Offline RL for RecSys [README.md:1607-1608](), CIRS [README.md:1531-1532]() |
| Autonomous Driving | Safe driving [README.md:1593-1594](), Highway driving [README.md:1535-1536]() |
| Traffic Control | Traffic signal control [README.md:1459-1460](), Road traffic [README.md:1541-1542]() |
| Energy / Industrial | Thermal power [README.md:1587-1588](), EV charging [README.md:1627-1628]() |
| Language Models | RAFT fine-tuning [README.md:1435-1436](), ILQL [README.md:1489-1490]() |

For the full annotated list, see [Offline RL: Applications](#2.4).

Sources: [README.md:1392-1646]()

---

## Relationship to Off-Policy Evaluation

Offline RL and Off-Policy Evaluation (OPE) both operate on fixed logged data, but differ in goal:

```mermaid
graph LR
    DATA["Fixed Dataset D"]

    DATA --> ORL["Offline RL\nGoal: learn π* from D\n[README.md:80-1646]"]
    DATA --> OPE["Off-Policy Evaluation\nGoal: estimate V(π_new) using D\n[README.md:1648+]"]

    ORL -. "uses OPE\nfor model selection" .-> OPE
    OPE -. "gradient of\nestimator yields OPL" .-> ORL
```

The two areas share techniques (importance sampling, pessimism, density ratio estimation) and many papers appear at their intersection. See [Off-Policy Evaluation and Learning](#3) for the OPE/OPL sections.

Sources: [README.md:19-40]()

---

# Page: Offline RL: Review and Survey Papers

# Offline RL: Review and Survey Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Offline RL** review, survey, and position paper subsection of the `awesome-offline-rl` repository. It covers papers that provide high-level overviews, taxonomies, tutorials, and critical analyses of the offline reinforcement learning field.

This page covers only the five papers listed under the `#### Offline RL` heading within `### Review/Survey/Position Papers` in [README.md:43-54](). Papers surveying **Off-Policy Evaluation and Learning** are documented in [3.1](#3.1). Papers on related topics such as recommender systems, transformers in RL, and model-based RL are also documented in [3.1](#3.1). The theory, methods, benchmarks, and applications papers that these reviews describe are covered in [2.2](#2.2), [2.3](#2.3), and [2.4](#2.4).

---

## Location in README.md

The following diagram shows where these papers sit within the `README.md` file structure.

**Diagram: README.md Section Hierarchy for Review Papers**

```mermaid
graph TD
    README["README.md"]
    PAPERS["### Papers\n(line 41)"]
    REVIEWS["### Review/Survey/Position Papers\n(line 43)"]
    ORL_REVIEWS["#### Offline RL\n(lines 44-54)"]
    OPE_REVIEWS["#### Off-Policy Evaluation and Learning\n(lines 56-58)"]
    REL_REVIEWS["#### Related Reviews\n(lines 60-78)"]
    ORL_THEORY["### Offline RL: Theory/Methods\n(line 80+)"]
    ORL_BENCH["### Offline RL: Benchmarks/Experiments\n(line 1314+)"]
    ORL_APPS["### Offline RL: Applications\n(line 1392+)"]

    README --> PAPERS
    PAPERS --> REVIEWS
    PAPERS --> ORL_THEORY
    PAPERS --> ORL_BENCH
    PAPERS --> ORL_APPS
    REVIEWS --> ORL_REVIEWS
    REVIEWS --> OPE_REVIEWS
    REVIEWS --> REL_REVIEWS
```

Sources: [README.md:41-78]()

---

## Papers in This Section

There are five papers listed under the Offline RL review category, spanning 2020–2023.

| Title (short) | Authors | Venue | Year | Topic Focus |
|---|---|---|---|---|
| Offline RL: Tutorial, Review, and Perspectives | Levine, Kumar, Tucker, Fu | arXiv | 2020 | General offline RL overview |
| A Survey on Offline RL: Taxonomy, Review, Open Problems | Prudencio, Maximo, Colombini | arXiv | 2022 | Taxonomy and open problems |
| Foundation Models for Decision Making | Yang, Nachum, Du, et al. | arXiv | 2023 | Foundation models + RL |
| A Survey on Offline Model-Based RL | He | arXiv | 2023 | Model-based offline RL |
| Open Problems and Limitations of RLHF | Casper, Davies, et al. | arXiv | 2023 | RLHF limitations |

Sources: [README.md:44-54]()

---

## Paper Descriptions

### Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems
*Sergey Levine, Aviral Kumar, George Tucker, and Justin Fu. arXiv, 2020.*

The most widely cited foundational survey in the field. Defines offline RL formally as learning from a fixed dataset without further environment interaction. Covers the key challenge of distributional shift between the dataset and the learned policy's state-action distribution. Discusses behavior-constrained and conservative policy optimization approaches, and surveys open problems including generalization and benchmarking.

---

### A Survey on Offline Reinforcement Learning: Taxonomy, Review, and Open Problems
*Rafael Figueiredo Prudencio, Marcos R. O. A. Maximo, and Esther Luna Colombini. arXiv, 2022.*

Organizes the offline RL literature into a structured taxonomy. Categorizes algorithms by their mechanism for handling out-of-distribution actions: policy constraint methods, value function pessimism, model-based approaches, and sequence modeling approaches. Reviews open problems in safe offline RL, multi-agent offline RL, and offline-to-online fine-tuning.

---

### Foundation Models for Decision Making: Problems, Methods, and Opportunities
*Sherry Yang, Ofir Nachum, Yilun Du, Jason Wei, Pieter Abbeel, Dale Schuurmans. arXiv, 2023.*

A position/survey paper on the intersection of large pre-trained foundation models (language models, vision models) and sequential decision making. Relevant to offline RL because much of the work it surveys involves learning from offline datasets. Discusses offline datasets as a source for pre-training, the role of sequence modeling (e.g., Decision Transformer), and prompt-based policy specification.

---

### A Survey on Offline Model-Based Reinforcement Learning
*Haoyang He. arXiv, 2023.*

Specifically surveys model-based approaches to offline RL, which learn an environment dynamics model from the offline dataset and use it for policy optimization. Distinguishes this from model-free offline RL and covers pessimistic model-based planning and uncertainty quantification in learned models. Complements the broader 2022 survey above with tighter focus on the model-based sub-field.

---

### Open Problems and Fundamental Limitations of Reinforcement Learning from Human Feedback
*Stephen Casper, Xander Davies, Claudia Shi, et al. arXiv, 2023.*

A position paper cataloguing open problems and failure modes of RLHF pipelines. Covers data collection issues, reward model limitations, optimization instabilities, and evaluation challenges. Relevant to offline RL because RLHF typically involves learning from a fixed offline dataset of human preference annotations. One of the more broadly scoped papers in this section, addressing alignment and safety concerns.

---

## Thematic Classification

The diagram below maps each paper to its primary theme and shows which sub-areas of offline RL each review addresses.

**Diagram: Review Paper Coverage by Sub-Area**

```mermaid
graph LR
    P1["Levine et al. 2020\n(arXiv:2005.01643)"]
    P2["Prudencio et al. 2022\n(arXiv:2203.01387)"]
    P3["Yang et al. 2023\n(arXiv:2303.04129)"]
    P4["He 2023\n(arXiv:2305.03360)"]
    P5["Casper et al. 2023\n(arXiv:2307.15217)"]

    T1["Policy Constraint\nMethods"]
    T2["Value Pessimism"]
    T3["Model-Based\nOffline RL"]
    T4["Sequence\nModeling / DT"]
    T5["Foundation\nModels"]
    T6["RLHF /\nHuman Feedback"]
    T7["Offline-to-Online\nFine-Tuning"]

    P1 --> T1
    P1 --> T2
    P1 --> T3
    P2 --> T1
    P2 --> T2
    P2 --> T3
    P2 --> T4
    P2 --> T7
    P3 --> T4
    P3 --> T5
    P4 --> T3
    P5 --> T6
```

Sources: [README.md:44-54]()

---

## Relationship to Other Repository Sections

The diagram below bridges the review papers to the specific `README.md` sections they survey.

**Diagram: Review Papers → README.md Sections They Cover**

```mermaid
graph LR
    subgraph "README.md sections"
        S1["### Offline RL: Theory/Methods\n(line 80+)"]
        S2["### Offline RL: Benchmarks/Experiments\n(line 1314+)"]
        S3["### Offline RL: Applications\n(line 1392+)"]
    end

    subgraph "#### Offline RL reviews\n(lines 44-54)"
        R1["Levine et al. 2020"]
        R2["Prudencio et al. 2022"]
        R3["Yang et al. 2023"]
        R4["He 2023"]
        R5["Casper et al. 2023"]
    end

    R1 -->|"surveys theory\nand methods"| S1
    R2 -->|"taxonomy of\nalgorithms"| S1
    R2 -->|"references\nbenchmarks"| S2
    R3 -->|"foundation model\nmethods"| S1
    R4 -->|"model-based\nmethods"| S1
    R5 -->|"RLHF methods\nand applications"| S3
```

Sources: [README.md:44-54](), [README.md:80-82](), [README.md:1314-1316](), [README.md:1392-1394]()

---

## Entry Format

Each paper in this section follows the standard repository entry format defined in [README.md:11-15]():

```
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

All five papers in this section are arXiv preprints. None have supplementary links (code, website, blog) attached, unlike many entries in the Theory/Methods section. See [1.1](#1.1) for a full description of the entry format.

Sources: [README.md:11-15](), [README.md:44-54]()

---

## Contributing

To add a new offline RL review or survey paper to this section, submit a pull request adding an entry under the `#### Offline RL` heading at [README.md:44](), following the format above. See [1.2](#1.2) for contribution guidelines.

---

# Page: Offline RL: Theory and Methods

# Offline RL: Theory and Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Offline RL: Theory/Methods** sub-section of the `awesome-offline-rl` repository. It catalogs primary-research papers presenting theoretical analyses, algorithmic designs, and methodological advances for offline reinforcement learning — the setting where a policy is learned from a fixed historical dataset without any further environment interaction.

This sub-section is found in [README.md:80-1312]() under the heading `### Offline RL: Theory/Methods`. It is the largest single sub-section in the repository, containing approximately 550 paper entries spanning 2001 through 2024.

- For survey-level overviews of these methods, see [Offline RL: Review and Survey Papers](#2.1).
- For datasets and experimental comparisons, see [Offline RL: Benchmarks and Experiments](#2.3).
- For real-world deployments of these algorithms, see [Offline RL: Applications](#2.4).
- For related off-policy evaluation methods, see [OPE/OPL: Theory and Methods](#3.2).

---

## Paper Entry Format

Every entry in [README.md:80-1312]() follows the format declared at [README.md:11-15]():

```
- [title](paper link) [optional links]
  - author1, author2, and author3. Venue, year.
```

Optional supplementary links (code, website, blog, video, podcast) appear inline after the title using descriptive labels such as `[[code](url)]` or `[[website](url)]`. Entries are ordered approximately reverse-chronologically: 2024 papers appear at the top of the section, foundational papers from 2001–2019 appear at the bottom.

---

## Section Structure in README.md

The section is a flat, unsorted list with no internal sub-headings. The diagram below maps temporal strata to approximate line ranges.

**Figure: README.md Theory/Methods Section Structure**

```mermaid
graph TD
    RM["README.md"]
    RM -->|"line 80"| H_TM["### Offline RL: Theory/Methods"]
    H_TM -->|"lines 81-116"| Y2024["2024 entries\n(Value-Aided Conditional SL, DiffStitch,\nAdversarially Trained Actor Critic for CMDPs...)"]
    H_TM -->|"lines 117-614"| Y2023["2023 entries\n(Neural Network Pessimism, Cal-QL,\nDiffusion Policies, Decision Diffuser...)"]
    H_TM -->|"lines 615-840"| Y2022["2022 entries\n(RORL, MCQ, IQL, RAMBO-RL,\nBootstrapped Transformer...)"]
    H_TM -->|"lines 841-1056"| Y2021["2021 entries\n(Decision Transformer, COMBO,\nBellman-Consistent Pessimism, TD3+BC...)"]
    H_TM -->|"lines 1057-1168"| Y2020["2020 entries\n(CQL, MOPO, MOReL, BAIL...)"]
    H_TM -->|"lines 1169-1312"| Y2019["2019 and earlier\n(BCQ, BEAR, BRAC, NFQ, Tree-Based Batch RL...)"]
    H_TM -->|"line 1313"| NEXT["### Offline RL: Benchmarks/Experiments"]
```

Sources: [README.md:80-1313]()

---

## Foundational and Seminal Papers

The following entries are widely cited as foundational building blocks of the field. They appear at the tail of the section (oldest-first).

| Year | Algorithm | Venue | Key Idea | README.md Lines |
|------|-----------|-------|----------|-----------------|
| 2001 | Off-Policy TD (Precup et al.) | ICML | Foundational off-policy TD theory | [1311-1312]() |
| 2005 | Tree-Based Batch Mode RL / FQI (Ernst et al.) | JMLR | Fitted Q-iteration with regression trees | [1307-1308]() |
| 2005 | Neural Fitted Q Iteration (Riedmiller) | ECML | Neural network for fitted Q-iteration | [1309-1310]() |
| 2012 | Off-Policy Actor-Critic (Degris et al.) | ICML | Off-policy policy gradient framework | [1303-1304]() |
| 2019 | BCQ (Fujimoto et al.) | ICML | Batch-constrained Q-learning; named the extrapolation-error problem | [1271-1272]() |
| 2019 | BEAR (Kumar et al.) | NeurIPS | Support-constrained policy via kernel MMD | [1269-1270]() |
| 2019 | BRAC (Wu et al.) | arXiv | Behavior-regularized actor-critic family | [1261-1262]() |
| 2020 | CQL (Kumar et al.) | NeurIPS | Conservative Q-values via explicit OOD penalty | [1227-1228]() |
| 2020 | MOPO (Yu et al.) | NeurIPS | Uncertainty-penalized model rollouts | [1231-1232]() |
| 2020 | MOReL (Kidambi et al.) | NeurIPS | USAD halting; pessimistic model-based planning | [1233-1234]() |
| 2021 | TD3+BC (Fujimoto & Gu) | NeurIPS | Minimalist BC regularization term | [1057-1058]() |
| 2021 | Decision Transformer (Chen et al.) | NeurIPS | Return-conditioned causal transformer | [1023-1024]() |
| 2021 | Trajectory Transformer (Janner et al.) | NeurIPS | Sequence modeling + beam-search planning | [1069-1070]() |
| 2021 | COMBO (Yu et al.) | NeurIPS | CQL-style conservatism over model rollouts | [1089-1090]() |
| 2021 | OptiDICE (Lee et al.) | ICML | Stationary distribution correction for offline RL | [1121-1122]() |
| 2022 | IQL (Kostrikov et al.) | ICLR | In-sample expectile regression; never queries OOD actions | [897-898]() |
| 2023 | Diffusion Policies (Wang et al.) | ICLR | Diffusion model as expressive policy class | [557-558]() |

Sources: [README.md:897-898](), [README.md:1023-1024](), [README.md:1057-1058](), [README.md:1069-1070](), [README.md:1089-1090](), [README.md:1121-1122](), [README.md:1227-1234](), [README.md:1261-1262](), [README.md:1269-1272](), [README.md:1303-1312](), [README.md:557-558]()

---

## Methodological Taxonomy

The section contains no internal sub-headings. The following taxonomy is imposed editorially to aid navigation.

**Figure: Methodological Categories Mapped to README.md Line Ranges**

```mermaid
graph LR
    TM["### Offline RL: Theory/Methods\nREADME.md:80-1312"]

    TM --> CONS["Conservative / Pessimism-Based\nCQL README.md:1227-1228\nBEAR README.md:1269-1270\nIQL README.md:897-898"]
    TM --> MODEL["Model-Based Offline RL\nMOPO README.md:1231-1232\nCOMBO README.md:1089-1090\nRAMBO-RL README.md:797-798"]
    TM --> SEQ["Sequence Modeling\nDecision Transformer README.md:1023-1024\nTrajectory Transformer README.md:1069-1070\nQ-Transformer README.md:199-200"]
    TM --> DIFF["Diffusion-Based Policies\nDiffusion Policies README.md:557-558\nDecision Diffuser README.md:521-522\nIDQL README.md:285-286"]
    TM --> DICE["DICE Methods\nOptiDICE README.md:1121-1122\nCOptiDICE README.md:883-884\nAlberDICE README.md:377-378"]
    TM --> SAFE["Safe / Constrained Offline RL\nCPQ README.md:997-998\nVOCE README.md:435-436\nSaFormer README.md:325-326"]
    TM --> HYBER["Offline-to-Online / Hybrid\nAWAC README.md:1169-1170\nCal-QL README.md:383-384\nHybrid RL README.md:551-552"]
    TM --> MULTI["Multi-Agent Offline RL\nOMAR README.md:849-850\nAlberDICE README.md:377-378\nOff-Grid MARL README.md:319-320"]
    TM --> META["Offline Meta-RL\nMACAW README.md:1131-1132\nMetaDiffuser README.md:477-478"]
    TM --> RLHF["RLHF / Preference-Based\nPreference Transformer README.md:579-580\nRAFT README.md:293-294"]
    TM --> THEORY["Theoretical Foundations\nPessimism Efficiency README.md:1107-1108\nLower Bounds README.md:1127-1128"]
```

Sources: [README.md:80-1312]()

---

### Conservative and Pessimism-Based Methods

This is the largest sub-family. These algorithms counter distributional shift — the mismatch between the behavior policy and the learned policy — by penalizing or avoiding out-of-distribution (OOD) state-action pairs.

**Figure: Conservative Method Lineage**

```mermaid
graph LR
    BCQ["BCQ\nREADME.md:1271-1272\nICML 2019"]
    BEAR["BEAR\nREADME.md:1269-1270\nNeurIPS 2019"]
    CQL["CQL\nREADME.md:1227-1228\nNeurIPS 2020"]
    TD3BC["TD3+BC\nREADME.md:1057-1058\nNeurIPS 2021"]
    IQL["IQL\nREADME.md:897-898\nICLR 2022"]
    MCQ["MCQ\nREADME.md:805-806\nNeurIPS 2022"]
    CALQL["Cal-QL\nREADME.md:383-384\nNeurIPS 2023"]
    XQL["XQL\nREADME.md:525-526\nICLR 2023"]

    BCQ -->|"support constraint"| BEAR
    BCQ -->|"Q-value penalty"| CQL
    CQL -->|"simplified"| TD3BC
    CQL -->|"in-sample only"| IQL
    CQL -->|"mild constraint"| MCQ
    IQL -->|"offline pretraining"| CALQL
    CQL -->|"MaxEnt variant"| XQL
```

Sources: [README.md:525-526](), [README.md:805-806](), [README.md:897-898](), [README.md:1057-1058](), [README.md:1227-1228](), [README.md:1269-1272](), [README.md:383-384]()

Key entries beyond foundational papers:

| Algorithm | Venue | Key Technique | README.md Lines |
|-----------|-------|---------------|-----------------|
| RORL | NeurIPS 2022 | Conservative smoothing for robustness to data corruption | [781-782]() |
| MCQ (Mildly Conservative Q) | NeurIPS 2022 | Relax conservatism to avoid over-pessimism | [805-806]() |
| APAC | arXiv 2023 | Authorized-probability-controlled actor-critic | [327-328]() |
| Contextual Conservative Q | arXiv 2023 | Context-aware Q-value constraint | [339-340]() |
| Supported Value Regularization | NeurIPS 2023 | Value regularization within support | [351-352]() |
| SPQR | NeurIPS 2023 | Spiked random model for Q-ensemble independence | [345-346]() |

Sources: [README.md:327-328](), [README.md:339-340](), [README.md:345-346](), [README.md:351-352](), [README.md:781-782](), [README.md:805-806]()

---

### Model-Based Offline RL

These methods learn a dynamics model from the offline dataset and generate synthetic rollouts for policy training. The central challenge is preventing over-exploitation of model errors, addressed via uncertainty quantification and pessimism.

| Algorithm | Venue | Key Mechanism | README.md Lines |
|-----------|-------|---------------|-----------------|
| MOPO | NeurIPS 2020 | Reward penalty = uncertainty (ensemble std) | [1231-1232]() |
| MOReL | NeurIPS 2020 | USAD halting; absorbing pessimistic states | [1233-1234]() |
| COMBO | NeurIPS 2021 | CQL penalty applied over model rollouts | [1089-1090]() |
| RAMBO-RL | NeurIPS 2022 | Adversarial model training for provable pessimism | [797-798]() |
| MOBILE (Model-Bellman Inconsistency) | ICML 2023 | Bellman inconsistency as uncertainty signal | [469-470]() |
| DOMAIN | arXiv 2023 | Mildly conservative Bellman operator | [201-202]() |
| MICRO | arXiv 2023 | Conservative Bellman operator | [125-126]() |
| ARMOR | arXiv 2022 | Model-based framework improving arbitrary baselines | [639-640]() |
| Deep autoregressive density nets | arXiv 2024 | Autoregressive density model vs. neural ensembles | [87-88]() |

Sources: [README.md:87-88](), [README.md:125-126](), [README.md:201-202](), [README.md:469-470](), [README.md:639-640](), [README.md:797-798](), [README.md:1089-1090](), [README.md:1231-1234]()

---

### Sequence Modeling and Transformer-Based Methods

These papers reformulate offline RL as supervised sequence-to-sequence prediction, avoiding Bellman backups entirely. The Decision Transformer and Trajectory Transformer are the two originating entries; a large tree of variants follows.

**Figure: Decision Transformer Variant Tree**

```mermaid
graph TD
    DT["Decision Transformer\nREADME.md:1023-1024\nNeurIPS 2021"]
    TT["Trajectory Transformer\nREADME.md:1069-1070\nNeurIPS 2021"]

    DT -->|"Q-value guidance"| QDTQ["Q-learning DT\nREADME.md:493-494\nICML 2023"]
    DT -->|"hindsight relabeling"| GDT["Generalized DT\nREADME.md:915-916\nICLR 2022"]
    DT -->|"hierarchical skills"| HDT["Hierarchical DT\nREADME.md:137-138\narXiv 2023"]
    DT -->|"critic guidance"| CDT["Critic-Guided DT\nREADME.md:113-114\nAAAI 2024"]
    DT -->|"elastic return"| EDT["Elastic DT\nREADME.md:227-228\narXiv 2023"]
    DT -->|"few-shot prompting"| PDT["Prompting DT\nREADME.md:867-868\nICML 2022"]
    DT -->|"multi-game scaling"| MGDT["Multi-Game DT\nREADME.md:713-714\narXiv 2022"]
    DT -->|"safety constraints"| CSDT["Constrained DT\nREADME.md:467-468\nICML 2023"]
    DT -->|"online adaptation"| ODT["Online DT\nREADME.md:751-752\narXiv 2022"]
    DT -->|"autoregressive Q"| QT["Q-Transformer\nREADME.md:199-200\narXiv 2023"]
    TT -->|"multi-task"| STT["Switch Trajectory Transformer\nREADME.md:135-136\narXiv 2023"]
    TT -->|"bootstrapped synthesis"| BTT["Bootstrapped Transformer\nREADME.md:807-808\nNeurIPS 2022"]
```

Sources: [README.md:113-114](), [README.md:135-136](), [README.md:137-138](), [README.md:199-200](), [README.md:227-228](), [README.md:467-468](), [README.md:493-494](), [README.md:713-714](), [README.md:751-752](), [README.md:807-808](), [README.md:867-868](), [README.md:915-916](), [README.md:1023-1024](), [README.md:1069-1070]()

---

### Diffusion Model-Based Methods

Diffusion models have been increasingly applied as expressive policy representations, conditional planners, and trajectory stitchers. The bulk of these entries date from 2022–2024.

| Algorithm | Venue | Role of Diffusion | README.md Lines |
|-----------|-------|------------------|-----------------|
| Diffusion Policies | ICLR 2023 | Action-generation policy parameterization | [557-558]() |
| Decision Diffuser (Is Conditional Generative Modeling...) | ICLR 2023 | Conditional trajectory generation | [521-522]() |
| IDQL | arXiv 2023 | IQL actor replaced with diffusion policy | [285-286]() |
| Fighting Uncertainty (SfBC) | arXiv 2023 | Score matching to avoid OOD regions | [235-236]() |
| CEP (Contrastive Energy Prediction) | ICML 2023 | Energy-guided diffusion sampling | [455-456]() |
| Hierarchical Diffusion | ICML 2023 | Hierarchical latent trajectory generation | [439-440]() |
| DiffCPS | arXiv 2023 | Constrained policy search via diffusion | [175-176]() |
| Efficient Diffusion Policies (EDP) | NeurIPS 2023 | Computationally efficient diffusion policy | [381-382]() |
| MetaDiffuser | ICML 2023 | Diffusion conditional planner for offline meta-RL | [477-478]() |
| Reasoning with Latent Diffusion | arXiv 2023 | Latent diffusion for planning | [187-188]() |
| DiffStitch | arXiv 2024 | Trajectory stitching via diffusion | [85-86]() |

Sources: [README.md:85-86](), [README.md:175-176](), [README.md:187-188](), [README.md:235-236](), [README.md:285-286](), [README.md:381-382](), [README.md:439-440](), [README.md:455-456](), [README.md:477-478](), [README.md:521-522](), [README.md:557-558]()

---

### Distribution Correction Estimation (DICE) Methods

DICE-based methods formulate offline RL as optimization over a stationary distribution correction ratio. They provide principled approaches to both policy optimization and imitation learning from observations.

| Algorithm | Venue | Key Contribution | README.md Lines |
|-----------|-------|-----------------|-----------------|
| AlgaeDICE | arXiv 2019 | Policy gradient from arbitrary experience via DICE | [1267-1268]() |
| OptiDICE | ICML 2021 | Offline policy optimization via stationary dist. correction | [1121-1122]() |
| COptiDICE | ICLR 2022 | Constrained offline RL via DICE | [883-884]() |
| LobsDICE | NeurIPS 2022 | Offline learning from observation (no action labels) | [809-810]() |
| SafeDICE | NeurIPS 2023 | Safe offline imitation with non-preferred demos | [437-438]() |
| AlberDICE | NeurIPS 2023 | Multi-agent offline RL via alternating dist. correction | [377-378]() |

Sources: [README.md:377-378](), [README.md:437-438](), [README.md:809-810](), [README.md:883-884](), [README.md:1121-1122](), [README.md:1267-1268]()

---

### Safe and Constrained Offline RL

These papers extend offline RL to settings requiring satisfaction of safety or resource constraints, either encoded as cost functions or hard feasibility conditions.

Representative entries:

- **CPQ** – Constraints Penalized Q-Learning for Safe Offline RL: [README.md:997-998]()
- **COptiDICE** – Constrained stationary distribution correction: [README.md:883-884]()
- **VOCE** – Variational optimization with conservative estimation: [README.md:435-436]()
- **SaFormer** – Conditional sequence modeling for safe offline RL: [README.md:325-326]()
- **Safe Offline RL with Feasibility-Guided Diffusion Model**: [README.md:109-110]()
- **Constrained Decision Transformer** – Safe constraint-conditioned DT: [README.md:467-468]()
- **A Primal-Dual-Critic Algorithm for Offline Constrained RL**: [README.md:245-246]()
- **Safe Offline RL with Real-Time Budget Constraints**: [README.md:443-444]()
- **Multi-Objective SPIBB** – Seldonian offline policy improvement with safety: [README.md:1067-1068]()

Sources: [README.md:109-110](), [README.md:245-246](), [README.md:325-326](), [README.md:435-436](), [README.md:443-444](), [README.md:467-468](), [README.md:883-884](), [README.md:997-998](), [README.md:1067-1068]()

---

### Offline-to-Online and Hybrid Methods

These papers address the transition from offline pretraining to online fine-tuning, or provide theoretical guarantees for combining offline and online data.

| Algorithm | Venue | Strategy | README.md Lines |
|-----------|-------|----------|-----------------|
| AWAC | arXiv 2020 | Advantage-weighted actor-critic for online fine-tuning | [1169-1170]() |
| Offline-to-Online via Balanced Replay (PBRL) | arXiv 2021 | Pessimistic Q-ensemble + balanced replay buffer | [1003-1004]() |
| Hybrid RL | ICLR 2023 | Formal sample efficiency guarantees for offline + online | [551-552]() |
| Cal-QL | NeurIPS 2023 | Calibrated offline pretraining for efficient fine-tuning | [383-384]() |
| Policy Expansion | ICLR 2023 | Expand offline policy with new online components | [589-590]() |
| H2O+ | arXiv 2023 | Hybrid offline-and-online RL with dynamics gaps | [197-198]() |
| Uni-O4 | arXiv 2023 | Multi-step on-policy optimization unifying both regimes | [143-144]() |
| Jump-Start RL | ICML 2023 | Offline policy as online RL initialization | [495-496]() |
| Ensemble-based Offline-to-Online | arXiv 2023 | Pessimistic pre-training + optimistic exploration | [249-250]() |
| Efficient Online RL with Offline Data (RLPD) | ICML 2023 | Efficient online RL augmented with offline replay | [461-462]() |

Sources: [README.md:143-144](), [README.md:197-198](), [README.md:249-250](), [README.md:383-384](), [README.md:461-462](), [README.md:495-496](), [README.md:551-552](), [README.md:589-590](), [README.md:1003-1004](), [README.md:1169-1170]()

---

### Multi-Agent Offline RL

These papers handle offline RL under the multi-agent setting, covering cooperative, competitive, and mixed scenarios.

Representative entries:

- **Believe What You See** – Implicit constraint for offline MARL: [README.md:1063-1064]()
- **OMAR** (Plan Better Amid Conservatism) – Offline MARL with actor rectification: [README.md:849-850]()
- **Off-the-Grid MARL** – Dataset generation framework for cooperative offline MARL: [README.md:319-320]()
- **Offline MARL with Implicit Global-to-Local Value Regularization**: [README.md:369-370]()
- **AlberDICE** – Alternating stationary distribution correction for multi-agent: [README.md:377-378]()
- **Counterfactual Conservative Q-Learning for Offline MARL**: [README.md:419-420]()
- **Conservative Offline Policy Adaptation in Multi-Agent Games**: [README.md:395-396]()
- **Offline Multi-Agent RL with Knowledge Distillation**: [README.md:835-836]()

Sources: [README.md:319-320](), [README.md:369-370](), [README.md:377-378](), [README.md:395-396](), [README.md:419-420](), [README.md:835-836](), [README.md:849-850](), [README.md:1063-1064]()

---

### Offline Meta-Reinforcement Learning

These papers combine meta-learning with offline RL constraints, targeting fast adaptation to new tasks from fixed multi-task datasets.

| Algorithm | Venue | Approach | README.md Lines |
|-----------|-------|----------|-----------------|
| MACAW (Offline Meta-RL with Advantage Weighting) | ICML 2021 | Advantage-weighted regression for meta-RL | [1131-1132]() |
| Efficient Fully-Offline Meta-RL (FOCAL) | ICLR 2021 | Distance metric learning + behavior regularization | [1141-1142]() |
| Offline Meta-RL Identifiability (OMRL) | NeurIPS 2021 | Identifiability challenges; dataset collection strategies | [1075-1076]() |
| Model-Based Offline Meta-RL with Regularization | ICLR 2022 | Model-based + offline meta-RL regularization | [917-918]() |
| Offline Meta-RL with In-Distribution Online Adaptation | ICML 2023 | Context adaptation without OOD shift | [513-514]() |
| MetaDiffuser | ICML 2023 | Diffusion model as conditional meta-RL planner | [477-478]() |
| Context Shift Reduction for Offline Meta-RL | arXiv 2023 | Reduces context distribution mismatch | [141-142]() |
| Towards Information Theoretic Framework for Offline Meta-RL | arXiv 2024 | Information-theoretic treatment | [83-84]() |

Sources: [README.md:83-84](), [README.md:141-142](), [README.md:477-478](), [README.md:513-514](), [README.md:917-918](), [README.md:1075-1076](), [README.md:1131-1132](), [README.md:1141-1142]()

---

### RLHF and Preference-Based Offline RL

A growing sub-area incorporating human preferences or feedback as reward signals in the offline RL setting. Closely related to large language model alignment work.

Representative entries:

- **Provable Offline RL with Human Feedback**: [README.md:267-268]()
- **RL with Human Feedback: Learning Dynamic Choices via Pessimism**: [README.md:263-264]()
- **Preference Transformer** – Transformer modeling of human preferences: [README.md:579-580]()
- **RAFT: Reward Ranked Fine-Tuning for Foundation Models**: [README.md:293-294]()
- **Efficient Two-Phase Offline Deep RL from Preference Feedback**: [README.md:101-102]()
- **Deploying Offline RL with Human Feedback**: [README.md:309-310]()
- **Is RLHF More Difficult than Standard RL?**: [README.md:231-232]()

Sources: [README.md:101-102](), [README.md:231-232](), [README.md:263-264](), [README.md:267-268](), [README.md:293-294](), [README.md:309-310](), [README.md:579-580]()

---

### Theoretical Foundations

This sub-area provides formal statistical and computational guarantees. Papers address sample complexity, minimax optimality, linear and neural function approximation, partial coverage, and distributional robustness.

| Theme | Representative Paper | Venue | README.md Lines |
|-------|---------------------|-------|-----------------|
| Exponential hardness of batch RL | Exponential Lower Bounds for Batch RL (Zanette) | ICML 2021 | [1127-1128]() |
| Pessimism is provably efficient | Is Pessimism Provably Efficient for Offline RL? (Jin et al.) | ICML 2021 | [1107-1108]() |
| Bellman-consistent pessimism | Bellman-Consistent Pessimism (Xie et al.) | NeurIPS 2021 | [1095-1096]() |
| Linear function approximation | Statistical Limits with Linear Function Approx (Wang et al.) | ICLR 2021 | [1145-1146]() |
| Near-optimal offline RL | Near-Optimal Offline RL via Double Variance Reduction (Yin et al.) | NeurIPS 2021 | [1093-1094]() |
| Horizon-free bounds | Nearly Horizon-Free Offline RL (Ren et al.) | NeurIPS 2021 | [1077-1078]() |
| Partial coverage | Pessimistic Model-Based Under Partial Coverage (Uehara & Sun) | ICLR 2022 | [877-878]() |
| Neural function approximation | Neural Network Approximation for Pessimistic Offline RL | AAAI 2024 | [117-118]() |
| Distributional robustness | Double Pessimism for Distributionally Robust Offline RL | NeurIPS 2023 | [375-376]() |
| Partial observability | Pessimism in POMDPs (Lu et al.) | ICLR 2023 | [573-574]() |
| Instance-dependent bounds | On Instance-Dependent Bounds (Nguyen-Tang et al.) | AAAI 2023 | [601-602]() |
| Goal-conditioned RL theory | Provably Efficient Offline Goal-Conditioned RL (Zhu & Zhang) | NeurIPS 2023 | [391-392]() |

Sources: [README.md:117-118](), [README.md:375-376](), [README.md:391-392](), [README.md:573-574](), [README.md:601-602](), [README.md:877-878](), [README.md:1077-1078](), [README.md:1093-1096](), [README.md:1107-1108](), [README.md:1127-1128](), [README.md:1145-1146]()

---

## Key Algorithmic Concepts Quick Reference

The following table summarizes the primary challenges in offline RL and the corresponding approaches cataloged in this section.

| Challenge | Approach | Representative Entry (README.md) |
|-----------|----------|-----------------------------------|
| OOD action overestimation | Q-value penalization (CQL) | [1227-1228]() |
| OOD action overestimation | Support constraints (BEAR) | [1269-1270]() |
| OOD action overestimation | Behavioral cloning regularization (TD3+BC) | [1057-1058]() |
| OOD action overestimation | In-sample only (IQL) | [897-898]() |
| Model error exploitation | Uncertainty-penalized rollouts (MOPO) | [1231-1232]() |
| Model error exploitation | Adversarial dynamics (RAMBO-RL) | [797-798]() |
| Policy expressiveness | Diffusion policy representation | [557-558]() |
| Long-horizon credit assignment | Sequence modeling (Decision Transformer) | [1023-1024]() |
| Safety constraints | Constrained Q-learning (CPQ) | [997-998]() |
| Limited data | Counterfactual augmentation (MoCoDA) | [821-822]() |
| Offline → Online transfer | Offline pretraining + fine-tuning (Cal-QL) | [383-384]() |
| Multi-task generalization | Scaling offline Q (Multi-Game DT, Q-Transformer) | [713-714](), [199-200]() |
| Distributional robustness | Distributionally robust offline RL | [375-376]() |
| Partial observability | Pessimism in POMDPs | [573-574]() |

Sources: [README.md:80-1312]()

---

## Publication Statistics

**Approximate paper counts by publication venue:**

| Venue | Count |
|-------|-------|
| NeurIPS | ~130 |
| ICML | ~100 |
| ICLR | ~90 |
| arXiv (preprint only) | ~200 |
| AAAI | ~15 |
| CoRL | ~15 |
| AAMAS, ECML, IJCAI, etc. | ~10 |

**Approximate paper counts by publication year:**

| Year | Count |
|------|-------|
| 2024 | ~20 |
| 2023 | ~220 |
| 2022 | ~120 |
| 2021 | ~100 |
| 2020 | ~30 |
| 2019 | ~10 |
| 2018 and earlier | ~10 |

Sources: [README.md:80-1312]()

---

## Relationship to Other Sections

```mermaid
graph LR
    TM["### Offline RL: Theory/Methods\nREADME.md:80-1312"]

    TM -->|"evaluated by datasets and\nempirical comparisons"| BE["### Offline RL: Benchmarks/Experiments\nREADME.md:1314-1390"]
    TM -->|"deployed in real-world domains"| APP["### Offline RL: Applications\nREADME.md:1392-1646"]
    TM -->|"surveyed and contextualized by"| REV["#### Offline RL (Reviews)\nREADME.md:44-55"]
    TM -->|"complements with evaluation methods"| OPE["#### OPE: Reinforcement Learning\nREADME.md:1779+"]
```

Sources: [README.md:44-55](), [README.md:80-1312](), [README.md:1314-1390](), [README.md:1392-1646]()

---

# Page: Offline RL: Benchmarks and Experiments

# Offline RL: Benchmarks and Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the **Offline RL: Benchmarks/Experiments** section of the `awesome-offline-rl` repository. It catalogs papers that introduce standardized datasets, benchmark environments, evaluation frameworks, experimental libraries, and empirical comparative studies specifically for offline reinforcement learning.

This section is distinct from:
- **Theory and Methods** (see [2.2](#2.2)) — algorithmic contributions and theoretical analysis
- **Applications** (see [2.4](#2.4)) — domain-specific uses of offline RL in healthcare, robotics, recommender systems, etc.
- **OPE/OPL Benchmarks** (see [3.5](#3.5)) — benchmarks focused on off-policy evaluation and learning

The benchmark papers here focus on enabling reproducible offline RL research by providing: shared datasets, standardized environments, reusable software libraries, and rigorous empirical comparisons of existing methods.

---

## Location in Repository

All benchmark entries appear in a single contiguous block in `README.md` under the heading `### Offline RL: Benchmarks/Experiments`.

**Entry format** (same as all papers in the repo):

```
- [title](paper link) [links]
  - author1, author2, and author3. venue, year.
```

See [README.md:11-15]() for the canonical format definition. Code/dataset/website links are inline after the title when available.

Sources: [README.md:1-15](), [README.md:1314-1391]()

---

## Taxonomy of Benchmark Paper Types

The following diagram maps the logical categories of benchmark papers to representative entries in `README.md`.

**Diagram: Benchmark Paper Categories Mapped to README Entries**

```mermaid
graph TD
    BENCH["Offline RL: Benchmarks/Experiments\n[README.md:1314-1391]"]

    BENCH --> DATASETS["Datasets &\nEnvironments"]
    BENCH --> LIBRARIES["Software Libraries\n& Frameworks"]
    BENCH --> EMPIRICAL["Empirical &\nComparative Studies"]
    BENCH --> SPECIALIZED["Specialized\nBenchmarks"]
    BENCH --> SECURITY["Security &\nAudit"]

    DATASETS --> D4RL["D4RL\n[README.md:1385-1386]"]
    DATASETS --> RLUNPLUGGED["RL Unplugged\n[README.md:1387-1388]"]
    DATASETS --> NEORL["NeoRL\n[README.md:1361-1362]"]
    DATASETS --> EXORL["ExORL\n[README.md:1349-1350]"]
    DATASETS --> REALDATA["Real World Offline RL\n[README.md:1339-1340]"]

    LIBRARIES --> D3RLPY["d3rlpy\n[README.md:1371-1372]"]
    LIBRARIES --> CORL["CORL\n[README.md:1331-1332]"]
    LIBRARIES --> RLDS["RLDS\n[README.md:1379-1380]"]

    EMPIRICAL --> BATCHBENCH["Benchmarking Batch\nDeep RL Algorithms\n[README.md:1389-1390]"]
    EMPIRICAL --> DATASETCHAR["Understanding Dataset\nCharacteristics\n[README.md:1373-1374]"]
    EMPIRICAL --> CLOSERLOOK["A Closer Look at\nOffline RL Agents\n[README.md:1363-1364]"]
    EMPIRICAL --> SHOWINGWORK["Showing Your\nOffline RL Work\n[README.md:1369-1370]"]

    SPECIALIZED --> SAFEBENCH["Safe RL Datasets\n[README.md:1323-1324]"]
    SPECIALIZED --> HOKOFF["Hokoff / Honor of Kings\n[README.md:1329-1330]"]
    SPECIALIZED --> NETHACK["Dungeons and Data\n[README.md:1359-1360]"]
    SPECIALIZED --> ROBOTBENCH["Real-Robot Hardware\n[README.md:1333-1334]"]
    SPECIALIZED --> LMRLGYM["LMRL Gym\n[README.md:1319-1320]"]

    SECURITY --> ORLAUDITOR["ORL-AUDITOR\n[README.md:1315-1316]"]
    SECURITY --> BACKDOOR["Mind Your Data!\n[README.md:1341-1342]"]
```

Sources: [README.md:1314-1391]()

---

## Entry Format and Linked Artifacts

Many benchmark entries include supplementary links beyond the paper itself. The following diagram shows the artifact types that appear in this section.

**Diagram: Paper Entry Structure for Benchmark Papers**

```mermaid
graph LR
    ENTRY["Paper Entry\n[README.md:11-15]"]
    ENTRY --> TITLE["Title\n(arXiv / venue link)"]
    ENTRY --> SUPPLEMENTAL["Supplemental Links"]
    ENTRY --> META["Author / Venue / Year"]

    SUPPLEMENTAL --> CODE["code\ne.g. github.com/corl-team/CORL\ngithub.com/takuseno/d3rlpy\ngithub.com/rail-berkeley/d4rl\ngithub.com/google-research/rlds\ngithub.com/denisyarats/exorl"]
    SUPPLEMENTAL --> DATASET["dataset\ne.g. d4rl datasets\nrl_unplugged GCS bucket\ntrifinger_rl_datasets"]
    SUPPLEMENTAL --> WEBSITE["website\ne.g. sites.google.com/view/d4rl\npolixir.ai/research/neorl\nsites.google.com/view/real-orl"]
    SUPPLEMENTAL --> BLOG["blog"]
```

Sources: [README.md:1314-1391]()

---

## Foundational Datasets

These papers introduced the most widely cited offline RL datasets and are referenced extensively in the theory/methods section (see [2.2](#2.2)).

| Paper | Venue / Year | Dataset / Code | Coverage |
|---|---|---|---|
| **D4RL** — Fu et al. | arXiv, 2020 | `github.com/rail-berkeley/d4rl` | MuJoCo locomotion, Antmaze, Adroit, Kitchen |
| **RL Unplugged** — Gulcehre et al. | NeurIPS, 2020 | `github.com/deepmind/deepmind-research/rl_unplugged` | Atari, DM Control Suite, DM Lab, Real-World RL |
| **NeoRL** — Qin et al. | NeurIPS, 2022 | `agit.ai/Polixir/neorl` | Near real-world tasks (finance, logistics, health) |
| **ExORL** — Yarats et al. | arXiv, 2022 | `github.com/denisyarats/exorl` | DMControl with exploratory data |
| **Real World Offline RL** — Zhou et al. | arXiv, 2022 | `sites.google.com/view/real-orl` | Real robot manipulation |

Sources: [README.md:1385-1390](), [README.md:1361-1362](), [README.md:1349-1350](), [README.md:1339-1340]()

---

## Software Libraries and Frameworks

These papers describe reusable software infrastructure for offline RL research.

**Diagram: Software Library Entry Points in README**

```mermaid
graph TD
    SW["Software Entries\n[README.md:1371-1382]"]

    SW --> D3RLPY["d3rlpy\n[README.md:1371-1372]\ngithub.com/takuseno/d3rlpy\nJMLR 2022"]
    SW --> CORL["CORL\n[README.md:1331-1332]\ngithub.com/corl-team/CORL\nNeurIPS 2023"]
    SW --> RLDS["RLDS\n[README.md:1379-1380]\ngithub.com/google-research/rlds\nNeurIPS 2021"]

    D3RLPY --> D3DESC["Offline deep RL library\nUnified API for CQL, TD3+BC,\nIQL, Decision Transformer, etc."]
    CORL --> CORLDESC["Research-oriented offline RL library\nReproducible baselines\n(Denis Tarasov et al.)"]
    RLDS --> RLDSDESC["Ecosystem for dataset generation,\nsharing, and consumption in RL\n(Google Research)"]
```

| Library | Paper Venue | GitHub | Role |
|---|---|---|---|
| `d3rlpy` | JMLR, 2022 | `takuseno/d3rlpy` | Production-grade offline RL training library |
| `CORL` | NeurIPS, 2023 | `corl-team/CORL` | Research-oriented, reproducible baselines |
| `RLDS` | NeurIPS, 2021 | `google-research/rlds` | Dataset format, generation, and sharing standard |

Sources: [README.md:1331-1332](), [README.md:1371-1372](), [README.md:1379-1380]()

---

## Empirical and Comparative Studies

These papers do not introduce new algorithms or datasets but instead perform systematic empirical analysis of existing offline RL methods.

| Paper | Venue / Year | Focus |
|---|---|---|
| **Benchmarking Batch Deep RL Algorithms** — Fujimoto et al. | arXiv, 2019 | First large-scale empirical comparison of batch RL methods |
| **Understanding Effects of Dataset Characteristics** — Schweighofer et al. | arXiv, 2021 | Dataset quality metrics and their effect on policy quality (`github.com/ml-jku/OfflineRL`) |
| **Interpretable Performance Analysis** — Xi et al. | arXiv, 2021 | Dataset-perspective analysis of offline RL performance |
| **Comparison and Unification of Three Regularization Methods** — Rathnam et al. | arXiv, 2021 | Comparative study of behavioral cloning, CQL, and BRAC-style methods |
| **An Empirical Study of Implicit Regularization** — Gulcehre et al. | arXiv, 2022 | Implicit regularization effects in deep offline RL |
| **A Closer Look at Offline RL Agents** — Fu et al. | NeurIPS, 2022 | Fine-grained behavioral analysis of trained agents |
| **Showing Your Offline RL Work** — Kurenkov & Kolesnikov | ICML, 2022 | Argues that online evaluation budget critically affects benchmark conclusions |
| **Improving and Benchmarking Offline RL Algorithms** — Kang et al. | arXiv, 2023 | Algorithmic improvements + systematic benchmark evaluation |
| **Comparing Model-free and Model-based Algorithms** — Swazinna et al. | arXiv, 2022 | Head-to-head empirical comparison on industrial benchmark |

Sources: [README.md:1345-1378](), [README.md:1389-1390]()

---

## Specialized and Domain-Specific Benchmarks

### Real-Robot and Robotics

| Paper | Venue / Year | Dataset / Code |
|---|---|---|
| **Benchmarking Offline RL on Real-Robot Hardware** — Gürtler et al. | ICLR, 2023 | `github.com/rr-learning/trifinger_rl_datasets` |
| **Train Offline, Test Online** — Zhou et al. | ICRA, 2023 | Real robot manipulation |
| **Robotic Manipulation Datasets for Offline Compositional RL** — Hussing et al. | arXiv, 2023 | Compositional manipulation tasks |
| **Real World Offline RL with Realistic Data Source** — Zhou et al. | arXiv, 2022 | `sites.google.com/view/real-orl` |

Sources: [README.md:1321-1340]()

### Safe Offline RL

| Paper | Venue / Year | Notes |
|---|---|---|
| **Datasets and Benchmarks for Offline Safe RL** — Liu et al. | arXiv, 2023 | Safety-constrained MuJoCo tasks with constraint violations |

Sources: [README.md:1323-1324]()

### Game and Large-Scale Environments

| Paper | Venue / Year | Environment |
|---|---|---|
| **Hokoff** — Qu et al. | NeurIPS, 2023 | Honor of Kings (large-scale MOBA game) |
| **Dungeons and Data** — Hambro et al. | NeurIPS, 2022 | NetHack (large-scale roguelike game) |
| **LMRL Gym** — Abdulhai et al. | arXiv, 2023 | Multi-turn RL with language models |

Sources: [README.md:1319-1320](), [README.md:1329-1330](), [README.md:1359-1360]()

### Preference-Based and Human Feedback

| Paper | Venue / Year | Notes |
|---|---|---|
| **Benchmarks and Algorithms for Offline Preference-Based Reward Learning** — Shin et al. | arXiv, 2023 | Datasets with human preference annotations |

Sources: [README.md:1327-1328]()

### Building and Industrial

| Paper | Venue / Year | Notes |
|---|---|---|
| **B2RL** — Liu et al. | arXiv, 2022 | Building batch RL dataset (HVAC control) |

Sources: [README.md:1343-1344]()

---

## Security and Auditing Papers

Two papers address adversarial concerns with offline RL datasets themselves, rather than algorithm robustness.

| Paper | Venue / Year | Focus |
|---|---|---|
| **ORL-AUDITOR** — Du et al. | NDSS, 2024 | Dataset auditing: detecting unauthorized use of offline RL datasets |
| **Mind Your Data! Hiding Backdoors in Offline RL Datasets** — Gong et al. | arXiv, 2022 | Backdoor attacks embedded in offline datasets |

Sources: [README.md:1315-1316](), [README.md:1341-1342]()

---

## Challenges and Data Exploration Papers

| Paper | Venue / Year | Notes |
|---|---|---|
| **Challenges and Opportunities in Offline RL from Visual Observations** — Lu et al. | arXiv, 2022 | Visual observations as a specific challenge dimension |
| **The Challenges of Exploration for Offline RL** — Lambert et al. | arXiv, 2022 | Exploration data generation as bottleneck |
| **Don't Change the Algorithm, Change the Data (ExORL)** — Yarats et al. | arXiv, 2022 | `github.com/denisyarats/exorl`; argues data collection strategy dominates |
| **Data-Efficient Pipeline for Offline RL with Limited Data** — Nie et al. | NeurIPS, 2022 | Techniques for operating with small datasets |
| **Measuring Data Quality for Dataset Selection** — Swazinna et al. | IEEE SSCI, 2021 | Defines data quality metrics for offline RL |
| **Offline RL Hands-On** — Monier et al. | arXiv, 2020 | Practitioner-focused guide for getting started |

Sources: [README.md:1345-1384]()

---

## Relationship Between Datasets, Libraries, and Algorithms

The diagram below shows how the primary benchmark artifacts are consumed by the broader offline RL ecosystem.

**Diagram: Benchmark Artifact Dependency Flow**

```mermaid
flowchart TD
    subgraph "Dataset Papers"
        D4RL["D4RL\n[README.md:1385-1386]"]
        RLUNPLUGGED["RL Unplugged\n[README.md:1387-1388]"]
        NEORL["NeoRL\n[README.md:1361-1362]"]
        RLDS["RLDS\n[README.md:1379-1380]"]
    end

    subgraph "Library Papers"
        D3RLPY["d3rlpy\n[README.md:1371-1372]"]
        CORL["CORL\n[README.md:1331-1332]"]
    end

    subgraph "Consumers"
        THEORYMETHODS["Offline RL: Theory/Methods\n[README.md:80-1313]"]
        APPLICATIONS["Offline RL: Applications\n[README.md:1392-1647]"]
        EMPIRICAL["Empirical Studies\n[README.md:1345-1378]"]
    end

    D4RL -->|"provides datasets"| D3RLPY
    D4RL -->|"provides datasets"| CORL
    RLUNPLUGGED -->|"provides datasets"| D3RLPY
    RLDS -->|"data format"| RLUNPLUGGED
    D3RLPY -->|"trains algorithms from"| THEORYMETHODS
    CORL -->|"trains algorithms from"| THEORYMETHODS
    D4RL -->|"evaluated on"| EMPIRICAL
    NEORL -->|"evaluated on"| EMPIRICAL
    THEORYMETHODS -->|"methods transferred to"| APPLICATIONS
```

Sources: [README.md:80-1391]()

---

## Coverage by Year and Venue

| Year | Notable Entries | Key Venues |
|---|---|---|
| 2019 | Benchmarking Batch Deep RL | arXiv |
| 2020 | D4RL, RL Unplugged, Offline RL Hands-On | NeurIPS, arXiv |
| 2021 | RLDS, Dataset Characteristics study, Data Quality Measurement | NeurIPS, IEEE SSCI, arXiv |
| 2022 | d3rlpy, NeoRL, ExORL, Showing Your Work, Closer Look at Agents, B2RL, Mind Your Data! | JMLR, NeurIPS, ICML, arXiv |
| 2023 | CORL, Hokoff, Real-Robot Benchmarks, Safe RL Datasets, LMRL Gym, Preference Benchmarks | NeurIPS, ICLR, ICRA, arXiv |
| 2024 | ORL-AUDITOR, Pearl | NDSS, arXiv |

Sources: [README.md:1314-1391]()

---

## Summary of Key Entry Code Links

The following entries include explicit `[[code]]` or `[[dataset]]` links in the README:

| Entry | README Lines | Link Type |
|---|---|---|
| D4RL | [README.md:1385-1386]() | `code`, `website`, `blog` |
| RL Unplugged | [README.md:1387-1388]() | `code`, `dataset` |
| CORL | [README.md:1331-1332]() | `code` |
| d3rlpy | [README.md:1371-1372]() | `software` |
| RLDS | [README.md:1379-1380]() | `code` |
| ExORL | [README.md:1349-1350]() | `code` |
| NeoRL | [README.md:1361-1362]() | `website`, `code` |
| Real World Offline RL | [README.md:1339-1340]() | `website`, `dataset` |
| Offline Equilibrium Finding | [README.md:1353-1354]() | `code` |
| Dataset Characteristics | [README.md:1373-1374]() | `code` |
| Benchmarking Real-Robot | [README.md:1333-1334]() | `dataset` |

For open source tool implementations related to these benchmarks, also see [4.1](#4.1).

Sources: [README.md:1314-1391]()

---

# Page: Offline RL: Applications

# Offline RL: Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Offline RL: Applications** sub-section of the `awesome-offline-rl` repository. It catalogs papers that apply offline RL methodology to real-world problem domains: healthcare, robotics, autonomous driving, natural language processing and dialogue, recommender systems, energy systems, chip design, biological sequences, and others.

All content on this page is drawn from [README.md:1392-1647](), which contains approximately 127 paper entries.

For papers covering algorithmic and theoretical methods, see [Offline RL: Theory and Methods](#2.2).  
For papers introducing datasets, environments, or comparative evaluations, see [Offline RL: Benchmarks and Experiments](#2.3).  
For applications of off-policy *evaluation* specifically, see [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5).

---

## Location in README.md

The Applications sub-section is the fourth entry under the `Papers` → `Offline RL` branch.

**Diagram: README.md Section Structure (Code Entity Bridge)**

```mermaid
graph TD
    F["README.md"]
    S1["### Review/Survey/Position Papers<br/>(lines 43–79)"]
    S2["### Offline RL: Theory/Methods<br/>(lines 80–1313)"]
    S3["### Offline RL: Benchmarks/Experiments<br/>(lines 1314–1391)"]
    S4["### Offline RL: Applications<br/>(lines 1392–1647)"]
    S5["### Off-Policy Evaluation and Learning: Theory/Methods<br/>(lines 1648+)"]

    F --> S1
    F --> S2
    F --> S3
    F --> S4
    F --> S5

    S4 -->|"~127 entries"| E1["Robotics"]
    S4 -->|"~127 entries"| E2["Healthcare"]
    S4 -->|"~127 entries"| E3["NLP / Dialogue"]
    S4 -->|"~127 entries"| E4["Recommender Systems"]
    S4 -->|"~127 entries"| E5["Autonomous Driving"]
    S4 -->|"~127 entries"| E6["Energy / Smart Grid"]
    S4 -->|"~127 entries"| E7["Other Domains"]
```

Sources: [README.md:1392-1647](), [README.md:19-40]()

---

## Paper Entry Format

Every entry follows the template defined at [README.md:11-15]().

**Diagram: Entry Format → README.md Field Mapping (Code Entity Bridge)**

```mermaid
graph LR
    TEMPLATE["Entry template<br/>(README.md lines 11-15)"]
    TITLE["title<br/>markdown hyperlink<br/>e.g., [MOTO](arxiv url)"]
    LINKS["[links]<br/>optional supplementary<br/>e.g., [[code](github url)]"]
    AUTHORS["author1, author2, and author3"]
    VENUE["arXiv / conference / journal<br/>e.g., CoRL, NeurIPS, ICML"]
    YEAR["publication year<br/>e.g., 2024"]

    TEMPLATE --> TITLE
    TEMPLATE --> LINKS
    TEMPLATE --> AUTHORS
    TEMPLATE --> VENUE
    TEMPLATE --> YEAR
```

**Example entry** ([README.md:1393-1394]()):

```
- [MOTO: Offline Pre-training to Online Fine-tuning for Model-based Robot Learning](https://arxiv.org/abs/2401.03306)
  - Rafael Rafailov, Kyle Hatch, Victor Kolev, John D. Martin, Mariano Phielipp, and Chelsea Finn. arXiv, 2024.
```

Sources: [README.md:11-15](), [README.md:1393-1394]()

---

## Domain Taxonomy

**Diagram: Application Domain Overview**

```mermaid
graph TD
    APPS["Offline RL: Applications<br/>(README.md 1392–1647)"]

    HEALTH["Healthcare &<br/>Clinical Decision Making"]
    ROBOT["Robotics"]
    DRIVE["Autonomous Driving &<br/>Traffic Control"]
    NLP["NLP, Dialogue &<br/>Language Models"]
    RECSYS["Recommender Systems &<br/>E-Commerce"]
    ENERGY["Energy &<br/>Smart Grid"]
    OTHER["Other Domains"]

    APPS --> HEALTH
    APPS --> ROBOT
    APPS --> DRIVE
    APPS --> NLP
    APPS --> RECSYS
    APPS --> ENERGY
    APPS --> OTHER

    OTHER --> EDA["Chip Design / EDA"]
    OTHER --> BIO["Biological Sequences"]
    OTHER --> WIRELESS["Wireless Networks"]
    OTHER --> IND["Industrial Control"]
    OTHER --> MISC["Education, Astronomy,<br/>Cybersecurity, Finance"]
```

Sources: [README.md:1392-1647]()

---

## Application Domains

### Healthcare and Clinical Decision Making

Healthcare is the oldest and most consistently active domain in this section, with papers reaching back to 2008. The core motivation is that clinical datasets are abundant but online experimentation with patients is ethically impractical — precisely the scenario offline RL targets. Topics include sepsis treatment, blood glucose control, mechanical ventilation, hypotension management, and general clinical decision support.

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Adaptive Treatment of Epilepsy via Batch-mode RL | IAAI | 2008 | Epilepsy treatment |
| A Clustering-Based RL Approach for Tailored Personalization of E-Health | — | 2018 | Personalized health |
| An Empirical Study of Representation Learning for RL in Healthcare | — | 2020 | Representation for clinical RL |
| Offline Contextual Multi-armed Bandits for Mobile Health Interventions | RecSys | 2020 | Emotion regulation |
| Identifying Decision Points for Safe RL in Hypotension Treatment | — | 2021 | ICU hypotension |
| Medical Dead-ends and Learning to Identify High-risk States | — | 2021 | Clinical dead-end identification |
| Offline RL with uncertainty for treatment strategies in sepsis | — | 2021 | Sepsis treatment |
| pH-RL: A personalization architecture to bring RL to health practice | — | 2021 | Personalized health interventions |
| Offline RL for Safer Blood Glucose Control in Type 1 Diabetes | — | 2022 | Glucose control |
| Learning Optimal Treatment Strategies for Sepsis | — | 2022 | Sepsis treatment |
| A Conservative Q-Learning approach for sepsis treatment strategies | — | 2022 | Sepsis treatment |
| Leveraging Factored Action Spaces for Efficient Offline RL in Healthcare | NeurIPS | 2022 | ICU ventilation management |
| Semi-Markov Offline RL for Healthcare | CHIL | 2022 | Sequential clinical decisions |
| Towards Safe Mechanical Ventilation Treatment Using Deep Offline RL | IAAI | 2023 | Mechanical ventilation |
| Learning-to-defer for sequential medical decision-making under uncertainty | TMLR | 2023 | Decision deferral to clinicians |
| End-to-end Offline RL for Glycemia Control | — | 2023 | Blood glucose control |

Sources: [README.md:1505-1508](), [README.md:1519-1520](), [README.md:1533-1534](), [README.md:1545-1546](), [README.md:1555-1556](), [README.md:1567-1568](), [README.md:1571-1572](), [README.md:1579-1580](), [README.md:1585-1586](), [README.md:1613-1614](), [README.md:1623-1624](), [README.md:1635-1636](), [README.md:1645-1646](), [README.md:1417-1418]()

---

### Robotics

Robot manipulation, grasping, navigation, locomotion, and dexterous manipulation all appear in this section. The domain spans from early large-scale grasping systems (QT-Opt, 2018) to 2023-era methods that leverage internet video for pre-training.

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Scalable Deep RL for Vision-Based Robotic Manipulation (QT-Opt) | CoRL | 2018 | Robot grasping at scale |
| Scaling data-driven robotics with reward sketching and batch RL | RSS | 2020 | Large-scale manipulation |
| Quantile QT-Opt for Risk-Aware Robotic Grasping | RSS | 2020 | Risk-aware grasping |
| COG: Connecting New Skills to Past Experience | CoRL | 2020 | Skill chaining via offline RL |
| Actionable Models: Unsupervised Offline RL of Robotic Skills | ICML | 2021 | Unsupervised robot skill discovery |
| MT-Opt: Continuous Multi-Task Robotic RL at Scale | — | 2021 | Multi-task robot manipulation |
| Learning Language-Conditioned Robot Behavior from Offline Data | — | 2021 | Language-conditioned manipulation |
| A Workflow for Offline Model-Free Robotic RL | CoRL | 2022 | Offline RL workflow guide |
| Pre-Training for Robots: Offline RL Enables Learning New Tasks | — | 2022 | Pre-training then fine-tuning |
| Offline RL for Visual Navigation | CoRL | 2022 | Indoor visual navigation |
| Real Robot Challenge 2022: Learning Dexterous Manipulation | — | 2023 | Dexterous manipulation challenge |
| Robotic Offline RL from Internet Videos via Value-Function Pre-Training | — | 2023 | Video-based pre-training |
| VAPOR: Legged Robot Navigation in Outdoor Vegetation | — | 2023 | Outdoor terrain navigation |
| Leveraging Optimal Transport for Offline RL in Surgical Robotics | — | 2023 | Surgical robot control |
| Action-Quantized Offline RL for Robotic Skill Learning | CoRL | 2023 | Discrete action representation |
| MOTO: Offline Pre-training to Online Fine-tuning | — | 2024 | Model-based robot pre-training |

Sources: [README.md:1393-1394](), [README.md:1427-1434](), [README.md:1467-1470](), [README.md:1491-1492](), [README.md:1503-1504](), [README.md:1553-1554](), [README.md:1575-1576](), [README.md:1283-1284](), [README.md:1255-1256](), [README.md:1257-1258]()

---

### Autonomous Driving and Traffic Control

This domain covers both vehicle-level control (trajectory optimization, safe policy learning) and infrastructure-level control (traffic signal timing, fleet dispatch). Multiple dedicated traffic-signal-control papers appear in 2022-2023.

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Safe Driving via Expert Guided Policy Optimization (EGPO) | CoRL | 2021 | Safe driving policy |
| Learning robust driving policies without online exploration | ICRA | 2021 | Exploration-free driving |
| Offline RL for Autonomous Driving with Safety and Exploration Enhancement | — | 2021 | Safety-aware driving |
| Value Function is All You Need: Unified Framework for Ride Hailing | KDD | 2021 | Ride hailing fleet dispatch |
| Optimizing Trajectories for Highway Driving with Offline RL | — | 2022 | Trajectory optimization |
| Offline RL for Road Traffic Control | — | 2022 | Traffic signal control |
| NeurIPS 2022 Competition: Driving SMARTS | — | 2022 | Multi-agent autonomous driving |
| Imitation Is Not Enough: Robustifying Imitation for Challenging Driving | — | 2022 | Robustness in driving |
| Learning to Control Autonomous Fleets from Observation via Offline RL | — | 2023 | Autonomous fleet management |
| Data Might be Enough: Real-World Traffic Signal Control | — | 2023 | Traffic signal control |
| A Fully Data-Driven Approach for Realistic Traffic Signal Control | — | 2023 | Data-driven traffic signals |
| Traffic Signal Control Using Lightweight Transformers | — | 2023 | Transformer-based control |
| Uncertainty-Aware Decision Transformer for Stochastic Driving | — | 2023 | Uncertainty-aware driving |
| Boosting Offline RL for Autonomous Driving with Hierarchical Latent Skills | — | 2023 | Hierarchical driving skills |

Sources: [README.md:1401-1402](), [README.md:1405-1406](), [README.md:1423-1426](), [README.md:1459-1460](), [README.md:1463-1464](), [README.md:1499-1500](), [README.md:1509-1510](), [README.md:1535-1536](), [README.md:1541-1542](), [README.md:1569-1570](), [README.md:1593-1594](), [README.md:1597-1598](), [README.md:1601-1602]()

---

### Natural Language Processing and Dialogue Systems

This is one of the fastest-growing domains in the section, with papers from 2016 through 2023. The domain spans task-oriented dialogue, dialogue evaluation, text generation, style transfer, and — most recently — alignment of large language models with human feedback via offline RL.

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Policy Networks with Two-Stage Training for Dialogue Systems | SIGDial | 2016 | Task-oriented dialogue |
| End-to-End Offline Goal-Oriented Dialog Policy Learning | — | 2017 | Goal-oriented dialogue |
| Way Off-Policy Batch Deep RL of Implicit Human Preferences in Dialog | — | 2019 | Human preference modeling |
| Human-centric Dialog Training via Offline RL | EMNLP | 2020 | Human-centric dialogue training |
| Causal-aware Safe Policy Improvement for Task-oriented dialogue | — | 2021 | Safe dialogue policy |
| GPT-Critic: Offline RL for End-to-End Task-Oriented Dialogue Systems | ICLR | 2022 | GPT-based task-oriented dialogue |
| CHAI: A CHatbot AI for Task-Oriented Dialogue with Offline RL | — | 2022 | Chatbot dialogue systems |
| Dialogue Evaluation with Offline RL | — | 2022 | Dialogue evaluation |
| Offline RL for Natural Language Generation (ILQL) | ICLR | 2023 | Language generation |
| Semi-Offline RL for Optimized Text Generation | ICML | 2023 | Text generation optimization |
| On the Effectiveness of Offline RL for Dialogue Response Generation | ICML | 2023 | Dialogue response generation |
| Offline RL for Mixture-of-Expert Dialogue Management | NeurIPS | 2023 | Multi-expert dialogue management |
| Building Persona Consistent Dialogue Agents with Offline RL | EMNLP | 2023 | Persona-consistent dialogue |
| Dialog Action-Aware Transformer for Dialog Policy Learning | SIGDial | 2023 | Dialogue policy |
| Reinforced Self-Training (ReST) for Language Modeling | — | 2023 | LLM fine-tuning with offline RL |
| Aligning Language Models with Offline RL from Human Feedback | — | 2023 | LLM alignment |
| STEER: Unified Style Transfer with Expert Reinforcement | — | 2023 | Text style transfer |
| Zero-Shot Goal-Directed Dialogue via RL on Imagined Conversations | — | 2023 | Goal-directed dialogue |

Sources: [README.md:1409-1412](), [README.md:1435-1438](), [README.md:1473-1474](), [README.md:1479-1480](), [README.md:1485-1486](), [README.md:1489-1490](), [README.md:1493-1496](), [README.md:1511-1512](), [README.md:1527-1528](), [README.md:1551-1552](), [README.md:1563-1564](), [README.md:1615-1616](), [README.md:1625-1626](), [README.md:1631-1632](), [README.md:1639-1640](), [README.md:1643-1644]()

---

### Recommender Systems and E-Commerce

Recommender systems papers address long-term user satisfaction, filter bubble reduction, cold-start scenarios, and targeted promotions. Industrial deployment motivation is strong here: logged interaction data is plentiful, but re-running experiments on live systems is costly.

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Offline Meta-level Model-based RL for Cold-Start Recommendation | — | 2020 | Cold-start problem |
| Batch-Constrained Distributional RL for Session-based Recommendation | — | 2020 | Session-based recommendation |
| A General Offline RL Framework for Interactive Recommendation | AAAI | 2021 | Interactive recommendation |
| Improving Long-Term Metrics in Recommendation Systems | — | 2021 | Long-term engagement |
| BCORLE(λ): Offline RL for Coupons Allocation in E-commerce | NeurIPS | 2021 | E-commerce promotions |
| RL4RS: A Real-World Benchmark for RL based Recommender System | — | 2021 | RecSys benchmark |
| Rethinking RL for Recommendation: A Prompt Perspective | — | 2022 | Prompt-based recommendation |
| CIRS: Bursting Filter Bubbles by Counterfactual Interactive RecSys | — | 2022 | Filter bubble reduction |
| Multi-Task Fusion via RL for Long-Term User Satisfaction | — | 2022 | Long-term satisfaction |
| BCRLSP: Offline RL Framework for Sequential Targeted Promotion | — | 2022 | Targeted promotions |
| Automate Page Layout Optimization: An Offline Deep Q-Learning Approach | RecSys | 2022 | UI layout optimization |
| Integrating Offline RL with Transformers for Sequential Recommendation | — | 2023 | Sequential recommendation |
| Causal Decision Transformer for Recommender Systems | — | 2023 | Causal recommendation |
| User Retention-oriented Recommendation with Decision Transformer | — | 2023 | User retention |
| Robust RL Objectives for Sequential Recommender Systems | — | 2023 | Robust recommendation |

Sources: [README.md:1439-1440](), [README.md:1447-1448](), [README.md:1457-1458](), [README.md:1461-1462](), [README.md:1513-1514](), [README.md:1517-1518](), [README.md:1521-1522](), [README.md:1531-1532](), [README.md:1557-1562](), [README.md:1581-1582](), [README.md:1591-1592](), [README.md:1595-1596](), [README.md:1607-1612]()

---

### Energy and Smart Grid

Batch RL for energy systems predates the "offline RL" label — foundational demand response papers appear from 2015. The domain covers EV charging coordination, power grid control, combustion optimization, eco-driving in hybrid vehicles, and data center cooling.

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Residential Demand Response Applications Using Batch RL | — | 2015 | Demand response |
| Optimized cost function for demand response coordination of EV charging | BuildSys | 2019 | EV charging stations |
| Definition and evaluation of model-free EV charging coordination | IEEE T SMART GRID | 2020 | EV coordination |
| Optimal Tap Setting of Voltage Regulation Transformers Using Batch RL | IEEE T POWER SYSTEMS | 2020 | Voltage regulation |
| Batch-Constrained RL for Dynamic Distribution Network Reconfiguration | IEEE T SMART GRID | 2020 | Network reconfiguration |
| Remote Electrical Tilt Optimization via Safe RL | — | 2020 | Antenna tilt optimization |
| DeepThermal: Combustion Optimization for Thermal Power Units | — | 2021 | Combustion control |
| Offline-Online RL for Energy Pricing in Office Demand Response | — | 2021 | Energy pricing |
| Safe Model-based Off-policy RL for Eco-Driving in HEVs | — | 2021 | Hybrid vehicle eco-driving |
| A RL-based Volt-VAR Control Dataset and Testing Environment | — | 2022 | Grid volt-VAR control |
| A Maintenance Planning Framework using Online and Offline Deep RL | — | 2022 | Infrastructure maintenance |
| Controlling Commercial Cooling Systems Using RL | — | 2022 | Data center cooling |

Sources: [README.md:1295-1296](), [README.md:1501-1502](), [README.md:1515-1516](), [README.md:1525-1526](), [README.md:1577-1578](), [README.md:1583-1584](), [README.md:1587-1588](), [README.md:1617-1618](), [README.md:1627-1634]()

---

### Other Application Domains

Several additional domains appear, many emerging in 2022–2023.

**Chip Design and Electronic Design Automation (EDA)**

| Paper | Venue | Year | Topic |
|---|---|---|---|
| ChiPFormer: Transferable Chip Placement via Offline Decision Transformer | ICML | 2023 | Chip floorplanning |
| DevFormer: A Symmetric Transformer for Context-Aware Device Placement | ICML | 2023 | Device placement |
| INVICTUS: Optimizing Boolean Logic Circuit Synthesis | — | 2023 | Logic synthesis |

Sources: [README.md:1465-1466](), [README.md:1477-1478](), [README.md:1483-1484]()

**Biological Sequences and Chemistry**

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Bidirectional Learning for Offline Model-based Biological Sequence Design | ICML | 2023 | Protein / DNA sequence design |
| RLSynC: Offline-Online RL for Synthon Completion | — | 2023 | Retrosynthesis |

Sources: [README.md:1431-1432](), [README.md:1481-1482]()

**Wireless Networks**

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Offline Contextual Bandits for Wireless Network Optimization | — | 2021 | Network parameter tuning |
| Learning RL-Policies for Joint Beamforming Without Exploration | — | 2023 | Beamforming policy |
| Offline RL for Wireless Network Optimization with Mixture Datasets | — | 2023 | Mixed-data wireless optimization |
| Advancing RAN Slicing with Offline RL | — | 2023 | 5G RAN slicing |

Sources: [README.md:1399-1400](), [README.md:1407-1408](), [README.md:1421-1422](), [README.md:1565-1566]()

**Finance, Advertising, and Web Services**

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Offline RL for Mobile Notifications | — | 2022 | Notification optimization |
| Multi-objective Optimization of Notifications Using Offline RL | KDD | 2022 | Multi-objective notifications |
| Offline Deep RL for Dynamic Pricing of Consumer Credit | — | 2022 | Credit pricing |
| Sustainable Online RL for Auto-bidding | NeurIPS | 2022 | Advertising bid optimization |
| Offline RL for Optimizing Production Bidding Policies | — | 2023 | Production-scale bidding |
| Personalization for Web-based Services using Offline RL | — | 2021 | Web personalization |

Sources: [README.md:1415-1416](), [README.md:1537-1538](), [README.md:1539-1540](), [README.md:1543-1544](), [README.md:1547-1548](), [README.md:1589-1590]()

**Industrial Control and Maintenance**

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Batch RL on the Industrial Benchmark: First Experiences | IJCNN | 2017 | Industrial control benchmark |
| Generating Interpretable Fuzzy Controllers | GECCO | 2018 | Industrial fuzzy control |
| An Offline Deep RL for Maintenance Decision-Making | — | 2021 | Asset maintenance |
| A Maintenance Planning Framework using Online and Offline Deep RL | — | 2022 | Infrastructure maintenance |
| Learning-based MPC from Big Data Using Reinforcement Learning | — | 2023 | Model predictive control |

Sources: [README.md:1471-1472](), [README.md:1573-1574](), [README.md:1515-1516](), [README.md:1637-1638](), [README.md:1641-1642]()

**Miscellaneous**

| Paper | Venue | Year | Topic |
|---|---|---|---|
| Discovering an Aid Policy to Minimize Student Evasion | IJCNN | 2021 | Education policy |
| Network Intrusion Detection Based on Extended RBF Neural Network | IEEE Access | 2021 | Cybersecurity |
| Self-Driving Telescopes: Autonomous Scheduling of Astronomical Observations | — | 2023 | Astronomy scheduling |
| Online Symbolic Music Alignment with Offline RL | — | 2023 | Music performance |

Sources: [README.md:1397-1398](), [README.md:1403-1404](), [README.md:1599-1600](), [README.md:1605-1606]()

---

## Temporal Activity by Domain

**Diagram: Domain Activity Across Time Periods**

```mermaid
graph LR
    PRE2018["Pre-2018<br/>(Foundational)"]
    Y2018_2020["2018–2020<br/>(Growth)"]
    Y2021["2021<br/>(Expansion)"]
    Y2022["2022<br/>(Maturation)"]
    Y2023_24["2023–2024<br/>(Proliferation)"]

    PRE2018 -->|"Healthcare epilepsy 2008<br/>Demand response 2015<br/>Industrial benchmark 2017<br/>Dialogue 2016-2017"| Y2018_2020

    Y2018_2020 -->|"Robotics QT-Opt 2018<br/>Dialogue scaling 2019-2020<br/>EV charging, grid control<br/>Scalable robot manipulation"| Y2021

    Y2021 -->|"Sepsis, hypotension<br/>RecSys long-term metrics<br/>Autonomous driving safety<br/>Wireless, web personalization"| Y2022

    Y2022 -->|"LLM alignment ReST ILQL<br/>Traffic signal control<br/>Data center cooling<br/>Surgical robotics<br/>EDA chip placement"| Y2023_24

    Y2023_24 -->|"Biological sequences<br/>Astronomy scheduling<br/>RAN slicing 5G<br/>Production bidding at scale"| END["Continued expansion"]
```

Sources: [README.md:1392-1647]()

The overall trend is consistent domain expansion: healthcare, dialogue, and energy were established early; robotics scaled with data availability; NLP/LLM-alignment accelerated sharply in 2022-2023; and niche scientific domains (astronomy, biology, chip design) emerged most recently.

---

## Related Resources

Open-source tools implementing offline RL algorithms applicable to these domains are listed in [Open Source Software and Implementations](#4.1). For domain-specific context on recommender systems and offline RL, see the related review *On the Opportunities and Challenges of Offline Reinforcement Learning for Recommender Systems* ([README.md:61-62]()). General motivation for offline RL in the presence of abundant historical data is covered in the foundational survey *Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems* ([README.md:53-54]()).

---

# Page: Off-Policy Evaluation and Learning

# Off-Policy Evaluation and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page introduces the Off-Policy Evaluation (OPE) and Off-Policy Learning (OPL) sections of the `awesome-offline-rl` repository as organized in [`README.md`](README.md). These sections catalog research papers addressing how to estimate and optimize the performance of a **target policy** using data collected by a different **behavior policy**, without further environment interaction.

The sub-sections of this topic are covered in detail on the following pages:

- [OPE/OPL: Review and Survey Papers](#3.1)
- [OPE: Contextual Bandits](#3.2)
- [OPE: Reinforcement Learning](#3.3)
- [Off-Policy Learning](#3.4)
- [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5)

For the related but distinct topic of **Offline RL** — which also uses fixed datasets but focuses on training policies via value-based methods and pessimism — see [Offline Reinforcement Learning](#2). For non-paper resources (software, blogs, workshops), see [Resources](#4).

---

## Core Problem Formulation

The OPE/OPL setting is defined by a logged dataset collected under a known or estimable **behavior policy** `π_b`. The practitioner holds:

- A dataset `D = {(x_i, a_i, r_i)}` (context, action, reward triples)
- A **target policy** `π_e` to evaluate (OPE) or a policy class to search over (OPL)

The behavior and target policies differ, so naive averaging of logged rewards is biased. All methods in this section address this distributional mismatch.

### Setting Comparison

| Setting | Decision Horizon | State Transition | Primary Challenge |
|---|---|---|---|
| OPE: Contextual Bandits | Single-step | None (stateless) | Covariate shift, variance |
| OPE: Reinforcement Learning | Sequential | Markovian | Long-horizon credit assignment + distribution shift |
| Off-Policy Learning | Any | Any | Counterfactual optimization variance |

---

## Repository Structure

The OPE/OPL content in [`README.md`](README.md) is split across two structural locations: the Review/Survey section and the Theory/Methods + Benchmarks/Applications sections.

**Relevant line ranges in `README.md`:**

| Section | Location |
|---|---|
| Table of Contents | [README.md:19-39]() |
| Review papers: OPE/OPL | [README.md:56-59]() |
| Theory/Methods header | [README.md:1648]() |
| OPE: Contextual Bandits | [README.md:1649-1778]() |
| OPE: Reinforcement Learning | [README.md:1779+]() |
| Off-Policy Learning | follows RL OPE |
| Benchmarks/Experiments | follows OPL |
| Applications | follows Benchmarks |

### Diagram: OPE/OPL Section Locations in `README.md`

```mermaid
graph TD
    README_FILE["README.md"]

    TOC_SECTION["Table of Contents\nREADME.md:19-39"]
    REVIEW_PAPERS["Review/Survey/Position Papers\nREADME.md:43-79"]
    OPE_REVIEW["Off-Policy Evaluation and Learning Reviews\nREADME.md:56-59"]

    TM_HEADER["Off-Policy Evaluation and Learning: Theory/Methods\nREADME.md:1648"]
    CB_SUBSECTION["Off-Policy Evaluation: Contextual Bandits\nREADME.md:1649-1778"]
    RL_SUBSECTION["Off-Policy Evaluation: Reinforcement Learning\nREADME.md:1779+"]
    OPL_SUBSECTION["Off-Policy Learning\nfollows OPE RL"]

    BENCH_SECTION["Benchmarks/Experiments\nfollows OPL"]
    APPS_SECTION["Applications\nfollows Benchmarks"]

    README_FILE --> TOC_SECTION
    README_FILE --> REVIEW_PAPERS
    REVIEW_PAPERS --> OPE_REVIEW
    README_FILE --> TM_HEADER
    TM_HEADER --> CB_SUBSECTION
    TM_HEADER --> RL_SUBSECTION
    TM_HEADER --> OPL_SUBSECTION
    README_FILE --> BENCH_SECTION
    README_FILE --> APPS_SECTION
```

Sources: [README.md:19-39](), [README.md:56-59](), [README.md:1648-1778]()

---

## Sub-section Summaries

### Review and Survey Papers

A single dedicated OPE/OPL review paper is cataloged in the repository at [README.md:57-58]():

- *A Review of Off-Policy Evaluation in Reinforcement Learning* — Uehara, Shi, and Kallus. arXiv, 2022.

Related reviews covering recommender systems, transformers in RL, and model-based RL also appear nearby [README.md:60-79]() and are documented in [OPE/OPL: Review and Survey Papers](#3.1).

---

### OPE: Contextual Bandits

Documented at [README.md:1649-1778](), this is the largest OPE sub-section, covering the **single-step** decision setting. It spans foundational estimators from 2011 through 2024.

**Representative methodological families:**

| Family | Core Idea | Example Entry |
|---|---|---|
| IPS / IPW | Reweight logged rewards by `π_e(a|x) / π_b(a|x)` | Dudik et al. ICML 2011 [README.md:1774]() |
| Doubly Robust (DR) | IPS + direct model as control variate | Dudik et al. ICML 2011 [README.md:1774]() |
| Slate / Ranking OPE | Handle combinatorial action spaces (slates) | Kiyohara et al. WSDM 2022 [README.md:1678]() |
| Large Action Space | Embedding-based or conjunct-effect decomposition | Saito & Joachims ICML 2022 [README.md:1680]() |
| Distributionally Robust | Minimax regret under covariate shift | Kallus & Zhou ICML 2022 [README.md:1682]() |
| Multiple Logging Policies | Optimal estimation from heterogeneous logs | Kallus et al. ICML 2021 [README.md:1714]() |
| Conformal / Anytime-Valid | Prediction intervals or sequential testing | Taufiq et al. NeurIPS 2022 [README.md:1686]() |
| Self-Normalized IPS (SNIPS) | Normalization to reduce variance | Kuzborskij et al. AISTATS 2021 [README.md:1718]() |

See [OPE: Contextual Bandits](#3.2) for the full catalog.

---

### OPE: Reinforcement Learning

Documented at [README.md:1779+](), this sub-section covers OPE in the **sequential** setting. Estimators here must correct for the full long-horizon distribution shift in state-action visitation.

**Representative methodological families:**

| Family | Core Idea | Example Entry |
|---|---|---|
| FQE (Fitted Q-Evaluation) | Iteratively regress Q-function for target policy | Hao et al. ICML 2021 [README.md:1904]() |
| Marginalized IS (MIS) | Importance weight over state-action occupancy | Pavse & Hanna NeurIPS 2023 [README.md:1786]() |
| DICE / Minimax | Stationary distribution correction via minimax | Uehara et al. NeurIPS 2023 [README.md:1783]() |
| Model-based OPE | Rollout under learned dynamics model | Zhang et al. ICLR 2021 [README.md:1908]() |
| POMDP OPE | OPE under partial observability | Shi et al. ICML 2022 [README.md:1847]() |
| Confounded OPE | Instrumental variable approaches | Xu et al. ICML 2023 [README.md:1792]() |
| Universal OPE | Arbitrary statistics beyond expected return | Chandak et al. NeurIPS 2021 [README.md:1896]() |
| Model Selection via OPE | Using OPE estimators for policy/model selection | Zitovsky et al. ICML 2023 [README.md:1800]() |

See [OPE: Reinforcement Learning](#3.3) for the full catalog.

---

### Off-Policy Learning

OPL uses the same logged datasets not for evaluation but for **policy optimization**. These methods typically embed an OPE estimator (often DR or IPS) inside a policy search objective, e.g., empirical risk minimization over `E_{π_e/π_b}[r]`.

See [Off-Policy Learning](#3.4) for the full catalog.

---

### Benchmarks, Experiments, and Applications

This section catalogs:
- Empirical comparisons of OPE estimators across settings
- Simulation environments and datasets for OPE benchmarking
- Domain-specific applications (recommender systems, healthcare, robotics)

See [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5) for the full catalog.

---

## Methodological Taxonomy

### Diagram: OPE Estimator Families Mapped to `README.md` Sub-sections

```mermaid
graph TD
    OPE_ROOT["Off-Policy Evaluation"]

    CB_NODE["Contextual Bandit OPE\nREADME.md:1649-1778"]
    RL_NODE["RL Sequential OPE\nREADME.md:1779+"]

    DM["Direct Method (DM)\nFit reward model directly"]
    IPS["IPS / IPW\npi_e / pi_b reweighting\nDudik et al. ICML 2011\nREADME.md:1774"]
    DR["Doubly Robust (DR)\nDM + IPS control variate\nDudik et al. ICML 2011\nREADME.md:1774"]
    SNIPS["Self-Normalized IPS\nKuzborskij et al. AISTATS 2021\nREADME.md:1718"]
    SLATE_DR["Cascade / Slate DR\nKiyohara et al. WSDM 2022\nREADME.md:1678"]
    LARGE_ACTION["Large Action Space OPE\nSaito and Joachims ICML 2022\nREADME.md:1680"]
    FQE["FQE: Fitted Q-Evaluation\nHao et al. ICML 2021\nREADME.md:1904"]
    MIS["Marginalized IS\nPavse and Hanna NeurIPS 2023\nREADME.md:1786"]
    DICE["DICE / Minimax\nUehara et al. NeurIPS 2023\nREADME.md:1783"]
    MODELBASED["Model-Based OPE\nZhang et al. ICLR 2021\nREADME.md:1908"]

    OPE_ROOT --> CB_NODE
    OPE_ROOT --> RL_NODE

    CB_NODE --> DM
    CB_NODE --> IPS
    CB_NODE --> DR
    IPS --> SNIPS
    DR --> SLATE_DR
    DR --> LARGE_ACTION

    RL_NODE --> FQE
    RL_NODE --> MIS
    RL_NODE --> DICE
    RL_NODE --> MODELBASED
```

Sources: [README.md:1649-1778](), [README.md:1779-1910]()

---

### Diagram: OPE/OPL and Offline RL in the Offline Learning Pipeline

```mermaid
flowchart LR
    LOGGED_DATA["Logged Dataset D\ncollected by behavior policy pi_b"]

    OPE_CB["OPE: Contextual Bandits\nREADME.md:1649-1778\nIPS, DR, Slate, Embedding methods"]
    OPE_RL["OPE: Reinforcement Learning\nREADME.md:1779+\nFQE, MIS, DICE, Model-based"]
    OPL_NODE["Off-Policy Learning\nCounterfactual risk minimization"]
    OFFLINE_RL_NODE["Offline RL\nREADME.md:80-1312\nCQL, IQL, TD3+BC, Diffusion policies"]

    VALUE_ESTIMATE["Policy Value Estimate\nV_hat(pi_e)"]
    OPTIMIZED_POLICY["Optimized Policy pi_star"]

    LOGGED_DATA --> OPE_CB
    LOGGED_DATA --> OPE_RL
    LOGGED_DATA --> OPL_NODE
    LOGGED_DATA --> OFFLINE_RL_NODE

    OPE_CB --> VALUE_ESTIMATE
    OPE_RL --> VALUE_ESTIMATE
    OPL_NODE --> OPTIMIZED_POLICY
    OFFLINE_RL_NODE --> OPTIMIZED_POLICY

    VALUE_ESTIMATE -.->|"embedded as OPL objective"| OPL_NODE
    VALUE_ESTIMATE -.->|"used for hyperparameter\nselection in offline RL"| OFFLINE_RL_NODE
```

Sources: [README.md:56-59](), [README.md:80-1312](), [README.md:1648-1910]()

---

## Paper Entry Format

All OPE/OPL entries use the same format defined at [README.md:11-15]():

```
- [title](paper link) [supplementary links]
  - author1, author2, and author3. venue, year.
```

Supplementary links include `[code]`, `[video]`, `[website]`, or `[blog]` where available. Examples from this section:

- `[code]` at [README.md:1678]() (Kiyohara et al. WSDM 2022)
- `[code]` and `[video]` at [README.md:1680]() (Saito & Joachims ICML 2022)
- `[code]` at [README.md:1800]() (Zitovsky et al. ICML 2023)

---

## Relationship to Offline RL

OPE/OPL and Offline RL share the constraint of using only fixed historical data, but differ in objectives:

- **OPE** is primarily concerned with *estimation accuracy* of a fixed target policy's value
- **OPL** optimizes a policy directly under a counterfactual risk objective
- **Offline RL** trains a policy end-to-end using value iteration, pessimism, or sequence modeling

Papers that appear at the intersection — such as using OPE for offline RL model selection [README.md:1800]() or using offline RL theory to bound OPE error [README.md:1896]() — may be cataloged in either or both sections depending on their primary contribution.

Sources: [README.md:19-39](), [README.md:56-59](), [README.md:1648-1910]()

---

# Page: OPE/OPL: Review and Survey Papers

# OPE/OPL: Review and Survey Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the review and survey papers covering **off-policy evaluation (OPE)** and **off-policy learning (OPL)** in the `awesome-offline-rl` repository. The content comes from two sub-sections nested under `### Review/Survey/Position Papers` in [README.md:43-78]():

- `#### Off-Policy Evaluation and Learning` — papers that directly survey OPE/OPL methodology
- `#### Related Reviews` — adjacent survey topics (recommender systems, transformers in RL, model-based RL, fairness in RL, generalization in RL) that practitioners frequently consult alongside OPE/OPL work

For review papers covering **Offline RL** methods (not OPE/OPL), see [Offline RL: Review and Survey Papers](#2.1). For the primary theory and methods papers these surveys cover, see [OPE: Contextual Bandits](#3.2), [OPE: Reinforcement Learning](#3.3), and [Off-Policy Learning](#3.4).

---

## Location in the Repository Structure

The two OPE/OPL review sub-sections appear at [README.md:56-78](), immediately after the `#### Offline RL` sub-section at [README.md:44-54]().

**README.md section hierarchy (with line anchors):**

```
### Review/Survey/Position Papers        (line 43)
  #### Offline RL                        (lines 44–54)   → see page 2.1
  #### Off-Policy Evaluation and Learning (lines 56–58)  → this page
  #### Related Reviews                   (lines 60–78)   → this page
```

**Diagram: README.md Sub-section Map for Review Papers**

```mermaid
graph TD
  R["README.md\n### Review/Survey/Position Papers\n(line 43)"]

  R --> ORL["#### Offline RL\n(lines 44-54)\n→ page 2.1"]
  R --> OPE["#### Off-Policy Evaluation and Learning\n(lines 56-58)\n→ this page 3.1"]
  R --> REL["#### Related Reviews\n(lines 60-78)\n→ this page 3.1"]

  OPE --> P1["Uehara, Shi, Kallus\nA Review of OPE in RL\narXiv 2022"]

  REL --> R1["Chen et al. — RecSys + Offline RL\n2023"]
  REL --> R2["Deffayet et al. — Offline Eval for RecSys\n2023"]
  REL --> R3["Li et al. — Transformers in RL\n2023"]
  REL --> R4["Luo et al. — Model-based RL\n2022"]
  REL --> R5["Gajane et al. — Fair RL\n2022"]
  REL --> R6["Kiyohara et al. — Offline RL Simulation\n2021"]
  REL --> R7["Kirk et al. — Generalisation in RL\n2021"]
  REL --> R8["Li — Deep RL Overview\n2022"]
  REL --> R9["Chadi, Mousannif — RL Algorithms\n2023"]
```

Sources: [README.md:43-78]()

---

## Entry Format

All paper entries in these sections follow the repository-wide format defined at [README.md:11-15]():

```
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

Optional supplementary `[links]` (e.g., `[code]`, `[blog]`, `[video]`) are absent from the entries in this particular sub-section.

---

## OPE/OPL-Specific Review

This sub-section, `#### Off-Policy Evaluation and Learning` at [README.md:56-58](), contains one entry at the time of documentation.

| Title | Authors | Venue | Year |
|---|---|---|---|
| A Review of Off-Policy Evaluation in Reinforcement Learning | Masatoshi Uehara, Chengchun Shi, Nathan Kallus | arXiv | 2022 |

This paper is the primary comprehensive survey of OPE in the RL setting. It covers both the contextual bandit and sequential decision-making (MDP) formulations, connecting to the theory/methods papers cataloged in [OPE: Reinforcement Learning](#3.3).

Sources: [README.md:56-58]()

---

## Related Reviews

The `#### Related Reviews` sub-section at [README.md:60-78]() catalogs nine survey and overview papers on adjacent topics. These are included because they provide background context for OPE/OPL practitioners working on specific applied domains or with specific architectural choices (e.g., transformers, model-based approaches).

| Title | Primary Authors | Topic Area | Venue | Year |
|---|---|---|---|---|
| On the Opportunities and Challenges of Offline RL for Recommender Systems | Chen, Wang, McAuley, Jannach, Yao | Offline RL + RecSys | arXiv | 2023 |
| Understanding Reinforcement Learning Algorithms: Q-learning to PPO | Chadi, Mousannif | RL Algorithm Primer | arXiv | 2023 |
| Offline Evaluation for RL-based Recommendation: A Critical Issue and Some Alternatives | Deffayet, Thonet, Renders, de Rijke | Offline Eval + RecSys | arXiv | 2023 |
| A Survey on Transformers in Reinforcement Learning | Li, Luo, Lin, Zhang, Lu, Ye | Transformers in RL | arXiv | 2023 |
| Deep Reinforcement Learning: Opportunities and Challenges | Li | Deep RL Survey | arXiv | 2022 |
| A Survey on Model-based Reinforcement Learning | Luo, Xu, Lai, Chen, Zhang, Yu | Model-based RL | arXiv | 2022 |
| Survey on Fair Reinforcement Learning: Theory and Practice | Gajane, Saxena, Tavakol, Fletcher, Pechenizkiy | Fairness in RL | arXiv | 2022 |
| Accelerating Offline RL Application in Real-Time Bidding and Recommendation: Potential Use of Simulation | Kiyohara, Kawakami, Saito | Offline RL + Simulation + RecSys | arXiv | 2021 |
| A Survey of Generalisation in Deep Reinforcement Learning | Kirk, Zhang, Grefenstette, Rocktäschel | Generalisation in RL | arXiv | 2021 |

Sources: [README.md:60-78]()

---

## Thematic Grouping of Related Reviews

**Diagram: Related Reviews — Topic Coverage Map**

```mermaid
graph LR
  subgraph "RecSys_Domain"
    R1["Chen et al. 2023\nOpportunities and Challenges\nOffline RL for RecSys"]
    R2["Deffayet et al. 2023\nOffline Eval for\nRL-based Recommendation"]
    R6["Kiyohara et al. 2021\nOffline RL Simulation\nfor RTB and RecSys"]
  end

  subgraph "Architecture_Surveys"
    R3["Li et al. 2023\nTransformers in RL"]
    R9["Chadi Mousannif 2023\nQ-learning to PPO"]
  end

  subgraph "RL_Methodology"
    R4["Luo et al. 2022\nModel-based RL Survey"]
    R8["Li 2022\nDeep RL Overview"]
    R7["Kirk et al. 2021\nGeneralisation in Deep RL"]
  end

  subgraph "Fairness"
    R5["Gajane et al. 2022\nFair RL"]
  end

  subgraph "OPE_OPL_Core"
    CORE["Sections 3.2 3.3 3.4\nContextual Bandits OPE\nRL OPE\nOff-Policy Learning"]
  end

  RecSys_Domain -->|"application context for"| CORE
  Architecture_Surveys -->|"technique background for"| CORE
  RL_Methodology -->|"methodology background for"| CORE
  Fairness -->|"evaluation framing for"| CORE
```

Sources: [README.md:60-78]()

---

## Relationship to Other Sections

**Diagram: How Review Papers Relate to Primary Content Sections (README.md identifiers)**

```mermaid
graph TD
  subgraph "README_section_3_1"
    SEC31["#### Off-Policy Evaluation and Learning\n(line 56)\n+ #### Related Reviews\n(line 60)"]
  end

  subgraph "README_theory_methods"
    SEC32["#### Off-Policy Evaluation: Contextual Bandits\n(line 1649)"]
    SEC33["#### Off-Policy Evaluation: Reinforcement Learning\n(line 1779)"]
    SEC34["#### Off-Policy Learning\n(line ~2178)"]
  end

  subgraph "README_bench_apps"
    SEC35["### Off-Policy Evaluation and Learning: Benchmarks/Experiments\n+ Applications"]
  end

  SEC31 -->|"provides survey context for"| SEC32
  SEC31 -->|"provides survey context for"| SEC33
  SEC31 -->|"provides survey context for"| SEC34
  SEC31 -->|"provides application context for"| SEC35
```

Sources: [README.md:56-78](), [README.md:1648-1778](), [README.md:1779-2000]()

---

## Notes on Coverage

- The `#### Off-Policy Evaluation and Learning` sub-section currently contains a single survey entry, in contrast to the `#### Offline RL` sub-section which contains five. This reflects the relative maturity of dedicated OPE/OPL survey literature compared to offline RL surveys.

- The `#### Related Reviews` sub-section overlaps in scope with a subset of the papers in [Offline RL: Review and Survey Papers](#2.1). For example, `Kiyohara, Kawakami, Saito (2021)` appears under `#### Related Reviews` and bridges offline RL simulation with recommendation applications, touching both sections.

- Papers from the maintainers (Haruka Kiyohara, Yuta Saito) appear in the `#### Related Reviews` sub-section, consistent with the repository's focus areas in OPE for recommender systems.

Sources: [README.md:44-78]()

---

# Page: OPE: Contextual Bandits

# OPE: Contextual Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the **Off-Policy Evaluation: Contextual Bandits** subsection of the `awesome-offline-rl` repository. It catalogs theory and methods papers that address evaluation of policies using logged data in the contextual bandit setting — a single-step decision problem where an agent observes context, takes one action, and receives a reward.

This section is distinct from:
- [OPE: Reinforcement Learning](#3.3) — sequential, multi-step decision settings
- [Off-Policy Learning](#3.4) — using logged data to *optimize* policy parameters rather than evaluate them
- [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5) — empirical comparisons and real-world deployments

For survey-level introductions to the OPE and OPL landscape, see [OPE/OPL: Review and Survey Papers](#3.1).

---

## Background: The Contextual Bandit OPE Problem

In the contextual bandit setting, a logging (behavior) policy π_b collects a dataset of tuples `(x, a, r)` — context, action, reward — by deploying in an environment. The goal of OPE is to estimate the expected reward of a target (evaluation) policy π_e using only this fixed logged dataset, without deploying π_e.

**Core estimator families:**

| Estimator | Short Name | Key Property |
|-----------|-----------|--------------|
| Direct Method | DM | Train reward model; no IS weights; biased if model misspecified |
| Inverse Propensity Score | IPS | Unbiased under correct propensities; high variance when policies diverge |
| Self-Normalized IPS | SNIPS | Lower variance than IPS; slightly biased |
| Doubly Robust | DR | Combines DM + IPS; unbiased if either model is correct |
| Marginalized IPS | MIPS | Reduces variance by marginalizing over action embeddings |

Papers in this section expand, generalize, or improve upon these estimators for a range of structural challenges.

---

## Paper Entry Format

Papers in this section follow the standard repository entry format defined in [README.md:11-15]():

```
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

The contextual bandits OPE subsection runs from [README.md:1649-1778]().

---

## Methodology Taxonomy

**Diagram: Contextual Bandit OPE Estimator Taxonomy**

```mermaid
graph TD
    OPE_CB["OPE: Contextual Bandits\n(README.md:1649-1778)"]

    OPE_CB --> IS_FAMILY["Importance Sampling\nFamily"]
    OPE_CB --> MODEL_BASED["Model-Based / DM\nFamily"]
    OPE_CB --> DR_FAMILY["Doubly Robust\nFamily"]
    OPE_CB --> STRUCTURED["Structured Action\nSettings"]
    OPE_CB --> ROBUST["Robust / Distributional\nVariants"]

    IS_FAMILY --> IPS["IPS\n(Li et al. 2011, WSDM)"]
    IS_FAMILY --> SNIPS["Self-Normalized IPS\n(Kuzborskij et al. 2021, AISTATS)"]
    IS_FAMILY --> SUBGAUSSIAN["Subgaussian IS\n(Metelli et al. 2021, NeurIPS)"]
    IS_FAMILY --> MIPS["MIPS via Embeddings\n(Saito & Joachims 2022, ICML)"]
    IS_FAMILY --> CONJ["Conjunct Effect Model\n(Saito et al. 2023, ICML)"]

    DR_FAMILY --> DR_BASIC["DR\n(Dudik et al. 2011, ICML)"]
    DR_FAMILY --> DR_SHRINK["DR with Shrinkage\n(Su et al. 2020, ICML)"]
    DR_FAMILY --> DR_DIST["Distributionally Robust DR\n(Kallus et al. 2022, ICML)"]
    DR_FAMILY --> MULTI_ROBUST["Multiply Robust\n(Chu et al. 2023, ICML)"]

    STRUCTURED --> SLATE["Slate / Ranking\nPolicies"]
    STRUCTURED --> LARGE_A["Large Action\nSpaces"]
    STRUCTURED --> CONT_A["Continuous\nActions"]

    SLATE --> SLATE_IPS["Slate IPS\n(Swaminathan et al. 2017, NeurIPS)"]
    SLATE --> CASCADE_DR["Cascade DR\n(Kiyohara et al. 2022, WSDM)"]
    SLATE --> SLATE_ABX["Optimizing Abstraction\n(Kiyohara et al. 2024, WWW)"]

    LARGE_A --> MIPS
    LARGE_A --> POLICY_CONV["Policy Convolution\n(Sachdeva et al. 2023, arXiv)"]
    LARGE_A --> ACTION_GROUP["Action Grouping\n(Peng et al. 2023, WWW)"]

    ROBUST --> DRO_CB["Distributionally Robust\n(Si et al. 2020, ICML)"]
    ROBUST --> COV_SHIFT["Covariate Shift\n(Uehara et al. 2020, NeurIPS)"]
    ROBUST --> DR_DRO["DR-DRO\n(Kallus et al. 2022, ICML)"]
```

Sources: [README.md:1649-1778]()

---

**Diagram: Data Flow and Estimator Entry Points in the Bandit OPE Pipeline**

```mermaid
flowchart LR
    LOG_DATA["Logged Dataset\n{x_i, a_i, r_i}\ncollected by pi_b"]

    LOG_DATA --> PROPENSITY["Propensity Score\npi_b(a|x)\n(IPS family)"]
    LOG_DATA --> REWARD_MODEL["Reward Model\nq_hat(x,a)\n(DM family)"]
    PROPENSITY --> DR_EST["DR Estimator\n(combines IS weight + reward model)"]
    REWARD_MODEL --> DR_EST

    DR_EST --> STANDARD["Standard DR\nDudik et al. ICML 2011\nLine 1775"]
    DR_EST --> SHRINK_DR["DR + Shrinkage\nSu et al. ICML 2020\nLine 1739"]
    DR_EST --> MULTI_R["Multiply Robust\nChu et al. ICML 2023\nLine 1657"]

    PROPENSITY --> IPS_EST["IPS Estimator\nLi et al. WSDM 2011\nLine 1777"]
    PROPENSITY --> SNIPS_EST["SNIPS\nKuzborskij et al.\nAISTATS 2021\nLine 1719"]

    LOG_DATA --> EMBED["Action Embedding\nMIPS\nSaito & Joachims ICML 2022\nLine 1681"]
    EMBED --> DR_EST
```

Sources: [README.md:1649-1778]()

---

## Papers by Sub-Topic

### Foundational IPS and Doubly Robust Methods

| Paper | Authors | Venue | Year |
|-------|---------|-------|------|
| Unbiased Offline Evaluation of Contextual-bandit-based News Article Recommendation Algorithms | Li, Chu, Langford, Wang | WSDM | 2011 |
| Doubly Robust Policy Evaluation and Optimization | Dudík, Erhan, Langford, Li | ICML | 2011 |
| Optimal and Adaptive Off-policy Evaluation in Contextual Bandits | Wang, Agarwal, Dudik | ICML | 2017 |
| Data-Efficient Policy Evaluation Through Behavior Policy Search | Hanna, Thomas, Stone, Niekum | ICML | 2017 |

These papers establish the core IPS and DR estimators. The 2011 works ([README.md:1776-1778]()) are the canonical references for contextual bandit OPE. Dudík et al. 2011 introduces the DR estimator combining reward model (DM component) with IPS correction.

### Variance Reduction and Adaptive Estimators

| Paper | Authors | Venue | Year |
|-------|---------|-------|------|
| CAB: Continuous Adaptive Blending | Su, Wang, Santacatterina, Joachims | ICML | 2019 |
| Doubly robust off-policy evaluation with shrinkage | Su, Dimakopoulou, Krishnamurthy, Dudik | ICML | 2020 |
| Adaptive Estimator Selection for Off-Policy Evaluation | Su, Srinath, Krishnamurthy | ICML | 2020 |
| Subgaussian and Differentiable Importance Sampling | Metelli, Russo, Restelli | NeurIPS | 2021 |
| Confident Off-Policy Evaluation via Self-Normalized IS | Kuzborskij, Vernade, György, Szepesvári | AISTATS | 2021 |
| Off-policy Confidence Sequences | Karampatziakis, Mineiro, Ramdas | ICML | 2021 |
| Policy-Adaptive Estimator Selection for OPE | Udagawa, Kiyohara, Narita, Saito, Tateno | AAAI | 2023 |

Sources: [README.md:1708-1741](), [README.md:1661-1662]()

### Large Action Spaces

A significant cluster of recent papers addresses the variance explosion of IPS when the action space is large.

| Paper | Method | Venue | Year |
|-------|--------|-------|------|
| Off-Policy Evaluation for Large Action Spaces via Embeddings | MIPS (action embedding marginalization) | ICML | 2022 |
| Off-Policy Evaluation for Large Action Spaces via Conjunct Effect Modeling | COPE | ICML | 2023 |
| Offline Policy Evaluation in Large Action Spaces via Outcome-Oriented Action Grouping | Action grouping | WWW | 2023 |
| Off-Policy Evaluation for Large Action Spaces via Policy Convolution | Policy convolution | arXiv | 2023 |
| Doubly Robust Estimator for OPE with Large Action Spaces | DR + embeddings | arXiv | 2023 |

The MIPS estimator ([README.md:1680-1681]()) marginalizes propensity over action embeddings rather than raw actions. Saito et al. 2023 ([README.md:1654-1655]()) extends this with conjunct effect modeling to handle composite action components.

Sources: [README.md:1654-1655](), [README.md:1664-1673](), [README.md:1680-1681]()

### Slate and Ranking Policies

Slate recommendation evaluates policies that present an ordered list of items rather than a single action.

| Paper | Method/Setting | Venue | Year |
|-------|----------------|-------|------|
| Off-policy Evaluation for Slate Recommendation | Slate IPS | NeurIPS | 2017 |
| Counterfactual Evaluation of Slate Recommendations with Sequential Reward Interactions | Sequential interactions | KDD | 2020 |
| Control Variates for Slate Off-Policy Evaluation | Variance reduction via control variates | NeurIPS | 2021 |
| Off-Policy Evaluation of Slate Policies under Bayes Risk | Bayes risk framework | arXiv | 2021 |
| Doubly Robust OPE for Ranking Policies under Cascade Behavior Model | DR + cascade model | WSDM | 2022 |
| Off-Policy Evaluation of Ranking Policies under Diverse User Behavior | Multiple behavior models | KDD | 2023 |
| Distributional Off-Policy Evaluation for Slate Recommendations | Distributional estimates | arXiv | 2023 |
| Off-Policy Evaluation of Slate Bandit Policies via Optimizing Abstraction | Abstraction optimization | WWW | 2024 |

Sources: [README.md:1650-1651](), [README.md:1658-1660](), [README.md:1668-1670](), [README.md:1678-1679](), [README.md:1710-1711](), [README.md:1730-1731](), [README.md:1736-1737](), [README.md:1768-1769]()

### Distributional Robustness and Covariate Shift

| Paper | Authors | Venue | Year |
|-------|---------|-------|------|
| Confounding-Robust Policy Improvement | Kallus, Zhou | NeurIPS | 2018 |
| Balanced Policy Evaluation and Learning | Kallus | NeurIPS | 2018 |
| Policy Evaluation with Latent Confounders via Optimal Balance | Bennett, Kallus | NeurIPS | 2019 |
| Off-Policy Evaluation and Learning for External Validity under Covariate Shift | Uehara, Kato, Yasui | NeurIPS | 2020 |
| Distributionally Robust Policy Evaluation and Learning in Offline Contextual Bandits | Si, Zhang, Zhou, Blanchet | ICML | 2020 |
| Improving Offline Contextual Bandits with Distributional Robustness | Sakhi, Faury, Vasile | arXiv | 2020 |
| Doubly Robust Distributionally Robust OPE and Learning | Kallus, Mao, Wang, Zhou | ICML | 2022 |
| Distributionally Robust Policy Evaluation under General Covariate Shift | Guo, Liu, Yue, Liu | arXiv | 2024 |

Sources: [README.md:1652-1653](), [README.md:1682-1683](), [README.md:1734-1744](), [README.md:1748-1750](), [README.md:1760-1764]()

### Continuous and Structured Actions

| Paper | Authors | Venue | Year |
|-------|---------|-------|------|
| Policy Evaluation and Optimization with Continuous Treatments | Kallus, Zhou | AISTATS | 2018/2019 |
| Deep Jump Learning for OPE in Continuous Treatment Settings | Cai, Shi, Song, Lu | NeurIPS | 2021 |
| Local Metric Learning for OPE in Contextual Bandits with Continuous Actions | Lee et al. | NeurIPS | 2022 |
| Off-Policy Evaluation in Embedded Spaces | Lee, Arbour, Theocharous | arXiv | 2022 |

Sources: [README.md:1684-1685](), [README.md:1702-1703](), [README.md:1712-1713](), [README.md:1758-1759]()

### Conformal, Risk, and Distributional Prediction

| Paper | Authors | Venue | Year |
|-------|---------|-------|------|
| Off-Policy Risk Assessment in Contextual Bandits | Huang, Leqi, Lipton, Azizzadenesheli | arXiv | 2021 |
| Conformal Off-Policy Prediction in Contextual Bandits | Taufiq et al. | NeurIPS | 2022 |
| Offline Policy Evaluation with Out-of-Sample Guarantees | Ek, Zachariah | arXiv | 2023 |
| Quantile Off-Policy Evaluation via Deep Conditional Generative Learning | Xu et al. | arXiv | 2023 |

Sources: [README.md:1686-1688](), [README.md:1674-1677](), [README.md:1728-1729]()

### Off-Policy Evaluation with Multiple Logging Policies

| Paper | Authors | Venue | Year |
|-------|---------|-------|------|
| Effective Evaluation using Logged Bandit Feedback from Multiple Loggers | Agarwal, Basu, Schnabel, Joachims | KDD | 2018 |
| Optimal Off-Policy Evaluation from Multiple Logging Policies | Kallus, Saito, Uehara | ICML | 2021 |
| Variance-Optimal Augmentation Logging for Counterfactual Evaluation | Tucker, Joachims | WSDM | 2023 |

Sources: [README.md:1662-1663](), [README.md:1714-1715](), [README.md:1766-1767]()

---

## Diagram: README Section Structure and Entry Mapping

**Diagram: Section location and paper entry pattern in README.md**

```mermaid
flowchart TD
    README["README.md"]

    README --> OPE_TM_HEADER["Off-Policy Evaluation and Learning: Theory/Methods\n(README.md:1648)"]

    OPE_TM_HEADER --> CB_SECTION["Off-Policy Evaluation: Contextual Bandits\n(README.md:1649-1778)"]
    OPE_TM_HEADER --> RL_SECTION["Off-Policy Evaluation: Reinforcement Learning\n(README.md:1779+)"]
    OPE_TM_HEADER --> OPL_SECTION["Off-Policy Learning\n(README.md later)"]

    CB_SECTION --> ENTRY_FORMAT["Entry Format:\n- title link\n  author list venue year\n(README.md:11-15)"]

    CB_SECTION --> YEAR2024["2024 Papers\n(README.md:1650-1653)"]
    CB_SECTION --> YEAR2023["2023 Papers\n(README.md:1654-1677)"]
    CB_SECTION --> YEAR2022["2022 Papers\n(README.md:1678-1707)"]
    CB_SECTION --> YEAR2021["2021 Papers\n(README.md:1708-1731)"]
    CB_SECTION --> YEAR2020["2020 Papers\n(README.md:1732-1745)"]
    CB_SECTION --> YEAR2019["2019 Papers\n(README.md:1746-1757)"]
    CB_SECTION --> YEAR2018["2018 Papers\n(README.md:1758-1767)"]
    CB_SECTION --> FOUNDATIONAL["Pre-2018 Papers\n(README.md:1768-1778)"]
```

Sources: [README.md:1648-1778]()

---

## Diagram: Key Estimator Names Appearing in Paper Titles

The following named estimators and methods appear explicitly in paper titles and form a searchable vocabulary across the section:

```mermaid
graph LR
    subgraph "Bandit OPE README.md:1649-1778"
        IPS_TITLE["IPS / Inverse Propensity Score\n(Li et al. 2011, WSDM)"]
        DR_TITLE["Doubly Robust / DR\n(Dudik et al. 2011, ICML)"]
        SNIPS_TITLE["Self-Normalized IS\n(Kuzborskij et al. 2021, AISTATS)"]
        MIPS_TITLE["MIPS - via Embeddings\n(Saito & Joachims 2022, ICML)"]
        CAB_TITLE["CAB - Continuous Adaptive Blending\n(Su et al. 2019, ICML)"]
        COPE_TITLE["Conjunct Effect Modeling\n(Saito et al. 2023, ICML)"]
        CASCADE_DR_TITLE["Cascade DR\n(Kiyohara et al. 2022, WSDM)"]
        DRO_TITLE["Distributionally Robust OPE\n(Si et al. 2020, ICML)"]
    end

    IPS_TITLE --> SNIPS_TITLE
    IPS_TITLE --> MIPS_TITLE
    IPS_TITLE --> DR_TITLE
    DR_TITLE --> CASCADE_DR_TITLE
    DR_TITLE --> DRO_TITLE
    IPS_TITLE --> CAB_TITLE
    MIPS_TITLE --> COPE_TITLE
```

Sources: [README.md:1649-1778]()

---

## Relationship to Adjacent Sections

| Section | Overlap / Distinction |
|---------|-----------------------|
| [Offline RL: Theory/Methods](#2.2) | Contains a few contextual bandit papers focused on *policy optimization* under pessimism (e.g., Nguyen-Tang et al. 2022, Li et al. 2022, Brandfonbrener et al. 2021) rather than evaluation |
| [OPE: Reinforcement Learning](#3.3) | Sequential (MDP) setting; uses marginal importance weights, fitted Q-evaluation; shares DR structure with CB section |
| [Off-Policy Learning](#3.4) | Applies OPE estimators as optimization objectives; policy gradient from logged feedback |
| [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5) | Evaluates and compares the estimators cataloged here |

Papers covering both OPE and policy optimization (off-policy learning) may appear in both this section and [Section 3.4](#3.4). For example, Dudík et al. 2011 ([README.md:1774-1775]()) covers both evaluation and the optimization problem.

---

## Summary Statistics

| Dimension | Count / Notes |
|-----------|--------------|
| Total papers in section | ~64 |
| Line range in README.md | 1649–1778 |
| Earliest paper | Li et al. WSDM 2011 |
| Most common venues | ICML, NeurIPS, WSDM, KDD, AISTATS |
| Most active sub-topic (recent) | Large action spaces, slate policies |
| Maintainer-authored papers | Kiyohara, Saito (multiple entries) |

Sources: [README.md:1649-1778]()

---

# Page: OPE: Reinforcement Learning

# OPE: Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Off-Policy Evaluation (OPE) in the Reinforcement Learning setting** papers cataloged in `awesome-offline-rl`. The corresponding README section is `#### Off-Policy Evaluation: Reinforcement Learning` [README.md:1779]().

These papers address the problem of estimating the expected return of a target policy π_e using data generated by a different behavior policy b, where outcomes unfold over **sequences of state-action transitions** in a Markov Decision Process (MDP).

This is distinct from related sections:

- **Single-step (contextual bandit) OPE** — see [OPE: Contextual Bandits](#3.2)
- **Policy optimization using offline data** — see [Off-Policy Learning](#3.4)
- **Offline RL algorithms** that learn and improve policies — see [Offline RL: Theory and Methods](#2.2)
- **Empirical comparisons of OPE estimators** — see [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5)

The key challenges unique to the sequential RL setting relative to bandits are:
- **Compounding trajectory importance weights** — exponential variance growth over horizon
- **Temporal credit assignment** — rewards are delayed and depend on multi-step history
- **Long-horizon distribution shift** — states visited under π_e may differ substantially from those seen in the dataset
- **Partial observability and hidden confounders** — the Markov property may not hold on observable variables

---

## Location in README.md

**Diagram: README.md Section Hierarchy for OPE-RL**

```mermaid
graph TD
    README["README.md"]
    PAPERS["## Papers (line 41)"]
    OPE_TM["### Off-Policy Evaluation and Learning: Theory/Methods (line 1648)"]
    CB_SUB["#### Off-Policy Evaluation: Contextual Bandits (line 1649)"]
    RL_SUB["#### Off-Policy Evaluation: Reinforcement Learning (line 1779)"]
    OPL_SUB["#### Off-Policy Learning"]

    README --> PAPERS
    PAPERS --> OPE_TM
    OPE_TM --> CB_SUB
    OPE_TM --> RL_SUB
    OPE_TM --> OPL_SUB

    RL_SUB --> FIRST["line 1780: Distributional OPE with Bellman Residual (2024)"]
    RL_SUB --> SECOND["line 1782: Future-Dependent OPE in POMDPs (2023)"]
    RL_SUB --> DOTS["... (60+ entries through end of section)"]
```

Each paper entry follows the repository's standard format [README.md:11-15]():

```
- [title](paper link) [optional supplementary links]
  - author1, author2, and author3. arXiv/venue, year.
```

Sources: [README.md:11-15](), [README.md:1779-1785](), [README.md:1648-1650]()

---

## Methodological Taxonomy

**Diagram: OPE-RL Estimator Families (Conceptual to README Mapping)**

```mermaid
graph TD
    OPE_RL_SEC["OPE: RL Section (README.md:1779)"]

    OPE_RL_SEC --> DM["Direct Methods"]
    OPE_RL_SEC --> IS_FAM["Importance Sampling Family"]
    OPE_RL_SEC --> DR["Doubly Robust / Semiparametric"]
    OPE_RL_SEC --> MB["Model-Based OPE"]
    OPE_RL_SEC --> DIST["Distributional OPE"]
    OPE_RL_SEC --> CI["Confidence Intervals and Risk"]
    OPE_RL_SEC --> SPEC["Specialized Settings"]

    DM --> FQE["Fitted Q-Evaluation (FQE)"]
    DM --> REP["Representation Learning for OPE"]
    DM --> MS["Model Selection via Bellman Error"]

    IS_FAM --> SEQ_IS["Sequential IS (trajectory weights)"]
    IS_FAM --> MARG_IS["Marginal IS / DICE-style"]

    DR --> DR_SEQ["Doubly Robust Sequential"]
    DR --> SEMI["Semiparametric Efficiency"]

    MB --> AR_D["Autoregressive Dynamics Models"]
    MB --> MINIMAX_M["Minimax Model Learning"]

    DIST --> DIST_R["Return Distribution Estimation"]

    CI --> CONF_B["Conformal OPE"]
    CI --> HC["High-confidence OPE"]
    CI --> RISK_A["Risk Assessment"]

    SPEC --> POMDP["POMDPs / Hidden Confounders"]
    SPEC --> NONST["Non-stationary Environments"]
    SPEC --> MULTI["Multi-agent / Two-sided Markets"]
```

Sources: [README.md:1779-1912]()

---

## Estimator Families: Problem Formulation

**Diagram: OPE-RL Estimator Input/Output Pipeline (Mapped to README Entries)**

```mermaid
graph LR
    DATA["Fixed Dataset D (s,a,r,s' tuples)"]
    BEH["Behavior policy b"]
    TGT["Target policy pi_e"]

    BEH -->|"generated by"| DATA
    TGT -->|"to evaluate using"| DATA

    DATA --> FQE_N["FQE: minimize Bellman residual for Q^pi_e (README.md:1848-1849, 1854-1855, 1904-1905)"]
    DATA --> SIS_N["Sequential IS: w=prod(pi_e/b) over steps (README.md:1876-1877, 1890-1891)"]
    DATA --> MIS_N["Marginal IS: estimate d^pi_e/d^b ratio (README.md:1784-1785, 1802-1803, 1822-1823)"]
    DATA --> DR_N["Doubly Robust: DM + IS correction (README.md:1794-1795, 1906-1907)"]
    DATA --> MB_N["Model-based: learn T(s,a), simulate pi_e (README.md:1908-1909, 1910-1911)"]

    FQE_N --> EST["V^pi_e estimate"]
    SIS_N --> EST
    MIS_N --> EST
    DR_N --> EST
    MB_N --> EST
```

Sources: [README.md:1779-1912]()

---

## Paper Categories

### Direct Methods: Fitted Q-Evaluation and Value Estimation

Fitted Q-Evaluation (FQE) estimates the Q-function of the target policy π_e by minimizing Bellman residuals using the offline dataset. It is the RL analog of direct value estimation in bandits.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Distributional Off-policy Evaluation with Bellman Residual Minimization | arXiv | 2024 | [README.md:1780-1781]() |
| Off-Policy Fitted Q-Evaluation with Differentiable Function Approximators | ICML | 2022 | [README.md:1854-1855]() |
| On Well-posedness and Minimax Optimal Rates of Nonparametric Q-function Estimation | ICML | 2022 | [README.md:1848-1849]() |
| Bootstrapping Fitted Q-Evaluation for Off-Policy Inference | ICML | 2021 | [README.md:1904-1905]() |
| Variance-Aware Off-Policy Evaluation with Linear Function Approximation | NeurIPS | 2021 | [README.md:1894-1895]() |
| The Optimal Approximation Factors in Misspecified Off-Policy Value Function Estimation | ICML | 2023 | [README.md:1798-1799]() |
| A Sharp Characterization of Linear Estimators for Offline Policy Evaluation | arXiv | 2022 | [README.md:1884-1885]() |
| Sample Complexity of Nonparametric OPE on Low-Dimensional Manifolds using Deep Networks | arXiv | 2022 | [README.md:1882-1883]() |
| Optimal Uniform OPE and Model-based Offline RL in Time-Homogeneous Settings | NeurIPS | 2021 | [README.md:1900-1901]() |
| Beyond the Return: Off-policy Function Estimation under User-specified Error-measuring Distributions | NeurIPS | 2022 | [README.md:1856-1857]() |

### Marginal Importance Sampling / Stationary Distribution Correction

These methods estimate the **stationary distribution ratio** `d^π_e(s,a) / d^b(s,a)` rather than multiplying per-step policy ratios, directly avoiding exponential variance in long-horizon problems. This family is closely related to the DICE (Distribution Correction Estimation) class of methods.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Marginal Density Ratio for Off-Policy Evaluation in Contextual Bandits | NeurIPS | 2023 | [README.md:1784-1785]() |
| Scaling Marginalized Importance Sampling to High-Dimensional State-Spaces via State Abstraction | AAAI | 2023 | [README.md:1802-1803]() |
| Marginalized Importance Sampling for Off-Environment Policy Evaluation | arXiv | 2023 | [README.md:1822-1823]() |
| Minimax Weight Learning for Absorbing MDPs | arXiv | 2023 | [README.md:1840-1841]() |
| Low Variance Off-policy Evaluation with State-based Importance Sampling | arXiv | 2022 | [README.md:1876-1877]() |
| SOPE: Spectrum of Off-Policy Estimators | NeurIPS | 2021 | [README.md:1890-1891]() |

### Doubly Robust and Semiparametric Methods

Doubly robust (DR) estimators combine a direct model (DM) with an importance-weighted correction term; they remain consistent if either the value model or the density ratio model is correctly specified.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Deeply-Debiased Off-Policy Interval Estimation | ICML | 2021 | [README.md:1906-1907]() |
| Semiparametrically Efficient Off-Policy Evaluation in Linear MDPs | ICML | 2023 | [README.md:1794-1795]() |
| Statistically Efficient Variance Reduction with Double Policy Estimation | arXiv | 2023 | [README.md:1824-1825]() |
| Counterfactual-Augmented Importance Sampling for Semi-Offline Policy Evaluation | NeurIPS | 2023 | [README.md:1790-1791]() |
| Unifying Gradient Estimators for Meta-RL via Off-Policy Evaluation | NeurIPS | 2021 | [README.md:1892-1893]() |

### Distributional OPE

These papers extend OPE beyond estimating the **expected return** to estimating the **full distribution of returns**, enabling risk-sensitive evaluation.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Distributional Off-policy Evaluation with Bellman Residual Minimization | arXiv | 2024 | [README.md:1780-1781]() |
| Distributional Offline Policy Evaluation with Predictive Error Guarantees | ICML | 2023 | [README.md:1796-1797]() |
| Distributional Shift-Aware Off-Policy Interval Estimation: A Unified Error Quantification Framework | arXiv | 2023 | [README.md:1820-1821]() |

### Model-Based OPE

These papers learn an explicit dynamics model from offline data and use it to simulate rollouts under the target policy.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Autoregressive Dynamics Models for Offline Policy Evaluation and Optimization | ICLR | 2021 | [README.md:1908-1909]() |
| Minimax Model Learning | AISTATS | 2021 | [README.md:1910-1911]() |
| Improving Monte Carlo Evaluation with Offline Data | arXiv | 2023 | [README.md:1842-1843]() |
| Variational Latent Branching Model for Off-Policy Evaluation | ICLR | 2023 | [README.md:1804-1805]() |

### Confidence Intervals and Risk Assessment

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Universal Off-Policy Evaluation | NeurIPS | 2021 | [README.md:1896-1897]() |
| Conformal Off-Policy Evaluation in Markov Decision Processes | arXiv | 2023 | [README.md:1834-1835]() |
| Hallucinated Adversarial Control for Conservative Offline Policy Evaluation | arXiv | 2023 | [README.md:1836-1837]() |
| Robust Offline Policy Evaluation and Optimization with Heavy-Tailed Rewards | arXiv | 2023 | [README.md:1812-1813]() |
| Off-Policy Risk Assessment for Markov Decision Processes | AISTATS | 2022 | [README.md:1866-1867]() |
| Multiple-policy High-confidence Policy Evaluation | AISTATS | 2023 | [README.md:1806-1807]() |
| First-order Policy Optimization for Robust Policy Evaluation | arXiv | 2023 | [README.md:1844-1845]() |

### POMDP and Confounded Settings

When the environment is partially observable or contains hidden confounders, standard MDP-based OPE fails because the Markov property does not hold on observable variables.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Future-Dependent Value-Based Off-Policy Evaluation in POMDPs | NeurIPS | 2023 | [README.md:1782-1783]() |
| A Minimax Learning Approach to OPE in Confounded Partially Observable MDPs | ICML | 2022 | [README.md:1846-1847]() |
| Off-Policy Evaluation for Episodic Partially Observable MDPs under Non-Parametric Models | NeurIPS | 2022 | [README.md:1860-1861]() |
| An Instrumental Variable Approach to Confounded Off-Policy Evaluation | ICML | 2023 | [README.md:1792-1793]() |
| Robust Fitted-Q-Evaluation under Sequentially Exogenous Unobserved Confounders | arXiv | 2023 | [README.md:1838-1839]() |
| Statistical Estimation of Confounded Linear MDPs: An Instrumental Variable Approach | arXiv | 2022 | [README.md:1878-1879]() |
| Offline Policy Evaluation and Optimization under Confounding | arXiv | 2022 | [README.md:1870-1871]() |
| Offline Reinforcement Learning for Human-Guided Human-Machine Interaction with Private Information | arXiv | 2022 | [README.md:1868-1869]() |

### Non-stationary Environments

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Off-Policy Evaluation for Action-Dependent Non-stationary Environments | NeurIPS | 2022 | [README.md:1862-1863]() |
| Asymptotically Unbiased Off-Policy Evaluation when Reusing Old Data in Nonstationary Environments | arXiv | 2023 | [README.md:1826-1827]() |
| Off-policy Evaluation in Doubly Inhomogeneous Environments | arXiv | 2023 | [README.md:1828-1829]() |

### Model Selection and Hyperparameter Tuning

A key practical problem in offline RL is **selecting among multiple candidate policies or estimators** without any online interaction. These papers develop principled selection criteria.

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| Revisiting Bellman Errors for Offline Model Selection | ICML | 2023 | [README.md:1800-1801]() |
| Oracle Inequalities for Model Selection in Offline Reinforcement Learning | NeurIPS | 2022 | [README.md:1858-1859]() |
| Towards Hyperparameter-free Policy Selection for Offline Reinforcement Learning | NeurIPS | 2021 | [README.md:1898-1899]() |
| A Theoretical Framework of Almost Hyperparameter-free Hyperparameter Selection Methods for OPE | arXiv | 2022 | [README.md:1888-1889]() |
| When is Offline Policy Selection Sample Efficient for Reinforcement Learning? | arXiv | 2023 | [README.md:1814-1815]() |

### Representation Learning for OPE

| Paper | Venue | Year | README.md Lines |
|-------|-------|------|----------------|
| State-Action Similarity-Based Representations for Off-Policy Evaluation | NeurIPS | 2023 | [README.md:1786-1787]() |
| Learning Bellman Complete Representations for Offline Policy Evaluation | ICML | 2022 | [README.md:1850-1851]() |
| π2vec: Policy Representations with Successor Features | arXiv | 2023 | [README.md:1832-1833]() |
| State Relevance for Off-Policy Evaluation | ICML | 2021 | [README.md:1902-1903]() |

### Special Settings and Applications

| Paper | Setting | Venue | Year | README.md Lines |
|-------|---------|-------|------|----------------|
| Off-Policy Evaluation for Human Feedback | RLHF evaluation | NeurIPS | 2023 | [README.md:1788-1789]() |
| Off-Policy Evaluation with Online Adaptation for Robot Exploration | Robotics | RA-L | 2023 | [README.md:1808-1809]() |
| Conservative Exploration for Policy Optimization via OPE | Exploration | arXiv | 2023 | [README.md:1810-1811]() |
| A Multi-Agent RL Framework for Off-Policy Evaluation in Two-sided Markets | Multi-agent | arXiv | 2022 | [README.md:1886-1887]() |
| Stateful Offline Contextual Policy Evaluation and Learning | Stateful bandits | AISTATS | 2022 | [README.md:1864-1865]() |
| Supervised Off-Policy Ranking | Policy ranking | ICML | 2022 | [README.md:1852-1853]() |
| Offline Policy Evaluation for RL with Adaptively Collected Data | Adaptive logging | arXiv | 2023 | [README.md:1830-1831]() |
| Sample Complexity of Preference-Based Nonparametric OPE | Preference learning | arXiv | 2023 | [README.md:1816-1817]() |
| Bridging the Gap Between Offline and Online RL Evaluation Methodologies | Evaluation gap | arXiv | 2022 | [README.md:1872-1873]() |
| Safe Evaluation For Offline Learning: Are We Ready To Deploy? | Safety | arXiv | 2022 | [README.md:1874-1875]() |

Sources: [README.md:1779-1912]()

---

## Key Methodological Themes

### Sequential IS vs. Marginal IS

Standard **sequential importance sampling** weights a trajectory by the product of per-step ratios:

```
w(τ) = ∏_{t=0}^{T} π_e(a_t | s_t) / b(a_t | s_t)
```

This product grows exponentially in variance with horizon T. **Marginal importance sampling** (MIS) breaks this by directly estimating the stationary distribution ratio `d^π_e(s,a) / d^b(s,a)` — avoiding the sequential product entirely. The SOPE paper [README.md:1890-1891]() catalogs the full spectrum of estimators between these extremes.

### Bellman Error as a Model Selection Proxy

The **Revisiting Bellman Errors for Offline Model Selection** paper [README.md:1800-1801]() and related work examine when Bellman error reliably ranks policies offline. The **Oracle Inequalities for Model Selection** paper [README.md:1858-1859]() provides formal conditions (related to Bellman completeness of the function class) under which this is valid. The `code` artifact for the Bellman error paper is available at the `SBV` repository linked from [README.md:1800-1801]().

### Handling Partial Observability

When observations are insufficient to recover the Markov state, standard FQE produces biased estimates. The **Future-Dependent Value-Based OPE in POMDPs** [README.md:1782-1783]() paper uses proxy variables (functions of future observations) to identify and estimate the value function. The confounded POMDP minimax approach [README.md:1846-1847]() formulates identification as a minimax problem solvable with offline data.

### Instrumental Variables for Confounded Settings

When hidden confounders affect both the behavior policy and the environment, standard OPE estimators are biased. Several papers address this using **instrumental variable** (IV) techniques: the IV approach to confounded OPE [README.md:1792-1793]() and the statistical estimation of confounded linear MDPs [README.md:1878-1879]() both use external instruments to identify causal effects.

---

## Relationship to Other Sections

**Diagram: Section 3.3 in Repository Context**

```mermaid
graph LR
    OPE_RL["OPE: RL (Section 3.3) README.md:1779"]
    OPE_CB["OPE: Contextual Bandits (Section 3.2) README.md:1649"]
    OPL["Off-Policy Learning (Section 3.4)"]
    ORL_TM["Offline RL: Theory/Methods (Section 2.2) README.md:80"]
    BENCH["OPE/OPL: Benchmarks (Section 3.5)"]
    REVIEW["OPE/OPL: Reviews (Section 3.1)"]

    OPE_CB -->|"single-step special case of"| OPE_RL
    OPE_RL -->|"OPE used for model selection in"| ORL_TM
    OPE_RL -->|"evaluation component of"| OPL
    OPE_RL -->|"empirical study in"| BENCH
    REVIEW -->|"surveys methods in"| OPE_RL
```

Sources: [README.md:1648-1649](), [README.md:1779](), [README.md:80]()

---

# Page: Off-Policy Learning

# Off-Policy Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the **Off-Policy Learning (OPL)** subsection of the repository, located under "Off-Policy Evaluation and Learning: Theory/Methods" in [README.md](README.md). It catalogs papers where the primary goal is to **optimize or learn a new policy** using data collected under a different behavior policy, rather than merely evaluating a fixed policy.

This section is distinct from:
- **OPE: Contextual Bandits** ([3.2](#3.2)) — focuses on *estimating* the value of a target policy in single-step settings
- **OPE: Reinforcement Learning** ([3.3](#3.3)) — focuses on *estimating* policy value in sequential decision-making settings
- **Offline RL: Theory/Methods** ([2.2](#2.2)) — focuses on learning policies in full Markov Decision Process (MDP) settings, with temporal credit assignment and multi-step returns

OPL occupies the intersection of policy optimization and logged data, typically without full sequential MDP structure, and often with single-step or short-horizon settings such as contextual bandits.

---

## Position in the Repository Taxonomy

**Diagram: OPL Location in README.md Section Hierarchy**

```mermaid
graph TD
    README["README.md"]
    PAPERS["## Papers"]
    OPE_TM["### Off-Policy Evaluation and Learning: Theory/Methods"]
    CB["#### Off-Policy Evaluation: Contextual Bandits"]
    RL_OPE["#### Off-Policy Evaluation: Reinforcement Learning"]
    OPL["#### Off-Policy Learning"]
    BENCH["### Off-Policy Evaluation and Learning: Benchmarks/Experiments"]
    APPS["### Off-Policy Evaluation and Learning: Applications"]

    README --> PAPERS
    PAPERS --> OPE_TM
    OPE_TM --> CB
    OPE_TM --> RL_OPE
    OPE_TM --> OPL
    PAPERS --> BENCH
    PAPERS --> APPS
```

Sources: [README.md:19-40]()

---

## Conceptual Role of Off-Policy Learning

Off-Policy Learning addresses the problem of finding an improved or optimal policy when direct online experimentation is costly or unethical. The learner has access only to a historical dataset of interactions collected by a separate **behavior policy** (also called the logging policy).

**Diagram: OPL Data Flow in README.md Context**

```mermaid
flowchart LR
    BP["Behavior Policy\n(logging policy)"]
    ENV["Environment"]
    LOG["Logged Dataset\n(context, action, reward)"]
    OPL_ALGO["OPL Algorithm\n(importance weighting,\ndoubly robust, etc.)"]
    TARGET["Learned Target Policy"]

    BP -- "takes action" --> ENV
    ENV -- "observes reward" --> LOG
    LOG -- "offline input" --> OPL_ALGO
    OPL_ALGO -- "outputs" --> TARGET
```

Sources: [README.md:1648-1912](), [README.md:56-58]()

---

## Distinguishing OPL from Related Sections

| Dimension | OPE: CB ([3.2](#3.2)) | OPE: RL ([3.3](#3.3)) | OPL ([3.4](#3.4)) | Offline RL ([2.2](#2.2)) |
|---|---|---|---|---|
| **Primary Goal** | Estimate policy value | Estimate policy value | Optimize/learn policy | Learn optimal policy |
| **Typical Setting** | Contextual bandits | Sequential MDP | Contextual bandits / short horizon | Full MDP |
| **Output** | Value estimate | Value estimate | Optimized policy | Learned policy |
| **Key Technique** | IPS, DR estimators | Fitted Q-evaluation, MIS | Policy gradient, CRM, DR optimization | Conservative Q-learning, model-based methods |
| **Markov Structure** | Not required | Required | Optional | Required |

Sources: [README.md:1649-1912](), [README.md:44-79]()

---

## Paper Entry Format

All papers in this section follow the standard repository entry format defined at [README.md:11-15]():

```
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals, year.
```

Optional supplementary links (e.g., `[code]`, `[video]`, `[blog]`) may follow the title link on the same line, as seen in other sections of the repository.

**Diagram: Paper Entry Fields Mapped to README.md Template**

```mermaid
graph LR
    ENTRY["Paper Entry\nin README.md"]
    TITLE["[title](paper link)\n— hyperlinked title"]
    LINKS["[code], [blog], [video]\n— optional supplementary links"]
    AUTHORS["author1, author2, ...\n— comma-separated author list"]
    VENUE["arXiv / conference / journal\n— publication venue"]
    YEAR["year\n— 4-digit publication year"]

    ENTRY --> TITLE
    ENTRY --> LINKS
    ENTRY --> AUTHORS
    ENTRY --> VENUE
    ENTRY --> YEAR
```

Sources: [README.md:11-15]()

---

## Key Methodological Themes

Papers in the OPL section organize around several recurring algorithmic approaches:

### Importance Sampling-Based Policy Optimization

These methods reweight logged samples to estimate the expected reward under the target policy, then optimize that estimate directly.

- **IPS policy gradient** — uses inverse propensity scores to correct for distributional shift between behavior and target policies
- **Self-Normalized IPS (SNIPS)** — normalizes importance weights to reduce variance
- **Counterfactual Risk Minimization (CRM)** — frames policy learning as empirical risk minimization on counterfactually reweighted losses

### Doubly Robust Policy Optimization

Combines a direct reward model (DM) with importance-weighted corrections. The resulting estimator is consistent if *either* the reward model or the propensity model is correctly specified. Papers in this category extend doubly robust evaluation from [3.2](#3.2) to the optimization setting.

### Variance Regularization

Policy gradient estimates from logged data can have very high variance when importance weights are large. This class of methods adds explicit regularization terms to penalize variance during optimization, often trading off bias for substantially lower variance.

### Safe Policy Improvement

A constrained variant: the learned policy must not perform worse than the behavior policy by more than a specified threshold with high probability. Related papers also appear in [3.2](#3.2) and in the Offline RL section [2.2](#2.2).

### Direct Method Optimization

Uses a learned reward model (regressor) to predict counterfactual outcomes, then optimizes the policy against that model without importance weighting. Susceptible to reward model bias but often lower variance than IPS-based methods.

**Diagram: OPL Method Taxonomy by Estimator Type**

```mermaid
graph TD
    OPL_METHODS["OPL Algorithms\n(#### Off-Policy Learning)"]

    IPS_GROUP["Importance Sampling\nFamily"]
    DR_GROUP["Doubly Robust\nFamily"]
    DM_GROUP["Direct Method\nFamily"]
    CONSTRAINED["Constrained /\nSafe Learning"]

    OPL_METHODS --> IPS_GROUP
    OPL_METHODS --> DR_GROUP
    OPL_METHODS --> DM_GROUP
    OPL_METHODS --> CONSTRAINED

    IPS_GROUP --> IPS["IPS Gradient"]
    IPS_GROUP --> SNIPS["Self-Normalized IPS"]
    IPS_GROUP --> CRM["Counterfactual Risk\nMinimization (CRM)"]

    DR_GROUP --> DR_OPT["DR Policy Optimization"]
    DR_GROUP --> VARDR["Variance-Regularized DR"]

    DM_GROUP --> REWARD_MODEL["Reward Model +\nPolicy Search"]

    CONSTRAINED --> SPI["Safe Policy Improvement"]
    CONSTRAINED --> BUDGET["Budget-Constrained\nLearning"]
```

Sources: [README.md:1648-1912](), [README.md:1708-1777]()

---

## Relationship to Neighboring Sections

Several papers in the repository straddle OPL and adjacent sections. The following patterns clarify placement:

| Paper type | Likely section in README.md |
|---|---|
| Estimator theory only, no optimization | `#### Off-Policy Evaluation: Contextual Bandits` |
| Combined evaluation + optimization (DR paper covers both) | `#### Off-Policy Evaluation: Contextual Bandits` |
| Sequential MDP evaluation | `#### Off-Policy Evaluation: Reinforcement Learning` |
| Primary contribution is policy optimization algorithm | `#### Off-Policy Learning` |
| Full MDP + pessimism / conservatism | `### Offline RL: Theory/Methods` |
| Empirical comparison of OPL methods | `### Off-Policy Evaluation and Learning: Benchmarks/Experiments` |
| OPL applied to recommender systems, ads, healthcare | `### Off-Policy Evaluation and Learning: Applications` |

For benchmarks and experiments in this space, see [3.5](#3.5). For applications of OPL to real-world domains such as recommendation systems and advertising, also see [3.5](#3.5).

Sources: [README.md:19-40](), [README.md:1648-1648]()

---

## How to Navigate This Section

The Off-Policy Learning entries appear in [README.md]() after the `#### Off-Policy Evaluation: Reinforcement Learning` subsection (which ends near [README.md:1912]()) and before the `### Off-Policy Evaluation and Learning: Benchmarks/Experiments` section.

To locate this section directly:
1. Open [README.md]()
2. Search for the header `#### Off-Policy Learning`
3. All entries below that header (until the next `###` header) belong to this section

Each entry links to the primary paper (typically on arXiv or a conference proceedings page), optionally followed by supplementary resources. Author, venue, and year metadata follow on the next line in the standard format defined at [README.md:11-15]().

For contributing new OPL papers, see the contributing guidelines described in [1.2](#1.2).

Sources: [README.md:11-15](), [README.md:1-17]()

---

# Page: OPE/OPL: Benchmarks, Experiments, and Applications

# OPE/OPL: Benchmarks, Experiments, and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the two final sub-sections of the Off-Policy Evaluation and Learning (OPE/OPL) portion of the `README.md`:

- **Off-Policy Evaluation and Learning: Benchmarks/Experiments** — papers that introduce standardized datasets, simulation environments, or systematic empirical comparisons of OPE/OPL estimators.
- **Off-Policy Evaluation and Learning: Applications** — papers that deploy OPE or OPL techniques in real-world production or near-production settings.

These sections do not introduce new theoretical methods. For the estimators and learning algorithms that these benchmarks evaluate, see:
- [OPE: Contextual Bandits](#3.2) — importance sampling, doubly robust, and direct method estimators
- [OPE: Reinforcement Learning](#3.3) — value-based estimation, marginal importance weights, sequential evaluation
- [Off-Policy Learning](#3.4) — policy optimization using logged data

For benchmark and application papers specific to **Offline RL** (not OPE/OPL), see [Offline RL: Benchmarks and Experiments](#2.3) and [Offline RL: Applications](#2.4).

---

## Location in the Repository

Both sub-sections are flat lists in `README.md` under the top-level `## Papers` heading. Their table of contents entries appear at [README.md:32-33]():

```
- [Off-Policy Evaluation and Learning: Benchmarks/Experiments](...)
- [Off-Policy Evaluation and Learning: Applications](...)
```

**Diagram: Placement of These Sub-Sections in README.md Structure**

```mermaid
graph TD
    README_FILE["README.md"]
    PAPERS_HEADING["## Papers"]
    REVIEW_HEADING["### Review/Survey/Position Papers"]
    THEORY_HEADING["### Off-Policy Evaluation and Learning: Theory/Methods"]
    CB_HEADING["#### Off-Policy Evaluation: Contextual Bandits\n[README.md:1649-1778]"]
    RL_HEADING["#### Off-Policy Evaluation: Reinforcement Learning\n[README.md:1779+]"]
    OPL_HEADING["#### Off-Policy Learning"]
    BENCH_HEADING["### Off-Policy Evaluation and Learning: Benchmarks/Experiments\nanchor: #off-policy-evaluation-and-learning-benchmarksexperiments"]
    APPS_HEADING["### Off-Policy Evaluation and Learning: Applications\nanchor: #off-policy-evaluation-and-learning-applications"]

    README_FILE --> PAPERS_HEADING
    PAPERS_HEADING --> REVIEW_HEADING
    PAPERS_HEADING --> THEORY_HEADING
    THEORY_HEADING --> CB_HEADING
    THEORY_HEADING --> RL_HEADING
    THEORY_HEADING --> OPL_HEADING
    PAPERS_HEADING --> BENCH_HEADING
    PAPERS_HEADING --> APPS_HEADING
```

Sources: [README.md:19-40](), [README.md:32-33]()

---

## Paper Entry Format

Every entry in both sub-sections uses the standard format defined at [README.md:11-15]():

```
- [title](paper link) [optional supplementary links]
  - author1, author2, and author3. Venue, year.
```

Optional supplementary links may include `[code]`, `[website]`, `[dataset]`, `[video]`, `[blog]`, or `[podcast]`.

**Diagram: README.md Entry Format Mapped to Fields**

```mermaid
graph LR
    ENTRY["Paper entry\n[README.md:11-15]"]
    TITLE_FIELD["- [title](paper_link)\nHyperlinked paper title"]
    SUPPL["[links]\ncode, website, dataset,\nvideo, blog, podcast"]
    META["  - authors.\n  Venue, Year."]

    ENTRY --> TITLE_FIELD
    ENTRY --> SUPPL
    ENTRY --> META
```

Sources: [README.md:11-15]()

---

## Benchmarks and Experiments

### What These Papers Contribute

Papers in this sub-section provide infrastructure that supports the evaluation and comparison of OPE/OPL methods covered in [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4). The key contribution types are:

| Contribution Type | Description | Typical Venue |
|---|---|---|
| Real-world logged datasets | Production traffic logs with known policy propensities | KDD, NeurIPS |
| Simulation frameworks | Software environments where the true policy value is computable | JMLR, NeurIPS |
| Estimator comparison studies | Controlled empirical studies across multiple OPE methods | ICML, AISTATS |
| Data collection strategies | Analysis of how logging policy choice affects estimator quality | ICML, NeurIPS |
| Hyperparameter selection protocols | Methods for selecting among OPE estimators without a held-out test set | AAAI, ICML |

### Key Evaluation Axes

Benchmark papers in this section evaluate estimators along these axes:

- **Bias** — whether the estimator's expected value matches the true policy value
- **Variance** — statistical spread across repeated samples from the same logging distribution
- **Mean Squared Error (MSE)** — combined bias-variance performance
- **Sample efficiency** — how performance degrades as logged dataset size decreases
- **Robustness** — sensitivity to large propensity ratios or distributional shift between logging and target policies

### Relationship to Theory Papers

**Diagram: Theory-to-Benchmark Dependency in README.md**

```mermaid
flowchart TD
    IPS["IPS / SNIPS estimators\n[OPE: Contextual Bandits,\nREADME.md:1649-1778]"]
    DR["DR / DM estimators\n[OPE: Contextual Bandits,\nREADME.md:1649-1778]"]
    FQE["FQE / DICE / Marginal IS\n[OPE: Reinforcement Learning,\nREADME.md:1779+]"]
    OPL["Policy gradient / DR-learning\n[Off-Policy Learning section]"]

    IPS --> BENCH_CB["OPE/OPL: Benchmarks/Experiments\n### Off-Policy Evaluation and Learning:\nBenchmarks/Experiments"]
    DR --> BENCH_CB
    FQE --> BENCH_RL["OPE/OPL: Benchmarks/Experiments\n(RL setting)"]
    OPL --> BENCH_RL

    BENCH_CB --> REAL_DATA["Real-world logged feedback\n(e.g., Open Bandit Dataset)"]
    BENCH_CB --> SYNTH["Synthetic simulator\nbased evaluation"]
    BENCH_RL --> SEQ_ENV["Sequential decision\nenvironments"]
```

Sources: [README.md:1648-1779](), [README.md:32]()

### Connection to Open Source Implementations

Several benchmark papers in this sub-section are accompanied by software packages. The `README.md` Open Source Software section ([README.md:34](), see also [Open Source Software and Implementations](#4.1)) catalogs corresponding libraries. Notable examples from the maintainers' own work include:

- **Open Bandit Pipeline (`obp`)** — benchmark toolkit for OPE in contextual bandits, used by many papers in [3.2](#3.2)
- **SCOPE-RL** — a simulation framework for sequential OPE, relevant to [3.3](#3.3)

When a benchmark paper ships with code, the entry in `README.md` includes a `[[code](link)]` field immediately after the paper title.

---

## Applications

### Application Domains

The Applications sub-section catalogs papers that deploy OPE or OPL methods in real systems. The core domains represented are:

| Domain | OPE/OPL Role | Representative Venues |
|---|---|---|
| Recommendation systems | Evaluate new ranking/slating policies without A/B tests | KDD, WSDM, WWW, RecSys |
| E-commerce / advertising | Evaluate bidding and promotion policies offline | KDD, WWW |
| Healthcare | Estimate effect of counterfactual treatment sequences | CHIL, NeurIPS (ML4H) |
| Dialogue systems | Evaluate conversational response policies offline | ACL, EMNLP, SIGDial |
| Education | Off-policy evaluation of tutoring interventions | IJCNN, arXiv |

The recommendation systems domain receives the heaviest coverage, reflecting the origin of many core OPE methods (importance-weighted evaluation of ranking policies). This aligns with the contextual bandit methods in [OPE: Contextual Bandits](#3.2), where several visible entries reference slates, cascades, and position bias models for ranking [README.md:1658-1769]().

### Theory-to-Application Mapping

**Diagram: Estimator Type to Application Domain in README.md**

```mermaid
flowchart LR
    CB_EST["Off-Policy Evaluation: Contextual Bandits\n#### anchor in README.md\n(IPS, DR, slate OPE, ranking OPE)"]
    RL_EST["Off-Policy Evaluation: Reinforcement Learning\n#### anchor in README.md\n(FQE, MIS, DICE)"]
    OPL_EST["Off-Policy Learning\n#### anchor in README.md\n(policy gradient, DRO)"]

    CB_EST --> RECSYS_APP["Recommendation system\npolicy evaluation\n(click, conversion, slate metrics)"]
    CB_EST --> ECOMM_APP["E-commerce / ad\nbidding policy evaluation"]
    RL_EST --> HEALTH_APP["Healthcare treatment\npolicy evaluation\n(sequential clinical decisions)"]
    RL_EST --> ROBOT_APP["Robotics / navigation\n(RA-L 2023 visible at README.md:1808)"]
    OPL_EST --> DIALOGUE_APP["Dialogue / NLP\npolicy optimization"]
    OPL_EST --> RECSYS_OPL["Recommendation\npolicy learning"]
```

Sources: [README.md:1648-1779](), [README.md:33]()

---

## Contrast with Offline RL Benchmarks and Applications

The OPE/OPL Benchmarks/Applications entries are distinct from the Offline RL counterparts ([2.3](#2.3), [2.4](#2.4)) in the following ways:

| Characteristic | OPE/OPL Benchmarks/Apps (this page) | Offline RL Benchmarks/Apps ([2.3](#2.3), [2.4](#2.4)) |
|---|---|---|
| Primary task | Estimating policy *value* from logged interactions | Learning a policy from static trajectory data |
| Typical data granularity | Single-step or short-horizon bandit feedback | Full multi-step trajectories in an MDP |
| Common test environments | E-commerce logs, recommendation logs | D4RL, RL Unplugged, MuJoCo, Atari |
| Policy representation | Usually stochastic (propensity-based) | Deterministic or stochastic neural network |
| Key evaluation metric | MSE / relative MSE of the value estimator | Normalized cumulative reward of the learned policy |
| Prominent real-world domains | Recommendation, advertising, healthcare bandits | Robotics, traffic control, healthcare (RL) |

Note that some papers touch both areas — for example, OPL papers that learn policies from recommendation logs also require offline RL-style evaluation. The section boundary in the README follows the primary methodological framing of each paper.

---

## Organization Within Each Sub-Section

Both sub-sections are flat (no further subdivisions by domain or method type). Papers appear roughly in reverse chronological order, with conference papers generally listed before arXiv preprints from the same year. The same entry format applies throughout [README.md:11-15]().

| Sub-section | README anchor | Position in file |
|---|---|---|
| OPE/OPL: Benchmarks/Experiments | `#off-policy-evaluation-and-learning-benchmarksexperiments` | After Off-Policy Learning section [README.md:32]() |
| OPE/OPL: Applications | `#off-policy-evaluation-and-learning-applications` | Final OPE/OPL sub-section [README.md:33]() |

For contributing new papers to either sub-section, see [Contributing](#1.2). The standard pull request process applies, and the entry must follow the format at [README.md:11-15]().

Sources: [README.md:32-33](), [README.md:11-15]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the non-paper resources in the `awesome-offline-rl` repository. These resources complement the paper catalog by pointing to runnable implementations, informal explanations, community events, and recorded learning materials relevant to offline RL and off-policy evaluation.

For paper-based content, see the [Offline Reinforcement Learning](#2) and [Off-Policy Evaluation and Learning](#3) pages. This page covers everything in the repository **outside** the Papers section: the Open Source Software/Implementations section, the Blog/Podcast section, the Related Workshops section, and the Tutorials/Talks/Lectures section, as organized in [README.md:34-39]().

---

## Structure of the Resources Section

The repository organizes resources into four distinct categories under the main `README.md` table of contents.

**Taxonomy of the Resources Section in `README.md`**

```mermaid
graph TD
  README["README.md"]
  OSS["Open Source Software /\nImplementations"]
  BLOG["Blog / Podcast"]
  WORKSHOPS["Related Workshops"]
  TUTORIALS["Tutorials / Talks / Lectures"]

  BLOG --> BLOG_BLOG["Blog"]
  BLOG --> BLOG_PODCAST["Podcast"]

  README --> OSS
  README --> BLOG
  README --> WORKSHOPS
  README --> TUTORIALS
```

Sources: [README.md:19-39]()

---

## 4.1 Open Source Software and Implementations

This section of the repository catalogs publicly available libraries, datasets, and tools that implement or support offline RL and OPE methods. Implementations are also referenced inline throughout the Papers section using `[[code]]`, `[[software]]`, and `[[dataset]]` annotation tags.

### Key Software Implementations

The following table summarizes notable codebases referenced directly in the `README.md` paper entries. Each row cites the inline reference where the link appears.

| Tool / Library | GitHub Path (as referenced) | Role | Source Line |
|---|---|---|---|
| `d3rlpy` | `github.com/takuseno/d3rlpy` | General offline deep RL library | [README.md:1371-1372]() |
| `CORL` | `github.com/corl-team/CORL` | Research-oriented offline RL library | [README.md:1331-1332]() |
| `D4RL` | `github.com/rail-berkeley/d4rl` | Benchmark datasets for offline RL | [README.md:1385-1386]() |
| `RLDS` | `github.com/google-research/rlds` | RL dataset generation and sharing | [README.md:1379-1380]() |
| `dice_rl` | `github.com/google-research/dice_rl` | DICE-based OPE software | [README.md:1167]() |
| `CQL` | `github.com/aviralkumar2907/CQL` | Conservative Q-Learning implementation | [README.md:1227-1228]() |
| `BEAR` | `github.com/aviralkumar2907/BEAR` | Bootstrapping error reduction for offline RL | [README.md:1269-1270]() |
| `MOPO` | `github.com/tianheyu927/mopo` | Model-based offline policy optimization | [README.md:1231-1232]() |
| `neorl` | `agit.ai/Polixir/neorl` | Near real-world offline RL benchmark | [README.md:1361-1362]() |
| `exorl` | `github.com/denisyarats/exorl` | Exploratory data for offline RL | [README.md:1349-1350]() |
| `rl_unplugged` | `github.com/deepmind/deepmind-research/tree/master/rl_unplugged` | Offline RL benchmark suite | [README.md:1387-1388]() |
| `PLAS` | `github.com/Wenxuan-Zhou/PLAS` | Latent action space offline RL | [README.md:1253-1254]() |
| `COG` | `github.com/avisingh599/cog` | Connecting new skills to past experience | [README.md:1249-1250]() |
| `OfflineRL` | `github.com/ml-jku/OfflineRL` | Dataset characteristics study codebase | [README.md:1373-1374]() |
| `RL4RS` | `github.com/fuxiAIlab/RL4RS` | Real-world RL recommender benchmark | [README.md:1559-1560]() |
| `HyQ` | `github.com/yudasong/HyQ` | Hybrid offline+online RL | [README.md:551-552]() |
| `vip` | `github.com/facebookresearch/vip` | Visual reward and representation pre-training | [README.md:537-538]() |
| `PTR` | `github.com/Asap7772/PTR` | Pre-training for robots with offline RL | [README.md:1503-1504]() |
| `POR` | `github.com/ryanxhr/POR` | Policy-guided imitation for offline RL | [README.md:823-824]() |
| `MCAC` | `github.com/albertwilcox/mcac` | Monte Carlo augmented actor-critic | [README.md:773-774]() |
| `CIRS` | `github.com/chongminggao/CIRS-codes` | Counterfactual interactive recommender | [README.md:1531-1532]() |
| `EGPO` | `github.com/decisionforce/EGPO` | Expert-guided policy optimization | [README.md:1593-1594]() |
| `cwbc` | `github.com/tung-nd/cwbc` | Conservative behavioral cloning | [README.md:659-660]() |
| `offline-glucose` | `github.com/hemerson1/offline-glucose` | Offline RL for blood glucose control | [README.md:1529-1530]() |
| `DCUR` | `github.com/DanielTakeshi/DCUR` | Data curriculum for RL teaching | [README.md:983-984]() |
| `RC-OfflineRL` | `github.com/JayanthRR/RC-OfflineRL` | Resource-constrained offline RL | [README.md:977-978]() |
| `CUSUM-RL` | `github.com/limengbinggz/CUSUM-RL` | RL in nonstationary environments | [README.md:743-744]() |
| `rgb_stacking` | `github.com/deepmind/rgb_stacking` | Robotic stacking with offline RL | [README.md:929-930]() |

### Key OPE-Specific Tools

| Tool | GitHub Path | Role | Source Line |
|---|---|---|---|
| `MultipleLoggers` | `github.com/CausalML/MultipleLoggers` | OPE from multiple logging policies | [README.md:1714-1715]() |
| `NaturalStochasticOPE` | `github.com/CausalML/NaturalStochasticOPE` | Efficient OPE for stochastic policies | [README.md:1217-1218]() |
| `wsdm2022-cascade-dr` | `github.com/aiueola/wsdm2022-cascade-dr` | Doubly robust OPE for ranking | [README.md:1678-1679]() |
| `icml2022-mips` | `github.com/usaito/icml2022-mips` | OPE for large action spaces via embeddings | [README.md:1680-1681]() |
| `SBV` | `github.com/jzitovsky/SBV` | Bellman error-based offline model selection | [README.md:1800-1801]() |
| `CausalMARL` | `github.com/RunzheStat/CausalMARL` | Multi-agent RL framework for OPE | [README.md:1886-1887]() |
| `oef` | `github.com/SecurityGames/oef` | Offline equilibrium finding | [README.md:1353-1354]() |

**Software Implementation Categories and Notable Examples**

```mermaid
graph LR
  subgraph "Offline RL Libraries"
    D3RLPY["d3rlpy\n(takuseno/d3rlpy)"]
    CORL_LIB["CORL\n(corl-team/CORL)"]
  end

  subgraph "Algorithm Implementations"
    CQL_CODE["CQL\n(aviralkumar2907/CQL)"]
    BEAR_CODE["BEAR\n(aviralkumar2907/BEAR)"]
    MOPO_CODE["MOPO\n(tianheyu927/mopo)"]
    PLAS_CODE["PLAS\n(Wenxuan-Zhou/PLAS)"]
  end

  subgraph "Datasets and Benchmarks"
    D4RL_CODE["D4RL\n(rail-berkeley/d4rl)"]
    RLDS_CODE["RLDS\n(google-research/rlds)"]
    NEORL_CODE["neorl\n(Polixir/neorl)"]
    RLUNPLUGGED["rl_unplugged\n(deepmind-research)"]
  end

  subgraph "OPE Tools"
    DICE_CODE["dice_rl\n(google-research/dice_rl)"]
    MIPS_CODE["icml2022-mips\n(usaito/icml2022-mips)"]
    MULTI_LOG["MultipleLoggers\n(CausalML/MultipleLoggers)"]
  end

  D3RLPY -->|"wraps"| CQL_CODE
  D3RLPY -->|"wraps"| BEAR_CODE
  D4RL_CODE -->|"used by"| CQL_CODE
  D4RL_CODE -->|"used by"| MOPO_CODE
```

Sources: [README.md:1167](), [README.md:1227-1228](), [README.md:1231-1232](), [README.md:1253-1254](), [README.md:1269-1270](), [README.md:1331-1332](), [README.md:1371-1372](), [README.md:1379-1380](), [README.md:1385-1386](), [README.md:1387-1388](), [README.md:1361-1362](), [README.md:1680-1681](), [README.md:1714-1715]()

---

## 4.2 Blogs, Podcasts, Workshops, and Tutorials

This section covers informal and educational resources. Specific blog and podcast links are also embedded inline within paper entries in the Papers section of the README, using `[[blog]]` and `[[podcast]]` annotation tags.

### Blogs

Several blog posts are referenced directly in paper entries. The Berkeley AI Research (BAIR) blog is the most heavily cited source for accessible offline RL write-ups.

| Post Topic | URL Pattern | Associated Paper Entry |
|---|---|---|
| AWAC: Offline datasets for online RL | `bair.berkeley.edu/blog/2020/09/10/awac/` | [README.md:1169]() |
| DisCor: Distribution correction | `bair.berkeley.edu/blog/2020/03/16/discor/` | [README.md:1221]() |
| CQL and COG: Offline RL | `bair.berkeley.edu/blog/2020/12/07/offline/` | [README.md:1227](), [README.md:1249]() |
| BEAR: Stabilizing off-policy Q-learning | `bair.berkeley.edu/blog/2019/12/05/bear/` | [README.md:1269]() |
| D4RL datasets | `bair.berkeley.edu/blog/2020/06/25/D4RL/` | [README.md:1385]() |
| Optimistic perspective on offline RL | `ai.googleblog.com/2020/04/an-optimistic-perspective-on-offline.html` | [README.md:1619]() |
| Stacking robots (DeepMind) | `deepmind.com/blog/article/stacking-our-way-to-more-general-robots` | [README.md:929]() |

Sources: [README.md:929](), [README.md:1169](), [README.md:1221](), [README.md:1227](), [README.md:1249](), [README.md:1269](), [README.md:1385](), [README.md:1619]()

### Podcasts

Podcast episodes are referenced inline with `[[podcast]]` tags in relevant paper entries.

| Podcast | Episode Topic | Associated Paper Entry |
|---|---|---|
| TWIML AI (`twimlai.com`) | MOReL: Model-based offline RL | [README.md:1233]() |
| TalkRL (`talkrl.com`) | DeepThermal with Xianyuan Zhan | [README.md:1587]() |

Sources: [README.md:1233](), [README.md:1587]()

### Related Workshops

The repository includes a dedicated section listing academic workshops at major ML/AI conferences related to offline RL and off-policy evaluation. These are listed in the README under the `Related Workshops` heading per the table of contents at [README.md:38]().

### Tutorials, Talks, and Lectures

Video resources including conference talks, YouTube lectures, and tutorial presentations are cataloged under the `Tutorials/Talks/Lectures` heading [README.md:39](). Individual paper entries throughout the README also link to associated talks and videos using `[[video]]` and `[[talk]]` annotation tags.

Notable video links embedded in paper entries include:

| Topic | URL Pattern | Source Line |
|---|---|---|
| Is Pessimism Provably Efficient for Offline RL? | `youtube.com/watch?v=vCQsZ5pzHPk` | [README.md:1107]() |
| Bridging offline RL and imitation learning | `youtube.com/watch?v=T1Am0bGzH4A` | [README.md:1071]() |
| Bellman-consistent pessimism for offline RL | `youtube.com/watch?v=g_yD6Yw8MLQ` | [README.md:1095]() |
| Exponential lower bounds for batch RL | `youtube.com/watch?v=YktnEdsxYfc` | [README.md:1127]() |
| Model-based offline planning | `youtube.com/watch?v=nxGGHdZOFts` | [README.md:1133]() |
| Offline RL fundamentals | `youtube.com/watch?v=FkkphMeFapg` | [README.md:1145]() |
| Near-optimal offline RL | `youtube.com/watch?v=uOIvo1wQ_RQ` | [README.md:1029]() |
| Offline RL: Fundamental barriers | `youtu.be/QS2xVHgBg-k` | [README.md:955]() |
| Fast rates for regret of offline RL | `youtube.com/watch?v=eGZ-2JU9zKE` | [README.md:1051]() |
| OPE for large action spaces via embeddings | `youtu.be/Hrqhv-AsMRE` | [README.md:1680]() |

Sources: [README.md:875](), [README.md:877](), [README.md:955](), [README.md:1029](), [README.md:1051](), [README.md:1071](), [README.md:1095](), [README.md:1107](), [README.md:1127](), [README.md:1133](), [README.md:1145](), [README.md:1680]()

---

## Relationship of Resources to the Paper Catalog

The Resources section extends the paper catalog with supplementary materials. The diagram below shows how inline annotation tags in paper entries bridge the Papers section and the Resources section.

**Inline Annotation Tags Linking Papers to Resources**

```mermaid
flowchart LR
  subgraph "Paper Entry Structure"
    TITLE["Title\n(paper link)"]
    CODE_TAG["[[code]] tag"]
    BLOG_TAG["[[blog]] tag"]
    PODCAST_TAG["[[podcast]] tag"]
    VIDEO_TAG["[[video]] tag"]
    WEBSITE_TAG["[[website]] tag"]
    DATASET_TAG["[[dataset]] tag"]
    SOFTWARE_TAG["[[software]] tag"]
  end

  subgraph "Resources Section"
    OSS_SECTION["Open Source Software /\nImplementations"]
    BLOG_SECTION["Blog / Podcast"]
    TUTORIAL_SECTION["Tutorials / Talks /\nLectures"]
  end

  CODE_TAG -->|"links to GitHub repo"| OSS_SECTION
  SOFTWARE_TAG -->|"links to library"| OSS_SECTION
  DATASET_TAG -->|"links to dataset"| OSS_SECTION
  BLOG_TAG -->|"links to write-up"| BLOG_SECTION
  PODCAST_TAG -->|"links to episode"| BLOG_SECTION
  VIDEO_TAG -->|"links to recording"| TUTORIAL_SECTION
  WEBSITE_TAG -->|"links to project page"| TUTORIAL_SECTION
```

Sources: [README.md:11-15](), [README.md:34-39](), [README.md:537](), [README.md:551](), [README.md:929](), [README.md:1169](), [README.md:1233](), [README.md:1371](), [README.md:1587]()

The standard entry format used throughout the README is defined at [README.md:11-15]():

```
format:
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

The `[links]` placeholder may include any combination of `[[code]]`, `[[blog]]`, `[[podcast]]`, `[[video]]`, `[[website]]`, `[[dataset]]`, and `[[software]]` tags, each pointing to an external resource. The dedicated Resources section of the README provides a consolidated listing of the most important of these external resources independent of any single paper.

Sources: [README.md:11-15](), [README.md:34-39]()

---

# Page: Open Source Software and Implementations

# Open Source Software and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the publicly available software repositories referenced in `awesome-offline-rl`. Repositories appear in two locations within `README.md`:

1. A dedicated **Open Source Software/Implementations** section listed in the table of contents at [README.md:34]().
2. Inline `[[code]]` and `[[software]]` annotations on individual paper entries throughout the Papers sections.

This page covers both. For the papers these tools implement or support, see [Offline Reinforcement Learning](#2) and [Off-Policy Evaluation and Learning](#3). For blog posts, podcasts, workshops, and tutorials, see [4.2](#4.2).

---

## Entry Format in README.md

Two annotation types distinguish software in `README.md`:

- **`[[software]]`** — used for tools with broader reusable scope beyond a single paper. Seen at [README.md:1167]() (`dice_rl`) and [README.md:1371]() (`d3rlpy`).
- **`[[code]]`** — used for algorithm-specific reference implementations. Seen at [README.md:1227]() (CQL), [README.md:1231]() (MOPO), and [README.md:1269]() (BEAR).

Both follow the repository's standard paper entry format:

```
- [Title](paper-link) [[software|code](repo-url)]
  - authors. Venue, year.
```

Sources: [README.md:11-15](), [README.md:34]()

---

## Software Landscape

**Diagram: Software Categories and GitHub Repository Identifiers**

```mermaid
graph TD
    LIBS["General-Purpose\nOffline RL Libraries"]
    DATASETS["Dataset and\nBenchmark Tools"]
    OPE_TOOLS["OPE and OPL\nTools"]
    ALGO_IMPL["Algorithm\nImplementations"]
    DOMAIN["Domain-Specific\nTools"]

    LIBS --> D3RLPY["d3rlpy\ntakuseno/d3rlpy"]
    LIBS --> CORL["CORL\ncorl-team/CORL"]

    DATASETS --> D4RL["d4rl\nrail-berkeley/d4rl"]
    DATASETS --> RLUNP["rl_unplugged\ndeepmind/deepmind-research"]
    DATASETS --> RLDS["rlds\ngoogle-research/rlds"]
    DATASETS --> NEORL["neorl\nPolixir/neorl"]
    DATASETS --> EXORL["exorl\ndenisyarats/exorl"]
    DATASETS --> TRIFINGER["trifinger_rl_datasets\nrr-learning/trifinger_rl_datasets"]

    OPE_TOOLS --> DICE["dice_rl\ngoogle-research/dice_rl"]
    OPE_TOOLS --> MIPS["icml2022-mips\nusaito/icml2022-mips"]
    OPE_TOOLS --> CASCDR["wsdm2022-cascade-dr\naiueola/wsdm2022-cascade-dr"]
    OPE_TOOLS --> NATOPE["NaturalStochasticOPE\nCausalML/NaturalStochasticOPE"]
    OPE_TOOLS --> MULTILOG["MultipleLoggers\nCausalML/MultipleLoggers"]
    OPE_TOOLS --> SBV["SBV\njzitovsky/SBV"]

    ALGO_IMPL --> CQL["CQL\naviralkumar2907/CQL"]
    ALGO_IMPL --> MOPO["mopo\ntianheyu927/mopo"]
    ALGO_IMPL --> BEAR["BEAR\naviralkumar2907/BEAR"]
    ALGO_IMPL --> PLAS["PLAS\nWenxuan-Zhou/PLAS"]
    ALGO_IMPL --> VIP["vip\nfacebookresearch/vip"]
    ALGO_IMPL --> COG["cog\navisingh599/cog"]

    DOMAIN --> GLUCOSE["offline-glucose\nhemerson1/offline-glucose"]
    DOMAIN --> CIRS["CIRS-codes\nchongminggao/CIRS-codes"]
    DOMAIN --> RL4RS["RL4RS\nfuxiAIlab/RL4RS"]
```

Sources: [README.md:1167-1168](), [README.md:1227-1228](), [README.md:1231-1232](), [README.md:1249-1250](), [README.md:1253-1254](), [README.md:1269-1270](), [README.md:1331-1332](), [README.md:1333-1334](), [README.md:1349-1350](), [README.md:1361-1362](), [README.md:1371-1372](), [README.md:1379-1380](), [README.md:1385-1386](), [README.md:1387-1388](), [README.md:1529-1530](), [README.md:1531-1532](), [README.md:1559-1560](), [README.md:1678-1679](), [README.md:1680-1681](), [README.md:1714-1715](), [README.md:1800-1801]()

---

## General-Purpose Offline RL Libraries

These libraries implement multiple offline RL algorithms and are designed for broad reuse in research and benchmarking. Both carry the `[[software]]` annotation in `README.md`.

| Library | Repository | Associated Paper | Venue |
|---|---|---|---|
| `d3rlpy` | `takuseno/d3rlpy` | d3rlpy: An Offline Deep Reinforcement Learning Library | JMLR, 2022 |
| `CORL` | `corl-team/CORL` | CORL: Research-oriented Deep Offline Reinforcement Learning Library | NeurIPS, 2023 |

**`d3rlpy`** provides a scikit-learn-style interface for offline and online RL. Its paper entry is at [README.md:1371-1372]().

**`CORL`** focuses on reproducible baselines and clean implementations of offline RL algorithms. Its paper entry is at [README.md:1331-1332]().

---

## Dataset and Benchmark Tools

These repositories provide standardized datasets, data generation utilities, or benchmark environments.

| Tool | Repository | Associated Paper | Venue |
|---|---|---|---|
| `d4rl` | `rail-berkeley/d4rl` | D4RL: Datasets for Deep Data-Driven Reinforcement Learning | arXiv, 2020 |
| `rl_unplugged` | `deepmind/deepmind-research` (subdirectory `rl_unplugged`) | RL Unplugged: Benchmarks for Offline Reinforcement Learning | NeurIPS, 2020 |
| `rlds` | `google-research/rlds` | RLDS: An Ecosystem to Generate, Share and Use Datasets in Reinforcement Learning | NeurIPS, 2021 |
| `neorl` | `Polixir/neorl` (agit.ai) | NeoRL: A Near Real-World Benchmark for Offline Reinforcement Learning | NeurIPS, 2022 |
| `exorl` | `denisyarats/exorl` | Don't Change the Algorithm, Change the Data: Exploratory Data for Offline RL | arXiv, 2022 |
| `trifinger_rl_datasets` | `rr-learning/trifinger_rl_datasets` | Benchmarking Offline Reinforcement Learning on Real-Robot Hardware | ICLR, 2023 |
| `RL4RS` | `fuxiAIlab/RL4RS` | RL4RS: A Real-World Benchmark for Reinforcement Learning based Recommender System | arXiv, 2021 |
| `OfflineRL` | `ml-jku/OfflineRL` | Understanding the Effects of Dataset Characteristics on Offline Reinforcement Learning | arXiv, 2021 |
| `industrialbenchmark` | `siemens/industrialbenchmark` (offline datasets branch) | Overcoming Model Bias for Robust Offline Deep Reinforcement Learning | arXiv, 2020 |

Sources: [README.md:1207-1208](), [README.md:1333-1334](), [README.md:1349-1350](), [README.md:1361-1362](), [README.md:1371-1372](), [README.md:1373-1374](), [README.md:1379-1380](), [README.md:1385-1386](), [README.md:1387-1388](), [README.md:1559-1560]()

---

## Off-Policy Evaluation and Learning Tools

These repositories implement OPE estimators, evaluation frameworks, or related utilities. For the papers they accompany, see [OPE/OPL Theory and Methods](#3.2) and [OPE: Reinforcement Learning](#3.3).

| Tool | Repository | Associated Paper | Method Focus |
|---|---|---|---|
| `dice_rl` | `google-research/dice_rl` | Reinforcement Learning via Fenchel-Rockafellar Duality | DICE-family stationary distribution correction estimators |
| `icml2022-mips` | `usaito/icml2022-mips` | Off-Policy Evaluation for Large Action Spaces via Embeddings | Marginal IPS (MIPS) estimator |
| `wsdm2022-cascade-dr` | `aiueola/wsdm2022-cascade-dr` | Doubly Robust OPE for Ranking Policies under Cascade Behavior Model | Cascade doubly robust estimator |
| `NaturalStochasticOPE` | `CausalML/NaturalStochasticOPE` | Efficient Evaluation of Natural Stochastic Policies in Offline RL | IPS for stochastic policies |
| `MultipleLoggers` | `CausalML/MultipleLoggers` | Optimal Off-Policy Evaluation from Multiple Logging Policies | Multi-logger OPE |
| `SBV` | `jzitovsky/SBV` | Revisiting Bellman Errors for Offline Model Selection | Bellman error-based OPE model selection |
| `CausalMARL` | `RunzheStat/CausalMARL` | A Multi-Agent RL Framework for Off-Policy Evaluation in Two-Sided Markets | Multi-agent OPE |

Sources: [README.md:1167-1168](), [README.md:1217-1218](), [README.md:1678-1679](), [README.md:1680-1681](), [README.md:1714-1715](), [README.md:1800-1801](), [README.md:1886-1887]()

**Diagram: Algorithm Names to OPE Repository Identifiers**

```mermaid
graph LR
    DICE_FAMILY["DICE Family Estimators\nAlgaeDICE, OptiDICE, COptiDICE"] --> DICE_REPO["google-research/dice_rl"]
    MIPS_EST["MIPS Estimator\nOPE for Large Action Spaces"] --> MIPS_REPO["usaito/icml2022-mips"]
    CASCADE_EST["Cascade DR Estimator\nOPE for Ranking Policies"] --> CASCADE_REPO["aiueola/wsdm2022-cascade-dr"]
    NAT_STOCH["Natural Stochastic Policy\nEvaluation"] --> NAT_REPO["CausalML/NaturalStochasticOPE"]
    MULTI_LOG_EST["Multi-Logger OPE\nOptimal Combination"] --> MULTI_REPO["CausalML/MultipleLoggers"]
    BELLMAN_MODEL_SEL["Bellman Error\nModel Selection"] --> SBV_REPO["jzitovsky/SBV"]
    MARL_OPE["Two-Sided Market OPE\nMulti-Agent Setting"] --> MARL_REPO["RunzheStat/CausalMARL"]
```

Sources: [README.md:1167-1168](), [README.md:1217-1218](), [README.md:1678-1681](), [README.md:1714-1715](), [README.md:1800-1801](), [README.md:1886-1887]()

---

## Algorithm Reference Implementations

Individual algorithm papers link reference implementations via `[[code]]` annotations. The following are organized by the section of `README.md` where they appear.

### Offline RL: Theory and Methods

| Repository | Algorithm / Paper | Venue | README Location |
|---|---|---|---|
| `aviralkumar2907/CQL` | Conservative Q-Learning (CQL) | NeurIPS, 2020 | [README.md:1227-1228]() |
| `tianheyu927/mopo` | MOPO: Model-based Offline Policy Optimization | NeurIPS, 2020 | [README.md:1231-1232]() |
| `aviralkumar2907/BEAR` | BEAR: Stabilizing Off-Policy Q-Learning | NeurIPS, 2019 | [README.md:1269-1270]() |
| `Wenxuan-Zhou/PLAS` | PLAS: Latent Action Space for Offline RL | CoRL, 2020 | [README.md:1253-1254]() |
| `avisingh599/cog` | COG: Connecting New Skills to Past Experience | CoRL, 2020 | [README.md:1249-1250]() |
| `facebookresearch/vip` | VIP: Universal Visual Reward via Value-Implicit Pre-Training | ICLR, 2023 | [README.md:537-538]() |
| `albertwilcox/mcac` | Monte Carlo Augmented Actor-Critic | NeurIPS, 2022 | [README.md:773-774]() |
| `yudasong/HyQ` | Hybrid RL: Offline and Online Data | ICLR, 2023 | [README.md:551-552]() |
| `ryanxhr/POR` | Policy-Guided Imitation for Offline RL | NeurIPS, 2022 | [README.md:823-824]() |
| `tung-nd/cwbc` | ConserWeightive Behavioral Cloning | arXiv, 2022 | [README.md:659-660]() |
| `Asap7772/PTR` | Pre-Training for Robots: Offline RL | arXiv, 2022 | [README.md:1503-1504]() |
| `vitchyr/rlkit` (awac branch) | AWAC: Accelerating Online RL with Offline Datasets | arXiv, 2020 | [README.md:1169-1170]() |
| `spitis/mrl` | Counterfactual Data Augmentation using Locally Factored Dynamics | NeurIPS, 2020 | [README.md:1239-1240]() |
| `eladsar/rbi` | BRPO: Batch Residual Policy Optimization | IJCAI, 2020 | [README.md:1245-1246]() |
| `arjung128/laq` | Learning Value Functions from Undirected State-only Experience | ICLR, 2022 | [README.md:893-894]() |
| `limengbinggz/CUSUM-RL` | RL in Possibly Nonstationary Environments | arXiv, 2022 | [README.md:743-744]() |
| `JayanthRR/RC-OfflineRL` | Offline RL With Resource Constrained Online Deployment | arXiv, 2021 | [README.md:977-978]() |
| `DanielTakeshi/DCUR` | DCUR: Data Curriculum with RL | arXiv, 2021 | [README.md:983-984]() |
| `aditimavalankar/gc-batch-rl-locomotion` | Goal-conditioned Batch RL for Locomotion | arXiv, 2020 | [README.md:1183-1184]() |

### Offline RL: Benchmarks and Experiments

| Repository | Associated Paper | Venue | README Location |
|---|---|---|---|
| `google-research/rlds` | RLDS: Ecosystem for Datasets in RL | NeurIPS, 2021 | [README.md:1379-1380]() |
| `ml-jku/OfflineRL` | Understanding Effects of Dataset Characteristics | arXiv, 2021 | [README.md:1373-1374]() |
| `denisyarats/exorl` | Don't Change the Algorithm, Change the Data | arXiv, 2022 | [README.md:1349-1350]() |
| `SecurityGames/oef` | Offline Equilibrium Finding | arXiv, 2022 | [README.md:1353-1354]() |

### Offline RL: Applications

| Repository | Associated Paper | Domain | README Location |
|---|---|---|---|
| `decisionforce/EGPO` | Safe Driving via Expert Guided Policy Optimization | Autonomous Driving | [README.md:1593-1594]() |
| `deepmind/rgb_stacking` | Beyond Pick-and-Place: Robotic Stacking | Robotics | [README.md:929-930]() |
| `hemerson1/offline-glucose` | Offline RL for Safer Blood Glucose Control | Healthcare | [README.md:1529-1530]() |
| `chongminggao/CIRS-codes` | CIRS: Counterfactual Interactive Recommender System | Recommender Systems | [README.md:1531-1532]() |
| `fuxiAIlab/RL4RS` | RL4RS: Benchmark for RL-based Recommender Systems | Recommender Systems | [README.md:1559-1560]() |

Sources: [README.md:537-538](), [README.md:551-552](), [README.md:659-660](), [README.md:743-744](), [README.md:773-774](), [README.md:823-824](), [README.md:893-894](), [README.md:929-930](), [README.md:977-978](), [README.md:983-984](), [README.md:1169-1170](), [README.md:1183-1184](), [README.md:1239-1240](), [README.md:1245-1246](), [README.md:1249-1250](), [README.md:1253-1254](), [README.md:1269-1270](), [README.md:1353-1354](), [README.md:1379-1380](), [README.md:1503-1504](), [README.md:1529-1530](), [README.md:1531-1532](), [README.md:1559-1560](), [README.md:1593-1594]()

---

## Summary by Functional Role

| Category | Count | Key Repositories |
|---|---|---|
| General-Purpose Offline RL Libraries | 2 | `takuseno/d3rlpy`, `corl-team/CORL` |
| Dataset and Benchmark Tools | 9 | `rail-berkeley/d4rl`, `google-research/rlds`, `Polixir/neorl` |
| OPE / OPL Tools | 7 | `google-research/dice_rl`, `usaito/icml2022-mips` |
| Algorithm Implementations (Offline RL) | 19+ | `aviralkumar2907/CQL`, `tianheyu927/mopo`, `aviralkumar2907/BEAR` |
| Domain-Specific Tools | 5 | `hemerson1/offline-glucose`, `chongminggao/CIRS-codes`, `fuxiAIlab/RL4RS` |

Sources: [README.md:34](), [README.md:1167-1388]()

---

# Page: Blogs, Podcasts, Workshops, and Tutorials

# Blogs, Podcasts, Workshops, and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the informal and educational resources collected in the `awesome-offline-rl` repository. These resources are distinct from the peer-reviewed literature (see pages [2](#2) and [3](#3)) and the software tools (see page [4.1](#4.1)). The resources on this page are organized into four categories within `README.md`: blog posts, podcast episodes, related academic workshops, and tutorials/talks/lecture series. They serve as entry points for practitioners and researchers seeking accessible introductions or community-facing discussions on offline RL and off-policy evaluation.

---

## Repository Structure for These Sections

The four resource categories are top-level sections of `README.md`, listed after the Papers and Open Source Software/Implementations sections. They are announced in the table of contents at [README.md:35-39]().

**Table of Contents entries:**

| TOC Entry | Subsections |
|---|---|
| `Blog/Podcast` | `Blog`, `Podcast` |
| `Related Workshops` | *(none)* |
| `Tutorials/Talks/Lectures` | *(none)* |

Each of these is a Markdown section header in `README.md` with hyperlinked entries following the same general format used throughout the file.

---

## How Resource Links Appear in the Repository

Resources of this type appear in `README.md` in two distinct ways:

1. **Standalone entries** — dedicated sections (`## Blog/Podcast`, `## Related Workshops`, `## Tutorials/Talks/Lectures`) where each item is listed on its own line.
2. **Inline supplementary links** — appended directly to individual paper entries using bracketed labels such as `[blog]`, `[podcast]`, `[video]`, and `[website]`.

### Diagram: Two Modes of Resource Linking in README.md

```mermaid
graph TD
  README["README.md"]

  README --> STANDALONE["Standalone Resource Sections"]
  README --> INLINE["Inline Links in Paper Entries"]

  STANDALONE --> BLOG_SEC["## Blog/Podcast\n(Blog subsection)\n(Podcast subsection)"]
  STANDALONE --> WORKSHOP_SEC["## Related Workshops"]
  STANDALONE --> TUTORIAL_SEC["## Tutorials/Talks/Lectures"]

  INLINE --> INLINE_BLOG["[blog] links\ne.g. BAIR blog, Google AI blog"]
  INLINE --> INLINE_POD["[podcast] links\ne.g. TalkRL, TWIML AI"]
  INLINE --> INLINE_VID["[video] links\ne.g. YouTube talks"]
  INLINE --> INLINE_WEB["[website] links\ne.g. project pages"]
```

Sources: [README.md:19-39](), [README.md:929](), [README.md:1169](), [README.md:1221](), [README.md:1233](), [README.md:1587]()

---

## Blog Posts

The `## Blog` subsection within `## Blog/Podcast` lists standalone blog post entries. Additionally, numerous paper entries in the Papers section include `[blog]` inline links pointing to associated blog write-ups.

### Inline Blog Links Observed in Paper Entries

The following table enumerates the blog references that appear as inline supplementary links on individual paper entries in the visible portion of `README.md`:

| Paper | Blog Source | README Location |
|---|---|---|
| Beyond Pick-and-Place (Lee et al., CoRL 2022) | DeepMind blog | [README.md:929]() |
| AWAC (Nair et al., 2020) | BAIR blog | [README.md:1169]() |
| Accelerating Online RL with Offline Datasets (Nair et al., 2020) | BAIR blog | [README.md:1219]() |
| DisCor (Kumar et al., 2020) | BAIR blog | [README.md:1221]() |
| Conservative Q-Learning / CQL (Kumar et al., NeurIPS 2020) | BAIR blog | [README.md:1227]() |
| COG (Singh et al., CoRL 2020) | BAIR blog | [README.md:1249]() |
| BEAR (Kumar et al., NeurIPS 2019) | BAIR blog | [README.md:1269]() |
| D4RL (Fu et al., 2020) | BAIR blog | [README.md:1385]() |
| An Optimistic Perspective on Offline RL (Agarwal et al., ICML 2020) | Google AI blog | [README.md:1619]() |

The BAIR blog (`bair.berkeley.edu/blog`) is the most frequently cited blog source, reflecting the significant contribution of Berkeley AI Research to the offline RL field. The standalone `## Blog` section in `README.md` contains additional entries beyond those visible here.

---

## Podcasts

The `## Podcast` subsection within `## Blog/Podcast` lists dedicated podcast episodes on offline RL topics. Individual paper entries also sometimes include a `[podcast]` inline link.

### Inline Podcast Links Observed in Paper Entries

| Paper | Podcast | README Location |
|---|---|---|
| MOReL: Model-Based Offline RL (Kidambi et al., NeurIPS 2020) | TWIML AI Podcast | [README.md:1233]() |
| DeepThermal (Zhan et al., 2021) | TalkRL Podcast | [README.md:1587]() |

Two podcast series are referenced in the visible paper entries:

- **TWIML AI Podcast** (`twimlai.com`) — episode on MOReL with Aravind Rajeswaran.
- **TalkRL Podcast** (`talkrl.com`) — episode with Xianyuan Zhan on DeepThermal and offline RL for industrial applications.

The standalone `## Podcast` section contains the full list of curated podcast episodes.

---

## Related Workshops

The `## Related Workshops` section lists academic workshops co-located with major ML conferences (e.g., NeurIPS, ICML, ICLR) that are thematically related to offline RL and off-policy evaluation. Workshop entries follow the same format convention as paper entries.

---

## Tutorials, Talks, and Lectures

The `## Tutorials/Talks/Lectures` section lists structured educational presentations — typically keynote talks, tutorial sessions at major conferences, or full lecture series — covering offline RL and OPE topics.

Additionally, individual paper entries across the Papers section include `[video]` inline links pointing to recorded talks or presentations for those specific works. These are paper-specific resources and are separate from the standalone tutorial entries.

### Sample Video Links on Paper Entries

| Paper | README Location |
|---|---|
| Representation Learning for Online and Offline RL in Low-rank MDPs | [README.md:875]() |
| Pessimistic Model-based Offline RL under Partial Coverage | [README.md:877]() |
| Offline RL: Fundamental Barriers for Value Function Approximation | [README.md:955]() |
| Infinite-Horizon Offline RL with Linear Function Approximation | [README.md:1029]() |
| Fast Rates for the Regret of Offline RL | [README.md:1051]() |
| Is Pessimism Provably Efficient for Offline RL? | [README.md:1107]() |
| Bellman-consistent Pessimism for Offline RL | [README.md:1095]() |
| Bridging Offline RL and Imitation Learning | [README.md:1071]() |
| Model-Based Offline Planning | [README.md:1133]() |

---

## Entry Format Convention

All entries in the standalone resource sections follow the same format used throughout `README.md` for paper entries, as defined at [README.md:11-15]():

```
format:
- [title](link) [supplementary links]
  - author/organization. venue/platform, year.
```

This consistency allows contributors and readers to parse all sections uniformly.

### Diagram: README.md Section Hierarchy for Resources (Mapping to File Structure)

```mermaid
graph LR
  README_MD["README.md"]

  README_MD --> PAPERS_H2["## Papers"]
  README_MD --> OSS_H2["## Open Source Software/Implementations"]
  README_MD --> BLOG_H2["## Blog/Podcast"]
  README_MD --> WORKSHOPS_H2["## Related Workshops"]
  README_MD --> TUTORIALS_H2["## Tutorials/Talks/Lectures"]

  BLOG_H2 --> BLOG_H3["### Blog"]
  BLOG_H2 --> PODCAST_H3["### Podcast"]

  BLOG_H3 --> BLOG_ENTRIES["Blog post entries\n[title](url)\n  - author, platform, year"]
  PODCAST_H3 --> POD_ENTRIES["Podcast episode entries\n[title](url)\n  - host/guest, show, year"]
  WORKSHOPS_H2 --> WS_ENTRIES["Workshop entries\n[title](url)\n  - organizers, venue, year"]
  TUTORIALS_H2 --> TUT_ENTRIES["Tutorial/talk/lecture entries\n[title](url)\n  - presenter, venue, year"]
```

Sources: [README.md:11-15](), [README.md:35-39]()

---

## Relationship to the Papers Section

Blog posts and podcast episodes are sometimes cross-referenced between the standalone resource sections and the papers section. For example, the BAIR blog post for CQL is linked both within the CQL paper entry ([README.md:1227]()) and may appear as a standalone entry in `## Blog`. This dual-listing allows a reader browsing the papers to directly access associated informal write-ups, while the dedicated blog section provides a topic-browsable list of blog content independent of any single paper.

### Diagram: Cross-Referencing Pattern Between Papers and Resource Sections

```mermaid
graph TD
  PAPERS_SEC["## Papers (paper entries)"]
  BLOG_SEC["### Blog (standalone entries)"]
  PODCAST_SEC["### Podcast (standalone entries)"]

  PAPERS_SEC -->|"[blog] inline link"| BLOG_POST["External Blog Post\ne.g. bair.berkeley.edu"]
  PAPERS_SEC -->|"[podcast] inline link"| POD_EP["External Podcast Episode\ne.g. twimlai.com\ntalkrl.com"]
  PAPERS_SEC -->|"[video] inline link"| VID["External Video\ne.g. YouTube"]

  BLOG_SEC -->|"links to"| BLOG_POST
  PODCAST_SEC -->|"links to"| POD_EP
```

Sources: [README.md:1169](), [README.md:1221](), [README.md:1227](), [README.md:1233](), [README.md:1587](), [README.md:35-39]()