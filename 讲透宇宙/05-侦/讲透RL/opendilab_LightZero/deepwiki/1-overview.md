<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LightZero.png](LightZero.png)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/algo_overview/alphazero_overview.pdf](assets/algo_overview/alphazero_overview.pdf)
- [assets/algo_overview/mcts_overview.pdf](assets/algo_overview/mcts_overview.pdf)
- [assets/contributor_tutorial.pdf](assets/contributor_tutorial.pdf)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



LightZero is a lightweight, efficient, and easy-to-understand open-source algorithm toolkit that combines Monte Carlo Tree Search (MCTS) with Deep Reinforcement Learning (RL). This document provides a comprehensive overview of the LightZero framework, its architecture, key components, and their relationships.

Sources: [README.md:34-34](), [README.md:57-61]()

## Purpose and Key Features

LightZero aims to **promote the standardization of the MCTS+RL algorithm family** to accelerate related research and applications. It provides a unified framework for state-of-the-art algorithms, allowing for fair benchmarking and comparison.

The key features of LightZero include:

1.  **Lightweight**: Integrates multiple MCTS algorithm families (AlphaZero, MuZero, etc.) into a single, cohesive framework capable of solving diverse decision-making problems. [README.md:103-103]()
2.  **Efficient**: Employs mixed heterogeneous computing programming to optimize the most computationally expensive segments of MCTS, particularly the tree search operations. [README.md:105-105]()
3.  **Easy-to-understand**: Provides detailed documentation, algorithm framework diagrams, function call graphs, and network structure diagrams to help users locate critical code. [README.md:107-107]()

Sources: [README.md:57-64](), [README.md:101-107]()

## Framework Architecture

### High-Level System Architecture

LightZero is built upon the [DI-engine](https://github.com/opendilab/DI-engine) framework and extends it with specialized MCTS capabilities.

```mermaid
graph TD
    subgraph "Core_Components"
        Model["Model (lzero.model)"]
        Policy["Policy (lzero.policy)"]
        MCTS["MCTS (lzero.mcts)"]
        Buffer["Game Buffer (lzero.worker)"]
    end

    subgraph "Algorithms"
        AZ["AlphaZero"]
        MZ["MuZero"]
        EZ["EfficientZero"]
        SMZ["Stochastic MuZero"]
        GMZ["Gumbel MuZero"]
        UZ["UniZero"]
        RZ["ReZero"]
    end

    subgraph "Infrastructure"
        Worker["Collector & Evaluator"]
        Env["zoo (Environment Registry)"]
        EntryPoint["Entry Points (lzero.entry)"]
        Config["Config System"]
    end

    EntryPoint --> Policy
    EntryPoint --> Worker
    EntryPoint --> Env
    
    Worker --> MCTS
    Worker --> Buffer
    
    Policy --> Model
    Policy --> MCTS
    
    AZ --> Policy
    MZ --> Policy
    EZ --> Policy
    SMZ --> Policy
    GMZ --> Policy
    UZ --> Policy
    RZ --> Policy

    Env --> Worker
```

Sources: [README.md:109-123](), [setup.py:109-114]()

### Core Modules

The framework is organized into three primary technical tiers:

1.  **Model**: Defines the neural network architectures. This includes the `__init__` for structure definition and `forward` for computation. In MCTS+RL, models typically include representation, dynamics, and prediction components. [README.zh.md:110-111]()
2.  **Policy**: Orchestrates the interaction between the network and the environment. It manages the three core RL phases: training (`learn`), data collection (`collect`), and agent assessment (`evaluate`). [README.zh.md:113-114]()
3.  **MCTS**: Implements the search tree logic. LightZero provides two versions: a Python-based implementation (`ptree`) for flexibility and a C++-based implementation (`ctree`) for high-performance simulation. [README.zh.md:116-118]()

Sources: [README.zh.md:108-118](), [README.md:109-128]()

## Algorithm Ecosystem

LightZero implements an evolving family of MCTS-based algorithms, ranging from the foundational AlphaZero to recent advancements like UniZero and ScaleZero.

### Algorithm Hierarchy and Evolution

The following diagram maps the relationships between the implemented algorithms and their specific code entities.

```mermaid
flowchart TD
    MCTS["MCTS Engine (ptree/ctree)"]
    
    MCTS --> AZ["AlphaZero"]
    MCTS --> MZ["MuZero"]
    
    AZ --> |"Board Games"| AZP["AlphaZeroPolicy"]
    
    MZ --> |"Learned Dynamics"| MZP["MuZeroPolicy"]
    MZP --> EZP["EfficientZeroPolicy"]
    MZP --> SMZP["StochasticMuZeroPolicy"]
    MZP --> GMZP["GumbelMuZeroPolicy"]
    
    EZP --> |"Continuous Actions"| SEZP["SampledEfficientZeroPolicy"]
    
    MZP --> |"Transformer World Model"| UZP["UniZeroPolicy"]
    UZP --> RZP["ReZeroPolicy"]
    
    subgraph "lzero/policy"
        AZP
        MZP
        EZP
        SMZP
        GMZP
        SEZP
        UZP
        RZP
    end
```

Sources: [README.md:129-131](), [CHANGELOG.md:41-42](), [README.md:40-43]()

### Algorithm Capabilities Matrix

| Algorithm | World Model | Continuous Action | Stochastic Env | Planning Type |
| :--- | :--- | :--- | :--- | :--- |
| **AlphaZero** | No (Env Provided) | No | No | MCTS |
| **MuZero** | MLP/Conv | No | No | MCTS |
| **EfficientZero** | MLP/Conv + LSTM | No | No | MCTS + Value Prefix |
| **Stochastic MuZero**| MLP/Conv | No | **Yes** | MCTS + Chance Nodes |
| **Gumbel MuZero** | MLP/Conv | No | No | Gumbel MCTS |
| **UniZero** | **Transformer** | **Yes** | No | Transformer-based |
| **ReZero** | Transformer | **Yes** | No | Reanalyze-enhanced |

Sources: [README.md:135-146](), [CHANGELOG.md:1-11]()

## Training and Data Flow

The training pipeline is designed for both single-machine and distributed (DDP) execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Collection["Experience Collection"]
        Storage["Experience Replay"]
        Learning["Network Optimization"]
    end

    subgraph "Code Entity Space"
        Collector["lzero.worker.MuZeroCollector"]
        Buffer["lzero.worker.MuZeroGameBuffer"]
        Learner["lzero.policy.MuZeroPolicy._forward_learn"]
    end

    Collection -.-> Collector
    Storage -.-> Buffer
    Learning -.-> Learner

    Collector --> |"GameSegment"| Buffer
    Buffer --> |"Batch Sample"| Learner
    Learner --> |"Updated Weights"| Collector
```

Sources: [README.md:123-128](), [CHANGELOG.md:123-124](), [CHANGELOG.md:59-59]()

## Environment Support

LightZero supports a vast "zoo" of environments categorized by their complexity and action spaces.

*   **Board Games**: TicTacToe, Gomoku, Connect4, Chess, Go. [zoo/README.md:9-13]()
*   **Classic Control**: CartPole, Pendulum, MountainCar. [zoo/README.md:15-17]()
*   **Atari**: Support for the Atari 2600 suite (57 games). [zoo/README.md:20-20]()
*   **Continuous Control**: MuJoCo, DeepMind Control (DMC), Box2D (BipedalWalker). [zoo/README.md:19-24]()
*   **Advanced**: Jericho (Text-based), MetaDrive (Driving), MiniGrid. [zoo/README.md:22-28]()

Sources: [zoo/README.md:7-32](), [CHANGELOG.md:2-5]()

## Installation and Technical Stack

LightZero is built for **PyTorch** and leverages **Cython** and **C++** for performance-critical components.

*   **Core**: PyTorch. [README.md:57-57]()
*   **Performance**: Cython extensions for MCTS. [setup.py:18-19](), [setup.py:85-92]()
*   **OS Support**: Linux, macOS, and Windows (limited). [setup.py:52-59](), [setup.py:134-136]()
*   **Python Version**: >= 3.7. [setup.py:119-119]()

Sources: [setup.py:1-144](), [lzero/config/meta.py:1-20]()

---

