<!-- source: DeepWiki mcp.deepwiki.com · repo ZhiqingXiao/rl-book · page 3 Algorithm Implementations · fetched 2026-11-13 -->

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

