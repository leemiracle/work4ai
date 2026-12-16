# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page describes the purpose, scope, and structure of the `Multi-agent-RL` repository. It covers the two primary areas the repository addresses: a foundational reinforcement learning curriculum and a set of production-quality multi-agent RL (MARL) algorithm implementations. For details on any individual algorithm or subsystem, see the child pages listed in the table of contents.

---

## Purpose and Scope

The repository serves two distinct but connected goals:

1. **Foundational RL learning resource** — Reproduces course material from Prof. Shiyu Zhao's RL curriculum (Westlake University), covering classical algorithms from dynamic programming through deep RL. Code lives in `RL_Learning-main/` and `动手学强化学习/`.

2. **MARL algorithm implementations** — Implements four complete MARL algorithms (MADDPG, MATD3, HAPPO, MAPPO) targeting the PettingZoo MPE suite of multi-agent environments, with a focus on continuous action spaces and the Predator-Prey pursuit-evasion task.

Each module is independently usable. Individual ZIP archives are published as GitHub Releases so modules can be downloaded without cloning the full repository.

Sources: [README.md:1-36](), [README_en.md:1-38]()

---

## Repository Modules

| Directory | Purpose | Status | Key Tech |
|---|---|---|---|
| `RL_Learning-main/` | Foundational RL algorithms (DP, MC, TD, DQN, Actor-Critic) | 90% complete | Custom `GridEnv`, `Render` |
| `动手学强化学习/` | Hands-on RL: DQN → DDPG progression | 100% complete | Gymnasium, PyTorch |
| `MADDPG_Continous/` | MADDPG for continuous action MPE | 100% complete | PettingZoo ≥1.25.0, PyTorch |
| `MATD3_Continous/` | MATD3 (twin delayed critic) for MPE | 100% complete | PettingZoo ≥1.25.0, PyTorch |
| `HAPPO-MAPPO_Continous_Heterogeneous/` | HAPPO and MAPPO for heterogeneous/homogeneous agents | 95% complete | PettingZoo ≥1.25.0, PyTorch |

Sources: [README.md:8-15](), [README_en.md:9-16]()

---

## Learning Path

The repository is organized as a progressive curriculum. The intended traversal order is:

**Repository learning progression diagram**

```mermaid
flowchart LR
  A["RL_Learning-main\n(DP, MC, TD, DQN)"] --> B["动手学强化学习\n(DQN → DDPG)"]
  B --> C["MADDPG_Continous\n(multi-agent DDPG)"]
  C --> D["MATD3_Continous\n(twin delayed critic)"]
  C --> E["HAPPO-MAPPO\n(PPO-based MARL)"]
```

Sources: [README.md:16-22](), [README_en.md:16-23]()

---

## High-Level System Architecture

The MARL modules share a consistent structural pattern. Each module contains an `agents/` directory with algorithm-specific classes, an `envs/` directory with PettingZoo wrappers, and entry-point scripts for training and evaluation.

**MARL module structure (common pattern)**

```mermaid
flowchart TD
  subgraph "Entry Points"
    T["main_train.py"]
    E["main_evaluate.py"]
    P["main_parameters.py"]
  end

  subgraph "Agent Layer"
    MA["MADDPG_agent / MATD3_agent\n(multi-agent controller)"]
    SA["DDPG_agent / TD3_agent\n(per-agent actor-critic)"]
    BUF["buffer.py\n(ReplayBuffer)"]
    ACT["NN_actor*.py"]
    CRT["NN_critic*.py"]
  end

  subgraph "Environment Layer"
    ENV["simple_tag_env.py\n(PettingZoo wrapper)"]
    DYN["custom_agents_dynamics.py\n(physics overrides)"]
  end

  subgraph "Utilities"
    RUN["runner.py\n(training loop)"]
    LOG["logger.py\n(logging / CSV)"]
  end

  P --> T
  T --> RUN
  RUN --> MA
  MA --> SA
  SA --> ACT
  SA --> CRT
  SA --> BUF
  RUN --> ENV
  ENV --> DYN
  E --> MA
  E --> ENV
  RUN --> LOG
```

Sources: [MADDPG_Continous/README.md:40-66](), [MATD3_Continous/readme.md:32-65]()

---

## Algorithms at a Glance

All four MARL algorithms follow the **Centralized Training with Decentralized Execution (CTDE)** paradigm: critics observe global state during training while actors execute using only local observations.

| Algorithm | Module | Critic Type | Policy Type | Key Feature |
|---|---|---|---|---|
| MADDPG | `MADDPG_Continous/agents/maddpg/` | Centralized, single Q | Deterministic | Baseline CTDE implementation |
| MATD3 | `MATD3_Continous/agents/` | Centralized, twin Q | Deterministic | Overestimation reduction via dual critics, delayed updates |
| HAPPO | `HAPPO-MAPPO_Continous_Heterogeneous/` | Shared | Stochastic (PPO) | Per-agent heterogeneous actors, protection factor |
| MAPPO | `HAPPO-MAPPO_Continous_Heterogeneous/` | Shared | Stochastic (PPO) | Homogeneous agents, MLP or RNN actor options |

For detailed documentation of each algorithm, see pages [2.1](#2.1), [2.2](#2.2), [2.3](#2.3), and [2.4](#2.4).

Sources: [README.md:80-154](), [README_en.md:88-164](), [MATD3_Continous/readme_en.md:79-87]()

---

## Environments

**Foundational RL** uses a custom `GridEnv` class (a tabular grid world with configurable rewards and transitions). See page [5.1](#5.1).

**MARL modules** use the [PettingZoo MPE](https://github.com/Farama-Foundation/PettingZoo) suite, specifically:
- `simple_tag_v3` — Predator-Prey pursuit-evasion (primary target)
- `simple_adversary_v3`
- `simple_spread_v3`

Each MARL module wraps the base MPE environment in a custom `simple_tag_env.py` that overrides reward functions and physical parameters. See page [5.2](#5.2).

**Environment dependency map**

```mermaid
flowchart LR
  subgraph "Foundational RL"
    GE["GridEnv\n(RL_Learning-main/envs/)"]
    R["Render\n(visualization)"]
    GE --> R
  end

  subgraph "MARL Modules"
    PZ["pettingzoo.mpe\nsimple_tag_v3\nsimple_adversary_v3\nsimple_spread_v3"]
    STE["simple_tag_env.py\n(custom wrapper)"]
    CAD["custom_agents_dynamics.py\n(physics overrides)"]
    PZ --> STE
    CAD --> STE
  end

  subgraph "Algorithms"
    MADDPG["MADDPG_agent"]
    MATD3["MATD3_agent"]
    HAPPO["HAPPO agent"]
    MAPPO["MAPPO agent"]
  end

  STE --> MADDPG
  STE --> MATD3
  STE --> HAPPO
  STE --> MAPPO
```

Sources: [MADDPG_Continous/README.md:183-200](), [MATD3_Continous/readme_en.md:67-78](), [README_en.md:89-90]()

---

## Python Requirements

- **Python**: 3.11.8+
- **PyTorch**: installed separately from pytorch.org
- **PettingZoo**: 1.25.0 (MPE environments; `pip install pettingzoo==1.25.0`)
- **Environment files**: each module's `utils/` directory contains platform-specific conda YAML files and `pip-requirements.txt`

| Platform | Conda file | pip requirements |
|---|---|---|
| Windows / macOS Intel | `utils/conda-environment.yml` | `utils/pip-requirements.txt` |
| Linux (Ubuntu) | `utils/linux_environment.yml` | `utils/pip-requirements.txt` |
| macOS Apple Silicon | `utils/mac_arm_M4_environment.yml` | `utils/pip-requirements_mac_arm_M4.txt` |

For full installation instructions, see page [1.2](#1.2).

Sources: [MADDPG_Continous/README.md:69-133](), [MATD3_Continous/readme_en.md:89-148]()

---

## Key Code Entry Points

| Script | Module | Role |
|---|---|---|
| `MADDPG_Continous/main_train.py` | MADDPG | Start training |
| `MADDPG_Continous/main_evaluate.py` | MADDPG | Evaluate saved model |
| `MADDPG_Continous/main_parameters.py` | MADDPG | Hyperparameter configuration |
| `MADDPG_Continous/main_evaluate_save_render2gif.py` | MADDPG | Render evaluation to GIF |
| `MATD3_Continous/main/main_train.py` | MATD3 | Start training |
| `MATD3_Continous/main/main_evaluate.py` | MATD3 | Evaluate saved model |
| `MATD3_Continous/main/main_parameters.py` | MATD3 | Hyperparameter configuration |

Sources: [MADDPG_Continous/README_EN.md:38-66](), [MATD3_Continous/readme_en.md:32-65]()

---

# Page: System Architecture and Learning Path

# System Architecture and Learning Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



## Overview

The Multi-agent-RL repository implements a structured progression from foundational reinforcement learning to production-ready multi-agent systems. The repository contains six independently distributable modules organized in three stages: (1) foundational RL theory using tabular methods, (2) deep RL with neural network function approximation, and (3) multi-agent RL implementing CTDE (Centralized Training with Decentralized Execution) paradigm.

**Repository Organization and Module Dependencies:**

```mermaid
graph TB
    subgraph "Educational Foundation"
        RL["RL_Learning-main/<br/>Importance: 77.22"]
        RL_SCRIPTS["scripts/<br/>Chapters 4-10"]
        RL_ENV["grid_env.py<br/>GridEnv class"]
        RL_SOLVER["solver.py<br/>Solve base class"]
        RL --> RL_SCRIPTS
        RL --> RL_ENV
        RL --> RL_SOLVER
        
        HANDS["动手学强化学习/<br/>hands_on_RL"]
        HANDS_DQN["DQN.py<br/>class DQN"]
        HANDS_DDPG["DDPG.py<br/>class Actor, Critic"]
        HANDS --> HANDS_DQN
        HANDS --> HANDS_DDPG
    end
    
    subgraph "Production MARL Algorithms"
        MADDPG["MADDPG_Continous/<br/>Importance: 83.74"]
        MADDPG_AGENT["agents/maddpg/<br/>MADDPG_agent.py"]
        MADDPG_DDPG["DDPG_agent.py"]
        MADDPG --> MADDPG_AGENT
        MADDPG_AGENT --> MADDPG_DDPG
        
        MATD3["MATD3_Continous/<br/>Importance: 83.74 + 5.32"]
        MATD3_AGENT["agents/<br/>MATD3_agent.py"]
        MATD3_TD3["TD3_agent.py"]
        MATD3 --> MATD3_AGENT
        MATD3_AGENT --> MATD3_TD3
        
        HAPPO["HAPPO-MAPPO_Continous/<br/>Heterogeneous<br/>Importance: 25.08"]
        HAPPO_MAIN["HAPPO_main.py"]
        HAPPO_CLASS["HAPPO_MPE class"]
        HAPPO --> HAPPO_MAIN
        HAPPO_MAIN --> HAPPO_CLASS
        
        MAPPO["MAPPO_Continous/<br/>Homogeneous<br/>Importance: 8.93"]
        MAPPO_MAIN["MAPPO_main.py"]
        MAPPO_CLASS["MAPPO_MPE class"]
        MAPPO --> MAPPO_MAIN
        MAPPO_MAIN --> MAPPO_CLASS
    end
    
    subgraph "Shared Environment"
        ENV["PettingZoo MPE v1.25.0<br/>simple_tag_v3"]
        ENV_CUSTOM["envs/simple_tag_env.py<br/>Custom rewards"]
        ENV --> ENV_CUSTOM
    end
    
    subgraph "Release Infrastructure"
        GH["GitHub Actions<br/>.github/workflows/<br/>pack-folders.yml"]
        RELEASES["Six ZIP archives<br/>Independent download"]
        GH --> RELEASES
    end
    
    RL_SOLVER -.->|"Foundation for"| HANDS_DQN
    HANDS_DDPG -.->|"Extended to"| MADDPG_DDPG
    MADDPG_AGENT -.->|"Enhanced with twin critics"| MATD3_AGENT
    HANDS_DDPG -.->|"Alternative approach"| HAPPO_CLASS
    
    MADDPG --> ENV_CUSTOM
    MATD3 --> ENV_CUSTOM
    HAPPO --> ENV_CUSTOM
    MAPPO --> ENV_CUSTOM
    
    RL --> GH
    HANDS --> GH
    MADDPG --> GH
    MATD3 --> GH
    HAPPO --> GH
    MAPPO --> GH
```

**Architecture Properties:**
- **Python Version:** 3.11.8+ required
- **Module Count:** 6 standalone packages
- **Learning Path:** Tabular methods → Deep RL → Multi-agent coordination
- **MARL Paradigm:** CTDE (Centralized Training with Decentralized Execution)
- **Environment Progression:** `GridEnv` (5×5 grid) → `PettingZoo MPE` (continuous multi-agent)
- **Distribution:** Automated via GitHub Actions workflow

The architecture supports two usage patterns: (1) sequential learning following the complete curriculum, or (2) direct download of specific MARL implementations for research deployment.

Sources: [README.md:1-22](), [README.md:38-155](), [README_en.md:1-23]()

## Pedagogical Module Organization

### Repository Module Hierarchy

The repository implements a three-tier learning hierarchy with increasing algorithmic complexity:

**Module Learning Progression and Status**

| Learning Stage | Module | Status | Importance Score | Core Algorithms | Release Package |
|----------------|--------|--------|------------------|-----------------|-----------------|
| **Foundation** | `RL_Learning-main/` | 90% | 77.22 (cumulative) | Value/Policy Iteration, Monte Carlo, TD Learning, DQN | `RL_Learning-main.zip` |
| **Deep RL** | `动手学强化学习/` | 100% | N/A | DQN, Policy Gradient, Actor-Critic, DDPG | `hands_on_RL.zip` |
| **MARL CTDE Baseline** | `MADDPG_Continous/` | 100% | 83.74 (shared) | Multi-agent DDPG with centralized critic | `MADDPG_Continous.zip` |
| **MARL Stable Training** | `MATD3_Continous/` | 100% | 83.74 + 5.32 | Twin critics, delayed policy updates, target smoothing | `MATD3_Continous.zip` |
| **MARL On-Policy** | `MAPPO_Continous_Homogeneous/` | 100% | 8.93 | PPO-based homogeneous multi-agent | `MAPPO_Homogeneous.zip` |
| **MARL Heterogeneous** | `HAPPO-MAPPO_Continous_Heterogeneous/` | 95% | 25.08 (combined) | PPO with protection factor for heterogeneous agents | `HAPPO-MAPPO_Heterogeneous.zip` |

**Learning Path Dependencies:**
- **RL_Learning-main** provides tabular RL foundations (Chapters 4-10)
- **动手学强化学习** demonstrates deep RL implementations with PyTorch
- **MADDPG** establishes CTDE paradigm for multi-agent scenarios
- **MATD3** enhances MADDPG with TD3 improvements (overestimation mitigation)
- **MAPPO/HAPPO** provide on-policy alternatives with PPO-based updates

MADDPG and MATD3 share importance score of 83.74 as they target the same problem space with different stability mechanisms.

Sources: [README.md:8-14](), [README_en.md:9-15]()

### Pedagogical Progression Architecture

**Phase 1: Foundational RL Theory (RL_Learning-main)**

The `RL_Learning-main/` module implements Chapters 4-10 of Professor Shiyu Zhao's reinforcement learning curriculum. The module progression moves from model-based dynamic programming to model-free methods to deep reinforcement learning.

**RL_Learning-main Code Entity Structure:**

```mermaid
graph TB
    subgraph "Core Infrastructure Scripts"
        ENV["grid_env.py<br/>class GridEnv<br/>size=5, state_space=25<br/>Psa, Rsa matrices<br/>reset(), step(action)"]
        SOLVER["solver.py<br/>class Solve<br/>value_iteration()<br/>policy_iteration()<br/>obtain_episode()"]
        RENDER["render.py<br/>class Render<br/>draw_action()<br/>write_word()"]
    end
    
    subgraph "Chapter 4: Dynamic Programming"
        VI["value_iteration.py<br/>Implements:<br/>V*(s) = max_a[R + γΣP*V*]"]
        PI["policy_iteration.py<br/>Implements:<br/>Policy evaluation + improvement"]
    end
    
    subgraph "Chapter 5: Monte Carlo"
        MC_BASIC["MC_Basic.py<br/>class MC_Basic<br/>mc_basic_simple()<br/>obtain_episode()<br/>Importance: 37.88"]
        MC_ES["MC_Exploring_Starts.py<br/>mc_exploring_starts_first_visit()"]
        MC_EG["MC_epsilon_greedy.py<br/>mc_epsilon_greedy()"]
    end
    
    subgraph "Chapter 7: TD Learning"
        SARSA["SARSA.py<br/>sarsa(alpha, epsilon)<br/>Importance: 21.96"]
        QL["Q-learning.py<br/>q_learning_on_policy()<br/>q_learning_off_policy()"]
        NSARSA["n-step_Sarsa.py"]
    end
    
    subgraph "Chapter 8: Function Approximation"
        TDLIN["TD-Linear.py<br/>gfv() feature vectors<br/>PolynomialBasis, FourierBasis<br/>Importance: 8.26"]
        DQN["DQN.py<br/>class DQN, class QNET<br/>ReplayBuffer"]
    end
    
    subgraph "Chapter 9-10: Policy Methods"
        REINF["REINFORCE.py<br/>policy gradient"]
        AC["Actor_Critic.py<br/>Importance: 6.01"]
    end
    
    ENV --> SOLVER
    SOLVER --> VI
    SOLVER --> PI
    SOLVER --> MC_BASIC
    SOLVER --> MC_ES
    SOLVER --> MC_EG
    SOLVER --> SARSA
    SOLVER --> QL
    SOLVER --> NSARSA
    SOLVER --> TDLIN
    SOLVER --> DQN
    SOLVER --> REINF
    SOLVER --> AC
    ENV --> RENDER
```

**Algorithm Implementation Sequence:**

| Chapter | Algorithm | Key Classes/Functions | Code Location | Mathematical Operation |
|---------|-----------|----------------------|---------------|----------------------|
| 4 | Value Iteration | `Solve.value_iteration()` | `Chapter4_Value iteration and Policy iteration/` | V(s) ← max_a[R(s,a) + γΣP(s'\|s,a)V(s')] |
| 4 | Policy Iteration | `Solve.policy_iteration()`, `policy_evaluation()` | `Chapter4_Value iteration and Policy iteration/` | V^π(s) ← Σπ(a\|s)[R + γΣPV^π] |
| 5 | MC Basic | `MC_Basic.mc_basic_simple()`, `obtain_episode()` | `Chapter5_Monte Carlo Methods/MC_Basic.py` | Q(s,a) ← mean(G_t\|s_t=s,a_t=a) |
| 5 | Exploring Starts | `MC_Exploring_Starts.mc_exploring_starts_first_visit()` | `Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py` | First-visit MC with random starts |
| 5 | ε-greedy MC | `MC_epsilon_greedy.mc_epsilon_greedy()` | `Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py` | Every-visit with ε-greedy policy |
| 7 | SARSA | `Solve.sarsa(alpha, epsilon)` | `Chapter7_Temporal-Difference learning/` | Q(s,a) ← Q + α[r + γQ(s',a') - Q] |
| 7 | Q-Learning | `q_learning_on_policy()`, `q_learning_off_policy()` | `Chapter7_Temporal-Difference learning/` | Q(s,a) ← Q + α[r + γmax_a'Q(s',a') - Q] |
| 8 | TD-Linear | `gfv(fourier, state, ord)`, `td_value_approximation()` | `Chapter8_Value Function Approximaton/1.TD-Linear.py` | V(s) ≈ φ(s)^T w |
| 8 | DQN | `class DQN`, `class QNET`, `ReplayBuffer` | `Chapter8_Value Function Approximaton/DQN.py` | L = 𝔼[(r + γmax_a'Q_target(s',a') - Q(s,a))²] |
| 9 | REINFORCE | `policy_loss(log_probs, returns)` | `Chapter9_Policy Gradient/` | L = -Σlog π(a\|s)G_t |
| 10 | Actor-Critic | `actor_loss()`, `critic_loss()` | `Chapter10_Actor Critic/` | L_actor = -Σlog π(a\|s)A(s,a) |

**Critical Learning Transitions:**
1. **Chapter 4:** Model-based planning using known `Psa` and `Rsa` matrices from `GridEnv`
2. **Chapter 5:** Model-free learning via `obtain_episode()` sampling, eliminating need for transition model
3. **Chapter 7:** Online learning with TD bootstrapping: `Q(s,a) ← Q + α[TD_error]`
4. **Chapter 8:** Neural network function approximation with `QNET` replacing tabular Q-values
5. **Chapters 9-10:** Direct policy optimization via gradient ascent on J(θ)

Sources: [RL_Learning-main/README.md:42-56](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:1-231](), [RL_Learning-main/scripts/solver.py:1-850]()

**Phase 2: Deep RL Implementation (动手学强化学习 / hands_on_RL)**

The `动手学强化学习/` module provides PyTorch implementations of deep RL algorithms. This module introduces neural network function approximation, experience replay, and target networks that form the foundation for MARL implementations.

**Deep RL Algorithm Progression:**

```mermaid
graph TB
    subgraph "DQN Value-Based"
        DQN["class DQN<br/>q_net, target_net<br/>replay_buffer<br/>take_action(), update()"]
        QNET["class QNET(nn.Module)<br/>Linear(state_dim, 128)<br/>Linear(128, action_dim)"]
        DQN --> QNET
    end
    
    subgraph "REINFORCE Policy-Based"
        PG["REINFORCE<br/>class PolicyNet<br/>compute_returns()<br/>policy_loss()"]
    end
    
    subgraph "Actor-Critic Combined"
        AC["Actor-Critic<br/>class Actor, class Critic<br/>actor_loss(), critic_loss()"]
    end
    
    subgraph "DDPG Continuous"
        DDPG["class DDPG<br/>Single-agent foundation"]
        ACTOR["class Actor<br/>forward(state) → action<br/>Deterministic policy"]
        CRITIC["class Critic<br/>forward(state, action) → Q"]
        TARGET["target_actor, target_critic<br/>soft_update(tau)"]
        NOISE["OUNoise<br/>Exploration"]
        
        DDPG --> ACTOR
        DDPG --> CRITIC
        DDPG --> TARGET
        DDPG --> NOISE
    end
    
    DQN --> PG
    PG --> AC
    AC --> DDPG
```

**Key Algorithm Components:**

| Algorithm | Core Classes | Neural Networks | Key Methods | Purpose |
|-----------|-------------|-----------------|-------------|---------|
| DQN | `class DQN` | `QNET(state_dim, action_dim)` | `take_action()`, `update()`, `soft_update()` | Discrete action spaces with experience replay |
| REINFORCE | `PolicyNet` | `Linear` layers with Softmax | `compute_returns()`, `policy_loss()` | Direct policy gradient |
| Actor-Critic | `class Actor`, `class Critic` | Separate policy and value nets | `actor_loss()`, `critic_loss()` | Variance reduction with value baseline |
| DDPG | `class Actor`, `class Critic` | Deterministic actor, Q-critic | `select_action()`, `learn()`, `soft_update()` | Continuous actions, off-policy learning |

**Bridge to Multi-Agent RL:**

DDPG architecture directly extends to MADDPG:
- **Actor network:** `Actor.forward(state) → action` becomes `DDPG_agent.actor.forward(obs_i) → action_i` in MADDPG
- **Critic network:** `Critic.forward(state, action) → Q` becomes `NN_critic.forward(obs_all, actions_all) → Q_i` (centralized)
- **Target networks:** `target_actor`, `target_critic` used identically in MADDPG/MATD3
- **Soft update:** `soft_update(tau)` mechanism preserved across all MARL algorithms

Sources: [README.md:64-78](), [README_en.md:67-85]()

**Phase 3: Multi-Agent RL (MARL Modules)**

Four MARL implementations follow two algorithmic lineages, both implementing CTDE (Centralized Training with Decentralized Execution):

**MARL Algorithm Evolution and Code Entities:**

```mermaid
graph TB
    subgraph "Single-Agent Base"
        DDPG["DDPG<br/>from 动手学强化学习/<br/>class Actor, Critic<br/>Deterministic off-policy"]
        PPO["PPO<br/>Stochastic on-policy<br/>Clipped objective"]
    end
    
    subgraph "Off-Policy MARL Path"
        MADDPG["MADDPG_Continous/<br/>Importance: 83.74"]
        MADDPG_C["agents/maddpg/<br/>MADDPG_agent.py<br/>DDPG_agent.py"]
        MADDPG_N["NN_actor.py (local obs)<br/>NN_critic.py (global state)"]
        MADDPG --> MADDPG_C
        MADDPG_C --> MADDPG_N
        
        MATD3["MATD3_Continous/<br/>Importance: 83.74 + 5.32"]
        MATD3_C["agents/<br/>MATD3_agent.py<br/>TD3_agent.py"]
        MATD3_N["NN_actor_td3.py<br/>NN_critic_td3.py × 2<br/>delayed_policy_update()"]
        MATD3 --> MATD3_C
        MATD3_C --> MATD3_N
    end
    
    subgraph "On-Policy MARL Path"
        MAPPO["MAPPO_Continous/<br/>Importance: 8.93"]
        MAPPO_C["MAPPO_main.py<br/>class MAPPO_MPE<br/>Shared networks"]
        MAPPO --> MAPPO_C
        
        HAPPO["HAPPO-MAPPO/<br/>Importance: 25.08"]
        HAPPO_C["HAPPO_main.py<br/>class HAPPO_MPE<br/>protection_factor<br/>Per-agent networks"]
        HAPPO --> HAPPO_C
    end
    
    subgraph "Common Infrastructure"
        ENV["PettingZoo MPE v1.25.0<br/>envs/simple_tag_env.py<br/>Custom reward shaping"]
        BUFFER["buffer.py<br/>class ReplayBuffer<br/>push(), sample()"]
    end
    
    DDPG -->|"Multi-agent extension"| MADDPG_C
    MADDPG_N -->|"Add twin critics"| MATD3_N
    PPO -->|"Homogeneous agents"| MAPPO_C
    MAPPO_C -->|"Heterogeneous support"| HAPPO_C
    
    MADDPG_C --> ENV
    MATD3_C --> ENV
    MAPPO_C --> ENV
    HAPPO_C --> ENV
    
    MADDPG_C --> BUFFER
    MATD3_C --> BUFFER
```

**MARL Module Comparison:**

| Module | Core Classes | Network Architecture | Key Innovation | Importance |
|--------|-------------|---------------------|----------------|------------|
| MADDPG | `MADDPG_agent`, `DDPG_agent` | Single `NN_critic` (centralized) | CTDE baseline implementation | 83.74 |
| MATD3 | `MATD3_agent`, `TD3_agent` | Twin `NN_critic_td3`, 256 hidden units | Overestimation mitigation, delayed updates | 89.06 |
| MAPPO | `class MAPPO_MPE` | Shared actor/critic | PPO for homogeneous agents | 8.93 |
| HAPPO | `class HAPPO_MPE` | Per-agent networks | Protection factor for heterogeneous agents | 25.08 |

**CTDE Implementation Pattern:**
- **Training phase:** Critic input = `torch.cat([obs_all, actions_all])` (global information)
- **Execution phase:** Actor input = `obs_i` (local observation only)
- **Benefit:** Agents learn coordinated policies while executing with local information

Sources: [README.md:80-155](), [README_en.md:88-164](), [MADDPG_Continous/README.md:31-36]()

## Complete Learning Path Architecture

### End-to-End Curriculum Dependency Flow

The repository implements a structured six-stage progression, where each stage addresses specific limitations of the previous approach. The curriculum uses consistent code patterns that evolve in complexity.

**Complete Learning Journey with Code Entities:**

```mermaid
graph TB
    subgraph "Stage 1: Tabular RL"
        A["grid_env.py<br/>class GridEnv<br/>state: int ∈ [0,15]"]
        B["solver.py<br/>value_iteration()<br/>policy_iteration()"]
        C["Chapter 5<br/>MC_Basic<br/>generate_episode()"]
        D["Chapter 7<br/>Q-learning<br/>off_policy_update()"]
        
        A --> B
        B -->|"Remove model<br/>dependency"| C
        C -->|"Add online<br/>learning"| D
    end
    
    subgraph "Stage 2: Function Approximation"
        E["Chapter 8<br/>PolynomialBasis<br/>FourierBasis"]
        F["DQN.py<br/>class DQN<br/>class QNET"]
        G["ReplayBuffer<br/>push()<br/>sample()"]
        
        D -->|"Scale to large<br/>state spaces"| E
        E -->|"Neural network<br/>approximation"| F
        F --> G
    end
    
    subgraph "Stage 3: Policy Optimization"
        H["Chapter 9<br/>REINFORCE.py<br/>policy_loss()"]
        I["Chapter 10<br/>Actor_Critic.py<br/>actor_loss() + critic_loss()"]
        
        F -->|"Direct policy<br/>search"| H
        H -->|"Value baseline<br/>variance reduction"| I
    end
    
    subgraph "Stage 4: Continuous Control"
        J["hands_on_RL<br/>DDPG.py<br/>class Actor<br/>class Critic"]
        K["OUNoise<br/>soft_update(tau)"]
        
        I -->|"Deterministic<br/>policy"| J
        J --> K
    end
    
    subgraph "Stage 5: Multi-Agent DDPG-based"
        L["MADDPG_Continous<br/>MADDPG_agent.py<br/>DDPG_agent.py"]
        M["NN_actor: local obs<br/>NN_critic: global state"]
        N["MATD3_Continous<br/>MATD3_agent.py<br/>TD3_agent.py"]
        O["NN_critic_td3 × 2<br/>delayed_policy_update()"]
        
        J -->|"Centralized<br/>training"| L
        L --> M
        L -->|"Overestimation<br/>fix"| N
        N --> O
    end
    
    subgraph "Stage 6: Multi-Agent PPO-based"
        P["MAPPO_Continous<br/>MAPPO_agent.py"]
        Q["HAPPO-MAPPO<br/>HAPPO_agent.py<br/>protection_factor"]
        
        J -->|"On-policy<br/>alternative"| P
        P -->|"Heterogeneous<br/>support"| Q
    end
    
    subgraph "Environment Evolution"
        R["GridEnv<br/>4×4 discrete<br/>Known Psa, Rsa"]
        S["Gymnasium<br/>CartPole-v1<br/>Continuous state"]
        T["PettingZoo MPE<br/>simple_tag_v3<br/>Multi-agent coordination"]
        
        B --> R
        F --> S
        L --> T
        N --> T
        P --> T
        Q --> T
    end
```

**Learning Objectives and Key Code Transitions:**

| Stage | Problem Addressed | Module | Key Classes/Functions | Critical Concept |
|-------|------------------|--------|----------------------|------------------|
| 1. Tabular | Optimal policy with known MDP | `RL_Learning-main/Chapter4-7/` | `GridEnv.Psa`, `GridEnv.Rsa`, `Solve.value_iteration()` | Bellman optimality equations |
| 2. Model-Free | Learn without transition model | `RL_Learning-main/Chapter5-7/` | `MC_Basic.generate_episode()`, `Q-learning.off_policy_update()` | Sample-based learning |
| 3. Function Approx | Scale to large state spaces | `RL_Learning-main/Chapter8/` | `class QNET(nn.Module)`, `ReplayBuffer.sample()` | Neural network approximation |
| 4. Policy Gradient | Optimize policies directly | `RL_Learning-main/Chapter9-10/` | `PolicyNet`, `actor_loss()`, `critic_loss()` | Gradient ascent on J(θ) |
| 5. Continuous Control | Continuous action spaces | `动手学强化学习/` | `DDPG.Actor.forward()`, `DDPG.Critic.forward()`, `OUNoise` | Deterministic policy gradient |
| 6. Multi-Agent DDPG | Multiple agents coordination | `MADDPG_Continous/`, `MATD3_Continous/` | `MADDPG_agent.update()`, `NN_critic(obs_all, actions_all)` | CTDE paradigm, centralized critic |
| 6. Multi-Agent PPO | Stochastic multi-agent policies | `HAPPO-MAPPO/` | `HAPPO_agent`, `protection_factor` | On-policy with heterogeneous support |

**Critical Code Pattern Evolutions:**

1. **State Representation:** `int` (grid cell) → `np.ndarray` (features) → `torch.Tensor` (neural network input)
2. **Action Selection:** `argmax(Q_table[s])` → `argmax(Q_net(s))` → `actor(s)` (continuous)
3. **Value Estimation:** `V[s]` (table) → `V_net(s)` (network) → `critic(s, a)` (action-value)
4. **Update Rule:** `Q[s,a] ← r + γ max Q[s',a']` → `θ ← θ + α ∇J(θ)` → `θ_i ← θ_i + α ∇L(θ_i | o_all, a_all)`
5. **Exploration:** `ε-greedy` → `OU noise` → `Gaussian noise` (PPO)

Sources: [README.md:16-22](), [RL_Learning-main/README.md:42-172](), [README.md:38-155]()

## Shared Architectural Patterns

### Common MARL Training Pipeline

All multi-agent modules implement a standardized training pipeline, enabling consistent usage across different algorithms:

**MARL Module Training Flow:**

```mermaid
graph TB
    subgraph "Configuration"
        A["main_parameters.py<br/>env_name<br/>episode_num<br/>batch_size<br/>actor_lr, critic_lr"]
    end
    
    subgraph "Training Loop"
        B["main_train.py<br/>Training entry"]
        C["runner.py or<br/>MATD3_runner.py<br/>run_episode()<br/>train()"]
    end
    
    subgraph "Agent Architecture"
        D["Multi-Agent Controller<br/>MADDPG_agent.py<br/>MATD3_agent.py<br/>HAPPO_agent.py"]
        E["Individual Agents<br/>DDPG_agent.py<br/>TD3_agent.py"]
        F["Neural Networks<br/>NN_actor.py<br/>NN_critic.py"]
    end
    
    subgraph "Experience Storage"
        G["buffer.py<br/>ReplayBuffer class<br/>push(), sample()"]
        H["normalization.py<br/>RunningMeanStd (PPO)"]
    end
    
    subgraph "Environment"
        I["envs/simple_tag_env.py<br/>Modified simple_tag_v3<br/>Custom rewards"]
        J["envs/custom_agents_dynamics.py<br/>Agent physics<br/>Collision handling"]
    end
    
    subgraph "Evaluation"
        K["main_evaluate.py<br/>Policy rendering"]
        L["plot_rewards.py<br/>Learning curves"]
        M["save_render2gif.py<br/>Behavior visualization"]
    end
    
    subgraph "Artifacts"
        N["models/algorithm_models/<br/>timestamp_agent_i_actor.pth<br/>timestamp_agent_i_critic.pth"]
        O["data/<br/>training_log.csv<br/>episode_rewards.csv"]
        P["plot/<br/>rewards_plot.png<br/>demo_behavior.gif"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    D --> G
    C --> H
    C --> I
    I --> J
    
    B --> K
    K --> L
    K --> M
    
    D --> N
    C --> O
    L --> P
    M --> P
```

**Standardized Entry Points:**

| Script | Purpose | Key Parameters | Used By |
|--------|---------|----------------|---------|
| `main_parameters.py` | Configuration | `env_name`, `episode_num`, `batch_size`, `lr` | All MARL modules |
| `main_train.py` | Training orchestration | Imports from `main_parameters.py` | All MARL modules |
| `main_evaluate.py` | Policy evaluation | `--model_path`, `--render_mode` | All MARL modules |
| `plot_rewards.py` | Visualization | Reads from `data/` directory | All MARL modules |

Sources: [MADDPG_Continous/README.md:42-66](), [MADDPG_Continous/README_EN.md:39-66]()

### Code Entity Structure: Foundation Module (RL_Learning-main)

**Class Hierarchy and Algorithm Implementations:**

```mermaid
classDiagram
    class GridEnv {
        +nrow: int = 4
        +ncol: int = 4
        +Psa: Dict~str, ndarray~
        +Rsa: Dict~str, ndarray~
        +state: int
        +reset() int
        +step(action) Tuple~int, float, bool~
        +transform(state, position) Tuple
        +get_actions() List
    }
    
    class Solve {
        <<abstract base>>
        +env: GridEnv
        +gamma: float
        +Pi_mat: ndarray
        +V: ndarray
        +value_iteration() ndarray
        +policy_iteration() ndarray
        +bellman_optimality(V) ndarray
        +policy_evaluation(pi) ndarray
    }
    
    class Render {
        +env: GridEnv
        +fig: Figure
        +ax: Axes
        +plot_policy(Pi_mat, title)
        +plot_value(V, title)
        +plot_trajectory(states, title)
        +save_figure(path)
    }
    
    class QNET {
        <<nn.Module>>
        +fc1: Linear(state_dim, 128)
        +fc2: Linear(128, 128)
        +fc3: Linear(128, action_dim)
        +forward(x) Tensor
    }
    
    class PolicyNet {
        <<nn.Module>>
        +fc1: Linear(state_dim, 128)
        +fc2: Linear(128, action_dim)
        +forward(x) Tensor
        +Softmax output
    }
    
    class ValueNet {
        <<nn.Module>>
        +fc1: Linear(state_dim, 128)
        +fc2: Linear(128, 1)
        +forward(x) Tensor
    }
    
    GridEnv --* Solve : "environment"
    Solve --> Render : "visualization"
    
    class ValueIterationImpl {
        +bellman_update(V) ndarray
        +extract_policy(V) ndarray
        +converged(V_old, V_new) bool
        +Implements: V* = max_a [R + γP*V*]
    }
    
    class PolicyIterationImpl {
        +policy_evaluation(pi, V) ndarray
        +policy_improvement(V) ndarray
        +stable(pi_old, pi_new) bool
        +Implements: π* via evaluation-improvement
    }
    
    class MC_Basic {
        +episodes: List
        +Q_table: Dict
        +generate_episode(env, pi) List
        +first_visit_MC(episodes) Dict
        +update_policy(Q) ndarray
    }
    
    class MC_Exploring_Starts {
        +exploring_starts(env) Tuple
        +random_start_state() int
        +random_start_action() int
    }
    
    class SARSAImpl {
        +Q_table: Dict
        +alpha: float
        +epsilon: float
        +update(s,a,r,s_next,a_next)
        +epsilon_greedy(Q, s) int
        +TD(0) update: Q ← Q + α[r + γQ(s',a') - Q(s,a)]
    }
    
    class QLearningImpl {
        +Q_table: Dict
        +alpha: float
        +update(s,a,r,s_next)
        +greedy(Q, s) int
        +Off-policy: Q ← Q + α[r + γmax_a'Q(s',a') - Q(s,a)]
    }
    
    class NStepSarsa {
        +n: int
        +n_step_return(trajectory) float
        +G_t = r_t + γr_t+1 + ... + γ^n Q(s_t+n, a_t+n)
    }
    
    class DQN {
        +q_net: QNET
        +target_net: QNET
        +replay_buffer: deque
        +optimizer: Adam
        +update_target_network()
        +train_step(batch)
        +epsilon_greedy_action(state) int
    }
    
    class ReplayBuffer {
        +buffer: deque
        +max_size: int
        +push(s, a, r, s_next, done)
        +sample(batch_size) List
        +__len__() int
    }
    
    Solve <|-- ValueIterationImpl
    Solve <|-- PolicyIterationImpl
    Solve <|-- MC_Basic
    MC_Basic <|-- MC_Exploring_Starts
    Solve <|-- SARSAImpl
    Solve <|-- QLearningImpl
    SARSAImpl <|-- NStepSarsa
    
    DQN --> QNET : "q_net"
    DQN --> QNET : "target_net"
    DQN --> ReplayBuffer : "memory"
    
    class REINFORCEImpl {
        +policy_net: PolicyNet
        +gamma: float
        +compute_returns(rewards) List
        +policy_loss(log_probs, returns) Tensor
    }
    
    class ActorCriticImpl {
        +actor: PolicyNet
        +critic: ValueNet
        +actor_optimizer: Adam
        +critic_optimizer: Adam
        +actor_loss(advantages) Tensor
        +critic_loss(td_error) Tensor
    }
    
    REINFORCEImpl --> PolicyNet
    ActorCriticImpl --> PolicyNet
    ActorCriticImpl --> ValueNet
```

**Algorithm Implementation Details:**

| Algorithm Class | Key Methods | Input/Output | Mathematical Operation |
|----------------|-------------|--------------|----------------------|
| `ValueIterationImpl` | `bellman_update(V)` | V: ndarray[16] → V_new: ndarray[16] | V(s) ← max_a [R(s,a) + γ Σ P(s'\|s,a)V(s')] |
| `PolicyIterationImpl` | `policy_evaluation(pi, V)` | pi: ndarray[16,4], V: ndarray[16] → V_new: ndarray[16] | V^π(s) ← Σ π(a\|s)[R + γ Σ P V^π] |
| `MC_Basic` | `first_visit_MC(episodes)` | episodes: List[List[Tuple]] → Q: Dict[(s,a), float] | Q(s,a) ← mean(G_t \| s_t=s, a_t=a) |
| `SARSAImpl` | `update(s,a,r,s',a')` | (s,a,r,s',a'): Tuple → Q: updated | Q(s,a) ← Q + α[r + γQ(s',a') - Q] |
| `QLearningImpl` | `update(s,a,r,s')` | (s,a,r,s'): Tuple → Q: updated | Q(s,a) ← Q + α[r + γmax_a'Q(s',a') - Q] |
| `DQN` | `train_step(batch)` | batch: List[(s,a,r,s',d)] → loss: float | L = 𝔼[(r + γmax_a'Q_target(s',a') - Q(s,a))²] |
| `REINFORCEImpl` | `policy_loss(log_probs, returns)` | log_probs: Tensor, returns: Tensor → loss: Tensor | L = -Σ log π(a\|s)G_t |
| `ActorCriticImpl` | `actor_loss(advantages)` | advantages: Tensor → loss: Tensor | L_actor = -Σ log π(a\|s)A(s,a) |

**Shared Infrastructure Usage:**
- All algorithms use `GridEnv` for environment interaction via `reset()` and `step(action)`
- `Solve` base class provides common interface for `value_iteration()` and `policy_iteration()`
- `Render` class generates policy and value function visualizations using matplotlib
- `QNET`, `PolicyNet`, `ValueNet` used by Chapter 8-10 for function approximation

Sources: [RL_Learning-main/scripts/grid_env.py:1-175](), [RL_Learning-main/scripts/solver.py:1-850](), [RL_Learning-main/README.md:23-172]()

### Code Entity Structure: MADDPG Module

**MADDPG: Multi-Agent DDPG with Centralized Critic:**

```mermaid
classDiagram
    class MADDPG_agent {
        <<Multi-Agent Controller>>
        +maddpg_agent: List~DDPG_agent~
        +n_agents: int
        +n_states: int
        +n_actions: int
        +memory: ReplayBuffer
        +update(sample) None
        +get_actions(obs_list, noise_std) List
        +save_model(timestamp) None
        +load_model(timestamp) None
    }
    
    class DDPG_agent {
        <<Individual Agent>>
        +actor: NN_actor
        +critic: NN_critic
        +target_actor: NN_actor
        +target_critic: NN_critic
        +actor_lr: float
        +critic_lr: float
        +actor_optimizer: Adam
        +critic_optimizer: Adam
        +select_action(obs) ndarray
        +learn(sample, agent_i, parallel) float
        +soft_update(net, target, tau) None
    }
    
    class NN_actor {
        <<Decentralized Policy Network>>
        +fc1: Linear(obs_dim, 128)
        +fc2: Linear(128, 128)
        +action_out: Linear(128, action_dim)
        +forward(obs) action
        +Input: obs_i (local observation)
        +Output: action_i ∈ ℝ^action_dim
        +Activation: ReLU → Tanh
    }
    
    class NN_critic {
        <<Centralized Value Network>>
        +fc1: Linear(total_obs+total_act, 128)
        +fc2: Linear(128, 128)
        +q_out: Linear(128, 1)
        +forward(obs_all, actions_all) Q_value
        +Input: [obs_0, ..., obs_N, a_0, ..., a_N]
        +Output: Q_i(s, a_0, ..., a_N)
        +Critic sees global information
    }
    
    class ReplayBuffer {
        <<Shared Experience Storage>>
        +buffer: deque
        +buffer_capacity: int
        +push(s, a, r, s_next, done) None
        +sample(batch_size) Dict
        +clear() None
        +__len__() int
        +Returns: obs, actions, rewards, next_obs, dones
    }
    
    class Runner {
        <<Training Orchestration>>
        +env: SimpleTagEnv
        +agents: MADDPG_agent
        +buffer: ReplayBuffer
        +episode_num: int
        +run_episode(render) Tuple
        +evaluate() float
        +train() None
    }
    
    class SimpleTagEnv {
        <<Modified PettingZoo simple_tag_v3>>
        +n_good: int = 1
        +n_adversaries: int = 3
        +max_cycles: int
        +reset(seed) Dict~str, ndarray~
        +step(actions) Tuple
        +reward_adversary(agent) float
        +Custom reward shaping
        +World size: 2.5
    }
    
    MADDPG_agent *-- "N" DDPG_agent : "manages"
    MADDPG_agent --> ReplayBuffer : "shared buffer"
    DDPG_agent --> NN_actor : "local policy"
    DDPG_agent --> NN_critic : "centralized Q"
    DDPG_agent --> NN_actor : "target_actor"
    DDPG_agent --> NN_critic : "target_critic"
    Runner --> MADDPG_agent : "trains"
    Runner --> SimpleTagEnv : "environment"
    Runner --> ReplayBuffer : "stores transitions"
```

**CTDE (Centralized Training, Decentralized Execution) Implementation:**

| Component | Training Phase | Execution Phase | Code Location |
|-----------|---------------|-----------------|---------------|
| **Actor Network** | Updated using policy gradient | `NN_actor.forward(obs_i)` only | `agents/maddpg/NN_actor.py` |
| **Critic Network** | Receives global `[obs_all, actions_all]` | Not used (only actors deployed) | `agents/maddpg/NN_critic.py` |
| **Information Flow** | Critic input: `torch.cat([obs_all, actions_all], dim=1)` | Actor input: `obs_i` (local only) | `agents/maddpg/DDPG_agent.py` |
| **Update Rule** | `actor_loss = -critic(obs_all, [a_1,...,actor(obs_i),...,a_N]).mean()` | `action = actor(obs_i)` | `DDPG_agent.learn()` |

**Key Method Signatures:**

```python
# MADDPG_agent class
class MADDPG_agent:
    def get_actions(self, obs_list: List[np.ndarray], noise_std: float) -> List[np.ndarray]
    def update(self, sample: Dict[str, torch.Tensor]) -> None
    def save_model(self, timestamp: str) -> None
    
# DDPG_agent class  
class DDPG_agent:
    def select_action(self, obs: np.ndarray) -> np.ndarray
    def learn(self, sample: Dict, agent_i: int, parallel: Dict) -> float
    def soft_update(self, net: nn.Module, target: nn.Module, tau: float) -> None
```

**Training Pipeline:**
1. `Runner.run_episode()` collects transitions using `env.step(actions)`
2. `ReplayBuffer.push()` stores `(obs, actions, rewards, next_obs, dones)`
3. `ReplayBuffer.sample(batch_size)` returns batch for training
4. `MADDPG_agent.update(sample)` calls `DDPG_agent.learn()` for each agent
5. Each `DDPG_agent.learn()` updates its `actor` and `critic` via:
   - Critic loss: `L = MSE(Q(s,a), r + γQ_target(s', a'))`
   - Actor loss: `L = -Q(s, [a_1,...,actor_i(s_i),...,a_N]).mean()`
6. `soft_update()` updates target networks: `θ_target ← τθ + (1-τ)θ_target`

Sources: [MADDPG_Continous/agents/maddpg/MADDPG_agent.py:1-200](), [MADDPG_Continous/agents/maddpg/DDPG_agent.py:1-250](), [MADDPG_Continous/README.md:42-66]()

### Code Entity Structure: MATD3 Module

**MATD3: Multi-Agent Twin Delayed DDPG:**

```mermaid
classDiagram
    class MATD3_agent {
        <<Individual TD3 Agent>>
        +actor: NN_actor_td3
        +critic_1: NN_critic_td3
        +critic_2: NN_critic_td3
        +target_actor: NN_actor_td3
        +target_critic_1: NN_critic_td3
        +target_critic_2: NN_critic_td3
        +actor_lr: float
        +critic_lr: float
        +policy_noise: float = 0.2
        +noise_clip: float = 0.5
        +update_interval: int = 2
        +update_counter: int
        +select_action(obs, noise_std) ndarray
        +update(sample, agent_i, parallel) float
        +delayed_policy_update(sample, agent_i, parallel) None
    }
    
    class NN_actor_td3 {
        <<Enhanced Actor Network>>
        +fc1: Linear(obs_dim, 256)
        +fc2: Linear(256, 256)
        +action_out: Linear(256, action_dim)
        +forward(obs) action
        +Hidden: 256 units (vs 128 in MADDPG)
        +Activation: ReLU → Tanh
        +Output: action ∈ [-1, 1]^action_dim
    }
    
    class NN_critic_td3 {
        <<Twin Critic Networks>>
        +fc1: Linear(total_obs+total_act, 256)
        +fc2: Linear(256, 256)
        +q_out: Linear(256, 1)
        +forward(obs_all, actions_all) Q_value
        +Input: Global state [obs_0,...,obs_N, a_0,...,a_N]
        +Output: Q_value ∈ ℝ
        +Two identical networks: critic_1, critic_2
    }
    
    class TD3_agent {
        <<Base TD3 Implementation>>
        +actor: NN_actor_td3
        +critic_1: NN_critic_td3
        +critic_2: NN_critic_td3
        +get_action(obs) ndarray
        +train_actor(batch) None
        +train_critic(batch) None
        +soft_update(tau) None
    }
    
    class MATD3_runner {
        <<Training Pipeline>>
        +env: SimpleTagEnv
        +agents: List~MATD3_agent~
        +buffer: ReplayBuffer
        +episode_num: int
        +batch_size: int
        +run_episode(render) Tuple
        +train() None
        +evaluate(render) float
        +save_models(timestamp) None
    }
    
    class ReplayBuffer {
        +buffer: deque
        +buffer_capacity: int
        +push(s, a, r, s_next, done) None
        +sample(batch_size) Dict
        +__len__() int
    }
    
    MATD3_agent --|> TD3_agent : "extends"
    MATD3_agent --> NN_actor_td3 : "actor, target_actor"
    MATD3_agent --> "2" NN_critic_td3 : "critic_1, critic_2"
    MATD3_agent --> "2" NN_critic_td3 : "target_critic_1, target_critic_2"
    MATD3_runner *-- "N" MATD3_agent : "manages"
    MATD3_runner --> ReplayBuffer : "shared memory"
    MATD3_runner --> SimpleTagEnv : "environment"
```

**TD3 Enhancements Over MADDPG:**

| Feature | MADDPG Implementation | MATD3 Implementation | Code Location | Benefit |
|---------|----------------------|---------------------|---------------|---------|
| **Critic Networks** | Single `NN_critic` | Twin `NN_critic_td3` (critic_1, critic_2) | `agents/NN_critic_td3.py` | Reduces overestimation: `Q_target = min(Q1, Q2)` |
| **Policy Updates** | Every training step | Every `update_interval=2` steps | `MATD3_agent.update()` | Stabilizes training, prevents oscillation |
| **Target Smoothing** | Direct target action | `target_action + clip(noise, -c, c)` | `MATD3_agent.update()` | Smooths value estimates, reduces variance |
| **Network Capacity** | Hidden: 128 units | Hidden: 256 units | `NN_actor_td3`, `NN_critic_td3` | Increased representational power |
| **Noise Parameters** | `noise_std` only | `policy_noise=0.2`, `noise_clip=0.5` | `MATD3_agent.__init__()` | Controlled exploration |

**Key TD3 Algorithm Components in Code:**

```python
# 1. Twin Critic Update (critic loss computation)
# File: agents/MATD3_agent.py, method: update()
def update(self, sample, agent_i, parallel):
    # Compute target Q-value using MINIMUM of two critics
    with torch.no_grad():
        target_actions = [target_actor(obs_next) for target_actor in parallel['target_actors']]
        # Add clipped noise for target policy smoothing
        noise = torch.clamp(torch.randn_like(target_actions[0]) * self.policy_noise, 
                           -self.noise_clip, self.noise_clip)
        target_actions[agent_i] = torch.clamp(target_actions[agent_i] + noise, -1, 1)
        
        # Twin Q-networks: take minimum to reduce overestimation
        target_Q1 = self.target_critic_1(obs_all_next, target_actions_all)
        target_Q2 = self.target_critic_2(obs_all_next, target_actions_all)
        target_Q = torch.min(target_Q1, target_Q2)
        target_value = rewards + (1 - dones) * gamma * target_Q
    
    # Update both critics
    current_Q1 = self.critic_1(obs_all, actions_all)
    current_Q2 = self.critic_2(obs_all, actions_all)
    critic_loss = F.mse_loss(current_Q1, target_value) + F.mse_loss(current_Q2, target_value)

# 2. Delayed Policy Update
# Only update actor every update_interval steps
self.update_counter += 1
if self.update_counter % self.update_interval == 0:
    self.delayed_policy_update(sample, agent_i, parallel)
```

**Training Flow with TD3 Features:**
1. `MATD3_runner.run_episode()` collects experiences
2. `ReplayBuffer.sample()` provides training batch
3. For each agent `i`:
   - **Critic Update (every step):**
     - Compute target: `y = r + γ min(Q1_target, Q2_target)(s', a')`
     - Add noise to target actions for smoothing
     - Minimize: `L = MSE(Q1(s,a), y) + MSE(Q2(s,a), y)`
   - **Actor Update (delayed):**
     - Only if `update_counter % 2 == 0`
     - Maximize: `J = Q1(s, actor(s))`  (use Q1 only, not minimum)
4. `soft_update()` updates all target networks

Sources: [MATD3_Continous/agents/MATD3_agent.py:1-300](), [MATD3_Continous/agents/NN_actor_td3.py:1-50](), [MATD3_Continous/agents/NN_critic_td3.py:1-50](), [MATD3_Continous/readme.md:26-80]()

## Module Distribution and Release Management

### Automated Release Workflow

The repository implements GitHub Actions-based automated packaging to enable independent module distribution without requiring full repository clones.

**GitHub Release Pipeline:**

```mermaid
graph TB
    subgraph "Triggers"
        A["Git Tag v*<br/>Semantic versioning"]
        B["Manual Dispatch<br/>with changelog"]
    end
    
    subgraph ".github/workflows/pack-folders.yml"
        C["Module List<br/>MADDPG_Continous<br/>MATD3_Continous<br/>RL_Learning-main<br/>动手学强化学习<br/>HAPPO-MAPPO<br/>MAPPO_Homogeneous"]
        D["Inject Shared Docs<br/>README.md<br/>README_en.md<br/>img.png"]
        E["ZIP Compression<br/>Per-module archives"]
        F["Rename Transform<br/>动手学强化学习<br/>→ hands_on_RL"]
    end
    
    subgraph "Release Assets"
        G["MADDPG_Continous.zip<br/>83.99 importance"]
        H["MATD3_Continous.zip<br/>8.96 importance"]
        I["RL_Learning-main.zip<br/>24.60 importance"]
        J["hands_on_RL.zip<br/>8.98 importance"]
        K["HAPPO-MAPPO.zip<br/>12.90 importance"]
        L["MAPPO_Homogeneous.zip<br/>9.20 importance"]
    end
    
    subgraph "GitHub Release Page"
        M["Bilingual Docs<br/>中文 / English"]
        N["Version Changelog"]
        O["Module Descriptions"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
    
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    M --> N
    N --> O
```

**Distribution Benefits:**
- **Selective Download:** Users download only required modules (e.g., MATD3 only ~20MB vs full repo ~100MB+)
- **Standalone Usage:** Each archive contains module + bilingual documentation
- **Accessibility:** Chinese module `动手学强化学习` renamed to `hands_on_RL` for international users
- **Version Control:** Git tags trigger versioned releases with changelogs

Sources: [README.md:23-37](), [README_en.md:24-38]()

### Module Artifact Management

**Version Control Patterns:**

The repository uses hierarchical `.gitignore` files to exclude training artifacts while preserving directory structure:

| Artifact Type | File Pattern | Location | Preserved Via | Purpose |
|---------------|--------------|----------|---------------|---------|
| Model Checkpoints | `*.pth`, `*_actor.pth`, `*_critic.pth` | `models/` | `.gitkeep` | Prevent large binary files in git |
| Training Data | `*.csv`, `*.pkl`, `training_log.json` | `data/`, `logs/` | `.gitkeep` | Exclude experiment-specific data |
| Visualizations | `*.png`, `*.gif` | `plot/` | `.gitkeep` | Exclude generated images |
| Python Cache | `__pycache__/`, `*.pyc` | All directories | N/A | Standard Python ignore |
| IDE Config | `.idea/`, `.vscode/`, `.DS_Store` | Root | N/A | Development environment files |

**Special Cases:**
- **MATD3 Reference Model:** Directory `MATD3_Continous/main/models/matd3_models/2025-09-21_19-46/` is preserved as a trained reference checkpoint
- **Documentation Assets:** `img.png` in root is tracked for README visualization

**Directory Structure Preservation:**
```
models/
├── .gitkeep              # Ensures directory exists in fresh clones
└── algorithm_models/     # Populated during training, ignored by git
```

This pattern enables:
- Fresh clones have correct directory structure
- Training outputs don't pollute version control
- Reference models can be selectively included

Sources: Standard `.gitignore` patterns in MARL module directories

### Cross-Platform Setup Architecture

All MARL modules provide platform-specific dependency configurations for reproducible environments:

**Platform Configuration Matrix:**

| Platform | Conda YAML | Pip Requirements | PyTorch | Notes |
|----------|-----------|------------------|---------|-------|
| Windows | `utils/conda-environment.yml` | `utils/pip-requirements.txt` | CPU/CUDA from pytorch.org | Primary development |
| Linux (Ubuntu) | `utils/linux_environment.yml` | `utils/pip-requirements.txt` | CPU/CUDA from pytorch.org | Server deployment |
| Mac ARM (M4) | `utils/mac_arm_M4_environment.yml` | `utils/pip-requirements_mac_arm_M4.txt` | ARM-optimized | Apple Silicon |

**Standard Setup Workflow:**

```bash
# Step 1: Create conda environment (example for Windows)
conda env create -f utils/conda-environment.yml -n MPE
conda activate MPE

# Step 2: Install PyTorch (platform-specific, visit pytorch.org)
pip3 install torch torchvision torchaudio

# Step 3: Install PettingZoo v1.25.0
pip install pettingzoo==1.25.0
# OR use provided script:
python utils/setupPettingzoo.py

# Step 4: Install other dependencies
pip install -r utils/pip-requirements.txt
```

**Key Dependencies Across All Platforms:**
- Python 3.11.8+
- PyTorch 2.2.2+ (platform-dependent installation)
- PettingZoo 1.25.0 (MPE v1.25.0 for multi-agent environments)
- NumPy, Matplotlib (for visualization)

**Environment Naming Convention:**
All modules use `MPE` (Multi-Particle Environment) as the default conda environment name, though users can customize this during creation.

Sources: [MADDPG_Continous/README.md:68-133](), [MADDPG_Continous/README_EN.md:71-136](), [MATD3_Continous/readme.md:89-154]()

## Shared Environment Infrastructure

### PettingZoo MPE Customization for Predator-Prey

All MARL modules share a modified PettingZoo MPE environment optimized for pursuit-evasion scenarios:

**Environment Modification Hierarchy:**

```mermaid
graph TB
    subgraph "PettingZoo MPE v1.25.0"
        A["simple_tag_v3<br/>3 adversaries<br/>1 good agent"]
        B["simple_adversary_v3<br/>Cooperative navigation"]
        C["simple_spread_v3<br/>Spreading coverage"]
    end
    
    subgraph "envs/simple_tag_env.py"
        D["Modified Reward Function<br/>Official: insufficient for pursuit<br/>Custom: optimized for adversaries"]
        E["World Parameters<br/>world_size: 2.5<br/>dt: 0.1 seconds<br/>damping: 0.2"]
        F["Contact Physics<br/>contact_force: 1e2<br/>contact_margin: 1e-3"]
    end
    
    subgraph "envs/custom_agents_dynamics.py"
        G["Agent Dynamics<br/>integrate_state()<br/>velocity updates"]
        H["Collision Detection<br/>check_collision()<br/>apply_forces()"]
        I["Multi-Agent Physics<br/>agent-agent interactions<br/>agent-landmark interactions"]
    end
    
    A --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Critical Environment Modifications:**

| Component | Official PettingZoo | Custom Implementation | Reason |
|-----------|---------------------|----------------------|--------|
| Reward Function | Standard sparse rewards | Dense rewards with distance shaping | Official "cannot train good policies" for adversaries |
| Physics Parameters | Default MPE | `world_size=2.5`, `dt=0.1`, `damping=0.2` | Optimized for pursuit dynamics |
| Agent Dynamics | Basic movement | Extended in `custom_agents_dynamics.py` | Enhanced collision handling |
| Contact Force | Standard | `contact_force=1e2`, `contact_margin=1e-3` | Improved capture detection |

**Usage Across Modules:**
- All MARL implementations import from `envs/simple_tag_env.py`
- Custom physics applies to pursuit-evasion tasks (`simple_tag_v3`)
- Standard PettingZoo scenarios (`simple_adversary_v3`, `simple_spread_v3`) also available

Sources: [MADDPG_Continous/README.md:182-193](), [MATD3_Continous/readme.md:67-78](), [README.md:80-82]()

### Standardized Training Infrastructure

**Consistent Artifact Organization Across MARL Modules:**

All multi-agent modules follow identical directory structure for training outputs:

```
{MODULE_NAME}/
├── models/
│   └── {algorithm}_models/           # Algorithm-specific subdirectory
│       ├── {timestamp}_agent_0_actor.pth
│       ├── {timestamp}_agent_0_critic.pth
│       ├── {timestamp}_agent_1_actor.pth
│       └── ...                       # Per-agent checkpoints
├── data/ or plot/data/
│   ├── training_log.csv              # Episode-level metrics
│   ├── episode_rewards.csv
│   └── plot_data_{date}.pkl          # Serialized training curves
├── plot/
│   ├── rewards_plot.png              # Learning curves
│   ├── demo_behavior.gif             # Policy visualization
│   └── training_curves.png
└── logs/
    └── training_log.json             # Human-readable training report
```

**Unified Script Interface:**

| Script | Purpose | Configuration | Output |
|--------|---------|--------------|--------|
| `main_parameters.py` | Hyperparameter config | `env_name`, `episode_num`, `batch_size`, `actor_lr`, `critic_lr` | Configuration object |
| `main_train.py` | Training entry point | Imports `main_parameters.py` | `models/*.pth`, `data/*.csv` |
| `main_evaluate.py` | Policy evaluation | Loads from `models/` directory | Terminal output, rendered environment |
| `plot_rewards.py` | Visualization generation | Reads from `data/` or `plot/data/` | `plot/*.png` |
| `save_render2gif.py` | Behavior recording | Loads policies from `models/` | `plot/*.gif` |

**Checkpoint Naming Convention:**
```
{timestamp}_agent_{agent_id}_{network_type}.pth
Example: 20240515_143022_agent_0_actor.pth
         20240515_143022_agent_0_critic.pth
```

This enables:
- Easy model identification by training time
- Per-agent model loading
- Network type distinction (actor vs critic, critic_1 vs critic_2 for MATD3)

Sources: [MADDPG_Continous/README.md:202-233](), [MADDPG_Continous/README_EN.md:199-226](), [MATD3_Continous/readme.md:210-233]()

### Shared Neural Network Architectures

**Common Actor-Critic Patterns Across MARL Modules:**

```mermaid
graph LR
    subgraph "Actor Network"
        A["Local Obs<br/>obs_dim"]
        B["Linear<br/>obs_dim → 128/256"]
        C["ReLU"]
        D["Linear<br/>128/256 → 128/256"]
        E["ReLU"]
        F["Linear<br/>128/256 → action_dim"]
        G["Tanh<br/>Continuous [-1,1]"]
        
        A --> B --> C --> D --> E --> F --> G
    end
    
    subgraph "Critic Network CTDE"
        H["Global State<br/>+ All Actions<br/>total_obs+total_act"]
        I["Linear<br/>input → 128/256"]
        J["ReLU"]
        K["Linear<br/>128/256 → 128/256"]
        L["ReLU"]
        M["Linear<br/>128/256 → 1"]
        N["Q-value<br/>for agent i"]
        
        H --> I --> J --> K --> L --> M --> N
    end
```

**Network Architecture Variations by Algorithm:**

| Module | Actor Hidden | Critic Hidden | Special Features | Class Names |
|--------|-------------|---------------|------------------|-------------|
| MADDPG | 128 | 128 | Single critic | `NN_actor`, `NN_critic` |
| MATD3 | 256 | 256 | Twin critics | `NN_actor_td3`, `NN_critic_td3` |
| MAPPO | Configurable | Configurable | MLP or RNN options | `Actor`, `Critic` |
| HAPPO | Per-agent config | Per-agent config | Heterogeneous support | `Actor`, `Critic` |

**Activation Functions:**
- Hidden layers: ReLU (all algorithms)
- Actor output: Tanh for continuous actions in [-1, 1]
- Critic output: Linear (Q-value estimation)

**CTDE Implementation in Critic:**
- **Input:** Concatenation of all agents' observations and actions `torch.cat([obs_all, actions_all], dim=-1)`
- **Output:** Single Q-value per agent
- **Training:** Centralized, sees global information
- **Execution:** Actor uses only local observation

Sources: Neural network file descriptions in MADDPG and MATD3 modules, [MADDPG_Continous/README.md:42-66]()

## Release and Module Management

The repository implements sophisticated release management that allows users to download specific modules independently.

### Automated Release Architecture

```mermaid
graph TD
    A["GitHub Actions Workflow"] --> B["Tag-Based Triggers"]
    A --> C["Manual Dispatch"]
    
    B --> D["Package Each Module"]
    C --> D
    
    D --> E["MADDPG_Continous.zip"]
    D --> F["MATD3_Continous.zip"]  
    D --> G["RL_Learning-main.zip"]
    D --> H["hands_on_RL.zip"]
    D --> I["HAPPO-MAPPO.zip"]
    
    J[".gitignore Management"] --> K["Project-Specific Rules"]
    K --> L["Model Artifacts"]
    K --> M["Training Data"]
    K --> N["Plot Directories"]
    
    L --> O["*.pth files"]
    L --> P["**/maddpg_models/"]
    M --> Q["plot/matd3_data/**"]
    N --> R["!**/.gitkeep"]
```

**Module Release Structure**

| Module | Archive Name | Key Components | Target Use Case |
|--------|-------------|----------------|-----------------|
| Basic RL | `RL_Learning-main.zip` | `grid_env.py`, `solver.py`, algorithms | Learning foundations |
| Hands-on RL | `hands_on_RL.zip` | DQN, DDPG implementations | Practical implementation |
| MADDPG | `MADDPG_Continous.zip` | `MADDPG_agent.py`, training scripts | Multi-agent baseline |
| MATD3 | `MATD3_Continous.zip` | `MATD3_agent.py`, enhanced algorithms | Stable MARL training |
| HAPPO-MAPPO | `HAPPO-MAPPO.zip` | PPO-based implementations | Heterogeneous agents |

Sources: [README.md:23-37]()

The architecture enables independent development and deployment of each learning module while maintaining clear dependencies and progression through the reinforcement learning curriculum.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MADDPG_Continous/.gitignore](MADDPG_Continous/.gitignore)
- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/.gitignore](MATD3_Continous/.gitignore)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page covers the software prerequisites, virtual environment setup, and per-module startup procedures for all modules in the Multi-agent-RL repository. It is scoped to environment configuration and initial execution only. For information about what each algorithm does, see [Multi-Agent Reinforcement Learning Algorithms](#2). For details on how to run training or evaluation after setup, see [Training and Evaluation](#3).

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.11.8+ | Specified in module badges and README |
| Conda | Any recent | Recommended for environment isolation |
| PyTorch | Match your CUDA | Install separately from pytorch.org |
| PettingZoo | 1.25.0 | MARL modules only; MPE is bundled |

The repository contains independent modules. Each MARL module (`MADDPG_Continous`, `MATD3_Continous`, `HAPPO-MAPPO_Continous_Heterogeneous`) manages its own `utils/` directory with platform-specific environment files. The foundational RL module (`RL_Learning-main`) has lighter dependencies and does not require PettingZoo.

---

## Repository Module Map

**Module-to-directory correspondence:**

```mermaid
graph TD
    root["Multi-agent-RL (root)"]
    root --> RL["RL_Learning-main/"]
    root --> Hands["动手学强化学习/"]
    root --> MADDPG["MADDPG_Continous/"]
    root --> MATD3["MATD3_Continous/"]
    root --> HAPPO["HAPPO-MAPPO_Continous_Heterogeneous/"]
    root --> MAPPO["MAPPO_Continous_Homogeneous/"]

    MADDPG --> Mutils["utils/\nconda-environment.yml\nlinux_environment.yml\nmac_arm_M4_environment.yml\npip-requirements.txt\nsetupPettingzoo.py"]
    MATD3 --> Tutils["utils/\nconda-environment.yml\nlinux_environment.yml\nmac_arm_M4_environment.yml\npip-requirements.txt\nsetupPettingzoo.py"]
    HAPPO --> Hutils["utils/ (similar structure)"]
```

Sources: [README.md:8-14](), [MADDPG_Continous/README_EN.md:40-66](), [MATD3_Continous/readme_en.md:33-65]()

---

## Dependency Structure per Module

**MARL modules** share the same pattern for environment configuration files:

| File | Platform Target |
|---|---|
| `utils/conda-environment.yml` | Windows and macOS (Intel chip) |
| `utils/linux_environment.yml` | Ubuntu / Linux |
| `utils/mac_arm_M4_environment.yml` | macOS Apple Silicon (M-series) |
| `utils/pip-requirements.txt` | General pip packages (used after conda) |
| `utils/pip-requirements_mac_arm_M4.txt` | Apple Silicon-specific pip packages |
| `utils/setupPettingzoo.py` | Script to install PettingZoo 1.25.0 from source |

**Foundational RL module** (`RL_Learning-main`): Standard scientific Python stack only (NumPy, Matplotlib, Gymnasium). No PettingZoo required.

Sources: [MADDPG_Continous/README.md:56-65](), [MATD3_Continous/readme_en.md:56-65]()

---

## MARL Module Setup (MADDPG / MATD3 / HAPPO-MAPPO)

All three MARL modules follow the same two-step setup pattern: (1) create a conda environment from a platform-specific YAML, then (2) install pip packages.

### Step 1 — Create Conda Environment

Select the YAML file that matches your platform:

**Linux:**
```bash
conda env create -f utils/linux_environment.yml -n MPE
conda activate MPE
```

**macOS (Apple Silicon M-series):**
```bash
conda env create -f utils/mac_arm_M4_environment.yml -n MPE
conda activate MPE
```

**Windows / macOS (Intel):**
```bash
conda env create -f utils/conda-environment.yml -n MPE
conda activate MPE
```

The environment name `MPE` is a convention; any name is accepted.

### Step 2 — Install pip Dependencies

**Linux / Windows:**
```bash
pip install -r utils/pip-requirements.txt
```

**macOS (Apple Silicon):**
```bash
pip install -r utils/pip-requirements_mac_arm_M4.txt
```

### Step 3 — Install PyTorch

PyTorch is not included in the YAML files and must be installed separately. Visit [pytorch.org](https://pytorch.org) to find the correct command for your CUDA version.

```bash
# Example (CPU only):
pip3 install torch torchvision torchaudio
```

### Step 4 — Install PettingZoo

As of 2025-04-26, PettingZoo 1.25.0 is the current version on PyPI and contains the same MPE content as 1.24.4. MPE has been separated from PettingZoo into the external `MPE2` project, but deprecation warnings can be safely ignored.

```bash
pip install pettingzoo==1.25.0
```

Alternatively, use the provided helper script `utils/setupPettingzoo.py`:

```bash
python utils/setupPettingzoo.py
```

Sources: [MADDPG_Continous/README_EN.md:75-128](), [MATD3_Continous/readme_en.md:91-148](), [MADDPG_Continous/README.md:69-133]()

---

## Setup Flow Diagram

**Per-module installation sequence for MARL modules:**

```mermaid
flowchart TD
    A["Select platform"] --> B_lin["linux_environment.yml"]
    A --> B_mac["mac_arm_M4_environment.yml"]
    A --> B_win["conda-environment.yml"]

    B_lin --> C["conda env create -n MPE"]
    B_mac --> C
    B_win --> C

    C --> D["conda activate MPE"]

    D --> E_gen["pip install -r pip-requirements.txt"]
    D --> E_mac["pip install -r pip-requirements_mac_arm_M4.txt"]

    E_gen --> F["pip3 install torch torchvision torchaudio"]
    E_mac --> F

    F --> G["pip install pettingzoo==1.25.0"]
    G --> G2["OR: python utils/setupPettingzoo.py"]

    G --> H["Environment ready"]
    G2 --> H
```

Sources: [MADDPG_Continous/README_EN.md:75-128](), [MATD3_Continous/readme_en.md:91-148]()

---

## Foundational RL Module (RL_Learning-main)

The `RL_Learning-main` module implements classic RL algorithms (Value Iteration, Policy Iteration, Monte Carlo, TD, DQN, Actor-Critic) against a `GridEnv` environment. It does not depend on PettingZoo or any MARL library. A standard Python scientific stack is sufficient.

Typical dependencies: `numpy`, `matplotlib`, `gymnasium`. No dedicated environment YAML is provided for this module; a base conda environment or system Python suffices.

For details on the algorithms this module implements, see [Foundational Reinforcement Learning](#4).

---

## On-Demand Module Downloads

If you only need a single module, pre-packaged ZIP archives are published on the GitHub Releases page. Each archive includes the module's code, documentation, and its `utils/` dependency files.

| Archive | Contents |
|---|---|
| `MADDPG_Continous.zip` | MADDPG module with all `utils/` files |
| `MATD3_Continous.zip` | MATD3 module with all `utils/` files |
| `RL_Learning-main.zip` | Foundational RL module |
| `hands_on_RL.zip` | Hands-on RL reference implementations |

After extraction, follow the `README.md` inside each archive. The release packaging process is described in [Release Management and Packaging](#7.1).

Sources: [README_en.md:24-37](), [README.md:23-36]()

---

## Verifying the Environment

After completing setup, verify that key packages are importable:

```bash
python -c "import torch; print(torch.__version__)"
python -c "import pettingzoo; print(pettingzoo.__version__)"
python -c "from pettingzoo.mpe import simple_tag_v3; print('MPE OK')"
```

---

## Module Entry Points Reference

**Code entity map for running each module:**

```mermaid
graph LR
    MADDPG_mod["MADDPG_Continous/"]
    MADDPG_mod --> mt["main_train.py"]
    MADDPG_mod --> me["main_evaluate.py"]
    MADDPG_mod --> mgif["main_evaluate_save_render2gif.py"]
    MADDPG_mod --> mp["main_parameters.py"]

    MATD3_mod["MATD3_Continous/main/"]
    MATD3_mod --> tmt["main_train.py"]
    MATD3_mod --> tme["main_evaluate.py"]
    MATD3_mod --> tmp["main_parameters.py"]

    HAPPO_mod["HAPPO-MAPPO_Continous_Heterogeneous/"]
    HAPPO_mod --> hmt["(module train script)"]
    HAPPO_mod --> hme["(module evaluate script)"]
```

> **Note for MATD3:** Training and evaluation scripts are located inside the `main/` subdirectory. Run them with `cd main` before executing.

Sources: [MADDPG_Continous/README_EN.md:40-66](), [MATD3_Continous/readme_en.md:33-65](), [MADDPG_Continous/README.md:39-65]()

---

## Known Platform Issues

| Issue | Platform | Resolution |
|---|---|---|
| Rendering hangs / no window | Windows | See `KNOWN_ISSUES.md` in each MARL module |
| PettingZoo MPE deprecation warning | All | Safe to ignore; MPE is still bundled in 1.25.0 |
| PyTorch not found after conda create | All | Install PyTorch manually via Step 3 above; it is not in the YAML |
| `simple_tag_v3` import error | All | Ensure `pettingzoo==1.25.0` is installed with `[mpe]` extras or via `setupPettingzoo.py` |

Sources: [MADDPG_Continous/README_EN.md:228-236](), [MADDPG_Continous/README.md:119-132]()

---

# Page: Multi-Agent Reinforcement Learning Algorithms

# Multi-Agent Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MADDPG_Continous/agents/Centralized/readme.md](MADDPG_Continous/agents/Centralized/readme.md)
- [MADDPG_Continous/agents/Independent/readme.md](MADDPG_Continous/agents/Independent/readme.md)
- [MADDPG_Continous/agents/maddpg/readme.md](MADDPG_Continous/agents/maddpg/readme.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document provides an overview of the production-ready multi-agent reinforcement learning (MARL) algorithms implemented in this repository. All four implementations target **continuous action spaces** and follow the **Centralized Training with Decentralized Execution (CTDE)** paradigm for cooperative and competitive multi-agent scenarios.

The algorithms covered are:
- **MADDPG** (Multi-Agent Deep Deterministic Policy Gradient) - see [2.1](#2.1)
- **MATD3** (Multi-Agent Twin Delayed DDPG) - see [2.2](#2.2)
- **HAPPO** (Heterogeneous-Agent Proximal Policy Optimization) - see [2.3](#2.3)
- **MAPPO** (Multi-Agent Proximal Policy Optimization) - see [2.4](#2.4)

For theoretical comparison of learning paradigms (Independent RL, Centralized RL, and CTDE), see [2.5](#2.5). For foundational single-agent RL concepts, see [4](#4). For environment details, see [5.2](#5.2).

Sources: [README.md:1-193](), [README_en.md:1-201]()

---

## Centralized Training with Decentralized Execution (CTDE)

All four MARL implementations follow the **CTDE paradigm**, which addresses the challenges of multi-agent environments by separating training and execution phases:

| Phase | Information Access | Network Architecture | Execution Mode |
|-------|-------------------|---------------------|----------------|
| **Training** | Full global information: all agent observations, actions, and rewards | Centralized critic with global state `Q(s_global, a_1, ..., a_n)` | Offline, has access to other agents' policies |
| **Execution** | Local observation only | Decentralized actor with local state `π(a_i \| o_i)` | Online, each agent acts independently |

**Key Advantage**: During training, critics can access global information to provide better value estimates and reduce environment non-stationarity. During execution, actors only need local observations, enabling distributed deployment without communication overhead.

**Implementation Pattern**: All four algorithms implement this through separate actor and critic network architectures, where critics receive concatenated observations and actions from all agents during training, while actors receive only the local agent's observation during both training and execution.

Sources: [MADDPG_Continous/README.md:1-253](), [MADDPG_Continous/agents/maddpg/readme.md:1-80](), [MADDPG_Continous/agents/Centralized/readme.md:1-30]()

---

## Algorithm Implementations Overview

The repository provides four MARL algorithms, each optimized for different scenarios:

| Algorithm | Base Algorithm | Key Enhancement | Target Scenario | Implementation Status | Code Location |
|-----------|---------------|-----------------|-----------------|----------------------|---------------|
| **MADDPG** | DDPG | Multi-agent CTDE extension | General cooperative/competitive | ✅ Complete (v1.0) | `MADDPG_Continous/agents/maddpg/` |
| **MATD3** | TD3 | Double Q-networks, delayed updates | Stable training, reduced overestimation | ✅ Complete (v1.0) | `MATD3_Continous/agents/` |
| **HAPPO** | PPO | Protection factor for heterogeneous agents | Different observation dimensions per agent | ✅ Complete (v0.95) | `HAPPO-MAPPO_Continous_Heterogeneous/` |
| **MAPPO** | PPO | Shared architecture for homogeneous agents | Identical agent capabilities | ✅ Complete (v0.95) | `MAPPO_Continous_Homogeneous/` |

**Common Features Across All Implementations**:
- Continuous action space support
- CTDE paradigm
- PettingZoo MPE environment integration (specifically `simple_tag_v3` for predator-prey tasks)
- PyTorch implementation
- Model checkpointing with timestamps
- Training/evaluation pipeline separation

Sources: [README.md:8-15](), [README_en.md:9-15](), [MADDPG_Continous/README.md:30-35](), [MATD3_Continous/readme.md:26-29]()

---

## Common Architecture Pattern

### MARL Training Pipeline

```mermaid
graph TB
    subgraph "Entry Points"
        MP["main_parameters.py<br/>Configuration"]
        MT["main_train.py<br/>Training Entry"]
        ME["main_evaluate.py<br/>Evaluation Entry"]
    end
    
    subgraph "Core Components"
        AGENT["Multi-Agent Controller<br/>MADDPG_agent / MATD3_agent / HAPPO_MPE / MAPPO_MPE"]
        INDIVIDUAL["Individual Agent<br/>DDPG_agent / TD3_agent"]
        ACTOR["Actor Network<br/>NN_actor / NN_actor_td3"]
        CRITIC["Critic Network<br/>NN_critic / NN_critic_td3"]
        BUFFER["Experience Buffer<br/>buffer.py / ReplayBuffer"]
    end
    
    subgraph "Environment"
        ENV["PettingZoo MPE<br/>simple_tag_v3"]
        CUSTOM["custom_agents_dynamics.py<br/>simple_tag_env.py"]
    end
    
    subgraph "Training Loop"
        RUNNER["Runner / MATD3_runner<br/>Runner_MAPPO_MPE"]
        INTERACT["Environment Interaction"]
        STORE["Store Transitions"]
        SAMPLE["Sample Batch"]
        UPDATE["Update Networks"]
    end
    
    MP --> MT
    MP --> ME
    MT --> RUNNER
    ME --> RUNNER
    
    RUNNER --> AGENT
    AGENT --> INDIVIDUAL
    INDIVIDUAL --> ACTOR
    INDIVIDUAL --> CRITIC
    INDIVIDUAL --> BUFFER
    
    AGENT --> ENV
    ENV --> CUSTOM
    
    RUNNER --> INTERACT
    INTERACT --> STORE
    STORE --> SAMPLE
    SAMPLE --> UPDATE
    UPDATE --> INDIVIDUAL
    
    style MP fill:#f9f9f9
    style AGENT fill:#e8f4f8
    style INDIVIDUAL fill:#e8f4f8
    style ENV fill:#fff4e6
    style RUNNER fill:#e8f8e8
```

**Code Entity Mapping**:

| Component | MADDPG | MATD3 | HAPPO/MAPPO |
|-----------|--------|-------|-------------|
| **Multi-Agent Controller** | `MADDPG_agent.py:MADDPG` class | `MATD3_agent.py:MATD3` class | `HAPPO_MPE.py:HAPPO_MPE` / `MAPPO_MPE.py:MAPPO_MPE` |
| **Individual Agent** | `DDPG_agent.py:DDPG` class | `TD3_agent.py:TD3` class | Integrated in controller |
| **Actor Network** | `NN_actor.py:Actor` class | `NN_actor_td3.py:Actor` class | `actor_net.py:Actor_RNN` |
| **Critic Network** | `NN_critic.py:Critic` class | `NN_critic_td3.py:Critic` class (×2) | `critic_net.py:Critic_RNN` |
| **Buffer** | `buffer.py:Buffer` class | `buffer.py:ReplayBuffer` class | `replay_buffer.py:ReplayBuffer` class |
| **Runner** | `runner.py:RUNNER` class | `MATD3_runner.py:MATD3_runner` class | `runner.py:Runner_MAPPO_MPE` class |

Sources: [MADDPG_Continous/README.md:39-66](), [MATD3_Continous/readme.md:32-65](), [README.md:80-155]()

---

## Algorithm-Specific Architectural Differences

### Network Architecture Comparison

```mermaid
graph LR
    subgraph "MADDPG"
        MADDPG_A["Actor<br/>π(a|o_i)"]
        MADDPG_C["Critic<br/>Q(o_all, a_all)"]
        MADDPG_TA["Target Actor<br/>π'(a|o_i)"]
        MADDPG_TC["Target Critic<br/>Q'(o_all, a_all)"]
    end
    
    subgraph "MATD3"
        MATD3_A["Actor<br/>π(a|o_i)"]
        MATD3_C1["Critic 1<br/>Q1(o_all, a_all)"]
        MATD3_C2["Critic 2<br/>Q2(o_all, a_all)"]
        MATD3_TA["Target Actor<br/>π'(a|o_i)"]
        MATD3_TC1["Target Critic 1<br/>Q1'(o_all, a_all)"]
        MATD3_TC2["Target Critic 2<br/>Q2'(o_all, a_all)"]
    end
    
    subgraph "HAPPO/MAPPO"
        PPO_A["Actor<br/>π(a|o_i)"]
        PPO_C["Critic<br/>V(o_all)"]
        PPO_OLD["Old Policy<br/>π_old(a|o_i)"]
    end
    
    MADDPG_A -.->|"Soft update"| MADDPG_TA
    MADDPG_C -.->|"Soft update"| MADDPG_TC
    
    MATD3_A -.->|"Delayed update"| MATD3_TA
    MATD3_C1 -.->|"Soft update"| MATD3_TC1
    MATD3_C2 -.->|"Soft update"| MATD3_TC2
    
    PPO_A -.->|"Copy every K episodes"| PPO_OLD
```

### Key Algorithmic Differences

| Feature | MADDPG | MATD3 | HAPPO/MAPPO |
|---------|--------|-------|-------------|
| **Policy Type** | Deterministic | Deterministic | Stochastic |
| **Critic Architecture** | Single Q-network | Double Q-networks (twin) | Value network V(s) |
| **Target Update** | Soft update (τ=0.01) | Soft update + delayed policy update | No target networks |
| **Exploration** | OU Noise / Gaussian noise | Gaussian noise with decay | Entropy regularization |
| **Advantage Estimation** | TD error | TD error with minimum of Q1, Q2 | Generalized Advantage Estimation (GAE) |
| **Policy Update** | Deterministic policy gradient | Deterministic policy gradient (delayed) | PPO clipped surrogate objective |
| **Update Frequency** | Every step | Critics: every step, Actor: every d steps | Multi-epoch updates per batch |

**TD3 Enhancements (MATD3 vs MADDPG)**:
1. **Double Q-learning**: Uses `min(Q1, Q2)` to compute target values, reducing overestimation bias
2. **Delayed policy updates**: Actor updates every `d=2` critic updates (default)
3. **Target policy smoothing**: Adds noise to target actions for regularization

**PPO Enhancements (HAPPO/MAPPO)**:
1. **Clipped objective**: Constrains policy updates with ratio clipping ε=0.2
2. **Multiple epochs**: K=15 epochs per data collection phase
3. **HAPPO protection factor**: Sequential agent updates with trust region constraints for heterogeneous agents

Sources: [MATD3_Continous/readme.md:79-87](), [README.md:126-151](), [README_en.md:134-160]()

---

## Network Input/Output Specifications

### MADDPG/MATD3 (Deterministic Policies)

```mermaid
graph LR
    subgraph "Actor Network"
        OBS_I["Local Observation<br/>o_i ∈ ℝ^d_obs"]
        ACTOR_NET["MLP: FC64->FC64<br/>Tanh activation"]
        ACTION["Action<br/>a_i ∈ [-1,1]^d_act"]
        
        OBS_I --> ACTOR_NET
        ACTOR_NET --> ACTION
    end
    
    subgraph "Critic Network"
        OBS_ALL["Global Observations<br/>[o_1,...,o_n] ∈ ℝ^(n×d_obs)"]
        ACT_ALL["All Actions<br/>[a_1,...,a_n] ∈ ℝ^(n×d_act)"]
        CRITIC_NET["MLP: FC64->FC64<br/>Linear output"]
        Q_VALUE["Q-value<br/>Q ∈ ℝ"]
        
        OBS_ALL --> CRITIC_NET
        ACT_ALL --> CRITIC_NET
        CRITIC_NET --> Q_VALUE
    end
```

**MADDPG Network Dimensions**:
- Actor input: `obs_dim` (e.g., 16 for adversary in `simple_tag_v3`)
- Actor output: `action_dim` (e.g., 5 for 2D movement + communication)
- Critic input: `obs_dim * n_agents + action_dim * n_agents`
- Critic output: 1 (Q-value scalar)

**MATD3 Additional Components**:
- Two identical critic networks (`NN_critic_td3.py:Critic` instantiated twice)
- Target value computed as: `y = r + γ * min(Q1'(s', a'), Q2'(s', a'))`

Sources: [MADDPG_Continous/agents/maddpg/readme.md:22-32](), [MATD3_Continous/readme.md:201-209]()

---

### HAPPO/MAPPO (Stochastic Policies)

```mermaid
graph LR
    subgraph "Actor Network (Policy)"
        OBS_LOCAL["Local Observation<br/>o_i"]
        RNN_ACTOR["GRU/LSTM (optional)<br/>Hidden state"]
        MLP_ACTOR["MLP: FC64->FC64"]
        MEAN["Action Mean μ"]
        STD["Action Std σ<br/>(learnable)"]
        DIST["Gaussian Distribution<br/>N(μ, σ)"]
        SAMPLE["Sampled Action a_i"]
        
        OBS_LOCAL --> RNN_ACTOR
        RNN_ACTOR --> MLP_ACTOR
        MLP_ACTOR --> MEAN
        MLP_ACTOR --> STD
        MEAN --> DIST
        STD --> DIST
        DIST --> SAMPLE
    end
    
    subgraph "Critic Network (Value)"
        OBS_GLOBAL["Global State<br/>[o_1,...,o_n]"]
        RNN_CRITIC["GRU/LSTM (optional)"]
        MLP_CRITIC["MLP: FC64->FC64"]
        VALUE["State Value V(s)"]
        
        OBS_GLOBAL --> RNN_CRITIC
        RNN_CRITIC --> MLP_CRITIC
        MLP_CRITIC --> VALUE
    end
```

**HAPPO Heterogeneous Support**:
- **Protection Factor Mechanism**: Computes trust region constraints per agent
- **Sequential Updates**: Updates agents one-by-one to maintain stability
- **Variable Observation Dimensions**: Each agent can have different `obs_dim`

**MAPPO Homogeneous Assumption**:
- All agents share identical observation and action space dimensions
- Enables parameter sharing optimizations (though not implemented in current version)
- Simpler trust region computation

Sources: [README.md:136-151](), [README_en.md:145-160]()

---

## Training Configuration

All algorithms share a similar parameter configuration structure through `main_parameters.py`:

| Parameter Category | Key Parameters | MADDPG/MATD3 Default | HAPPO/MAPPO Default |
|-------------------|----------------|---------------------|---------------------|
| **Environment** | `env_name` | `'simple_tag_v3'` | `'simple_tag_v3'` |
| | `n_agents` | Auto-detected | Auto-detected |
| **Training** | `episode_num` | 5000 | 5000 |
| | `batch_size` | 128 | Episode-based (≈1024) |
| | `buffer_size` | 10000 | Episode buffer |
| **Learning Rates** | `actor_lr` | 0.01 (MADDPG), 0.0002 (MATD3) | 0.0003 |
| | `critic_lr` | 0.01 (MADDPG), 0.002 (MATD3) | 0.001 |
| **Exploration** | `epsilon` | 0.1 (noise std) | 0.2 (entropy coefficient) |
| | `epsilon_decay` | Exponential decay | Fixed |
| **Target Networks** | `tau` | 0.01 (soft update rate) | N/A |
| | `target_update_freq` | 1 (MADDPG), 2 (MATD3) | N/A |
| **PPO-specific** | `clip_param` | N/A | 0.2 |
| | `ppo_epoch` | N/A | 15 |
| | `gae_lambda` | N/A | 0.95 |

**Common Configuration Pattern**:
```python
# Example from main_parameters.py structure
env_name = 'simple_tag_v3'
episode_num = 5000
seed = None  # or integer for reproducibility
device = 'cuda' if torch.cuda.is_available() else 'cpu'
```

Sources: [MADDPG_Continous/README.md:148-158](), [MATD3_Continous/readme.md:160-169]()

---

## Model Persistence Structure

All algorithms follow consistent model checkpoint organization:

```
Algorithm_Root/
├── models/
│   └── {algorithm}_models/
│       └── {timestamp}/  # e.g., "2025-09-21_19-46"
│           ├── agent_0_actor.pth
│           ├── agent_0_critic.pth  (or critic_1.pth, critic_2.pth for MATD3)
│           ├── agent_1_actor.pth
│           └── ...
```

**File Naming Conventions**:
- MADDPG: `{timestamp}_agent_{i}_actor.pth`, `{timestamp}_agent_{i}_critic.pth`
- MATD3: `{timestamp}_agent_{i}_actor.pth`, `{timestamp}_agent_{i}_critic_1.pth`, `{timestamp}_agent_{i}_critic_2.pth`
- HAPPO/MAPPO: Similar structure with additional `agent_{i}_old_actor.pth` for PPO old policy

**Model Loading**:
```python
# Common pattern across all implementations
checkpoint_path = f"models/{algorithm}_models/{timestamp}/"
actor.load_state_dict(torch.load(f"{checkpoint_path}/agent_{i}_actor.pth"))
critic.load_state_dict(torch.load(f"{checkpoint_path}/agent_{i}_critic.pth"))
```

Sources: [MADDPG_Continous/README.md:204-212](), [MATD3_Continous/readme.md:213-225]()

---

## Usage Workflow

### Training Pipeline

```mermaid
graph TD
    CONFIG["1. Configure Parameters<br/>main_parameters.py"]
    SETUP["2. Environment Setup<br/>get_env(env_name)<br/>setup_seed(seed)"]
    INIT["3. Initialize Algorithm<br/>MADDPG() / MATD3() /<br/>HAPPO_MPE() / MAPPO_MPE()"]
    TRAIN["4. Execute Training<br/>main_train.py"]
    COLLECT["5. Collect Experience<br/>Environment interaction"]
    STORE["6. Store Transitions<br/>buffer.add()"]
    UPDATE["7. Update Networks<br/>agent.learn()"]
    SAVE["8. Save Checkpoints<br/>torch.save()"]
    
    CONFIG --> SETUP
    SETUP --> INIT
    INIT --> TRAIN
    TRAIN --> COLLECT
    COLLECT --> STORE
    STORE --> UPDATE
    UPDATE --> COLLECT
    UPDATE --> SAVE
    
    PLOT["9. Visualize Results<br/>plot_rewards.py"]
    EVAL["10. Evaluate Policy<br/>main_evaluate.py"]
    
    SAVE --> PLOT
    SAVE --> EVAL
```

**Command Sequence**:
```bash
# 1. Configure (edit main_parameters.py)
# 2. Train
python main_train.py

# 3. Visualize (optional)
python plot/plot_rewards.py

# 4. Evaluate
python main_evaluate.py
```

Sources: [MADDPG_Continous/README.md:147-182](), [MATD3_Continous/readme.md:158-193]()

---

## Environment Integration

All algorithms integrate with **PettingZoo MPE** (Multi-Particle Environment) through a consistent interface:

### Environment Access Pattern

```mermaid
graph LR
    MAIN["main_train.py /<br/>main_evaluate.py"]
    GET_ENV["get_env(env_name)<br/>Environment Factory"]
    PZ["PettingZoo API<br/>env.reset()<br/>env.step(actions)"]
    CUSTOM["Custom Environment<br/>simple_tag_env.py<br/>custom_agents_dynamics.py"]
    OFFICIAL["Official MPE<br/>simple_tag_v3<br/>simple_spread_v3"]
    
    MAIN --> GET_ENV
    GET_ENV --> PZ
    PZ --> CUSTOM
    PZ --> OFFICIAL
    CUSTOM -.->|"Modified rewards<br/>Custom dynamics"| OFFICIAL
```

**Standard Environment Interface**:
```python
# Common pattern in all main_train.py files
env = get_env(env_name, render_mode=None)
observations, infos = env.reset()
for agent in env.agent_iter():
    observation = env.observe(agent)
    action = policy.get_action(observation)
    env.step(action)
```

**Custom Modifications** (located in `envs/` directories):
- `simple_tag_env.py`: Modified reward functions for predator-prey tasks
- `custom_agents_dynamics.py`: Custom physics parameters (damping, contact forces)

Sources: [MADDPG_Continous/README.md:183-200](), [MATD3_Continous/readme.md:67-78]()

---

## Summary

This repository provides **four production-ready MARL algorithms** optimized for continuous action spaces:

1. **MADDPG**: Foundational CTDE approach with single critic per agent
2. **MATD3**: Enhanced stability through double Q-networks and delayed updates  
3. **HAPPO**: Supports heterogeneous agents with different observation dimensions
4. **MAPPO**: Optimized for homogeneous agent scenarios

All implementations share:
- CTDE training paradigm
- Continuous action space support
- PettingZoo MPE environment compatibility
- Modular architecture (actor, critic, buffer, runner)
- Consistent training/evaluation pipelines

For algorithm-specific details, see the dedicated pages: [MADDPG](#2.1), [MATD3](#2.2), [HAPPO](#2.3), [MAPPO](#2.4). For paradigm comparisons, see [2.5](#2.5).

Sources: [README.md:1-193](), [README_en.md:1-201]()

---

# Page: MADDPG (Multi-Agent DDPG)

# MADDPG (Multi-Agent DDPG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md](HAPPO-MAPPO_Continous_Heterogeneous/Readme.md)
- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MADDPG_Continous/agents/maddpg/DDPG_agent.py](MADDPG_Continous/agents/maddpg/DDPG_agent.py)
- [MADDPG_Continous/agents/maddpg/MADDPG_agent.py](MADDPG_Continous/agents/maddpg/MADDPG_agent.py)
- [MADDPG_Continous/agents/maddpg/NN_actor.py](MADDPG_Continous/agents/maddpg/NN_actor.py)
- [MADDPG_Continous/agents/maddpg/NN_critic.py](MADDPG_Continous/agents/maddpg/NN_critic.py)
- [MADDPG_Continous/agents/maddpg/buffer.py](MADDPG_Continous/agents/maddpg/buffer.py)
- [MADDPG_Continous/main_evaluate.py](MADDPG_Continous/main_evaluate.py)
- [MADDPG_Continous/main_evaluate_save_render2gif.py](MADDPG_Continous/main_evaluate_save_render2gif.py)
- [MADDPG_Continous/main_parameters.py](MADDPG_Continous/main_parameters.py)
- [MADDPG_Continous/main_train.py](MADDPG_Continous/main_train.py)
- [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py](MAPPO_Continous_Homogeneous/MAPPO_evaluate.py)
- [MAPPO_Continous_Homogeneous/Readme.md](MAPPO_Continous_Homogeneous/Readme.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document describes the MADDPG (Multi-Agent Deep Deterministic Policy Gradient) implementation in the `MADDPG_Continous/` directory. MADDPG extends the single-agent DDPG algorithm to multi-agent scenarios using the Centralized Training with Decentralized Execution (CTDE) paradigm. This implementation supports continuous action spaces and is optimized for cooperative-competitive tasks in PettingZoo MPE environments.

For the improved MATD3 variant that addresses value overestimation, see [MATD3 (Multi-Agent TD3)](#2.2). For alternative multi-agent learning paradigms, see [Multi-Agent Learning Paradigms](#2.5). For environment details, see [Multi-Particle Environments (MPE)](#4.2).

**Sources:** [README.md:1-252](), [README_EN.md:1-245]()

---

## Algorithm Overview

MADDPG is an actor-critic algorithm that enables multiple agents to learn cooperative or competitive policies in environments with continuous state and action spaces. The algorithm addresses the non-stationarity problem inherent in multi-agent learning by adopting a centralized training approach where each agent's critic has access to all agents' observations and actions during training, while actors operate independently during execution.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Action Space** | Continuous (e.g., 2D velocity control) |
| **Observation Space** | Continuous, partially observable |
| **Training Paradigm** | Centralized Training (global information) |
| **Execution Paradigm** | Decentralized (agent-local observations) |
| **Policy Type** | Deterministic (Actor network outputs actions directly) |
| **Learning Type** | Off-policy (uses experience replay) |
| **Update Frequency** | After each environment step |

**Sources:** [README.md:85-98](), [MADDPG_Continous/agents/maddpg/readme.md:1-80]()

---

## Centralized Training, Decentralized Execution (CTDE)

MADDPG implements the CTDE paradigm, which resolves the trade-off between learning efficiency and deployment practicality in multi-agent systems.

```mermaid
graph TB
    subgraph "Training Phase (Centralized)"
        GlobalObs["Global Observations<br/>(all agents' obs)"]
        GlobalActions["Global Actions<br/>(all agents' actions)"]
        
        Critic0["Critic_0<br/>Q(s₀,...,sₙ, a₀,...,aₙ)"]
        Critic1["Critic_1<br/>Q(s₀,...,sₙ, a₀,...,aₙ)"]
        CriticN["Critic_N<br/>Q(s₀,...,sₙ, a₀,...,aₙ)"]
        
        GlobalObs --> Critic0
        GlobalObs --> Critic1
        GlobalObs --> CriticN
        GlobalActions --> Critic0
        GlobalActions --> Critic1
        GlobalActions --> CriticN
    end
    
    subgraph "Execution Phase (Decentralized)"
        LocalObs0["Agent 0<br/>Local Observation"]
        LocalObs1["Agent 1<br/>Local Observation"]
        LocalObsN["Agent N<br/>Local Observation"]
        
        Actor0["Actor_0"]
        Actor1["Actor_1"]
        ActorN["Actor_N"]
        
        Action0["a₀"]
        Action1["a₁"]
        ActionN["aₙ"]
        
        LocalObs0 --> Actor0
        LocalObs1 --> Actor1
        LocalObsN --> ActorN
        
        Actor0 --> Action0
        Actor1 --> Action1
        ActorN --> ActionN
    end
    
    Critic0 -.->|"Gradient Signal"| Actor0
    Critic1 -.->|"Gradient Signal"| Actor1
    CriticN -.->|"Gradient Signal"| ActorN
```

**Diagram: CTDE Paradigm in MADDPG Training and Execution**

### Training Benefits

- **Stability**: Critics observe global state, reducing environment non-stationarity from other agents' perspective
- **Credit Assignment**: Each critic can evaluate how joint actions lead to outcomes
- **Information Sharing**: Agents implicitly coordinate through shared training information

### Execution Constraints

- **No Communication Required**: Actors use only local observations
- **Scalability**: Deployment complexity scales linearly with agent count
- **Robustness**: Agents can operate independently if communication fails

**Sources:** [MADDPG_Continous/agents/maddpg/readme.md:8-32](), [README.md:85-107]()

---

## System Architecture

The MADDPG implementation is structured as a hierarchical system where `MADDPG_agent` orchestrates multiple `DDPG_agent` instances, each managing its own actor-critic networks.

```mermaid
graph TB
    MainTrain["main_train.py<br/>Training Entry Point"]
    MainEval["main_evaluate.py<br/>Evaluation Entry Point"]
    MainParams["main_parameters.py<br/>Hyperparameter Config"]
    
    MainTrain --> MADDPG["MADDPG_agent.py<br/>Multi-Agent Controller"]
    MainEval --> MADDPG
    MainParams --> MainTrain
    MainParams --> MainEval
    
    MADDPG --> DDPG0["DDPG_agent.py<br/>Agent 0 Instance"]
    MADDPG --> DDPG1["DDPG_agent.py<br/>Agent 1 Instance"]
    MADDPG --> DDPGN["DDPG_agent.py<br/>Agent N Instance"]
    
    DDPG0 --> Actor0["NN_actor.py<br/>Actor Network"]
    DDPG0 --> Critic0["NN_critic.py<br/>Critic Network"]
    DDPG0 --> Target0["Target Networks<br/>(Actor + Critic)"]
    
    DDPG1 --> Actor1["NN_actor.py<br/>Actor Network"]
    DDPG1 --> Critic1["NN_critic.py<br/>Critic Network"]
    DDPG1 --> Target1["Target Networks<br/>(Actor + Critic)"]
    
    MADDPG --> Buffer["buffer.py<br/>ReplayBuffer<br/>Shared Experience Storage"]
    
    Runner["utils/runner.py<br/>Training Loop Orchestrator"]
    Logger["utils/logger.py<br/>Training Metrics Logger"]
    
    Runner --> MADDPG
    Runner --> Logger
    MainTrain --> Runner
    
    Env["envs/simple_tag_env.py<br/>PettingZoo MPE Environment"]
    Runner --> Env
```

**Diagram: MADDPG System Component Hierarchy**

**Sources:** [MADDPG_Continous/README.md:39-66](), [MADDPG_Continous/README_EN.md:39-66]()

---

## Core Components

### MADDPG_agent: Multi-Agent Coordinator

The `MADDPG_agent` class serves as the top-level controller that manages all DDPG agents in the system. It implements the centralized training logic while delegating decentralized execution to individual agents.

**File Location:** [MADDPG_Continous/agents/maddpg/MADDPG_agent.py:1-300]()

#### Key Responsibilities

| Method | Purpose | Training/Execution Phase |
|--------|---------|-------------------------|
| `__init__()` | Initialize N DDPG agents with shared buffer | Setup |
| `select_action()` | Query all actors for actions given observations | Both (with/without noise) |
| `update()` | Coordinate centralized critic updates for all agents | Training only |
| `save_model()` | Persist actor and critic networks to disk | Training checkpoints |
| `load_model()` | Restore networks from checkpoints | Evaluation |

#### Initialization Pattern

```mermaid
graph LR
    Init["MADDPG_agent.__init__()"]
    
    Init --> CreateAgents["for i in range(n_agents):<br/>create DDPG_agent(i)"]
    Init --> CreateBuffer["ReplayBuffer(capacity)"]
    
    CreateAgents --> Agent0["DDPG_agent(agent_id=0)"]
    CreateAgents --> Agent1["DDPG_agent(agent_id=1)"]
    CreateAgents --> AgentN["DDPG_agent(agent_id=N)"]
    
    Agent0 --> Networks0["Initialize 4 networks:<br/>actor, actor_target<br/>critic, critic_target"]
    Agent1 --> Networks1["Initialize 4 networks:<br/>actor, actor_target<br/>critic, critic_target"]
    AgentN --> NetworksN["Initialize 4 networks:<br/>actor, actor_target<br/>critic, critic_target"]
```

**Diagram: MADDPG_agent Initialization Flow**

**Sources:** [MADDPG_Continous/agents/maddpg/MADDPG_agent.py:1-100]()

---

### DDPG_agent: Individual Agent Controller

Each `DDPG_agent` instance encapsulates the actor-critic architecture for a single agent, maintaining both online and target networks.

**File Location:** [MADDPG_Continous/agents/maddpg/DDPG_agent.py:1-200]()

#### Network Architecture

```mermaid
graph TB
    subgraph "DDPG_agent Instance"
        direction TB
        
        subgraph "Policy Networks"
            Actor["actor<br/>NN_actor(obs_dim, action_dim)"]
            ActorTarget["actor_target<br/>NN_actor(obs_dim, action_dim)"]
        end
        
        subgraph "Value Networks"
            Critic["critic<br/>NN_critic(global_obs_dim, global_action_dim)"]
            CriticTarget["critic_target<br/>NN_critic(global_obs_dim, global_action_dim)"]
        end
        
        ActorOpt["Actor Optimizer<br/>Adam(lr=actor_lr)"]
        CriticOpt["Critic Optimizer<br/>Adam(lr=critic_lr)"]
        
        Actor --> ActorOpt
        Critic --> CriticOpt
        
        SoftUpdate["soft_update(tau)<br/>θ' = τθ + (1-τ)θ'"]
        
        Actor -.->|"Copy with tau=0.01"| ActorTarget
        Critic -.->|"Copy with tau=0.01"| CriticTarget
        SoftUpdate -.-> ActorTarget
        SoftUpdate -.-> CriticTarget
    end
```

**Diagram: DDPG_agent Network Structure**

#### Key Methods

| Method | Input | Output | Description |
|--------|-------|--------|-------------|
| `select_action(obs)` | Local observation (shape: `[obs_dim]`) | Action (shape: `[action_dim]`) | Actor forward pass |
| `add_noise(action, noise_std)` | Deterministic action | Noisy action | OU noise or Gaussian noise |
| `update_critic(batch)` | Experience batch | Critic loss | TD error minimization |
| `update_actor(batch)` | Experience batch | Actor loss | Policy gradient ascent |
| `soft_update_target()` | - | - | Polyak averaging: `θ' ← τθ + (1-τ)θ'` |

**Sources:** [MADDPG_Continous/agents/maddpg/DDPG_agent.py:1-200]()

---

### Neural Network Architectures

#### Actor Network (NN_actor.py)

The actor network maps local observations to continuous actions using a multi-layer perceptron (MLP) with tanh output activation.

**File Location:** [MADDPG_Continous/agents/maddpg/NN_actor.py:1-80]()

**Architecture Specification:**

```
Input Layer:  obs_dim (e.g., 14 for adversary_0, 16 for agent_0)
Hidden Layer 1: Linear(obs_dim, 64) → ReLU
Hidden Layer 2: Linear(64, 64) → ReLU  
Output Layer: Linear(64, action_dim) → Tanh
Output Range: [-1, 1] (scaled to environment action bounds)
```

**Initialization:** Xavier uniform for all linear layers

**Sources:** [MADDPG_Continous/agents/maddpg/NN_actor.py:1-80]()

#### Critic Network (NN_critic.py)

The critic network estimates Q-values by processing concatenated global observations and actions.

**File Location:** [MADDPG_Continous/agents/maddpg/NN_critic.py:1-80]()

**Architecture Specification:**

```
Input Layer:  global_obs_dim + global_action_dim
              (e.g., sum of all agents' obs_dim + sum of all agents' action_dim)
Hidden Layer 1: Linear(input_dim, 64) → ReLU
Hidden Layer 2: Linear(64, 64) → ReLU
Output Layer: Linear(64, 1)
Output Range: R (unconstrained Q-value)
```

**Centralized Input Construction:**
```python
# Pseudocode from implementation
global_obs = concat([obs_0, obs_1, ..., obs_N])  # Shape: [batch, global_obs_dim]
global_actions = concat([a_0, a_1, ..., a_N])    # Shape: [batch, global_action_dim]
critic_input = concat([global_obs, global_actions])  # Shape: [batch, input_dim]
Q = critic(critic_input)  # Shape: [batch, 1]
```

**Sources:** [MADDPG_Continous/agents/maddpg/NN_critic.py:1-80]()

---

### ReplayBuffer: Experience Storage

The `ReplayBuffer` class implements a circular buffer that stores transitions from all agents in a shared memory pool, enabling off-policy learning.

**File Location:** [MADDPG_Continous/agents/maddpg/buffer.py:1-150]()

#### Data Structure

```mermaid
graph LR
    Buffer["ReplayBuffer"]
    
    Buffer --> Observations["observations<br/>List[np.array]<br/>Shape: [capacity, n_agents, obs_dim]"]
    Buffer --> Actions["actions<br/>List[np.array]<br/>Shape: [capacity, n_agents, action_dim]"]
    Buffer --> Rewards["rewards<br/>List[np.array]<br/>Shape: [capacity, n_agents, 1]"]
    Buffer --> NextObs["next_observations<br/>List[np.array]<br/>Shape: [capacity, n_agents, obs_dim]"]
    Buffer --> Dones["dones<br/>List[np.array]<br/>Shape: [capacity, n_agents, 1]"]
    
    Buffer --> Position["position: int<br/>Current write index"]
    Buffer --> Size["size: int<br/>Current buffer occupancy"]
```

**Diagram: ReplayBuffer Data Schema**

#### Operations

| Method | Complexity | Description |
|--------|------------|-------------|
| `add(obs, action, reward, next_obs, done)` | O(1) | Store transition with circular overwrite |
| `sample(batch_size)` | O(batch_size) | Uniform random sampling without replacement |
| `__len__()` | O(1) | Return current buffer size |

**Batch Sampling Output:**
```python
# Returns dictionary with keys:
{
    'observations': torch.Tensor,      # Shape: [batch_size, n_agents, obs_dim]
    'actions': torch.Tensor,           # Shape: [batch_size, n_agents, action_dim]
    'rewards': torch.Tensor,           # Shape: [batch_size, n_agents, 1]
    'next_observations': torch.Tensor, # Shape: [batch_size, n_agents, obs_dim]
    'dones': torch.Tensor              # Shape: [batch_size, n_agents, 1]
}
```

**Sources:** [MADDPG_Continous/agents/maddpg/buffer.py:1-150]()

---

## Training Pipeline

The training procedure coordinates environment interaction, experience collection, and network updates through the `runner.py` orchestrator.

```mermaid
graph TB
    Start["Start Episode"]
    Reset["env.reset()"]
    
    subgraph "Episode Loop"
        GetObs["observations = env.last()"]
        SelectAction["actions = maddpg_agent.select_action(obs)<br/>with exploration noise"]
        EnvStep["env.step(actions)"]
        GetReward["rewards, next_obs, dones = env.last()"]
        StoreExp["buffer.add(obs, actions, rewards, next_obs, dones)"]
        
        CheckBuffer{"len(buffer) ≥<br/>batch_size?"}
        SampleBatch["batch = buffer.sample(batch_size)"]
        
        UpdateLoop["for each agent i:"]
        UpdateCritic["agent_i.update_critic(batch)<br/>Minimize TD error"]
        UpdateActor["agent_i.update_actor(batch)<br/>Policy gradient"]
        SoftUpdate["agent_i.soft_update_target(tau)"]
        
        CheckDone{"Episode<br/>Done?"}
    end
    
    EndEpisode["Log episode reward<br/>Save model checkpoint"]
    CheckMaxEpisode{"Episode ><br/>max_episodes?"}
    
    Start --> Reset
    Reset --> GetObs
    GetObs --> SelectAction
    SelectAction --> EnvStep
    EnvStep --> GetReward
    GetReward --> StoreExp
    
    StoreExp --> CheckBuffer
    CheckBuffer -->|"Yes"| SampleBatch
    CheckBuffer -->|"No"| CheckDone
    
    SampleBatch --> UpdateLoop
    UpdateLoop --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> SoftUpdate
    SoftUpdate --> CheckDone
    
    CheckDone -->|"No"| GetObs
    CheckDone -->|"Yes"| EndEpisode
    EndEpisode --> CheckMaxEpisode
    CheckMaxEpisode -->|"No"| Reset
    CheckMaxEpisode -->|"Yes"| End["Training Complete"]
```

**Diagram: MADDPG Training Loop**

### Update Equations

For each agent `i`:

**Critic Update (TD Learning):**
```
Target Q-value: y = r_i + γ * Q'(s', a'_0, ..., a'_N)
                where a'_j = actor'_j(s'_j)
Critic Loss:    L_critic = MSE(Q_i(s, a_0, ..., a_N), y)
```

**Actor Update (Deterministic Policy Gradient):**
```
Actor Loss:     L_actor = -E[Q_i(s, actor_0(s_0), ..., actor_N(s_N))]
                        = -mean(Q_i(s, actions_with_i_updated))
```

**Target Network Update (Polyak Averaging):**
```
θ'_actor  ← τ * θ_actor  + (1-τ) * θ'_actor
θ'_critic ← τ * θ_critic + (1-τ) * θ'_critic
Default τ = 0.01
```

**Sources:** [MADDPG_Continous/utils/runner.py:1-300](), [MADDPG_Continous/main_train.py:1-50]()

---

## Hyperparameter Configuration

All hyperparameters are centralized in `main_parameters.py` for easy experimentation.

**File Location:** [MADDPG_Continous/main_parameters.py:1-100]()

### Default Configuration Table

| Category | Parameter | Default Value | Description |
|----------|-----------|---------------|-------------|
| **Environment** | `env_name` | `'simple_tag_v3'` | PettingZoo MPE scenario |
| | `max_cycles` | `25` | Steps per episode |
| **Training** | `episode_num` | `5000` | Total training episodes |
| | `batch_size` | `128` | Experience replay batch size |
| | `buffer_capacity` | `100000` | Replay buffer maximum size |
| | `gamma` | `0.95` | Discount factor |
| **Networks** | `actor_lr` | `0.01` | Actor learning rate |
| | `critic_lr` | `0.01` | Critic learning rate |
| | `tau` | `0.01` | Target network soft update rate |
| | `hidden_dim` | `64` | MLP hidden layer size |
| **Exploration** | `noise_std_init` | `0.2` | Initial exploration noise std |
| | `noise_std_min` | `0.05` | Minimum exploration noise std |
| | `noise_decay` | `0.9995` | Noise decay factor per step |

### Environment-Specific Adjustments

```python
# Example from main_parameters.py
if env_name == 'simple_tag_v3':
    # Predator-prey pursuit task
    actor_lr = 0.01
    critic_lr = 0.01
    gamma = 0.95
elif env_name == 'simple_spread_v3':
    # Cooperative navigation
    actor_lr = 0.005
    critic_lr = 0.005
    gamma = 0.99
```

**Sources:** [MADDPG_Continous/main_parameters.py:1-100]()

---

## Model Persistence

### Checkpoint Structure

Models are saved with timestamps and agent identifiers for structured multi-agent storage.

```
models/
└── maddpg_models/
    ├── 20250115_143022_agent_0_actor.pth
    ├── 20250115_143022_agent_0_critic.pth
    ├── 20250115_143022_agent_1_actor.pth
    ├── 20250115_143022_agent_1_critic.pth
    ├── 20250115_143022_agent_2_actor.pth
    └── 20250115_143022_agent_2_critic.pth
```

### Save/Load Implementation

**Saving:**
```python
# Implemented in MADDPG_agent.save_model()
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
for i, agent in enumerate(self.agents):
    actor_path = f"models/maddpg_models/{timestamp}_agent_{i}_actor.pth"
    critic_path = f"models/maddpg_models/{timestamp}_agent_{i}_critic.pth"
    torch.save(agent.actor.state_dict(), actor_path)
    torch.save(agent.critic.state_dict(), critic_path)
```

**Loading:**
```python
# Implemented in MADDPG_agent.load_model()
for i, agent in enumerate(self.agents):
    actor_path = f"models/maddpg_models/{timestamp}_agent_{i}_actor.pth"
    critic_path = f"models/maddpg_models/{timestamp}_agent_{i}_critic.pth"
    agent.actor.load_state_dict(torch.load(actor_path))
    agent.critic.load_state_dict(torch.load(critic_path))
```

**Format:** PyTorch state_dict (OrderedDict of tensor parameters)

**Sources:** [MADDPG_Continous/README.md:203-211](), [MADDPG_Continous/README_EN.md:200-207]()

---

## Environment Integration

MADDPG interfaces with modified PettingZoo MPE environments that provide enhanced dynamics and reward functions for pursuit-evasion scenarios.

### Custom Environment Components

```mermaid
graph TB
    BaseEnv["PettingZoo MPE<br/>simple_tag_v3<br/>Base Environment"]
    
    CustomEnv["envs/simple_tag_env.py<br/>SimpleTagEnv<br/>Modified Rewards"]
    
    CustomDynamics["envs/custom_agents_dynamics.py<br/>integrate_state()<br/>Custom Physics Engine"]
    
    BaseEnv --> CustomEnv
    CustomEnv --> CustomDynamics
    
    CustomEnv --> Rewards["Reward Modifications:<br/>- Distance-based shaping<br/>- Capture rewards<br/>- Collision penalties"]
    
    CustomDynamics --> Physics["Physics Parameters:<br/>- World size: 2.5<br/>- Damping: 0.2<br/>- Contact force: 1e2<br/>- Timestep: 0.1s"]
```

**Diagram: Custom Environment Extension Stack**

### Observation and Action Spaces

| Agent Type | Observation Dim | Action Dim | Observation Contents |
|------------|----------------|------------|---------------------|
| Adversary (Predator) | 14 | 5 | Self velocity (2) + Self position (2) + Landmark positions (6) + Other agent relative positions (4) |
| Agent (Prey) | 16 | 5 | Self velocity (2) + Self position (2) + Landmark positions (6) + Other agent relative positions (6) |

**Action Space:** Continuous `[-1, 1]^5` → `[no_action, move_left, move_right, move_down, move_up]`

### Reward Function Modifications

The official PettingZoo rewards are insufficient for training effective pursuit behaviors. Custom rewards are implemented in [envs/simple_tag_env.py:100-200]():

**Adversary (Predator) Rewards:**
```python
# Distance-based shaping (encourages pursuit)
reward_adversary = -min_distance_to_prey * 0.1

# Capture bonus (within threshold)
if distance_to_prey < capture_threshold:
    reward_adversary += 10.0

# Collision penalty (for hitting walls)
if agent.collided:
    reward_adversary -= 1.0
```

**Agent (Prey) Rewards:**
```python
# Survival bonus
reward_agent = 0.1

# Penalty for being caught
if distance_to_adversary < capture_threshold:
    reward_agent -= 10.0
```

**Sources:** [MADDPG_Continous/envs/simple_tag_env.py:1-300](), [MADDPG_Continous/envs/custom_agents_dynamics.py:1-200](), [MADDPG_Continous/README.md:182-199]()

---

## Training and Evaluation Scripts

### Training Entry Point

**File:** [MADDPG_Continous/main_train.py:1-50]()

```python
# Initialization
from agents.maddpg.MADDPG_agent import MADDPG_agent
from main_parameters import *

# Create environment
env = simple_tag_v3.parallel_env(max_cycles=max_cycles)

# Initialize MADDPG
maddpg = MADDPG_agent(
    n_agents=env.num_agents,
    obs_dims=[env.observation_space(agent).shape[0] for agent in env.agents],
    action_dims=[env.action_space(agent).shape[0] for agent in env.agents],
    actor_lr=actor_lr,
    critic_lr=critic_lr,
    gamma=gamma,
    tau=tau,
    buffer_capacity=buffer_capacity
)

# Training loop
runner = Runner(env, maddpg, episode_num, batch_size)
runner.run()
```

### Evaluation Entry Point

**File:** [MADDPG_Continous/main_evaluate.py:1-50]()

```python
# Load trained models
maddpg.load_model(timestamp="20250115_143022")

# Evaluation loop (no noise, no training)
for episode in range(eval_episodes):
    obs = env.reset()
    episode_reward = 0
    while not done:
        actions = maddpg.select_action(obs, add_noise=False)  # Deterministic
        obs, rewards, dones, infos = env.step(actions)
        episode_reward += sum(rewards)
        env.render()  # Optional visualization
```

**Rendering Note:** The evaluation script supports saving episode renders as GIF animations via [main_evaluate_save_render2gif.py:1-100]().

**Sources:** [MADDPG_Continous/main_train.py:1-50](), [MADDPG_Continous/main_evaluate.py:1-50]()

---

## Logging and Visualization

### Logger System

**File:** [MADDPG_Continous/utils/logger.py:1-150]()

The logger records training metadata and hyperparameters in JSON format:

```json
{
  "timestamp": "2025-01-15T14:30:22",
  "device": "cuda:0",
  "environment": "simple_tag_v3",
  "n_agents": 3,
  "episode_num": 5000,
  "hyperparameters": {
    "actor_lr": 0.01,
    "critic_lr": 0.01,
    "gamma": 0.95,
    "tau": 0.01,
    "batch_size": 128,
    "buffer_capacity": 100000
  },
  "training_duration": "2h 34m 12s"
}
```

**Output Location:** [logs/training_log.json:1-50]()

### Visualization Pipeline

**File:** [MADDPG_Continous/plot/plot_rewards.py:1-200]()

```mermaid
graph LR
    TrainingData["Training Metrics<br/>Stored in runner"]
    
    Pickle["plot/data/<br/>plot_data_YYYYMMDD.pkl<br/>Serialized Tensors"]
    
    PlotScript["plot/plot_rewards.py<br/>Matplotlib Visualization"]
    
    Figures["Output Figures:<br/>- rewards_plot_ma.png<br/>- loss_plot.png<br/>- noise_decay.png"]
    
    TrainingData -->|"torch.save()"| Pickle
    Pickle -->|"torch.load()"| PlotScript
    PlotScript --> Figures
```

**Diagram: Visualization Data Flow**

**Metrics Tracked:**
- Episode rewards (per agent and total)
- Critic loss (TD error)
- Actor loss (policy gradient)
- Exploration noise std dev
- Episode length

**Sources:** [MADDPG_Continous/plot/plot_rewards.py:1-200](), [MADDPG_Continous/README.md:214-232]()

---

## Known Issues and Solutions

### PettingZoo Version Compatibility

**Issue:** The project requires PettingZoo 1.24.4 (now updated to 1.25.0), but PyPI only distributes 1.24.3.

**Solution:** Install from GitHub source:
```bash
pip install "pettingzoo[mpe] @ git+https://github.com/Farama-Foundation/PettingZoo.git"
# Or use the provided script:
python utils/setupPettingzoo.py
```

### Windows Rendering Issues

**Issue:** Environment rendering causes unresponsiveness on Windows due to Pygame event loop blocking.

**Solution:** Modify PettingZoo's `simple_env.py` to add non-blocking event handling or use Linux/macOS for rendering.

**Detailed Workarounds:** See [MADDPG_Continous/KNOWN_ISSUES.md:1-100]()

**Sources:** [MADDPG_Continous/README.md:235-244](), [MADDPG_Continous/KNOWN_ISSUES.md:1-100]()

---

## Comparison with Alternative Paradigms

MADDPG's CTDE approach sits between two extremes in multi-agent learning:

| Paradigm | Training | Execution | Scalability | Coordination | Implementation |
|----------|----------|-----------|-------------|--------------|----------------|
| **Independent RL** | Decentralized | Decentralized | Excellent | Poor | [agents/Independent/readme.md:1-28]() |
| **MADDPG (CTDE)** | Centralized | Decentralized | Good | Good | [agents/maddpg/readme.md:1-80]() |
| **Centralized RL** | Centralized | Centralized | Poor | Excellent | [agents/Centralized/readme.md:1-30]() |

**Independent RL Issues:**
- Each agent treats others as part of the environment
- Non-stationary environment from each agent's perspective
- Difficult to learn cooperative behaviors

**Centralized RL Issues:**
- Joint action space grows exponentially with agent count
- Requires global communication during execution
- Single point of failure

**MADDPG Advantages:**
- Stable training through centralized critics
- Practical deployment with decentralized actors
- Scales reasonably to moderate agent counts (3-10)

**Sources:** [MADDPG_Continous/agents/Independent/readme.md:1-28](), [MADDPG_Continous/agents/Centralized/readme.md:1-30](), [MADDPG_Continous/agents/maddpg/readme.md:1-80]()

---

# Page: MATD3 (Multi-Agent TD3)

# MATD3 (Multi-Agent TD3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/envs/replace_simple_env.py](MATD3_Continous/envs/replace_simple_env.py)
- [MATD3_Continous/envs/replace_simple_tag.py](MATD3_Continous/envs/replace_simple_tag.py)
- [MATD3_Continous/main/main_evaluate.py](MATD3_Continous/main/main_evaluate.py)
- [MATD3_Continous/main/main_evaluate_save_render2gif.py](MATD3_Continous/main/main_evaluate_save_render2gif.py)
- [MATD3_Continous/main/main_parameters.py](MATD3_Continous/main/main_parameters.py)
- [MATD3_Continous/main/main_train.py](MATD3_Continous/main/main_train.py)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_target_actor_td3.pth)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page documents the MATD3 implementation located in `MATD3_Continous/`. It covers the twin delayed critic architecture, delayed policy updates, target policy smoothing, the training and evaluation scripts, GIF rendering, and pretrained model checkpoints. For an overview of all four MARL algorithms and the CTDE design philosophy shared across them, see [2](#2). For how MADDPG differs algorithmically, see [2.1](#2.1). For the PettingZoo MPE environments used here, see [5.2](#5.2).

---

## Algorithm Overview

MATD3 is a multi-agent extension of TD3 (Twin Delayed Deep Deterministic Policy Gradient), itself an improvement over DDPG. It uses the Centralized Training with Decentralized Execution (CTDE) paradigm: critics observe all agents' states and actions during training, while each actor conditions only on its own local observation at execution time.

### Key Improvements Over MADDPG

| Feature | MADDPG | MATD3 |
|---|---|---|
| Critic networks per agent | 1 | 2 (twin critics) |
| Policy update frequency | Every step | Delayed (every N critic updates) |
| Target action noise | None | Clipped Gaussian noise |
| Overestimation bias | Prone to | Mitigated by taking min of twin critics |
| Exploration noise schedule | Fixed | Adaptive based on training progress |

The twin critic design addresses Q-value overestimation: the target value is computed as the minimum of the two critics' outputs, which prevents the policy from exploiting spuriously high Q-values.

Sources: `MATD3_Continous/readme_en.md`, `MATD3_Continous/readme.md`

---

## Module Structure

**Module layout and code entity mapping**

```mermaid
graph TD
  subgraph "MATD3_Continous/"
    main_train["main/main_train.py"]
    main_eval["main/main_evaluate.py"]
    main_gif["main/main_evaluate_save_render2gif.py"]
    main_params["main/main_parameters.py"]

    subgraph "agents/"
      MATD3_agent["MATD3_agent.py\n(class MATD3)"]
      TD3_agent["TD3_agent.py\n(class TD3)"]
      MATD3_runner["MATD3_runner.py\n(class RUNNER)"]
      buffer["buffer.py\n(replay buffer)"]
      actor_net["NN_actor_td3.py\n(actor MLP)"]
      critic_net["NN_critic_td3.py\n(twin critic MLP)"]
    end

    subgraph "envs/"
      simple_tag_env["simple_tag_env.py"]
      custom_dynamics["custom_agents_dynamics.py"]
    end

    subgraph "utils/"
      logger["logger.py\n(class TrainingLogger)"]
      req["pip-requirements.txt"]
    end

    subgraph "models/matd3_models/"
      checkpoints["{timestamp}/\n*_actor_td3.pth\n*_critic_td3.pth\n*_target_actor_td3.pth\n*_target_critic_td3.pth"]
    end

    subgraph "plot/"
      matd3_data["matd3_data/\nrewards_{timestamp}.csv"]
      plot_rewards["plot_rewards.py"]
    end
  end

  main_train --> MATD3_agent
  main_train --> MATD3_runner
  main_train --> main_params
  main_train --> logger
  main_eval --> MATD3_agent
  main_eval --> MATD3_runner
  main_gif --> MATD3_runner
  MATD3_agent --> TD3_agent
  MATD3_agent --> buffer
  TD3_agent --> actor_net
  TD3_agent --> critic_net
  MATD3_runner --> simple_tag_env
  simple_tag_env --> custom_dynamics
  MATD3_agent --> checkpoints
```

Sources: `MATD3_Continous/readme.md`, `MATD3_Continous/main/main_train.py`, `MATD3_Continous/main/main_evaluate.py`

---

## Core Components

### `MATD3` (Multi-Agent Controller)

Located at `MATD3_Continous/agents/MATD3_agent.py`. This is the top-level multi-agent controller. It holds one `TD3` agent per environment agent and exposes:

- Instantiation: takes `dim_info`, `buffer_capacity`, `batch_size`, `actor_lr`, `critic_lr`, `action_bound`, `tau`, checkpoint directory, and optional timestamp.
- `select_action(obs)` — dispatches observation to each sub-agent's actor for decentralized execution.
- `learn()` — coordinates centralized training: samples from the shared replay buffer and updates each sub-agent.
- `save_model(timestamp=True)` — serializes all actor, critic, and target network weights to the checkpoint directory.
- `load_model()` — restores weights from a timestamped checkpoint directory.

### `TD3` (Per-Agent TD3 Implementation)

Located at `MATD3_Continous/agents/TD3_agent.py`. One `TD3` instance per agent. Contains:

- One actor network (from `NN_actor_td3.py`)
- Two critic networks and two target critic networks (from `NN_critic_td3.py`)
- One target actor network
- Implements the twin-critic Bellman update and delayed actor update logic.

### `RUNNER`

Located at `MATD3_Continous/agents/MATD3_runner.py`. Manages the environment interaction loop. Operates in two modes passed at construction time:

- `mode='train'` — runs episodes, collects transitions into the replay buffer, calls `agent.learn()` at intervals defined by `learn_interval`.
- `mode='evaluate'` — runs episodes without exploration noise, accumulates rewards per agent per episode, writes results to CSV.

### Replay Buffer

Located at `MATD3_Continous/agents/buffer.py`. A flat circular buffer shared across all agents. Stores `(obs, action, reward, next_obs, done)` tuples and returns batches by random sampling.

### `TrainingLogger`

Located at `MATD3_Continous/utils/logger.py`. Called in `main_train.py` after training completes to persist hyperparameters, device info, start/end timestamps, and training duration.

Sources: `MATD3_Continous/main/main_train.py`, `MATD3_Continous/main/main_evaluate.py`, `MATD3_Continous/readme_en.md`

---

## Neural Network Architectures

### Actor Network (`NN_actor_td3.py`)

A three-layer MLP. The key layers from the serialized state dicts (confirmed by the `.pth` files) are:

| Layer key | Description |
|---|---|
| `net.0.weight` | Input → hidden (64) |
| `net.2.weight` | Hidden → hidden (64) |
| `net.4.weight` | Hidden → action dim |

Output is passed through `tanh` and scaled by `action_bound`.

### Twin Critic Network (`NN_critic_td3.py`)

Each critic instance contains two independent Q-networks (`net1` and `net2`). Both share the same layer structure:

| Layer key | Description |
|---|---|
| `net1.0.weight` | (obs + all actions) → hidden (64) |
| `net1.2.weight` | Hidden → hidden (64) |
| `net1.4.weight` | Hidden → Q-value (scalar) |
| `net2.0.weight` | (obs + all actions) → hidden (64) |
| `net2.2.weight` | Hidden → hidden (64) |
| `net2.4.weight` | Hidden → Q-value (scalar) |

The centralized critic input concatenates all agents' observations and all agents' actions — consistent with CTDE. The TD3 target uses `min(Q1, Q2)` to compute the Bellman target.

**Twin critic architecture**

```mermaid
graph LR
  subgraph "Critic input (centralized)"
    all_obs["all agents observations"]
    all_acts["all agents actions"]
  end

  concat["concat"]
  all_obs --> concat
  all_acts --> concat

  subgraph "net1 (Q-network 1)"
    n1l0["net1.0 Linear + ReLU"]
    n1l2["net1.2 Linear + ReLU"]
    n1l4["net1.4 Linear"]
    n1l0 --> n1l2 --> n1l4
  end

  subgraph "net2 (Q-network 2)"
    n2l0["net2.0 Linear + ReLU"]
    n2l2["net2.2 Linear + ReLU"]
    n2l4["net2.4 Linear"]
    n2l0 --> n2l2 --> n2l4
  end

  concat --> n1l0
  concat --> n2l0

  min_op["min(Q1, Q2) for target"]
  n1l4 --> min_op
  n2l4 --> min_op
```

Sources: `MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth`, `MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth`

---

## Training Pipeline

**Training data flow**

```mermaid
sequenceDiagram
  participant main as "main_train.py"
  participant params as "main_parameters()"
  participant env as "get_env() / simple_tag_v3"
  participant agent as "MATD3"
  participant runner as "RUNNER (mode=train)"
  participant logger as "TrainingLogger"

  main->>params: parse args
  main->>env: create env, extract dim_info, action_bound
  main->>agent: MATD3(dim_info, ..., chkpt_dir)
  main->>runner: RUNNER(agent, env, args, device, mode=train)
  main->>runner: runner.train()
  loop "each episode"
    runner->>env: env.reset()
    loop "each step"
      runner->>agent: agent.select_action(obs)
      runner->>env: env.step(action)
      runner->>agent: store transition in buffer
      runner->>agent: agent.learn() every learn_interval steps
    end
  end
  runner-->>main: training complete
  main->>logger: logger.save_training_log(...)
  main->>agent: agent.save_model(timestamp=True)
```

Key training parameters configured through `main_parameters()` in `MATD3_Continous/main/main_parameters.py`:

| Parameter | Default | Description |
|---|---|---|
| `env_name` | `simple_tag_v3` | PettingZoo environment |
| `episode_num` | `1500` | Total training episodes |
| `episode_length` | `100` | Max steps per episode |
| `learn_interval` | `10` | Steps between learning updates |
| `random_steps` | `200` | Initial random exploration steps |
| `tau` | `0.01` | Soft target update coefficient |
| `gamma` | `0.99` | Discount factor |
| `buffer_capacity` | `1,000,000` | Replay buffer size |
| `batch_size` | `128` | Training batch size |
| `actor_lr` | `0.00001` | Actor network learning rate |
| `critic_lr` | `0.0001` | Critic network learning rate |
| `seed` | `None` | Random seed (`None` = random) |

The `setup_seed()` function in `MATD3_Continous/main/main_parameters.py` sets seeds for `torch`, `numpy`, and `random` when a fixed seed is provided, and enables `torch.backends.cudnn.deterministic`.

The `get_env()` helper function in both training and evaluation scripts creates the PettingZoo parallel environment and populates two dictionaries:
- `dim_info`: maps each `agent_id` to `[obs_dim, act_dim]`
- `action_bound`: maps each `agent_id` to `[action_low, action_high]`

Sources: `MATD3_Continous/main/main_train.py`, `MATD3_Continous/main/main_parameters.py`

---

## Evaluation

### Standard Evaluation

Run with:
```
cd MATD3_Continous/main
python main_evaluate.py
```

The script at `MATD3_Continous/main/main_evaluate.py`:
1. Loads parameters via `main_parameters()`.
2. Sets `args.render_mode = "human"` to enable live rendering.
3. Instantiates `MATD3` and calls `agent.load_model()` to restore from a specified timestamp.
4. Creates a `RUNNER` in `mode='evaluate'` and calls `runner.evaluate()`.

The timestamp to load is set by the `load_timestamp` variable [MATD3_Continous/main/main_evaluate.py:58-59]().

### GIF Rendering

Run with:
```
cd MATD3_Continous/main
python main_evaluate_save_render2gif.py
```

`MATD3_Continous/main/main_evaluate_save_render2gif.py` defines `RecordingRunner`, a subclass of `RUNNER` that overrides `evaluate()` to:
1. Set `render_mode = "rgb_array"`.
2. Call `env.render()` after each step to capture a frame.
3. Accumulate frames in a list.
4. After all episodes complete, call `imageio.mimsave()` to write the animated GIF to `MATD3_Continous/plot/{env_name}_matd3_demo.gif`.

```mermaid
flowchart LR
  subgraph "RecordingRunner.evaluate()"
    reset["env.reset()"]
    act["agent.select_action(obs)"]
    step["env.step(action)"]
    render["env.render() -> frame"]
    append["frames.append(frame)"]
    check{"env.agents empty?"}
    save["imageio.mimsave(gif_path, frames, fps=10)"]
  end

  reset --> act --> step --> render --> append --> check
  check -- "No" --> act
  check -- "Yes" --> save
```

Sources: `MATD3_Continous/main/main_evaluate.py`, `MATD3_Continous/main/main_evaluate_save_render2gif.py`

---

## Model Checkpoints

Models are saved to `MATD3_Continous/models/matd3_models/{timestamp}/` where `timestamp` has the format `YYYY-MM-DD_HH-MM`.

Each agent produces four `.pth` files:

| File pattern | Contents |
|---|---|
| `{agent_id}_actor_td3.pth` | Actor network weights (`net.0`, `net.2`, `net.4`) |
| `{agent_id}_critic_td3.pth` | Twin critic weights (`net1.*`, `net2.*`) |
| `{agent_id}_target_actor_td3.pth` | Target actor weights |
| `{agent_id}_target_critic_td3.pth` | Target twin critic weights |

For the default `simple_tag_v3` scenario with 3 adversaries and 1 good agent, this produces 16 `.pth` files total (4 files × 4 agents).

The pretrained checkpoint included in the repository is timestamped `2025-09-21_19-46` and contains weights for `adversary_0`, `adversary_1`, `adversary_2`, and the good agent.

**Checkpoint directory structure**

```mermaid
graph TD
  subgraph "models/matd3_models/2025-09-21_19-46/"
    a0a["adversary_0_actor_td3.pth"]
    a0c["adversary_0_critic_td3.pth"]
    a0ta["adversary_0_target_actor_td3.pth"]
    a0tc["adversary_0_target_critic_td3.pth"]
    a1a["adversary_1_actor_td3.pth"]
    a1c["adversary_1_critic_td3.pth"]
    a1ta["adversary_1_target_actor_td3.pth"]
    a1tc["adversary_1_target_critic_td3.pth"]
    a2a["adversary_2_actor_td3.pth"]
    a2c["adversary_2_critic_td3.pth"]
    a2ta["adversary_2_target_actor_td3.pth"]
    a2tc["adversary_2_target_critic_td3.pth"]
    g0a["agent_0_actor_td3.pth"]
    g0c["agent_0_critic_td3.pth"]
    g0ta["agent_0_target_actor_td3.pth"]
    g0tc["agent_0_target_critic_td3.pth"]
  end
```

To use a specific checkpoint, set `load_timestamp` in `main_evaluate.py` to the corresponding directory name. Setting it to `''` causes `model_timestamp` to resolve to `None`.

Sources: `MATD3_Continous/main/main_evaluate.py:58-59]()`, `MATD3_Continous/models/matd3_models/2025-09-21_19-46/`

---

## Reward Tracking and Visualization

During training, the `RUNNER` writes per-episode rewards to a CSV file at:

```
MATD3_Continous/plot/matd3_data/rewards_{timestamp}.csv
```

To plot the learning curve after training completes:

```
python plot/plot_rewards.py
```

Sources: `MATD3_Continous/readme.md`, `MATD3_Continous/readme_en.md`

---

## Environment Configuration

The module supports four environment choices in `main_parameters.py`:

| `env_name` | Description |
|---|---|
| `simple_tag_v3` | Standard PettingZoo predator-prey (default) |
| `simple_tag_env` | Modified version with custom reward and dynamics |
| `simple_adversary_v3` | Standard PettingZoo adversary scenario |
| `simple_spread_v3` | Cooperative navigation |

The primary test environment is `simple_tag_v3` with 3 adversaries, 1 good agent, and 0 obstacles. The custom `simple_tag_env` in `MATD3_Continous/envs/simple_tag_env.py` extends PettingZoo with a modified reward function and custom agent dynamics defined in `MATD3_Continous/envs/custom_agents_dynamics.py`. The official PettingZoo reward function is noted to be insufficient for training effective cooperative pursuit behavior.

For more detail on the MPE environments, see [5.2](#5.2).

Sources: `MATD3_Continous/main/main_parameters.py`, `MATD3_Continous/readme_en.md`

---

## Quick Start Summary

| Task | Command |
|---|---|
| Train from scratch | `cd MATD3_Continous/main && python main_train.py` |
| Evaluate with live rendering | `cd MATD3_Continous/main && python main_evaluate.py` |
| Record evaluation to GIF | `cd MATD3_Continous/main && python main_evaluate_save_render2gif.py` |
| Plot reward curve | `python MATD3_Continous/plot/plot_rewards.py` |

Environment setup uses the same conda and pip workflow as `MADDPG_Continous`. Dependency files are in `MATD3_Continous/utils/`. For installation details, see [1.2](#1.2).

Sources: `MATD3_Continous/readme_en.md`, `MATD3_Continous/readme.md`

---

# Page: HAPPO (Heterogeneous-Agent PPO)

# HAPPO (Heterogeneous-Agent PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md](HAPPO-MAPPO_Continous_Heterogeneous/Readme.md)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MADDPG_Continous/main_evaluate.py](MADDPG_Continous/main_evaluate.py)
- [MADDPG_Continous/main_parameters.py](MADDPG_Continous/main_parameters.py)
- [MADDPG_Continous/main_train.py](MADDPG_Continous/main_train.py)
- [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py](MAPPO_Continous_Homogeneous/MAPPO_evaluate.py)
- [MAPPO_Continous_Homogeneous/Readme.md](MAPPO_Continous_Homogeneous/Readme.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



HAPPO (Heterogeneous-Agent Proximal Policy Optimization) is a multi-agent reinforcement learning algorithm designed for environments with heterogeneous agents—agents that may have different observation space dimensions, capabilities, or roles. Unlike standard MAPPO which assumes homogeneous agents, HAPPO maintains separate Actor and Critic networks for each agent and employs a protection factor mechanism to stabilize sequential policy updates.

**Scope**: This page covers the HAPPO implementation located in [HAPPO-MAPPO_Continous_Heterogeneous/](), including its architecture, training procedures, and heterogeneous agent support. For the homogeneous agent variant, see [MAPPO](#2.4). For comparison with actor-critic algorithms like MADDPG and MATD3, see [Multi-Agent Learning Paradigms](#2.5).

---

## Algorithm Overview

HAPPO extends PPO to multi-agent settings with three key innovations:

1. **Heterogeneous Agent Support**: Each agent maintains its own Actor network adapted to its specific observation dimension, while all Critic networks accept a shared global state
2. **Sequential Updates with Protection Factor**: Agents are updated in random order, with a protection factor preventing earlier updates from being degraded by later ones
3. **Centralized Training, Decentralized Execution (CTDE)**: Critic networks use global state during training, but Actors only require local observations during execution

The algorithm is implemented primarily in [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py]() and orchestrated by [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py]().

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:1-46](), [README.md:136-155]()

---

## Core Architecture

### System Components

```mermaid
graph TB
    subgraph "HAPPO System Architecture"
        Runner["Runner_MAPPO_MPE<br/>(HAPPO_main.py)"]
        HAPPO["HAPPO_MPE<br/>(HAPPO.py)"]
        
        subgraph "Per-Agent Networks"
            A0["Agent adversary_0<br/>Actor + Critic"]
            A1["Agent adversary_1<br/>Actor + Critic"]
            A2["Agent adversary_2<br/>Actor + Critic"]
            A3["Agent agent_0<br/>Actor + Critic"]
        end
        
        subgraph "Training Infrastructure"
            RB["ReplayBuffer<br/>(replay_buffer.py)"]
            Norm["Normalization<br/>(normalization.py)"]
        end
        
        subgraph "Environment"
            ENV["PettingZoo MPE<br/>simple_tag_v3"]
        end
    end
    
    Runner --> HAPPO
    Runner --> RB
    Runner --> Norm
    Runner --> ENV
    
    HAPPO --> A0
    HAPPO --> A1
    HAPPO --> A2
    HAPPO --> A3
    
    ENV -->|"obs_dict<br/>{agent_id: obs}"| Runner
    Runner -->|"actions_dict<br/>{agent_id: action}"| ENV
    
    A0 -.->|"obs_dim=12"| A0
    A1 -.->|"obs_dim=12"| A1
    A2 -.->|"obs_dim=12"| A2
    A3 -.->|"obs_dim=10"| A3
```

**Diagram: HAPPO System Architecture with Heterogeneous Agents**

The system demonstrates heterogeneity: adversary agents have 12-dimensional observations while the good agent (agent_0) has only 10 dimensions. Each agent maintains independent Actor-Critic pairs adapted to its observation space.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:27-95](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:174-224]()

---

## Heterogeneous Agent Implementation

### Agent Network Construction

HAPPO dynamically constructs heterogeneous agents through the `_build_hetero_if_needed()` method:

```mermaid
graph TD
    Start["HAPPO_MPE.__init__"]
    Check{"_hetero_built?"}
    GetDims["Get observation dimensions<br/>from env.get_obs_dims()"]
    BuildDimInfo["Build dim_info dict<br/>{agent_id: [obs_dim, act_dim]}"]
    CreateAgents["For each agent_id:<br/>Create Agent(obs_dim, action_dim)"]
    SetIndex["Set agent_index mapping"]
    Done["_hetero_built = True"]
    
    Start --> Check
    Check -->|"No"| GetDims
    Check -->|"Yes"| Return["Return"]
    GetDims --> BuildDimInfo
    BuildDimInfo --> CreateAgents
    CreateAgents --> SetIndex
    SetIndex --> Done
    
    CreateAgents -.->|"adversary_0: obs=12"| Actor0["Actor(12, 5)"]
    CreateAgents -.->|"adversary_1: obs=12"| Actor1["Actor(12, 5)"]
    CreateAgents -.->|"adversary_2: obs=12"| Actor2["Actor(12, 5)"]
    CreateAgents -.->|"agent_0: obs=10"| Actor3["Actor(10, 5)"]
```

**Diagram: Dynamic Heterogeneous Agent Construction**

The construction process occurs lazily when `choose_action()` or other methods are first called, ensuring that environment information is available. Each agent's `Actor` network is instantiated with its specific observation dimension, while all share the same action dimension.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:225-264](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:98-108]()

### Observation Handling

HAPPO employs a dual-track observation system:

| Purpose | Method | Dimension Treatment |
|---------|--------|---------------------|
| **Replay Buffer Storage** | `_pad_obs_to_max_dim()` | Pads all observations to maximum dimension (12) with zeros |
| **Actor Network Input** | Individual extraction | Preserves original observation dimensions (12 or 10) |
| **Critic Network Input** | `_get_global_state()` | Concatenates all observations preserving original dimensions (46 total) |

**Buffer Storage Example** (simple_tag_v3):
```
Original observations:
  adversary_0: [12 dims]
  adversary_1: [12 dims]  
  adversary_2: [12 dims]
  agent_0:     [10 dims]

Padded for storage:
  buffer['obs_n']: shape (B, T, 4, 12)
  All agents stored with 12 dimensions, agent_0 zero-padded

Global state (Critic input):
  concatenate([12, 12, 12, 10]) = 46 dimensions
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:121-161]()

---

## Network Architectures

### Actor Network

The `Actor` class in [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:28-59]() implements a continuous action policy:

```mermaid
graph LR
    Input["obs<br/>(agent-specific dim)"]
    L1["Linear(obs_dim, 128)<br/>+ ReLU"]
    L2["Linear(128, 128)<br/>+ ReLU"]
    Mean["Linear(128, action_dim)<br/>+ Tanh"]
    LogStd["Learnable Parameter<br/>log_std"]
    
    Dist["Normal(mean, std)"]
    Sample["Tanh Action Sampling"]
    Output["action + log_prob"]
    
    Input --> L1
    L1 --> L2
    L2 --> Mean
    Mean --> Dist
    LogStd --> Dist
    Dist --> Sample
    Sample --> Output
```

**Diagram: Actor Network Architecture for Continuous Actions**

The Actor outputs a Gaussian distribution over continuous actions. The `tanh_action_sample()` function [HAPPO.py:167-172]() transforms raw samples through tanh to bound actions to [-1, 1], adjusting log probabilities accordingly.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:28-59](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:167-172]()

### Critic Network

The `Critic` class [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:87-133]() estimates state values using global information:

```mermaid
graph LR
    GlobalState["Global State<br/>Sum of all obs_dims<br/>(e.g., 46 for simple_tag_v3)"]
    L1["Linear(global_obs_dim, 128)<br/>+ ReLU"]
    L2["Linear(128, 128)<br/>+ ReLU"]
    L3["Linear(128, 1)"]
    Value["State Value Estimate"]
    
    GlobalState --> L1
    L1 --> L2
    L2 --> L3
    L3 --> Value
```

**Diagram: Critic Network Architecture**

Key implementation detail: The Critic's input dimension is computed from `dim_info` at initialization:
```python
self.agent_obs_dims = [val[0] for val in dim_info.values()]
global_obs_dim = sum(self.agent_obs_dims)
```

Each agent has its own Critic, but all Critic networks receive the same global state during training.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:87-133]()

---

## Protection Factor Mechanism

HAPPO's defining feature is the **protection factor**, which prevents policy collapse when agents are updated sequentially. This mechanism is implemented in the `train()` method [HAPPO.py:316-415]().

### Protection Factor Algorithm

```mermaid
graph TD
    Init["Initialize factor = 1.0<br/>for all timesteps"]
    Shuffle["Shuffle agent order<br/>randomly"]
    
    LoopStart["For each agent in<br/>shuffled order"]
    Record["Record old log_prob<br/>log_π_old(a|s)"]
    Update["Update agent's<br/>Actor + Critic"]
    NewLogProb["Compute new log_prob<br/>log_π_new(a|s)"]
    UpdateFactor["factor *= exp(log_π_new - log_π_old)"]
    NextAgent["Next agent"]
    
    Shuffle --> LoopStart
    LoopStart --> Record
    Record --> Update
    Update --> NewLogProb
    NewLogProb --> UpdateFactor
    UpdateFactor --> NextAgent
    NextAgent --> LoopStart
    
    UpdateFactor -.->|"Applied to<br/>advantage"| PPOLoss["PPO Loss<br/>ratio * adv * factor"]
```

**Diagram: Protection Factor Update Flow**

The protection factor accumulates the policy changes from previously updated agents:

$$\text{factor}_i = \prod_{j=1}^{i-1} \exp(\log \pi_j^{\text{new}}(a_j) - \log \pi_j^{\text{old}}(a_j))$$

This factor modifies the advantage for agent $i$, ensuring that its update accounts for the policy shifts of agents $1, \ldots, i-1$.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-415](), [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:293-319]()

### HAPPO vs MAPPO Update Comparison

| Feature | MAPPO | HAPPO |
|---------|-------|-------|
| **Update Order** | All agents simultaneously | Random sequential order |
| **Advantage Calculation** | Standard GAE | GAE × protection factor |
| **Policy Stability** | May suffer from joint update conflicts | Protected by sequential factor |
| **Heterogeneous Support** | Limited | Native |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:293-301]()

---

## Training Pipeline

### Episode Execution Flow

```mermaid
sequenceDiagram
    participant Runner as Runner_MAPPO_MPE
    participant HAPPO as HAPPO_MPE
    participant Agent as Agent (Actor/Critic)
    participant Env as PettingZoo MPE
    participant Buffer as ReplayBuffer
    
    Runner->>Env: reset()
    Env-->>Runner: obs_dict
    
    loop Episode Steps
        Runner->>Runner: _pad_obs_to_max_dim(obs_dict)
        Runner->>Runner: _get_global_state(obs_dict)
        Runner->>HAPPO: choose_action(obs_dict)
        
        loop For each agent
            HAPPO->>Agent: actor.forward(obs)
            Agent-->>HAPPO: mean, std
            HAPPO->>HAPPO: sample from Normal(mean, std)
        end
        
        HAPPO-->>Runner: actions_dict
        Runner->>HAPPO: get_value(global_state)
        
        loop For each agent
            HAPPO->>Agent: critic.forward(global_state)
            Agent-->>HAPPO: value
        end
        
        HAPPO-->>Runner: v_n
        Runner->>Buffer: store_transition()
        Runner->>Env: step(actions_dict)
        Env-->>Runner: next_obs, rewards, done
    end
    
    Runner->>Buffer: store_last_value()
    Runner->>HAPPO: train(replay_buffer)
```

**Diagram: HAPPO Training Episode Flow**

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:194-270]()

### Training Update Procedure

The `train()` method [HAPPO.py:316-415]() implements the HAPPO update:

1. **GAE Computation**: Calculate Generalized Advantage Estimation
   ```python
   deltas = r_n + gamma * V(s_{t+1}) - V(s_t)
   GAE = sum_{t'=t}^T (gamma * lambda)^(t'-t) * delta_{t'}
   ```

2. **Random Agent Ordering**: Shuffle agents to prevent update bias
   ```python
   shuffled_agents = np.random.permutation(self.all_agents)
   ```

3. **Sequential Agent Updates**: For each agent in shuffled order:
   - Extract agent-specific observations from padded buffer
   - Compute old policy log probabilities
   - Perform K epochs of mini-batch updates
   - Apply PPO clipping with protection factor
   - Update Critic using value targets

4. **Protection Factor Evolution**: Accumulate policy change after each agent update

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-415]()

---

## Model Persistence

### Structured Model Format

HAPPO uses a **structured single-file format** to save all agent models atomically:

```python
{
    'format': 'hetero_per_agent_actor_v2',
    'agents': ['adversary_0', 'adversary_1', 'adversary_2', 'agent_0'],
    'actor_state_dict_by_agent': {
        'adversary_0': {<Actor_0 state_dict>},
        'adversary_1': {<Actor_1 state_dict>},
        'adversary_2': {<Actor_2 state_dict>},
        'agent_0':     {<Actor_3 state_dict>}
    }
}
```

This structure is saved by `save_model()` in [HAPPO.py:417-448]() and loaded by `load_hetero_model()` in [HAPPO_evaluate.py:115-184]().

### File Naming Convention

```
HAPPO_actor_env_{env_name}_number_{n}_seed_{seed}_step_{steps}k.pth

Example:
HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_410k.pth
```

**Model Directory Structure**:
```
models/
└── {timestamp}/                    # e.g., "2025-09-24_20-12"
    ├── HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_10k.pth
    ├── HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_20k.pth
    └── ...
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:97-133](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:417-448](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:115-184]()

### Model Loading with Format Detection

The evaluation script automatically detects model format:

```mermaid
graph TD
    Load["Load .pth file"]
    Check{"Contains<br/>actor_state_dict_by_agent?"}
    Hetero["Heterogeneous Format"]
    Legacy["Legacy Shared Format"]
    
    LoadHetero["For each agent_id:<br/>Load individual state_dict"]
    CopyShared["Copy shared state_dict<br/>to all agents"]
    
    Done["Model Loading Complete"]
    
    Load --> Check
    Check -->|"Yes"| Hetero
    Check -->|"No"| Legacy
    
    Hetero --> LoadHetero
    Legacy --> CopyShared
    
    LoadHetero --> Done
    CopyShared --> Done
```

**Diagram: Model Loading with Format Detection**

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:140-178]()

---

## Key Components Reference

### HAPPO_MPE Class

Primary class implementing the HAPPO algorithm [HAPPO.py:174-448]():

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__()` | Initialize HAPPO with hyperparameters | `args` containing all configuration |
| `_build_hetero_if_needed()` | Lazily construct heterogeneous agents | Uses `self.env.get_obs_dims()` |
| `choose_action()` | Select actions for all agents | `obs_dict`, `evaluate` flag |
| `get_value()` | Compute state values | `s` (global state) |
| `train()` | Perform HAPPO training update | `replay_buffer`, `total_steps` |
| `save_model()` | Save agent models | `env_name`, `number`, `seed`, `total_steps`, `timestamp` |

### Agent Class

Wrapper for individual agent's networks [HAPPO.py:135-160]():

```python
class Agent:
    def __init__(self, obs_dim, action_dim, dim_info, 
                 actor_lr, critic_lr, is_continue, device, trick):
        self.actor = Actor(obs_dim, action_dim, trick=trick)
        self.critic = Critic(dim_info, trick=trick)
        self.actor_optimizer = Adam(self.actor.parameters(), lr=actor_lr)
        self.critic_optimizer = Adam(self.critic.parameters(), lr=critic_lr)
```

Each `Agent` maintains:
- **Actor**: Policy network (observation → action distribution)
- **Critic**: Value network (global state → value estimate)
- **Optimizers**: Separate Adam optimizers for actor and critic

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:135-160]()

### Runner_MAPPO_MPE Class

Orchestrates training [HAPPO_main.py:44-286]():

| Method | Purpose |
|--------|---------|
| `__init__()` | Setup environment, HAPPO agent, replay buffer |
| `run()` | Main training loop |
| `run_episode_mpe()` | Execute one episode, collect data |
| `evaluate_policy()` | Evaluate current policy and save model |
| `save_rewards_to_csv()` | Save training metrics to CSV |
| `_pad_obs_to_max_dim()` | Pad observations for buffer storage |
| `_get_global_state()` | Concatenate observations for Critic |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:44-286]()

### ReplayBuffer Class

Episode-based storage for batch training [replay_buffer.py:5-103]():

**Buffer Structure**:
```python
{
    'obs_n':       (batch_size, episode_limit, N, obs_dim),
    's':           (batch_size, episode_limit, state_dim),
    'v_n':         (batch_size, episode_limit+1, N),
    'a_n':         (batch_size, episode_limit, N, act_dim),
    'a_logprob_n': (batch_size, episode_limit, N),
    'r_n':         (batch_size, episode_limit, N),
    'done_n':      (batch_size, episode_limit, N)
}
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:5-103]()

---

## Hyperparameters and Tricks

HAPPO implements several PPO tricks configured in [HAPPO_main.py:289-319]():

| Hyperparameter | Default | Description |
|----------------|---------|-------------|
| `batch_size` | 32 | Number of episodes per batch |
| `mini_batch_size` | 8 | Mini-batch size for updates |
| `lr` | 5e-4 | Learning rate |
| `gamma` | 0.99 | Discount factor |
| `lamda` | 0.95 | GAE parameter |
| `epsilon` | 0.2 | PPO clipping parameter |
| `K_epochs` | 15 | Number of update epochs per batch |
| `entropy_coef` | 0.01 | Entropy regularization coefficient |

**PPO Tricks Enabled**:
- ✅ Advantage normalization (`use_adv_norm=True`)
- ✅ Reward normalization (`use_reward_norm=True`)
- ✅ Orthogonal initialization (`use_orthogonal_init=True`)
- ✅ Learning rate decay (`use_lr_decay=True`)
- ✅ Gradient clipping (`use_grad_clip=True`)
- ✅ Adam epsilon (`set_adam_eps=1e-5`)

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:289-319](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:213-223]()

---

## Usage Example

### Training

```bash
# Train HAPPO on simple_tag_v3 with default settings
python HAPPO_main.py \
    --env_name simple_tag_v3 \
    --max_train_steps 200000 \
    --batch_size 32 \
    --lr 5e-4 \
    --seed 23
```

Training produces:
- Models saved to `models/{timestamp}/`
- Training metrics saved to `data/happo_rewards_{env_name}_n{number}_s{seed}_{timestamp}.csv`

### Evaluation

```bash
# Evaluate trained model with visualization
python HAPPO_evaluate.py \
    --env_name simple_tag_v3 \
    --timestamp 2025-09-24_20-12 \
    --model_step 410 \
    --evaluate_episodes 5 \
    --render_mode human
```

The evaluator [HAPPO_evaluate.py:49-251]() loads the structured model file and runs evaluation episodes, printing:
```
Episode 1/5: 奖励 = -45.2134, 步数 = 50
Episode 2/5: 奖励 = -38.5421, 步数 = 48
...
===== 评估结果 =====
平均奖励: -42.15 ± 3.24
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:144-176](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:49-251]()

---

## Comparison with MAPPO

While both algorithms share the PPO foundation, key differences exist:

| Aspect | HAPPO | MAPPO (see [2.4](#2.4)) |
|--------|-------|----------|
| **Agent Architecture** | Independent Actor per agent with agent-specific obs_dim | Shared Actor for all agents |
| **Update Strategy** | Sequential with random order + protection factor | Simultaneous update |
| **Heterogeneity** | Native support for different observation dimensions | Requires same observation dimension |
| **Model Storage** | Structured dict with per-agent actors | Single shared actor model |
| **Implementation** | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py]() | [MAPPO_Continous_Homogeneous/MAPPO.py]() |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:293-301](), [README.md:136-155]()

---

# Page: MAPPO (Multi-Agent PPO)

# MAPPO (Multi-Agent PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MAPPO_Continous_Homogeneous/.gitignore](MAPPO_Continous_Homogeneous/.gitignore)
- [MAPPO_Continous_Homogeneous/MAPPO.py](MAPPO_Continous_Homogeneous/MAPPO.py)
- [MAPPO_Continous_Homogeneous/MAPPO_main.py](MAPPO_Continous_Homogeneous/MAPPO_main.py)
- [MAPPO_Continous_Homogeneous/data/plot_reward.py](MAPPO_Continous_Homogeneous/data/plot_reward.py)
- [MAPPO_Continous_Homogeneous/normalization.py](MAPPO_Continous_Homogeneous/normalization.py)
- [MAPPO_Continous_Homogeneous/replay_buffer.py](MAPPO_Continous_Homogeneous/replay_buffer.py)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



MAPPO (Multi-Agent Proximal Policy Optimization) is an on-policy multi-agent reinforcement learning algorithm designed for **homogeneous agents** in continuous action spaces. This implementation applies the PPO algorithm with Centralized Training, Decentralized Execution (CTDE) to cooperative multi-agent scenarios where all agents share identical observation and action space dimensions.

For heterogeneous agents with different observation dimensions, see [HAPPO (2.3)](2.3). For off-policy actor-critic alternatives, see [MADDPG (2.1)](2.1) and [MATD3 (2.2)](2.2). For general training pipeline details, see [Training and Evaluation (3)](3).

**Scope**: This page covers the MAPPO algorithm implementation located in [MAPPO_Continous_Homogeneous/](), including continuous action space handling, shared network architectures, PPO clipping mechanisms, and GAE (Generalized Advantage Estimation) for value function learning.

## Algorithm Overview

MAPPO extends single-agent PPO to multi-agent settings by using centralized critics during training while maintaining decentralized actor policies for execution. Unlike MADDPG and MATD3 which use deterministic policies and experience replay, MAPPO employs:

- **On-policy learning**: No experience replay; samples are collected and used once
- **Stochastic policies**: Actions sampled from Gaussian distributions (continuous) or categorical distributions (discrete)
- **PPO clipping objective**: Prevents large policy updates through ratio clipping
- **Shared network parameters**: All homogeneous agents share the same actor and critic networks

### MAPPO vs MADDPG/MATD3

| Feature | MAPPO | MADDPG/MATD3 |
|---------|-------|--------------|
| Policy Type | Stochastic (Gaussian) | Deterministic |
| Learning Mode | On-policy | Off-policy |
| Experience Storage | Batch episodes, single use | Replay buffer, reused samples |
| Action Space | Continuous (tanh-squashed) | Continuous (direct) |
| Critic Input | Global state + agent ID | All observations + all actions |
| Update Frequency | After collecting full batch | Every step (off-policy) |
| Stability Mechanism | PPO clipping + entropy regularization | Twin critics + target networks |

Sources: [README.md:145-152](), [MAPPO_Continous_Homogeneous/MAPPO.py:131-183]()

## System Architecture

```mermaid
graph TB
    subgraph "Training Entry Point"
        MAIN["MAPPO_main.py<br/>Runner_MAPPO_MPE"]
        EVAL["MAPPO_evaluate.py<br/>MAPPO_Evaluator"]
    end
    
    subgraph "Core Algorithm: MAPPO.py"
        AGENT["MAPPO_MPE<br/>Main Agent Controller"]
        ACTOR_MLP["Actor_MLP<br/>fc1→fc2→fc_mean + log_std<br/>Gaussian Policy"]
        CRITIC_MLP["Critic_MLP<br/>fc1→fc2→fc3<br/>State Value Estimator"]
        ACTOR_RNN["Actor_RNN<br/>fc1→GRUCell→fc2<br/>Sequential Policy"]
        CRITIC_RNN["Critic_RNN<br/>fc1→GRUCell→fc2<br/>Sequential Value"]
    end
    
    subgraph "Training Infrastructure"
        BUFFER["ReplayBuffer<br/>replay_buffer.py<br/>Episode Batches"]
        NORM["Normalization<br/>normalization.py<br/>RunningMeanStd"]
        REWARD_SCALE["RewardScaling<br/>normalization.py<br/>Std Normalization"]
    end
    
    subgraph "Environment Interface"
        ENV["PettingZoo MPE<br/>simple_spread_v3<br/>simple_tag_v3<br/>simple_adversary_v3"]
    end
    
    MAIN -->|"initialize"| AGENT
    MAIN -->|"create"| BUFFER
    MAIN -->|"optional"| NORM
    MAIN -->|"optional"| REWARD_SCALE
    
    AGENT -->|"use_rnn=False"| ACTOR_MLP
    AGENT -->|"use_rnn=False"| CRITIC_MLP
    AGENT -->|"use_rnn=True"| ACTOR_RNN
    AGENT -->|"use_rnn=True"| CRITIC_RNN
    
    MAIN -->|"run_episode_mpe()"| ENV
    ENV -->|"obs_dict, rewards_dict"| MAIN
    MAIN -->|"choose_action()"| AGENT
    AGENT -->|"forward()"| ACTOR_MLP
    AGENT -->|"get_value()"| CRITIC_MLP
    
    MAIN -->|"store_transition()"| BUFFER
    BUFFER -->|"get_training_data()"| AGENT
    AGENT -->|"train()"| ACTOR_MLP
    AGENT -->|"train()"| CRITIC_MLP
    
    EVAL -->|"load_model()"| AGENT
    EVAL -->|"evaluate"| ENV
```

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:46-125](), [MAPPO_Continous_Homogeneous/MAPPO.py:131-183]()

## Network Architectures

### Actor Network (Continuous Actions)

The actor network outputs a **mean and standard deviation** for a Gaussian distribution, from which continuous actions are sampled and then squashed through `tanh` to the range `[-1, 1]`.

**MLP Architecture** ([MAPPO.py:67-99]()):

```mermaid
graph LR
    INPUT["Actor Input<br/>(N, obs_dim)<br/>or + agent_id"]
    FC1["fc1: Linear<br/>(actor_input_dim → mlp_hidden_dim)<br/>+ Activation"]
    FC2["fc2: Linear<br/>(mlp_hidden_dim → mlp_hidden_dim)<br/>+ Activation"]
    FC_MEAN["fc_mean: Linear<br/>(mlp_hidden_dim → action_dim)<br/>Output: mean"]
    LOG_STD["log_std: Parameter<br/>(action_dim,)<br/>Initialized to -0.5"]
    OUTPUT["Gaussian Distribution<br/>Normal(mean, std)<br/>Sample & tanh-squash"]
    
    INPUT --> FC1
    FC1 --> FC2
    FC2 --> FC_MEAN
    FC2 -.-> LOG_STD
    FC_MEAN --> OUTPUT
    LOG_STD --> OUTPUT
```

**RNN Architecture** ([MAPPO.py:18-40]()):

```mermaid
graph LR
    INPUT["Actor Input<br/>(N, actor_input_dim)"]
    FC1["fc1: Linear<br/>+ Activation"]
    GRU["GRUCell<br/>Hidden State Tracking"]
    FC2["fc2: Linear<br/>Output: logits"]
    SOFTMAX["Softmax<br/>Discrete Probability"]
    
    INPUT --> FC1
    FC1 --> GRU
    GRU --> FC2
    FC2 --> SOFTMAX
```

**Key Implementation Details**:
- **Orthogonal Initialization**: Applied when `use_orthogonal_init=True` ([MAPPO.py:10-15]())
- **Log Std Clamping**: `log_std.clamp(-20, 2)` prevents numerical instability ([MAPPO.py:93]())
- **Tanh Squashing**: Raw actions are squashed to `[-1, 1]` with log probability correction ([MAPPO.py:123-129]())

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:67-99](), [MAPPO_Continous_Homogeneous/MAPPO.py:123-129]()

### Critic Network (Global State Value)

The critic estimates the value `V(s)` of the **global state** (concatenation of all agent observations), providing a centralized baseline for advantage estimation.

**MLP Architecture** ([MAPPO.py:102-121]()):

```mermaid
graph LR
    INPUT["Critic Input<br/>(N, state_dim)<br/>Global State Repeated N Times<br/>+ Optional agent_id"]
    FC1["fc1: Linear<br/>(critic_input_dim → mlp_hidden_dim)<br/>+ Activation"]
    FC2["fc2: Linear<br/>(mlp_hidden_dim → mlp_hidden_dim)<br/>+ Activation"]
    FC3["fc3: Linear<br/>(mlp_hidden_dim → 1)<br/>Value Scalar"]
    OUTPUT["Value Estimate<br/>(N, 1)"]
    
    INPUT --> FC1
    FC1 --> FC2
    FC2 --> FC3
    FC3 --> OUTPUT
```

**Input Construction**:
- Global state `s` is created by flattening all agent observations: `s = np.array(obs_n).flatten()` ([MAPPO_main.py:154]())
- State is repeated `N` times (once per agent) and optionally concatenated with one-hot agent IDs ([MAPPO.py:245-249]())

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:102-121](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:154]()

## Training Procedure

### Episode Collection and Batch Formation

MAPPO collects **complete episodes** in batches before training, unlike off-policy methods that train continuously.

```mermaid
graph TB
    START["Episode Start<br/>Reset Environment"]
    COLLECT["For Each Step:<br/>1. choose_action(obs_dict)<br/>2. env.step(actions_dict)<br/>3. store_transition()"]
    DONE{"Episode Done<br/>or Truncated?"}
    STORE_LAST["store_last_value()<br/>Bootstrap Value V(s_T)"]
    BATCH_CHECK{"Batch Full?<br/>episode_num == batch_size"}
    TRAIN["agent_n.train()<br/>Multi-Epoch PPO Updates"]
    RESET_BUFFER["replay_buffer.reset_buffer()"]
    CONTINUE["Continue Collection"]
    
    START --> COLLECT
    COLLECT --> DONE
    DONE -->|"No"| COLLECT
    DONE -->|"Yes"| STORE_LAST
    STORE_LAST --> BATCH_CHECK
    BATCH_CHECK -->|"Yes"| TRAIN
    TRAIN --> RESET_BUFFER
    RESET_BUFFER --> START
    BATCH_CHECK -->|"No"| CONTINUE
    CONTINUE --> START
```

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:127-215]()

### Continuous Action Sampling with Tanh Squashing

**Action Generation** ([MAPPO.py:207-214]()):

1. **Forward pass**: Actor outputs `mean` and `std` for Gaussian distribution
2. **Sample raw action**: `raw_action = dist.rsample()` (reparameterization trick)
3. **Squash**: `action = tanh(raw_action)` to constrain to `[-1, 1]`
4. **Log probability correction**:
   ```
   log_prob = dist.log_prob(raw_action).sum(-1)
   log_prob -= (2 * (log(2) - raw_action - softplus(-2 * raw_action))).sum(-1)
   ```

**During Training** ([MAPPO.py:302-314]()):
- Actions in buffer are already tanh-squashed
- Reverse squashing: `a_n_raw = atanh(clamp(batch['a_n'], -1+ε, 1-ε))`
- Recompute log probabilities with correction for policy gradient

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:123-129](), [MAPPO_Continous_Homogeneous/MAPPO.py:207-228](), [MAPPO_Continous_Homogeneous/MAPPO.py:302-314]()

### Generalized Advantage Estimation (GAE)

GAE balances bias-variance tradeoff in advantage estimation using temporal difference residuals.

**Computation** ([MAPPO.py:256-267]()):

```mermaid
graph LR
    DELTA["TD Residuals<br/>δ_t = r_t + γV(s_t+1) - V(s_t)"]
    GAE["GAE Accumulation<br/>A_t = Σ(γλ)^k δ_t+k"]
    NORM["Advantage Normalization<br/>A = (A - mean(A)) / std(A)"]
    TARGET["Value Target<br/>V_target = A + V(s_t)"]
    
    DELTA --> GAE
    GAE --> NORM
    NORM --> TARGET
```

**Algorithm**:
1. Compute TD residuals: `deltas = r_n + γ * v_n[:, 1:] * (1 - done_n) - v_n[:, :-1]`
2. Backward accumulation: `gae = deltas[:, t] + γ * λ * gae`
3. Normalize advantages: `adv = (adv - adv.mean()) / (adv.std() + 1e-5)` (Trick 1)
4. Compute value targets: `v_target = adv + v_n[:, :-1]`

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:256-267]()

### PPO Loss Functions

**Actor Loss (Policy Gradient with Clipping)** ([MAPPO.py:321-324]()):

```
ratio = exp(log π_new(a|s) - log π_old(a|s))
surr1 = ratio * advantage
surr2 = clip(ratio, 1-ε, 1+ε) * advantage
actor_loss = -min(surr1, surr2) - entropy_coef * entropy
```

**Critic Loss (Value Function Error)** ([MAPPO.py:326-332]()):

```
# Without value clipping:
critic_loss = (V_new(s) - V_target)²

# With value clipping:
V_clipped = V_old + clip(V_new - V_old, -ε, ε)
critic_loss = max((V_clipped - V_target)², (V_new - V_target)²)
```

**Mini-Batch Training** ([MAPPO.py:277-339]()):
- Batch size: Full episode batch (e.g., 32 episodes)
- Mini-batch size: Subset for gradient updates (e.g., 8 episodes)
- K epochs: Multiple passes through data (e.g., 15 epochs)
- Gradient clipping: `clip_grad_norm_(parameters, 10.0)` (Trick 7)

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:253-342]()

## PPO Tricks and Optimizations

MAPPO incorporates several implementation tricks from PPO literature:

| Trick | Implementation | Parameter | Location |
|-------|----------------|-----------|----------|
| **1. Advantage Normalization** | `(adv - adv.mean()) / adv.std()` | `use_adv_norm=True` | [MAPPO.py:266-267]() |
| **3. Reward Normalization** | Running mean/std tracker | `use_reward_norm=True` | [normalization.py:25-35]() |
| **4. Reward Scaling** | Divide by running std | `use_reward_scaling=False` | [normalization.py:38-52]() |
| **5. Policy Entropy** | `-entropy_coef * entropy` | `entropy_coef=0.01` | [MAPPO.py:324]() |
| **6. Learning Rate Decay** | Linear decay to 0 | `use_lr_decay=True` | [MAPPO.py:344-347]() |
| **7. Gradient Clipping** | `clip_grad_norm_(10.0)` | `use_grad_clip=True` | [MAPPO.py:337-338]() |
| **8. Orthogonal Init** | `nn.init.orthogonal_()` | `use_orthogonal_init=True` | [MAPPO.py:10-15]() |
| **9. Adam Epsilon** | Adam optimizer eps=1e-5 | `set_adam_eps=True` | [MAPPO.py:178-182]() |

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:253-342](), [MAPPO_Continous_Homogeneous/normalization.py:1-52]()

## Replay Buffer Structure

MAPPO uses an **episode buffer** that stores complete trajectories before training, unlike the circular replay buffer in MADDPG/MATD3.

**Buffer Schema** ([replay_buffer.py:33-55]()):

```python
buffer = {
    'obs_n':       (batch_size, episode_limit, N, obs_dim),      # Observations
    's':           (batch_size, episode_limit, state_dim),       # Global states
    'v_n':         (batch_size, episode_limit + 1, N),           # Value estimates
    'a_n':         (batch_size, episode_limit, N, act_dim),      # Continuous actions
    'a_logprob_n': (batch_size, episode_limit, N),               # Log probabilities
    'r_n':         (batch_size, episode_limit, N),               # Rewards
    'done_n':      (batch_size, episode_limit, N),               # Done flags
}
```

**Key Operations**:
- `store_transition()`: Store one timestep for all agents ([replay_buffer.py:58-83]())
- `store_last_value()`: Store bootstrap value `V(s_T)` after episode ends ([replay_buffer.py:85-91]())
- `get_training_data()`: Convert to torch tensors for training ([replay_buffer.py:93-102]())

Sources: [MAPPO_Continous_Homogeneous/replay_buffer.py:5-123]()

## Implementation Components

### Main Training Script

**Runner_MAPPO_MPE Class** ([MAPPO_main.py:46-233]()):

```mermaid
graph TB
    INIT["__init__()<br/>Create env, agent_n, replay_buffer<br/>Initialize normalization"]
    RUN["run()<br/>Main training loop<br/>Collect batch → Train → Evaluate"]
    RUN_EP["run_episode_mpe()<br/>Collect one episode<br/>Store transitions"]
    EVAL["evaluate_policy()<br/>Run without exploration<br/>Log rewards"]
    SAVE["save_rewards_to_csv()<br/>Export training metrics"]
    
    INIT --> RUN
    RUN --> RUN_EP
    RUN --> EVAL
    RUN_EP --> RUN
    RUN --> SAVE
```

**Key Methods**:
- `get_env()`: Create PettingZoo environment with specified scenario ([MAPPO_main.py:14-44]())
- `run_episode_mpe()`: Execute one episode, store in buffer ([MAPPO_main.py:127-215]())
- `evaluate_policy()`: Evaluate current policy without exploration ([MAPPO_main.py:113-125]())

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:46-234]()

### Evaluation

Evaluation is handled by calling `evaluate_policy()` inside `Runner_MAPPO_MPE` during training, or by loading a saved checkpoint and running `run_episode_mpe(evaluate=True)` with the `evaluate` flag set.

**Model Loading** ([MAPPO_Continous_Homogeneous/MAPPO.py:378-399]()):
- Path: `models/{timestamp}/MAPPO_actor_env_{env_name}_number_{number}_seed_{seed}_step_{step}k.pth`
- Only the actor is loaded for evaluation; the critic is not required for execution
- Example call: `agent.load_model("simple_spread_v3", 2, 23, 95, "2025-09-23_20-24")`

During evaluation (`evaluate=True`), `choose_action()` selects deterministic actions via `tanh(mean)` rather than sampling from the distribution ([MAPPO_Continous_Homogeneous/MAPPO.py:210-211]()).

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:378-399](), [MAPPO_Continous_Homogeneous/MAPPO.py:207-228]()

## Environment Integration

### PettingZoo Interface

**Supported Environments** ([MAPPO_main.py:14-44]()):
- `simple_adversary_v3`: Cooperative navigation with adversaries
- `simple_spread_v3`: Cooperative landmark coverage (configurable N agents)
- `simple_tag_v3`: Predator-prey pursuit task (3 predators, 1 prey)

**Environment Setup**:
```python
env = simple_spread_v3.parallel_env(
    max_cycles=episode_limit,
    N=number_of_agents,
    render_mode="human",  # or None for training
    continuous_actions=True
)
```

**Dictionary-Based API** ([MAPPO_main.py:129-170]()):
- Input: `obs_dict = {agent_id: observation_array}`
- Output: `actions_dict = {agent_id: action_array}`
- Rewards: `rewards_dict = {agent_id: reward_scalar}`
- Termination: `terminated_dict = {agent_id: done_bool}`

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:14-44](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:127-215]()

### Agent ID Handling

For homogeneous agents, the implementation handles the **agent ID one-hot encoding** optionally:

**With `add_agent_id=True`** ([MAPPO.py:164-167](), [MAPPO.py:196-204]()):
```
Actor input:  [obs] + [one_hot_id]
Critic input: [state] + [one_hot_id]

Example (N=3):
agent_0: [obs_0] + [1,0,0]
agent_1: [obs_1] + [0,1,0]
agent_2: [obs_2] + [0,0,1]
```

This allows the shared network to differentiate between agents despite identical network parameters.

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:161-167](), [MAPPO_Continous_Homogeneous/MAPPO.py:196-204]()

## Configuration Parameters

### Algorithm Hyperparameters

**Core PPO Parameters** ([MAPPO_main.py:237-263]()):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_train_steps` | 200,000 | Total training steps |
| `episode_limit` | 100 | Maximum steps per episode |
| `batch_size` | 32 | Number of episodes per batch |
| `mini_batch_size` | 8 | Mini-batch size for updates |
| `K_epochs` | 15 | PPO update epochs per batch |
| `lr` | 5e-4 | Learning rate |
| `gamma` | 0.99 | Discount factor |
| `lamda` | 0.95 | GAE lambda parameter |
| `epsilon` | 0.2 | PPO clipping parameter |
| `entropy_coef` | 0.01 | Entropy regularization coefficient |

**Network Architecture** ([MAPPO_main.py:244-245]()):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `mlp_hidden_dim` | 64 | Hidden layer size for MLP networks |
| `rnn_hidden_dim` | 64 | Hidden state size for RNN networks |
| `use_rnn` | False | Use GRU-based networks instead of MLP |
| `use_relu` | False | Use ReLU activation (False → Tanh) |

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:235-263]()

### Model Persistence

**Saving Format** ([MAPPO.py:363-376]()):
```
models/
└── {timestamp}/                               # e.g., "2025-09-23_20-24"
    └── MAPPO_actor_env_{env_name}_number_{N}_seed_{seed}_step_{step}k.pth
```

**Loading** ([MAPPO.py:378-399]()):
- Timestamp must be specified for evaluation
- Only actor loaded (critic unnecessary for execution)
- Example: `agent.load_model("simple_spread_v3", 2, 23, 95, "2025-09-23_20-24")`

Sources: [MAPPO_Continous_Homogeneous/MAPPO.py:363-399]()

## Usage Examples

### Training

```bash
# Configure parameters in MAPPO_main.py or via argparse
python MAPPO_main.py \
    --env_name simple_spread_v3 \
    --number 2 \
    --seed 23 \
    --max_train_steps 200000 \
    --batch_size 32 \
    --episode_limit 100
```

**Training outputs**:
- Models: `models/{timestamp}/MAPPO_actor_*.pth`
- Training data: `data/mappo_rewards_{env_name}_n{N}_s{seed}_{timestamp}.csv`

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:235-267]()

### Evaluation

To evaluate a trained model, load a checkpoint and run episodes with `evaluate=True`. The `evaluate_policy()` method in `Runner_MAPPO_MPE` handles this flow ([MAPPO_Continous_Homogeneous/MAPPO_main.py:113-125]()):

1. Call `agent_n.load_model(env_name, number, seed, step, timestamp)` to restore actor weights
2. Call `run_episode_mpe(evaluate=True)` — actions are deterministic (`tanh(mean)`)
3. Aggregate episode rewards across multiple evaluation runs

The training runner also invokes periodic evaluation automatically every `evaluate_freq` steps during training.

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:113-125](), [MAPPO_Continous_Homogeneous/MAPPO.py:378-399]()

### Visualization

```bash
# Plot training curves from CSV data
python data/plot_reward.py \
    --file data/mappo_rewards_simple_spread_v3_n2_s23_2025-09-23_03-19.csv \
    --save \
    --show
```

Output: `data/mappo_learning_curve_{env_name}_n{N}_s{seed}.png`

Sources: [MAPPO_Continous_Homogeneous/data/plot_reward.py:7-109]()

## Key Differences from HAPPO

While MAPPO and HAPPO share the same PPO-based foundation, MAPPO is restricted to **homogeneous agents**:

| Aspect | MAPPO (2.3) | HAPPO (2.4) |
|--------|-------------|-------------|
| **Agent Homogeneity** | All agents share `obs_dim` and `action_dim` | Different `obs_dim` per agent allowed |
| **Network Sharing** | Single actor/critic for all agents | Per-agent networks or shared depending on implementation |
| **Sequential Updates** | Standard PPO updates | Protection factor for heterogeneous policy updates |
| **Use Case** | Symmetric games (e.g., simple_spread) | Asymmetric games (e.g., predator-prey with different capabilities) |

For heterogeneous agent scenarios, see [HAPPO](#2.4).

Sources: [README.md:138-152](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:66-69]()

---

# Page: Multi-Agent Learning Paradigms

# Multi-Agent Learning Paradigms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/KNOWN_ISSUES.md](MADDPG_Continous/KNOWN_ISSUES.md)
- [MADDPG_Continous/agents/Centralized/readme.md](MADDPG_Continous/agents/Centralized/readme.md)
- [MADDPG_Continous/agents/Independent/readme.md](MADDPG_Continous/agents/Independent/readme.md)
- [MADDPG_Continous/agents/maddpg/readme.md](MADDPG_Continous/agents/maddpg/readme.md)

</details>



This document explains the three multi-agent learning paradigms available in this repository:

1. **Independent RL** — each agent learns independently with local observations only (`MADDPG_Continous/agents/Independent/`)
2. **Centralized RL** — a single global controller manages all agents (`MADDPG_Continous/agents/Centralized/`)
3. **CTDE (Centralized Training, Decentralized Execution)** — critics use global state during training while actors operate locally (`MADDPG_Continous/agents/maddpg/`, and all MATD3, MAPPO, HAPPO modules)

The CTDE paradigm addresses the fundamental multi-agent challenge of non-stationarity (each agent's environment changes as other agents learn) while maintaining decentralized execution for practical deployment. All four production algorithms (MADDPG, MATD3, MAPPO, HAPPO) follow this paradigm with variations in critic architecture (independent vs shared) and policy type (deterministic vs stochastic).

For specific algorithm implementations, see page 2.1 (MADDPG), page 2.2 (MATD3), page 2.4 (MAPPO), and page 2.3 (HAPPO).

## CTDE Paradigm: Core Implementation

The Centralized Training with Decentralized Execution (CTDE) paradigm is the fundamental architecture implemented across all production algorithms in this repository. This paradigm uses centralized critics with global state information during training, while actors remain decentralized and use only local observations during both training and execution.

### CTDE Implementation Architecture

```mermaid
graph TB
    subgraph "Training Phase"
        GlobalState["Global State<br/>(all observations)"]
        GlobalActions["Global Actions<br/>(all agent actions)"]
        
        GlobalState --> Critic1["Agent 1 Critic<br/>NN_critic.py"]
        GlobalActions --> Critic1
        GlobalState --> Critic2["Agent 2 Critic<br/>NN_critic.py"]
        GlobalActions --> Critic2
        GlobalState --> CriticN["Agent N Critic<br/>NN_critic.py"]
        GlobalActions --> CriticN
        
        LocalObs1["Agent 1 obs"] --> Actor1["Agent 1 Actor<br/>NN_actor.py"]
        LocalObs2["Agent 2 obs"] --> Actor2["Agent 2 Actor<br/>NN_actor.py"]
        LocalObsN["Agent N obs"] --> ActorN["Agent N Actor<br/>NN_actor.py"]
        
        Actor1 --> Action1["action_1"]
        Actor2 --> Action2["action_2"]
        ActorN --> ActionN["action_n"]
        
        Critic1 --> PolicyGrad1["∇θ_1"]
        Critic2 --> PolicyGrad2["∇θ_2"]
        CriticN --> PolicyGradN["∇θ_n"]
        
        PolicyGrad1 --> Actor1
        PolicyGrad2 --> Actor2
        PolicyGradN --> ActorN
    end
    
    subgraph "Execution Phase"
        DeployObs1["Local obs_1"] --> DeployActor1["Actor 1"]
        DeployObs2["Local obs_2"] --> DeployActor2["Actor 2"]
        DeployObsN["Local obs_n"] --> DeployActorN["Actor N"]
        
        DeployActor1 --> DeployAction1["action_1"]
        DeployActor2 --> DeployAction2["action_2"]
        DeployActorN --> DeployActionN["action_n"]
        
        NoCommunication["No Inter-Agent<br/>Communication"]
    end
```

**CTDE Implementation Architecture Across Training and Execution**

The key distinction is that critics (which require global information) are only used during training to guide policy updates, while deployed actors operate independently using only their local observations.

Sources: [MADDPG_Continous/agents/maddpg/readme.md:1-81]()

## Critic Architecture Design Choices

A critical design decision in CTDE implementations is whether to use independent critics or shared critics. This repository implements independent critics for all agents, where each agent maintains its own critic network even when receiving identical global state inputs.

### Independent Critic Architecture

```mermaid
graph TB
    subgraph "Independent Critic Networks"
        GlobalState["Global State<br/>(obs_1, obs_2, ..., obs_n)"]
        JointActions["Joint Actions<br/>(a_1, a_2, ..., a_n)"]
        
        GlobalState --> C1["Critic_1<br/>NN_critic.py"]
        JointActions --> C1
        R1["Reward r_1"] --> C1
        C1 --> Q1["Q_1(s, a_1...a_n)"]
        
        GlobalState --> C2["Critic_2<br/>NN_critic.py"]
        JointActions --> C2
        R2["Reward r_2"] --> C2
        C2 --> Q2["Q_2(s, a_1...a_n)"]
        
        GlobalState --> CN["Critic_N<br/>NN_critic.py"]
        JointActions --> CN
        RN["Reward r_n"] --> CN
        CN --> QN["Q_N(s, a_1...a_n)"]
        
        IndepParams["Independent<br/>Parameters θ_1, θ_2, ..., θ_n"]
        IndepOpt["Independent<br/>Optimizers"]
        
        C1 --> IndepParams
        C2 --> IndepParams
        CN --> IndepParams
        
        IndepParams --> IndepOpt
    end
```

**Independent Critic Network Architecture with Shared Inputs**

Sources: [MADDPG_Continous/agents/maddpg/readme.md:8-32]()

### Rationale for Independent Critics

The independent critic design is necessary for several technical reasons:

| Reason | Explanation | Implementation Detail |
|--------|-------------|----------------------|
| **Heterogeneous Rewards** | Different agents may have conflicting objectives in competitive or mixed scenarios | Each critic optimizes for its agent's reward function `r_i` |
| **Policy Independence** | Agents have independent actor networks with different output distributions | Critic `i` evaluates the value of its actor's policy in the global context |
| **Parameter Differentiation** | Independent initialization and optimization trajectories | Networks initialized with different random seeds, optimizers maintain separate state |
| **Extensibility** | Supports heterogeneous agent types with different observation/action spaces | HAPPO implementation leverages this for different observation dimensions |

Sources: [MADDPG_Continous/agents/maddpg/readme.md:8-20]()

### Critic Differentiation Mechanism

Even with identical inputs (global state + joint actions), independent critics produce different outputs through:

```mermaid
graph LR
    subgraph "Differentiation Sources"
        Init["Random<br/>Initialization"] --> Divergence["Critic<br/>Differentiation"]
        Reward["Agent-Specific<br/>Reward r_i"] --> Divergence
        Target["Target Q<br/>r_i + γQ'_i"] --> Divergence
        OptState["Optimizer<br/>Momentum/Adam State"] --> Divergence
        Policy["Actor Policy<br/>π_i differences"] --> Divergence
    end
    
    subgraph "Mathematical Expression"
        Divergence --> TD["TD Target Difference"]
        TD --> Formula["target_q_i = r_i + γ * Q'_i(s', π'_i(obs'_i))"]
    end
```

**Mechanisms Creating Critic Differentiation Despite Shared Inputs**

The key insight is that while critics receive the same global information, they optimize different objectives (agent-specific rewards) and are updated using agent-specific target Q-values that depend on that agent's target actor policy.

Sources: [MADDPG_Continous/agents/maddpg/readme.md:21-32]()

## Independent vs Centralized vs CTDE Comparison

The following comparison shows theoretical differences between paradigms, noting that only CTDE is implemented:

### Paradigm Characteristics Table

| Aspect | Independent RL | Centralized RL | CTDE |
|--------|----------------|----------------|------|
| **Training Information** | Local observations only | Global state and actions | Global state and actions |
| **Execution Information** | Local observations only | Global state required | Local observations only |
| **Actor Input** | `obs_i` | `global_state + agent_id` | `obs_i` |
| **Critic Input** | `obs_i, action_i` | `global_state, joint_actions` | `global_state, joint_actions` |
| **Reward** | Independent per agent | Shared global reward | Per-agent (independent critics) |
| **Communication at Runtime** | None | Required | None |
| **Implementation Location** | `agents/Independent/` | `agents/Centralized/` | `agents/maddpg/`, MATD3, MAPPO, HAPPO |
| **Scalability** | O(n) linear | O(n^k) exponential | O(n) with global state |
| **Coordination Quality** | Low (no sharing) | Optimal (but brittle) | High |

Sources: [MADDPG_Continous/agents/Independent/readme.md:1-27](), [MADDPG_Continous/agents/Centralized/readme.md:1-30]()

### Independent RL

Independent RL treats each agent as a separate single-agent learning problem. It is implemented in `MADDPG_Continous/agents/Independent/`.

**Core files:**

| File | Role |
|------|------|
| `IndependentRL.py` | Main training loop |
| `DDPG_agent.py` | Per-agent DDPG logic |
| `NN_actor.py` | Actor network (local obs → action) |
| `NN_critic.py` | Critic network (local obs + action → Q) |

**Characteristics:**
- Each agent computes independently: `action = actor(obs_i)`, `Q = critic(obs_i, action_i)`
- Independent reward per agent — no reward sharing
- No information or gradient sharing between agents
- Simple to implement and parallelize
- Cannot learn cooperative behaviors; suffers from non-stationarity as other agents' policies change concurrently

Sources: [MADDPG_Continous/agents/Independent/readme.md:1-27]()

### Centralized RL

Centralized RL treats the multi-agent system as a single control problem using one global network. It is implemented in `MADDPG_Continous/agents/Centralized/`.

**Core files:**

| File | Role |
|------|------|
| `CentralizedRL.py` | Main training loop |
| `DDPG_agent.py` | Adapted DDPG for centralized control |
| `NN_actor.py` | Centralized Actor (obs + agent_id → action) |
| `NN_critic.py` | Centralized Critic (global_state + joint_actions → Q) |

**Characteristics:**
- All agents share one reward function
- Actor receives own observation and an agent ID to distinguish roles
- Critic receives full global state and all agent actions
- Can theoretically find the globally optimal policy
- State/action space grows exponentially with the number of agents
- Requires centralized infrastructure at execution time — not practical for distributed deployment

Sources: [MADDPG_Continous/agents/Centralized/readme.md:1-30]()

## CTDE Implementation Across Algorithms

All production algorithms in this repository implement the CTDE paradigm with variations in policy type and critic architecture:

### Algorithm Comparison

```mermaid
graph TB
    subgraph "MADDPG/MATD3 - Deterministic"
        MADDPG_Actor["Actor: μ(obs_i)"]
        MADDPG_Critic["Critic: Q(s, a_1...a_n)"]
        MADDPG_Policy["Deterministic Policy"]
        
        MADDPG_Actor --> MADDPG_Policy
        MADDPG_Critic --> MADDPG_Policy
    end
    
    subgraph "MAPPO - Homogeneous Stochastic"
        MAPPO_Actor["Actor: π(a|obs_i)"]
        MAPPO_Critic["Critic: V(s) or Q(s,a)"]
        MAPPO_Option["Shared/Independent Critics"]
        
        MAPPO_Actor --> MAPPO_Option
        MAPPO_Critic --> MAPPO_Option
    end
    
    subgraph "HAPPO - Heterogeneous Stochastic"
        HAPPO_Actor["Actor: π_i(a|obs_i)"]
        HAPPO_Critic["Critic: V_i(s)"]
        HAPPO_Feature["Different obs dimensions"]
        HAPPO_Protection["Protection Factor"]
        
        HAPPO_Actor --> HAPPO_Feature
        HAPPO_Critic --> HAPPO_Protection
    end
```

**CTDE Implementation Variations Across Algorithms**

### Implementation Details by Algorithm

| Algorithm | Paradigm File(s) | Policy Type | Critic Input | Actor Input | Heterogeneity Support |
|-----------|-----------------|-------------|--------------|-------------|----------------------|
| **Independent RL** | `agents/Independent/IndependentRL.py` | Deterministic `μ(obs_i)` | `obs_i, action_i` (local only) | Local `obs_i` | None — fully siloed |
| **Centralized RL** | `agents/Centralized/CentralizedRL.py` | Deterministic (global) | Global state + joint actions | `obs_i + agent_id` | Via agent ID only |
| **MADDPG** | `agents/maddpg/MADDPG_agent.py` | Deterministic `μ(obs_i)` | Global state + joint actions | Local `obs_i` | Limited |
| **MATD3** | `agents/matd3/MATD3_agent.py` | Deterministic `μ(obs_i)` | Dual Q-nets + global state | Local `obs_i` | Limited |
| **MAPPO** | `MAPPO_Continous_Homogeneous/` | Stochastic `π(a\|obs_i)` | Global state (shared or independent critic) | Local `obs_i` | Same observation dims only |
| **HAPPO** | `HAPPO-MAPPO_Continous_Heterogeneous/` | Stochastic `π_i(a\|obs_i)` | Global state (independent critic, padded) | Padded `obs_i` | Different observation dims |

Sources: [MADDPG_Continous/agents/Independent/readme.md:9-11](), [MADDPG_Continous/agents/Centralized/readme.md:8-11](), [MADDPG_Continous/agents/maddpg/readme.md:67-81]()

### Handling Heterogeneous Rewards

All algorithms support heterogeneous reward functions through independent critic networks. Each agent receives its own reward signal `r_i` and optimizes its own value function:

```mermaid
graph LR
    subgraph "Reward Processing"
        Env["Environment"] --> R1["r_1 predator"]
        Env --> R2["r_2 predator"]
        Env --> R3["r_3 prey"]
        
        R1 --> C1["Critic_1<br/>Optimize Q_1"]
        R2 --> C2["Critic_2<br/>Optimize Q_2"]
        R3 --> C3["Critic_3<br/>Optimize Q_3"]
        
        C1 --> Update1["Update π_1"]
        C2 --> Update2["Update π_2"]
        C3 --> Update3["Update π_3"]
    end
```

**Heterogeneous Reward Handling Through Independent Critics**

In the Predator-Prey scenarios, predators receive rewards for catching prey (modified from default PettingZoo rewards for better training), while prey receives negative rewards for being caught. Each critic learns the value function for its agent's specific objective.

Sources: [MADDPG_Continous/README.md:26-27](), [MADDPG_Continous/agents/maddpg/readme.md:8-11]()

### Computational Overhead Analysis

| Component | MADDPG/MATD3 | MAPPO | HAPPO |
|-----------|--------------|-------|-------|
| **Critic Networks** | n independent critics | 1 shared or n independent | n independent critics |
| **Critic Input Dimension** | `sum(obs_dims) + sum(action_dims)` | `sum(obs_dims)` | `max(obs_dims) * n` (padded) |
| **Memory per Critic** | O(global_state_dim) | O(global_state_dim) | O(max_obs_dim * n) |
| **Training Complexity** | O(n) parallel critic updates | O(1) or O(n) based on config | O(n) sequential with protection |
| **Parameters** | `n * (actor_params + critic_params)` | `n * actor_params + critic_params` | `n * (actor_params + critic_params)` |

The key trade-off is between computational efficiency (shared critics in MAPPO) and flexibility (independent critics in others). HAPPO's sequential update with protection factor adds overhead but enables heterogeneous agent support.

Sources: [MADDPG_Continous/agents/maddpg/readme.md:33-65]()

## Shared vs Independent Critic Decision

The repository's implementation primarily uses independent critics, but the design rationale supports both approaches:

### Scenario-Based Architecture Selection

| Scenario | Critic Architecture | Algorithm Choice | Rationale |
|----------|-------------------|------------------|-----------|
| **Homogeneous Cooperation** | Shared or Independent | MAPPO (configurable) | Same observation dims allow sharing |
| **Competitive/Mixed Rewards** | Independent | MADDPG, MATD3, HAPPO | Different objectives require separate critics |
| **Heterogeneous Agents** | Independent | HAPPO | Different observation dimensions |
| **Deterministic Policies** | Independent | MADDPG, MATD3 | Standard implementation |
| **Stochastic Policies** | Shared or Independent | MAPPO, HAPPO | MAPPO allows both |

Sources: [MADDPG_Continous/agents/maddpg/readme.md:57-65]()

### Parameter Sharing Considerations

For homogeneous agents in fully cooperative scenarios, critic sharing can reduce parameters:

```python
# Conceptual example from maddpg/readme.md discussion
class SharedCritic(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(global_input_dim, 64)

# All agents of same type share this instance
chaser_critic = SharedCritic()
for agent in chaser_agents:
    agent.critic = chaser_critic  # Shared reference
```

However, this approach is not used in the current implementation to maintain maximum flexibility for heterogeneous scenarios and different reward functions.

Sources: [MADDPG_Continous/agents/maddpg/readme.md:38-56]()

## Information Flow Patterns

```mermaid
graph TD
    subgraph "Information Flow Comparison"
        subgraph "Independent RL Flow"
            I_Env["Environment"] --> I_Obs1["obs_1"]
            I_Env --> I_Obs2["obs_2"] 
            I_Obs1 --> I_Agent1["Agent 1"]
            I_Obs2 --> I_Agent2["Agent 2"]
            I_Agent1 --> I_Act1["action_1"]
            I_Agent2 --> I_Act2["action_2"]
            I_Act1 --> I_Env
            I_Act2 --> I_Env
        end
        
        subgraph "Centralized RL Flow"
            C_Env["Environment"] --> C_GlobalObs["Global Observations"]
            C_GlobalObs --> C_Controller["Central Controller"]
            C_Controller --> C_GlobalAct["Joint Actions"]
            C_GlobalAct --> C_Env
        end
        
        subgraph "MADDPG Flow"
            M_Env["Environment"] --> M_LocalObs["Local Observations"]
            M_Env --> M_GlobalObs["Global Observations"]
            M_LocalObs --> M_Actors["Decentralized Actors"]
            M_GlobalObs --> M_Critics["Centralized Critics"]
            M_Actors --> M_Actions["Individual Actions"]
            M_Actions --> M_Env
            M_Critics --> M_Training["Training Updates"]
            M_Training --> M_Actors
        end
    end
```

**Information Flow Patterns Across Learning Paradigms**

Sources: [MADDPG_Continous/agents/Independent/readme.md:26-27](), [MADDPG_Continous/agents/Centralized/readme.md:26-30](), [MADDPG_Continous/agents/maddpg/readme.md:67-81]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/main/main_evaluate.py](MATD3_Continous/main/main_evaluate.py)
- [MATD3_Continous/main/main_parameters.py](MATD3_Continous/main/main_parameters.py)
- [MATD3_Continous/main/main_train.py](MATD3_Continous/main/main_train.py)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page describes the common training and evaluation patterns shared across all four MARL algorithm implementations: MADDPG, MATD3, HAPPO, and MAPPO. It covers the entry-point scripts, parameter configuration, the `get_env` / `RUNNER` abstractions, model saving, and reward logging conventions that are consistent across modules.

For details specific to a single algorithm's architecture, see pages [2.1](#2.1) (MADDPG), [2.2](#2.2) (MATD3), [2.3](#2.3) (HAPPO), and [2.4](#2.4) (MAPPO). For model checkpoint file formats and loading logic, see [6.3](#6.3). For environment internals, see [5.2](#5.2).

---

## Common Workflow

Every MARL module in this repository follows the same high-level training and evaluation workflow. The steps below apply whether you are running MADDPG, MATD3, HAPPO, or MAPPO.

**Training workflow:**

1. Edit `main_parameters.py` to configure hyperparameters.
2. Run `main_train.py`, which calls `get_env()`, constructs the agent, wraps both in a `RUNNER`, and calls `runner.train()`.
3. At the end of training, the script calls `agent.save_model(timestamp=True)` and optionally writes a training log.

**Evaluation workflow:**

1. Set `load_timestamp` in `main_evaluate.py` to the directory name of the saved checkpoint.
2. Run `main_evaluate.py`, which calls `agent.load_model()` and then `runner.evaluate()`.

---

**Training Pipeline — Code Entities**

```mermaid
flowchart TD
    A["main_parameters.py\nmain_parameters()"] --> B["main_train.py\nget_env()"]
    B --> C["env + dim_info + action_bound"]
    C --> D["Agent constructor\n(MATD3 / MADDPG / HAPPO / MAPPO)"]
    D --> E["RUNNER(agent, env, args, device, mode='train')"]
    E --> F["runner.train()"]
    F --> G["agent.save_model(timestamp=True)"]
    F --> H["TrainingLogger.save_training_log()"]
```

Sources: [MATD3_Continous/main/main_train.py:1-114](), [MADDPG_Continous/README_EN.md:152-184]()

---

## Entry Points Per Algorithm

Each algorithm module has three primary entry-point scripts at its root (or in its `main/` subdirectory):

| Script | MADDPG path | MATD3 path | Purpose |
|---|---|---|---|
| `main_parameters.py` | `MADDPG_Continous/main_parameters.py` | `MATD3_Continous/main/main_parameters.py` | Hyperparameter configuration |
| `main_train.py` | `MADDPG_Continous/main_train.py` | `MATD3_Continous/main/main_train.py` | Training entry point |
| `main_evaluate.py` | `MADDPG_Continous/main_evaluate.py` | `MATD3_Continous/main/main_evaluate.py` | Evaluation / rendering |

MADDPG also provides `main_evaluate_save_render2gif.py` for GIF output. See [3.3](#3.3) for rendering details.

Sources: [MADDPG_Continous/README_EN.md:39-66](), [MATD3_Continous/readme_en.md:32-65]()

---

## Parameter Configuration

All algorithms use Python's `argparse` module via a `main_parameters()` function. Parameters are returned as a parsed `args` namespace that is passed to both the agent constructor and the `RUNNER`.

The table below shows key parameters as defined in MATD3's `main_parameters.py`. MADDPG uses the same parameter names with slightly different defaults.

| Parameter | MATD3 default | MADDPG default | Description |
|---|---|---|---|
| `--env_name` | `simple_tag_v3` | `simple_tag_v3` | PettingZoo environment name |
| `--episode_num` | `1500` | `5000` | Total training episodes |
| `--episode_length` | `100` | `50` | Max steps per episode |
| `--batch_size` | `128` | `128` | Replay buffer sample size |
| `--actor_lr` | `0.00001` | `0.01` | Actor network learning rate |
| `--critic_lr` | `0.0001` | `0.01` | Critic network learning rate |
| `--tau` | `0.01` | — | Soft update coefficient |
| `--buffer_capacity` | `1000000` | — | Experience replay capacity |
| `--random_steps` | `200` | — | Initial random exploration steps |
| `--learn_interval` | `10` | — | Steps between update calls |
| `--seed` | `None` | `None` | Random seed; `None` = non-deterministic |
| `--render_mode` | `"None"` | `"None"` | `None` / `human` / `rgb_array` |

`setup_seed()` is called when `args.seed` is not `None`. It sets seeds for `torch`, `numpy`, `random`, and `os.environ['PYTHONHASHSEED']`, and enables `torch.backends.cudnn.deterministic`.

Sources: [MATD3_Continous/main/main_parameters.py:1-67]()

---

## Environment Initialization via `get_env()`

Both `main_train.py` and `main_evaluate.py` in every algorithm module call a local `get_env()` function. This function creates the PettingZoo parallel environment and extracts two dictionaries that drive agent construction:

- `dim_info`: maps each `agent_id` to `[obs_dim, act_dim]`
- `action_bound`: maps each `agent_id` to `[low, high]` action bounds

**`get_env()` — Data Flow**

```mermaid
flowchart LR
    P["env_name\nepisode_length\nrender_mode\nseed"] --> GE["get_env()"]
    GE --> ENV["parallel_env instance\n(PettingZoo MPE)"]
    GE --> DI["dim_info dict\n{agent_id: [obs_dim, act_dim]}"]
    GE --> AB["action_bound dict\n{agent_id: [low, high]}"]
    ENV --> RESET["env.reset(seed=seed)"]
    ENV --> OBS["observation_space(agent_id).shape[0]"]
    ENV --> ACT["action_space(agent_id).shape[0]"]
```

Supported `env_name` values: `simple_tag_v3`, `simple_adversary_v3`, `simple_spread_v3`, `simple_tag_env` (custom).

Sources: [MATD3_Continous/main/main_train.py:25-55](), [MATD3_Continous/main/main_evaluate.py:19-47]()

---

## The `RUNNER` Class

Each algorithm implements a `RUNNER` class (MATD3: `agents/MATD3_runner.py`; MADDPG: `utils/runner.py`) that encapsulates both the training loop and evaluation loop. The `mode` argument at construction time selects the behavior.

```
runner = RUNNER(agent, env, args, device, mode='train')
runner.train()    # or runner.evaluate()
```

**`RUNNER` Internal Responsibilities**

| Responsibility | Training mode | Evaluate mode |
|---|---|---|
| Episode loop | Runs for `args.episode_num` episodes | Runs for `args.evaluate_episode_num` episodes |
| Action selection | Calls agent with exploration noise | Calls agent deterministically |
| Replay buffer | Pushes transitions via `agent.add_experience()` | Not used |
| Learning | Calls `agent.learn()` every `learn_interval` steps after `random_steps` | Not called |
| Reward tracking | Accumulates per-agent episode rewards | Accumulates per-agent episode rewards |
| CSV / metric write | Writes rewards to CSV (MATD3) or `.pkl` (MADDPG) | Prints episode rewards |
| Rendering | `render_mode="None"` | `render_mode="human"` or `"rgb_array"` |

Sources: [MATD3_Continous/main/main_train.py:82-113](), [MATD3_Continous/main/main_evaluate.py:51-84](), [MADDPG_Continous/README_EN.md:152-184]()

---

## Model Saving and Loading

After `runner.train()` completes, `main_train.py` calls `agent.save_model(timestamp=True)`. This writes `.pth` files to a timestamped subdirectory under the module's `models/` folder.

**MATD3 checkpoint layout:**
```
./main/models/matd3_models/
└── {timestamp}_agent_0_actor.pth
    {timestamp}_agent_0_critic_1.pth
    {timestamp}_agent_0_critic_2.pth
    ...
```

**MADDPG checkpoint layout:**
```
./models/maddpg_models/
└── {timestamp}_agent_0_actor.pth
    {timestamp}_agent_0_critic.pth
    ...
```

To load a checkpoint for evaluation, set the `load_timestamp` variable in `main_evaluate.py` to the exact timestamp string used during saving, then call `agent.load_model()` before constructing the `RUNNER`.

[MATD3_Continous/main/main_evaluate.py:56-79]() shows the pattern:

```python
load_timestamp = "2025-09-21_19-46"   # match the saved directory name
model_timestamp = None if load_timestamp == '' else load_timestamp
agent = MATD3(..., _model_timestamp=model_timestamp)
agent.load_model()
```

For the full model persistence specification including HAPPO's heterogeneous format, see [6.3](#6.3).

Sources: [MATD3_Continous/main/main_evaluate.py:55-83](), [MATD3_Continous/readme_en.md:215-225](), [MADDPG_Continous/README_EN.md:198-226]()

---

## Reward Logging and Visualization

Reward data is persisted in different formats depending on the algorithm:

| Algorithm | Format | Location |
|---|---|---|
| MATD3 | CSV (`rewards_{timestamp}.csv`) | `plot/matd3_data/` |
| MADDPG | Pickle (`.pkl`, PyTorch tensors) | `plot/data/` |
| HAPPO/MAPPO | CSV (learning curve) | `data/` |

The MATD3 CSV approach allows incremental writes during training, so partial progress is always available.

After training, `plot/plot_rewards.py` reads the stored data and renders a reward convergence curve. The MATD3 `TrainingLogger` (in `utils/logger.py`) additionally writes a `training_log.json` containing metadata such as device, start/end time, training duration, and serialized hyperparameters.

**Metric Flow — MATD3**

```mermaid
flowchart LR
    RL["runner.train()\nepisode reward accumulation"] --> CSV["plot/matd3_data/\nrewards_{timestamp}.csv"]
    RL --> LOG["TrainingLogger\nsave_training_log()"]
    LOG --> JSON["logs/log_td3_main/\ntraining_log.json"]
    CSV --> PLOT["plot/plot_rewards.py\nlearning curve figure"]
```

Sources: [MATD3_Continous/readme_en.md:228-234](), [MATD3_Continous/main/main_train.py:107-113](), [MADDPG_Continous/README_EN.md:209-226]()

---

## Training Log (`TrainingLogger`)

MATD3 uses the `TrainingLogger` class from `utils/logger.py`. It is instantiated after training completes and records:

- Training start and end timestamps
- Total duration
- Compute device
- All `args` hyperparameters

```python
logger = TrainingLogger(module_name="log_td3_main")
logger.save_training_log(args, device, start_time_str, end_time_str, training_duration, runner)
```

The output is written to `logs/log_td3_main/training_log.json`.

Sources: [MATD3_Continous/main/main_train.py:107-109](), [MATD3_Continous/readme_en.md:228-234]()

---

## Seed and Reproducibility

`setup_seed(seed)` in `main_parameters.py` provides deterministic runs when a fixed integer seed is passed. When `args.seed` is `None`, no seed is set and runs are non-deterministic.

The seed is also forwarded to `env.reset(seed=seed)` inside `get_env()`, so the environment's initial state is also controlled.

Sources: [MATD3_Continous/main/main_parameters.py:7-27](), [MATD3_Continous/main/main_train.py:73-80]()

---

## Sub-pages

For deeper detail on specific aspects of training and evaluation:

- **[3.1 Training Pipeline](#3.1)** — training loop internals, `main_parameters.py` in depth, periodic model saving
- **[3.2 Evaluation and Metrics](#3.2)** — evaluate scripts, CSV reward tracking, learning curve plotting
- **[3.3 Visualization and Rendering](#3.3)** — GIF generation from evaluation episodes, `render_mode` configuration

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MAPPO_Continous_Homogeneous/.gitignore](MAPPO_Continous_Homogeneous/.gitignore)
- [MAPPO_Continous_Homogeneous/MAPPO.py](MAPPO_Continous_Homogeneous/MAPPO.py)
- [MAPPO_Continous_Homogeneous/MAPPO_main.py](MAPPO_Continous_Homogeneous/MAPPO_main.py)
- [MAPPO_Continous_Homogeneous/data/plot_reward.py](MAPPO_Continous_Homogeneous/data/plot_reward.py)
- [MAPPO_Continous_Homogeneous/normalization.py](MAPPO_Continous_Homogeneous/normalization.py)
- [MAPPO_Continous_Homogeneous/replay_buffer.py](MAPPO_Continous_Homogeneous/replay_buffer.py)
- [MATD3_Continous/main/main_evaluate.py](MATD3_Continous/main/main_evaluate.py)
- [MATD3_Continous/main/main_parameters.py](MATD3_Continous/main/main_parameters.py)
- [MATD3_Continous/main/main_train.py](MATD3_Continous/main/main_train.py)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page describes the components and steps of the training pipeline shared across the four MARL algorithm implementations: MADDPG, MATD3, HAPPO, and MAPPO. It covers parameter configuration, environment initialization, agent and runner setup, the training loop, and model persistence.

For information about evaluating trained models and plotting reward metrics, see [Evaluation and Metrics](#3.2). For details on how model files are named and loaded, see [Model Persistence and Checkpoints](#6.3). For environment-specific details, see [PettingZoo Multi-Particle Environments](#5.2).

---

## Overview

All four MARL algorithms share a common structural pattern: a central parameter file configures all hyperparameters, a `get_env()` function initializes the PettingZoo environment and extracts per-agent dimension metadata, an agent object encapsulates networks and update logic, and a runner object owns the episode loop.

The main distinction between the off-policy algorithms (MADDPG, MATD3) and the on-policy algorithms (HAPPO, MAPPO) is in how data flows through the training loop:

| Property | MADDPG / MATD3 | HAPPO / MAPPO |
|---|---|---|
| Data collection style | Step-by-step, any policy | Episode batches |
| Buffer type | Ring buffer (experience replay) | Episode buffer, reset per batch |
| Update trigger | Every `learn_interval` steps after `random_steps` | When `batch_size` episodes are collected |
| Policy type | Deterministic (DDPG/TD3) | Stochastic (Gaussian) |
| Exploration | Gaussian noise on actions | Entropy bonus in PPO objective |

---

## Parameter Configuration

Each algorithm module provides a `main_parameters.py` file that defines all hyperparameters using Python's `argparse` library. All parameters are accessible as attributes on the returned `args` object.

**MATD3 example** — `main_parameters()` function in [MATD3_Continous/main/main_parameters.py:30-66]():

| Parameter | Default | Description |
|---|---|---|
| `env_name` | `simple_tag_v3` | PettingZoo MPE environment name |
| `episode_num` | `1500` | Total training episodes |
| `episode_length` | `100` | Maximum steps per episode |
| `random_steps` | `200` | Initial random exploration steps (off-policy only) |
| `learn_interval` | `10` | Steps between network updates (off-policy only) |
| `batch_size` | `128` | Minibatch size for gradient updates |
| `buffer_capacity` | `1e6` | Experience replay buffer capacity |
| `actor_lr` | `0.00001` | Actor network learning rate |
| `critic_lr` | `0.0001` | Critic network learning rate |
| `tau` | `0.01` | Soft target network update coefficient |
| `gamma` | `0.99` | Discount factor |
| `seed` | `None` | Random seed (`None` = non-deterministic) |
| `render_mode` | `"None"` | Rendering mode (`None` / `human` / `rgb_array`) |

The `setup_seed()` utility function in [MATD3_Continous/main/main_parameters.py:7-27]() sets seeds across PyTorch, NumPy, and Python's `random` module when a seed is provided.

Sources: [MATD3_Continous/main/main_parameters.py:1-66]()

---

## Environment Initialization

Every training script contains a `get_env()` function that handles both environment instantiation and the extraction of per-agent observation/action metadata.

**Step-by-step behavior of `get_env()`:**

1. Instantiate the PettingZoo parallel environment (e.g., `simple_tag_v3.parallel_env(...)`)
2. Call `env.reset(seed=seed)` to initialize agent lists
3. Iterate over `env.agents` to build `dim_info` and `action_bound` dictionaries
4. Return the environment and these two metadata dictionaries

The `dim_info` dictionary maps each agent ID to a two-element list `[obs_dim, act_dim]`. The `action_bound` dictionary maps each agent ID to `[low, high]` arrays describing the continuous action space bounds.

**Example from MATD3** [MATD3_Continous/main/main_train.py:25-55]():

```python
_dim_info[agent_id] = []
_dim_info[agent_id].append(env.observation_space(agent_id).shape[0])
_dim_info[agent_id].append(env.action_space(agent_id).shape[0])

action_bound[agent_id] = []
action_bound[agent_id].append(env.action_space(agent_id).low)
action_bound[agent_id].append(env.action_space(agent_id).high)
```

For HAPPO, which supports heterogeneous agents, the `Runner_MAPPO_MPE.__init__()` in [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:44-119]() additionally computes `max_obs_dim` for padding observations from agents with different observation sizes to a uniform array shape for buffer storage.

**`get_env()` data flow diagram:**

```mermaid
flowchart TD
  A["main_parameters()"] --> B["get_env(env_name, ep_len, render_mode, seed)"]
  B --> C["simple_tag_v3.parallel_env(...)"]
  C --> D["env.reset(seed)"]
  D --> E["iterate env.agents"]
  E --> F["dim_info[agent_id] = [obs_dim, act_dim]"]
  E --> G["action_bound[agent_id] = [low, high]"]
  F --> H["return env, dim_info, action_bound"]
  G --> H
```

Sources: [MATD3_Continous/main/main_train.py:25-55](), [MATD3_Continous/main/main_evaluate.py:19-47](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:14-42](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:14-44]()

---

## Agent and Runner Setup

After environment initialization, each training script constructs the algorithm agent and a runner object.

**Off-policy (MATD3)** [MATD3_Continous/main/main_train.py:58-93]():

```
env, dim_info, action_bound = get_env(...)
agent = MATD3(dim_info, buffer_capacity, batch_size, actor_lr, critic_lr,
              action_bound, tau, _chkpt_dir=chkpt_dir, _device=device)
runner = RUNNER(agent, env, args, device, mode='train')
runner.train()
```

The `MATD3` class (in `agents/MATD3_agent.py`) owns one `TD3_agent` instance per agent ID in `dim_info`. The `RUNNER` class (in `agents/MATD3_runner.py`) owns the episode loop and calls into the agent's `learn()` method.

**On-policy (MAPPO / HAPPO)** [MAPPO_Continous_Homogeneous/MAPPO_main.py:46-111]():

```
runner = Runner_MAPPO_MPE(args, number, seed, env_name)
runner.run()
```

Here the `Runner_MAPPO_MPE` class itself owns the environment, the `MAPPO_MPE` agent, and the `ReplayBuffer`. The constructor does all initialization; `run()` executes training.

**Code entity map:**

```mermaid
flowchart LR
  subgraph "MATD3_Continous"
    MP["main_parameters.py\nmain_parameters()"]
    MT["main_train.py\n__main__"]
    MA["MATD3_agent.py\nMATD3"]
    MR["MATD3_runner.py\nRUNNER"]
    MT --> MP
    MT --> MA
    MT --> MR
  end

  subgraph "MAPPO_Continous_Homogeneous"
    MM["MAPPO_main.py\nRunner_MAPPO_MPE"]
    MAPPO["MAPPO.py\nMAPPO_MPE"]
    RB1["replay_buffer.py\nReplayBuffer"]
    MM --> MAPPO
    MM --> RB1
  end

  subgraph "HAPPO-MAPPO_Continous_Heterogeneous"
    HM["HAPPO_main.py\nRunner_MAPPO_MPE"]
    HAPPO["HAPPO.py\nHAPPO_MPE"]
    RB2["replay_buffer.py\nReplayBuffer"]
    HM --> HAPPO
    HM --> RB2
  end
```

Sources: [MATD3_Continous/main/main_train.py:58-115](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:46-111](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:44-180]()

---

## Training Loop

### Off-Policy Loop (MADDPG / MATD3)

The `RUNNER.train()` method in `agents/MATD3_runner.py` executes the following logic per episode:

1. Reset the environment
2. For each step within an episode:
   - If total steps < `random_steps`: take random actions
   - Otherwise: call `agent.choose_action(obs)` for each agent
   - Step the environment with the chosen actions
   - Store transition `(obs, action, reward, next_obs, done)` in the replay buffer
   - Every `learn_interval` steps: call `agent.learn()` to sample a minibatch and update networks
3. Log rewards at the end of each episode

**Off-policy training loop:**

```mermaid
flowchart TD
  A["runner.train()"] --> B["for episode in range(episode_num)"]
  B --> C["env.reset()"]
  C --> D["for step in range(episode_length)"]
  D --> E{"total_steps < random_steps?"}
  E -- "yes" --> F["random action"]
  E -- "no" --> G["agent.choose_action(obs)"]
  F --> H["env.step(actions)"]
  G --> H
  H --> I["buffer.store_transition(...)"]
  I --> J{"step % learn_interval == 0\nAND buffer.ready()"}
  J -- "yes" --> K["agent.learn() → sample batch → update networks"]
  J -- "no" --> D
  K --> D
  D -- "episode done" --> L["log rewards"]
  L --> B
  B -- "all episodes done" --> M["agent.save_model(timestamp=True)"]
```

Sources: [MATD3_Continous/main/main_train.py:58-115]()

### On-Policy Loop (HAPPO / MAPPO)

The `Runner_MAPPO_MPE.run()` method in [MAPPO_Continous_Homogeneous/MAPPO_main.py:95-111]() and [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:163-179]() uses a step-count-based outer loop:

1. While `total_steps < max_train_steps`:
   - Every `evaluate_freq` steps: call `evaluate_policy()` (runs evaluation episodes, saves model)
   - Run one training episode via `run_episode_mpe(evaluate=False)`
   - Add episode steps to `total_steps`
   - If `replay_buffer.episode_num == batch_size`: call `agent_n.train(replay_buffer, total_steps)` then `replay_buffer.reset_buffer()`

**Episode execution in `run_episode_mpe()`** [MAPPO_Continous_Homogeneous/MAPPO_main.py:127-200]():

1. Reset environment, initialize done flags
2. Optionally reset RNN hidden state if `use_rnn=True`
3. For each `episode_step`:
   - Call `agent_n.choose_action(obs_dict, evaluate=False)` → returns `actions_dict`, `logprobs_dict`
   - Call `agent_n.get_value(s)` → returns `v_n` (centralized critic value)
   - Step environment → `obs_next_dict`, `r_dict`, `done_dict`
   - Optionally apply `reward_norm` or `reward_scaling`
   - Call `replay_buffer.store_transition(episode_step, obs_n, s, v_n, a_n, a_logprob_n, r_n, done_n)`
4. Store bootstrap value via `replay_buffer.store_last_value()`

**On-policy training loop:**

```mermaid
flowchart TD
  A["runner.run()"] --> B{"total_steps < max_train_steps"}
  B -- "yes" --> C{"total_steps // evaluate_freq > evaluate_num"}
  C -- "yes" --> D["evaluate_policy()\n→ run_episode_mpe(evaluate=True)\n→ agent_n.save_model(...)"]
  C -- "no" --> E["run_episode_mpe(evaluate=False)"]
  D --> E
  E --> F["replay_buffer.store_transition(...) × episode_steps"]
  F --> G["total_steps += episode_steps"]
  G --> H{"replay_buffer.episode_num == batch_size"}
  H -- "yes" --> I["agent_n.train(replay_buffer, total_steps)\nreplay_buffer.reset_buffer()"]
  H -- "no" --> B
  I --> B
  B -- "no" --> J["evaluate_policy()\nsave_rewards_to_csv()\nenv.close()"]
```

Sources: [MAPPO_Continous_Homogeneous/MAPPO_main.py:95-200](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:163-215](), [MAPPO_Continous_Homogeneous/replay_buffer.py:58-91]()

---

## Reward Normalization

On-policy implementations (HAPPO, MAPPO) optionally apply one of two normalization strategies, controlled by `use_reward_norm` and `use_reward_scaling` flags:

| Strategy | Class | Behavior |
|---|---|---|
| `Normalization` | `normalization.py` | Tracks running mean and std; normalizes reward as `(r - mean) / (std + 1e-8)` |
| `RewardScaling` | `normalization.py` | Maintains a discounted return `R = γR + r`; divides `r` by running std of `R` |

`RewardScaling.reset()` must be called at the start of each episode. The `Normalization` class uses the `RunningMeanStd` helper to update statistics online.

Sources: [MAPPO_Continous_Homogeneous/normalization.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:1-50]()

---

## Model Saving

### Off-Policy (MADDPG / MATD3)

Models are saved once at the end of training via `agent.save_model(timestamp=True)` [MATD3_Continous/main/main_train.py:111-113](). Files are written to `models/matd3_models/` with names of the form `{timestamp}_agent_{i}_actor.pth`, `{timestamp}_agent_{i}_critic_1.pth`, etc.

### On-Policy (HAPPO / MAPPO)

Models are saved during training as a side effect of `evaluate_policy()`. This is called at every `evaluate_freq`-step checkpoint. The save call is `agent_n.save_model(env_name, number, seed, total_steps, timestamp)` [MAPPO_Continous_Homogeneous/MAPPO_main.py:125]().

After training completes, `save_rewards_to_csv()` writes all evaluation reward values to a CSV file in the `data/` directory, named with the format `{algorithm}_rewards_{env_name}_n{number}_s{seed}_{timestamp}.csv`. This file is later used by `data/plot_reward.py` to render learning curves.

Sources: [MATD3_Continous/main/main_train.py:107-113](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:108-125](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:163-179]()

---

## Training Execution Summary

The table below summarizes where each pipeline stage lives in each module.

| Stage | MADDPG | MATD3 | MAPPO | HAPPO |
|---|---|---|---|---|
| Parameters | `main_parameters.py` | `main/main_parameters.py` | inline argparse in `MAPPO_main.py` | inline argparse in `HAPPO_main.py` |
| Entry point | `main_train.py` | `main/main_train.py` | `MAPPO_main.py` | `HAPPO_main.py` |
| Env init | `get_env()` in `main_train.py` | `get_env()` in `main/main_train.py` | `get_env()` in `MAPPO_main.py` | `get_env()` in `HAPPO_main.py` |
| Agent class | `MADDPG` | `MATD3` | `MAPPO_MPE` | `HAPPO_MPE` |
| Runner class | `RUNNER` (in `utils/runner.py`) | `RUNNER` (in `agents/MATD3_runner.py`) | `Runner_MAPPO_MPE` | `Runner_MAPPO_MPE` |
| Buffer class | `buffer.py` (ring) | `agents/buffer.py` (ring) | `replay_buffer.ReplayBuffer` | `replay_buffer.ReplayBuffer` |
| Model save | `agent.save_model()` post-training | `agent.save_model(timestamp=True)` post-training | `agent_n.save_model()` per eval | `agent_n.save_model()` per eval |

Sources: [MATD3_Continous/main/main_train.py:1-115](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:1-200](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:1-215]()

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md](HAPPO-MAPPO_Continous_Heterogeneous/Readme.md)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MADDPG_Continous/main_evaluate.py](MADDPG_Continous/main_evaluate.py)
- [MADDPG_Continous/main_parameters.py](MADDPG_Continous/main_parameters.py)
- [MADDPG_Continous/main_train.py](MADDPG_Continous/main_train.py)
- [MAPPO_Continous_Homogeneous/.gitignore](MAPPO_Continous_Homogeneous/.gitignore)
- [MAPPO_Continous_Homogeneous/MAPPO.py](MAPPO_Continous_Homogeneous/MAPPO.py)
- [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py](MAPPO_Continous_Homogeneous/MAPPO_evaluate.py)
- [MAPPO_Continous_Homogeneous/MAPPO_main.py](MAPPO_Continous_Homogeneous/MAPPO_main.py)
- [MAPPO_Continous_Homogeneous/Readme.md](MAPPO_Continous_Homogeneous/Readme.md)
- [MAPPO_Continous_Homogeneous/data/plot_reward.py](MAPPO_Continous_Homogeneous/data/plot_reward.py)
- [MAPPO_Continous_Homogeneous/normalization.py](MAPPO_Continous_Homogeneous/normalization.py)
- [MAPPO_Continous_Homogeneous/replay_buffer.py](MAPPO_Continous_Homogeneous/replay_buffer.py)
- [MATD3_Continous/main/main_evaluate.py](MATD3_Continous/main/main_evaluate.py)
- [MATD3_Continous/main/main_parameters.py](MATD3_Continous/main/main_parameters.py)
- [MATD3_Continous/main/main_train.py](MATD3_Continous/main/main_train.py)

</details>



This document describes the evaluation procedures and performance metrics used to assess trained multi-agent reinforcement learning policies across all algorithm implementations in the repository. The evaluation pipeline loads trained model checkpoints, executes episodes with deterministic or stochastic policies, and computes statistical performance measures.

For information about the training process that produces these models, see [Training Pipeline](#3.1). For visualization tools used during evaluation, see [Visualization and Rendering](#3.3).

---

## Purpose and Scope

The evaluation system provides standardized methods for:
- Loading trained model checkpoints from disk
- Running episodes in evaluation mode (with or without rendering)
- Collecting episode rewards and step counts
- Computing statistical performance measures (mean, standard deviation, min, max)
- Writing evaluation reward history to CSV files during training
- Plotting learning curves from CSV data using `plot_reward.py`

All four MARL implementations (MADDPG, MATD3, HAPPO, MAPPO) follow similar evaluation patterns but with algorithm-specific variations in model loading and policy execution.

Evaluation occurs in two distinct contexts:
- **Training-time evaluation**: Periodic calls to `evaluate_policy()` during the training loop, with results written to CSV files
- **Post-training evaluation**: Standalone evaluation scripts that load saved checkpoints and report performance statistics

---

## Evaluation Pipeline Architecture

```mermaid
graph TD
    subgraph "Evaluation Entry Points"
        ME_MADDPG["main_evaluate.py<br/>(MADDPG)"]
        ME_MATD3["main/main_evaluate.py<br/>(MATD3)"]
        ME_HAPPO["HAPPO_evaluate.py<br/>(HAPPO)"]
        ME_MAPPO["MAPPO_evaluate.py<br/>(MAPPO)"]
    end
    
    subgraph "Parameter Configuration"
        PARAMS_MADDPG["main_parameters.py<br/>main_parameters()"]
        PARAMS_MATD3["main/main_parameters.py<br/>main_parameters()"]
        ARGS_HAPPO["argparse<br/>parser.parse_args()"]
        ARGS_MAPPO["argparse<br/>parser.parse_args()"]
    end
    
    subgraph "Seed Management"
        SEED["setup_seed(seed)<br/>Reproducibility Control"]
    end
    
    subgraph "Environment Creation"
        GET_ENV["get_env()<br/>Environment Factory"]
        ENV["PettingZoo MPE<br/>parallel_env"]
    end
    
    subgraph "Agent Initialization"
        AGENT_MADDPG["MADDPG(dim_info, ...)<br/>Multi-Agent Controller"]
        AGENT_MATD3["MATD3(dim_info, ...)<br/>Multi-Agent Controller"]
        AGENT_HAPPO["HAPPO_MPE(args)<br/>Multi-Agent Controller"]
        AGENT_MAPPO["MAPPO_MPE(args)<br/>Multi-Agent Controller"]
    end
    
    subgraph "Model Loading"
        LOAD_MADDPG["agent.load_model()<br/>Load from timestamp dir"]
        LOAD_MATD3["agent.load_model()<br/>Load from timestamp dir"]
        LOAD_HAPPO["load_hetero_model()<br/>Per-agent actors"]
        LOAD_MAPPO["agent_n.load_model()<br/>Shared actor"]
    end
    
    subgraph "Evaluation Execution"
        RUNNER_MADDPG["RUNNER(mode='evaluate')"]
        RUNNER_MATD3["RUNNER(mode='evaluate')"]
        EVALUATOR_HAPPO["HAPPO_Evaluator.evaluate()"]
        EVALUATOR_MAPPO["MAPPO_Evaluator.evaluate()"]
    end
    
    subgraph "Episode Loop"
        RUN_EP["run_episode()<br/>Execute single episode"]
        METRICS["Collect: episode_reward,<br/>episode_steps"]
    end
    
    subgraph "Statistical Analysis"
        STATS["Compute: mean, std,<br/>min, max rewards"]
        OUTPUT["Print evaluation results"]
    end
    
    ME_MADDPG --> PARAMS_MADDPG
    ME_MATD3 --> PARAMS_MATD3
    ME_HAPPO --> ARGS_HAPPO
    ME_MAPPO --> ARGS_MAPPO
    
    PARAMS_MADDPG --> SEED
    PARAMS_MATD3 --> SEED
    ARGS_HAPPO --> SEED
    ARGS_MAPPO --> SEED
    
    SEED --> GET_ENV
    GET_ENV --> ENV
    
    ENV --> AGENT_MADDPG
    ENV --> AGENT_MATD3
    ENV --> AGENT_HAPPO
    ENV --> AGENT_MAPPO
    
    AGENT_MADDPG --> LOAD_MADDPG
    AGENT_MATD3 --> LOAD_MATD3
    AGENT_HAPPO --> LOAD_HAPPO
    AGENT_MAPPO --> LOAD_MAPPO
    
    LOAD_MADDPG --> RUNNER_MADDPG
    LOAD_MATD3 --> RUNNER_MATD3
    LOAD_HAPPO --> EVALUATOR_HAPPO
    LOAD_MAPPO --> EVALUATOR_MAPPO
    
    RUNNER_MADDPG --> RUN_EP
    RUNNER_MATD3 --> RUN_EP
    EVALUATOR_HAPPO --> RUN_EP
    EVALUATOR_MAPPO --> RUN_EP
    
    RUN_EP --> METRICS
    METRICS --> STATS
    STATS --> OUTPUT
```

**Evaluation Pipeline Flow**: All algorithms follow a common pattern: load parameters, set seed, create environment, initialize agent, load trained models, run evaluation episodes, and compute statistics.

Sources: [MADDPG_Continous/main_evaluate.py:39-66](), [MATD3_Continous/main/main_evaluate.py:51-84](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:49-114](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:47-89]()

---

## Model Loading Mechanisms

Each algorithm implements model loading differently based on its architecture and checkpoint format.

### Model Loading Implementations

| Algorithm | Load Method | Checkpoint Structure | Key Features |
|-----------|-------------|---------------------|--------------|
| MADDPG | `agent.load_model()` | Per-agent actor/critic `.pth` files | Loads from timestamped directory |
| MATD3 | `agent.load_model()` | Per-agent actor/2 critics `.pth` files | Double Q-network architecture |
| HAPPO | `load_hetero_model()` | Single `.pth` with per-agent state dicts | Heterogeneous agent support |
| MAPPO | `agent_n.load_model()` | Single shared actor `.pth` file | Homogeneous shared policy |

Sources: [MADDPG_Continous/main_evaluate.py:59-61](), [MATD3_Continous/main/main_evaluate.py:77-79](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:115-183](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:84-88]()

### HAPPO Heterogeneous Model Loading

```mermaid
graph LR
    subgraph "Model File Structure"
        PTH["actor_*.pth file"]
        FORMAT["format: hetero_per_agent_actor_v2"]
        AGENTS["agents: [list of agent IDs]"]
        STATE_DICT["actor_state_dict_by_agent:<br/>{agent_id: state_dict}"]
    end
    
    subgraph "Loading Process"
        CHECK["Check format:<br/>isinstance(data, dict)"]
        HETERO["If actor_state_dict_by_agent:<br/>Load per-agent"]
        LEGACY["Else: Legacy format,<br/>copy to all agents"]
    end
    
    subgraph "Agent-Specific Loading"
        BUILD["_build_hetero_if_needed()"]
        LOAD_ADV0["agents['adversary_0']<br/>.actor.load_state_dict()"]
        LOAD_ADV1["agents['adversary_1']<br/>.actor.load_state_dict()"]
        LOAD_AGENT["agents['agent_0']<br/>.actor.load_state_dict()"]
    end
    
    subgraph "Validation"
        VERIFY["Verify all agents loaded"]
        WARN["Warn if missing agents"]
    end
    
    PTH --> CHECK
    CHECK --> HETERO
    CHECK --> LEGACY
    
    HETERO --> BUILD
    BUILD --> LOAD_ADV0
    BUILD --> LOAD_ADV1
    BUILD --> LOAD_AGENT
    
    LOAD_ADV0 --> VERIFY
    LOAD_ADV1 --> VERIFY
    LOAD_AGENT --> VERIFY
    
    VERIFY --> WARN
```

**HAPPO Model Loading**: Supports both structured heterogeneous format (per-agent state dicts) and legacy format (shared weights). The `_build_hetero_if_needed()` method ensures individual agent networks exist before loading.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:115-183](), [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:99-125]()

### Model Checkpoint Path Resolution

```python
# MADDPG/MATD3 Model Path Structure
./models/maddpg_models/{timestamp}_agent_{id}_actor.pth
./models/maddpg_models/{timestamp}_agent_{id}_critic.pth

./models/matd3_models/{timestamp}_agent_{id}_actor.pth
./models/matd3_models/{timestamp}_agent_{id}_critic_1.pth  # Double Q-network
./models/matd3_models/{timestamp}_agent_{id}_critic_2.pth

# HAPPO Model Path Structure
./models/{timestamp}/HAPPO_actor_env_{env_name}_number_{N}_seed_{seed}_step_{K}k.pth

# MAPPO Model Path Structure
./models/{timestamp}/MAPPO_actor_env_{env_name}_number_{N}_seed_{seed}_step_{K}k.pth
```

Sources: [MADDPG_Continous/main_evaluate.py:45-48](), [MATD3_Continous/main/main_evaluate.py:56-59](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:129-136]()

---

## Episode Execution

### Evaluation Loop Structure

```mermaid
graph TD
    subgraph "Evaluation Configuration"
        CONFIG["evaluate_episodes: N<br/>episode_limit: max_steps<br/>render_mode: human/None"]
    end
    
    subgraph "Episode Loop"
        START["for episode in range(N)"]
        RESET["obs_dict = env.reset()"]
        RNN_RESET["if use_rnn:<br/>reset_rnn_hidden()"]
    end
    
    subgraph "Step Loop"
        STEP_START["for step in range(episode_limit)"]
        CHOOSE["choose_action(obs_dict,<br/>evaluate=True)"]
        DETERMINISTIC["Use deterministic policy<br/>(no exploration noise)"]
        ENV_STEP["env.step(actions_dict)"]
        COLLECT["Collect: rewards_dict,<br/>terminated_dict, truncated_dict"]
        RENDER["if render_mode=='human':<br/>env.render()"]
    end
    
    subgraph "Episode Termination"
        CHECK_DONE["Check: any(terminated)<br/>or any(truncated)<br/>or len(agents)==0"]
        BREAK["break if done"]
        ACCUMULATE["episode_reward += sum(rewards)"]
    end
    
    subgraph "Episode Metrics"
        RETURN["return (episode_reward,<br/>episode_step + 1)"]
    end
    
    CONFIG --> START
    START --> RESET
    RESET --> RNN_RESET
    RNN_RESET --> STEP_START
    
    STEP_START --> CHOOSE
    CHOOSE --> DETERMINISTIC
    DETERMINISTIC --> ENV_STEP
    ENV_STEP --> COLLECT
    COLLECT --> RENDER
    
    RENDER --> CHECK_DONE
    CHECK_DONE --> BREAK
    CHECK_DONE --> ACCUMULATE
    ACCUMULATE --> STEP_START
    
    BREAK --> RETURN
```

**Episode Execution Flow**: Episodes run with deterministic policies (`evaluate=True`) to assess learned behavior without exploration noise. RNN hidden states are reset between episodes if using recurrent networks.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:218-250](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:119-146]()

### Deterministic vs Stochastic Policy Execution

During evaluation, the `evaluate=True` flag triggers deterministic action selection:

**HAPPO/MAPPO Policy Selection:**
```python
# In choose_action() method
if evaluate:
    action = mu.detach().cpu().numpy()[0]  # Use mean of Gaussian
else:
    action = dist.sample().detach().cpu().numpy()[0]  # Sample from distribution
```

This removes exploration noise to assess the learned policy's true performance.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:229](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:125]()

---

## Performance Metrics

### Primary Metrics Collected

```mermaid
graph LR
    subgraph "Per-Episode Metrics"
        EP_REWARD["episode_reward<br/>Sum of all agent rewards<br/>across episode"]
        EP_STEPS["episode_steps<br/>Number of timesteps<br/>until termination"]
    end
    
    subgraph "Accumulation"
        REWARDS_LIST["all_rewards = []"]
        STEPS_LIST["episode_steps = []"]
    end
    
    subgraph "Computed Statistics"
        MEAN_R["mean(all_rewards)"]
        STD_R["std(all_rewards)"]
        MAX_R["max(all_rewards)"]
        MIN_R["min(all_rewards)"]
        MEAN_S["mean(episode_steps)"]
    end
    
    subgraph "Output Format"
        PRINT["Print formatted results:<br/>Environment, Agents, Episodes,<br/>Statistics"]
    end
    
    EP_REWARD --> REWARDS_LIST
    EP_STEPS --> STEPS_LIST
    
    REWARDS_LIST --> MEAN_R
    REWARDS_LIST --> STD_R
    REWARDS_LIST --> MAX_R
    REWARDS_LIST --> MIN_R
    STEPS_LIST --> MEAN_S
    
    MEAN_R --> PRINT
    STD_R --> PRINT
    MAX_R --> PRINT
    MIN_R --> PRINT
    MEAN_S --> PRINT
```

**Metrics Collection**: Each episode produces a cumulative reward and step count. Statistical measures are computed across all evaluation episodes to assess policy performance and variance.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:185-216](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:91-116]()

### Evaluation Output Example

```
==================================================
评估结果 (Evaluation Results)
==================================================
环境 (Environment): simple_tag_v3
智能体列表 (Agents): ['adversary_0', 'adversary_1', 'adversary_2', 'agent_0']
评估回合数 (Episodes): 5
平均奖励 (Mean Reward): -78.5400 ± 15.2300
平均步数 (Mean Steps): 42.60
最大奖励 (Max Reward): -45.2100
最小奖励 (Min Reward): -102.3400
==================================================
```

This output format appears in HAPPO evaluation results and provides comprehensive performance summary.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:205-216]()

---

## Training-Time Evaluation and CSV Recording

HAPPO and MAPPO record evaluation performance throughout training. After each `evaluate_freq` environment steps, `evaluate_policy()` runs several rollouts in evaluation mode, averages the rewards, appends the result to `self.evaluate_rewards`, and saves the current model checkpoint. After training finishes, `save_rewards_to_csv()` writes the full history to disk.

### Training-Time Evaluation Flow

**`Runner_MAPPO_MPE.evaluate_policy()` / `Runner_HAPPO_MPE.evaluate_policy()` and `save_rewards_to_csv()`**

```mermaid
sequenceDiagram
    participant "run()" as RUN
    participant "evaluate_policy()" as EVAL
    participant "run_episode_mpe(evaluate=True)" as EP
    participant "evaluate_rewards[]" as REWARDS
    participant "save_rewards_to_csv()" as CSV

    RUN->>EVAL: "every evaluate_freq steps"
    loop "evaluate_times iterations"
        EVAL->>EP: "run_episode_mpe(evaluate=True)"
        EP-->>EVAL: "episode_reward"
    end
    EVAL->>EVAL: "avg = sum / evaluate_times"
    EVAL->>REWARDS: "append(avg)"
    EVAL->>EVAL: "print total_steps + evaluate_reward"
    EVAL->>EVAL: "save_model(checkpoint)"

    RUN->>CSV: "after training loop ends"
    CSV->>CSV: "write Steps, Reward columns"
    CSV-->>RUN: "CSV file written"
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:163-192](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:95-125]()

### CSV Output Format

CSV files are written to the `data/` subdirectory within each algorithm's module. Each row represents one `evaluate_policy()` call.

| Column | Type | Description |
|--------|------|-------------|
| `Steps` | int | Total environment steps elapsed at time of evaluation |
| `Reward` | float | Average episode reward across `evaluate_times` rollouts |

**File naming convention:**

```
{algorithm}_rewards_{env_name}_n{number}_s{seed}_{timestamp}.csv

Examples:
  happo_rewards_simple_tag_v3_n1_s23_2025-09-24_20-12.csv
  mappo_rewards_simple_spread_v3_n2_s23_2025-09-23_03-19.csv
```

The fields embedded in the filename match the training configuration: `n{number}` is the agent count, `s{seed}` is the random seed, and `{timestamp}` matches the checkpoint directory timestamp.

Terminal output during training follows this format:
```
total_steps:5000    evaluate_reward:-78.54
total_steps:10000   evaluate_reward:25.52
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:181-192](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:113-125](), [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py:39](), [MAPPO_Continous_Homogeneous/data/plot_reward.py:34]()

---

## Learning Curve Visualization

Each algorithm module includes a `data/plot_reward.py` script that reads CSV files and produces learning curve plots.

### `plot_reward.py` — Chart Structure

**`plot_rewards()` function in `data/plot_reward.py`**

```mermaid
graph TD
    A["plot_rewards(file_path, data_dir, show, save)"]
    B["Locate CSV: glob for latest file\nor use file_path arg"]
    C["pd.read_csv(file_path)"]
    D["Parse filename parts:\nalgorithm, env_name, seed"]
    E["plt.plot(df['Steps'], df['Reward'])"]
    F["axhline: avg_reward (red dashed)"]
    G["df['MA'] = df['Reward'].rolling(window)"]
    H["plt.plot(df['Steps'], df['MA']) (green)"]
    I["axhline: final_rewards avg of tail 5 (purple)"]
    J["stats text box: Max, Min, Std"]
    K["plt.savefig(png_path)"]
    L["plt.show()"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

### Chart Elements

| Element | Color | Description |
|---------|-------|-------------|
| Raw reward curve | Default matplotlib | `df['Reward']` vs `df['Steps']` with markers |
| Mean line | Red dashed | `df['Reward'].mean()` — horizontal reference |
| Moving average | Green solid | Rolling mean with dynamic window (`len(df)//10`, clamped to 3–10) |
| Final performance | Purple dotted | Mean of last 5 reward values |
| Statistics box | Wheat background | Max, Min, Std printed in top-left corner |

### Running the Plotter

```bash
# HAPPO — from HAPPO-MAPPO_Continous_Heterogeneous/
python data/plot_reward.py --file data/happo_rewards_simple_tag_v3_n1_s23_2025-09-24_20-12.csv

# MAPPO — from MAPPO_Continous_Homogeneous/
python data/plot_reward.py --file data/mappo_rewards_simple_spread_v3_n2_s23_2025-09-23_03-19.csv

# Options
python data/plot_reward.py --no-show   # Save only, do not display
python data/plot_reward.py --no-save   # Display only, do not save
```

Output PNGs are saved in the same `data/` directory:
```
{algorithm}_learning_curve_{env_name}_s{seed}.png
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py:11-123](), [MAPPO_Continous_Homogeneous/data/plot_reward.py:7-95]()

---

## Statistical Analysis Methods

### Metric Computation

The repository uses NumPy for statistical analysis across evaluation episodes:

```python
# Statistical measures computed
avg_reward = np.mean(all_rewards)
std_reward = np.std(all_rewards)
max_reward = np.max(all_rewards)
min_reward = np.min(all_rewards)
avg_steps = np.mean(episode_steps)
```

These statistics quantify:
- **Mean Reward**: Expected policy performance
- **Standard Deviation**: Policy consistency/variance
- **Max/Min Reward**: Performance bounds
- **Mean Steps**: Episode length (task completion efficiency)

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:202-215](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:105-115]()

### Reward Aggregation Strategy

| Strategy | Implementation | Use Case |
|----------|----------------|----------|
| Sum of agent rewards per step | `sum(rewards_dict.values())` | Total system reward per step |
| Cumulative episode return | `episode_reward += step_reward` | Episode-level metric |

The standard approach across all algorithms sums all agent rewards at each timestep, then accumulates across the episode. No per-agent reward tracking is done in post-training evaluation; individual agent performance requires inspecting raw `rewards_dict` entries.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:235](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:131]()

---

## Evaluation Modes and Configurations

### Render Mode Options

All evaluation scripts support three rendering modes:

| Mode | Description | Performance Impact | Use Case |
|------|-------------|-------------------|----------|
| `"None"` | No rendering | Fast | Batch evaluation |
| `"rgb_array"` | Off-screen rendering | Medium | Video recording |
| `"human"` | On-screen visualization | Slow | Interactive inspection |

Rendering is controlled via command-line argument:
```python
parser.add_argument("--render_mode", type=str, default="human",
                   help="渲染模式 (human, rgb_array, None)")
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:272-273](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:164-165]()

### Evaluation Episode Configuration

```mermaid
graph TD
    subgraph "Configuration Parameters"
        MODEL["--model_step: K<br/>Model checkpoint to load"]
        TIMESTAMP["--timestamp: YYYY-MM-DD_HH-MM<br/>Model directory"]
        EPISODES["--evaluate_episodes: N<br/>Number of episodes"]
        LIMIT["--episode_limit: max_steps<br/>Max steps per episode"]
        SEED["--seed: int<br/>Random seed"]
    end
    
    subgraph "Environment Setup"
        ENV_NAME["--env_name: str<br/>PettingZoo environment"]
        NUM_AGENTS["--number/--num_good/<br/>--num_adversaries<br/>Agent counts"]
    end
    
    subgraph "Execution Options"
        RENDER["--render_mode: str<br/>Visualization mode"]
        DEVICE["--device: cpu/cuda/mps<br/>Computation device"]
    end
    
    MODEL --> EXECUTION["Execute Evaluation"]
    TIMESTAMP --> EXECUTION
    EPISODES --> EXECUTION
    LIMIT --> EXECUTION
    SEED --> EXECUTION
    ENV_NAME --> EXECUTION
    NUM_AGENTS --> EXECUTION
    RENDER --> EXECUTION
    DEVICE --> EXECUTION
```

**Configuration Options**: Evaluation scripts use argparse for flexible configuration. Key parameters include model selection (timestamp + step), episode count, and rendering mode.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:252-301](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:148-191]()

### Typical Evaluation Command

```bash
# HAPPO Evaluation Example
python HAPPO_evaluate.py \
    --env_name simple_tag_v3 \
    --timestamp 2025-09-24_20-12 \
    --model_step 410 \
    --evaluate_episodes 5 \
    --render_mode human \
    --seed 23

# MATD3 Evaluation Example  
cd main
python main_evaluate.py
# (Uses hardcoded timestamp in file: load_timestamp = "2025-09-21_19-46")
```

HAPPO/MAPPO use command-line arguments, while MADDPG/MATD3 use hardcoded timestamps in evaluation scripts.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:252-306](), [MATD3_Continous/main/main_evaluate.py:58]()

---

## Algorithm-Specific Evaluation Features

### MADDPG/MATD3: Runner-Based Evaluation

MADDPG and MATD3 use a `RUNNER` class with mode-switching:

```python
# Evaluation mode initialization
runner = RUNNER(agent, env, args, device, mode='evaluate')
runner.evaluate()  # Calls evaluate method instead of train
```

The runner encapsulates episode execution logic and can be configured for either training or evaluation mode.

Sources: [MADDPG_Continous/main_evaluate.py:64-65](), [MATD3_Continous/main/main_evaluate.py:82-83]()

### HAPPO/MAPPO: Evaluator Classes

HAPPO and MAPPO use dedicated evaluator classes:

```python
# Evaluator initialization
evaluator = HAPPO_Evaluator(args)  # or MAPPO_Evaluator(args)

# Includes model loading in __init__
if args.model_step > 0:
    self.load_hetero_model()  # HAPPO
    # or agent_n.load_model()  # MAPPO

# Run evaluation
evaluator.evaluate()
```

The evaluator pattern encapsulates all evaluation logic (initialization, loading, execution, statistics) in a single class.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:49-114](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:47-89]()

### RNN State Management

For algorithms using recurrent networks (`use_rnn=True`), hidden states are reset between episodes:

```python
# In run_episode() method
if self.args.use_rnn:
    self.agent_n.reset_rnn_hidden()

# Then proceed with episode
for episode_step in range(self.args.episode_limit):
    actions_dict, _ = self.agent_n.choose_action(obs_dict, evaluate=True)
    # ...
```

This ensures each episode starts with clean hidden states for fair evaluation.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:223-225]()

---

## Comparison Across Implementations

### Evaluation and Recording Feature Matrix

| Feature | MADDPG | MATD3 | HAPPO | MAPPO |
|---------|--------|-------|-------|-------|
| **Eval entry point** | `main_evaluate.py` | `main/main_evaluate.py` | `HAPPO_evaluate.py` | `MAPPO_evaluate.py` |
| **Model loading** | `agent.load_model()` | `agent.load_model()` | `load_hetero_model()` | `agent_n.load_model()` |
| **Timestamp config** | Hardcoded in script | Hardcoded in script | CLI `--timestamp` | CLI `--timestamp` |
| **Evaluator pattern** | `RUNNER(mode='evaluate')` | `RUNNER(mode='evaluate')` | `HAPPO_Evaluator` class | `MAPPO_Evaluator` class |
| **Deterministic policy** | Via runner mode | Via runner mode | `evaluate=True` flag | `evaluate=True` flag |
| **Statistics output** | Via runner | Via runner | In evaluator class | In evaluator class |
| **CSV recording during training** | No | No | `save_rewards_to_csv()` | `save_rewards_to_csv()` |
| **Learning curve plotter** | No | No | `data/plot_reward.py` | `data/plot_reward.py` |
| **RNN support** | No | No | Yes (optional) | Yes (optional) |
| **Heterogeneous agents** | No | No | Yes | No |

Sources: [MADDPG_Continous/main_evaluate.py](), [MATD3_Continous/main/main_evaluate.py](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py]()

### Seed Management in Evaluation

All implementations support seed configuration for reproducible evaluation:

```python
# Seed setup function (shared pattern)
def setup_seed(seed):
    if seed is None:
        print("No fixed seed set, using random seed")
        return
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
```

Seeds control:
- PyTorch network initialization (though networks are loaded from checkpoints)
- NumPy random operations
- Environment randomness
- Python's random module

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:8-16](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:8-16](), [MATD3_Continous/main/main_parameters.py:7-27](), [MADDPG_Continous/main_parameters.py:7-27]()

---

## Best Practices

### Recommended Evaluation Configuration

For reliable performance assessment:

1. **Use Fixed Seed**: Set `--seed 23` for reproducible results
2. **Multiple Episodes**: Use at least 5-10 episodes for statistical significance
3. **Deterministic Policy**: Ensure `evaluate=True` to disable exploration
4. **Appropriate Episode Limit**: Match training configuration (e.g., 50-100 steps)
5. **Disable Rendering for Metrics**: Use `render_mode=None` for faster batch evaluation

### Common Evaluation Workflow

```bash
# 1. Identify trained model
ls models/{algorithm}_models/  # Find timestamp directory

# 2. Run evaluation with statistics
python {ALGORITHM}_evaluate.py \
    --timestamp 2025-09-24_20-12 \
    --model_step 410 \
    --evaluate_episodes 10 \
    --render_mode None \
    --seed 23

# 3. Review printed statistics
# Mean reward, std, min, max, mean steps

# 4. Visual inspection (optional)
python {ALGORITHM}_evaluate.py \
    --timestamp 2025-09-24_20-12 \
    --model_step 410 \
    --evaluate_episodes 1 \
    --render_mode human \
    --seed 23
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:252-306](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:148-196]()

---

# Page: Visualization and Rendering

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MATD3_Continous/envs/replace_simple_env.py](MATD3_Continous/envs/replace_simple_env.py)
- [MATD3_Continous/envs/replace_simple_tag.py](MATD3_Continous/envs/replace_simple_tag.py)
- [MATD3_Continous/main/main_evaluate_save_render2gif.py](MATD3_Continous/main/main_evaluate_save_render2gif.py)
- [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py](RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py)
- [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py](RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py)
- [RL_Learning-main/scripts/render.py](RL_Learning-main/scripts/render.py)

</details>



This page covers the two independent visualization subsystems in the repository: the `Render` class used by foundational RL algorithms to draw grid world state, and the GIF rendering pipeline used by MATD3 to record evaluation episodes as animated files. For the foundational RL algorithms that consume `Render`, see [Dynamic Programming Methods](#4.1), [Monte Carlo Methods](#4.2), and [Temporal Difference Learning](#4.3). For the evaluation loop that GIF rendering attaches to, see [Evaluation and Metrics](#3.2).

---

## Grid World Visualization — the `Render` Class

The `Render` class ([RL_Learning-main/scripts/render.py:9-348]()) is a Matplotlib-based renderer for the `GridEnv` grid world. It is instantiated automatically by `GridEnv` and stored as `env.render_`. Foundational RL solver classes (e.g. `class_value_iteration`, `class_policy_iteration`) call its drawing methods to annotate cells with policy arrows and state values after an algorithm converges.

### Lazy Initialization Design

The figure and axes are not created in `__init__`. Instead, every public drawing method calls `_ensure_axes()` first, which creates the figure on first use. This prevents a blank figure from appearing when scripts call `plt.show()` for unrelated plots before drawing is complete.

| Field | Set in `__init__` | Set in `_ensure_axes` |
|---|---|---|
| `self.fig` | `None` (or from `ax`) | `plt.figure(...)` |
| `self.ax` | `None` (or caller-supplied) | `fig.add_subplot(111)` |
| `self._inited` | `False` | `True` |
| `self.agent` (Arrow patch) | `None` | Off-screen Arrow |
| Forbidden/target patches | — | Added to axes |

[RL_Learning-main/scripts/render.py:27-111]()

**`_ensure_axes` grid setup:**
- x increases rightward; y increases downward (matches grid index convention)
- Major ticks draw the grid lines; minor ticks label cell indices at centers
- Forbidden cells rendered in amber (`#EDB120`); target cell in dark turquoise

### Drawing Primitives

| Method | What it draws | Key parameters |
|---|---|---|
| `fill_block(pos, color)` | Colored rectangle in a cell | `pos` = lower-left grid coord |
| `draw_circle(pos, radius, color, fill)` | Circle centered in a cell | `radius` in data units |
| `draw_action(pos, toward, color, radius)` | Arrow if `toward ≠ [0,0]`; hollow circle otherwise | `toward` = `(dx, dy)` vector |
| `draw_random_line(pos1, pos2)` | Line with small random offset between cell centers | Used for trajectory traces |
| `write_word(pos, word, color, y_offset, size_discount, x_offset)` | Text centered in a cell | `size_discount` scales font relative to grid size |

[RL_Learning-main/scripts/render.py:113-205]()

**Usage pattern in solver classes:**

```
# After convergence, annotate each cell with its policy and state value:
env.render_.draw_action(pos=env.state2pos(state),
                        toward=policy * 0.4 * env.action_to_direction[action],
                        radius=policy * 0.1)

env.render_.write_word(pos=env.state2pos(state),
                       word=str(round(state_value[state], 1)),
                       y_offset=0.25, size_discount=0.7)
```

[RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:94-106]()

### Trajectory Recording and Animation

`upgrade_agent(pos, action, next_pos)` appends one step to `self.trajectory` as a `(pos, action, next_pos)` tuple. This list is consumed by two methods:

- `draw_episode()` — draws all trajectory lines immediately in a single static frame
- `save_video(name)` — animates the trajectory using `matplotlib.animation.FuncAnimation`, saving to `name.mp4`

The `animate(i)` method removes the previous `self.agent` Arrow/Circle patch and adds a new one at `trajectory[i]`, then draws a random line from the current to the next position.

[RL_Learning-main/scripts/render.py:270-311]()

### Lifecycle Methods

| Method | Purpose |
|---|---|
| `show_frame(t, block)` | Displays the figure; `block=True` waits for window close; `block=False` uses `plt.pause(t)` |
| `save_frame(name)` | Saves the figure to `name.jpg` |
| `save_video(name)` | Saves `self.trajectory` animation to `name.mp4` |
| `plot_title(title)` | Sets `ax.set_title(title)` |
| `close_frame()` | Calls `plt.close(self.fig)` and resets all state |

[RL_Learning-main/scripts/render.py:219-326]()

### Class Structure Diagram

**`Render` class — methods and data flow**

```mermaid
flowchart TD
    subgraph "Render [render.py]"
        INIT["__init__(target, forbidden, size, ax)"]
        ENSURE["_ensure_axes()"]
        FILL["fill_block(pos, color)"]
        CIRCLE["draw_circle(pos, radius, color, fill)"]
        ACTION["draw_action(pos, toward, color, radius)"]
        WORD["write_word(pos, word, ...)"]
        LINE["draw_random_line(pos1, pos2)"]
        UPGD["upgrade_agent(pos, action, next_pos)"]
        TRAJ["self.trajectory []"]
        SHOW["show_frame(t, block)"]
        SAVEF["save_frame(name)"]
        SAVEV["save_video(name)"]
        ANIM["animate(i)"]
        DRAW_EP["draw_episode()"]
    end

    INIT -->|"lazy"| ENSURE
    FILL --> ENSURE
    CIRCLE --> ENSURE
    ACTION --> ENSURE
    WORD --> ENSURE
    LINE --> ENSURE

    UPGD --> TRAJ
    TRAJ --> SAVEV
    TRAJ --> DRAW_EP
    SAVEV --> ANIM
    ANIM --> LINE

    ENSURE -->|"creates fig/ax, patches"| INIT
    SHOW -->|"plt.pause / plt.show"| ENSURE
    SAVEF -->|"fig.savefig"| ENSURE
```

Sources: [RL_Learning-main/scripts/render.py:1-348]()

---

### How Solvers Call `Render`

**Policy/Value solver rendering call chain**

```mermaid
sequenceDiagram
    participant S as "class_value_iteration / class_policy_iteration"
    participant E as "GridEnv"
    participant R as "Render (env.render_)"
    participant MPL as "matplotlib"

    S->>S: "run value_iteration_new() / policy_iteration()"
    S->>S: "show_policy()"
    loop "for each state, action"
        S->>E: "env.state2pos(state)"
        S->>R: "draw_action(pos, toward, radius)"
        R->>MPL: "ax.add_patch(Arrow)"
    end
    S->>S: "show_state_value(state_value)"
    loop "for each state"
        S->>E: "env.state2pos(state)"
        S->>R: "write_word(pos, word, y_offset)"
        R->>MPL: "ax.text(...)"
    end
    S->>E: "env.render(block=True)"
    E->>R: "show_frame(block=True)"
    R->>MPL: "plt.show(block=True)"
```

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:94-106](), [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:125-137](), [RL_Learning-main/scripts/render.py:219-259]()

---

## MARL GIF Rendering — MATD3

The MATD3 algorithm includes a dedicated script for recording evaluation episodes as GIF files: `MATD3_Continous/main/main_evaluate_save_render2gif.py`. This is distinct from the standard `main_evaluate.py` script.

### Components

| Component | Role |
|---|---|
| `RecordingRunner` | Subclass of `RUNNER`; overrides `evaluate()` to collect rendered frames |
| `SimpleEnv.render()` | PettingZoo environment render method returning RGB numpy arrays |
| `imageio.mimsave()` | Converts the frame list to a GIF file |
| `args.render_mode = "rgb_array"` | Switches the environment to return pixel arrays instead of displaying a window |

[MATD3_Continous/main/main_evaluate_save_render2gif.py:55-103]()

### Frame Capture Pipeline

The `RecordingRunner.evaluate()` method ([MATD3_Continous/main/main_evaluate_save_render2gif.py:56-103]()) works as follows:

1. Creates environment with `render_mode="rgb_array"`
2. Before each episode step, calls `self.env.render()` — this returns a `(H, W, 3)` numpy array
3. Appends non-`None` frames to a `frames` list
4. After all episodes finish, passes `frames` to `imageio.mimsave(gif_path, frames, fps=10)`

The output GIF is saved to `MATD3_Continous/plot/<env_name>_matd3_demo.gif`.

### `SimpleEnv.render()` Mode Behavior

The `render()` method in `SimpleEnv` ([MATD3_Continous/envs/replace_simple_env.py:283-329]()) supports two modes:

| `render_mode` | Behavior | Return value |
|---|---|---|
| `"rgb_array"` | Calls `draw()`, reads pygame surface via `pygame.surfarray.pixels3d`, transposes axes | `np.ndarray` of shape `(H, W, 3)` |
| `"human"` | Calls `draw()`, calls `pygame.display.flip()`, ticks clock | `None` |
| `None` | Issues a warning | `None` |

[MATD3_Continous/envs/replace_simple_env.py:283-329]()

### GIF Rendering Pipeline Diagram

**GIF recording — classes and data flow**

```mermaid
flowchart LR
    subgraph "main_evaluate_save_render2gif.py"
        ARGS["main_parameters()\nrender_mode=rgb_array"]
        GETENV["get_env(env_name, ep_len, render_mode)"]
        AGENT["MATD3.load_model()"]
        RR["RecordingRunner.evaluate()"]
        FRAMES["frames: list[np.ndarray]"]
        MIMSAVE["imageio.mimsave(gif_path, frames, fps=10)"]
    end

    subgraph "MATD3_Continous/envs"
        ENV["SimpleEnv.render()"]
        DRAW["SimpleEnv.draw()"]
        SURF["pygame.surfarray.pixels3d(screen)"]
    end

    ARGS --> GETENV
    GETENV --> ENV
    AGENT --> RR
    ENV --> RR
    RR -->|"env.render() each step"| ENV
    ENV --> DRAW
    DRAW --> SURF
    SURF -->|"transposed H,W,3 array"| RR
    RR --> FRAMES
    FRAMES --> MIMSAVE
    MIMSAVE -->|"plot/env_name_matd3_demo.gif"| GIF["GIF file"]
```

Sources: [MATD3_Continous/main/main_evaluate_save_render2gif.py:1-150](), [MATD3_Continous/envs/replace_simple_env.py:283-329]()

---

## Configuring a GIF Render Run

Key settings in `main_evaluate_save_render2gif.py` that control the output:

| Variable | Location | Purpose |
|---|---|---|
| `args.render_mode` | [line 117]() | Must be `"rgb_array"` to capture frames |
| `args.episode_num` | [line 118]() | Number of episodes to record |
| `load_timestamp` | [line 112]() | Selects which saved model checkpoint to load |
| `fps=10` | [line 148]() | Frame rate of the output GIF |
| `gif_path` | [line 146]() | Output path: `plot/<env_name>_matd3_demo.gif` |

[MATD3_Continous/main/main_evaluate_save_render2gif.py:105-149]()

---

## Summary: Two Rendering Systems

```mermaid
flowchart TD
    subgraph "Foundational RL [RL_Learning-main]"
        R["Render [render.py]"]
        R1["draw_action()"]
        R2["write_word()"]
        R3["show_frame() / save_frame() / save_video()"]
        R --> R1
        R --> R2
        R --> R3
    end

    subgraph "MARL [MATD3_Continous]"
        RR2["RecordingRunner [main_evaluate_save_render2gif.py]"]
        SE["SimpleEnv.render() [replace_simple_env.py]"]
        IM["imageio.mimsave()"]
        RR2 --> SE
        SE -->|"rgb_array frame"| RR2
        RR2 --> IM
    end

    GE["GridEnv.render_"] --> R
    ALGO["DP / MC / TD solvers"] --> R1
    ALGO --> R2
    ALGO --> R3

    MATD3["MATD3 agent"] --> RR2
```

Sources: [RL_Learning-main/scripts/render.py:1-375](), [MATD3_Continous/main/main_evaluate_save_render2gif.py:1-150](), [MATD3_Continous/envs/replace_simple_env.py:283-329]()

---

# Page: Foundational Reinforcement Learning

# Foundational Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



This document covers the **RL_Learning-main** educational module, which implements fundamental reinforcement learning algorithms from dynamic programming through deep RL methods. This module serves as the pedagogical foundation for understanding the multi-agent algorithms documented elsewhere in the repository.

For production-ready multi-agent implementations, see [Multi-Agent Reinforcement Learning Algorithms](#2). For environment details specific to MARL, see [PettingZoo Multi-Particle Environments](#5.2).

## Purpose and Scope

The RL_Learning-main module provides **hands-on implementations** of classical RL algorithms across 10 chapters, progressing from model-based methods (Value Iteration, Policy Iteration) to model-free approaches (Monte Carlo, TD Learning) and culminating in function approximation and deep RL. All algorithms are tested on a custom **Grid World environment** with visualization capabilities.

**Key characteristics:**
- **Educational focus**: Code emphasizes clarity and pedagogical progression over performance
- **Unified testbed**: Single `GridEnv` environment used across all chapters for consistent comparison
- **Visualization**: Built-in rendering system for policies, state values, and agent trajectories
- **Self-contained**: Each chapter implements algorithms independently with minimal cross-dependencies

The module is based on Professor Shiyu Zhao's reinforcement learning course at Westlake University and follows the textbook "Mathematical Foundation of Reinforcement Learning."

Sources: [RL_Learning-main/README.md:1-274]()

## Module Architecture

The RL_Learning-main module is organized into chapter-specific directories with shared infrastructure components:

```
RL_Learning-main/scripts/
├── grid_env.py          # GridEnv environment class
├── solver.py            # Solve base class with common utilities
├── render.py            # Render visualization engine
├── model.py             # Neural network definitions
├── Chapter4_Value iteration and Policy iteration/
├── Chapter5_Monte Carlo Methods/
│   ├── MC_Basic.py
│   ├── MC_Exploring_Starts.py
│   └── MC_epsilon_greedy.py
├── Chapter6_Stochastic_approximation/
├── Chapter7_Temporal-Difference learning/
│   ├── 1.Sarsa.py
│   ├── 2.n-step Sarsa.py
│   └── 3.Q-learning.py
├── Chapter8_Value Function Approximaton/
├── Chapter9_Policy Gradient/
└── Chapter10_Actor Critic/
```

**Design pattern**: Each algorithm script is self-contained and follows a common structure:
1. Import `grid_env` and optionally `solver` from parent directory using `sys.path.append("..")`
2. Define algorithm-specific class inheriting core methods from `Solve` or implementing independently
3. Initialize `GridEnv` with specific parameters (size, target, forbidden zones)
4. Execute algorithm and visualize results using `show_policy()`, `show_state_value()`, `render()`

Sources: [RL_Learning-main/README.md:23-40](), [RL_Learning-main/scripts/solver.py:16-31]()

## Core Infrastructure Components

### GridEnv Class

The `GridEnv` class implements a Gymnasium-compatible grid world environment where an agent navigates to a target while avoiding obstacles:

**Grid World Coordinate System**:
```
Rows × Columns
--------> +x (columns)
|
|
v  +y (rows)
```

**Key attributes**:
- `size`: Grid dimension (e.g., 5×5 grid)
- `target_location`: Goal position as `np.ndarray([x, y])`
- `forbidden_location`: List of obstacle positions
- `action_space`: `spaces.Discrete(5)` for {up, right, down, left, stay}
- `Psa`: State transition probability tensor `[state, action, next_state]`
- `Rsa`: Reward probability tensor `[state, action, reward_index]`
- `reward_list`: Reward values indexed as `[other, target, forbidden, overflow]`

**State representation**: States are numbered sequentially: `state = row * size + col`. Conversion methods:
- `state2pos(state)`: Returns `np.ndarray([col, row])`
- `pos2state(pos)`: Returns `pos[1] * size + pos[0]`

**Reward structure**: Configurable via `reward_list` parameter (default `[0, 1, -10, -10]`):
- Index 0: Normal movement reward
- Index 1: Reaching target reward
- Index 2: Entering forbidden zone penalty
- Index 3: Hitting boundary penalty

Sources: [RL_Learning-main/scripts/grid_env.py:32-97](), [RL_Learning-main/scripts/grid_env.py:137-207]()

### Solve Base Class

The `Solve` class in [RL_Learning-main/scripts/solver.py]() provides common utilities and algorithm implementations:

**Core data structures**:
```python
self.state_value: np.ndarray  # Shape: (state_space_size,)
self.qvalue: np.ndarray       # Shape: (state_space_size, action_space_size)
self.policy: np.ndarray       # Shape: (state_space_size, action_space_size)
self.mean_policy: np.ndarray  # Uniform random policy
```

**Key methods**:
- `policy_evaluation(policy, tolerance, steps)`: Iterative Bellman equation solver
- `policy_improvement(state_value)`: Greedy policy improvement
- `calculate_qvalue(state, action, state_value)`: Q-value computation
- `value_iteration(tolerance, steps)`: Optimal Bellman equation solver
- `policy_iteration(tolerance, steps)`: Policy iteration algorithm
- `obtain_episode(policy, start_state, start_action, length)`: Episode generation
- `show_policy()`, `show_state_value()`: Visualization utilities

**Feature extraction methods** (for function approximation):
- `gfv(fourier, state, ord)`: Get feature vector (polynomial or Fourier basis)
- `gfv_a(fourier, state, action, ord)`: Get feature vector with action

Sources: [RL_Learning-main/scripts/solver.py:16-98](), [RL_Learning-main/scripts/solver.py:422-485]()

## Algorithm Implementation Hierarchy

The following diagram maps the pedagogical progression from model-based to model-free algorithms, showing inheritance and code reuse patterns:

**Algorithm Progression and Code Dependencies**

```mermaid
graph TB
    GridEnv["GridEnv<br/>(grid_env.py)"]
    Solve["Solve base class<br/>(solver.py)"]
    
    subgraph "Chapter 4: Dynamic Programming"
        VI["Value Iteration<br/>value_iteration()"]
        PI["Policy Iteration<br/>policy_iteration()"]
    end
    
    subgraph "Chapter 5: Monte Carlo"
        MCB["MC_Basic class<br/>mc_basic_simple()"]
        MCES["MC_Exploring_Starts class<br/>mc_exploring_starts_first_visit()"]
        MCEG["MC_epsilon_greedy class<br/>mc_epsilon_greedy()"]
    end
    
    subgraph "Chapter 6: Stochastic Approximation"
        RMA["Robbins-Monro algorithm<br/>calculate_g_tilde()"]
    end
    
    subgraph "Chapter 7: Temporal Difference"
        SARSA["Sarsa class<br/>Sarsa_alg()"]
        NSARSA["N_step_Sarsa class<br/>n_step_Sarsa_alg()"]
        QLEARN["Q_learning class<br/>q_learning()"]
    end
    
    subgraph "Chapter 8: Function Approximation"
        TDVA["td_value_approximation()<br/>in Solve class"]
        SARSAFA["sarsa_function_approximation()<br/>in Solve class"]
        QLEARNFA["qlearning_function_approximation()<br/>in Solve class"]
    end
    
    GridEnv --> Solve
    GridEnv --> MCB
    GridEnv --> MCES
    GridEnv --> MCEG
    GridEnv --> SARSA
    GridEnv --> NSARSA
    GridEnv --> QLEARN
    
    Solve --> VI
    Solve --> PI
    Solve --> TDVA
    Solve --> SARSAFA
    Solve --> QLEARNFA
    
    VI -.->|"Foundation for"| PI
    PI -.->|"Foundation for"| MCB
    MCB -.->|"Foundation for"| MCES
    MCES -.->|"Foundation for"| MCEG
    MCEG -.->|"Foundation for"| SARSA
    SARSA -.->|"Foundation for"| NSARSA
    SARSA -.->|"Foundation for"| QLEARN
    QLEARN -.->|"Foundation for"| TDVA
    TDVA -.->|"Foundation for"| SARSAFA
    SARSAFA -.->|"Foundation for"| QLEARNFA
```

Sources: [RL_Learning-main/README.md:42-56](), [RL_Learning-main/scripts/solver.py:100-127]()

## Monte Carlo Methods Implementation

Monte Carlo methods form a critical bridge between dynamic programming (model-based) and temporal difference (model-free) learning. This section details the three MC implementations in Chapter 5.

### MC_Basic Algorithm

The `MC_Basic` class implements the basic Monte Carlo method where episodes are collected for each state-action pair before policy improvement.

**Algorithm structure** ([RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-148]()):
```
for epoch in epochs:
    for state in state_space:
        for action in action_space:
            # Collect num_episode episodes from (state, action)
            episodes = [obtain_episode(policy, state, action, length) 
                       for _ in range(num_episode)]
            
            # Policy evaluation: compute average return
            for each_episode in episodes:
                sum_qvalue += sum(gamma^i * episode[i]['reward'])
            qvalue[state][action] = mean(sum_qvalue_list)
        
        # Policy improvement: greedy action selection
        action_star = argmax(qvalue[state])
        policy[state, action_star] = 1
```

**Key implementation details**:
- **Episode structure**: `obtain_episode()` returns a list of dictionaries with keys `['state', 'action', 'reward', 'next_state', 'next_action']`
- **Return calculation**: Uses discounted cumulative reward `G = sum(gamma^i * r_i)`
- **Policy update**: Deterministic greedy policy (probability 1 for best action)
- **Termination**: Episodes terminate early if `done=True` (fixed in [issue-8](https://github.com/Ronchy2000/Multi-agent-RL/issues/8))

**Bug fix** ([RL_Learning-main/README.md:84-87]()):
The indentation of `sum_qvalue_list.append(sum_qvalue)` was corrected to be inside the `for each_episode` loop, ensuring all episode returns contribute to the Q-value average rather than just the last episode.

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-149](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:55-80]()

### MC_Exploring_Starts Algorithm

The `MC_Exploring_Starts` class uses the "exploring starts" assumption to ensure all state-action pairs are visited.

**Implementation** ([RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148]()):

Key differences from MC_Basic:
- **First-visit implementation**: Tracks visited `[state, action]` pairs using `visit_list` to avoid double-counting
- **Returns accumulation**: Maintains `returns[state][action]` as a list of observed returns for averaging
- **Convergence criterion**: Iterates until `||policy_k - policy_{k+1}||_1 < 0.001`
- **Backward iteration**: Processes episodes from final step to initial step for efficient return calculation

**Return calculation pattern**:
```python
g = 0
for step in range(len(episode)-1, -1, -1):  # Backward iteration
    reward = episode[step]['reward']
    state = episode[step]['state']
    action = episode[step]['action']
    g = gamma * g + reward  # Accumulate return
    
    if [state, action] not in visit_list:  # First-visit check
        visit_list.append([state, action])
        returns[state][action].append(g)
        qvalue[state, action] = mean(returns[state][action])
```

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:56-80]()

### MC_epsilon_greedy Algorithm

The `MC_epsilon_greedy` class removes the exploring starts assumption by using an ε-greedy policy for exploration.

**Policy structure** ([RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:76-110]()):
```python
# Episode generation with epsilon-greedy
start_state = random.randint(state_space_size)
start_action = random.choice(action_space, p=policy[start_state])

# Policy improvement with epsilon-greedy update
best_actions = argmax(qvalue, axis=1)
for state in state_space:
    policy[state, best_action] = 1  # Greedy (not epsilon-greedy in this implementation)
    # Note: Original implementation uses deterministic greedy
```

**Design note**: The provided implementation uses a deterministic greedy policy update rather than maintaining ε-greedy exploration probabilities. This differs from the theoretical algorithm but demonstrates the policy improvement step.

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:76-110]()

## Temporal Difference Learning

TD learning combines ideas from dynamic programming (bootstrapping) and Monte Carlo methods (sampling). Three TD algorithms are implemented in Chapter 7.

### Sarsa Algorithm

The `Sarsa` class implements the **State-Action-Reward-State-Action** on-policy TD control algorithm.

**Core update rule** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:112]()):
```python
# Q(s_t, a_t) ← Q(s_t, a_t) - α[Q(s_t, a_t) - (r_{t+1} + γ Q(s_{t+1}, a_{t+1}))]
self.qvalue[state][action] = self.qvalue[state, action] - self.alpha * (
    self.qvalue[state, action] - (reward + self.gama * self.qvalue[next_state, next_action])
)
```

**Algorithm flow** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:82-128]()):
1. Initialize state and select action using policy
2. Execute action, observe `(reward, next_state)`
3. Select `next_action` using policy (on-policy)
4. Update Q-value using Sarsa update rule
5. Update policy to be ε-greedy with respect to Q
6. Transition to `(next_state, next_action)` and repeat

**Policy update** (ε-greedy):
```python
action_star = argmax(qvalue[state])
for a in action_space:
    if a == action_star:
        policy[state, a] = 1 - epsilon + (epsilon / action_space_size)
    else:
        policy[state, a] = epsilon / action_space_size
```

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:82-128]()

### N-step Sarsa Algorithm

The `N_step_Sarsa` class extends Sarsa by looking ahead `n` steps instead of just one step.

**N-step return calculation** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:102-104]()):
```python
# G_τ = r_{τ+1} + γr_{τ+2} + ... + γ^{n-1}r_{τ+n} + γ^n Q(s_{τ+n}, a_{τ+n})
G = sum([self.gama ** (i - tau - 1) * rewards[i] 
         for i in range(tau + 1, min(tau + n, T) + 1)])
if tau + n < T:
    G += self.gama ** n * self.qvalue[states[tau + n]][actions[tau + n]]
```

**Implementation pattern** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:59-129]()):
- Uses buffers `states`, `actions`, `rewards` to store trajectory
- Updates Q-values with delay: at time `t`, updates Q-value at time `τ = t - n + 1`
- Terminal time `T` is set when `done=True`, allowing final updates
- Parameter `n=3` is commonly used for balance between bias and variance

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:59-129]()

### Q-learning Algorithm

The `Q_learning` class implements the **off-policy** TD control algorithm, which learns the optimal policy while following a different behavior policy.

**Core difference from Sarsa** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:84-87]()):
```python
# Q-learning: use max over next actions (off-policy)
best_next_action = np.argmax(self.qvalue[next_state])
td_target = reward + self.gamma * self.qvalue[next_state][best_next_action]

# Sarsa would use: td_target = reward + gamma * qvalue[next_state][next_action]
```

**ε-greedy behavior policy** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:73-77]()):
```python
if np.random.rand() < epsilon:
    action = np.random.choice(self.action_space_size)  # Explore
else:
    action = np.argmax(self.qvalue[state])  # Exploit
```

The algorithm learns the optimal greedy policy even though it follows an exploratory ε-greedy policy, demonstrating the power of off-policy learning.

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:59-106]()

## Function Approximation Methods

Chapter 8 introduces function approximation to handle large state spaces where tabular methods become intractable. The `Solve` class provides methods for linear function approximation using polynomial and Fourier basis functions.

### Feature Representation

**Polynomial basis** ([RL_Learning-main/scripts/solver.py:443-449]()):
```python
# Normalize position to [0, 1]
x_normalized = (x - (size - 1) * 0.5) / (size - 1)
y_normalized = (y - (size - 1) * 0.5) / (size - 1)

# Generate features: y^(ord-i) * x^j for all i,j
for i in range(ord + 1):
    for j in range(i + 1):
        feature_vector.append(y_normalized ** (ord - i) * x_normalized ** j)
```

**Fourier basis** ([RL_Learning-main/scripts/solver.py:436-441]()):
```python
# Normalize position to [0, 1]
x_normalized = x / size
y_normalized = y / size

# Generate Fourier features
for i in range(ord + 1):
    for j in range(ord + 1):
        feature_vector.append(np.cos(np.pi * (i * x_normalized + j * y_normalized)))
```

**Feature dimension**: 
- Polynomial: `sum(1 to ord+1) = (ord+1)(ord+2)/2` features
- Fourier: `(ord+1)^2` features

### TD Linear Value Approximation

The `td_value_approximation()` method implements TD(0) with linear function approximation for state values.

**Weight update rule** ([RL_Learning-main/scripts/solver.py:507-510]()):
```python
target = reward + gamma * dot(gfv(fourier, next_state, ord), w)
error = target - dot(gfv(fourier, state, ord), w)
gradient = gfv(fourier, state, ord)
w = w + learning_rate * error * gradient  # TD(0) update
```

**Bug fix** ([RL_Learning-main/README.md:91-94]()):
The weight update was corrected to include the feature vector `phi(s_t)`:
```
w ← w + α * δ_t * phi(s_t)
where δ_t = r + γ * phi(s_{t+1})^T w - phi(s_t)^T w
```

**Visualization**: The method generates 3D surface plots comparing true state values (from policy evaluation) with approximated values.

Sources: [RL_Learning-main/scripts/solver.py:487-543](), [RL_Learning-main/README.md:89-94]()

### Sarsa and Q-learning with Function Approximation

The methods `sarsa_function_approximation()` and `qlearning_function_approximation()` extend linear approximation to action-value functions using combined state-action features.

**State-action features** ([RL_Learning-main/scripts/solver.py:464-476]()):
```python
def gfv_a(fourier, state, action, ord):
    y, x = state2pos(state) + (1, 1)
    x_normalized = x / size
    y_normalized = y / size
    action_normalized = action / action_space_size
    
    for i in range(ord + 1):
        for j in range(ord + 1):
            for k in range(ord + 1):
                feature_vector.append(
                    cos(pi * (i * x_normalized + j * action_normalized + k * y_normalized))
                )
```

**Q-value approximation update** ([RL_Learning-main/scripts/solver.py:576-579]()):
```python
target = reward + gamma * dot(gfv_a(fourier, next_state, next_action, ord), w)
error = target - dot(gfv_a(fourier, state, action, ord), w)
gradient = gfv_a(fourier, state, action, ord)
w = w + learning_rate * error * gradient
```

Sources: [RL_Learning-main/scripts/solver.py:453-486](), [RL_Learning-main/scripts/solver.py:545-638]()

## Common Implementation Patterns

### Episode Generation Pattern

All Monte Carlo and TD methods share a common episode generation structure:

**Episode Generation Flow**

```mermaid
graph LR
    Init["Initialize:<br/>state, action<br/>from policy"]
    Step["env.step(action)"]
    Observe["Observe:<br/>reward, next_state,<br/>done"]
    SelectAction["Select next_action<br/>from policy[next_state]"]
    Store["Append to episode:<br/>{state, action, reward,<br/>next_state, next_action}"]
    CheckDone{"done?"}
    Update["state = next_state<br/>action = next_action"]
    Return["Return episode list"]
    
    Init --> Step
    Step --> Observe
    Observe --> SelectAction
    SelectAction --> Store
    Store --> CheckDone
    CheckDone -->|"False"| Update
    Update --> Step
    CheckDone -->|"True"| Return
```

**Code implementation** ([RL_Learning-main/scripts/solver.py:143-168]()):
```python
def obtain_episode(self, policy, start_state, start_action, length):
    self.env.agent_location = self.env.state2pos(start_state)
    episode = []
    next_action = start_action
    next_state = start_state
    
    while length > 0:
        length -= 1
        state = next_state
        action = next_action
        _, reward, done, _, _ = self.env.step(action)
        next_state = self.env.pos2state(self.env.agent_location)
        next_action = np.random.choice(np.arange(len(policy[next_state])),
                                       p=policy[next_state])
        episode.append({"state": state, "action": action, "reward": reward, 
                       "next_state": next_state, "next_action": next_action})
        if done:
            break
    
    return episode
```

Sources: [RL_Learning-main/scripts/solver.py:143-168](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:55-79]()

### Visualization Pattern

All algorithm implementations follow a consistent visualization workflow:

**Visualization Components**

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `show_policy()` | Draw policy arrows on grid | [RL_Learning-main/scripts/solver.py:129-135]() |
| `show_state_value()` | Display state values as text | [RL_Learning-main/scripts/solver.py:137-141]() |
| `plot_title()` | Set figure title | [RL_Learning-main/scripts/grid_env.py:127-128]() |
| `render()` | Display or save visualization | [RL_Learning-main/scripts/grid_env.py:117-122]() |
| `render_clear()` | Close figure window | [RL_Learning-main/scripts/grid_env.py:123-125]() |

**Usage pattern** (from MC_Basic):
```python
# After algorithm completes
solver.show_policy()
solver.show_state_value(solver.state_value, y_offset=0.25)
grid_world.plot_title("Episode_length = " + str(length))
grid_world.render()
```

**Trajectory recording**: The `Render` class maintains a `trajectory` list that stores agent movement history for GIF generation or debugging.

Sources: [RL_Learning-main/scripts/solver.py:129-141](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:202-205]()

### Policy Update Pattern

Both Monte Carlo and TD methods follow a consistent greedy or ε-greedy policy improvement pattern:

**Deterministic Greedy** (used in MC_Basic, MC_Exploring_Starts):
```python
qvalue_star = qvalue[state].max()
action_star = qvalue[state].tolist().index(qvalue_star)
policy[state] = np.zeros(action_space_size)
policy[state, action_star] = 1
```

**ε-Greedy** (used in Sarsa, Q-learning):
```python
qvalue_star = qvalue[state].max()
action_star = qvalue[state].tolist().index(qvalue_star)

for a in range(action_space_size):
    if a == action_star:
        policy[state, a] = 1 - epsilon + (epsilon / action_space_size)
    else:
        policy[state, a] = epsilon / action_space_size
```

This ensures `sum(policy[state]) = 1` and `policy[state, action_star] >= policy[state, a]` for all actions.

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:142-146](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:114-121]()

## Coordinate System and State Indexing

The grid environment uses a specific coordinate convention that differs from standard matrix indexing:

**Coordinate System** ([RL_Learning-main/scripts/grid_env.py:24-31]()):
```
Grid World Coordinates:
Rows × Columns
-------> +x (columns, pos[0])
|
|
v  +y (rows, pos[1])
```

**State-Position Conversions**:
```python
# Position to state
state = pos[1] * size + pos[0]  # row * size + col

# State to position
pos = np.array([state % size, state // size])  # [col, row]
```

**Example** (5×5 grid):
```
State numbering:
 0   1   2   3   4
 5   6   7   8   9
10  11  12  13  14
15  16  17  18  19
20  21  22  23  24
```

Position `[1, 2]` (column=1, row=2) maps to state `2*5 + 1 = 11`.

**Important**: This convention was unified across the codebase in a major update on 2024.6.7 to fix inconsistencies between rendering coordinates and state settings.

Sources: [RL_Learning-main/scripts/grid_env.py:137-152](), [RL_Learning-main/README.md:97-98]()

## Reward Function Design

The reward structure in GridEnv follows a specific indexing convention used by the `Rsa` tensor:

**Reward List Convention** ([RL_Learning-main/scripts/grid_env.py:59-72]()):
```python
# reward_list index convention: [other, target, forbidden, overflow]
# Index 0: Normal movement (default: 0)
# Index 1: Reaching target (default: 1)
# Index 2: Entering forbidden zone (default: -10)
# Index 3: Hitting boundary (default: -10)
```

**Configuration examples**:
```python
# Default (strong penalties)
GridEnv(size=5, target=[2,3], forbidden=[[1,1]], 
        reward_list=[0, 1, -10, -10])

# Mild penalties for TD-Linear
GridEnv(size=5, target=[2,3], forbidden=[[1,1]], 
        reward_list=[0, 1, -1, -1])

# Step cost (Chapter 7 style)
GridEnv(size=5, target=[2,3], forbidden=[[1,1]], 
        reward_list=[-1, 0, -10, -10])
```

**Rsa tensor structure** ([RL_Learning-main/scripts/grid_env.py:186-205]()):
The `Rsa[state, action, reward_index]` tensor stores probability of receiving each reward type. For deterministic environments, exactly one index has probability 1.0, others are 0.0.

Sources: [RL_Learning-main/scripts/grid_env.py:59-72](), [RL_Learning-main/scripts/grid_env.py:186-206](), [RL_Learning-main/README.md:89-94]()

## Training Metrics and Visualization

Algorithm implementations generate training curves to analyze learning dynamics:

**Common metrics tracked**:
- `total_rewards`: Cumulative reward per episode
- `episode_lengths`: Number of steps to reach goal or timeout
- `rmse`: Root mean square error for function approximation (vs. true value)

**Plotting pattern** (from Sarsa):
```python
total_rewards = []
episode_lengths = []

for episode in range(num_episodes):
    # ... training loop ...
    total_rewards.append(total_reward)
    episode_lengths.append(episode_length)

# Visualization
plt.figure(figsize=(10, 5))
plt.plot(range(1, len(total_rewards) + 1), total_rewards, 
         linestyle='-', color='blue', label="total_rewards")
plt.xlabel('Episode index', fontsize=12)
plt.ylabel('total_rewards', fontsize=12)
plt.show()
```

**Function approximation visualization** ([RL_Learning-main/scripts/solver.py:515-542]()):
- 3D surface plots comparing true state values vs. approximated values
- RMSE convergence curves over training iterations
- Uses `matplotlib` with `projection='3d'` for surface plots

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:83-183](), [RL_Learning-main/scripts/solver.py:515-542]()

## Development Environment Setup

**PyCharm Integration** ([RL_Learning-main/README.md:58-73]()):
The module uses relative imports via `sys.path.append("..")` which works seamlessly in PyCharm as it automatically adds the project root to `PYTHONPATH`. For other IDEs or command-line execution:

```bash
export PYTHONPATH=$PYTHONPATH:/path/to/RL_Learning-main
```

**Dependencies**:
```bash
conda create -n rl_learning python=3.7
conda activate rl_learning
pip install numpy matplotlib torch gymnasium tensorboard
```

**Key libraries**:
- `gymnasium`: OpenAI Gym successor for environment interface
- `tensorboard`: Logging framework (initialized but not extensively used)
- `matplotlib`: Visualization and plotting
- `numpy`: Numerical computations
- `torch`: Neural network models (for DQN and actor-critic)

Sources: [RL_Learning-main/README.md:100-109](), [RL_Learning-main/README.md:193-208]()

## Algorithm Comparison Table

| Algorithm | Chapter | Class Name | Key Method | Model-Free | Bootstrapping | On-Policy |
|-----------|---------|------------|------------|------------|---------------|-----------|
| Value Iteration | 4 | `Solve` | `value_iteration()` | No | Yes | N/A |
| Policy Iteration | 4 | `Solve` | `policy_iteration()` | No | Yes | N/A |
| MC Basic | 5 | `MC_Basic` | `mc_basic_simple()` | Yes | No | Yes |
| MC Exploring Starts | 5 | `MC_Exploring_Starts` | `mc_exploring_starts_first_visit()` | Yes | No | Yes |
| MC ε-greedy | 5 | `MC_epsilon_greedy` | `mc_epsilon_greedy()` | Yes | No | Yes |
| Sarsa | 7 | `Sarsa` | `Sarsa_alg()` | Yes | Yes | Yes |
| N-step Sarsa | 7 | `N_step_Sarsa` | `n_step_Sarsa_alg()` | Yes | Yes | Yes |
| Q-learning | 7 | `Q_learning` | `q_learning()` | Yes | Yes | No |
| TD Linear | 8 | `Solve` | `td_value_approximation()` | Yes | Yes | Yes |
| Sarsa FA | 8 | `Solve` | `sarsa_function_approximation()` | Yes | Yes | Yes |
| Q-learning FA | 8 | `Solve` | `qlearning_function_approximation()` | Yes | Yes | No |

**Key properties**:
- **Model-Free**: Does not require knowledge of transition probabilities `P(s'|s,a)` or reward function `R(s,a)`
- **Bootstrapping**: Updates use estimates of other values (e.g., `V(s')` or `Q(s',a')`)
- **On-Policy**: Learns the value of the policy being followed (vs. off-policy which learns optimal policy while following different behavior policy)

Sources: [RL_Learning-main/README.md:42-56](), [RL_Learning-main/README.md:180-191]()

---

# Page: Dynamic Programming Methods

# Dynamic Programming Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py](RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py)
- [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py](RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/render.py](RL_Learning-main/scripts/render.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



This page documents the Value Iteration and Policy Iteration implementations in the `RL_Learning-main` module. Both are model-based algorithms that require full knowledge of the environment's transition and reward dynamics. For the environment that provides those dynamics (`GridEnv`, `Psa`, `Rsa`), see [Grid World Environment](#5.1). For Monte Carlo methods, which remove the model requirement, see [Monte Carlo Methods](#4.2).

---

## Overview

The Chapter 4 scripts implement two classical dynamic programming algorithms:

| Algorithm | Class | File |
|---|---|---|
| Value Iteration | `class_value_iteration` | `RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py` |
| Policy Iteration | `class_policy_iteration` | `RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py` |

Both algorithms are also available as methods on the shared `Solve` base class in `RL_Learning-main/scripts/solver.py`, which is reused by later chapters.

Both implementations:
- Operate on a `GridEnv` instance passed at construction
- Store a state value vector (`state_value`, shape `[state_space_size]`) and a Q-table (`qvalue`, shape `[state_space_size × action_space_size]`)
- Store and update a policy matrix (`policy`, shape `[state_space_size × action_space_size]`) as a probability distribution over actions per state
- Use a discount factor `gama = 0.9`
- Call the `Render` subsystem to produce visualized output

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:16-36](), [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:15-38](), [RL_Learning-main/scripts/solver.py:16-31]()

---

## Class Structure

**Class and method map across both implementations and the shared solver:**

```mermaid
classDiagram
    class class_value_iteration {
        +float gama
        +GridEnv env
        +int action_space_size
        +int state_space_size
        +ndarray state_value
        +ndarray qvalue
        +ndarray policy
        +value_iteration_new(tolerance, steps) int
        +show_policy()
        +show_state_value(state_value, y_offset)
        +obtain_episode(policy, start_state, start_action, length)
    }

    class class_policy_iteration {
        +float gama
        +GridEnv env
        +int action_space_size
        +int state_space_size
        +ndarray state_value
        +ndarray qvalue
        +ndarray policy
        +policy_iteration(tolerance, steps) int
        +policy_evaluation(policy, tolerance, steps) ndarray
        +policy_improvement(state_value) tuple
        +calculate_qvalue(state, action, state_value) float
        +show_policy()
        +show_state_value(state_value, y_offset)
    }

    class Solve {
        +value_iteration(tolerance, steps) int
        +policy_iteration(tolerance, steps) int
        +policy_evaluation(policy, tolerance, steps) ndarray
        +policy_improvement(state_value) tuple
        +calculate_qvalue(state, action, state_value) float
        +show_policy()
        +show_state_value(state_value, y_offset)
        +obtain_episode(policy, start_state, start_action, length)
    }

    class GridEnv {
        +ndarray Psa
        +ndarray Rsa
        +list reward_list
        +int size
        +int action_space_size
        +Render render_
        +state2pos(state)
        +pos2state(pos)
        +step(action)
    }

    class_value_iteration --> GridEnv : "env"
    class_policy_iteration --> GridEnv : "env"
    Solve --> GridEnv : "env"
```

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:16-107](), [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:15-137](), [RL_Learning-main/scripts/solver.py:16-128]()

---

## Q-Value Computation

Both algorithms share the same core Q-value formula. The `calculate_qvalue` method in `class_policy_iteration` and `Solve` computes the action-value function element-wise using the environment's precomputed transition matrices:

```
Q(s, a) = Σᵢ reward_list[i] × Rsa[s, a, i]  +  γ × Σₛ' Psa[s, a, s'] × V(s')
```

- `env.Rsa[state, action, i]` — probability that reward type `i` occurs for `(state, action)`
- `env.Psa[state, action, next_state]` — transition probability to `next_state`
- `env.reward_list` — list of reward values (e.g. `[other, target, forbidden, overflow]`)

In `class_value_iteration`, this computation is inlined inside `value_iteration_new` rather than extracted into a separate method.

**Data flow from GridEnv into Q-value computation:**

```mermaid
flowchart LR
    GridEnv["GridEnv"]
    Rsa["env.Rsa\n[state, action, reward_type]"]
    Psa["env.Psa\n[state, action, next_state]"]
    rl["env.reward_list\n[r0, r1, r2, r3]"]
    sv["state_value\n[V(s)]"]
    calc["calculate_qvalue\n(state, action, state_value)"]
    qval["Q(s, a)"]

    GridEnv --> Rsa
    GridEnv --> Psa
    GridEnv --> rl
    Rsa --> calc
    Psa --> calc
    rl --> calc
    sv --> calc
    calc --> qval
```

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:88-101](), [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:74-82](), [RL_Learning-main/scripts/solver.py:85-98]()

---

## Value Iteration

### Algorithm

`value_iteration_new` in `class_value_iteration` implements the Bellman optimality update directly. Each iteration:

1. Computes `Q(s, a)` for all `(state, action)` pairs using the current `state_value_k`
2. Sets `state_value_k[state] = max_a Q(s, a)` (the Bellman optimality operator)
3. Updates `policy[state, action_star] = 1` (greedy, deterministic)
4. Repeats until `‖state_value_k − state_value‖₁ < tolerance` or `steps` is exhausted

**Value Iteration control flow:**

```mermaid
flowchart TD
    A["Initialize\nstate_value = 0\nstate_value_k = 1"]
    B["Compute Q(s,a) for all s,a\nusing state_value_k and Psa, Rsa"]
    C["state_value_k[s] = max_a Q(s,a)\npolicy[s, argmax] = 1"]
    D{"||state_value_k - state_value||₁\n< tolerance\nOR steps == 0?"}
    E["state_value = state_value_k"]
    F["Return remaining steps"]

    A --> B
    B --> C
    C --> D
    D -- "No" --> E
    E --> B
    D -- "Yes" --> F
```

### Key Parameters

| Parameter | Default | Description |
|---|---|---|
| `tolerance` | `0.001` | L1 norm threshold for convergence |
| `steps` | `100` | Maximum iterations; return value is remaining steps |

### Convergence Check

The loop condition is:

```python
np.linalg.norm(state_value_k - self.state_value, ord=1) > tolerance and steps > 0
```

`state_value` holds the previous iteration's values; `state_value_k` holds the newly computed values. When the L1 norm between them drops below `tolerance`, the loop exits.

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:38-91](), [RL_Learning-main/scripts/solver.py:100-112]()

---

## Policy Iteration

### Algorithm

`class_policy_iteration` separates the computation into three methods that alternate:

| Step | Method | Description |
|---|---|---|
| Initialization | `random_greed_policy()` | Generates a random deterministic starting policy |
| Policy Evaluation | `policy_evaluation(policy, tolerance, steps)` | Iteratively solves the Bellman equation for the fixed policy |
| Policy Improvement | `policy_improvement(state_value)` | Greedily selects the best action per state |

**Policy Iteration control flow:**

```mermaid
flowchart TD
    A["random_greed_policy()\nInitialize policy randomly"]
    B["policy_evaluation(self.policy, tolerance, steps)\nSolve Bellman equation → state_value"]
    C["policy_improvement(state_value)\nGreedy update → new policy"]
    D{"||new_policy - old_policy||₁\n< tolerance\nOR steps == 0?"}
    F["Return remaining steps"]

    A --> D
    D -- "No" --> B
    B --> C
    C --> D
    D -- "Yes" --> F
```

### Policy Evaluation Detail

`policy_evaluation` iteratively applies the Bellman expectation operator for the current policy:

```
V_{k+1}(s) = Σₐ π(a|s) × Q(s, a)
```

It loops until the L1 norm between successive state value vectors is below `tolerance` (or until `steps` is exhausted, producing a truncated policy evaluation).

```python
while np.linalg.norm(state_value_k - state_value, ord=1) > tolerance:
    state_value = state_value_k.copy()
    for state in range(self.state_space_size):
        value = 0
        for action in range(self.action_space_size):
            value += policy[state, action] * self.calculate_qvalue(...)
        state_value_k[state] = value
```

When `steps` passed to `policy_evaluation` is small, the algorithm becomes **truncated policy iteration** — it does not wait for full convergence before improving the policy.

### Policy Improvement Detail

`policy_improvement` computes Q-values for all actions at each state and sets the policy deterministically to the greedy action:

```python
policy[state, action_star] = 1   # all other entries remain 0
```

It also returns an updated `state_value_k` (same as value iteration's single sweep), making the function dual-purpose.

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:52-121](), [RL_Learning-main/scripts/solver.py:44-127]()

---

## Comparison: Value Iteration vs. Policy Iteration

| Property | Value Iteration (`value_iteration_new`) | Policy Iteration (`policy_iteration`) |
|---|---|---|
| **Structure** | Single loop with greedy update each step | Alternating evaluation + improvement |
| **Policy evaluation** | One sweep per iteration (implicit) | Runs to convergence (or truncated by `steps`) |
| **Convergence criterion** | L1 norm of consecutive state values | L1 norm of consecutive policy matrices |
| **Requires full model** | Yes (`Psa`, `Rsa`) | Yes (`Psa`, `Rsa`) |
| **Truncated variant** | Not applicable | Yes — reduce `steps` in `policy_evaluation` |
| **Shared base** | `Solve.value_iteration` | `Solve.policy_iteration` |

---

## Visualization

After convergence, both classes call the same two rendering methods to display results on the `GridEnv` grid:

| Method | What it draws |
|---|---|
| `show_policy()` | Arrows at each cell indicating the greedy action; arrow size scales with action probability |
| `show_state_value(state_value, y_offset)` | Rounded state value number written inside each cell |

These methods delegate directly to the `Render` instance at `env.render_`:

- `show_policy` → `env.render_.draw_action(pos, toward, radius)` — draws a directional arrow scaled by `policy[state, action] * 0.4 * action_to_direction[action]`
- `show_state_value` → `env.render_.write_word(pos, word, y_offset, size_discount)` — writes the rounded state value at the cell center

The final call to `env.render(block=True)` (on the `GridEnv`) triggers `Render.show_frame(block=True)`, which opens the matplotlib figure and blocks until the window is closed.

**Rendering pipeline:**

```mermaid
flowchart LR
    VI["class_value_iteration\nor class_policy_iteration"]
    SP["show_policy()"]
    SSV["show_state_value(state_value, y_offset)"]
    DA["Render.draw_action(pos, toward, radius)"]
    WW["Render.write_word(pos, word, y_offset, size_discount)"]
    SF["GridEnv.render(block=True)\n→ Render.show_frame(block=True)"]
    FIG["matplotlib figure\n(arrows + values on grid)"]

    VI --> SP
    VI --> SSV
    SP --> DA
    SSV --> WW
    DA --> FIG
    WW --> FIG
    VI --> SF
    SF --> FIG
```

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:94-106](), [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:125-137](), [RL_Learning-main/scripts/render.py:171-205]()

For full documentation of the `Render` class and its drawing methods, see [Visualization and Rendering](#3.3). For the `GridEnv.render()` entry point, see [Grid World Environment](#5.1).

---

## Running the Scripts

Both scripts contain a `__main__` block that constructs a `GridEnv`, runs the algorithm, then renders the result.

**Value Iteration example** (`value iteration.py`, lines 135–162):

```
GridEnv(size=3, target=[2,2], forbidden=[[1,0],[2,1]], render_mode='')
→ class_value_iteration(env)
→ value_iteration_new(tolerance=0.1, steps=1000)
→ show_policy() + show_state_value()
→ render(block=True)
```

**Policy Iteration example** (`policy_iteration.py`, lines 166–190):

```
GridEnv(size=3, target=[2,2], forbidden=[[1,0],[2,1]], render_mode='')
→ class_policy_iteration(env)
→ policy_iteration(tolerance=0.001, steps=10000)
→ show_policy() + show_state_value()
→ render(block=True)
```

Both scripts print remaining step counts to confirm convergence. The `remaining_steps` return value is `steps_budget - iterations_used`; if it is positive, the algorithm converged within the budget.

> **Note on imports:** The scripts use `sys.path.insert(0, str(Path(__file__).resolve().parent.parent))` to import `grid_env` from the `scripts/` directory. When running from the command line outside PyCharm, ensure `PYTHONPATH` includes the `scripts/` directory or use this pattern. See the README for details.

Sources: [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:135-162](), [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py:166-190](), [RL_Learning-main/README.md:58-72]()

---

# Page: Monte Carlo Methods

# Monte Carlo Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



## Purpose and Scope

This document covers the Monte Carlo (MC) control algorithms implemented in the RL_Learning-main educational module. Monte Carlo methods are **model-free** reinforcement learning algorithms that learn optimal policies through sampling complete episodes rather than using environment dynamics. This page documents three variants: MC_Basic, MC_Exploring_Starts, and MC_epsilon_greedy.

For dynamic programming methods that require knowledge of environment dynamics, see page 4.1 (Dynamic Programming Methods). For temporal difference learning that combines MC sampling with bootstrapping, see page 4.3 (Temporal Difference Learning).

**Sources:** [RL_Learning-main/README.md:29](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:14-16]()

---

## Overview

Monte Carlo methods estimate action-values by averaging returns from sampled episodes. Unlike dynamic programming methods (Value Iteration, Policy Iteration), MC methods do not require knowledge of the environment's transition probabilities `Psa` or reward function `Rsa`. They learn directly from experience by following a policy and observing complete state-action-reward trajectories until termination.

The core principle is:

```
Q(s,a) ≈ average of returns following (s,a)
```

All three implementations operate on the same Grid World environment ([RL_Learning-main/scripts/grid_env.py]()) and share common infrastructure from the base `Solve` class.

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:14-16](), [RL_Learning-main/scripts/solver.py:16-31]()

---

## Algorithm Architecture

### Monte Carlo Implementation Hierarchy

The three MC variants each live in their own file under `scripts/Chapter5_Monte Carlo Methods/` and share common method signatures. All classes independently duplicate the `obtain_episode`, `show_policy`, and `show_state_value` methods rather than inheriting from a shared base (the base `Solve` class in `solver.py` also carries these methods but is not directly subclassed by the Chapter 5 files).

```mermaid
graph TB
    subgraph "scripts/grid_env.py"
        GridEnv["GridEnv"]
        StateSpace["size ** 2 states"]
        ActionSpace["action_space_size = 5"]
        RewardList["reward_list: [other, target, forbidden, overflow]"]
    end

    subgraph "MC_Basic.py"
        MCB["MC_Basic.__init__(env)"]
        MCB_simple["mc_basic_simple(length, epochs)"]
        MCB_gui["mc_basic_simple_GUI(length, epochs)"]
        MCB_orig["mc_basic(length, epochs)"]
    end

    subgraph "MC_Exploring_Starts.py"
        MCES["MC_Exploring_Starts.__init__(env)"]
        MCES_fv["mc_exploring_starts_first_visit(length)"]
    end

    subgraph "MC_epsilon_greedy.py"
        MCE["MC_epsilon_greedy.__init__(env)"]
        MCE_m["mc_epsilon_greedy(episodes, episode_length, epsilon)"]
    end

    subgraph "Shared Methods (duplicated in each class)"
        ObtainEp["obtain_episode(policy, start_state, start_action, length)"]
        ShowPolicy["show_policy()"]
        ShowValue["show_state_value(state_value, y_offset)"]
    end

    subgraph "Core Arrays (per class)"
        QValue["qvalue: np.zeros((state_space_size, action_space_size))"]
        Policy["policy: copy of mean_policy"]
        StateValue["state_value: np.zeros(state_space_size)"]
        MeanPolicy["mean_policy: uniform 1/action_space_size"]
    end

    GridEnv --> MCB
    GridEnv --> MCES
    GridEnv --> MCE

    MCB --> MCB_simple
    MCB --> MCB_gui
    MCB --> MCB_orig

    MCES --> MCES_fv
    MCE --> MCE_m

    MCB_simple --> ObtainEp
    MCES_fv --> ObtainEp
    MCE_m --> ObtainEp

    ObtainEp --> QValue
    ObtainEp --> Policy

    MCB_simple --> ShowPolicy
    MCES_fv --> ShowPolicy
    MCE_m --> ShowPolicy
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:17-35](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:17-35](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:11-29]()

---

## MC_Basic Algorithm

### Conceptual Overview

The `MC_Basic` algorithm implements the most straightforward Monte Carlo policy iteration approach. It collects multiple episodes starting from each state-action pair `(s, a)`, computes the average return, and performs greedy policy improvement.

**Key Characteristics:**
- **Policy Evaluation:** Collects `num_episode=5` episodes per state-action pair
- **Return Calculation:** Uses discounted sum `G = Σ(γ^i * r_i)`
- **Policy Improvement:** Deterministic greedy policy (probability 1 for argmax action)

### Algorithm Flow

```mermaid
graph TD
    Start["Initialize: qvalue = zeros, policy = mean_policy"]

    OuterLoop["for epoch in range(epochs)"]
    StateLoop["for state in range(state_space_size)"]
    ActionLoop["for action in range(action_space_size)"]

    CollectEpisodes["for tmp in range(num_episode=5):\n  episodes.append(obtain_episode(policy, state, action, length))"]

    ComputeReturns["for each_episode in episodes:\n  sum_qvalue = sum(gama**i * r_i)\n  sum_qvalue_list.append(sum_qvalue)"]

    UpdateQ["qvalue[state][action] = np.mean(sum_qvalue_list)"]

    PolicyImprovement["max_index = np.argmax(qvalue[state])\npolicy[state, :] = 0\npolicy[state, max_index] = 1\nstate_value[state] = max_qvalue"]

    NextAction{"More actions?"}
    NextState{"More states?"}
    NextEpoch{"More epochs?"}

    End["return state_value"]

    Start --> OuterLoop
    OuterLoop --> StateLoop
    StateLoop --> ActionLoop
    ActionLoop --> CollectEpisodes
    CollectEpisodes --> ComputeReturns
    ComputeReturns --> UpdateQ
    UpdateQ --> NextAction
    NextAction -->|"Yes"| ActionLoop
    NextAction -->|"No"| PolicyImprovement
    PolicyImprovement --> NextState
    NextState -->|"Yes"| StateLoop
    NextState -->|"No"| NextEpoch
    NextEpoch -->|"Yes"| OuterLoop
    NextEpoch -->|"No"| End
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-148]()

### Implementation Details

The `mc_basic_simple()` method in [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-148]() implements the algorithm with the following structure:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `length` | 20 | Maximum episode length (acts as timeout) |
| `epochs` | 10 | Number of complete state-action sweeps |
| `num_episode` | 5 | Episodes collected per state-action pair |

**Key Code Sections:**

1. **Episode Collection** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:128-131]():
   ```
   for tmp in range(num_episode):
       episodes.append(self.obtain_episode(self.policy, state, action, length))
   ```

2. **Return Computation** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:133-139]():
   ```
   for each_episode in episodes:
       sum_qvalue = 0
       for i in range(len(each_episode)):
           sum_qvalue += (self.gama**i) * each_episode[i]['reward']
       sum_qvalue_list.append(sum_qvalue)
   self.qvalue[state][action] = np.mean(sum_qvalue_list)
   ```

3. **Policy Improvement** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:141-146]():
   ```
   max_index = np.argmax(self.qvalue[state])
   max_qvalue = np.max(self.qvalue[state])
   self.policy[state,:] = np.zeros(self.action_space_size)
   self.policy[state,max_index] = 1
   self.state_value[state] = max_qvalue
   ```

**Note:** The method `mc_basic_simple_GUI()` [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:151-179]() is identical but adds `tqdm` progress bars for better user experience.

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-179]()

---

## MC_Exploring_Starts Algorithm

### Conceptual Overview

`MC_Exploring_Starts` guarantees exploration by forcing every state-action pair to be visited as a starting configuration. This satisfies the **exploring starts assumption**, ensuring all actions are tried. The algorithm uses **first-visit** returns, meaning only the first occurrence of each `(s, a)` pair in an episode contributes to the average.

**Key Characteristics:**
- **Exploring Starts:** Every `(state, action)` is used as episode start
- **First-Visit MC:** Only first occurrence of `(s, a)` updates Q-value
- **Visit Tracking:** Maintains `visit_list` to implement first-visit logic
- **Convergence Check:** Iterates until policy stabilizes (L1 norm < 0.001)

### Algorithm Flow

```mermaid
graph TD
    Init["policy = np.random.dirichlet(alpha=[1]*action_space_size, size=state_space_size)\nreturns = [[[0] for col in range(5)] for block in range(25)]\nqvalue = self.qvalue.copy()"]

    ConvergenceCheck{"np.linalg.norm(policy - self.policy, ord=1) > 0.001?"}

    SaveOldPolicy["policy = self.policy.copy()"]

    NestedLoop["for state in range(state_space_size)\nfor action in range(action_space_size)\nvisit_list = []; g = 0"]

    GenerateEpisode["episode = obtain_episode(self.policy, state, action, length)"]

    ReverseLoop["for step in range(len(episode)-1, -1, -1)"]

    ComputeReturn["g = self.gama * g + reward"]

    FirstVisitCheck{"[state, action] not in visit_list?"}

    UpdateReturns["visit_list.append([state, action])\nreturns[state][action].append(g)\nqvalue[state, action] = np.array(returns[state][action]).mean()"]

    GreedyUpdate["action_star = argmax qvalue[state]\nself.policy[state] = zeros\nself.policy[state, action_star] = 1"]

    NextStep{"More steps?"}
    NextPair{"More (state, action) pairs?"}

    End["Policy converged"]

    Init --> ConvergenceCheck
    ConvergenceCheck -->|"Yes"| SaveOldPolicy
    ConvergenceCheck -->|"No"| End
    SaveOldPolicy --> NestedLoop
    NestedLoop --> GenerateEpisode
    GenerateEpisode --> ReverseLoop
    ReverseLoop --> ComputeReturn
    ComputeReturn --> FirstVisitCheck
    FirstVisitCheck -->|"Yes (first visit)"| UpdateReturns
    FirstVisitCheck -->|"No (already visited)"| NextStep
    UpdateReturns --> GreedyUpdate
    GreedyUpdate --> NextStep
    NextStep -->|"Yes"| ReverseLoop
    NextStep -->|"No"| NextPair
    NextPair -->|"Yes"| NestedLoop
    NextPair -->|"No"| ConvergenceCheck
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148]()

### Implementation Details

The `mc_exploring_starts_first_visit()` method [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148]() implements first-visit MC with exploring starts:

**Data Structures:**

| Variable | Type | Purpose |
|----------|------|---------|
| `returns` | `[[[0] for col] for block]` | Stores all returns for each `(s,a)` pair |
| `visit_list` | `list` | Tracks visited `(s,a)` pairs in current episode |
| `policy` | `np.array (25, 5)` | Initially Dirichlet random, converges to deterministic |

**First-Visit Logic** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:128-143]():

```
for step in range(len(episode)-1, -1, -1):
    reward = episode[step]['reward']
    state = episode[step]['state']
    action = episode[step]['action']
    g = self.gama * g + reward
    
    if [state, action] not in visit_list:
        visit_list.append([state, action])
        returns[state][action].append(g)
        qvalue[state, action] = np.array(returns[state][action]).mean()
        qvalue_star = qvalue[state].max()
        action_star = qvalue[state].tolist().index(qvalue_star)
        self.policy[state] = np.zeros(shape=self.action_space_size).copy()
        self.policy[state, action_star] = 1
```

**Convergence Criterion** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:118]():
The outer loop continues while `np.linalg.norm(policy - self.policy, ord=1) > 0.001`, ensuring the policy has stabilized.

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148]()

---

## MC_epsilon_greedy Algorithm

### Conceptual Overview

`MC_epsilon_greedy` addresses the exploration problem without requiring exploring starts. Instead, it uses an **ε-greedy policy** that takes the greedy action with high probability but explores with probability ε. This approach is more practical for continuous learning scenarios.

**Key Characteristics:**
- **ε-greedy Exploration:** Random action selection with probability ε
- **Every-Visit MC:** All occurrences of `(s,a)` contribute to Q-value
- **Incremental Updates:** Uses visit counters to compute running averages
- **Random Episode Starts:** Episodes begin from random states

### Implementation Details

The `mc_epsilon_greedy()` method [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:76-110]() differs significantly from the previous two implementations:

**Algorithm Parameters:**

| Parameter | Description |
|-----------|-------------|
| `episodes` | Total number of episodes to generate |
| `episode_length` | Maximum steps per episode |
| `epsilon` | Exploration probability (default 0.5) |

**Data Structure Usage** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:78-79]():

```
returns = np.zeros(self.qvalue.shape)      # Cumulative returns
num_visits = np.zeros(self.qvalue.shape, dtype=int)  # Visit counters
```

**Episode Generation with Random Starts** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:83-88]():

```
start_state = np.random.randint(self.state_space_size)
start_action = np.random.choice(np.arange(self.action_space_size),
                                p=self.policy[start_state])
episode = self.obtain_episode(self.policy, start_state, start_action, episode_length)
```

**Return Calculation (Every-Visit)** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:91-97]():

```
for step in reversed(episode):
    state, action, reward = step["state"], step["action"], step["reward"]
    G = reward
    for rt in episode[::-1][episode.index(step):]:
        G = self.gama * G + rt["reward"]
    returns[state, action] += G
    num_visits[state, action] += 1
```

**Policy Update (Deterministic Greedy)** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:99-109]():

Note: The current implementation performs **deterministic** greedy updates, not true ε-greedy updates:

```
self.qvalue = np.divide(returns, num_visits, where=num_visits != 0)
best_actions = np.argmax(self.qvalue, axis=1)
for state in range(self.state_space_size):
    self.policy[state, :] = 0
    self.policy[state, best_actions[state]] = 1
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:76-110]()

---

## Episode Generation Infrastructure

### Common Episode Sampling

All three MC implementations share the `obtain_episode()` method, which generates trajectories by following a given policy in the Grid World environment.

```mermaid
graph LR
    Start["obtain_episode(policy, start_state, start_action, length)"]

    Init["env.agent_location = state2pos(start_state)\nnext_action = start_action\nnext_state = start_state\nepisode = []"]

    LoopCheck{"length > 0?"}

    Decrement["length -= 1"]

    Step["state = next_state\naction = next_action\n_, reward, done, _, _ = env.step(action)"]

    UpdateState["next_state = pos2state(agent_location)"]

    SampleAction["next_action = np.random.choice(..., p=policy[next_state])"]

    AppendTransition["episode.append({'state', 'action', 'reward', 'next_state', 'next_action'})"]

    DoneCheck{"done == True?"}

    Return["return episode"]

    Start --> Init
    Init --> LoopCheck
    LoopCheck -->|"Yes"| Decrement
    LoopCheck -->|"No"| Return
    Decrement --> Step
    Step --> UpdateState
    UpdateState --> SampleAction
    SampleAction --> AppendTransition
    AppendTransition --> DoneCheck
    DoneCheck -->|"Yes"| Return
    DoneCheck -->|"No"| LoopCheck
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:55-79](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:56-80](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:50-74](), [RL_Learning-main/scripts/solver.py:143-168]()

### Episode Structure

Each episode is a list of dictionaries with the following schema:

```python
{
    'state': int,           # Current state index
    'action': int,          # Action taken (0-4)
    'reward': float,        # Immediate reward received
    'next_state': int,      # Resulting state
    'next_action': int      # Action sampled for next step
}
```

**Important Fix (Issue #8):** As of 2026.2.19, the `obtain_episode()` method now correctly terminates when `done=True`, preventing post-terminal sampling bias [RL_Learning-main/scripts/solver.py:166-167]().

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:75-76](), [RL_Learning-main/README.md:78-80]()

---

## Core Data Structures

### State-Action Value Representation

All MC implementations maintain the following data structures initialized in `__init__()`:

```mermaid
graph TB
    subgraph "Initialization Parameters"
        Env["env: GridEnv instance"]
        Gamma["gama: float = 0.9<br/>(discount factor)"]
    end
    
    subgraph "Derived Dimensions"
        StateSpace["state_space_size = env.size²<br/>Example: 5x5 grid → 25 states"]
        ActionSpace["action_space_size = 5<br/>(up, down, left, right, stay)"]
        RewardSpace["reward_space_size = len(env.reward_list)"]
    end
    
    subgraph "Policy Representation"
        Policy["policy: np.array(25, 5)<br/>π(a|s): probability of action a in state s"]
        MeanPolicy["mean_policy: uniform distribution<br/>All actions equally likely"]
    end
    
    subgraph "Value Functions"
        QValue["qvalue: np.array(25, 5)<br/>Q(s,a): expected return from (s,a)"]
        StateValue["state_value: np.array(25)<br/>V(s): max_a Q(s,a)"]
    end
    
    subgraph "Logging Infrastructure"
        Writer["writer: SummaryWriter('logs')<br/>TensorBoard integration"]
    end
    
    Env --> StateSpace
    Env --> ActionSpace
    Env --> RewardSpace
    
    StateSpace --> Policy
    ActionSpace --> Policy
    
    StateSpace --> QValue
    ActionSpace --> QValue
    
    MeanPolicy --> Policy
    
    QValue --> StateValue
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:18-33](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:18-35](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:12-29]()

### Comparison of Return Tracking

| Algorithm | Return Storage | Visit Tracking | Update Rule |
|-----------|----------------|----------------|-------------|
| **MC_Basic** | `sum_qvalue_list` (temporary) | N/A (fixed num_episode=5) | `Q(s,a) = mean(all_returns)` |
| **MC_Exploring_Starts** | `returns[s][a]` (persistent list) | `visit_list` (per episode) | First-visit: `Q(s,a) = mean(returns[s][a])` |
| **MC_epsilon_greedy** | `returns[s,a]` (cumulative sum) | `num_visits[s,a]` (counter) | Every-visit: `Q(s,a) = returns / num_visits` |

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:133-139](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:114](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:78-100]()

---

## Visualization and Rendering

All three MC implementations inherit visualization methods to display learned policies and state values on the Grid World:

### Policy Visualization

The `show_policy()` method [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:41-47]() renders action probabilities as directional arrows:

```python
def show_policy(self):
    for state in range(self.state_space_size):
        for action in range(self.action_space_size):
            policy = self.policy[state, action]
            self.env.render_.draw_action(
                pos=self.env.state2pos(state),
                toward=policy * 0.4 * self.env.action_to_direction[action],
                radius=policy * 0.1
            )
```

- Arrow direction indicates action (up, down, left, right, stay)
- Arrow length proportional to `policy[state, action]` probability
- Deterministic policies show single arrow per state

### State Value Visualization

The `show_state_value()` method [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:49-53]() overlays numerical values on the grid:

```python
def show_state_value(self, state_value, y_offset=0.2):
    for state in range(self.state_space_size):
        self.env.render_.write_word(
            pos=self.env.state2pos(state),
            word=str(round(state_value[state], 1)),
            y_offset=y_offset,
            size_discount=0.7
        )
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:41-53](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:42-54]()

---

## Usage Examples

### Running MC_Basic

```bash
cd RL_Learning-main/scripts/Chapter5_Monte\ Carlo\ Methods/
python MC_Basic.py
```

**Configuration** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:184-208]():

```python
episode_length = [20]
for i in episode_length:
    gird_world = grid_env.GridEnv(
        size=5,
        target=[2, 3],
        forbidden=[[1, 1], [2, 1], [2, 2], [1, 3], [3, 3], [1, 4]],
        render_mode=''
    )
    solver = MC_Basic(gird_world)
    solver.mc_basic_simple_GUI(length=i, epochs=10)
    
    solver.show_policy()
    solver.show_state_value(solver.state_value, y_offset=0.25)
    gird_world.plot_title("Episode_length = " + str(i))
    gird_world.render()
```

### Running MC_Exploring_Starts

```bash
python MC_Exploring_Starts.py
```

**Configuration** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:150-170]():

```python
episode_length = 2000
solver = MC_Exploring_Starts(gird_world)
solver.mc_exploring_starts_first_visit(length=episode_length)
```

### Running MC_epsilon_greedy

```bash
python MC_epsilon_greedy.py
```

**Configuration** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:112-133]():

```python
episodes = 1000
episode_length = 2000
solver = MC_epsilon_greedy(gird_world)
solver.mc_epsilon_greedy(episodes, episode_length)
```

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:183-208](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:150-170](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:112-133]()

---

## Known Issues and Fixes

### Issue #7: Indentation Bug in MC_Basic

**Fixed in 2026.2.19:** The `mc_basic_simple()` and `mc_basic_simple_GUI()` methods had an indentation error where `sum_qvalue_list.append(sum_qvalue)` was outside the episode loop, causing only the last episode's return to be used instead of all episodes.

**Before Fix:**
```python
for each_episode in episodes:
    sum_qvalue = 0
    for i in range(len(each_episode)):
        sum_qvalue += (self.gama**i) * each_episode[i]['reward']
sum_qvalue_list.append(sum_qvalue)  # WRONG INDENTATION
```

**After Fix** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:134-139]():
```python
for each_episode in episodes:
    sum_qvalue = 0
    for i in range(len(each_episode)):
        sum_qvalue += (self.gama**i) * each_episode[i]['reward']
    sum_qvalue_list.append(sum_qvalue)  # CORRECT
self.qvalue[state][action] = np.mean(sum_qvalue_list)
```

**Sources:** [RL_Learning-main/README.md:84-86](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:133-139]()

### Issue #8: Post-Terminal Sampling

**Fixed in 2026.2.19:** The `obtain_episode()` method now correctly breaks when `done=True`, preventing episodes from continuing after reaching terminal states.

**Fix Applied** [RL_Learning-main/scripts/solver.py:166-167]():
```python
episode.append({...})
if done:
    break  # Stop sampling after terminal state
```

This fix applies to all three MC implementations and is critical for accurate return computation in episodic tasks.

**Sources:** [RL_Learning-main/README.md:78-80](), [RL_Learning-main/scripts/solver.py:166-167](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:77-78]()

---

## Integration with Grid World Environment

All MC methods operate on the `GridEnv` class from [RL_Learning-main/scripts/grid_env.py](), which provides:

### Environment Interface

| Method | Purpose |
|--------|---------|
| `step(action)` | Execute action, return `(obs, reward, done, truncated, info)` |
| `reset()` | Reset agent to initial position `[0,0]` |
| `state2pos(state)` | Convert state index to `[y, x]` coordinates |
| `pos2state(pos)` | Convert `[y, x]` coordinates to state index |
| `render()` | Display current grid visualization |

### State-Action Space

- **States:** Flattened 2D grid indices (e.g., 5×5 grid = 25 states)
- **Actions:** `{0: up, 1: down, 2: left, 3: right, 4: stay}`
- **Rewards:** Defined by `reward_list = [other, target, forbidden, overflow]`

For detailed environment documentation, see page 5.1 (Grid World Environment).

**Sources:** [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:9](), [RL_Learning-main/scripts/grid_env.py]()

---

# Page: Temporal Difference Learning

# Temporal Difference Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py](RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py)
- [RL_Learning-main/scripts/grid_env.py](RL_Learning-main/scripts/grid_env.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



## Purpose and Scope

This document covers the Temporal Difference (TD) learning implementations in the `RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/` directory. TD learning represents a middle ground between Monte Carlo methods (see [4.2](#4.2)) and dynamic programming (see [4.1](#4.1)), enabling online learning from incomplete episodes by bootstrapping value estimates.

The module implements three core TD algorithms:
- **Sarsa** - On-policy TD control
- **Q-learning** - Off-policy TD control  
- **N-step Sarsa** - Multi-step TD with temporal credit assignment

All algorithms operate in the `GridEnv` environment and learn action-value functions (Q-values) through incremental updates. For function approximation extensions of TD methods, see [4.4](#4.4).

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:1-184](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:1-161](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:1-184]()

---

## Temporal Difference Learning Fundamentals

### Core Concept

TD learning updates value estimates based on immediate rewards and bootstrapped estimates of successor states, without waiting for episode completion. The key TD error for state values is:

```
δ_t = R_{t+1} + γV(S_{t+1}) - V(S_t)
```

For action values (Q-values), TD methods update estimates using:

```
Q(S_t, A_t) ← Q(S_t, A_t) + α[R_{t+1} + γQ(S_{t+1}, A_{t+1}) - Q(S_t, A_t)]
```

This combines sampling (like Monte Carlo) with bootstrapping (like dynamic programming).

### Relationship to Stochastic Approximation

TD learning is grounded in stochastic approximation theory, specifically the Robbins-Monro algorithm for finding roots of noisy functions. The learning rate sequence `α_k = 1/k` satisfies the Robbins-Monro conditions (∑α_k = ∞, ∑α_k² < ∞), ensuring convergence to true Q-values under appropriate conditions.

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:12-16](), [RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py:1-63]()

---

## Environment: GridEnv Integration

### State and Action Space

All TD implementations use the `GridEnv` class from [RL_Learning-main/scripts/grid_env.py:32-209](). The environment provides:

| Component | Specification |
|-----------|---------------|
| State Space | `size² = 25` discrete states (5×5 grid) |
| Action Space | 5 discrete actions: `{0: up, 1: right, 2: down, 3: left, 4: stay}` |
| Observation | Dictionary with `agent`, `target`, `barrier` positions |
| Reward Structure | Configured via `reward_list[other, target, forbidden, overflow]` |

### Transition and Reward Dynamics

The environment precomputes transition probabilities `Psa[state, action, next_state]` and reward probabilities `Rsa[state, action, reward_index]` during initialization:

```mermaid
graph TB
    subgraph "GridEnv State Representation"
        State["state (int)<br/>range: 0-24"]
        Pos["pos (np.ndarray)<br/>[x, y]"]
        State2Pos["state2pos(state)"]
        Pos2State["pos2state(pos)"]
        
        State -->|"y = state // size<br/>x = state % size"| State2Pos
        State2Pos --> Pos
        Pos -->|"state = y * size + x"| Pos2State
        Pos2State --> State
    end
    
    subgraph "Dynamics Matrices"
        Psa["Psa[state, action, next_state]<br/>shape: (25, 5, 25)<br/>Transition probabilities"]
        Rsa["Rsa[state, action, reward_idx]<br/>shape: (25, 5, 4)<br/>Reward probabilities"]
        Init["psa_rsa_init()"]
        
        Init --> Psa
        Init --> Rsa
    end
    
    subgraph "Action Mapping"
        ActionDict["action_to_direction<br/>{0: [0,-1], 1: [1,0],<br/>2: [0,1], 3: [-1,0], 4: [0,0]}"]
        ActionIdx["action (int)<br/>range: 0-4"]
        Direction["direction (np.ndarray)<br/>[dx, dy]"]
        
        ActionIdx --> ActionDict
        ActionDict --> Direction
    end
    
    Direction --> Pos
```

The `Psa` and `Rsa` matrices encode deterministic transitions with boundary conditions (wall collisions revert to current state with penalty).

**Sources:** [RL_Learning-main/scripts/grid_env.py:154-206](), [RL_Learning-main/scripts/grid_env.py:86-92](), [RL_Learning-main/scripts/grid_env.py:137-152]()

---

## Sarsa Algorithm Implementation

### Algorithm Overview

Sarsa (State-Action-Reward-State-Action) is an **on-policy** TD control method that learns Q-values by following the current policy. The update rule uses the next action selected by the policy:

```
Q(s_t, a_t) ← Q(s_t, a_t) + α[r_{t+1} + γQ(s_{t+1}, a_{t+1}) - Q(s_t, a_t)]
```

where `a_{t+1}` is chosen according to the current policy `π`.

### Class Structure: Sarsa

```mermaid
graph TB
    subgraph "Sarsa Class Initialization"
        Constructor["__init__(alpha, env)"]
        Gamma["gamma = 0.9<br/>Discount factor"]
        Alpha["alpha<br/>Learning rate parameter"]
        QValue["qvalue: np.ndarray<br/>shape: (25, 5)<br/>Action-value function"]
        Policy["policy: np.ndarray<br/>shape: (25, 5)<br/>Epsilon-greedy policy"]
        Writer["writer: SummaryWriter<br/>Tensorboard logging"]
        
        Constructor --> Gamma
        Constructor --> Alpha
        Constructor --> QValue
        Constructor --> Policy
        Constructor --> Writer
    end
    
    subgraph "Core Methods"
        SarsaAlg["Sarsa_alg(initial_location, epsilon)"]
        ShowPolicy["show_policy()<br/>Visualize policy arrows"]
        ShowValue["show_state_value(state_value)"]
        ObtainEpisode["obtain_episode(policy, start_state, start_action, length)"]
        
        SarsaAlg --> ShowPolicy
        SarsaAlg --> ShowValue
    end
    
    subgraph "Training Loop Components"
        Reset["env.reset()"]
        Step["env.step(action)"]
        QUpdate["Q(s,a) update<br/>Line 112"]
        PolicyUpdate["Epsilon-greedy update<br/>Lines 114-121"]
        
        Reset --> Step
        Step --> QUpdate
        QUpdate --> PolicyUpdate
        PolicyUpdate --> Step
    end
    
    SarsaAlg --> Reset
```

### Training Procedure

The `Sarsa_alg` method implements the full training loop at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:82-128]():

**Episode Loop (1000 episodes):**
1. Reset environment to `initial_state`
2. Select initial action `a_0` using epsilon-greedy policy
3. **Inner loop (until terminal state):**
   - Execute action, observe reward `r` and next state `s'`
   - Select next action `a'` using epsilon-greedy policy (on-policy)
   - Update Q-value: `qvalue[s][a] -= alpha * (qvalue[s,a] - (r + gamma * qvalue[s',a']))`
   - Update policy to epsilon-greedy w.r.t. Q
   - Transition: `s ← s'`, `a ← a'`

**Epsilon-Greedy Policy Update:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:114-121]()

After each step, the policy for the current state is updated so that the greedy action receives probability `1 - epsilon + epsilon / action_space_size` and all other actions receive `epsilon / action_space_size`. This epsilon-greedy form ensures continued exploration.

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:17-38](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:82-128]()

---

## Q-Learning Algorithm Implementation

### Algorithm Overview

Q-learning is an **off-policy** TD control method that learns the optimal action-value function regardless of the policy being followed. The update rule uses the maximum Q-value over all actions:

```
Q(s_t, a_t) ← Q(s_t, a_t) + α[r_{t+1} + γ max_a Q(s_{t+1}, a) - Q(s_t, a_t)]
```

This decouples behavior (exploration) from the learned policy (exploitation).

### Class Structure: Q_learning

The `Q_learning` class at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:17-106]() has identical initialization to `Sarsa`, but differs in the update mechanism.

### Key Difference from Sarsa

**On-policy vs off-policy update target:**

| | Sarsa | Q-learning |
|---|---|---|
| Behavior policy | epsilon-greedy | epsilon-greedy |
| Update target | `Q(s', a')` where `a'` ~ current policy | `max_a Q(s', a)` greedy over all actions |
| Policy type | on-policy | off-policy |

**Diagram: Sarsa vs Q-learning update paths**

```mermaid
graph LR
    subgraph "Sarsa_alg (On-Policy)"
        S1["s_t"]
        A1["a_t (from policy)"]
        R1["r_{t+1}"]
        S2["s_{t+1}"]
        A2["a_{t+1} (from policy)"]
        QUpdate1["Q update uses Q(s_{t+1}, a_{t+1})"]
        S1 --> A1 --> R1 --> S2 --> A2 --> QUpdate1
    end

    subgraph "q_learning (Off-Policy)"
        S3["s_t"]
        A3["a_t (epsilon-greedy)"]
        R2["r_{t+1}"]
        S4["s_{t+1}"]
        MaxA["argmax_a Q(s_{t+1}, a)"]
        QUpdate2["Q update uses max Q(s_{t+1}, a)"]
        S3 --> A3 --> R2 --> S4 --> MaxA --> QUpdate2
    end
```

### Training Procedure

The `q_learning` method at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:59-106]() implements 1000 episodes with the following per-step logic:

- **Action selection** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:74-77](): epsilon-greedy over `self.qvalue[state]`
- **TD target computation** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:84-87](): `td_target = reward + gamma * qvalue[next_state][best_next_action]` where `best_next_action = argmax qvalue[next_state]`
- **Q-value update**: `qvalue[state][action] -= alpha * (qvalue[state][action] - td_target)`

The action selection uses epsilon-greedy for exploration, but the Q-update always bootstraps from the greedy action's value, making it off-policy.

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:17-40](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:59-106]()

---

## N-Step Sarsa Implementation

### Multi-Step Returns

N-step Sarsa extends basic Sarsa by looking ahead `n` steps before bootstrapping. The n-step return is:

```
G_t^(n) = R_{t+1} + γR_{t+2} + ... + γ^(n-1)R_{t+n} + γ^n Q(S_{t+n}, A_{t+n})
```

This provides a trade-off between Monte Carlo (n = ∞) and 1-step TD (n = 1).

### Class Structure: N_step_Sarsa

The `N_step_Sarsa` class at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:17-129]() maintains buffers for states, actions, and rewards to compute n-step returns.

### Training Algorithm Flow

```mermaid
graph TB
    subgraph "Episode Initialization"
        Init["episode_num loop<br/>(1000 episodes)"]
        Reset["env.reset()"]
        InitBuffers["states = [state]<br/>actions = [action]<br/>rewards = [0]"]
        T["T = infinity<br/>t = 0"]
        
        Init --> Reset
        Reset --> InitBuffers
        InitBuffers --> T
    end
    
    subgraph "Step Collection (t < T)"
        Step["env.step(action)<br/>observe reward, next_state"]
        NextAction["next_action ~ policy[next_state]"]
        Append["Append to buffers:<br/>states, actions, rewards"]
        CheckDone["done?"]
        SetT["T = t + 1"]
        
        Step --> NextAction
        NextAction --> Append
        Append --> CheckDone
        CheckDone -->|Yes| SetT
    end
    
    subgraph "N-Step Update (tau >= 0)"
        Tau["tau = t - n + 1"]
        ComputeG["G = sum of discounted rewards<br/>from tau+1 to min(tau+n, T)"]
        Bootstrap["if tau+n < T:<br/>G += gamma^n * Q[s_{tau+n}][a_{tau+n}]"]
        UpdateQ["Q[s_tau][a_tau] += alpha * (G - Q[s_tau][a_tau])"]
        UpdatePolicy["Update epsilon-greedy policy<br/>for state tau"]
        
        Tau --> ComputeG
        ComputeG --> Bootstrap
        Bootstrap --> UpdateQ
        UpdateQ --> UpdatePolicy
    end
    
    T --> Step
    Step --> Tau
    UpdatePolicy --> CheckTerminate["tau == T - 1?"]
    CheckTerminate -->|No| IncT["t += 1"]
    CheckTerminate -->|Yes| Done["Episode complete"]
    IncT --> Step
```

### N-Step Return Calculation

The n-step return is computed at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:102-108]():

- **Reward accumulation**: Sum `gamma^(i - tau - 1) * rewards[i]` for `i` in `[tau+1, min(tau+n, T)]`
- **Bootstrap**: If the episode has not terminated within `n` steps (`tau + n < T`), add `gamma^n * qvalue[states[tau+n]][actions[tau+n]]`
- **Q-value update**: `qvalue[s_tau][a_tau] += alpha * (G - qvalue[s_tau][a_tau])`

The update is applied to `(s_tau, a_tau)` — the state and action that was taken `n` steps earlier, not the current step.

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:59-129](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:76-124]()

---

## Implementation Patterns and Code Reuse

### Shared Infrastructure

All three TD implementations follow a common pattern:

```mermaid
graph TB
    subgraph "Common Base Structure"
        Init["Class Initialization"]
        Hyperparams["gamma = 0.9<br/>alpha (learning rate)<br/>epsilon (exploration)"]
        DataStructures["qvalue: (state_size, action_size)<br/>policy: (state_size, action_size)<br/>state_value: (state_size,)"]
        EnvRef["env: GridEnv reference"]
        
        Init --> Hyperparams
        Init --> DataStructures
        Init --> EnvRef
    end
    
    subgraph "Utility Methods"
        ShowPolicy["show_policy()<br/>Render policy arrows"]
        ShowValue["show_state_value()<br/>Display state values"]
        Writer["SummaryWriter<br/>Tensorboard logging"]
        
        ShowPolicy --> RenderCall["env.render_.draw_action()"]
        ShowValue --> WriteCall["env.render_.write_word()"]
    end
    
    subgraph "Main Training Method"
        MainMethod["Main algorithm method:<br/>- Sarsa_alg()<br/>- q_learning()<br/>- n_step_Sarsa_alg()"]
        EpochLoop["1000 episode loop"]
        Metrics["Collect total_rewards,<br/>episode_lengths"]
        
        MainMethod --> EpochLoop
        EpochLoop --> Metrics
    end
    
    Init --> ShowPolicy
    Init --> MainMethod
    MainMethod --> ShowPolicy
```

### Policy Representation

All implementations use a 2D array `policy[state, action]` representing the probability of taking each action in each state. The epsilon-greedy update pattern is identical across algorithms:

| Component | Value |
|-----------|-------|
| Greedy action probability | `1 - epsilon + epsilon / action_space_size` |
| Non-greedy action probability | `epsilon / action_space_size` |
| Policy shape | `(25, 5)` for 5×5 grid with 5 actions |
| Initialization | Uniform policy: `1/5` for all actions |

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:26-36](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:26-36]()

---

## Algorithm Comparison

### Behavioral Characteristics

| Algorithm | Policy Type | Update Target | Buffer Requirement | Convergence |
|-----------|-------------|---------------|-------------------|-------------|
| **Sarsa** | On-policy | `Q(s', a')` where `a'` ~ π | Single transition | Converges to π-optimal Q |
| **Q-learning** | Off-policy | `max_a Q(s', a)` | Single transition | Converges to optimal Q* |
| **N-step Sarsa** | On-policy | n-step return with bootstrap | Buffers of size n | Faster convergence, higher variance |

### Update Equation Comparison

**Diagram: Q-value update targets across all three algorithms**

```mermaid
graph TD
    subgraph "1-Step Methods"
        SarsaUpdate["Sarsa_alg update target:<br/>r + gamma * Q(s_next, a_next)<br/>where a_next is from policy"]
        QLUpdate["q_learning update target:<br/>r + gamma * max_a Q(s_next, a)<br/>greedy over all actions"]
    end

    subgraph "N-Step Method"
        NStepUpdate["n_step_Sarsa_alg update target:<br/>G = sum(gamma^i * r_i) + gamma^n * Q(s_{tau+n}, a_{tau+n})<br/>applied to (s_tau, a_tau)"]
    end

    subgraph "Shared Hyperparameters"
        Alpha["alpha: learning rate, default 0.1"]
        Gamma["gama/gamma: discount factor, default 0.9"]
        Epsilon["epsilon: exploration rate, default 0.1"]
        N["n: look-ahead steps (N_step_Sarsa only), default 3"]
    end

    Alpha --> SarsaUpdate
    Alpha --> QLUpdate
    Alpha --> NStepUpdate
    Gamma --> SarsaUpdate
    Gamma --> QLUpdate
    Gamma --> NStepUpdate
    Epsilon --> SarsaUpdate
    Epsilon --> QLUpdate
    N --> NStepUpdate
```

Note: `Sarsa` uses `self.gama` while `Q_learning` uses `self.gamma` — the attribute names differ by a typo across the two files, but both default to `0.9`.

### Performance Metrics

All algorithms track two metrics during training:
- `total_rewards`: Cumulative reward per episode
- `episode_lengths`: Number of steps to reach target state

These are plotted using matplotlib at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:162-183]() and equivalent sections in other implementations.

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:112](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:84-87](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:102-108]()

---

## Training Pipeline and Execution

### Typical Execution Flow

```mermaid
graph TB
    subgraph "Main Execution"
        Main["if __name__ == '__main__'"]
        CreateEnv["grid_world = GridEnv(<br/>size=5,<br/>target=[2,3],<br/>forbidden=[[1,1],[2,1],...])"]
        CreateSolver["solver = Sarsa/Q_learning/N_step_Sarsa(<br/>alpha=0.1,<br/>env=grid_world)"]
        Timer["start_time = time.time()"]
        
        Main --> CreateEnv
        CreateEnv --> CreateSolver
        CreateSolver --> Timer
    end
    
    subgraph "Training Execution"
        SetInit["initial_location = [0,0]"]
        RunAlg["total_rewards, episode_lengths =<br/>solver.[algorithm_name](<br/>initial_location)"]
        EndTimer["end_time = time.time()<br/>cost_time = end - start"]
        
        Timer --> SetInit
        SetInit --> RunAlg
        RunAlg --> EndTimer
    end
    
    subgraph "Visualization and Results"
        PrintResults["Print trained policy,<br/>cost_time, trajectory length"]
        ShowPolicy["solver.show_policy()"]
        ShowValue["solver.show_state_value()"]
        Render["grid_world.render()"]
        Plot["matplotlib plots:<br/>- total_rewards vs episode<br/>- episode_lengths vs episode"]
        
        EndTimer --> PrintResults
        PrintResults --> ShowPolicy
        ShowPolicy --> ShowValue
        ShowValue --> Render
        Render --> Plot
    end
```

### Example Usage

Each script's `__main__` block follows the same pattern. For the Sarsa case, see [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:130-183]():

1. Construct `GridEnv` with `size=5`, a target cell, and forbidden cells
2. Instantiate `Sarsa(alpha=0.1, env=grid_world)`
3. Call `solver.Sarsa_alg(initial_location=[0,0])` to train for 1000 episodes
4. Call `solver.show_policy()` and `solver.show_state_value()` then `grid_world.render()` to visualize the result
5. Plot `total_rewards` and `episode_lengths` per episode using matplotlib

The Q-learning and N-step Sarsa entry points follow identical structure: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:107-160](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:130-183]().

### Configuration Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `size` | Grid dimension | 5 (5×5 grid) |
| `target` | Goal position | `[2, 3]` |
| `forbidden` | Obstacle positions | List of `[x, y]` coordinates |
| `render_mode` | Visualization mode | `''` (live), `'video'` (save) |
| `alpha` | Learning rate | 0.1 |
| `epsilon` | Exploration rate | 0.1 |
| `n` | N-step lookahead | 3 |

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:130-184](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:107-161](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:130-184]()

---

## Integration with Visualization System

### Rendering Capabilities

All TD implementations leverage the `render.Render` class through `GridEnv.render_`:

**Policy Visualization:**
- `show_policy()` draws arrows at each grid position indicating action probabilities
- Arrow direction corresponds to `action_to_direction` mapping
- Arrow size scales with policy probability

**Value Visualization:**
- `show_state_value()` displays numeric state values at each grid cell
- Uses `env.render_.write_word()` with configurable offsets

**Trajectory Recording:**
- `env.render_.trajectory` accumulates agent movements
- Can be saved as video with `render_mode='video'`

### TensorBoard Integration

All implementations instantiate `SummaryWriter("logs")` at [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:32](), enabling training metric logging for TensorBoard visualization.

**Sources:** [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:41-53](), [RL_Learning-main/scripts/grid_env.py:117-128]()

---

# Page: Function Approximation

# Function Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py](RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py)
- [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py](RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py)
- [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py](RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



## Overview

Function approximation implementations live in two places:

- **`RL_Learning-main/scripts/Chapter8_Value Function Approximaton/`** — three standalone Chapter 8 scripts
- **`RL_Learning-main/scripts/solver.py`** — the `Solve` base class, which also contains equivalent method implementations (`gfv`, `gfv_a`, `td_value_approximation`, `sarsa_function_approximation`, `qlearning_function_approximation`)

The three Chapter 8 scripts are:

1. **`1.TD-Linear.py`** — State value estimation using TD(0) with linear function approximation
2. **`2.Sarsa with function approximation.py`** — On-policy action-value learning (SARSA) with linear features
3. **`3.Q-learning with function approximation.py`** — Off-policy action-value learning (Q-learning) with linear features

All implementations replace tabular value representations with parameterized functions `v̂(s, w) = φ(s)ᵀw` or `q̂(s, a, w) = φ(s, a)ᵀw`, where `w` is a weight vector learned online.

**Related Pages**: 
- Dynamic Programming: [4.1]()
- Monte Carlo Methods: [4.2]()
- Temporal Difference Learning: [4.3]()
- Deep Q-Networks: [4.5]()

Sources: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:23-45](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:17-39](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:17-39](), [RL_Learning-main/scripts/solver.py:422-700]()

---

## Linear Function Approximation

All three implementations use linear function approximation where value estimates are computed as:

```
v̂(s, w) = φ(s)ᵀw  or  q̂(s, a, w) = φ(s, a)ᵀw
```

where `φ(s)` is a feature vector extracted from state `s` and `w` is a weight vector. The implementations support two types of basis functions:

- **Polynomial basis**: Features are products of normalized state coordinates raised to various powers
- **Fourier basis**: Features are cosine terms of normalized state coordinates

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:85-120](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:78-121]()

---

## Feature Engineering

The quality of function approximation depends critically on the choice of features. The codebase implements two feature basis families: polynomial features and Fourier features.

### Polynomial Features

Polynomial features construct a feature vector by combining normalized state coordinates raised to various powers. For a 2D grid world with position `(x, y)`, polynomial features of order `ord` generate all terms up to degree `ord`:

```
φ(s) = [1, x, y, x², xy, y², x³, x²y, xy², y³, ...]
```

**Normalization**: Coordinates are centered and normalized to `[-1, 1]` to improve numerical stability:
```python
x_normalized = (x - (env.size - 1) * 0.5) / (env.size - 1)
y_normalized = (y - (env.size - 1) * 0.5) / (env.size - 1)
```

The implementation generates `sum(1 to ord+1) = (ord+1)(ord+2)/2` features.

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:109-119]()

### Fourier Features

The `get_feature_vector()` method with `fourier=True` generates features using:

```
φ(s) = [cos(π(i·x_normalized + j·y_normalized)) for i in 0..ord, j in 0..ord]
```

Normalization is performed as:
```python
x_normalized = x / self.env.size
y_normalized = y / self.env.size
```

This produces `(ord + 1)²` features. For example, with `ord=2`, the feature vector contains 9 elements.

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:100-107]()

### State-Action Feature Vectors

The `get_feature_vector_with_action()` method generates features for action-value approximation by concatenating state features with one-hot encoded actions:

```python
feature_vector = [1]  # Constant term
for i in range(1, ord + 1):
    for j in range(i + 1):
        feature_vector.append((x_normalized ** (i - j)) * (y_normalized ** j))
feature_vector = np.array(feature_vector)

# One-hot encode action
action_feature_vector = np.zeros(self.action_space_size)
action_feature_vector[action] = 1

# Concatenate
return np.concatenate((feature_vector, action_feature_vector), axis=0)
```

This produces a feature vector of size `(polynomial_features + action_space_size)`.

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:102-121]()

---

## TD-Linear Implementation

The `TD_learning_with_FunctionApproximation` class in [1.TD-Linear.py]() implements state value estimation using linear function approximation. The main method is `td_state_value_hat()`.

**TD-Linear Data Flow:**

```mermaid
graph TB
    Init["Initialize weights w ~ N(0,1)<br/>[1.TD-Linear.py:209]"]
    Episode["obtain_episode()<br/>Generate episode using mean_policy<br/>[1.TD-Linear.py:223]"]
    Sample["For each (s, r, s') in episode"]
    PhiS["get_feature_vector(fourier, state, ord)<br/>φ(s)<br/>[1.TD-Linear.py:233]"]
    PhiNext["get_feature_vector(fourier, next_state, ord)<br/>φ(s')<br/>[1.TD-Linear.py:234]"]
    TDError["Compute TD error<br/>δ = r + γ·φ(s')ᵀw - φ(s)ᵀw<br/>[1.TD-Linear.py:235]"]
    Update["Update weights<br/>w += α·δ·φ(s)<br/>[1.TD-Linear.py:236]"]
    Eval["Compute value estimates<br/>v̂(s) = φ(s)ᵀw for all s<br/>[1.TD-Linear.py:238-239]"]
    RMSE["Calculate RMSE vs ground truth<br/>[1.TD-Linear.py:240]"]
    
    Init --> Episode
    Episode --> Sample
    Sample --> PhiS
    Sample --> PhiNext
    PhiS --> TDError
    PhiNext --> TDError
    TDError --> Update
    Update --> Eval
    Eval --> RMSE
    RMSE --> Episode
```

The implementation computes ground truth using `policy_evaluation()` [1.TD-Linear.py:201]() and tracks RMSE between approximated and true state values over training epochs.

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:192-251]()

---

## SARSA with Function Approximation

The `Sarsa` class in [2.Sarsa with function approximation.py]() implements on-policy TD control with linear function approximation. The main training method is `Sarsa_alg_with_approximation()`.

**Weight Update Rule:**
```
w ← w + α [r + γ·q̂(s', a', w) - q̂(s, a, w)] φ(s, a)
```

where `a'` is selected using the current ε-greedy policy.

**Key Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `get_feature_vector_with_action()` | Extract φ(s, a) features | [78-121]() |
| `epsilon_greedy_policy()` | Select action using ε-greedy | [123-141]() |
| `update_policy()` | Update policy to ε-greedy based on Q-values | [143-165]() |
| `Sarsa_alg_with_approximation()` | Main training loop | [171-232]() |

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:17-232]()

---

**SARSA Training Loop:**

```mermaid
graph TD
    InitW["Initialize w ~ N(0,1)<br/>[2.Sarsa:176]"]
    ResetEnv["env.reset()<br/>[2.Sarsa:179]"]
    InitState["Set state to initial_location<br/>[2.Sarsa:184]"]
    SelectA["epsilon_greedy_policy(state, w, ord, ε)<br/>[2.Sarsa:187]"]
    Step["env.step(action)<br/>[2.Sarsa:194]"]
    NextState["next_state = env.pos2state()<br/>[2.Sarsa:197]"]
    SelectNext["epsilon_greedy_policy(next_state, w, ord, ε)<br/>[2.Sarsa:202]"]
    Features["get_feature_vector_with_action()<br/>φ(s,a) and φ(s',a')<br/>[2.Sarsa:205-206]"]
    QValues["q_sa = φ(s,a)ᵀw<br/>q_sa_next = φ(s',a')ᵀw<br/>[2.Sarsa:212-213]"]
    TDError["td_error = r + γ·q_sa_next - q_sa<br/>[2.Sarsa:217]"]
    UpdateW["w = w + α·td_error·φ(s,a)<br/>[2.Sarsa:218]"]
    UpdatePol["update_policy(state, w, ord, ε)<br/>[2.Sarsa:224]"]
    Transition["state ← next_state<br/>action ← next_action<br/>[2.Sarsa:227-228]"]
    Done{"done?"}
    
    InitW --> ResetEnv
    ResetEnv --> InitState
    InitState --> SelectA
    SelectA --> Step
    Step --> NextState
    NextState --> SelectNext
    SelectNext --> Features
    Features --> QValues
    QValues --> TDError
    TDError --> UpdateW
    UpdateW --> UpdatePol
    UpdatePol --> Transition
    Transition --> Done
    Done -->|No| Step
    Done -->|Yes| ResetEnv
```

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:171-232]()

---

## Q-Learning with Function Approximation

The `Sarsa` class in `3.Q-learning with function approximation.py` implements Q-learning (note: the class is named `Sarsa` but contains Q-learning logic). The main method is `Q_learning_alg_with_approximation()`.

**Weight Update Rule:**
```
w ← w + α [r + γ·max_a' q̂(s', a', w) - q̂(s, a, w)] φ(s, a)
```

The key difference from SARSA is using `max_a' q̂(s', a', w)` as the bootstrap target rather than the Q-value of the next action actually taken.

**`get_max_q_value()` — Key Difference from SARSA:**

This method evaluates all actions at `next_state` and returns the maximum. SARSA uses `q̂(s', a', w)` directly from the on-policy action, whereas Q-learning uses the maximum over all actions (off-policy):

[RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:167-179]()

The TD error then uses this maximum value:

[RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:229-237]()

**SARSA vs Q-Learning Comparison:**

| | SARSA | Q-Learning |
|---|---|---|
| Bootstrap target | `q̂(s', a', w)` where `a'` is on-policy | `max_a q̂(s', a, w)` |
| Policy | On-policy (ε-greedy) | Off-policy (behavior: ε-greedy; target: greedy) |
| `get_max_q_value()` | Not needed | Required |
| Update style | `td_error = r + γ·q_sa_next - q_sa` | `td_error = r + γ·max_q_next_state - q_sa` |

Sources: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:167-251]()

---

## Implementation Structure

**File Organization:**

```mermaid
graph TB
    SolverPy["solver.py\nSolve class"]
    Ch8["Chapter8_Value Function Approximaton/"]
    TD["1.TD-Linear.py\nTD_learning_with_FunctionApproximation"]
    Sarsa2["2.Sarsa with function approximation.py\nSarsa"]
    QL["3.Q-learning with function approximation.py\nSarsa"]
    GridEnv["grid_env.py\nGridEnv"]
    Render["render.py\nRender"]

    Ch8 --> TD
    Ch8 --> Sarsa2
    Ch8 --> QL
    TD --> GridEnv
    Sarsa2 --> GridEnv
    QL --> GridEnv
    TD --> Render
    SolverPy --> GridEnv
    SolverPy --> Render
```

**Class Structures:**

| File | Class | Key FA Methods |
|------|-------|----------------|
| `solver.py` | `Solve` | `gfv()`, `gfv_a()`, `td_value_approximation()`, `sarsa_function_approximation()`, `qlearning_function_approximation()` |
| `1.TD-Linear.py` | `TD_learning_with_FunctionApproximation` | `get_feature_vector()`, `td_state_value_hat()`, `policy_evaluation()` |
| `2.Sarsa with function approximation.py` | `Sarsa` | `get_feature_vector_with_action()`, `epsilon_greedy_policy()`, `update_policy()`, `Sarsa_alg_with_approximation()` |
| `3.Q-learning with function approximation.py` | `Sarsa` | `get_feature_vector_with_action()`, `epsilon_greedy_policy()`, `get_max_q_value()`, `Q_learning_alg_with_approximation()` |

> **Note:** The class in `3.Q-learning with function approximation.py` is named `Sarsa` but implements Q-learning. The two files share nearly identical class structure, differing only in the TD target computation.

All classes use `grid_env.GridEnv` for environment simulation (see page [5.1]()).

Sources: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:23-44](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:17-39](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:17-39](), [RL_Learning-main/scripts/solver.py:422-700]()

---

## Feature Dimensionality

The feature vector dimensions depend on the basis type and order parameter:

| Basis | Order | Dimension | Calculation |
|-------|-------|-----------|-------------|
| Polynomial (state only) | ord | `(ord+1)(ord+2)/2` | Sum of 1 to ord+1 |
| Fourier (state only) | ord | `(ord+1)²` | Grid of cosine terms |
| Polynomial (state-action) | ord | `(ord+1)(ord+2)/2 + action_space_size` | State features + one-hot action |
| Fourier (state-action) | ord | `(ord+1)² + action_space_size` | State features + one-hot action |

**Example Feature Dimensions:**

For a 5×5 grid world (`state_space_size=25`, `action_space_size=5`):

```python
# Polynomial, ord=2, state only
dim = (2+1)*(2+2)/2 = 6 features

# Fourier, ord=5, state only  
dim = (5+1)² = 36 features

# Polynomial, ord=2, state-action
dim = 6 + 5 = 11 features
```

The dimension is computed in the initialization:
```python
dim = (ord + 1) ** 2 if fourier else np.arange(ord + 2).sum()
```

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:208](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:175]()

---

## Hyperparameters

The implementations use the following hyperparameters:

**Learning Rates:**

| Algorithm | Parameter Name | Default/Example Value | File Location |
|-----------|----------------|----------------------|---------------|
| TD-Linear | `alpha` | 0.0005 | [1.TD-Linear.py:264]() |
| SARSA-FA | `learning_rate` | 0.001 | [2.Sarsa with function approximation.py:250]() |
| Q-Learning-FA | `learning_rate` | 0.001 | [3.Q-learning with function approximation.py:269]() |

**Other Parameters:**

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `gamma` | Discount factor | 0.9 (all implementations) |
| `epsilon` | Exploration rate for ε-greedy | 0.1 (10% exploration) |
| `ord` | Feature order | 1-5 for polynomial, 1-10 for Fourier |
| `epochs` | Training episodes | 1000-5000 |
| `episode_len` | Steps per episode | 50 |

**Discount Factor Initialization:**
```python
self.gamma = 0.9  # [1.TD-Linear.py:25]
self.gama = 0.9   # [2.Sarsa:19, 3.Q-learning:19] (note: typo "gama")
```

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:24-26](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:18-20]()

---

## Training Stability

The implementations include several design choices for stable training:

**Weight Initialization:**
```python
w = np.random.default_rng().normal(size=dim)  # Sample from N(0,1)
```
This initializes weights from a standard normal distribution.

**Feature Normalization:**
- Polynomial features: coordinates centered and normalized to `[-1, 1]`
  ```python
  x_normalized = (x - (self.env.size - 1) * 0.5) / (self.env.size - 1)
  ```
- Fourier features: coordinates normalized to `[0, 1]`
  ```python
  x_normalized = x / self.env.size
  ```

**Progress Monitoring:**

TD-Linear includes RMSE tracking:
```python
rmse.append(np.sqrt(np.mean((value_hat - self.state_value) ** 2)))
```

SARSA and Q-learning track:
- `total_rewards`: cumulative reward per episode
- `episode_lengths`: steps until episode termination

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:209-240](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:106-107]()

---

## Visualization

The main scripts generate several types of plots:

**TD-Linear Visualizations [1.TD-Linear.py:271-306]():**

1. **3D Surface Plots**: Compare true state values vs approximated values
   ```python
   ax_surf_true.plot_surface(X, Y, Z)  # True values
   ax_surf_hat.plot_surface(X, Y, Z1)  # Approximated values
   ```

2. **RMSE Curve**: Track approximation error over epochs
   ```python
   ax_rmse.plot(rmse)
   ```

3. **Grid Overlay**: Display values on the grid world
   ```python
   solver.show_state_value(state_value=solver.state_value, y_offset=-0.25)
   solver.show_state_value(state_value=state_value_hat, y_offset=0.25)
   ```

**SARSA/Q-Learning Visualizations [2.Sarsa:267-288]():**

1. **Total Rewards per Episode**
   ```python
   plt.plot(range(1, len(total_rewards) + 1), total_rewards)
   ```

2. **Episode Length over Time**
   ```python
   plt.plot(range(1, len(episode_lengths) + 1), episode_lengths)
   ```

3. **Policy Visualization**
   ```python
   solver.show_policy()  # Draw arrows showing action probabilities
   ```

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:271-310](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:260-288]()

---

## Usage Examples

**TD-Linear:**
```python
# [1.TD-Linear.py:254-268]
grid_world = grid_env.GridEnv(
    size=5, target=[2, 3],
    forbidden=[[1, 1], [2, 1], [2, 2], [1, 3], [3, 3], [1, 4]],
    render_mode='', reward_list=[0, 1, -1, -1]
)
solver = TD_learning_with_FunctionApproximation(alpha=0.0005, env=grid_world)
state_value_hat, rmse = solver.td_state_value_hat(epochs=5000, episode_len=50)
```

**SARSA with Function Approximation:**
```python
# [2.Sarsa:236-250]
grid_world = grid_env.GridEnv(size=5, target=[2, 3], forbidden=..., render_mode='')
solver = Sarsa(alpha=0.1, env=grid_world)
total_rewards, episode_lengths = solver.Sarsa_alg_with_approximation(
    initial_location=[0, 0]
)
```

**Q-Learning with Function Approximation:**
```python
# [3.Q-learning:255-269]
solver = Sarsa(alpha=0.1, env=grid_world)
total_rewards, episode_lengths = solver.Q_learning_alg_with_approximation(
    initial_location=[0, 0]
)
```

**Sources**: [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:254-268](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:236-250](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:255-269]()

---

## Summary and Key Takeaways

Function approximation extends reinforcement learning algorithms from small tabular settings to larger, more realistic problems. The `RL_Learning-main` module provides educational implementations demonstrating:

**Core Concepts**:
- Linear function approximation using polynomial and Fourier basis functions
- Semi-gradient TD methods for value and action-value learning
- Feature engineering trade-offs (order, basis type, dimensionality)

**Algorithms Implemented**:
| Algorithm | Method | File |
|-----------|--------|------|
| TD-Linear | State value approximation | [1.TD-Linear.py]() |
| SARSA-FA | On-policy action-value learning | [2.Sarsa with function approximation.py]() |
| Q-Learning-FA | Off-policy action-value learning | [3.Q-learning with function approximation.py]() |

**Key Code Components**:
- `gfv()` / `get_feature_vector()`: State feature extraction
- `gfv_a()` / `get_feature_vector_with_action()`: State-action feature extraction
- Weight update loops implementing semi-gradient TD methods
- Visualization utilities for assessing approximation quality

**Limitations and Extensions**:
- Linear approximation may be insufficient for complex problems
- Neural networks (DQN) provide more powerful approximation (see `model.py`)
- Function approximation with off-policy learning can be unstable
- Advanced techniques (target networks, experience replay) address these issues

For neural network-based approximation using deep Q-networks, refer to the DQN implementations in the `model.py` module and related training scripts.

**Sources**: [RL_Learning-main/scripts/solver.py:16-850](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/1.TD-Linear.py:1-270](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/2.Sarsa with function approximation.py:1-289](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/3.Q-learning with function approximation.py:1-308]()

---

# Page: Deep Q-Networks and Actor-Critic

# Deep Q-Networks and Actor-Critic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter10_Actor Critic/1.[QAC]Simplest actor critic.py](RL_Learning-main/scripts/Chapter10_Actor Critic/1.[QAC]Simplest actor critic.py)
- [RL_Learning-main/scripts/Chapter10_Actor Critic/2.[A2C]Advantage actor critic.py](RL_Learning-main/scripts/Chapter10_Actor Critic/2.[A2C]Advantage actor critic.py)
- [RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py](RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py)
- [RL_Learning-main/scripts/Chapter10_Actor Critic/3.[Importance sampling]Off-policy actor critic.py](RL_Learning-main/scripts/Chapter10_Actor Critic/3.[Importance sampling]Off-policy actor critic.py)
- [RL_Learning-main/scripts/Chapter10_Actor Critic/4.[DPG]Deterministic actor critic.py](RL_Learning-main/scripts/Chapter10_Actor Critic/4.[DPG]Deterministic actor critic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py](RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py)
- [RL_Learning-main/scripts/model.py](RL_Learning-main/scripts/model.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



## Purpose and Scope

This page documents the deep reinforcement learning implementations in the `RL_Learning-main` educational module, specifically covering Chapter 8's Deep Q-Networks (DQN) and Chapter 10's Actor-Critic methods. These algorithms represent the transition from tabular methods (see [Temporal Difference Learning](#4.3)) and linear function approximation (see [Function Approximation](#4.4)) to deep neural network-based RL.

The implementations here serve as foundational knowledge for understanding the advanced multi-agent algorithms like MADDPG (see [MADDPG](#2.1)) and MATD3 (see [MATD3](#2.2)), which extend these single-agent deep RL techniques to multi-agent settings.

**Key components covered:**
- **Deep Q-Networks**: Neural network-based Q-learning with experience replay and target networks
- **Importance Sampling**: Off-policy correction technique for policy evaluation
- **Actor-Critic Variants**: Planned implementations including QAC, A2C, Off-Policy AC, and DPG

---

## Deep Q-Networks (DQN)

### Overview and Architecture

The DQN implementation extends Q-learning from tabular representations to deep neural networks, enabling value function approximation in large state spaces. The algorithm introduces two key stabilization techniques: experience replay and a separate target network.

**DQN Training Flow**

```mermaid
graph TD
    ENV["GridEnv Environment"] --> EPISODE["obtain_episode()"]
    EPISODE --> REPLAY["Replay Buffer<br/>(data_iter)"]
    
    REPLAY --> BATCH["Mini-batch Sampling"]
    
    BATCH --> QMAIN["Main Q-Network<br/>QNET(input_dim=3)"]
    BATCH --> QTARGET["Target Q-Network<br/>q_target_net"]
    
    QMAIN --> QVAL["Q(s,a) Prediction"]
    QTARGET --> QSTAR["max_a Q'(s',a)"]
    
    QSTAR --> YTARGET["y = r + γ·max_a Q'(s',a)"]
    REWARD["Reward"] --> YTARGET
    
    YTARGET --> LOSS["MSE Loss"]
    QVAL --> LOSS
    
    LOSS --> OPT["SGD Optimizer"]
    OPT --> UPDATE["Update Main Network"]
    
    UPDATE --> SYNC["Soft Update Target<br/>(every update_step)"]
    SYNC --> QTARGET
    
    UPDATE --> POLICY["Extract Greedy Policy<br/>π(s) = argmax_a Q(s,a)"]
    POLICY --> EVAL["State Value Estimation"]
```

**Sources:** [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:1-257]()

### Neural Network Architecture

The `QNET` class implements a fully-connected feedforward network for Q-value approximation. The network takes a state-action tuple encoded as a 3-dimensional vector `(y, x, action)` and outputs a scalar Q-value.

**QNET Architecture Diagram**

```mermaid
graph LR
    INPUT["Input Layer<br/>(y, x, action)<br/>dim=3"] --> FC1["Linear(3 → 128)<br/>+ ReLU"]
    FC1 --> FC2["Linear(128 → 64)<br/>+ ReLU"]
    FC2 --> FC3["Linear(64 → 32)<br/>+ ReLU"]
    FC3 --> OUTPUT["Linear(32 → 1)<br/>Q(s,a) Value"]
```

| Layer | Input Dimension | Output Dimension | Activation |
|-------|----------------|------------------|------------|
| fc1 | 3 | 128 | ReLU |
| fc2 | 128 | 64 | ReLU |
| fc3 | 64 | 32 | ReLU |
| fc4 | 32 | 1 | Linear |

The network architecture is defined in [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:18-33]():

```python
class QNET(nn.Module):
    def __init__(self, input_dim=3, output_dim=1):
        super(QNET, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(in_features=input_dim, out_features=128),
            nn.ReLU(),
            nn.Linear(in_features=128, out_features=64),
            nn.ReLU(),
            nn.Linear(in_features=64, out_features=32),
            nn.ReLU(),
            nn.Linear(in_features=32, out_features=output_dim),
        )
```

**Sources:** [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:18-33]()

### DQN Training Procedure

The `DQN.dqn()` method implements the complete training loop with the following components:

**Key Training Parameters**

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `learning_rate` | 0.0015 | SGD optimizer step size |
| `episode_length` | 5000 | Number of transitions in replay buffer |
| `epochs` | 600 | Training iterations through replay buffer |
| `batch_size` | 100 | Mini-batch size for gradient updates |
| `update_step` | 10 | Frequency of target network synchronization |
| `gama` | 0.9 | Discount factor γ |

**Training Algorithm Steps**

```mermaid
graph TD
    INIT["Initialize Networks<br/>q_net, q_target_net<br/>with same parameters"] --> GEN["Generate Episode<br/>obtain_episode()"]
    
    GEN --> CREATE["Create Replay Buffer<br/>get_data_iter()"]
    
    CREATE --> EPOCH["For epoch in range(epochs)"]
    EPOCH --> BATCH_LOOP["For each batch in data_iter"]
    
    BATCH_LOOP --> COMPUTE_Q["Compute Q(s,a)<br/>q_net(state_action)"]
    
    BATCH_LOOP --> COMPUTE_MAX["Compute max_a Q'(s',a)<br/>Loop over all actions"]
    COMPUTE_MAX --> TARGET_VAL["y = r + γ·max_a Q'(s',a)"]
    
    COMPUTE_Q --> LOSS_CALC["loss = MSE(Q(s,a), y)"]
    TARGET_VAL --> LOSS_CALC
    
    LOSS_CALC --> BACKPROP["optimizer.zero_grad()<br/>loss.backward()<br/>optimizer.step()"]
    
    BACKPROP --> CHECK["i % update_step == 0?"]
    CHECK -->|Yes| SYNC_TARGET["q_target_net.load_state_dict<br/>(q_net.state_dict())"]
    CHECK -->|No| BATCH_LOOP
    
    SYNC_TARGET --> BATCH_LOOP
    
    BATCH_LOOP --> EXTRACT["Extract Greedy Policy<br/>π(s) = argmax_a Q(s,a)"]
    EXTRACT --> EPOCH
    
    EPOCH --> METRICS["Compute RMSE<br/>Compare to previous value"]
```

The target value computation iterates over all possible actions to find the maximum Q-value for the next state [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:183-187]():

```python
for action in range(self.action_space_size):
    s_a = torch.cat((next_state, torch.full((batch_size, 1), action)), dim=1)
    q_value_target = torch.cat((q_value_target, q_target_net(s_a)), dim=1)
q_star = torch.max(q_value_target, dim=1, keepdim=True)[0]
y_target_value = reward + self.gama * q_star
```

**Sources:** [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:161-225]()

### Auxiliary Network Architectures

The implementation also defines several other network architectures for comparison and future extensions:

**PolicyNet**: Stochastic policy network with softmax output
- Input: State coordinates `(y, x)`, dimension 2
- Output: Action probabilities, dimension 5
- Architecture: `2 → 100 (ReLU) → 5 (Softmax)`
- Defined in [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:36-48]()

**DPolicyNet**: Deterministic policy network
- Input: State coordinates `(y, x)`, dimension 2
- Output: Continuous action value, dimension 1
- Architecture: `2 → 100 (ReLU) → 1`
- Defined in [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:51-62]()

**ValueNet**: State value function approximator
- Input: State coordinates `(y, x)`, dimension 2
- Output: State value V(s), dimension 1
- Architecture: `2 → 100 (ReLU) → 1`
- Defined in [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:65-76]()

These auxiliary networks (`PolicyNet`, `DPolicyNet`, `ValueNet`) are designed for actor-critic implementations and policy gradient methods, establishing the foundation for the algorithms in Chapter 10.

**Sources:** [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:36-76]()

---

## Importance Sampling

### Theory and Implementation

Importance sampling is a variance reduction technique that enables off-policy learning by correcting for the distribution mismatch between the behavior policy (from which data is collected) and the target policy (being evaluated or improved).

**Importance Sampling Concept**

```mermaid
graph LR
    P0["Target Distribution p₀<br/>E.g., p=[0.5, 0.5]"] 
    P1["Behavior Distribution p₁<br/>E.g., p=[0.8, 0.2]"]
    
    P1 --> SAMPLE["Sample from p₁<br/>X ~ p₁"]
    SAMPLE --> VALUES["Values: {1, -1}"]
    
    VALUES --> AVG["Ordinary Average<br/>Σxᵢ / n"]
    VALUES --> CORRECT["Importance Correction<br/>Σ(p₀(xᵢ)/p₁(xᵢ))·xᵢ / n"]
    
    CORRECT --> RATIO["Importance Ratio<br/>ρ(x) = p₀(x) / p₁(x)"]
    
    P0 -.->|"True expectation"| CORRECT
```

The `Importance_sampling` class demonstrates this technique with a simple discrete distribution example.

**Sources:** [RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py:1-77]()

### Class Structure and Methods

The implementation consists of three primary methods:

**Class Architecture**

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__` | Initialize distributions | Store p₀ and p₁ probabilities |
| `sampling()` | Generate samples from p₁ | `np.random.choice()` with p₁ distribution |
| `calculate()` | Compute importance-weighted average | Apply importance ratio ρ = p₀/p₁ |
| `render()` | Visualize results | Plot samples, ordinary average, and IS estimate |

**Importance Ratio Calculation**

The core importance sampling computation is performed in [RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py:32-39]():

```python
p_xi1 = np.where(self.p1_samples == -1, self.p1_probability[1], self.p1_probability[0])
p_xi0 = np.where(self.p1_samples == -1, self.p0_probability[1], self.p0_probability[0])
# Core importance sampling
importance_p0_samples = (p_xi0/p_xi1) * self.p1_samples

cumulative_sum = np.cumsum(importance_p0_samples)
cumulative_importance_p0_average = cumulative_sum / np.arange(1, len(importance_p0_samples) + 1)
```

**Computational Flow**

```mermaid
graph TD
    INIT["Importance_sampling<br/>p0_probability, p1_probability"] --> SAMPLE["sampling(sampling_size)"]
    
    SAMPLE --> CHOICE["np.random.choice<br/>values={1, -1}<br/>p=p1_probability"]
    CHOICE --> STORE["self.p1_samples"]
    
    STORE --> CALC["calculate()"]
    
    CALC --> LOOKUP["np.where()<br/>Map samples to probabilities"]
    LOOKUP --> P1["p_xi1 = p₁(xᵢ)"]
    LOOKUP --> P0["p_xi0 = p₀(xᵢ)"]
    
    P1 --> RATIO["importance_ratio = p₀(xᵢ)/p₁(xᵢ)"]
    P0 --> RATIO
    
    RATIO --> WEIGHT["weighted_samples = ratio × xᵢ"]
    
    WEIGHT --> CUMSUM["np.cumsum()<br/>Cumulative sum"]
    CUMSUM --> AVG["Cumulative average"]
    
    AVG --> RENDER["render()<br/>Plot results"]
```

**Sources:** [RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py:11-77]()

### Application to Off-Policy Learning

In RL, importance sampling enables evaluating a target policy π using trajectories generated by a different behavior policy μ. The Q-value estimate becomes:

```
Q^π(s,a) ≈ Σ ρ(τ) · G_t(τ)
where ρ(τ) = Π (π(a_t|s_t) / μ(a_t|s_t))
```

This technique is fundamental to off-policy actor-critic algorithms and is used in:
- **Off-Policy Actor-Critic**: Planned in [RL_Learning-main/scripts/Chapter10_Actor Critic/3.[Importance sampling]Off-policy actor critic.py]()
- **MADDPG**: Uses off-policy learning with replay buffers (see [MADDPG](#2.1))
- **MATD3**: Extends off-policy learning with twin critics (see [MATD3](#2.2))

**Sources:** [RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py:1-77]()

---

## Actor-Critic Methods

### Overview and Planned Implementations

Actor-Critic algorithms combine value-based and policy-based methods, using a critic to evaluate actions taken by an actor policy. The Chapter 10 directory structure indicates planned implementations of four actor-critic variants:

**Actor-Critic Implementation Roadmap**

```mermaid
graph TD
    BASE["Actor-Critic Foundation"] --> QAC["QAC<br/>Q Actor-Critic<br/>1.[QAC]Simplest actor critic.py"]
    BASE --> A2C["A2C<br/>Advantage Actor-Critic<br/>2.[A2C]Advantage actor critic.py"]
    BASE --> OFFPOL["Off-Policy AC<br/>with Importance Sampling<br/>3.[Importance sampling]Off-policy actor critic.py"]
    BASE --> DPG["DPG<br/>Deterministic Policy Gradient<br/>4.[DPG]Deterministic actor critic.py"]
    
    QAC --> DESC_QAC["Uses Q(s,a) as critic<br/>Stochastic policy"]
    A2C --> DESC_A2C["Uses advantage A(s,a)<br/>Reduces variance"]
    OFFPOL --> DESC_OFF["Uses importance sampling<br/>Learn from off-policy data"]
    DPG --> DESC_DPG["Deterministic policy μ(s)<br/>Continuous actions"]
    
    DPG -.->|"Foundation for"| DDPG["DDPG<br/>Deep Deterministic PG"]
    DDPG -.->|"Multi-agent extension"| MADDPG["MADDPG<br/>Multi-Agent DDPG"]
    DDPG -.->|"Twin critics"| TD3["TD3<br/>Twin Delayed DDPG"]
    TD3 -.->|"Multi-agent extension"| MATD3["MATD3<br/>Multi-Agent TD3"]
```

**Sources:** 
- [RL_Learning-main/scripts/Chapter10_Actor Critic/1.[QAC]Simplest actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/2.[A2C]Advantage actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/3.[Importance sampling]Off-policy actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/4.[DPG]Deterministic actor critic.py]()

### Generic Actor-Critic Architecture

Based on the network architectures defined in the DQN implementation, the actor-critic framework uses separate networks for the actor (policy) and critic (value function):

**Actor-Critic Component Mapping**

| Component | Network Class | Input | Output | Purpose |
|-----------|--------------|-------|--------|---------|
| **Stochastic Actor** | `PolicyNet` | State (y, x) | Action probabilities | Sample actions from π(a\|s) |
| **Deterministic Actor** | `DPolicyNet` | State (y, x) | Action value | Output μ(s) directly |
| **State Critic** | `ValueNet` | State (y, x) | V(s) | Evaluate state value |
| **Action-Value Critic** | `QNET` | State-action (y, x, a) | Q(s, a) | Evaluate action quality |

**Actor-Critic Data Flow**

```mermaid
graph TB
    STATE["Environment State s"] --> ACTOR["Actor Network<br/>π(a|s) or μ(s)"]
    ACTOR --> ACTION["Action a"]
    
    ACTION --> ENV["Environment<br/>Transition"]
    STATE --> ENV
    ENV --> REWARD["Reward r"]
    ENV --> NEXT["Next State s'"]
    
    STATE --> CRITIC["Critic Network<br/>V(s) or Q(s,a)"]
    ACTION --> CRITIC
    
    NEXT --> CRITIC_NEXT["Critic Network<br/>V(s') or Q(s',a')"]
    
    REWARD --> TD["TD Error δ<br/>δ = r + γV(s') - V(s)"]
    CRITIC --> TD
    CRITIC_NEXT --> TD
    
    TD --> UPDATE_C["Update Critic<br/>Minimize δ²"]
    TD --> UPDATE_A["Update Actor<br/>Maximize J(θ)"]
    
    UPDATE_C --> CRITIC
    UPDATE_A --> ACTOR
```

**Sources:** [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:36-76]()

### Connection to Multi-Agent Algorithms

The actor-critic architecture in Chapter 10 serves as the foundation for the multi-agent implementations:

**Evolution to Multi-Agent RL**

```mermaid
graph LR
    QAC["QAC<br/>Single Agent<br/>Q-Critic"] --> DDPG["DDPG<br/>Deep QAC<br/>Continuous Actions"]
    
    DDPG --> MADDPG["MADDPG<br/>Multi-Agent DDPG<br/>MADDPG_agent.py"]
    DDPG --> TD3["TD3<br/>Twin Critics<br/>Delayed Updates"]
    
    TD3 --> MATD3["MATD3<br/>Multi-Agent TD3<br/>MATD3_agent.py"]
    
    A2C["A2C<br/>Advantage Critic<br/>Variance Reduction"] --> PPO["PPO<br/>Clipped Surrogate<br/>Trust Region"]
    
    PPO --> MAPPO["MAPPO<br/>Multi-Agent PPO<br/>Homogeneous Agents"]
    PPO --> HAPPO["HAPPO<br/>Heterogeneous-Agent PPO<br/>Protection Factor"]
    
    DPG["DPG<br/>Deterministic Policy<br/>Continuous Control"] --> DDPG
    DPG -.->|"Gradient form"| MADDPG
```

**Key Architectural Transitions**

| Single-Agent | Multi-Agent Extension | Key Modification |
|--------------|----------------------|------------------|
| DDPG agent with Q(s,a) | MADDPG with centralized Q(s₁,...,sₙ, a₁,...,aₙ) | Critic observes all agents |
| TD3 with double critics | MATD3 with double centralized critics | Twin critics + target smoothing |
| A2C with advantage | MAPPO with GAE | Parameter sharing for homogeneous agents |
| DPG with μ(s) | HAPPO with individual μᵢ(sᵢ) | Sequential updates with protection |

**Sources:** 
- [RL_Learning-main/scripts/Chapter10_Actor Critic/1.[QAC]Simplest actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/2.[A2C]Advantage actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/4.[DPG]Deterministic actor critic.py]()

### Implementation Status

The Chapter 10 actor-critic files are currently placeholder implementations:

| File | Implementation Status | Planned Content |
|------|----------------------|-----------------|
| `1.[QAC]Simplest actor critic.py` | Empty | Basic Q-based actor-critic with stochastic policy |
| `2.[A2C]Advantage actor critic.py` | Empty | Advantage Actor-Critic with baseline subtraction |
| `3.[Importance sampling]Off-policy actor critic.py` | Empty | Off-policy AC using importance sampling correction |
| `4.[DPG]Deterministic actor critic.py` | Empty | Deterministic Policy Gradient for continuous actions |

The supporting infrastructure is already in place through the network architectures defined in [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:36-76](), which provides:
- `PolicyNet`: Stochastic actor for QAC and A2C
- `DPolicyNet`: Deterministic actor for DPG
- `ValueNet`: State value critic for A2C
- `QNET`: Action-value critic for QAC

These planned implementations will complete the educational progression from single-agent deep RL to the multi-agent algorithms documented in sections [MADDPG](#2.1), [MATD3](#2.2), [HAPPO](#2.3), and [MAPPO](#2.4).

**Sources:** 
- [RL_Learning-main/scripts/Chapter10_Actor Critic/1.[QAC]Simplest actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/2.[A2C]Advantage actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/3.[Importance sampling]Off-policy actor critic.py]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/4.[DPG]Deterministic actor critic.py]()

---

## Integration with Repository Structure

This chapter bridges the foundational RL concepts (Chapters 4-7, see [Dynamic Programming Methods](#4.1), [Monte Carlo Methods](#4.2), [Temporal Difference Learning](#4.3)) with the production multi-agent implementations. The progression is:

1. **Tabular Methods** → Learn optimal policies in small state spaces
2. **Linear Approximation** (Chapter 8) → Scale to larger state spaces
3. **Deep Q-Networks** (Chapter 8) → Neural network value functions with stability improvements
4. **Actor-Critic** (Chapter 10) → Separate policy and value representations
5. **Multi-Agent Extensions** (Production modules) → Extend to cooperative/competitive scenarios

The DQN implementation demonstrates key techniques that appear throughout the repository:
- **Experience replay**: Used in MADDPG's `buffer.py` and MATD3's replay mechanisms
- **Target networks**: Appear in all CTDE algorithms for stability
- **Neural network architectures**: Similar MLP structures in MADDPG_agent and MATD3_agent
- **GridEnv environment**: Training testbed defined in [grid_env.py](../grid_env.py) (see [Grid World Environment](#5.1))

For multi-agent applications of these concepts, see [Multi-Agent Reinforcement Learning Algorithms](#2).

**Sources:** 
- [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:1-257]()
- [RL_Learning-main/scripts/Chapter10_Actor Critic/3.1Importance sampling.py:1-77]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py](RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py)
- [RL_Learning-main/scripts/grid_env.py](RL_Learning-main/scripts/grid_env.py)

</details>



This page provides an overview of the simulation environments used throughout the repository for training and evaluating reinforcement learning agents. The codebase utilizes two primary environment categories: a custom **Grid World** environment for foundational RL algorithms, and **PettingZoo Multi-Particle Environments (MPE)** for multi-agent scenarios. For detailed implementation specifics, see page 5.1 (Grid World Environment) and page 5.2 (PettingZoo Multi-Particle Environments).

## Environment Architecture Overview

The repository employs distinct environments based on the complexity and learning paradigm:

**Environment-to-Algorithm Mapping**

```mermaid
graph TB
    subgraph "Foundational RL (RL_Learning-main)"
        GridEnv["GridEnv (grid_env.py)"]
        Render["Render (render.py)"]
        GridEnv -->|"visualization"| Render
    end

    subgraph "Multi-Agent RL"
        PZ["pettingzoo.mpe (v1.25.0)"]
        CustomTag["envs/simple_tag_env.py"]
        CustomDyn["envs/custom_agents_dynamics.py"]
        PZ -->|"base class"| CustomTag
        CustomTag -->|"physics"| CustomDyn
    end

    subgraph "Foundational Algorithms"
        Basic["ValueIteration / PolicyIteration\nMC / SARSA / Q-learning"]
        Deep["DQN / REINFORCE / ActorCritic"]
    end

    subgraph "MARL Algorithms"
        MADDPG["MADDPG_agent (MADDPG_Continous)"]
        MATD3["MATD3_agent (MATD3_Continous)"]
        HAPPO["HAPPO (HAPPO-MAPPO_Continous_Heterogeneous)"]
        MAPPO["MAPPO (MAPPO_Continous_Homogeneous)"]
    end

    GridEnv --> Basic
    GridEnv --> Deep
    CustomTag --> MADDPG
    CustomTag --> MATD3
    CustomTag --> HAPPO
    CustomTag --> MAPPO
```

Sources: [README.md:39-82](), [RL_Learning-main/scripts/grid_env.py:1-209](), [MADDPG_Continous/README.md:184-200]()

## Environment Comparison

| Feature | Grid World | Multi-Particle Environments |
|---------|-----------|---------------------------|
| **Implementation** | Custom (`grid_env.GridEnv`) | PettingZoo MPE (modified) |
| **State Space** | Discrete (5×5 grid = 25 states) | Continuous 2D positions |
| **Action Space** | Discrete (5 actions: ↑↓←→●) | Continuous (2D force vectors) |
| **Observation Type** | Fully observable | Partially observable (agent-centric) |
| **Agent Count** | Single agent | Multiple agents (3-4 typical) |
| **Primary Use Cases** | DP, MC, TD, Function Approximation | MADDPG, MATD3, HAPPO, MAPPO |
| **Coordinate System** | Grid-based (row, col) | Continuous (x, y) |
| **Physics** | Deterministic transitions | Simulated dynamics with damping |
| **Random Seed Support** | Yes (`seed=42` default) | Yes (configurable per run) |

**Sources:** [RL_Learning-main/scripts/grid_env.py:32-89](), [MADDPG_Continous/envs/simple_tag_env.py](), [MATD3_Continous/readme.md:67-77]()

## Grid World Environment Structure

The `GridEnv` class implements a discrete navigation environment compatible with Gymnasium (formerly OpenAI Gym):

**GridEnv Internal Structure**

```mermaid
graph LR
    subgraph "GridEnv (grid_env.py)"
        ActionSpace["action_space\nspaces.Discrete(5)"]
        ObsSpace["observation_space\nspaces.Dict(agent, target, barrier)"]
        RewardList["reward_list\n[other, target, forbidden, overflow]"]
        Psa["Psa: ndarray (25,5,25)\nP(s_prime|s,a)"]
        Rsa["Rsa: ndarray (25,5,4)\nP(r|s,a)"]
        action_to_direction["action_to_direction\nDict[int, np.ndarray]"]
    end

    subgraph "Coordinate Encoding"
        Grid["Grid (x,y)\nx=column, y=row"]
        StateIdx["state = y*size + x\npos2state() / state2pos()"]
    end

    subgraph "Visualization"
        RenderObj["render_ : Render\n(render.py)"]
        Matplotlib["matplotlib"]
    end

    ActionSpace --> Psa
    ActionSpace --> Rsa
    ObsSpace --> Psa
    RewardList --> Rsa
    Grid --> StateIdx
    StateIdx --> Psa
    RenderObj --> Matplotlib
```

Sources: [RL_Learning-main/scripts/grid_env.py:32-98](), [RL_Learning-main/scripts/grid_env.py:128-153]()

### GridEnv Coordinate System

The Grid World uses a specific coordinate convention:

- **Coordinate origin**: Top-left corner (0, 0)
- **X-axis**: Increases rightward (columns)
- **Y-axis**: Increases downward (rows)
- **State indexing**: `state = y * size + x`, implemented in `pos2state()` [RL_Learning-main/scripts/grid_env.py:146-152]()
- **Position representation**: `[x, y]` as `np.ndarray`

The `action_to_direction` dict [RL_Learning-main/scripts/grid_env.py:81-92]() maps integer actions to coordinate offsets:

| Action Index | Direction | Offset `[dx, dy]` |
|---|---|---|
| 0 | up | `[0, -1]` |
| 1 | right | `[1, 0]` |
| 2 | down | `[0, 1]` |
| 3 | left | `[-1, 0]` |
| 4 | stay | `[0, 0]` |

Sources: [RL_Learning-main/scripts/grid_env.py:23-31](), [RL_Learning-main/scripts/grid_env.py:81-92](), [README.md:56-61]()

### GridEnv Key Methods

| Method | Signature | Purpose | Returns |
|--------|-----------|---------|---------|
| `reset` | `reset(seed, options)` | Initialize episode; agent moves to `[0,0]` | `observation`, `info` |
| `step` | `step(action)` | Execute action, transition state | `observation`, `reward`, `terminated`, `truncated`, `info` |
| `render` | `render(t, block)` | Show or save current frame via `Render` | `None` |
| `state2pos` | `state2pos(state: int)` | Convert flat state index → `[x, y]` | `np.ndarray` |
| `pos2state` | `pos2state(pos: np.ndarray)` | Convert `[x, y]` → flat state index | `int` |
| `psa_rsa_init` | `psa_rsa_init()` | Build `Psa` and `Rsa` transition matrices | `None` |

Sources: [RL_Learning-main/scripts/grid_env.py:99-125](), [RL_Learning-main/scripts/grid_env.py:136-152](), [RL_Learning-main/scripts/grid_env.py:154-206]()

### GridEnv Reward Structure

The reward function is configured via `reward_list` at construction time. The default is `[0, 1, -10, -10]` [RL_Learning-main/scripts/grid_env.py:68]().

| Index | Condition | Default Value |
|-------|-----------|---------------|
| 0 | Normal cell transition | `0` |
| 1 | Reaching target location | `+1` |
| 2 | Entering a forbidden cell | `-10` |
| 3 | Attempting to exit grid boundaries | `-10` |

The `Rsa` matrix (shape `(state_size, action_size, 4)`) stores `P(reward_index | state, action)`. At each `(state, action)` pair, exactly one index is set to 1.0. The `step()` method looks up the active reward index via `Rsa[pos2state(agent_location), action]` [RL_Learning-main/scripts/grid_env.py:106-115]().

Sources: [RL_Learning-main/scripts/grid_env.py:58-72](), [RL_Learning-main/scripts/grid_env.py:154-206]()

## Multi-Particle Environments (MPE)

The multi-agent algorithms utilize modified PettingZoo MPE environments, specifically customized for predator-prey scenarios:

**PettingZoo MPE Extension Architecture**

```mermaid
graph TB
    subgraph "pettingzoo.mpe (v1.25.0)"
        PZCore["simple_tag_v3"]
        PZSpread["simple_spread_v3"]
        PZAdv["simple_adversary_v3"]
    end

    subgraph "Custom Extensions (envs/)"
        CustomTag["simple_tag_env.py\n(MADDPG_Continous and MATD3_Continous)"]
        CustomDyn["custom_agents_dynamics.py"]
        CustomRewards["Modified reward function\n(adversary capture reward)"]
    end

    subgraph "Observation and Action Spaces"
        ContObs["Continuous obs: positions, velocities\nrelative landmark/agent positions"]
        ContAct["Continuous actions: force [fx, fy]\nrange [-1, 1]"]
    end

    subgraph "Physics Parameters"
        PhysicsParams["world_size=2.5\ndt=0.1s\ndamping=0.2\ncontact_force=1e2\ncontact_margin=1e-3"]
    end

    PZCore -->|"base"| CustomTag
    CustomTag -->|"uses"| CustomDyn
    CustomTag -->|"overrides"| CustomRewards
    CustomTag --> ContObs
    CustomTag --> ContAct
    CustomDyn --> PhysicsParams
```

Sources: [MADDPG_Continous/README.md:7-13](), [MADDPG_Continous/README.md:184-200](), [MATD3_Continous/readme.md:1-25]()

### MPE Environment Scenarios

Three primary scenarios are referenced throughout the codebase:

#### simple_tag_v3 (Predator-Prey)
- **Agents**: 3 adversaries (predators) + 1 good agent (prey)
- **Objective**: Adversaries cooperatively tag the good agent; good agent evades
- **Observation dim**: Varies by agent (position, velocity, relative positions)
- **Action dim**: 2 (continuous force in x, y)
- **World size**: 2.5 units (customizable)
- **Episode termination**: Time limit (25 steps default)

#### simple_spread_v3 (Cooperative Navigation)
- **Agents**: 3 agents + 3 landmarks
- **Objective**: Each agent reaches a unique landmark with minimal collisions
- **Reward**: Negative distance to nearest landmark + collision penalty

#### simple_adversary_v3 (Mixed Cooperation/Competition)
- **Agents**: 2 good agents + 1 adversary
- **Objective**: Good agents reach target landmark; adversary prevents them
- **Reward structure**: Mixed cooperative and competitive objectives

Sources: [README.md:81-98](), [MADDPG_Continous/README.md:15-22](), [MATD3_Continous/readme.md:69-77]()

### MPE Custom Modifications

The repository includes significant customizations to the base MPE environments:

| Modification | File | Purpose |
|---|---|---|
| Reward function | `envs/simple_tag_env.py` | Optimize adversary cooperation for capture |
| Agent dynamics | `envs/custom_agents_dynamics.py` | Tunable physics (damping, contact force) |
| World size | Environment initialization | Configurable arena dimensions (default 2.5) |
| Physics parameters | `custom_agents_dynamics.py` | Damping (0.2), contact force (1e2), timestep (0.1s) |

> The official PettingZoo reward configuration cannot train effective capture behaviors. Both MADDPG and MATD3 modules override the adversary reward function.

Sources: [MADDPG_Continous/README.md:24-27](), [MADDPG_Continous/README.md:184-200](), [MATD3_Continous/readme.md:22-24]()

### MPE Environment Interface

The MPE environments follow the PettingZoo parallel API:

**PettingZoo Parallel API Lifecycle**

```mermaid
graph LR
    Init["parallel_env()"]
    Reset["env.reset(seed)\n→ Dict[agent_id, obs]"]
    Step["env.step(actions)\n→ obs, rewards,\n  dones, truncations, infos"]
    Render["env.render()"]
    Close["env.close()"]

    Init --> Reset
    Reset --> Step
    Step --> Step
    Step --> Render
    Step --> Close
```

All dictionaries are keyed by `agent_id` strings (e.g. `"adversary_0"`, `"agent_0"`). The `dim_info` dict and `action_bound` values are extracted at environment setup time and used to configure agent network input/output dimensions.

Sources: [MADDPG_Continous/README.md:148-183](), [MATD3_Continous/readme.md:158-193]()

### MPE Physics Configuration

The custom dynamics in `custom_agents_dynamics.py` provide tunable simulation parameters:

| Parameter | Default Value | Effect |
|-----------|---------------|--------|
| `world_size` | 2.5 units | Arena dimensions for agent movement |
| `dt` (timestep) | 0.1 seconds | Temporal resolution of physics simulation |
| `damping` | 0.2 | Friction coefficient affecting agent inertia |
| `contact_force` | 1e2 | Magnitude of collision response forces |
| `contact_margin` | 1e-3 | Distance threshold for collision detection |

These parameters directly influence:
- **Agent responsiveness**: Lower damping = more inertia
- **Collision handling**: Higher contact force = stronger repulsion
- **Training stability**: Timestep affects action impact duration

Sources: [MADDPG_Continous/README.md:184-200](), [MATD3_Continous/readme.md:195-203]()

## Environment Integration with Training

Both environment types integrate with training loops through consistent interfaces:

**Training Loop and Environment Interaction**

```mermaid
graph TB
    Params["main_parameters.py\nenv_name / seed / episode_num"]
    EnvSetup["env = parallel_env()\nenv.reset(seed=seed)"]

    subgraph "Episode Loop"
        GetObs["obs = env.reset()"]
        SelectAction["actions = MADDPG_agent.choose_action(obs)"]
        EnvStep["next_obs, rewards,\ndones, _ = env.step(actions)"]
        Store["buffer.add(transition)"]

        GetObs --> SelectAction
        SelectAction --> EnvStep
        EnvStep --> Store
        Store --> SelectAction
    end

    Checkpoint["./models/\n{timestamp}_agent_N_actor.pth"]
    Eval["main_evaluate.py"]

    Params --> EnvSetup
    EnvSetup --> GetObs
    EnvStep --> Checkpoint
    Checkpoint --> Eval
```

Sources: [MADDPG_Continous/README.md:148-183](), [MATD3_Continous/readme.md:158-189]()

### Environment Selection and Configuration

Environment setup varies by algorithm module:

**Basic RL Algorithms (RL_Learning-main):**
```python
# Example from Chapter7 Sarsa
grid = GridEnv(size=5, 
               target=[2, 3],
               forbidden=[[1, 1], [2, 1], [2, 2], [1, 3], [3, 3], [1, 4]],
               render_mode='')
```

**Multi-Agent Algorithms (MADDPG/MATD3/HAPPO/MAPPO):**
```python
# Configured in main_parameters.py
env_name = 'simple_tag_v3'  # Options: simple_adversary_v3, simple_spread_v3
seed = None  # Set integer for reproducibility
```

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:131-133](), [MADDPG_Continous/README.md:148-158](), [MATD3_Continous/readme.md:160-169]()

## Environment Observation and Action Spaces

### GridEnv Spaces

`observation_space` is a `spaces.Dict` with three keys, each a 2D integer `spaces.Box` [RL_Learning-main/scripts/grid_env.py:73-79]():

| Key | Shape | Description |
|-----|-------|-------------|
| `"agent"` | `(2,)` int | Current agent position `[x, y]` |
| `"target"` | `(2,)` int | Target location `[x, y]` |
| `"barrier"` | `(2,)` int | One forbidden cell `[x, y]` |

`action_space` is `spaces.Discrete(5, seed=42)` [RL_Learning-main/scripts/grid_env.py:56]() — actions 0–4 mapped via `action_to_direction`.

Sources: [RL_Learning-main/scripts/grid_env.py:54-83]()

### MPE Spaces

Observation and action dimensions vary per agent and scenario. The training scripts extract these at startup into `dim_info` (a dict mapping agent IDs to `[obs_dim, act_dim]`) and `action_bound`.

**Per-agent observation components:**
- Own position: 2D continuous `[x, y]`
- Own velocity: 2D continuous `[vx, vy]`
- Relative positions to other agents: `n_agents × 2` dimensions
- Relative positions to landmarks: `n_landmarks × 2` dimensions

**Per-agent action space:**
- Physical force: continuous `[fx, fy]` in `[-1, 1]`

Sources: [MADDPG_Continous/README.md:68-82](), [MATD3_Continous/readme.md:69-77]()

## Version Compatibility and Installation

### PettingZoo Version Requirements

The multi-agent environments require specific PettingZoo versions:

- **Original development**: PettingZoo 1.24.4 (from GitHub source)
- **Current compatible version**: PettingZoo 1.25.0 (PyPI)
- **Note**: MPE has been separated into standalone MPE2 package

**Installation command:**
```bash
pip install pettingzoo==1.25.0
```

Alternatively, use the provided setup script:
```bash
python utils/setupPettingzoo.py
```

**Sources:** [MADDPG_Continous/README.md:120-133](), [MATD3_Continous/readme.md:140-153](), [README.md:13-14]()

### Environment Dependencies

| Environment | Key Dependencies |
|-------------|-----------------|
| **GridEnv** | `gymnasium>=0.26`, `numpy`, `matplotlib` |
| **MPE** | `pettingzoo[mpe]==1.25.0`, `numpy`, `pygame` (for rendering) |

**Sources:** [RL_Learning-main/scripts/grid_env.py:4-10](), [MADDPG_Continous/README.md:69-133]()

---

# Page: Grid World Environment

# Grid World Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py](RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/policy_iteration.py)
- [RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py](RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py)
- [RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py](RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py)
- [RL_Learning-main/scripts/grid_env.py](RL_Learning-main/scripts/grid_env.py)
- [RL_Learning-main/scripts/render.py](RL_Learning-main/scripts/render.py)

</details>



## Purpose and Scope

This page documents the `GridEnv` class, the custom simulation environment used by all foundational reinforcement learning algorithms in the `RL_Learning-main` module. It covers the environment's gymnasium-compatible API, coordinate system, state and action spaces, transition and reward matrices (`Psa` and `Rsa`), and integration with the `Render` visualization subsystem.

For documentation on the PettingZoo MPE environments used by the MARL algorithms (MADDPG, MATD3, HAPPO, MAPPO), see [PettingZoo Multi-Particle Environments](#5.2). For the algorithms that consume `GridEnv`, see [Dynamic Programming Methods](#4.1), [Monte Carlo Methods](#4.2), and [Temporal Difference Learning](#4.3).

---

## Overview

`GridEnv` is defined in [RL_Learning-main/scripts/grid_env.py]() and subclasses `gymnasium.Env`. It models a square grid world of configurable size where a single agent navigates from a start position to a target cell while avoiding forbidden cells and grid boundaries.

The environment is fully deterministic: each `(state, action)` pair maps to exactly one next state and one reward outcome. Stochasticity is left entirely to the learning algorithm's policy.

Sources: [RL_Learning-main/scripts/grid_env.py:1-98]()

---

## Coordinate System and State Encoding

The grid uses a 2D coordinate system where **x increases to the right** (column index) and **y increases downward** (row index). Cell `(0, 0)` is the top-left corner.

**State Diagram: Grid World Coordinate Layout**

```mermaid
graph TD
    A["Origin (0,0)"] -->|"+x (right)"| B["(1,0)"]
    A -->|"+y (down)"| C["(0,1)"]
    B --> D["(2,0)"]
    C --> E["(0,2)"]
```

A 2D position `[col, row]` is encoded as a flat integer state number using:

| Formula | Direction |
|---|---|
| `state = pos[1] * size + pos[0]` | `pos2state()` |
| `pos = [state % size, state // size]` | `state2pos()` |

For a 5×5 grid (`size=5`), position `(1, 2)` maps to state `1 + 2*5 = 11`.

Sources: [RL_Learning-main/scripts/grid_env.py:137-152]()

---

## Class Interface

**Diagram: GridEnv Class Structure**

```mermaid
classDiagram
    class GridEnv {
        +int size
        +np.ndarray agent_location
        +np.ndarray target_location
        +list forbidden_location
        +list reward_list
        +Discrete action_space
        +int action_space_size
        +Dict observation_space
        +dict action_to_direction
        +np.ndarray Psa
        +np.ndarray Rsa
        +Render render_
        +__init__(size, target, forbidden, render_mode, reward_list)
        +reset() ObsType, dict
        +step(action) ObsType, float, bool, bool, dict
        +render(t, block)
        +render_clear()
        +get_obs() ObsType
        +get_info() dict
        +state2pos(state) np.ndarray
        +pos2state(pos) int
        +psa_rsa_init()
        +plot_title(title)
        +close()
    }
    class Render {
        +show_frame()
        +draw_action()
        +write_word()
        +upgrade_agent()
        +save_video()
    }
    GridEnv --> Render : "render_"
```

Sources: [RL_Learning-main/scripts/grid_env.py:32-208]()

---

## Constructor Parameters

`GridEnv.__init__` accepts the following parameters:

| Parameter | Type | Description |
|---|---|---|
| `size` | `int` | Side length of the square grid. Total states = `size²`. |
| `target` | `list / tuple / np.ndarray` | `[x, y]` position of the goal cell. |
| `forbidden` | `list of lists` | List of `[x, y]` positions that are forbidden (e.g., `[[1,1],[2,2]]`). |
| `render_mode` | `str` | `"video"` saves MP4 frames; any other value uses interactive display. |
| `reward_list` | `list[float]` (optional) | Four-element list `[other, target, forbidden, overflow]`. Defaults to `[0, 1, -10, -10]`. |

A fixed random seed (`np.random.seed(1)`) is set at module load time for reproducibility.

Sources: [RL_Learning-main/scripts/grid_env.py:34-98]()

---

## Action Space

The action space is `gymnasium.spaces.Discrete(5)`, seeded with `42`. Actions are mapped to 2D displacement vectors via `action_to_direction`:

| Action Index | Name | Direction Vector `[dx, dy]` |
|---|---|---|
| `0` | Up | `[0, -1]` |
| `1` | Right | `[1, 0]` |
| `2` | Down | `[0, 1]` |
| `3` | Left | `[-1, 0]` |
| `4` | Stay | `[0, 0]` |

Sources: [RL_Learning-main/scripts/grid_env.py:56-92]()

---

## Observation Space

The observation space is a `gymnasium.spaces.Dict` with three keys:

| Key | Type | Shape | Description |
|---|---|---|---|
| `"agent"` | `Box(int)` | `(2,)` | Current agent `[x, y]` position. |
| `"target"` | `Box(int)` | `(2,)` | Target cell `[x, y]` position. |
| `"barrier"` | `Box(int)` | `(2,)` | Forbidden cell locations (as declared). |

`get_obs()` returns this dict at any time step. `get_info()` returns `{"time_steps": self.time_steps}`.

Sources: [RL_Learning-main/scripts/grid_env.py:73-134]()

---

## Transition and Reward Matrices

`psa_rsa_init()` pre-computes two dense matrices used by tabular RL algorithms.

**Diagram: Psa and Rsa Matrix Dimensions**

```mermaid
graph LR
    subgraph "Psa shape: (state_size, action_size, state_size)"
        P1["Psa[s, a, s']"] --> P2["= 1.0 for deterministic next state\n= 0.0 otherwise"]
    end
    subgraph "Rsa shape: (state_size, action_size, 4)"
        R1["Rsa[s, a, r_idx]"] --> R2["= 1.0 at the applicable reward index\n= 0.0 elsewhere"]
    end
```

### Psa — Transition Probability Matrix

- Shape: `(size², 5, size²)`
- `Psa[s, a, s'] = 1.0` when action `a` from state `s` leads deterministically to state `s'`.
- Boundary collisions (going off the grid) loop back to the same state: `Psa[s, a, s] = 1`.

### Rsa — Reward Probability Matrix

- Shape: `(size², 5, 4)`
- The third axis indexes the four reward categories in `reward_list`.
- Exactly one index is set to `1.0` per `(state, action)` pair.

**Rsa index-to-category mapping:**

| Index | Category | Default Reward | Condition |
|---|---|---|---|
| `0` | `other` | `0` | Next cell is a normal, non-special cell. |
| `1` | `target` | `1` | Next cell equals `target_location`. |
| `2` | `forbidden` | `-10` | Next cell is in `forbidden_location`. |
| `3` | `overflow` | `-10` | Action would move agent off the grid boundary. |

The `step()` method retrieves the reward at runtime as:

```
reward = self.reward_list[ self.Rsa[pos2state(agent), action].tolist().index(1) ]
```

[RL_Learning-main/scripts/grid_env.py:108]()

Sources: [RL_Learning-main/scripts/grid_env.py:154-206]()

---

## Step Logic

**Diagram: step() Execution Flow**

```mermaid
flowchart TD
    A["step(action)"] --> B["Look up reward via Rsa[pos2state, action]"]
    B --> C["Compute next_pos = agent_location + action_to_direction[action]"]
    C --> D["Call render_.upgrade_agent(pos, direction, next_pos)"]
    D --> E["Clip next_pos to grid bounds via np.clip"]
    E --> F{"next_pos == target_location?"}
    F -->|"Yes"| G["terminated = True"]
    F -->|"No"| H["terminated = False"]
    G --> I["Return obs, reward, terminated, False, info"]
    H --> I
```

Note: the boundary clip in `step()` prevents the agent from leaving the grid, but the reward for an overflow action is already captured from `Rsa` before the clip is applied. This matches the design intent documented in `psa_rsa_init`: reward depends on `(state, action)`, not on next state.

Sources: [RL_Learning-main/scripts/grid_env.py:106-115]()

---

## Render Integration

`GridEnv` holds a `Render` instance as `self.render_` (created in `__init__`). The `Render` class is defined in [RL_Learning-main/scripts/render.py]() and is backed by Matplotlib.

**Diagram: Render Class API Used by GridEnv**

```mermaid
flowchart LR
    subgraph "GridEnv"
        GE1["render_mode == 'video'"]
        GE2["render_()"]
        GE3["render_clear()"]
        GE4["plot_title(title)"]
    end
    subgraph "Render (render.py)"
        R1["save_video(name)"]
        R2["show_frame(t, block)"]
        R3["close_frame()"]
        R4["plot_title(title)"]
        R5["upgrade_agent(pos, action, next_pos)"]
        R6["draw_action(pos, toward, radius)"]
        R7["write_word(pos, word, ...)"]
    end
    GE1 -->|"calls"| R1
    GE2 -->|"calls"| R2
    GE3 -->|"calls"| R3
    GE4 -->|"calls"| R4
```

`Render` uses lazy initialization: the Matplotlib `Figure` and `Axes` are not created until `_ensure_axes()` is first called, avoiding blank figure pop-ups when constructing the environment before other plots are ready.

Key `Render` methods used by algorithm scripts:

| Method | Purpose |
|---|---|
| `draw_action(pos, toward, radius)` | Draws a policy arrow (or circle for stay) on a cell. |
| `write_word(pos, word, ...)` | Writes state value text on a cell. |
| `upgrade_agent(pos, action, next_pos)` | Appends to `trajectory` list for animation. |
| `show_frame(t, block)` | Renders the current frame; `block=True` keeps the window open. |
| `save_video(name)` | Saves an MP4 animation from the recorded `trajectory`. |

For more on how visualization is driven by algorithm scripts, see [Visualization and Rendering](#3.3).

Sources: [RL_Learning-main/scripts/render.py:1-374](), [RL_Learning-main/scripts/grid_env.py:44-50](), [RL_Learning-main/scripts/grid_env.py:117-128]()

---

## Typical Instantiation

Most algorithm scripts in `RL_Learning-main` instantiate `GridEnv` with a 5×5 grid, a specific target, and a set of forbidden cells. For example, SARSA and Q-learning scripts use:

[RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:131-133]()

```
GridEnv(size=5, target=[2, 3],
        forbidden=[[1, 1], [2, 1], [2, 2], [1, 3], [3, 3], [1, 4]],
        render_mode='')
```

Dynamic programming scripts (value and policy iteration) use a smaller 3×3 grid:

[RL_Learning-main/scripts/Chapter4_Value iteration and Policy iteration/value iteration.py:137-139]()

```
GridEnv(size=3, target=[2, 2],
        forbidden=[[1, 0],[2,1]],
        render_mode='')
```

The `reward_list` parameter is customized per chapter to match the textbook's exercise configurations. Common variants:

| Variant | `reward_list` | Used in |
|---|---|---|
| Default (Chapter 8) | `[0, 1, -10, -10]` | Most scripts |
| Chapter 7 (step cost) | `[-1, 0, -10, -10]` | Some TD scripts |
| TD Linear | `[0, 1, -1, -1]` | Function approximation |

Sources: [RL_Learning-main/scripts/grid_env.py:60-72]()

---

## Environment Reset

`reset()` places the agent at `[0, 0]` (top-left corner) unconditionally. It calls `super().reset(seed=seed)` for gymnasium compatibility and returns `(observation, info)`.

[RL_Learning-main/scripts/grid_env.py:99-104]()

Episode termination (`terminated=True`) occurs only when the agent's position equals `target_location` after a step. There is no truncation condition built into the environment itself; episode length limits are managed externally by the algorithm scripts.

Sources: [RL_Learning-main/scripts/grid_env.py:99-115]()

---

# Page: PettingZoo Multi-Particle Environments

# PettingZoo Multi-Particle Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/envs/replace_simple_env.py](MATD3_Continous/envs/replace_simple_env.py)
- [MATD3_Continous/envs/replace_simple_tag.py](MATD3_Continous/envs/replace_simple_tag.py)
- [MATD3_Continous/main/main_evaluate_save_render2gif.py](MATD3_Continous/main/main_evaluate_save_render2gif.py)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document describes the PettingZoo Multi-Particle Environment (MPE) integration used across all multi-agent reinforcement learning algorithms in this repository. PettingZoo MPE provides continuous control environments for testing cooperative and competitive multi-agent behaviors, particularly focused on pursuit-evasion (Predator-Prey) scenarios.

For foundational single-agent RL environments, see [Grid World Environment](#5.1). For algorithm-specific implementations that use these environments, see [MADDPG](#2.1), [MATD3](#2.2), [HAPPO](#2.3), and [MAPPO](#2.4).

## MPE Environment Overview

The Multi-Particle Environment (MPE) is a suite of simple simulated physics environments within the PettingZoo framework, designed for multi-agent research. This repository uses **PettingZoo version 1.24.4/1.25.0** with custom modifications optimized for pursuit-evasion tasks.

**Key Characteristics:**
- **Continuous action spaces**: 2D force vectors for agent movement
- **Continuous observation spaces**: Agent positions, velocities, and relative observations
- **Partial observability**: Agents observe only local information
- **Configurable physics**: Adjustable mass, damping, collision parameters
- **Multi-agent scenarios**: Cooperative, competitive, and mixed objectives

**Primary Use Case:** All production MARL algorithms in this repository (MADDPG, MATD3, HAPPO, MAPPO) are tested and optimized for MPE environments, with particular focus on the `simple_tag_v3` Predator-Prey scenario.

Sources: [README.md:80-98](), [MADDPG_Continous/README.md:1-30](), [MATD3_Continous/readme.md:1-25]()

## Environment Scenarios

### simple_tag_v3 (Predator-Prey)

The primary environment used across all implementations. A pursuit-evasion game where multiple adversaries (predators) cooperatively chase faster good agents (prey). Default configuration: 1 good agent, 3 adversaries, 2 obstacles.

**Agent roles and properties** (from the `Scenario.make_world()` method in `replace_simple_tag.py`):

| Role | Agent Name Pattern | Count | `size` | `accel` | `max_speed` | Obs. Dim | Objective |
|------|-------------------|-------|--------|---------|-------------|----------|-----------|
| Adversary (Predator) | `adversary_0`, `adversary_1`, `adversary_2` | 3 | 0.075 | 3.0 | 1.0 | 14 | Tag prey |
| Good (Prey) | `agent_0` | 1 | 0.05 | 4.0 | 1.3 | 16 | Evade |

**Observation content** (from `Scenario.observation()` — `replace_simple_tag.py`):
- `agent.state.p_vel`: own velocity (2D)
- `agent.state.p_pos`: own position (2D)
- `entity_pos`: landmark positions relative to agent (2D × N_landmarks)
- `other_pos`: other agent positions relative to agent (2D × N_others)
- `other_vel`: velocities of non-adversary agents only (2D × N_good), appended for adversary observers

**Action format:** 5-dimensional continuous box `[no_action, move_left, move_right, move_down, move_up]`. The `_set_action()` method in `SimpleEnv` converts this 5D input to a 2D physical force applied to the agent.

### simple_spread_v3 (Cooperative Navigation)

A cooperative task where agents must cover all landmarks without collisions.

**Configuration:**
- **Agents**: 3 cooperative agents
- **Landmarks**: 3 fixed target positions
- **Objective**: Minimize distance to landmarks, avoid agent collisions

### simple_adversary_v3 (Mixed Objective)

A scenario with both cooperative and adversarial agents competing over landmarks.

Sources: [MATD3_Continous/envs/replace_simple_tag.py:1-73](), [MATD3_Continous/envs/replace_simple_tag.py:122-152](), [MATD3_Continous/envs/replace_simple_tag.py:307-330](), [MATD3_Continous/envs/replace_simple_env.py:86-113](), [README.md:81-98]()

## Environment Integration Architecture

**Environment integration flow across MARL modules:**

```mermaid
graph TB
    subgraph "Algorithm Layer"
        MADDPG["MADDPG_agent.py"]
        MATD3["MATD3_agent.py"]
        HAPPO["HAPPO_MPE.py"]
        MAPPO["MAPPO_MPE.py"]
    end

    subgraph "Runner Layer"
        MADDPG_RUN["runner.py (MADDPG)"]
        MATD3_RUN["MATD3_runner.py"]
        HAPPO_RUN["Runner_MAPPO_MPE (HAPPO)"]
        MAPPO_RUN["Runner_MAPPO_MPE (MAPPO)"]
    end

    subgraph "Environment Factory"
        GET_ENV["get_env()"]
        ENV_CONFIG["main_parameters.py: env_name"]
        DIM_INFO["dim_info: agent_id -> obs_dim, act_dim"]
        ACT_BOUND["action_bound: agent_id -> low, high"]
    end

    subgraph "Custom Environment Layer"
        CUSTOM_TAG["envs/simple_tag_env.py"]
        CUSTOM_DYN["envs/custom_agents_dynamics.py"]
        REPLACE_SIMPLE_ENV["envs/replace_simple_env.py: SimpleEnv"]
        REPLACE_SIMPLE_TAG["envs/replace_simple_tag.py: Scenario"]
    end

    subgraph "PettingZoo MPE Base"
        PZ_TAG["pettingzoo.mpe.simple_tag_v3"]
        PZ_SPREAD["pettingzoo.mpe.simple_spread_v3"]
        PZ_ADV["pettingzoo.mpe.simple_adversary_v3"]
    end

    subgraph "Environment Interface"
        ENV_OBS["obs dict: agent_id -> np.array"]
        ENV_ACT["action dict: agent_id -> np.array shape(5)"]
        ENV_REW["reward dict: agent_id -> float"]
        ENV_TERM["terminated dict: agent_id -> bool"]
    end

    MADDPG --> MADDPG_RUN
    MATD3 --> MATD3_RUN
    HAPPO --> HAPPO_RUN
    MAPPO --> MAPPO_RUN

    MADDPG_RUN --> GET_ENV
    MATD3_RUN --> GET_ENV
    HAPPO_RUN --> GET_ENV
    MAPPO_RUN --> GET_ENV

    ENV_CONFIG --> GET_ENV
    GET_ENV --> DIM_INFO
    GET_ENV --> ACT_BOUND

    GET_ENV --> CUSTOM_TAG
    GET_ENV --> PZ_SPREAD
    GET_ENV --> PZ_ADV

    CUSTOM_TAG --> CUSTOM_DYN
    CUSTOM_TAG --> REPLACE_SIMPLE_ENV
    CUSTOM_TAG --> REPLACE_SIMPLE_TAG

    CUSTOM_TAG --> ENV_OBS
    PZ_SPREAD --> ENV_OBS
    PZ_ADV --> ENV_OBS

    ENV_OBS --> MADDPG_RUN
    ENV_ACT --> CUSTOM_TAG
    ENV_REW --> MADDPG_RUN
    ENV_TERM --> MADDPG_RUN
```

**Integration flow:**

1. **Configuration**: `env_name` is set in `main_parameters.py` (e.g., `'simple_tag_v3'`, `'simple_adversary_v3'`, `'simple_spread_v3'`)
2. **Factory function**: `get_env()` instantiates the appropriate `parallel_env` and calls `env.reset(seed=seed)` before extracting metadata
3. **Metadata extraction**: After reset, `get_env()` iterates over `env.agents` to build `dim_info` and `action_bound` dictionaries (see section below)
4. **Custom wrapper**: For `simple_tag_env`, custom modifications extend `SimpleEnv` from `replace_simple_env.py` and `Scenario` from `replace_simple_tag.py`
5. **Runner interaction**: Runners call `env.reset()` and `env.step(action_dict)` each episode; all obs/action/reward data are Python dicts keyed by agent name strings (e.g., `"adversary_0"`, `"agent_0"`)

Sources: [MATD3_Continous/main/main_evaluate_save_render2gif.py:28-52](), [MATD3_Continous/envs/replace_simple_env.py:30-130](), [MATD3_Continous/envs/replace_simple_tag.py:84-120]()

## dim_info and action_bound Extraction

All MARL algorithm scripts extract environment metadata immediately after constructing the environment. This pattern is found in every `get_env()` factory function across the MADDPG, MATD3, and HAPPO/MAPPO modules.

**Extraction logic** (from `MATD3_Continous/main/main_evaluate_save_render2gif.py`):

[MATD3_Continous/main/main_evaluate_save_render2gif.py:40-51]()

After `env.reset(seed=seed)`, the code iterates over `new_env.agents` and for each `agent_id`:

- `_dim_info[agent_id]` → `[obs_dim, act_dim]`
  - `obs_dim`: `new_env.observation_space(agent_id).shape[0]`
  - `act_dim`: `new_env.action_space(agent_id).shape[0]`
- `action_bound[agent_id]` → `[low_array, high_array]`
  - `low_array`: `new_env.action_space(agent_id).low` (numpy array, shape `(act_dim,)`)
  - `high_array`: `new_env.action_space(agent_id).high` (numpy array, shape `(act_dim,)`)

**Resulting data shapes for `simple_tag_v3` with no obstacles (the repo's default for custom env):**

| `agent_id` | `dim_info[agent_id]` | `action_bound[agent_id][0]` | `action_bound[agent_id][1]` |
|---|---|---|---|
| `adversary_0` | `[14, 5]` | `[-1, -1, -1, -1, -1]` | `[1, 1, 1, 1, 1]` |
| `adversary_1` | `[14, 5]` | `[-1, -1, -1, -1, -1]` | `[1, 1, 1, 1, 1]` |
| `adversary_2` | `[14, 5]` | `[-1, -1, -1, -1, -1]` | `[1, 1, 1, 1, 1]` |
| `agent_0` | `[16, 5]` | `[-1, -1, -1, -1, -1]` | `[1, 1, 1, 1, 1]` |

> **Note:** The `obs_dim` for `adversary_*` is 14 and for `agent_0` is 16 in standard `simple_tag_v3`. With `num_obstacles=0`, landmark observation terms are dropped, reducing dimensions. Actual dims depend on `num_good`, `num_adversaries`, and `num_obstacles` at construction time.

The `dim_info` dict is passed directly to agent constructors (e.g., `MATD3(dim_info, ...)`) to size actor and critic networks per agent. The `action_bound` dict is passed to agents for action clipping during inference.

Sources: [MATD3_Continous/main/main_evaluate_save_render2gif.py:28-52](), [MATD3_Continous/envs/replace_simple_env.py:86-113](), [MATD3_Continous/envs/replace_simple_tag.py:1-73]()

---

## Custom Environment Modifications

Both MADDPG and MATD3 implementations include custom environment modifications to optimize performance for pursuit-evasion tasks.

### Custom Physics Engine

**File Locations:**
- MADDPG: [MADDPG_Continous/envs/custom_agents_dynamics.py]()
- MATD3: [MATD3_Continous/envs/custom_agents_dynamics.py]()

These files override the MPE physics core to adjust per-agent dynamics for the pursuit-evasion task. The `replace_simple_env.py` file replaces the standard `SimpleEnv` class and applies these customizations through `_set_action()` and `_execute_world_step()`.

**Key Physics Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `dt` (time step) | 0.1 seconds | Simulation step granularity |
| `damping` | 0.2 | Movement friction/inertia |
| `contact_force` | 1e2 (100) | Collision force magnitude |
| `contact_margin` | 1e-3 (0.001) | Collision zone softness |
| `world_size` | 2.5 units | Environment bounding region |

Sources: [MADDPG_Continous/README.md:183-200](), [MATD3_Continous/readme.md:196-203](), [MATD3_Continous/envs/replace_simple_env.py:170-240]()

### Custom Reward Functions

**Critical Modification:** The official PettingZoo MPE reward configuration produces suboptimal training results for pursuit tasks. Both implementations include modified reward functions and an additional `global_reward()` method.

**File Locations:**
- MADDPG: [MADDPG_Continous/envs/simple_tag_env.py]()
- MATD3: [MATD3_Continous/envs/simple_tag_env.py]()

**Reward functions in `Scenario`** (from `replace_simple_tag.py`):

**`reward()` dispatch (line 199-206):** Calls `adversary_reward()` or `agent_reward()` depending on `agent.adversary`.

**`adversary_reward()`** (lines 238-267): Reward shaping for predators.
- Applies distance-based shaping: subtracts `0.1 * min(distance_to_any_prey)` summed over all adversaries (when `shape=True`)
- Adds `+10` per collision between any adversary and any good agent
- Penalizes boundary exit via `bound(x)` function

**`agent_reward()`** (lines 208-236): Reward for prey.
- Subtracts `10` per capture collision
- Penalizes boundary exit via `bound(x)`

**`global_reward()`** (lines 269-305): Cooperative global reward used by `SimpleEnv._execute_world_step()` when `local_ratio` is set.
- `collision_reward = 1.0 if is_collision(agent, adv) else 0.0`
- `distance_penalty = distance / 1` (normalized)
- Bonus `+10` when all adversaries are within 0.2 units of the evader simultaneously
- Subtracts evader speed as a penalty term

The `_execute_world_step()` in `replace_simple_env.py` mixes `global_reward` and per-agent rewards using `local_ratio=0.4`:

```
reward = global_reward * (1 - local_ratio) + agent_reward * local_ratio
```

**Reward flow diagram:**

```mermaid
graph LR
    subgraph "SimpleEnv._execute_world_step()"
        GR["Scenario.global_reward()"]
        AR["Scenario.reward() -> adversary_reward() or agent_reward()"]
        MIX["final = global*(1-local_ratio) + agent*local_ratio"]
    end

    subgraph "Reward Components"
        DIST["distance_penalty: sum of dist adversary-prey"]
        COLL["collision_bonus: +10 or +1.0 per contact"]
        BOUND["bound(x): boundary exit penalty"]
        SPEED["evader_speed penalty"]
        SURROUND["surround_bonus: +10 if all advs within 0.2"]
    end

    GR --> DIST
    GR --> COLL
    GR --> SPEED
    GR --> SURROUND
    AR --> COLL
    AR --> BOUND
    GR --> MIX
    AR --> MIX
```

Sources: [MATD3_Continous/envs/replace_simple_tag.py:199-305](), [MATD3_Continous/envs/replace_simple_env.py:188-203](), [MADDPG_Continous/README.md:26-27](), [MATD3_Continous/readme.md:24-25]()

## Observation and Action Space Details

**Observation and action space structure diagram:**

```mermaid
graph TB
    subgraph "Scenario.observation() output for adversary_i"
        V["p_vel: shape (2,)"]
        P["p_pos: shape (2,)"]
        LP["entity_pos: shape (2 x N_landmarks,)"]
        OP["other_pos: shape (2 x N_others,)"]
        OV["other_vel: shape (2 x N_good,) -- adversary only"]
    end

    subgraph "Scenario.observation() output for agent_0"
        V2["p_vel: shape (2,)"]
        P2["p_pos: shape (2,)"]
        LP2["entity_pos: shape (2 x N_landmarks,)"]
        OP2["other_pos: shape (2 x N_others,)"]
        OV2["other_vel: shape (2 x N_good,) -- not appended for good agents"]
    end

    subgraph "np.concatenate output"
        ADV_OBS["adversary obs: shape (14,) with 2 obstacles"]
        GOOD_OBS["agent obs: shape (16,) with 2 obstacles"]
    end

    V --> ADV_OBS
    P --> ADV_OBS
    LP --> ADV_OBS
    OP --> ADV_OBS
    OV --> ADV_OBS

    V2 --> GOOD_OBS
    P2 --> GOOD_OBS
    LP2 --> GOOD_OBS
    OP2 --> GOOD_OBS
    OV2 --> GOOD_OBS
```

### Observation Space Breakdown (standard `simple_tag_v3` with 2 obstacles)

**Adversary (14D):**

| Component | Source | Dim |
|-----------|--------|-----|
| `agent.state.p_vel` | own velocity | 2 |
| `agent.state.p_pos` | own position | 2 |
| `entity_pos` | 2 landmark positions (relative) | 4 |
| `other_pos` | 1 good + 2 other adversary positions (relative) | 6 |
| `other_vel` (non-adversary only) | good agent velocity | 2 |
| **Total** | | **16** |

> Note: The docstring in `replace_simple_tag.py` lists observation shape as `(14),(16)`. The adversary total is 14 because `other_vel` only includes velocities of **non-adversary** agents. For adversary observers: good agent vel = 2D, for 1 good agent → 2D appended. With 3 adversaries and 1 good agent: `other_pos` = (3-1 adversaries + 1 good) × 2 = 6. So `4 + 2 + 4 + 6 - 2 = 14`. See source code for authoritative calculation.

**Good Agent (16D):** Observes all adversaries' positions (6D) and its own data; `other_vel` not appended since all others are adversaries.

### Action Space Structure

**Action format:** 5-dimensional continuous box per agent, output from actor networks.

The `space_dim = world.dim_p * 2 + 1 = 5` is set in `SimpleEnv.__init__()`:
- Index 0: `no_action`
- Index 1: `move_left`
- Index 2: `move_right`
- Index 3: `move_down`
- Index 4: `move_up`

**Action bounds** (set in `replace_simple_env.py` line 102-104):
- Standard PettingZoo: `Box(low=0.0, high=1.0, shape=(5,))`
- Custom env (`replace_simple_env.py`): `Box(low=-1, high=1, shape=(5,))`

**Force conversion** in `SimpleEnv._set_action()`:
```
u[0] += action[2] - action[1]  # x-axis force
u[1] += action[4] - action[3]  # y-axis force
u *= agent.accel               # scaled by acceleration
```

Sources: [MATD3_Continous/envs/replace_simple_tag.py:307-330](), [MATD3_Continous/envs/replace_simple_env.py:86-113](), [MATD3_Continous/envs/replace_simple_env.py:206-230]()

## Environment Instantiation and Configuration

### Factory Function Pattern

All algorithms use a unified `get_env()` factory function. The implementation is consistent across modules:

[MATD3_Continous/main/main_evaluate_save_render2gif.py:28-52]()

**Factory function dispatch:**

```mermaid
graph LR
    PARAMS["main_parameters.py: env_name, ep_len, render_mode, seed"]
    FACTORY["get_env(env_name, ep_len, render_mode, seed)"]

    FACTORY -->|"simple_adversary_v3"| ADV["simple_adversary_v3.parallel_env(max_cycles, continuous_actions=True)"]
    FACTORY -->|"simple_spread_v3"| SPREAD["simple_spread_v3.parallel_env(max_cycles, render_mode)"]
    FACTORY -->|"simple_tag_v3"| TAG["simple_tag_v3.parallel_env(render_mode, num_good=1, num_adversaries=3, num_obstacles=0, max_cycles, continuous_actions=True)"]
    FACTORY -->|"simple_tag_env"| CTAG["simple_tag_env.parallel_env(render_mode, num_good=1, num_adversaries=3, num_obstacles=0, max_cycles, continuous_actions=True)"]

    PARAMS --> FACTORY
    FACTORY -->|"returns"| OUT["env, dim_info, action_bound"]
```

**Configuration parameters (set in `main_parameters.py`):**

| Parameter | Type | Typical Value | Description |
|-----------|------|---------------|-------------|
| `env_name` | `str` | `'simple_tag_v3'` | Selects environment branch in `get_env()` |
| `episode_length` (ep_len) | `int` | `50` | `max_cycles` passed to environment |
| `num_adversaries` | `int` | `3` | Number of predator agents |
| `num_good` | `int` | `1` | Number of prey agents |
| `num_obstacles` | `int` | `0` | Number of fixed obstacles |
| `seed` | `int`/`None` | `None` | Passed to `env.reset(seed=seed)` |
| `render_mode` | `str` | `None` | `'human'`, `'rgb_array'`, or `None` |
| `continuous_actions` | `bool` | `True` | Selects 5D continuous action space |

### Environment Lifecycle

**Episode execution sequence:**

1. **Instantiation:** `parallel_env(...)` called with scenario-specific arguments
2. **Reset:** `observations, infos = env.reset(seed=seed)` — returns `obs_dict` keyed by agent name strings
3. **Step loop:** `env.step(action_dict)` — returns `(obs, rewards, terminations, truncations, infos)`; loop continues `while env.agents`
4. **Termination:** Episode ends when `truncations[agent_id]` is `True` for all agents (after `max_cycles` steps) or `terminations[agent_id]` is triggered

**Key AEC/Parallel API note:** All algorithms use the **parallel API** (`parallel_env`), where all agents act simultaneously each step.

Sources: [MATD3_Continous/main/main_evaluate_save_render2gif.py:28-52](), [MATD3_Continous/envs/replace_simple_env.py:153-168](), [MATD3_Continous/envs/replace_simple_env.py:242-275]()

## Environment Setup and Dependencies

### Installation Requirements

**PettingZoo Version:** The codebase requires PettingZoo 1.24.4 or 1.25.0 with MPE environments.

**Installation Methods:**

1. **From PyPI (1.25.0):**
   ```bash
   pip install pettingzoo==1.25.0
   ```

2. **From GitHub Source (1.24.4):**
   ```bash
   pip install "pettingzoo[mpe] @ git+https://github.com/Farama-Foundation/PettingZoo.git"
   ```

3. **Using Setup Script:**
   - MADDPG: [MADDPG_Continous/utils/setupPettingzoo.py]()
   - MATD3: [MATD3_Continous/utils/setupPettingzoo.py]()

**Note:** As of April 2025, MPE has been separated into a standalone package MPE2. The repository code still uses the integrated version from PettingZoo 1.24.4/1.25.0.

### Environment File Map

**MADDPG/MATD3 environment files:**

| File Path | Purpose | Key Classes / Functions |
|-----------|---------|------------------------|
| `envs/simple_tag_env.py` | Custom tag environment entry point | `parallel_env`, `raw_env`, `Scenario` |
| `envs/custom_agents_dynamics.py` | Physics engine overrides | Per-agent dynamics adjustments |
| `envs/replace_simple_env.py` | Replacement for PettingZoo `SimpleEnv` | `SimpleEnv`, `_set_action()`, `_execute_world_step()`, `render()` |
| `envs/replace_simple_tag.py` | Replacement for PettingZoo `simple_tag_v3` | `Scenario`, `reward()`, `global_reward()`, `observation()` |
| `utils/setupPettingzoo.py` | Installation helper script | Automated PettingZoo GitHub install |

**HAPPO/MAPPO environment access:**

HAPPO and MAPPO use standard PettingZoo MPE environments without custom wrappers, accessed directly through factory functions in their runner implementations.

Sources: [MADDPG_Continous/README.md:39-66](), [MATD3_Continous/readme.md:32-65](), [MATD3_Continous/envs/replace_simple_env.py:1-30](), [MATD3_Continous/envs/replace_simple_tag.py:74-120]()

## Integration with MARL Algorithms

### Algorithm-Specific Environment Usage

**Environment usage comparison across algorithms:**

```mermaid
graph TB
    subgraph "MADDPG/MATD3 (off-policy)"
        MADDPG_ENV["simple_tag_env.parallel_env() -- custom rewards"]
        MADDPG_BUF["buffer.py: Buffer -- per-agent replay"]
        MADDPG_CRITIC["DDPG_agent / TD3_agent: Critic -- global obs input"]
        MADDPG_ACTOR["DDPG_agent / TD3_agent: Actor -- local obs input"]
    end

    subgraph "HAPPO/MAPPO (on-policy)"
        HAPPO_ENV["simple_tag_v3.parallel_env() -- standard"]
        HAPPO_NORM["obs/reward normalization"]
        HAPPO_BUF["episode trajectory buffer"]
        HAPPO_CRITIC["shared Critic -- global state"]
    end

    GETENV["get_env() -- returns env, dim_info, action_bound"]

    GETENV --> MADDPG_ENV
    GETENV --> HAPPO_ENV

    MADDPG_ENV --> MADDPG_BUF
    MADDPG_BUF --> MADDPG_CRITIC
    MADDPG_CRITIC --> MADDPG_ACTOR

    HAPPO_ENV --> HAPPO_NORM
    HAPPO_NORM --> HAPPO_BUF
    HAPPO_BUF --> HAPPO_CRITIC
```

| Aspect | MADDPG / MATD3 | HAPPO / MAPPO |
|--------|----------------|---------------|
| Environment | Custom `simple_tag_env` (modified rewards) | Standard `simple_tag_v3` |
| Buffer | Per-agent replay buffer (`buffer.py`) | Episode trajectory buffer |
| Observation | Used directly | Normalized |
| Reward | Custom `Scenario.reward()` + `global_reward()` | Normalized |
| Critic input | Concatenated global observations | Global state + GAE advantages |
| `dim_info` use | Per-agent actor/critic sizing | Per-agent actor sizing |

**MADDPG/MATD3 data flow per step:**
1. `env.step(action_dict)` → `obs_dict`, `reward_dict`, `terminated_dict`
2. Each agent stores `(s, a, r, s', done)` in its own buffer
3. Critic receives concatenated observations from all agents; actor uses only local obs

**HAPPO/MAPPO data flow per episode:**
1. `env.step(action_dict)` → `obs_dict`, `reward_dict`, `terminated_dict`
2. Normalize observations and rewards
3. Store full trajectory in shared buffer
4. Compute advantages via GAE; update centralized critic

Sources: [MADDPG_Continous/README.md:100-107](), [MATD3_Continous/readme.md:79-87](), [MADDPG_Continous/README.md:183-200]()

## Environment Rendering and Visualization

### Rendering Modes

**Available render modes** (configured via `render_mode` in `main_parameters.py`):

| Mode | Description | Use Case |
|------|-------------|----------|
| `None` | No rendering | Training |
| `'human'` | Real-time pygame window | Live evaluation |
| `'rgb_array'` | Returns `np.array` frame per step | GIF export |

The `SimpleEnv.render()` method in `replace_simple_env.py` handles all three modes. For `'rgb_array'`, it returns `np.transpose(pygame.surfarray.pixels3d(screen), axes=(1, 0, 2))`.

### Render-to-GIF Pipeline

**MATD3 implementation** — `RecordingRunner` class extends `RUNNER`:

[MATD3_Continous/main/main_evaluate_save_render2gif.py:55-103]()

**Steps:**
1. Set `args.render_mode = "rgb_array"`
2. `RecordingRunner.evaluate()` calls `self.env.render()` after each `env.step()` and appends frames to a list
3. After all episodes, frames are written to GIF via `imageio.mimsave(gif_path, frames, fps=10)`

**Output:** `MATD3_Continous/plot/{env_name}_matd3_demo.gif`

**Known Issues:**
- On Windows, `pygame` event loop can block if events are not pumped. The custom `replace_simple_env.py` fixes this by calling `pygame.event.pump()` and processing `QUIT`/`WINDOWCLOSE` events inside `render()`.

[MATD3_Continous/envs/replace_simple_env.py:283-329]()

Sources: [MATD3_Continous/main/main_evaluate_save_render2gif.py:55-149](), [MATD3_Continous/envs/replace_simple_env.py:283-329](), [MADDPG_Continous/README.md:24]()

## Performance Considerations

### Environment Computational Cost

**Episode Execution Time:**
- `simple_tag_v3` (25 steps): ~0.1-0.5 seconds per episode (CPU)
- Rendering overhead: ~10-20× slower with `render_mode='human'`

**Scaling Factors:**
- Number of agents: Linear scaling in observation/action processing
- World size: Minimal impact on performance
- Physics complexity: Collision detection scales with O(N²) agent pairs

### Optimization Tips

1. **Training Mode:** Always use `render_mode=None` during training
2. **Parallel Environments:** Consider using vectorized environments for faster data collection
3. **Episode Length:** Adjust `max_cycles` to balance exploration vs. computational cost
4. **Observation Dimensions:** Heterogeneous agents (HAPPO) may have different observation sizes

Sources: [MADDPG_Continous/README.md:135-145](), [MATD3_Continous/readme.md:155-160]()

## Troubleshooting Common Issues

### PettingZoo Version Compatibility

**Issue:** PyPI only offers PettingZoo 1.24.3, but codebase requires 1.24.4

**Solution:** Install from GitHub source:
```bash
pip install "pettingzoo[mpe] @ git+https://github.com/Farama-Foundation/PettingZoo.git"
```

Or use the provided setup script.

### Windows Rendering Freeze

**Issue:** Pygame window becomes unresponsive on Windows systems

**Solution:** 
- Use `render_mode=None` during training
- For evaluation, export to GIF instead of real-time rendering
- Detailed fixes in [MADDPG_Continous/KNOWN_ISSUES.md]() and [MATD3_Continous/KNOWN_ISSUES.md]()

### Observation Space Mismatches

**Issue:** HAPPO requires consistent observation dimensions for homogeneous setup

**Solution:** 
- Use HAPPO for heterogeneous agents (different observation sizes)
- Use MAPPO for homogeneous agents (same observation sizes)
- Documented in [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md]()

### Poor Training Performance

**Issue:** Agents fail to learn effective pursuit strategies with default rewards

**Solution:** Use custom reward functions provided in:
- [MADDPG_Continous/envs/simple_tag_env.py]()
- [MATD3_Continous/envs/simple_tag_env.py]()

Sources: [MADDPG_Continous/KNOWN_ISSUES.md](), [MATD3_Continous/KNOWN_ISSUES.md](), [MADDPG_Continous/README.md:236-242]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page provides a technical deep-dive into the shared implementation patterns, design choices, and architectural details that are common across the multi-agent reinforcement learning algorithms in this repository. It covers neural network architectures, experience replay mechanisms, training procedures, and model persistence strategies that form the foundation of MADDPG, MATD3, MAPPO, and HAPPO implementations.

For algorithm-specific design decisions and theoretical backgrounds, see:
- MADDPG specifics: page 2.1 (MADDPG)
- MATD3 specifics: page 2.2 (MATD3)
- HAPPO specifics: page 2.3 (HAPPO)
- MAPPO specifics: page 2.4 (MAPPO)

For environment configurations and custom modifications, see page 5 (Environments).

Child sections of this page cover:
- **6.1** — Neural Network Architectures
- **6.2** — Experience Replay and Training Procedures
- **6.3** — Model Persistence and Checkpoints

## Shared Component Architecture

All multi-agent algorithms follow a consistent module structure that separates agent coordination, network definitions, memory, and training orchestration.

**Module map — off-policy (MADDPG / MATD3)**

```mermaid
graph TB
    subgraph "AgentLayer"
        MADDPG["MADDPG_agent.py\nMulti-agent coordinator"]
        MATD3["MATD3_agent.py\nMulti-agent coordinator"]
        DDPG["DDPG_agent.py / TD3_agent.py\nSingle-agent policy"]
    end
    subgraph "NetworkLayer"
        ACTOR["NN_actor.py / NN_actor_td3.py\nPolicy networks"]
        CRITIC["NN_critic.py / NN_critic_td3.py\nValue networks (twin for TD3)"]
    end
    subgraph "MemoryLayer"
        BUFFER["buffer.py  ReplayBuffer\nOff-policy transition buffer"]
    end
    subgraph "TrainingPipeline"
        PARAMS["main_parameters.py\nHyperparameter config"]
        TRAIN["main_train.py\nTraining loop"]
        EVAL["main_evaluate.py\nPolicy evaluation"]
        RUNNER["runner.py / MATD3_runner.py\nEpisode execution"]
        LOGGER["logger.py\nTraining logs"]
    end
    PARAMS --> TRAIN
    TRAIN --> MADDPG
    TRAIN --> MATD3
    MADDPG --> DDPG
    MATD3 --> DDPG
    DDPG --> ACTOR
    DDPG --> CRITIC
    DDPG --> BUFFER
    TRAIN --> RUNNER
    TRAIN --> LOGGER
    EVAL --> MADDPG
    EVAL --> MATD3
```

Sources: [MADDPG_Continous/README.md:40-66](), [MATD3_Continous/readme.md:32-65]()

**Module map — on-policy (HAPPO / MAPPO)**

```mermaid
graph TB
    subgraph "AlgorithmLayer"
        HAPPO_MPE["HAPPO_MPE  HAPPO.py\nHeterogeneous multi-agent PPO"]
    end
    subgraph "NetworkLayer_PPO"
        ACTOR_PPO["Actor / Actor_discrete  HAPPO.py\nPer-agent stochastic policy"]
        CRITIC_PPO["Critic  HAPPO.py\nShared global-state value network"]
        AGENT_PPO["Agent  HAPPO.py\nBundles actor + critic + optimizers"]
    end
    subgraph "MemoryLayer_PPO"
        RB["ReplayBuffer  replay_buffer.py\nOn-policy episode buffer"]
    end
    subgraph "NormUtils"
        NORM["Normalization  normalization.py\nRunning mean/std reward norm"]
        RSCALE["RewardScaling  normalization.py\nDiscount-based reward scaling"]
    end
    subgraph "TrainingEntry"
        HAPPO_MAIN["Runner_MAPPO_MPE  HAPPO_main.py\nTraining + evaluation runner"]
    end
    HAPPO_MAIN --> HAPPO_MPE
    HAPPO_MPE --> AGENT_PPO
    AGENT_PPO --> ACTOR_PPO
    AGENT_PPO --> CRITIC_PPO
    HAPPO_MAIN --> RB
    HAPPO_MAIN --> NORM
    HAPPO_MAIN --> RSCALE
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:1-30](), [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:1-50]()

### Component Responsibility Matrix

| Component | Primary Responsibility | Algorithms | Key Symbols |
|-----------|----------------------|------------|-------------|
| `MADDPG_agent` / `MATD3_agent` | Coordinates per-agent policies; implements CTDE training | MADDPG, MATD3 | `train()`, `get_actions()` |
| `DDPG_agent` / `TD3_agent` | Single-agent actor-critic update | MADDPG, MATD3 | `select_action()`, `update()`, `save_model()` |
| `HAPPO_MPE` | Heterogeneous PPO with sequential per-agent updates and protection factor | HAPPO | `train()`, `choose_action()`, `get_value()` |
| `Agent` (HAPPO.py) | Bundles one `Actor` + one `Critic` with their Adam optimizers | HAPPO, MAPPO | `update_actor()`, `update_critic()` |
| `buffer.py` `ReplayBuffer` | Off-policy uniform transition sampling | MADDPG, MATD3 | `add()`, `sample()` |
| `replay_buffer.py` `ReplayBuffer` | On-policy episode-based storage with bootstrap value | HAPPO, MAPPO | `store_transition()`, `store_last_value()`, `get_training_data()` |
| `NN_actor` / `NN_actor_td3` | MLP policy network definition | MADDPG, MATD3 | `forward()` |
| `NN_critic` / `NN_critic_td3` | MLP value network definition (twin for TD3) | MADDPG, MATD3 | `forward()` |
| `Actor` / `Critic` (HAPPO.py) | MLP networks for stochastic policy and global state value | HAPPO, MAPPO | `forward()`, `net_init()` |
| `Normalization` / `RewardScaling` | Running stats for reward normalization | HAPPO, MAPPO | `__call__()`, `reset()` |
| `main_parameters.py` / `HAPPO_main.py` argparse | Centralized hyperparameter configuration | All | Parameter definitions |

Sources: [MADDPG_Continous/README.md:40-66](), [MATD3_Continous/readme.md:32-65](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:135-165](), [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:5-103]()

## Neural Network Implementation Patterns

For detailed architecture specifications, see page 6.1 (Neural Network Architectures). This section covers implementation conventions shared across algorithms.

### Actor-Critic Separation

All algorithms maintain separate networks for policy (actor) and value estimation (critic). Critics receive global information during training (CTDE).

**Data flow into actor and critic networks**

```mermaid
graph LR
    subgraph "Inputs"
        OBS["Local obs_i\nper-agent"]
        GLOBAL["Global state\nconcatenated obs"]
    end
    subgraph "Off-policy networks"
        ACTOR_MADDPG["NN_actor.py\nMMADDPG"]
        ACTOR_TD3["NN_actor_td3.py\nMATD3"]
        CRITIC_MADDPG["NN_critic.py\nMADDPG"]
        CRITIC_TD3["NN_critic_td3.py\nMATD3 twin critics"]
    end
    subgraph "On-policy networks (HAPPO.py)"
        ACTOR_PPO["Actor\ncontinuous"]
        ACTOR_DISC["Actor_discrete\ndiscrete"]
        CRITIC_PPO["Critic\nglobal state"]
    end
    OBS --> ACTOR_MADDPG
    OBS --> ACTOR_TD3
    OBS --> ACTOR_PPO
    OBS --> ACTOR_DISC
    GLOBAL --> CRITIC_MADDPG
    GLOBAL --> CRITIC_TD3
    GLOBAL --> CRITIC_PPO
```

Sources: [MADDPG_Continous/README.md:44-48](), [MATD3_Continous/readme.md:36-42](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:28-133]()

### Network Architecture Conventions

| Aspect | Convention | Location |
|--------|-----------|----------|
| **Hidden activations** | ReLU (hidden layers) | `NN_actor.py`, `Actor.forward()` |
| **Actor output** | `torch.tanh(mean_layer(x))` — squashes to `[-1, 1]` | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:54]() |
| **Stochastic actor** | Outputs `(mean, std)` via learnable `log_std` parameter | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:34-58]() |
| **Hidden layer sizes** | `hidden_1=128, hidden_2=128` (PPO); configurable via `main_parameters.py` (off-policy) | `Actor.__init__`, `Critic.__init__` |
| **Weight initialization** | Orthogonal init via `net_init()` / `orthogonal_init()` when `trick['orthogonal_init']` is set | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:10-26]() |
| **Critic input (off-policy)** | Concatenated `(all_observations, all_actions)` | `NN_critic.py`, `NN_critic_td3.py` |
| **Critic input (on-policy)** | Concatenated observations across all agents (`global_obs_dim = sum(agent_obs_dims)`) | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:92-96]() |
| **Optional layer norm** | Feature norm and LayerNorm enabled via `trick` dict flags | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:45-53]() |

### MATD3 Twin Critic Architecture

MATD3 uses two independent critic networks per agent to reduce value overestimation.

**Twin-critic data flow in TD3_agent.py**

```mermaid
graph TB
    subgraph "CriticInput"
        INPUT["(global_state, all_actions)"]
    end
    subgraph "OnlineCritics (NN_critic_td3.py)"
        C1["critic_1"]
        C2["critic_2"]
        MINQ["min(Q1, Q2)\npessimistic target"]
    end
    subgraph "TargetCritics"
        TC1["target_critic_1"]
        TC2["target_critic_2"]
    end
    subgraph "TD3_agent.py"
        DELAY["Delayed policy update\nevery N critic steps"]
        SMOOTH["Target policy smoothing\nnoise added to target actions"]
    end
    INPUT --> C1
    INPUT --> C2
    C1 --> MINQ
    C2 --> MINQ
    MINQ --> DELAY
    C1 -.soft update tau.-> TC1
    C2 -.soft update tau.-> TC2
    TC1 --> SMOOTH
    TC2 --> SMOOTH
    SMOOTH --> MINQ
```

The `min(Q1, Q2)` operation during target value computation prevents the overestimation bias present in standard MADDPG.

Sources: [README.md:126-133](), [MATD3_Continous/readme.md:81-86]()

## Experience Replay Implementation

For detailed training procedures, see page 6.2 (Experience Replay and Training Procedures). This section covers both buffer types used in the repository.

### Off-policy `ReplayBuffer` (MADDPG / MATD3)

`MADDPG_Continous/agents/maddpg/buffer.py` and `MATD3_Continous/agents/buffer.py` implement uniform transition-level sampling:

| Parameter | Typical Value | Purpose |
|-----------|--------------|---------|
| `buffer_size` | 1,000,000 | Maximum capacity |
| `batch_size` | 128–256 | Experiences sampled per update |
| Minimum fill | `batch_size` | Training withheld until buffer has enough samples |

Experiences are keyed by agent identifier, allowing heterogeneous observation/action dimensions:

```
buffer entry: {obs_i, action_i, reward_i, next_obs_i, done_i}  for each agent i
```

Sources: [MADDPG_Continous/README.md:46](), [MATD3_Continous/readme.md:37]()

### On-policy `ReplayBuffer` (HAPPO / MAPPO)

`HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py` implements episode-level storage with preallocated numpy arrays:

**ReplayBuffer fields and shapes**

| Buffer key | Shape | Description |
|------------|-------|-------------|
| `obs_n` | `(batch_size, episode_limit, N, obs_dim)` | Per-agent padded observations |
| `s` | `(batch_size, episode_limit, state_dim)` | Concatenated global state |
| `v_n` | `(batch_size, episode_limit+1, N)` | Value estimates incl. bootstrap |
| `a_n` | `(batch_size, episode_limit, N, act_dim)` | Continuous action vectors |
| `a_logprob_n` | `(batch_size, episode_limit, N)` | Log-probs from sampling |
| `r_n` | `(batch_size, episode_limit, N)` | Per-agent rewards |
| `done_n` | `(batch_size, episode_limit, N)` | Episode termination flags |

Key methods: `store_transition()`, `store_last_value()` (bootstrap), `get_training_data()` (converts to torch tensors), `reset_buffer()`.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:5-103]()

**Comparison: off-policy vs. on-policy buffers**

```mermaid
graph LR
    subgraph "Off-policy (MADDPG/MATD3)"
        OPB["buffer.py  ReplayBuffer\nTransition-level storage\nRandom uniform sampling\nPersists across episodes"]
    end
    subgraph "On-policy (HAPPO/MAPPO)"
        ONPB["replay_buffer.py  ReplayBuffer\nEpisode-level preallocated arrays\nFull-batch usage\nReset each batch cycle"]
    end
    OPB -.different semantics.-> ONPB
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:32-56](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:109]()

## Training Loop Architecture

The training pipelines differ between off-policy and on-policy algorithms.

**Off-policy training loop (MADDPG / MATD3)**

```mermaid
sequenceDiagram
    participant "main_train.py"
    participant "MADDPG_agent / MATD3_agent"
    participant "Environment"
    participant "DDPG_agent / TD3_agent"
    participant "buffer.py ReplayBuffer"
    participant "logger.py Logger"
    "main_train.py"->>"main_train.py": Load main_parameters.py
    "main_train.py"->>"Environment": reset()
    loop "Each Episode"
        loop "Each Timestep"
            "main_train.py"->>"MADDPG_agent / MATD3_agent": get_actions(obs)
            "MADDPG_agent / MATD3_agent"->>"DDPG_agent / TD3_agent": select_action(obs_i)
            "main_train.py"->>"Environment": step(actions)
            "Environment"-->>"main_train.py": next_obs, rewards, dones
            "main_train.py"->>"buffer.py ReplayBuffer": add(transition)
            alt "buffer.size >= batch_size"
                "main_train.py"->>"MADDPG_agent / MATD3_agent": train()
                "MADDPG_agent / MATD3_agent"->>"buffer.py ReplayBuffer": sample(batch_size)
                loop "For each agent"
                    "MADDPG_agent / MATD3_agent"->>"DDPG_agent / TD3_agent": update(batch)
                end
            end
        end
        "main_train.py"->>"logger.py Logger": log_episode_metrics()
    end
    "main_train.py"->>"MADDPG_agent / MATD3_agent": save_models()
```

Sources: [MADDPG_Continous/README.md:169-180](), [MATD3_Continous/readme.md:170-192]()

**On-policy training loop (HAPPO via `Runner_MAPPO_MPE`)**

```mermaid
sequenceDiagram
    participant "Runner_MAPPO_MPE  HAPPO_main.py"
    participant "HAPPO_MPE  HAPPO.py"
    participant "replay_buffer.py ReplayBuffer"
    participant "Environment"
    "Runner_MAPPO_MPE  HAPPO_main.py"->>"Runner_MAPPO_MPE  HAPPO_main.py": parse args (argparse)
    loop "Until max_train_steps"
        "Runner_MAPPO_MPE  HAPPO_main.py"->>"Runner_MAPPO_MPE  HAPPO_main.py": run_episode_mpe(evaluate=False)
        loop "Each timestep"
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"HAPPO_MPE  HAPPO.py": choose_action(obs_dict)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"HAPPO_MPE  HAPPO.py": get_value(global_state)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"Environment": step(actions)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"replay_buffer.py ReplayBuffer": store_transition()
        end
        "Runner_MAPPO_MPE  HAPPO_main.py"->>"replay_buffer.py ReplayBuffer": store_last_value()
        alt "episode_num == batch_size"
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"HAPPO_MPE  HAPPO.py": train(replay_buffer, total_steps)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"replay_buffer.py ReplayBuffer": reset_buffer()
        end
    end
    "Runner_MAPPO_MPE  HAPPO_main.py"->>"Runner_MAPPO_MPE  HAPPO_main.py": save_rewards_to_csv()
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:163-286](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-436]()

### Parameter Configuration System

| Algorithm | Configuration file | Key parameters |
|-----------|-------------------|----------------|
| MADDPG | `MADDPG_Continous/main_parameters.py` | `env_name`, `episode_num`, `batch_size`, `actor_lr`, `critic_lr` |
| MATD3 | `MATD3_Continous/main/main_parameters.py` | `env_name`, `episode_num`, `batch_size`, `actor_lr=0.0002`, `critic_lr=0.002` |
| HAPPO | `HAPPO_main.py` argparse | `max_train_steps`, `lr`, `gamma`, `lamda`, `epsilon`, `K_epochs`, `use_adv_norm`, `use_reward_norm` |

Sources: [MADDPG_Continous/README.md:149-157](), [MATD3_Continous/readme.md:160-168](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:289-321]()

## Model Persistence and Checkpointing

For detailed checkpoint formats, see page 6.3 (Model Persistence and Checkpoints). This section covers the saving/loading mechanism.

### Checkpoint File Organization

Models are saved with timestamps and agent-specific identifiers:

```mermaid
graph TB
    subgraph "Model Directory Structure"
        ROOT["models/"]
        MADDPG_DIR["maddpg_models/"]
        MATD3_DIR["matd3_models/"]
        
        ROOT --> MADDPG_DIR
        ROOT --> MATD3_DIR
        
        subgraph "MADDPG Checkpoints"
            MADDPG_A0_ACTOR["timestamp_agent_0_actor.pth"]
            MADDPG_A0_CRITIC["timestamp_agent_0_critic.pth"]
            MADDPG_A1_ACTOR["timestamp_agent_1_actor.pth"]
            MADDPG_A1_CRITIC["timestamp_agent_1_critic.pth"]
        end
        
        subgraph "MATD3 Checkpoints"
            MATD3_A0_ACTOR["timestamp_agent_0_actor.pth"]
            MATD3_A0_C1["timestamp_agent_0_critic_1.pth"]
            MATD3_A0_C2["timestamp_agent_0_critic_2.pth"]
            MATD3_A1_ACTOR["timestamp_agent_1_actor.pth"]
            MATD3_A1_C1["timestamp_agent_1_critic_1.pth"]
            MATD3_A1_C2["timestamp_agent_1_critic_2.pth"]
        end
        
        MADDPG_DIR --> MADDPG_A0_ACTOR
        MADDPG_DIR --> MADDPG_A0_CRITIC
        MADDPG_DIR --> MADDPG_A1_ACTOR
        MADDPG_DIR --> MADDPG_A1_CRITIC
        
        MATD3_DIR --> MATD3_A0_ACTOR
        MATD3_DIR --> MATD3_A0_C1
        MATD3_DIR --> MATD3_A0_C2
        MATD3_DIR --> MATD3_A1_ACTOR
        MATD3_DIR --> MATD3_A1_C1
        MATD3_DIR --> MATD3_A1_C2
    end
```

**Key Difference**: MATD3 saves two critic networks per agent (`critic_1.pth`, `critic_2.pth`) while MADDPG saves only one (`critic.pth`).

**Sources**: [MADDPG_Continous/README.md:204-211](), [MATD3_Continous/readme.md:212-220]()

### PyTorch State Dictionary Format

Model checkpoints use PyTorch's standard `state_dict` format, containing network weights and biases:

```python
# Typical checkpoint structure
checkpoint = {
    'network_state_dict': network.state_dict(),
    'optimizer_state_dict': optimizer.state_dict(),  # Optional
    'episode': episode_number,  # Optional metadata
    'total_steps': total_steps   # Optional metadata
}
```

This format enables:
- Cross-platform compatibility
- Partial loading (e.g., actor-only inference)
- Transfer learning between similar environments
- Resuming training from checkpoints

**Sources**: [MADDPG_Continous/README.md:204-211](), [MATD3_Continous/readme.md:212-220]()

## Normalization and Preprocessing

### Reward Normalization Utilities (HAPPO / MAPPO)

`normalization.py` provides two classes used in `Runner_MAPPO_MPE`:

| Class | Mechanism | Usage |
|-------|-----------|-------|
| `RunningMeanStd` | Welford online algorithm for running mean and std | Base class, not used directly |
| `Normalization` | Normalizes `x` to zero mean / unit std using running stats | `use_reward_norm=True` → `self.reward_norm = Normalization(shape=N)` |
| `RewardScaling` | Scales `x` by discounted return std (`R = gamma*R + x`) | `use_reward_scaling=True` → `self.reward_scaling = RewardScaling(shape=N, gamma=gamma)` |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:114-119]()

### Training Tricks (HAPPO / MAPPO)

The `trick` dict in `HAPPO_MPE.__init__` controls several optional improvements:

| Trick key | Effect | Default |
|-----------|--------|---------|
| `adv_norm` | Normalize advantages batch-wide | `True` |
| `orthogonal_init` | Orthogonal init of all linear layers via `net_init()` | `True` |
| `adam_eps` | Set Adam `eps=1e-5` for numerical stability | `True` |
| `lr_decay` | Linear learning rate decay to zero over `max_train_steps` | `True` |
| `ValueClip` | Clip critic updates around old values | Configurable |
| `feature_norm` | LayerNorm applied to network inputs | `False` |
| `LayerNorm` | LayerNorm after each hidden layer | `False` |
| `huber_loss` | Huber loss for critic (defined in `huber_loss()`) | `False` |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:212-224](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:305-316]()

### Exploration Noise (MADDPG / MATD3)

MADDPG and MATD3 add Gaussian or Ornstein-Uhlenbeck noise to deterministic actor outputs:

**Noise injection in action selection**

```mermaid
graph LR
    ACTOR["NN_actor / NN_actor_td3\nDeterministic output"]
    NOISE["Exploration noise\nGaussian or OU"]
    CLIP["Action clip\nto action_bound"]
    ENV["Environment\nstep(actions)"]
    ACTOR --> NOISE
    NOISE --> CLIP
    CLIP --> ENV
```

MATD3 additionally adds noise to **target** actor outputs during critic updates (target policy smoothing), clamped to a noise bound.

Sources: [README.md:132](), [MATD3_Continous/readme.md:201-207]()

### Heterogeneous Observation Padding (HAPPO)

Because agents in `simple_tag_v3` have different observation dimensions, `Runner_MAPPO_MPE` maintains two representations:

- **`_pad_obs_to_max_dim(obs_dict)`** — pads each agent's obs to `max_obs_dim` for uniform storage in `replay_buffer.obs_n`
- **`_get_global_state(obs_dict)`** — concatenates all agents' original-dimension observations for `Critic` input

This lets each `Actor` receive its own true observation shape while the shared `Critic` sees a fixed-size global state.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:121-149](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:87-97]()

## Logging and Metrics Collection

**Metrics pipeline by algorithm**

```mermaid
graph TB
    subgraph "MADDPG_Continous"
        TRAIN_MA["main_train.py"]
        LOGGER_MA["utils/logger.py  Logger\ntraining_log.json + .pkl"]
        PLOT_MA["plot/plot_rewards.py\nplot/data/*.pkl"]
    end
    subgraph "MATD3_Continous"
        TRAIN_TD3["main/main_train.py"]
        CSV_TD3["plot/matd3_data/rewards_timestamp.csv"]
        PLOT_TD3["plot/plot_rewards.py"]
    end
    subgraph "HAPPO_HAPPO_main"
        RUNNER["Runner_MAPPO_MPE\nHAPPO_main.py"]
        CSV_HAPPO["data/happo_rewards_envname_nN_sS_timestamp.csv"]
        PLOT_HAPPO["data/plot_reward.py"]
    end
    TRAIN_MA --> LOGGER_MA
    LOGGER_MA --> PLOT_MA
    TRAIN_TD3 --> CSV_TD3
    CSV_TD3 --> PLOT_TD3
    RUNNER --> CSV_HAPPO
    CSV_HAPPO --> PLOT_HAPPO
```

Sources: [MADDPG_Continous/README.md:224-233](), [MATD3_Continous/readme.md:55-65](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:272-286](), [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py:1-50]()

### Logged Metrics by Algorithm

| Algorithm | Metric | Storage format | Key file |
|-----------|--------|---------------|----------|
| MADDPG | Episode rewards, losses, training metadata | `.json` + `.pkl` | `utils/logger.py` |
| MATD3 | Per-episode reward totals | `.csv` (`Steps`, `Reward`) | `plot/matd3_data/` |
| HAPPO | Periodic evaluation rewards (avg over `evaluate_times` episodes) | `.csv` (`Steps`, `Reward`) | `data/happo_rewards_*.csv` |

HAPPO evaluation is triggered every `evaluate_freq` total steps via `evaluate_policy()`, which calls `run_episode_mpe(evaluate=True)` without storing transitions.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:181-192](), [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py:11-120]()

## Common Implementation Patterns

### CTDE (Centralized Training, Decentralized Execution)

All multi-agent algorithms implement the CTDE paradigm:

**Training Phase**:
- Critics observe global state (all agent observations concatenated)
- Critics observe all agent actions
- Enables learning of cooperative value functions

**Execution Phase**:
- Actors observe only local state
- Actors produce actions independently
- No communication required during deployment

This pattern is enforced through the network input structures and is consistent across MADDPG, MATD3, MAPPO, and HAPPO.

**Sources**: [README.md:86-89](), [README_en.md:88-91]()

### Target Network Updates

All actor-critic algorithms use target networks with soft updates:

```python
# Pseudo-code for soft update (tau typically 0.001-0.01)
target_params = tau * online_params + (1 - tau) * target_params
```

This stabilizes training by providing slowly-changing targets for value estimation. MATD3 additionally implements delayed policy updates where actors are updated less frequently than critics.

**Sources**: [README.md:127-133](), [MATD3_Continous/readme.md:200-207]()

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_target_actor_td3.pth)
- [RL_Learning-main/scripts/model.py](RL_Learning-main/scripts/model.py)

</details>



## Purpose and Scope

This document details the neural network architectures used throughout the Multi-agent-RL repository for policy (Actor) and value (Critic) approximation. It covers network designs for both single-agent RL algorithms (DQN, Actor-Critic variants) and multi-agent RL implementations (MADDPG, MATD3, HAPPO, MAPPO).

For information about training procedures and experience replay mechanisms, see [5.2](#5.2). For model persistence and checkpoint formats, see [5.3](#5.3).

---

## Network Architecture Overview

The repository implements multiple neural network architectures tailored to different algorithmic requirements:

```mermaid
graph TB
    subgraph "Single-Agent Networks (RL_Learning-main)"
        QNET["QNET<br/>State-Action → Q-value<br/>DQN Algorithm"]
        PolicyNet["PolicyNet<br/>State → Action Probabilities<br/>Discrete Actions"]
        DPolicyNet["DPolicyNet<br/>State → Policy Logits<br/>Policy Gradient"]
        ValueNet["ValueNet<br/>State → State Value<br/>Baseline/Critic"]
    end
    
    subgraph "Multi-Agent Networks (MARL Modules)"
        Actor["Actor<br/>Observation → Mean & Std<br/>Continuous Actions"]
        ActorDiscrete["Actor_discrete<br/>Observation → Action Probs<br/>Discrete Actions"]
        Critic["Critic<br/>Global State → Value<br/>Centralized Value"]
    end
    
    subgraph "Shared Components"
        OrthoInit["orthogonal_init()<br/>Weight Initialization"]
        NetInit["net_init()<br/>Xavier/Orthogonal"]
        Tricks["Configuration Tricks<br/>LayerNorm, FeatureNorm<br/>Adam Epsilon, etc."]
    end
    
    QNET -.->|"Extends to"| Actor
    PolicyNet -.->|"Extends to"| ActorDiscrete
    ValueNet -.->|"Extends to"| Critic
    
    Actor --> OrthoInit
    ActorDiscrete --> OrthoInit
    Critic --> OrthoInit
    QNET --> NetInit
    
    OrthoInit -.-> Tricks
    NetInit -.-> Tricks
    
    style Actor fill:#f9f9f9
    style Critic fill:#f9f9f9
    style ActorDiscrete fill:#f9f9f9
```

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:1-133](), [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:18-76]()

---

## Actor Networks (Policy Networks)

Actor networks map observations to action distributions. The repository implements both continuous and discrete action variants.

### Continuous Action Actor

The `Actor` class for continuous control uses a Gaussian policy with learnable mean and standard deviation:

| Component | Specification |
|-----------|--------------|
| **Input** | Observation vector (variable dimension) |
| **Hidden Layers** | 2 fully-connected layers (default: 128×128) |
| **Mean Output** | Linear layer → `tanh` activation |
| **Std Output** | Learnable log-std parameter (shared across batch) |
| **Action Sampling** | `tanh_action_sample()` with reparameterization |
| **Output Range** | [-1, 1] (bounded continuous actions) |

**Network Architecture:**

```mermaid
graph LR
    Input["obs_dim<br/>(e.g., 10 or 12)"] --> L1["Linear(obs_dim, 128)<br/>+ ReLU<br/>+ Optional LayerNorm"]
    L1 --> L2["Linear(128, 128)<br/>+ ReLU<br/>+ Optional LayerNorm"]
    L2 --> Mean["mean_layer<br/>Linear(128, action_dim)<br/>+ tanh"]
    L2 --> LogStd["log_std<br/>Parameter(1, action_dim)<br/>Clamped [-20, 2]"]
    Mean --> Dist["Normal(mean, std)"]
    LogStd --> Std["exp(log_std)"]
    Std --> Dist
    Dist --> Sample["tanh_action_sample()<br/>Reparameterized Sampling"]
    Sample --> Action["action ∈ [-1, 1]^action_dim"]
```

**Key Implementation Details:**

- **Orthogonal Initialization**: Weights initialized with `nn.init.orthogonal_()` using gain=1.0 for hidden layers, gain=0.01 for output layer
- **Std Clamping**: Log-std clamped to [-20, 2] to prevent numerical instability
- **Tanh Squashing**: Raw actions from Gaussian are squashed through `tanh()` with log-prob correction

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:28-59](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:167-172]()

### Discrete Action Actor

The `Actor_discrete` class outputs a categorical probability distribution:

| Component | Specification |
|-----------|--------------|
| **Input** | Observation vector |
| **Hidden Layers** | 2 fully-connected layers (128×128) |
| **Output Layer** | Linear → `softmax(dim=1)` |
| **Action Sampling** | `Categorical(probs)` distribution |

```python
# Architecture from Actor_discrete.forward()
# obs → Linear(obs_dim, 128) → ReLU → Linear(128, 128) → ReLU → Linear(128, action_dim) → Softmax
```

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:61-85]()

### DQN Q-Network

For value-based methods, the `QNET` class approximates action-value functions:

```mermaid
graph LR
    StateAction["State-Action Pair<br/>(y, x, action)"] --> FC1["Linear(3, 128)<br/>+ ReLU"]
    FC1 --> FC2["Linear(128, 64)<br/>+ ReLU"]
    FC2 --> FC3["Linear(64, 32)<br/>+ ReLU"]
    FC3 --> QValue["Linear(32, 1)<br/>Q(s,a) Estimate"]
```

This architecture takes state coordinates and action index as input, producing a scalar Q-value.

**Sources:** [RL_Learning-main/scripts/Chapter8_Value Function Approximaton/4.[DQN]Deep Q-Network or Q-learning.py:18-33]()

---

## Critic Networks (Value Networks)

Critic networks estimate state values or state-action values. In MARL settings, critics typically use centralized state information.

### Centralized Critic Architecture

The `Critic` class in HAPPO/MAPPO uses global state information:

| Component | Specification |
|-----------|--------------|
| **Input** | Global state (concatenated observations) |
| **Input Dimension** | `sum(obs_dim_i)` for all agents |
| **Hidden Layers** | 2 layers (default: 128×128) |
| **Output** | Scalar value estimate |
| **Usage** | Centralized Training, Decentralized Execution (CTDE) |

**Input Computation for Heterogeneous Agents:**

```python
# From Critic.__init__ and Critic.forward
# dim_info = {'adversary_0': [12, 5], 'adversary_1': [12, 5], ..., 'agent_0': [10, 5]}
# global_obs_dim = 12 + 12 + 12 + 10 = 46 (for simple_tag_v3)
```

**Architecture Diagram:**

```mermaid
graph TB
    subgraph "Input: Global State"
        Obs1["adversary_0 obs<br/>(12 dims)"]
        Obs2["adversary_1 obs<br/>(12 dims)"]
        Obs3["adversary_2 obs<br/>(12 dims)"]
        Obs4["agent_0 obs<br/>(10 dims)"]
    end
    
    Concat["Concatenate<br/>global_state_dim = 46"]
    
    Obs1 --> Concat
    Obs2 --> Concat
    Obs3 --> Concat
    Obs4 --> Concat
    
    Concat --> L1["Linear(46, 128)<br/>+ ReLU"]
    L1 --> L2["Linear(128, 128)<br/>+ ReLU"]
    L2 --> Value["Linear(128, 1)<br/>State Value V(s)"]
```

**Handling Variable Input Formats:**

The Critic's `forward()` method accepts multiple input formats:
- Tensor: `(batch_size, global_state_dim)`
- Dictionary: `{agent_id: obs_tensor, ...}` (auto-concatenated)
- Single-element list/tuple: unwrapped automatically

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:87-133]()

---

## Network Initialization Strategies

### Orthogonal Initialization

The repository implements orthogonal initialization for stable training, particularly important for policy gradient methods:

```mermaid
graph TB
    NetInit["net_init(module, gain)"]
    OrthoInit["orthogonal_init(layer, gain)"]
    
    NetInit -->|"Weight Init"| Xavier["Xavier Uniform<br/>(use_orthogonal=False)"]
    NetInit -->|"Weight Init"| Ortho["Orthogonal<br/>(use_orthogonal=True)"]
    NetInit -->|"Bias Init"| Zero["Constant(0)"]
    
    OrthoInit --> Iterate["Iterate named_parameters()"]
    Iterate -->|"'bias' in name"| BiasZero["nn.init.constant_(param, 0)"]
    Iterate -->|"'weight' in name"| WeightOrtho["nn.init.orthogonal_(param, gain)"]
    
    subgraph "Gain Values"
        G1["Hidden Layers: gain=1.0"]
        G2["Output Layer: gain=0.01"]
        G3["Activation-based:<br/>nn.init.calculate_gain('tanh')"]
    end
```

**Implementation Details:**

```python
# From HAPPO.py:10-26
def net_init(m, gain=None, use_relu=True):
    '''Network initialization'''
    use_orthogonal = True
    init_method = [nn.init.xavier_uniform_, nn.init.orthogonal_]
    activate_function = ['tanh', 'relu', 'leaky_relu']
    gain = gain if gain is not None else nn.init.calculate_gain(activate_function[use_relu])
    
    init_method[use_orthogonal](m.weight, gain=gain)
    nn.init.constant_(m.bias, 0)
```

**Gain Selection by Layer:**

| Layer Type | Gain Value | Purpose |
|------------|------------|---------|
| Hidden layers (l1, l2) | 1.0 or `calculate_gain('relu')` | Standard initialization |
| Actor mean_layer | 0.01 | Small initial policy changes |
| Critic output | 1.0 | Accurate value estimation |

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:9-26]()

---

## Network Input/Output Specifications

### HAPPO/MAPPO Actor Input Processing

The Actor networks handle heterogeneous observation dimensions through padding and extraction:

```mermaid
graph TB
    subgraph "Training Phase: Observation Flow"
        RawObs["Raw Observations<br/>adversary: 12 dims<br/>agent: 10 dims"]
        Padded["Padded Storage<br/>All padded to max_obs_dim=12<br/>ReplayBuffer format"]
        Extract["Extract Real Dims<br/>adversary: obs[:12]<br/>agent: obs[:10]"]
        ActorInput["Actor Input<br/>Agent-specific dimension"]
    end
    
    RawObs -->|"_pad_obs_to_max_dim()"| Padded
    Padded -->|"Training update"| Extract
    Extract --> ActorInput
    
    subgraph "Inference Phase"
        DirectObs["Direct Observation<br/>Original dimensions"]
        AgentID["Optional: Agent ID<br/>One-hot encoding"]
        DirectObs --> Concat["Concatenate"]
        AgentID -.->|"if add_agent_id"| Concat
        Concat --> ActorForward["Actor.forward()"]
    end
```

**Dimension Table for simple_tag_v3 Environment:**

| Agent Type | Obs Dim | Action Dim | Actor Input | Critic Input (Global) |
|------------|---------|------------|-------------|----------------------|
| adversary_0 | 12 | 5 | 12 (+ N if agent_id) | 46 (all agents) |
| adversary_1 | 12 | 5 | 12 (+ N if agent_id) | 46 (all agents) |
| adversary_2 | 12 | 5 | 12 (+ N if agent_id) | 46 (all agents) |
| agent_0 | 10 | 5 | 10 (+ N if agent_id) | 46 (all agents) |

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:121-161](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:244-260]()

### Agent ID Augmentation

When `add_agent_id=True`, a one-hot encoding of agent index is concatenated to observations:

```python
# From HAPPO.py:282-284, 356-360
if self.add_agent_id:
    idx = self.agent_index.get(agent_id, 0)
    one_hot = torch.eye(self.N)[idx].unsqueeze(0).to(self.device)
    actor_input = torch.cat([obs, one_hot], dim=-1)
```

This allows the network to learn agent-specific behaviors even with parameter sharing.

---

## Architectural Variations and Tricks

### Normalization Techniques

The networks support multiple normalization strategies configured via the `trick` dictionary:

| Trick | Location | Purpose |
|-------|----------|---------|
| **feature_norm** | Input layer | `F.layer_norm(x, x.size()[1:])` before first layer |
| **LayerNorm** | Between layers | Normalize activations between hidden layers |
| **adv_norm** | Training | Normalize advantages: `(adv - mean) / (std + 1e-5)` |

```python
# From Actor.forward() in HAPPO.py:44-52
if self.trick.get('feature_norm', False):
    x = F.layer_norm(x, x.size()[1:])
x = F.relu(self.l1(x))
if self.trick.get('LayerNorm', False):
    x = F.layer_norm(x, x.size()[1:])
x = F.relu(self.l2(x))
```

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:44-52]()

### Activation Functions

| Algorithm | Actor Activation | Critic Activation | Output Activation |
|-----------|------------------|-------------------|-------------------|
| HAPPO/MAPPO | ReLU | ReLU | tanh (continuous) / softmax (discrete) |
| DQN | ReLU | ReLU | Linear (Q-values) |
| Policy Gradient | ReLU | ReLU | Softmax (discrete actions) |

The `use_relu` configuration option allows switching to alternative activations, though ReLU is standard.

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:28-85]()

---

## Action Sampling and Output Processing

### Tanh Action Sampling for Continuous Control

The `tanh_action_sample()` function implements proper log-probability correction for bounded actions:

```python
# From HAPPO.py:167-172
def tanh_action_sample(dist):
    raw_action = dist.rsample()  # Reparameterized sampling
    action = torch.tanh(raw_action)  # Squash to [-1, 1]
    log_prob = dist.log_prob(raw_action).sum(-1)
    # Correct log-prob for tanh transformation
    log_prob -= (2 * (np.log(2) - raw_action - F.softplus(-2 * raw_action))).sum(-1)
    return action, log_prob
```

**Mathematical Justification:**

The change-of-variables formula for probability distributions requires adjusting the log-probability when applying a non-linear transformation. For `y = tanh(x)`:

```
log π(y) = log π(x) - log|dy/dx|
         = log π(x) - log(1 - tanh²(x))
```

This is implemented via the softplus-based correction term.

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:167-172]()

### Evaluation vs Training Mode

Networks behave differently during evaluation:

```python
# From HAPPO.py:289-295 in choose_action()
if evaluate:
    a = torch.tanh(mean)  # Deterministic: use mean
    actions_dict[agent_id] = a.squeeze(0).cpu().numpy()
else:
    a, logp = tanh_action_sample(dist)  # Stochastic: sample from distribution
    actions_dict[agent_id] = a.squeeze(0).cpu().numpy()
    logprobs_dict[agent_id] = logp.squeeze(0).item()
```

During evaluation, the policy becomes deterministic by using the mean of the Gaussian directly (after tanh).

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:289-296]()

---

## Per-Agent Network Instantiation

### Heterogeneous Agent Architecture

HAPPO maintains separate Actor and Critic instances for each agent:

```mermaid
graph TB
    subgraph "Agent Dictionary: self.agents"
        A0["agents['adversary_0']<br/>Agent Instance"]
        A1["agents['adversary_1']<br/>Agent Instance"]
        A2["agents['adversary_2']<br/>Agent Instance"]
        A3["agents['agent_0']<br/>Agent Instance"]
    end
    
    subgraph "Agent Class Structure"
        Actor_i["Actor Network<br/>obs_dim_i → action_dim"]
        Critic_i["Critic Network<br/>global_state_dim → 1"]
        ActorOpt["Actor Optimizer<br/>Adam(lr, eps)"]
        CriticOpt["Critic Optimizer<br/>Adam(lr, eps)"]
    end
    
    A0 --> Actor_i
    A0 --> Critic_i
    A0 --> ActorOpt
    A0 --> CriticOpt
    
    BuildTrigger["_build_hetero_if_needed()"] -.->|"Creates"| A0
    BuildTrigger -.->|"Creates"| A1
    BuildTrigger -.->|"Creates"| A2
    BuildTrigger -.->|"Creates"| A3
```

**Agent Construction Code:**

```python
# From HAPPO.py:246-260
for agent_id in self.all_agents:
    obs_dim = self.dim_info[agent_id][0]
    if self.add_agent_id:
        obs_dim += self.N  # Add one-hot dimension
        
    self.agents[agent_id] = Agent(
        obs_dim=obs_dim,
        action_dim=self.action_dim,
        dim_info=self.dim_info,
        actor_lr=self.lr,
        critic_lr=self.lr,
        is_continue=True,  # Continuous action space
        device=self.device,
        trick=self.trick
    )
```

Each `Agent` object contains:
- **actor**: Policy network with agent-specific input dimension
- **critic**: Value network with shared global state input
- **actor_optimizer**: Separate optimizer for policy updates
- **critic_optimizer**: Separate optimizer for value updates

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:136-161](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:225-264]()

---

## Network Configuration Summary

The following table summarizes the configurable architectural parameters:

| Parameter | Default | Options | Impact |
|-----------|---------|---------|--------|
| `rnn_hidden_dim` | 64 | Any positive int | RNN hidden state size (if use_rnn=True) |
| `mlp_hidden_dim` | 64 | Any positive int | MLP hidden layer size (deprecated in favor of hardcoded 128) |
| `use_orthogonal_init` | True | True/False | Use orthogonal vs Xavier initialization |
| `use_relu` | False | True/False | ReLU vs tanh activation (mostly affects gain calc) |
| `use_rnn` | False | True/False | Use RNN vs MLP architecture |
| `add_agent_id` | False | True/False | Concatenate one-hot agent ID to input |
| `set_adam_eps` | True | True/False | Adam epsilon = 1e-5 vs default 1e-8 |
| `LayerNorm` | False | True/False | Apply layer normalization between layers |
| `feature_norm` | False | True/False | Apply layer normalization to input features |

**Note:** The actual network hidden dimensions are hardcoded to 128×128 in the current implementation (HAPPO.py:29-30, 88-89), overriding the `mlp_hidden_dim` parameter.

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:174-223](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:278-300]()

---

# Page: Experience Replay and Training Procedures

# Experience Replay and Training Procedures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MAPPO_Continous_Homogeneous/.gitignore](MAPPO_Continous_Homogeneous/.gitignore)
- [MAPPO_Continous_Homogeneous/MAPPO.py](MAPPO_Continous_Homogeneous/MAPPO.py)
- [MAPPO_Continous_Homogeneous/MAPPO_main.py](MAPPO_Continous_Homogeneous/MAPPO_main.py)
- [MAPPO_Continous_Homogeneous/data/plot_reward.py](MAPPO_Continous_Homogeneous/data/plot_reward.py)
- [MAPPO_Continous_Homogeneous/normalization.py](MAPPO_Continous_Homogeneous/normalization.py)
- [MAPPO_Continous_Homogeneous/replay_buffer.py](MAPPO_Continous_Homogeneous/replay_buffer.py)
- [MATD3_Continous/agents/MATD3_agent.py](MATD3_Continous/agents/MATD3_agent.py)
- [MATD3_Continous/agents/MATD3_runner.py](MATD3_Continous/agents/MATD3_runner.py)
- [MATD3_Continous/agents/NN_actor_td3.py](MATD3_Continous/agents/NN_actor_td3.py)
- [MATD3_Continous/agents/NN_critic_td3.py](MATD3_Continous/agents/NN_critic_td3.py)
- [MATD3_Continous/agents/TD3_agent.py](MATD3_Continous/agents/TD3_agent.py)
- [MATD3_Continous/agents/buffer.py](MATD3_Continous/agents/buffer.py)
- [MATD3_Continous/envs/custom_agents_dynamics.py](MATD3_Continous/envs/custom_agents_dynamics.py)
- [MATD3_Continous/envs/simple_tag_env.py](MATD3_Continous/envs/simple_tag_env.py)
- [MATD3_Continous/main/main_evaluate.py](MATD3_Continous/main/main_evaluate.py)
- [MATD3_Continous/main/main_parameters.py](MATD3_Continous/main/main_parameters.py)
- [MATD3_Continous/main/main_train.py](MATD3_Continous/main/main_train.py)

</details>



This page documents the experience storage mechanisms and training procedures used across different algorithm families in the repository. It covers the fundamental differences between off-policy experience replay buffers used in MADDPG/MATD3 and on-policy episode buffers used in HAPPO/MAPPO, as well as training procedures including batch sampling, GAE computation, reward normalization, and network update mechanisms.

For neural network architecture details, see page 6.1. For model persistence strategies, see page 6.3.

---

## Overview: Off-Policy vs On-Policy Storage

The repository implements two fundamentally different approaches to experience storage based on the algorithm family:

| Algorithm Family | Storage Type | Purpose | Random Sampling | Key Class |
|-----------------|--------------|---------|-----------------|-----------|
| MADDPG, MATD3 | Experience Replay Buffer | Store individual transitions for off-policy learning | Yes | `BUFFER` |
| HAPPO, MAPPO | Episode Buffer | Store complete episodes for on-policy batch training | No | `ReplayBuffer` |

**Off-policy algorithms** (MADDPG/MATD3) maintain large circular buffers that store individual transitions `(s, a, r, s', done)`. These transitions are sampled randomly during training, enabling sample efficiency through replay of past experiences.

**On-policy algorithms** (HAPPO/MAPPO) collect complete episodes in batches before training. They store structured data including observations, actions, log probabilities, values, and rewards for an entire batch of episodes. This data is used once for multiple training epochs before being discarded.

---

## Off-Policy Experience Replay (MADDPG/MATD3)

### Buffer Architecture

The `BUFFER` class implements a circular buffer for individual agent experience storage. Both MADDPG and MATD3 use this same class (MATD3 shown below):

**`MATD3_Continous/agents/buffer.py` — `BUFFER` class**

```mermaid
graph TD
    subgraph "BUFFER_Class_per_agent"
        Capacity["capacity (e.g., 1e6)"]
        Index["_index (write pointer)"]
        Size["_size (current fill level)"]
    end

    subgraph "Storage_Arrays_NumPy_float32"
        Obs["obs: (capacity, obs_dim)"]
        Action["action: (capacity, act_dim)"]
        Reward["reward: (capacity,)"]
        NextObs["next_obs: (capacity, obs_dim)"]
        Done["done: (capacity,)"]
    end

    subgraph "Methods"
        Add["add(obs, action, reward, next_obs, done)"]
        Sample["sample(indices) -> tuple of torch.Tensors"]
    end

    Capacity --> Obs
    Capacity --> Action
    Capacity --> Reward
    Capacity --> NextObs
    Capacity --> Done

    Add -->|"_index = (_index+1) % capacity"| Index
    Sample -->|"torch.as_tensor(data, device=self.device)"| BatchData["Batch Tensors (batch_size, *)"]
```

Sources: [MATD3_Continous/agents/buffer.py:1-57]()

### Buffer Implementation Details

Each agent maintains its own independent `BUFFER` instance:

- **Capacity**: Fixed maximum size (circular buffer behavior via modulo indexing)
- **Storage**: NumPy `float32` arrays for memory efficiency, allocated in `__init__` at [MATD3_Continous/agents/buffer.py:6-16]()
- **Index Management**: `_index` wraps around via `(self._index + 1) % self.capacity` at [MATD3_Continous/agents/buffer.py:26]()
- **Size Tracking**: `_size` increments up to `capacity` at [MATD3_Continous/agents/buffer.py:27]()

The `sample` method at [MATD3_Continous/agents/buffer.py:31-43]() converts the selected NumPy rows to PyTorch tensors and moves them to the stored device in a single batch call via `torch.as_tensor`.

### Multi-Agent Buffer Management

The `MATD3` class manages a per-agent dictionary of `TD3` agents and `BUFFER` instances, one pair per agent:

**`MATD3_Continous/agents/MATD3_agent.py` — `MATD3` class**

```mermaid
graph LR
    subgraph "MATD3_Class"
        DimInfo["dim_info: dict agent_id -> [obs_dim, act_dim]"]
        Agents["agents: dict agent_id -> TD3"]
        Buffers["buffers: dict agent_id -> BUFFER"]
    end

    subgraph "Per_Agent_Init_loop"
        A0["adversary_0: TD3(obs_dim, act_dim, global_obs_act_dim, ...)"]
        B0["adversary_0: BUFFER(capacity, obs_dim, act_dim, device)"]
        A1["adversary_1: TD3(...)"]
        B1["adversary_1: BUFFER(...)"]
        A2["agent_0: TD3(...)"]
        B2["agent_0: BUFFER(...)"]
    end

    DimInfo --> A0
    DimInfo --> B0
    DimInfo --> A1
    DimInfo --> B1
    DimInfo --> A2
    DimInfo --> B2
    A0 --> Agents
    B0 --> Buffers
```

Sources: [MATD3_Continous/agents/MATD3_agent.py:11-27]()

### Experience Collection and Storage

During environment interaction, the `RUNNER.train` loop calls `agent.add`, which routes each agent's transition into its own `BUFFER`:

**Interaction and storage flow (`MATD3_Continous/agents/MATD3_runner.py` + `MATD3_agent.py`)**

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Runner as "RUNNER.train()"
    participant MATD3 as "MATD3.add()"
    participant Buffer as "BUFFER.add() (per agent)"

    Runner->>Env: "env.reset()"
    Env->>Runner: "obs_dict"
    loop "while env.agents"
        Runner->>MATD3: "select_action(obs, explore=True)"
        MATD3->>Runner: "action_dict"
        Runner->>Env: "env.step(action_dict)"
        Env->>Runner: "next_obs, reward, terminated, truncated"
        Runner->>MATD3: "add(obs, action, reward, next_obs, done)"
        loop "for agent_id in obs.keys()"
            MATD3->>Buffer: "buffers[agent_id].add(o, a, r, next_o, d)"
        end
    end
```

Sources: [MATD3_Continous/agents/MATD3_runner.py:32-88](), [MATD3_Continous/agents/MATD3_agent.py:45-53]()

### Random Batch Sampling

Training samples a random batch (same indices for all agents) from the replay buffer:

**`MATD3.sample()` — `MATD3_Continous/agents/MATD3_agent.py`**

```mermaid
graph TD
    subgraph "MATD3_sample_Method"
        GetSize["total_num = len(buffers['agent_0'])"]
        RandomIndices["indices = np.random.choice(total_num, batch_size, replace=False)"]
        LoopAgents["for agent_id, buffer in buffers.items()"]
        SampleAgent["o, a, r, n_o, d = buffer.sample(indices)"]
        TDNoise["noise = randn_like(act) * policy_noise clamp(-noise_clip, noise_clip)"]
        ComputeNextAct["next_act[agent_id] = actor_target(next_obs) + noise clamped to [-1,1]"]
    end

    subgraph "Returned_Dicts"
        ObsDict["obs: agent_id -> tensor (batch, obs_dim)"]
        ActDict["act: agent_id -> tensor (batch, act_dim)"]
        RewardDict["reward: agent_id -> tensor (batch,)"]
        NextObsDict["next_obs: agent_id -> tensor (batch, obs_dim)"]
        NextActDict["next_act: agent_id -> tensor (batch, act_dim)"]
    end

    GetSize --> RandomIndices
    RandomIndices --> LoopAgents
    LoopAgents --> SampleAgent
    SampleAgent --> TDNoise
    TDNoise --> ComputeNextAct
    ComputeNextAct --> ObsDict
    ComputeNextAct --> ActDict
    ComputeNextAct --> NextActDict
```

All agents share the same `indices`, maintaining temporal consistency across the multi-agent batch. Target policy smoothing noise is added when computing `next_act` (TD3 behavior), controlled by `policy_noise` and `noise_clip` parameters set at [MATD3_Continous/agents/MATD3_agent.py:32-34]().

Sources: [MATD3_Continous/agents/MATD3_agent.py:55-75](), [MATD3_Continous/agents/buffer.py:31-43]()

---

## On-Policy Episode Buffers (HAPPO/MAPPO)

### Episode Buffer Architecture

The `ReplayBuffer` class for on-policy algorithms stores complete episodes in batch form:

```mermaid
graph TD
    subgraph "ReplayBuffer Parameters"
        N["N: number of agents"]
        ObsDim["obs_dim: observation dimension"]
        StateDim["state_dim: global state dimension"]
        ActDim["act_dim: action dimension (continuous)"]
        EpisodeLimit["episode_limit: max steps per episode"]
        BatchSize["batch_size: number of episodes"]
    end
    
    subgraph "Buffer Structure"
        ObsN["obs_n<br/>(batch_size, episode_limit, N, obs_dim)<br/>Individual observations"]
        S["s<br/>(batch_size, episode_limit, state_dim)<br/>Global state"]
        VN["v_n<br/>(batch_size, episode_limit+1, N)<br/>Value estimates"]
        AN["a_n<br/>(batch_size, episode_limit, N, act_dim)<br/>Continuous actions"]
        LogProb["a_logprob_n<br/>(batch_size, episode_limit, N)<br/>Log probabilities"]
        RN["r_n<br/>(batch_size, episode_limit, N)<br/>Rewards"]
        DoneN["done_n<br/>(batch_size, episode_limit, N)<br/>Done flags"]
    end
    
    N --> ObsN
    ObsDim --> ObsN
    StateDim --> S
    ActDim --> AN
    EpisodeLimit --> ObsN
    BatchSize --> ObsN
```

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:10-56](), [MAPPO_Continous_Homogeneous/replay_buffer.py:10-56]()

### Continuous Action Storage

Unlike the discrete action version, the continuous action buffer stores action vectors:

- **Discrete version**: Actions are integers or one-hot vectors
- **Continuous version**: Actions are continuous vectors of length `act_dim` stored at [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:45]()

The comment at [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:44]() explicitly notes: `# actions: (B, T, N, act_dim) ← continuous vector`

### Episode Collection Process

```mermaid
sequenceDiagram
    participant Runner as Runner_MAPPO_MPE
    participant Agent as HAPPO/MAPPO Agent
    participant Buffer as ReplayBuffer
    participant Env as Environment
    
    Note over Buffer: reset_buffer() called initially
    
    loop For episode_num in batch
        Runner->>Env: reset()
        Env->>Runner: obs_dict
        
        loop For each timestep (t < episode_limit)
            Runner->>Agent: choose_action(obs_dict)
            Agent->>Runner: actions_dict, logprobs_dict
            
            Runner->>Agent: get_value(global_state)
            Agent->>Runner: v_n (value estimates)
            
            Runner->>Env: step(actions_dict)
            Env->>Runner: next_obs, rewards, terminated, truncated
            
            Runner->>Buffer: store_transition(t, obs_n, s, v_n, a_n, a_logprob_n, r_n, done_n)
            Note over Buffer: Store at buffer[episode_num, t, ...]
        end
        
        Runner->>Agent: get_value(final_state)
        Agent->>Runner: final_v_n
        Runner->>Buffer: store_last_value(t+1, final_v_n)
        Note over Buffer: episode_num += 1
    end
    
    Note over Buffer: When episode_num == batch_size
    Runner->>Agent: train(replay_buffer, total_steps)
```

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:194-270](), [MAPPO_Continous_Homogeneous/MAPPO_main.py:127-215]()

### Observation Padding for Heterogeneous Agents

In HAPPO (heterogeneous agents), observations have different dimensions. The buffer stores padded observations at maximum dimension:

```mermaid
graph TD
    subgraph "Observation Padding Process"
        ObsDict["obs_dict<br/>{agent_0: obs(dim=16), agent_1: obs(dim=20)}"]
        MaxDim["max_obs_dim = 20"]
        
        Pad0["Pad agent_0: [16 values, 4 zeros] → 20"]
        Pad1["Keep agent_1: [20 values] → 20"]
        
        PaddedArray["obs_n array<br/>shape: (N, max_obs_dim)"]
    end
    
    ObsDict --> MaxDim
    MaxDim --> Pad0
    MaxDim --> Pad1
    Pad0 --> PaddedArray
    Pad1 --> PaddedArray
    
    PaddedArray -->|"stored in buffer"| BufferStorage["buffer['obs_n'][episode_num, t]"]
```

The `_pad_obs_to_max_dim` method at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:121-137]() handles padding for storage, while actual training uses original dimensions via the `dim_info` dictionary.

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:121-137]()

### Buffer Conversion to Tensors

Before training, all buffer data is converted to PyTorch tensors:

```mermaid
graph LR
    subgraph "get_training_data Method"
        NPArrays["NumPy Arrays<br/>buffer dict"]
        Convert["torch.tensor(v, dtype=float32)"]
        TorchBatch["Batch Tensors<br/>all float32"]
    end
    
    NPArrays --> Convert
    Convert --> TorchBatch
    
    TorchBatch --> ObsBatch["obs_n: (B,T,N,obs_dim)"]
    TorchBatch --> StateBatch["s: (B,T,state_dim)"]
    TorchBatch --> ValueBatch["v_n: (B,T+1,N)"]
    TorchBatch --> ActionBatch["a_n: (B,T,N,act_dim)"]
```

The `get_training_data` method at [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:93-102]() converts all arrays to float32 tensors, even for continuous actions (unlike discrete versions which might use long integers for actions).

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:93-102]()

---

## Generalized Advantage Estimation (GAE)

GAE is a critical component of on-policy training that computes advantage values for policy updates.

### GAE Computation Flow

```mermaid
graph TD
    subgraph "Input Data"
        Rewards["r_n: (B, T, N)<br/>Rewards"]
        Values["v_n: (B, T+1, N)<br/>Value estimates"]
        Dones["done_n: (B, T, N)<br/>Done flags"]
    end
    
    subgraph "TD Error Computation"
        TDDelta["deltas = r + gamma*v[t+1]*(1-done) - v[t]<br/>shape: (B, T, N)"]
    end
    
    subgraph "GAE Accumulation (reversed time)"
        InitGAE["gae = 0"]
        LoopT["for t in reversed(range(T))"]
        UpdateGAE["gae = deltas[t] + gamma*lambda*gae"]
        InsertAdv["adv.insert(0, gae)<br/>Prepend to list"]
    end
    
    subgraph "Output"
        AdvTensor["adv: (B, T, N)<br/>Advantage estimates"]
        VTarget["v_target = adv + v_n[:, :-1]<br/>Value targets"]
    end
    
    Rewards --> TDDelta
    Values --> TDDelta
    Dones --> TDDelta
    
    TDDelta --> InitGAE
    InitGAE --> LoopT
    LoopT --> UpdateGAE
    UpdateGAE --> InsertAdv
    
    InsertAdv --> AdvTensor
    AdvTensor --> VTarget
```

The GAE computation occurs at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:320-331]() using the formulation:

```
δ_t = r_t + γ * V(s_{t+1}) * (1 - done_t) - V(s_t)
A_t = δ_t + γλ * A_{t+1}
```

Where:
- `gamma` (γ): discount factor (typically 0.99)
- `lamda` (λ): GAE parameter (typically 0.95)
- The reversed loop accumulates advantages from the end of the episode backward

### Advantage Normalization

After GAE computation, advantages are optionally normalized:

```mermaid
graph LR
    RawAdv["Raw Advantages<br/>adv: (B,T,N)"]
    
    CheckNorm{"use_adv_norm?"}
    
    ComputeStats["mean = adv.mean()<br/>std = adv.std()"]
    Normalize["adv = (adv - mean) / (std + 1e-5)"]
    
    NormAdv["Normalized Advantages"]
    
    RawAdv --> CheckNorm
    CheckNorm -->|Yes| ComputeStats
    ComputeStats --> Normalize
    Normalize --> NormAdv
    CheckNorm -->|No| NormAdv
```

Advantage normalization at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:330-331]() reduces variance in policy gradient estimates by centering advantages around zero with unit variance.

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-331]()

---

## Reward Normalization and Scaling

### Normalization vs Scaling

Two reward preprocessing techniques are available (mutually exclusive):

| Technique | Class | Purpose | Update Mechanism |
|-----------|-------|---------|------------------|
| Reward Normalization | `Normalization` | Standardize rewards to zero mean, unit variance | Running mean/std across episodes |
| Reward Scaling | `RewardScaling` | Scale by running standard deviation only | Discounted cumulative rewards |

### Running Mean and Standard Deviation

The `RunningMeanStd` class tracks statistics incrementally:

```mermaid
graph TD
    subgraph "RunningMeanStd State"
        N["n: count"]
        Mean["mean: running mean"]
        S["S: sum of squared deviations"]
        Std["std: sqrt(S/n)"]
    end
    
    subgraph "Update Process"
        NewX["new value x"]
        UpdateN["n += 1"]
        CheckFirst{"n == 1?"}
        
        FirstTime["mean = x<br/>std = x"]
        
        Incremental["old_mean = mean<br/>mean = old_mean + (x-old_mean)/n<br/>S = S + (x-old_mean)*(x-mean)<br/>std = sqrt(S/n)"]
    end
    
    NewX --> UpdateN
    UpdateN --> CheckFirst
    CheckFirst -->|Yes| FirstTime
    CheckFirst -->|No| Incremental
    
    FirstTime --> Mean
    Incremental --> Mean
    Mean --> Std
```

This implementation at [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:4-23]() uses Welford's online algorithm for numerically stable computation.

### Normalization Application

```mermaid
sequenceDiagram
    participant Runner
    participant Norm as Normalization
    participant RMS as RunningMeanStd
    
    Runner->>Norm: __call__(r_n, update=True)
    Norm->>RMS: update(r_n)
    RMS->>RMS: Compute new mean/std
    Norm->>Norm: normalized = (r_n - mean) / (std + 1e-8)
    Norm->>Runner: normalized rewards
```

The `Normalization` class at [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:25-35]() applies standardization with a small epsilon (1e-8) to prevent division by zero.

### Reward Scaling

Reward scaling uses discounted cumulative rewards:

```mermaid
graph TD
    subgraph "RewardScaling Process"
        Input["Current reward x"]
        CumulativeR["R = gamma * R + x<br/>Discounted cumulative"]
        UpdateStats["RunningMeanStd.update(R)"]
        Scale["scaled = x / (std + 1e-8)"]
        Output["Scaled reward"]
    end
    
    Input --> CumulativeR
    CumulativeR --> UpdateStats
    UpdateStats --> Scale
    Scale --> Output
    
    Reset["Episode done:<br/>reset() sets R=0"]
    Reset -.->|"next episode"| CumulativeR
```

The `RewardScaling` class at [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:38-52]() maintains `self.R` which accumulates discounted rewards within an episode. The `reset` method at [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:51-52]() zeros this accumulator at episode boundaries.

**Usage pattern:**
```python
if args.use_reward_norm:
    reward_norm = Normalization(shape=args.N)
    r_n = reward_norm(r_n)  # Apply during training
elif args.use_reward_scaling:
    reward_scaling = RewardScaling(shape=args.N, gamma=args.gamma)
    reward_scaling.reset()  # Call at episode start
    r_n = reward_scaling(r_n)  # Apply at each step
```

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:1-52](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:114-119]()

---

## Training Loop Procedures

### MADDPG/MATD3 Training Loop

Off-policy algorithms train on a fixed interval after an initial random exploration phase:

**`RUNNER.train()` — `MATD3_Continous/agents/MATD3_runner.py`**

```mermaid
graph TD
    subgraph "Episode_Execution"
        InitEp["env.reset()"]
        SelectAction["agent.select_action(obs, explore=True)"]
        EnvStep["env.step(action)"]
        StoreExp["agent.add(obs, action, reward, next_obs, done)"]
    end

    subgraph "Training_Trigger"
        CheckRandom{"step >= random_steps?"}
        CheckInterval{"step % learn_interval == 0?"}
        LearnStep["agent.learn(batch_size, gamma)"]
    end

    InitEp --> SelectAction
    SelectAction --> EnvStep
    EnvStep --> StoreExp
    StoreExp --> CheckRandom
    CheckRandom -->|"Yes"| CheckInterval
    CheckRandom -->|"No (explore)"| SelectAction
    CheckInterval -->|"Yes"| LearnStep
    CheckInterval -->|"No"| SelectAction
    LearnStep --> SelectAction
```

The `agent.learn` call at [MATD3_Continous/agents/MATD3_runner.py:63]() triggers the full update cycle. The `random_steps` parameter (default 200) and `learn_interval` (default 10) are configured in `main_parameters()` at [MATD3_Continous/main/main_parameters.py:45-43]().

The `learn` method in `MATD3` iterates through agents and performs:

1. **Sample batch**: Random indices shared across all agent buffers
2. **Critic update**: MSE loss between `Q(s,a)` and the TD target using the minimum of twin Q-networks
3. **Actor update**: Delayed — only executed every `policy_freq` steps; maximizes `Q1(s, π(s))`
4. **Target update**: Soft update (polyak averaging) using `tau`

Sources: [MATD3_Continous/agents/MATD3_runner.py:32-88](), [MATD3_Continous/agents/MATD3_agent.py:11-43]()

### Critic Update (MATD3)

MATD3 uses twin Q-networks (`Q1`, `Q2`) and takes the minimum for the TD target, preventing overestimation.

**`MLPNetworkCritic_td3` — `MATD3_Continous/agents/NN_critic_td3.py`**

```mermaid
graph TD
    subgraph "TD3_Critic_Loss_Computation"
        SampleBatch["sample(batch_size): shared indices across agents"]
        ConcatSA["sa = cat([all_obs, all_actions], dim=1)"]
        CurrentQ["Q1, Q2 = critic(sa)  (both Q-heads)"]
        TargetNextSA["next_sa = cat([next_obs, next_act_with_noise])"]
        TargetQ["Q1_t, Q2_t = critic_target(next_sa)"]
        MinQ["next_q = min(Q1_t, Q2_t)"]
        TDTarget["target = reward + gamma * next_q * (1-done)"]
        Loss["loss = MSE(Q1, target) + MSE(Q2, target)"]
        ClipUpdate["clip_grad_norm_(critic.parameters(), 0.5)"]
        OptimizerStep["critic_optimizer.step()"]
    end

    SampleBatch --> ConcatSA
    ConcatSA --> CurrentQ
    ConcatSA --> TargetNextSA
    TargetNextSA --> TargetQ
    TargetQ --> MinQ
    MinQ --> TDTarget
    CurrentQ --> Loss
    TDTarget --> Loss
    Loss --> ClipUpdate
    ClipUpdate --> OptimizerStep
```

The twin critic heads (`net1`, `net2`) are defined at [MATD3_Continous/agents/NN_critic_td3.py:15-29](). Both Q values are returned by `forward` at [MATD3_Continous/agents/NN_critic_td3.py:38-42](). Gradient clipping to `0.5` is applied via `TD3.update_critic` at [MATD3_Continous/agents/TD3_agent.py:74-84]().

Sources: [MATD3_Continous/agents/NN_critic_td3.py:9-46](), [MATD3_Continous/agents/TD3_agent.py:44-62]()

### Actor Update (MATD3)

The actor update is delayed: it only executes every `policy_freq` steps (default 3), using only the first Q-head (`Q1`) to decouple the actor from critic noise.

**`MATD3.learn()` actor update path — `MATD3_Continous/agents/MATD3_agent.py`**

```mermaid
graph TD
    subgraph "TD3_Actor_Loss_Delayed_Update"
        CheckFreq{"total_it % policy_freq == 0?"}
        GetObs["obs[agent_id] from batch"]
        GetAction["actor(obs[agent_id]) -> action (tanh output)"]
        ReplaceAct["Replace act[agent_id] with new action in act_dict"]
        ComputeQ1["Q1 = critic.Q1(cat([all_obs, all_actions]))"]
        ActorLoss["loss = -Q1.mean()"]
        ClipUpdate["clip_grad_norm_(actor.parameters(), 0.5)"]
        OptimizerStep["actor_optimizer.step()"]
        SoftUpdate["soft update: actor_target, critic_target using tau"]
    end

    CheckFreq -->|"Yes"| GetObs
    CheckFreq -->|"No (skip)"| SkipActor["Skip actor+target update"]
    GetObs --> GetAction
    GetAction --> ReplaceAct
    ReplaceAct --> ComputeQ1
    ComputeQ1 --> ActorLoss
    ActorLoss --> ClipUpdate
    ClipUpdate --> OptimizerStep
    OptimizerStep --> SoftUpdate
```

The actor network outputs are passed through `tanh` at [MATD3_Continous/agents/NN_actor_td3.py:47](). The `Q1`-only evaluation uses `MLPNetworkCritic_td3.Q1` at [MATD3_Continous/agents/NN_critic_td3.py:44-46](). The `policy_freq`, `policy_noise`, and `noise_clip` parameters are set in the `MATD3` constructor at [MATD3_Continous/agents/MATD3_agent.py:32-34]().

Sources: [MATD3_Continous/agents/MATD3_agent.py:29-43](), [MATD3_Continous/agents/NN_actor_td3.py:37-48](), [MATD3_Continous/agents/NN_critic_td3.py:44-46]()

### Soft Target Network Update

Target networks are updated using Polyak averaging after each actor update step:

```
θ_target ← τ · θ + (1 − τ) · θ_target
```

```mermaid
graph LR
    Online["Online Network theta"]
    Target["Target Network theta_target"]
    Tau["tau (default 0.01, set in main_parameters)"]
    Update["theta_target = tau*theta + (1-tau)*theta_target"]
    Online --> Update
    Target --> Update
    Tau --> Update
    Update --> Target
```

The soft update is applied to both `actor_target` and `critic_target` (both created via `deepcopy` at [MATD3_Continous/agents/TD3_agent.py:21-22]()). It executes only when `total_it % policy_freq == 0`, tied to the delayed actor update. The `tau` default (0.01) is defined at [MATD3_Continous/main/main_parameters.py:47]().

Sources: [MATD3_Continous/agents/TD3_agent.py:13-28](), [MATD3_Continous/main/main_parameters.py:47]()

---

### HAPPO/MAPPO Training Loop

On-policy algorithms collect full batches before training:

```mermaid
graph TD
    subgraph "Data Collection Phase"
        ResetBuffer["replay_buffer.reset_buffer()"]
        CollectEpisodes["Collect batch_size episodes"]
        StoreTransitions["Store transitions at each timestep"]
        StoreLastValue["Store bootstrap value V(s_T)"]
    end
    
    subgraph "Training Phase"
        CheckFull{"episode_num<br/>== batch_size?"}
        ComputeGAE["Compute GAE advantages"]
        
        MultiEpoch["For k in K_epochs"]
        MiniBatch["For mini_batch in batch"]
        
        ActorUpdate["Update actor (PPO clip)"]
        CriticUpdate["Update critic (value loss)"]
        
        LRDecay["Learning rate decay"]
        ClearBuffer["replay_buffer.reset_buffer()"]
    end
    
    ResetBuffer --> CollectEpisodes
    CollectEpisodes --> StoreTransitions
    StoreTransitions --> StoreLastValue
    StoreLastValue --> CheckFull
    
    CheckFull -->|Yes| ComputeGAE
    ComputeGAE --> MultiEpoch
    MultiEpoch --> MiniBatch
    MiniBatch --> ActorUpdate
    ActorUpdate --> CriticUpdate
    CriticUpdate -->|"next mini_batch"| MiniBatch
    MiniBatch -->|"next epoch"| MultiEpoch
    MultiEpoch --> LRDecay
    LRDecay --> ClearBuffer
    
    CheckFull -->|No| CollectEpisodes
```

The training flow at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-436]() shows the batch collection and multi-epoch training pattern.

### PPO Actor Update (MAPPO)

```mermaid
graph TD
    subgraph "PPO Clipped Objective"
        OldLogProb["old_log_prob<br/>(frozen, from buffer)"]
        NewLogProb["new_log_prob<br/>(current policy)"]
        Ratio["ratio = exp(new - old)"]
        
        Adv["advantage<br/>(from GAE)"]
        
        Surr1["surr1 = ratio * advantage"]
        Surr2["surr2 = clip(ratio, 1-ε, 1+ε) * advantage"]
        
        ClipLoss["loss = -min(surr1, surr2).mean()"]
        
        Entropy["entropy = dist.entropy().mean()"]
        TotalLoss["total = clip_loss - entropy_coef*entropy"]
    end
    
    OldLogProb --> Ratio
    NewLogProb --> Ratio
    Ratio --> Surr1
    Ratio --> Surr2
    
    Adv --> Surr1
    Adv --> Surr2
    
    Surr1 --> ClipLoss
    Surr2 --> ClipLoss
    
    ClipLoss --> TotalLoss
    Entropy --> TotalLoss
```

The PPO objective at [MAPPO_Continous_Homogeneous/MAPPO.py:245-276]() uses the clipped surrogate objective to prevent large policy updates. The `epsilon` parameter (typically 0.2) constrains the policy ratio.

### Value Function Update

```mermaid
graph LR
    State["Critic Input<br/>(global state)"]
    Critic["Critic Network"]
    VPred["v_pred<br/>Predicted value"]
    
    VTarget["v_target<br/>(from GAE + old values)"]
    
    CheckClip{"use_value_clip?"}
    
    NoClip["loss = (v_pred - v_target)^2"]
    
    Clip["v_clipped = v_old + clip(v_pred-v_old, -ε, ε)<br/>loss = max((v_pred-v_target)^2,<br/>       (v_clipped-v_target)^2)"]
    
    FinalLoss["critic_loss.mean()"]
    
    State --> Critic
    Critic --> VPred
    
    VPred --> CheckClip
    VTarget --> CheckClip
    
    CheckClip -->|No| NoClip
    CheckClip -->|Yes| Clip
    
    NoClip --> FinalLoss
    Clip --> FinalLoss
```

The value loss at [MAPPO_Continous_Homogeneous/MAPPO.py:277-304]() optionally uses value clipping similar to PPO's policy clipping to prevent large value function updates.

**Sources:** [MAPPO_Continous_Homogeneous/MAPPO.py:227-308]()

---

## HAPPO-Specific Training: Sequential Agent Updates

HAPPO extends MAPPO with a protection factor mechanism for heterogeneous agents:

```mermaid
graph TD
    subgraph "HAPPO Training Procedure"
        ShuffleAgents["Shuffle agent update order<br/>shuffled_agents = random.permutation()"]
        InitFactor["factor = ones(B, T, 1)<br/>Protection factor"]
        
        LoopAgents["For agent_id in shuffled_agents"]
        
        ExtractObs["Extract agent's observations<br/>(actual dimension, not padded)"]
        ComputeOldProb["old_log_prob = policy_old(obs)"]
        
        MultiUpdate["For k in K_epochs"]
        ComputeNewProb["new_log_prob = policy(obs)"]
        ComputeRatio["ratio = exp(new - old)"]
        
        ApplyFactor["surr1 = ratio * adv * factor<br/>surr2 = clip(ratio) * adv * factor"]
        UpdateActor["Minimize -min(surr1, surr2)"]
        UpdateCritic["Minimize critic loss"]
        
        UpdateFactor["factor *= exp(new_log_prob - old_log_prob)"]
    end
    
    ShuffleAgents --> InitFactor
    InitFactor --> LoopAgents
    LoopAgents --> ExtractObs
    ExtractObs --> ComputeOldProb
    ComputeOldProb --> MultiUpdate
    MultiUpdate --> ComputeNewProb
    ComputeNewProb --> ComputeRatio
    ComputeRatio --> ApplyFactor
    ApplyFactor --> UpdateActor
    UpdateActor --> UpdateCritic
    UpdateCritic --> UpdateFactor
    UpdateFactor -->|"next agent"| LoopAgents
```

Key differences from MAPPO:

1. **Random update order**: Agents are shuffled at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:334]()
2. **Protection factor**: Accumulated multiplicatively across agents at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:432]()
3. **Heterogeneous dimensions**: Extract actual observation dimensions from `dim_info` at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:348-352]()

The protection factor prevents later-updated agents from exploiting changes in earlier-updated agents' policies, maintaining policy monotonicity.

**Sources:** [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-436]()

---

## Gradient Clipping and Optimization

### Gradient Clipping

All algorithms apply gradient norm clipping to prevent exploding gradients:

| Algorithm | Clip Value | Location |
|-----------|------------|----------|
| MADDPG/MATD3 | 0.5 | [MADDPG_Continous/agents/maddpg/DDPG_agent.py:49]() |
| HAPPO | 0.5 | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:153]() |
| MAPPO | Not specified in code | Default PyTorch behavior |

### Optimizer Configuration

**Optimizer selection — `HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py`**

```mermaid
graph TD
    subgraph "MATD3_Optimizers"
        ActorOpt["Adam(actor.parameters(), lr=actor_lr)"]
        CriticOpt["Adam(critic.parameters(), lr=critic_lr)"]
    end

    subgraph "HAPPO_MAPPO_Optimizers"
        CheckEps{"set_adam_eps?"}
        StandardOpt["Adam(params, lr=lr)  default eps=1e-8"]
        EpsOpt["Adam(params, lr=lr, eps=1e-5)  improved stability"]
        CheckEps -->|"No"| StandardOpt
        CheckEps -->|"Yes"| EpsOpt
    end

    subgraph "Learning_Rate_Decay_HAPPO_MAPPO"
        CheckDecay{"use_lr_decay?"}
        ComputeLR["lr_now = lr * (1 - total_steps / max_train_steps)"]
        UpdateGroups["Update optimizer param_groups lr"]
        CheckDecay -->|"Yes"| ComputeLR
        ComputeLR --> UpdateGroups
    end
```

The `set_adam_eps` trick at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:143-148]() uses `eps=1e-5` for improved numerical stability with small gradients. Learning rate decay at [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:438-444]() linearly reduces the learning rate toward zero over training.

MATD3 uses separate `actor_lr` and `critic_lr` (defaults: 1e-5 and 1e-4 respectively), configured at [MATD3_Continous/main/main_parameters.py:50-51](), and instantiated in `TD3.__init__` at [MATD3_Continous/agents/TD3_agent.py:18-19]().

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:143-148](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:438-444](), [MATD3_Continous/agents/TD3_agent.py:14-22]()

---

## Training Data Flow Summary

### Off-Policy (MADDPG/MATD3)

```mermaid
graph LR
    Env["Environment"] -->|"transition"| AgentBuffer["Agent Buffers<br/>(per-agent circular)"]
    AgentBuffer -->|"random sample"| Batch["Mini-batch<br/>(same indices)"]
    Batch --> CriticUpdate["Critic Update<br/>(TD loss)"]
    Batch --> ActorUpdate["Actor Update<br/>(policy gradient)"]
    CriticUpdate --> TargetUpdate["Soft Target Update<br/>(τ=0.01)"]
    ActorUpdate --> TargetUpdate
```

### On-Policy (HAPPO/MAPPO)

```mermaid
graph LR
    Env["Environment"] -->|"full episodes"| EpisodeBuffer["Episode Buffer<br/>(batch of episodes)"]
    EpisodeBuffer --> GAE["GAE Computation<br/>(advantages)"]
    GAE --> MultiEpoch["Multi-epoch Training<br/>(K epochs)"]
    MultiEpoch --> MiniBatch["Mini-batch Sampling<br/>(sequential/random)"]
    MiniBatch --> PPOUpdate["PPO Update<br/>(clipped objective)"]
    PPOUpdate -->|"next epoch or<br/>clear buffer"| EpisodeBuffer
```

**Sources:** Multiple files as cited throughout this page

---

# Page: Model Persistence and Checkpoints

# Model Persistence and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MADDPG_Continous/.gitignore](MADDPG_Continous/.gitignore)
- [MATD3_Continous/.gitignore](MATD3_Continous/.gitignore)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_actor_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_critic_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_critic_td3.pth)
- [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_target_actor_td3.pth](MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_2_target_actor_td3.pth)

</details>



This document covers the model persistence mechanisms and checkpoint management across the multi-agent reinforcement learning implementations. It details how trained neural networks are saved, loaded, and organized within the repository's file system structure.

For information about the neural network architectures themselves, see [Neural Network Architectures](#5.1). For training procedures that generate these checkpoints, see [Experience Replay and Training Procedures](#5.2).

## Checkpoint Directory Structure

The repository organizes model checkpoints in a hierarchical structure with timestamped directories to maintain training session history and enable model versioning.

**Directory Hierarchy by Algorithm**

```mermaid
graph TD
    A["MATD3_Continous/main/models/"] --> B["matd3_models/"]
    B --> C["timestamp_dir/"]
    C --> D["adversary_0_actor_td3.pth"]
    C --> E["adversary_0_critic_td3.pth"]
    C --> F["adversary_0_target_actor_td3.pth"]
    C --> G["adversary_0_target_critic_td3.pth"]
    
    H["MADDPG_Continous/models/"] --> I["maddpg_models/"]
    I --> J["timestamp_dir/"]
    J --> K["timestamp_agent_0_actor.pth"]
    J --> L["timestamp_agent_0_critic.pth"]
    
    M["HAPPO-MAPPO/models/"] --> N["timestamp_dir/"]
    N --> O["HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_410k.pth"]
    
    P["MAPPO/models/"] --> Q["timestamp_dir/"]
    Q --> R["MAPPO_actor_env_simple_spread_v3_number_2_seed_23_step_95k.pth"]
```

**Timestamped Training Sessions**

Each training session creates a timestamped directory following the format `YYYY-MM-DD_HH-MM`. This structure enables:
- **Session Isolation**: Multiple training runs don't overwrite each other
- **Model History**: Previous training sessions remain accessible
- **Reproducibility**: Specific model versions can be identified and restored

**Timestamp Generation in Code**:

| Algorithm | Timestamp Creation | File Path |
|-----------|-------------------|-----------|
| MATD3 | Generated in runner/agent classes | [MATD3_Continous/agents/MATD3_agent.py]() |
| MADDPG | Generated during save in `MADDPG_agent` | [MADDPG_Continous/agents/maddpg/MADDPG_agent.py]() |
| HAPPO | Generated in `Runner_MAPPO_MPE` constructor | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py]() |

The timestamp format is `datetime.now().strftime('%Y-%m-%d_%H-%M')` or `time.strftime('%Y-%m-%d_%H-%M', time.localtime())`.

Sources: [MADDPG_Continous/README.md:206-212](), [MATD3_Continous/readme.md:213-221](), [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:246-248]()

## Model Naming Convention

The checkpoint naming follows a systematic pattern that encodes agent identity, network type, and algorithm variant. Different algorithms use different naming schemes.

**MATD3 Naming Pattern**

| Component | Pattern | Example |
|-----------|---------|---------|
| **Agent ID** | `adversary_{id}` or `agent_{id}` | `adversary_0`, `adversary_1` |
| **Network Type** | `actor`, `critic`, `target_actor`, `target_critic` | `actor_td3`, `target_critic_td3` |
| **Algorithm** | `td3` | `td3` |
| **Extension** | `.pth` | `.pth` |

**Complete Format**: `{agent_id}_{network_type}_{algorithm}.pth`

Examples:
- `adversary_0_actor_td3.pth` - Main actor network for adversary agent 0
- `adversary_1_target_critic_td3.pth` - Target critic network for adversary agent 1

**MADDPG Naming Pattern**

Format: `{timestamp}_{agent_id}_actor.pth` and `{timestamp}_{agent_id}_critic.pth`

Examples from [MADDPG_Continous/README.md:206-212]():
- `{timestamp}_agent_0_actor.pth` - Actor network for agent 0
- `{timestamp}_agent_0_critic.pth` - Critic network for agent 0

**HAPPO/MAPPO Naming Pattern**

Format: `{algorithm}_actor_env_{env_name}_number_{num}_seed_{seed}_step_{steps}k.pth`

Examples:
- `HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_410k.pth`
- `MAPPO_actor_env_simple_spread_v3_number_2_seed_23_step_95k.pth`

Sources: [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth:1](), [MADDPG_Continous/README.md:206-212](), [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:128-132]()

## Network Types and Agent Architecture

Each agent in the MATD3 implementation maintains four distinct neural networks, following the Twin Delayed DDPG architecture pattern:

```mermaid
graph TB
    subgraph Agent0["adversary_0"]
        A0_actor["actor_td3.pth<br/>Policy Network"]
        A0_critic["critic_td3.pth<br/>Value Network 1&2"]
        A0_target_actor["target_actor_td3.pth<br/>Target Policy"]
        A0_target_critic["target_critic_td3.pth<br/>Target Value 1&2"]
    end
    
    subgraph Agent1["adversary_1"]
        A1_actor["actor_td3.pth<br/>Policy Network"]
        A1_critic["critic_td3.pth<br/>Value Network 1&2"]
        A1_target_actor["target_actor_td3.pth<br/>Target Policy"]
        A1_target_critic["target_critic_td3.pth<br/>Target Value 1&2"]
    end
    
    subgraph Agent2["adversary_2"]
        A2_target_actor["target_actor_td3.pth<br/>Target Policy"]
    end
    
    A0_actor -.->|"Soft Update"| A0_target_actor
    A0_critic -.->|"Soft Update"| A0_target_critic
    A1_actor -.->|"Soft Update"| A1_target_actor
    A1_critic -.->|"Soft Update"| A1_target_critic
```

**Network Responsibilities**:

- **Actor Networks**: Generate continuous actions based on current state observations
- **Critic Networks**: Estimate Q-values for state-action pairs (TD3 uses twin critics)
- **Target Networks**: Provide stable learning targets with delayed updates

Sources: [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth:1](), [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_critic_td3.pth:1]()

## PyTorch Checkpoint Format

All model checkpoints use PyTorch's native serialization format with `OrderedDict` containers for network parameters. The format varies between standard actor/critic networks and HAPPO's heterogeneous format.

**Standard Network Checkpoint Structure**

```mermaid
graph TD
    A["checkpoint.pth"] --> B["OrderedDict"]
    B --> C["Network Parameters"]
    B --> D["Metadata"]
    
    C --> E["net.0.weight<br/>Layer 1 Weights"]
    C --> F["net.0.bias<br/>Layer 1 Biases"]
    C --> G["net.2.weight<br/>Layer 2 Weights"]
    C --> H["net.2.bias<br/>Layer 2 Biases"]
    C --> I["net.4.weight<br/>Output Layer"]
    C --> J["net.4.bias<br/>Output Biases"]
    
    D --> K["_metadata<br/>Structure Info"]
    D --> L["version<br/>Format Version"]
```

**Parameter Organization**:
- **Layer Weights**: Stored as `net.{layer_idx}.weight` tensors
- **Layer Biases**: Stored as `net.{layer_idx}.bias` tensors  
- **Network Structure**: Encoded in `_metadata` dictionary with module hierarchy
- **Version Control**: PyTorch format version for compatibility

**Layer Indexing Pattern**:
```
net.0.weight  # First layer weights (Linear)
net.0.bias    # First layer biases
net.1         # ReLU activation (no parameters)
net.2.weight  # Second layer weights (Linear)
net.2.bias    # Second layer biases
net.3         # ReLU activation (no parameters)
net.4.weight  # Output layer weights (Linear)
net.4.bias    # Output layer biases
```

The indexing skips activation layers (ReLU) which have no learnable parameters, resulting in non-consecutive weight/bias indices.

**Metadata Structure Example**:
```python
'_metadata': {
    '': {'version': 1},
    'net': {'version': 1},
    'net.0': {'version': 1},  # First Linear layer
    'net.1': {'version': 1},  # ReLU
    'net.2': {'version': 1},  # Second Linear layer
    ...
}
```

Sources: [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth:2-45](), [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_critic_td3.pth:2-45]()

## Multi-Agent Checkpoint Coordination

The checkpoint system handles the complexity of multiple agents, each with multiple networks, requiring coordinated saving and loading:

```mermaid
graph LR
    subgraph Training["Training Loop"]
        A["Episode Complete"] --> B["Checkpoint Trigger"]
    end
    
    subgraph Save["Save Process"]
        B --> C["Create Timestamp Dir"]
        C --> D["Save Agent 0 Networks"]
        C --> E["Save Agent 1 Networks"]
        C --> F["Save Agent N Networks"]
    end
    
    subgraph Load["Load Process"]
        G["Load Checkpoint"] --> H["Restore Agent 0"]
        G --> I["Restore Agent 1"] 
        G --> J["Restore Agent N"]
    end
    
    D --> D1["actor_td3.pth"]
    D --> D2["critic_td3.pth"]
    D --> D3["target_actor_td3.pth"]
    D --> D4["target_critic_td3.pth"]
```

**Checkpoint Coordination Requirements**:

1. **Atomic Saves**: All agent networks saved together to maintain consistency
2. **Synchronized Loading**: All agents restored from the same training timestamp
3. **Target Network Alignment**: Target networks maintain proper relationships with main networks
4. **Training State**: Episode numbers and learning progress preserved across sessions

Sources: [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_critic_td3.pth:1](), [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_target_critic_td3.pth:1]()

## Heterogeneous Agent Checkpoint Format (HAPPO)

HAPPO implements a unique **structured single-file checkpoint format** that packages all heterogeneous agents' actor networks into one `.pth` file. This differs fundamentally from MATD3's per-agent file approach.

**Structured Checkpoint Format**

```mermaid
graph TD
    A["HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_410k.pth"] --> B["Top-Level Dictionary"]
    
    B --> C["'format': 'hetero_per_agent_actor_v2'"]
    B --> D["'agents': ['adversary_0', 'adversary_1', 'adversary_2', 'agent_0']"]
    B --> E["'actor_state_dict_by_agent'"]
    
    E --> F["'adversary_0': OrderedDict"]
    E --> G["'adversary_1': OrderedDict"]
    E --> H["'adversary_2': OrderedDict"]
    E --> I["'agent_0': OrderedDict"]
    
    F --> F1["12-dim obs → Actor parameters"]
    G --> G1["12-dim obs → Actor parameters"]
    H --> H1["12-dim obs → Actor parameters"]
    I --> I1["10-dim obs → Actor parameters"]
```

**File Naming Convention**: 
```
HAPPO_actor_env_{env_name}_number_{number}_seed_{seed}_step_{steps}k.pth
```

Example: `HAPPO_actor_env_simple_tag_v3_number_1_seed_23_step_410k.pth`

**Checkpoint Content Structure**:

```python
{
    'format': 'hetero_per_agent_actor_v2',
    'agents': ['adversary_0', 'adversary_1', 'adversary_2', 'agent_0'],
    'actor_state_dict_by_agent': {
        'adversary_0': {<complete Actor_0 state_dict>},
        'adversary_1': {<complete Actor_1 state_dict>},
        'adversary_2': {<complete Actor_2 state_dict>},
        'agent_0': {<complete Actor_3 state_dict>}
    }
}
```

**Advantages of Single-File Format**:

| Benefit | Description |
|---------|-------------|
| **Atomicity** | All agents saved/loaded together, ensuring version consistency |
| **Simplicity** | Single file represents complete multi-agent policy |
| **No Missing Files** | Cannot accidentally lose individual agent checkpoints |
| **Deployment-Friendly** | One file contains entire coordinated policy set |

The save logic in `HAPPO_MPE.save_model()` collects all agent actors and packages them atomically:

```
for agent_id in self.agents:
    actor_state_dict_by_agent[agent_id] = self.agents[agent_id].actor.state_dict()
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:399-445](), [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:99-123]()

## Model Loading in Evaluation Scripts

Each algorithm implements model loading in its evaluation script with algorithm-specific patterns.

**HAPPO Checkpoint Loading with Format Detection**

The `HAPPO_Evaluator.load_hetero_model()` method in [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:115-184]() implements intelligent format detection:

```mermaid
graph TD
    A["HAPPO_Evaluator.load_hetero_model"] --> B["Construct model path"]
    B --> C["torch.load actor_path"]
    
    C --> D["Check: 'actor_state_dict_by_agent' in data"]
    
    D -->|"Present"| E["Heterogeneous Format"]
    D -->|"Absent"| F["Legacy Shared Format"]
    
    E --> G["agent_n._build_hetero_if_needed"]
    G --> H["Loop: data['actor_state_dict_by_agent'].items"]
    H --> I["Check: agent_id in self.agent_n.agents"]
    I -->|"Match"| J["agents[agent_id].actor.load_state_dict"]
    I -->|"No Match"| K["Skip agent with warning"]
    
    F --> L["agent_n._build_hetero_if_needed"]
    L --> M["Loop: all agent_ids"]
    M --> N["agents[agent_id].actor.load_state_dict(data)"]
    
    J --> O["Model loaded successfully"]
    K --> O
    N --> O
```

**MADDPG Model Loading**

The `MADDPG.load_model()` method in [MADDPG_Continous/agents/maddpg/MADDPG_agent.py]() loads per-agent checkpoints:

```mermaid
graph TD
    A["MADDPG.load_model"] --> B["Check: model_timestamp provided"]
    B -->|"Yes"| C["Use specified timestamp"]
    B -->|"No"| D["Find latest timestamp in chkpt_dir"]
    
    C --> E["Loop: self.agents dict"]
    D --> E
    
    E --> F["For each agent_id"]
    F --> G["actor_path = timestamp_agent_id_actor.pth"]
    F --> H["critic_path = timestamp_agent_id_critic.pth"]
    
    G --> I["agents[agent_id].load_actor"]
    H --> J["agents[agent_id].load_critic"]
    
    I --> K["Print: Loaded agent_id actor"]
    J --> L["Print: Loaded agent_id critic"]
```

**MAPPO Model Loading**

The `MAPPO_MPE.load_model()` method in [MAPPO_Continous_Homogeneous/MAPPO.py]() loads shared homogeneous models:

```mermaid
graph TD
    A["MAPPO_MPE.load_model"] --> B["Construct actor_path"]
    B --> C["Check: os.path.exists(actor_path)"]
    
    C -->|"Exists"| D["Load actor checkpoint"]
    C -->|"Not Found"| E["Raise FileNotFoundError"]
    
    D --> F["self.actor.load_state_dict"]
    F --> G["Print: Model loaded successfully"]
```

**Evaluation Script Parameters**

All evaluation scripts use argparse to specify checkpoint loading:

| Parameter | Used By | Purpose |
|-----------|---------|---------|
| `--timestamp` | HAPPO, MAPPO | Specify timestamp directory |
| `--model_step` | HAPPO, MAPPO | Specify training step (e.g., 410k) |
| `load_timestamp` | MADDPG | Hardcoded or variable timestamp |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_evaluate.py:115-184](), [MADDPG_Continous/main_evaluate.py:46-47](), [MAPPO_Continous_Homogeneous/MAPPO_evaluate.py:84-88]()

## Algorithm-Specific Checkpoint Patterns

Different multi-agent algorithms in the repository follow distinct checkpoint organization patterns based on their architectural requirements:

| Algorithm | Checkpoint Pattern | Storage Approach | Network Types |
|-----------|-------------------|------------------|---------------|
| **MATD3** | `{agent}_{network}_td3.pth` | Per-agent files | actor, critic, target_actor, target_critic |
| **MADDPG** | `{agent}_{network}_ddpg.pth` | Per-agent files | actor, critic, target_actor, target_critic |
| **MAPPO** | `{agent}_{network}_ppo.pth` | Per-agent files | actor, critic |
| **HAPPO** | `HAPPO_actor_env_{env}...pth` | Single structured file | All agents' actors in one file |

**Key Architectural Differences**:
- **TD3/MADDPG**: Require separate target networks for stability → 4 files per agent
- **PPO Variants**: Use simpler actor-critic without targets → 2 files per agent
- **HAPPO Heterogeneous**: Packages all heterogeneous agents in single file → 1 file total
- **Observation Dimensions**: HAPPO supports different obs dims per agent (e.g., 12-dim vs 10-dim)

Sources: [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_actor_td3.pth:1](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:399-445](), [HAPPO-MAPPO_Continous_Heterogeneous/Readme.md:28-59]()

## Checkpoint Management and Artifact Control

The repository uses `.gitignore` configurations to manage checkpoint artifacts and prevent repository bloat while preserving essential model files:

**Artifact Management Strategy**:
- **Training Checkpoints**: Excluded from version control (`*.pth`, `**/models/`)
- **Final Models**: Optionally preserved for specific releases
- **Directory Structure**: `.gitkeep` files maintain empty directories
- **Algorithm Separation**: Each algorithm manages its own checkpoint namespace

This approach enables local model development while keeping the repository clean and focused on source code rather than large binary checkpoint files.

Sources: [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_0_target_actor_td3.pth:1](), [MATD3_Continous/models/matd3_models/2025-09-21_19-46/adversary_1_actor_td3.pth:1]()

---

# Page: Project Organization and Development

# Project Organization and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CHANGELOG.md](.github/CHANGELOG.md)
- [.github/workflows/pack-folders.yml](.github/workflows/pack-folders.yml)
- [.gitignore](.gitignore)
- [MADDPG_Continous/.gitignore](MADDPG_Continous/.gitignore)
- [MATD3_Continous/.gitignore](MATD3_Continous/.gitignore)

</details>



This document describes the organizational structure of the Multi-agent-RL repository, its development infrastructure, and distribution mechanisms. It covers repository layout, module independence, automated release processes, and version control strategies. For algorithm-specific implementations, see sections [2](#2) (MARL Algorithms) and [4](#4) (Foundational RL). For environment setup, see [1.2](#1.2).

## Repository Architecture

The Multi-agent-RL repository follows a **flat module structure** where each top-level directory represents an independently usable package. This design supports both monolithic development (cloning the full repository) and modular deployment (downloading individual algorithm packages).

### Directory Structure

```mermaid
graph TB
    subgraph Repository["Multi-agent-RL Repository Root"]
        README["README.md<br/>README_en.md"]
        IMG["img.png<br/>Shared Assets"]
        GH[".github/<br/>CI/CD Infrastructure"]
        ROOT_GIT[".gitignore<br/>Root Level"]
        
        subgraph Production["Production MARL Modules"]
            MADDPG["MADDPG_Continous/<br/>├── main_parameters.py<br/>├── main_train.py<br/>├── main_evaluate.py<br/>├── MADDPG_agent.py<br/>├── models/<br/>└── .gitignore"]
            
            MATD3["MATD3_Continous/<br/>├── main/<br/>│   ├── main_parameters.py<br/>│   ├── main_train.py<br/>│   └── main_evaluate.py<br/>├── models/<br/>│   └── matd3_models/<br/>└── .gitignore"]
            
            HAPPO["HAPPO-MAPPO_Continous_Heterogeneous/<br/>├── HAPPO_main.py<br/>├── HAPPO_evaluate.py<br/>├── algorithm/<br/>│   └── HAPPO_MPE.py<br/>├── models/<br/>└── .gitignore"]
            
            MAPPO["MAPPO_Continous_Homogeneous/<br/>├── MAPPO_main.py<br/>├── MAPPO_evaluate.py<br/>├── algorithm/<br/>│   └── MAPPO_MPE.py<br/>└── .gitignore"]
        end
        
        subgraph Educational["Educational Modules"]
            RL_LEARN["RL_Learning-main/<br/>├── Chapter4/<br/>├── Chapter5/<br/>├── Chapter6/<br/>├── Chapter7/<br/>├── Chapter8/<br/>├── Chapter9/<br/>└── Chapter10/"]
            
            HANDS_ON["动手学强化学习/<br/>(hands_on_RL in releases)<br/>└── Jupyter Notebooks"]
        end
        
        README --> MADDPG
        README --> MATD3
        README --> HAPPO
        README --> MAPPO
        README --> RL_LEARN
        README --> HANDS_ON
        
        GH -.->|"Packages"| MADDPG
        GH -.->|"Packages"| MATD3
        GH -.->|"Packages"| HAPPO
        GH -.->|"Packages"| MAPPO
        GH -.->|"Packages"| RL_LEARN
        GH -.->|"Packages"| HANDS_ON
    end
```

**Sources:** [.github/workflows/pack-folders.yml:143-150](), [MADDPG_Continous/.gitignore](), [MATD3_Continous/.gitignore]()

### Module Independence

Each top-level directory is designed as a **self-contained unit**:

| Module | Entry Points | Configuration | Output Directories |
|--------|--------------|---------------|-------------------|
| `MADDPG_Continous` | `main_train.py`, `main_evaluate.py` | `main_parameters.py` | `models/maddpg_models/`, `data/`, `logs/` |
| `MATD3_Continous` | `main/main_train.py`, `main/main_evaluate.py` | `main/main_parameters.py` | `models/matd3_models/`, `plot/matd3_data/` |
| `HAPPO-MAPPO_Continous_Heterogeneous` | `HAPPO_main.py`, `HAPPO_evaluate.py` | Inline in main files | `models/`, `logs/` |
| `MAPPO_Continous_Homogeneous` | `MAPPO_main.py`, `MAPPO_evaluate.py` | Inline in main files | `models/`, `logs/` |
| `RL_Learning-main` | Chapter-specific scripts | N/A (Educational) | Chapter-specific outputs |
| `动手学强化学习` | Jupyter notebooks | Notebook cells | Inline outputs |

This structure enables users to:
1. **Clone the full repository** for comparative analysis across algorithms
2. **Download individual ZIP packages** from GitHub Releases for single-algorithm deployment
3. **Copy a single directory** to another project without dependency conflicts

**Sources:** [.github/workflows/pack-folders.yml:143-176]()

## Automated Release Process

### GitHub Actions Workflow

The repository uses a GitHub Actions workflow defined in `.github/workflows/pack-folders.yml` to automate the packaging and distribution of six independent modules. The workflow can be triggered by either:
- **Tag push**: Pushing a git tag matching `v*` (e.g., `v1.0.0`)
- **Manual dispatch**: Via GitHub Actions UI with custom changelog input

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant GHA as "GitHub Actions<br/>pack-folders.yml"
    participant Shared as "shared_files/<br/>Preparation"
    participant Zip as "zips/<br/>Packaging"
    participant Release as "GitHub Release"
    
    Dev->>Git: "Push tag v* or<br/>Manual trigger"
    Git->>GHA: "Trigger workflow"
    
    GHA->>GHA: "actions/checkout@v4<br/>fetch-depth: 0"
    
    Note over GHA,Shared: Prepare Shared Files Step
    GHA->>Shared: "mkdir -p shared_files"
    GHA->>Shared: "cp README.md README_en.md img.png shared_files/"
    
    Note over GHA: Prepare Release Body Step
    GHA->>GHA: "Create base_body.md template"
    GHA->>GHA: "Read CHANGELOG.md or manual input"
    GHA->>GHA: "Combine into full_body.md"
    
    Note over GHA,Zip: Package Each Folder Step
    loop "For each TARGET_FOLDERS"
        GHA->>Zip: "mkdir -p temp_$output_name"
        GHA->>Zip: "cp -r $folder temp_$output_name/"
        GHA->>Zip: "cp shared_files/* temp_$output_name/"
        GHA->>Zip: "zip -r zips/$output_name.zip"
    end
    
    Note over GHA,Release: Upload to Release Step
    GHA->>Release: "softprops/action-gh-release@v1"
    GHA->>Release: "Upload zips/*.zip"
    GHA->>Release: "Set body from full_body.md"
    
    Release-->>Dev: "Release published with<br/>6 ZIP artifacts"
```

**Sources:** [.github/workflows/pack-folders.yml:1-187]()

### Workflow Steps Detail

#### Step 1: Checkout Repository

[.github/workflows/pack-folders.yml:24-27]()

The workflow uses `actions/checkout@v4` with `fetch-depth: 0` to retrieve the full git history, ensuring tag information is available for version numbering.

#### Step 2: Prepare Shared Files

[.github/workflows/pack-folders.yml:29-32]()

```bash
mkdir -p shared_files
cp README.md README_en.md img.png shared_files/
```

This creates a staging directory containing documentation and assets that will be included in **every** packaged module, ensuring users have context regardless of which module they download.

#### Step 3: Generate Release Body

[.github/workflows/pack-folders.yml:34-158]()

The workflow constructs a bilingual (Chinese/English) release description through four sub-steps:

1. **Base Template** ([.github/workflows/pack-folders.yml:36-99]()): Defines module descriptions, quick start instructions, and support channels in both Chinese and English.
2. **Changelog Source Selection** ([.github/workflows/pack-folders.yml:101-141]()):
   - Tag trigger: reads `.github/CHANGELOG.md`
   - Manual trigger: uses `github.event.inputs.changelog` (can be a file path or inline text with `\n` separators)
   - If `.github/CHANGELOG.md` contains the `<!-- RELEASE:START -->` marker, only the block between `<!-- RELEASE:START -->` and `<!-- RELEASE:END -->` is extracted via `awk` and used as the changelog content, with a link to the full history file appended.
3. **Version Header** ([.github/workflows/pack-folders.yml:143-145]()): Prepends `# 版本 <tag>` to the changelog content using `github.ref_name`.
4. **Final Assembly** ([.github/workflows/pack-folders.yml:147-153]()): Concatenates the changelog section and the base template into `full_body.md`, which is passed to the release upload step.

#### Step 4: Package Modules

[.github/workflows/pack-folders.yml:139-176]()

The workflow iterates over `TARGET_FOLDERS` array:

```bash
TARGET_FOLDERS=(
  "MADDPG_Continous"
  "MATD3_Continous"
  "HAPPO-MAPPO_Continous_Heterogeneous"
  "MAPPO_Continous_Homogeneous"
  "RL_Learning-main"
  "动手学强化学习"
)
```

For each folder, the workflow:
1. Creates a temporary directory `temp_$output_name`
2. Copies the module directory with its complete internal structure
3. Adds shared files (`README.md`, `README_en.md`, `img.png`)
4. Creates a ZIP archive in `zips/` directory
5. Applies name transformation for non-ASCII folders (e.g., `动手学强化学习` → `hands_on_RL.zip`)

#### Step 5: Create GitHub Release

[.github/workflows/pack-folders.yml:178-187]()

Uses `softprops/action-gh-release@v1` to:
- Create a release with tag `github.ref_name`
- Set release title to `"Release ${{ github.ref_name }}"`
- Attach release body from `full_body.md`
- Upload all `.zip` files from the `zips/` directory

**Sources:** [.github/workflows/pack-folders.yml:1-187]()

### Changelog Management

`.github/CHANGELOG.md` uses a **two-part structure**:

| Section | Delimiters | Used by workflow |
|---------|-----------|-----------------|
| **Current release** | `<!-- RELEASE:START -->` … `<!-- RELEASE:END -->` | Automatically extracted and included in GitHub Release body |
| **Historical archive** | Below `<!-- RELEASE:END -->` | Not extracted; for manual reference only |

When the workflow reads `.github/CHANGELOG.md` and detects the `<!-- RELEASE:START -->` marker, it extracts only the block between the two markers using `awk` [.github/workflows/pack-folders.yml:125-129](). The extracted block is then prefixed with a "本次发布（This Release）" heading and a link to the full file. If the block is empty, the workflow falls back to the full file content.

Each entry in the current-release block uses an HTML anchor (`<a id="...">`) for deep linking, followed by a date and bullet-point description. Example structure from the current changelog [.github/CHANGELOG.md:9-32]():

```
<!-- RELEASE:START -->
<a id="feat-seed-marl-20260226"></a>
**2026.2.26**
1. Added `seed` parameter to HAPPO, MADDPG, MAPPO, MATD3 ...

<a id="fix-issue-8"></a>
**2026.2.19**
1. Fixed issue-8: obtain_episode() early-exit on done=True ...
<!-- RELEASE:END -->
```

The workflow prepends the version number extracted from `github.ref_name` to the changelog content before assembling `full_body.md` [.github/workflows/pack-folders.yml:143-153]().

**Sources:** [.github/CHANGELOG.md:1-48](), [.github/workflows/pack-folders.yml:106-153]()

## Version Control Strategy

### Root-Level Configuration

The root `.gitignore` establishes global exclusion patterns:

```gitignore
# System artifacts
.idea/
**/__pycache__
*.py[cod]
**/.DS_Store
Desktop.ini
Thumbs.db

# Python compilation artifacts
*.pyc
*.swp, *.swa, *.swo

# Development tools
venv/
.vscode/

# User-generated outputs
**/logs/
```

**Key design principle**: The root `.gitignore` excludes **system and development artifacts** but does NOT exclude algorithm-specific outputs. This allows per-module `.gitignore` files to implement custom strategies.

**Sources:** [.gitignore:1-43]()

### Module-Specific Strategies

```mermaid
graph LR
    subgraph Root[".gitignore (Root)"]
        R1["System files:<br/>__pycache__, .DS_Store"]
        R2["Dev tools:<br/>venv/, .vscode/"]
        R3["Global logs:<br/>**/logs/"]
    end
    
    subgraph MADDPG[".gitignore (MADDPG)"]
        M1["**/maddpg_models/<br/>(All trained models)"]
        M2["**/data/*<br/>(Training data)"]
        M3["**/logs/*<br/>(Training logs)"]
        M4["*.pth<br/>(PyTorch checkpoints)"]
        M5["!.gitkeep<br/>(Preserve directories)"]
    end
    
    subgraph MATD3[".gitignore (MATD3)"]
        T1["plot/matd3_data/**<br/>(CSV reward curves)"]
        T2["models/matd3_models/*<br/>(Most checkpoints)"]
        T3["!models/matd3_models/<br/>2025-09-21_19-46/**<br/>(PRESERVED reference)"]
    end
    
    subgraph HAPPO[".gitignore (HAPPO)"]
        H1["Inherits root patterns<br/>(No custom rules)"]
    end
    
    Root -.->|"Applies to all modules"| MADDPG
    Root -.->|"Applies to all modules"| MATD3
    Root -.->|"Applies to all modules"| HAPPO
```

**Sources:** [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-10]()

#### MADDPG Module Strategy

[MADDPG_Continous/.gitignore:1-18]()

**Exclusion patterns**:
- `**/maddpg_models/`: All trained model checkpoints
- `**/data/*`: Training data CSVs
- `**/logs/*`: TensorBoard and console logs
- `*.pth`: Any PyTorch state dictionaries

**Preservation mechanism**:
```gitignore
!**/maddpg_models/.gitkeep
!**/data/.gitkeep
!**/logs/.gitkeep
```

This pattern uses `.gitkeep` files to preserve empty directory structures in version control, ensuring that when users clone the repository, the expected output directories already exist. This prevents runtime errors from missing directories.

**Rationale**: MADDPG models can be large (multiple MB per checkpoint) and are user-generated. The algorithm itself is the intellectual contribution, not specific trained weights.

#### MATD3 Module Strategy

[MATD3_Continous/.gitignore:1-10]()

**Selective preservation pattern**:
```gitignore
# Ignore all models
models/matd3_models/*

# EXCEPT this specific reference implementation
!models/matd3_models/2025-09-21_19-46/
!models/matd3_models/2025-09-21_19-46/**
```

This **whitelist-after-blacklist** pattern uses negated rules (`!`) to preserve a specific checkpoint directory while excluding all others. The preserved checkpoint serves as:
1. **Reference implementation**: Demonstration of expected output format
2. **Quick start artifact**: Users can evaluate performance without training
3. **Validation baseline**: Ensures algorithm reproducibility

The preserved checkpoint includes:
- Actor and critic network weights for all agents
- Configuration parameters used during training
- Performance metrics (from accompanying CSVs)

**Trade-off**: This increases repository size but provides immediate usability. As noted in the CHANGELOG, this was a deliberate feature addition: "为 MATD3 添加了训练好的模型，可无需训练直接下载使用" (Added pre-trained models for MATD3, usable without training).

**Sources:** [MATD3_Continous/.gitignore:1-10](), [.github/CHANGELOG.md:3]()

#### HAPPO/MAPPO Strategy

These modules inherit only root-level patterns and do not define custom `.gitignore` files. This implies:
- Model checkpoints are user-generated and not tracked
- Standard Python artifacts are excluded via root configuration
- Directory structures are created programmatically at runtime

### Version Control Decision Matrix

| Asset Type | Tracked | Module | Justification |
|------------|---------|---------|---------------|
| Source code (`.py`) | ✅ Yes | All | Core intellectual property |
| Configuration files | ✅ Yes | All | Required for reproducibility |
| Documentation (`.md`) | ✅ Yes | All | Usage instructions |
| Training logs | ❌ No | All | User-generated, large size |
| Most model checkpoints | ❌ No | All | User-generated, large size |
| Reference checkpoint | ✅ Yes | MATD3 | Quick start demonstration |
| Data CSVs | ❌ No | All | Derived from training |
| System artifacts | ❌ No | All | Platform-specific |

**Sources:** [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-10]()

## Development Workflow

### Local Development Process

1. **Clone repository**: `git clone https://github.com/Ronchy2000/Multi-agent-RL.git`
2. **Navigate to module**: `cd MADDPG_Continous` (or any other module)
3. **Install dependencies**: `pip install -r requirements.txt`
4. **Run training**: `python main_train.py`
5. **Outputs**: Generated in `models/`, `data/`, `logs/` (ignored by git)

### Release Process

1. **Update changelog**: Edit `.github/CHANGELOG.md` with version changes
2. **Commit changes**: `git add . && git commit -m "Release v1.0.0"`
3. **Create tag**: `git tag v1.0.0`
4. **Push tag**: `git push origin v1.0.0`
5. **Automated packaging**: GitHub Actions triggers, creates release with 6 ZIP files
6. **Distribution**: Users download individual modules from GitHub Releases page

**Alternative**: Manual trigger via GitHub Actions UI with custom changelog input.

### Repository Maintenance

The flat module structure simplifies maintenance:
- **Adding new algorithms**: Create new top-level directory, add to `TARGET_FOLDERS` in workflow
- **Updating shared documentation**: Edit `README.md` and `README_en.md` at root
- **Deprecating algorithms**: Remove from `TARGET_FOLDERS`, archive directory
- **Cross-module changes**: Pattern matching ensures consistency (e.g., all modules use `main_train.py` or similar)

**Sources:** [.github/workflows/pack-folders.yml:143-150]()

## Design Rationale

### Module Independence

**Problem**: Researchers often need only one MARL algorithm, but traditional monolithic repositories force them to clone unnecessary code.

**Solution**: Each module is self-contained with its own entry points, dependencies, and output directories. The automated packaging workflow creates **zero-dependency ZIP files** that can be extracted and used immediately.

**Trade-off**: This creates some duplication (e.g., README files in every release) but dramatically improves usability for end users.

### Selective Checkpoint Preservation

**Problem**: Training MARL algorithms can take hours to days. First-time users want to see results immediately.

**Solution**: MATD3 preserves a reference checkpoint [MATD3_Continous/.gitignore:7-8](), allowing users to run evaluation without training.

**Trade-off**: Increases repository size but provides immediate value and validates reproducibility.

### Bilingual Release Notes

**Problem**: Repository has both Chinese and international users (evidenced by bilingual README files).

**Solution**: The workflow generates release notes in both Chinese and English [.github/workflows/pack-folders.yml:38-98](), ensuring accessibility for all users.

**Sources:** [.github/workflows/pack-folders.yml:38-98](), [MATD3_Continous/.gitignore:7-8]()

---

# Page: Release Management and Packaging

# Release Management and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CHANGELOG.md](.github/CHANGELOG.md)
- [.github/workflows/pack-folders.yml](.github/workflows/pack-folders.yml)

</details>



This document describes the automated release management and packaging system that distributes six independent modules as downloadable ZIP archives. The system uses GitHub Actions to package source code directories with shared documentation files, enabling users to download specific modules without cloning the entire repository.

For information about version control and development infrastructure that complements this release system, see [Version Control and Development Infrastructure](#7.2).

## Overview

The repository implements an automated packaging workflow that creates standalone module releases. Each release contains six ZIP archives corresponding to different algorithm implementations and educational resources. The system supports both tag-based automatic releases and manual workflow dispatch with custom changelogs.

**Sources:** [README.md:23-36](), [README_en.md:24-37]()

## Workflow Architecture

The release automation is implemented as a GitHub Actions workflow that orchestrates packaging, documentation generation, and asset publishing.

### Trigger Mechanisms

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG["Git Tag Push<br/>(pattern: v*)"]
        MANUAL["Manual Workflow<br/>Dispatch"]
    end
    
    subgraph "Input Processing"
        TAG_DEFAULT["Use default<br/>CHANGELOG.md"]
        MANUAL_INPUT["Custom changelog<br/>or file path"]
    end
    
    subgraph "Workflow Execution"
        CHECKOUT["actions/checkout@v4<br/>fetch-depth: 0"]
        PREP_SHARED["Prepare shared files<br/>mkdir shared_files"]
        PREP_BODY["Prepare release body<br/>base_body.md"]
        PACKAGE["Package each folder"]
        RELEASE["Upload to Release<br/>softprops/action-gh-release"]
    end
    
    TAG --> TAG_DEFAULT
    MANUAL --> MANUAL_INPUT
    
    TAG_DEFAULT --> CHECKOUT
    MANUAL_INPUT --> CHECKOUT
    
    CHECKOUT --> PREP_SHARED
    PREP_SHARED --> PREP_BODY
    PREP_BODY --> PACKAGE
    PACKAGE --> RELEASE
```

The workflow responds to two trigger types defined in [.github/workflows/pack-folders.yml:3-15]():

| Trigger Type | Activation | Changelog Source |
|--------------|-----------|------------------|
| `push.tags` | Git tag matching `v*` pattern | `.github/CHANGELOG.md` (default) |
| `workflow_dispatch` | Manual GitHub UI trigger | User input or custom file path |

**Sources:** [.github/workflows/pack-folders.yml:3-15]()

### Workflow Steps

The packaging workflow executes in a single `ubuntu-latest` job with the following step sequence:

```mermaid
graph TB
    subgraph "Step 1: Checkout"
        S1["actions/checkout@v4<br/>with fetch-depth: 0"]
    end
    
    subgraph "Step 2: Prepare Shared Files"
        S2A["mkdir -p shared_files"]
        S2B["cp README.md README_en.md<br/>img.png shared_files/"]
        S2A --> S2B
    end
    
    subgraph "Step 3: Prepare Release Body"
        S3A["Create base_body.md<br/>(bilingual template)"]
        S3B["Detect changelog source<br/>(file or input)"]
        S3C["Read changelog content"]
        S3D["Add version header"]
        S3E["Concatenate to full_body.md"]
        S3A --> S3B
        S3B --> S3C
        S3C --> S3D
        S3D --> S3E
    end
    
    subgraph "Step 4: Package Folders"
        S4A["mkdir -p zips"]
        S4B["For each TARGET_FOLDER"]
        S4C["Create temp directory"]
        S4D["Copy folder + shared files"]
        S4E["Zip with English name"]
        S4A --> S4B
        S4B --> S4C
        S4C --> S4D
        S4D --> S4E
    end
    
    subgraph "Step 5: Upload Release"
        S5["softprops/action-gh-release<br/>tag_name: github.ref_name<br/>body_path: full_body.md<br/>files: zips/*.zip"]
    end
    
    S1 --> S2A
    S2B --> S3A
    S3E --> S4A
    S4E --> S5
```

**Step 1 - Checkout:** Uses `fetch-depth: 0` to retrieve full git history including tags ([.github/workflows/pack-folders.yml:24-27]()).

**Step 2 - Prepare Shared Files:** Copies repository-level documentation that will be included in every module package ([.github/workflows/pack-folders.yml:29-32]()).

**Step 3 - Prepare Release Body:** Generates bilingual release notes by combining a static template with version-specific changelog ([.github/workflows/pack-folders.yml:34-137]()).

**Step 4 - Package Folders:** Iterates through target directories, creates temporary staging areas, and generates ZIP archives ([.github/workflows/pack-folders.yml:139-176]()).

**Step 5 - Upload Release:** Publishes GitHub release with generated documentation and all ZIP assets ([.github/workflows/pack-folders.yml:178-187]()).

**Sources:** [.github/workflows/pack-folders.yml:20-187]()

## Module Packaging Process

### Target Modules

The workflow packages six independent modules defined in the `TARGET_FOLDERS` array:

```mermaid
graph LR
    subgraph "Source Directories"
        D1["MADDPG_Continous"]
        D2["MATD3_Continous"]
        D3["HAPPO-MAPPO_Continous_<br/>Heterogeneous"]
        D4["MAPPO_Continous_<br/>Homogeneous"]
        D5["RL_Learning-main"]
        D6["动手学强化学习"]
    end
    
    subgraph "Output Archives"
        Z1["MADDPG_Continous.zip"]
        Z2["MATD3_Continous.zip"]
        Z3["HAPPO-MAPPO_Continous_<br/>Heterogeneous.zip"]
        Z4["MAPPO_Continous_<br/>Homogeneous.zip"]
        Z5["RL_Learning-main.zip"]
        Z6["hands_on_RL.zip"]
    end
    
    D1 --> Z1
    D2 --> Z2
    D3 --> Z3
    D4 --> Z4
    D5 --> Z5
    D6 --> Z6
```

The Chinese-named directory `动手学强化学习` is automatically renamed to `hands_on_RL` for compatibility ([.github/workflows/pack-folders.yml:155-159]()).

**Sources:** [.github/workflows/pack-folders.yml:143-150]()

### Packaging Algorithm

Each module is packaged using the following procedure:

| Step | Operation | Code Location |
|------|-----------|---------------|
| 1 | Check directory existence | [pack-folders.yml:153]() |
| 2 | Determine output filename | [pack-folders.yml:155-159]() |
| 3 | Create staging directory `temp_$output_name` | [pack-folders.yml:162]() |
| 4 | Copy source folder preserving structure | [pack-folders.yml:165]() |
| 5 | Copy shared documentation files | [pack-folders.yml:168]() |
| 6 | Generate ZIP archive in `zips/` | [pack-folders.yml:171]() |

The packaging loop ensures each module becomes a self-contained distributable unit:

```bash
# Example iteration for MADDPG module
mkdir -p "temp_MADDPG_Continous"
cp -r "MADDPG_Continous" "temp_MADDPG_Continous/"
cp shared_files/* "temp_MADDPG_Continous/"
(cd "temp_MADDPG_Continous" && zip -r "../zips/MADDPG_Continous.zip" .)
```

**Sources:** [.github/workflows/pack-folders.yml:152-176]()

### Shared File Distribution

Three repository-level files are replicated into every module package:

```mermaid
graph TB
    subgraph "Shared Files (Root)"
        README["README.md<br/>(Chinese)"]
        README_EN["README_en.md<br/>(English)"]
        IMG["img.png<br/>(Coordinate diagram)"]
    end
    
    subgraph "Module Packages"
        M1["MADDPG_Continous.zip"]
        M2["MATD3_Continous.zip"]
        M3["HAPPO-MAPPO.zip"]
        M4["MAPPO.zip"]
        M5["RL_Learning-main.zip"]
        M6["hands_on_RL.zip"]
    end
    
    README --> M1
    README --> M2
    README --> M3
    README --> M4
    README --> M5
    README --> M6
    
    README_EN --> M1
    README_EN --> M2
    README_EN --> M3
    README_EN --> M4
    README_EN --> M5
    README_EN --> M6
    
    IMG --> M1
    IMG --> M2
    IMG --> M3
    IMG --> M4
    IMG --> M5
    IMG --> M6
```

This ensures users who download individual modules receive context about the entire repository structure and learning path.

**Sources:** [.github/workflows/pack-folders.yml:29-32](), [README.md:58]()

## Release Documentation Generation

### Base Template Structure

The workflow generates bilingual release notes from a static template embedded in the workflow file:

```mermaid
graph TB
    subgraph "Template Components"
        ZH_HEADER["# 多模块独立发布包<br/>(Chinese header)"]
        ZH_MODULES["## 模块介绍<br/>(Module descriptions)"]
        ZH_USAGE["## 使用说明<br/>(Usage instructions)"]
        ZH_SUPPORT["## 支持渠道<br/>(Support channels)"]
        
        EN_HEADER["# Independent Modules<br/>Release<br/>(English header)"]
        EN_MODULES["## Available Modules<br/>(Module descriptions)"]
        EN_USAGE["## Quick Start<br/>(Usage instructions)"]
        EN_SUPPORT["## Support<br/>(Support channels)"]
    end
    
    subgraph "Module Descriptions in Template"
        MD1["MADDPG_Continous<br/>Continuous MARL"]
        MD2["MATD3_Continous<br/>Twin Delayed DDPG"]
        MD3["HAPPO-MAPPO<br/>Heterogeneous PPO"]
        MD4["MAPPO<br/>Homogeneous PPO"]
        MD5["RL_Learning-main<br/>Fundamental tutorials"]
        MD6["hands_on_RL<br/>Interactive learning"]
    end
    
    ZH_HEADER --> ZH_MODULES
    ZH_MODULES --> ZH_USAGE
    ZH_USAGE --> ZH_SUPPORT
    
    EN_HEADER --> EN_MODULES
    EN_MODULES --> EN_USAGE
    EN_USAGE --> EN_SUPPORT
    
    ZH_MODULES -.-> MD1
    ZH_MODULES -.-> MD2
    ZH_MODULES -.-> MD3
    ZH_MODULES -.-> MD4
    ZH_MODULES -.-> MD5
    ZH_MODULES -.-> MD6
```

The template provides standardized descriptions for each module ([.github/workflows/pack-folders.yml:38-99]()).

| Module | Chinese Description | English Description |
|--------|---------------------|---------------------|
| MADDPG | 多智能体深度确定性策略梯度算法 | Multi-Agent Deep Deterministic Policy Gradient |
| MATD3 | 双延迟深度确定性策略梯度算法 | Twin Delayed DDPG with delayed updates |
| HAPPO-MAPPO | 异质智能体近端策略优化 | Heterogeneous Agent PPO for mixed-type scenarios |
| MAPPO | 同质智能体近端策略优化 | Homogeneous Agent PPO for same-type agents |
| RL_Learning | 赵世钰老师强化学习基础教程 | Fundamental RL tutorials with classic algorithms |
| hands_on_RL | 动手学强化学习实践项目 | Interactive reinforcement learning projects |

**Sources:** [.github/workflows/pack-folders.yml:40-89]()

### Changelog Integration

The workflow combines version-specific changes with the static template:

**Changelog integration data flow**
```mermaid
graph TB
    subgraph "Trigger Source"
        PUSHTAG["push.tags (v*)"]
        DISPATCH["workflow_dispatch"]
    end

    subgraph "Input Resolution"
        DEFAULT_PATH[".github/CHANGELOG.md (default)"]
        USER_INPUT["github.event.inputs.changelog"]
        FILE_CHECK["[ -f INPUT_CHANGELOG ]"]
    end

    subgraph "CHANGELOG.md Parsing"
        FULL_READ["cat CHANGELOG.md"]
        MARKER_CHECK["grep RELEASE:START present?"]
        AWK_EXTRACT["awk: extract between RELEASE:START and RELEASE:END"]
        WRAP_BLOCK["Prefix: ## 更新日志（本次发布）\nSuffix: link to full CHANGELOG"]
    end

    subgraph "Inline Input Handling"
        NEWLINE_SUBST["Shell substitution: INPUT//\\n/$'\\n'"]
    end

    subgraph "Assembly"
        ADD_VERSION["Prepend: # 版本 VERSION"]
        FULL_BODY["full_body.md = changelog header + versioned content + base_body.md"]
    end

    PUSHTAG --> DEFAULT_PATH
    DISPATCH --> USER_INPUT
    DEFAULT_PATH --> FILE_CHECK
    USER_INPUT --> FILE_CHECK
    FILE_CHECK -->|"file exists"| FULL_READ
    FILE_CHECK -->|"inline text"| NEWLINE_SUBST
    FULL_READ --> MARKER_CHECK
    MARKER_CHECK -->|"markers present"| AWK_EXTRACT
    MARKER_CHECK -->|"no markers"| ADD_VERSION
    AWK_EXTRACT --> WRAP_BLOCK
    WRAP_BLOCK --> ADD_VERSION
    NEWLINE_SUBST --> ADD_VERSION
    ADD_VERSION --> FULL_BODY
```

The changelog processing logic ([.github/workflows/pack-folders.yml:101-153]()):

1. **Trigger Detection:** `TRIGGER_TYPE="${{ github.event_name }}"` distinguishes tag push from manual dispatch.
2. **Input Resolution:** Tag push always uses `.github/CHANGELOG.md`; manual dispatch uses whatever the user provided.
3. **File vs. Inline:** `[ -f "$INPUT_CHANGELOG" ]` — if true, reads file with `cat`; if false, applies shell string substitution `${INPUT_CHANGELOG//\\n/$'\n'}` to expand literal `\n` into real newlines.
4. **Marker Extraction:** If the file contains `<!-- RELEASE:START -->`, an `awk` script extracts only the text between that marker and `<!-- RELEASE:END -->`, discarding historical archive entries.
5. **Version Header:** `printf '# 版本 %s\n\n%s' "$VERSION" "$CHANGELOG_CONTENT"` prepends the tag name.
6. **Final Assembly:** `full_body.md` is built by concatenating the changelog section with `base_body.md`.

Sources: [.github/workflows/pack-folders.yml:101-153](), [.github/CHANGELOG.md:1-33]()

### Release Note Structure

The final `full_body.md` structure:

```markdown
# 变更日志 / Changelog

# 版本 v{version}

{changelog_content}

---

# 多模块独立发布包
{Chinese module descriptions and usage}

---

# Independent Modules Release  
{English module descriptions and usage}
```

**Sources:** [.github/workflows/pack-folders.yml:131-132]()

## Versioning and Changelog Management

### Version Tagging

Releases are versioned using git tags with the `v*` pattern. The workflow extracts the version string from `github.ref_name`:

```bash
VERSION="${{ github.ref_name }}"  # e.g., "v1.2.0"
```

This version identifier is used for:
- Release title: `"Release ${{ github.ref_name }}"` ([.github/workflows/pack-folders.yml:182]())
- Changelog header: `# 版本 $VERSION` ([.github/workflows/pack-folders.yml:128]())
- GitHub release tag association ([.github/workflows/pack-folders.yml:181]())

**Sources:** [.github/workflows/pack-folders.yml:127-128](), [.github/workflows/pack-folders.yml:181-182]()

### Changelog Format

The default changelog at [.github/CHANGELOG.md]() is split into two zones separated by HTML comment markers:

| Zone | Markers | Automation Behavior |
|------|---------|---------------------|
| **Current release block** | `<!-- RELEASE:START -->` … `<!-- RELEASE:END -->` | Extracted automatically by the workflow and inserted into release notes |
| **Historical archive** | Below `## 历史归档` | Not read by the workflow; maintained for human reference only |

Within the release block, each entry uses an anchor tag (`<a id="..."></a>`) followed by a bold date header and numbered change list ([.github/CHANGELOG.md:8-33]()):

```markdown
<!-- RELEASE:START -->
<a id="feat-seed-marl-20260226"></a>
**2026.2.26**
1. Added `seed` parameter to HAPPO, MADDPG, MAPPO, MATD3...

<a id="fix-issue-8"></a>
**2026.2.19**
1. Fixed `obtain_episode()` early termination on `done=True`...
<!-- RELEASE:END -->
```

This format allows a single release block to contain multiple dated entries that are all captured together.

Sources: [.github/CHANGELOG.md:1-33]()

## Release Asset Management

### Asset Upload Configuration

The workflow uses `softprops/action-gh-release@v1` to publish release assets:

```yaml
- name: Upload to Release
  uses: softprops/action-gh-release@v1
  with:
    tag_name: ${{ github.ref_name }}
    name: "Release ${{ github.ref_name }}"
    body_path: full_body.md
    files: |
      zips/*.zip
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

The action parameters:
- `tag_name`: Associates release with git tag
- `name`: Human-readable release title
- `body_path`: Markdown file for release description
- `files`: Glob pattern matching all generated ZIPs

**Sources:** [.github/workflows/pack-folders.yml:178-187]()

### Release Asset Structure

Each published release contains exactly six ZIP files:

```mermaid
graph TB
    subgraph "GitHub Release vX.Y.Z"
        BODY["Release Notes<br/>(full_body.md content)"]
        
        subgraph "Downloadable Assets"
            Z1["MADDPG_Continous.zip<br/>(~XX MB)"]
            Z2["MATD3_Continous.zip<br/>(~XX MB)"]
            Z3["HAPPO-MAPPO_Continous_<br/>Heterogeneous.zip"]
            Z4["MAPPO_Continous_<br/>Homogeneous.zip"]
            Z5["RL_Learning-main.zip<br/>(~XX MB)"]
            Z6["hands_on_RL.zip<br/>(~XX MB)"]
        end
    end
    
    subgraph "ZIP Contents (Each)"
        MODULE_CODE["Module source code<br/>(preserving directory structure)"]
        SHARED_README["README.md + README_en.md"]
        SHARED_IMG["img.png"]
    end
    
    Z1 -.-> MODULE_CODE
    Z2 -.-> MODULE_CODE
    Z3 -.-> MODULE_CODE
    Z4 -.-> MODULE_CODE
    Z5 -.-> MODULE_CODE
    Z6 -.-> MODULE_CODE
    
    Z1 -.-> SHARED_README
    Z1 -.-> SHARED_IMG
```

Users can selectively download individual modules without obtaining the entire repository, as documented in [README.md:23-36]() and [README_en.md:24-37]().

**Sources:** [README.md:23-36](), [README_en.md:24-37](), [.github/workflows/pack-folders.yml:184-186]()

## Usage Patterns

### For End Users

The release system enables two distinct usage patterns:

| Pattern | Method | Use Case |
|---------|--------|----------|
| **Full Repository** | `git clone` | Researchers exploring the complete learning progression |
| **Selective Download** | Download individual ZIP from releases page | Practitioners deploying specific algorithms |

The releases page URL is prominently featured in both README files: `https://github.com/Ronchy2000/Multi-agent-RL/releases` ([README.md:27](), [README_en.md:28]()).

**Sources:** [README.md:23-36](), [README_en.md:24-37]()

### Module Independence

Each packaged module includes:

1. **Complete source code** - All necessary implementation files
2. **Module-specific README** - Algorithm details and usage instructions
3. **Dependency configuration** - Requirements files in `utils/` directories
4. **Repository context** - Shared README.md files explaining the learning path

The module structure ensures standalone functionality:

```
{MODULE_NAME}.zip
├── {MODULE_NAME}/          # Original module directory
│   ├── main_train.py       # Training entrypoint
│   ├── main_evaluate.py    # Evaluation entrypoint
│   ├── main_parameters.py  # Configuration
│   ├── agents/             # Algorithm implementations
│   ├── envs/               # Environment code
│   ├── utils/              # Utility functions + requirements.txt
│   └── README.md           # Module-specific documentation
├── README.md               # Repository overview (Chinese)
├── README_en.md            # Repository overview (English)
└── img.png                 # Shared coordinate diagram
```

**Sources:** [MADDPG_Continous/README.md:40-66](), [MATD3_Continous/readme.md:32-65]()

## Manual Release Process

### Triggering Manual Workflow

The workflow supports manual execution through GitHub's UI with custom changelog input:

1. Navigate to Actions tab → "Package Release" workflow
2. Click "Run workflow" button
3. Enter changelog content in `changelog` input field
4. Two input formats supported:
   - **Direct text:** Markdown with `\n` for line breaks
   - **File path:** Relative path like `.github/CHANGELOG.md`

The workflow determines input type by checking file existence ([.github/workflows/pack-folders.yml:116-124]()).

**Sources:** [.github/workflows/pack-folders.yml:7-15](), [.github/workflows/pack-folders.yml:106-124]()

### Changelog Input Processing

The workflow distinguishes file-path input from inline text by testing file existence ([.github/workflows/pack-folders.yml:116-141]()):

```bash
if [ -f "$INPUT_CHANGELOG" ]; then
    CHANGELOG_CONTENT="$(cat "$INPUT_CHANGELOG")"
    # Further: extract RELEASE:START...RELEASE:END block if markers exist
else
    # Inline text: expand literal \n sequences into real newlines
    CHANGELOG_CONTENT="${INPUT_CHANGELOG//\\n/$'\n'}"
fi
```

This dual-input capability allows:
- **Quick releases:** Inline changelog for hotfixes, using `\n` as line separators in the GitHub UI text field.
- **Formal releases:** Curated `.github/CHANGELOG.md` with the `<!-- RELEASE:START -->` / `<!-- RELEASE:END -->` block pre-populated for automated extraction.

Sources: [.github/workflows/pack-folders.yml:116-141]()

## Permissions and Security

The workflow requires write permissions to publish releases:

```yaml
permissions:
  contents: write
```

Authentication uses the repository's automatic `GITHUB_TOKEN`, which provides scoped permissions for the workflow run ([.github/workflows/pack-folders.yml:17-18](), [.github/workflows/pack-folders.yml:187]()).

**Sources:** [.github/workflows/pack-folders.yml:17-18](), [.github/workflows/pack-folders.yml:187]()

---

# Page: Version Control and Development Infrastructure

# Version Control and Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CHANGELOG.md](.github/CHANGELOG.md)
- [.github/workflows/pack-folders.yml](.github/workflows/pack-folders.yml)
- [.gitignore](.gitignore)
- [MADDPG_Continous/.gitignore](MADDPG_Continous/.gitignore)
- [MATD3_Continous/.gitignore](MATD3_Continous/.gitignore)

</details>



This page describes the version control configuration of the repository: how `.gitignore` files are layered across modules, which artifact categories are excluded from tracking, and how empty-but-necessary directories are preserved using the `.gitkeep` convention. For the CI/CD release automation workflow (`pack-folders.yml`) that builds ZIP packages and publishes GitHub Releases, see [Release Management and Packaging](#7.1).

---

## Gitignore Hierarchy

The repository uses a two-level `.gitignore` architecture. A root-level file captures global exclusions that apply everywhere; each algorithm module that generates significant build artifacts carries its own `.gitignore` for module-specific rules.

**Gitignore file locations**

| File | Scope |
|---|---|
| `.gitignore` | Repository-wide defaults |
| `MADDPG_Continous/.gitignore` | MADDPG model/data/log exclusions |
| `MATD3_Continous/.gitignore` | MATD3 plot data and model exclusions |

Sources: [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-11]()

---

**Gitignore inheritance diagram**

```mermaid
graph TD
  root[".gitignore (root)"]
  maddpg["MADDPG_Continous/.gitignore"]
  matd3["MATD3_Continous/.gitignore"]

  root -->|"applies to all paths"| maddpg
  root -->|"applies to all paths"| matd3

  root -->|"excludes"| pyc["*.py[cod], *.pyc, __pycache__"]
  root -->|"excludes"| ide[".idea/, .vscode"]
  root -->|"excludes"| os["*.DS_Store, Thumbs.db, ._*"]
  root -->|"excludes"| swap["*.swp, *.swa, *.swo"]
  root -->|"excludes"| venv_dir["venv/"]
  root -->|"excludes"| logs_global["**/logs/"]

  maddpg -->|"excludes"| models_dir["**/maddpg_models/ (*.pth)"]
  maddpg -->|"excludes"| data_dir["**/data/*"]
  maddpg -->|"excludes"| logs_maddpg["**/logs/*"]
  maddpg -->|"preserves via !negation"| gitkeep_m[".gitkeep files"]

  matd3 -->|"excludes"| plot_data["plot/matd3_data/**"]
  matd3 -->|"excludes (most)"| model_checkpoints["models/matd3_models/*"]
  matd3 -->|"negation-preserves"| pretrained["models/matd3_models/2025-09-21_19-46/"]
```

Sources: [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-11]()

---

## Root-Level Exclusions

The root `.gitignore` [.gitignore:1-43]() defines global rules that apply across every module in the repository.

| Category | Patterns | Rationale |
|---|---|---|
| Python bytecode | `**/__pycache__`, `*.py[cod]`, `*.pyc` | Generated at import time; not portable |
| IDE metadata | `.idea/`, `.vscode` | Editor-specific; varies per developer |
| macOS artifacts | `**/.DS_Store`, `._*`, `.Spotlight-V100`, `.Trashes` | Finder and Spotlight metadata |
| Windows artifacts | `Desktop.ini`, `Thumbs.db` | Shell thumbnail cache |
| Temporary files | `*.swp`, `*.swa`, `*.swo` | Vim swap files |
| Git merge artifacts | `*.orig` | Left behind by three-way merge conflicts |
| Virtual environment | `venv` | Created locally by each developer |
| Log directories | `**/logs/` | Runtime output, not source |

The `**/logs/` rule in the root file uses the double-star glob to match any `logs` directory at any depth. Module-level files refine this further with `.gitkeep` exceptions (see below).

Sources: [.gitignore:1-43]()

---

## Module-Level Exclusions

### MADDPG\_Continous

[MADDPG_Continous/.gitignore:1-18]() adds three module-specific exclusion categories:

| Pattern | What it excludes |
|---|---|
| `**/maddpg_models/` | Entire model checkpoint directory tree |
| `*.pth` | Any stray PyTorch weight files |
| `**/data/*` | Contents of data directories |
| `**/logs/*` | Contents of log directories |

All three directories (`maddpg_models`, `data`, `logs`) are excluded by content, not by name, so their directory entries survive in the repository via the `.gitkeep` mechanism described in the next section.

Sources: [MADDPG_Continous/.gitignore:1-18]()

### MATD3\_Continous

[MATD3_Continous/.gitignore:1-11]() handles two artifact categories specific to MATD3:

| Pattern | What it excludes |
|---|---|
| `plot/matd3_data/**` | CSV training curve data written during training |
| `models/matd3_models/*` | All timestamp-named checkpoint subdirectories |

**Exception: preserved pretrained checkpoint**

MATD3 ships a pretrained model for zero-configuration evaluation. The gitignore uses negation rules to carve that single checkpoint out of the blanket exclusion:

```
models/matd3_models/*
!models/matd3_models/2025-09-21_19-46/
!models/matd3_models/2025-09-21_19-46/**
```

This means every checkpoint directory that training produces is untracked, but the `2025-09-21_19-46` directory and all its `.pth` weight files are committed and tracked. All other timestamp directories generated by new training runs remain invisible to Git.

Sources: [MATD3_Continous/.gitignore:1-11]()

---

## The `.gitkeep` Convention

Training scripts write output into subdirectories (`maddpg_models/`, `data/`, `logs/`) that must exist at runtime but that contain no committed files. Git does not track empty directories natively. The repository resolves this by placing a zero-byte sentinel file named `.gitkeep` inside each directory, then using negation rules in the relevant `.gitignore` to protect it from exclusion.

**Pattern used in `MADDPG_Continous/.gitignore`:**

```
**/maddpg_models/        ← exclude everything in this tree
!**/maddpg_models/.gitkeep   ← but keep the placeholder
```

The same pattern is repeated for `data/` and `logs/`.

**Effect of `.gitkeep` sentinel files**

```mermaid
flowchart LR
  A["directory exists in repo\n(tracked via .gitkeep)"]
  B["training script runs"]
  C["output files written\n(*.pth, *.csv, log lines)"]
  D["git status: output files\nappear as untracked"]
  E["git ignores them via\n.gitignore patterns"]

  A --> B --> C --> D --> E
```

Sources: [MADDPG_Continous/.gitignore:1-18]()

---

## Artifact Classification Summary

The diagram below maps the major generated artifact types to the gitignore layer that handles them.

```mermaid
graph LR
  subgraph "Root .gitignore"
    pycode["Python bytecode\n(**/__pycache__, *.pyc)"]
    idefiles["IDE configs\n(.idea/, .vscode)"]
    osfiles["OS metadata\n(.DS_Store, Thumbs.db)"]
    logsroot["Log dirs\n(**/logs/)"]
    venvroot["Virtual env\n(venv/)"]
  end

  subgraph "MADDPG_Continous/.gitignore"
    pth_m["Model weights\n(*.pth)"]
    modeldir_m["Checkpoint dirs\n(**/maddpg_models/)"]
    datadir_m["Data dirs\n(**/data/*)"]
    logsmod_m["Module logs\n(**/logs/*)"]
  end

  subgraph "MATD3_Continous/.gitignore"
    plotdata["Training curves\n(plot/matd3_data/**)"]
    modeldir_t["Checkpoint dirs\n(models/matd3_models/*)"]
    pretrained["Preserved checkpoint\n(2025-09-21_19-46/)"]
  end

  modeldir_t -->|"exception via !"| pretrained
```

Sources: [.gitignore:1-43](), [MADDPG_Continous/.gitignore:1-18](), [MATD3_Continous/.gitignore:1-11]()

---

## CHANGELOG.md Structure

The file [.github/CHANGELOG.md:1-49]() doubles as both a human-readable history and a machine-readable input for the release workflow. It is divided into two sections using HTML comment markers:

| Section marker | Purpose |
|---|---|
| `<!-- RELEASE:START -->` | Begin of block read by `pack-folders.yml` |
| `<!-- RELEASE:END -->` | End of block; content above this is injected into GitHub Release notes |
| Below `<!-- RELEASE:END -->` | Archive section; not consumed by automation |

Entries within the automated section use anchor tags (`<a id="...">`) that follow a naming convention of `type-description-YYYYMMDD`, enabling deep-linking to individual changelog entries.

The workflow in `.github/workflows/pack-folders.yml` uses an `awk` block [.github/workflows/pack-folders.yml:125-130]() to extract only the `RELEASE:START`/`RELEASE:END` delimited block, prepends a version header from `${{ github.ref_name }}`, and attaches it to the GitHub Release body. For full details of how the release workflow consumes this file, see [Release Management and Packaging](#7.1).

Sources: [.github/CHANGELOG.md:1-49](), [.github/workflows/pack-folders.yml:106-153]()