<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 1 Overview · fetched 2026-12-07 -->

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

