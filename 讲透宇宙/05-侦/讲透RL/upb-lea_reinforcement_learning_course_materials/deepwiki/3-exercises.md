<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/reinforcement_learning_course_materials · page 3 Exercises · fetched 2026-12-07 -->

# Exercises

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [exercises/README.md](exercises/README.md)
- [exercises/solutions/ex12/DDPG_and_PPO.ipynb](exercises/solutions/ex12/DDPG_and_PPO.ipynb)
- [exercises/solutions/ex12/rocket_env.py](exercises/solutions/ex12/rocket_env.py)
- [exercises/templates/ex01/02_jupyter.ipynb](exercises/templates/ex01/02_jupyter.ipynb)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)
- [requirements.txt](requirements.txt)

</details>



This page describes the structure, format, and content of the 12 practical exercises in the reinforcement learning course. It covers the directory layout, the template/solution scheme, the Jupyter notebook format, and the overall progression of algorithms and environments across the exercise sequence.

For information on the lecture slides that accompany these exercises, see [Lecture Materials](#2). For setup and dependency installation, see [Getting Started](#1.2).

---

## Overview

The exercises form the practical component of a 14-week university course on reinforcement learning. Each exercise corresponds to a lecture of the same number, allowing students to implement and evaluate the theoretical concepts covered in lecture. Exercises are implemented as Jupyter notebooks in Python 3.12 and are designed to be completed sequentially, as later exercises build on skills and concepts introduced earlier.

The 12 exercises span three broad phases:

| Phase | Exercises | Theme |
|---|---|---|
| Tabular methods | 01–07 | Python basics, finite MDPs, tabular RL algorithms |
| Supervised learning bridge | 08 | Feature engineering and neural networks for regression/classification |
| Function approximation & deep RL | 09–12 | Semi-gradient TD, policy gradients, DDPG, PPO |

Sources: [paper/paper.md:89-132](), [README.md:74-127](), [exercises/README.md:1-49]()

---

## Directory Structure

All exercises live under the `exercises/` directory, organized into two parallel subtrees:

```
exercises/
├── templates/
│   ├── ex01/
│   ├── ex02/
│   ├── ...
│   └── ex12/
└── solutions/
    ├── ex01/
    ├── ex02/
    ├── ...
    └── ex12/
```

- **`templates/`** — Notebooks with task descriptions, scaffolding code, and blank solution cells for students to fill in.
- **`solutions/`** — Complete notebooks with reference implementations.

Each `exXX/` folder typically contains one or more `.ipynb` files plus any supporting Python modules and data files required by that exercise (e.g., custom environment definitions, datasets).

Sources: [README.md:82-127](), [exercises/README.md:1-49]()

---

## Notebook Format

Exercises use the Jupyter Notebook format (`.ipynb`). Template notebooks follow a consistent structure:

- **Markdown cells** — Task description, algorithm background, and hints.
- **Pre-filled code cells** — Supporting infrastructure (environment wrappers, plotting utilities, class skeletons) that students are not required to modify.
- **Solution cells** — Blank or stub cells marked with `### BEGIN SOLUTION` / `### END SOLUTION` delimiters, which students fill in. For example, in [exercises/solutions/ex12/DDPG_and_PPO.ipynb:426-430]() the solution cells contain the DDPG actor, critic, and replay buffer initialization.

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:1-100](), [exercises/README.md:1-49]()

---

## Exercise-to-Lecture Mapping

Each exercise number aligns with the corresponding lecture topic. Exercises and lectures with the same number cover the same algorithm family, but some later lectures (12 and 13) are combined into a single exercise (12).

| Exercise | Lecture | Topic | Primary Environment |
|---|---|---|---|
| 01 | 01 | Python for Scientific Computing | — |
| 02 | 02 | Markov Chains and Decision Problems | Custom analytical |
| 03 | 03 | Dynamic Programming | Beer-bachelor scenario |
| 04 | 04 | Monte Carlo Methods | Custom `RaceTrackEnv` |
| 05 | 05 | Temporal-Difference Learning | Custom `RaceTrackEnv` |
| 06 | 06 | Multi-Step Bootstrapping | `Pendulum-v1` (discretized) |
| 07 | 07 | Planning and Learning (Dyna) | Inverted pendulum |
| 08 | 08 | Supervised Learning | Electric drive dataset |
| 09 | 09 | Function Approximation Prediction | `MountainCar-v0` |
| 10 | 10 | Function Approximation Control | `MountainCar-v0` |
| 11 | 11 | Policy Gradient Methods | `LunarLander-v3` |
| 12 | 12/13 | DDPG and PPO | `GoddardEnv` (custom) |

Sources: [paper/paper.md:95-131](), [README.md:80-127]()

---

## Environment Progression

The diagram below shows how the RL environment changes across exercises, tracking the shift from discrete tabular settings to continuous deep RL environments.

**Exercise Environment Progression**

```mermaid
flowchart LR
    ex01["ex01\nNo environment\n(Python basics)"]
    ex02["ex02\nCustom MDP\n(analytical)"]
    ex03["ex03\nBeer-bachelor\n(analytical DP)"]
    ex04["ex04\nRaceTrackEnv\n(Monte Carlo)"]
    ex05["ex05\nRaceTrackEnv\n(TD Learning)"]
    ex06["ex06\nPendulum-v1\n(discretized)"]
    ex07["ex07\nInverted pendulum\n(Dyna-Q)"]
    ex08["ex08\nElectric drive\n(supervised learning)"]
    ex09["ex09\nMountainCar-v0\n(prediction only)"]
    ex10["ex10\nMountainCar-v0\n(semi-gradient Sarsa)"]
    ex11["ex11\nLunarLander-v3\n(REINFORCE / AC)"]
    ex12["ex12\nGoddardEnv\n(DDPG / PPO)"]

    ex01 --> ex02 --> ex03
    ex03 --> ex04 --> ex05
    ex05 --> ex06 --> ex07
    ex07 --> ex08
    ex08 --> ex09 --> ex10
    ex10 --> ex11 --> ex12
```

Sources: [paper/paper.md:115-131](), [README.md:80-127]()

---

## Algorithm Progression

The diagram below maps exercises to their algorithm families and the key code/class entities introduced in each.

**Key Code Entities per Exercise**

```mermaid
flowchart TD
    subgraph "Tabular Phase"
        A["ex01\n(numpy, scipy, pandas, matplotlib)"]
        B["ex02\nBellman equation\n(matrix inversion)"]
        C["ex03\nPolicy iteration\nValue iteration"]
        D["ex04\nRaceTrackEnv\ngather_experience / learn"]
        E["ex05\nTD0, Sarsa\ninteract / learn / policy"]
        F["ex06\nn-step Sarsa\nSarsa-lambda, Q-sigma"]
        G["ex07\nDyna-Q\nlearn_planning_from_experience"]
    end

    subgraph "Supervised Learning Bridge"
        H["ex08\nNeural network regression\n(PyTorch, scikit-learn)"]
    end

    subgraph "Function Approximation Phase"
        I["ex09\nSemi-gradient TD0\nRBF features, MountainCar-v0"]
        J["ex10\nSemi-gradient Sarsa\nANN (PyTorch), featurize / learn"]
        K["ex11\nREINFORCE\nActor-Critic\nPolicyNetwork, RBFSampler\nLunarLander-v3"]
        L["ex12\nDDPG_agent\nActor, Critic, ReplayBuffer\nStochActor, RolloutBuffer\nGoddardEnv"]
    end

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L
```

Sources: [paper/paper.md:115-131](), [exercises/solutions/ex12/DDPG_and_PPO.ipynb:287-575](), [exercises/solutions/ex12/rocket_env.py:99-135]()

---

## Key Supporting Files

Several exercises include supporting Python modules that are imported directly by the notebooks:

| File | Exercise | Purpose |
|---|---|---|
| `exercises/solutions/ex12/rocket_env.py` | ex12 | Defines `GoddardEnv`, the Goddard rocket gymnasium environment |
| `exercises/solutions/ex12/DDPG_and_PPO.ipynb` | ex12 | Main notebook implementing `DDPG_agent`, `Actor`, `Critic`, `ReplayBuffer` |

The `GoddardEnv` class in [exercises/solutions/ex12/rocket_env.py:99-135]() subclasses `gym.Env` and implements the Goddard rocket optimal control problem. The `DDPG_agent` class in [exercises/solutions/ex12/DDPG_and_PPO.ipynb:402-574]() encapsulates the actor, critic, target networks, and `ReplayBuffer`, and exposes `learn`, `policy`, `critic_loss`, and `actor_loss` methods.

Sources: [exercises/solutions/ex12/rocket_env.py:1-10](), [exercises/solutions/ex12/DDPG_and_PPO.ipynb:287-400]()

---

## Python Dependencies

All exercises use Python 3.12 with pinned package versions specified in [requirements.txt:1-14]().

| Package | Role in exercises |
|---|---|
| `numpy` | Array operations throughout all exercises |
| `matplotlib`, `seaborn` | Plotting and visualization |
| `scipy` | Scientific computing (ex01, ex02) |
| `pandas`, `openpyxl` | Data loading and analysis (ex08) |
| `gymnasium` | RL environment API (ex04–ex07, ex09–ex12) |
| `pygame` | Rendering for gymnasium environments |
| `Box2D` | Physics for `LunarLander-v3` (ex11) |
| `scikit-learn` | Feature engineering, cross-validation (ex08–ex11) |
| `torch` | Neural network training (ex08, ex10–ex12) |
| `stable-baselines3` | Reference PPO/DDPG implementations (ex12) |
| `tqdm` | Progress bars during training loops |
| `jupyter` | Notebook execution environment |

For a detailed explanation of inter-library dependencies and version pins, see [Python Dependencies](#4.1).

Sources: [requirements.txt:1-14](), [paper/paper.md:68-68]()

---

## Individual Exercise Summaries

Detailed documentation for each exercise is available on dedicated pages:

- [Exercise 01: Python for Scientific Computing](#3.1)
- [Exercise 02: Markov Chains and Decision Problems](#3.2)
- [Exercise 03: Dynamic Programming](#3.3)
- [Exercise 04: Monte Carlo Methods](#3.4)
- [Exercise 05: Temporal-Difference Learning](#3.5)
- [Exercise 06: Multi-Step Bootstrapping](#3.6)
- [Exercise 07: Planning and Learning with Dyna](#3.7)
- [Exercise 08: Supervised Learning for Electric Drive Prediction](#3.8)
- [Exercise 09: Function Approximation Prediction](#3.9)
- [Exercise 10: Function Approximation Control](#3.10)
- [Exercise 11: Policy Gradient Methods](#3.11)
- [Exercise 12/13: DDPG and PPO](#3.12)

---

