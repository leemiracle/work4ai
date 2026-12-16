<!-- source: DeepWiki mcp.deepwiki.com · repo aikorea/awesome-rl · page 2 Theory Resources · fetched 2026-11-19 -->

# Theory Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Theory** section of the `awesome-rl` repository's `README.md`. It covers the four sub-categories of curated theoretical resources: Lectures, Books, Surveys, and Papers/Thesis. Each sub-category is covered in detail on its own child page.

For practical code libraries and simulation environments, see [Code and Tools](#4). For interactive tutorials and online demos, see [Learning Resources](#5).

---

## Overview

The Theory section is defined in [README.md:67-163]() under the `## Theory` heading. It is organized into four sub-sections, each corresponding to a distinct format of learning material.

**Structure of the Theory section:**

```mermaid
graph TD
    TH["## Theory\n(README.md:67)"]
    TH --> L["### Lectures\n(README.md:69-96)"]
    TH --> B["### Books\n(README.md:98-107)"]
    TH --> S["### Surveys\n(README.md:110-118)"]
    TH --> P["### Papers / Thesis\n(README.md:120-163)"]

    P --> FP["Foundational Papers\n(README.md:121-123)"]
    P --> M["Methods"]
    M --> DP["Dynamic Programming"]
    M --> MC["Monte Carlo"]
    M --> TD["Temporal-Difference"]
    M --> QL["Q-Learning"]
    M --> SR["Sarsa"]
    M --> RL["R-Learning"]
    M --> FA["Function Approximation"]
    M --> PS["Policy Search / Policy Gradient"]
    M --> HRL["Hierarchical RL"]
    M --> DLRL["Deep Learning + RL"]
```

Sources: [README.md:14-21](), [README.md:67-163]()

---

## Sub-Category Summary

| Sub-Category | README.md Lines | Number of Entries | Primary Audience |
|---|---|---|---|
| Lectures | 69–96 | ~10 courses / series | Beginners to intermediate |
| Books | 98–107 | 7 books | Foundational learners |
| Surveys | 110–118 | 8 papers | Researchers seeking breadth |
| Papers / Thesis | 120–163 | ~25+ papers | Algorithm-focused researchers |

Sources: [README.md:67-163]()

---

## Algorithmic Topics Covered in Papers

The Papers / Thesis sub-section groups resources by the RL algorithm or method they are associated with. The table below maps each topic to its location in `README.md` and its key associated works.

| Topic | README.md Lines | Key Reference |
|---|---|---|
| Foundational (credit assignment, TD origins) | 121–123 | Minsky 1961; Witten 1977 |
| Dynamic Programming | 126–127 | Watkins 1989 (PhD Thesis) |
| Monte Carlo | 128–130 | Barto & Duff 1994; Singh & Sutton 1996 |
| Temporal-Difference | 131–132 | Sutton 1988 |
| Q-Learning | 133–134 | Watkins 1989 |
| Sarsa | 135–137 | Rummery & Niranjan 1994; Sutton 1996 |
| R-Learning | 138–139 | Schwartz 1993 |
| Function Approximation (LSTD, LSPI) | 140–142 | Bradtke & Barto 1996; Lagoudakis & Parr 2001 |
| Policy Search / Policy Gradient | 143–152 | Sutton et al. 1999; Peters et al. 2005; Deisenroth & Rasmussen 2011 |
| Hierarchical RL | 153–155 | Sutton et al. 1999; Konidaris & Barto 2007 |
| Deep Learning + RL | 156–162 | Mnih et al. 2015; van Hasselt et al. 2015; Mnih et al. 2016 |

Sources: [README.md:120-163]()

---

## Relationship Between RL Concepts and Their Primary Papers

The diagram below maps core RL concepts (as used in `README.md` section headers) to the foundational papers referenced under each.

```mermaid
graph LR
    MDP["Markov Decision Processes"]

    MDP --> DP["Dynamic Programming\n(README.md:126-127)"]
    MDP --> MC["Monte Carlo\n(README.md:128-130)"]
    MDP --> TD["Temporal-Difference\n(README.md:131-132)"]

    TD --> QL["Q-Learning\n(README.md:133-134)\nWatkins 1989"]
    TD --> SARSA["Sarsa\n(README.md:135-137)\nRummery & Niranjan 1994"]
    TD --> RL["R-Learning\n(README.md:138-139)\nSchwartz 1993"]

    QL --> FA["Function Approximation\n(README.md:140-142)\nBradtke & Barto 1996"]
    SARSA --> FA

    FA --> PS["Policy Search / Gradient\n(README.md:143-152)\nSutton et al. 1999"]
    FA --> HRL["Hierarchical RL\n(README.md:153-155)\nSutton et al. 1999"]

    PS --> DRL["Deep RL\n(README.md:156-162)\nMnih et al. 2015"]
    QL --> DRL
```

Sources: [README.md:120-163]()

---

## Lecture Series Mapped to README Entries

The Lectures sub-section ([README.md:69-96]()) lists video course series from major institutions. The diagram below connects institution names to the specific `README.md` anchors and line ranges where they appear.

```mermaid
graph TD
    L["### Lectures\n(README.md:69)"]

    L --> DM["[DeepMind x UCL]\nRL Lecture Series 2021\n(README.md:70)"]
    L --> UCL1["[UCL] COMPM050/COMPGI13\nDavid Silver\n(README.md:71)"]
    L --> UCL2["[UCL] COMPMI22/COMPGI22\nAdvanced Deep Learning + RL\n(README.md:72)"]
    L --> UCB1["[UC Berkeley] CS188\nPieter Abbeel\n(README.md:73-77)"]
    L --> UDA["[Udacity/Georgia Tech.]\nCS7642 RL\n(README.md:78)"]
    L --> STAN["[Stanford] CS229\nAndrew Ng - Lecture 16\n(README.md:79)"]
    L --> UCB2["[UC Berkeley]\nDeep RL Bootcamp\n(README.md:80)"]
    L --> UCB3["[UC Berkeley] CS294\nSchulman & Abbeel\n(README.md:81)"]
    L --> CMU["[CMU] 10703\nDeep RL and Control\n(README.md:82)"]
    L --> MIT["[MIT] 6.S094\nDeep Learning for Self-Driving Cars\n(README.md:83-84)"]
    L --> SIRAJ["[Siraj Raval]\nIntro to AI for Video Games\n(README.md:85-91)"]
    L --> MI["[Mutual Information]\nRL Fundamentals\n(README.md:92-96)"]
```

Sources: [README.md:69-96]()

---

## Books Listed

The Books sub-section is at [README.md:98-107](). The seven books listed span introductory through advanced material.

| Title | Authors | Edition / Year | Format |
|---|---|---|---|
| Reinforcement Learning: An Introduction | Sutton & Barto | 1st Ed. 1998 | Free PDF + Code |
| Reinforcement Learning: An Introduction | Sutton & Barto | 2nd Ed. 2018 | Free PDF + Code |
| Algorithms for Reinforcement Learning | Szepesvari | — | Free PDF |
| Artificial Intelligence: Foundations of Computational Agents | Poole & Mackworth | — | Book Chapter |
| Neuro-Dynamic Programming | Bertsekas & Tsitsiklis | — | Amazon |
| Decision Making Under Uncertainty | Kochenderfer | — | Amazon |
| Deep Reinforcement Learning in Action | — | — | Manning |
| RL and Optimal Control | Bertsekas | 2019 | Free + Video Lectures |

> **Note:** The Sutton & Barto 2nd Edition is also the companion text for the code resources listed in the `## Codes` section. See [Code and Tools](#4) for those implementations.

Sources: [README.md:98-107]()

---

## Survey Papers Listed

The Surveys sub-section ([README.md:110-118]()) lists eight overview papers spanning 1994–2019.

| Survey | Venue / Year | Topic |
|---|---|---|
| Kaelbling, Littman, Moore | JAIR 1996 | General RL survey |
| Keerthi & Ravindran | Sadhana 1994 | Tutorial survey |
| Taylor & Stone | JMLR 2009 | Transfer learning for RL |
| Kober, Bagnell, Peters | IJRR 2013 | RL in robotics |
| Littman | Nature 2015 | Evaluative feedback |
| Deisenroth, Neumann, Peters | FnT Robotics 2014 | Policy search for robotics |
| Arulkumaran et al. | IEEE Signal Processing 2017 | Deep RL survey |
| Recht | Annu. Rev. 2019 | Continuous control perspective |

Sources: [README.md:110-118]()

---

## Child Pages

Detailed documentation for each sub-category is available on dedicated child pages:

- **[Lectures and Courses](#2.1)** — Full listing of video courses and academic lecture series.
- **[Books](#2.2)** — Details on each book, with notes on companion code.
- **[Survey Papers](#2.3)** — Detailed breakdown of survey papers by topic.
- **[Research Papers and Theses](#2.4)** — Full listing organized by algorithmic method, including foundational papers.

---

