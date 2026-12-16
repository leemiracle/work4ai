<!-- source: DeepWiki mcp.deepwiki.com · repo aikorea/awesome-rl · page 3 Application Domains · fetched 2026-11-19 -->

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

