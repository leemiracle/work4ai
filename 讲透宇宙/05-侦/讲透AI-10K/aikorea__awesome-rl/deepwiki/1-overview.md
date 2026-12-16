<!-- source: DeepWiki mcp.deepwiki.com · repo aikorea/awesome-rl · page 1 Overview · fetched 2026-11-19 -->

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

