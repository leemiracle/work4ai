<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-diffusion-model-in-rl · page 3 Research Papers · fetched 2026-12-07 -->

# Research Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the paper collection that forms the core of this repository: its entry format, the fields each record contains, and the two orthogonal axes along which papers are indexed. For a conceptual explanation of why diffusion models are applied to RL in the first place, see the [Diffusion Models in Reinforcement Learning](#2) page. For topic-grouped paper listings see [Papers by Research Topic](#3.1); for venue-grouped listings see [Papers by Publication Venue](#3.2).

---

## Scope and Structure

The repository's `Papers` section in [README.md:51-601]() is a flat list of entries, divided into subsections by publication venue and year. The collection spans foundational work from ICML 2022 through active preprints on Arxiv, covering a wide range of applications of diffusion models to reinforcement learning.

Two navigation axes are provided:

| Axis | Description | See |
|---|---|---|
| **By Research Topic** | Papers grouped under themes such as Offline RL, Planning, Robotics, Multi-Agent, Safe RL, etc. | [Section 3.1](#3.1) |
| **By Publication Venue** | Papers grouped under NeurIPS, ICML, ICLR, CVPR, ICRA, and Arxiv, sorted chronologically within each venue. | [Section 3.2](#3.2) |

---

## Paper Entry Format

Every paper record follows the format defined at [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key
  - code
  - experiment environment
```

The following table defines each field and its content conventions.

| Field | Key in README | Description |
|---|---|---|
| **Title + Link** | `[title](paper link)` | Paper title hyperlinked to the paper PDF or abstract page. |
| **Authors** | first indented line | Comma-separated list of all authors. |
| **Publisher** | `publisher` | Conference or venue name and year (e.g., `NeurIPS 2023`). Omitted for Arxiv entries. |
| **Key** | `key` | Comma-separated research topic tags (e.g., `Offline RL, Diffusion Models, Classifier-guided`). |
| **Code** | `code` | Optional link labeled `[official]` or `[unofficial]`. Present only when code is publicly available. |
| **Experiment Environment** | `ExpEnv` | Benchmark or simulator used in experiments (e.g., `D4RL`, `MuJoCo`, `Atari 100k`). |

**Example entry** — [README.md:595-600]():

```
- [Planning with Diffusion for Flexible Behavior Synthesis](https://arxiv.org/abs/2205.09991)
  - Michael Janner, Yilun Du, Joshua B. Tenenbaum, Sergey Levine
  - Publisher: ICML 2022 (long talk)
  - Key: Offline RL, Model-based RL, Trajectory Optimization, Classifier-guided
  - Code: [official](https://github.com/jannerm/diffuser)
  - ExpEnv: MuJoco, D4RL
```

Sources: [README.md:53-61](), [README.md:595-600]()

---

## Anatomy of an Entry

**Diagram: Paper Entry Field Structure**

```mermaid
graph TD
    ENTRY["README.md paper entry"]

    ENTRY --> TITLE["title + paper link\n(required)"]
    ENTRY --> AUTHORS["author list\n(required)"]
    ENTRY --> PUBLISHER["publisher field\n(omitted for Arxiv)"]
    ENTRY --> KEY["key field\ncomma-separated topic tags"]
    ENTRY --> CODE["code field\n[official] or [unofficial]\n(optional)"]
    ENTRY --> EXPENV["ExpEnv field\nbenchmark or simulator name\n(optional)"]

    KEY --> K1["Offline RL"]
    KEY --> K2["Trajectory Optimization"]
    KEY --> K3["Classifier-guided"]
    KEY --> K4["Robotics"]
    KEY --> K5["Multi-agent"]
    KEY --> KMORE["... ~30 distinct tags"]

    EXPENV --> E1["D4RL"]
    EXPENV --> E2["MuJoCo"]
    EXPENV --> E3["Atari 100k"]
    EXPENV --> E4["IsaacGym"]
    EXPENV --> EMORE["... other simulators"]
```

Sources: [README.md:53-61](), [README.md:63-601]()

---

## Collection Overview

The table below summarises the venues and approximate paper counts in the current `README.md`.

| Venue | Years Covered | Approx. Papers |
|---|---|---|
| Arxiv | Ongoing | ~27 |
| NeurIPS | 2022, 2023, 2024, 2025 | ~28 |
| ICML | 2022, 2023, 2024, 2025 | ~12 |
| ICLR | 2023, 2024, 2025 | ~18 |
| CVPR | 2024 | 2 |
| ICRA | 2023 | 1 |

Sources: [README.md:17-34](), [README.md:63-601]()

---

## Dual Indexing Structure

Papers carry both a `publisher` field and a `key` field, enabling two independent traversal strategies.

**Diagram: Dual-Index Structure in README.md**

```mermaid
flowchart LR
    subgraph README_Papers ["README.md — Papers Section"]
        E1["entry: title, publisher, key, code, ExpEnv"]
    end

    E1 -->|"publisher field"| VENUE["Venue Index\n(Section 3.2)"]
    E1 -->|"key field"| TOPIC["Topic Index\n(Section 3.1)"]

    VENUE --> V1["NeurIPS 2022–2025"]
    VENUE --> V2["ICML 2022–2025"]
    VENUE --> V3["ICLR 2023–2025"]
    VENUE --> V4["CVPR 2024"]
    VENUE --> V5["ICRA 2023"]
    VENUE --> V6["Arxiv (rolling)"]

    TOPIC --> T1["Offline RL"]
    TOPIC --> T2["Trajectory Planning"]
    TOPIC --> T3["Model-Based RL / World Models"]
    TOPIC --> T4["Imitation / Behavior Cloning"]
    TOPIC --> T5["Data Synthesis"]
    TOPIC --> T6["Robotics / Manipulation"]
    TOPIC --> T7["Multi-Agent Systems"]
    TOPIC --> T8["Safe RL"]
    TOPIC --> T9["Autonomous Driving"]
    TOPIC --> T10["RLHF / Alignment"]
    TOPIC --> T11["Consistency Policy / Flow Matching"]
```

Sources: [README.md:51-61](), [README.md:17-34]()

---

## Topic Key Taxonomy

The `key` field is the primary mechanism for associating a paper with one or more research themes. The tags are informal free-text strings; the table below maps the most frequently occurring tag clusters to the thematic groups used in [Section 3.1](#3.1).

| Thematic Group | Representative `key` values in README |
|---|---|
| Offline RL | `Offline RL`, `Offline Reinforcement Learning`, `offline RL` |
| Policy Optimization | `Policy Optimization`, `Actor-Critic`, `Score Regularized Policy Optimization` |
| Planning | `Trajectory Optimization`, `Diffusion-Based Planning`, `Hierarchical Planning` |
| Model-Based RL | `Model-Based RL`, `world models`, `World Modeling` |
| Imitation / BC | `Imitation Learning`, `Behavior Cloning`, `visual imitation learning` |
| Data Synthesis | `Data Synthesizer`, `Data Augmentation`, `data augmentation pipeline` |
| Robotics | `Robotics`, `Robot Manipulation`, `Dexterous Grasping` |
| Multi-Agent | `Multi-agent`, `Multi-Agent Reinforcement Learning (MARL)` |
| Safe RL | `Safe Reinforcement Learning`, `Constrained RL`, `Safe offline RL` |
| Goal-Conditioned | `Goal-Conditioned RL`, `Goal-Conditioned Imitation Learning` |
| Language Control | `language`, `Language Control`, `Text-Conditioned Diffusion` |
| Autonomous Driving | `autonomous driving`, `Traffic Simulation` |
| RLHF / Alignment | `RLHF`, `Alignment`, `Preference aligning` |
| Guidance Mechanisms | `Classifier-guided`, `Classifier-free`, `Reward-Conditioned` |
| Emerging | `Consistency policy`, `Flow Matching`, `Inverse RL` |

Sources: [README.md:63-601]()

---

## Experiment Environments

The `ExpEnv` field identifies the simulators and benchmarks used. The most commonly referenced environments appear across many papers and serve as de-facto standard evaluation settings in this research area.

**Diagram: Common ExpEnv Values and Associated Venues/Topics**

```mermaid
graph LR
    subgraph Benchmarks ["Common ExpEnv Values"]
        D4RL["D4RL"]
        MUJOCO["MuJoCo / Gym MuJoCo"]
        ATARI["Atari 100k"]
        ROBOMIMIC["Robomimic"]
        ISAAC["IsaacGym / IsaacLab"]
        NUSCENES["nuScenes / nuPlan"]
        SMAC["SMAC"]
        CALVIN["CALVIN"]
        DSRL["DSRL"]
    end

    D4RL -->|"used by"| OFFLINE_RL["Offline RL papers"]
    MUJOCO -->|"used by"| CONT_CTRL["Continuous Control papers"]
    ATARI -->|"used by"| WORLDMODEL["World Model papers"]
    ROBOMIMIC -->|"used by"| ROBOT["Robotics / Manipulation papers"]
    ISAAC -->|"used by"| DEXT["Dexterous Grasping / On-Policy papers"]
    NUSCENES -->|"used by"| DRIVING["Autonomous Driving papers"]
    SMAC -->|"used by"| MARL["Multi-Agent papers"]
    CALVIN -->|"used by"| LANG["Language-Conditioned papers"]
    DSRL -->|"used by"| SAFE["Safe RL papers"]
```

Sources: [README.md:63-601]()

---

## Sub-pages

| Page | Contents |
|---|---|
| [Papers by Research Topic](#3.1) | All papers grouped and described by primary research theme, covering the full topic taxonomy. |
| [Papers by Publication Venue](#3.2) | All papers indexed by conference/preprint venue and year. |

---

