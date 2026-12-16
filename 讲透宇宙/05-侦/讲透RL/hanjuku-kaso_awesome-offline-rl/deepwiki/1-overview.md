<!-- source: DeepWiki mcp.deepwiki.com · repo hanjuku-kaso/awesome-offline-rl · page 1 Overview · fetched 2026-12-07 -->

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

