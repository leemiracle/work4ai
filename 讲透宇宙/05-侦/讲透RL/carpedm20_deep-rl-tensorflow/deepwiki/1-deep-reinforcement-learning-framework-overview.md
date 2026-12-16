<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 1 Deep Reinforcement Learning Framework Overview · fetched 2026-12-07 -->

# Deep Reinforcement Learning Framework Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This document provides an overview of the `deep-rl-tensorflow` repository, a TensorFlow-based framework for deep reinforcement learning research and experimentation. The framework implements several foundational deep Q-learning algorithms including DQN, Double DQN, and Dueling networks, with support for both Atari game environments and simpler discrete environments.

The framework is designed as a modular system where agents, environments, and neural networks can be configured through command-line flags to create different algorithm variants. For detailed information about specific components, see [Core Architecture](#3), [Deep Q-Network Implementation](#4), and [Network Architectures](#5).

Sources: [README.md:1-13](), [main.py:1-11]()

## System Architecture Overview

The framework follows a configuration-driven architecture where the main entry point orchestrates the creation and coordination of core components based on user-specified flags.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Configuration Layer"
        MainPy["main.py"]
        Flags["tf.app.flags"]
    end
    
    subgraph "Core Components"
        Agent["DeepQ Agent"]
        Environment["Environment"]
        PredNetwork["Prediction Network"]
        TargetNetwork["Target Network"]
        Statistics["Statistic"]
    end
    
    subgraph "Network Implementations"
        CNN["CNN"]
        MLPSmall["MLPSmall"]
    end
    
    subgraph "Environment Types"
        ToyEnvironment["ToyEnvironment"]
        AtariEnvironment["AtariEnvironment"]
    end
    
    MainPy --> Agent
    MainPy --> Environment
    MainPy --> PredNetwork
    MainPy --> TargetNetwork
    MainPy --> Statistics
    Flags --> MainPy
    
    PredNetwork --> CNN
    PredNetwork --> MLPSmall
    TargetNetwork --> CNN
    TargetNetwork --> MLPSmall
    
    Environment --> ToyEnvironment
    Environment --> AtariEnvironment
    
    Agent --> PredNetwork
    Agent --> TargetNetwork
    Agent --> Environment
    Agent --> Statistics
```

Sources: [main.py:86-176]()

### Training Pipeline Flow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Session as "tf.Session"
    participant Env as "Environment"
    participant DeepQ as "DeepQ"
    participant PredNet as "pred_network"
    participant TargetNet as "target_network"
    participant Stat as "Statistic"
    
    Main->>Session: "Create TensorFlow session"
    Main->>Env: "Create environment (Toy/Atari)"
    Main->>PredNet: "Create trainable network"
    Main->>TargetNet: "Create target network"
    Main->>Stat: "Create statistics tracker"
    Main->>DeepQ: "Create agent with components"
    
    alt "Training Mode (is_train=True)"
        Main->>DeepQ: "train(t_train_max)"
        DeepQ->>Env: "Interact and collect experiences"
        DeepQ->>PredNet: "Update via gradient descent"
        DeepQ->>TargetNet: "Periodic weight copying"
        DeepQ->>Stat: "Log metrics and save checkpoints"
    else "Evaluation Mode"
        Main->>DeepQ: "play(ep_end)"
        DeepQ->>PredNet: "Greedy action selection"
        DeepQ->>Env: "Execute actions"
        DeepQ->>Stat: "Track performance"
    end
```

Sources: [main.py:173-176](), [main.py:125-171]()

## Supported Algorithm Variants

The framework supports multiple deep Q-learning algorithm variants through configuration flags:

| Algorithm | Configuration | Description |
|-----------|---------------|-------------|
| **DQN (NIPS)** | `--network_header_type=nips` | Original DQN architecture from [1] |
| **DQN (Nature)** | `--network_header_type=nature` | Nature DQN architecture from [2] |
| **Double DQN** | `--double_q=True` | Double Q-learning variant from [3] |
| **Dueling DQN** | `--network_output_type=dueling` | Dueling network architecture from [4] |
| **MLP Debugging** | `--network_header_type=mlp` | Simple MLP for toy environments |

### Algorithm Configuration Matrix

```mermaid
graph TD
    subgraph "Configuration Flags"
        NetType["network_header_type"]
        OutType["network_output_type"] 
        DoubleQ["double_q"]
        EnvName["env_name"]
    end
    
    subgraph "Network Headers"
        NIPS["nips: Lighter CNN"]
        Nature["nature: Deeper CNN"]
        MLP["mlp: Multi-Layer Perceptron"]
    end
    
    subgraph "Output Types"
        Normal["normal: Standard Q-values"]
        Dueling["dueling: Value + Advantage"]
    end
    
    subgraph "Algorithm Variants"
        StandardDQN["Standard DQN"]
        DoubleDQN["Double DQN"] 
    end
    
    subgraph "Target Environments"
        Atari["Atari Games (CNN required)"]
        Toy["Toy Environments (MLP suitable)"]
    end
    
    NetType --> NIPS
    NetType --> Nature
    NetType --> MLP
    
    OutType --> Normal
    OutType --> Dueling
    
    DoubleQ --> StandardDQN
    DoubleQ --> DoubleDQN
    
    EnvName --> Atari
    EnvName --> Toy
```

Sources: [main.py:14-19](), [README.md:35-56]()

## Core Component Responsibilities

### Agent System
The `DeepQ` class serves as the central coordinator, implementing the Q-learning algorithm with experience replay and target network updates. It manages the interaction between the neural networks and environment during both training and evaluation phases.

### Environment Abstraction  
The framework supports two environment types through a common interface:
- `ToyEnvironment`: Discrete state spaces for debugging and simple tasks
- `AtariEnvironment`: Visual environments with preprocessing for Atari games

### Neural Network Architecture
Networks are implemented with a dual-network pattern:
- **Prediction Network**: Trainable network updated via gradient descent
- **Target Network**: Frozen copy updated periodically for stable training

Network implementations include `CNN` for visual inputs and `MLPSmall` for discrete inputs, both supporting normal and dueling output architectures.

### Statistics and Monitoring
The `Statistic` class handles performance tracking, model checkpointing, and integration with TensorFlow's monitoring systems.

Sources: [main.py:86-90](), [main.py:126-149](), [main.py:150-168](), [main.py:170-171]()

## Configuration System

The framework uses TensorFlow's `tf.app.flags` system for configuration management. Key configuration categories include:

| Category | Key Flags | Purpose |
|----------|-----------|---------|
| **Algorithm** | `agent_type`, `double_q`, `network_header_type`, `network_output_type` | Algorithm variant selection |
| **Environment** | `env_name`, `observation_dims`, `history_length`, `n_action_repeat` | Environment configuration |
| **Training** | `batch_size`, `learning_rate`, `discount_r`, `ep_start`, `ep_end` | Training hyperparameters |
| **System** | `use_gpu`, `data_format`, `random_seed`, `display` | System and debugging options |

The configuration system includes automatic scaling for large numbers through the `scale` parameter and environment-specific parameter adjustment.

Sources: [main.py:12-75](), [main.py:104-116]()

## Framework Extensions

The repository indicates ongoing development of additional algorithms:
- Prioritized Experience Replay [5]
- Bootstrapped DQN [6] 
- Asynchronous Methods (A3C) [7]
- Continuous Control methods [8]

These extensions follow the same modular architecture pattern, allowing for easy integration of new agent types while reusing the existing environment and network infrastructure.

Sources: [README.md:9-12]()

---

