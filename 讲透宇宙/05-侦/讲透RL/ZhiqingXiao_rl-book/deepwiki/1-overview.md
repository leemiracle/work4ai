<!-- source: DeepWiki mcp.deepwiki.com · repo ZhiqingXiao/rl-book · page 1 Overview · fetched 2026-11-13 -->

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

