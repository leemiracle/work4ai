# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the purpose, structure, and navigation of the **awesome-rl** repository. It covers what the repository is, who maintains it, its current maintenance status, and how its content is organized across sections. For details on contributing additions or corrections, see [Contributing](#1.1). For the Theory resources, see [Theory Resources](#2). For code libraries and platforms, see [Code and Tools](#4).

---

## What Is awesome-rl?

`awesome-rl` is a single-file curated reference list of reinforcement learning resources, hosted at [README.md:1-305](). It follows the [sindresorhus/awesome](https://github.com/sindresorhus/awesome) format: a community-maintained markdown file organized into categorized hyperlinks covering academic theory, application papers, code libraries, tutorials, and interactive demos.

> ⚠️ **Maintenance status:** The repository header explicitly states *"This page is no longer maintained."* [README.md:3]() New additions are accepted via pull request, but there is no active editorial review.

**Maintainers (historical):** Hyunsoo Kim and Jiwon Kim [README.md:9]()

The repository also cross-references three sibling lists maintained by the same authors:
- `awesome-rnn`
- `awesome-deep-vision`
- `awesome-random-forest`

[README.md:7]()

---

## Repository Structure

The entire repository consists of a single file: `README.md`. There are no subdirectories, configuration files, or source code files. All content is structured using markdown headings and hyperlinks within that file.

**Diagram: File and Section Structure of `README.md`**

```mermaid
graph TD
    README["README.md"]

    README --> TOC["## Table of Contents\n(lines 14-30)"]
    README --> SEC_CODES["## Codes\n(lines 32-65, 206-234)"]
    README --> SEC_THEORY["## Theory\n(lines 67-163)"]
    README --> SEC_APPS["## Applications\n(lines 165-203)"]
    README --> SEC_TUTORIALS["## Tutorials / Websites\n(lines 238-264)"]
    README --> SEC_DEMOS["## Online Demos\n(lines 268-272)"]
    README --> SEC_PLATFORMS["## Open Source Reinforcement Learning Platforms\n(lines 275-298)"]
    README --> SEC_CONTRIBUTORS["## valuable Contributors\n(lines 300-304)"]

    SEC_THEORY --> SUB_LECTURES["### Lectures"]
    SEC_THEORY --> SUB_BOOKS["### Books"]
    SEC_THEORY --> SUB_SURVEYS["### Surveys"]
    SEC_THEORY --> SUB_PAPERS["### Papers / Thesis"]

    SEC_APPS --> SUB_GAMES["### Game Playing"]
    SEC_APPS --> SUB_ROBOTICS["### Robotics"]
    SEC_APPS --> SUB_CONTROL["### Control"]
    SEC_APPS --> SUB_OR["### Operations Research"]
    SEC_APPS --> SUB_HCI["### Human Computer Interaction"]
```

Sources: [README.md:1-30]()

---

## Content Categories

The table below summarizes each top-level section in `README.md`, its location in the file, and a short description of its contents.

| Section Heading | File Location | Description | Wiki Page |
|---|---|---|---|
| `## Theory` | [README.md:67-163]() | Lectures, books, survey papers, and foundational/algorithmic research papers | [Theory Resources](#2) |
| `## Applications` | [README.md:165-203]() | Papers applying RL to games, robotics, control, operations research, and HCI | [Application Domains](#3) |
| `## Codes` | [README.md:32-65](), [README.md:206-234]() | Code libraries, simulation environments, and algorithm implementations | [Code and Tools](#4) |
| `## Tutorials / Websites` | [README.md:238-264]() | Blog posts, course websites, and written tutorials | [Learning Resources](#5) |
| `## Online Demos` | [README.md:268-272]() | Interactive browser-based RL demonstrations | [Learning Resources](#5) |
| `## Open Source Reinforcement Learning Platforms` | [README.md:275-298]() | Full RL frameworks and simulation environments for research | [Open Source Platforms and Environments](#4.2) |

> **Note:** The `## Codes` section appears twice in the file — once at [README.md:32-65]() and again at [README.md:206-234](). The second occurrence appears to be a duplication with minor differences (e.g., a broken link annotation on the MATLAB code entry). Both sections cover the same category of content.

Sources: [README.md:14-30](), [README.md:32-298]()

---

## Section Dependency Map

The following diagram maps the markdown anchor names used in the `README.md` Table of Contents to the wiki pages that document them. This is useful for navigating between the source file and this wiki.

**Diagram: README.md Anchors to Wiki Pages**

```mermaid
graph LR
    TOC["Table of Contents\n(README.md lines 14-30)"]

    TOC --> A1["#theory"]
    TOC --> A2["#applications"]
    TOC --> A3["#codes"]
    TOC --> A4["#tutorials--websites"]
    TOC --> A5["#online-demos"]
    TOC --> A6["#open-source-reinforcement-learning-platforms"]

    A1 --> W2["Wiki: Theory Resources (page 2)"]
    A2 --> W3["Wiki: Application Domains (page 3)"]
    A3 --> W4["Wiki: Code and Tools (page 4)"]
    A4 --> W5["Wiki: Learning Resources (page 5)"]
    A5 --> W5
    A6 --> W4
```

Sources: [README.md:14-30]()

---

## Theory Section Overview

The `## Theory` section [README.md:67-163]() is organized into four subsections. Detailed documentation is in [Theory Resources](#2).

| Subsection | Anchor | Content |
|---|---|---|
| `### Lectures` | `#lectures` | Video lecture series from DeepMind/UCL, UC Berkeley CS294, CMU 10703, Stanford CS229, and others |
| `### Books` | `#books` | Textbooks including Sutton & Barto's canonical *RL: An Introduction* (1st and 2nd editions) |
| `### Surveys` | `#surveys` | Survey papers covering RL sub-fields (robotics, policy search, deep RL) |
| `### Papers / Thesis` | `#papers--thesis` | Organized by method: DP, Monte Carlo, TD, Q-Learning, Sarsa, Policy Gradient, Hierarchical RL, Deep RL |

Sources: [README.md:67-163]()

---

## Applications Section Overview

The `## Applications` section [README.md:165-203]() contains papers organized by domain. Detailed documentation is in [Application Domains](#3).

| Subsection | Anchor | Key Examples |
|---|---|---|
| `### Game Playing` | `#game-playing` | TD-Gammon (Backgammon), DQN (Atari 2600), AlphaStar (StarCraft II), Mario, Flappy Bird |
| `### Robotics` | `#robotics` | Quadrupedal locomotion, humanoid control, skill acquisition, PILCO |
| `### Control` | `#control` | Aerobatic helicopter flight (Stanford/NIPS 2006) |
| `### Operations Research` | `#operations-research` | Product delivery scheduling, semiconductor production scheduling |
| `### Human Computer Interaction` | `#human-computer-interaction` | Dialogue management (NJFun system, JAIR 2002) |

Sources: [README.md:165-203]()

---

## Codes and Platforms Overview

Code-related content spans two separate sections in `README.md`. Detailed documentation is in [Code and Tools](#4).

**Diagram: Code Sections in README.md and Their Resource Types**

```mermaid
graph TD
    CODES_SEC["## Codes\n(README.md:32-65, 206-234)"]
    PLATFORMS_SEC["## Open Source RL Platforms\n(README.md:275-298)"]

    CODES_SEC --> BOOKCODE["Book companion code\n(Sutton & Barto, Python/MATLAB/C/Julia)"]
    CODES_SEC --> SIMCODE["Simulation code\n(Pole-Cart, Q-learning Controller)"]
    CODES_SEC --> LIBS["Algorithm libraries\n(OpenAI Baselines, PyTorch Deep RL,\nChainerRL, Jumanji, PyBrain, RLPy,\nRL-Glue, BeliefBox, PIQLE, AgentNet)"]

    PLATFORMS_SEC --> GYM["openai/gym"]
    PLATFORMS_SEC --> DML["deepmind/lab"]
    PLATFORMS_SEC --> MALMO["Microsoft/malmo"]
    PLATFORMS_SEC --> RLLIB["ray / RLlib"]
    PLATFORMS_SEC --> UNITY["Unity-Technologies/ml-agents"]
    PLATFORMS_SEC --> JUMANJI["instadeepai/jumanji"]
    PLATFORMS_SEC --> DIENGINE["opendilab/DI-engine"]
    PLATFORMS_SEC --> TENSORFORCE["reinforceio/tensorforce"]
```

Sources: [README.md:32-65](), [README.md:206-234](), [README.md:275-298]()

---

## Contributing

Contributions to the list are made via GitHub pull requests against the `README.md` file. See [Contributing](#1.1) for full details. The contributing note in the source file is at [README.md:11-12]().

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes how to submit additions or corrections to the `awesome-rl` resource list. The mechanics covered here concern the process of opening a GitHub pull request and locating the correct section of `README.md` to edit. For an overview of what the repository contains, see [Overview](#1).

> **Note:** The repository is marked as no longer actively maintained ([README.md:3]()). Pull requests may not be reviewed promptly.

---

## Contribution Mechanism

The sole contribution mechanism is a GitHub pull request targeting `README.md`. The contributing section of the file states this directly:

[README.md:11-12]()

```
## Contributing
Please feel free to [pull requests](https://github.com/aikorea/awesome-rl/pulls)
```

All content in the list resides in a single flat file. A contribution consists of adding a formatted markdown list entry to the appropriate section of that file.

---

## README.md Section Map

The table below maps each top-level and sub-level section of `README.md` to its line range and the type of entries it accepts.

| Section Heading | Lines | Accepts |
|---|---|---|
| `## Theory` | [README.md:67]() | — |
| `### Lectures` | [README.md:69-96]() | Video lecture series, university courses |
| `### Books` | [README.md:98-107]() | Textbooks, online books |
| `### Surveys` | [README.md:110-118]() | Survey and overview papers |
| `### Papers / Thesis` | [README.md:120-163]() | Research papers, organized by algorithm |
| `## Applications` | [README.md:165]() | — |
| `### Game Playing` | [README.md:166-176]() | Board games, video games |
| `### Robotics` | [README.md:178-188]() | Robot control, skill acquisition |
| `### Control` | [README.md:192-194]() | Helicopter flight, physical control |
| `### Operations Research` | [README.md:196-199]() | Scheduling, delivery, optimization |
| `### Human Computer Interaction` | [README.md:201-202]() | Dialogue systems |
| `## Codes` | [README.md:206-234]() | Libraries, implementations, simulators |
| `## Tutorials / Websites` | [README.md:238-264]() | Tutorials, blog posts, online courses |
| `## Online Demos` | [README.md:268-272]() | Interactive browser-based demos |
| `## Open Source Reinforcement Learning Platforms` | [README.md:275-298]() | Full RL platforms and environments |

Sources: [README.md:11-12](), [README.md:67-298]()

---

## Contribution Workflow

**Diagram: Pull Request Workflow**

```mermaid
flowchart TD
    A["Fork\ngithub.com/aikorea/awesome-rl"] --> B["Edit README.md\n(add entry to correct section)"]
    B --> C["Commit changes\nto forked branch"]
    C --> D["Open Pull Request\nto aikorea/awesome-rl"]
    D --> E["PR reviewed by maintainers\n(Hyunsoo Kim, Jiwon Kim)"]
    E --> F["Merged into main README.md"]
```

Sources: [README.md:9](), [README.md:11-12]()

---

## README.md Internal Structure

**Diagram: README.md Section Hierarchy and Line Locations**

```mermaid
graph TD
    README["README.md"]

    README --> CONTRIB["## Contributing\n[lines 11-12]"]
    README --> TOC["## Table of Contents\n[lines 14-30]"]
    README --> CODES1["## Codes (first occurrence)\n[lines 32-65]"]
    README --> THEORY["## Theory\n[lines 67-163]"]
    README --> APPS["## Applications\n[lines 165-202]"]
    README --> CODES2["## Codes (second occurrence)\n[lines 206-234]"]
    README --> TUTORIALS["## Tutorials / Websites\n[lines 238-264]"]
    README --> DEMOS["## Online Demos\n[lines 268-272]"]
    README --> PLATFORMS["## Open Source RL Platforms\n[lines 275-298]"]
    README --> CONTRIBUTORS["## valuable Contributors\n[lines 300-304]"]

    THEORY --> LECTURES["### Lectures\n[lines 69-96]"]
    THEORY --> BOOKS["### Books\n[lines 98-107]"]
    THEORY --> SURVEYS["### Surveys\n[lines 110-118]"]
    THEORY --> PAPERS["### Papers / Thesis\n[lines 120-163]"]

    APPS --> GAMES["### Game Playing\n[lines 166-176]"]
    APPS --> ROBOTICS["### Robotics\n[lines 178-188]"]
    APPS --> CONTROL["### Control\n[lines 192-194]"]
    APPS --> OR["### Operations Research\n[lines 196-199]"]
    APPS --> HCI["### Human Computer Interaction\n[lines 201-202]"]
```

> Note: `## Codes` appears twice in the file — once near the top ([README.md:32-65]()) and once later ([README.md:206-234]()). The two blocks contain largely the same entries. A new code entry should be added to the second occurrence to keep both in sync, or to both.

Sources: [README.md:1-305]()

---

## Entry Format

New entries follow the markdown list item convention already used throughout the file. A typical entry for a paper looks like:

```
- Author(s), Title, Venue, Year. [[Paper]](url)
```

A typical entry for a code library:

```
- [Library Name](url) - Short description of what it does
```

Match the formatting style of adjacent entries in the target section. There is no enforced schema beyond the conventions already visible in the file.

Sources: [README.md:60-65](), [README.md:168-176]()

---

## Contributors

The `## valuable Contributors` section ([README.md:300-304]()) renders a contributor image grid automatically generated from the GitHub contributors API. This updates automatically when a pull request is merged; no manual edit to this section is needed as part of a contribution.

Sources: [README.md:300-304]()

---

# Page: Theory Resources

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

# Page: Lectures and Courses

# Lectures and Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the curated lecture series and video courses listed under the `### Lectures` sub-section of the Theory section in [README.md:69-96](). Coverage spans introductory RL lectures embedded in broader AI courses, dedicated graduate-level deep RL courses, and independent YouTube series.

For textbook resources, see [Books](#2.2). For overview papers, see [Survey Papers](#2.3). For web tutorials and blog posts, see [Tutorials and Websites](#5.1).

---

## Catalog of Listed Courses

The following table enumerates all entries under the `### Lectures` heading at [README.md:69-96]().

| Institution / Source | Course ID / Name | Instructor(s) | Format | README Lines |
|---|---|---|---|---|
| DeepMind × UCL | Reinforcement Learning Lecture Series 2021 | Various (DeepMind) | Video series | [README.md:70]() |
| UCL | COMPM050/COMPGI13 Reinforcement Learning | David Silver | Video lectures | [README.md:71]() |
| UCL | COMPMI22/COMPGI22 Advanced Deep Learning and Reinforcement Learning | Various | Slides + Video | [README.md:72]() |
| UC Berkeley | CS188 Artificial Intelligence (Lectures 8–11) | Pieter Abbeel | Video lectures | [README.md:73-77]() |
| Udacity / Georgia Tech. | CS7642 Reinforcement Learning | Various | Online course | [README.md:78]() |
| Stanford | CS229 Machine Learning — Lecture 16 | Andrew Ng | Single video lecture | [README.md:79]() |
| UC Berkeley | Deep RL Bootcamp | Various | Bootcamp sessions | [README.md:80]() |
| UC Berkeley | CS294 Deep Reinforcement Learning | John Schulman, Pieter Abbeel | Video course | [README.md:81]() |
| CMU | 10703 Deep Reinforcement Learning and Control (Spring 2017) | Various | Course materials | [README.md:82]() |
| MIT | 6.S094 Deep Learning for Self-Driving Cars | Various | Video + Lecture 2 | [README.md:83-84]() |
| Siraj Raval | Introduction to AI for Video Games | Siraj Raval | YouTube series (6 videos) | [README.md:85-91]() |
| Mutual Information | Reinforcement Learning Fundamentals | Various | YouTube playlist (4 videos) | [README.md:92-96]() |

---

## Structure in README.md

The following diagram maps institution and course names to their precise positions within `README.md`.

**Diagram: README.md Lectures Section — Entry Mapping**

```mermaid
graph TD
    README["README.md"]
    THEORY["\"## Theory\"\n[README.md:67]"]
    LECTURES["\"### Lectures\"\n[README.md:69]"]

    README --> THEORY
    THEORY --> LECTURES

    LECTURES --> DM["\"[DeepMind x UCL]\nRL Lecture Series 2021\"\n[README.md:70]"]
    LECTURES --> SILVER["\"[UCL] COMPM050/COMPGI13\nDavid Silver\"\n[README.md:71]"]
    LECTURES --> UCL_ADV["\"[UCL] COMPMI22/COMPGI22\nAdv. Deep Learning + RL\"\n[README.md:72]"]
    LECTURES --> CS188["\"[UC Berkeley] CS188\nPieter Abbeel\"\n[README.md:73-77]"]
    LECTURES --> UDACITY["\"[Udacity] CS7642\"\n[README.md:78]"]
    LECTURES --> STANFORD["\"[Stanford] CS229 Lec 16\nAndrew Ng\"\n[README.md:79]"]
    LECTURES --> BOOTCAMP["\"[UC Berkeley]\nDeep RL Bootcamp\"\n[README.md:80]"]
    LECTURES --> CS294["\"[UC Berkeley] CS294\nSchulman + Abbeel\"\n[README.md:81]"]
    LECTURES --> CMU["\"[CMU] 10703\nDeep RL and Control\"\n[README.md:82]"]
    LECTURES --> MIT["\"[MIT] 6.S094\nSelf-Driving Cars\"\n[README.md:83-84]"]
    LECTURES --> SIRAJ["\"[Siraj Raval]\nIntro AI for Video Games\"\n[README.md:85-91]"]
    LECTURES --> MI["\"[Mutual Information]\nRL Fundamentals\"\n[README.md:92-96]"]
```

Sources: [README.md:67-96]()

---

## Grouping by Type

Courses are informally grouped by their nature:

### Academic University Courses

Full semester courses with lecture slides, assignments, and video recordings.

- **UCL COMPM050/COMPGI13** — David Silver's foundational RL course, closely aligned with the Sutton & Barto textbook. Covers MDPs through policy gradient methods. [README.md:71]()
- **UCL COMPMI22/COMPGI22** — A joint DeepMind/UCL advanced course on deep learning and RL. [README.md:72]()
- **UC Berkeley CS188** — Broad AI course; the RL-relevant lectures are 8–11, covering MDPs and Q-learning. [README.md:73-77]()
- **UC Berkeley CS294** — Dedicated deep RL course by Schulman and Abbeel. Also appears in the Tutorials section. [README.md:81]()
- **CMU 10703** — Deep RL and Control, Spring 2017. [README.md:82]()
- **MIT 6.S094** — Self-driving cars focus; Lecture 2 covers deep RL for motion planning. [README.md:83-84]()
- **Stanford CS229** — Single lecture by Andrew Ng; a brief introduction to RL in the context of the broader ML course. [README.md:79]()

### Online / MOOC Platforms

- **Udacity CS7642** (Georgia Tech.) — A structured online RL course offered through Udacity. [README.md:78]()

### Industry Research Series

- **DeepMind × UCL RL Lecture Series 2021** — A dedicated 13-lecture series on modern RL, hosted on DeepMind's learning resources site. Treated as a standalone resource. [README.md:70]()
- **UC Berkeley Deep RL Bootcamp** — Intensive multi-day bootcamp sessions. [README.md:80]()

### Independent / YouTube Series

- **Siraj Raval — Introduction to AI for Video Games** — A six-video YouTube series. Individual videos cover: Introduction, Monte Carlo Prediction, Q-Learning, Pong, Actor-Critic Algorithms, and War Robots. [README.md:85-91]()
- **Mutual Information — RL Fundamentals** — A four-video YouTube playlist covering: six-part RL overview, Bellman Equations/DP/GPI, Monte Carlo and off-policy methods, and TD/Sarsa/Q-Learning. [README.md:92-96]()

---

## Topic Coverage by Lecture Source

The diagram below maps each lecture source to the RL concepts it covers, using the topic identifiers that appear in the `### Papers / Thesis` sub-section ([README.md:120-163]()). These identifiers correspond to the algorithmic categories described in [Research Papers and Theses](#2.4).

**Diagram: Lecture Series → RL Topic Coverage**

```mermaid
graph LR
    subgraph "RL_Concepts [Papers / Thesis Topics]"
        MDP["\"MDP\nFoundations\""]
        DP["\"Dynamic\nProgramming\""]
        MC["\"Monte Carlo\""]
        TD["\"Temporal\nDifference\""]
        QLEARN["\"Q-Learning\""]
        SARSA["\"Sarsa\""]
        PG["\"Policy Gradient /\nPolicy Search\""]
        HRL["\"Hierarchical RL\""]
        DEEPRL["\"Deep RL\""]
    end

    SILVER["\"UCL COMPM050\n(David Silver)\"\n[README.md:71]"] --> MDP
    SILVER --> DP
    SILVER --> MC
    SILVER --> TD
    SILVER --> QLEARN
    SILVER --> SARSA
    SILVER --> PG

    CS188["\"UC Berkeley CS188\n(Abbeel)\"\n[README.md:73-77]"] --> MDP
    CS188 --> QLEARN

    CS294["\"UC Berkeley CS294\n(Schulman+Abbeel)\"\n[README.md:81]"] --> PG
    CS294 --> DEEPRL

    DM["\"DeepMind x UCL 2021\"\n[README.md:70]"] --> MDP
    DM --> DEEPRL
    DM --> HRL
    DM --> PG

    CMU["\"CMU 10703\"\n[README.md:82]"] --> DEEPRL
    CMU --> PG

    SIRAJ["\"Siraj Raval\nVideo Games Series\"\n[README.md:85-91]"] --> MC
    SIRAJ --> QLEARN
    SIRAJ --> PG

    MI["\"Mutual Information\nRL Fundamentals\"\n[README.md:92-96]"] --> DP
    MI --> MC
    MI --> TD
    MI --> SARSA
    MI --> QLEARN
```

Sources: [README.md:69-96](), [README.md:120-163]()

---

## Sub-Lecture Detail: Multi-Video Series

Two entries in the list are not single courses but indexed video series with named individual lectures. Their sub-entries are listed explicitly in the README.

### Siraj Raval — Introduction to AI for Video Games

[README.md:85-91]()

| Video | Topic |
|---|---|
| Introduction to AI for video games | General framing |
| Monte Carlo Prediction | Monte Carlo methods |
| Q learning explained | Q-Learning |
| Solving the basic game of Pong | Applied deep RL |
| Actor Critic Algorithms | Policy gradient / actor-critic |
| War Robots | Applied multi-agent RL |

### Mutual Information — Reinforcement Learning Fundamentals

[README.md:92-96]()

| Video | Topic |
|---|---|
| Reinforcement Learning: A Six Part Series | Overview |
| The Bellman Equations, Dynamic Programming, and Generalized Policy Iteration | DP / Bellman |
| Monte Carlo And Off-Policy Methods | Monte Carlo |
| TD Learning, Sarsa, and Q-Learning | TD / Sarsa / Q-learning |

### UC Berkeley CS188 — RL-Relevant Lectures

[README.md:73-77]()

| Lecture | Title |
|---|---|
| Lecture 8 | Markov Decision Processes 1 |
| Lecture 9 | Markov Decision Processes 2 |
| Lecture 10 | Reinforcement Learning 1 |
| Lecture 11 | Reinforcement Learning 2 |

---

## Relationship to Other Theory Resources

The Lectures section sits alongside three other sub-sections within `## Theory` [README.md:67](). The chart below shows that relationship and where to find related resources in this wiki.

**Diagram: Theory Section Sub-Category Relationships**

```mermaid
graph TD
    THEORY["\"## Theory\"\n[README.md:67]"]

    THEORY --> LECTURES["\"### Lectures\"\n[README.md:69]\nThis page — section 2.1"]
    THEORY --> BOOKS["\"### Books\"\n[README.md:98]\nSee page 2.2"]
    THEORY --> SURVEYS["\"### Surveys\"\n[README.md:110]\nSee page 2.3"]
    THEORY --> PAPERS["\"### Papers / Thesis\"\n[README.md:120]\nSee page 2.4"]
```

Sources: [README.md:14-20](), [README.md:67-163]()

---

# Page: Books

# Books

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the recommended books on reinforcement learning listed in the `### Books` subsection of [README.md:98-107](). It covers foundational textbooks, algorithm-focused references, and applied deep RL texts. For lecture-based courses, see [Lectures and Courses](#2.1). For survey papers, see [Survey Papers](#2.3).

---

## Listed Books

The repository lists eight books spanning introductory RL theory, algorithmic analysis, decision-making under uncertainty, and applied deep RL.

| # | Title | Authors | Year | Notes |
|---|-------|---------|------|-------|
| 1 | Reinforcement Learning: An Introduction (1st Ed.) | Richard Sutton, Andrew Barto | 1998 | Free HTML book; companion code available |
| 2 | Reinforcement Learning: An Introduction (2nd Ed.) | Richard Sutton, Andrew Barto | 2018 | PDF freely available; updated companion code |
| 3 | Algorithms for Reinforcement Learning | Csaba Szepesvári | — | PDF freely available |
| 4 | Artificial Intelligence: Foundations of Computational Agents (Chapter) | David Poole, Alan Mackworth | — | Book chapter only |
| 5 | Neuro-Dynamic Programming | Dimitri P. Bertsekas, John N. Tsitsiklis | — | Amazon; encyclopaedia summary available |
| 6 | Decision Making Under Uncertainty: Theory and Application | Mykel J. Kochenderfer | — | Amazon |
| 7 | Deep Reinforcement Learning in Action | — | — | Manning Publications |
| 8 | Reinforcement Learning and Optimal Control | Dimitri P. Bertsekas | 2019 | Includes video lectures and course materials |

Sources: [README.md:98-107]()

---

## Book-to-RL-Topic Coverage

The following diagram maps each listed book to the primary RL topics it addresses, as inferred from context in the repository.

**Diagram: Books and Their RL Topic Coverage**

```mermaid
graph LR
    SB1["Sutton & Barto\n(1st Ed, 1998)"]
    SB2["Sutton & Barto\n(2nd Ed, 2018)"]
    SZE["Szepesvari\nAlgorithms for RL"]
    BT["Bertsekas & Tsitsiklis\nNeuro-Dynamic Programming"]
    BERT2["Bertsekas\nRL and Optimal Control (2019)"]
    KOCH["Kochenderfer\nDecision Making Under Uncertainty"]
    DEEP["Deep RL in Action\n(Manning)"]
    POOLE["Poole & Mackworth\nAI Foundations (Chapter)"]

    MDP["MDP Foundations"]
    TD["Temporal-Difference Learning"]
    DP["Dynamic Programming"]
    PG["Policy Gradient / Policy Search"]
    FA["Function Approximation"]
    DRL["Deep Reinforcement Learning"]
    POMDP["Uncertainty / POMDPs"]
    NN["Neural Networks"]

    SB1 --> MDP
    SB1 --> TD
    SB1 --> DP
    SB2 --> MDP
    SB2 --> TD
    SB2 --> DP
    SB2 --> PG
    SB2 --> FA
    SZE --> MDP
    SZE --> FA
    SZE --> TD
    BT --> DP
    BT --> NN
    BERT2 --> DP
    BERT2 --> PG
    BERT2 --> FA
    KOCH --> POMDP
    KOCH --> MDP
    DEEP --> DRL
    DEEP --> NN
    POOLE --> MDP
```

Sources: [README.md:98-107]()

---

## Companion Code for Sutton & Barto

The Sutton & Barto textbook (both editions) is the most prominently referenced book in the repository. The `### Codes` section [README.md:206-209]() provides companion code in multiple languages.

**Diagram: Sutton & Barto Book — Resource Map**

```mermaid
graph TD
    SB["Sutton & Barto\nReinforcement Learning: An Introduction"]

    SB --> PDF1["1st Ed HTML\nincompleteideas.net/book/ebook/the-book.html"]
    SB --> PDF2["2nd Ed PDF\nincompleteideas.net/book/RLbook2020.pdf"]

    SB --> PY["Python Code\ngithub.com/ShangtongZhang/\nreinforcement-learning-an-introduction"]
    SB --> MAT["MATLAB Code (1st Ed)\nwaxworksmath.com/.../sutton.html"]
    SB --> CLISP["C/Lisp Code\nincompleteideas.net/book/code/code2nd.html"]
    SB --> JUL["Julia Code\ngithub.com/Ju-jl/\nReinforcementLearningAnIntroduction.jl"]
    SB --> SOL["Exercise Solutions\ngithub.com/LyWangPX/\nReinforcement-Learning-2nd-Edition-by-Sutton-Exercise-Solutions"]
```

Sources: [README.md:33-39](), [README.md:98-100](), [README.md:206-209]()

The Python companion code repository `ShangtongZhang/reinforcement-learning-an-introduction` is also referenced in the `### Books` entry for the 2nd edition directly at [README.md:100]().

---

## Books Organized by Audience and Focus

| Category | Books |
|----------|-------|
| **Introductory RL** | Sutton & Barto (1st & 2nd Ed.), Szepesvári — Algorithms for RL |
| **Mathematical / Optimization** | Bertsekas & Tsitsiklis — Neuro-Dynamic Programming; Bertsekas — RL and Optimal Control |
| **Decision Theory / POMDPs** | Kochenderfer — Decision Making Under Uncertainty |
| **Applied Deep RL** | Deep Reinforcement Learning in Action (Manning) |
| **AI Survey (Chapter)** | Poole & Mackworth — AI: Foundations of Computational Agents |

Sources: [README.md:98-107]()

---

## Notes

- The Sutton & Barto 2nd edition PDF is directly linked at [README.md:100]() as `RLbook2020.pdf` and is the same file also linked in the `### Codes` section at [README.md:38]() as `RLbook2018.pdf` (an earlier draft version label).
- The Poole & Mackworth entry links to a single chapter (`ArtInt_262.html`) rather than the full book.
- The Bertsekas 2019 entry includes bundled video lectures and course materials at `web.mit.edu/dimitrib/www/RLbook.html`, making it overlap slightly in scope with the [Lectures and Courses](#2.1) category.
- No books are listed specifically for multi-agent RL, model-based RL, or inverse RL; those topics are covered only in the [Research Papers and Theses](#2.4) section.

---

# Page: Survey Papers

# Survey Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the survey papers listed in the `### Surveys` subsection of the repository's Theory section [README.md:110-118](). These papers provide broad overviews of reinforcement learning sub-fields and application areas, making them useful entry points for understanding the scope of RL research without requiring knowledge of a specific algorithm.

For algorithm-specific research papers and theses, see [Research Papers and Theses](#2.4). For introductory books, see [Books](#2.2).

---

## Surveys in the Repository

The repository lists eight survey papers, spanning foundational RL methodology, robotics applications, transfer learning, policy search, and deep RL. They range from 1994 to 2019.

**Location in source:** [README.md:110-118]()

---

## Complete Survey Listing

| Year | Authors | Title | Venue |
|------|---------|-------|-------|
| 1994 | Keerthi, Ravindran | A Tutorial Survey of Reinforcement Learning | Sadhana |
| 1996 | Kaelbling, Littman, Moore | Reinforcement Learning: A Survey | JAIR |
| 2009 | Taylor, Stone | Transfer Learning for Reinforcement Learning Domains: A Survey | JMLR |
| 2013 | Kober, Bagnell, Peters | Reinforcement Learning in Robotics, A Survey | IJRR |
| 2014 | Deisenroth, Neumann, Peters | A Survey on Policy Search for Robotics | Foundations and Trends in Robotics |
| 2015 | Littman | Reinforcement learning improves behaviour from evaluative feedback | Nature |
| 2017 | Arulkumaran, Deisenroth, Brundage, Bharath | A Brief Survey of Deep Reinforcement Learning | IEEE Signal Processing Magazine |
| 2019 | Recht | A Tour of Reinforcement Learning: The View from Continuous Control | Annu. Rev. Control Robot. Auton. Syst. |

Sources: [README.md:110-118]()

---

## Survey Coverage by RL Topic

The following diagram maps each survey to the RL concepts it primarily addresses, and to the corresponding sections of the README where those concepts appear as dedicated research-paper categories.

**Diagram: Survey Papers Mapped to RL Topic Areas (README.md sections)**

```mermaid
graph LR
  S_KLM["Kaelbling et al. 1996\n(JAIR)"]
  S_KR["Keerthi & Ravindran 1994\n(Sadhana)"]
  S_TS["Taylor & Stone 2009\n(JMLR)"]
  S_KBP["Kober et al. 2013\n(IJRR)"]
  S_DNP["Deisenroth et al. 2014\n(FnT Robotics)"]
  S_L["Littman 2015\n(Nature)"]
  S_ADBB["Arulkumaran et al. 2017\n(IEEE SPM)"]
  S_R["Recht 2019\n(Annu. Rev.)"]

  T_CORE["Core RL Methods\nREADME.md lines 126-155"]
  T_DEEPRL["Deep RL\nREADME.md lines 156-163"]
  T_ROBOTICS["Robotics Applications\nREADME.md lines 178-188"]
  T_POLICY["Policy Search\nREADME.md lines 143-152"]
  T_TRANSFER["Transfer Learning\n(cross-cutting)"]
  T_CONTROL["Continuous Control\nREADME.md lines 192-194"]

  S_KLM --> T_CORE
  S_KR --> T_CORE
  S_TS --> T_TRANSFER
  S_KBP --> T_ROBOTICS
  S_DNP --> T_POLICY
  S_DNP --> T_ROBOTICS
  S_L --> T_CORE
  S_ADBB --> T_DEEPRL
  S_R --> T_CONTROL
  S_R --> T_POLICY
```

Sources: [README.md:110-118](), [README.md:120-163](), [README.md:165-194]()

---

## Chronological Placement

**Diagram: Survey Publication Timeline Relative to README Sections**

```mermaid
timeline
  title "Survey Papers by Year"
  1994 : "Keerthi & Ravindran — Tutorial Survey (Sadhana)"
  1996 : "Kaelbling, Littman, Moore — RL: A Survey (JAIR)"
  2009 : "Taylor & Stone — Transfer Learning Survey (JMLR)"
  2013 : "Kober, Bagnell, Peters — RL in Robotics (IJRR)"
  2014 : "Deisenroth, Neumann, Peters — Policy Search for Robotics (FnT)"
  2015 : "Littman — RL from Evaluative Feedback (Nature)"
  2017 : "Arulkumaran et al. — Deep RL Survey (IEEE SPM)"
  2019 : "Recht — Tour of RL: Continuous Control (Annu. Rev.)"
```

Sources: [README.md:110-118]()

---

## Individual Survey Descriptions

### Kaelbling, Littman, Moore — *Reinforcement Learning: A Survey* (JAIR 1996)

[README.md:111]()

A broad foundational survey covering the core RL problem formulation, including Markov Decision Processes, TD learning, Q-learning, and function approximation. Serves as a general entry point for the entire field.

---

### Keerthi, Ravindran — *A Tutorial Survey of Reinforcement Learning* (Sadhana 1994)

[README.md:112]()

An earlier tutorial-style survey providing accessible coverage of foundational RL algorithms. Predates the widespread use of neural function approximators.

---

### Taylor, Stone — *Transfer Learning for Reinforcement Learning Domains: A Survey* (JMLR 2009)

[README.md:113]()

Focuses specifically on transfer learning in the RL setting — how knowledge from one task or domain can be reused to accelerate learning on related tasks. Cross-cuts the algorithmic topics in [README.md:120-155]().

---

### Kober, Bagnell, Peters — *Reinforcement Learning in Robotics, A Survey* (IJRR 2013)

[README.md:114]()

Surveys how RL methods have been applied to robotics problems. Directly corresponds to the applications documented in [README.md:178-188](). Jan Peters also appears as an author in the Policy Search papers subsection [README.md:143-152]().

---

### Deisenroth, Neumann, Peters — *A Survey on Policy Search for Robotics* (Foundations and Trends in Robotics, 2014)

[README.md:116]()

Surveys policy gradient and policy search methods, with a focus on robotics applications. Marc Deisenroth also co-authored several individual papers listed in the Policy Search subsection [README.md:150]().

---

### Littman — *Reinforcement learning improves behaviour from evaluative feedback* (Nature, 2015)

[README.md:115]()

A high-level overview piece written for a general scientific audience. Covers the RL feedback loop and improvement of behaviour via evaluative (reward) signals.

---

### Arulkumaran, Deisenroth, Brundage, Bharath — *A Brief Survey of Deep Reinforcement Learning* (IEEE Signal Processing Magazine, 2017)

[README.md:117]()

Surveys the intersection of deep learning and RL — the same topic covered by the `Deep Learning + Reinforcement Learning` paper subsection at [README.md:156-163](). Referenced via both DOI (`10.1109/MSP.2017.2743240`) and arXiv (`1708.05866`).

---

### Recht — *A Tour of Reinforcement Learning: The View from Continuous Control* (Annu. Rev. Control Robot. Auton. Syst., 2019)

[README.md:118]()

A perspective piece that analyzes RL through the lens of continuous control and classical control theory. Connects to the Control applications subsection at [README.md:192-194]().

---

## Relationship to Surrounding Sections

**Diagram: Survey Papers within the Theory Section Structure (README.md)**

```mermaid
graph TD
  THEORY["## Theory\nREADME.md line 67"]
  LECTURES["### Lectures\nREADME.md lines 69-96"]
  BOOKS["### Books\nREADME.md lines 98-107"]
  SURVEYS["### Surveys\nREADME.md lines 110-118"]
  PAPERS["### Papers / Thesis\nREADME.md lines 120-163"]

  THEORY --> LECTURES
  THEORY --> BOOKS
  THEORY --> SURVEYS
  THEORY --> PAPERS

  SURVEYS -- "broad overviews;\nno single algorithm focus" --> PAPERS
  SURVEYS -- "Kober 2013 & Deisenroth 2014\noverlap with robotics domain" --> APPS
  APPS["## Applications\nREADME.md line 165"]

  PAPERS -- "algorithm-level detail\nor empirical results" --> SURVEYS
```

Sources: [README.md:67-163](), [README.md:165]()

---

## Coverage Summary by Sub-field

| Sub-field | Surveys Covering It |
|-----------|---------------------|
| Core RL algorithms (MDPs, TD, Q-learning) | Kaelbling 1996, Keerthi 1994, Littman 2015 |
| Robotics applications | Kober 2013, Deisenroth 2014 |
| Policy search / policy gradient | Deisenroth 2014, Recht 2019 |
| Transfer learning | Taylor & Stone 2009 |
| Deep reinforcement learning | Arulkumaran 2017 |
| Continuous control | Recht 2019 |

Sources: [README.md:110-118]()

---

# Page: Research Papers and Theses

# Research Papers and Theses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Papers / Thesis** sub-section of the Theory section in `README.md`. It catalogs primary research literature organized by algorithmic topic, ranging from foundational 1960s papers to modern deep RL works from 2016.

This page covers **primary research literature** only. For textbooks, see [Books](#2.2). For overview papers that survey entire sub-fields, see [Survey Papers](#2.3). For lecture series and courses, see [Lectures and Courses](#2.1).

Sources: [README.md:120-163]()

---

## Organization of the Papers Section

The papers are split into two groups in `README.md`: a small set of **Foundational Papers** followed by a larger **Methods** section organized by algorithmic category.

**Organizational structure diagram:**

```mermaid
graph TD
    PT["Papers / Thesis\n(README.md:120-163)"]
    PT --> FP["Foundational Papers\n(lines 121-123)"]
    PT --> METH["Methods\n(lines 126-163)"]

    METH --> DP["Dynamic Programming\n(line 127)"]
    METH --> MC["Monte Carlo\n(lines 129-130)"]
    METH --> TD["Temporal-Difference\n(line 132)"]
    METH --> QL["Q-Learning\n(line 134)"]
    METH --> SA["Sarsa\n(lines 136-137)"]
    METH --> RL["R-Learning\n(line 139)"]
    METH --> FA["Function Approximation\n(lines 141-142)"]
    METH --> PG["Policy Search / Policy Gradient\n(lines 144-152)"]
    METH --> HRL["Hierarchical RL\n(lines 154-155)"]
    METH --> DRL["Deep Learning + RL\n(lines 157-163)"]
```

Sources: [README.md:120-163]()

---

## Foundational Papers

These two papers establish the conceptual and mathematical roots that all later RL methods build upon.

| Year | Author(s) | Title | Key Contribution |
|------|-----------|-------|-----------------|
| 1961 | Marvin Minsky | *Steps toward Artificial Intelligence* | Introduces the **credit assignment problem** — how to attribute reward to past actions |
| 1977 | Ian H. Witten | *An Adaptive Optimal Controller for Discrete-Time Markov Environments* | Earliest publication describing a **temporal-difference (TD) learning rule** |

The credit assignment problem named by Minsky (1961) is the central challenge that motivates most of the algorithmic families listed below.

Sources: [README.md:121-123]()

---

## Methods by Algorithmic Category

### Dynamic Programming

| Author(s) | Title | Venue/Year | Resource |
|-----------|-------|------------|----------|
| Christopher Watkins | *Learning from Delayed Rewards* | Ph.D. Thesis, Cambridge, 1989 | Thesis |

> **Note:** Watkins' thesis appears under both the Dynamic Programming and Q-Learning sub-sections in the source, reflecting that his Q-learning formulation grew directly from the DP framework.

Sources: [README.md:126-127]()

---

### Monte Carlo

| Author(s) | Title | Venue/Year |
|-----------|-------|------------|
| Andrew Barto, Michael Duff | *Monte Carlo Inversion and Reinforcement Learning* | NIPS 1994 |
| Satinder P. Singh, Richard S. Sutton | *Reinforcement Learning with Replacing Eligibility Traces* | Machine Learning, 1996 |

Sources: [README.md:128-130]()

---

### Temporal-Difference Learning

| Author(s) | Title | Venue/Year |
|-----------|-------|------------|
| Richard S. Sutton | *Learning to predict by the methods of temporal differences* | Machine Learning 3:9–44, 1988 |

This paper is the canonical reference for the TD algorithm family. It is the direct follow-on to the 1977 Witten paper listed in the Foundational Papers.

Sources: [README.md:131-132]()

---

### Q-Learning (Off-Policy TD)

| Author(s) | Title | Venue/Year |
|-----------|-------|------------|
| Chris Watkins | *Learning from Delayed Rewards* | Cambridge, 1989 |

Q-learning is classified as an **off-policy** TD algorithm: the agent learns the value of the optimal policy independently of the policy it currently follows.

Sources: [README.md:133-134]()

---

### Sarsa (On-Policy TD)

| Author(s) | Title | Venue/Year |
|-----------|-------|------------|
| G.A. Rummery, M. Niranjan | *On-line Q-learning using connectionist systems* | Technical Report, Cambridge, 1994 |
| Richard S. Sutton | *Generalization in Reinforcement Learning: Successful examples using sparse coding* | NIPS, 1996 |

Sarsa is an **on-policy** TD algorithm: it updates based on the action actually taken, not the greedy optimal action. The name *Sarsa* comes from the quintuple (S, A, R, S', A') used in its update rule.

Sources: [README.md:135-137]()

---

### R-Learning (Relative Values)

| Author(s) | Title | Venue/Year |
|-----------|-------|------------|
| Andrew Schwartz | *A Reinforcement Learning Method for Maximizing Undiscounted Rewards* | ICML, 1993 |

R-learning targets **average-reward** (undiscounted) formulations rather than discounted cumulative reward.

Sources: [README.md:138-139]()

---

### Function Approximation

These papers address value function approximation with linear methods — a bridge between tabular RL and deep RL.

| Author(s) | Title | Venue/Year | Acronym |
|-----------|-------|------------|---------|
| Steven J. Bradtke, Andrew G. Barto | *Linear Least-Squares Algorithms for Temporal Difference Learning* | Machine Learning, 1996 | **LSTD** |
| Michail G. Lagoudakis, Ronald Parr | *Model-Free Least Squares Policy Iteration* | NIPS, 2001 | **LSPI** |

Sources: [README.md:140-142]()

---

### Policy Search / Policy Gradient

This is the largest sub-section, covering both gradient-based and model-based policy search methods.

| Author(s) | Title | Venue/Year | Method |
|-----------|-------|------------|--------|
| Sutton, McAllester, Singh, Mansour | *Policy Gradient Methods for RL with Function Approximation* | NIPS, 1999 | Policy Gradient Theorem |
| Jan Peters, Sethu Vijayakumar, Stefan Schaal | *Natural Actor-Critic* | ECML, 2005 | Natural gradient actor-critic |
| Nate Kohl, Peter Stone | *Policy Gradient RL for Fast Quadrupedal Locomotion* | ICRA, 2004 | Policy gradient for locomotion |
| Jens Kober, Jan Peters | *Policy Search for Motor Primitives in Robotics* | NIPS, 2009 | Motor primitives |
| Jan Peters, Katharina Mulling, Yasemin Altun | *Relative Entropy Policy Search* | AAAI, 2010 | REPS |
| Freek Stulp, Olivier Sigaud | *Path Integral Policy Improvement with Covariance Matrix Adaptation* | ICML, 2012 | PI²-CMA |
| Marc Deisenroth, Carl Rasmussen | *PILCO: A Model-Based and Data-Efficient Approach to Policy Search* | ICML, 2011 | PILCO |
| Scott Kuindersma, Roderic Grupen, Andrew Barto | *Learning Dynamic Arm Motions for Postural Recovery* | Humanoids, 2011 | Dynamic arm motion |
| Chatzilygeroudis et al. | *Black-Box Data-efficient Policy Search for Robotics* | IROS, 2017 | Black-DROPS |

Sources: [README.md:143-152]()

---

### Hierarchical RL

| Author(s) | Title | Venue/Year | Key Concept |
|-----------|-------|------------|-------------|
| Sutton, Precup, Singh | *Between MDPs and Semi-MDPs: A Framework for Temporal Abstraction in RL* | Artificial Intelligence, 1999 | Options framework / Semi-MDPs |
| George Konidaris, Andrew Barto | *Building Portable Options: Skill Transfer in RL* | IJCAI, 2007 | Skill transfer via options |

The Sutton et al. (1999) paper formalizes the **options framework** for temporal abstraction, which is the dominant abstraction mechanism in Hierarchical RL research.

Sources: [README.md:153-155]()

---

### Deep Learning + Reinforcement Learning

These papers represent key milestones in the intersection of deep learning and RL.

| Author(s) | Title | Venue/Year | Contribution |
|-----------|-------|------------|-------------|
| V. Mnih et al. | *Human-level Control through Deep Reinforcement Learning* | Nature, 2015 | **DQN** — deep Q-network on Atari |
| Xiaoxiao Guo et al. | *Deep Learning for Real-Time Atari Game Play Using Offline Monte-Carlo Tree Search Planning* | NIPS, 2014 | Deep learning + MCTS |
| Sergey Levine et al. | *End-to-End Training of Deep Visuomotor Policies* | ArXiv, 2015 | End-to-end visuomotor policies |
| Tom Schaul et al. | *Prioritized Experience Replay* | ArXiv, 2015 | Non-uniform experience replay |
| Hado van Hasselt et al. | *Deep RL with Double Q-Learning* | ArXiv, 2015 | Fixes DQN overestimation bias |
| Volodymyr Mnih et al. | *Asynchronous Methods for Deep RL* | ArXiv, 2016 | **A3C** — async parallel actor-learners |

Sources: [README.md:156-163]()

---

## Chronological Perspective

The diagram below maps the historical progression from foundational theory to modern deep RL as represented in this section.

**Chronological relationships between listed papers:**

```mermaid
timeline
    title "Key Papers Timeline"
    1961 : "Minsky (Credit Assignment)"
    1977 : "Witten (TD Rule)"
    1988 : "Sutton (TD Learning)"
    1989 : "Watkins (Q-Learning / DP)"
    1993 : "Schwartz (R-Learning)"
    1994 : "Barto-Duff (Monte Carlo), Rummery-Niranjan (Sarsa)"
    1996 : "Bradtke-Barto (LSTD), Sutton-Singh (Eligibility Traces)"
    1999 : "Sutton et al. (Policy Gradient, Options)"
    2001 : "Lagoudakis-Parr (LSPI)"
    2004 : "Kohl-Stone (Policy Gradient Locomotion)"
    2005 : "Peters et al. (Natural Actor-Critic)"
    2009 : "Kober-Peters (Motor Primitives)"
    2011 : "Deisenroth-Rasmussen (PILCO)"
    2014 : "Guo et al. (Deep + MCTS)"
    2015 : "Mnih et al. (DQN), Schaul et al. (PER), van Hasselt (Double DQN)"
    2016 : "Mnih et al. (A3C)"
    2017 : "Chatzilygeroudis et al. (Black-DROPS)"
```

Sources: [README.md:120-163]()

---

## Algorithmic Lineage

This diagram shows how the algorithmic categories in the papers section relate to each other conceptually.

```mermaid
graph TD
    MDP["MDP Framework"]

    MDP --> DP_paper["Watkins 1989\nDP / Q-Learning Thesis"]
    MDP --> TD_paper["Sutton 1988\nTD Learning"]

    TD_paper --> QL_paper["Watkins 1989\nQ-Learning (off-policy)"]
    TD_paper --> SA_paper["Rummery-Niranjan 1994\nSarsa (on-policy)"]
    TD_paper --> RL_paper["Schwartz 1993\nR-Learning (avg reward)"]

    TD_paper --> FA_paper["Bradtke-Barto 1996 (LSTD)\nLagoudakis-Parr 2001 (LSPI)"]

    MDP --> MC_paper["Barto-Duff 1994\nSingh-Sutton 1996\nMonte Carlo"]

    FA_paper --> PG_paper["Sutton et al. 1999\nPolicy Gradient Theorem"]
    PG_paper --> NAC["Peters et al. 2005\nNatural Actor-Critic"]
    PG_paper --> PILCO["Deisenroth-Rasmussen 2011\nPILCO"]

    QL_paper --> DQN["Mnih et al. 2015\nDQN (Nature)"]
    PG_paper --> A3C["Mnih et al. 2016\nA3C"]

    MDP --> HRL_paper["Sutton et al. 1999\nOptions / Semi-MDP"]
    HRL_paper --> KonBarto["Konidaris-Barto 2007\nPortable Options"]
```

Sources: [README.md:120-163]()

---

## Related Pages

- **[Survey Papers](#2.3):** High-level review papers that cite many of the works listed here, providing broader context.
- **[Books](#2.2):** Textbooks such as Sutton & Barto's *Reinforcement Learning: An Introduction*, which systematically covers TD, Q-learning, Sarsa, and policy gradient.
- **[Key Concepts Glossary](#6):** Definitions of MDP, TD learning, Q-learning, Sarsa, Policy Gradient, and other terms referenced throughout this section.
- **[Game Playing](#3.1):** Applied papers (e.g. DQN on Atari, AlphaStar) which build on the foundational methods listed here.

---

# Page: Application Domains

# Application Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Applications** section of the `awesome-rl` curated list, covering research papers and resources that demonstrate reinforcement learning applied to real-world problem domains. The scope is strictly the applied literature: the algorithmic theory behind the methods used in these applications is covered in [Theory Resources](#2), and the software tools used to implement them are covered in [Code and Tools](#4).

The Applications section is organized into five sub-domains, each corresponding to a distinct category in [README.md:165-203]().

---

## Overview of Domains

**Domain coverage summary:**

| Domain | Sub-topics | Papers Listed |
|---|---|---|
| Game Playing | Board games, Video games | 7 |
| Robotics | Locomotion, Manipulation, Skill acquisition | 8 |
| Control | Helicopter flight | 2 |
| Operations Research | Delivery, Marketing, Scheduling | 3 |
| Human Computer Interaction | Dialogue management | 1 |

**Domain map — Applications section of README.md:**

```mermaid
graph LR
    APPS["## Applications\n(README.md:165)"]

    APPS --> GP["### Game Playing\n(README.md:166)"]
    APPS --> ROB["### Robotics\n(README.md:178)"]
    APPS --> CTRL["### Control\n(README.md:192)"]
    APPS --> OR["### Operations Research\n(README.md:196)"]
    APPS --> HCI["### Human Computer Interaction\n(README.md:201)"]

    GP --> TRAD["Traditional Games\n(Backgammon, Chess)"]
    GP --> COMP["Computer Games\n(Atari, Mario, Flappy Bird, StarCraft II)"]

    ROB --> LOCO["Locomotion\n(Quadruped, Humanoid)"]
    ROB --> MANIP["Manipulation & Skill\n(Motor skills, Adaptive)"]

    CTRL --> HELI["Helicopter Flight\n(Aerobatic, Autonomous)"]

    OR --> DELIV["Product Delivery"]
    OR --> MARKET["Marketing Optimization"]
    OR --> SCHED["Production Scheduling"]

    HCI --> DIAL["Dialogue Management\n(NJFun System)"]
```

Sources: [README.md:165-203]()

---

## Game Playing

The Game Playing sub-section ([README.md:166-176]()) is split into two categories: **Traditional Games** (board games) and **Computer Games** (video games). This is one of the most prominent application areas in RL research, as games provide well-defined reward signals and reproducible benchmarks.

### Traditional Games

| Game | System | Method | Year | Venue |
|---|---|---|---|---|
| Backgammon | TD-Gammon | TD(λ) | 1995 | ACM |
| Chess | KnightCap | TD(λ) | 1999 | arXiv |
| Chess | Giraffe | Deep RL | 2015 | arXiv |

- **TD-Gammon** (Tesauro, 1995) — applied TD(λ) to learn a backgammon evaluation function through self-play. A landmark demonstration that RL could reach expert level without handcrafted heuristics.
- **KnightCap** (Baxter, Tridgell, Weaver, 1999) — applied TD(λ) to chess move evaluation.
- **Giraffe** (Lai, 2015) — used deep reinforcement learning for chess evaluation, showing the transition from tabular to neural network approaches.

### Computer Games

| Game | System/Author | Method | Year | Venue |
|---|---|---|---|---|
| Atari 2600 | Mnih et al. (DQN) | Deep Q-Network | 2015 | Nature |
| Flappy Bird | Vaish (FlappyBirdRL) | RL | — | GitHub |
| Mario | MarI/O (Stanley & Miikkulainen) | Evolutionary RL + ANN | 2002 | Evolutionary Computation |
| StarCraft II | AlphaStar (Vinyals et al.) | Multi-agent RL | 2019 | Nature |

The Atari 2600 entry ([README.md:173]()) is notable: it references the DQN paper (Mnih et al., Nature 2015) that also appears in the Theory → Deep RL papers section ([README.md:157]()). This overlap reflects how DQN simultaneously defined both a theoretical advance and a game-playing application.

**Relationship between game-playing entries and README.md sections:**

```mermaid
graph TD
    GP_SEC["### Game Playing\n(README.md:166-176)"]

    GP_SEC --> TRAD_SEC["Traditional Games\n(README.md:167-170)"]
    GP_SEC --> COMP_SEC["Computer Games\n(README.md:172-176)"]

    TRAD_SEC --> TDG["TD-Gammon\nTesauro 1995\n(README.md:168)"]
    TRAD_SEC --> KNIGHT["KnightCap\nBaxter et al. 1999\n(README.md:169)"]
    TRAD_SEC --> GIRAF["Giraffe\nLai 2015\n(README.md:170)"]

    COMP_SEC --> DQN["Atari 2600 DQN\nMnih et al. 2015\n(README.md:173)"]
    COMP_SEC --> FLAP["FlappyBirdRL\nVaish\n(README.md:174)"]
    COMP_SEC --> MARIO["MarI/O\nStanley & Miikkulainen 2002\n(README.md:175)"]
    COMP_SEC --> STAR["AlphaStar\nVinyals et al. 2019\n(README.md:176)"]

    DQN -.->|"same paper"| THEORY["Deep RL Papers\n(README.md:157)"]
```

Sources: [README.md:166-176]()

For sub-domain details, see [Game Playing](#3.1).

---

## Robotics

The Robotics sub-section ([README.md:178-188]()) covers 8 papers spanning robot locomotion, manipulation, motor skill learning, and adaptive behavior. It is the most extensively documented domain in the Applications section.

Key themes across the listed papers:

- **Policy gradient methods for locomotion**: Kohl & Stone (ICRA 2004) applied policy gradient RL to quadrupedal walking — this paper also appears in the Theory → Policy Gradient section ([README.md:149]()).
- **Motor skill coordination**: Kormushev et al. (IROS 2010) used EM-based RL for motor skill coordination.
- **Humanoid robots**: Hester et al. (ICRA 2010) addressed generalized model learning on a humanoid platform.
- **Autonomous skill acquisition**: Konidaris et al. (AAAI 2011) demonstrated autonomous skill transfer on a mobile manipulator.
- **Data-efficient policy search**: Deisenroth & Rasmussen (ICML 2011) introduced PILCO, a model-based approach — this paper also appears in the Theory → Policy Gradient section ([README.md:150]()).
- **Learning from demonstration**: Niekum et al. (RSS 2013) covered semantically grounded learning.
- **Simulation-informed RL**: Cutler & How (ICRA 2015) used simulated priors to improve sample efficiency.
- **Adaptive behavior**: Cully et al. (Nature 2015) — robots that adapt to damage like animals. Has associated code at `resibots/cully_2015_nature`.
- **Black-DROPS**: Chatzilygeroudis et al. (IROS 2017) — black-box data-efficient policy search. Has associated code at `resibots/blackdrops` (also listed in [README.md:63]() under Codes).
- **Adaptive predictive control**: Jardine et al. (2019) — adaptive control of a differential drive robot using RL tuning.

**Robotics papers by topic and cross-references:**

```mermaid
graph LR
    ROB_SEC["### Robotics\n(README.md:178-188)"]

    ROB_SEC --> LOCO2["Locomotion"]
    ROB_SEC --> MANIP2["Manipulation / Skills"]
    ROB_SEC --> ADAPT["Adaptive / Data-Efficient"]

    LOCO2 --> KOHL["Kohl & Stone ICRA 2004\n(README.md:179)"]
    LOCO2 --> KORM["Kormushev et al. IROS 2010\n(README.md:180)"]
    LOCO2 --> HEST["Hester et al. ICRA 2010\n(README.md:181)"]

    MANIP2 --> KONI["Konidaris et al. AAAI 2011\n(README.md:182)"]
    MANIP2 --> NIEK["Niekum et al. RSS 2013\n(README.md:184)"]

    ADAPT --> PILCO["PILCO - Deisenroth & Rasmussen\n(README.md:183)"]
    ADAPT --> CUTLER["Cutler & How ICRA 2015\n(README.md:185)"]
    ADAPT --> CULLY["Cully et al. Nature 2015\n(README.md:186)\nCode: resibots/cully_2015_nature"]
    ADAPT --> BLACKD["Black-DROPS IROS 2017\n(README.md:187)\nCode: resibots/blackdrops"]
    ADAPT --> JARD["Jardine et al. 2019\n(README.md:188)"]

    KOHL -.->|"also in Theory PG"| PG_SEC["Policy Gradient Papers\n(README.md:149)"]
    PILCO -.->|"also in Theory PG"| PG_SEC
```

Sources: [README.md:178-188]()

For sub-domain details, see [Robotics](#3.2).

---

## Control

The Control sub-section ([README.md:192-194]()) contains two papers focused exclusively on helicopter flight control.

| Paper | Method | Year | Venue |
|---|---|---|---|
| Abbeel, Coates et al. — Aerobatic Helicopter Flight | RL + inverse RL | 2006 | NIPS |
| Bagnell & Schneider — Autonomous Helicopter Control | RL Policy Search | 2001 | ICRA |

Both papers address **continuous state and action spaces** in a physical system where safe, stable behavior is critical. The aerobatic helicopter paper (Abbeel et al.) is a well-known demonstration of apprenticeship learning applied to aerobatics.

> **Note:** The distinction between "Control" and "Robotics" in the list reflects a domain choice by the maintainers. Helicopter flight is treated as a control engineering problem rather than a robotics one.

Sources: [README.md:192-194]()

---

## Operations Research

The Operations Research sub-section ([README.md:196-199]()) covers three papers applying RL to business and industrial optimization problems.

| Paper | Problem | Method | Year | Venue |
|---|---|---|---|---|
| Proper & Tadepalli | Product delivery scheduling | Average-reward RL | 2004 | AAAI |
| Abe, Verma et al. | Cross-channel marketing | RL optimization | 2004 | KDD |
| Waschneck et al. | Semiconductor production scheduling | Deep RL | 2018 | ASMC |

These papers demonstrate that RL's formulation as a sequential decision-making problem maps naturally to logistics and scheduling, where decisions at one time step affect future system state (e.g., inventory levels, production queues).

Sources: [README.md:196-199]()

---

## Human Computer Interaction

The HCI sub-section ([README.md:201-202]()) contains a single entry:

- **Satinder Singh, Diane Litman et al.** — *Optimizing Dialogue Management with Reinforcement Learning: Experiments with the NJFun System* (JAIR 2002)

The NJFun system models a dialogue manager as an MDP, where the agent selects system responses (actions) to maximize task completion and user satisfaction (reward). This is a foundational reference for applying RL to spoken dialogue systems.

Sources: [README.md:201-202]()

---

## Cross-Domain Observations

Several resources appear in both the Applications section and the Theory section, reflecting papers that were simultaneously algorithmic contributions and applied demonstrations:

| Paper | Applications Section | Theory Section |
|---|---|---|
| Mnih et al. DQN (Atari 2600) | [README.md:173]() | [README.md:157]() |
| Kohl & Stone (Quadruped locomotion) | [README.md:179]() | [README.md:149]() |
| Deisenroth & Rasmussen PILCO | [README.md:183]() | [README.md:150]() |
| Chatzilygeroudis et al. Black-DROPS | [README.md:187]() | [README.md:152]() |

Additionally, `resibots/blackdrops` appears both as an Applications citation ([README.md:187]()) and as a standalone Code entry ([README.md:63]()).

For the software environments and platforms used to run RL experiments in these domains, see [Open Source Platforms and Environments](#4.2). For the theoretical underpinnings of the algorithms used (TD(λ), policy gradient, deep RL), see [Research Papers and Theses](#2.4).

Sources: [README.md:149-187]()

---

# Page: Game Playing

# Game Playing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the game-playing resources listed in the `awesome-rl` curated list. It covers papers, implementations, and associated resources for applying RL to both classical board games and computer/video games. For the underlying RL algorithms (TD(λ), Q-Learning, Deep RL) that power these systems, see [Theory Resources](#2) and [Research Papers and Theses](#2.4). For simulation environments and platforms used to train game-playing agents, see [Open Source Platforms and Environments](#4.2).

---

## Overview

The game-playing application domain in `awesome-rl` is split into two categories:

- **Traditional Games** — board games with well-defined state spaces (Backgammon, Chess)
- **Computer Games** — video games with high-dimensional, pixel-based observation spaces (Atari 2600, Mario, Flappy Bird, StarCraft II)

**Diagram: Game Playing Taxonomy**

```mermaid
graph TD
    GP["Game Playing\n(README.md #applications)"]

    GP --> TG["Traditional Games"]
    GP --> CG["Computer Games"]

    TG --> BG["Backgammon\n'TD-Gammon' (Tesauro 1995)"]
    TG --> CH1["Chess\n'KnightCap' (Baxter et al. 1999)"]
    TG --> CH2["Chess\n'Giraffe' (Lai 2015)"]

    CG --> AT["Atari 2600\nDQN (Mnih et al. 2015)"]
    CG --> FB["Flappy Bird\nFlappyBirdRL (Vaish)"]
    CG --> MR["Mario\nMarI/O (Stanley & Miikkulainen 2002)"]
    CG --> SC["StarCraft II\nAlphaStar (Vinyals et al. 2019)"]
```

Sources: [README.md:166-176]()

---

## Traditional Board Games

Classical board games were among the first domains where RL demonstrated superhuman or expert-level performance. The approaches here use temporal-difference methods applied to handcrafted or learned feature representations of game state.

| Game | System Name | Algorithm | Key Reference | Year |
|---|---|---|---|---|
| Backgammon | `TD-Gammon` | TD(λ) | Gerald Tesauro, ACM 1995 | 1995 |
| Chess | `KnightCap` | TD(λ) | Baxter, Tridgell & Weaver | 1999 |
| Chess | `Giraffe` | Deep RL | Matthew Lai | 2015 |

### TD-Gammon (Backgammon)

`TD-Gammon` is one of the earliest landmark results in RL for games. Tesauro's system applied TD(λ) — a temporal-difference algorithm with eligibility traces — to Backgammon. The value function was approximated by a neural network trained purely from self-play. The system reached near-expert human performance.

- **Algorithm**: TD(λ)
- **Observation**: Board state encoded as features
- **Training**: Self-play

### KnightCap and Giraffe (Chess)

Two distinct RL-based chess programs are listed:

- **`KnightCap`** — Uses TD(λ) to tune the evaluation function of an otherwise traditional chess engine. The system learns by playing games against opponents and adjusting weights from temporal-difference errors.
- **`Giraffe`** — Matthew Lai's 2015 system replaces the handcrafted evaluation with a deep neural network trained via RL, making it one of the first applications of deep reinforcement learning to chess.

Sources: [README.md:167-170]()

---

## Computer / Video Games

Video game domains involve raw pixel inputs and millisecond reaction time, making them substantially harder than board games. The resources here demonstrate how deep RL methods scale to these environments.

| Game | System / Repo | Algorithm | Key Reference | Year |
|---|---|---|---|---|
| Atari 2600 (57 games) | `DQN` | Deep Q-Network | Mnih et al., Nature 2015 | 2015 |
| Flappy Bird | `FlappyBirdRL` | Q-Learning | Sarvagya Vaish | — |
| Super Mario Bros | `MarI/O` | Neuroevolution + RL | Stanley & Miikkulainen, EC 2002 | 2002 |
| StarCraft II | `AlphaStar` | Multi-agent RL | Vinyals et al., Nature 2019 | 2019 |

### Atari 2600 — DQN

The DQN paper by Volodymyr Mnih, Koray Kavukcuoglu, David Silver et al. is the most-cited entry in this section. It introduced a convolutional neural network Q-function trained end-to-end from raw pixels using experience replay and a target network. Code was released by DeepMind; a Torch implementation is also listed in the `Codes` section as `Kaixhin/Atari`.

- **Observation**: Raw pixel frames (84×84 grayscale, 4-frame stack)
- **Algorithm**: Deep Q-Network (DQN)
- **Published**: Nature 2015

### Flappy Bird — FlappyBirdRL

`FlappyBirdRL` by Sarvagya Vaish is a community implementation applying Q-Learning to the Flappy Bird game. A video demonstration is linked alongside the GitHub repository.

- **Repository**: `SarvagyaVaish/FlappyBirdRL`
- **Algorithm**: Q-Learning

### Mario — MarI/O

Kenneth O. Stanley and Risto Miikkulainen applied neuroevolution combined with reinforcement learning to train an agent to play Super Mario Bros. The system uses neural networks evolved via the NEAT (NeuroEvolution of Augmenting Topologies) algorithm.

- **Algorithm**: Neuroevolution (NEAT) + RL
- **Published**: Evolutionary Computation 2002

### StarCraft II — AlphaStar

The `AlphaStar` system (Vinyals, Babuschkin, Czarnecki et al.) reached Grandmaster level in StarCraft II — the highest rank achievable by human players — using multi-agent reinforcement learning. This represents one of the most complex RL achievements due to the partially observable, real-time, multi-unit nature of the game.

- **Algorithm**: Multi-agent RL with population-based training and self-play
- **Published**: Nature 2019
- **Resources**: Paper, video demonstrations, and the AlphaStar resources page are linked

Sources: [README.md:172-176]()

---

## Algorithm-to-Game Mapping

**Diagram: RL Algorithms Used in Game-Playing Systems**

```mermaid
graph LR
    TDL["TD(lambda)"]
    DQN_ALG["Deep Q-Network\n(DQN)"]
    NEAT["Neuroevolution\n(NEAT)"]
    MARL["Multi-Agent RL\n+ Self-Play"]
    QL["Q-Learning"]

    TDL --> TDG["TD-Gammon\n(Backgammon)"]
    TDL --> KC["KnightCap\n(Chess)"]
    DQN_ALG --> GFF["Giraffe\n(Chess)"]
    DQN_ALG --> AT2600["DQN Agent\n(Atari 2600)"]
    QL --> FBRL["FlappyBirdRL\n(Flappy Bird)"]
    NEAT --> MARIO["MarI/O\n(Mario)"]
    MARL --> AS["AlphaStar\n(StarCraft II)"]
```

Sources: [README.md:167-176]()

---

## Related Code Resources

Several entries in the `Codes` section of `awesome-rl` are directly relevant to game-playing:

| Code Resource | Notes |
|---|---|
| `Kaixhin/Atari` | Deep Q-networks and asynchronous agents in Torch for Atari |
| `SarvagyaVaish/FlappyBirdRL` | Q-Learning applied to Flappy Bird |
| `nivwusquorum/tensorflow-deepq` | Deep Q-learning demo (TensorFlow) |

**Diagram: Game-Playing Resources and Code Entities**

```mermaid
graph TD
    subgraph "README.md Applications/Game Playing"
        A2600["Atari 2600\n(README.md:173)"]
        FB["Flappy Bird\n(README.md:174)"]
        MARIO["Mario\n(README.md:175)"]
        SC2["StarCraft II\n(README.md:176)"]
    end

    subgraph "README.md Codes"
        ATARI_CODE["Kaixhin/Atari\n(README.md:57)"]
        FB_CODE["SarvagyaVaish/FlappyBirdRL\n(README.md:174)"]
        TF_DQN["nivwusquorum/tensorflow-deepq\n(README.md:56)"]
    end

    subgraph "README.md Platforms"
        ALE["Arcade Learning Environment\n(arcadelearningenvironment.org)"]
        VIZDOOM["ViZDoom\n(README.md:280)"]
        TC["TorchCraft\n(README.md:284)"]
    end

    A2600 --> ATARI_CODE
    A2600 --> ALE
    A2600 --> TF_DQN
    FB --> FB_CODE
    SC2 --> TC
```

Sources: [README.md:57](), [README.md:173-176](), [README.md:255](), [README.md:280](), [README.md:284]()

---

For environment platforms that support game-playing benchmarks (e.g., OpenAI Gym Atari environments, ViZDoom, TorchCraft), see [Open Source Platforms and Environments](#4.2). For the core deep RL algorithms (DQN, A3C, etc.) that underpin many of these game-playing results, see [Research Papers and Theses](#2.4).

---

# Page: Robotics

# Robotics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the curated list of research papers on reinforcement learning applied to **robotics** found in the `awesome-rl` repository [README.md:178-188](). It covers two primary sub-themes: **robot control** (locomotion, motor skills, adaptive control) and **skill acquisition** (learning from demonstration, portable skill transfer). For RL applied to classical control systems such as helicopter flight, see [Other Application Domains](#3.3). For general survey papers on RL in robotics, see [Survey Papers](#2.3).

---

## Overview

The Robotics section spans publications from 2004 to 2019, covering both model-free and model-based RL approaches. Papers range from locomotion in quadrupedal robots to learning skills on humanoid and mobile manipulator platforms.

**Robotics Sub-theme Structure**

```mermaid
graph TD
    Robotics["Robotics (README.md:178-188)"]
    Robotics --> RobotControl["Robot Control"]
    Robotics --> SkillAcquisition["Skill Acquisition"]

    RobotControl --> Locomotion["Locomotion\n(quadrupedal, humanoid)"]
    RobotControl --> MotorSkills["Motor Skill Coordination"]
    RobotControl --> AdaptiveControl["Adaptive / Predictive Control"]
    RobotControl --> ModelBased["Model-Based Policy Search"]

    SkillAcquisition --> PortableOptions["Portable Skill / Option Transfer"]
    SkillAcquisition --> LfD["Learning from Demonstration"]
```

Sources: [README.md:178-188]()

---

## Robot Control

These papers address the problem of learning or improving control policies for physical or simulated robots, with an emphasis on locomotion, motor skill coordination, and data-efficient policy learning.

### Papers

| Year | Authors | Title | Venue | Algorithm/Approach | Supplements |
|------|---------|-------|-------|--------------------|-------------|
| 2004 | Kohl, Stone | Policy Gradient RL for Fast Quadrupedal Locomotion | ICRA | Policy Gradient | Paper |
| 2010 | Kormushev, Calinon, Caldwell | Robot Motor Skill Coordination with EM-based RL | IROS | EM-based RL | Paper, Video |
| 2010 | Hester, Quinlan, Stone | Generalized Model Learning for RL on a Humanoid Robot | ICRA | Model learning | Paper, Video |
| 2011 | Deisenroth, Rasmussen | PILCO: Model-Based and Data-Efficient Approach to Policy Search | ICML | PILCO (Gaussian Process model) | Paper |
| 2015 | Cutler, How | Efficient RL for Robots using Informative Simulated Priors | ICRA | Sim-to-real transfer | Paper, Video |
| 2015 | Cully, Clune, Tarapore, Mouret | Robots that can Adapt like Animals | Nature | Quality-Diversity / MAP-Elites | ArXiv, Video, Code |
| 2017 | Chatzilygeroudis, Rama, Kaushik et al. | Black-Box Data-efficient Policy Search for Robotics | IROS | Black-DROPS (model-based) | ArXiv, Video, Code |
| 2019 | Jardine, Kogan, Givigi, Yousefi | Adaptive Predictive Control of a Differential Drive Robot Tuned with RL | Int J Adapt Control Signal Process | RL-tuned adaptive control | DOI |

Sources: [README.md:179-188]()

---

### Algorithmic Approaches in Robot Control

The following diagram maps papers to their underlying RL technique or algorithmic family.

**Papers → RL Algorithm Mapping**

```mermaid
graph LR
    PG["Policy Gradient"]
    EMbased["EM-based RL"]
    ModelLearning["Generalized Model Learning"]
    PILCO_node["PILCO\n(Gaussian Process Model)"]
    SimPrior["Simulated Priors / Sim-to-real"]
    QD["Quality-Diversity\n(MAP-Elites)"]
    BlackDROPS_node["Black-DROPS\n(Model-based BO)"]
    AdaptCtrl["RL-tuned Adaptive Control"]

    PG --> KohlStone2004["Kohl & Stone 2004\n(Quadrupedal Locomotion)"]
    EMbased --> Kormushev2010["Kormushev et al. 2010\n(Motor Skill Coordination)"]
    ModelLearning --> Hester2010["Hester et al. 2010\n(Humanoid Robot)"]
    PILCO_node --> Deisenroth2011["Deisenroth & Rasmussen 2011\n(PILCO)"]
    SimPrior --> Cutler2015["Cutler & How 2015\n(Simulated Priors)"]
    QD --> Cully2015["Cully et al. 2015\n(Adaptive Animals)"]
    BlackDROPS_node --> Chatzi2017["Chatzilygeroudis et al. 2017\n(Black-DROPS)"]
    AdaptCtrl --> Jardine2019["Jardine et al. 2019\n(Differential Drive Robot)"]
```

Sources: [README.md:179-188]()

---

## Skill Acquisition

These papers address how robots can autonomously acquire reusable skills, either by learning from prior experience, from demonstrations, or through transfer of portable option representations.

### Papers

| Year | Authors | Title | Venue | Algorithm/Approach | Supplements |
|------|---------|-------|-------|--------------------|-------------|
| 2011 | Konidaris, Kuindersma, Grupen, Barto | Autonomous Skill Acquisition on a Mobile Manipulator | AAAI | Portable options / Hierarchical RL | Paper, Video |
| 2013 | Niekum, Chitta, Marthi et al. | Incremental Semantically Grounded Learning from Demonstration | RSS | Learning from Demonstration | Paper |

Sources: [README.md:182-184]()

---

## Associated Code

The **Black-DROPS** algorithm, introduced in Chatzilygeroudis et al. (IROS 2017), has a dedicated open-source implementation listed in the Codes section of the repository.

| Resource | Description | Location |
|----------|-------------|----------|
| `blackdrops` (GitHub: `resibots/blackdrops`) | Modular, generic code for the Black-DROPS model-based policy search algorithm; integrates with the `DART` physics simulator | [README.md:63]() |

This code entry is directly cross-referenced from the Robotics paper entry:

[README.md:187]()

For a full listing of RL code libraries and implementations, including `blackdrops`, see [Libraries and Implementations](#4.1).

---

## Related Survey Papers

Two survey papers in the repository specifically address RL in robotic domains. These are catalogued under [Survey Papers](#2.3).

| Authors | Title | Venue/Year |
|---------|-------|------------|
| Kober, Bagnell, Peters | Reinforcement Learning in Robotics, A Survey | IJRR 2013 |
| Deisenroth, Neumann, Peters | A Survey on Policy Search for Robotics, Foundations and Trends in Robotics | 2014 |

Sources: [README.md:114](), [README.md:116]()

---

## Cross-Reference: Theory Papers with Robotics Focus

Several papers listed under the **Policy Search / Policy Gradient** sub-section of [Research Papers and Theses](#2.4) are also directly applicable to robotics:

| Paper | Venue | Relevance |
|-------|-------|-----------|
| Kohl & Stone, Policy Gradient RL for Fast Quadrupedal Locomotion | ICRA 2004 | Also listed in Applications > Robotics |
| Kuindersma, Grupen, Barto, Learning Dynamic Arm Motions for Postural Recovery | Humanoids 2011 | Arm control / postural recovery |
| Chatzilygeroudis et al., Black-Box Data-efficient Policy Search for Robotics | IROS 2017 | Also listed in Applications > Robotics |

Sources: [README.md:149](), [README.md:151-152]()

---

## Paper–Supplement Availability Summary

**Supplement types available per paper**

```mermaid
graph LR
    KohlStone["Kohl & Stone 2004"] --> P1["Paper"]
    Kormushev["Kormushev et al. 2010"] --> P2["Paper"]
    Kormushev --> V2["Video"]
    Hester["Hester et al. 2010"] --> P3["Paper"]
    Hester --> V3["Video"]
    Konidaris["Konidaris et al. 2011"] --> P4["Paper"]
    Konidaris --> V4["Video"]
    Deisenroth["Deisenroth & Rasmussen 2011"] --> P5["Paper"]
    Niekum["Niekum et al. 2013"] --> P6["Paper"]
    Cutler["Cutler & How 2015"] --> P7["Paper"]
    Cutler --> V7["Video"]
    Cully["Cully et al. 2015"] --> A8["ArXiv"]
    Cully --> V8["Video"]
    Cully --> C8["Code (resibots/cully_2015_nature)"]
    Chatzi["Chatzilygeroudis et al. 2017"] --> A9["ArXiv"]
    Chatzi --> V9["Video"]
    Chatzi --> C9["Code (resibots/blackdrops)"]
    Jardine["Jardine et al. 2019"] --> D10["DOI"]
```

Sources: [README.md:179-188]()

---

# Page: Other Application Domains

# Other Application Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents three application-focused sub-sections of the `awesome-rl` repository's Applications area: **Control**, **Operations Research**, and **Human Computer Interaction**. These sections catalog research papers demonstrating RL applied to physical systems, business optimization, and natural language interaction respectively.

For game-playing applications, see [Game Playing](#3.1). For robotics-specific applications, see [Robotics](#3.2). For RL algorithm theory, see [Research Papers and Theses](#2.4).

---

## Position Within the Repository

These three sub-sections are defined at [README.md:192-202]() under the top-level `## Applications` heading at [README.md:165]().

**README.md structure (Applications section):**

```mermaid
graph LR
    APPS["## Applications\nREADME.md:165"]
    GP["### Game Playing\nREADME.md:166"]
    ROB["### Robotics\nREADME.md:178"]
    CTL["### Control\nREADME.md:192"]
    OR["### Operations Research\nREADME.md:196"]
    HCI["### Human Computer Interaction\nREADME.md:201"]

    APPS --> GP
    APPS --> ROB
    APPS --> CTL
    APPS --> OR
    APPS --> HCI
```

Sources: [README.md:14-26]()

---

## Control

The Control sub-section ([README.md:192-194]()) focuses on applying RL to continuous physical control tasks. Both listed papers concern **autonomous helicopter flight**, demonstrating RL's use in domains where traditional control engineering methods are difficult to tune manually.

### Papers Listed

| Paper | Venue | Focus |
|---|---|---|
| Abbeel, Coates et al., *An Application of Reinforcement Learning to Aerobatic Helicopter Flight* | NIPS 2006 | Learning aerobatic maneuvers (e.g., flips, rolls) from expert demonstrations |
| Bagnell and Schneider, *Autonomous Helicopter Control Using Reinforcement Learning Policy Search Methods* | ICRA 2001 | Policy search for stable autonomous hovering and flight |

Sources: [README.md:193-194]()

### Technique Alignment

Both helicopter papers use **policy search / policy gradient** methods rather than value-function methods, consistent with continuous action spaces. This connects them directly to the Policy Search / Policy Gradient papers in [Research Papers and Theses](#2.4).

```mermaid
graph LR
    PS["Policy Search\n(README.md:143)"]
    CTL["### Control\n(README.md:192)"]
    HELI1["Abbeel et al. 2006\nNIPS aerobatics"]
    HELI2["Bagnell & Schneider 2001\nICRA hovering"]

    PS -->|"applied to"| CTL
    CTL --> HELI1
    CTL --> HELI2
```

Sources: [README.md:143-152](), [README.md:192-194]()

---

## Operations Research

The Operations Research sub-section ([README.md:196-199]()) covers RL applied to business and industrial optimization problems. These papers address sequential decision-making under uncertainty in supply chain, marketing, and manufacturing contexts.

### Papers Listed

| Paper | Venue | Problem Domain | RL Approach |
|---|---|---|---|
| Proper & Tadepalli, *Scaling Average-reward Reinforcement Learning for Product Delivery* | AAAI 2004 | Logistics / product delivery routing | Average-reward RL (R-Learning variant) |
| Abe, Verma et al., *Cross Channel Optimized Marketing by Reinforcement Learning* | KDD 2004 | Multi-channel marketing optimization | Model-free RL for customer targeting |
| Waschneck, Reichstaller, Belzner et al., *Deep reinforcement learning for semiconductor production scheduling* | ASMC 2018 | Semiconductor fab scheduling | Deep RL |

Sources: [README.md:197-199]()

### Notable Observations

- The **product delivery** paper explicitly uses average-reward formulations (scaling R-learning), linking to the R-Learning entry at [README.md:138-139]().
- The **production scheduling** paper (2018) is the most recent entry in this sub-section and uses deep RL, placing it in the intersection of Deep RL theory and industrial application.
- The **marketing optimization** paper by Abe et al. applies RL to a non-physical domain (customer interaction channels), making it a precursor to the HCI category.

```mermaid
graph TD
    OR["### Operations Research\nREADME.md:196"]

    OR --> PD["Product Delivery\nProper & Tadepalli AAAI 2004\nAverage-reward RL"]
    OR --> MK["Cross-Channel Marketing\nAbe & Verma KDD 2004\nModel-free RL"]
    OR --> PS["Production Scheduling\nWaschneck et al. ASMC 2018\nDeep RL"]

    RL_RLEARN["R-Learning\nREADME.md:138"]
    RL_DEEP["Deep RL\nREADME.md:156"]

    RL_RLEARN -.->|"used in"| PD
    RL_DEEP -.->|"used in"| PS
```

Sources: [README.md:138-139](), [README.md:156-163](), [README.md:196-199]()

---

## Human Computer Interaction

The Human Computer Interaction sub-section ([README.md:201-202]()) contains a single paper focused on **dialogue management** — a sequential decision problem where an agent (a spoken dialog system) must decide how to respond at each turn to maximize user task completion.

### Papers Listed

| Paper | Venue | Problem Domain | System |
|---|---|---|---|
| Singh, Litman et al., *Optimizing Dialogue Management with Reinforcement Learning: Experiments with the NJFun System* | JAIR 2002 | Spoken dialogue management | NJFun (New Jersey tourism information system) |

Sources: [README.md:202]()

### Problem Framing

In dialogue management, the RL formulation maps directly to an MDP:

| MDP Component | Dialogue System Analog |
|---|---|
| State | Current dialogue state (user intent, prior turns, slot fills) |
| Action | System response / prompt selection |
| Reward | Task completion, user satisfaction |
| Episode | Single dialogue session |

This is one of the earliest applications of RL to natural language processing, preceding the modern era of large language models.

---

## Cross-Domain Summary

The diagram below maps all three sub-sections to their source lines in `README.md` and to the underlying RL technique families from the Theory section.

```mermaid
graph TD
    README["README.md"]

    subgraph "Applications (README.md:165-202)"
        CTL["### Control\nlines 192-194"]
        OR["### Operations Research\nlines 196-199"]
        HCI["### Human Computer Interaction\nlines 201-202"]
    end

    subgraph "Theory Methods (README.md:120-163)"
        PG["Policy Search\nlines 143-152"]
        RLEARN["R-Learning\nlines 138-139"]
        DEEPRL["Deep RL\nlines 156-163"]
        TD["TD-Learning\nlines 131-132"]
    end

    PG -->|"Abbeel 2006, Bagnell 2001"| CTL
    RLEARN -->|"Proper & Tadepalli 2004"| OR
    DEEPRL -->|"Waschneck et al. 2018"| OR
    TD -->|"Singh & Litman 2002"| HCI
```

Sources: [README.md:120-163](), [README.md:192-202]()

---

## Entry Counts by Sub-Section

| Sub-Section | README Lines | Number of Papers |
|---|---|---|
| `### Control` | [README.md:192-194]() | 2 |
| `### Operations Research` | [README.md:196-199]() | 3 |
| `### Human Computer Interaction` | [README.md:201-202]() | 1 |

> **Note:** The repository README states it is no longer maintained ([README.md:3]()). These listings represent the state of the resource at time of archival and do not reflect the full current literature in these domains.

---

# Page: Code and Tools

# Code and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the two code-oriented sections of the `awesome-rl` repository: **Codes** and **Open Source Reinforcement Learning Platforms**. Both appear in [README.md:206-298]() and catalogue external repositories, libraries, frameworks, and simulation environments useful for reinforcement learning research and practice.

- For detailed documentation of individual libraries and algorithm implementations, see [Libraries and Implementations](#4.1).
- For detailed documentation of simulation platforms and environments, see [Open Source Platforms and Environments](#4.2).
- For learning-oriented resources such as tutorials and demos, see [Learning Resources](#5).

---

## Overview

The code-related content in `awesome-rl` is split into two distinct categories:

| Category | README Section | Primary Focus |
|---|---|---|
| **Codes** | [README.md:206-234]() | Algorithm implementations, language-specific libraries, book companion code |
| **Open Source RL Platforms** | [README.md:275-298]() | Simulation environments, research frameworks, training infrastructure |

The distinction is practical: **Codes** entries are primarily *algorithm implementations and utility libraries* you import into your own project, while **Platforms** entries are *self-contained environments or research frameworks* you run your agents against.

Sources: [README.md:14-31](), [README.md:206-234](), [README.md:275-298]()

---

## Structure of Code Resources

**Taxonomy of Code Entries**

```mermaid
graph TD
    CODES["README.md: Codes Section"]

    CODES --> BOOKCODE["Book Companion Code"]
    CODES --> SIMENVS["Simulation Environments"]
    CODES --> ALGOIMPL["Algorithm Implementations"]
    CODES --> FRAMEWORKS["General RL Libraries/Frameworks"]

    BOOKCODE --> PYBOOK["ShangtongZhang/reinforcement-learning-an-introduction (Python)"]
    BOOKCODE --> JULIABOOK["Ju-jl/ReinforcementLearningAnIntroduction.jl (Julia)"]
    BOOKCODE --> CLISP["incompleteideas.net/book/code/code2nd.html (C/Lisp)"]

    SIMENVS --> POLECART["pages.cs.wisc.edu: Pole-Cart Problem"]
    SIMENVS --> QCONTROLLER["pages.cs.wisc.edu: Q-learning Controller"]

    ALGOIMPL --> DEEPQ["nivwusquorum/tensorflow-deepq"]
    ALGOIMPL --> ATARI["Kaixhin/Atari (Torch)"]
    ALGOIMPL --> BLACKDROPS["resibots/blackdrops"]
    ALGOIMPL --> RLCODEEXAMPLES["rlcode/reinforcement-learning"]

    FRAMEWORKS --> RLGLUE["RL-Glue (glue.rl-community.org)"]
    FRAMEWORKS --> PYBRAIN["PyBrain (pybrain.org)"]
    FRAMEWORKS --> RLPY["RLPy (rlpy.readthedocs.org)"]
    FRAMEWORKS --> BASELINES["openai/baselines"]
    FRAMEWORKS --> PYTORCHDRL["ShangtongZhang/DeepRL"]
    FRAMEWORKS --> CHAINERRL["chainer/chainerrl"]
    FRAMEWORKS --> AGENTNET["yandexdataschool/AgentNet"]
    FRAMEWORKS --> JUMANJI["instadeepai/jumanji"]
    FRAMEWORKS --> GOLD["aunum/gold"]
```

Sources: [README.md:206-234]()

---

## Structure of Platform Resources

**Taxonomy of Platform Entries**

```mermaid
graph TD
    PLATFORMS["README.md: Open Source RL Platforms Section"]

    PLATFORMS --> ENVTOOLKITS["Environment Toolkits"]
    PLATFORMS --> RESEARCHFRAMEWORKS["Research Frameworks"]
    PLATFORMS --> GAMEPLATFORMS["Game-Based Platforms"]
    PLATFORMS --> PHYSICSIMS["Physics/3D Simulators"]

    ENVTOOLKITS --> GYM["openai/gym"]
    ENVTOOLKITS --> UNIVERSE["openai/universe"]
    ENVTOOLKITS --> JUMANJI2["instadeepai/jumanji"]
    ENVTOOLKITS --> MAGENT["geek-ai/MAgent"]

    RESEARCHFRAMEWORKS --> RLLIB["Ray RLlib (ray.readthedocs.io/en/latest/rllib)"]
    RESEARCHFRAMEWORKS --> GARAGE["rlworkgroup/garage"]
    RESEARCHFRAMEWORKS --> SLMLAB["kengz/SLM-Lab"]
    RESEARCHFRAMEWORKS --> TENSORFORCE["reinforceio/tensorforce"]
    RESEARCHFRAMEWORKS --> OPENAILAB["kengz/openai_lab"]
    RESEARCHFRAMEWORKS --> KERASRL["matthiasplappert/keras-rl"]
    RESEARCHFRAMEWORKS --> COACH["NervanaSystems/coach"]
    RESEARCHFRAMEWORKS --> DIENGINE["opendilab/DI-engine"]
    RESEARCHFRAMEWORKS --> TRFL["deepmind/trfl"]

    GAMEPLATFORMS --> DMLAB["deepmind/lab"]
    GAMEPLATFORMS --> MALMO["Microsoft/malmo"]
    GAMEPLATFORMS --> VIZDOOM["Marqt/ViZDoom"]
    GAMEPLATFORMS --> RETROLE["nadavbh12/Retro-Learning-Environment"]
    GAMEPLATFORMS --> TORCHCRAFT["TorchCraft/TorchCraft"]
    GAMEPLATFORMS --> TWTRL["twitter/torch-twrl"]
    GAMEPLATFORMS --> UETORCH["facebook/UETorch"]

    PHYSICSIMS --> UNITYMLA["Unity-Technologies/ml-agents"]
    PHYSICSIMS --> AIRSIM["microsoft.github.io/AirSim"]
```

Sources: [README.md:275-298]()

---

## Framework Dependencies

Many of the listed libraries are built on specific deep learning frameworks. The table below maps each major library to its underlying framework, as described in [README.md:56-65]() and [README.md:282-298]().

| Library / Platform | Repository | Underlying Framework |
|---|---|---|
| Deep Q-Learning demo | `nivwusquorum/tensorflow-deepq` | TensorFlow |
| Atari agents | `Kaixhin/Atari` | Torch |
| AgentNet | `yandexdataschool/AgentNet` | Theano + Lasagne |
| OpenAI Baselines | `openai/baselines` | TensorFlow |
| PyTorch Deep RL | `ShangtongZhang/DeepRL` | PyTorch |
| ChainerRL | `chainer/chainerrl` | Chainer |
| Jumanji | `instadeepai/jumanji` | JAX |
| TensorForce | `reinforceio/tensorforce` | TensorFlow |
| tf-TRFL | `deepmind/trfl` | TensorFlow |
| OpenAI lab | `kengz/openai_lab` | TensorFlow + Keras |
| keras-rl | `matthiasplappert/keras-rl` | Keras |
| SLM Lab | `kengz/SLM-Lab` | PyTorch / TensorFlow |
| Intel Coach | `NervanaSystems/coach` | TensorFlow |
| PyBrain | `pybrain.org` | Python (no DL framework) |
| RLPy | `rlpy.readthedocs.org` | Python (no DL framework) |
| BURLAP | `burlap.cs.brown.edu` | Java |
| Gold | `aunum/gold` | Go (no DL framework) |

Sources: [README.md:56-65](), [README.md:282-298]()

---

## Relationship Between the Two Sections

The `Codes` and `Platforms` sections overlap in one notable case: **Jumanji** (`instadeepai/jumanji`) appears in both [README.md:65]() and [README.md:298](), since it serves as both a JAX-based library and a standalone environment suite.

**Codes vs. Platforms: Conceptual Boundary**

```mermaid
graph LR
    subgraph "Codes (README.md lines 206-234)"
        direction TB
        LIB["Algorithm Libraries\n(import into your code)"]
        BOOKEX["Book Exercises\n(reference implementations)"]
        SIMCODE["Simulation Code\n(standalone scripts)"]
    end

    subgraph "Platforms (README.md lines 275-298)"
        direction TB
        ENV["Training Environments\n(openai/gym, deepmind/lab, etc.)"]
        RFWK["Research Frameworks\n(Ray RLlib, garage, SLM-Lab)"]
        GAMESIM["Game Simulators\n(ViZDoom, Project Malmo)"]
    end

    AGENT["Your RL Agent"]

    LIB -->|"provides algorithms to"| AGENT
    AGENT -->|"trained inside"| ENV
    RFWK -->|"orchestrates"| AGENT
    RFWK -->|"wraps"| ENV
```

Sources: [README.md:206-234](), [README.md:275-298]()

---

## Sub-Pages

Detailed entries for each item are documented in the following child pages:

- **[Libraries and Implementations (4.1)](#4.1)** — Covers `openai/baselines`, `ShangtongZhang/DeepRL`, `instadeepai/jumanji`, `PyBrain`, `RLPy`, `RL-Glue`, and all other code library entries.
- **[Open Source Platforms and Environments (4.2)](#4.2)** — Covers `openai/gym`, `deepmind/lab`, `Microsoft/malmo`, Ray RLlib, Unity ML Agents, and all other platform entries.

---

# Page: Libraries and Implementations

# Libraries and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the code libraries, algorithm implementations, and standalone codebases listed under the **Codes** section of the awesome-rl repository. It covers general-purpose RL frameworks, deep learning-backed implementations, book companion code, and simulation utilities.

> For open-source RL *platforms and environments* (e.g., OpenAI Gym, DeepMind Lab), see [Open Source Platforms and Environments](#4.2). For tutorials and websites, see [Learning Resources](#5).

---

## Scope of Entries

The Codes section appears twice in [README.md]() — an earlier version at [README.md:32-65]() and a later, more current listing at [README.md:206-234](). The two are largely consistent; the second listing supersedes the first. Entries span:

- Book companion code
- Simulation utilities for classic RL control problems
- General-purpose RL libraries (Python, Java, R, MATLAB, Go)
- Deep RL implementations backed by specific ML frameworks

---

## Complete Catalogue

### Book Companion Code

[README.md:207-209]()

| Resource | Language | Notes |
|---|---|---|
| `reinforcement-learning-an-introduction` (ShangtongZhang) | Python | Covers 2nd edition of Sutton & Barto |
| MATLAB Code | MATLAB | Covers 1st edition |
| C/Lisp Code | C / Lisp | From `incompleteideas.net` |
| `ReinforcementLearningAnIntroduction.jl` | Julia | `Ju-jl` organization |
| Exercise Solutions | Python | `LyWangPX` GitHub repo |

---

### Simulation Utilities

[README.md:210-212]()

| Resource | Description |
|---|---|
| Pole-Cart Problem | Classic control simulation (`pages.cs.wisc.edu/~finton/poledriver.html`) |
| Q-learning Controller | Paired Q-learning demo (`pages.cs.wisc.edu/~finton/qcontroller.html`) |
| MATLAB Environment and GUI | Interactive RL GUI from Colorado State (`cs.colostate.edu`) |

---

### General-Purpose Libraries

[README.md:213-225]()

| Library | Language | Focus |
|---|---|---|
| Reinforcement Learning Repository (UMass) | Mixed | General RL repository archive |
| BURLAP (`burlap.cs.brown.edu`) | Java | Brown-UMBC RL and Planning Library |
| RL in R | R | MDP and Value Iteration |
| RL Environment (Python/MATLAB) | Python, MATLAB | Environment simulation |
| RL-Glue + RL-Glue Library | C / multi-language | Standard agent–environment interface protocol |
| PyBrain | Python | RL, AI, neural network toolkit |
| RLPy | Python | Value-function-based RL for education and research |
| Maja (`mmlf.sourceforge.net`) | Python | Machine learning framework for RL problems |
| TeachingBox | Java | RL framework for robotics education |
| Policy Gradient Toolbox | MATLAB | Policy gradient algorithms (TU Darmstadt) |
| PIQLE | Java | Q-Learning and other RL algorithms |
| BeliefBox | Python | Bayesian RL library and toolkit |
| Gold (`aunum/gold`) | Go | RL library for Golang |

---

### Deep RL Implementations

[README.md:226-234]()

| Library | Framework | Description |
|---|---|---|
| `tensorflow-deepq` | TensorFlow | Deep Q-learning demonstration |
| `Kaixhin/Atari` | Torch | Deep Q-networks and async agents |
| AgentNet (`yandexdataschool/AgentNet`) | Theano + Lasagne | Deep RL with custom recurrent networks |
| `rlcode/reinforcement-learning` | Keras / TensorFlow | Minimal, clean RL examples |
| OpenAI Baselines (`openai/baselines`) | TensorFlow | Production-grade RL algorithm implementations |
| PyTorch Deep RL (`ShangtongZhang/DeepRL`) | PyTorch | Popular deep RL algorithms |
| ChainerRL (`chainer/chainerrl`) | Chainer | Popular deep RL algorithms |
| Black-DROPS (`resibots/blackdrops`) | C++ (no DL framework) | Model-based policy search; integrates with DART simulator |
| Jumanji (`instadeepai/jumanji`) | JAX | Hardware-accelerated RL environments |

---

## Framework Dependency Map

**Diagram: Deep RL Library → Underlying Framework**

```mermaid
graph TD
    TensorFlow["TensorFlow"]
    PyTorch["PyTorch"]
    Theano["Theano + Lasagne"]
    Torch["Torch (Lua)"]
    Chainer["Chainer"]
    JAX["JAX"]
    CPP["C++ (no DL framework)"]

    tfdeepq["tensorflow-deepq"]
    baselines["openai/baselines"]
    rlcode["rlcode/reinforcement-learning"]
    deeprl["ShangtongZhang/DeepRL"]
    chainerrl["chainer/chainerrl"]
    agentnet["yandexdataschool/AgentNet"]
    atari["Kaixhin/Atari"]
    jumanji["instadeepai/jumanji"]
    blackdrops["resibots/blackdrops"]

    tfdeepq --> TensorFlow
    baselines --> TensorFlow
    rlcode --> TensorFlow
    deeprl --> PyTorch
    chainerrl --> Chainer
    agentnet --> Theano
    atari --> Torch
    jumanji --> JAX
    blackdrops --> CPP
```

Sources: [README.md:56-65](), [README.md:226-234]()

---

## Categorization by Approach

**Diagram: Library → RL Approach Supported**

```mermaid
graph LR
    QLearning["Q-Learning"]
    PolicyGradient["Policy Gradient"]
    ModelBased["Model-Based"]
    ValueFunction["Value-Function Methods"]
    BayesianRL["Bayesian RL"]
    ActorCritic["Actor-Critic"]
    DQN["DQN / Deep Q-Networks"]

    PIQLE["PIQLE"] --> QLearning
    RLPy["RLPy"] --> ValueFunction
    RLPy --> QLearning
    BeliefBox["BeliefBox"] --> BayesianRL
    PGToolbox["Policy Gradient Toolbox (MATLAB)"] --> PolicyGradient
    tfdeepq["tensorflow-deepq"] --> DQN
    atari["Kaixhin/Atari"] --> DQN
    atari --> ActorCritic
    baselines["openai/baselines"] --> DQN
    baselines --> PolicyGradient
    baselines --> ActorCritic
    deeprl["ShangtongZhang/DeepRL"] --> DQN
    deeprl --> PolicyGradient
    deeprl --> ActorCritic
    chainerrl["chainer/chainerrl"] --> DQN
    chainerrl --> PolicyGradient
    chainerrl --> ActorCritic
    blackdrops["resibots/blackdrops"] --> ModelBased
    agentnet["yandexdataschool/AgentNet"] --> DQN
    agentnet --> ActorCritic
```

Sources: [README.md:54-65](), [README.md:224-234]()

---

## Notable Entry Details

### RL-Glue

[README.md:218]()

RL-Glue defines a **standard communication protocol** between agents, environments, and experiments. It is language-agnostic — agents and environments can be implemented in different languages and communicate via sockets. The library (`library.rl-community.org`) provides bindings and codecs for that protocol.

---

### PyBrain

[README.md:219]()

`PyBrain` (Python-Based Reinforcement learning, Artificial intelligence, and Neural network) is a modular Python library. It predates the modern deep learning ecosystem and targets classical RL and neural network methods. No GPU acceleration is assumed.

---

### RLPy

[README.md:220]()

`RLPy` is a Python framework focused on **value-function-based** RL, explicitly positioned for education and research. It provides abstractions for agents, environments, and representations suitable for tabular and function-approximation methods.

---

### OpenAI Baselines

[README.md:230]()

`openai/baselines` provides well-tested, reproducible implementations of standard deep RL algorithms from OpenAI. A companion results repository (`openai/baselines-results`) records benchmark outcomes. Built on **TensorFlow**.

Algorithms typically included:
- DQN
- A2C / A3C
- PPO
- TRPO
- DDPG
- GAIL

---

### PyTorch Deep RL

[README.md:231]()

`ShangtongZhang/DeepRL` — the same author as the Sutton & Barto Python companion code — implements popular deep RL algorithms using **PyTorch**. Covers DQN variants, actor-critic methods, and policy gradient approaches.

---

### ChainerRL

[README.md:232]()

`chainer/chainerrl` mirrors the scope of OpenAI Baselines and PyTorch Deep RL but targets the **Chainer** framework. Note that Chainer has since been discontinued; this library should be considered legacy.

---

### AgentNet

[README.md:228]()

`yandexdataschool/AgentNet` is a Python library for deep RL with support for **custom recurrent architectures**, built on **Theano + Lasagne**. Both Theano and Lasagne are no longer actively maintained; this is a legacy entry.

---

### Black-DROPS

[README.md:233](), [README.md:63]()

`resibots/blackdrops` implements the Black-DROPS model-based policy search algorithm (published at IROS 2017). It is written in C++ and designed to integrate with the **DART** physics simulator. It does not depend on a Python deep learning framework — it uses Gaussian process models instead.

---

### Jumanji

[README.md:65](), [README.md:234]()

`instadeepai/jumanji` provides a suite of RL environments written in **JAX**, designed for hardware acceleration (GPU/TPU). Unlike most other entries in this section, Jumanji focuses on the *environment* side rather than algorithm implementations. It also appears in the Open Source Platforms section — see [Open Source Platforms and Environments](#4.2).

---

### Kaixhin/Atari

[README.md:57](), [README.md:227]()

Implements **Deep Q-networks** and asynchronous agents in **Torch** (the Lua-based predecessor to PyTorch). Targets Atari 2600 game environments.

---

## Language Coverage Summary

| Language / Runtime | Libraries |
|---|---|
| Python | PyBrain, RLPy, Maja, BeliefBox, AgentNet, `rlcode/reinforcement-learning`, OpenAI Baselines, PyTorch Deep RL, `tensorflow-deepq` |
| Python + JAX | Jumanji |
| Python + PyTorch | `ShangtongZhang/DeepRL`, ChainerRL (Chainer) |
| Lua / Torch | `Kaixhin/Atari` |
| Java | BURLAP, TeachingBox, PIQLE |
| MATLAB | MATLAB Environment & GUI, Policy Gradient Toolbox |
| R | RL in R (MDP, Value Iteration) |
| Go | `aunum/gold` |
| C++ | Black-DROPS |
| C / Multi-language | RL-Glue |

Sources: [README.md:207-234](), [README.md:32-65]()

---

# Page: Open Source Platforms and Environments

# Open Source Platforms and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Open Source Reinforcement Learning Platforms** section of the `awesome-rl` repository, corresponding to [README.md:275-298](). It covers full simulation environments, training frameworks, and engine plugins used to develop, train, and benchmark RL agents.

This page is distinct from [Libraries and Implementations](#4.1), which covers algorithm-level code (OpenAI Baselines, PyTorch Deep RL, etc.). Here, the focus is on the *infrastructure* that agents interact with. Note that `instadeepai/jumanji` appears in both sections of the README — it is documented here as a primary environment platform, and cross-listed in [Libraries and Implementations](#4.1) due to its hardware-accelerated tooling role.

---

## Platform Inventory

The table below summarizes all 23 entries from [README.md:275-298]():

| Platform | Repository | Description | Underlying Framework |
|---|---|---|---|
| OpenAI gym | `openai/gym` | Toolkit for developing and comparing RL algorithms | Python |
| OpenAI universe | `openai/universe` | Train across games, websites, and applications | Python |
| DeepMind Lab | `deepmind/lab` | Customisable 3D platform for agent-based AI research | C++ / Python |
| Project Malmo | `Microsoft/malmo` | AI research platform built on Minecraft | Python / Java |
| ViZDoom | `Marqt/ViZDoom` | Doom-based platform for RL from raw visual input | C++ / Python |
| Retro Learning Environment | `nadavbh12/Retro-Learning-Environment` | RL on SNES/Sega Genesis emulators; `openai/gym` compatible | Python |
| torch-twrl | `twitter/torch-twrl` | RL package for Torch, by Twitter | Torch (Lua) |
| UETorch | `facebook/UETorch` | Torch plugin for Unreal Engine 4, by Facebook | Torch / UE4 |
| TorchCraft | `TorchCraft/TorchCraft` | Bridge between Torch and StarCraft | Torch (Lua) |
| garage | `rlworkgroup/garage` | Reproducible RL research; successor to rllab | Python |
| TensorForce | `reinforceio/tensorforce` | Deep RL on TensorFlow; gym/universe/Lab integration | TensorFlow |
| tf-TRFL | `deepmind/trfl` | RL building blocks on TensorFlow | TensorFlow |
| OpenAI lab | `kengz/openai_lab` | Experimentation system using gym, TensorFlow, Keras | TensorFlow / Keras |
| keras-rl | `matthiasplappert/keras-rl` | Deep RL in Keras; designed for OpenAI gym | Keras |
| BURLAP | `burlap.cs.brown.edu` | RL and planning library | Java |
| MAgent | `geek-ai/MAgent` | Many-agent reinforcement learning platform | Python |
| Ray RLlib | `ray/rllib` | RL library for performance and composability | Python (PyTorch / TF) |
| SLM Lab | `kengz/SLM-Lab` | Research framework: Unity, gym, PyTorch, TF | PyTorch / TensorFlow |
| Unity ML Agents | `Unity-Technologies/ml-agents` | RL environments inside the Unity Editor | Python / C# |
| Intel Coach | `NervanaSystems/coach` | Python RL research framework with many algorithms | Python |
| Microsoft AirSim | `microsoft/AirSim` | Unreal Engine simulator for autonomous vehicles | Python / UE4 |
| DI-engine | `opendilab/DI-engine` | Decision Intelligence engine (DQN, PPO, SAC, QMIX, GAIL, RND) | Python |
| Jumanji | `instadeepai/jumanji` | Hardware-accelerated RL environments in JAX | JAX |

Sources: [README.md:275-298]()

---

## Platform Taxonomy

**Diagram: RL Platform Taxonomy by Category**

```mermaid
graph TD
    ROOT["Open Source RL Platforms\nREADME.md lines 275-298"]
    ENVS["Simulation Environments"]
    FW["Training Frameworks"]
    PLUG["Engine Plugins"]

    ROOT --> ENVS
    ROOT --> FW
    ROOT --> PLUG

    ENVS --> gym["openai/gym"]
    ENVS --> universe["openai/universe"]
    ENVS --> lab["deepmind/lab"]
    ENVS --> malmo["Microsoft/malmo"]
    ENVS --> vizdoom["Marqt/ViZDoom"]
    ENVS --> retro["nadavbh12/Retro-Learning-Environment"]
    ENVS --> airsim["microsoft/AirSim"]
    ENVS --> unity["Unity-Technologies/ml-agents"]
    ENVS --> magent["geek-ai/MAgent"]
    ENVS --> jumanji["instadeepai/jumanji"]

    FW --> tensorforce["reinforceio/tensorforce"]
    FW --> trfl["deepmind/trfl"]
    FW --> garage["rlworkgroup/garage"]
    FW --> rllib["ray/rllib"]
    FW --> coach["NervanaSystems/coach"]
    FW --> diengine["opendilab/DI-engine"]
    FW --> openaila["kengz/openai_lab"]
    FW --> kerasrl["matthiasplappert/keras-rl"]
    FW --> slmlab["kengz/SLM-Lab"]
    FW --> burlap["BURLAP"]

    PLUG --> twrl["twitter/torch-twrl"]
    PLUG --> uetorch["facebook/UETorch"]
    PLUG --> torchcraft["TorchCraft/TorchCraft"]
```

Sources: [README.md:275-298]()

---

## openai/gym as the Standard Interface

`openai/gym` functions as the de facto standard environment API across the ecosystem. Most training frameworks explicitly declare compatibility or integration with it.

**Diagram: openai/gym Integration Relationships**

```mermaid
graph LR
    gym["openai/gym\nstandard env interface"]

    retro["nadavbh12/Retro-Learning-Environment"] -->|"gym-compatible"| gym
    kerasrl["matthiasplappert/keras-rl"] -->|"designed for"| gym
    openaila["kengz/openai_lab"] -->|"uses"| gym
    garage["rlworkgroup/garage"] -->|"fully compatible"| gym
    slmlab["kengz/SLM-Lab"] -->|"uses"| gym
    rllib["ray/rllib"] -->|"uses"| gym
    coach["NervanaSystems/coach"] -->|"uses"| gym
    diengine["opendilab/DI-engine"] -->|"uses"| gym

    tensorforce["reinforceio/tensorforce"] -->|"integrates"| gym
    tensorforce -->|"integrates"| universe["openai/universe"]
    tensorforce -->|"integrates"| lab["deepmind/lab"]

    garage -->|"compatible"| dmc["DeepMind Control Suite"]
```

Sources: [README.md:281-295]()

---

## Simulation Environments

These entries expose environment state, actions, and reward signals. They are typically consumed by training frameworks.

### openai/gym

[README.md:276](). Provides a standardized Python API (`env.reset()`, `env.step()`, `env.render()`) and a bundled collection of environments. Forms the base interface that much of the rest of the ecosystem is built on.

### openai/universe

[README.md:277](). Extends `openai/gym` to a broader class of environments including web browsers and native applications.

### deepmind/lab

[README.md:278](). A customisable 3D environment built on the Quake III Arena engine. Used for navigation, spatial reasoning, and task-completion research.

### Microsoft/malmo

[README.md:279](). AI experimentation platform built on top of Minecraft. Supports complex procedurally-generated tasks in a 3D block world.

### Marqt/ViZDoom

[README.md:280](). Wraps the Doom game engine. Provides raw pixel observations for vision-based RL research.

### nadavbh12/Retro-Learning-Environment

[README.md:281](). Wraps SNES and Sega Genesis emulators into RL environments. Documented as explicitly compatible with `openai/gym`.

### microsoft/AirSim

[README.md:296](). Open source simulator built on Unreal Engine 4, targeting drone and car control for autonomous vehicle research.

### Unity-Technologies/ml-agents

[README.md:294](). Enables RL environment authoring inside the Unity Editor using C# components, with a Python training interface.

### geek-ai/MAgent

[README.md:291](). Designed specifically for many-agent settings — supports large populations of agents sharing a grid-world environment.

### instadeepai/jumanji

[README.md:298](). A suite of industry-driven environments written in JAX. Vectorized and hardware-accelerated; supports high-throughput training on GPU/TPU. Also listed in the Codes section at [README.md:65]() and [README.md:234]().

---

## Engine Plugins

These platforms connect a specific game engine or game binary to Torch-based training. All three are Lua/Torch-centric, reflecting an older tooling era.

| Platform | Repository | Target |
|---|---|---|
| torch-twrl | `twitter/torch-twrl` | General-purpose Torch RL |
| UETorch | `facebook/UETorch` | Unreal Engine 4 |
| TorchCraft | `TorchCraft/TorchCraft` | StarCraft: Brood War |

Sources: [README.md:282-284]()

---

## Training Frameworks

These entries layer algorithm implementations and experimentation infrastructure on top of the simulation environments above.

### rlworkgroup/garage

[README.md:285](). Successor to `rllab`. Provides a modular framework for reproducible RL research, fully compatible with `openai/gym` and DeepMind Control Suite.

### reinforceio/tensorforce

[README.md:286](). Deep RL on TensorFlow. Ships with Gitter support and integrations for `openai/gym`, `openai/universe`, and `deepmind/lab`.

### deepmind/trfl

[README.md:287](). A TensorFlow library exposing composable RL building blocks (value targets, policy gradients, losses) rather than complete end-to-end algorithms.

### kengz/openai_lab

[README.md:288](). Systematic experimentation system built on `openai/gym`, TensorFlow, and Keras.

### matthiasplappert/keras-rl

[README.md:289](). Deep RL algorithms implemented in Keras. Designed explicitly for compatibility with `openai/gym`.

### BURLAP

[README.md:290](). The Brown-UMBC Reinforcement Learning and Planning library written in Java. Also cross-listed in the Codes section at [README.md:45]() and [README.md:215]().

### ray/rllib

[README.md:292](). Part of the Ray distributed computing ecosystem. Targets both high performance (parallelism) and composable algorithm design. Supports PyTorch and TensorFlow backends.

### kengz/SLM-Lab

[README.md:293](). A research framework that unifies Unity, `openai/gym`, PyTorch, and TensorFlow under a single experiment configuration layer.

### NervanaSystems/coach

[README.md:295](). Intel's Python RL research framework. Contains implementations of many state-of-the-art algorithms.

### opendilab/DI-engine

[README.md:297](). A generalized Decision Intelligence engine covering:

- Standard deep RL: DQN, PPO, SAC
- Multi-agent RL: QMIX
- Inverse RL: GAIL
- Exploration: RND

---

## Framework Dependency Summary

| ML / Compute Framework | Platforms |
|---|---|
| **TensorFlow** | `reinforceio/tensorforce`, `deepmind/trfl`, `kengz/openai_lab` |
| **Keras** | `matthiasplappert/keras-rl`, `kengz/openai_lab` |
| **PyTorch** | `ray/rllib`, `kengz/SLM-Lab`, `NervanaSystems/coach`, `opendilab/DI-engine` |
| **JAX** | `instadeepai/jumanji` |
| **Torch (Lua)** | `twitter/torch-twrl`, `facebook/UETorch`, `TorchCraft/TorchCraft` |
| **Unreal Engine 4** | `facebook/UETorch`, `microsoft/AirSim` |
| **Unity Engine** | `Unity-Technologies/ml-agents`, `kengz/SLM-Lab` |
| **Java** | `BURLAP` |
| **Python (standalone)** | `openai/gym`, `openai/universe`, `deepmind/lab`, `Microsoft/malmo`, `Marqt/ViZDoom`, `geek-ai/MAgent` |

Sources: [README.md:275-298]()

---

## Related Pages

- For algorithm implementations (OpenAI Baselines, ChainerRL, PyBrain, RL-Glue, etc.), see [Libraries and Implementations](#4.1).
- For tutorials and websites using these environments as learning tools, see [Tutorials and Websites](#5.1).
- For interactive online demos, see [Online Demos](#5.2).

---

# Page: Learning Resources

# Learning Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the two educational and interactive sub-sections of the awesome-rl repository: **Tutorials / Websites** and **Online Demos**. These are practitioner-facing resources — written guides, blog posts, and browser-based demonstrations — as distinguished from formal academic materials.

For academic lecture series and video courses, see [Theory Resources](#2). For runnable code libraries and frameworks, see [Code and Tools](#4). For simulation environments used in research, see [Open Source Platforms and Environments](#4.2).

---

## Tutorials and Websites

[README.md:238-264]()

The tutorials and websites listed range from introductory academic PDFs to step-by-step blog series covering specific algorithm implementations. They are organized below by audience level and format.

### Academic and Survey-Style Tutorials

| Title | Author(s) | Format |
|---|---|---|
| Reinforcement Learning: A Tutorial | Harmon & Harmon | PDF |
| Reinforcement Learning in a Nutshell | Igel, Riedmiller, et al. (ESANN 2007) | Conference paper |
| UNSW Reinforcement Learning (CS9417ML) | UNSW | Multi-page web tutorial |
| POMDP for Dummies | Brown University CS | Web |
| Scholarpedia: Reinforcement Learning | Scholarpedia | Encyclopedia article |
| Scholarpedia: Temporal Difference Learning | Scholarpedia | Encyclopedia article |
| Bibliography on Reinforcement Learning | LIINWWW / IRA KA | Curated bibliography |

The UNSW CS9417ML tutorial is structured with dedicated sub-pages for TD-Learning, Q-Learning and SARSA, and includes an interactive "Cat and Mouse" Java applet.

### Course Websites

| Title | Institution / Author | Repository / URL |
|---|---|---|
| CS294: Deep Reinforcement Learning (Fall 2015) | UC Berkeley (Schulman, Abbeel) | `rll.berkeley.edu/deeprlcourse` |
| Practical_RL | Yandex Data School | `yandexdataschool/Practical_RL` |

`Practical_RL` is a GitHub-hosted course that includes lectures, coding labs, and projects, making it a hybrid tutorial-and-code resource. Note that the CS294 course website also appears in the Lectures sub-section of Theory [README.md:81]().

### Blog Posts and Practitioner Guides

| Title | Author | Topic Coverage |
|---|---|---|
| Blog Posts on RL, Parts 1–4 | Travis DeWolf | Q-learning and exploration strategies |
| Deep Reinforcement Learning: Pong from Pixels | Andrej Karpathy | Policy gradient from scratch |
| Demystifying Deep Reinforcement Learning | Nervana Systems | DQN conceptual walkthrough |
| Let's make a DQN | Jaromír Janisch | DQN theory and Keras/TF implementation |
| Simple Reinforcement Learning with TensorFlow, Parts 0–8 | Arthur Juliani | Q-tables → neural nets → actor-critic using TensorFlow |
| How to Structure, Organize, Track and Manage RL Projects | Neptune.ai | Project organization practices |

### Tool References and Directories

| Title | Notes |
|---|---|
| The Arcade Learning Environment | Atari 2600 environment for AI agents (also listed under platforms) |
| RLenv.directory | Discovery directory for RL environments |
| MATLAB Software, Presentations, Demo Videos | Repository maintained by Busoniu |
| ROS Reinforcement Learning Tutorial | Integration guide on `wiki.ros.org/reinforcement_learning` |
| Reinforcement Learning Cheat Sheet | Summary PDF of key concepts and algorithms |
| Katja Hofmann's NeurIPS '19 Talk | "RL: Past, Present and Future Perspectives" (SlidesLive) |

Sources: [README.md:238-264]()

---

## Online Demos

[README.md:268-272]()

The online demos are browser-accessible demonstrations that allow users to observe RL algorithms training in real time without local installation. All JavaScript-based demos run entirely in the browser.

| Demo | Underlying Library / Repo | Algorithm Demonstrated |
|---|---|---|
| Real-world RL Demonstrations | — | Various (TU Delft DCSC) |
| Deep Q-Learning Demo | `ConvNetJS` (JavaScript) | DQN |
| Deep Q-Learning with TensorFlow | `tensorflow-deepq` (`nivwusquorum/tensorflow-deepq`) | DQN |
| Reinforcement Learning Demo | `reinforcejs` (JavaScript, Karpathy) | DQN, DPG, and others |

Note that `tensorflow-deepq` (`nivwusquorum/tensorflow-deepq`) appears in both the Codes section [README.md:56]() and the Online Demos section [README.md:271](), serving as both an implementation reference and an interactive demonstration.

Sources: [README.md:268-272](), [README.md:56]()

---

## Diagrams

### Diagram: Tutorials / Websites Mapped to RL Topics and Code Entities

```mermaid
graph LR
    TUTORIALS["Tutorials / Websites\nREADME.md:238-264"]

    TUTORIALS --> INTRO["Introductory / Academic"]
    TUTORIALS --> DEEPRL["Deep RL Practitioner"]
    TUTORIALS --> COURSES["Course Material"]
    TUTORIALS --> SPECIALIZED["Specialized / Tools"]

    INTRO --> TD_PAGE["UNSW CS9417ML: tdlearning"]
    INTRO --> QSARSA_PAGE["UNSW CS9417ML: algorithms\n(Q-Learning, SARSA)"]
    INTRO --> APPLET["UNSW CS9417ML: applet\n(Cat and Mouse Java applet)"]

    DEEPRL --> PONG["karpathy.github.io/rl\n(Pong from Pixels)"]
    DEEPRL --> DQN_BLOG["jaromiru.com/lets-make-a-dqn\n(Let's make a DQN)"]
    DEEPRL --> TF_SERIES["medium.com/emergent-future\n(Juliani TensorFlow Parts 0-8)"]

    COURSES --> CS294["rll.berkeley.edu/deeprlcourse\n(CS294 Fall 2015)"]
    COURSES --> PRACTICAL_RL["yandexdataschool/Practical_RL\n(lectures, labs, projects)"]

    SPECIALIZED --> ALE["arcadelearningenvironment.org\n(Atari 2600 env)"]
    SPECIALIZED --> RLENV_DIR["rlenv.directory"]
    SPECIALIZED --> ROS_TUT["wiki.ros.org/reinforcement_learning\n(ROS Tutorial)"]
```

Sources: [README.md:238-264]()

---

### Diagram: Online Demos Mapped to JavaScript Libraries and Repositories

```mermaid
graph TD
    DEMOS["Online Demos\nREADME.md:268-272"]

    DEMOS --> CONVNETJS_DEMO["Deep Q-Learning Demo\ncs.stanford.edu/karpathy/convnetjs/demo/rldemo.html"]
    DEMOS --> TFDEEPQ_DEMO["Deep Q-Learning with TensorFlow\ngithub.com/nivwusquorum/tensorflow-deepq"]
    DEMOS --> REINFORCEJS_DEMO["Reinforcement Learning Demo\ncs.stanford.edu/karpathy/reinforcejs"]
    DEMOS --> TUDELFT_DEMO["Real-world RL Demonstrations\ndcsc.tudelft.nl"]

    CONVNETJS_DEMO -->|"powered by"| CONVNETJS["ConvNetJS\n(browser JavaScript library)"]
    TFDEEPQ_DEMO -->|"powered by"| TFDEEPQ_REPO["tensorflow-deepq\n(nivwusquorum/tensorflow-deepq)"]
    REINFORCEJS_DEMO -->|"powered by"| REINFORCEJS["reinforcejs\n(browser JavaScript library)"]

    TFDEEPQ_REPO -->|"depends on"| TENSORFLOW["TensorFlow"]
    CONVNETJS -->|"runtime"| BROWSER["Browser\n(JavaScript)"]
    REINFORCEJS -->|"runtime"| BROWSER
```

Sources: [README.md:268-272]()

---

## Cross-Section Overlaps

Several resources in this section also appear in other sections of the repository. The table below documents notable duplicates.

| Resource | Appears In | Notes |
|---|---|---|
| `tensorflow-deepq` (`nivwusquorum/tensorflow-deepq`) | Codes [README.md:56]() and Online Demos [README.md:271]() | Listed as both a code library and an interactive demo |
| CS294 (UC Berkeley, Fall 2015) | Lectures [README.md:81]() and Tutorials [README.md:253]() | Course website linked in both sub-sections |
| Arcade Learning Environment | Tutorials [README.md:255]() and implicitly via Atari game applications | Functions as both a tutorial environment and a research platform |
| `Practical_RL` (`yandexdataschool/Practical_RL`) | Tutorials [README.md:260]() | Contains executable code labs; overlaps conceptually with the Codes section |

Sources: [README.md:56](), [README.md:81](), [README.md:238-272]()

---

# Page: Tutorials and Websites

# Tutorials and Websites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Tutorials / Websites** section of the `awesome-rl` repository ([README.md:238-264]()). It covers written tutorials, blog series, academic tutorial papers, reference websites, and recorded talks aimed at learning reinforcement learning — from introductory overviews through deep RL implementation walkthroughs.

Related sections with different purposes:

- For video lectures and formal university courses, see [Lectures and Courses](#2.1).
- For interactive browser-based RL demos, see [Online Demos](#5.2).
- For code libraries and algorithm implementations, see [Libraries and Implementations](#4.1).
- For simulation platforms, see [Open Source Platforms and Environments](#4.2).

---

## Resource Overview

The tutorials and websites section contains 20 distinct resources. They span a range of formats and experience levels.

**Categorized Resource Map**

```mermaid
graph TD
    TW["Tutorials / Websites\n(README.md lines 238-264)"]

    TW --> INTRO["Introductory Tutorials"]
    TW --> DEEPRL_BLOGS["Deep RL Blog Series"]
    TW --> REF["Reference Websites"]
    TW --> COURSES["Online Courses"]
    TW --> TALKS["Talks"]
    TW --> TOOLS["Tool-Specific Tutorials"]
    TW --> MISC["Miscellaneous"]

    INTRO --> H1["Harmon & Harmon\nRL Tutorial (PDF)"]
    INTRO --> H2["Igel & Riedmiller\nRL in a Nutshell (ESANN 2007)"]
    INTRO --> H3["UNSW RL Course\n(multi-page web resource)"]
    INTRO --> H4["POMDP for Dummies\n(Brown University)"]

    DEEPRL_BLOGS --> B1["Karpathy\nPong from Pixels"]
    DEEPRL_BLOGS --> B2["Demystifying\nDeep RL (nervanasys)"]
    DEEPRL_BLOGS --> B3["Let's make a DQN\n(jaromiru.com)"]
    DEEPRL_BLOGS --> B4["Simple RL with TensorFlow\nParts 0-8 (Juliani)"]
    DEEPRL_BLOGS --> B5["Blog posts Parts 1-4\n(Travis DeWolf)"]

    REF --> R1["Scholarpedia RL Article"]
    REF --> R2["Scholarpedia TD Article"]
    REF --> R3["RL Bibliography\n(liinwww.ira.uka.de)"]
    REF --> R4["MATLAB Software Repo\n(busoniu.net)"]
    REF --> R5["RLenv.directory"]

    COURSES --> C1["UC Berkeley CS294\n(Schulman & Abbeel)"]
    COURSES --> C2["Practical_RL\n(Yandex GitHub Course)"]

    TALKS --> T1["Katja Hofmann NeurIPS 2019\nRL Past Present Future"]

    TOOLS --> TO1["ROS RL Tutorial\n(wiki.ros.org)"]
    TOOLS --> TO2["Arcade Learning\nEnvironment (ALE)"]

    MISC --> M1["RL Cheat Sheet\n(alxthm.com)"]
    MISC --> M2["How to Structure\nRL Projects (neptune.ai)"]
```

Sources: [README.md:238-264]()

---

## Introductory Tutorials

These resources are best suited for readers new to reinforcement learning or seeking a consolidated overview of foundational methods.

| Resource | Authors / Source | Format | Topics Covered |
|---|---|---|---|
| [Reinforcement Learning: A Tutorial](http://old.nbu.bg/cogs/events/2000/Readings/Petrov/rltutorial.pdf) | Mance Harmon, Stephanie Harmon | PDF | Broad RL overview |
| [Reinforcement Learning in a Nutshell](http://image.diku.dk/igel/paper/RLiaN.pdf) | Igel, Riedmiller et al. (ESANN 2007) | Academic paper | Algorithmic survey |
| [UNSW Reinforcement Learning](http://www.cse.unsw.edu.au/~cs9417ml/RL1/index.html) | UNSW CS9417ML | Multi-page web | Introduction, TD-Learning, Q-Learning, SARSA, interactive applet |
| [POMDP for Dummies](http://cs.brown.edu/research/ai/pomdp/tutorial/index.html) | Brown University AI | Web tutorial | Partially Observable MDPs |

The UNSW resource is structured as an incremental course with four sub-pages ([README.md:241-245]()):

- `introduction.html` — motivation and problem framing
- `tdlearning.html` — Temporal Difference learning
- `algorithms.html` — Q-Learning and SARSA
- `applet.html` — interactive "Cat and Mouse" game demo

Sources: [README.md:239-247]()

---

## Deep RL Blog Series

These are practitioner-focused posts and tutorials concentrating on deep reinforcement learning implementation. Several are tied to specific frameworks.

**Topic and Framework Coverage of Blog Tutorials**

```mermaid
graph LR
    BLOGS["Deep RL Blog Tutorials"]

    BLOGS --> KARP["karpathy.github.io\nPong from Pixels"]
    BLOGS --> NERV["nervanasys.com\nDemystifying Deep RL"]
    BLOGS --> JAR["jaromiru.com\nLets make a DQN"]
    BLOGS --> JUL["medium.com - Juliani\nSimple RL with TensorFlow\nParts 0-8"]
    BLOGS --> DEW["studywolf.wordpress.com\nBlog Posts Parts 1-4 - DeWolf"]

    KARP --> TOPIC_PG["Policy Gradient\nPong from raw pixels"]
    NERV --> TOPIC_DQN["Deep Q-Network\nconcept explanation"]
    JAR --> TOPIC_DQN2["DQN theory\nand implementation"]
    JUL --> TOPIC_TF["Q-Learning, Policy Gradient\nActor-Critic using TensorFlow"]
    DEW --> TOPIC_QLEARN["Q-Learning\nand Exploration"]

    JUL -.->|"uses"| TF["TensorFlow"]
    JAR -.->|"implements"| KERAS_LIKE["Keras-style\nimplementation"]
```

| Resource | Author | Framework | Series Length | Key Topic |
|---|---|---|---|---|
| [Pong from Pixels](http://karpathy.github.io/2016/05/31/rl/) | Andrej Karpathy | NumPy | Single post | Policy gradient, raw pixel input |
| [Demystifying Deep RL](https://www.nervanasys.com/demystifying-deep-reinforcement-learning/) | Nervana Systems | — | Single post | DQN conceptual walkthrough |
| [Let's make a DQN](https://jaromiru.com/2016/09/27/lets-make-a-dqn-theory/) | Jaromír Janisch | Keras | Multi-part series | DQN theory and code |
| [Simple RL with TensorFlow, Parts 0–8](https://medium.com/emergent-future/simple-reinforcement-learning-with-tensorflow-part-0-q-learning-with-tables-and-neural-networks-d195264329d0#.78km20i8r) | Arthur Juliani | TensorFlow | 9 parts | Q-Learning through Actor-Critic |
| [Blog Posts Parts 1–4](https://studywolf.wordpress.com/2012/11/25/reinforcement-learning-q-learning-and-exploration/) | Travis DeWolf | — | 4 parts | Q-Learning and exploration |

Sources: [README.md:254-259]()

---

## Online Courses

These are structured educational courses hosted online, distinct from the formal university lecture series documented in [Lectures and Courses](#2.1).

| Resource | Institution / Source | Format | Notes |
|---|---|---|---|
| [UC Berkeley CS294: Deep RL, Fall 2015](http://rll.berkeley.edu/deeprlcourse/) | UC Berkeley (Schulman, Abbeel) | Course website | Slides, assignments, readings |
| [Practical_RL](https://github.com/yandexdataschool/Practical_RL) | Yandex Data School | GitHub repository | Lectures, coding labs, projects |

> **Note:** `Practical_RL` ([README.md:260]()) is a GitHub-hosted course offering both lecture material and hands-on coding labs. It is distinct from static tutorial PDFs.

Sources: [README.md:253](), [README.md:260]()

---

## Reference Websites and Indices

These resources serve as reference material rather than sequential learning paths.

| Resource | Source | Content Type |
|---|---|---|
| [Scholarpedia: Reinforcement Learning](http://www.scholarpedia.org/article/Reinforcement_learning) | Scholarpedia | Peer-reviewed encyclopedia article |
| [Scholarpedia: Temporal Difference Learning](http://www.scholarpedia.org/article/Temporal_difference_learning) | Scholarpedia | Peer-reviewed encyclopedia article |
| [RL Bibliography](http://liinwww.ira.uka.de/bibliography/Neural/reinforcement.learning.html) | Universität Karlsruhe | Bibliographic database |
| [MATLAB Software, Presentations, Demo Videos](http://busoniu.net/repository.php) | Busoniu et al. | Repository of MATLAB code and slides |
| [RLenv.directory](https://rlenv.directory/) | Community | Searchable index of RL environments |
| [RL Cheat Sheet](https://alxthm.com/assets/pdf/rl-cheatsheet.pdf) | alxthm | PDF summary of key concepts and algorithms |

Sources: [README.md:248-252](), [README.md:261](), [README.md:264]()

---

## Tool-Specific Tutorials

### ROS Reinforcement Learning Tutorial

Located at `wiki.ros.org/reinforcement_learning/Tutorials`, this tutorial ([README.md:246]()) covers integration of RL agents with the Robot Operating System (ROS). It is relevant to robotics use-cases described in [Robotics](#3.2).

### The Arcade Learning Environment (ALE)

The [Arcade Learning Environment](http://www.arcadelearningenvironment.org/) ([README.md:255]()) provides an Atari 2600 game framework used extensively in deep RL research, particularly in the context of DQN. It is primarily an environment platform but its website functions as a tutorial entry point for Atari-based RL agents. Related code usage is covered in [Game Playing](#3.1) and [Libraries and Implementations](#4.1).

Sources: [README.md:246](), [README.md:255]()

---

## Talks

**Katja Hofmann — RL: Past, Present and Future Perspectives (NeurIPS 2019)**

This recorded talk ([README.md:262]()) is available via SlidesLive. It provides a high-level perspective on the trajectory of RL research and is suitable as contextual background rather than a technical tutorial.

Sources: [README.md:262]()

---

## Miscellaneous Resources

| Resource | Source | Purpose |
|---|---|---|
| [How to Structure, Organize, Track and Manage RL Projects](https://neptune.ai/blog/how-to-structure-organize-track-and-manage-reinforcement-learning-rl-projects) | neptune.ai | Practical project management guidance for RL practitioners |
| [RL Cheat Sheet](https://alxthm.com/assets/pdf/rl-cheatsheet.pdf) | alxthm | Quick-reference PDF for algorithms and terminology |

Sources: [README.md:263-264]()

---

## Coverage Map: Topics Addressed by Tutorials

The following diagram maps key RL concepts (defined in [Key Concepts Glossary](#6)) to the tutorials that cover them.

**Concept-to-Tutorial Coverage**

```mermaid
graph LR
    subgraph "RL Concepts"
        MDP["MDP / Value Iteration"]
        TD["TD-Learning"]
        QLEARN["Q-Learning"]
        SARSA["SARSA"]
        PG["Policy Gradient"]
        DQN["DQN / Deep Q-Network"]
        POMDP["POMDP"]
        AC["Actor-Critic"]
    end

    subgraph "Tutorial Resources"
        HARMON["Harmon & Harmon Tutorial"]
        UNSW["UNSW CS9417ML Course"]
        IGEL["Igel & Riedmiller ESANN 2007"]
        KARP["Karpathy - Pong from Pixels"]
        NERV["Demystifying Deep RL"]
        JAR["Lets make a DQN"]
        JUL["Juliani TF Parts 0-8"]
        DEW["DeWolf Blog Parts 1-4"]
        POMDP_T["POMDP for Dummies"]
        CS294["Berkeley CS294"]
        PRAC["Practical_RL yandexdataschool"]
    end

    MDP --> HARMON
    MDP --> IGEL
    TD --> UNSW
    TD --> HARMON
    QLEARN --> UNSW
    QLEARN --> DEW
    QLEARN --> JUL
    SARSA --> UNSW
    PG --> KARP
    PG --> JUL
    PG --> CS294
    DQN --> NERV
    DQN --> JAR
    DQN --> JUL
    POMDP --> POMDP_T
    AC --> JUL
    AC --> CS294
    MDP --> CS294
    MDP --> PRAC
    DQN --> PRAC
```

Sources: [README.md:238-264]()

---

# Page: Online Demos

# Online Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Online Demos** section of the `awesome-rl` curated list. It covers interactive and visual demonstrations of reinforcement learning algorithms that can be run or viewed directly online — without requiring a full local environment setup.

This page is distinct from the code libraries and implementations documented in [Libraries and Implementations](#4.1), and from the broader educational tutorials documented in [Tutorials and Websites](#5.1). The resources here are primarily interactive demonstrations intended to give intuition for how RL algorithms behave in real time.

---

## Overview

The Online Demos section is located at [README.md:268-272]() and lists four demonstrations spanning physical robot footage, browser-based interactive agents, and a TensorFlow-backed Q-learning demo.

| Demo | Technology | RL Concept Demonstrated |
|---|---|---|
| Real-world Demonstrations of RL | Physical robotics (video) | General RL control |
| Deep Q-Learning Demo | ConvNetJS (browser) | Deep Q-Learning (DQN) |
| Deep Q-Learning with TensorFlow | `tensorflow-deepq` (GitHub) | Deep Q-Learning (DQN) |
| Reinforcement Learning Demo | `reinforcejs` (browser) | Q-Learning, SARSA, TD, Dynamic Programming |

Sources: [README.md:268-272]()

---

## Demo Entries

### Real-World Demonstrations of Reinforcement Learning

Listed at [README.md:269](), this links to a page hosted by the Delft Center for Systems and Control (DCSC) at TU Delft. It provides video demonstrations of RL applied to real physical robotic systems, making it one of the few entries in this section that shows RL operating outside of a simulated or browser environment.

---

### Deep Q-Learning Demo (ConvNetJS)

Listed at [README.md:270](). This is an in-browser demo running on Andrej Karpathy's **ConvNetJS** library. It visualises a Deep Q-Network (DQN) agent learning to navigate a simple 2D environment. Because it runs entirely in JavaScript in the browser, no installation is required.

Key technical characteristics:
- Runs in the browser via JavaScript
- Uses `ConvNetJS` as the neural network backend
- Demonstrates the core DQN loop: perception → Q-value estimation → action → reward → replay

---

### Deep Q-Learning with TensorFlow (`tensorflow-deepq`)

Listed at [README.md:271]() and also cross-referenced in the Codes section at [README.md:56]() and [README.md:226](). The GitHub repository `nivwusquorum/tensorflow-deepq` provides a deep Q-learning demonstration built on Google TensorFlow.

This is the only demo in this section with an associated open-source code repository, making it a bridge between the interactive demo experience and a full codebase that can be studied or modified.

---

### Reinforcement Learning Demo (`reinforcejs`)

Listed at [README.md:272](). This is a browser-based demo by Andrej Karpathy using his `reinforcejs` JavaScript library. Unlike the ConvNetJS demo above, this one demonstrates a wider range of RL algorithms interactively, including tabular methods.

---

## Technology Stack Diagram

The following diagram maps each demo to the code entities and libraries that power it.

**Demo-to-Technology Mapping**

```mermaid
graph TD
    D1["Real-world RL Demonstrations\n(DCSC TU Delft)"]
    D2["Deep Q-Learning Demo\n(cs.stanford.edu/karpathy)"]
    D3["Deep Q-Learning with TensorFlow\n(github: tensorflow-deepq)"]
    D4["Reinforcement Learning Demo\n(cs.stanford.edu/karpathy/reinforcejs)"]

    D2 --> T1["ConvNetJS\n(JavaScript neural net library)"]
    D3 --> T2["TensorFlow\n(Python deep learning framework)"]
    D4 --> T3["reinforcejs\n(JavaScript RL library)"]
    D1 --> T4["Physical Robotics\n(video media, no code)"]

    T1 --> ENV1["Browser Environment\n(no install required)"]
    T3 --> ENV1
    T2 --> ENV2["Python Runtime\n(local install required)"]
    T4 --> ENV3["Video / Media\n(passive viewing)"]
```

Sources: [README.md:268-272](), [README.md:56](), [README.md:226]()

---

## RL Concept Coverage Diagram

The following diagram maps each demo to the RL concepts it illustrates, using algorithm names as they appear in the broader `awesome-rl` taxonomy.

**Demo-to-RL-Concept Mapping**

```mermaid
graph LR
    D2["Deep Q-Learning Demo\n(ConvNetJS)"]
    D3["tensorflow-deepq"]
    D4["reinforcejs Demo"]
    D1["Real-world RL Demo\n(DCSC)"]

    D2 --> C1["Deep Q-Learning\n(DQN)"]
    D3 --> C1
    D4 --> C2["Q-Learning\n(tabular)"]
    D4 --> C3["Dynamic Programming"]
    D4 --> C4["TD Learning / SARSA"]
    D1 --> C5["RL Control\n(physical systems)"]

    C1 --> F1["Function Approximation\n(neural network)"]
    C2 --> F2["Value Function\n(tabular)"]
    C3 --> F2
    C4 --> F2
```

Sources: [README.md:268-272]()

---

## Notes on Cross-References

The `tensorflow-deepq` entry ([README.md:271]()) is duplicated across two sections of the `README.md`:

- **Codes section** ([README.md:56](), [README.md:226]()): Listed as a code library for deep Q-learning
- **Online Demos section** ([README.md:271]()): Listed as an interactive demonstration

This dual listing reflects that `tensorflow-deepq` is both a runnable demo and a reusable codebase. For documentation of it in the context of code libraries, see [Libraries and Implementations](#4.1).

Sources: [README.md:56](), [README.md:226](), [README.md:271]()

---

# Page: Key Concepts Glossary

# Key Concepts Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page defines the core reinforcement learning terminology used throughout the `awesome-rl` resource list. Understanding these terms is necessary to navigate the Theory, Applications, and Code sections effectively.

This page covers algorithmic concepts and theoretical foundations only. For curated resources covering these topics (papers, lectures, books), see [Theory Resources](#2) and [Research Papers and Theses](#2.4). For software implementations of these algorithms, see [Libraries and Implementations](#4.1).

---

## The Reinforcement Learning Problem

All RL methods share a common problem formulation: an **agent** interacts with an **environment** by selecting **actions**, receiving **rewards**, and observing **states**. The goal is to learn a **policy** — a mapping from states to actions — that maximizes cumulative reward over time.

**Fundamental RL Loop Diagram**

```mermaid
graph LR
    A["Agent"] -->|"Action a_t"| E["Environment"]
    E -->|"State s_{t+1}"| A
    E -->|"Reward r_{t+1}"| A
```

Sources: [README.md:120-163]()

---

## Concept Reference Table

The table below summarizes all key concepts, their category, and where they appear in the repository.

| Concept | Category | On/Off-Policy | README.md Lines |
|---|---|---|---|
| Markov Decision Process | Framework | — | 74–77, 122–123 |
| Dynamic Programming | Model-Based | — | 126–128 |
| Monte Carlo | Model-Free | Both | 129–131 |
| Temporal-Difference Learning | Model-Free | Both | 132–133 |
| Q-Learning | Model-Free | Off-policy | 133–134 |
| Sarsa | Model-Free | On-policy | 135–138 |
| Policy Gradient / Policy Search | Model-Free | On-policy | 143–152 |
| Function Approximation | Technique | — | 140–142 |
| Hierarchical RL | Framework | — | 153–155 |
| Deep Reinforcement Learning | Framework | Both | 156–163 |
| Credit Assignment Problem | Problem | — | 122 |

Sources: [README.md:120-163]()

---

## Algorithm Taxonomy Diagram

**RL Method Taxonomy with README.md Section Anchors**

```mermaid
graph TD
    MDP["Markov Decision Process\n(mathematical foundation)"]
    MDP --> MB["Model-Based"]
    MDP --> MF["Model-Free"]

    MB --> DP["Dynamic Programming\nREADME.md L126-128"]

    MF --> MC["Monte Carlo\nREADME.md L129-131"]
    MF --> TD["Temporal-Difference\nREADME.md L132-133"]
    MF --> PG["Policy Gradient\nREADME.md L143-152"]

    TD --> QL["Q-Learning (off-policy)\nREADME.md L133-134"]
    TD --> SR["Sarsa (on-policy)\nREADME.md L135-138"]

    PG --> FA["Function Approximation\nREADME.md L140-142"]
    QL --> FA

    FA --> DRL["Deep Reinforcement Learning\nREADME.md L156-163"]
    DRL --> HRL["Hierarchical RL\nREADME.md L153-155"]
```

Sources: [README.md:120-163]()

---

## Concept Definitions

### Markov Decision Process (MDP)

An MDP is the mathematical framework underlying almost all RL algorithms. It is defined by a 5-tuple:

| Symbol | Name | Description |
|---|---|---|
| `S` | State space | Set of all possible states |
| `A` | Action space | Set of all possible actions |
| `P(s'|s,a)` | Transition function | Probability of reaching state `s'` from `s` via action `a` |
| `R(s,a)` | Reward function | Expected reward for taking action `a` in state `s` |
| `γ` | Discount factor | Weighting of future rewards (0 to 1) |

The **Markov property** states that the next state depends only on the current state and action, not on history.

**Key resource in README.md:** Csaba Szepesvari's *Algorithms for Reinforcement Learning* [README.md:101]() and UC Berkeley CS188 Lectures 8–9 [README.md:74–77]() cover MDPs directly. The `Reinforcement Learning in R` code entry [README.md:46]() implements MDP and Value Iteration explicitly.

---

### Credit Assignment Problem

The **credit assignment problem** is the challenge of determining which past actions are responsible for a currently observed reward. Because rewards may be delayed many steps after the actions that caused them, attributing credit correctly is non-trivial.

**First discussed** in: Marvin Minsky, *Steps toward Artificial Intelligence* (1961) [README.md:122]().

This problem motivates the design of TD learning, Monte Carlo methods, and policy gradient algorithms — each offering different tradeoffs in how they propagate reward signals backward through time.

---

### Dynamic Programming (DP)

Dynamic Programming solves MDPs when the model (transition function and reward function) is **known**. It uses the **Bellman equations** to iteratively compute value functions.

Two primary algorithms:
- **Policy Evaluation**: computes the value function for a fixed policy.
- **Policy Iteration / Value Iteration**: alternates between evaluation and improvement until convergence.

**Key resource in README.md:** Watkins, *Learning from Delayed Rewards*, Ph.D. Thesis, Cambridge, 1989 [README.md:127–128](). The Mutual Information lecture series includes a dedicated episode on Bellman Equations and Dynamic Programming [README.md:94]().

DP is a **model-based** method and is typically used as a theoretical baseline. Practical RL methods (MC, TD) extend DP ideas to settings where the model is unknown.

---

### Monte Carlo Methods

Monte Carlo (MC) methods learn from **complete episodes** of experience. They do not require a model of the environment and estimate value functions by averaging observed returns.

Key property: updates occur only at the **end of an episode**, making MC unsuitable for continuing (non-episodic) tasks.

**Variants:**
- **Every-visit MC**: averages return over every time the state is visited.
- **First-visit MC**: averages return only from the first visit per episode.
- **Off-policy MC**: learns about one policy while following another using importance sampling.

**Key resource in README.md:** Barto & Duff, *Monte Carlo Inversion and Reinforcement Learning*, NIPS 1994 [README.md:129](). Singh & Sutton, *Reinforcement Learning with Replacing Eligibility Traces*, 1996 [README.md:130]().

---

### Temporal-Difference (TD) Learning

TD learning combines the model-free sampling of Monte Carlo with the **bootstrapping** of Dynamic Programming. Rather than waiting for a complete episode, TD updates value estimates using the **TD error**:

```
δ_t = r_{t+1} + γ * V(s_{t+1}) - V(s_t)
```

Updates occur at **every time step**, making TD applicable to both episodic and continuing tasks.

**Key resource in README.md:** Sutton, *Learning to predict by the methods of temporal differences*, Machine Learning 1988 [README.md:132](). Ian Witten's 1977 paper is identified as the earliest publication on the TD rule [README.md:123]().

TD is the foundation for both Q-Learning and Sarsa.

---

### Q-Learning

Q-Learning is an **off-policy** TD algorithm that learns the **action-value function** `Q(s, a)` — the expected return of taking action `a` in state `s` and then following the optimal policy.

The update rule is:

```
Q(s,a) ← Q(s,a) + α [r + γ * max_a' Q(s',a') - Q(s,a)]
```

The `max` over `a'` makes this **off-policy**: the algorithm learns the optimal Q-values regardless of which policy is used to collect data.

**Key resource in README.md:** Watkins, *Learning from Delayed Rewards*, Cambridge 1989 [README.md:134](). The `Q-learning Controller` simulation code [README.md:42]() and `PIQLE` platform [README.md:54]() implement Q-learning directly.

**Deep Q-Network (DQN)** applies Q-learning with a neural network as the function approximator — see [Deep Reinforcement Learning](#deep-reinforcement-learning) below.

---

### Sarsa

Sarsa is an **on-policy** TD algorithm. Like Q-learning, it learns `Q(s, a)`, but uses the **actual next action taken** rather than the greedy maximum:

```
Q(s,a) ← Q(s,a) + α [r + γ * Q(s',a') - Q(s,a)]
```

The name comes from the tuple `(s, a, r, s', a')` used in the update. Because it uses `a'` (the action actually taken under the current policy), Sarsa evaluates the policy being followed rather than the optimal policy.

**Key resources in README.md:** Rummery & Niranjan, *On-line Q-learning using connectionist systems*, 1994 [README.md:136](). Sutton, *Generalization in Reinforcement Learning: Successful examples using sparse coding*, NIPS 1996 [README.md:137](). The UNSW tutorial [README.md:244]() covers Q-Learning and SARSA side-by-side.

---

### Policy Gradient / Policy Search

Policy Gradient methods directly parameterize and optimize the **policy** `π(a|s; θ)` rather than learning a value function. The policy parameters `θ` are updated by gradient ascent on expected return:

```
θ ← θ + α * ∇_θ J(θ)
```

**Variants covered in README.md:**

| Algorithm | Reference | README.md Line |
|---|---|---|
| REINFORCE / Policy Gradient with FA | Sutton et al., NIPS 1999 | [README.md:144]() |
| Natural Actor-Critic | Peters et al., ECML 2005 | [README.md:145]() |
| Policy Search for Motor Primitives | Kober & Peters, NIPS 2009 | [README.md:146]() |
| Relative Entropy Policy Search | Peters et al., AAAI 2010 | [README.md:147]() |
| PI²-CMA | Stulp & Sigaud, ICML 2012 | [README.md:148]() |
| PILCO (model-based policy search) | Deisenroth & Rasmussen, ICML 2011 | [README.md:150]() |

A dedicated MATLAB toolbox for policy gradient methods is listed at [README.md:53]().

---

### Function Approximation

In large or continuous state spaces, it is infeasible to store exact value estimates for every state. **Function approximation** replaces the lookup table with a parameterized function (e.g., linear model, neural network) that generalizes across states.

**Linear methods (LSTD/LSPI):**
- Bradtke & Barto, *Linear Least-Squares Algorithms for Temporal Difference Learning*, 1996 [README.md:141]()
- Lagoudakis & Parr, *Model-Free Least Squares Policy Iteration*, NIPS 2001 [README.md:142]()

**Neural network function approximation** leads directly to Deep RL — see below.

The `RLPy Framework` [README.md:50]() is specifically described as a "Value-Function-Based Reinforcement Learning Framework."

---

### Hierarchical Reinforcement Learning (HRL)

HRL decomposes complex tasks into **sub-tasks** organized in a hierarchy. A high-level policy selects **options** (temporally extended actions), and low-level policies execute those options. This enables:
- Reuse of learned sub-policies across tasks.
- More tractable exploration in large state spaces.
- Transfer of skills between environments.

**Key resources in README.md:**

| Paper | Reference | README.md Line |
|---|---|---|
| Options framework (Semi-MDPs) | Sutton, Precup & Singh, AI 1999 | [README.md:154]() |
| Building Portable Options | Konidaris & Barto, IJCAI 2007 | [README.md:155]() |

---

### Deep Reinforcement Learning (Deep RL)

Deep RL combines **deep neural networks** as function approximators with RL algorithms. The key innovation is using convolutional or fully-connected networks to approximate `Q(s,a)` or `π(a|s)` directly from raw inputs (e.g., pixels).

**Relationship to other concepts:**

**Deep RL Architecture Diagram**

```mermaid
graph LR
    INPUT["Raw Input\n(pixels, sensor data)"] --> NN["Deep Neural Network\n(CNN, MLP, RNN)"]
    NN --> VF["Value Function\nQ(s,a) or V(s)"]
    NN --> POL["Policy\npi(a|s; theta)"]
    VF -->|"Q-Learning update"| DQN["DQN family\nREADME.md L157-162"]
    POL -->|"Policy gradient update"| A3C["A3C / Actor-Critic\nREADME.md L162"]
```

**Key papers in README.md:**

| Algorithm | Paper | README.md Line |
|---|---|---|
| DQN | Mnih et al., Nature 2015 | [README.md:157]() |
| Deep MC Tree Search | Guo et al., NIPS 2014 | [README.md:158]() |
| End-to-end visuomotor | Levine et al., ArXiv 2015 | [README.md:159]() |
| Prioritized Experience Replay | Schaul et al., ArXiv 2015 | [README.md:160]() |
| Double DQN | van Hasselt et al., ArXiv 2015 | [README.md:161]() |
| A3C | Mnih et al., ArXiv 2016 | [README.md:162]() |

**Code libraries implementing Deep RL** (see [Libraries and Implementations](#4.1)):

| Library | Framework | README.md Line |
|---|---|---|
| `OpenAI Baselines` | TensorFlow | [README.md:60]() |
| `PyTorch Deep RL` | PyTorch | [README.md:61]() |
| `ChainerRL` | Chainer | [README.md:62]() |
| `AgentNet` | Theano+Lasagne | [README.md:58]() |
| `Jumanji` | JAX | [README.md:65]() |

---

## Concept Relationship Summary

**RL Concepts to README.md Paper/Code Entries**

```mermaid
graph TD
    subgraph "README.md: Papers / Thesis section"
        P1["Minsky 1961\nL122"]
        P2["Witten 1977\nL123"]
        P3["Watkins 1989\nL127,134"]
        P4["Sutton 1988\nL132"]
        P5["Rummery 1994\nL136"]
        P6["Sutton et al. 1999\nL144,154"]
        P7["Mnih et al. 2015\nL157"]
        P8["Bradtke 1996\nL141"]
    end

    subgraph "README.md: Codes section"
        C1["PIQLE L54\nQ-Learning platform"]
        C2["RLPy L50\nValue-Function framework"]
        C3["OpenAI Baselines L60"]
        C4["PyTorch Deep RL L61"]
        C5["Q-learning Controller L42"]
    end

    P1 -->|"identifies"| CAP["Credit Assignment Problem"]
    P2 -->|"introduces"| TD["Temporal-Difference Learning"]
    P4 -->|"formalizes"| TD
    P3 -->|"introduces"| DP["Dynamic Programming"]
    P3 -->|"introduces"| QL["Q-Learning"]
    P5 -->|"introduces"| SR["Sarsa"]
    P6 -->|"introduces"| PG["Policy Gradient"]
    P6 -->|"introduces"| HRL["Hierarchical RL"]
    P8 -->|"introduces"| FA["Function Approximation\n(LSTD)"]
    P7 -->|"introduces"| DRL["Deep RL (DQN)"]

    QL --> C1
    FA --> C2
    DRL --> C3
    DRL --> C4
    QL --> C5
```

Sources: [README.md:120-163](), [README.md:32-65]()

---

## On-Policy vs. Off-Policy

A key distinction across TD algorithms:

| Property | On-Policy | Off-Policy |
|---|---|---|
| Definition | Learns value of the policy being followed | Learns value of a different (often optimal) policy |
| Example algorithms | Sarsa | Q-Learning |
| Advantage | More stable convergence | Can reuse experience from other policies |
| Risk | Learns suboptimal exploratory policy | May diverge with function approximation |

Both families appear in the `awesome-rl` paper list [README.md:133-138]() and are implemented in libraries such as `OpenAI Baselines` [README.md:60]() and `RLPy` [README.md:50]().

---

## Further Reading

The glossary terms above correspond directly to subsections of the Papers/Thesis section in `README.md` [README.md:120-163](). For lecture-based introductions to these concepts, see [Lectures and Courses](#2.1). For book-length treatments, see [Books](#2.2). For survey papers that cover multiple concepts together, see [Survey Papers](#2.3).