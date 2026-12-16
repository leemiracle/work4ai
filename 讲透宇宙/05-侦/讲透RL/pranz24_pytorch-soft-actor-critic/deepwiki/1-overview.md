<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [model.py](model.py)
- [sac.py](sac.py)

</details>



This document provides a high-level introduction to the PyTorch implementation of Soft Actor-Critic (SAC) located at https://github.com/pranz24/pytorch-soft-actor-critic. It explains what SAC is, what this repository provides, and how the major system components are organized and interact.

For specific implementation details, see: [Main Training Loop](#3) for orchestration logic, [SAC Agent](#4) for the learning algorithm, [Neural Network Models](#5) for function approximators, and [Configuration and Variants](#8) for the different SAC variants supported.

**Note**: This is an archived, unmaintained repository as stated in [README.md:1]().

## What is Soft Actor-Critic?

Soft Actor-Critic (SAC) is an off-policy deep reinforcement learning algorithm that combines maximum entropy reinforcement learning with actor-critic methods. The algorithm learns a stochastic policy that maximizes both expected return and entropy, promoting exploration while learning effective behaviors.

This implementation is based on two papers:
1. "Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor" (original SAC)
2. "Soft Actor-Critic Algorithms and Applications" (improved SAC with automatic temperature tuning)

**Sources**: [README.md:3-9]()

## Repository Scope

This repository provides three configurable variants of the SAC algorithm:

| Variant | Policy Type | Update Strategy | Configuration |
|---------|-------------|-----------------|---------------|
| **Standard SAC** | Gaussian (stochastic) | Soft target updates | `--policy Gaussian --tau 0.005 --target_update_interval 1` |
| **SAC with Hard Updates** | Gaussian (stochastic) | Hard target updates | `--policy Gaussian --tau 1 --target_update_interval 1000` |
| **Deterministic SAC** | Deterministic | Hard target updates | `--policy Deterministic --tau 1 --target_update_interval 1000` |

All variants support automatic entropy tuning via the `--automatic_entropy_tuning` flag, which dynamically adjusts the temperature parameter α during training.

**Sources**: [README.md:31-47](), [sac.py:28-42]()

## High-Level System Architecture

The system follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Entry Point"
        MainPy["main.py<br/>Training orchestration"]
    end
    
    subgraph "Core RL Components"
        SACClass["SAC class<br/>(sac.py)"]
        ModelsPy["Neural Networks<br/>(model.py)"]
        ReplayMem["ReplayMemory class<br/>(replay_memory.py)"]
    end
    
    subgraph "Supporting Utilities"
        UtilsPy["utils.py<br/>soft_update()<br/>hard_update()"]
    end
    
    subgraph "External Systems"
        GymEnv["gym.make()<br/>OpenAI Gym"]
        TBoard["SummaryWriter<br/>TensorBoard logging"]
    end
    
    MainPy -->|"instantiates"| SACClass
    MainPy -->|"instantiates"| ReplayMem
    MainPy -->|"creates"| GymEnv
    MainPy -->|"creates"| TBoard
    
    SACClass -->|"uses"| ModelsPy
    SACClass -->|"samples from"| ReplayMem
    SACClass -->|"calls"| UtilsPy
    
    MainPy -->|"env.step()"| GymEnv
    MainPy -->|"memory.push()"| ReplayMem
    MainPy -->|"writer.add_scalar()"| TBoard
```

**Sources**: [main.py:1-143](), [sac.py:1-139]()

## Core Components

### SAC Agent (sac.py)

The `SAC` class implements the core learning algorithm. It maintains:
- **Policy network**: Either `GaussianPolicy` or `DeterministicPolicy` [sac.py:28-42]()
- **Dual Q-networks**: Two `QNetwork` instances to mitigate overestimation bias [sac.py:22]()
- **Target Q-networks**: Soft-updated copies for stable learning [sac.py:25-26]()
- **Entropy coefficient**: Temperature parameter α (fixed or learned) [sac.py:14-33]()

Key methods:
- `select_action()`: Samples actions from the policy [sac.py:44-50]()
- `update_parameters()`: Performs gradient updates on all networks [sac.py:52-104]()
- `save_checkpoint()` / `load_checkpoint()`: Model persistence [sac.py:107-138]()

```mermaid
graph LR
    subgraph "SAC Class Components"
        Policy["self.policy<br/>(GaussianPolicy or<br/>DeterministicPolicy)"]
        Critic["self.critic<br/>(QNetwork)"]
        CriticTarget["self.critic_target<br/>(QNetwork)"]
        LogAlpha["self.log_alpha<br/>(learnable parameter)"]
    end
    
    subgraph "Optimizers"
        PolicyOpt["self.policy_optim<br/>(Adam)"]
        CriticOpt["self.critic_optim<br/>(Adam)"]
        AlphaOpt["self.alpha_optim<br/>(Adam)"]
    end
    
    PolicyOpt -.optimizes.-> Policy
    CriticOpt -.optimizes.-> Critic
    AlphaOpt -.optimizes.-> LogAlpha
    
    Critic -->|"soft_update() or<br/>hard_update()"| CriticTarget
```

**Sources**: [sac.py:9-139]()

### Neural Network Models (model.py)

The `model.py` module defines four neural network architectures:

| Class | Purpose | Input | Output | Lines |
|-------|---------|-------|--------|-------|
| `ValueNetwork` | State value function V(s) | State | Scalar value | [17-31]() |
| `QNetwork` | Dual Q-functions Q₁(s,a), Q₂(s,a) | State + Action | Two Q-values | [34-61]() |
| `GaussianPolicy` | Stochastic policy π(a\|s) | State | Mean, log_std | [64-112]() |
| `DeterministicPolicy` | Deterministic policy μ(s) | State | Action | [114-153]() |

All networks use:
- Two hidden layers with ReLU activation
- Xavier uniform initialization via `weights_init_()` [model.py:11-14]()
- Action rescaling to match environment bounds [model.py:76-84](), [model.py:125-133]()

```mermaid
graph TB
    subgraph "Policy Networks"
        GP["GaussianPolicy<br/>- forward(state) → mean, log_std<br/>- sample(state) → action, log_prob, mean<br/>- Uses reparameterization trick"]
        DP["DeterministicPolicy<br/>- forward(state) → mean<br/>- sample(state) → action + noise<br/>- Fixed exploration noise"]
    end
    
    subgraph "Value Networks"
        QN["QNetwork<br/>- forward(state, action) → q1, q2<br/>- Dual architecture for bias reduction<br/>- Concatenates state and action"]
        VN["ValueNetwork<br/>- forward(state) → value<br/>- Single output<br/>- Not used in main implementation"]
    end
    
    GP -->|"instantiated when<br/>--policy Gaussian"| SACAgent["SAC agent"]
    DP -->|"instantiated when<br/>--policy Deterministic"| SACAgent
    QN -->|"used for critic<br/>and critic_target"| SACAgent
```

**Sources**: [model.py:1-153]()

### Replay Memory (replay_memory.py)

The `ReplayMemory` class implements a circular buffer for storing experience tuples (state, action, reward, next_state, mask). It provides:
- `push()`: Adds new transitions
- `sample()`: Randomly samples batches for training
- `save_buffer()` / `load_buffer()`: Persistence (referenced but not shown in provided files)

**Sources**: Referenced in [main.py:9](), [main.py:66](), [main.py:106]()

### Utilities (utils.py)

The `utils.py` module provides network update functions:
- `soft_update(target, source, tau)`: Smoothly updates target networks: θ' ← τθ + (1-τ)θ' [sac.py:102]()
- `hard_update(target, source)`: Directly copies parameters: θ' ← θ [sac.py:26]()

**Sources**: [sac.py:5](), [sac.py:26](), [sac.py:102]()

## Training Loop Overview

The main training loop in [main.py:68-141]() follows this structure:

```mermaid
graph TD
    Init["Initialization<br/>- Parse arguments<br/>- Create gym environment<br/>- Instantiate SAC agent<br/>- Create ReplayMemory<br/>- Setup TensorBoard"]
    
    EpisodeStart["Episode Start<br/>state = env.reset()"]
    
    ActionSelect{"total_numsteps <<br/>start_steps<br/>(10000)?"}
    
    RandomAction["action = env.action_space.sample()"]
    PolicyAction["action = agent.select_action(state)"]
    
    EnvStep["next_state, reward, done = env.step(action)<br/>memory.push(...)"]
    
    BufferCheck{"len(memory) ><br/>batch_size?"}
    
    Update["for i in range(updates_per_step):<br/>    agent.update_parameters(memory, batch_size)<br/>    Log losses to TensorBoard"]
    
    EvalCheck{"Episode % 10 == 0<br/>and eval == True?"}
    
    Evaluate["Run 10 evaluation episodes<br/>with evaluate=True<br/>Log avg_reward"]
    
    Continue{"total_numsteps <<br/>num_steps?"}
    
    Init --> EpisodeStart
    EpisodeStart --> ActionSelect
    ActionSelect -->|"Yes"| RandomAction
    ActionSelect -->|"No"| PolicyAction
    RandomAction --> EnvStep
    PolicyAction --> EnvStep
    EnvStep --> BufferCheck
    BufferCheck -->|"Yes"| Update
    BufferCheck -->|"No"| Continue
    Update --> Continue
    Continue -->|"No (done)"| EvalCheck
    Continue -->|"Yes"| ActionSelect
    EvalCheck -->|"Yes"| Evaluate
    EvalCheck -->|"No"| EpisodeStart
    Evaluate --> EpisodeStart
```

**Sources**: [main.py:49-141]()

## Key Configuration Parameters

The system is configured via command-line arguments defined in [main.py:11-47](). Critical parameters include:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--env-name` | "HalfCheetah-v2" | OpenAI Gym environment |
| `--policy` | "Gaussian" | Policy type: Gaussian or Deterministic |
| `--gamma` | 0.99 | Discount factor γ |
| `--tau` | 0.005 | Target network smoothing coefficient τ |
| `--alpha` | 0.2 | Entropy temperature α |
| `--automatic_entropy_tuning` | False | Enable learned α |
| `--batch_size` | 256 | Training batch size |
| `--num_steps` | 1000000 | Total training steps |
| `--start_steps` | 10000 | Random exploration steps |
| `--target_update_interval` | 1 | Frequency of target updates |
| `--replay_size` | 1000000 | Replay buffer capacity |

For detailed configuration guidance, see [Configuration and Variants](#8).

**Sources**: [main.py:11-47](), [README.md:49-89]()

## System Data Flow

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant agent as "SAC.select_action()"
    participant env as "gym environment"
    participant memory as "ReplayMemory"
    participant update as "SAC.update_parameters()"
    
    Note over main,update: Training Step
    
    alt total_numsteps < start_steps
        main->>env: action_space.sample()
    else
        main->>agent: select_action(state, evaluate=False)
        agent->>main: action (from policy.sample())
    end
    
    main->>env: step(action)
    env->>main: next_state, reward, done
    main->>memory: push(state, action, reward, next_state, mask)
    
    alt len(memory) > batch_size
        loop updates_per_step times
            main->>memory: sample(batch_size)
            memory->>main: batch
            main->>update: update_parameters(memory, batch_size, updates)
            update->>update: Update critic networks
            update->>update: Update policy network
            update->>update: Update α if automatic_entropy_tuning
            update->>update: Soft/hard update target networks
            update->>main: losses
            main->>main: Log to TensorBoard
        end
    end
```

**Sources**: [main.py:78-108](), [sac.py:44-104]()

## Next Steps

- For installation and running your first training session, see [Getting Started](#2)
- For detailed training loop mechanics, see [Main Training Loop](#3)
- For SAC algorithm implementation details, see [SAC Agent](#4)
- For neural network architectures, see [Neural Network Models](#5)
- For configuring different SAC variants, see [Configuration and Variants](#8)

---

