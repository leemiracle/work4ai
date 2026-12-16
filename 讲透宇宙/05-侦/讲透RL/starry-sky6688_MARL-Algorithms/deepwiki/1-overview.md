<!-- source: DeepWiki mcp.deepwiki.com · repo starry-sky6688/MARL-Algorithms · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



The MARL-Algorithms repository provides a comprehensive implementation of various Multi-Agent Reinforcement Learning (MARL) algorithms, specifically designed for the StarCraft II micromanagement environment (SMAC). This document introduces the repository, its purpose, supported algorithms, and high-level architecture.

For installation instructions, see [Installation and Requirements](#1.1). For detailed command-line arguments, see [Command-line Arguments](#1.2).

## Purpose and Scope

The repository implements state-of-the-art MARL algorithms in PyTorch to solve cooperative multi-agent tasks in the StarCraft II environment. It provides a flexible framework for training, evaluating, and comparing different MARL approaches with a focus on decentralized micromanagement scenarios.

Sources: [README.md:3-12]()

## Supported Algorithms

The repository implements the following algorithms:

| Algorithm | Type | Description | Paper |
|-----------|------|-------------|-------|
| IQL | Value-Based | Independent Q-Learning | [1511.08779](https://arxiv.org/abs/1511.08779) |
| VDN | Value-Decomposition | Value-Decomposition Networks | [1706.05296](https://arxiv.org/abs/1706.05296) |
| QMIX | Value-Decomposition | Monotonic Value Function Factorisation | [1803.11485](https://arxiv.org/abs/1803.11485) |
| QTRAN | Value-Decomposition | Learning to Factorize with Transformation | [1905.05408](https://arxiv.org/abs/1905.05408) |
| COMA | Policy Gradient | Counterfactual Multi-Agent Policy Gradients | [1705.08926](https://arxiv.org/abs/1705.08926) |
| MAVEN | Hierarchical | Multi-Agent Variational Exploration | [1910.07483](https://arxiv.org/abs/1910.07483) |
| CommNet | Communication | Learning Multiagent Communication with Backpropagation | [1605.07736](https://arxiv.org/abs/1605.07736) |
| G2ANet | Communication | Multi-Agent Game Abstraction via Graph Attention Network | [1911.10715](https://arxiv.org/abs/1911.10715) |
| REINFORCE | Policy Gradient | Used with CommNet and G2ANet | - |
| Central-V | Policy Gradient | Used with CommNet and G2ANet | - |

Note: CommNet and G2ANet require external training algorithms like Central-V or REINFORCE to function.

Sources: [README.md:3-22](), [README.md:54-54]()

## System Architecture

The system follows a modular architecture with clear separation between environment interaction, agent logic, and algorithm implementations.

### High-Level Architecture

```mermaid
graph TD
    A["main.py"] -->|"Entry Point"| B["StarCraft2Env"]
    A -->|"Configures"| C["common/arguments.py"]
    A -->|"Creates"| D["Runner"]
    
    D -->|"Orchestrates Training"| E["Agents/CommAgents"]
    D -->|"Collects Experience"| F["RolloutWorker/CommRolloutWorker"]
    D -->|"Stores Experience"| G["ReplayBuffer"]
    
    F -->|"Interacts with"| B
    F -->|"Gets Actions from"| E
    
    E -->|"Uses"| H["Policy Implementations"]
    
    H -->|"Value-Based"| H1["VDN/QMIX/IQL/QTRAN"]
    H -->|"Policy-Gradient"| H2["COMA/REINFORCE"]
    H -->|"Communication"| H3["CommNet/G2ANet"]
    H -->|"Hierarchical"| H4["MAVEN"]
    
    C -->|"Configures"| H
    C -->|"Configures"| E
    C -->|"Configures"| F
```

The main components of the system are:

1. **Entry Point**: `main.py` initializes the environment, processes command-line arguments, and creates the training runner.
2. **Environment**: StarCraft2Env provides the interface to the StarCraft II game.
3. **Runner**: Orchestrates the training and evaluation processes.
4. **Agents**: Handle agent-level logic and policy execution.
5. **RolloutWorker**: Collects experience by running episodes in the environment.
6. **ReplayBuffer**: Stores experiences for training.
7. **Policy Implementations**: The core algorithms that learn and make decisions.

Sources: [main.py:1-39]()

### Training Workflow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Args as "arguments.py"
    participant Env as "StarCraft2Env"
    participant Runner as "Runner"
    participant RW as "RolloutWorker"
    participant Agents as "Agents"
    participant Buffer as "ReplayBuffer"

    Main->>Args: Get configuration
    Main->>Env: Initialize environment
    Main->>Runner: Create Runner(env, args)
    
    loop Training Loop
        Runner->>RW: Generate episodes
        RW->>Env: Reset environment
        RW->>Agents: Get actions
        RW->>Env: Execute actions
        RW->>Buffer: Store experiences
        Runner->>Agents: Train on batches from Buffer
        Runner->>Agents: Evaluate periodically
    end
```

This diagram illustrates the training workflow:
1. Initialization of environment and configuration
2. Creation of the Runner component
3. Training loop where episodes are generated, experiences are collected and stored, and the agents are trained
4. Periodic evaluation to measure performance

Sources: [main.py:6-39]()

## Algorithm Relationships

```mermaid
graph TD
    A["MARL Algorithms"] --> B["Value-Based"]
    A --> C["Policy Gradient"]
    A --> D["Communication-Based"]
    A --> E["Hierarchical"]
    
    B --> B1["Independent Learning"]
    B --> B2["Value Decomposition"]
    
    B1 --> B1a["IQL"]
    
    B2 --> B2a["VDN"]
    B2 --> B2b["QMIX"]
    B2 --> B2c["QTRAN-base"]
    B2 --> B2d["QTRAN-alt"]
    
    C --> C1["COMA"]
    C --> C2["REINFORCE"]
    C --> C3["Central-V"]
    
    D --> D1["CommNet"]
    D --> D2["G2ANet"]
    
    D1 -.->|"Can be trained with"| C2
    D1 -.->|"Can be trained with"| C3
    D1 -.->|"Can be trained with"| C1
    
    D2 -.->|"Can be trained with"| C2
    D2 -.->|"Can be trained with"| C3
    D2 -.->|"Can be trained with"| C1
    
    E --> E1["MAVEN"]
```

This diagram shows the relationships between different algorithms implemented in the repository. The algorithms are categorized into:
- Value-Based methods (IQL, VDN, QMIX, QTRAN)
- Policy Gradient methods (COMA, REINFORCE, Central-V)
- Communication-Based methods (CommNet, G2ANet)
- Hierarchical methods (MAVEN)

Note that Communication-Based methods need to be paired with a training algorithm like REINFORCE, Central-V, or COMA.

Sources: [README.md:3-10](), [README.md:54-54]()

## Basic Usage

The repository can be used for both training and evaluation:

```shell
# For training with QMIX on map 3m
python main.py --map=3m --alg=qmix

# For evaluation only
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True
```

For communication-based algorithms, specify both the communication method and the training algorithm:

```shell
# Using CommNet with REINFORCE
python main.py --map=3m --alg=reinforce+commnet

# Using G2ANet with Central-V
python main.py --map=3m --alg=central_v+g2anet
```

For comprehensive usage instructions, see [Usage Guide](#6) and its subpages.

Sources: [README.md:48-58](), [main.py:6-39]()

## Repository Organization

The repository is organized as follows:

- **Main Components**:
  - `main.py`: Entry point for training and evaluation
  - `runner.py`: Orchestrates the training and evaluation processes
  - `agent.py` and `comm_agent.py`: Agent implementations
  - `rollout.py` and `comm_rollout.py`: Episode generation and experience collection

- **Algorithm Implementations**:
  - Value-based methods (VDN, QMIX, IQL, QTRAN)
  - Policy gradient methods (COMA, REINFORCE)
  - Communication methods (CommNet, G2ANet)
  - Hierarchical methods (MAVEN)

- **Common Components**:
  - `common/arguments.py`: Command-line argument processing
  - `common/utils.py`: Utility functions
  - `common/replay_buffer.py`: Experience storage for training

For detailed explanations of specific components, see [System Architecture](#2).

Sources: [main.py:1-39](), [README.md:3-22]()

## Next Steps

To get started with the MARL-Algorithms repository:

1. Follow the [Installation and Requirements](#1.1) guide to set up your environment
2. Understand the available [Command-line Arguments](#1.2) for configuration
3. Learn about the [System Architecture](#2) and [Training Pipeline](#2.1)
4. Experiment with different [Algorithms](#5) on various StarCraft II maps

For practical examples, see [Training Models](#6.1) and [Evaluating Models](#6.2).

---

