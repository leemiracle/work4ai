<!-- source: DeepWiki mcp.deepwiki.com · repo rlworkgroup/garage · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/ci-release-2021.03.yml](.github/workflows/ci-release-2021.03.yml)
- [.mdlrc](.mdlrc)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)

</details>



Garage is a toolkit for developing and evaluating reinforcement learning algorithms, accompanied by a comprehensive library of state-of-the-art implementations built using that toolkit. It provides a modular, flexible framework for RL research with support for multiple deep learning frameworks and a wide range of algorithms.

This document provides a high-level overview of the garage framework, its architecture, components, and capabilities. For installation instructions, see [Installation](#1.1). For getting started with experiments, see [Quick Start Guide](#1.2).

## Key Features

Garage offers a variety of features that make it a powerful tool for RL research:

- Modular design for composable neural network models, policies, and value functions
- High-performance samplers for efficient data collection
- Support for multiple frameworks (PyTorch, TensorFlow, and NumPy)
- Comprehensive experiment management with logging and reproducibility tools
- Extensive algorithm library covering various RL paradigms
- Built-in support for popular environment suites (OpenAI Gym, MuJoCo, etc.)
- Reproducible experiment snapshots and resuming

Sources: [README.md:9-26](), [docs/index.md:3-8]()

## System Architecture

Garage is designed with modularity and extensibility in mind. Here's a high-level view of the system architecture:

```mermaid
graph TD
    subgraph "Core Components"
        Trainer["Trainer/TFTrainer"] --> Experiment["Experiment System"]
        Trainer --> Algo["RL Algorithms"]
        Trainer --> Sampler["Samplers"]
        Experiment --> wrap_experiment["@wrap_experiment"]
        Experiment --> Snapshotter["Snapshotter"]
        
        Algo --> ValueFunc["Value Functions"]
        Algo --> Policy["Policies"]
        Algo --> ReplayBuffer["Replay Buffers"]
        
        Sampler --> LocalSampler["LocalSampler"]
        Sampler --> RaySampler["RaySampler"]
        Sampler --> Worker["Worker Interface"]
    end
    
    subgraph "Environments"
        Env["Environment Interface"] --> GymEnv["GymEnv"]
        Env --> BulletEnv["BulletEnv"]
        Env --> MetaWorldEnv["MetaWorldEnv"]
    end
    
    subgraph "Data Structures"
        TimeStep["TimeStep"]
        EpisodeBatch["EpisodeBatch"]
        TimeStepBatch["TimeStepBatch"]
    end
    
    Trainer --> EpisodeBatch
    Sampler --> EpisodeBatch
    Worker --> Env
    Policy --> Env
```

Sources: [README.md:13-26]()

The core architecture consists of several key systems:

1. **Experiment System**: Manages experiment execution, logging, and reproducibility
2. **Trainer**: Coordinates the training process between algorithms and samplers
3. **Samplers**: Collect experience from environments
4. **Algorithms**: Implement RL methods using experiences to update policies
5. **Environments**: Interface with reinforcement learning environments
6. **Policies & Value Functions**: Represent agent behaviors and value estimations

For more details about specific components, see [Core Architecture](#2).

## Framework Support

Garage supports multiple frameworks for implementing RL algorithms:

```mermaid
graph LR
    subgraph "Framework Support"
        garage["garage"] --> np["garage.np"]
        garage --> tf["garage.tf"]
        garage --> torch["garage.torch"]
        
        np --> np_algos["NumPy Algorithms<br>CEM, CMAES"]
        tf --> tf_algos["TensorFlow Algorithms<br>VPG, PPO, TRPO, DDPG, etc."]
        torch --> torch_algos["PyTorch Algorithms<br>VPG, PPO, TRPO, SAC, etc."]
    end
```

Sources: [README.md:90-108]()

- **PyTorch** (`garage.torch`): Modern implementation supporting most algorithms
- **TensorFlow** (`garage.tf`): Implementation of various algorithms
- **NumPy** (`garage.np`): Framework-independent algorithms that don't require deep learning

## Supported Algorithms

Garage implements a wide range of reinforcement learning algorithms across different categories:

| Category | Algorithms | Frameworks |
|----------|------------|------------|
| **On-Policy** | REINFORCE (VPG), TRPO, PPO, TNPG, NPO, REPS | PyTorch, TensorFlow |
| **Off-Policy** | DQN, DDPG, TD3, SAC | PyTorch, TensorFlow |
| **Meta-RL** | MAML, RL², PEARL | PyTorch, TensorFlow |
| **Multi-Task** | MT-PPO, MT-TRPO, MT-SAC | PyTorch, TensorFlow |
| **Evolutionary** | CEM, CMA-ES | NumPy |
| **Imitation Learning** | Behavioral Cloning | PyTorch |

Sources: [README.md:61-88]()

## Algorithm Hierarchy

Algorithms in garage are organized in a hierarchical structure:

```mermaid
graph TD
    RLAlgorithm["RLAlgorithm"] --> OnPolicy["On-Policy Algorithms"]
    RLAlgorithm --> OffPolicy["Off-Policy Algorithms"]
    RLAlgorithm --> MetaRL["Meta-RL Algorithms"]
    RLAlgorithm --> Evolutionary["Evolutionary Algorithms"]
    
    OnPolicy --> VPG["VPG/REINFORCE"]
    OnPolicy --> PPO["PPO"]
    OnPolicy --> TRPO["TRPO"]
    
    OffPolicy --> DQN["DQN"]
    OffPolicy --> DDPG["DDPG"]
    OffPolicy --> TD3["TD3"]
    OffPolicy --> SAC["SAC"]
    
    MetaRL --> MAML["MAML"]
    MetaRL --> RL2["RL²"]
    MetaRL --> PEARL["PEARL"]
    
    Evolutionary --> CEM["CEM"]
    Evolutionary --> CMAES["CMA-ES"]
```

Sources: [README.md:61-88](), [docs/user/algo_ppo.md](), [docs/user/algo_trpo.md](), [docs/user/algo_vpg.md](), [docs/user/algo_sac.md]()

## Experiment Workflow

A typical garage experiment follows this workflow:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Exp as "Experiment System"
    participant Trainer as "Trainer"
    participant Algo as "Algorithm"
    participant Sampler as "Sampler"
    participant Env as "Environment"
    
    User->>Exp: @wrap_experiment
    Exp->>Trainer: create
    User->>Trainer: setup(algo, env)
    User->>Trainer: train(n_epochs)
    
    loop For each epoch
        Trainer->>Sampler: obtain_samples()
        Sampler->>Env: rollout policies
        Env-->>Sampler: experiences
        Sampler-->>Trainer: EpisodeBatch
        Trainer->>Algo: train_once(episodes)
        Algo->>Algo: update policy/value
        Trainer->>Trainer: log metrics
    end
    
    Trainer-->>User: Results
```

Sources: [README.md:37-48]()

The framework simplifies the experiment workflow through:

1. **Experiment definition**: Using the `@wrap_experiment` decorator to set up the experiment environment
2. **Trainer setup**: Configuring the trainer with an algorithm and environment
3. **Training execution**: Running the training loop, which handles:
   - Sample collection from environments
   - Policy/value function updates via the algorithm
   - Logging and metrics tracking
   - Periodic snapshots for experiment resumption

## Core Components

### Trainers

Trainers manage the main training loop, coordinating between algorithms, samplers, and logging:

- `Trainer`: Base trainer class for PyTorch algorithms
- `TFTrainer`: Trainer for TensorFlow algorithms

These handle the orchestration of training iterations, evaluation, and experiment state management.

### Samplers

Samplers are responsible for collecting experiences from environments:

- `LocalSampler`: Collects samples serially on a single process
- `RaySampler`: Distributes sampling across multiple processes using Ray
- `MultiprocessingSampler`: Parallel sampling using Python's multiprocessing

### Algorithms

Algorithms implement specific RL methods that update policies based on collected experiences:

- **Policy Gradient**: VPG, TRPO, PPO
- **Q-Learning**: DQN, DDQN
- **Actor-Critic**: DDPG, TD3, SAC
- **Meta-Learning**: MAML, RL², PEARL
- **Evolutionary**: CEM, CMA-ES

### Policies

Policies represent the agent's decision-making mechanism:

- `Policy`: Base class for all policies
- `StochasticPolicy`: Policies that output probability distributions
- `DeterministicPolicy`: Policies that output deterministic actions
- Various specialized policies for different frameworks and algorithms

### Value Functions

Value functions estimate expected returns or advantages:

- `ValueFunction`: Base class for value functions
- `QFunction`: Estimates action-value (Q-value)
- Various implementations for different algorithms and frameworks

## Reproducibility

Garage emphasizes reproducible research through:

- Global random seed management
- Comprehensive experiment logging
- Environment state snapshotting
- Experiment resumption capabilities
- Standardized benchmarking tools

For details on ensuring experiment reproducibility, see [Ensure Your Experiments Are Reproducible](#user/ensure_your_experiments_are_reproducible).

Sources: [README.md:116-134]()

## Getting Started

To install garage:

```
pip install --user garage
```

You can run the included examples to get familiar with the framework:

```
garage examples
```

For more detailed instructions, see the [Installation](#1.1) and [Quick Start Guide](#1.2) pages.

Sources: [README.md:31-48]()

---

