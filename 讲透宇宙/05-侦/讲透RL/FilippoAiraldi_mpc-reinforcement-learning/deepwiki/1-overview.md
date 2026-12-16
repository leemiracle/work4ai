<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/mpcrl/__init__.py](src/mpcrl/__init__.py)
- [src/mpcrl/wrappers/agents/__init__.py](src/mpcrl/wrappers/agents/__init__.py)
- [src/mpcrl/wrappers/envs/__init__.py](src/mpcrl/wrappers/envs/__init__.py)

</details>



This document provides a high-level introduction to the `mpcrl` library, explaining its purpose, core concepts, and system architecture. For detailed information about specific components, see [Core Concepts](#2), [Agents](#3), [MPC Integration](#4), [Optimization](#5), [Utilities](#6), and [Wrappers](#7). For practical usage examples, see [Examples](#8).

## Purpose and Scope

The `mpcrl` library implements **Model Predictive Control-based Reinforcement Learning** (MPC-RL), a framework that combines Model Predictive Control with Reinforcement Learning for data-driven optimal control. The library provides agents that use parameterized MPC controllers as both policy providers and function approximators, learning optimal parameter values through interaction with environments.

## What is MPC-RL

MPC-RL merges two control methodologies:

- **Model Predictive Control (MPC)**: Uses a prediction model to forecast system behavior and compute optimal actions by solving optimization problems at each time step
- **Reinforcement Learning (RL)**: Learns optimal behavior through trial-and-error interaction with environments

In MPC-RL, a parameterized MPC controller serves dual roles:
1. **Policy Provider**: Generates actions given current states
2. **Function Approximator**: Provides state value functions `V(s)` and action value functions `Q(s,a)` through its optimization structure

The RL algorithm continuously updates the MPC parameters (objective weights, model matrices, constraints) to improve performance based on observed rewards and costs.

**MPC-RL Framework Conceptual Flow**

```mermaid
graph TB
    Environment["Environment<br/>(Gymnasium.Env)"]
    MPC["Parameterized MPC<br/>Controller"]
    RLAlgorithm["RL Algorithm<br/>(Q-learning, DPG)"]
    
    Environment -->|"state s_k"| MPC
    MPC -->|"action a_k"| Environment
    Environment -->|"reward r_k"| RLAlgorithm
    MPC -->|"V(s), Q(s,a)"| RLAlgorithm
    RLAlgorithm -->|"parameter updates θ"| MPC
    
    subgraph "MPC Dual Role"
        MPC -->|"Policy"| PolicyRole["π(s) → a"]
        MPC -->|"Value Functions"| ValueRole["V(s), Q(s,a)"]
    end
```

Sources: [README.md:27-56](), [docs/index.rst:15-38](), [src/mpcrl/__init__.py:1-4]()

## Library Architecture

The `mpcrl` library implements this framework through several interconnected systems:

**Core System Architecture**

```mermaid
graph TB
    subgraph "Agent Layer"
        LstdQLearningAgent["LstdQLearningAgent"]
        LstdDpgAgent["LstdDpgAgent"] 
        GlobOptLearningAgent["GlobOptLearningAgent"]
    end
    
    subgraph "Core Components"
        LearnableParametersDict["LearnableParametersDict"]
        ExperienceReplay["ExperienceReplay"]
        UpdateStrategy["UpdateStrategy"]
        WarmStartStrategy["WarmStartStrategy"]
    end
    
    subgraph "Exploration System"
        ExplorationStrategy["ExplorationStrategy"]
        EpsilonGreedyExploration["EpsilonGreedyExploration"]
        OrnsteinUhlenbeckExploration["OrnsteinUhlenbeckExploration"]
    end
    
    subgraph "Optimization System"
        GradientBasedOptimizer["GradientBasedOptimizer"]
        Adam["Adam"]
        NewtonMethod["NewtonMethod"]
        GradientDescent["GradientDescent"]
    end
    
    subgraph "MPC Integration"
        MpcController["csnlp.wrappers.Mpc<br/>(External)"]
        CasADiSolver["CasADi/IPOPT<br/>(External)"]
    end
    
    subgraph "Environment Integration"
        GymnasiumEnv["gymnasium.Env<br/>(External)"]
        MonitorEpisodes["MonitorEpisodes"]
        MonitorInfos["MonitorInfos"]
    end
    
    LstdQLearningAgent --> LearnableParametersDict
    LstdQLearningAgent --> ExperienceReplay
    LstdQLearningAgent --> UpdateStrategy
    LstdQLearningAgent --> ExplorationStrategy
    LstdQLearningAgent --> GradientBasedOptimizer
    LstdQLearningAgent --> MpcController
    
    LstdDpgAgent --> LearnableParametersDict
    LstdDpgAgent --> ExperienceReplay
    LstdDpgAgent --> ExplorationStrategy
    LstdDpgAgent --> GradientBasedOptimizer
    LstdDpgAgent --> MpcController
    
    GlobOptLearningAgent --> LearnableParametersDict
    GlobOptLearningAgent --> MpcController
    
    MpcController --> WarmStartStrategy
    MpcController --> CasADiSolver
    
    GradientBasedOptimizer --> Adam
    GradientBasedOptimizer --> NewtonMethod
    GradientBasedOptimizer --> GradientDescent
    
    GymnasiumEnv --> MonitorEpisodes
    GymnasiumEnv --> MonitorInfos
```

Sources: [src/mpcrl/__init__.py:29-50](), [src/mpcrl/__init__.py:52-65]()

## Core Training Loop

The MPC-RL training process follows this sequence:

**Training Loop Sequence**

```mermaid
sequenceDiagram
    participant Env as "gymnasium.Env"
    participant Agent as "LstdQLearningAgent<br/>LstdDpgAgent"
    participant MPC as "csnlp.wrappers.Mpc"
    participant Optimizer as "GradientBasedOptimizer"
    participant Experience as "ExperienceReplay"
    
    Note over Env,Experience: Training Episode
    
    loop "Training Steps"
        Env->>Agent: "reset() → initial_state"
        
        loop "Episode Steps"
            Agent->>MPC: "state_value(state)"
            MPC->>Agent: "action, V(s)"
            Agent->>Env: "step(action)"
            Env->>Agent: "next_state, reward, done"
            
            Agent->>MPC: "action_value(state, action)"
            MPC->>Agent: "Q(s,a)"
            Agent->>Agent: "compute TD error"
            Agent->>Experience: "store(transition, gradients)"
            
            Agent->>Agent: "check update_strategy.can_update()"
            alt "Update Required"
                Agent->>Experience: "sample() → batch"
                Agent->>Agent: "compute parameter gradients"
                Agent->>Optimizer: "update(gradients)"
                Optimizer->>Agent: "updated parameters θ"
                Agent->>MPC: "update parameters θ"
            end
        end
    end
```

Sources: [README.md:222-274]()

## Key Components Summary

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Agents** | Implement RL algorithms using MPC as function approximation | `LstdQLearningAgent`, `LstdDpgAgent`, `GlobOptLearningAgent` |
| **Learnable Parameters** | Manage MPC parameters that are updated during learning | `LearnableParameter`, `LearnableParametersDict` |
| **Experience Replay** | Store and sample state transitions for off-policy learning | `ExperienceReplay` |
| **Exploration** | Add noise to actions for exploration during training | `EpsilonGreedyExploration`, `OrnsteinUhlenbeckExploration` |
| **Optimization** | Update learnable parameters using gradient-based methods | `Adam`, `NewtonMethod`, `GradientDescent` |
| **Update Strategies** | Control when parameter updates occur during training | `UpdateStrategy` |
| **Warm Start** | Initialize MPC solver states for robust optimization | `WarmStartStrategy` |
| **Wrappers** | Extend agent and environment functionality | `Log`, `Evaluate`, `MonitorEpisodes` |

## Dependencies and Integration

The library builds on several key external packages:

- **[csnlp](https://casadi-nlp.readthedocs.io/)**: Provides `csnlp.wrappers.Mpc` class for MPC controller implementation and automatic differentiation
- **[CasADi](https://web.casadi.org/)**: Symbolic framework for optimization (used via csnlp)
- **[Gymnasium](https://gymnasium.farama.org/)**: Standard RL environment interface
- **[SciPy](https://scipy.org/)**: Scientific computing utilities
- **[Numba](https://numba.pydata.org/)**: JIT compilation for performance-critical code

**Integration with External Systems**

```mermaid
graph LR
    subgraph "mpcrl Library"
        Agents["RL Agents"]
        CoreComponents["Core Components"]
    end
    
    subgraph "External Dependencies"
        csnlp["csnlp.wrappers.Mpc"]
        CasADi["CasADi Optimization"]
        Gymnasium["gymnasium.Env"]
        SciPy["scipy"]
        Numba["numba"]
    end
    
    Agents --> csnlp
    csnlp --> CasADi
    Agents --> Gymnasium
    CoreComponents --> SciPy
    CoreComponents --> Numba
```

Sources: [pyproject.toml:27-33](), [requirements.txt:1-6]()

The library is designed for Python 3.9+ with active support and testing for Python 3.10-3.12. For installation instructions, see [Installation](#1.1).

Sources: [pyproject.toml:12](), [pyproject.toml:17-21]()

---

