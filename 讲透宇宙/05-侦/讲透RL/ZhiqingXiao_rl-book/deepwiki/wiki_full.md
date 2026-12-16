# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/README.md](en2024/README.md)
- [en2024/algo.md](en2024/algo.md)
- [en2024/cover.jpg](en2024/cover.jpg)
- [en2024/figure.md](en2024/figure.md)
- [en2024/iref.md](en2024/iref.md)
- [en2024/setup/setupmac.md](en2024/setup/setupmac.md)
- [en2024/setup/setupwin.md](en2024/setup/setupwin.md)
- [en2024/table.md](en2024/table.md)
- [zh2023/README.md](zh2023/README.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This wiki documents the code companion repository for *Reinforcement Learning: Theory and Python Implementation* by Zhiqing Xiao. The repository contains Jupyter Notebook implementations of reinforcement learning algorithms organized by book edition, one per chapter. It does not contain the book text itself.

For details on setting up the environment, see [Getting Started](#2). For the algorithm implementations specifically, see [Algorithm Implementations](#3). For reference materials (notation, abbreviations, Gym API), see [Reference Materials](#4).

---

## Purpose

The repository provides:

- **Runnable code** for every RL algorithm discussed in the textbook, implemented in Python 3 with Gym 0.26.
- **Dual framework support** for deep RL algorithms: each is implemented independently in both TensorFlow 2 and PyTorch 1/2.
- **No GPU requirement**: all notebooks are designed to run on a standard laptop CPU.
- **Cross-platform compatibility**: Windows, Linux, and macOS are all supported.
- **Static HTML exports** alongside each `.ipynb` file so code and outputs can be browsed without running Jupyter.

Sources: [README.md:14-18](), [en2024/README.md:17-23]()

---

## Book Editions

The repository contains one top-level directory per book edition. Each directory is self-contained with its own code, setup guides, and errata.

| Folder | Edition | Year | Framework Support | Notes |
|--------|---------|------|-------------------|-------|
| `zh2019/` | Chinese 2019 | 2019 | TensorFlow 2 only | First edition; TF2-only implementations |
| `en2022/` | English 2022 | 2022 | TensorFlow 2 only | First English edition |
| `en2023/` | English 2023 | 2023 | TensorFlow 2 only | Revised English edition |
| `zh2023/` | Chinese 2023 | 2023 | TensorFlow 2 + PyTorch 1/2 | First dual-framework Chinese edition |
| `en2024/` | English 2024 | 2024 | TensorFlow 2 + PyTorch 1/2 | Current English edition; covers PPO, RLHF, IRL, PbRL |

The `en2024/` and `zh2023/` editions share the same code base and reference the same HTML-rendered notebook outputs. For per-edition directory structure details, see [Repository Structure](#1.2).

Sources: [README.md:6-9](), [en2024/README.md:1-6](), [zh2023/README.md:1-4]()

---

## Technology Stack

**Edition-Level Directory Structure (en2024 as reference)**

```mermaid
graph TD
    en2024["en2024/"]
    en2024 --> README["README.md"]
    en2024 --> code_dir["code/\n(.ipynb + .html pairs)"]
    en2024 --> setup_dir["setup/\nsetupwin.md\nsetupmac.md"]
    en2024 --> ref_docs["Reference Docs\nnotation.md\nabbreviation.md\ngym.md\nalgo.md\nfigure.md\ntable.md"]
    en2024 --> errata_file["errata.md"]

    code_dir --> closedform["*_ClosedForm.ipynb\nEnvironment analysis\n+ closed-form policy"]
    code_dir --> agent_nb["*_Agent.ipynb\nAlgorithm implementation"]
    code_dir --> tf_nb["*_tf.ipynb\nTensorFlow 2 variant"]
    code_dir --> torch_nb["*_torch.ipynb\nPyTorch 1/2 variant"]
```

Sources: [en2024/README.md:44-96](), [zh2023/README.md:19-42]()

**Core dependencies** used across all editions:

| Component | Version | Role |
|-----------|---------|------|
| Python | 3 (recommended 3.10) | Runtime |
| Gym | 0.26 | Environment library (`gym.Env`, `gym.Space`, `gym.Wrapper`) |
| TensorFlow | 2.x | Deep RL (optional; CPU version sufficient) |
| PyTorch | 1.x / 2.x | Deep RL (optional; CPU version sufficient) |
| NumPy / SciPy / SymPy | Latest | Numerical computation |
| Jupyter Notebook | Latest | Code execution environment |
| Anaconda | Latest | Environment management |

> **Note**: Code **cannot** be run from IDEs such as VS Code or PyCharm — it relies on Jupyter-specific APIs such as `display()`.

Sources: [en2024/README.md:17-23](), [en2024/setup/setupwin.md:24-28](), [en2024/setup/setupmac.md:24-28]()

---

## Chapter-by-Chapter Algorithm Coverage

Each chapter targets a specific Gym environment and implements one or more algorithms in that environment. Chapters 2–5 use tabular methods; chapters 6–12 use function approximation and deep networks; chapters 13–16 cover advanced and specialized topics.

**Algorithm-to-Environment Mapping**

```mermaid
graph LR
    subgraph "Tabular Methods"
        CH2["Ch 2\nCliffWalking-v0"] --> BELLMAN["Bellman\n(ClosedForm + demo)"]
        CH3["Ch 3\nFrozenLake-v1"] --> DP["DP\n(Policy/Value Iteration)"]
        CH4["Ch 4\nBlackjack-v1"] --> MC["MC\n(on/off-policy)"]
        CH5["Ch 5\nTaxi-v3"] --> TD["SARSA, ExpSARSA\nQLearning, DoubleQL\nSARSA-lambda"]
    end

    subgraph "Function Approximation"
        CH6["Ch 6\nMountainCar-v0"] --> FA["SARSA, SARSA-lambda\nDQN, DoubleDQN, DuelDQN\n(_tf / _torch)"]
    end

    subgraph "Policy Gradient"
        CH7["Ch 7\nCartPole-v0"] --> PG["VPG, VPGwBaseline\nOffPolicyVPG\nOffPolicyVPGwBaseline\n(_tf / _torch)"]
        CH8["Ch 8\nAcrobot-v1"] --> AC["QAC, AdvantageAC\nEligibilityTraceAC\nPPO, NPG, TRPO, OffPAC\n(_tf / _torch)"]
        CH9["Ch 9\nPendulum-v1"] --> DPG["DDPG, TD3\n(_tf / _torch)"]
        CH10["Ch 10\nLunarLander-v2"] --> MAXENT["SQL, SACwoA, SACwA\n(_tf / _torch)"]
    end

    subgraph "Advanced"
        CH11["Ch 11\nBipedalWalker-v3"] --> GF["ES, ARS"]
        CH12["Ch 12\nPongNoFrameskip-v4"] --> DIST["CategoricalDQN\nQR-DQN, IQN\n(_tf / _torch)"]
        CH13["Ch 13\nBernoulliMAB-v0\nGaussianMAB-v0"] --> UCB["UCB"]
        CH14["Ch 14\nTicTacToe-v0"] --> AZ["AlphaZero\n(_tf / _torch)"]
        CH15["Ch 15\nTiger-v0"] --> VI["Value Iteration\n(POMDP)"]
        CH16["Ch 16\nHumanoidBulletEnv-v0"] --> IL["BehaviorClone, GAIL\n(_tf / _torch)"]
    end
```

Sources: [README.md:31-49](), [en2024/README.md:62-81]()

**Full algorithm table** (from `en2024/` and `zh2023/`):

| Ch | Environment | ClosedForm Notebook | Agent Notebooks |
|----|-------------|---------------------|-----------------|
| 2 | `CliffWalking-v0` | `CliffWalking-v0_ClosedForm` | `CliffWalking-v0_Bellman_demo` |
| 3 | `FrozenLake-v1` | `FrozenLake-v1_ClosedForm` | `FrozenLake-v1_DP_demo` |
| 4 | `Blackjack-v1` | `Blackjack-v1_ClosedForm` | `Blackjack-v1_MonteCarlo_demo` |
| 5 | `Taxi-v3` | `Taxi-v3_ClosedForm` | `Taxi-v3_SARSA_demo`, `Taxi-v3_ExpectedSARSA`, `Taxi-v3_QLearning`, `Taxi-v3_DoubleQLearning`, `Taxi-v3_SARSALambda` |
| 6 | `MountainCar-v0` | `MountainCar-v0_ClosedForm` | `MountainCar-v0_SARSA`, `MountainCar-v0_SARSAlambda`, `MountainCar-v0_DQN_tf/torch`, `MountainCar-v0_DoubleDQN_tf/torch`, `MountainCar-v0_DuelDQN_tf/torch` |
| 7 | `CartPole-v0` | `CartPole-v0_ClosedForm` | `CartPole-v0_VPG_tf/torch`, `CartPole-v0_VPGwBaseline_tf/torch`, `CartPole-v0_OffPolicyVPG_tf/torch`, `CartPole-v0_OffPolicyVPGwBaseline_tf/torch` |
| 8 | `Acrobot-v1` | `Acrobot-v1_ClosedForm` | `Acrobot-v1_QActorCritic_tf/torch`, `Acrobot-v1_AdvantageActorCritic_tf/torch`, `Acrobot-v1_EligibilityTraceAC_tf/torch`, `Acrobot-v1_PPO_tf/torch`, `Acrobot-v1_NPG_tf/torch`, `Acrobot-v1_TRPO_tf/torch`, `Acrobot-v1_OffPAC_tf/torch` |
| 9 | `Pendulum-v1` | `Pendulum-v1_ClosedForm` | `Pendulum-v1_DDPG_tf/torch`, `Pendulum-v1_TD3_tf/torch` |
| 10 | `LunarLander-v2` / `LunarLanderContinuous-v2` | `LunarLander-v2_ClosedForm` | `LunarLander-v2_SQL_tf/torch`, `LunarLander-v2_SACwoA_tf/torch`, `LunarLander-v2_SACwA_tf/torch`, `LunarLanderContinuous-v2_SACwA_tf/torch` |
| 11 | `BipedalWalker-v3` | `BipedalWalker-v3_ClosedForm` | `BipedalWalker-v3_ES`, `BipedalWalker-v3_ARS` |
| 12 | `PongNoFrameskip-v4` | `PongNoFrameskip-v4_ClosedForm` | `PongNoFrameskip-v4_CategoricalDQN_tf/torch`, `PongNoFrameskip-v4_QRDQN_tf/torch`, `PongNoFrameskip-v4_IQN_tf/torch` |
| 13 | `BernoulliMABEnv-v0` / `GaussianMABEnv` | — | `BernoulliMABEnv-v0_demo`, `GaussianMABEnv_demo` |
| 14 | `TicTacToe-v0` | `TicTacToe-v0_ExhaustiveSearch` | `TicTacToe-v0_AlphaZero_tf/torch` |
| 15 | `Tiger-v0` | `Tiger-v0_ClosedForm` | `Tiger-v0_Plan_demo` |
| 16 | `HumanoidBulletEnv-v0` | `HumanoidBulletEnv-v0_ClosedForm_demo` | `HumanoidBulletEnv-v0_BC_tf/torch`, `HumanoidBulletEnv-v0_GAILPPO_tf/torch` |

Sources: [README.md:31-49](), [en2024/README.md:62-81](), [zh2023/README.md:23-41]()

---

## Notebook File Naming Conventions

**Relationship between notebook types and naming patterns**

```mermaid
graph TD
    subgraph "Per-Chapter Code Files"
        ENV["Environment Notebook\n{EnvName}_ClosedForm.ipynb\n{EnvName}_ClosedForm.html"]
        TABULAR["Tabular Agent\n{EnvName}_{Algorithm}_demo.ipynb\n{EnvName}_{Algorithm}_demo.html"]
        TF["TensorFlow Deep Agent\n{EnvName}_{Algorithm}_tf.ipynb\n{EnvName}_{Algorithm}_tf.html"]
        TORCH["PyTorch Deep Agent\n{EnvName}_{Algorithm}_torch.ipynb\n{EnvName}_{Algorithm}_torch.html"]
    end

    ENV -->|"analyze MDP,\nderive optimal policy"| ENV
    TABULAR -->|"tabular Q-tables,\nno neural networks"| TABULAR
    TF -->|"1-to-1 mapping\nwith _torch variant"| TORCH
```

Key naming rules:
- **`_ClosedForm`** suffix: environment analysis notebook — examines the MDP, derives closed-form or optimal policies analytically.
- **`_demo`** suffix: tabular agent notebook — implements algorithms using Q-tables or similar structures.
- **`_tf` / `_torch`** suffix: deep RL agent — implements the same algorithm in TensorFlow 2 or PyTorch respectively. Both files implement identical algorithms so they can be compared line-by-line.
- Every `.ipynb` file has a matching `.html` file in the same directory with pre-rendered outputs for browser viewing.

Sources: [README.md:29-30](), [en2024/README.md:58-60]()

---

## Installation Scope by Chapter Group

Not all chapters require the full environment. The setup guides are structured in parts to reflect this:

| Install Part | Enables Chapters | Key Packages |
|---|---|---|
| Part 1 (minimum) | 1–5, 13, 15 | Anaconda, `gym[classic_control,toy_text,atari]`, numpy, pandas |
| Part 2 (+TF/PyTorch) | 1–9, 13, 15 | `tensorflow` / `pytorch`, `tensorflow_probability` |
| Part 3.1 (+Box2D) | 1–13, 15 | `gym[box2d]`, SWIG |
| Part 3.2 (+boardgame2) | Ch 14 | `boardgame2` |
| Part 3.3 (+PyBullet) | Ch 16 | `pybullet` (separate conda env recommended) |

> **Warning**: `HumanoidBulletEnv-v0` (Ch 16) does not work with Gym ≥ 0.25 + PyBullet 3.2.4 due to an incompatibility in the `metadata["render_modes"]` key. A separate conda environment is recommended for PyBullet.

For platform-specific step-by-step instructions, see [Windows Setup](#2.1) and [macOS Setup](#2.2).

Sources: [en2024/setup/setupwin.md:7-9](), [en2024/setup/setupmac.md:7-9](), [en2024/README.md:82-85]()

---

# Page: Book Editions

# Book Editions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/README.md](en2024/README.md)
- [en2024/algo.md](en2024/algo.md)
- [en2024/cover.jpg](en2024/cover.jpg)
- [en2024/figure.md](en2024/figure.md)
- [en2024/iref.md](en2024/iref.md)
- [en2024/setup/setupmac.md](en2024/setup/setupmac.md)
- [en2024/setup/setupwin.md](en2024/setup/setupwin.md)
- [en2024/table.md](en2024/table.md)
- [zh2019/README.md](zh2019/README.md)
- [zh2019/notation/zh2019notation.html](zh2019/notation/zh2019notation.html)
- [zh2023/README.md](zh2023/README.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This page describes the distinct editions of *Reinforcement Learning: Theory and Python Implementation* that this repository supports, the folder each edition occupies, and how they differ in scope, framework support, and chapter coverage. For information about the file layout within each edition folder, see [Repository Structure](#1.2). For setup instructions, see [Getting Started](#2).

---

## Edition Summary

The repository root contains one top-level folder per edition. The root [README.md]() serves as a master index linking to all editions.

| Edition | Folder | Language | Publisher | Year | Chapters | Frameworks |
|---|---|---|---|---|---|---|
| Chinese 2019 | `zh2019/` | Chinese | China Machine Press | 2019 | 12 | TensorFlow 2 |
| English 2022 | `en2022/` | English | Springer | 2022 | 15 | TensorFlow 2 |
| English 2023 | `en2023/` | English | Springer | 2023 | 16 | TensorFlow 2 |
| Chinese 2023 | `zh2023/` | Chinese | China Machine Press | 2023 | 16 | TensorFlow 2 + PyTorch 1/2 |
| English 2024 | `en2024/` | English | Springer | 2024 | 16 | TensorFlow 2 + PyTorch 1/2 |

Sources: [README.md:2-9](), [zh2019/README.md:1-3](), [zh2023/README.md:1-3](), [en2024/README.md:1-3]()

---

## Edition Folder Map

**Diagram: Edition Folders and Key Files**

```mermaid
graph TD
    REPO["rl-book repository"]

    REPO --> ZH2019["zh2019/"]
    REPO --> EN2022["en2022/"]
    REPO --> EN2023["en2023/"]
    REPO --> ZH2023["zh2023/"]
    REPO --> EN2024["en2024/"]

    ZH2019 --> ZH2019_README["zh2019/README.md"]
    ZH2019 --> ZH2019_CODE["zh2019/code/\nchapter01_intro/ ... chapter12_drive/"]
    ZH2019 --> ZH2019_ERRATA["zh2019/errata/\n201908.html, 201911.html ..."]
    ZH2019 --> ZH2019_NOTATION["zh2019/notation/\nzh2019notation.html"]

    ZH2023 --> ZH2023_README["zh2023/README.md"]
    ZH2023 --> ZH2023_CODE["zh2023/code/"]
    ZH2023 --> ZH2023_SETUP["zh2023/setup/\nsetupwin.md, setupmac.md"]
    ZH2023 --> ZH2023_REF["zh2023/notation.md\nzh2023/abbreviation.md\nzh2023/gym.md\nzh2023/bibliography.md\nzh2023/errata.md"]

    EN2024 --> EN2024_README["en2024/README.md"]
    EN2024 --> EN2024_CODE["en2024/code/"]
    EN2024 --> EN2024_SETUP["en2024/setup/\nsetupwin.md, setupmac.md"]
    EN2024 --> EN2024_REF["en2024/notation.md\nen2024/abbreviation.md\nen2024/gym.md\nen2024/bibliography.md\nen2024/errata.md\nen2024/algo.md\nen2024/figure.md\nen2024/table.md\nen2024/toc.md\nen2024/iref.md"]
```

Sources: [README.md:6-8](), [zh2019/README.md:13-29](), [zh2023/README.md:9-17](), [en2024/README.md:44-56]()

---

## Framework Support and File Naming

The key structural difference between editions is whether deep RL notebooks are provided in one framework or two. Starting with `zh2023` and `en2024`, every deep RL notebook is provided as a matched pair: one `_tf.ipynb` and one `_torch.ipynb` with identical algorithm logic.

**Diagram: Framework File Naming Convention per Edition**

```mermaid
graph LR
    subgraph "zh2019 (TF2 only)"
        ZH19A["zh2019/code/chapter06_approx/\nMountainCar-v0_tf.ipynb"]
        ZH19B["zh2019/code/chapter09_dpg/\nPendulum-v1_tf.ipynb"]
    end

    subgraph "zh2023 and en2024 (TF2 + PyTorch)"
        PAIR1A["en2024/code/\nMountainCar-v0_DQN_tf.ipynb"]
        PAIR1B["en2024/code/\nMountainCar-v0_DQN_torch.ipynb"]
        PAIR2A["en2024/code/\nAcrobot-v1_PPO_tf.ipynb"]
        PAIR2B["en2024/code/\nAcrobot-v1_PPO_torch.ipynb"]
        PAIR3A["en2024/code/\nLunarLander-v2_SACwA_tf.ipynb"]
        PAIR3B["en2024/code/\nLunarLander-v2_SACwA_torch.ipynb"]
    end
```

Sources: [zh2019/README.md:22-28](), [README.md:37-42](), [en2024/README.md:62-80]()

---

## Edition Details

### `zh2019/` — Chinese Edition 2019

The first edition in the repository. Described as the first RL tutorial book worldwide to ship with TensorFlow 2 code. It covers 12 chapters: chapters 1–9 use the minimum Gym installation and run without a GPU, while chapters 10–12 are case studies (video game, board game, autonomous driving) that require a full Gym installation and a GPU.

- **Framework:** TensorFlow 2 only
- **Code subdirectory structure:** `zh2019/code/chapter01_intro/` through `zh2019/code/chapter12_drive/`
- **Errata:** Per-printing HTML files in `zh2019/errata/` (e.g., `201908.html`, `201911.html`, `202110.html`)
- **Notation reference:** `zh2019/notation/zh2019notation.html`

Sources: [zh2019/README.md:1-116]()

---

### `en2022/` and `en2023/` — Intermediate English Editions

These folders exist in the repository as earlier English-language releases. The root [README.md]() does not feature them prominently; the canonical English edition is `en2024/`. Their internal structure mirrors the more recent editions but with narrower framework and reference document coverage.

---

### `zh2023/` — Chinese Edition 2023

Expanded from 12 to 16 chapters. Adds chapters covering Maximum-Entropy RL, gradient-free methods (ES, ARS), distributional RL (CategoricalDQN, QR-DQN, IQN), regret minimization (UCB), tree search (AlphaZero), and imitation learning / RLHF (BehaviorClone, GAIL). Introduced the dual TensorFlow / PyTorch code model for all deep RL notebooks. All code runs on a CPU-only laptop.

Key support files:

| File | Purpose |
|---|---|
| `zh2023/setup/setupwin.md` | Windows setup guide (Anaconda-based) |
| `zh2023/setup/setupmac.md` | macOS setup guide (Anaconda-based) |
| `zh2023/notation.md` | Mathematical notation table |
| `zh2023/abbreviation.md` | Abbreviation glossary |
| `zh2023/gym.md` | Gym API internals |
| `zh2023/bibliography.md` | Bibliography |
| `zh2023/errata.md` | Errata (single file, not printing-split) |

The `zh2023/` code table in the README points to rendered `.html` previews hosted at `zhiqingxiao.github.io/rl-book/en2024/code/` — the same HTML outputs as `en2024/`, reflecting that the two editions share code.

Sources: [zh2023/README.md:1-143](), [zh2023/setup/setupwin.md:1-10](), [zh2023/setup/setupmac.md:1-10]()

---

### `en2024/` — English Edition 2024

The most complete edition. Published by Springer (September 2024). Covers 16 chapters, identical in algorithm scope to `zh2023/` but with chapters 15 and 16 in reversed order (Tiger/POMDP is chapter 15 in `en2024`, chapter 16 in `zh2023`; HumanoidBulletEnv/IL is chapter 16 in `en2024`, chapter 15 in `zh2023`).

Additional reference documents not present in `zh2023/`:

| File | Purpose |
|---|---|
| `en2024/algo.md` | Index of all algorithms by number and page |
| `en2024/figure.md` | Index of all figures by number and page |
| `en2024/table.md` | Index of all tables by number and page |
| `en2024/iref.md` | Index of interdisciplinary references |
| `en2024/toc.md` | Table of contents |

Sources: [en2024/README.md:1-96](), [en2024/algo.md:1-5](), [en2024/figure.md:1-5](), [en2024/table.md:1-5](), [en2024/iref.md:1-5]()

---

## Chapter Structure Comparison

The following table maps chapter numbers to subjects across the three primary editions. Note that chapters 15 and 16 are swapped between `zh2023` and `en2024`.

| Chapter | `zh2019` | `zh2023` | `en2024` |
|---|---|---|---|
| 1 | Introduction | Introduction | Introduction |
| 2 | MDP | MDP | MDP |
| 3 | Model-based Numeric Iteration | Model-based Numeric Iteration | Model-based Numeric Iteration |
| 4 | Monte-Carlo Learning | MC | MC |
| 5 | Temporal Difference | TD | TD |
| 6 | Function Approximation | Function Approximation | Function Approximation |
| 7 | Policy Gradient | PG | PG |
| 8 | Actor-Critic | AC | AC |
| 9 | Deterministic Policy Gradient | DPG | DPG |
| 10 | Case Study: Video Game | Maximum-Entropy RL | Maximum-Entropy RL |
| 11 | Case Study: Board Game | Gradient-Free | Gradient-Free |
| 12 | Case Study: Autonomous Driving | Distributional RL | Distributional RL |
| 13 | *(not present)* | Minimize Regret | Minimize Regret |
| 14 | *(not present)* | Tree Search | Tree Search |
| 15 | *(not present)* | IL and RLHF | More Agent-Environment Interface (POMDP) |
| 16 | *(not present)* | More Agent-Environment Interface (POMDP) | Learning from Feedback and IL |

Sources: [zh2019/README.md:17-28](), [zh2023/README.md:116-132](), [en2024/README.md:27-42]()

---

## Edition Relationship Diagram

**Diagram: Edition Lineage and Scope Expansion**

```mermaid
graph LR
    ZH2019["zh2019/\n12 chapters\nTF2 only\n2019"]
    EN2022["en2022/\n15 chapters\nTF2 only\n2022"]
    EN2023["en2023/\n16 chapters\nTF2 only\n2023"]
    ZH2023["zh2023/\n16 chapters\nTF2 + PyTorch\n2023"]
    EN2024["en2024/\n16 chapters\nTF2 + PyTorch\n2024"]

    ZH2019 -->|"expanded"| EN2022
    EN2022 -->|"ch16 added"| EN2023
    EN2023 -->|"PyTorch added\nChinese translation"| ZH2023
    ZH2023 -->|"English translation\nch15/16 reordered\nadditional reference docs"| EN2024
```

Sources: [README.md:2-10](), [zh2019/README.md:82-115](), [zh2023/README.md:95-143](), [en2024/README.md:1-96]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/README.md](en2024/README.md)
- [en2024/algo.md](en2024/algo.md)
- [en2024/cover.jpg](en2024/cover.jpg)
- [en2024/figure.md](en2024/figure.md)
- [en2024/iref.md](en2024/iref.md)
- [en2024/setup/setupmac.md](en2024/setup/setupmac.md)
- [en2024/setup/setupwin.md](en2024/setup/setupwin.md)
- [en2024/table.md](en2024/table.md)
- [zh2023/code.md](zh2023/code.md)

</details>



This page describes the physical layout of the `ZhiqingXiao/rl-book` repository: its top-level edition folders, the file types present in each, and the naming conventions used for code notebooks. For information about what each edition covers and how they differ in framework support, see [Book Editions](#1.1). For setup instructions, see [Getting Started](#2).

---

## Top-Level Organization

The repository root contains a master `README.md` that indexes all editions and provides the combined code table, plus one subdirectory per book edition.

**Top-level directory layout:**

| Directory | Edition |
|---|---|
| `zh2019/` | Chinese Edition (2019) — TensorFlow 2 only |
| `en2022/` | English Edition (2022) |
| `en2023/` | English Edition (2023) |
| `zh2023/` | Chinese Edition (2023) — TF 2 + PyTorch 1/2 |
| `en2024/` | English Edition (2024) — TF 2 + PyTorch 1/2 |

The root `README.md` [README.md:1-103]() serves as the master index, containing the combined code table for all editions and links to each edition subdirectory.

Sources: [README.md:1-10]()

---

## Per-Edition Directory Structure

Each edition subdirectory follows a consistent internal layout, though older editions contain fewer reference documents. The two most complete editions, `zh2023/` and `en2024/`, are described below. Earlier editions (`en2022/`, `en2023/`) follow the same general pattern with fewer supplementary files.

**Edition internal layout (en2024 as reference):**

```mermaid
graph TD
    en2024["en2024/"]
    en2024 --> readme["README.md\n(edition index + code table)"]
    en2024 --> code["code/\n(.ipynb + .html pairs)"]
    en2024 --> setup["setup/\n(setupwin.md, setupmac.md)"]
    en2024 --> errata["errata.md"]
    en2024 --> codemd["code.md\n(flat code listing index)"]
    en2024 --> notation["notation.md\n(symbol glossary)"]
    en2024 --> abbrev["abbreviation.md\n(acronym glossary)"]
    en2024 --> gym["gym.md\n(Gym API guide)"]
    en2024 --> algo["algo.md\n(algorithm list)"]
    en2024 --> figure["figure.md\n(figure list)"]
    en2024 --> table["table.md\n(table list)"]
    en2024 --> biblio["bibliography.md\n(references)"]
    en2024 --> toc["toc.md\n(table of contents)"]
    en2024 --> cover["cover.jpg"]
```

Sources: [en2024/README.md:44-57](), [en2024/figure.md:1-5](), [en2024/table.md:1-5](), [en2024/algo.md:1-5]()

---

## File Types in the `code/` Directory

Every algorithm implementation in `code/` is stored as **two files with the same base name**: a Jupyter notebook (`.ipynb`) and a pre-rendered static export (`.html`). The `.html` files allow browsing outputs without running code.

### Notebook Naming Convention

All notebook filenames follow the pattern:

```
<Environment>_<Algorithm>[_<Framework>]
```

| Segment | Examples |
|---|---|
| `<Environment>` | `CliffWalking-v0`, `Taxi-v3`, `CartPole-v0`, `Acrobot-v1` |
| `<Algorithm>` | `ClosedForm`, `SARSA`, `DQN`, `VPG`, `PPO`, `TRPO`, `SAC` |
| `<Framework>` (optional) | `_tf` (TensorFlow 2), `_torch` (PyTorch 1/2) |

The `_tf` / `_torch` suffix is present only for deep RL algorithms that have framework-specific implementations. Tabular and shallow methods (tile-coding SARSA, etc.) have no suffix.

**Naming pattern diagram:**

```mermaid
graph LR
    nb["Notebook file"]
    nb --> env["Environment segment\ne.g. CartPole-v0"]
    nb --> alg["Algorithm segment\ne.g. VPGwBaseline"]
    nb --> fw["Framework suffix\n_tf or _torch\n(deep RL only)"]
    fw --> tfex["CartPole-v0_VPGwBaseline_tf.ipynb\n+ CartPole-v0_VPGwBaseline_tf.html"]
    fw --> torchex["CartPole-v0_VPGwBaseline_torch.ipynb\n+ CartPole-v0_VPGwBaseline_torch.html"]
    alg --> tabex["Taxi-v3_SARSALambda.ipynb\n+ Taxi-v3_SARSALambda.html\n(no framework suffix)"]
```

Sources: [README.md:31-49](), [en2024/README.md:58-81]()

### Two Roles: ClosedForm vs. Agent Notebooks

Each chapter has two categories of notebooks:

| Category | Naming | Contents |
|---|---|---|
| **ClosedForm** | `<Env>_ClosedForm.ipynb` | Environment analysis, observation/action space inspection, closed-form optimal policy derivation |
| **Agent** | `<Env>_<Algorithm>[_tf/_torch].ipynb` | Algorithm implementation, training loop, evaluation |

For example, Chapter 5 (Taxi-v3) has:
- `Taxi-v3_ClosedForm.ipynb` — environment exploration
- `Taxi-v3_SARSA_demo.ipynb` — SARSA agent
- `Taxi-v3_ExpectedSARSA.ipynb`, `Taxi-v3_QLearning.ipynb`, `Taxi-v3_DoubleQLearning.ipynb`, `Taxi-v3_SARSALambda.ipynb`

Sources: [README.md:31-49](), [en2024/README.md:62-80]()

---

## Chapter-to-File Mapping

The following table shows which environments and notebook base-names correspond to each chapter. Framework-suffixed variants (`_tf`, `_torch`) exist for all deep RL entries.

| Chapter | Environment | ClosedForm file | Agent files |
|---|---|---|---|
| 2 | `CliffWalking-v0` | `CliffWalking-v0_ClosedForm` | `CliffWalking-v0_Bellman_demo` |
| 3 | `FrozenLake-v1` | `FrozenLake-v1_ClosedForm` | `FrozenLake-v1_DP_demo` |
| 4 | `Blackjack-v1` | `Blackjack-v1_ClosedForm` | `Blackjack-v1_MonteCarlo_demo` |
| 5 | `Taxi-v3` | `Taxi-v3_ClosedForm` | `Taxi-v3_SARSA_demo`, `_ExpectedSARSA`, `_QLearning`, `_DoubleQLearning`, `_SARSALambda` |
| 6 | `MountainCar-v0` | `MountainCar-v0_ClosedForm` | `_SARSA`, `_SARSAlambda`, `_DQN_tf/torch`, `_DoubleDQN_tf/torch`, `_DuelDQN_tf/torch` |
| 7 | `CartPole-v0` | `CartPole-v0_ClosedForm` | `_VPG_tf/torch`, `_VPGwBaseline_tf/torch`, `_OffPolicyVPG_tf/torch`, `_OffPolicyVPGwBaseline_tf/torch` |
| 8 | `Acrobot-v1` | `Acrobot-v1_ClosedForm` | `_QActorCritic_tf/torch`, `_AdvantageActorCritic_tf/torch`, `_EligibilityTraceAC_tf/torch`, `_PPO_tf/torch`, `_NPG_tf/torch`, `_TRPO_tf/torch`, `_OffPAC_tf/torch` |
| 9 | `Pendulum-v1` | `Pendulum-v1_ClosedForm` | `_DDPG_tf/torch`, `_TD3_tf/torch` |
| 10 | `LunarLander-v2` | `LunarLander-v2_ClosedForm` | `_SQL_tf/torch`, `_SACwoA_tf/torch`, `_SACwA_tf/torch` |
| 10 | `LunarLanderContinuous-v2` | `LunarLanderContinuous-v2_ClosedForm` | `_SACwA_tf/torch` |
| 11 | `BipedalWalker-v3` | `BipedalWalker-v3_ClosedForm` | `_ES`, `_ARS` |
| 12 | `PongNoFrameskip-v4` | `PongNoFrameskip-v4_ClosedForm` | `_CategoricalDQN_tf/torch`, `_QRDQN_tf/torch`, `_IQN_tf/torch` |
| 13 | `BernoulliMABEnv-v0` / `GaussianMABEnv` | — | `BernoulliMABEnv-v0_demo`, `GaussianMABEnv_demo` |
| 14 | `TicTacToe-v0` | `TicTacToe-v0_ExhaustiveSearch` | `_AlphaZero_tf/torch` |
| 15 | `Tiger-v0` | `Tiger-v0_ClosedForm` | `Tiger-v0_Plan_demo` |
| 16 | `HumanoidBulletEnv-v0` | `HumanoidBulletEnv-v0_ClosedForm_demo` | `_BC_tf/torch`, `_GAILPPO_tf/torch` |

Sources: [README.md:31-49](), [en2024/README.md:62-80]()

---

## Code Index Files

Each edition that has a `code.md` file provides a flat numbered list of every code snippet in the book, cross-referenced to the notebooks that contain them. The `zh2023/code.md` file [zh2023/code.md:1-141]() lists all 141 numbered code items from the Chinese 2023 edition mapped to HTML links. The `en2024/README.md` [en2024/README.md:58-81]() links to `en2024/code.md` for the equivalent English listing.

---

## Reference Documents

The `en2024/` and `zh2023/` editions ship several standalone Markdown reference files alongside the code:

| File | Contents |
|---|---|
| `notation.md` | Mathematical symbol glossary (typographic conventions, state/action/reward symbols) |
| `abbreviation.md` | RL/ML acronym glossary (DQN, PPO, SAC, MDP, etc.) |
| `gym.md` | Gym API reference (gym.Env, gym.Space, gym.Wrapper) |
| `algo.md` | Numbered list of all algorithms cross-referenced to book pages |
| `figure.md` | Numbered list of all figures cross-referenced to book pages |
| `table.md` | Numbered list of all tables cross-referenced to book pages |
| `bibliography.md` | Full reference list |
| `errata.md` | Corrections to book text, formulas, and code |

These are documented in detail in [Reference Materials](#4) and [Errata](#5).

Sources: [en2024/README.md:44-57]()

---

## Setup Subdirectory

Each edition that supports deep RL (i.e., `zh2023/`, `en2024/`) contains a `setup/` subdirectory with platform-specific installation guides:

| File | Platform |
|---|---|
| `setup/setupwin.md` | Windows 10/11 (Anaconda + conda env + TF/PyTorch + SWIG + PyBullet) |
| `setup/setupmac.md` | macOS (Anaconda + conda env + TF/PyTorch + Homebrew/SWIG + PyBullet) |

Both guides use the same four-part structure: minimum install, TF/PyTorch install, `gym[box2d]` install, and optional third-party packages (`boardgame2`, `pybullet`).

Sources: [en2024/setup/setupwin.md:1-10](), [en2024/setup/setupmac.md:1-10]()

---

## Structural Summary Diagram

The diagram below maps edition folder paths to the file entities they contain.

```mermaid
graph TD
    subgraph "zh2019/"
        zh19code["code/\n*.ipynb + *.html"]
        zh19errata["errata/\n*.html (per printing)"]
    end

    subgraph "zh2023/ and en2024/"
        codeDir["code/\n*.ipynb + *.html"]
        setupDir["setup/\nsetupwin.md\nsetupmac.md"]
        codemd["code.md\n(numbered code index)"]
        notation["notation.md"]
        abbreviation["abbreviation.md"]
        gymmd["gym.md"]
        erratamd["errata.md"]
        algomd["algo.md"]
        figuremd["figure.md"]
        tablemd["table.md"]
        bibliography["bibliography.md"]
        readmeed["README.md\n(edition index)"]
    end

    subgraph "code/ contents"
        closedform["Env_ClosedForm.ipynb/.html\n(environment analysis)"]
        agenttab["Env_Algorithm.ipynb/.html\n(tabular agents, no fw suffix)"]
        agenttf["Env_Algorithm_tf.ipynb/.html\n(TensorFlow 2 deep RL)"]
        agenttorch["Env_Algorithm_torch.ipynb/.html\n(PyTorch 1/2 deep RL)"]
    end

    codeDir --> closedform
    codeDir --> agenttab
    codeDir --> agenttf
    codeDir --> agenttorch
```

Sources: [README.md:29-49](), [en2024/README.md:44-81](), [zh2023/code.md:1-10]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [en2024/README.md](en2024/README.md)
- [en2024/algo.md](en2024/algo.md)
- [en2024/cover.jpg](en2024/cover.jpg)
- [en2024/figure.md](en2024/figure.md)
- [en2024/iref.md](en2024/iref.md)
- [en2024/setup/setupmac.md](en2024/setup/setupmac.md)
- [en2024/setup/setupwin.md](en2024/setup/setupwin.md)
- [en2024/table.md](en2024/table.md)
- [zh2023/README.md](zh2023/README.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This page covers the software prerequisites for running the code examples in the `rl-book` repository and explains how to install them. It is scoped to the general setup process applicable to all modern editions (en2022, en2023, zh2023, en2024). For Windows-specific step-by-step instructions, see [Windows Setup](#2.1). For macOS, see [macOS Setup](#2.2). For an overview of what editions and folders exist in the repository, see [Repository Structure](#1.2).

---

## Prerequisites Summary

| Requirement | Version / Notes |
|---|---|
| Python | 3.10 (recommended; see note below) |
| Anaconda | Latest (Anaconda 3) |
| Jupyter Notebook | Required runtime — code **must** run in Jupyter Notebook |
| Gym | `gym[classic_control,toy_text,atari]` and extras |
| TensorFlow | 2.x (CPU version sufficient) |
| PyTorch | 1.x or 2.x (CPU version sufficient) |
| GPU | **Not required** — all examples run on a standard CPU-only PC |
| Disk space | ~13 GB for all components (excluding Visual Studio on Windows) |

> **Python version note:** Python 3.10 is recommended, not 3.11/3.12/3.13. The `gym[box2d]` extra depends on `pygame==2.1`, which does not support Python 3.12. Using 3.10 avoids compatibility issues.

Sources: [en2024/setup/setupwin.md:24-28](), [en2024/setup/setupmac.md:24-28](), [en2024/README.md:22-23]()

---

## Jupyter Notebook Is Required

All notebooks use the `display()` function from the Jupyter runtime. Running `.ipynb` files from VS Code, PyCharm, or plain `python` will fail. The only supported execution environment is Jupyter Notebook, launched from within the correct Anaconda conda environment.

Sources: [zh2023/README.md:91-91](), [en2024/README.md:161-161]()

---

## Installation Tiers

Installation is organized into parts. Each completed part unlocks additional chapters.

**Installation tier diagram (en2024 chapter numbering):**

```mermaid
graph TD
    P1["Part 1: Minimum\nconda env py310 + jupyter\nnumpy pandas scipy sympy matplotlib\ngym[classic_control,toy_text,atari]"]
    P2["Part 2: Deep RL Frameworks\ntensorflow + tensorflow_probability\npytorch\n(+ Visual Studio on Windows / Xcode on macOS)"]
    P31["Part 3.1: Box2D Environments\ngym[box2d]\n(requires SWIG)"]
    P32["Part 3.2: Board Games\nboardgame2"]
    P33["Part 3.3: Imitation Learning\npybullet\n(separate conda env required)"]

    P1 --> P2
    P2 --> P31
    P2 --> P32
    P2 --> P33

    P1 -->|"Chapters 1-5, 13, 15"| C1["Tabular RL\n(CliffWalking, FrozenLake,\nBlackjack, Taxi, Tiger)"]
    P2 -->|"+ Chapters 6-10, 12, 14, 16"| C2["Deep RL\n(MountainCar DQN, CartPole VPG,\nAcrobot AC, Pendulum DDPG,\nLunarLander SAC, PongNoFrameskip)"]
    P31 -->|"+ Chapters 10-11"| C3["Box2D\n(LunarLander, BipedalWalker)"]
    P32 -->|"+ Chapter 14"| C4["Tree Search\n(TicTacToe AlphaZero)"]
    P33 -->|"+ Chapter 16"| C5["Imitation Learning\n(HumanoidBulletEnv GAIL)"]
```

Sources: [en2024/setup/setupwin.md:8-11](), [en2024/setup/setupwin.md:73-73](), [en2024/setup/setupwin.md:112-114](), [en2024/setup/setupwin.md:146-147](), [en2024/setup/setupwin.md:148-150]()

---

## Package and Environment Structure

The following diagram maps the setup steps to specific pip/conda commands as they appear in the setup files.

**Conda environment and package mapping:**

```mermaid
graph LR
    subgraph "conda env: py310"
        JUP["jupyter\n(conda install jupyter)"]
        CORE["numpy pandas scipy sympy matplotlib\n(conda install ...)"]
        GYM["gym extras\n(pip install gym[classic_control,\ntoy_text,atari,\naccept-rom-license,other])"]
        TF["tensorflow + tensorflow_probability\n(pip install tensorflow tensorflow_probability)\n[macOS: tensorflow-macos]"]
        TORCH["pytorch\n(pip install pytorch)"]
        BOX2D["gym[box2d]\n(pip install gym[box2d])\nrequires: swig (system-level)"]
        BG2["boardgame2\n(pip install boardgame2)"]
    end

    subgraph "conda env: separate (pybullet)"
        PB["pybullet\n(pip install pybullet)\nrequires old Gym -- isolated env"]
    end

    JUP --> CORE --> GYM --> TF
    GYM --> TORCH
    TF --> BOX2D
    BOX2D --> BG2
```

Sources: [en2024/setup/setupwin.md:29-50](), [en2024/setup/setupwin.md:96-106](), [en2024/setup/setupwin.md:126-133](), [en2024/setup/setupwin.md:140-144](), [en2024/setup/setupwin.md:152-161](), [en2024/setup/setupmac.md:84-96]()

---

## Platform-Specific Notes

| Platform | Extra Dependency | Notes |
|---|---|---|
| Windows 10/11 | Visual Studio Community 2022 | Required before installing TensorFlow or PyTorch. Must include Windows 10 SDK or Windows 11 SDK. Old VS versions should be removed first. |
| Windows (GPU) | CUDA + cuDNN | TensorFlow GPU max supported version on Windows is 2.10. PyTorch GPU installs CUDA automatically. |
| macOS (all chips) | Xcode (from App Store) | Required before Part 2. M-chip Macs use `tensorflow-macos` instead of `tensorflow`. |
| macOS (`gym[box2d]`) | Homebrew + SWIG | Install Homebrew, then `brew install swig`, before `pip install gym[box2d]`. |
| Windows (`gym[box2d]`) | SWIG binary | Download from `swig.org`, unzip to a permanent path, add to system `PATH`, then restart. |

Sources: [en2024/setup/setupwin.md:75-87](), [en2024/setup/setupwin.md:107-108](), [en2024/setup/setupmac.md:74-78](), [en2024/setup/setupmac.md:106-123](), [en2024/setup/setupwin.md:117-124]()

---

## PyBullet Isolation

PyBullet (used for `HumanoidBulletEnv-v0` in Chapter 16 of en2024) depends on an old version of Gym that is incompatible with the primary environment. It must be installed in a **separate conda environment**. The reason is that Gym 0.25 changed `metadata["render.modes"]` to `metadata["render_modes"]`, but PyBullet releases have not been updated accordingly.

Sources: [en2024/setup/setupwin.md:148-161](), [en2024/README.md:83-84]()

---

## Launching Jupyter Notebook

After creating and activating a conda environment (e.g., `py310`), Jupyter must be launched in a way that uses that environment's kernel.

**On macOS:**

```
/opt/anaconda3/envs/py310/bin/jupyter-notebook
```

**On Windows** (from Command Prompt, not Anaconda Prompt):

```
C:%HOMEPATH%\anaconda3\python.exe C:%HOMEPATH%\anaconda3\cwp.py C:%HOMEPATH%\anaconda3\envs\py310 C:%HOMEPATH%\anaconda3\envs\py310\python.exe C:%HOMEPATH%\anaconda3\Scripts\jupyter-notebook-script.py C:%HOMEPATH%\Documents\Anaconda
```

The current working directory at launch time becomes the root directory for notebook file browsing. Chrome is recommended as the browser.

Sources: [en2024/setup/setupmac.md:57-68](), [en2024/setup/setupwin.md:57-69]()

---

## Chapter-to-Package Requirements

| Chapter Range | Environment | Deep Framework |
|---|---|---|
| Ch 1–5, 13, 15 | `gym[classic_control,toy_text,atari]` | Not required |
| Ch 6–10, 12, 14 | Same as above | TensorFlow 2 and/or PyTorch 1/2 |
| Ch 10–11 | + `gym[box2d]` | Required |
| Ch 14 | + `boardgame2` | Required |
| Ch 16 (en2024) | + `pybullet` (separate env) | Required |

For detailed step-by-step commands on your platform, see [Windows Setup](#2.1) or [macOS Setup](#2.2).

Sources: [en2024/setup/setupwin.md:8-11](), [en2024/setup/setupwin.md:71-73](), [en2024/setup/setupwin.md:110-114](), [en2024/setup/setupwin.md:135-137](), [en2024/setup/setupwin.md:146-150]()

---

# Page: Windows Setup

# Windows Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zh2023/README.md](zh2023/README.md)
- [zh2023/abbreviation.md](zh2023/abbreviation.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This page documents the step-by-step process for setting up a development environment on Windows 10 or Windows 11 to run code examples from the book. The setup uses Anaconda to manage Python environments and covers installation of Gym, TensorFlow 2, and PyTorch.

For macOS-specific instructions, see [macOS Setup](#2.2). For general prerequisites and a framework overview, see [Getting Started](#2).

---

## Overview

The installation is organized into sequential tiers. Each tier unlocks a broader set of chapters. You only need to complete the tiers for the chapters you intend to run.

**Installation tier summary:**

| Tier | Chapters Enabled | Key Components Added |
|---|---|---|
| Part 1 (Minimal) | Ch 1–5, 13, 16 | Anaconda 3, `py310` conda env, NumPy stack, `gym` |
| Part 2 | Ch 1–10, 12, 13, 14, 15, 16 | Visual Studio 2022, TensorFlow 2, PyTorch |
| Part 3.1 | Ch 1–13, 16 | SWIG, `gym[box2d]` |
| Part 3.2 | + Ch 14 | `boardgame2` |
| Part 3.3 | + Ch 15 | PyBullet (isolated env) |

All code runs on CPU; no GPU is required.

Sources: [zh2023/setup/setupwin.md:1-10]()

---

## Part 1: Minimal Installation

This tier installs the base environment required to run tabular RL chapters (2–5), the multi-armed bandit chapter (13), and the POMDP chapter (16).

### Step 1 — Install Anaconda 3

Download the Windows installer from the Anaconda distribution page. The installer filename follows the pattern `Anaconda3-<version>-Windows-x86_64.exe` and is approximately 0.9 GB. At least **13 GB** of free disk space is required to accommodate all subsequent steps.

Note the Anaconda installation path during setup. The default is:
```
C:%HOMEPATH%\anaconda3
```

Sources: [zh2023/setup/setupwin.md:11-16]()

---

### Step 2 — Create a Conda Environment

Creating a dedicated environment is strongly recommended to avoid dependency conflicts. The environment is named `py310` in the examples (you may choose any name).

**Why Python 3.10?** The latest `gym[toy_text,classic_control,box2d]` depends on `pygame==2.1`, which does not support Python 3.11 or later. Python 3.10 avoids compatibility adjustments.

Run the following in **Anaconda Prompt** (as administrator):
```
conda create --name py310 python=3.10
conda activate py310
conda install jupyter
```

Sources: [zh2023/setup/setupwin.md:18-32]()

---

### Step 3 — Install Core Python Packages

In the `py310` environment (via Anaconda Prompt as administrator):
```
conda install numpy pandas scipy sympy matplotlib
```

Sources: [zh2023/setup/setupwin.md:34-41]()

---

### Step 4 — Install Gym Packages

The `gym` install command covers classic control, toy text, Atari, and related extras:
```
pip install --upgrade gym[classic_control,toy_text,atari,accept-rom-license,other]
```

Sources: [zh2023/setup/setupwin.md:43-50]()

---

### Step 5 — Launch Jupyter Notebook

Open a standard **Command Prompt** (not Anaconda Prompt). Navigate to your preferred working directory, then launch Jupyter using the full conda environment path. Replace `py310` with your environment name and adjust `HOMEPATH` paths as needed:

```
C:
cd C:%HOMEPATH%\Documents\Anaconda
C:%HOMEPATH%\anaconda3\python.exe C:%HOMEPATH%\anaconda3\cwp.py ^
  C:%HOMEPATH%\anaconda3\envs\py310 ^
  C:%HOMEPATH%\anaconda3\envs\py310\python.exe ^
  C:%HOMEPATH%\anaconda3\Scripts\jupyter-notebook-script.py ^
  C:%HOMEPATH%\Documents\Anaconda
```

Chrome is recommended as the default browser.

Sources: [zh2023/setup/setupwin.md:52-68]()

---

## Part 2: TensorFlow and PyTorch

This tier enables deep RL chapters: 6–10, 12, 14, and 15. It requires Part 1 to be complete.

### Step 1 — Install Visual Studio 2022

Both TensorFlow and PyTorch require the Visual Studio runtime on Windows.

- Download the **Community Edition** (free) from the Visual Studio downloads page.
- During installation, select the **Windows SDK** matching your OS version (Windows 10 SDK or Windows 11 SDK).
- If an older Visual Studio version is present, fully uninstall it before installing the new version.
- Required space: approximately **8 GB** on C:\ for base install; more if additional components are selected.

> ⚠️ Install Visual Studio **before** installing TensorFlow or PyTorch. Installing them without the runtime will result in packages that appear to install correctly but fail at runtime.

Sources: [zh2023/setup/setupwin.md:74-86](), [zh2023/README.md:89-89]()

---

### Step 2 — Install TensorFlow and PyTorch

Run the following in Anaconda Prompt (as administrator) with the `py310` environment active.

**TensorFlow (CPU):**
```
pip install --upgrade tensorflow tensorflow_probability
```

**PyTorch (CPU):**
```
pip install --upgrade pytorch
```

> All deep RL notebooks in this repository have both a `_tf.ipynb` (TensorFlow) and a `_torch.ipynb` (PyTorch) version. You may install only one framework, but installing both is recommended. See page [1.2](#1.2) for the naming convention.

**GPU note:** On Windows, the last TensorFlow version with GPU support is 2.10. For PyTorch GPU, select the appropriate install command from the PyTorch website to include CUDA and cuDNN automatically.

Sources: [zh2023/setup/setupwin.md:87-108]()

---

## Part 3.1: `gym[box2d]`

Required for Chapters 10–11 (`LunarLander-v2`, `BipedalWalker-v3`). Requires Part 2.

### Step 1 — Install SWIG

SWIG is a build-time dependency of `gym[box2d]`.

1. Download the Windows SWIG package from `swig.org`. The archive follows the naming pattern `swigwin-<version>.zip` (approximately 12 MB).
2. Extract to a permanent location, e.g., `%PROGRAMFILES%\swig\swigwin-4.3.0`.
3. Add the directory containing `swig.exe` to the **system `PATH`** environment variable:
   - Open **Run** (`Win+R`), type `sysdm.cpl`, navigate to **Advanced → Environment Variables**.
   - Edit the `PATH` variable to include the SWIG directory.
4. **Restart the computer** to apply the environment variable change.

### Step 2 — Install `gym[box2d]`

In Anaconda Prompt (as administrator) with `py310` active:
```
pip install --upgrade gym[box2d]
```

Sources: [zh2023/setup/setupwin.md:110-133]()

---

## Part 3.2: `boardgame2`

Required for Chapter 14 (AlphaZero / TicTacToe-v0). Requires Part 2.

```
pip install --upgrade boardgame2
```

Sources: [zh2023/setup/setupwin.md:135-146]()

---

## Part 3.3: PyBullet

Required for Chapter 15 (`HumanoidBulletEnv-v0`, BehaviorClone, GAIL). Requires Part 2.

> ⚠️ PyBullet requires an older version of Gym that conflicts with the primary environment. **Create a separate conda environment** for Chapter 15 to avoid breaking the main installation.

Steps:
1. Create a new Anaconda environment (repeat Part 1, Step 2 with a different name).
2. Install Gym and other base packages in the new environment.
3. Install PyBullet:
   ```
   pip install --upgrade pybullet
   ```

**Known issue:** `HumanoidBulletEnv-v0` does not work with Gym ≥ 0.25 and PyBullet 3.2.4 together. Gym 0.25 changed `metadata["render.modes"]` to `metadata["render_modes"]`, but PyBullet has not released an updated distribution.

Sources: [zh2023/setup/setupwin.md:148-163](), [zh2023/README.md:44-46]()

---

## Dependency Graph

The following diagram shows which packages are required at each installation tier and which chapters each tier unlocks.

**Diagram: Windows installation dependency chain**

```mermaid
graph TD
    A["Anaconda3\n(Windows x86_64 installer)"]
    A --> B["conda env: py310\n(Python 3.10)"]
    B --> C["jupyter\nnumpy pandas scipy\nsympy matplotlib"]
    C --> D["gym[classic_control,\ntoy_text,atari,\naccept-rom-license,other]"]
    D --> E1["Part 1 complete\nCh 1-5, 13, 16"]

    E1 --> F["Visual Studio 2022\n(Community, Windows SDK)"]
    F --> G["tensorflow\ntensorflow_probability"]
    F --> H["pytorch"]
    G --> I["Part 2 complete\nCh 6-10, 12, 14, 15"]
    H --> I

    I --> J["SWIG\n(swigwin-*.zip + PATH)"]
    J --> K["gym[box2d]"]
    K --> L["Part 3.1 complete\nCh 10-11 (box2d envs)"]

    I --> M["boardgame2"]
    M --> N["Part 3.2 complete\nCh 14 (TicTacToe-v0)"]

    I --> O["Separate conda env\n+ pybullet"]
    O --> P["Part 3.3 complete\nCh 15 (HumanoidBulletEnv-v0)"]
```

Sources: [zh2023/setup/setupwin.md:1-163]()

---

## Package-to-Environment Mapping

The following diagram maps each installed package to its role in the codebase.

**Diagram: Python packages and the notebook files they enable**

```mermaid
graph LR
    subgraph "conda env: py310"
        PKG_NUMPY["numpy\npandas\nscipy\nsympy\nmatplotlib"]
        PKG_GYM["gym[classic_control\ntoy_text\natari]"]
        PKG_TF["tensorflow\ntensorflow_probability"]
        PKG_TORCH["pytorch"]
        PKG_BOX2D["gym[box2d]"]
        PKG_BG2["boardgame2"]
    end

    subgraph "Separate env"
        PKG_BULLET["pybullet"]
    end

    PKG_NUMPY --> NB1["CliffWalking-v0_*.ipynb\nFrozenLake-v1_*.ipynb\nBlackjack-v1_*.ipynb\nTaxi-v3_*.ipynb"]
    PKG_GYM --> NB1
    PKG_GYM --> NB2["MountainCar-v0_SARSA.ipynb\nMountainCar-v0_SARSAlambda.ipynb"]
    PKG_TF --> NB3["*_tf.ipynb\n(DQN, VPG, AC, DDPG,\nSAC, CategoricalDQN, ...)"]
    PKG_TORCH --> NB4["*_torch.ipynb\n(DQN, VPG, AC, DDPG,\nSAC, CategoricalDQN, ...)"]
    PKG_BOX2D --> NB5["LunarLander-v2_*.ipynb\nBipedalWalker-v3_*.ipynb"]
    PKG_BG2 --> NB6["TicTacToe-v0_AlphaZero_*.ipynb"]
    PKG_BULLET --> NB7["HumanoidBulletEnv-v0_BC_*.ipynb\nHumanoidBulletEnv-v0_GAILPPO_*.ipynb"]
```

Sources: [zh2023/setup/setupwin.md:1-163](), [zh2023/README.md:23-41]()

---

## Common Issues

| Symptom | Cause | Resolution |
|---|---|---|
| TensorFlow or PyTorch install fails | Visual Studio runtime missing or old version present | Uninstall old Visual Studio, install VS 2022 Community with Windows SDK before installing TF/PyTorch |
| `display()` function not found | Code run outside Jupyter Notebook | Run `.ipynb` files in Jupyter Notebook only; do not use VS Code or PyCharm |
| GPU slower than CPU | Neural networks are small; GPU overhead dominates | CPU is sufficient and recommended for all examples |
| `HumanoidBulletEnv-v0` errors | PyBullet incompatible with Gym ≥ 0.25 | Use a separate conda environment with a compatible older Gym version |
| `swig` not found when installing `gym[box2d]` | SWIG not on system `PATH` | Add the `swigwin-*/` directory containing `swig.exe` to `PATH` and restart |

Sources: [zh2023/README.md:87-93](), [zh2023/README.md:44-46](), [zh2023/setup/setupwin.md:116-133]()

---

# Page: macOS Setup

# macOS Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zh2023/README.md](zh2023/README.md)
- [zh2023/notation.md](zh2023/notation.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This page covers the step-by-step process for configuring a macOS development environment to run the code examples in this repository. It applies to both Intel and Apple Silicon (M-series chip) Macs, and covers installation of Anaconda, Gym, TensorFlow, and PyTorch.

For the equivalent Windows procedure, see [Windows Setup](#2.1). For a general overview of prerequisites and framework choices, see [Getting Started](#2).

---

## Installation Overview

The setup is divided into modular parts. Each part unlocks a specific set of chapters. You can stop at any part if you only need a subset of chapters.

**Installation dependency flow:**

```mermaid
graph TD
    P1["Part 1: Minimal Install
    (Anaconda + conda env + numpy/gym)"]
    P2["Part 2: TensorFlow + PyTorch
    (requires Xcode from App Store)"]
    P31["Part 3.1: gym[box2d]
    (requires Homebrew + SWIG)"]
    P32["Part 3.2: boardgame2"]
    P33["Part 3.3: PyBullet
    (separate conda env recommended)"]

    P1 --> P2
    P2 --> P31
    P2 --> P32
    P2 --> P33
```

**Chapter coverage by installation part:**

| Installation Part | Chapters Unlocked |
|---|---|
| Part 1 only | Ch 1–5, Ch 13, Ch 16 |
| Part 1 + Part 2 | Ch 1–9, Ch 13, Ch 16 |
| Part 1 + Part 2 + Part 3.1 | Ch 1–13, Ch 16 |
| Part 1 + Part 2 + Part 3.2 | + Ch 14 |
| Part 1 + Part 2 + Part 3.3 | + Ch 15 (separate env) |

Sources: [zh2023/setup/setupmac.md:1-11]()

---

## Part 1: Minimal Installation

Completing this part allows you to run chapters 1–5, 13, and 16. An internet connection is required throughout.

### Step 1 — Install Anaconda 3

Download the macOS graphical installer from `https://www.anaconda.com/products/distribution`.

| Machine Type | Installer Filename Pattern | Size |
|---|---|---|
| Intel Mac | `Anaconda3-2024.10-1-MacOSX-x86_64.pkg` | ~0.7 GB |
| Apple Silicon (M-chip) | `Anaconda3-2024.10-1-MacOSX-amd64.pkg` | ~0.7 GB |

> **Disk space:** At least 13 GB of free space is required to complete all installation parts. Double-click the `.pkg` file to launch the installer wizard.

The default installation path is `/opt/anaconda3`. Note this path — it is used in later steps.

Sources: [zh2023/setup/setupmac.md:11-16]()

---

### Step 2 — Create a conda Environment

This step is optional but strongly recommended to isolate dependencies.

Open **Terminal** and run:

```
conda create --name py310 python=3.10
conda activate py310
```

> **Why Python 3.10?** The latest `gym[toy_text,classic_control,box2d]` depends on `pygame==2.1`, which does not support Python 3.11, 3.12, or 3.13. Python 3.10 avoids compatibility issues without code modification.

Then install Jupyter inside the environment:

```
conda install jupyter
```

Sources: [zh2023/setup/setupmac.md:18-32]()

---

### Step 3 — Install Core Python Packages

Inside the activated `py310` environment:

```
conda install numpy pandas scipy sympy matplotlib
```

Sources: [zh2023/setup/setupmac.md:34-41]()

---

### Step 4 — Install Gym

```
pip install --upgrade 'gym[classic_control,toy_text,atari,accept-rom-license,other]'
```

This installs `gym[classic_control]`, `gym[toy_text]`, `gym[atari]`, and related extras in a single command.

Sources: [zh2023/setup/setupmac.md:43-50]()

---

### Step 5 — Launch Jupyter Notebook

1. Confirm the Anaconda installation path (default: `/opt/anaconda3`).
2. Choose a root directory for the notebooks, e.g. `~/Documents/Anaconda`.
3. Navigate to that directory in Terminal.
4. Launch Jupyter using the environment's binary directly:

```
/opt/anaconda3/envs/py310/bin/jupyter-notebook
```

Your default browser will open the Jupyter file browser. Chrome is recommended.

Sources: [zh2023/setup/setupmac.md:52-68]()

---

## Part 2: TensorFlow and PyTorch

Required for chapters 6–10, 12, 14, and 15. Must be installed on top of Part 1.

> **Prerequisite:** Install **Xcode** from the Mac App Store before proceeding.

All deep RL notebooks in this repository provide 1:1 paired implementations in both TensorFlow and PyTorch. You may install either or both. CPU-only builds are sufficient; GPU builds are not required.

### Install TensorFlow

```
pip install --upgrade tensorflow-macos tensorflow_probability
```

Note: macOS uses the `tensorflow-macos` package, not the standard `tensorflow` package used on Windows/Linux.

### Install PyTorch

```
pip install --upgrade pytorch
```

**Framework installation mapping:**

```mermaid
graph LR
    subgraph "macOS"
        TF["tensorflow-macos
        tensorflow_probability"]
        PT["pytorch"]
    end
    subgraph "Windows/Linux"
        TFW["tensorflow
        tensorflow_probability"]
        PTW["pytorch"]
    end
    TF -- "pip install" --> TFPKG["tf notebooks
        *_tf.ipynb"]
    PT -- "pip install" --> PTPKG["torch notebooks
        *_torch.ipynb"]
```

Sources: [zh2023/setup/setupmac.md:70-96]()

---

## Part 3.1: Install `gym[box2d]`

Required for chapters 10 and 11 (`LunarLander-v2`, `BipedalWalker-v3`). Skip if you do not need these chapters.

`gym[box2d]` requires SWIG, which is installed via Homebrew.

### Step 1 — Install Homebrew

Run outside any conda environment (use `conda deactivate` first):

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Then add Homebrew to your shell path:

```
echo '# Set PATH, MANPATH, etc., for Homebrew.' >> /Users/apple/.zprofile
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> /Users/apple/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

> **Network note:** Users behind restricted networks can manually download `install.sh` from `https://github.com/Homebrew/install` and run it with `/bin/bash -c ./install.sh`.

### Step 2 — Install SWIG via Homebrew

```
brew install swig
```

### Step 3 — Install `gym[box2d]`

Re-activate the conda environment and run:

```
pip install --upgrade 'gym[box2d]'
```

Sources: [zh2023/setup/setupmac.md:98-133]()

---

## Part 3.2: Install `boardgame2`

Required for chapter 14 (`TicTacToe-v0`, AlphaZero). Must be built on top of Part 2.

`boardgame2` is the custom board game environment developed in chapter 14. A pre-built version is available on PyPI:

```
pip install --upgrade boardgame2
```

Sources: [zh2023/setup/setupmac.md:135-146]()

---

## Part 3.3: Install PyBullet

Required for chapter 15 (`HumanoidBulletEnv-v0`, BehaviorClone, GAIL).

> **Important:** PyBullet requires an older version of Gym, which is incompatible with the environment set up in Parts 1–3.2. Create a **separate** conda environment for PyBullet to avoid dependency conflicts.

Steps:
1. Create a new Anaconda environment.
2. Install Gym and other dependencies in it.
3. Install PyBullet:

```
pip install --upgrade pybullet
```

Sources: [zh2023/setup/setupmac.md:148-163]()

---

## Package and Chapter Dependency Map

The diagram below maps each installable package to the notebooks and chapters that depend on it.

```mermaid
graph TD
    subgraph "Part 1"
        CONDA["conda env py310
        python=3.10"]
        NUMPY["numpy pandas scipy
        sympy matplotlib"]
        GYM["gym[classic_control,
        toy_text,atari,other]"]
    end

    subgraph "Part 2"
        TFMACOS["tensorflow-macos
        tensorflow_probability"]
        TORCH["pytorch"]
    end

    subgraph "Part 3.1"
        SWIG["swig (via brew)"]
        BOX2D["gym[box2d]"]
    end

    subgraph "Part 3.2"
        BG2["boardgame2"]
    end

    subgraph "Part 3.3 (separate env)"
        BULLET["pybullet"]
    end

    CONDA --> NUMPY
    CONDA --> GYM
    NUMPY --> TFMACOS
    NUMPY --> TORCH
    SWIG --> BOX2D
    TFMACOS --> BG2

    GYM --> CH1_5["Ch 1-5, 13, 16
    Tabular notebooks"]
    TFMACOS --> CH6_TF["Ch 6-10,12,14
    *_tf.ipynb notebooks"]
    TORCH --> CH6_PT["Ch 6-10,12,14
    *_torch.ipynb notebooks"]
    BOX2D --> CH10_11["Ch 10-11
    LunarLander, BipedalWalker"]
    BG2 --> CH14["Ch 14
    TicTacToe-v0 AlphaZero"]
    BULLET --> CH15["Ch 15
    HumanoidBulletEnv-v0"]
```

Sources: [zh2023/setup/setupmac.md:1-163](), [zh2023/README.md:50-67]()

---

## Key Notes

- **No GPU required.** All notebooks run on CPU. Deep learning networks used in the book are small enough that GPU may not provide a speed advantage.
- **Do not run code in VS Code, PyCharm, or Visual Studio.** Notebooks use the `display()` function which is only available in Jupyter Notebook. Download and open `.ipynb` files directly in Jupyter.
- **macOS-specific TensorFlow package:** Use `tensorflow-macos` on macOS instead of the generic `tensorflow` package used on other platforms.
- **PyBullet isolation:** Always install PyBullet in a dedicated conda environment separate from the main `py310` environment.

Sources: [zh2023/README.md:87-93](), [zh2023/setup/setupmac.md:74-96](), [zh2023/setup/setupmac.md:148-163]()

---

# Page: Algorithm Implementations

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



This page is an index of all algorithm implementations in the repository. It describes how code files are organized by chapter, the two categories of notebooks present in each chapter, and the file naming conventions used to differentiate framework variants. For details on the common `Agent` class interface shared across implementations, see [Common Agent Implementation Pattern](#3.1). For environment setup prerequisites, see [Getting Started](#2).

---

## Notebook Categories

Each chapter in the repository provides two categories of Jupyter notebooks:

| Category | Purpose | File Name Pattern |
|---|---|---|
| **ClosedForm** | Analyzes the environment structure; derives or demonstrates the optimal policy analytically or via brute force (linear programming, exhaustive search, etc.) | `{Env}_ClosedForm.ipynb` |
| **Agent** | Implements one or more RL algorithm agents that learn in the environment through interaction | `{Env}_{Algorithm}[_tf\|_torch].ipynb` |

Both `.ipynb` and pre-rendered `.html` exports are committed for every notebook so results can be reviewed without running code.

Sources: [README.md:27-49]()

---

## File Naming Convention

**ClosedForm Diagram: Notebook Types and File Names**

```mermaid
graph TD
  ChapterDir["en2024/code/"]

  ChapterDir --> CF["{Env}_ClosedForm.ipynb"]
  ChapterDir --> CFH["{Env}_ClosedForm.html"]
  ChapterDir --> AgTabular["{Env}_{Algorithm}_demo.ipynb"]
  ChapterDir --> AgTabularH["{Env}_{Algorithm}_demo.html"]
  ChapterDir --> AgDeepTF["{Env}_{Algorithm}_tf.ipynb"]
  ChapterDir --> AgDeepTFH["{Env}_{Algorithm}_tf.html"]
  ChapterDir --> AgDeepTorch["{Env}_{Algorithm}_torch.ipynb"]
  ChapterDir --> AgDeepTorchH["{Env}_{Algorithm}_torch.html"]

  CF --- CFNote["Environment analysis\nOptimal policy derivation"]
  AgTabular --- TabNote["Tabular/tile-coding agents\nNo deep network required"]
  AgDeepTF --- TFNote["TensorFlow 2 implementation"]
  AgDeepTorch --- TorchNote["PyTorch 1/2 implementation"]
```

Sources: [README.md:29-49]()

---

### Framework Pairing (Deep RL only)

Chapters 6–12 and 14–16 include deep neural network agents. Each such agent is provided in two files — one for TensorFlow 2 and one for PyTorch — with identical algorithmic logic:

```mermaid
graph LR
  Algorithm["Algorithm\n(e.g. DQN)"]
  Algorithm --> TF["{Env}_{Algorithm}_tf.ipynb"]
  Algorithm --> Torch["{Env}_{Algorithm}_torch.ipynb"]

  TF --> TFDetails["Uses tf.keras, tf.GradientTape\ntf.Variable, etc."]
  Torch --> TorchDetails["Uses torch.nn, torch.optim\ntorch.Tensor, etc."]
```

Tabular method notebooks (Chapters 2–5) and gradient-free notebooks (Chapter 11) use only NumPy and SciPy, so they have only a single file without a `_tf` or `_torch` suffix.

Sources: [README.md:37-49]()

---

## Chapter-by-Chapter Index

The table below lists every chapter, its benchmark environment, the ClosedForm notebook, and the agent implementation notebooks. Sub-pages provide full implementation details for each group.

| Chapter | Environment | ClosedForm Notebook | Agent Notebooks | Sub-page |
|---|---|---|---|---|
| 2 | `CliffWalking-v0` | `CliffWalking-v0_ClosedForm` | `CliffWalking-v0_Bellman_demo` | [§3.2](#3.2) |
| 3 | `FrozenLake-v1` | `FrozenLake-v1_ClosedForm` | `FrozenLake-v1_DP_demo` | [§3.2](#3.2) |
| 4 | `Blackjack-v1` | `Blackjack-v1_ClosedForm` | `Blackjack-v1_MonteCarlo_demo` | [§3.2](#3.2) |
| 5 | `Taxi-v3` | `Taxi-v3_ClosedForm` | `Taxi-v3_SARSA_demo`, `Taxi-v3_ExpectedSARSA`, `Taxi-v3_QLearning`, `Taxi-v3_DoubleQLearning`, `Taxi-v3_SARSALambda` | [§3.2](#3.2) |
| 6 | `MountainCar-v0` | `MountainCar-v0_ClosedForm` | `MountainCar-v0_SARSA`, `MountainCar-v0_SARSAlambda`, `MountainCar-v0_DQN_[tf\|torch]`, `MountainCar-v0_DoubleDQN_[tf\|torch]`, `MountainCar-v0_DuelDQN_[tf\|torch]` | [§3.3](#3.3) |
| 7 | `CartPole-v0` | `CartPole-v0_ClosedForm` | `CartPole-v0_VPG_[tf\|torch]`, `CartPole-v0_VPGwBaseline_[tf\|torch]`, `CartPole-v0_OffPolicyVPG_[tf\|torch]`, `CartPole-v0_OffPolicyVPGwBaseline_[tf\|torch]` | [§3.4](#3.4) |
| 8 | `Acrobot-v1` | `Acrobot-v1_ClosedForm` | `Acrobot-v1_QActorCritic_[tf\|torch]`, `Acrobot-v1_AdvantageActorCritic_[tf\|torch]`, `Acrobot-v1_EligibilityTraceAC_[tf\|torch]`, `Acrobot-v1_PPO_[tf\|torch]`, `Acrobot-v1_NPG_[tf\|torch]`, `Acrobot-v1_TRPO_[tf\|torch]`, `Acrobot-v1_OffPAC_[tf\|torch]` | [§3.5](#3.5) |
| 9 | `Pendulum-v1` | `Pendulum-v1_ClosedForm` | `Pendulum-v1_DDPG_[tf\|torch]`, `Pendulum-v1_TD3_[tf\|torch]` | [§3.6](#3.6) |
| 10 | `LunarLander-v2`, `LunarLanderContinuous-v2` | `LunarLander-v2_ClosedForm`, `LunarLanderContinuous-v2_ClosedForm` | `LunarLander-v2_SQL_[tf\|torch]`, `LunarLander-v2_SACwoA_[tf\|torch]`, `LunarLander-v2_SACwA_[tf\|torch]`, `LunarLanderContinuous-v2_SACwA_[tf\|torch]` | [§3.7](#3.7) |
| 11 | `BipedalWalker-v3` | `BipedalWalker-v3_ClosedForm` | `BipedalWalker-v3_ES`, `BipedalWalker-v3_ARS` | [§3.8](#3.8) |
| 12 | `PongNoFrameskip-v4` | `PongNoFrameskip-v4_ClosedForm` | `PongNoFrameskip-v4_CategoricalDQN_[tf\|torch]`, `PongNoFrameskip-v4_QRDQN_[tf\|torch]`, `PongNoFrameskip-v4_IQN_[tf\|torch]` | [§3.9](#3.9) |
| 13 | `BernoulliMABEnv-v0`, `GaussianMABEnv` | — | `BernoulliMABEnv-v0_demo`, `GaussianMABEnv_demo` | [§3.10](#3.10) |
| 14 | `TicTacToe-v0` | `TicTacToe-v0_ExhaustiveSearch` | `TicTacToe-v0_AlphaZero_[tf\|torch]` | [§3.10](#3.10) |
| 15 | `HumanoidBulletEnv-v0` | `HumanoidBulletEnv-v0_ClosedForm_demo` | `HumanoidBulletEnv-v0_BC_[tf\|torch]`, `HumanoidBulletEnv-v0_GAILPPO_[tf\|torch]` | [§3.10](#3.10) |
| 16 | `Tiger-v0` | `Tiger-v0_ClosedForm` | `Tiger-v0_Plan_demo` | [§3.10](#3.10) |

Sources: [README.md:31-49](), [zh2023/code.md:1-141]()

---

## Algorithm Coverage Overview

The diagram below maps each chapter group to its environment, algorithm family, and concrete notebook file names.

**Algorithm-to-File Coverage Diagram**

```mermaid
graph TD
  subgraph "Tabular"
    CH2["Ch 2: CliffWalking-v0"] --> B["CliffWalking-v0_Bellman_demo"]
    CH3["Ch 3: FrozenLake-v1"] --> DP["FrozenLake-v1_DP_demo"]
    CH4["Ch 4: Blackjack-v1"] --> MC["Blackjack-v1_MonteCarlo_demo"]
    CH5["Ch 5: Taxi-v3"] --> SARSA5["Taxi-v3_SARSA_demo\nTaxi-v3_ExpectedSARSA\nTaxi-v3_QLearning\nTaxi-v3_DoubleQLearning\nTaxi-v3_SARSALambda"]
  end

  subgraph "FunctionApproximation"
    CH6["Ch 6: MountainCar-v0"] --> FA["MountainCar-v0_SARSA\nMountainCar-v0_SARSAlambda\nMountainCar-v0_DQN_tf/torch\nMountainCar-v0_DoubleDQN_tf/torch\nMountainCar-v0_DuelDQN_tf/torch"]
  end

  subgraph "PolicyGradient"
    CH7["Ch 7: CartPole-v0"] --> PG["CartPole-v0_VPG_tf/torch\nCartPole-v0_VPGwBaseline_tf/torch\nCartPole-v0_OffPolicyVPG_tf/torch\nCartPole-v0_OffPolicyVPGwBaseline_tf/torch"]
    CH8["Ch 8: Acrobot-v1"] --> AC["Acrobot-v1_QActorCritic_tf/torch\nAcrobot-v1_AdvantageActorCritic_tf/torch\nAcrobot-v1_EligibilityTraceAC_tf/torch\nAcrobot-v1_PPO_tf/torch\nAcrobot-v1_NPG_tf/torch\nAcrobot-v1_TRPO_tf/torch\nAcrobot-v1_OffPAC_tf/torch"]
    CH9["Ch 9: Pendulum-v1"] --> DPG["Pendulum-v1_DDPG_tf/torch\nPendulum-v1_TD3_tf/torch"]
    CH10["Ch 10: LunarLander-v2"] --> MaxEnt["LunarLander-v2_SQL_tf/torch\nLunarLander-v2_SACwoA_tf/torch\nLunarLander-v2_SACwA_tf/torch\nLunarLanderContinuous-v2_SACwA_tf/torch"]
  end

  subgraph "Advanced"
    CH11["Ch 11: BipedalWalker-v3"] --> GF["BipedalWalker-v3_ES\nBipedalWalker-v3_ARS"]
    CH12["Ch 12: PongNoFrameskip-v4"] --> Dist["PongNoFrameskip-v4_CategoricalDQN_tf/torch\nPongNoFrameskip-v4_QRDQN_tf/torch\nPongNoFrameskip-v4_IQN_tf/torch"]
    CH13["Ch 13: MAB Envs"] --> MAB["BernoulliMABEnv-v0_demo\nGaussianMABEnv_demo"]
    CH14["Ch 14: TicTacToe-v0"] --> AZ["TicTacToe-v0_AlphaZero_tf/torch"]
    CH15["Ch 15: HumanoidBulletEnv-v0"] --> IL["HumanoidBulletEnv-v0_BC_tf/torch\nHumanoidBulletEnv-v0_GAILPPO_tf/torch"]
    CH16["Ch 16: Tiger-v0"] --> POMDP["Tiger-v0_Plan_demo"]
  end
```

Sources: [README.md:31-49](), [zh2023/code.md:42-141]()

---

## Framework Support by Chapter

Not all chapters require a deep learning framework. The table below summarizes framework requirements:

| Chapter Range | Framework | Rationale |
|---|---|---|
| 2–5 | None (NumPy only) | Tabular Q-tables; no neural networks |
| 6 (tile coding) | None (NumPy only) | Linear function approximation with tile coding |
| 6 (DQN onward) | TensorFlow 2 **and** PyTorch | Neural network Q-functions |
| 7–10 | TensorFlow 2 **and** PyTorch | Policy networks, actor-critic networks |
| 11 | None (NumPy only) | Evolution Strategies and ARS are gradient-free |
| 12–16 | TensorFlow 2 **and** PyTorch (except Ch 16 VI) | Deep networks for Atari, board games, imitation learning |

Sources: [README.md:14-18](), [README.md:37-49]()

---

## Sub-page Index

| Sub-page | Coverage |
|---|---|
| [§3.1 Common Agent Implementation Pattern](#3.1) | `Agent` class interface, `play_episode`, training/testing loop |
| [§3.2 Tabular Methods (Ch 2–5)](#3.2) | Bellman solvers, DP, Monte Carlo, TD (SARSA, QL, SARSA-λ) |
| [§3.3 Function Approximation and DQN (Ch 6)](#3.3) | Tile coding, DQN, DoubleDQN, DuelDQN |
| [§3.4 Policy Gradient Methods (Ch 7)](#3.4) | VPG, VPGwBaseline, OffPolicyVPG, OffPolicyVPGwBaseline |
| [§3.5 Actor-Critic Methods (Ch 8)](#3.5) | QAC, AdvantageAC, EligibilityTraceAC, PPO, NPG, TRPO, OffPAC |
| [§3.6 Continuous Control (Ch 9)](#3.6) | DDPG, TD3 |
| [§3.7 Maximum Entropy RL (Ch 10)](#3.7) | SQL, SACwoA, SACwA (discrete and continuous) |
| [§3.8 Gradient-Free Methods (Ch 11)](#3.8) | ES, ARS |
| [§3.9 Distributional RL (Ch 12)](#3.9) | CategoricalDQN, QR-DQN, IQN |
| [§3.10 Advanced Topics (Ch 13–16)](#3.10) | UCB/MAB, AlphaZero, BehaviorClone, GAIL, POMDP Value Iteration |

---

# Page: Common Agent Implementation Pattern

# Common Agent Implementation Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb)
- [en2024/code/CliffWalking-v0_Bellman_demo.html](en2024/code/CliffWalking-v0_Bellman_demo.html)
- [en2024/code/CliffWalking-v0_Bellman_demo.ipynb](en2024/code/CliffWalking-v0_Bellman_demo.ipynb)
- [en2024/code/Taxi-v3_QLearning.html](en2024/code/Taxi-v3_QLearning.html)
- [en2024/code/Taxi-v3_QLearning.ipynb](en2024/code/Taxi-v3_QLearning.ipynb)
- [en2024/errata.md](en2024/errata.md)
- [zh2023/errata.md](zh2023/errata.md)

</details>



## Purpose and Scope

This page documents the standard code structure shared across all algorithm implementations in the repository. Every agent notebook — from the simplest tabular Q-learning agent to deep actor-critic agents — follows the same four-method class interface, uses the same `play_episode` driver function, and is wrapped in the same training/testing loop pattern.

This page focuses on the structural skeleton. For details on what specific algorithms compute inside `learn()`, see the algorithm-specific pages: tabular methods ([3.2](#3.2)), function approximation ([3.3](#3.3)), policy gradient ([3.4](#3.4)), actor-critic ([3.5](#3.5)), and so on. For background on the Gym API that agents interact with, see [4.3](#4.3).

---

## The Agent Class Interface

Every agent class exposes exactly four public methods. The class is instantiated once per notebook and reused across all training and testing episodes.

| Method | Signature | Called by | Purpose |
|--------|-----------|-----------|---------|
| `__init__` | `__init__(self, env)` | User, once | Initialize hyperparameters, Q-tables, or neural networks |
| `reset` | `reset(self, mode=None)` | `play_episode` | Prepare for a new episode; set `self.mode` |
| `step` | `step(self, observation, reward, terminated)` | `play_episode` | Select and return an action; trigger learning if training |
| `close` | `close(self)` | `play_episode` | Episode cleanup (typically a no-op) |

The internal `learn()` method is not part of the public interface — it is called from within `step()` when sufficient trajectory data has been accumulated.

**Diagram: Agent Class Interface**

```mermaid
classDiagram
    class Agent {
        +__init__(env)
        +reset(mode)
        +step(observation, reward, terminated) action
        +close()
        -learn()
    }
    class QLearningAgent {
        +gamma
        +learning_rate
        +epsilon
        +action_n
        +q: ndarray
        +trajectory: list
        +reset(mode)
        +step(observation, reward, terminated) action
        +close()
        -learn()
    }
    class ElibilityTraceActorCriticAgent {
        +gamma
        +actor_lambda
        +critic_lambda
        +actor_net: nn.Sequential
        +critic_net: nn.Sequential
        +actor_trace: nn.Sequential
        +critic_trace: nn.Sequential
        +trajectory: list
        +discount: float
        +reset(mode)
        +step(observation, reward, terminated) action
        +close()
        +build_net(input_size, hidden_sizes, output_size, output_activator)
        +update_net(target_net, evaluate_net, target_weight, evaluate_weight)
        -learn()
    }
    Agent <|-- QLearningAgent
    Agent <|-- ElibilityTraceActorCriticAgent
```

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:72-109](), [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:83-188]()

---

## The `mode` Parameter

`reset(mode=None)` is the mechanism that switches agent behavior between training and testing:

- `mode='train'` — Agent initializes `self.trajectory = []`, enables epsilon-greedy or stochastic action selection, and calls `learn()` during `step()`.
- `mode=None` (default, used during testing) — Agent selects greedily (e.g., `argmax` of Q-values), does **not** append to trajectory, and does **not** call `learn()`.

**Example from `QLearningAgent.reset`:**

[en2024/code/Taxi-v3_QLearning.ipynb:80-84]()

**Example from `ElibilityTraceActorCriticAgent.reset`:**

[en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:117-128]()

In `ElibilityTraceActorCriticAgent`, `reset` also zeroes out the eligibility trace networks and resets `self.discount = 1.0`.

---

## The Trajectory Buffer

All agents that learn online accumulate experience into a flat list called `self.trajectory`. Each call to `step()` appends four values:

```
self.trajectory += [observation, reward, terminated, action]
```

After at least two steps (8 entries), `learn()` reads the two most recent transitions by slicing `self.trajectory[-8:]`:

| Index | Value | Description |
|-------|-------|-------------|
| 0 | `state` | Observation at time *t* |
| 1 | `_` | Reward dummy (reward received *before* entering state — unused) |
| 2 | `_` | Terminated dummy (unused) |
| 3 | `action` | Action taken at time *t* |
| 4 | `next_state` | Observation at time *t+1* |
| 5 | `reward` | Reward received on transition *t → t+1* |
| 6 | `terminated` | Whether time *t+1* is terminal |
| 7 | `_` | Next action (unused in Q-learning, used in SARSA-family) |

The `step()` call at the start of every episode receives sentinel values `reward=0.0` and `terminated=False`, which is why the first 4 entries in the buffer are ignored by `learn()`.

**Example from `QLearningAgent.learn`:**

[en2024/code/Taxi-v3_QLearning.ipynb:99-106]()

**Diagram: Trajectory Buffer Layout**

```mermaid
flowchart LR
    subgraph "self.trajectory (last 8 entries)"
        A["[0] state (s_t)"]
        B["[1] _ (dummy reward)"]
        C["[2] _ (dummy terminated)"]
        D["[3] action (a_t)"]
        E["[4] next_state (s_t+1)"]
        F["[5] reward (r_t+1)"]
        G["[6] terminated (done_t+1)"]
        H["[7] next_action (a_t+1)"]
    end
    A --> D
    D --> E
    E --> F
    F --> G
```

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:80-106](), [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:117-185]()

---

## The `play_episode` Function

`play_episode` is defined identically (or near-identically) in every agent notebook. It drives a single episode and returns the total reward and step count.

**Signature:** `play_episode(env, agent, seed=None, mode=None, render=False)`

[en2024/code/Taxi-v3_QLearning.ipynb:142-157]()

**Control flow:**

```mermaid
flowchart TD
    Start["play_episode(env, agent, seed, mode)"]
    Reset["env.reset(seed=seed)
observation, _ = ...
reward, terminated, truncated = 0., False, False"]
    AgentReset["agent.reset(mode=mode)"]
    Loop["while True"]
    Step["action = agent.step(observation, reward, terminated)"]
    Render{"render?"}
    RenderCall["env.render()"]
    CheckDone{"terminated or truncated?"}
    Break["break"]
    EnvStep["observation, reward, terminated, truncated, _
= env.step(action)"]
    Accum["episode_reward += reward
elapsed_steps += 1"]
    Close["agent.close()"]
    Return["return episode_reward, elapsed_steps"]

    Start --> Reset --> AgentReset --> Loop --> Step --> Render
    Render -->|"yes"| RenderCall --> CheckDone
    Render -->|"no"| CheckDone
    CheckDone -->|"yes"| Break --> Close --> Return
    CheckDone -->|"no"| EnvStep --> Accum --> Loop
```

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:142-157]()

**Key design note:** `agent.step()` is called *before* the `terminated` check, and *before* `env.step()`. This means the agent always gets to observe the terminal state and receive the final reward (passed in as `reward` and `terminated` arguments on the *next* call to `step()`). The loop break occurs *after* `agent.step()` processes the terminal signal.

---

## The Outer Training and Testing Loop

The outer loop in each notebook:

1. Runs training episodes via `play_episode(..., mode='train')` until a convergence criterion is met.
2. Runs a fixed number of test episodes via `play_episode(...)` (no `mode` argument → default `None`).
3. Reports mean ± std of test episode rewards.

**Example from `Taxi-v3_QLearning.ipynb`:**

[en2024/code/Taxi-v3_QLearning.ipynb:160-181]()

The training convergence check is environment-specific. For `Taxi-v3`, training stops when the rolling mean reward over the last 200 episodes exceeds the environment's reward threshold (`> 8`). For `Acrobot-v1`, training runs for a fixed number of episodes (36 episodes in the example output).

**Diagram: Full Execution Flow**

```mermaid
flowchart TD
    Init["agent = AgentClass(env)"]
    TrainLabel["logging: ==== train ===="]
    TrainLoop["for episode in itertools.count()"]
    TrainEp["play_episode(env, agent, seed=episode, mode='train')"]
    AppendTrain["episode_rewards.append(episode_reward)"]
    ConvergeCheck{"convergence\ncriterion met?"}
    TestLabel["logging: ==== test ===="]
    TestLoop["for episode in range(N_test)"]
    TestEp["play_episode(env, agent)"]
    AppendTest["episode_rewards.append(episode_reward)"]
    Summary["logging: average ± std"]

    Init --> TrainLabel --> TrainLoop --> TrainEp --> AppendTrain --> ConvergeCheck
    ConvergeCheck -->|"no"| TrainLoop
    ConvergeCheck -->|"yes"| TestLabel --> TestLoop --> TestEp --> AppendTest --> TestLoop
    TestLoop -->|"done"| Summary
```

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:160-181](), [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:191-339]()

---

## Concrete Example: `QLearningAgent`

File: [en2024/code/Taxi-v3_QLearning.ipynb:72-109]()

| Attribute | Value/Type | Role |
|-----------|-----------|------|
| `self.gamma` | `0.99` | Discount factor |
| `self.learning_rate` | `0.2` | TD update step size |
| `self.epsilon` | `0.01` | Epsilon-greedy exploration rate |
| `self.q` | `ndarray (nS × nA)` | Q-table, initialized to zeros |
| `self.trajectory` | `list` | Rolling experience buffer |
| `self.mode` | `str or None` | Set by `reset()` |

**`step()` behavior:**
- In `'train'` mode: selects random action with probability `epsilon`, otherwise `argmax(self.q[observation])`.
- In test mode: always `argmax(self.q[observation])`.
- In `'train'` mode: appends to `self.trajectory`; if `len >= 8`, calls `learn()`.

**`learn()` computation:**
```
v = self.q[next_state].max()
target = reward + gamma * v * (1 - terminated)
td_error = target - self.q[state, action]
self.q[state, action] += learning_rate * td_error
```

---

## Concrete Example: `ElibilityTraceActorCriticAgent`

File: [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:83-188]()

This agent extends the pattern with neural networks and eligibility traces.

| Attribute | Type | Role |
|-----------|------|------|
| `self.actor_net` | `nn.Sequential` | Policy network (softmax output) |
| `self.critic_net` | `nn.Sequential` | State-value network (scalar output) |
| `self.actor_trace` | `nn.Sequential` | Eligibility trace for actor (same structure as `actor_net`) |
| `self.critic_trace` | `nn.Sequential` | Eligibility trace for critic |
| `self.actor_optimizer` | `optim.Adam` | Adam optimizer for actor, lr=0.0001 |
| `self.critic_optimizer` | `optim.Adam` | Adam optimizer for critic, lr=0.0002 |
| `self.discount` | `float` | Current γ^t discount, multiplied by `gamma` each step |
| `self.trajectory` | `list` | Same sliding 8-element buffer |

**`reset()` specifics:** Zeroes all weights of `actor_trace` and `critic_trace` using `weights_init` (via `apply`). Resets `self.discount = 1.0`.

**`learn()` overview:**
1. Compute TD error: `target - critic_net(state)`.
2. Update actor eligibility trace: `γ * actor_lambda * trace + discount * ∇log π(a|s)`.
3. Set actor gradient to `-td_error * trace`, call `actor_optimizer.step()`.
4. Update critic eligibility trace: `γ * critic_lambda * trace + ∇V(s)`.
5. Set critic gradient to `-td_error * trace`, call `critic_optimizer.step()`.

[en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:151-185]()

**Diagram: Data Flow Through ElibilityTraceActorCriticAgent**

```mermaid
flowchart LR
    OBS["observation\n(numpy array)"]
    S_T["torch.as_tensor\n→ state_tensor"]
    ACTOR["actor_net\n(nn.Sequential\n+ Softmax)"]
    DIST["distributions.Categorical\n(prob_tensor)"]
    ACT["action\n(int)"]
    TRAJ["self.trajectory\n(sliding list)"]
    LEARN["learn()"]
    TD["td_error\n= target - V(s)"]
    ATRACE["actor_trace\n(eligibility trace params)"]
    CTRACE["critic_trace\n(eligibility trace params)"]
    AOPT["actor_optimizer\n(Adam)"]
    COPT["critic_optimizer\n(Adam)"]
    CRITIC["critic_net\n(nn.Sequential)"]

    OBS --> S_T --> ACTOR --> DIST --> ACT
    ACT --> TRAJ
    TRAJ -->|"len >= 8"| LEARN
    LEARN --> CRITIC --> TD
    TD --> ATRACE --> AOPT
    TD --> CTRACE --> COPT
```

Sources: [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:83-188]()

---

## Summary: What Varies Across Agents

The pattern is uniform. What varies is entirely within `__init__` and `learn()`:

| Component | Tabular agents | Deep RL agents |
|-----------|---------------|----------------|
| State representation | Integer index into Q-table | Float tensor → neural network |
| Hyperparameters | `gamma`, `epsilon`, `learning_rate` | `gamma`, `lambda`, optimizer lr |
| `learn()` computation | Array indexing + TD update | Backprop + trace update |
| `reset()` extras | None | Zero eligibility traces, reset discount |
| `close()` | `pass` | `pass` |
| `build_net` | Not present | Present; constructs `nn.Sequential` |

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:72-181](), [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb:83-339]()

---

# Page: Tabular Methods (Chapters 2–5)

# Tabular Methods (Chapters 2–5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/code/CliffWalking-v0_Bellman_demo.html](en2024/code/CliffWalking-v0_Bellman_demo.html)
- [en2024/code/CliffWalking-v0_Bellman_demo.ipynb](en2024/code/CliffWalking-v0_Bellman_demo.ipynb)
- [en2024/code/Taxi-v3_QLearning.html](en2024/code/Taxi-v3_QLearning.html)
- [en2024/code/Taxi-v3_QLearning.ipynb](en2024/code/Taxi-v3_QLearning.ipynb)
- [zh2023/code.md](zh2023/code.md)

</details>



This page documents the tabular reinforcement learning implementations covering Chapters 2 through 5 of the book. All agents in this section maintain explicit lookup tables (arrays) indexed by state or state-action pairs — no function approximation is used. The four chapters progress from exact Bellman solvers, through dynamic programming, to sample-based Monte Carlo and temporal-difference methods.

For the common `Agent` class interface and `play_episode` training loop shared by all agents, see [3.1](#3.1). For function approximation and deep RL extensions, see [3.3](#3.3).

---

## Chapter Map

The following diagram maps each chapter to its Gym environment, the type of methods introduced, and the primary notebook files.

**Chapter-to-File Map for Tabular Methods**

```mermaid
graph TD
    CH2["Chapter 2\nBellman Equations"]
    CH3["Chapter 3\nDynamic Programming"]
    CH4["Chapter 4\nMonte Carlo"]
    CH5["Chapter 5\nTemporal Difference"]

    CH2 --> ENV2["CliffWalking-v0\n(48 states, 4 actions)"]
    CH3 --> ENV3["FrozenLake-v1\n(16 states, 4 actions)"]
    CH4 --> ENV4["Blackjack-v1\n(32x11x2 state space)"]
    CH5 --> ENV5["Taxi-v3\n(500 states, 6 actions)"]

    ENV2 --> NB2A["CliffWalking-v0_ClosedForm.ipynb"]
    ENV2 --> NB2B["CliffWalking-v0_Bellman_demo.ipynb"]

    ENV3 --> NB3A["FrozenLake-v1_ClosedForm.ipynb"]
    ENV3 --> NB3B["FrozenLake-v1_DP_demo.ipynb"]

    ENV4 --> NB4A["Blackjack-v1_ClosedForm.ipynb"]
    ENV4 --> NB4B["Blackjack-v1_MonteCarlo_demo.ipynb"]

    ENV5 --> NB5A["Taxi-v3_ClosedForm.ipynb"]
    ENV5 --> NB5B["Taxi-v3_SARSA_demo.ipynb"]
    ENV5 --> NB5C["Taxi-v3_ExpectedSARSA.ipynb"]
    ENV5 --> NB5D["Taxi-v3_QLearning.ipynb"]
    ENV5 --> NB5E["Taxi-v3_DoubleQLearning.ipynb"]
    ENV5 --> NB5F["Taxi-v3_SARSALambda.ipynb"]
```

Sources: [README.md:31-36](), [zh2023/code.md:11-41]()

---

## Chapter 2 — Bellman Equations (CliffWalking-v0)

Chapter 2 uses `CliffWalking-v0` to demonstrate exact Bellman equation solving. Because the full transition model `env.P[state][action]` is accessible from the Gym environment, both expectation and optimality equations can be solved directly — no sampling needed.

### `evaluate_bellman`

Solves the **Bellman expectation equation** for a given policy using linear algebra.

- Constructs an `(nS × nS)` matrix `a` and vector `b` from the policy and transition model.
- Calls `np.linalg.solve(a, b)` to get state values `v`.
- Derives action values `q` from `v` using a second pass over `env.P`.

Signature: `evaluate_bellman(env, policy, gamma=1., verbose=True) → (v, q)`

[en2024/code/CliffWalking-v0_Bellman_demo.ipynb:81-101]()

### `optimal_bellman`

Solves the **Bellman optimality equation** as a linear program using `scipy.optimize.linprog`.

- Builds transition matrix `p` (shape `nS × nA × nS`) and reward matrix `r` (shape `nS × nA`).
- Sets up LP inequality constraints: `γ·P·v - v ≤ -r` (over all state-action pairs).
- Calls `scipy.optimize.linprog(..., method='highs-ipm')`.
- Recovers optimal Q-values as `q = r + γ · p · v`.

Signature: `optimal_bellman(env, gamma=1., verbose=True) → (v, q)`

[en2024/code/CliffWalking-v0_Bellman_demo.ipynb:508-530]()

**Data flow through the two Bellman solvers:**

```mermaid
flowchart LR
    ENV["env.P\nenv.nS\nenv.nA"]
    POLICY["policy\nnS x nA array"]

    subgraph "evaluate_bellman"
        EB1["Build matrix a\nvector b from env.P + policy"]
        EB2["np.linalg.solve(a, b)\n→ v"]
        EB3["Compute q from v\n+ env.P"]
    end

    subgraph "optimal_bellman"
        OB1["Build p tensor\nr matrix from env.P"]
        OB2["scipy.optimize.linprog\nmethod=highs-ipm\n→ v"]
        OB3["q = r + gamma * p @ v"]
    end

    ENV --> EB1
    POLICY --> EB1
    EB1 --> EB2
    EB2 --> EB3
    EB3 --> OUT1["state values v\naction values q"]

    ENV --> OB1
    OB1 --> OB2
    OB2 --> OB3
    OB3 --> OUT2["optimal v\noptimal q"]
```

Sources: [en2024/code/CliffWalking-v0_Bellman_demo.ipynb:81-101](), [en2024/code/CliffWalking-v0_Bellman_demo.ipynb:508-530]()

---

## Chapter 3 — Dynamic Programming (FrozenLake-v1)

Chapter 3 uses `FrozenLake-v1` (stochastic transitions) to demonstrate the classic DP algorithms. Like Chapter 2, these methods use `env.P` directly. The key difference is that DP methods iterate rather than solving a system exactly.

### Algorithms Implemented

| Algorithm | Notebook function | Update rule |
|---|---|---|
| Policy Evaluation | defined in `FrozenLake-v1_DP_demo.ipynb` | Iterative Bellman expectation sweeps over all states |
| Policy Improvement | defined in `FrozenLake-v1_DP_demo.ipynb` | Greedy action selection from current `v` |
| Policy Iteration | defined in `FrozenLake-v1_DP_demo.ipynb` | Alternating evaluation + improvement until convergence |
| Value Iteration | defined in `FrozenLake-v1_DP_demo.ipynb` | Single-pass Bellman optimality update per sweep |

All four functions accept `env` (with accessible `env.P`) and a discount factor `gamma`. Policy iteration returns a deterministic optimal policy; value iteration returns the optimal value function from which the policy is derived by argmax.

Sources: [zh2023/code.md:17-27](), [README.md:34]()

---

## Chapter 4 — Monte Carlo (Blackjack-v1)

Chapter 4 uses `Blackjack-v1` to introduce **sample-based** policy evaluation and control. Unlike Chapters 2–3, these methods have no access to `env.P` and must learn from episodes.

### Algorithms Implemented

| Method | Notebook cell | Notes |
|---|---|---|
| On-policy MC evaluation | `Blackjack-v1_MonteCarlo_demo.ipynb` | Averages returns per state |
| MC with exploring starts | `Blackjack-v1_MonteCarlo_demo.ipynb` | Every state-action pair explored at episode start |
| On-policy MC (soft policy) | `Blackjack-v1_MonteCarlo_demo.ipynb` | ε-soft policy throughout |
| Importance sampling evaluation | `Blackjack-v1_MonteCarlo_demo.ipynb` | Off-policy; weights returns by `π/b` |
| Off-policy MC control | `Blackjack-v1_MonteCarlo_demo.ipynb` | Importance sampling with soft behavior policy |

The MC implementations do not follow the standard `Agent` class interface (no `step`/`learn` per timestep). Instead, they collect full episodes and perform batch updates.

Sources: [zh2023/code.md:28-34](), [README.md:35]()

---

## Chapter 5 — Temporal Difference Learning (Taxi-v3)

Chapter 5 uses `Taxi-v3` to introduce **TD learning** — online, per-step updates that combine the sampling of MC with the bootstrapping of DP. All five agents implement the standard `Agent` interface (`reset`, `step`, `close`, `learn`). See [3.1](#3.1) for the full interface contract.

### Environment: Taxi-v3

| Property | Value |
|---|---|
| `observation_space` | `Discrete(500)` |
| `action_space` | `Discrete(6)` |
| `reward_threshold` | 8 |
| `_max_episode_steps` | 200 |

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:39-55]()

### TD Agent Overview

```mermaid
graph LR
    subgraph "All TD Agents"
        QT["self.q\nnp.zeros(nS x nA)\nQ-table"]
        GAMMA["self.gamma\ndiscount factor"]
        LR["self.learning_rate\nstep size alpha"]
        EPS["self.epsilon\nexploration rate"]
    end

    subgraph "Agent Methods"
        RESET["reset(mode)\ninitialize self.trajectory"]
        STEP["step(observation, reward, terminated)\nappend to trajectory\ncall learn()"]
        LEARN["learn()\nextract window from trajectory\ncompute TD error\nupdate self.q"]
        CLOSE["close()\nno-op"]
    end

    QT --> LEARN
    GAMMA --> LEARN
    LR --> LEARN
    EPS --> STEP
```

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:72-109]()

### `QLearningAgent`

The `QLearningAgent` is the reference TD implementation in `Taxi-v3_QLearning.ipynb`.

**Key attributes:**
- `self.q`: `np.zeros((env.observation_space.n, env.action_space.n))` — the Q-table
- `self.gamma = 0.99`
- `self.learning_rate = 0.2`
- `self.epsilon = 0.01`

**`step` behavior:**
- In `'train'` mode: selects a random action with probability `epsilon`, otherwise `argmax(q[observation])`.
- Appends `[observation, reward, terminated, action]` to `self.trajectory`.
- Calls `self.learn()` once `len(self.trajectory) >= 8`.

**`learn` behavior** (off-policy, max-bootstrap):

Extracts the last 8 trajectory entries as `state, _, _, action, next_state, reward, terminated, _`:

```
v = self.q[next_state].max()
target = reward + self.gamma * v * (1. - terminated)
td_error = target - self.q[state, action]
self.q[state, action] += self.learning_rate * td_error
```

[en2024/code/Taxi-v3_QLearning.ipynb:99-106]()

### Five TD Algorithms Compared

| Agent class | File | Update target for `q[s,a]` | On/Off policy |
|---|---|---|---|
| `SARSAAgent` | `Taxi-v3_SARSA_demo.ipynb` | `r + γ·q[s', a']` (next action from policy) | On-policy |
| `ExpectedSARSAAgent` | `Taxi-v3_ExpectedSARSA.ipynb` | `r + γ·Σ_a π(a\|s')·q[s',a]` | On-policy |
| `QLearningAgent` | `Taxi-v3_QLearning.ipynb` | `r + γ·max_a q[s',a]` | Off-policy |
| `DoubleQLearningAgent` | `Taxi-v3_DoubleQLearning.ipynb` | Uses two Q-tables `q1`, `q2`; target uses one to select, other to evaluate | Off-policy |
| `SARSALambdaAgent` | `Taxi-v3_SARSALambda.ipynb` | Eligibility traces `e[s,a]`; updates propagated backward | On-policy |

Sources: [README.md:36](), [zh2023/code.md:35-41]()

### Training Loop

The training loop in `Taxi-v3_QLearning.ipynb` is representative of all TD agents. The `play_episode` function handles one episode:

```
play_episode(env, agent, seed=None, mode=None, render=False) → (episode_reward, elapsed_steps)
```

It calls `agent.reset(mode=mode)`, then alternates `agent.step(observation, reward, terminated)` and `env.step(action)` until `terminated or truncated`.

The outer training loop iterates with `itertools.count()` until a rolling 200-episode mean reward exceeds the threshold (8.0 for `Taxi-v3`).

[en2024/code/Taxi-v3_QLearning.ipynb:142-181]()

**End-to-end TD training flow:**

```mermaid
sequenceDiagram
    participant Loop as "Training Loop"
    participant PE as "play_episode()"
    participant Env as "gym.make(Taxi-v3)"
    participant Agent as "QLearningAgent"

    Loop->>PE: "call play_episode(env, agent, seed, mode=train)"
    PE->>Agent: "reset(mode=train)"
    PE->>Env: "env.reset(seed=seed)"
    loop "each step"
        PE->>Agent: "step(observation, reward, terminated)"
        Agent->>Agent: "append to self.trajectory"
        Agent->>Agent: "learn() if len(trajectory) >= 8"
        PE->>Env: "env.step(action)"
    end
    PE->>Agent: "close()"
    PE-->>Loop: "episode_reward, elapsed_steps"
    Loop->>Loop: "check mean(last 200) > 8.0"
```

Sources: [en2024/code/Taxi-v3_QLearning.ipynb:142-181]()

---

## SARSA(λ) and Eligibility Traces

`SARSALambdaAgent` in `Taxi-v3_SARSALambda.ipynb` extends SARSA with eligibility traces. The key additions are:

- `self.lambda_`: trace decay parameter (typically 0.6–0.9)
- `self.e`: eligibility trace table, same shape as `self.q`

On each step:
1. Compute the TD error `δ = r + γ·q[s',a'] - q[s,a]`
2. Increment `e[s,a] += 1`
3. Update all entries: `q += lr · δ · e` and `e *= γ · lambda_`

This propagates the current TD error backward to all recently visited state-action pairs, weighted by `e`.

Sources: [zh2023/code.md:41](), [README.md:36]()

---

## Double Q-Learning

`DoubleQLearningAgent` in `Taxi-v3_DoubleQLearning.ipynb` uses two independent Q-tables `q1` and `q2` to reduce maximization bias:

- Action selection: `argmax(q1[s'] + q2[s'])`
- Target value: on each update, randomly pick one table to select the action, use the other to evaluate it

This removes the systematic overestimation introduced by the `max` operator in standard Q-learning.

Sources: [zh2023/code.md:40](), [README.md:36]()

---

## ClosedForm Notebooks

Each chapter includes a `_ClosedForm.ipynb` notebook that analyzes the environment and derives an optimal (or known good) policy analytically, before training any agent. These are separate from the agent training notebooks:

| Chapter | ClosedForm file | Purpose |
|---|---|---|
| 2 | `CliffWalking-v0_ClosedForm.ipynb` | Inspect state/action spaces, transition structure |
| 3 | `FrozenLake-v1_ClosedForm.ipynb` | Inspect transition probabilities |
| 4 | `Blackjack-v1_ClosedForm.ipynb` | Analyze card game probability structure |
| 5 | `Taxi-v3_ClosedForm.ipynb` | Visualize state encoding and reward structure |

Sources: [README.md:31-36](), [zh2023/code.md:11-16]()

---

# Page: Function Approximation and DQN (Chapter 6)

# Function Approximation and DQN (Chapter 6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



## Purpose and Scope

This page documents the Chapter 6 code implementations, which cover function approximation methods for reinforcement learning applied to the `MountainCar-v0` environment. The implementations progress from linear function approximation using tile coding (SARSA, SARSA-λ) to deep Q-network variants (DQN, Double DQN, Dueling DQN). Each deep RL agent is provided in both TensorFlow and PyTorch.

For the tabular methods that precede this chapter, see [Tabular Methods (Chapters 2–5)](#3.2). For the policy gradient methods that follow, see [Policy Gradient Methods (Chapter 7)](#3.4). For the standard agent interface shared across all implementations, see [Common Agent Implementation Pattern](#3.1).

---

## Environment: MountainCar-v0

`MountainCar-v0` is the test environment for all Chapter 6 agents. Unlike the discrete-state environments in earlier chapters, `MountainCar-v0` has a **continuous two-dimensional observation space**, which makes tabular Q-tables infeasible and motivates function approximation.

| Property | Value |
|---|---|
| Observation space | `Box([-1.2, -0.07], [0.6, 0.07])` — position, velocity |
| Action space | `Discrete(3)` — push left (0), no push (1), push right (2) |
| Reward per step | -1 (until goal) |
| Episode termination | Car reaches position ≥ 0.45, or 200 steps elapsed |

The closed-form analysis notebook (`en2024/code/MountainCar-v0_ClosedForm.ipynb`) demonstrates the environment API and provides a hand-coded policy baseline before learning agents are introduced.

Sources: [README.md:37](), [zh2023/code.md:42-46]()

---

## Chapter 6 File Inventory

**File naming convention:** Tabular function approximation notebooks are unpaired; deep RL notebooks come in `_tf` (TensorFlow) and `_torch` (PyTorch) pairs. All notebooks have a companion `.html` file for browser viewing.

| Algorithm | File(s) |
|---|---|
| Closed-form analysis | `en2024/code/MountainCar-v0_ClosedForm.ipynb` |
| SARSA (tile coding) | `en2024/code/MountainCar-v0_SARSA.ipynb` |
| SARSA-λ (tile coding) | `en2024/code/MountainCar-v0_SARSAlambda.ipynb` |
| DQN | `en2024/code/MountainCar-v0_DQN_tf.ipynb` · `_torch.ipynb` |
| Double DQN | `en2024/code/MountainCar-v0_DoubleDQN_tf.ipynb` · `_torch.ipynb` |
| Dueling DQN | `en2024/code/MountainCar-v0_DuelDQN_tf.ipynb` · `_torch.ipynb` |

Sources: [README.md:37](), [zh2023/code.md:42-55]()

---

## Algorithm Progression

**Algorithm progression for Chapter 6:**

```mermaid
graph LR
  A["MountainCar-v0\n(continuous state)"]
  B["Tile Coding\nencode_state()"]
  C["Linear Weights\nSARSAAgent"]
  D["SARSA-lambda\nSARSALambdaAgent"]
  E["Neural Network\nDQN / DoubleDQN / DuelDQN"]
  F["Experience Replay\nReplayBuffer"]
  G["Target Network\ntarget_net"]

  A --> B
  B --> C
  C --> D
  A --> E
  E --> F
  E --> G
```

Sources: [README.md:37](), [zh2023/code.md:42-55]()

---

## Linear Function Approximation with Tile Coding

Tile coding converts a continuous state vector into a binary feature vector by dividing the state space into overlapping grids (tilings). The Q-value for a state-action pair is then a dot product of the feature vector with a learned weight vector.

### Tile Coding Implementation

The tile coding logic is implemented in `en2024/code/MountainCar-v0_SARSA.ipynb` (code listing 6-3 in the Chinese edition). It takes the two-dimensional observation (position, velocity) and maps it to a set of active tile indices. Key parameters include the number of tilings and the resolution of each tiling.

### SARSA with Tile Coding

**File:** `en2024/code/MountainCar-v0_SARSA.ipynb`

The agent (code listing 6-4) follows the standard agent interface described in page [3.1](#3.1):

| Method | Role |
|---|---|
| `reset()` | Selects an initial ε-greedy action from the encoded state |
| `step(reward, next_state, done)` | Applies the SARSA update to the weight vector |
| `learn()` | Weight update is integrated into `step()` |

The SARSA update uses the TD error computed from consecutive (state, action, reward, next-state, next-action) tuples. Weights are stored as a 2D array indexed by `[tile_index, action]`.

**SARSA weight update:**

```
w[active_tiles, action] += alpha * td_error
```

where `td_error = reward + gamma * Q(next_state, next_action) - Q(state, action)`.

### SARSA-λ with Tile Coding

**File:** `en2024/code/MountainCar-v0_SARSAlambda.ipynb`

The SARSA-λ agent (code listing 6-5) extends SARSA with eligibility traces. An eligibility trace array `z` (same shape as the weight array) accumulates credit for recently visited tiles and decays by `gamma * lambda` at each step.

**Eligibility trace update:**

```
z = gamma * lambda * z
z[active_tiles, action] += 1
w += alpha * td_error * z
```

Sources: [zh2023/code.md:42-46]()

---

## Deep Q-Networks

The transition from tile coding to deep networks introduces two major structural components: **experience replay** and a **target network**. All three DQN variants share these components.

### Experience Replay

**File:** `en2024/code/MountainCar-v0_DQN_tf.ipynb` (code listing 6-6)

A replay buffer stores transitions `(state, action, reward, next_state, done)` up to a fixed capacity. During training, mini-batches are sampled uniformly at random to break temporal correlations.

Key attributes of the replay buffer class:

| Attribute | Purpose |
|---|---|
| `capacity` | Maximum number of stored transitions |
| `memory` | Underlying storage (commonly a deque or circular buffer) |
| `sample(batch_size)` | Returns a random mini-batch of transitions |

### DQN with Target Network

**Files:** `en2024/code/MountainCar-v0_DQN_tf.ipynb`, `en2024/code/MountainCar-v0_DQN_torch.ipynb` (code listings 6-7, 6-8)

The DQN agent maintains two networks with identical architecture:

| Network | Role |
|---|---|
| `evaluate_net` (online network) | Updated at every learning step |
| `target_net` | Periodically copied from `evaluate_net`; provides stable TD targets |

**DQN TD target:**

```
target = reward + gamma * max_a' target_net(next_state)[a']
```

The target network weights are copied from the online network every `update_freq` steps, not via soft update.

**DQN architecture (both frameworks):**

```mermaid
graph TD
  I["state input\n(2-dim)"]
  H1["Dense layer\n(64 units, ReLU)"]
  H2["Dense layer\n(64 units, ReLU)"]
  O["Output layer\n(3 units, linear)\nQ-values per action"]

  I --> H1
  H1 --> H2
  H2 --> O
```

Sources: [zh2023/code.md:47-49]()

### Double DQN

**Files:** `en2024/code/MountainCar-v0_DoubleDQN_tf.ipynb`, `en2024/code/MountainCar-v0_DoubleDQN_torch.ipynb` (code listings 6-9, 6-10)

Double DQN modifies only the target computation in the `learn()` method. The online network selects the best next action; the target network evaluates it. This decoupling reduces overestimation of Q-values.

**Double DQN TD target:**

```
best_action = argmax_a' evaluate_net(next_state)[a']
target = reward + gamma * target_net(next_state)[best_action]
```

The network architecture and replay buffer are identical to standard DQN.

Sources: [zh2023/code.md:50-51]()

### Dueling DQN

**Files:** `en2024/code/MountainCar-v0_DuelDQN_tf.ipynb`, `en2024/code/MountainCar-v0_DuelDQN_torch.ipynb` (code listings 6-11 through 6-14)

Dueling DQN introduces a **separate network architecture** that decomposes Q-values into a state value stream and an advantage stream.

**Dueling network architecture:**

```mermaid
graph TD
  I["state input\n(2-dim)"]
  H["Shared hidden layers"]
  VS["Value stream\nscalar V(s)"]
  AS["Advantage stream\nvector A(s,a)"]
  Q["Q(s,a) = V(s) + A(s,a) - mean(A(s,:))"]

  I --> H
  H --> VS
  H --> AS
  VS --> Q
  AS --> Q
```

The mean-subtraction in the combination layer prevents unidentifiability between V and A.

The network class (`DuelingNet` or equivalent) is defined separately from the agent class. The agent class (`DuelingDqnAgent`) uses this network for both `evaluate_net` and `target_net`, with the same Double-DQN-style target computation.

**Code listing breakdown for Dueling DQN:**

| Listing | Content | File |
|---|---|---|
| 6-11 | Dueling network class (TF) | `MountainCar-v0_DuelDQN_tf.ipynb` |
| 6-12 | Dueling network class (PyTorch) | `MountainCar-v0_DuelDQN_torch.ipynb` |
| 6-13 | Dueling DQN agent (TF) | `MountainCar-v0_DuelDQN_tf.ipynb` |
| 6-14 | Dueling DQN agent (PyTorch) | `MountainCar-v0_DuelDQN_torch.ipynb` |

Sources: [zh2023/code.md:52-55]()

---

## Agent Code Structure Across Variants

**Code entity map: Chapter 6 agents and their key components:**

```mermaid
graph LR
  subgraph "MountainCar-v0_SARSA.ipynb"
    TC["tile_coding()"]
    SA["SARSAAgent\n- weights: ndarray\n- reset()\n- step()"]
  end

  subgraph "MountainCar-v0_SARSAlambda.ipynb"
    SLA["SARSALambdaAgent\n- weights: ndarray\n- traces: ndarray\n- reset()\n- step()"]
  end

  subgraph "MountainCar-v0_DQN_tf / _torch.ipynb"
    RB["ReplayBuffer\n- memory\n- store()\n- sample()"]
    DQNA["DqnAgent\n- evaluate_net\n- target_net\n- reset()\n- step()\n- learn()"]
  end

  subgraph "MountainCar-v0_DoubleDQN_tf / _torch.ipynb"
    DDQNA["DoubleDqnAgent\n- evaluate_net\n- target_net\n- learn() [modified]"]
  end

  subgraph "MountainCar-v0_DuelDQN_tf / _torch.ipynb"
    DN["DuelingNet\n- value_stream\n- advantage_stream\n- forward()"]
    DUELA["DuelingDqnAgent\n- evaluate_net: DuelingNet\n- target_net: DuelingNet\n- learn()"]
  end

  TC --> SA
  RB --> DQNA
  DQNA --> DDQNA
  DN --> DUELA
  RB --> DUELA
```

Sources: [zh2023/code.md:42-55](), [README.md:37]()

---

## TensorFlow vs PyTorch Implementation Differences

The `_tf` and `_torch` variants implement the same algorithms. The structural differences are framework-specific:

| Concern | TensorFlow (`_tf`) | PyTorch (`_torch`) |
|---|---|---|
| Network definition | `tf.keras.Sequential` or subclass of `tf.keras.Model` | Subclass of `torch.nn.Module` with `forward()` |
| Loss computation | Inside `tf.GradientTape()` context | Standard `loss.backward()` call |
| Target network copy | `target_net.set_weights(evaluate_net.get_weights())` | `target_net.load_state_dict(evaluate_net.state_dict())` |
| Gradient application | `optimizer.apply_gradients(zip(grads, vars))` | `optimizer.step()` |

Both variants share the same `ReplayBuffer` logic and the same agent interface (`reset`, `step`, `learn`).

Sources: [README.md:37](), [zh2023/code.md:47-55]()

---

## Training Loop Pattern

All Chapter 6 agents use the standard `play_episode` / outer training loop pattern described in [Common Agent Implementation Pattern](#3.1). For the deep RL agents, the `step()` method appends to the replay buffer and calls `learn()` once the buffer contains enough samples. The target network sync occurs every `update_freq` environment steps.

```
for episode in range(num_episodes):
    state, _ = env.reset()
    agent.reset(state)
    while True:
        action = agent.last_action
        next_state, reward, terminated, truncated, _ = env.step(action)
        done = terminated or truncated
        agent.step(reward, next_state, done)   # stores to replay buffer, may call learn()
        if done:
            break
```

Sources: [zh2023/code.md:42-55](), [README.md:37]()

---

# Page: Policy Gradient Methods (Chapter 7)

# Policy Gradient Methods (Chapter 7)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



This page documents the policy gradient algorithm implementations from Chapter 7 of the *Reinforcement Learning: Theory and Python Implementation* book. All implementations target the `CartPole-v0` environment and cover four algorithm variants — VPG, VPGwBaseline, OffPolicyVPG, and OffPolicyVPGwBaseline — each provided in both TensorFlow and PyTorch.

For the preceding chapter's value-based deep RL approaches, see [Function Approximation and DQN (Chapter 6)](#3.3). For actor-critic methods that extend these ideas, see [Actor-Critic Methods (Chapter 8)](#3.5). For the common agent interface pattern shared by all implementations, see [Common Agent Implementation Pattern](#3.1).

---

## Environment: CartPole-v0

Chapter 7 uses `CartPole-v0` as its training environment. The closed-form analysis is provided in `en2024/code/CartPole-v0_ClosedForm.ipynb`.

| Property | Value |
|---|---|
| Observation space | `Box(4,)` — cart position, cart velocity, pole angle, pole angular velocity |
| Action space | `Discrete(2)` — push left (0), push right (1) |
| Episode termination | Pole angle > 12°, cart position > ±2.4, or 200 steps reached |
| Reward | +1 per step survived |
| Goal | Maximize episode length |

Because the action space is discrete and the state is low-dimensional, `CartPole-v0` is well-suited for demonstrating policy parameterization with a small softmax network. There is no need for experience replay or target networks.

Sources: [README.md:38]()

---

## Algorithm Overview

Four policy gradient variants are implemented in this chapter. Each is a distinct file pair (`_tf.ipynb` / `_torch.ipynb`).

| Algorithm | On/Off Policy | Baseline | Files |
|---|---|---|---|
| VPG | On-policy | No | `CartPole-v0_VPG_tf.ipynb`, `CartPole-v0_VPG_torch.ipynb` |
| VPGwBaseline | On-policy | Yes (value network) | `CartPole-v0_VPGwBaseline_tf.ipynb`, `CartPole-v0_VPGwBaseline_torch.ipynb` |
| OffPolicyVPG | Off-policy | No | `CartPole-v0_OffPolicyVPG_tf.ipynb`, `CartPole-v0_OffPolicyVPG_torch.ipynb` |
| OffPolicyVPGwBaseline | Off-policy | Yes (value network) | `CartPole-v0_OffPolicyVPGwBaseline_tf.ipynb`, `CartPole-v0_OffPolicyVPGwBaseline_torch.ipynb` |

Sources: [README.md:38](), [zh2023/code.md:56-63]()

---

## File Organization

**Chapter 7 file listing (en2024/code/):**

```
CartPole-v0_ClosedForm.ipynb          # Environment analysis, closed-form solution
CartPole-v0_VPG_tf.ipynb              # VPG, TensorFlow
CartPole-v0_VPG_tf.html
CartPole-v0_VPG_torch.ipynb           # VPG, PyTorch
CartPole-v0_VPG_torch.html
CartPole-v0_VPGwBaseline_tf.ipynb     # VPG with baseline, TensorFlow
CartPole-v0_VPGwBaseline_tf.html
CartPole-v0_VPGwBaseline_torch.ipynb  # VPG with baseline, PyTorch
CartPole-v0_VPGwBaseline_torch.html
CartPole-v0_OffPolicyVPG_tf.ipynb     # Off-policy VPG, TensorFlow
CartPole-v0_OffPolicyVPG_tf.html
CartPole-v0_OffPolicyVPG_torch.ipynb  # Off-policy VPG, PyTorch
CartPole-v0_OffPolicyVPG_torch.html
CartPole-v0_OffPolicyVPGwBaseline_tf.ipynb
CartPole-v0_OffPolicyVPGwBaseline_tf.html
CartPole-v0_OffPolicyVPGwBaseline_torch.ipynb
CartPole-v0_OffPolicyVPGwBaseline_torch.html
```

Each algorithm has a paired `.html` pre-rendered export for browser viewing without running the notebook.

Sources: [README.md:38](), [zh2023/code.md:56-63]()

---

## Algorithm Architecture

### Vanilla Policy Gradient (VPG)

VPG is the foundational on-policy algorithm in this chapter. The agent parameterizes a stochastic policy `π(a|s; θ)` using a neural network and updates `θ` by gradient ascent on the expected return.

**Update rule (policy gradient theorem):**

The gradient estimator used is:

```
∇J(θ) ≈ Σ_t [ ∇ log π(a_t | s_t; θ) · G_t ]
```

where `G_t` is the discounted return from time step `t`.

**Key implementation characteristics:**

- Collects a **complete episode** before any parameter update (Monte Carlo return estimation).
- The policy network outputs a probability distribution over actions (softmax output for `Discrete(2)`).
- No separate value network.
- The agent stores `(state, action, reward)` tuples for the entire trajectory.

**Diagram: VPG Data Flow**

```mermaid
flowchart TD
    E["CartPole-v0\nenv.step()"] -->|"obs, reward, done"| BUF["Trajectory Buffer\n(states, actions, rewards)"]
    BUF -->|"G_t = Σ γ^k r_{t+k}"| RET["Discounted Returns\nG_t"]
    RET -->|"Σ log π(a_t|s_t) * G_t"| LOSS["Policy Loss\n-E[log π * G]"]
    LOSS -->|"∇θ"| NET["Policy Network\nActorNet"]
    NET -->|"π(a|s; θ)"| ACT["Action Selection\nstep()"]
    ACT --> E
```

Sources: [README.md:38](), [zh2023/code.md:56-57]()

---

### VPG with Baseline (VPGwBaseline)

This variant adds a separate **value network** (critic) to serve as a baseline, reducing variance in the policy gradient estimate without introducing bias.

**Update rule:**

```
∇J(θ) ≈ Σ_t [ ∇ log π(a_t | s_t; θ) · (G_t - V(s_t; w)) ]
```

The quantity `G_t - V(s_t; w)` is the **advantage estimate**. The value network `V(s; w)` is trained by minimizing mean squared error against the Monte Carlo returns.

**Key implementation characteristics:**

- Two networks: a **policy network** (`ActorNet`) and a **value network** (`CriticNet` / baseline).
- Both networks are updated after each complete episode.
- The value network is used only to reduce variance; it does not affect action selection.
- The policy update uses the advantage `(G_t - V(s_t))` in place of raw returns `G_t`.

**Diagram: VPGwBaseline Component Structure**

```mermaid
graph TD
    OBS["Observation s_t"] --> ACTOR["Policy Network\nActorNet\noutput: π(a|s; θ)"]
    OBS --> CRITIC["Value Network\nCriticNet\noutput: V(s; w)"]
    ACTOR -->|"sample action"| ACT["a_t"]
    CRITIC -->|"baseline"| ADV["Advantage\nG_t - V(s_t; w)"]
    ADV --> PLOSS["Policy Loss\n-E[log π * advantage]"]
    PLOSS -->|"∇θ"| ACTOR
    RET["Returns G_t"] --> VLOSS["Value Loss\nMSE(G_t, V(s_t; w))"]
    VLOSS -->|"∇w"| CRITIC
    RET --> ADV
```

Sources: [zh2023/code.md:58-59]()

---

### Off-Policy VPG (OffPolicyVPG)

Off-policy VPG uses **importance sampling** to reuse trajectories collected under a different (behavior) policy `β`. This enables learning from a replay buffer of past experience.

**Update rule with importance sampling:**

```
∇J(θ) ≈ Σ_t [ (π(a_t|s_t; θ) / β(a_t|s_t)) · ∇ log π(a_t|s_t; θ) · G_t ]
```

The ratio `π / β` is the importance weight that corrects for the distribution mismatch.

**Key implementation characteristics:**

- The agent maintains a **replay buffer** of `(state, action, reward)` trajectories collected from the behavior policy.
- The behavior policy `β` is typically a past version of the current policy, or an ε-greedy variant.
- Importance weights are clipped to prevent high-variance updates.
- Because experience can be reused, this variant is more sample-efficient than plain VPG.

---

### Off-Policy VPG with Baseline (OffPolicyVPGwBaseline)

Combines importance sampling with the variance-reduction baseline from VPGwBaseline.

**Update rule:**

```
∇J(θ) ≈ Σ_t [ (π/β) · ∇ log π(a_t|s_t; θ) · (G_t - V(s_t; w)) ]
```

Both importance weights and an advantage baseline are applied simultaneously.

---

## Code Entity Map

**Diagram: Chapter 7 File-to-Algorithm Map**

```mermaid
graph LR
    VPG_TF["CartPole-v0_VPG_tf.ipynb"]
    VPG_TORCH["CartPole-v0_VPG_torch.ipynb"]
    VPGB_TF["CartPole-v0_VPGwBaseline_tf.ipynb"]
    VPGB_TORCH["CartPole-v0_VPGwBaseline_torch.ipynb"]
    OFFVPG_TF["CartPole-v0_OffPolicyVPG_tf.ipynb"]
    OFFVPG_TORCH["CartPole-v0_OffPolicyVPG_torch.ipynb"]
    OFFVPGB_TF["CartPole-v0_OffPolicyVPGwBaseline_tf.ipynb"]
    OFFVPGB_TORCH["CartPole-v0_OffPolicyVPGwBaseline_torch.ipynb"]

    VPGAgent["VPGAgent\nActorNet\npolicy loss only"]
    VPGBAgent["VPGwBaselineAgent\nActorNet + CriticNet\nadvantage = G - V"]
    OffVPGAgent["OffPolicyVPGAgent\nActorNet\nimportance weights"]
    OffVPGBAgent["OffPolicyVPGwBaselineAgent\nActorNet + CriticNet\nimportance weights + advantage"]

    VPG_TF --> VPGAgent
    VPG_TORCH --> VPGAgent
    VPGB_TF --> VPGBAgent
    VPGB_TORCH --> VPGBAgent
    OFFVPG_TF --> OffVPGAgent
    OFFVPG_TORCH --> OffVPGAgent
    OFFVPGB_TF --> OffVPGBAgent
    OFFVPGB_TORCH --> OffVPGBAgent
```

Sources: [README.md:38](), [zh2023/code.md:56-63]()

---

## Common Implementation Patterns

All Chapter 7 agents follow the standard repository interface described in [Common Agent Implementation Pattern](#3.1).

| Method | Behavior in Policy Gradient Agents |
|---|---|
| `reset()` | Clears the trajectory buffer |
| `step(observation)` | Samples action from `π(·\|obs; θ)`, stores `(obs, action)` |
| `learn(reward, done)` | Appends reward to buffer; if `done`, computes returns and updates networks |
| `close()` | No-op or releases resources |

**Episode-level training flow:**

```mermaid
sequenceDiagram
    participant L as "Training Loop"
    participant A as "Agent"
    participant E as "CartPole-v0"

    L->>E: "env.reset()"
    E-->>A: "observation s_0"
    loop "each step t"
        A->>A: "step(s_t) → sample a_t from π"
        A->>E: "env.step(a_t)"
        E-->>A: "s_{t+1}, r_t, done"
        A->>A: "learn(r_t, done)"
    end
    note over A: "on done=True: compute G_t,\nupdate ActorNet (and CriticNet)"
    L->>L: "record episode return"
```

Sources: [zh2023/code.md:56-63]()

---

## TensorFlow vs. PyTorch Variants

Each algorithm is implemented in two frameworks. The implementations are algorithmically identical; only the neural network definition and gradient computation differ.

| Aspect | TensorFlow (`_tf.ipynb`) | PyTorch (`_torch.ipynb`) |
|---|---|---|
| Network definition | `tf.keras.Sequential` or `tf.keras.Model` subclass | `torch.nn.Module` subclass |
| Gradient computation | `tf.GradientTape` | `loss.backward()` |
| Optimizer | `tf.keras.optimizers.Adam` | `torch.optim.Adam` |
| Action sampling | `tfp.distributions.Categorical` or manual softmax | `torch.distributions.Categorical` |
| Parameter update | `optimizer.apply_gradients(zip(grads, vars))` | `optimizer.step()` |

Both variants produce the same agent interface (`reset`, `step`, `learn`, `close`) and use the same training loop structure.

---

## Relationship to Surrounding Chapters

```mermaid
graph LR
    CH6["Chapter 6\nDQN / DoubleDQN / DuelDQN\nMountainCar-v0\nvalue-based, discrete actions"]
    CH7["Chapter 7\nVPG / VPGwBaseline\nOffPolicyVPG\nCartPole-v0\npolicy gradient, stochastic policy"]
    CH8["Chapter 8\nQAC / AdvantageAC\nEligibilityTraceAC / PPO\nAcrobot-v1\nactor-critic, combined"]

    CH6 -->|"transitions to policy gradient"| CH7
    CH7 -->|"adds critic network"| CH8
```

Chapter 7 introduces **direct policy optimization** as a contrast to the Q-value maximization strategy in Chapter 6. The policy network outputs action probabilities directly, removing the need for an ε-greedy action selection scheme. Chapter 8 builds on this by adding a concurrent critic for bootstrapped value estimates.

Sources: [README.md:37-39]()

---

# Page: Actor-Critic Methods (Chapter 8)

# Actor-Critic Methods (Chapter 8)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb)
- [en2024/errata.md](en2024/errata.md)
- [zh2023/code.md](zh2023/code.md)
- [zh2023/errata.md](zh2023/errata.md)

</details>



## Purpose and Scope

This page documents the actor-critic algorithm implementations from Chapter 8 of the book. All implementations use the `Acrobot-v1` Gym environment and cover seven algorithms: **QAC**, **AdvantageAC**, **EligibilityTraceAC**, **PPO**, **NPG**, **TRPO**, and **OffPAC**. Each algorithm is provided in both TensorFlow and PyTorch variants.

This chapter is the direct continuation of Policy Gradient Methods (see [page 3.4](#3.4)). For deterministic policy gradient algorithms (DDPG, TD3) applied to continuous action spaces, see [page 3.6](#3.6).

---

## Environment: Acrobot-v1

The `Acrobot-v1` environment from OpenAI Gym is used for all Chapter 8 agents.

| Property | Value |
|---|---|
| Observation space | `Box(6,)` — 6 continuous state variables |
| Action space | `Discrete(3)` — 3 discrete torque actions |
| Episode termination | Tip of second link reaches target height, or 500 steps |
| Reward | −1 per step until termination |

The closed-form analysis notebook is at [en2024/code/Acrobot-v1_ClosedForm.ipynb]().

---

## File Structure

**Diagram: Chapter 8 Notebook Files**

```mermaid
graph TD
    CF["Acrobot-v1_ClosedForm.ipynb"]
    QAC_TF["Acrobot-v1_QActorCritic_tf.ipynb"]
    QAC_T["Acrobot-v1_QActorCritic_torch.ipynb"]
    AAC_TF["Acrobot-v1_AdvantageActorCritic_tf.ipynb"]
    AAC_T["Acrobot-v1_AdvantageActorCritic_torch.ipynb"]
    ET_TF["Acrobot-v1_EligibilityTraceAC_tf.ipynb"]
    ET_T["Acrobot-v1_EligibilityTraceAC_torch.ipynb"]
    PPO_TF["Acrobot-v1_PPO_tf.ipynb"]
    PPO_T["Acrobot-v1_PPO_torch.ipynb"]
    NPG_TF["Acrobot-v1_NPG_tf.ipynb"]
    NPG_T["Acrobot-v1_NPG_torch.ipynb"]
    TRPO_TF["Acrobot-v1_TRPO_tf.ipynb"]
    TRPO_T["Acrobot-v1_TRPO_torch.ipynb"]
    OFFPAC_TF["Acrobot-v1_OffPAC_tf.ipynb"]
    OFFPAC_T["Acrobot-v1_OffPAC_torch.ipynb"]

    subgraph "en2024/code/"
        CF
        subgraph "On-policy"
            QAC_TF
            QAC_T
            AAC_TF
            AAC_T
            ET_TF
            ET_T
            PPO_TF
            PPO_T
            NPG_TF
            NPG_T
            TRPO_TF
            TRPO_T
        end
        subgraph "Off-policy"
            OFFPAC_TF
            OFFPAC_T
        end
    end
```

Sources: [README.md:39](), [zh2023/code.md:64-80]()

Each `.ipynb` notebook has a corresponding pre-rendered `.html` file in the same directory (e.g., `Acrobot-v1_QActorCritic_tf.html`).

---

## Algorithm Overview

| Algorithm | Policy | Critic Signal | Key Characteristic | TF File | Torch File |
|---|---|---|---|---|---|
| QAC | Stochastic | Q-value | Baseline: none | `Acrobot-v1_QActorCritic_tf` | `Acrobot-v1_QActorCritic_torch` |
| AdvantageAC | Stochastic | Advantage (A = Q − V) | Reduces variance vs QAC | `Acrobot-v1_AdvantageActorCritic_tf` | `Acrobot-v1_AdvantageActorCritic_torch` |
| EligibilityTraceAC | Stochastic | TD error + traces | Online, step-level updates | `Acrobot-v1_EligibilityTraceAC_tf` | `Acrobot-v1_EligibilityTraceAC_torch` |
| PPO | Stochastic | GAE | Clipped surrogate objective | `Acrobot-v1_PPO_tf` | `Acrobot-v1_PPO_torch` |
| NPG | Stochastic | Policy gradient | Natural gradient via F⁻¹g | `Acrobot-v1_NPG_tf` | `Acrobot-v1_NPG_torch` |
| TRPO | Stochastic | Policy gradient | Trust region + line search | `Acrobot-v1_TRPO_tf` | `Acrobot-v1_TRPO_torch` |
| OffPAC | Stochastic | Off-policy TD | Importance sampling | `Acrobot-v1_OffPAC_tf` | `Acrobot-v1_OffPAC_torch` |

Sources: [README.md:39](), [zh2023/code.md:64-80]()

---

## Algorithm Taxonomy

**Diagram: Actor-Critic Algorithm Relationships in Chapter 8**

```mermaid
graph TD
    PG["Policy Gradient\n(Chapter 7)"]

    PG --> QAC["QActorCritic\nCritic: Q-network"]
    QAC --> AAC["AdvantageActorCritic\nCritic: V-network\nAdvantage = Q - V"]
    AAC --> ET["EligibilityTraceAC\nOnline updates\nEligibility traces"]

    PG --> NPG["NPG\nNatural gradient\nConjugate gradient solver"]
    NPG --> TRPO["TRPO\nNPG + trust region\nLine search on KL"]

    PG --> PPO["PPO\nClipped ratio objective\nReplay buffer"]

    PG --> OffPAC["OffPAC\nOff-policy\nImportance sampling"]
```

Sources: [zh2023/code.md:64-80](), [README.md:39]()

---

## QAC and AdvantageAC

### QActorCritic

The `QActorCritic` agent maintains two networks:

- **Actor network**: maps state → softmax policy over 3 discrete actions.
- **Critic network (Q-network)**: maps state → Q-values for all actions; output size equals `env.action_space.n` (3 for Acrobot-v1).

The actor update uses the sampled Q-value from the critic as the weight on the log-probability gradient. No baseline is subtracted.

Implemented in:
- [en2024/code/Acrobot-v1_QActorCritic_tf.ipynb]()  (Code 8-1 in zh2023 listing)
- [en2024/code/Acrobot-v1_QActorCritic_torch.ipynb]()  (Code 8-2)

### AdvantageActorCritic

The `AdvantageActorCritic` agent differs from `QActorCritic` in its critic:

- **Critic network (V-network)**: maps state → scalar state value; `output_size=1`.
- Advantage: `A(s,a) = r + γV(s') − V(s)` (TD residual used as advantage estimate).

Implemented in:
- [en2024/code/Acrobot-v1_AdvantageActorCritic_tf.ipynb]()  (Code 8-3)
- [en2024/code/Acrobot-v1_AdvantageActorCritic_torch.ipynb]()  (Code 8-4)

---

## EligibilityTraceAC

This is the most structurally distinct of the on-policy agents. It performs **online (step-by-step) updates** using eligibility traces for both actor and critic, rather than episode-level returns.

### Architecture

**Diagram: EligibilityTraceAC — Networks and Update Flow**

```mermaid
flowchart LR
    S["state\n(obs vector, dim=6)"]
    S --> ActorNet["actor_net\nhidden=[100]\noutput=action_n\nsoftmax"]
    S --> CriticNet["critic_net\nhidden=[100]\noutput=1\nscalar V(s)"]

    ActorNet --> Pi["pi(a|s)\nsampled action"]
    CriticNet --> Vs["V(s)"]

    Ns["next_state"] --> CriticNet2["critic_net\nV(s')"]
    CriticNet2 --> Vns["V(s')"]

    Vs --> Delta["TD error\ndelta = r + gamma*V(s') - V(s)"]
    Vns --> Delta

    Delta --> ActorTrace["actor eligibility trace\ne_actor *= gamma*lambda\ne_actor += grad log pi(a|s)"]
    Delta --> CriticTrace["critic eligibility trace\ne_critic *= gamma*lambda\ne_critic += grad V(s)"]

    ActorTrace --> UpdateActor["actor params\ntheta += alpha * delta * e_actor"]
    CriticTrace --> UpdateCritic["critic params\nw += alpha_w * delta * e_critic"]
```

### Key Implementation Details

The constructor builds the two networks using a shared `build_net` utility:

```
actor_net:  input_size=obs_dim, hidden_sizes=[100], output_size=action_n
critic_net: input_size=obs_dim, hidden_sizes=[100], output_size=1
```

> **Note (errata):** The original PyTorch version (Code 8.6) had `output_size=self.action_n` for `critic_net`. This is incorrect; the correct value is `output_size=1`. See [en2024/errata.md:181-194]().

The `learn` step at each timestep:

1. Computes TD error `delta = r + gamma * critic_net(next_state) - critic_net(state)`.
2. Updates eligibility traces by decay (`gamma * lambda`) then adds current gradient.
3. Updates actor parameters: `theta += alpha * delta * e_actor`.
4. Updates critic parameters: `w += alpha_w * delta * e_critic`.

> **Note (errata):** The PyTorch version also had a bug where `next_state_tensor` was computed from `state` instead of `next_state`. Corrected at [en2024/errata.md:197-209]().

Implemented in:
- [en2024/code/Acrobot-v1_EligibilityTraceAC_tf.ipynb]()  (Code 8-5)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb]()  (Code 8-6)

---

## PPO

The PPO implementation is split into two logical components:

### Replay Buffer

A dedicated replay buffer class (Code 8-7) accumulates transitions `(state, action, reward, next_state, done)` during episode collection. At update time, it provides batches and computes the GAE (Generalized Advantage Estimation) advantages.

### PPO Agent

The `PPO` agent maintains:
- An **actor network** producing a softmax policy.
- A **critic network** producing scalar state values.
- An **old actor network** (snapshot) for computing the importance sampling ratio.

The update objective clips the probability ratio `r(θ) = π(a|s;θ) / π(a|s;θ_old)` within `[1−ε, 1+ε]` and maximizes `min(r·A, clip(r,…)·A)`.

Implemented in:
- [en2024/code/Acrobot-v1_PPO_tf.ipynb]()  (Code 8-7 replay, Code 8-8 agent)
- [en2024/code/Acrobot-v1_PPO_torch.ipynb]()  (Code 8-9 agent)

---

## NPG and TRPO

Both NPG and TRPO rely on a **conjugate gradient** solver to efficiently compute the natural gradient direction `F⁻¹g` without explicitly inverting the Fisher Information Matrix.

### Conjugate Gradient

The `conjugate_gradient` function (Code 8-10 / Code 8-11) implements the iterative conjugate gradient algorithm. It takes a matrix-vector product function `Ax` and a target vector `b`, and returns an approximate solution to `Ax = b`.

This function is **standalone** (not a method inside the agent class) and is shared by both the NPG and TRPO agents.

### NPG Agent

The `NPG` agent:
1. Collects episode trajectories.
2. Computes policy gradient `g`.
3. Calls `conjugate_gradient` with the Fisher-vector product as the operator to get the natural gradient direction `F⁻¹g`.
4. Updates parameters: `θ ← θ + α · F⁻¹g`.

Implemented in:
- [en2024/code/Acrobot-v1_NPG_tf.ipynb]()  (Code 8-10 conjugate_gradient TF, Code 8-12 agent)
- [en2024/code/Acrobot-v1_NPG_torch.ipynb]()  (Code 8-11 conjugate_gradient torch, Code 8-13 agent)

### TRPO Agent

The `TRPO` agent extends NPG with a **trust region** constraint. After computing the NPG direction, it performs a backtracking line search to find the largest step size that:
- Improves the surrogate objective.
- Keeps the KL divergence `KL(π_old || π_new) ≤ δ`.

Implemented in:
- [en2024/code/Acrobot-v1_TRPO_tf.ipynb]()  (Code 8-14)
- [en2024/code/Acrobot-v1_TRPO_torch.ipynb]()  (Code 8-15)

**Diagram: NPG and TRPO — Shared Conjugate Gradient Component**

```mermaid
flowchart TD
    subgraph "Acrobot-v1_NPG_tf.ipynb / _torch.ipynb"
        CG_NPG["conjugate_gradient(Ax_fn, b)"]
        NPGAgent["NPGAgent\n.learn()\n1. compute grad g\n2. call conjugate_gradient\n3. update theta += alpha * F_inv_g"]
        CG_NPG --> NPGAgent
    end
    subgraph "Acrobot-v1_TRPO_tf.ipynb / _torch.ipynb"
        CG_TRPO["conjugate_gradient(Ax_fn, b)"]
        TRPOAgent["TRPOAgent\n.learn()\n1. compute grad g\n2. call conjugate_gradient\n3. line search on KL constraint\n4. update theta"]
        CG_TRPO --> TRPOAgent
    end
```

Sources: [zh2023/code.md:73-78]()

---

## OffPAC

The `OffPAC` agent is the only **off-policy** actor-critic method in this chapter. It uses:
- A **behavior policy** (separate from the target policy) for data collection.
- **Importance sampling ratios** `π(a|s) / b(a|s)` to correct for the distribution mismatch when updating the target policy.

The agent maintains an actor network (target policy) and a critic network (V-function). Updates incorporate per-step importance sampling weights.

Implemented in:
- [en2024/code/Acrobot-v1_OffPAC_tf.ipynb]()  (Code 8-16)
- [en2024/code/Acrobot-v1_OffPAC_torch.ipynb]()  (Code 8-17)

---

## Agent Interface Summary

All Chapter 8 agents conform to the standard `Agent` interface used throughout the repository (see [page 3.1](#3.1)):

| Method | Role |
|---|---|
| `__init__(env, ...)` | Builds actor and/or critic networks, initializes hyperparameters |
| `reset(mode)` | Resets episode-level state (eligibility traces, trajectory buffer) |
| `step(obs, reward, terminated)` | Selects action; for online methods (EligibilityTraceAC), also calls `learn` |
| `close(reward, terminated)` | Called at episode end; for batch methods (PPO, NPG, TRPO), triggers `learn` |
| `learn(...)` | Performs network parameter updates |

**Diagram: Per-Algorithm Update Trigger**

```mermaid
flowchart LR
    subgraph "Step-level update (online)"
        ET2["EligibilityTraceAC\n.step() calls .learn()"]
    end
    subgraph "Episode-level update (batch)"
        QAC2["QActorCritic\n.close() calls .learn()"]
        AAC2["AdvantageActorCritic\n.close() calls .learn()"]
        PPO2["PPO\n.close() calls .learn()\nuses replay buffer"]
        NPG2["NPG\n.close() calls .learn()\nuses conjugate_gradient"]
        TRPO2["TRPO\n.close() calls .learn()\nuses conjugate_gradient\n+ line search"]
        OffPAC2["OffPAC\n.close() calls .learn()"]
    end
```

Sources: [zh2023/code.md:64-80](), [en2024/errata.md:181-209]()

---

## Known Errata

Two bugs were identified in `Acrobot-v1_EligibilityTraceAC_torch.ipynb` (Code 8.6 in en2024, Code 8-6 in zh2023):

| Location | Bug | Correction |
|---|---|---|
| `critic_net` constructor | `output_size=self.action_n` | `output_size=1` |
| `learn` method | `torch.as_tensor(state, ...)` for next-state tensor | `torch.as_tensor(next_state, ...)` |

Both corrections are documented in [en2024/errata.md:181-209]() and the equivalent zh2023 errata at [zh2023/errata.md:351-378]().

---

# Page: Continuous Control (Chapter 9)

# Continuous Control (Chapter 9)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



This page documents the deterministic policy gradient implementations in Chapter 9 of the book. It covers the `Pendulum-v1` environment, the closed-form analysis notebook, and the DDPG and TD3 agent implementations — each provided in both TensorFlow and PyTorch.

For the general agent interface (`reset`, `step`, `close`, `learn`) shared across all chapters, see [Common Agent Implementation Pattern](#3.1). For the actor-critic methods in the preceding chapter, see [Actor-Critic Methods (Chapter 8)](#3.5). For maximum entropy RL that extends these ideas, see [Maximum Entropy Reinforcement Learning (Chapter 10)](#3.7).

---

## Environment: Pendulum-v1

`Pendulum-v1` is a classic continuous control task from Gym. A frictionless pendulum must be swung up and balanced at the upright position using torque applied at the pivot.

| Property | Value |
|---|---|
| Observation space | `Box(3,)` — `[cos θ, sin θ, θ̇]` |
| Action space | `Box(1,)` — torque in `[-2.0, 2.0]` |
| Reward | Dense, based on angle from upright, angular velocity, and action magnitude |
| Episode termination | Fixed-length (200 steps) |

The continuous, bounded action space makes this unsuitable for discrete-action methods (DQN, standard policy gradient). It is the canonical test environment for deterministic policy gradient algorithms.

Sources: [README.md:40]()

---

## Notebooks in This Chapter

**Chapter 9 - Deterministic Policy Gradient Diagram**

```mermaid
graph TD
  CF["Pendulum-v1_ClosedForm.ipynb\n(environment analysis)"]
  DDPG_TF["Pendulum-v1_DDPG_tf.ipynb\n(DDPG, TensorFlow)"]
  DDPG_TORCH["Pendulum-v1_DDPG_torch.ipynb\n(DDPG, PyTorch)"]
  TD3_TF["Pendulum-v1_TD3_tf.ipynb\n(TD3, TensorFlow)"]
  TD3_TORCH["Pendulum-v1_TD3_torch.ipynb\n(TD3, PyTorch)"]

  ENV["Pendulum-v1"]
  ENV --> CF
  ENV --> DDPG_TF
  ENV --> DDPG_TORCH
  ENV --> TD3_TF
  ENV --> TD3_TORCH
```

| Notebook | Algorithm | Framework |
|---|---|---|
| `Pendulum-v1_ClosedForm.ipynb` | Closed-form policy / env analysis | — |
| `Pendulum-v1_DDPG_tf.ipynb` | Deep Deterministic Policy Gradient | TensorFlow 2 |
| `Pendulum-v1_DDPG_torch.ipynb` | Deep Deterministic Policy Gradient | PyTorch |
| `Pendulum-v1_TD3_tf.ipynb` | Twin Delayed Deep Deterministic PG | TensorFlow 2 |
| `Pendulum-v1_TD3_torch.ipynb` | Twin Delayed Deep Deterministic PG | PyTorch |

Each `.ipynb` file has a corresponding `.html` file in the same directory for browser-based viewing.

Sources: [README.md:40](), [zh2023/code.md:81-85]()

---

## Closed-Form Notebook

`Pendulum-v1_ClosedForm.ipynb` examines the environment's observation and action spaces and establishes baseline behavior. This is the same role the closed-form notebooks play throughout the book: analyzing the environment structure before introducing learning agents.

Sources: [README.md:40]()

---

## DDPG Implementation

DDPG (Deep Deterministic Policy Gradient) is an off-policy actor-critic algorithm for continuous action spaces. It maintains four neural networks and uses an experience replay buffer.

### Key Components

**DDPG Component Diagram**

```mermaid
graph LR
  subgraph "Exploration"
    OUP["OrnsteinUhlenbeckProcess\n(OU noise for action perturbation)"]
  end

  subgraph "Replay"
    RB["ReplayBuffer\n(stores s, a, r, s', done)"]
  end

  subgraph "Networks"
    ACT["actor network\n(state -> action)"]
    CRIT["critic network\n(state, action -> Q)"]
    TACT["target actor network"]
    TCRIT["target critic network"]
  end

  subgraph "DDPGAgent"
    RESET["reset()"]
    STEP["step()"]
    LEARN["learn()"]
  end

  OUP --> STEP
  STEP --> RB
  RB --> LEARN
  LEARN --> ACT
  LEARN --> CRIT
  LEARN --> TACT
  LEARN --> TCRIT
  ACT -.->|"soft update"| TACT
  CRIT -.->|"soft update"| TCRIT
```

### OrnsteinUhlenbeckProcess

The `OrnsteinUhlenbeckProcess` class generates temporally correlated noise used for exploration. This is the OU process referenced as Code 9-1 in the code listing. The key parameters are the mean-reversion rate (θ), noise magnitude (σ), and dimensionality matching the action space.

The process is reset at the start of each episode (called from the agent's `reset()` method) so each episode begins with fresh noise state.

Sources: [zh2023/code.md:81]()

### DDPGAgent

`DDPGAgent` is the main agent class, corresponding to Code 9-2 (TensorFlow) and Code 9-3 (PyTorch). It follows the standard agent interface:

| Method | Behavior |
|---|---|
| `reset(mode)` | Resets `OrnsteinUhlenbeckProcess`; switches between train/test mode |
| `step(obs, reward, terminated)` | Queries actor network, adds OU noise during training, stores transition |
| `learn()` | Samples a mini-batch from `ReplayBuffer`, updates critic, then actor |
| `close()` | No-op / cleanup |

**Update procedure in `learn()`:**

1. Sample mini-batch `(s, a, r, s', done)` from `ReplayBuffer`.
2. Compute target Q-value: `r + γ · Q_target(s', μ_target(s'))` where `μ_target` is the target actor.
3. Update critic by minimizing MSE between current Q and target Q.
4. Update actor by ascending the gradient of `Q(s, μ(s))` with respect to actor parameters.
5. Soft-update both target networks: `θ_target ← τ·θ + (1-τ)·θ_target`.

### TF vs PyTorch Variants

The TensorFlow version (`Pendulum-v1_DDPG_tf.ipynb`) uses `tf.GradientTape` for computing gradients of both actor and critic. The PyTorch version (`Pendulum-v1_DDPG_torch.ipynb`) uses `loss.backward()` and `optimizer.step()`. Network definitions use `tf.keras.Sequential` (TF) vs `torch.nn.Sequential` (PyTorch). All algorithmic logic is identical between the two variants.

Sources: [zh2023/code.md:81-84](), [README.md:40]()

---

## TD3 Implementation

TD3 (Twin Delayed Deep Deterministic Policy Gradient) extends DDPG with three modifications that improve stability. It corresponds to Code 9-4 (TensorFlow) and Code 9-5 (PyTorch).

### TD3 Modifications over DDPG

| Modification | Description |
|---|---|
| **Twin critics** | Two independent critic networks `Q1`, `Q2`; target uses `min(Q1_target, Q2_target)` |
| **Delayed policy updates** | Actor and target networks updated only every `d` critic updates (typically `d=2`) |
| **Target policy smoothing** | Gaussian noise added to target actor's action during critic update |

### TD3Agent Component Diagram

```mermaid
graph LR
  subgraph "Networks"
    ACT["actor network\n(state -> action)"]
    C1["critic_1\n(state, action -> Q)"]
    C2["critic_2\n(state, action -> Q)"]
    TACT["target_actor"]
    TC1["target_critic_1"]
    TC2["target_critic_2"]
  end

  subgraph "TD3Agent"
    RESET["reset()"]
    STEP["step()"]
    LEARN["learn()\n(with delay counter)"]
  end

  subgraph "Replay"
    RB["ReplayBuffer"]
  end

  STEP --> RB
  RB --> LEARN
  LEARN --> C1
  LEARN --> C2
  LEARN -.->|"every d steps"| ACT
  ACT -.->|"soft update"| TACT
  C1 -.->|"soft update"| TC1
  C2 -.->|"soft update"| TC2
```

**Update procedure in `learn()`:**

1. Sample mini-batch from `ReplayBuffer`.
2. Compute smoothed target action: `ã = clip(μ_target(s') + clip(ε, -c, c), a_low, a_high)` where `ε ~ N(0, σ)`.
3. Compute target Q: `r + γ · min(Q1_target(s', ã), Q2_target(s', ã))`.
4. Update both critics independently by minimizing MSE against target Q.
5. Every `d` steps: update actor using `Q1(s, μ(s))` gradient only; soft-update all target networks.

Sources: [zh2023/code.md:84-85](), [README.md:40]()

---

## Shared Infrastructure

Both `DDPGAgent` and `TD3Agent` rely on a shared `ReplayBuffer` class that stores fixed-size experience tuples `(observation, action, reward, next_observation, terminated)`. Sampling returns a random mini-batch used for off-policy updates. This is the same replay buffer pattern used in the DQN implementations of Chapter 6 (see [Function Approximation and DQN (Chapter 6)](#3.3)).

**Algorithm comparison summary:**

| Feature | DDPG | TD3 |
|---|---|---|
| Number of critics | 1 | 2 |
| Target Q computation | `Q_target(s', μ_target(s'))` | `min(Q1, Q2)` with smoothed action |
| Actor update frequency | Every step | Every `d` critic updates |
| Exploration | OU noise | Gaussian noise (at test time: none) |
| Notebooks | `_DDPG_tf`, `_DDPG_torch` | `_TD3_tf`, `_TD3_torch` |

Sources: [README.md:40](), [zh2023/code.md:81-85]()

---

## Training and Testing Loop

Both agents use the same outer loop pattern as all other agents in the book. A `play_episode` function runs a single episode, and an outer loop calls it repeatedly for training, then a separate evaluation loop tests the trained policy without exploration noise. The agent's `reset(mode='train')` vs `reset(mode='test')` controls whether exploration noise is injected.

For full documentation of this loop structure, see [Common Agent Implementation Pattern](#3.1).

Sources: [zh2023/code.md:81-85]()

---

# Page: Maximum Entropy Reinforcement Learning (Chapter 10)

# Maximum Entropy Reinforcement Learning (Chapter 10)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



This page documents the Chapter 10 implementations from the `rl-book` repository, covering Maximum Entropy Reinforcement Learning algorithms applied to the `LunarLander-v2` and `LunarLanderContinuous-v2` environments. It covers three algorithms — Soft Q-Learning (SQL), SAC without automatic entropy tuning (SACwoA), and SAC with automatic entropy tuning (SACwA) — each provided in TensorFlow and PyTorch variants.

For background on the common agent structure shared across all chapters, see [Common Agent Implementation Pattern](#3.1). For the preceding chapter's deterministic policy gradient methods (DDPG, TD3), see [Continuous Control (Chapter 9)](#3.6).

---

## Environments

Chapter 10 uses two OpenAI Gym environments from the Box2D suite.

| Environment | Action Space | Observation Dim | Notes |
|---|---|---|---|
| `LunarLander-v2` | Discrete (4 actions) | 8 | SQL, SACwoA, SACwA |
| `LunarLanderContinuous-v2` | Continuous (Box, 2-dim) | 8 | SACwA only |

The closed-form analysis notebooks (`LunarLander-v2_ClosedForm.ipynb` and `LunarLanderContinuous-v2_ClosedForm.ipynb`) analyze the environment structure and derive reference policies prior to any learning.

Sources: [README.md:41-42](), [zh2023/code.md:86-95]()

---

## Algorithm and File Inventory

**Algorithm diagram: Chapter 10 files and their relationships**

```mermaid
graph TD
    subgraph "LunarLander-v2 (Discrete)"
        CF1["LunarLander-v2_ClosedForm.ipynb"]
        SQL_TF["LunarLander-v2_SQL_tf.ipynb"]
        SQL_TORCH["LunarLander-v2_SQL_torch.ipynb"]
        SAC_WOA_TF["LunarLander-v2_SACwoA_tf.ipynb"]
        SAC_WOA_TORCH["LunarLander-v2_SACwoA_torch.ipynb"]
        SAC_WA_TF["LunarLander-v2_SACwA_tf.ipynb"]
        SAC_WA_TORCH["LunarLander-v2_SACwA_torch.ipynb"]
    end

    subgraph "LunarLanderContinuous-v2 (Continuous)"
        CF2["LunarLanderContinuous-v2_ClosedForm.ipynb"]
        CONT_WA_TF["LunarLanderContinuous-v2_SACwA_tf.ipynb"]
        CONT_WA_TORCH["LunarLanderContinuous-v2_SACwA_torch.ipynb"]
    end

    CF1 --> SQL_TF
    CF1 --> SQL_TORCH
    CF1 --> SAC_WOA_TF
    CF1 --> SAC_WOA_TORCH
    CF1 --> SAC_WA_TF
    CF1 --> SAC_WA_TORCH
    CF2 --> CONT_WA_TF
    CF2 --> CONT_WA_TORCH
```

Sources: [README.md:41-42](), [zh2023/code.md:86-95]()

The complete file set under `en2024/code/` is:

| File | Algorithm | Environment | Framework |
|---|---|---|---|
| `LunarLander-v2_ClosedForm.ipynb` | Closed-form analysis | `LunarLander-v2` | — |
| `LunarLanderContinuous-v2_ClosedForm.ipynb` | Closed-form analysis | `LunarLanderContinuous-v2` | — |
| `LunarLander-v2_SQL_tf.ipynb` | SQL | `LunarLander-v2` | TensorFlow 2 |
| `LunarLander-v2_SQL_torch.ipynb` | SQL | `LunarLander-v2` | PyTorch |
| `LunarLander-v2_SACwoA_tf.ipynb` | SAC (fixed α) | `LunarLander-v2` | TensorFlow 2 |
| `LunarLander-v2_SACwoA_torch.ipynb` | SAC (fixed α) | `LunarLander-v2` | PyTorch |
| `LunarLander-v2_SACwA_tf.ipynb` | SAC (auto α) | `LunarLander-v2` | TensorFlow 2 |
| `LunarLander-v2_SACwA_torch.ipynb` | SAC (auto α) | `LunarLander-v2` | PyTorch |
| `LunarLanderContinuous-v2_SACwA_tf.ipynb` | SAC (auto α, continuous) | `LunarLanderContinuous-v2` | TensorFlow 2 |
| `LunarLanderContinuous-v2_SACwA_torch.ipynb` | SAC (auto α, continuous) | `LunarLanderContinuous-v2` | PyTorch |

Sources: [README.md:41-42]()

---

## Maximum Entropy RL: Conceptual Background

Maximum entropy RL augments the standard reward objective with a policy entropy bonus. The agent maximizes:

```
J(π) = Σ_t E[ r(s_t, a_t) + α · H(π(·|s_t)) ]
```

where `α` is the temperature parameter controlling the trade-off between reward and entropy. A higher `α` encourages more exploratory (uniform) policies. This framework naturally yields:

- **SQL** — Soft Q-values replace standard Q-values; the greedy policy becomes a softmax over soft Q-values.
- **SAC** — Actor-critic variant where the actor is explicitly trained alongside a critic that estimates soft Q-values.
- **SACwA** — SAC with a learned `α` that is automatically adjusted to hit a target entropy level.

---

## Soft Q-Learning (SQL)

SQL applies maximum entropy RL using only a Q-network (no explicit actor network). The soft Bellman backup is:

```
Q_soft(s,a) = r + γ · α · log Σ_{a'} exp(Q_soft(s',a') / α)
```

The behavioral policy is the softmax of the soft Q-values with temperature `α`.

**SQL agent structure (both TF and PyTorch variants)**

```mermaid
graph LR
    subgraph "SQLAgent"
        direction TB
        NET["net\n(Q-network)"]
        TARGET["target_net\n(target Q-network)"]
        REPLAY["replay\n(ReplayBuffer)"]
        ALPHA["alpha\n(temperature, fixed)"]
    end

    ENV["LunarLander-v2"] -->|"observation"| SQLAgent
    SQLAgent -->|"softmax(Q/alpha)"| ENV

    NET -->|"periodic copy"| TARGET
    REPLAY -->|"sample batch"| NET
```

Sources: [README.md:41](), [zh2023/code.md:88-89]()

Key implementation notes for `LunarLander-v2_SQL_tf.ipynb` and `LunarLander-v2_SQL_torch.ipynb`:

- The Q-network takes an observation vector (dim 8) and outputs Q-values for each of the 4 discrete actions.
- Experience replay (`ReplayBuffer`) stores `(state, action, reward, next_state, done)` tuples.
- The target network is a periodic hard copy of the online Q-network, used to stabilize the soft Bellman backup target.
- The `decide` method returns an action sampled from `softmax(Q(s) / α)`.
- Temperature `α` is a fixed hyperparameter in SQL.

Sources: [zh2023/code.md:88-89]()

---

## SAC Without Automatic Entropy Tuning (SACwoA)

SACwoA adds an explicit actor network to the soft RL framework. The actor is a discrete probability distribution over actions, trained to maximize `E[Q_soft] + α·H(π)`. The critic estimates two independent soft Q-functions (double-Q trick to reduce overestimation).

**SACwoA agent structure**

```mermaid
graph TD
    subgraph "SACwoAAgent"
        ACTOR["actor_net\n(policy network)"]
        CRITIC1["critic_net1\n(Q-network 1)"]
        CRITIC2["critic_net2\n(Q-network 2)"]
        TARGET1["target_net1\n(target Q 1)"]
        TARGET2["target_net2\n(target Q 2)"]
        REPLAY["replay\n(ReplayBuffer)"]
        ALPHA_FIXED["alpha\n(fixed temperature)"]
    end

    ENV["LunarLander-v2"] -->|"obs"| ACTOR
    ACTOR -->|"action probabilities"| ENV
    REPLAY -->|"batch"| CRITIC1
    REPLAY -->|"batch"| CRITIC2
    CRITIC1 -->|"soft copy"| TARGET1
    CRITIC2 -->|"soft copy"| TARGET2
    ALPHA_FIXED --> ACTOR
    ALPHA_FIXED --> CRITIC1
    ALPHA_FIXED --> CRITIC2
```

Sources: [README.md:41](), [zh2023/code.md:90-91]()

Key implementation notes for `LunarLander-v2_SACwoA_tf.ipynb` and `LunarLander-v2_SACwoA_torch.ipynb`:

- The actor network outputs a probability distribution over the 4 discrete actions (softmax output).
- Two independent critic networks provide soft Q-value estimates. The minimum of the two is used for the actor update and target computation (double-Q trick).
- Target networks use a **soft update** (exponential moving average, parameterized by `τ`) rather than a periodic hard copy.
- `α` remains fixed throughout training.
- The actor loss is: `Σ_a π(a|s) · (α · log π(a|s) - min(Q1(s,a), Q2(s,a)))`.

Sources: [zh2023/code.md:90-91]()

---

## SAC With Automatic Entropy Tuning (SACwA)

SACwA extends SACwoA by treating `log α` as a learnable parameter. A target entropy `H_target` is specified, and `α` is updated to satisfy:

```
L(α) = -α · (H(π) - H_target)
```

This means `α` increases when the policy entropy drops below `H_target`, encouraging more exploration, and decreases otherwise.

### Discrete Action Space (`LunarLander-v2`)

**SACwA (discrete) agent structure**

```mermaid
graph TD
    subgraph "SACwAAgent_discrete"
        ACTOR["actor_net"]
        CRITIC1["critic_net1"]
        CRITIC2["critic_net2"]
        TARGET1["target_net1"]
        TARGET2["target_net2"]
        REPLAY["replay"]
        LOG_ALPHA["log_alpha\n(trainable scalar)"]
        H_TARGET["target_entropy\n(-log(1/|A|) * 0.98)"]
    end

    LOG_ALPHA -->|"exp(log_alpha)"| ACTOR
    LOG_ALPHA -->|"exp(log_alpha)"| CRITIC1
    H_TARGET -->|"constraint"| LOG_ALPHA
```

Sources: [README.md:41](), [zh2023/code.md:92-93]()

Implementation files: `LunarLander-v2_SACwA_tf.ipynb` and `LunarLander-v2_SACwA_torch.ipynb`.

- `log_alpha` is initialized to 0 (i.e., `α = 1`) and trained with its own optimizer.
- The default `target_entropy` for discrete environments is typically set to a fraction of the maximum possible entropy `log(|A|)`.
- Otherwise the network structure is identical to SACwoA.

### Continuous Action Space (`LunarLanderContinuous-v2`)

For the continuous action variant, the actor outputs a **squashed Gaussian** policy using the reparameterization trick. The actor network predicts `(mean, log_std)` for each action dimension, samples using `z = mean + std * epsilon`, and applies `tanh` squashing to enforce action bounds.

**SACwA (continuous) actor structure**

```mermaid
graph LR
    subgraph "ContinuousActor"
        INPUT["obs_input\n(dim=8)"]
        HIDDEN["hidden_layers\n(MLP)"]
        MEAN_HEAD["mean_head\n(dim=2)"]
        LOGSTD_HEAD["log_std_head\n(dim=2, clipped)"]
        SAMPLE["reparameterization\nmean + std * epsilon"]
        TANH["tanh\n(squashing)"]
    end

    INPUT --> HIDDEN
    HIDDEN --> MEAN_HEAD
    HIDDEN --> LOGSTD_HEAD
    MEAN_HEAD --> SAMPLE
    LOGSTD_HEAD --> SAMPLE
    SAMPLE --> TANH
    TANH -->|"action in [-1,1]^2"| OUT["action output"]
```

Sources: [README.md:42](), [zh2023/code.md:94-95]()

Implementation files: `LunarLanderContinuous-v2_SACwA_tf.ipynb` and `LunarLanderContinuous-v2_SACwA_torch.ipynb`.

- The log-probability of the squashed action includes a correction term: `log π(a|s) = log N(z; μ, σ) - Σ log(1 - tanh²(z_i))`.
- The critic networks take `(observation, action)` as input (concatenated) and output a scalar Q-value.
- Target entropy for continuous actions is typically set to `-dim(A) = -2`.

---

## Algorithm Comparison

| Property | SQL | SACwoA | SACwA (discrete) | SACwA (continuous) |
|---|---|---|---|---|
| Actor network | None (implicit softmax) | Explicit | Explicit | Explicit (squashed Gaussian) |
| Number of critics | 1 | 2 | 2 | 2 |
| Target network update | Hard (periodic) | Soft (EMA) | Soft (EMA) | Soft (EMA) |
| Temperature `α` | Fixed | Fixed | Learned (`log_alpha`) | Learned (`log_alpha`) |
| Action space | Discrete | Discrete | Discrete | Continuous |
| Environment | `LunarLander-v2` | `LunarLander-v2` | `LunarLander-v2` | `LunarLanderContinuous-v2` |

Sources: [README.md:41-42](), [zh2023/code.md:88-95]()

---

## Shared Components Across All Agents

**Component-to-file mapping**

```mermaid
graph LR
    subgraph "Shared Infrastructure"
        RB["ReplayBuffer\n(stores transitions)"]
        PLAY["play_episode()\n(interaction loop)"]
        TRAIN_LOOP["outer train loop\n(episodes x steps)"]
    end

    subgraph "SQL Files"
        SQL_TF2["LunarLander-v2_SQL_tf.ipynb"]
        SQL_T["LunarLander-v2_SQL_torch.ipynb"]
    end

    subgraph "SAC Files"
        SAC1["LunarLander-v2_SACwoA_tf.ipynb"]
        SAC2["LunarLander-v2_SACwoA_torch.ipynb"]
        SAC3["LunarLander-v2_SACwA_tf.ipynb"]
        SAC4["LunarLander-v2_SACwA_torch.ipynb"]
        SAC5["LunarLanderContinuous-v2_SACwA_tf.ipynb"]
        SAC6["LunarLanderContinuous-v2_SACwA_torch.ipynb"]
    end

    RB --> SQL_TF2
    RB --> SQL_T
    RB --> SAC1
    RB --> SAC2
    RB --> SAC3
    RB --> SAC4
    RB --> SAC5
    RB --> SAC6

    PLAY --> TRAIN_LOOP
    TRAIN_LOOP --> SQL_TF2
    TRAIN_LOOP --> SAC3
```

Sources: [README.md:41-42](), [zh2023/code.md:88-95]()

All Chapter 10 agents follow the standard agent interface described in [Common Agent Implementation Pattern](#3.1):

- `reset(mode)` — initializes episode-level state and sets train/test mode.
- `step(observation, reward, terminated)` — selects an action, stores the transition, and optionally calls `learn()`.
- `learn()` — samples a batch from `ReplayBuffer` and performs one gradient update across all trainable networks.
- `close()` — finalizes the episode.

The `play_episode` function drives the `env.reset()` → `agent.step()` → `env.step()` loop for one episode. The outer training loop iterates over episodes, separating training episodes (where `learn()` is called) from evaluation episodes.

Sources: [zh2023/code.md:86-95]()

---

## TensorFlow vs. PyTorch Variants

Each agent is implemented twice. The naming convention follows the repository-wide `_tf` / `_torch` suffix pattern. The logic is identical between the two; only the neural network definition, optimizer, and gradient computation differ.

| Aspect | TensorFlow 2 (`_tf`) | PyTorch (`_torch`) |
|---|---|---|
| Network definition | `tf.keras.Model` subclass or `Sequential` | `torch.nn.Module` subclass |
| Gradient computation | `tf.GradientTape` | `loss.backward()` |
| Optimizer | `tf.keras.optimizers.Adam` | `torch.optim.Adam` |
| Soft update | explicit parameter assignment loop | explicit parameter assignment loop |
| `log_alpha` (SACwA) | `tf.Variable` | `torch.tensor(..., requires_grad=True)` |

Sources: [README.md:4](), [zh2023/code.md:88-95]()

---

## Relationship to Adjacent Chapters

```mermaid
graph LR
    CH9["Ch 9: Deterministic PG\nDDPG, TD3\n(Pendulum-v1)"] -->|"adds entropy term"| CH10["Ch 10: Max Entropy RL\nSQL, SAC, SACwA\n(LunarLander-v2)"]
    CH10 -->|"gradient-free alternative"| CH11["Ch 11: Evolution Strategies\nES, ARS\n(BipedalWalker-v3)"]
```

- Chapter 9 (see [Continuous Control](#3.6)) covers deterministic policy gradients (DDPG, TD3). Chapter 10 introduces entropy regularization, which is the key distinction between SAC and DDPG.
- Chapter 11 (see [Gradient-Free Methods](#3.8)) covers gradient-free methods as an alternative optimization strategy for continuous control.

Sources: [README.md:39-43]()

---

# Page: Gradient-Free Methods (Chapter 11)

# Gradient-Free Methods (Chapter 11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



## Purpose and Scope

This page documents the gradient-free optimization implementations for the `BipedalWalker-v3` environment found in Chapter 11 of the book. Two algorithms are covered: **Evolution Strategies (ES)** and **Augmented Random Search (ARS)**. Both optimize a policy without computing gradients through automatic differentiation — instead, they estimate update directions using environment rollouts and random parameter perturbations.

Unlike Chapters 6–10, these implementations do not have separate TensorFlow (`_tf`) and PyTorch (`_torch`) variants, since no deep learning framework is required. For deep RL methods that use framework-specific implementations, see pages [3.3](#3.3) through [3.7](#3.7).

---

## Source Files

| File | Content |
|---|---|
| `en2024/code/BipedalWalker-v3_ClosedForm.ipynb` | Environment analysis and closed-form policy baseline |
| `en2024/code/BipedalWalker-v3_ES.ipynb` | ES agent implementation, training, and testing |
| `en2024/code/BipedalWalker-v3_ARS.ipynb` | ARS agent implementation, training, and testing |

Each notebook has a paired `.html` rendering. ES and ARS are each a single notebook (no framework split).

Sources: [README.md:43-43](), [zh2023/code.md:96-99]()

---

## Environment: BipedalWalker-v3

`BipedalWalker-v3` is a continuous-action Gym environment from the Box2D suite. The agent controls a bipedal robot walker.

| Property | Value |
|---|---|
| Observation space | `Box(24,)` — hull angle, velocity, leg joint angles/speeds, LIDAR |
| Action space | `Box(4,)` — torques on 4 joints, range `[-1, 1]` |
| Episode termination | Fall, or after 1600 steps |
| Reward threshold | ~300 (considered solved) |

The closed-form notebook (`BipedalWalker-v3_ClosedForm.ipynb`) analyzes this environment and demonstrates a baseline policy. See the broader agent interface conventions in [3.1](#3.1).

Sources: [README.md:43-43](), [zh2023/code.md:96-96]()

---

## Algorithm Overview

Both ES and ARS operate by perturbing policy parameters with Gaussian noise and evaluating perturbed policies in the environment. Neither requires backpropagation.

**Algorithm comparison:**

| Property | ES | ARS |
|---|---|---|
| Policy type | Linear (`W·obs + b`) | Linear (`M·obs`) |
| Perturbation type | Isotropic Gaussian on all parameters | Gaussian on weight matrix |
| Update rule | Fitness-weighted sum of perturbations | Signed finite differences, top-k selection |
| Observation normalization | Not required | Built-in (running mean/std) |
| Framework dependency | NumPy only | NumPy only |

**Shared workflow:**

```mermaid
flowchart TD
    A["Initialize policy parameters θ"]
    B["Sample N perturbations δ₁…δₙ ~ N(0, σ²I)"]
    C["Evaluate θ+δᵢ and θ-δᵢ in environment\n(rollouts to get returns F⁺ᵢ, F⁻ᵢ)"]
    D["Compute parameter update\nusing fitness scores"]
    E["Update θ ← θ + Δθ"]
    F{"Converged?"}
    G["Test final policy"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "No" --> B
    F -- "Yes" --> G
```

Sources: [zh2023/code.md:97-99](), [README.md:43-43]()

---

## ES Implementation

**File:** `en2024/code/BipedalWalker-v3_ES.ipynb`

The ES notebook contains three logical sections matching code listings 11-2 and 11-3 in the Chinese edition index.

### Agent Class

The ES agent encapsulates a **linear policy** parameterized by a weight matrix and bias vector. The policy maps observations directly to actions:

```
action = clip(W · observation + b, -1, 1)
```

**Key members of the ES agent:**

| Member | Role |
|---|---|
| `θ` (or `w`) | Flattened parameter vector (weights + bias) |
| `sigma` | Standard deviation of perturbation noise |
| `n_population` | Number of perturbation pairs per iteration |
| `learn_rate` (or `alpha`) | Step size for parameter update |
| `decide` / `step` | Selects action given observation using current `θ` |
| `learn` | Updates `θ` using fitness-weighted perturbations |

### Update Rule

For each iteration:
1. Sample `N` noise vectors `ε₁…εₙ ~ N(0, I)`.
2. Evaluate returns `F⁺ᵢ = rollout(θ + σεᵢ)` and `F⁻ᵢ = rollout(θ - σεᵢ)`.
3. Compute update:

```
θ ← θ + (α / (N·σ)) · Σᵢ (F⁺ᵢ - F⁻ᵢ) · εᵢ
```

### Training Loop

Code listing 11-3 covers the outer training and testing loop. The ES training loop differs from single-episode gradient-based loops: **each update step requires 2N full episode rollouts**.

```mermaid
sequenceDiagram
    participant T as "Training Loop"
    participant A as "ESAgent"
    participant E as "BipedalWalker-v3"

    loop "for each iteration"
        T->>A: "request perturbation εᵢ"
        loop "for each of N perturbation pairs"
            A->>E: "rollout with θ + σεᵢ → F⁺ᵢ"
            A->>E: "rollout with θ - σεᵢ → F⁻ᵢ"
        end
        T->>A: "learn(perturbations, fitness_scores)"
        A->>A: "update θ"
    end
    T->>A: "test: decide(obs)"
    A->>E: "evaluate final policy"
```

Sources: [zh2023/code.md:97-99]()

---

## ARS Implementation

**File:** `en2024/code/BipedalWalker-v3_ARS.ipynb`

ARS (Augmented Random Search, Mania et al. 2018) adds two key augmentations over basic random search: **observation normalization** and **top-k perturbation selection**.

### Agent Class

The ARS agent uses a linear policy `M · obs_normalized`, where `obs_normalized` is normalized by a running estimate of observation mean and standard deviation.

**Key members of the ARS agent:**

| Member | Role |
|---|---|
| `M` | Linear policy weight matrix, shape `(action_dim, obs_dim)` |
| `mu` | Running mean of observations |
| `sigma_obs` | Running std of observations |
| `n_directions` (b) | Total number of perturbation directions sampled |
| `n_top` (b_top) | Number of top directions used for update (≤ `n_directions`) |
| `step_size` (α) | Learning rate |
| `noise_std` (ν) | Perturbation noise standard deviation |
| `decide` / `step` | Normalizes observation, applies `M`, clips action |
| `learn` | Selects top-k pairs, computes update to `M` |

### Update Rule

For each iteration:
1. Normalize incoming observations using running statistics.
2. Sample `b` directions `δ₁…δᵦ ~ N(0, I)`, same shape as `M`.
3. Collect returns `r⁺ⱼ`, `r⁻ⱼ` for `M + ν·δⱼ` and `M - ν·δⱼ`.
4. Select the top-`b_top` direction pairs by `max(r⁺ⱼ, r⁻ⱼ)`.
5. Compute update:

```
σᵣ = std of all 2·b_top returns
M ← M + (α / (b_top · σᵣ)) · Σⱼ (r⁺ⱼ - r⁻ⱼ) · δⱼ
```

Sources: [zh2023/code.md:99-99](), [README.md:43-43]()

---

## Code Structure Diagram

The following diagram maps algorithm concepts to the code entities in the two agent notebooks.

```mermaid
graph TD
    subgraph "BipedalWalker-v3_ES.ipynb"
        ES_AGENT["ESAgent class"]
        ES_POLICY["linear policy\nW · obs + b"]
        ES_PERTURB["perturbation generation\nε ~ N(0, I)"]
        ES_ROLLOUT["play_episode()\nrollout with θ ± σε"]
        ES_LEARN["learn()\nfitness-weighted update to θ"]
        ES_LOOP["training loop\nper-iteration: 2N rollouts"]

        ES_AGENT --> ES_POLICY
        ES_AGENT --> ES_PERTURB
        ES_AGENT --> ES_LEARN
        ES_LOOP --> ES_ROLLOUT
        ES_LOOP --> ES_LEARN
    end

    subgraph "BipedalWalker-v3_ARS.ipynb"
        ARS_AGENT["ARSAgent class"]
        ARS_POLICY["linear policy\nM · normalize(obs)"]
        ARS_NORM["observation normalizer\nrunning mu, sigma_obs"]
        ARS_TOPK["top-k selection\nby max(r+, r-)"]
        ARS_LEARN["learn()\nsigma_r-normalized update to M"]
        ARS_LOOP["training loop\nper-iteration: 2b rollouts"]

        ARS_AGENT --> ARS_POLICY
        ARS_AGENT --> ARS_NORM
        ARS_AGENT --> ARS_TOPK
        ARS_AGENT --> ARS_LEARN
        ARS_LOOP --> ARS_LEARN
    end

    ENV["BipedalWalker-v3\ngym.make()"]
    ES_ROLLOUT --> ENV
    ARS_LOOP --> ENV
```

Sources: [zh2023/code.md:96-99](), [README.md:43-43]()

---

## Relationship to Other Chapters

```mermaid
graph LR
    CH10["Ch 10 · SACwA\nLunarLanderContinuous-v2\nGradient-based continuous control\n_tf.ipynb + _torch.ipynb"]
    CH11["Ch 11 · ES, ARS\nBipedalWalker-v3\nGradient-FREE continuous control\nSingle .ipynb (NumPy only)"]
    CH12["Ch 12 · CategoricalDQN, QR-DQN, IQN\nPongNoFrameskip-v4\nDistributional RL\n_tf.ipynb + _torch.ipynb"]

    CH10 -->|"harder env, no gradients"| CH11
    CH11 -->|"next chapter"| CH12
```

Chapter 11 is the only chapter in the book's continuous-control sequence that does **not** provide `_tf` and `_torch` paired notebooks, since ES and ARS are purely NumPy-based. All other deep RL chapters from Ch 6 onward provide framework-paired files.

| Chapter | Framework files | Gradient computation |
|---|---|---|
| 6 (DQN) | `_tf.ipynb`, `_torch.ipynb` | Backpropagation via framework |
| 7–10 (PG, AC, DPG, MaxEnt) | `_tf.ipynb`, `_torch.ipynb` | Backpropagation via framework |
| **11 (ES, ARS)** | **Single `.ipynb`** | **None — rollout-based** |
| 12 (Distributional) | `_tf.ipynb`, `_torch.ipynb` | Backpropagation via framework |

Sources: [README.md:37-44](), [zh2023/code.md:96-99]()

---

# Page: Distributional Reinforcement Learning (Chapter 12)

# Distributional Reinforcement Learning (Chapter 12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/code.md](zh2023/code.md)

</details>



## Purpose and Scope

This page documents the distributional reinforcement learning implementations in Chapter 12 of the book. These implementations apply three distributional RL algorithms — **CategoricalDQN**, **QR-DQN**, and **IQN** — to the Atari environment `PongNoFrameskip-v4`. Each algorithm is provided in both TensorFlow and PyTorch variants.

This chapter introduces a fundamental shift: rather than estimating a scalar expected return, these algorithms model the full **return distribution**. For background on the standard DQN approach these algorithms extend, see the function approximation chapter [3.3](#3.3). For the general agent implementation pattern, see [3.1](#3.1).

---

## Environment: `PongNoFrameskip-v4`

The Atari Pong environment differs significantly from the environments used in earlier chapters. The raw observation is a 210×160 RGB pixel array, requiring substantial preprocessing before it can be fed into a neural network.

### Atari Preprocessing Pipeline

The `PongNoFrameskip-v4` notebooks introduce a wrapped environment class that applies the standard Atari preprocessing stack.

**Figure: Atari Environment Preprocessing Pipeline**

```mermaid
flowchart TD
    RAW["PongNoFrameskip-v4\nRaw Obs: 210x160 RGB"]
    AP["AtariPreprocessing\ngrayscale, resize 84x84\nskip 4 frames, normalize"]
    FS["FrameStack\nstack 4 frames\nObs: 84x84x4"]
    NET["Neural Network Input\n84 x 84 x 4 tensor"]

    RAW --> AP --> FS --> NET
```

Sources: [zh2023/code.md:100-101](), [README.md:44]()

The wrapped environment class is introduced in Code 12-2 of the code listing, defined within `en2024/code/PongNoFrameskip-v4_CategoricalDQN_tf.ipynb`. The same wrapped environment class is reused across all three algorithm notebooks in this chapter.

| Wrapper | Role |
|---|---|
| `AtariPreprocessing` | Converts RGB → grayscale, resizes to 84×84, skips 4 frames per action, normalizes pixel values |
| `FrameStack` | Stacks 4 consecutive frames into a single observation |

The environment's ClosedForm notebook (`en2024/code/PongNoFrameskip-v4_ClosedForm.ipynb`) analyzes the observation and action spaces without implementing a learning algorithm, following the same pattern as other ClosedForm notebooks in the repository.

---

## Algorithms Overview

All three algorithms extend DQN by replacing the scalar Q-value estimate with an estimate of the full return distribution. They differ in how that distribution is parameterized.

| Algorithm | Distribution Representation | Network Output |
|---|---|---|
| CategoricalDQN (C51) | Categorical over fixed support atoms | Probability mass over N atoms per action |
| QR-DQN | Fixed quantile levels, learned quantile values | N quantile value estimates per action |
| IQN | Sampled quantile levels, learned quantile function | Quantile values for sampled τ ∈ (0,1) |

**Figure: Algorithm Family Relationship**

```mermaid
graph TD
    DQN["DQN\nScalar Q(s,a)"]
    DIST["Distributional RL\nDistribution Z(s,a)"]
    C51["CategoricalDQN\nFixed support atoms\nLearned probabilities\nCategoricalDQNAgent"]
    QRDQN["QR-DQN\nFixed quantile levels\nLearned quantile values\nQRDQNAgent"]
    IQN["IQN\nSampled quantile levels τ\nImplicit quantile network\nIQNAgent"]

    DQN --> DIST
    DIST --> C51
    DIST --> QRDQN
    DIST --> IQN
```

Sources: [README.md:44](), [zh2023/code.md:100-109]()

---

## File Index

Each algorithm ships as a pair of `.ipynb` notebooks (TensorFlow and PyTorch), each accompanied by a rendered `.html` file.

**Figure: Chapter 12 File Structure**

```mermaid
graph LR
    CH12["Chapter 12\nen2024/code/"]

    CF["PongNoFrameskip-v4_ClosedForm.ipynb\nEnvironment analysis"]

    CDQN_TF["PongNoFrameskip-v4_CategoricalDQN_tf.ipynb\nCategoricalDQNAgent (TensorFlow)"]
    CDQN_TOR["PongNoFrameskip-v4_CategoricalDQN_torch.ipynb\nCategoricalDQNAgent (PyTorch)"]

    QRDQN_TF["PongNoFrameskip-v4_QRDQN_tf.ipynb\nQRDQNAgent (TensorFlow)"]
    QRDQN_TOR["PongNoFrameskip-v4_QRDQN_torch.ipynb\nQRDQNAgent (PyTorch)"]

    IQN_TF["PongNoFrameskip-v4_IQN_tf.ipynb\nIQNAgent + ImplicitQuantileNet (TensorFlow)"]
    IQN_TOR["PongNoFrameskip-v4_IQN_torch.ipynb\nIQNAgent + ImplicitQuantileNet (PyTorch)"]

    CH12 --> CF
    CH12 --> CDQN_TF
    CH12 --> CDQN_TOR
    CH12 --> QRDQN_TF
    CH12 --> QRDQN_TOR
    CH12 --> IQN_TF
    CH12 --> IQN_TOR
```

Sources: [README.md:44](), [zh2023/code.md:100-109]()

The full code listing entries for Chapter 12 are:

| Code # | File | Description |
|---|---|---|
| 12-1 | `PongNoFrameskip-v4_ClosedForm` | Environment closed-form analysis |
| 12-2 | `PongNoFrameskip-v4_CategoricalDQN_tf` | Wrapped environment class |
| 12-3 | `PongNoFrameskip-v4_CategoricalDQN_tf` | `CategoricalDQNAgent` (TensorFlow) |
| 12-4 | `PongNoFrameskip-v4_CategoricalDQN_torch` | `CategoricalDQNAgent` (PyTorch) |
| 12-5 | `PongNoFrameskip-v4_QRDQN_tf` | `QRDQNAgent` (TensorFlow) |
| 12-6 | `PongNoFrameskip-v4_QRDQN_torch` | `QRDQNAgent` (PyTorch) |
| 12-7 | `PongNoFrameskip-v4_IQN_tf` | Quantile network definition (TensorFlow) |
| 12-8 | `PongNoFrameskip-v4_IQN_torch` | Quantile network definition (PyTorch) |
| 12-9 | `PongNoFrameskip-v4_IQN_tf` | `IQNAgent` (TensorFlow) |
| 12-10 | `PongNoFrameskip-v4_IQN_torch` | `IQNAgent` (PyTorch) |

Sources: [zh2023/code.md:100-109]()

---

## CategoricalDQN

CategoricalDQN (also known as C51) represents the return distribution as a categorical distribution over a fixed discrete support `{z_1, ..., z_N}`. The network outputs a probability vector of length N for each action, rather than a single scalar.

### Key Implementation Components

- **Wrapped environment**: defined once in the TensorFlow notebook (Code 12-2), reused in PyTorch.
- **Agent class** (`CategoricalDQNAgent`): follows the standard agent interface (`reset`, `step`, `learn`, `close`; see [3.1](#3.1)).
- **Loss**: the categorical cross-entropy between the projected target distribution and the predicted distribution, computed via the Cramér projection onto the support.
- **Support atoms**: a hyperparameter `N` (typically 51, hence "C51") defines the resolution of the distribution.

### TensorFlow vs. PyTorch Variants

| Aspect | TF variant | PyTorch variant |
|---|---|---|
| File | `PongNoFrameskip-v4_CategoricalDQN_tf.ipynb` | `PongNoFrameskip-v4_CategoricalDQN_torch.ipynb` |
| Code listings | 12-2, 12-3 | 12-4 |
| Environment wrapper | Defined here, shared | Reuses same wrapper pattern |

Sources: [zh2023/code.md:101-103](), [README.md:44]()

---

## QR-DQN

QR-DQN (Quantile Regression DQN) uses a different parameterization: it fixes N uniformly-spaced quantile levels and learns the corresponding quantile values via quantile regression loss. This avoids the need to pre-specify a support range.

### Key Implementation Components

- **Agent class** (`QRDQNAgent`): standard agent interface.
- **Network output**: N scalar quantile values per action (instead of N probabilities).
- **Loss**: quantile Huber loss (also called the pinball loss) applied between predicted and target quantile values.
- **No projection step**: unlike CategoricalDQN, no distribution projection is needed during target computation.

### TensorFlow vs. PyTorch Variants

| Aspect | TF variant | PyTorch variant |
|---|---|---|
| File | `PongNoFrameskip-v4_QRDQN_tf.ipynb` | `PongNoFrameskip-v4_QRDQN_torch.ipynb` |
| Code listings | 12-5 | 12-6 |

Sources: [zh2023/code.md:104-105](), [README.md:44]()

---

## IQN

IQN (Implicit Quantile Networks) extends QR-DQN by learning a continuous implicit quantile function. Rather than outputting values at fixed quantile levels, the network takes a sampled quantile τ ∈ (0,1) as input along with the state embedding and produces the corresponding quantile value.

### Key Implementation Components

The IQN notebooks split implementation across two distinct components:

- **Quantile network** (`ImplicitQuantileNet` or equivalent): encodes a scalar τ into a feature embedding using cosine basis functions. This is separately listed in Code 12-7 (TF) and Code 12-8 (PyTorch).
- **Agent class** (`IQNAgent`): combines the state encoder and the quantile network. The agent samples multiple τ values per forward pass both for action selection and for loss computation. Listed in Code 12-9 (TF) and Code 12-10 (PyTorch).

### TensorFlow vs. PyTorch Variants

| Aspect | TF variant | PyTorch variant |
|---|---|---|
| File | `PongNoFrameskip-v4_IQN_tf.ipynb` | `PongNoFrameskip-v4_IQN_torch.ipynb` |
| Network definition | Code 12-7 | Code 12-8 |
| Agent definition | Code 12-9 | Code 12-10 |

Sources: [zh2023/code.md:106-109](), [README.md:44]()

---

## Algorithm-to-File Mapping

**Figure: Algorithms, Classes, and Source Files**

```mermaid
graph LR
    subgraph "CategoricalDQN"
        CDQN_TF_NB["PongNoFrameskip-v4_CategoricalDQN_tf.ipynb"]
        CDQN_TOR_NB["PongNoFrameskip-v4_CategoricalDQN_torch.ipynb"]
        CDQN_CLS["CategoricalDQNAgent\nWrappedEnv"]
    end

    subgraph "QR-DQN"
        QRDQN_TF_NB["PongNoFrameskip-v4_QRDQN_tf.ipynb"]
        QRDQN_TOR_NB["PongNoFrameskip-v4_QRDQN_torch.ipynb"]
        QRDQN_CLS["QRDQNAgent"]
    end

    subgraph "IQN"
        IQN_TF_NB["PongNoFrameskip-v4_IQN_tf.ipynb"]
        IQN_TOR_NB["PongNoFrameskip-v4_IQN_torch.ipynb"]
        IQN_CLS["IQNAgent\nImplicitQuantileNet"]
    end

    CDQN_TF_NB --- CDQN_CLS
    CDQN_TOR_NB --- CDQN_CLS
    QRDQN_TF_NB --- QRDQN_CLS
    QRDQN_TOR_NB --- QRDQN_CLS
    IQN_TF_NB --- IQN_CLS
    IQN_TOR_NB --- IQN_CLS
```

Sources: [README.md:44](), [zh2023/code.md:100-109]()

---

## Notes on Atari Requirements

- `PongNoFrameskip-v4` requires the full Gym Atari installation (`gym[atari]` and ALE ROM acceptance).
- The `NoFrameskip` suffix means no frame-skipping is applied at the environment level; instead, frame-skipping is handled explicitly by `AtariPreprocessing`.
- Training Atari agents is computationally more demanding than earlier chapters. The repository notes that all code runs on a CPU-only machine, though training time will be substantially longer without a GPU. See [README.md:17]() and the setup guides [2.1](#2.1), [2.2](#2.2).
- The wrapped environment class introduced in Code 12-2 is shared conceptually across all three algorithm notebooks; each notebook applies the same preprocessing stack.

Sources: [README.md:17](), [zh2023/code.md:100-109]()

---

# Page: Advanced Topics (Chapters 13–16)

# Advanced Topics (Chapters 13–16)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [zh2023/README.md](zh2023/README.md)
- [zh2023/code.md](zh2023/code.md)
- [zh2023/setup/setupmac.md](zh2023/setup/setupmac.md)
- [zh2023/setup/setupwin.md](zh2023/setup/setupwin.md)

</details>



This page documents the implementations for Chapters 13–16 of the book, covering four specialized areas: multi-armed bandits (regret minimization), tree-based planning (AlphaZero), imitation learning and RLHF (behavior cloning, GAIL), and partially observable MDPs (POMDP value iteration). These chapters sit outside the core MDP-based RL arc covered in Chapters 2–12.

For background on the standard agent code pattern used throughout the repository, see [3.1](#3.1). For the distributional RL chapter that precedes this group, see [3.9](#3.9).

> **Chapter numbering note**: The zh2023 and en2024 editions swap the order of Chapters 15 and 16. In zh2023, Chapter 15 is IL/RLHF and Chapter 16 is POMDP. In en2024, Chapter 15 is POMDP and Chapter 16 is IL/RLHF. This page follows the zh2023 ordering (IL=15, POMDP=16) as stated in the page purpose, but both file sets are present in `en2024/code/`.

---

## Chapter Summary

| Chapter | Topic | Environment | Algorithms | Frameworks |
|---------|-------|-------------|------------|------------|
| 13 | Multi-Armed Bandits | `BernoulliMAB-v0`, `GaussianMAB-v0` | ε-greedy, UCB1, Bayesian UCB, Thompson Sampling | None (pure NumPy) |
| 14 | Tree Search | `TicTacToe-v0` | ExhaustiveSearch, AlphaZero | TF + PyTorch |
| 15 (zh2023) / 16 (en2024) | Imitation Learning / RLHF | `HumanoidBulletEnv-v0` | BehaviorClone, GAIL-PPO | TF + PyTorch |
| 16 (zh2023) / 15 (en2024) | POMDP | `Tiger-v0` | Belief Value Iteration, PBVI | None (pure NumPy) |

Sources: [README.md:45-49](), [zh2023/README.md:37-41]()

---

## Environment Setup Requirements

The chapters in this group have different dependency requirements:

| Chapter | Minimum Install | Needs TF/PyTorch | Extra Packages |
|---------|----------------|-----------------|---------------|
| 13 | ✓ | No | — |
| 14 | — | Yes | `boardgame2` |
| 15 (IL/RLHF) | — | Yes | `pybullet` (separate env recommended) |
| 16 (POMDP) | ✓ | No | — |

Chapters 13 and 16 (POMDP) run with only the minimum Anaconda + Gym install described in [2.1](#2.1) / [2.2](#2.2). The `boardgame2` package (Chapter 14) and `pybullet` (Chapter 15) require dedicated installation steps.

> **PyBullet compatibility**: `HumanoidBulletEnv-v0` does not work with Gym ≥ 0.25 together with PyBullet 3.2.4. PyBullet uses the deprecated `metadata["render.modes"]` key, which Gym 0.25 renamed to `metadata["render_modes"]`. Creating a separate conda environment for Chapter 15 is strongly recommended.

Sources: [zh2023/setup/setupwin.md:9](), [zh2023/setup/setupwin.md:72](), [zh2023/setup/setupwin.md:114](), [zh2023/setup/setupwin.md:135-146](), [zh2023/setup/setupwin.md:148-163](), [zh2023/README.md:44-45]()

---

## Chapter 13: Multi-Armed Bandits

**Environment**: Custom `BernoulliMABEnv` and `GaussianMABEnv` classes, both registered as Gym environments under the IDs `BernoulliMAB-v0` and `GaussianMAB-v0`.

**Goal**: Minimize cumulative regret, not maximize episodic return as in standard RL.

### Notebooks

| File | Content |
|------|---------|
| `en2024/code/BernoulliMABEnv-v0_demo.ipynb` | `BernoulliMABEnv` class, Gym registration, ε-greedy, UCB1, Bayesian UCB, Thompson Sampling agents |
| `en2024/code/GaussianMABEnv_demo.ipynb` | `GaussianMABEnv` class with UCB agent |

### Agents Implemented

The Bernoulli MAB notebook demonstrates several regret-minimizing strategies in sequence:

1. **ε-greedy**: Selects the empirically best arm with probability `1-ε`, a random arm with probability `ε`.
2. **UCB1 (Upper Confidence Bound)**: Selects the arm maximizing `Q̂(a) + c * sqrt(ln(t) / N(a))`.
3. **Bayesian UCB**: Uses a Beta posterior (for Bernoulli rewards) to compute the upper confidence bound.
4. **Thompson Sampling**: Samples from the Beta posterior and selects the arm with the highest sample.

Each strategy is evaluated by computing **average regret** over many runs.

**Diagram: Chapter 13 Code Structure**

```mermaid
graph TD
    subgraph "en2024/code/BernoulliMABEnv-v0_demo.ipynb"
        B_ENV["BernoulliMABEnv\n(gym.Env subclass)"]
        B_REG["gym.register\n(BernoulliMAB-v0)"]
        B_EPS["epsilon_greedy agent"]
        B_UCB["UCB1 agent"]
        B_BAYES["Bayesian UCB agent"]
        B_TS["Thompson Sampling agent"]
        B_REGRET["estimate_average_regret()"]
    end

    subgraph "en2024/code/GaussianMABEnv_demo.ipynb"
        G_ENV["GaussianMABEnv\n(gym.Env subclass)"]
        G_UCB["UCB agent\n(Gaussian variant)"]
    end

    B_ENV --> B_REG
    B_REG --> B_EPS
    B_REG --> B_UCB
    B_REG --> B_BAYES
    B_REG --> B_TS
    B_EPS --> B_REGRET
    B_UCB --> B_REGRET
    G_ENV --> G_UCB
```

Sources: [zh2023/code.md:110-116](), [README.md:45-46]()

---

## Chapter 14: Tree Search and AlphaZero

**Environment**: `TicTacToe-v0`, a two-player board game environment based on the `boardgame2` package. The `boardgame2` library provides a general `BoardGameEnv` base class and `KInARowEnv` subclass used to implement Tic-Tac-Toe.

**Goal**: Learn a policy for a two-player zero-sum game through self-play with Monte Carlo Tree Search.

### Notebooks

| File | Content |
|------|---------|
| `en2024/code/TicTacToe-v0_ExhaustiveSearch.ipynb` | Exhaustive search over game tree, self-play demo |
| `en2024/code/TicTacToe-v0_AlphaZero_tf.ipynb` | AlphaZero agent (TensorFlow) |
| `en2024/code/TicTacToe-v0_AlphaZero_torch.ipynb` | AlphaZero agent (PyTorch) |

### The `boardgame2` Package

The `boardgame2` library is referenced as an external package. Key classes used:

| Class | Role |
|-------|------|
| `BoardGameEnv` | Base Gym environment for two-player board games; implements `is_valid()`, `has_valid()`, `get_valid()`, `next_step()`, `get_next_state()` |
| `KInARowEnv` | Subclass implementing k-in-a-row win condition; provides `get_winner()` |

Sources: [zh2023/code.md:117-121]()

### AlphaZero Implementation

The AlphaZero agent uses MCTS guided by a neural network that outputs both a **policy head** (move probabilities) and a **value head** (position evaluation). Training proceeds via self-play.

Key components:

| Component | Description |
|-----------|-------------|
| Replay buffer | Stores `(state, MCTS policy, outcome)` triples from self-play |
| Network | Shared convolutional backbone with policy and value heads |
| MCTS | Uses network priors and UCB scores; called during both training and inference |
| Self-play loop | Agent plays against itself; game outcomes label all positions |

**Diagram: AlphaZero Agent Components**

```mermaid
graph LR
    subgraph "TicTacToe-v0_AlphaZero_tf.ipynb / _torch.ipynb"
        SelfPlay["self_play()"]
        MCTS["mcts_search()\nUCB-guided tree expansion"]
        Net_tf["AlphaZeroNet\n(TF: Conv + Dense)\n(Torch: Conv + Linear)"]
        Replay["AlphaZeroReplay\n(state, pi, z) buffer"]
        Agent["AlphaZeroAgent\n.decide()\n.learn()"]
        Train["train_loop\nepochs x self_play + learn"]
    end

    SelfPlay --> MCTS
    MCTS --> Net_tf
    SelfPlay --> Replay
    Replay --> Agent
    Net_tf --> Agent
    Agent --> Train
```

Sources: [zh2023/code.md:122-128](), [README.md:47]()

---

## Chapter 15: Imitation Learning and RLHF

**Environment**: `HumanoidBulletEnv-v0` from the `pybullet` physics simulation library. A humanoid robot locomotion task with a 44-dimensional observation space and 17-dimensional continuous action space.

**Goal**: Learn a policy by imitating expert demonstrations, without direct access to a reward function.

### Notebooks

| File | Content |
|------|---------|
| `en2024/code/HumanoidBulletEnv-v0_ClosedForm_demo.ipynb` | Environment exploration, camera adjustment, interaction demo |
| `en2024/code/HumanoidBulletEnv-v0_BC_tf.ipynb` | Behavior Cloning agent (TensorFlow) |
| `en2024/code/HumanoidBulletEnv-v0_BC_torch.ipynb` | Behavior Cloning agent (PyTorch) |
| `en2024/code/HumanoidBulletEnv-v0_GAILPPO_tf.ipynb` | GAIL-PPO agent (TensorFlow) |
| `en2024/code/HumanoidBulletEnv-v0_GAILPPO_torch.ipynb` | GAIL-PPO agent (PyTorch) |

### Behavior Cloning (BC)

Behavior Cloning is supervised learning: the agent network is trained to minimize the prediction error between its actions and expert actions. It does not interact with the environment during training.

Components:

| Component | Description |
|-----------|-------------|
| Expert replay buffer | Stores `(state, action)` pairs collected from a pre-trained expert policy |
| BC agent network | Maps states to actions via a feedforward network |
| `learn()` | Supervised regression loss (MSE on actions) |

Sources: [zh2023/code.md:131-133]()

### GAIL with PPO (GAIL-PPO)

Generative Adversarial Imitation Learning trains a discriminator to distinguish expert from agent trajectories, then uses the discriminator output as a shaped reward signal for PPO.

| Component | Description |
|-----------|-------------|
| Discriminator network | Binary classifier: expert vs. agent `(state, action)` pairs |
| PPO policy network | Actor-critic updated with discriminator-based reward |
| Discriminator loss | Binary cross-entropy between expert and agent batches |
| PPO update | Standard clipped surrogate objective; reward = `-log(D(s,a))` or `log(D(s,a))` |

**Diagram: IL Methods Comparison**

```mermaid
graph TD
    subgraph "BehaviorClone (BC)"
        Expert1["expert_replay\n(s, a) pairs"]
        BCNet["BCAgent network\nstate -> action"]
        SupervisedLoss["MSE loss\n(pred_action vs expert_action)"]
        Expert1 --> BCNet
        BCNet --> SupervisedLoss
    end

    subgraph "GAILPPO"
        Expert2["expert_replay\n(s, a) pairs"]
        Disc["Discriminator\n(s,a) -> P(expert)"]
        PPOActor["PPO Actor-Critic\nstate -> action + value"]
        ShapedReward["-log D(s,a)\nas PPO reward"]
        DiscLoss["Binary cross-entropy\nD on expert vs agent"]
        Expert2 --> Disc
        PPOActor --> ShapedReward
        Disc --> ShapedReward
        ShapedReward --> PPOActor
        Disc --> DiscLoss
    end
```

Sources: [zh2023/code.md:129-135](), [README.md:49]()

---

## Chapter 16: Partially Observable MDPs (POMDP)

**Environment**: Custom `TigerEnv`, a classic POMDP problem. The agent must decide between three actions (listen, open-left, open-right) with only noisy observations about which door hides the tiger.

**Goal**: Solve the POMDP optimally using belief-state value iteration.

### Notebooks

| File | Content |
|------|---------|
| `en2024/code/Tiger-v0_ClosedForm.ipynb` | `TigerEnv` class, Gym registration, optimal policy for γ=1 |
| `en2024/code/Tiger-v0_Plan_demo.ipynb` | Belief value iteration, point-based value iteration (PBVI) |

### The `TigerEnv` Class

`TigerEnv` is a custom `gym.Env` implementation registered under `Tiger-v0`. It models:

- **State space**: 2 states (tiger left / tiger right)
- **Observation space**: 2 observations (hear left / hear right), with noise probability
- **Action space**: 3 actions (listen, open left, open right)

Sources: [zh2023/code.md:136-138]()

### Belief-State Value Iteration

Since states are not directly observable, the agent maintains a **belief state** — a probability distribution over states given the observation history. The POMDP is solved as an MDP over the belief simplex.

| Method | Description |
|--------|-------------|
| Belief Value Iteration | Iterates over a discretized grid of beliefs; represents value function as max of linear alpha-vectors |
| Point-Based Value Iteration (PBVI) | Maintains a finite set of belief points; updates alpha-vectors only at those points |

**Diagram: Tiger-v0 POMDP Solution Pipeline**

```mermaid
graph LR
    subgraph "Tiger-v0_ClosedForm.ipynb"
        TigerEnv["TigerEnv\n(gym.Env)"]
        GymReg2["gym.register\n(Tiger-v0)"]
        OptPolicy["closed_form_policy\ngamma=1 special case"]
        TigerEnv --> GymReg2
        GymReg2 --> OptPolicy
    end

    subgraph "Tiger-v0_Plan_demo.ipynb"
        BeliefVI["belief_value_iteration()\nalpha-vector set"]
        PBVI["point_based_value_iteration()\nbelief point set"]
        BeliefUpdate["belief_update(b, a, o)\nBayes filter step"]
        Policy["act(belief)\nargmax over alpha-vectors"]

        BeliefUpdate --> BeliefVI
        BeliefUpdate --> PBVI
        BeliefVI --> Policy
        PBVI --> Policy
    end

    GymReg2 --> BeliefVI
    GymReg2 --> PBVI
```

Sources: [zh2023/code.md:136-141](), [README.md:48]()

---

## File Index

The following table maps all notebooks in this section to their locations:

| Chapter | Algorithm | TF Notebook | PyTorch Notebook |
|---------|-----------|-------------|-----------------|
| 13 | UCB (Bernoulli MAB) | `en2024/code/BernoulliMABEnv-v0_demo.ipynb` | _(not applicable)_ |
| 13 | UCB (Gaussian MAB) | `en2024/code/GaussianMABEnv_demo.ipynb` | _(not applicable)_ |
| 14 | ExhaustiveSearch | `en2024/code/TicTacToe-v0_ExhaustiveSearch.ipynb` | _(framework-free)_ |
| 14 | AlphaZero | `en2024/code/TicTacToe-v0_AlphaZero_tf.ipynb` | `en2024/code/TicTacToe-v0_AlphaZero_torch.ipynb` |
| 15 | BehaviorClone | `en2024/code/HumanoidBulletEnv-v0_BC_tf.ipynb` | `en2024/code/HumanoidBulletEnv-v0_BC_torch.ipynb` |
| 15 | GAIL-PPO | `en2024/code/HumanoidBulletEnv-v0_GAILPPO_tf.ipynb` | `en2024/code/HumanoidBulletEnv-v0_GAILPPO_torch.ipynb` |
| 16 | Tiger-v0 ClosedForm | `en2024/code/Tiger-v0_ClosedForm.ipynb` | _(not applicable)_ |
| 16 | Belief Value Iteration | `en2024/code/Tiger-v0_Plan_demo.ipynb` | _(not applicable)_ |

Each `.ipynb` notebook has a corresponding `.html` file in the same directory for browser-based viewing without running a Jupyter server.

Sources: [README.md:45-49](), [zh2023/code.md:110-141]()

---

# Page: Reference Materials

# Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [en2024/abbreviation.md](en2024/abbreviation.md)
- [en2024/abbreviation_zh.md](en2024/abbreviation_zh.md)
- [en2024/gym.md](en2024/gym.md)
- [en2024/notation.md](en2024/notation.md)
- [en2024/notation_zh.md](en2024/notation_zh.md)
- [en2024/toc.md](en2024/toc.md)
- [zh2023/abbreviation.md](zh2023/abbreviation.md)
- [zh2023/gym.md](zh2023/gym.md)
- [zh2023/notation.md](zh2023/notation.md)

</details>



This section indexes the standalone reference documents bundled with the repository. These documents provide lookup tables and API notes that support reading both the book text and the code examples. They do not contain algorithm implementations — for those, see [Algorithm Implementations](#3). For environment setup, see [Getting Started](#2).

Three reference documents are maintained per edition:

| Document | File (en2024) | File (zh2023) | Covered In |
|---|---|---|---|
| Mathematical Notation | `en2024/notation.md` | `zh2023/notation.md` | Page [4.1](#4.1) |
| Abbreviations | `en2024/abbreviation.md` | `zh2023/abbreviation.md` | Page [4.2](#4.2) |
| Gym API Guide | `en2024/gym.md` | `zh2023/gym.md` | Page [4.3](#4.3) |

Sources: [en2024/notation.md:1-5](), [en2024/abbreviation.md:1-4](), [en2024/gym.md:1-21]()

---

## Reference Document Locations

The following diagram shows how the reference files are organized within the repository structure.

**Reference file layout across editions**

```mermaid
graph TD
    REPO["rl-book repository"]

    REPO --> EN2024["en2024/"]
    REPO --> ZH2023["zh2023/"]

    EN2024 --> EN_NOT["notation.md\n(English)"]
    EN2024 --> EN_ABB["abbreviation.md\n(English)"]
    EN2024 --> EN_GYM["gym.md\n(English)"]
    EN2024 --> EN_NOT_ZH["notation_zh.md\n(Chinese translation)"]
    EN2024 --> EN_ABB_ZH["abbreviation_zh.md\n(Chinese translation)"]

    ZH2023 --> ZH_NOT["notation.md\n(Chinese)"]
    ZH2023 --> ZH_ABB["abbreviation.md\n(Chinese)"]
    ZH2023 --> ZH_GYM["gym.md\n(Chinese)"]
```

Sources: [en2024/notation.md:1-1](), [en2024/abbreviation.md:1-1](), [en2024/gym.md:1-1](), [zh2023/notation.md:1-1](), [zh2023/abbreviation.md:1-1](), [zh2023/gym.md:1-1]()

---

## Mathematical Notation

Full details are covered in [Mathematical Notation (4.1)](#4.1). The notation files define typographic conventions and a symbol lookup table used uniformly throughout all book chapters and code.

**Typographic rules summary:**

| Convention | Example | Meaning |
|---|---|---|
| Upper-case serif | $X$ | Random variable or random event (numeric) |
| Lower-case serif | $x$ | Deterministic variable (numeric) |
| Sans-serif | $\mathsfit{X}$ | Event (not necessarily numeric, e.g. action, state) |
| Bold lower-case | $\mathbf{w}$ | Vector |
| Bold upper-case | $\mathbf{F}$ | Matrix |
| Calligraphic | $\mathcal{S}$ | Set (e.g. state space, action space) |
| Fraktur | $\mathfrak{f}$ | Mapping or operator |

**Key symbol categories** (from [en2024/notation.md:16-114]()):

| Category | Symbols | Description |
|---|---|---|
| State / Action | $\mathsfit{S}$, $\mathsfit{s}$, $\mathsfit{A}$, $\mathsfit{a}$ | State and action (sans-serif = non-numeric events) |
| Spaces | $\mathcal{S}$, $\mathcal{A}$, $\mathcal{R}$, $\mathcal{O}$ | State, action, reward, observation spaces |
| Value functions | $V$, $v$, $Q$, $q$ | State value, action value |
| Policy | $\mathit\Pi$, $\pi$, $\pi_\ast$ | Policy and optimal policy |
| Returns / Rewards | $G$, $g$, $R$, $r$ | Return and reward |
| TD concepts | $\mathit\Delta$, $\delta$, $e$, $\mathbf{z}$ | TD error, eligibility trace (scalar and vector) |
| Parameters | $\mathbf{w}$, $\boldsymbol\uptheta$ | Value function parameters, policy parameters |
| Training | $\alpha$, $\gamma$, $\lambda$, $\varepsilon$ | Learning rate, discount, eligibility decay, exploration |
| Operators | $\mathfrak{B}_\pi$, $\mathfrak{b}_\ast$, $\mathfrak{u}$ | Bellman expectation, Bellman optimal, belief update |

Sources: [en2024/notation.md:1-114](), [zh2023/notation.md:1-101]()

---

## Abbreviations

Full details are covered in [Abbreviations (4.2)](#4.2). The abbreviation files provide a single alphabetically ordered table. The abbreviations fall into three broad groups.

**Algorithm names (selected):**

| Abbreviation | Full Name |
|---|---|
| DQN | Deep Q Network |
| PPO | Proximal Policy Optimization |
| SAC | Soft Actor–Critic |
| TRPO | Trust Region Policy Optimization |
| DDPG | Deep Deterministic Policy Gradient |
| TD3 | Twin Delay Deep Deterministic Policy Gradient |
| SQL | Soft Q Learning |
| VPG | Vanilla Policy Gradient |
| ARS | Augmented Random Search |
| IQN | Implicit Quantile Networks |
| GAIL | Generative Adversarial Imitation Learning |

**Markov process taxonomy (selected):**

| Abbreviation | Full Name |
|---|---|
| MDP | Markov Decision Process |
| POMDP | Partially Observable Markov Decision Process |
| SMDP | Semi-Markov Decision Process |
| CTMDP | Continuous-Time Markov Decision Process |
| DTMDP | Discrete-Time Markov Decision Process |

**General ML / hardware:**

| Abbreviation | Full Name |
|---|---|
| RL | Reinforcement Learning |
| DL | Deep Learning |
| SGD | Stochastic Gradient Descent |
| CNN | Convolutional Neural Network |
| GPU | Graphics Processing Unit |
| RLHF | Reinforcement Learning with Human Feedback |

Sources: [en2024/abbreviation.md:1-107](), [zh2023/abbreviation.md:1-103]()

---

## Gym API Guide

Full details are covered in [Gym API Reference (4.3)](#4.3). The `gym.md` files document the Gym classes used across all code examples. The guide cross-references book section numbers alongside each class.

**Gym class hierarchy used in the codebase:**

```mermaid
graph TD
    GymEnv["gym.Env\n(base environment class)"]
    GymSpace["gym.spaces.Space\n(base space class)"]
    GymWrapper["gym.Wrapper\n(base wrapper class)"]

    GymEnv --> obsSpace["observation_space\n: Space"]
    GymEnv --> actSpace["action_space\n: Space"]

    GymSpace --> Box["gym.spaces.Box\n(continuous, np.ndarray values)\nSection 1.6.2"]
    GymSpace --> Discrete["gym.spaces.Discrete\n(finite integer set)\nSection 1.6.2"]
    GymSpace --> Tuple["gym.spaces.Tuple\n(composite space)\nSection 4.3.1"]

    GymWrapper --> TimeLimit["gym.wrappers.TimeLimit\nSection 1.6.2"]
    GymWrapper --> TransformReward["gym.wrappers.TransformReward\nSection 11.3.1"]
    GymWrapper --> AtariPreprocessing["gym.wrappers.AtariPreprocessing\nSection 12.6.3"]
    GymWrapper --> FrameStack["gym.wrappers.FrameStack\nSection 12.6.3"]
```

Sources: [en2024/gym.md:1-21](), [en2024/gym.md:23-50](), [en2024/gym.md:65-124](), [en2024/gym.md:125-174]()

**`gym.Env` interface summary:**

| Member | Type | Description |
|---|---|---|
| `reset()` | method | Initialize new episode; returns `(observation, info)` |
| `step(action)` | method | One interaction step; returns `(observation, reward, terminated, truncated, info)` |
| `render()` | method | Visualize environment; mode controlled by `render_mode` |
| `close()` | method | Release environment resources |
| `observation_space` | attribute | Instance of a `Space` subclass |
| `action_space` | attribute | Instance of a `Space` subclass |
| `reward_range` | attribute | `tuple[float, float]` |
| `spec` | attribute | Task spec (e.g. `max_episode_steps`) |
| `unwrapped` | property | Access wrapped environment before wrapping |

**Gym environments referenced by chapter:**

| Chapter | Environment | Key Space Type |
|---|---|---|
| 2 | `CliffWalking-v0` | `Discrete` |
| 3 | `FrozenLake-v1` | `Discrete` |
| 4 | `Blackjack-v1` | `Tuple` |
| 5 | `Taxi-v3` | `Discrete` |
| 6 | `MountainCar-v0` | `Box` |
| 7 | `CartPole-v0` | `Discrete` |
| 8 | `Acrobot-v1` | `Discrete` |
| 9 | `Pendulum-v1` | `Box` |
| 10 | `LunarLander-v2` / `LunarLanderContinuous-v2` | `Discrete` / `Box` |
| 11 | `BipedalWalker-v3` | `Box` |
| 12 | `PongNoFrameskip-v4` | `Discrete` + `AtariPreprocessing` + `FrameStack` |

Sources: [en2024/gym.md:48-64](), [zh2023/gym.md:49-63]()

**Wrapper classes and their roles:**

```mermaid
graph LR
    env["gym.Env instance"]

    env --> TL["TimeLimit(env, max_episode_steps)\nTruncates episode at step limit\nsets truncated=True"]
    env --> TR["TransformReward(env, f)\nApplies function f to each reward\nUsed in Ch 11 BipedalWalker"]
    env --> AP["AtariPreprocessing(env)\nGrayscale, resize, frameskip\nUsed in Ch 12 Pong"]
    AP --> FS["FrameStack(env, num_stack)\nStacks n frames as single obs\nTypically n=4 for Atari"]
```

Sources: [en2024/gym.md:125-174](), [zh2023/gym.md:129-182]()

---

# Page: Mathematical Notation

# Mathematical Notation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zh2019/README.md](zh2019/README.md)
- [zh2019/notation/zh2019notation.html](zh2019/notation/zh2019notation.html)
- [zh2023/notation.md](zh2023/notation.md)

</details>



This page documents the mathematical notation conventions used throughout the *Reinforcement Learning: Theory and Python Implementation* book series. These conventions apply uniformly across all chapters and all supported editions (`zh2019`, `zh2023`, `en2024`). The primary reference files are [zh2023/notation.md:1-101]() and the equivalent `en2024/notation.md`.

Local notation overrides may be defined within specific chapters or sections; those take precedence over the global definitions listed here.

For algorithm abbreviations (DQN, PPO, SAC, TRPO, etc.), see [Abbreviations](#4.2). For the Gym environment API used in code, see [Gym API Reference](#4.3).

---

## Typographic Conventions

Five orthogonal rules govern all notation. The role of any symbol can be determined from its appearance alone.

| Appearance | Semantic Role |
|:---|:---|
| Uppercase italic | Random variable or random event |
| Lowercase italic | Deterministic variable or value |
| Sans-serif italic (e.g., $\mathsfit{X}$) | Non-numeric entity — not necessarily a number (state, action, observation, trajectory) |
| **Bold** (e.g., $\mathbf{w}$, $\mathbf{F}$) | Vector or matrix (matrices are always uppercase even when deterministic) |
| Calligraphic (e.g., $\mathcal{X}$) | Set or space |
| Gothic / Fraktur (e.g., $\mathfrak{f}$) | Mapping or operator |
| Upright / Roman (e.g., $\text{E}$, $\Pr$) | Statistical operator or mathematical constant |

The **case** rule and **font** rule are orthogonal and compose. For example:

| Symbol | Appearance | Meaning |
|:---|:---|:---|
| $\mathsfit{S}$ | sans-serif uppercase | Random state event (non-numeric) |
| $\mathsfit{s}$ | sans-serif lowercase | Specific deterministic state event |
| $V$ | serif uppercase italic | Random numeric state-value estimate |
| $v_\pi$ | serif lowercase italic | Deterministic state value of policy $\pi$ |
| $\mathbf{w}$ | bold lowercase | Deterministic parameter vector |
| $\mathcal{S}$ | calligraphic | State space (a set) |

Statistical operators — $\text{E}$, $\Pr$, $\text{Var}$, $\text{H}$ — are always upright to distinguish them from italic variable names.

Sources: [zh2023/notation.md:3-10]()

---

**Diagram: Typographic Style to Semantic Role**

```mermaid
graph LR
    a1["Uppercase italic (S, A, R, G, Q, V)"] --> m1["Random variable or event"]
    a2["Lowercase italic (s, a, r, g, q, v)"] --> m2["Deterministic value"]
    a3["Sans-serif italic (mathsfit-S, mathsfit-A, mathsfit-O)"] --> m3["Non-numeric entity"]
    a4["Bold (bold-w, bold-theta, bold-z, bold-F)"] --> m4["Vector or matrix"]
    a5["Calligraphic (calS, calA, calR, calD)"] --> m5["Set or space"]
    a6["Gothic or Fraktur (frak-f, frak-B_pi, frak-b_pi)"] --> m6["Mapping or operator"]
    a7["Upright Roman (E, Pr, Var, H, text-e)"] --> m7["Statistical operator or constant"]
```

Sources: [zh2023/notation.md:3-10]()

---

## Symbol Reference

### Environment, States, and Actions

| Symbol | Meaning |
|:---|:---|
| $\mathsfit{S}$, $\mathsfit{s}$ | State — random event / specific state event |
| $\mathcal{S}$ | State space |
| $\mathcal{S}^+$ | State space including terminal state |
| $\mathsfit{A}$, $\mathsfit{a}$ | Action — random event / specific action event |
| $\mathcal{A}$ | Action space |
| $\mathsfit{O}$, $\mathsfit{o}$ | Observation (partially observable tasks) |
| $\mathsfit{T}$, $\mathsfit{t}$ | Trajectory |
| $\mathsfit{B}$, $\mathsfit{b}$ | Belief (partially observable tasks) |
| $\mathcal{B}^+$ | Belief space with terminal belief |
| $p$ | Probability value; transition dynamics function |
| $\mathbf{P}$ | Transition probability matrix |
| $D$ | Episode-end indicator |
| $T$ | Number of steps in an episode (random variable) |
| $t$ | Time step index |

Sources: [zh2023/notation.md:18-21](), [zh2023/notation.md:47-48](), [zh2023/notation.md:57-62]()

---

### Rewards and Returns

| Symbol | Meaning |
|:---|:---|
| $R$, $r$ | Reward — random variable / scalar value |
| $\mathcal{R}$ | Reward space |
| $G$, $g$ | Return (cumulative discounted reward) — random variable / scalar value |
| $U$, $u$ | TD target (bootstrapped return estimate); lowercase $u$ additionally denotes an upper confidence bound |

Sources: [zh2023/notation.md:39](), [zh2023/notation.md:55-56](), [zh2023/notation.md:63]()

---

### Value Functions

| Symbol | Meaning |
|:---|:---|
| $V$, $v$ | State value (estimate) |
| $V_\pi$, $v_\pi$ | State value function of policy $\pi$ (uppercase form used only in distributional RL) |
| $V_*$, $v_*$ | Optimal state value |
| $\mathbf{v}$ | Vector representation of state values |
| $Q$, $q$ | Action value (estimate) |
| $Q_\pi$, $q_\pi$ | Action value function of policy $\pi$ |
| $Q_*$, $q_*$ | Optimal action value |
| $\mathbf{q}$ | Vector representation of action values |
| $A$, $a$ | Advantage function ($Q - V$) |
| $\mathit{\Psi}$ | Generalized Advantage Estimate (GAE) |

Sources: [zh2023/notation.md:17-18](), [zh2023/notation.md:51-54](), [zh2023/notation.md:64-67](), [zh2023/notation.md:90]()

---

### Policies

| Symbol | Meaning |
|:---|:---|
| $\mathit{\Pi}$, $\pi$ | Policy — random / deterministic |
| $\pi_*$ | Optimal policy |
| $h$ | Action preference (used in softmax policy parameterizations) |
| $B$, $b$ | Baseline in policy gradient; ($b$ lowercase only) behavior policy in off-policy learning |
| $\rho$ | Visitation frequency; importance sampling ratio in off-policy algorithms |
| $\boldsymbol{\rho}$ | Vector representation of visitation frequency |

Sources: [zh2023/notation.md:20](), [zh2023/notation.md:41](), [zh2023/notation.md:80-81](), [zh2023/notation.md:85-86]()

---

### Learning and Algorithm Parameters

| Symbol | Meaning |
|:---|:---|
| $\alpha$ | Learning rate |
| $\gamma$ | Discount factor |
| $\varepsilon$ | Exploration parameter (e.g., $\varepsilon$-greedy) |
| $\mathit{\Delta}$, $\delta$ | TD error (temporal difference error) |
| $e$ | Eligibility trace (scalar) |
| $\lambda$ | Decay strength of eligibility trace |
| $\beta$ | Reinforce strength in eligibility trace algorithms; distortion function in distributional RL |
| $\mathbf{w}$ | Parameter vector for value function approximation |
| $\boldsymbol{\theta}$ | Parameter vector for policy function approximation |
| $\mathbf{z}$ | Parameter vector for eligibility traces |
| $\vartheta$ | Convergence threshold for value iteration |
| $k$ | Iteration index |
| $\ell$ | Loss |
| $\mathbf{g}$ | Gradient vector |
| $\nabla$ | Gradient operator |
| $\mathbf{F}$ | Fisher information matrix |

Sources: [zh2023/notation.md:34](), [zh2023/notation.md:38](), [zh2023/notation.md:40](), [zh2023/notation.md:43-44](), [zh2023/notation.md:69](), [zh2023/notation.md:72](), [zh2023/notation.md:74-84](), [zh2023/notation.md:98]()

---

### Statistical Operators, Mappings, and Constants

| Symbol | Meaning |
|:---|:---|
| $\text{E}$ | Expectation |
| $\Pr$ | Probability |
| $\text{Var}$ | Variance |
| $\text{H}$ | Entropy |
| $\text{e}$ | Euler's number ($\approx 2.718$; upright to distinguish from eligibility trace $e$) |
| $\uppi$ | Circle constant ($\approx 3.14159$; upright to distinguish from policy $\pi$) |
| $\mathfrak{f}$ | Generic mapping |
| $\mathfrak{B}_\pi$, $\mathfrak{b}_\pi$ | Bellman expectation operator of policy $\pi$ (uppercase form used only in distributional RL) |
| $\mathfrak{B}_*$, $\mathfrak{b}_*$ | Bellman optimal operator |
| $\mathfrak{u}$ | Belief update operator (partially observable tasks) |

Sources: [zh2023/notation.md:22-23](), [zh2023/notation.md:35-37](), [zh2023/notation.md:42](), [zh2023/notation.md:62](), [zh2023/notation.md:68](), [zh2023/notation.md:82]()

---

### Distance and Divergence

| Symbol | Meaning |
|:---|:---|
| $d$, $d_\infty$ | Metrics |
| $d_f$ | $f$-divergence |
| $d_\text{KL}$ | KL divergence |
| $d_\text{JS}$ | JS divergence |
| $d_\text{TV}$ | Total variation |

Sources: [zh2023/notation.md:27-31]()

---

### Experience Replay

| Symbol | Meaning |
|:---|:---|
| $\mathcal{D}$ | Set of stored experience (replay buffer) |
| $\mathcal{B}$ | A batch of transitions sampled from experience replay; also belief space in POMDP contexts |

Sources: [zh2023/notation.md:24](), [zh2023/notation.md:33]()

---

### Special Relation Symbols

| Symbol | Meaning |
|:---|:---|
| $\stackrel{\text{d}}{=}$ | Same distribution |
| $\stackrel{\text{a.e.}}{=}$ | Equal almost everywhere |
| $<$, $\leqslant$, $\geqslant$, $>$ | Numeric comparison; element-wise vector comparison |
| $\prec$, $\preccurlyeq$, $\succcurlyeq$, $\succ$ | Partial order relations (used for policy improvement ordering) |
| $\ll$ | Absolute continuity |
| $\varnothing$ | Empty set |
| $\sim$ | Obeys a distribution; utility equivalence in distributional RL |
| $\|\cdot\|$ | Absolute value (scalar); element-wise absolute value (vector/matrix); cardinality (set) |

Sources: [zh2023/notation.md:92-100]()

---

### Advanced and Specialized Symbols

These symbols appear in later chapters on distributional RL (Ch. 12), semi-MDP (Ch. 13), POMDP (Ch. 16), and GAE.

| Symbol | Meaning | Context |
|:---|:---|:---|
| $\phi$ | Quantile | Distributional RL |
| $\mathit{\Omega}$, $\omega$ | Cumulative probability in distributional RL; ($\omega$ only) conditional probability in POMDP | Distributional RL / POMDP |
| ${\Large\tau}$, $\tau$ | Sojourn time | Semi-Markov Decision Processes |
| $c$ | Count value; linear programming objective coefficient | MAB / Ch. 2 LP |
| $\mathit{\Psi}$ | Generalized Advantage Estimate (GAE) | Actor-Critic (Ch. 8) |
| $o$ | Observation probability; asymptotic infinitesimal | POMDP / asymptotics |
| $O$, $\tilde{O}$ | Asymptotic upper bounds | Complexity analysis |

Sources: [zh2023/notation.md:45-46](), [zh2023/notation.md:75](), [zh2023/notation.md:87-90]()

---

## Notation to Code Mapping

The following diagrams trace key mathematical symbols to their concrete representations in the Python agent implementations.

**Diagram: Key Symbols Mapped to Code Variables and Files**

```mermaid
graph LR
    subgraph "Book Symbol"
        bs1["gamma - discount factor"]
        bs2["alpha - learning rate"]
        bs3["delta - TD error"]
        bs4["lambda - eligibility decay"]
        bs5["bold-w - value function parameters"]
        bs6["bold-theta - policy parameters"]
        bs7["bold-z - eligibility trace vector"]
        bs8["q_pi - action value function"]
        bs9["v_pi - state value function"]
        bs10["pi(a|s) - policy"]
    end
    subgraph "Python Code Entity"
        pc1["gamma arg - Agent.__init__() all chapters"]
        pc2["alpha arg - Agent.__init__() all chapters"]
        pc3["td_error local var - learn() method"]
        pc4["lambda_ arg - Agent.__init__() Ch. 5 and 8"]
        pc5["self.w numpy array - tile-coding agents Ch. 6"]
        pc6["network.parameters() or self.actor - Ch. 7-11"]
        pc7["self.z - EligibilityTraceActorCriticAgent Ch. 8"]
        pc8["self.q_table dict - QLearningAgent Ch. 4-5"]
        pc9["self.v numpy array - DP agents Ch. 3"]
        pc10["Agent.decide() return value - all chapters"]
    end
    bs1 --> pc1
    bs2 --> pc2
    bs3 --> pc3
    bs4 --> pc4
    bs5 --> pc5
    bs6 --> pc6
    bs7 --> pc7
    bs8 --> pc8
    bs9 --> pc9
    bs10 --> pc10
```

Sources: [zh2023/notation.md:69](), [zh2023/notation.md:72](), [zh2023/notation.md:74-84]()

---

**Diagram: Typographic Style to Python Representation Pattern**

```mermaid
graph LR
    subgraph "Typographic Category"
        t1["Uppercase italic (S, A, R, G, Q, V)"]
        t2["Lowercase italic (s, a, r, g, q, v)"]
        t3["Lowercase bold (w, theta, z, g)"]
        t4["Uppercase bold (F, P, v-vec, q-vec)"]
        t5["Calligraphic (calS, calA, calR, calD, calB)"]
        t6["Sans-serif italic (mathsfit-S, mathsfit-A, mathsfit-O)"]
        t7["Gothic or Fraktur (frak-f, frak-B_pi)"]
    end
    subgraph "Python Pattern"
        p1["Sampled value from env.step() or env.reset()"]
        p2["Scalar float or int in arithmetic"]
        p3["1-D numpy array or flat nn.Parameter tensor"]
        p4["2-D numpy array or nn.Parameter matrix"]
        p5["gym.Space instance (observation_space, action_space)"]
        p6["int, str, or tuple - not used in arithmetic directly"]
        p7["Python callable - function, method, or nn.Module"]
    end
    t1 --> p1
    t2 --> p2
    t3 --> p3
    t4 --> p4
    t5 --> p5
    t6 --> p6
    t7 --> p7
```

Sources: [zh2023/notation.md:3-10]()

---

The parameter naming pattern in `Agent.__init__()` constructors across the codebase follows the convention closely: `gamma` for $\gamma$, `alpha` for $\alpha$, `lambda_` for $\lambda$ (trailing underscore avoids shadowing Python's built-in `lambda` keyword). The policy parameter vector $\boldsymbol{\theta}$ becomes the weights of a TensorFlow or PyTorch network, accessed via `model.trainable_variables` (TF) or `network.parameters()` (PyTorch) in the deep RL chapters (7–12). The value function parameter vector $\mathbf{w}$ appears explicitly as `self.w` in tile-coding implementations in Chapter 6, before being absorbed into neural network weights in deeper chapters.

For the specific agent implementations that use these symbols, see [Common Agent Implementation Pattern](#3.1) and the chapter-specific algorithm pages [3.2](#3.2) through [3.10](#3.10).

Sources: [zh2023/notation.md:1-101]()

---

# Page: Abbreviations

# Abbreviations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zh2023/abbreviation.md](zh2023/abbreviation.md)

</details>



## Purpose and Scope

This page documents the abbreviation glossary used throughout the book and its companion code. The glossary covers three main categories:

1. **Markov process family** — a structured set of 27 abbreviations for process variants across time, observability, and process-type dimensions
2. **RL and planning algorithm names** — acronyms for algorithms implemented in the codebase (DQN, PPO, SAC, TRPO, DDPG, SARSA, etc.)
3. **General ML/AI and hardware terms** — supporting terminology used in algorithm descriptions

The reference is maintained in two files, one per active edition:
- `zh2023/abbreviation.md` — three-column table: abbreviation, Chinese full name, English full name
- `en2024/abbreviation.md` — two-column table: abbreviation, English full name

For mathematical symbol conventions (Greek letters, value function notation, etc.), see [Mathematical Notation](#4.1). For Gym API types referenced in algorithm implementations, see [Gym API Reference](#4.3).

---

## Markov Process Family

### Naming Construction

Each abbreviation in this family is formed by combining up to three independent components:

| Component | Options | Marker |
|---|---|---|
| Time prefix (optional) | general, Discrete-Time, Continuous-Time | (none), `DT`, `CT` |
| Observability / Markov-type modifier (optional) | standard, Partially Observable, Semi-Markov | (none), `PO`, `S` |
| Process type suffix (required) | Process, Reward Process, Decision Process | `MP`, `MRP`, `MDP` |

When the `S` (Semi-Markov) modifier is applied, it replaces the `M` in the process-type suffix. For example: `DT` + `S` + `MDP` → `DTSMDP`, not `DTSMMDP`.

**Markov Process abbreviation construction scheme:**

```mermaid
graph TD
    ROOT["Abbreviation"] --> TIME_N["Time Prefix (optional)"]
    ROOT --> MOD_N["Markov Type Modifier (optional)"]
    ROOT --> SUFF_N["Process Type Suffix (required)"]
    TIME_N --> DT_VAL["DT = Discrete-Time"]
    TIME_N --> CT_VAL["CT = Continuous-Time"]
    TIME_N --> NONE_T_VAL["(none) = general"]
    MOD_N --> PO_VAL["PO = Partially Observable"]
    MOD_N --> S_VAL["S = Semi-Markov (replaces M in suffix)"]
    MOD_N --> NONE_M_VAL["(none) = standard Markov"]
    SUFF_N --> MP_VAL["MP = Markov Process"]
    SUFF_N --> MRP_VAL["MRP = Markov Reward Process"]
    SUFF_N --> MDP_VAL["MDP = Markov Decision Process"]
```

### Complete Family Matrix

| Time | Standard Markov | Partially Observable | Semi-Markov |
|------|----------------|---------------------|-------------|
| **(general)** | `MP` · `MRP` · `MDP` | `POMP` · `POMRP` · `POMDP` | `SMP` · `SMRP` · `SMDP` |
| **Discrete-Time (`DT`)** | `DTMP` · `DTMRP` · `DTMDP` | `DTPOMP` · `DTPOMRP` · `DTPOMDP` | `DTSMP` · `DTSMRP` · `DTSMDP` |
| **Continuous-Time (`CT`)** | `CTMP` · `CTMRP` · `CTMDP` | `CTPOMP` · `CTPOMRP` · `CTPOMDP` | `CTSMP` · `CTSMRP` · `CTSMDP` |

`MDP` and `POMDP` are the most directly implemented in the codebase: all standard Gym environments model `MDP` dynamics, and `POMDP` is implemented explicitly in Chapter 16 (`Tiger-v0`). See [Advanced Topics (Chapters 13–16)](#3.10).

Sources: [zh2023/abbreviation.md:16-39](), [zh2023/abbreviation.md:56-60](), [zh2023/abbreviation.md:71-73](), [zh2023/abbreviation.md:86-88]()

---

## RL and Planning Algorithm Abbreviations

### Algorithm-to-Notebook Mapping

**RL algorithm abbreviations and their corresponding chapter implementations in `en2024/code/`:**

```mermaid
graph LR
    subgraph TabularMethods["Tabular Methods (Ch 2-5)"]
        DP_N["DP"] --> ch3_N["chapter03\nFrozenLake-v1"]
        MC_N["MC"] --> ch4_N["chapter04\nBlackjack-v1"]
        SARSA_N2["SARSA / TD"] --> ch5_N["chapter05\nTaxi-v3"]
    end
    subgraph ValueBased["Value-Based Deep RL"]
        DQN_N2["DQN / DoubleDQN / DuelDQN"] --> ch6_N["chapter06\nMountainCar-v0"]
        QRDQN_N["QR-DQN / IQN"] --> ch12_N["chapter12\nPongNoFrameskip-v4"]
    end
    subgraph PolicyGradient["Policy Gradient"]
        VPG_N2["VPG"] --> ch7_N["chapter07\nCartPole-v0"]
        AC_N2["AC / PPO / NPG / TRPO / OffPAC"] --> ch8_N["chapter08\nAcrobot-v1"]
        DPG_N2["DPG / DDPG / TD3"] --> ch9_N["chapter09\nPendulum-v1"]
        SAC_N2["SQL / SAC"] --> ch10_N["chapter10\nLunarLander-v2"]
    end
    subgraph AdvancedMethods["Advanced Methods (Ch 11-16)"]
        ES_N2["ES / ARS"] --> ch11_N["chapter11\nBipedalWalker-v3"]
        UCB_N2["MAB / UCB"] --> ch13_N["chapter13\nBernoulliMAB-v0"]
        MCTS_N2["MCTS / APV-MCTS"] --> ch14_N["chapter14\nTicTacToe-v0"]
        IL_N2["BC / GAIL / IL"] --> ch15_N["chapter15\nHumanoidBulletEnv-v0"]
        PBVI_N2["POMDP / PBVI"] --> ch16_N["chapter16\nTiger-v0"]
    end
```

Sources: [zh2023/abbreviation.md:5-103]()

### Algorithm Abbreviation to Agent Class Name

Agent class names follow the abbreviation as prefix with `Agent` suffix. The shared interface (`reset`, `step`, `close`, `learn`) is described in [Common Agent Implementation Pattern](#3.1). Deep RL agents are provided in two notebook variants per abbreviation: `_tf.ipynb` (TensorFlow) and `_torch.ipynb` (PyTorch).

**Abbreviation-to-Agent-class mapping:**

```mermaid
graph LR
    subgraph TDValueBased["TD and Value-Based"]
        SARSA_C2["SARSA"] --> SARSAAgent_C["SARSAAgent"]
        DQN_C2["DQN"] --> DQNAgent_C["DQNAgent"]
        QRDQN_C2["QR-DQN"] --> QRDQNAgent_C["QRDQNAgent"]
        IQN_C2["IQN"] --> IQNAgent_C["IQNAgent"]
    end
    subgraph PolicyGrad["Policy Gradient"]
        VPG_C2["VPG"] --> VPGAgent_C["VPGAgent"]
        PPO_C2["PPO"] --> PPOAgent_C["PPOAgent"]
        NPG_C2["NPG"] --> NPGAgent_C["NPGAgent"]
        TRPO_C2["TRPO"] --> TRPOAgent_C["TRPOAgent"]
    end
    subgraph ContControl["Continuous Control"]
        DDPG_C2["DDPG"] --> DDPGAgent_C["DDPGAgent"]
        TD3_C2["TD3"] --> TD3Agent_C["TD3Agent"]
        SAC_C2["SAC"] --> SACAgent_C["SACAgent"]
        SQL_C2["SQL"] --> SQLAgent_C["SQLAgent"]
    end
    subgraph ILAgents["Imitation Learning"]
        BC_C2["BC"] --> BCAgent_C["BehaviorCloneAgent"]
        GAIL_C2["GAIL"] --> GAILAgent_C["GAILAgent"]
    end
```

Sources: [zh2023/abbreviation.md:5-103]()

### Full Algorithm Reference Table

| Abbreviation | Full Name | Notes |
|---|---|---|
| A3C | Asynchronous Advantage Actor–Critic | Parallel training variant of AC |
| AC | Actor–Critic | Base family for Chapter 8 agents |
| APV-MCTS | Asynchronous Policy and Value MCTS | AlphaZero-style tree search (Ch 14) |
| ARS | Augmented Random Search | Gradient-free (Ch 11) |
| BC | Behavior Cloning | Supervised IL (Ch 15) |
| CG | Conjugate Gradient | Used internally in TRPO |
| DDPG | Deep Deterministic Policy Gradient | Ch 9 |
| DP | Dynamic Programming | Ch 3 |
| DPG | Deterministic Policy Gradient | Base for DDPG, TD3, OPDAC |
| DQN | Deep Q Network | Ch 6 |
| DRL | Deep Reinforcement Learning | — |
| ES | Evolution Strategy | Ch 11 |
| FIM | Fisher Information Matrix | Used in NPG, TRPO |
| GAIL | Generative Adversarial Imitation Learning | Ch 15 |
| HRL | Hierarchical Reinforcement Learning | — |
| IL | Imitation Learning | Umbrella for BC and GAIL (Ch 15) |
| IQN | Implicit Quantile Networks | Distributional RL (Ch 12) |
| MAB | Multi-Arm Bandit | Ch 13 |
| MARL | Multi-Agent Reinforcement Learning | — |
| MC | Monte Carlo | Episode-based return estimation (Ch 4) |
| MCTS | Monte Carlo Tree Search | Used in AlphaZero (Ch 14) |
| MTRL | Multi-Task Reinforcement Learning | — |
| NPG | Natural Policy Gradient | Ch 8 |
| OffPAC | Off-Policy Actor–Critic | Ch 8 |
| OPDAC | Off-Policy Deterministic Actor–Critic | Off-policy variant of DPG |
| OU | Ornstein Uhlenbeck | Correlated exploration noise in DDPG |
| PBVI | Point-Based Value Iteration | Approximate POMDP solver (Ch 16) |
| PER | Prioritized Experience Replay | Replay buffer variant |
| PG | Policy Gradient | General method family |
| PPO | Proximal Policy Optimization | Clipped surrogate objective (Ch 8) |
| PUCT | Predictor-Upper Confidence bounds applied to Trees | AlphaZero node selection |
| QF | Quantile Function | Distributional RL (IQN) |
| QR | Quantile Regression | Base loss for QR-DQN |
| QR-DQN | Quantile Regression Deep Q Network | Distributional RL (Ch 12) |
| RLHF | Reinforcement Learning with Human Feedback | Ch 15 |
| SAC | Soft Actor–Critic | Maximum entropy RL (Ch 10) |
| SARSA | State-Action-Reward-State-Action | On-policy TD control (Ch 5) |
| SGD | Stochastic Gradient Descent | Standard gradient optimizer |
| SQL | Soft Q Learning | Maximum entropy Q-learning (Ch 10) |
| TD | Temporal Difference | Bootstrapped value estimation (Ch 5) |
| TD3 | Twin Delay Deep Deterministic Policy Gradient | Ch 9 |
| TRM | Trust Region Method | General constrained policy update |
| TRPO | Trust Region Policy Optimization | KL-constrained PG (Ch 8) |
| UCB | Upper Confidence Bound | MAB exploration (Ch 13) |
| UCB1 | Upper Confidence Bound 1 | Classic UCB variant |
| UCBVI | Upper Confidence Bound Value Iteration | Exploration-aware VI |
| UCT | Upper Confidence bounds applied to Trees | MCTS node selection rule |
| VI | Value Iteration | Bellman optimality iteration (Ch 3, Ch 16) |
| VNM | von Neumann Morgenstern | Utility theory foundation |
| VPG | Vanilla Policy Gradient | Basic REINFORCE-style PG (Ch 7) |

Sources: [zh2023/abbreviation.md:5-103]()

---

## Statistical and Mathematical Terms

| Abbreviation | Full Name | Usage in Codebase |
|---|---|---|
| CDF | Cumulative Distribution Function | Return distribution analysis |
| FIM | Fisher Information Matrix | `NPGAgent`, `TRPOAgent` optimization |
| GP | Gaussian Process | Probabilistic modeling |
| JSD | Jensen-Shannon Divergence | Distribution distance metric |
| KLD | Kullback–Leibler Divergence | TRPO constraint, policy regularization |
| MSE | Mean Squared Error | Value function training loss |
| OU | Ornstein Uhlenbeck | Exploration noise in `DDPGAgent` |
| PDF | Probability Distribution Function | Continuous policy distributions |
| PMF | Probability Mass Function | Discrete policy distributions |
| QF | Quantile Function | `IQNAgent` output |
| QR | Quantile Regression | `QRDQNAgent` loss function |
| TV | Total Variation | Distribution distance metric |
| VNM | von Neumann Morgenstern | Utility theory foundation |

Sources: [zh2023/abbreviation.md:12-13](), [zh2023/abbreviation.md:41](), [zh2023/abbreviation.md:44](), [zh2023/abbreviation.md:50-51](), [zh2023/abbreviation.md:59](), [zh2023/abbreviation.md:65](), [zh2023/abbreviation.md:67](), [zh2023/abbreviation.md:70](), [zh2023/abbreviation.md:76-77](), [zh2023/abbreviation.md:96](), [zh2023/abbreviation.md:102]()

---

## Deep Learning and General ML Terms

| Abbreviation | Full Name |
|---|---|
| AI | Artificial Intelligence |
| CNN | Convolutional Neural Network |
| DL | Deep Learning |
| DRL | Deep Reinforcement Learning |
| GAN | Generative Adversarial Network |
| GPT | Generative Pre-trained Transformer |
| ML | Machine Learning |
| ReLU | Rectified Linear Unit |
| RL | Reinforcement Learning |
| SGD | Stochastic Gradient Descent |
| SOTA | State-Of-The-Art |

Sources: [zh2023/abbreviation.md:7-8](), [zh2023/abbreviation.md:14](), [zh2023/abbreviation.md:26](), [zh2023/abbreviation.md:30](), [zh2023/abbreviation.md:42-48](), [zh2023/abbreviation.md:57](), [zh2023/abbreviation.md:80-81](), [zh2023/abbreviation.md:85](), [zh2023/abbreviation.md:89]()

---

## Hardware and Infrastructure Terms

| Abbreviation | Full Name | Notes |
|---|---|---|
| API | Application Programming Interface | `gym.Env` interface used throughout |
| CPU | Central Processing Unit | All repo examples run on CPU; no GPU required |
| GPU | Graphics Processing Unit | Optional; not required by any example |
| RAM | Random Access Memory | Replay buffers in DQN, DDPG, SAC, TD3 agents |
| TPU | Tensor Processing Unit | Referenced in text; not required |

Sources: [zh2023/abbreviation.md:8](), [zh2023/abbreviation.md:15](), [zh2023/abbreviation.md:46](), [zh2023/abbreviation.md:79](), [zh2023/abbreviation.md:93]()

---

# Page: Gym API Reference

# Gym API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [en2024/abbreviation.md](en2024/abbreviation.md)
- [en2024/abbreviation_zh.md](en2024/abbreviation_zh.md)
- [en2024/gym.md](en2024/gym.md)
- [en2024/notation.md](en2024/notation.md)
- [en2024/notation_zh.md](en2024/notation_zh.md)
- [en2024/toc.md](en2024/toc.md)
- [zh2023/gym.md](zh2023/gym.md)

</details>



This page documents the Gym 0.26 API as referenced throughout the rl-book codebase: the `gym.Env` environment interface, `gym.spaces` space classes, and `gym.Wrapper` subclasses. The content here corresponds to the source annotations in [en2024/gym.md:1-175]() and [zh2023/gym.md:1-182]().

This page covers the Gym API surface that the agent implementations interact with. For the agent-side interface (the `Agent` class, `play_episode`, training loops), see [3.1](#3.1). For environment-specific details per chapter, see [3.2](#3.2)–[3.10](#3.10).

---

## Overview

Gym provides a standardized interface between RL agents and environments. The three primary API layers are:

**Class hierarchy diagram: Gym API layers**

```mermaid
graph TD
    gymEnv["gym.Env\n(base class)"]
    gymWrapper["gym.Wrapper\n(base class, also subclass of gym.Env)"]
    gymSpace["gym.spaces.Space\n(base class)"]

    gymEnv --> obsSpace["observation_space\n: Space"]
    gymEnv --> actSpace["action_space\n: Space"]

    gymSpace --> Box["gym.spaces.Box"]
    gymSpace --> Discrete["gym.spaces.Discrete"]
    gymSpace --> Tuple["gym.spaces.Tuple"]
    gymSpace --> Others["Dict, MultiBinary,\nMultiDiscrete, Graph,\nSequence, Text"]

    gymWrapper --> TimeLimit["gym.wrappers.TimeLimit"]
    gymWrapper --> TransformReward["gym.wrappers.TransformReward"]
    gymWrapper --> AtariPreprocessing["gym.wrappers.AtariPreprocessing"]
    gymWrapper --> FrameStack["gym.wrappers.FrameStack"]
```

Sources: [en2024/gym.md:7-20]()

---

## Environment Classes (`gym.Env`)

All environments in the book are subclasses of `gym.Env`. The base class is defined in `gym/core.py` at line 35.

### Member Functions

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `reset()` | `seed`, `options` | `(observation, info)` | Initializes a new episode. |
| `step()` | `action` | `(observation, reward, terminated, truncated, info)` | Advances the environment by one step. |
| `render()` | — | — | Visualizes the environment; mode is set by `render_mode`. |
| `close()` | — | — | Releases environment resources. |

### Member Attributes

| Attribute | Type | Description |
|---|---|---|
| `observation_space` | `Space` | Specifies the type and bounds of observations. |
| `action_space` | `Space` | Specifies the type and bounds of actions. |
| `reward_range` | `tuple[float, float]` | The minimum and maximum possible reward values. |
| `spec` | `EnvSpec` | Task specification, including `max_episode_steps`. |
| `metadata` | `dict` | Basic info; `metadata['render_modes']` lists supported render modes. |
| `render_mode` | `str` | Active render mode; must be a value from `metadata['render_modes']`. |
| `np_random` | RNG | Random number generator maintained by the environment. |
| `unwrapped` | `Env` | The innermost unwrapped environment instance (useful when wrappers are applied). |

Sources: [en2024/gym.md:24-39]()

### Environments Used Per Chapter

| Chapter | Environment ID | Source File |
|---|---|---|
| 2 | `CliffWalking-v0` | `gym/envs/toy_text/cliffwalking.py` |
| 3 | `FrozenLake-v1` | `gym/envs/toy_text/frozen_lake.py` |
| 4 | `Blackjack-v1` | `gym/envs/toy_text/blackjack.py` |
| 5 | `Taxi-v3` | `gym/envs/toy_text/taxi.py` |
| 1, 6 | `MountainCar-v0` | `gym/envs/classic_control/mountain_car.py` |
| 7 | `CartPole-v0` | `gym/envs/classic_control/cartpole.py` |
| 8 | `Acrobot-v1` | `gym/envs/classic_control/acrobot.py` |
| 9 | `Pendulum-v1` | `gym/envs/classic_control/pendulum.py` |
| 10 | `LunarLander-v2`, `LunarLanderContinuous-v2` | `gym/envs/box2d/lunar_lander.py` |
| 11 | `BipedalWalker-v3` | `gym/envs/box2d/bipedal_walker.py` |
| 12 | `PongNoFrameskip-v4` | Atari via ALE |

Sources: [en2024/gym.md:49-64]()

---

## Space Classes (`gym.spaces`)

Space classes serve two roles: they describe the type and valid range of observations or actions (analogous to a type system), and they can generate random samples via `sample()`. The random number generator used internally is `_np_random`, seeded via `seed()` (see `gym.utils.seeding`).

The `observation_space` and `action_space` attributes of any `gym.Env` instance must be `Space` instances.

### All Built-In Space Classes

| Space Class | Element Python Type | Description |
|---|---|---|
| `Space` | N/A | Abstract base class |
| `Box` | `np.ndarray` | Continuous or discrete bounded/unbounded arrays |
| `Discrete` | `int` | Finite integer set |
| `Tuple` | `tuple` | Product of heterogeneous spaces |
| `Dict` | `dict` | Named fields with per-field spaces |
| `MultiBinary` | `np.ndarray` | Binary arrays |
| `MultiDiscrete` | `np.ndarray` | Multiple discrete dimensions |
| `Graph` | `GraphInstance` | Graph-structured data |
| `Sequence` | `tuple` | Variable-length sequences |
| `Text` | `str` | String values |

Sources: [en2024/gym.md:75-89]()

### `gym.spaces.Box`

`Box` is the most common space class for continuous control and image-based environments. It represents spaces of the form $\mathbb{R}^n$, $\mathbb{N}^n$, $[i,j]^n$, or $\{i, i+1, \ldots, j\}^n$.

| Attribute | Description |
|---|---|
| `shape` | Shape of the `np.ndarray` elements, e.g. `(4,)` or `(84, 84, 4)` |
| `dtype` | NumPy dtype of elements |
| `low` | Lower bound per element; can be `-float('inf')` |
| `high` | Upper bound per element; can be `float('inf')` |

The `sample()` override picks among uniform, exponential, or Gaussian distributions per dimension depending on whether bounds exist. Integer `dtype` values are floored after sampling.

Sources: [en2024/gym.md:98-110]()

### `gym.spaces.Discrete`

Represents a finite integer set $\{\text{start}, \ldots, \text{start}+n-1\}$. Values are plain Python `int`. Used for discrete action spaces such as in `CliffWalking-v0`, `FrozenLake-v1`, `Blackjack-v1`, `Taxi-v3`, `CartPole-v0`, and `Acrobot-v1`.

Sources: [en2024/gym.md:111-117]()

### `gym.spaces.Tuple`

Represents a Cartesian product of heterogeneous spaces. The constructor accepts a `spaces` parameter — a list of `Space` instances, one per element in the output tuple. Used in the Blackjack chapter (book Section 4.3.1) where the observation is a tuple of values with different types.

Sources: [en2024/gym.md:118-123]()

---

## Wrapper Classes (`gym.Wrapper`)

Wrappers transform an existing `gym.Env` instance into a modified one. `gym.Wrapper` itself is a subclass of `gym.Env` (defined in `gym/core.py` at line 213), so wrapped environments satisfy the full `gym.Env` interface.

The inner environment is always accessible via the `unwrapped` property.

**Wrapper application flow diagram**

```mermaid
graph LR
    raw["raw gym.Env\n(e.g. BipedalWalker-v3)"]
    TL["TimeLimit\n(env, max_episode_steps)"]
    TR["TransformReward\n(env, f)"]
    agent["Agent\n.step() / .reset()"]

    raw --> TL
    TL --> TR
    TR --> agent
```

Sources: [en2024/gym.md:125-157]()

### `gym.wrappers.TimeLimit`

Limits each episode to a maximum number of steps. When the limit is reached, `step()` returns `truncated=True` (not `terminated=True`).

| Constructor Parameter | Description |
|---|---|
| `env` | The environment to wrap |
| `max_episode_steps` | Maximum steps before truncation |

For registered environments, the limit is stored in `env.spec.max_episode_steps`. Applied by default to most standard Gym environments when created via `gym.make()`.

Sources: [en2024/gym.md:140-148]()

### `gym.wrappers.TransformReward`

Applies an arbitrary function `f` to every reward signal returned by `step()`. Used in Chapter 11 (BipedalWalker-v3) to clip rewards.

| Constructor Parameter | Description |
|---|---|
| `env` | The environment to wrap |
| `f` | A callable `float -> float` applied to each reward |

Sources: [en2024/gym.md:150-157](), [en2024/gym.md:18]()

### Atari Wrappers

Two wrappers are specifically required for the Atari environment used in Chapter 12 (`PongNoFrameskip-v4`):

**Atari preprocessing pipeline diagram**

```mermaid
graph LR
    raw["PongNoFrameskip-v4\n(raw ALE env)"]
    AP["AtariPreprocessing\natari_preprocessing.py"]
    FS["FrameStack\nframe_stack.py\n(num_stack=4)"]
    agent["Distributional RL Agent\n(CategoricalDQN / QR-DQN / IQN)"]

    raw --> AP
    AP --> FS
    FS --> agent
```

#### `gym.wrappers.AtariPreprocessing`

Applies standard Atari preprocessing: frame downsampling, grayscale conversion, frame skipping, and no-op resets. Reduces raw ALE frames into a form suitable for neural network input.

Sources: [en2024/gym.md:164-168]()

#### `gym.wrappers.FrameStack`

Stacks the last `num_stack` observations together into a single observation. This is required because a single Atari frame captures position but not velocity. Atari agents conventionally stack 4 frames.

The stacked output is the `observation` returned by `reset()` and `step()`.

Sources: [en2024/gym.md:170-175]()

---

## `step()` Return Value: `terminated` vs `truncated`

Gym 0.26 distinguishes two episode-ending signals:

| Return Value | Meaning | Typical Cause |
|---|---|---|
| `terminated` | Natural end of MDP episode (absorbing state reached) | Game over, goal reached |
| `truncated` | Episode cut short by external limit | `TimeLimit` wrapper exceeded |

This distinction is relevant in all agent implementations. Both `terminated` and `truncated` being `False` means the episode continues; an episode is over when either is `True`.

Sources: [en2024/gym.md:26-28]()

---

## Cross-Reference: Gym Classes to Book Sections

| Gym Class | Book Section | Chapter Context |
|---|---|---|
| `gym.Env` | Section 1.6.2 | Introduction |
| `gym.spaces.Space` | Section 1.6.2 | Introduction |
| `gym.spaces.Box` | Section 1.6.2 | Introduction |
| `gym.spaces.Discrete` | Section 1.6.2 | Introduction |
| `gym.Wrapper` | Section 1.6.2 | Introduction |
| `gym.wrappers.TimeLimit` | Section 1.6.2 | Introduction |
| `gym.spaces.Tuple` | Section 4.3.1 | Monte Carlo / Blackjack |
| `gym.wrappers.TransformReward` | Section 11.3.1 | BipedalWalker reward clipping |
| `gym.wrappers.AtariPreprocessing` | Section 12.6.3 | Atari / Pong |
| `gym.wrappers.FrameStack` | Section 12.6.3 | Atari / Pong |

Sources: [en2024/gym.md:9-20]()

---

# Page: Errata

# Errata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.html)
- [en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb](en2024/code/Acrobot-v1_EligibilityTraceAC_torch.ipynb)
- [en2024/errata.md](en2024/errata.md)
- [zh2019/errata/201908.html](zh2019/errata/201908.html)
- [zh2019/errata/201911.html](zh2019/errata/201911.html)
- [zh2019/errata/201912.html](zh2019/errata/201912.html)
- [zh2019/errata/202009.html](zh2019/errata/202009.html)
- [zh2019/errata/202011.html](zh2019/errata/202011.html)
- [zh2019/errata/202101.html](zh2019/errata/202101.html)
- [zh2019/errata/202110.html](zh2019/errata/202110.html)
- [zh2023/errata.md](zh2023/errata.md)

</details>



This page documents the errata system for all book editions in the `ZhiqingXiao/rl-book` repository. It covers how correction records are organized per edition, the file formats used, how locations within the book are referenced, and a summary of the categories of errors corrected. For information about the book editions themselves (zh2019, en2022, en2023, zh2023, en2024), see [Book Editions](#1.1). For reference materials bundled alongside each edition, see [Reference Materials](#4).

---

## Errata File Organization

The repository uses different organizational strategies for errata depending on the edition. The Chinese 2019 edition (`zh2019`) uses one HTML file per printing. The Chinese 2023 and English 2024 editions use a single Markdown file each, scoped to specific printings as they accumulate corrections.

**Errata file locations by edition:**

| Edition | File(s) | Format | Scope |
|---|---|---|---|
| zh2019 | `zh2019/errata/YYYYMM.html` | HTML | One file per printing |
| zh2023 | `zh2023/errata.md` | Markdown | Cumulative, first printing (2023-07) |
| en2024 | `en2024/errata.md` | Markdown | Cumulative |

### zh2019: Per-Printing HTML Files

The `zh2019/errata/` directory contains one HTML file per printing, named by the printing date in `YYYYMM` format:

| File | Printing |
|---|---|
| `zh2019/errata/201908.html` | August 2019 |
| `zh2019/errata/201911.html` | November 2019 |
| `zh2019/errata/202009.html` | September 2020 |
| `zh2019/errata/202011.html` | November 2020 |
| `zh2019/errata/202101.html` | January 2021 |
| `zh2019/errata/202110.html` | October 2021 |

Each file is a standalone rendered HTML document (exported from a Typora Markdown editor). Readers identify their printing from the book's copyright page and look up the corresponding file.

Sources: [zh2019/errata/201908.html:1-10](), [zh2019/errata/201911.html:1-10](), [zh2019/errata/202009.html:1-10](), [zh2019/errata/202101.html:1-10](), [zh2019/errata/202110.html:1-10]()

### zh2023: Single Markdown File

`zh2023/errata.md` is scoped to the first printing (July 2023, first edition). The file header explicitly states this and provides the line-counting rule used throughout:

> 行数计算方法：行数从1开始数起，正文和通栏数学表达式均算，图表、算法不算。

In English: line numbers start at 1 and count body text and full-width block math expressions. Figures, tables, and algorithm pseudocode blocks are **not** counted.

Sources: [zh2023/errata.md:1-6]()

### en2024: Single Markdown File

`en2024/errata.md` is titled "Corrigendum" and uses section/page/line references as headings. It follows a consistent two-part format per entry: the erroneous text followed by the corrected replacement, separated by a `#### $\Downarrow$` marker.

Sources: [en2024/errata.md:1-10]()

---

## Entry Format

**Diagram: en2024/errata.md entry structure**

```mermaid
graph TD
    H2["## Location Header\n(Section / Page / Block)"]
    ERR["Erroneous text or code block"]
    SEP["#### ⇓"]
    FIX["Corrected text or code block"]
    H2 --> ERR --> SEP --> FIX
```

Sources: [en2024/errata.md:4-11]()

For `zh2023/errata.md`, the separator is `#### 改为` ("Change to").

**Example location headers from `en2024/errata.md`:**

```
## Section 1.6.3, Page 17, Code 1.2, Line 1 and Line 23
## Section 2.2.3, Page 43, Example 2.9, First block math
## Page 151, Code 5.5, Line 32
## Page 267, Code 8.6
```

Location references follow the pattern: `Section X.Y.Z` → `Page N` → specific location (named block, line number, paragraph, bullet point, or block math ordinal).

Sources: [en2024/errata.md:4-212]()

---

## Categories of Corrections

Errors fall into three categories: mathematical formula errors, code snippet errors, and textual errors.

**Diagram: Errata corrections mapped to source locations**

```mermaid
graph LR
    subgraph "en2024/errata.md"
        E1["Section 1.6.3 p.17\nCode 1.2 Line 1,23\nCloseFormAgent → ClosedFormAgent"]
        E2["Page 151 Code 5.5 Line 32\nv=reward+gamma*q.max()\n→ v=q[next_state].max()"]
        E3["Page 267 Code 8.6\noutput_size=self.action_n\n→ output_size=1"]
        E4["Page 268 Code 8.6\ntorch.as_tensor(state,...)\n→ torch.as_tensor(next_state,...)"]
        E5["Section 2.3 p.50\nimport concept\n→ important concept"]
        E6["Section 2.3.1 p.51\nsum from tau=1\n→ sum from tau=0"]
    end

    CAT_CODE["Code Errors"]
    CAT_MATH["Formula Errors"]
    CAT_TEXT["Textual Errors"]

    E1 --> CAT_CODE
    E2 --> CAT_CODE
    E3 --> CAT_CODE
    E4 --> CAT_CODE
    E5 --> CAT_TEXT
    E6 --> CAT_MATH
```

Sources: [en2024/errata.md:4-212]()

### Mathematical Formula Errors

These are the most numerous category. Common sub-types:

| Sub-type | Example (en2024) |
|---|---|
| Wrong summation index | $\sum_{\tau=1}$ → $\sum_{\tau=0}$ (Section 2.3.1, p.51) |
| Wrong variable | $\mathsfit{a}^{(0)}$ → $\mathsfit{s}^{(0)}$ (p.183) |
| Swapped labels | $q^{(0)}$ ↔ $q^{(1)}$ swap (p.154) |
| Wrong coefficient | $\frac{6}{11}$ → $-10$ (p.67) |
| Wrong matrix column | matrix had 5 columns, corrected to 6 (p.184) |
| Operator error | $\gamma$ factor dropped (p.186) |
| Wrong inequality | $\leq$ → $>$ (zh2023 p.363) |

Sources: [en2024/errata.md:35-178](), [zh2023/errata.md:15-100]()

### Code Snippet Errors

These affect executable code in the book's code listings. All code-level errors in `en2024/errata.md` that were confirmed in the repository appear in the `zh2023/errata.md` as well (same bugs, different page numbers). Identified errors:

**Diagram: Code errors in errata mapped to agent class and method**

```mermaid
graph TD
    subgraph "EligibilityTraceAC (Code 8.6)"
        CE1["critic_net output_size\nen2024 p.267 / zh2023 p.224\noutput_size=self.action_n\n→ output_size=1"]
        CE2["next_state_tensor\nen2024 p.268 / zh2023 p.225\ntorch.as_tensor(state,...)\n→ torch.as_tensor(next_state,...)"]
    end

    subgraph "QLearning (Code 5.5)"
        CE3["v assignment\nen2024 p.151\nv = reward + gamma * q[next_state].max()\n→ v = self.q[next_state].max()"]
    end

    subgraph "Code 1.2"
        CE4["Class name typo\nen2024 p.17\nCloseFormAgent → ClosedFormAgent"]
    end
```

Sources: [en2024/errata.md:129-210](), [zh2023/errata.md:351-378]()

**Specific code corrections in `en2024/errata.md`:**

1. **`CloseFormAgent` → `ClosedFormAgent`** — class name typo in Code 1.2, Line 1 and Line 23 [en2024/errata.md:4-11]()

2. **Q-Learning target computation** — Code 5.5, Line 32: the `v` target erroneously included `reward` and `terminated` terms that should not be there in this specific line [en2024/errata.md:129-136]()

3. **Critic network output size** — Code 8.6 (EligibilityTraceAC, PyTorch): `output_size=self.action_n` corrected to `output_size=1` because the critic outputs a scalar state value, not per-action values [en2024/errata.md:181-195]()

4. **Wrong variable in `next_state_tensor`** — Code 8.6 (EligibilityTraceAC, PyTorch): `torch.as_tensor(state, ...)` corrected to `torch.as_tensor(next_state, ...)` [en2024/errata.md:197-210]()

The critic output size bug and next_state variable bug also appear in `zh2023/errata.md` at pages 224–225 [zh2023/errata.md:351-378]().

### Textual Errors

Relatively rare in both editions. Example from `en2024/errata.md`:

- Section 2.3, Page 50: "import concept" → "important concept" [en2024/errata.md:27-33]()

The `zh2023/errata.md` contains additional text-level corrections such as terminology consistency ("累计概率" → "累积概率", i.e., "cumulative probability" spelling variant) and factual word changes in algorithm step descriptions [zh2023/errata.md:661-668]().

---

## Correspondence Between Editions

The `zh2023` and `en2024` editions share a common origin and thus many of the same corrections appear in both files — at different page numbers. The code-level corrections are identical.

**Diagram: Cross-edition errata correspondence**

```mermaid
graph LR
    subgraph "zh2023/errata.md"
        ZH_C1["p.224 Code 8-6\ncritic output_size=1"]
        ZH_C2["p.225 Code 8-6\nnext_state_tensor fix"]
    end
    subgraph "en2024/errata.md"
        EN_C1["p.267 Code 8.6\ncritic output_size=1"]
        EN_C2["p.268 Code 8.6\nnext_state_tensor fix"]
    end

    ZH_C1 -. "same bug" .-> EN_C1
    ZH_C2 -. "same bug" .-> EN_C2
```

Sources: [zh2023/errata.md:351-378](), [en2024/errata.md:181-210]()

---

## Summary: Errata by Edition

| Edition | File(s) | Format | Line ref. convention | Number of entries (approx.) |
|---|---|---|---|---|
| zh2019 | `zh2019/errata/YYYYMM.html` (6 files) | HTML per printing | Not standardized | Varies per printing |
| zh2023 | `zh2023/errata.md` | Markdown | Body lines + full-width math; no figures/tables/algos | ~80+ |
| en2024 | `en2024/errata.md` | Markdown | Section/page/block/line | ~20 |

The zh2019 HTML files are generated exports and are not designed for programmatic parsing. The zh2023 and en2024 Markdown files follow a consistent heading-per-entry structure suitable for sequential reading.

Sources: [zh2019/errata/201908.html:1-5](), [zh2023/errata.md:1-6](), [en2024/errata.md:1-4](), [README.md:89-90]()