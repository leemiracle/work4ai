# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [13.GAE.ipynb](13.GAE.ipynb)
- [README.md](README.md)
- [a2c_devel.py](a2c_devel.py)
- [agents/DQN.py](agents/DQN.py)
- [networks/networks.py](networks/networks.py)
- [saved_agents/__init__.py](saved_agents/__init__.py)
- [utils/RolloutStorage.py](utils/RolloutStorage.py)
- [utils/hyperparameters.py](utils/hyperparameters.py)

</details>



## Purpose and Scope

The DeepRL-Tutorials repository is an educational codebase that provides comprehensive implementations of major Deep Reinforcement Learning algorithms. The repository focuses on readability and understanding rather than efficiency, serving as a learning resource for Deep Q-Network (DQN) variants and Actor-Critic methods through both interactive Jupyter notebooks and standalone training scripts.

The codebase implements 14 different RL algorithms, ranging from basic DQN to advanced techniques like Rainbow DQN, Proximal Policy Optimization (PPO), and Deep Recurrent Q-Networks (DRQN). For information about specific algorithm implementations, see [Deep Q-Network (DQN) Algorithm Family](#3) and [Actor-Critic Algorithm Family](#4).

Sources: [README.md:1-37]()

## Repository Architecture

The repository is organized into several key components that work together to provide a complete RL training framework:

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        DQN_FAMILY["DQN Algorithm Family"]
        AC_FAMILY["Actor-Critic Family"] 
        NOTEBOOKS["Interactive Notebooks<br/>01.DQN.ipynb - 14.PPO.ipynb"]
    end
    
    subgraph "Core Infrastructure"
        AGENTS["agents/<br/>BaseAgent, DQN, A2C, PPO"]
        NETWORKS["networks/<br/>DQN, DuelingDQN, ActorCritic"]
        CONFIG["utils/hyperparameters.py<br/>Config class"]
        MEMORY["Memory Systems<br/>ReplayMemory, RolloutStorage"]
    end
    
    subgraph "Training Systems"
        DEV_SCRIPTS["Development Scripts<br/>dqn_devel.py, a2c_devel.py"]
        UTILS["Training Utilities<br/>plot.py, wrappers.py"]
        PERSISTENCE["Model Persistence<br/>saved_agents/"]
    end
    
    DQN_FAMILY --> AGENTS
    AC_FAMILY --> AGENTS
    NOTEBOOKS --> AGENTS
    
    AGENTS --> NETWORKS
    AGENTS --> CONFIG
    AGENTS --> MEMORY
    
    DEV_SCRIPTS --> AGENTS
    DEV_SCRIPTS --> UTILS
    AGENTS --> PERSISTENCE
```

Sources: [README.md:6-19](), [agents/DQN.py:1-178](), [utils/hyperparameters.py:1-98](), [a2c_devel.py:1-159]()

### Algorithm Implementation Structure

```mermaid
graph TB
    subgraph "DQN Variants"
        BASE_DQN["agents.DQN.Model<br/>Basic DQN implementation"]
        DDQN["Double DQN<br/>03.Double_DQN.ipynb"]
        DUELING["Dueling DQN<br/>04.Dueling_DQN.ipynb"]
        NOISY["Noisy DQN<br/>05.DQN-NoisyNets.ipynb"]
        RAINBOW["Rainbow DQN<br/>08.Rainbow.ipynb"]
        QR_DQN["Quantile Regression DQN<br/>09.QuantileRegression-DQN.ipynb"]
        DRQN["Deep Recurrent Q-Network<br/>11.DRQN.ipynb"]
    end
    
    subgraph "Actor-Critic Methods"
        A2C["A2C Implementation<br/>12.A2C.ipynb"]
        GAE["Generalized Advantage Estimation<br/>13.GAE.ipynb"]
        PPO["Proximal Policy Optimization<br/>14.PPO.ipynb"]
    end
    
    subgraph "Network Architectures"
        DQN_NET["networks.DQN<br/>Standard Q-Network"]
        DUELING_NET["networks.DuelingDQN<br/>Dueling architecture"]
        CATEGORICAL_NET["networks.CategoricalDQN<br/>Distributional DQN"]
        QR_NET["networks.QRDQN<br/>Quantile regression"]
        AC_NET["networks.ActorCritic<br/>Policy + Value networks"]
        DRQN_NET["networks.DRQN<br/>Recurrent Q-Network"]
    end
    
    BASE_DQN --> DQN_NET
    DDQN --> DQN_NET
    DUELING --> DUELING_NET
    NOISY --> DQN_NET
    RAINBOW --> CATEGORICAL_NET
    QR_DQN --> QR_NET
    DRQN --> DRQN_NET
    
    A2C --> AC_NET
    GAE --> AC_NET
    PPO --> AC_NET
```

Sources: [README.md:6-19](), [networks/networks.py:9-344](), [agents/DQN.py:13-178]()

## Core Infrastructure Components

The repository provides shared infrastructure components that support all algorithm implementations:

### Configuration and Memory Management

```mermaid
graph LR
    subgraph "Configuration System"
        CONFIG_CLASS["utils.hyperparameters.Config<br/>Centralized hyperparameters"]
        DEVICE["config.device<br/>CUDA/CPU selection"]
        PARAMS["Algorithm Parameters<br/>LR, GAMMA, BATCH_SIZE"]
    end
    
    subgraph "Memory Systems"
        EXP_REPLAY["utils.ReplayMemory<br/>ExperienceReplayMemory"]
        PRIORITY_REPLAY["utils.ReplayMemory<br/>PrioritizedReplayMemory"]
        ROLLOUT["utils.RolloutStorage<br/>On-policy experience collection"]
    end
    
    subgraph "Neural Network Bodies"
        ATARI_BODY["networks.AtariBody<br/>Convolutional feature extraction"]
        SIMPLE_BODY["networks.SimpleBody<br/>Linear feature extraction"]
    end
    
    CONFIG_CLASS --> PARAMS
    CONFIG_CLASS --> DEVICE
    
    EXP_REPLAY --> CONFIG_CLASS
    PRIORITY_REPLAY --> CONFIG_CLASS
    ROLLOUT --> CONFIG_CLASS
    
    ATARI_BODY --> CONFIG_CLASS
    SIMPLE_BODY --> CONFIG_CLASS
```

Sources: [utils/hyperparameters.py:5-98](), [agents/DQN.py:65-66](), [utils/RolloutStorage.py:4-65]()

### Training Pipeline Architecture

```mermaid
flowchart TD
    ENV["Environment<br/>Gym/Atari wrapped"]
    AGENT["RL Agent<br/>DQN.Model or A2C.Model"]
    MEMORY["Experience Storage<br/>ReplayMemory or RolloutStorage"]
    NETWORK["Neural Networks<br/>Q-networks or Actor-Critic"]
    UPDATE["Parameter Updates<br/>SGD/Adam optimization"]
    PERSIST["Model Persistence<br/>saved_agents/model.dump"]
    
    ENV -->|"observations, rewards"| AGENT
    AGENT -->|"actions"| ENV
    AGENT -->|"store experience"| MEMORY
    MEMORY -->|"sample batches"| AGENT
    AGENT -->|"forward pass"| NETWORK
    NETWORK -->|"loss computation"| UPDATE
    UPDATE -->|"updated parameters"| NETWORK
    AGENT -->|"save weights"| PERSIST
    
    AGENT -->|"epsilon decay<br/>action selection"| AGENT
    UPDATE -->|"target network<br/>updates"| NETWORK
```

Sources: [agents/DQN.py:127-176](), [a2c_devel.py:107-158](), [utils/RolloutStorage.py:19-65]()

## Development and Training Systems

The repository provides both notebook-based tutorials and standalone training scripts for algorithm development:

### Training Script Architecture

```mermaid
graph TB
    subgraph "DQN Training Pipeline"
        DQN_SCRIPT["dqn_devel.py<br/>Standalone DQN training"]
        DQN_AGENT["agents.DQN.Model<br/>DQN agent implementation"]
        DQN_MEMORY["ExperienceReplayMemory<br/>Experience buffer"]
        DQN_NET["DQN/DuelingDQN networks<br/>Q-value approximation"]
    end
    
    subgraph "A2C/PPO Training Pipeline"
        A2C_SCRIPT["a2c_devel.py<br/>Actor-Critic training"]
        AC_AGENT["agents.A2C/PPO.Model<br/>Policy gradient agent"]
        ROLLOUT_MEM["RolloutStorage<br/>On-policy experience"]
        AC_NET["ActorCritic networks<br/>Policy + Value functions"]
    end
    
    subgraph "Shared Components"
        CONFIG_SYS["Config<br/>Hyperparameter management"]
        ENV_WRAP["Environment Wrappers<br/>Atari preprocessing"]
        PLOTTING["utils.plot.py<br/>Training visualization"]
        SAVE_LOAD["Model persistence<br/>Weight saving/loading"]
    end
    
    DQN_SCRIPT --> DQN_AGENT
    DQN_AGENT --> DQN_MEMORY
    DQN_AGENT --> DQN_NET
    
    A2C_SCRIPT --> AC_AGENT
    AC_AGENT --> ROLLOUT_MEM
    AC_AGENT --> AC_NET
    
    DQN_SCRIPT --> CONFIG_SYS
    A2C_SCRIPT --> CONFIG_SYS
    DQN_SCRIPT --> ENV_WRAP
    A2C_SCRIPT --> ENV_WRAP
    
    DQN_AGENT --> PLOTTING
    AC_AGENT --> PLOTTING
    DQN_AGENT --> SAVE_LOAD
    AC_AGENT --> SAVE_LOAD
```

Sources: [a2c_devel.py:62-159](), [agents/DQN.py:13-178](), [utils/hyperparameters.py:5-98](), [13.GAE.ipynb:198-288]()

The codebase emphasizes educational value through clear implementations, comprehensive documentation via Jupyter notebooks, and modular design that allows easy experimentation with different algorithm variants and hyperparameters.

Sources: [README.md:1-37](), [agents/DQN.py:1-178](), [networks/networks.py:1-344](), [utils/hyperparameters.py:1-98](), [a2c_devel.py:1-159](), [utils/RolloutStorage.py:1-65]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/BaseAgent.py](agents/BaseAgent.py)
- [networks/network_bodies.py](networks/network_bodies.py)
- [networks/networks.py](networks/networks.py)
- [saved_agents/__init__.py](saved_agents/__init__.py)
- [utils/ReplayMemory.py](utils/ReplayMemory.py)
- [utils/hyperparameters.py](utils/hyperparameters.py)

</details>



This document covers the foundational components shared across all reinforcement learning algorithms in the DeepRL-Tutorials repository. The core infrastructure provides essential building blocks including base agent functionality, neural network architectures, memory management systems, configuration management, and model persistence. These components form the backbone that supports both value-based methods like DQN and policy-based methods like A2C/PPO.

For specific algorithm implementations that build upon this infrastructure, see [Deep Q-Network (DQN) Algorithm Family](#3) and [Actor-Critic Algorithm Family](#4). For development utilities that complement this infrastructure, see [Development Tools and Utilities](#5).

## System Architecture Overview

The core infrastructure consists of five major subsystems that work together to provide a complete foundation for deep reinforcement learning experiments.

**Core Infrastructure Component Relationships**

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["Config<br/>utils/hyperparameters.py"]
    end
    
    subgraph "Agent Layer"
        BaseAgent["BaseAgent<br/>agents/BaseAgent.py"]
    end
    
    subgraph "Network Layer"
        NetworkBodies["Network Bodies<br/>networks/network_bodies.py"]
        Networks["Network Architectures<br/>networks/networks.py"]
        NetworkBodies --> Networks
    end
    
    subgraph "Memory Layer"
        ExperienceReplay["ExperienceReplayMemory"]
        PrioritizedReplay["PrioritizedReplayMemory"]
        RecurrentReplay["RecurrentExperienceReplayMemory"]
    end
    
    subgraph "Persistence Layer"
        SavedAgents["saved_agents/<br/>model.dump, optim.dump"]
    end
    
    Config --> BaseAgent
    Config --> Networks
    BaseAgent --> Networks
    BaseAgent --> ExperienceReplay
    BaseAgent --> PrioritizedReplay
    BaseAgent --> RecurrentReplay
    BaseAgent --> SavedAgents
    
    Networks -.-> ExperienceReplay
    Networks -.-> PrioritizedReplay
    Networks -.-> RecurrentReplay
```

Sources: [utils/hyperparameters.py:5-69](), [agents/BaseAgent.py:10-81](), [networks/networks.py:9-344](), [networks/network_bodies.py:8-55](), [utils/ReplayMemory.py:9-201]()

## Base Agent Framework

The `BaseAgent` class provides common functionality shared by all reinforcement learning agents in the repository. It establishes the interface for model management, experience logging, and persistence operations.

**BaseAgent Class Structure**

```mermaid
classDiagram
    class BaseAgent {
        +model: nn.Module
        +target_model: nn.Module
        +optimizer: torch.optim
        +rewards: list
        +action_selections: list
        +log_dir: str
        +huber(x) float
        +MSE(x) float
        +save_w() void
        +load_w() void
        +save_replay() void
        +load_replay() void
        +save_sigma_param_magnitudes(tstep) void
        +save_td(td, tstep) void
        +save_reward(reward) void
        +save_action(action, tstep) void
    }
```

The base agent provides several key capabilities:

| Method | Purpose | File Location |
|--------|---------|---------------|
| `save_w()` / `load_w()` | Model checkpoint persistence | [agents/BaseAgent.py:30-43]() |
| `save_replay()` / `load_replay()` | Experience replay buffer persistence | [agents/BaseAgent.py:45-51]() |
| `huber()` / `MSE()` | Loss function utilities | [agents/BaseAgent.py:23-28]() |
| `save_action()` | Action selection logging for analysis | [agents/BaseAgent.py:74-80]() |
| `save_sigma_param_magnitudes()` | Noisy network parameter tracking | [agents/BaseAgent.py:53-64]() |

Sources: [agents/BaseAgent.py:10-81]()

## Neural Network Architecture System

The network architecture system provides a modular approach to building neural networks for different RL algorithms. It consists of two main components: feature extraction bodies and complete network architectures.

**Network Architecture Hierarchy**

```mermaid
graph TD
    subgraph "Feature Bodies"
        SimpleBody["SimpleBody<br/>Linear feature extraction"]
        AtariBody["AtariBody<br/>Convolutional feature extraction"]
    end
    
    subgraph "Value-Based Networks"
        DQN["DQN<br/>Basic Q-Network"]
        DuelingDQN["DuelingDQN<br/>Separate value/advantage streams"]
        CategoricalDQN["CategoricalDQN<br/>Distributional Q-values"]
        CategoricalDuelingDQN["CategoricalDuelingDQN<br/>Dueling + Distributional"]
        QRDQN["QRDQN<br/>Quantile regression"]
        DuelingQRDQN["DuelingQRDQN<br/>Dueling + Quantile"]
        DRQN["DRQN<br/>Recurrent Q-Network"]
    end
    
    subgraph "Policy-Based Networks"
        ActorCritic["ActorCritic<br/>A2C/PPO networks"]
        ActorCriticER["ActorCriticER<br/>Experience replay variant"]
    end
    
    SimpleBody --> DQN
    SimpleBody --> DuelingDQN
    SimpleBody --> CategoricalDQN
    SimpleBody --> CategoricalDuelingDQN
    SimpleBody --> QRDQN
    SimpleBody --> DuelingQRDQN
    SimpleBody --> DRQN
    
    AtariBody --> DQN
    AtariBody --> DuelingDQN
    AtariBody --> CategoricalDQN
    AtariBody --> CategoricalDuelingDQN
    AtariBody --> QRDQN
    AtariBody --> DuelingQRDQN
    AtariBody --> DRQN
```

### Network Bodies

Network bodies handle feature extraction from raw observations:

- **`SimpleBody`**: Linear feature extraction for low-dimensional state spaces [networks/network_bodies.py:36-55]()
- **`AtariBody`**: Convolutional neural network for image-based observations [networks/network_bodies.py:8-34]()

Both bodies support noisy network functionality through the `sample_noise()` method and feature size calculation via `feature_size()`.

### Network Architectures

The repository implements multiple network architectures for different algorithmic needs:

| Architecture | Purpose | Key Features |
|-------------|---------|--------------|
| `DQN` | Basic value function approximation | Standard fully connected layers |
| `DuelingDQN` | Separate value and advantage estimation | Dual stream architecture |
| `CategoricalDQN` | Distributional value functions | Categorical distribution output |
| `QRDQN` | Quantile-based value estimation | Quantile regression heads |
| `DRQN` | Sequential decision making | GRU-based recurrent processing |
| `ActorCritic` | Policy gradient methods | Shared feature extraction, dual outputs |

Sources: [networks/networks.py:9-344](), [networks/network_bodies.py:8-55]()

## Configuration Management System

The `Config` class centralizes all hyperparameters and algorithm settings, providing a single point of configuration for different RL algorithms and their variants.

**Configuration System Structure**

```mermaid
graph LR
    subgraph "Config Class Sections"
        PPOConfig["PPO Parameters<br/>ppo_epoch: 3<br/>num_mini_batch: 32<br/>ppo_clip_param: 0.1"]
        A2CConfig["A2C Parameters<br/>num_agents: 8<br/>rollout: 16<br/>USE_GAE: True"]
        DQNConfig["DQN Parameters<br/>epsilon_start: 1.0<br/>epsilon_final: 0.01<br/>TARGET_NET_UPDATE_FREQ: 1000"]
        MemoryConfig["Memory Parameters<br/>EXP_REPLAY_SIZE: 100000<br/>BATCH_SIZE: 32<br/>PRIORITY_ALPHA: 0.6"]
        NetworkConfig["Network Parameters<br/>ATOMS: 51<br/>QUANTILES: 51<br/>SEQUENCE_LENGTH: 8"]
    end
    
    Config["Config<br/>utils/hyperparameters.py"] --> PPOConfig
    Config --> A2CConfig
    Config --> DQNConfig
    Config --> MemoryConfig
    Config --> NetworkConfig
```

### Key Configuration Categories

The configuration system organizes parameters into logical groups:

| Category | Parameters | Purpose |
|----------|------------|---------|
| PPO Controls | `ppo_epoch`, `num_mini_batch`, `ppo_clip_param` | PPO-specific training settings |
| A2C Controls | `num_agents`, `rollout`, `value_loss_weight` | A2C parallel training configuration |
| Algorithm Flags | `USE_NOISY_NETS`, `USE_PRIORITY_REPLAY` | Feature toggles for algorithm variants |
| Exploration | `epsilon_start`, `epsilon_final`, `epsilon_decay` | Epsilon-greedy exploration schedule |
| Memory Settings | `EXP_REPLAY_SIZE`, `BATCH_SIZE`, `TARGET_NET_UPDATE_FREQ` | Replay buffer and target network configuration |
| Distributional RL | `ATOMS`, `V_MAX`, `V_MIN`, `QUANTILES` | Parameters for distributional methods |

The epsilon decay function is implemented as a lambda: [utils/hyperparameters.py:34]()

Sources: [utils/hyperparameters.py:5-69]()

## Memory Management Systems

The repository provides three different replay memory implementations to support various learning paradigms and algorithmic requirements.

**Memory System Architecture**

```mermaid
graph TB
    subgraph "Memory Types"
        BasicMemory["ExperienceReplayMemory<br/>Simple FIFO buffer<br/>Random sampling"]
        PriorityMemory["PrioritizedReplayMemory<br/>Priority-based sampling<br/>Segment trees for efficiency"]
        RecurrentMemory["RecurrentExperienceReplayMemory<br/>Sequence-aware sampling<br/>Episode boundary handling"]
    end
    
    subgraph "Data Structures"
        SegmentTree["SegmentTree<br/>SumSegmentTree<br/>MinSegmentTree"]
    end
    
    subgraph "Common Interface"
        Methods["push(transition)<br/>sample(batch_size)<br/>__len__()"]
    end
    
    PriorityMemory --> SegmentTree
    BasicMemory --> Methods
    PriorityMemory --> Methods
    RecurrentMemory --> Methods
```

### Memory Implementation Details

**ExperienceReplayMemory**: Basic replay buffer with FIFO replacement policy [utils/ReplayMemory.py:9-24]()
- Simple list-based storage
- Random uniform sampling
- Fixed capacity with oldest experience replacement

**PrioritizedReplayMemory**: Priority-based experience replay [utils/ReplayMemory.py:26-164]()
- Importance sampling based on TD-error
- Segment tree data structure for efficient priority updates
- Beta annealing schedule for importance sampling correction
- `update_priorities()` method for priority updates after learning

**RecurrentExperienceReplayMemory**: Sequence-aware replay for recurrent networks [utils/ReplayMemory.py:166-201]()
- Samples sequences of fixed length rather than individual transitions
- Handles episode boundaries to prevent cross-episode sequences
- Padding for sequences shorter than required length

### Segment Tree Implementation

The prioritized replay memory uses specialized data structures from `utils.data_structures`:
- `SumSegmentTree`: Efficient sum queries for proportional sampling
- `MinSegmentTree`: Minimum priority tracking for importance weight normalization

Sources: [utils/ReplayMemory.py:9-201]()

## Model Persistence System

The model persistence system handles saving and loading of trained models and optimizer states, enabling experiment continuity and model deployment.

**Persistence System Flow**

```mermaid
flowchart LR
    subgraph "Training Process"
        Agent["RL Agent<br/>with model and optimizer"]
    end
    
    subgraph "Persistence Operations"
        SaveModel["save_w()<br/>BaseAgent method"]
        LoadModel["load_w()<br/>BaseAgent method"]
        SaveReplay["save_replay()<br/>Experience buffer"]
        LoadReplay["load_replay()<br/>Experience buffer"]
    end
    
    subgraph "File System"
        ModelDump["saved_agents/model.dump<br/>Neural network weights"]
        OptimDump["saved_agents/optim.dump<br/>Optimizer state"]
        ReplayDump["saved_agents/exp_replay_agent.dump<br/>Experience buffer"]
    end
    
    Agent --> SaveModel
    Agent --> LoadModel
    Agent --> SaveReplay
    Agent --> LoadReplay
    
    SaveModel --> ModelDump
    SaveModel --> OptimDump
    LoadModel --> ModelDump
    LoadModel --> OptimDump
    
    SaveReplay --> ReplayDump
    LoadReplay --> ReplayDump
```

### Persistence Components

The persistence system operates through several `BaseAgent` methods:

| Method | Files Created | Purpose |
|--------|---------------|---------|
| `save_w()` | `model.dump`, `optim.dump` | Save neural network weights and optimizer state |
| `load_w()` | Reads from dump files | Restore model and optimizer from checkpoints |
| `save_replay()` | `exp_replay_agent.dump` | Persist experience replay buffer |
| `load_replay()` | Reads replay dump | Restore experience buffer for continued training |

The system uses PyTorch's `torch.save()` and `torch.load()` for model serialization, and Python's `pickle` for experience buffer persistence. Target network synchronization occurs automatically during model loading [agents/BaseAgent.py:40]().

Sources: [agents/BaseAgent.py:30-51](), [saved_agents/__init__.py:1]()

---

# Page: Agent Base Classes

# Agent Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/BaseAgent.py](agents/BaseAgent.py)
- [agents/DQN.py](agents/DQN.py)

</details>



## Purpose and Scope

This document covers the foundational base agent functionality and common interfaces used by all reinforcement learning agents in the DeepRL-Tutorials repository. The `BaseAgent` class provides essential services including model persistence, logging infrastructure, utility functions, and standardized initialization patterns that concrete algorithm implementations inherit and extend.

For specific algorithm implementations that use these base classes, see [Deep Q-Network (DQN) Algorithm Family](#3) and [Actor-Critic Algorithm Family](#4). For neural network architectures that agents utilize, see [Neural Network Architectures](#2.2).

## Agent Class Hierarchy

The repository follows a clear inheritance pattern where all RL agents inherit from a common base class to ensure consistent interfaces and shared functionality.

```mermaid
classDiagram
    class BaseAgent {
        +model: torch.nn.Module
        +target_model: torch.nn.Module
        +optimizer: torch.optim.Optimizer
        +log_dir: str
        +rewards: list
        +action_selections: list
        +__init__(config, env, log_dir)
        +save_w()
        +load_w()
        +save_replay()
        +load_replay()
        +huber(x)
        +MSE(x)
        +save_td(td, tstep)
        +save_reward(reward)
        +save_action(action, tstep)
        +save_sigma_param_magnitudes(tstep)
    }
    
    class DQN_Model {
        +device: torch.device
        +noisy: bool
        +priority_replay: bool
        +gamma: float
        +lr: float
        +memory: ReplayMemory
        +nstep_buffer: list
        +declare_networks()
        +declare_memory()
        +get_action(s, eps)
        +update(s, a, r, s_, frame)
        +compute_loss(batch_vars)
        +prep_minibatch()
        +update_target_model()
    }
    
    class A2C_Model {
        +device: torch.device
        +actor_critic: ActorCritic
        +rollouts: RolloutStorage
        +get_action(state)
        +update(rollouts)
        +compute_loss(rollouts)
    }
    
    BaseAgent <|-- DQN_Model
    BaseAgent <|-- A2C_Model
```

Sources: [agents/BaseAgent.py:10-81](), [agents/DQN.py:13-178]()

## Core Base Agent Services

The `BaseAgent` class provides four main categories of services that all concrete agents can utilize:

```mermaid
graph TB
    subgraph "BaseAgent Core Services"
        PERSISTENCE["Model Persistence<br/>save_w(), load_w()<br/>save_replay(), load_replay()"]
        LOGGING["Logging & Monitoring<br/>save_td(), save_reward()<br/>save_action(), save_sigma_param_magnitudes()"]
        UTILITIES["Utility Functions<br/>huber(x), MSE(x)<br/>Loss computation helpers"]
        INITIALIZATION["Initialization<br/>log_dir setup<br/>rewards tracking<br/>action selection tracking"]
    end
    
    subgraph "Concrete Agent Usage"
        DQN_AGENT["DQN.Model"]
        A2C_AGENT["A2C.Model"]
        OTHER_AGENTS["Other Algorithm<br/>Implementations"]
    end
    
    PERSISTENCE --> DQN_AGENT
    LOGGING --> DQN_AGENT
    UTILITIES --> DQN_AGENT
    INITIALIZATION --> DQN_AGENT
    
    PERSISTENCE --> A2C_AGENT
    LOGGING --> A2C_AGENT
    UTILITIES --> A2C_AGENT
    INITIALIZATION --> A2C_AGENT
    
    PERSISTENCE --> OTHER_AGENTS
    LOGGING --> OTHER_AGENTS
    UTILITIES --> OTHER_AGENTS
    INITIALIZATION --> OTHER_AGENTS
```

Sources: [agents/BaseAgent.py:10-81]()

## Base Agent Methods and Attributes

### Core Attributes

The `BaseAgent` class initializes several core attributes that all concrete agents inherit:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `model` | `torch.nn.Module` | Main neural network model |
| `target_model` | `torch.nn.Module` | Target network for stable training |
| `optimizer` | `torch.optim.Optimizer` | Optimizer for model parameters |
| `log_dir` | `str` | Directory for logging outputs |
| `rewards` | `list` | Episode reward tracking |
| `action_selections` | `list` | Action frequency tracking |

Sources: [agents/BaseAgent.py:12-22]()

### Loss Functions

The base class provides standardized loss computation utilities:

- **`huber(x)`**: Implements Huber loss for robust value function learning [agents/BaseAgent.py:23-25]()
- **`MSE(x)`**: Implements mean squared error loss [agents/BaseAgent.py:27-28]()

These methods are commonly used by value-based algorithms like DQN for computing temporal difference errors.

### Model Persistence

Model persistence functionality allows agents to save and load trained models:

- **`save_w()`**: Saves model and optimizer state dictionaries to `./saved_agents/` [agents/BaseAgent.py:30-32]()
- **`load_w()`**: Loads previously saved model and optimizer states [agents/BaseAgent.py:34-43]()
- **`save_replay()`**: Persists experience replay memory [agents/BaseAgent.py:45-46]()
- **`load_replay()`**: Restores experience replay memory [agents/BaseAgent.py:48-51]()

Sources: [agents/BaseAgent.py:30-51]()

### Logging and Monitoring

The base class provides comprehensive logging capabilities for training analysis:

- **`save_td(td, tstep)`**: Logs temporal difference errors [agents/BaseAgent.py:66-69]()
- **`save_reward(reward)`**: Tracks episode rewards [agents/BaseAgent.py:71-72]()
- **`save_action(action, tstep)`**: Logs action selection frequencies [agents/BaseAgent.py:74-80]()
- **`save_sigma_param_magnitudes(tstep)`**: Monitors noisy network parameters [agents/BaseAgent.py:53-64]()

Sources: [agents/BaseAgent.py:53-80]()

## Implementation Pattern for Concrete Agents

Concrete agents follow a consistent pattern when inheriting from `BaseAgent`:

### Initialization Pattern

```python
class Model(BaseAgent):
    def __init__(self, static_policy=False, env=None, config=None, log_dir='/tmp/gym'):
        super(Model, self).__init__(config=config, env=env, log_dir=log_dir)
        # Algorithm-specific initialization
```

This pattern is demonstrated in the DQN implementation where the concrete agent:

1. **Calls parent constructor**: Invokes `super().__init__()` to initialize base functionality [agents/DQN.py:15]()
2. **Extracts configuration**: Reads algorithm-specific hyperparameters from config [agents/DQN.py:16-31]()
3. **Declares networks**: Implements `declare_networks()` method for model architecture [agents/DQN.py:61-63]()
4. **Declares memory**: Implements `declare_memory()` method for experience storage [agents/DQN.py:65-66]()

### Required Method Extensions

Concrete agents must implement algorithm-specific methods while leveraging base functionality:

- **Action selection**: Implement `get_action()` using base logging services [agents/DQN.py:151-159]()
- **Learning updates**: Implement `update()` using base loss functions and logging [agents/DQN.py:127-149]()
- **Model persistence**: Utilize inherited `save_w()` and `load_w()` methods

Sources: [agents/DQN.py:13-178]()

## Integration with Training Infrastructure

The base agent design facilitates integration with the broader training infrastructure:

```mermaid
flowchart TD
    CONFIG["Configuration System<br/>utils/hyperparameters.py"] -->|"config object"| BASE_AGENT["BaseAgent.__init__()"]
    ENV["Environment<br/>gym.Env"] -->|"env object"| BASE_AGENT
    
    BASE_AGENT --> CONCRETE["Concrete Agent<br/>(DQN, A2C, etc.)"]
    
    CONCRETE --> NETWORKS["Neural Networks<br/>networks/networks.py"]
    CONCRETE --> MEMORY["Memory Systems<br/>utils/ReplayMemory.py"]
    
    CONCRETE -->|"save_w(), save_td(), etc."| PERSISTENCE["Model Persistence<br/>saved_agents/"]
    CONCRETE -->|"logging methods"| MONITORING["Training Logs<br/>CSV files"]
    
    subgraph "BaseAgent Services"
        LOSS_FUNCS["Loss Functions<br/>huber(), MSE()"]
        SAVE_FUNCS["Persistence Methods<br/>save_w(), load_w()"]
        LOG_FUNCS["Logging Methods<br/>save_td(), save_reward()"]
    end
    
    CONCRETE --> LOSS_FUNCS
    CONCRETE --> SAVE_FUNCS
    CONCRETE --> LOG_FUNCS
```

Sources: [agents/BaseAgent.py:10-81](), [agents/DQN.py:13-178]()

The base agent architecture ensures that all algorithm implementations share consistent interfaces for model persistence, logging, and utility functions, while allowing each algorithm to implement its specific learning logic and network architectures.

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/network_bodies.py](networks/network_bodies.py)
- [networks/networks.py](networks/networks.py)
- [saved_agents/__init__.py](saved_agents/__init__.py)
- [utils/ReplayMemory.py](utils/ReplayMemory.py)

</details>



This document covers the neural network architectures used across different deep reinforcement learning algorithms in the repository. The architectures are organized into modular components with reusable feature extraction bodies and algorithm-specific network heads. For information about agent implementations that use these networks, see [Agent Base Classes](#2.1). For memory management systems that support these networks, see [Memory Management](#2.3).

## Architecture Overview

The network system follows a modular design pattern where feature extraction bodies are shared across different algorithm variants. Each network combines a feature extraction body with algorithm-specific heads to produce the required outputs.

```mermaid
graph TB
    subgraph "Feature Extraction Bodies"
        SimpleBody["SimpleBody<br/>Linear feature extraction"]
        AtariBody["AtariBody<br/>Convolutional feature extraction"]
    end
    
    subgraph "DQN Network Family"
        DQN["DQN<br/>Basic Q-value estimation"]
        DuelingDQN["DuelingDQN<br/>Separate value/advantage streams"]
        CategoricalDQN["CategoricalDQN<br/>Return distribution modeling"]
        CategoricalDuelingDQN["CategoricalDuelingDQN<br/>Dueling + distributional"]
        QRDQN["QRDQN<br/>Quantile regression"]
        DuelingQRDQN["DuelingQRDQN<br/>Dueling + quantile regression"]
    end
    
    subgraph "Recurrent Networks"
        DRQN["DRQN<br/>Sequential state processing"]
    end
    
    subgraph "Actor-Critic Networks"
        ActorCritic["ActorCritic<br/>Policy + value estimation"]
        ActorCriticER["ActorCriticER<br/>Experience replay variant"]
    end
    
    SimpleBody --> DQN
    SimpleBody --> DuelingDQN
    SimpleBody --> CategoricalDQN
    SimpleBody --> CategoricalDuelingDQN
    SimpleBody --> QRDQN
    SimpleBody --> DuelingQRDQN
    SimpleBody --> DRQN
    
    AtariBody --> DQN
    AtariBody --> DuelingDQN
    AtariBody --> CategoricalDQN
    AtariBody --> CategoricalDuelingDQN
    AtariBody --> QRDQN
    AtariBody --> DuelingQRDQN
    AtariBody --> DRQN
```

**Sources:** [networks/networks.py:1-344](), [networks/network_bodies.py:1-55]()

## Network Bodies

Network bodies provide feature extraction functionality that can be shared across different algorithm implementations. The body architecture is selected based on the input observation space.

### AtariBody

The `AtariBody` class implements convolutional feature extraction for image-based observations, particularly designed for Atari game environments.

| Component | Architecture | Kernel Size | Stride | Output Channels |
|-----------|--------------|-------------|---------|-----------------|
| conv1 | Conv2d | 8x8 | 4 | 32 |
| conv2 | Conv2d | 4x4 | 2 | 64 |
| conv3 | Conv2d | 3x3 | 1 | 32 |

The network applies ReLU activation after each convolutional layer and flattens the output for subsequent fully connected layers.

### SimpleBody

The `SimpleBody` class provides linear feature extraction for vector-based observations with a single fully connected layer outputting 128 features.

Both bodies support optional noisy network functionality through the `NoisyLinear` layer when the `noisy` parameter is enabled.

**Sources:** [networks/network_bodies.py:8-55]()

## DQN Network Variants

The DQN family of networks implements different approaches to Q-value estimation, all sharing the same basic structure of body + fully connected layers.

```mermaid
graph LR
    subgraph "DQN Architecture Flow"
        INPUT["Input Observation"] --> BODY["Network Body<br/>(AtariBody/SimpleBody)"]
        BODY --> FC1["fc1: Linear<br/>(body_features → 512)"]
        FC1 --> FC2["fc2: Linear<br/>(512 → num_actions)"]
        FC2 --> OUTPUT["Q-Values<br/>(batch_size × num_actions)"]
    end
    
    subgraph "DuelingDQN Architecture Flow"
        INPUT2["Input Observation"] --> BODY2["Network Body"]
        BODY2 --> ADV_STREAM["Advantage Stream<br/>adv1 → adv2"]
        BODY2 --> VAL_STREAM["Value Stream<br/>val1 → val2"]
        ADV_STREAM --> COMBINE["val + adv - adv.mean()"]
        VAL_STREAM --> COMBINE
        COMBINE --> OUTPUT2["Q-Values"]
    end
```

### Basic DQN

The `DQN` class implements standard Deep Q-Network architecture with two fully connected layers after the feature extraction body. It supports optional noisy network layers for exploration.

### Dueling DQN

The `DuelingDQN` class separates value and advantage estimation into separate streams, combining them using the dueling architecture formula: `Q(s,a) = V(s) + A(s,a) - mean(A(s,·))`.

**Sources:** [networks/networks.py:9-70]()

## Distributional DQN Networks

Distributional networks model the full return distribution rather than just expected Q-values, enabling better learning dynamics and uncertainty quantification.

### Categorical DQN

The `CategoricalDQN` class models return distributions using a categorical distribution over a fixed set of atoms. The output shape is `(batch_size, num_actions, atoms)` where each action's distribution is represented as a probability vector over `atoms` discrete values.

### Quantile Regression DQN

The `QRDQN` class uses quantile regression to approximate return distributions by estimating specific quantiles. The output represents quantile values for each action: `(batch_size, num_actions, quantiles)`.

Both distributional approaches have dueling variants (`CategoricalDuelingDQN`, `DuelingQRDQN`) that separate value and advantage streams in the distributional space.

**Sources:** [networks/networks.py:71-208]()

## Recurrent Networks

### DRQN (Deep Recurrent Q-Network)

The `DRQN` class extends DQN with recurrent processing for sequential decision making. It uses a GRU layer to maintain hidden state across time steps.

```mermaid
graph TB
    subgraph "DRQN Processing Flow"
        SEQ_INPUT["Sequential Input<br/>(batch_size × seq_length × input_shape)"] 
        SEQ_INPUT --> RESHAPE["Reshape to<br/>((batch×seq) × input_shape)"]
        RESHAPE --> BODY["Network Body<br/>Feature extraction"]
        BODY --> RESHAPE2["Reshape to<br/>(batch × seq × features)"]
        RESHAPE2 --> GRU["GRU Layer<br/>(gru_size=512)"]
        GRU --> FC["fc2: Linear<br/>(gru_size → num_actions)"]
        FC --> Q_SEQ["Q-Values<br/>(batch × seq × num_actions)"]
        
        HIDDEN_STATE["Hidden State<br/>(1 × batch × gru_size)"] --> GRU
        GRU --> HIDDEN_OUT["Updated Hidden State"]
    end
```

The DRQN maintains hidden state between forward passes and supports both unidirectional and bidirectional GRU processing.

**Sources:** [networks/networks.py:212-248]()

## Actor-Critic Networks

Actor-Critic networks simultaneously estimate both policy (actor) and value function (critic), enabling on-policy learning algorithms.

### ActorCritic

The `ActorCritic` class implements a shared convolutional backbone with separate actor and critic heads. It uses orthogonal weight initialization and specific gain values for stable training.

| Component | Output Dimension | Initialization Gain |
|-----------|-----------------|-------------------|
| Convolutional layers | 512 features | ReLU gain |
| Critic head | 1 (state value) | Default |
| Actor head | num_actions (logits) | 0.01 |

### ActorCriticER

The `ActorCriticER` variant outputs both policy logits and Q-values for each action, enabling experience replay in actor-critic methods. It computes the state value as the expected Q-value under the current policy: `V(s) = Σ π(a|s) * Q(s,a)`.

**Sources:** [networks/networks.py:251-344]()

## Noisy Network Support

All network architectures support optional noisy networks for exploration through the `noisy` parameter. When enabled, standard linear layers are replaced with `NoisyLinear` layers that add learnable noise to weights and biases. The `sample_noise()` method re-samples the noise parameters during training.

**Sources:** [networks/networks.py:29-34](), [networks/network_bodies.py:53-55]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DQN.py](agents/DQN.py)
- [networks/network_bodies.py](networks/network_bodies.py)
- [utils/ReplayMemory.py](utils/ReplayMemory.py)

</details>



## Purpose and Scope

This document covers the experience replay memory systems used throughout the DeepRL-Tutorials repository. These systems store and sample past experiences to enable off-policy learning in value-based algorithms like DQN and its variants. The memory management components handle experience storage, sampling strategies, and priority-based replay mechanisms that are critical for stable deep reinforcement learning.

For information about the neural network architectures that consume the sampled experiences, see [Neural Network Architectures](#2.2). For details about how agents coordinate the memory systems with training loops, see [Agent Base Classes](#2.1).

## Memory System Architecture

The repository implements three distinct replay memory systems, each designed for different algorithmic requirements. All memory systems follow a common interface pattern for integration with various RL agents.

```mermaid
graph TB
    subgraph "Memory System Hierarchy"
        MemoryInterface["Common Interface<br/>• push(transition)<br/>• sample(batch_size)<br/>• __len__()"]
        
        ExperienceReplay["ExperienceReplayMemory<br/>Standard FIFO buffer"]
        PrioritizedReplay["PrioritizedReplayMemory<br/>Priority-based sampling"]
        RecurrentReplay["RecurrentExperienceReplayMemory<br/>Sequence-aware sampling"]
        
        MemoryInterface --> ExperienceReplay
        MemoryInterface --> PrioritizedReplay
        MemoryInterface --> RecurrentReplay
    end
    
    subgraph "Agent Integration"
        DQNAgent["DQN.Model<br/>declare_memory()"]
        MemoryDeclaration["Memory selection based on<br/>USE_PRIORITY_REPLAY config"]
    end
    
    subgraph "Supporting Data Structures"
        SegmentTrees["Segment Tree Components<br/>• SumSegmentTree<br/>• MinSegmentTree"]
    end
    
    DQNAgent --> MemoryDeclaration
    MemoryDeclaration --> ExperienceReplay
    MemoryDeclaration --> PrioritizedReplay
    
    PrioritizedReplay --> SegmentTrees
```

**Memory System Overview**

| Memory Type | Use Case | Key Features | Sampling Strategy |
|-------------|----------|--------------|------------------|
| `ExperienceReplayMemory` | Standard DQN | FIFO buffer, uniform sampling | Random uniform |
| `PrioritizedReplayMemory` | Priority-based algorithms | TD-error prioritization | Proportional to priority |
| `RecurrentExperienceReplayMemory` | DRQN, sequential data | Episode-aware sequences | Sequential sampling |

Sources: [utils/ReplayMemory.py:9-202](), [agents/DQN.py:65-66]()

## Standard Experience Replay

The `ExperienceReplayMemory` class implements the basic experience replay mechanism used in standard DQN. It maintains a fixed-size buffer that stores experience tuples and provides uniform random sampling.

```mermaid
graph LR
    subgraph "ExperienceReplayMemory Operations"
        Buffer["self.memory = []<br/>Fixed capacity buffer"]
        
        PushOp["push(transition)<br/>• Append transition<br/>• Remove oldest if full"]
        SampleOp["sample(batch_size)<br/>• Random sampling<br/>• Returns transitions only"]
        
        Buffer --> PushOp
        Buffer --> SampleOp
        
        PushOp --> Buffer
    end
    
    subgraph "Transition Structure"
        Transition["(state, action, reward, next_state)<br/>Standard RL experience tuple"]
    end
    
    PushOp --> Transition
    SampleOp --> Transition
```

**Key Implementation Details:**
- **Storage**: Simple Python list with manual capacity management [utils/ReplayMemory.py:12]()
- **Overflow Handling**: Removes oldest experience when capacity exceeded [utils/ReplayMemory.py:16-17]()
- **Sampling**: Returns `random.sample()` without importance weights [utils/ReplayMemory.py:20]()
- **Return Format**: `(transitions, None, None)` - weights and indices unused [utils/ReplayMemory.py:20]()

Sources: [utils/ReplayMemory.py:9-24]()

## Prioritized Experience Replay

The `PrioritizedReplayMemory` implements the Prioritized Experience Replay algorithm, which samples experiences proportionally to their temporal difference (TD) error. This approach focuses learning on more surprising or informative experiences.

```mermaid
graph TB
    subgraph "PrioritizedReplayMemory Core Components"
        Storage["_storage = []<br/>Experience buffer"]
        SumTree["_it_sum: SumSegmentTree<br/>Priority sum queries"]
        MinTree["_it_min: MinSegmentTree<br/>Minimum priority queries"]
        
        Storage --> SumTree
        Storage --> MinTree
    end
    
    subgraph "Priority Management"
        MaxPriority["_max_priority<br/>Tracks highest priority"]
        Alpha["_alpha<br/>Prioritization exponent"]
        Beta["beta_by_frame()<br/>Importance sampling correction"]
        
        MaxPriority --> SumTree
        Alpha --> SumTree
        Alpha --> MinTree
    end
    
    subgraph "Sampling Process"
        ProportionalSample["_sample_proportional()<br/>Sample by priority"]
        WeightCalculation["Calculate importance weights<br/>• p_min calculation<br/>• Weight normalization"]
        
        SumTree --> ProportionalSample
        MinTree --> WeightCalculation
        Beta --> WeightCalculation
    end
    
    subgraph "Priority Updates"
        UpdatePriorities["update_priorities()<br/>Set new TD-error priorities"]
        
        UpdatePriorities --> SumTree
        UpdatePriorities --> MinTree
        UpdatePriorities --> MaxPriority
    end
```

**Segment Tree Integration:**
- **Sum Tree**: Enables efficient proportional sampling by maintaining priority sums [utils/ReplayMemory.py:57]()
- **Min Tree**: Computes minimum priorities for importance weight normalization [utils/ReplayMemory.py:58]()
- **Tree Capacity**: Power-of-2 sizing for binary tree efficiency [utils/ReplayMemory.py:53-55]()

**Priority and Importance Sampling:**
- **Alpha Parameter**: Controls prioritization strength (0=uniform, 1=full prioritization) [utils/ReplayMemory.py:35-36]()
- **Beta Annealing**: Gradually increases importance sampling correction over training [utils/ReplayMemory.py:61-62]()
- **Weight Calculation**: Normalizes importance weights by maximum weight [utils/ReplayMemory.py:134-139]()

Sources: [utils/ReplayMemory.py:26-164](), [utils/data_structures.py:6]()

## Recurrent Experience Replay

The `RecurrentExperienceReplayMemory` is designed for recurrent neural networks like DRQN, which require sequential episodes rather than individual transitions.

```mermaid
graph TB
    subgraph "RecurrentExperienceReplayMemory Sampling"
        MemoryBuffer["self.memory = []<br/>Sequential transition storage"]
        
        SequenceSelection["Select random end points<br/>finish = random.sample()"]
        BackwardCalculation["Calculate sequence starts<br/>begin = [x - seq_length for x in finish]"]
        
        MemoryBuffer --> SequenceSelection
        SequenceSelection --> BackwardCalculation
    end
    
    subgraph "Sequence Correction Logic"
        EpisodeBoundary["Episode boundary detection<br/>if final[i][3] is None"]
        SequenceTruncation["Truncate at episode end<br/>final = final[i+1:]"]
        PaddingLogic["Pad short sequences<br/>Zero-state padding"]
        
        BackwardCalculation --> EpisodeBoundary
        EpisodeBoundary --> SequenceTruncation
        SequenceTruncation --> PaddingLogic
    end
    
    subgraph "Output Format"
        FlattenedSequences["Flattened sequence batch<br/>samp += final"]
    end
    
    PaddingLogic --> FlattenedSequences
```

**Episode-Aware Sampling:**
- **Sequence Length**: Configurable sequence length for temporal dependencies [utils/ReplayMemory.py:167]()
- **Episode Boundaries**: Detects episode ends (next_state = None) and truncates sequences [utils/ReplayMemory.py:186-189]()
- **Zero Padding**: Fills short sequences with zero-state transitions [utils/ReplayMemory.py:192-193]()
- **Flattened Output**: Returns sequences as flattened list for RNN processing [utils/ReplayMemory.py:195-198]()

Sources: [utils/ReplayMemory.py:166-202]()

## Agent Integration Patterns

Memory systems are integrated into RL agents through a standardized pattern that allows runtime selection based on configuration parameters.

```mermaid
graph TB
    subgraph "Agent Memory Integration"
        AgentInit["DQN.Model.__init__()<br/>Agent initialization"]
        ConfigCheck["self.priority_replay = config.USE_PRIORITY_REPLAY<br/>Runtime configuration"]
        
        DeclareMemory["declare_memory()<br/>Memory system selection"]
        
        AgentInit --> ConfigCheck
        ConfigCheck --> DeclareMemory
    end
    
    subgraph "Memory Selection Logic"
        StandardPath["ExperienceReplayMemory(size)<br/>if not priority_replay"]
        PriorityPath["PrioritizedReplayMemory(size, alpha, beta_start, beta_frames)<br/>if priority_replay"]
        
        DeclareMemory --> StandardPath
        DeclareMemory --> PriorityPath
    end
    
    subgraph "Training Loop Integration"
        AppendReplay["append_to_replay(s, a, r, s_)<br/>N-step buffer management"]
        PrepMinibatch["prep_minibatch()<br/>Sample and format batch"]
        UpdatePriorities["update_priorities()<br/>TD-error feedback"]
        
        StandardPath --> AppendReplay
        PriorityPath --> AppendReplay
        
        AppendReplay --> PrepMinibatch
        PrepMinibatch --> UpdatePriorities
    end
```

**Configuration-Driven Selection:**
The agent determines memory type based on the `USE_PRIORITY_REPLAY` configuration flag [agents/DQN.py:19](), enabling the same agent code to work with different replay strategies.

**N-Step Learning Integration:**
The agent maintains an N-step buffer that accumulates rewards before pushing complete N-step transitions to the replay memory [agents/DQN.py:58-77]().

**Batch Preparation:**
The `prep_minibatch()` method handles the complexity of converting sampled transitions into PyTorch tensors while managing device placement and tensor shapes [agents/DQN.py:79-99]().

Sources: [agents/DQN.py:65-66](), [agents/DQN.py:19](), [agents/DQN.py:68-77]()

## Memory Data Flow

The complete data flow from environment interaction through memory storage to network training demonstrates how the memory systems integrate with the broader training pipeline.

```mermaid
graph LR
    subgraph "Experience Generation"
        Environment["Environment<br/>Gym/Atari"]
        Agent["RL Agent<br/>get_action()"]
        
        Environment --> Agent
        Agent --> Environment
    end
    
    subgraph "N-Step Processing"
        NStepBuffer["nstep_buffer<br/>Temporary accumulation"]
        RewardSum["R = sum(gamma^i * reward_i)<br/>Discounted return calculation"]
        
        Agent --> NStepBuffer
        NStepBuffer --> RewardSum
    end
    
    subgraph "Memory Storage"
        MemoryPush["memory.push((s, a, R, s_))<br/>Store complete transition"]
        
        RewardSum --> MemoryPush
    end
    
    subgraph "Batch Sampling"
        MemorySample["memory.sample(batch_size)<br/>Return transitions, indices, weights"]
        TensorConversion["prep_minibatch()<br/>Convert to PyTorch tensors"]
        
        MemoryPush --> MemorySample
        MemorySample --> TensorConversion
    end
    
    subgraph "Network Training"
        LossComputation["compute_loss()<br/>TD-error calculation"]
        PriorityUpdate["update_priorities()<br/>Feedback TD-errors"]
        
        TensorConversion --> LossComputation
        LossComputation --> PriorityUpdate
        PriorityUpdate --> MemoryPush
    end
```

**Key Data Transformations:**
1. **Raw Transitions**: `(state, action, reward, next_state)` from environment
2. **N-Step Transitions**: `(state, action, discounted_return, final_next_state)` after accumulation
3. **Tensor Batches**: PyTorch tensors with proper device placement and shapes
4. **Priority Updates**: TD-errors fed back to adjust sampling probabilities

Sources: [agents/DQN.py:68-77](), [agents/DQN.py:79-99](), [agents/DQN.py:118-119]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/hyperparameters.py](utils/hyperparameters.py)

</details>



This document covers the centralized configuration management system used throughout the DeepRL-Tutorials repository. The configuration system provides a unified approach to managing hyperparameters, training settings, and algorithm-specific controls across all implemented reinforcement learning algorithms.

For information about model persistence and checkpointing, see [Model Persistence](#2.5). For details on the base agent interfaces that consume these configurations, see [Agent Base Classes](#2.1).

## Purpose and Architecture

The configuration system is implemented through a single `Config` class that centralizes all hyperparameters and training settings. This design ensures consistent parameter management across different algorithms while allowing easy experimentation and hyperparameter tuning.

```mermaid
graph TB
    subgraph "Configuration System Architecture"
        CONFIG["Config Class<br/>(utils/hyperparameters.py)"]
        
        subgraph "Parameter Categories"
            PPO_PARAMS["PPO Parameters<br/>ppo_epoch, num_mini_batch, ppo_clip_param"]
            A2C_PARAMS["A2C Parameters<br/>num_agents, rollout, value_loss_weight"]
            DQN_PARAMS["DQN Parameters<br/>epsilon_*, GAMMA, LR, TARGET_NET_UPDATE_FREQ"]
            MEMORY_PARAMS["Memory Parameters<br/>EXP_REPLAY_SIZE, BATCH_SIZE, PRIORITY_*"]
            ALG_CONTROL["Algorithm Control<br/>USE_NOISY_NETS, USE_PRIORITY_REPLAY, N_STEPS"]
            SPECIAL_PARAMS["Specialized Parameters<br/>ATOMS, QUANTILES, SEQUENCE_LENGTH"]
        end
        
        CONFIG --> PPO_PARAMS
        CONFIG --> A2C_PARAMS
        CONFIG --> DQN_PARAMS
        CONFIG --> MEMORY_PARAMS
        CONFIG --> ALG_CONTROL
        CONFIG --> SPECIAL_PARAMS
    end
    
    subgraph "Device Configuration"
        DEVICE["torch.device<br/>CUDA/CPU Selection"]
        CONFIG --> DEVICE
    end
```

Sources: [utils/hyperparameters.py:1-69]()

## Configuration Class Structure

The `Config` class serves as a centralized parameter container that is instantiated once and passed to various components throughout the system. All parameters are initialized with sensible defaults in the constructor.

### Core Architecture

| Component | Purpose | Key Attributes |
|-----------|---------|----------------|
| Device Management | Hardware selection | `device` |
| Algorithm Control | Feature toggles | `USE_NOISY_NETS`, `USE_PRIORITY_REPLAY` |
| Learning Parameters | Universal training settings | `GAMMA`, `LR`, `MAX_FRAMES` |
| Memory Management | Replay buffer configuration | `EXP_REPLAY_SIZE`, `BATCH_SIZE` |

### Parameter Categories

The configuration parameters are organized into logical groups based on their purpose:

**Policy Gradient Methods (PPO/A2C)**
- PPO-specific: `ppo_epoch`, `num_mini_batch`, `ppo_clip_param` [utils/hyperparameters.py:10-12]()
- A2C-specific: `num_agents`, `rollout`, `value_loss_weight`, `entropy_loss_weight` [utils/hyperparameters.py:15-18]()
- GAE settings: `USE_GAE`, `gae_tau` [utils/hyperparameters.py:20-21]()

**Value-Based Methods (DQN Family)**
- Exploration: `epsilon_start`, `epsilon_final`, `epsilon_decay`, `epsilon_by_frame` [utils/hyperparameters.py:31-34]()
- Learning control: `LEARN_START`, `UPDATE_FREQ`, `TARGET_NET_UPDATE_FREQ` [utils/hyperparameters.py:41,52,54]()
- Multi-step learning: `N_STEPS` [utils/hyperparameters.py:28]()

**Advanced DQN Variants**
- Categorical DQN: `ATOMS`, `V_MAX`, `V_MIN` [utils/hyperparameters.py:57-59]()
- Quantile Regression: `QUANTILES` [utils/hyperparameters.py:62]()
- DRQN: `SEQUENCE_LENGTH` [utils/hyperparameters.py:65]()
- Noisy Networks: `SIGMA_INIT` [utils/hyperparameters.py:49]()

```mermaid
graph LR
    subgraph "Configuration Integration Flow"
        CONFIG_INIT["Config().__init__"]
        
        subgraph "Algorithm Components"
            PPO_AGENT["PPO Agent"]
            A2C_AGENT["A2C Agent"] 
            DQN_AGENT["DQN Agent"]
            RAINBOW_AGENT["Rainbow Agent"]
            DRQN_AGENT["DRQN Agent"]
        end
        
        subgraph "Infrastructure Components"
            REPLAY_MEMORY["ReplayMemory"]
            PRIORITY_MEMORY["PrioritizedReplayMemory"]
            ROLLOUT_STORAGE["RolloutStorage"]
            EPSILON_SCHEDULER["Epsilon Scheduler"]
        end
        
        CONFIG_INIT --> PPO_AGENT
        CONFIG_INIT --> A2C_AGENT
        CONFIG_INIT --> DQN_AGENT
        CONFIG_INIT --> RAINBOW_AGENT
        CONFIG_INIT --> DRQN_AGENT
        
        CONFIG_INIT --> REPLAY_MEMORY
        CONFIG_INIT --> PRIORITY_MEMORY
        CONFIG_INIT --> ROLLOUT_STORAGE
        CONFIG_INIT --> EPSILON_SCHEDULER
    end
```

Sources: [utils/hyperparameters.py:5-69]()

## Parameter Usage Patterns

### Device Configuration
The `device` attribute automatically selects CUDA if available, otherwise falls back to CPU. This is set once during initialization and used throughout the system for tensor operations.

```python
self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
```

### Epsilon Decay Function
The configuration includes a lambda function for epsilon decay that implements exponential decay based on frame count:

```python
self.epsilon_by_frame = lambda frame_idx: self.epsilon_final + (self.epsilon_start - self.epsilon_final) * math.exp(-1. * frame_idx / self.epsilon_decay)
```

This function is used by DQN agents to schedule exploration during training [utils/hyperparameters.py:34]().

### Priority Experience Replay Parameters
When `USE_PRIORITY_REPLAY` is enabled, several related parameters control the prioritized sampling:
- `PRIORITY_ALPHA`: Controls the degree of prioritization [utils/hyperparameters.py:44]()
- `PRIORITY_BETA_START`: Initial importance sampling correction [utils/hyperparameters.py:45]()
- `PRIORITY_BETA_FRAMES`: Frames over which to anneal beta to 1.0 [utils/hyperparameters.py:46]()

### Feature Toggle System
Boolean flags control which algorithmic features are enabled:
- `USE_NOISY_NETS`: Enables noisy network layers for exploration [utils/hyperparameters.py:24]()
- `USE_PRIORITY_REPLAY`: Switches between standard and prioritized experience replay [utils/hyperparameters.py:25]()
- `USE_GAE`: Enables Generalized Advantage Estimation for policy gradient methods [utils/hyperparameters.py:20]()

## Legacy Configuration
The file contains commented-out legacy parameters at the bottom [utils/hyperparameters.py:71-98](), representing an older approach where parameters were defined as module-level variables rather than class attributes. The current class-based approach provides better encapsulation and easier parameter management.

Sources: [utils/hyperparameters.py:1-98]()

---

# Page: Model Persistence

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/BaseAgent.py](agents/BaseAgent.py)
- [saved_agents/model.dump](saved_agents/model.dump)
- [saved_agents/optim.dump](saved_agents/optim.dump)

</details>



## Purpose and Scope

This document covers the model persistence system in the DeepRL-Tutorials repository, which provides functionality for saving and loading trained neural network models, optimizer states, and experience replay buffers. This system enables training resumption, model checkpointing, and deployment of trained agents across all implemented reinforcement learning algorithms.

For information about the base agent classes that use this persistence system, see [Agent Base Classes](#2.1). For details about the memory management systems that are persisted, see [Memory Management](#2.3).

## System Overview

The model persistence system is centralized in the `BaseAgent` class and provides three main persistence capabilities:

1. **Model State Persistence**: Saving and loading neural network parameters
2. **Optimizer State Persistence**: Preserving training state including momentum and learning rate schedules  
3. **Experience Replay Persistence**: Storing and retrieving experience buffers for off-policy methods

```mermaid
graph TB
    subgraph "BaseAgent Persistence Methods"
        SW["save_w()"] --> MSF["model.dump"]
        SW --> OSF["optim.dump"]
        LW["load_w()"] --> MSF
        LW --> OSF
        
        SR["save_replay()"] --> ERF["exp_replay_agent.dump"]
        LR["load_replay()"] --> ERF
    end
    
    subgraph "File System"
        SD["saved_agents/"]
        SD --> MSF
        SD --> OSF  
        SD --> ERF
    end
    
    subgraph "PyTorch Integration"
        TSave["torch.save()"] --> SW
        TLoad["torch.load()"] --> LW
    end
    
    subgraph "Python Serialization"
        PSave["pickle.dump()"] --> SR
        PLoad["pickle.load()"] --> LR
    end
```

**Persistence System Architecture**

Sources: [agents/BaseAgent.py:30-51]()

## Model and Optimizer Persistence

### Saving Models and Optimizers

The `save_w()` method handles persistence of both model parameters and optimizer state:

```mermaid
flowchart LR
    Agent["BaseAgent Instance"] --> SaveW["save_w()"]
    SaveW --> TorchSaveModel["torch.save(model.state_dict())"]
    SaveW --> TorchSaveOptim["torch.save(optimizer.state_dict())"]
    
    TorchSaveModel --> ModelFile["./saved_agents/model.dump"]
    TorchSaveOptim --> OptimFile["./saved_agents/optim.dump"]
    
    ModelFile --> Storage[("File System Storage")]
    OptimFile --> Storage
```

**Model and Optimizer Save Process**

The method saves:
- **Model State**: All learnable parameters using `self.model.state_dict()`
- **Optimizer State**: Training state including momentum buffers, step counts, and hyperparameters using `self.optimizer.state_dict()`

Sources: [agents/BaseAgent.py:30-32]()

### Loading Models and Optimizers

The `load_w()` method restores both model and optimizer state with safety checks:

```mermaid
flowchart TD
    LoadW["load_w()"] --> CheckModel{"model.dump exists?"}
    LoadW --> CheckOptim{"optim.dump exists?"}
    
    CheckModel -->|Yes| LoadModel["model.load_state_dict()"]
    CheckModel -->|No| SkipModel["Skip model loading"]
    
    LoadModel --> SyncTarget["target_model.load_state_dict()"]
    
    CheckOptim -->|Yes| LoadOptim["optimizer.load_state_dict()"]
    CheckOptim -->|No| SkipOptim["Skip optimizer loading"]
    
    SyncTarget --> Complete["Loading Complete"]
    LoadOptim --> Complete
    SkipModel --> Complete
    SkipOptim --> Complete
```

**Model and Optimizer Load Process**

Key features:
- **File Existence Checks**: Uses `os.path.isfile()` to verify files exist before loading
- **Target Model Synchronization**: Automatically syncs target networks for DQN-style algorithms
- **Graceful Degradation**: Continues execution if files are missing

Sources: [agents/BaseAgent.py:34-43]()

## Experience Replay Persistence

### Replay Buffer Serialization

The system provides dedicated methods for persisting experience replay buffers used by off-policy algorithms:

| Method | Purpose | Serialization | File Path |
|--------|---------|---------------|-----------|
| `save_replay()` | Save experience buffer | `pickle.dump()` | `./saved_agents/exp_replay_agent.dump` |
| `load_replay()` | Load experience buffer | `pickle.load()` | `./saved_agents/exp_replay_agent.dump` |

```mermaid
graph LR
    Memory["self.memory"] --> SaveReplay["save_replay()"]
    SaveReplay --> PickleDump["pickle.dump()"]
    PickleDump --> ReplayFile["exp_replay_agent.dump"]
    
    ReplayFile --> PickleLoad["pickle.load()"]
    PickleLoad --> LoadReplay["load_replay()"]
    LoadReplay --> RestoreMemory["Restore self.memory"]
```

**Experience Replay Persistence Flow**

Sources: [agents/BaseAgent.py:45-51]()

## File Structure and Storage

### Persistence Directory Layout

All persistence files are stored in the `saved_agents/` directory:

```
saved_agents/
├── model.dump           # Neural network parameters
├── optim.dump          # Optimizer state and hyperparameters  
└── exp_replay_agent.dump   # Experience replay buffer
```

### File Formats and Contents

| File | Format | Contents | Size Characteristics |
|------|--------|----------|---------------------|
| `model.dump` | PyTorch state dict | Network weights, biases, batch norm stats | Proportional to model size |
| `optim.dump` | PyTorch optimizer state | Momentum buffers, step counts, hyperparameters | Often larger than model |
| `exp_replay_agent.dump` | Python pickle | Transition tuples, priorities, indices | Depends on buffer capacity |

The `optim.dump` file can be significantly larger than the model file since optimizers like Adam maintain exponential moving averages for each parameter.

Sources: [agents/BaseAgent.py:31-32, 36-37, 46, 49](), [saved_agents/optim.dump:1-10]()

## Integration with Agent Hierarchy

### BaseAgent as Persistence Provider

The persistence functionality is implemented in `BaseAgent` and inherited by all specific algorithm implementations:

```mermaid
classDiagram
    class BaseAgent {
        +save_w()
        +load_w() 
        +save_replay()
        +load_replay()
        +model
        +optimizer
        +memory
    }
    
    class DQNAgent {
        +inherits persistence
    }
    
    class A2CAgent {
        +inherits persistence  
    }
    
    class PPOAgent {
        +inherits persistence
    }
    
    BaseAgent <|-- DQNAgent
    BaseAgent <|-- A2CAgent  
    BaseAgent <|-- PPOAgent
```

**Agent Class Hierarchy and Persistence**

### Cross-Algorithm Compatibility

The persistence system works uniformly across:
- **Value-based methods**: DQN, Double DQN, Dueling DQN, Rainbow, etc.
- **Policy-based methods**: A2C, PPO with different network architectures
- **Hybrid methods**: Actor-Critic variants with separate actor/critic networks

This is achieved through PyTorch's generic `state_dict()` mechanism which handles arbitrary network architectures.

Sources: [agents/BaseAgent.py:10-51]()

## Usage Patterns and Best Practices

### Training Checkpoints

Typical usage during training involves periodic saves:

```python
# During training loop
if episode % checkpoint_frequency == 0:
    agent.save_w()          # Save model and optimizer
    agent.save_replay()     # Save experience buffer
```

### Model Deployment

For deployment or evaluation:

```python
# Initialize agent
agent = DQNAgent(config, env)

# Load trained model
agent.load_w()              # Loads model and optimizer

# Deploy without replay buffer loading
```

### Recovery from Interruption

The system enables seamless training resumption:

1. Training interrupted → files remain in `saved_agents/`
2. Restart training script → `load_w()` and `load_replay()` restore state
3. Training continues from previous step

Sources: [agents/BaseAgent.py:30-51]()

---

# Page: Deep Q-Network (DQN) Algorithm Family

# Deep Q-Network (DQN) Algorithm Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01.DQN.ipynb](01.DQN.ipynb)
- [02.NStep_DQN.ipynb](02.NStep_DQN.ipynb)
- [agents/DQN.py](agents/DQN.py)
- [dqn_devel.py](dqn_devel.py)

</details>



This document covers the implementation and variants of Deep Q-Network (DQN) algorithms in the DeepRL-Tutorials repository. The DQN family represents value-based reinforcement learning methods that learn Q-functions using deep neural networks to estimate optimal action values for decision making.

For information about actor-critic methods like A2C and PPO, see [Actor-Critic Algorithm Family](#4). For details about the underlying neural network architectures, see [Neural Network Architectures](#2.2).

## Core DQN Architecture

The DQN algorithm family follows a consistent architectural pattern built around experience replay, target networks, and Q-value estimation. The core implementation centers on the `Model` class in `agents/DQN.py`.

```mermaid
graph TB
    subgraph "DQN Agent Components"
        Model["Model class<br/>(agents/DQN.py)"]
        MainNet["model<br/>(DQN network)"]
        TargetNet["target_model<br/>(DQN network)"]
        Memory["memory<br/>(ExperienceReplayMemory)"]
        Optimizer["optimizer<br/>(Adam)"]
    end
    
    subgraph "Training Loop"
        GetAction["get_action()"]
        Update["update()"]
        PrepBatch["prep_minibatch()"]
        ComputeLoss["compute_loss()"]
        UpdateTarget["update_target_model()"]
    end
    
    subgraph "Network Architecture"
        DQNNet["DQN<br/>(networks/networks.py)"]
        AtariBody["AtariBody<br/>(network_bodies.py)"]
        Conv1["conv1: 32 filters"]
        Conv2["conv2: 64 filters"] 
        Conv3["conv3: 64 filters"]
        FC1["fc1: 512 units"]
        FC2["fc2: num_actions"]
    end
    
    Model --> MainNet
    Model --> TargetNet
    Model --> Memory
    Model --> Optimizer
    
    MainNet --> DQNNet
    TargetNet --> DQNNet
    DQNNet --> AtariBody
    AtariBody --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> FC1
    FC1 --> FC2
    
    Update --> PrepBatch
    PrepBatch --> ComputeLoss
    ComputeLoss --> Optimizer
    Update --> UpdateTarget
```

**DQN Training Flow**
```mermaid
graph LR
    Env["Environment"] --> Obs["observation"]
    Obs --> GetAction["get_action()<br/>ε-greedy"]
    GetAction --> Action["action"]
    Action --> Env
    Env --> Reward["reward"]
    Env --> NextObs["next_observation"]
    
    subgraph "Experience Storage"
        Obs --> Memory["ExperienceReplayMemory"]
        Action --> Memory
        Reward --> Memory
        NextObs --> Memory
    end
    
    Memory --> Sample["sample(batch_size)"]
    Sample --> ComputeLoss["compute_loss()<br/>MSE(Q_target - Q_current)"]
    ComputeLoss --> BackProp["optimizer.step()"]
    
    BackProp --> UpdateCount["update_count++"]
    UpdateCount --> TargetUpdate{"update_count %<br/>TARGET_NET_UPDATE_FREQ == 0"}
    TargetUpdate -->|Yes| CopyWeights["target_model.load_state_dict()"]
```

**Sources:** [agents/DQN.py:13-178](), [01.DQN.ipynb:174-314](), [networks/networks.py](), [networks/network_bodies.py]()

## DQN Variants Implementation

The repository implements multiple DQN variants through inheritance and configuration flags. Each variant modifies specific aspects of the base DQN algorithm while maintaining the core architecture.

```mermaid
graph TB
    subgraph "DQN Variant Hierarchy"
        BaseDQN["Model<br/>(agents/DQN.py)"]
        
        BaseDQN --> NStep["N-Step DQN<br/>(02.NStep_DQN.ipynb)"]
        BaseDQN --> DoubleDQN["Double DQN<br/>(03.Double_DQN.ipynb)"]
        BaseDQN --> DuelingDQN["Dueling DQN<br/>(04.Dueling_DQN.ipynb)"]
        BaseDQN --> NoisyDQN["Noisy DQN<br/>(05.DQN-NoisyNets.ipynb)"]
        BaseDQN --> PriorityDQN["Priority Replay DQN<br/>(06.DQN_PriorityReplay.ipynb)"]
        
        subgraph "Distributional Methods"
            BaseDQN --> CategoricalDQN["Categorical DQN<br/>(07.Categorical-DQN.ipynb)"]
            BaseDQN --> RainbowDQN["Rainbow DQN<br/>(08.Rainbow.ipynb)"]
            BaseDQN --> QRDQN["QR-DQN<br/>(09.QuantileRegression-DQN.ipynb)"]
            BaseDQN --> QRRainbow["QR-Rainbow<br/>(10.Quantile-Rainbow.ipynb)"]
        end
        
        BaseDQN --> DRQN["DRQN<br/>(11.DRQN.ipynb)"]
    end
    
    subgraph "Configuration Flags"
        UseNoisy["USE_NOISY_NETS"]
        UsePriority["USE_PRIORITY_REPLAY"]
        NSteps["N_STEPS"]
        Atoms["ATOMS"]
        Quantiles["QUANTILES"]
    end
    
    UseNoisy --> NoisyDQN
    UsePriority --> PriorityDQN
    NSteps --> NStep
    Atoms --> CategoricalDQN
    Quantiles --> QRDQN
```

**Key Variant Features:**

| Variant | Key Innovation | Configuration | Implementation |
|---------|---------------|---------------|----------------|
| N-Step DQN | Multi-step returns | `N_STEPS > 1` | [agents/DQN.py:68-77]() |
| Double DQN | Separate action selection/evaluation | `get_max_next_state_action()` | [agents/DQN.py:167-168]() |
| Dueling DQN | Value/Advantage decomposition | Custom network architecture | Network modification |
| Noisy Nets | Parameter noise for exploration | `USE_NOISY_NETS=True` | [agents/DQN.py:18,105,113,155]() |
| Priority Replay | Weighted experience sampling | `USE_PRIORITY_REPLAY=True` | [agents/DQN.py:19,66,118-119]() |
| Categorical DQN | Value distribution modeling | `ATOMS`, `V_MIN`, `V_MAX` | Distributional loss |
| Rainbow | Combines multiple improvements | Multiple flags | Unified implementation |

**Sources:** [agents/DQN.py:13-178](), [02.NStep_DQN.ipynb](), [dqn_devel.py:17-18,21,38-57]()

## Memory Systems and Experience Replay

DQN algorithms rely on experience replay to break correlation between consecutive samples and improve training stability. The system supports multiple replay buffer implementations.

```mermaid
graph TB
    subgraph "Memory Hierarchy"
        BaseMemory["ExperienceReplayMemory<br/>(utils/ReplayMemory.py)"]
        PriorityMemory["PrioritizedReplayMemory<br/>(utils/ReplayMemory.py)"]
        RecurrentMemory["RecurrentExperienceReplayMemory<br/>(utils/ReplayMemory.py)"]
    end
    
    subgraph "Memory Operations"
        Push["push(transition)"]
        Sample["sample(batch_size)"]
        UpdatePriorities["update_priorities()"]
    end
    
    subgraph "Transition Storage"
        State["state (s)"]
        Action["action (a)"]
        Reward["reward (r)"]
        NextState["next_state (s')"]
        Done["done flag"]
    end
    
    subgraph "N-Step Processing"
        NStepBuffer["nstep_buffer"]
        DiscountedReturn["R = Σ γⁱ * r_i"]
        AppendReplay["append_to_replay()"]
    end
    
    BaseMemory --> Push
    BaseMemory --> Sample
    PriorityMemory --> UpdatePriorities
    
    State --> Push
    Action --> Push  
    Reward --> Push
    NextState --> Push
    
    Push --> NStepBuffer
    NStepBuffer --> DiscountedReturn
    DiscountedReturn --> AppendReplay
    AppendReplay --> BaseMemory
```

**N-Step Return Calculation:**
The N-step mechanism accumulates rewards over multiple time steps before storing in replay memory:

```mermaid
graph LR
    subgraph "N-Step Accumulation"
        T1["(s₁, a₁, r₁, s₂)"] --> Buffer["nstep_buffer"]
        T2["(s₂, a₂, r₂, s₃)"] --> Buffer
        T3["(s₃, a₃, r₃, s₄)"] --> Buffer
        Buffer --> Check{"len(buffer) >= N_STEPS"}
        Check -->|Yes| Compute["R = r₁ + γr₂ + γ²r₃"]
        Compute --> Store["store(s₁, a₁, R, s₄)"]
        Store --> PopFirst["buffer.pop(0)"]
    end
```

**Sources:** [agents/DQN.py:68-77,170-175](), [02.NStep_DQN.ipynb:151-161](), [utils/ReplayMemory.py]()

## Training Configuration and Hyperparameters

The DQN family uses a centralized configuration system through the `Config` class, allowing easy experimentation with different hyperparameters and algorithm variants.

```mermaid
graph TB
    subgraph "Configuration System"
        ConfigClass["Config<br/>(utils/hyperparameters.py)"]
        
        subgraph "Core Parameters"
            Gamma["GAMMA = 0.99"]
            LR["LR = 1e-4"]
            BatchSize["BATCH_SIZE = 32"]
            BufferSize["EXP_REPLAY_SIZE = 100000"]
        end
        
        subgraph "Training Control"
            LearnStart["LEARN_START = 10000"]
            MaxFrames["MAX_FRAMES = 1000000"]
            UpdateFreq["UPDATE_FREQ = 1"]
            TargetUpdate["TARGET_NET_UPDATE_FREQ = 1000"]
        end
        
        subgraph "Exploration"
            EpsStart["epsilon_start = 1.0"]
            EpsFinal["epsilon_final = 0.01"]
            EpsDecay["epsilon_decay = 30000"]
            EpsFunc["epsilon_by_frame(λ)"]
        end
        
        subgraph "Variant Specific"
            NSteps["N_STEPS = 1"]
            UseNoisy["USE_NOISY_NETS = False"]
            UsePriority["USE_PRIORITY_REPLAY = False"]
            SigmaInit["SIGMA_INIT = 0.5"]
            PriorityAlpha["PRIORITY_ALPHA = 0.6"]
        end
    end
    
    ConfigClass --> Gamma
    ConfigClass --> LR
    ConfigClass --> BatchSize
    ConfigClass --> BufferSize
    ConfigClass --> LearnStart
    ConfigClass --> MaxFrames
    ConfigClass --> UpdateFreq
    ConfigClass --> TargetUpdate
    ConfigClass --> EpsStart
    ConfigClass --> EpsFinal
    ConfigClass --> EpsDecay
    ConfigClass --> EpsFunc
    ConfigClass --> NSteps
    ConfigClass --> UseNoisy
    ConfigClass --> UsePriority
    ConfigClass --> SigmaInit
    ConfigClass --> PriorityAlpha
```

**Development Training Script:**
The `dqn_devel.py` script demonstrates how to configure and run DQN training:

```mermaid
graph TD
    Script["dqn_devel.py"] --> ConfigSetup["Config setup"]
    ConfigSetup --> EnvSetup["Environment setup<br/>make_atari(), wrap_deepmind()"]
    EnvSetup --> ModelInit["Model initialization"]
    ModelInit --> TrainingLoop["Training loop"]
    
    subgraph "Training Loop Components"
        TrainingLoop --> EpsilonCalc["epsilon = epsilon_by_frame()"]
        EpsilonCalc --> ActionSelect["action = model.get_action()"]
        ActionSelect --> EnvStep["env.step(action)"]
        EnvStep --> ModelUpdate["model.update()"]
        ModelUpdate --> LogReward["Save episode reward"]
        LogReward --> CheckDone{"done?"}
        CheckDone -->|Yes| Reset["env.reset()<br/>model.finish_nstep()"]
        CheckDone -->|No| EpsilonCalc
        Reset --> EpsilonCalc
    end
```

**Epsilon Decay Schedule:**
The exploration strategy uses exponential decay: `ε = ε_final + (ε_start - ε_final) * exp(-frame_idx / decay)`

**Sources:** [dqn_devel.py:14-63,88-116](), [utils/hyperparameters.py](), [agents/DQN.py:14-60]()

## Integration with Core Infrastructure

The DQN algorithm family integrates with shared infrastructure components for maximum code reuse and maintainability.

```mermaid
graph TB
    subgraph "DQN Integration Points"
        DQNAgent["DQN Model<br/>(agents/DQN.py)"]
        BaseAgent["BaseAgent<br/>(agents/BaseAgent.py)"]
        
        subgraph "Shared Infrastructure"
            Networks["Network Architectures<br/>(networks/)"]
            Memory["Memory Systems<br/>(utils/ReplayMemory.py)"]
            Config["Configuration<br/>(utils/hyperparameters.py)"]
            Plotting["Visualization<br/>(utils/plot.py)"]
            Wrappers["Environment Wrappers<br/>(utils/wrappers.py)"]
            Persistence["Model Persistence<br/>(saved_agents/)"]
        end
        
        subgraph "Environment Interface"
            MakeAtari["make_atari()"]
            WrapDeepMind["wrap_deepmind()"]
            WrapPyTorch["WrapPyTorch()"]
            Monitor["bench.Monitor()"]
        end
    end
    
    DQNAgent --> BaseAgent
    DQNAgent --> Networks
    DQNAgent --> Memory
    DQNAgent --> Config
    
    BaseAgent --> Plotting
    BaseAgent --> Persistence
    
    DQNAgent --> MakeAtari
    MakeAtari --> WrapDeepMind
    WrapDeepMind --> WrapPyTorch
    WrapPyTorch --> Monitor
```

**Key Integration Features:**

1. **Inheritance from BaseAgent:** Provides common functionality for logging, model persistence, and training utilities
2. **Modular Network Architecture:** Uses `AtariBody` for feature extraction with algorithm-specific heads
3. **Flexible Memory Systems:** Supports standard, prioritized, and recurrent replay buffers
4. **Environment Preprocessing:** Standard Atari preprocessing pipeline with frame stacking and normalization
5. **Logging and Visualization:** Integrated plotting and monitoring capabilities

**Sources:** [agents/DQN.py:6-8,13-15](), [agents/BaseAgent.py](), [utils/wrappers.py](), [dqn_devel.py:9-12,78-83]()

---

# Page: Basic DQN Implementation

# Basic DQN Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01.DQN.ipynb](01.DQN.ipynb)
- [agents/DQN.py](agents/DQN.py)
- [dqn_devel.py](dqn_devel.py)

</details>



## Purpose and Scope

This document covers the core Deep Q-Network (DQN) implementation in the DeepRL-Tutorials repository. It provides the foundational DQN agent that serves as the base for more advanced variants. The implementation includes the basic DQN algorithm with experience replay, target networks, and epsilon-greedy exploration.

For information about DQN enhancements like Double DQN and Dueling networks, see [DQN Enhancements](#3.2). For distributional methods like Categorical DQN, see [Distributional DQN Methods](#3.3).

## DQN Architecture Overview

The basic DQN implementation consists of several key components that work together to learn optimal Q-values for action selection:

```mermaid
graph TB
    subgraph "Environment Interaction"
        Env["Environment"]
        Agent["DQN Agent (Model)"]
    end
    
    subgraph "Neural Networks"
        MainNet["Main Q-Network (DQN)"]
        TargetNet["Target Q-Network (DQN)"]
        AtariBody["AtariBody Feature Extractor"]
    end
    
    subgraph "Memory System"
        ReplayBuffer["ExperienceReplayMemory"]
        NStepBuffer["N-Step Buffer"]
    end
    
    subgraph "Training Components"
        Optimizer["Adam Optimizer"]
        LossComp["Loss Computation"]
    end
    
    Env --> Agent
    Agent --> Env
    Agent --> MainNet
    Agent --> TargetNet
    MainNet --> AtariBody
    TargetNet --> AtariBody
    Agent --> ReplayBuffer
    Agent --> NStepBuffer
    Agent --> Optimizer
    Agent --> LossComp
    ReplayBuffer --> LossComp
    MainNet --> LossComp
    TargetNet --> LossComp
```

Sources: [agents/DQN.py:1-178](), [01.DQN.ipynb:1-314]()

## Core DQN Agent Implementation

The main DQN agent is implemented in the `Model` class, which inherits from `BaseAgent`. This class orchestrates all components of the DQN algorithm:

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `model` | Main Q-network for action selection | `DQN` with `AtariBody` |
| `target_model` | Target network for stable training | Updated every `TARGET_NET_UPDATE_FREQ` steps |
| `memory` | Experience replay buffer | `ExperienceReplayMemory` or `PrioritizedReplayMemory` |
| `optimizer` | Network parameter optimization | Adam optimizer with configurable learning rate |
| `nstep_buffer` | N-step return computation | Configurable N-step horizon |

### Network Declaration

The agent creates two identical networks - a main network for action selection and a target network for computing stable Q-targets:

```python
def declare_networks(self):
    self.model = DQN(self.num_feats, self.num_actions, noisy=self.noisy, 
                     sigma_init=self.sigma_init, body=AtariBody)
    self.target_model = DQN(self.num_feats, self.num_actions, noisy=self.noisy, 
                           sigma_init=self.sigma_init, body=AtariBody)
```

Sources: [agents/DQN.py:61-63](), [01.DQN.ipynb:212-214]()

## Network Architecture

The DQN uses a convolutional neural network architecture designed for processing Atari game frames:

### AtariBody Feature Extractor

The `AtariBody` component processes raw pixel observations through convolutional layers:

- **Conv1**: 32 filters, 8x8 kernel, stride 4
- **Conv2**: 64 filters, 4x4 kernel, stride 2  
- **Conv3**: 64 filters, 3x3 kernel, stride 1
- **Fully Connected**: 512 hidden units
- **Output Layer**: Q-values for each action

### DQN Network Structure

```mermaid
graph LR
    Input["Input State (84x84x4)"] --> Conv1["Conv1 (32, 8x8, s=4)"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2 (64, 4x4, s=2)"]
    Conv2 --> ReLU2["ReLU"]
    ReLU2 --> Conv3["Conv3 (64, 3x3, s=1)"]
    Conv3 --> ReLU3["ReLU"]
    ReLU3 --> Flatten["Flatten"]
    Flatten --> FC1["FC1 (512)"]
    FC1 --> ReLU4["ReLU"]
    ReLU4 --> FC2["FC2 (num_actions)"]
    FC2 --> QValues["Q-Values"]
```

Sources: [01.DQN.ipynb:133-159](), [networks/network_bodies.py]()

## Experience Replay System

The DQN implementation uses experience replay to break correlation between consecutive experiences and improve sample efficiency:

### Basic Experience Replay

The `ExperienceReplayMemory` stores transitions `(state, action, reward, next_state)` in a circular buffer:

```python
class ExperienceReplayMemory:
    def __init__(self, capacity):
        self.capacity = capacity
        self.memory = []

    def push(self, transition):
        self.memory.append(transition)
        if len(self.memory) > self.capacity:
            del self.memory[0]

    def sample(self, batch_size):
        return random.sample(self.memory, batch_size), None, None
```

### N-Step Returns

The implementation supports N-step learning for improved temporal credit assignment:

```python
def append_to_replay(self, s, a, r, s_):
    self.nstep_buffer.append((s, a, r, s_))
    
    if(len(self.nstep_buffer) < self.nsteps):
        return
    
    R = sum([self.nstep_buffer[i][2]*(self.gamma**i) for i in range(self.nsteps)])
    state, action, _, _ = self.nstep_buffer.pop(0)
    
    self.memory.push((state, action, R, s_))
```

Sources: [agents/DQN.py:68-77](), [01.DQN.ipynb:103-118](), [agents/DQN.py:170-175]()

## Training Process

The DQN training process follows the standard deep reinforcement learning loop with experience collection, replay sampling, and network updates:

```mermaid
graph TD
    Start["Start Episode"] --> GetState["Get Current State"]
    GetState --> SelectAction["Select Action (ε-greedy)"]
    SelectAction --> ExecuteAction["Execute Action in Environment"]
    ExecuteAction --> GetReward["Receive Reward and Next State"]
    GetReward --> StoreExp["Store Experience in Replay Buffer"]
    StoreExp --> CheckUpdate{"Update Condition Met?"}
    CheckUpdate -->|No| GetState
    CheckUpdate -->|Yes| SampleBatch["Sample Batch from Replay Buffer"]
    SampleBatch --> ComputeLoss["Compute Q-Learning Loss"]
    ComputeLoss --> BackProp["Backpropagate and Update Main Network"]
    BackProp --> UpdateTarget{"Update Target Network?"}
    UpdateTarget -->|No| GetState
    UpdateTarget -->|Yes| CopyWeights["Copy Main Network Weights to Target"]
    CopyWeights --> GetState
```

### Action Selection

The agent uses epsilon-greedy exploration with optional noisy networks:

```python
def get_action(self, s, eps=0.1):
    with torch.no_grad():
        if np.random.random() >= eps or self.static_policy or self.noisy:
            X = torch.tensor([s], device=self.device, dtype=torch.float)
            self.model.sample_noise()
            a = self.model(X).max(1)[1].view(1, 1)
            return a.item()
        else:
            return np.random.randint(0, self.num_actions)
```

### Loss Computation

The Q-learning loss uses the Bellman equation with target network stabilization:

```python
def compute_loss(self, batch_vars):
    batch_state, batch_action, batch_reward, non_final_next_states, 
    non_final_mask, empty_next_state_values, indices, weights = batch_vars

    # Current Q-values
    self.model.sample_noise()
    current_q_values = self.model(batch_state).gather(1, batch_action)
    
    # Target Q-values
    with torch.no_grad():
        max_next_q_values = torch.zeros(self.batch_size, device=self.device, 
                                       dtype=torch.float).unsqueeze(dim=1)
        if not empty_next_state_values:
            max_next_action = self.get_max_next_state_action(non_final_next_states)
            self.target_model.sample_noise()
            max_next_q_values[non_final_mask] = self.target_model(non_final_next_states).gather(1, max_next_action)
        expected_q_values = batch_reward + ((self.gamma**self.nsteps)*max_next_q_values)

    # Compute loss
    diff = (expected_q_values - current_q_values)
    loss = self.MSE(diff).mean()
    return loss
```

### Target Network Updates

The target network is updated periodically to provide stable learning targets:

```python
def update_target_model(self):
    self.update_count += 1
    self.update_count = self.update_count % self.target_net_update_freq
    if self.update_count == 0:
        self.target_model.load_state_dict(self.model.state_dict())
```

Sources: [agents/DQN.py:151-159](), [agents/DQN.py:101-125](), [agents/DQN.py:161-165](), [01.DQN.ipynb:288-296](), [01.DQN.ipynb:244-262](), [01.DQN.ipynb:297-301]()

## Key Configuration Parameters

The DQN implementation supports various hyperparameters for customization:

| Parameter | Purpose | Default/Typical Value |
|-----------|---------|----------------------|
| `GAMMA` | Discount factor | 0.99 |
| `LR` | Learning rate | 1e-4 |
| `TARGET_NET_UPDATE_FREQ` | Target network update frequency | 1000 |
| `EXP_REPLAY_SIZE` | Replay buffer size | 100000 |
| `BATCH_SIZE` | Training batch size | 32 |
| `LEARN_START` | Steps before learning starts | 10000 |
| `UPDATE_FREQ` | Training frequency | 1 |
| `N_STEPS` | N-step return horizon | 1 |

The implementation also supports advanced features like:
- **Noisy Networks**: Controlled by `USE_NOISY_NETS` flag
- **Prioritized Experience Replay**: Controlled by `USE_PRIORITY_REPLAY` flag
- **Gradient Clipping**: Applied to prevent exploding gradients

Sources: [agents/DQN.py:21-31](), [01.DQN.ipynb:62-88]()

---

# Page: DQN Enhancements

# DQN Enhancements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02.NStep_DQN.ipynb](02.NStep_DQN.ipynb)
- [03.Double_DQN.ipynb](03.Double_DQN.ipynb)
- [04.Dueling_DQN.ipynb](04.Dueling_DQN.ipynb)
- [05.DQN-NoisyNets.ipynb](05.DQN-NoisyNets.ipynb)
- [06.DQN_PriorityReplay.ipynb](06.DQN_PriorityReplay.ipynb)

</details>



This page covers improvements to the basic Deep Q-Network (DQN) algorithm implemented in this repository. These enhancements address specific limitations of vanilla DQN including sample efficiency, overestimation bias, and exploration strategies. For information about basic DQN implementation, see [Basic DQN Implementation](#3.1). For advanced distributional methods, see [Distributional DQN Methods](#3.3).

## Overview

The DQN enhancement techniques implemented here build upon the foundational `DQN_Agent` class to improve learning stability and efficiency. Each enhancement can be applied independently or combined with others:

```mermaid
graph TB
    subgraph "DQN Enhancement Techniques"
        BasicDQN["Basic DQN Agent<br/>agents/DQN.py"]
        
        NStep["N-Step Learning<br/>02.NStep_DQN.ipynb"]
        DoubleDQN["Double DQN<br/>03.Double_DQN.ipynb"] 
        DuelingDQN["Dueling Architecture<br/>04.Dueling_DQN.ipynb"]
        NoisyNets["Noisy Networks<br/>05.DQN-NoisyNets.ipynb"]
        
        BasicDQN --> NStep
        BasicDQN --> DoubleDQN
        BasicDQN --> DuelingDQN
        BasicDQN --> NoisyNets
    end
    
    subgraph "Core Components"
        Memory["ExperienceReplayMemory<br/>utils/ReplayMemory.py"]
        Networks["DQN Networks<br/>networks/networks.py"]
        Config["Config<br/>utils/hyperparameters.py"]
    end
    
    BasicDQN --> Memory
    BasicDQN --> Networks
    BasicDQN --> Config
```

Sources: [02.NStep_DQN.ipynb:1-44](), [03.Double_DQN.ipynb:1-44](), [04.Dueling_DQN.ipynb:1-44](), [05.DQN-NoisyNets.ipynb:1-44](), [agents/DQN.py]()

## N-Step Learning

N-Step DQN accumulates rewards over multiple time steps before updating, improving sample efficiency and propagating rewards faster through the network. Instead of using single-step TD targets, it uses n-step returns.

### Implementation Architecture

```mermaid
graph TB
    subgraph "N-Step DQN Components"
        Model["Model Class<br/>02.NStep_DQN.ipynb"]
        BaseAgent["BaseAgent<br/>agents/BaseAgent.py"]
        
        Model --> BaseAgent
        
        Buffer["nstep_buffer<br/>List of transitions"]
        AppendReplay["append_to_replay()<br/>Accumulates n-step returns"]
        FinishNstep["finish_nstep()<br/>Handles episode end"]
        
        Model --> Buffer
        Model --> AppendReplay
        Model --> FinishNstep
    end
    
    subgraph "Configuration"
        NSteps["N_STEPS = 3<br/>config parameter"]
        Gamma["GAMMA = 0.99<br/>discount factor"]
    end
    
    AppendReplay --> NSteps
    AppendReplay --> Gamma
```

The core enhancement is in the `append_to_replay` method which accumulates rewards over `N_STEPS`:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `nstep_buffer` | Stores recent transitions | `self.nstep_buffer = []` |
| `append_to_replay()` | Accumulates n-step returns | Sums discounted rewards over n steps |
| `finish_nstep()` | Handles episode termination | Processes remaining buffer entries |

The n-step return calculation follows: `R = sum([self.nstep_buffer[i][2]*(self.gamma**i) for i in range(self.nsteps)])`

Sources: [02.NStep_DQN.ipynb:141-160](), [02.NStep_DQN.ipynb:246-251]()

## Double DQN

Double DQN addresses overestimation bias in Q-learning by using the main network to select actions and the target network to evaluate them. This decouples action selection from action evaluation.

### Key Modification

```mermaid
graph LR
    subgraph "Action Selection"
        MainNet["self.model<br/>Main Network"]
        ActionSelect["Action Selection<br/>argmax Q(s',a)"]
        MainNet --> ActionSelect
    end
    
    subgraph "Action Evaluation"
        TargetNet["self.target_model<br/>Target Network"] 
        ActionEval["Action Evaluation<br/>Q_target(s',a_selected)"]
        TargetNet --> ActionEval
    end
    
    ActionSelect --> ActionEval
```

The essential change is in the `get_max_next_state_action` method:

```python
def get_max_next_state_action(self, next_states):
    return self.model(next_states).max(dim=1)[1].view(-1, 1)
```

This contrasts with standard DQN which uses the target network for both selection and evaluation.

Sources: [03.Double_DQN.ipynb:107-108]()

## Dueling DQN

Dueling DQN separates the representation of state values and action advantages, allowing the network to learn which states are valuable independently of the action effects.

### Network Architecture

```mermaid
graph TB
    subgraph "DuelingDQN Architecture"
        Input["Input State<br/>Atari frames"]
        Conv1["conv1<br/>32 filters, 8x8, stride=4"]
        Conv2["conv2<br/>64 filters, 4x4, stride=2"] 
        Conv3["conv3<br/>64 filters, 3x3, stride=1"]
        
        Input --> Conv1
        Conv1 --> Conv2
        Conv2 --> Conv3
        
        subgraph "Value Stream"
            Val1["val1<br/>Linear(feature_size, 512)"]
            Val2["val2<br/>Linear(512, 1)"]
            Conv3 --> Val1
            Val1 --> Val2
        end
        
        subgraph "Advantage Stream"
            Adv1["adv1<br/>Linear(feature_size, 512)"]
            Adv2["adv2<br/>Linear(512, num_actions)"]
            Conv3 --> Adv1
            Adv1 --> Adv2
        end
        
        Combine["Q(s,a) = V(s) + A(s,a) - mean(A(s,·))"]
        Val2 --> Combine
        Adv2 --> Combine
    end
```

The aggregation formula ensures identifiability: `val + adv - adv.mean()`

Sources: [04.Dueling_DQN.ipynb:103-139](), [04.Dueling_DQN.ipynb:132]()

## Noisy Networks

Noisy Networks replace ε-greedy exploration with parametric noise added directly to the network weights, enabling state-dependent exploration.

### NoisyLinear Layer Structure

```mermaid
graph TB
    subgraph "NoisyLinear Components"
        WeightMu["weight_mu<br/>Learned weight means"]
        WeightSigma["weight_sigma<br/>Learned weight std"]
        WeightEpsilon["weight_epsilon<br/>Sampled noise"]
        
        BiasMu["bias_mu<br/>Learned bias means"]
        BiasSigma["bias_sigma<br/>Learned bias std"]
        BiasEpsilon["bias_epsilon<br/>Sampled noise"]
        
        FinalWeight["Final Weight<br/>μ + σ ⊙ ε"]
        FinalBias["Final Bias<br/>μ + σ ⊙ ε"]
        
        WeightMu --> FinalWeight
        WeightSigma --> FinalWeight
        WeightEpsilon --> FinalWeight
        
        BiasMu --> FinalBias
        BiasSigma --> FinalBias
        BiasEpsilon --> FinalBias
        
        Output["Linear(input, final_weight, final_bias)"]
        FinalWeight --> Output
        FinalBias --> Output
    end
```

Key components include:

| Parameter | Purpose | Initialization |
|-----------|---------|----------------|
| `weight_mu` | Mean weights | Uniform(-1/√in, 1/√in) |
| `weight_sigma` | Weight noise scale | σ_init/√in_features |
| `sample_noise()` | Generates correlated noise | Factorized Gaussian |

The noise generation uses factorized Gaussian noise for efficiency: `ε_out ⊗ ε_in` where each factor is transformed as `sign(x)√|x|`.

Sources: [05.DQN-NoisyNets.ipynb:102-139](), [05.DQN-NoisyNets.ipynb:124-132]()

## Training Integration

All enhancements integrate with the base training loop through method overrides and configuration parameters:

```mermaid
graph TB
    subgraph "Training Flow Integration"
        GetAction["get_action()<br/>Action selection"]
        Update["update()<br/>Network updates"] 
        ComputeLoss["compute_loss()<br/>Loss calculation"]
        
        subgraph "Enhancement-Specific Overrides"
            NStepAppend["N-Step: append_to_replay()"]
            DoubleAction["Double: get_max_next_state_action()"]
            DuelingNet["Dueling: DuelingDQN network"]
            NoisyAction["Noisy: sample_noise() calls"]
        end
        
        GetAction --> NoisyAction
        Update --> NStepAppend
        ComputeLoss --> DoubleAction
        ComputeLoss --> NoisyAction
        
        Config["Config Parameters<br/>N_STEPS, SIGMA_INIT, etc."]
        Config --> GetAction
        Config --> Update
        Config --> ComputeLoss
    end
```

### Configuration Parameters

Each enhancement introduces specific hyperparameters:

| Enhancement | Key Parameters | Default Values |
|-------------|----------------|----------------|
| N-Step | `N_STEPS` | 3 |
| Double DQN | None (algorithmic change) | - |
| Dueling | None (architectural change) | - |
| Noisy Networks | `SIGMA_INIT`, `NOISY_NETS` | 0.5, True |

Sources: [02.NStep_DQN.ipynb:83-84](), [05.DQN-NoisyNets.ipynb:63-66]()

## Implementation Inheritance

The enhancement implementations follow a consistent pattern of inheriting from the base `DQN_Agent` and selectively overriding methods:

```mermaid
graph TB
    subgraph "Class Hierarchy"
        BaseAgent["BaseAgent<br/>agents/BaseAgent.py<br/>Base RL functionality"]
        DQNAgent["DQN_Agent<br/>agents/DQN.py<br/>Core DQN implementation"]
        
        BaseAgent --> DQNAgent
        
        NStepModel["N-Step Model<br/>02.NStep_DQN.ipynb<br/>Overrides: append_to_replay, finish_nstep"]
        DoubleModel["Double DQN Model<br/>03.Double_DQN.ipynb<br/>Overrides: get_max_next_state_action"]
        DuelingModel["Dueling Model<br/>04.Dueling_DQN.ipynb<br/>Overrides: declare_networks"]
        NoisyModel["Noisy Model<br/>05.DQN-NoisyNets.ipynb<br/>Overrides: declare_networks, compute_loss, get_action"]
        
        DQNAgent --> NStepModel
        DQNAgent --> DoubleModel
        DQNAgent --> DuelingModel
        DQNAgent --> NoisyModel
    end
```

This design enables modular enhancement composition and maintains compatibility with the core training infrastructure.

Sources: [02.NStep_DQN.ipynb:103](), [03.Double_DQN.ipynb:103](), [04.Dueling_DQN.ipynb:155](), [05.DQN-NoisyNets.ipynb:199]()

---

# Page: Distributional DQN Methods

# Distributional DQN Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [07.Categorical-DQN.ipynb](07.Categorical-DQN.ipynb)
- [08.Rainbow.ipynb](08.Rainbow.ipynb)
- [09.QuantileRegression-DQN.ipynb](09.QuantileRegression-DQN.ipynb)
- [10.Quantile-Rainbow.ipynb](10.Quantile-Rainbow.ipynb)
- [agents/Categorical_DQN.py](agents/Categorical_DQN.py)
- [agents/QuantileRegression_DQN.py](agents/QuantileRegression_DQN.py)
- [agents/Quantile_Rainbow.py](agents/Quantile_Rainbow.py)
- [agents/Rainbow.py](agents/Rainbow.py)

</details>



## Purpose and Scope

This document covers the distributional Deep Q-Network (DQN) variants implemented in the repository, which model the full distribution of returns rather than just expected values. These methods include Categorical DQN (C51), Quantile Regression DQN, and Rainbow, which combines distributional learning with other DQN improvements.

For basic DQN implementation details, see [3.1](#3.1). For DQN enhancements like Double DQN and Dueling networks, see [3.2](#3.2).

## Distributional Reinforcement Learning Overview

Traditional DQN learns scalar Q-values representing expected returns. Distributional methods instead learn the full probability distribution of returns, providing richer information about uncertainty and risk. The key insight is that the Bellman equation can be extended to operate on distributions rather than expectations.

## Implementation Architecture

The distributional DQN methods follow a common architectural pattern, extending the base `DQN_Agent` with distribution-specific components:

```mermaid
graph TB
    DQN_Agent["DQN_Agent<br/>(Base Class)"]
    
    CatDQN["Categorical_DQN.Model"]
    QR_DQN["QuantileRegression_DQN.Model"] 
    Rainbow["Rainbow.Model"]
    QR_Rainbow["Quantile_Rainbow.Model"]
    
    CatNet["CategoricalDQN<br/>(Network)"]
    QRNet["QRDQN<br/>(Network)"]
    DuelingCatNet["CategoricalDuelingDQN<br/>(Network)"]
    DuelingQRNet["DuelingQRDQN<br/>(Network)"]
    
    DQN_Agent --> CatDQN
    DQN_Agent --> QR_DQN
    DQN_Agent --> Rainbow
    DQN_Agent --> QR_Rainbow
    
    CatDQN --> CatNet
    QR_DQN --> QRNet
    Rainbow --> DuelingCatNet
    QR_Rainbow --> DuelingQRNet
```

Sources: [agents/Categorical_DQN.py:9-18](), [agents/QuantileRegression_DQN.py:9-15](), [agents/Rainbow.py:9-19](), [agents/Quantile_Rainbow.py:10-18]()

## Categorical DQN (C51)

Categorical DQN represents the return distribution using a fixed set of atoms (support points) with learnable probabilities. The distribution is defined over a discrete set of values between `V_MIN` and `V_MAX`.

### Network Architecture

```mermaid
graph LR
    Input["State Input<br/>(84x84x4)"]
    Conv1["Conv2d(4,32,8,4)"]
    Conv2["Conv2d(32,64,4,2)"]
    Conv3["Conv2d(64,64,3,1)"]
    FC1["Linear(3136,512)"]
    FC2["Linear(512,num_actions×atoms)"]
    Output["Softmax<br/>(Action×Atoms)"]
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> FC1
    FC1 --> FC2
    FC2 --> Output
```

The network outputs `num_actions × atoms` values, reshaped to `(batch, actions, atoms)` and passed through softmax to produce probability distributions.

Sources: [07.Categorical-DQN.ipynb:106-133](), [networks/networks.py]()

### Key Implementation Details

The agent maintains several key components:

- **Atoms**: Number of discrete support points (typically 51)
- **Support**: Fixed values `torch.linspace(v_min, v_max, atoms)`
- **Delta**: Spacing between atoms `(v_max - v_min) / (atoms - 1)`

```python
self.atoms = config.ATOMS
self.v_max = config.V_MAX  
self.v_min = config.V_MIN
self.supports = torch.linspace(self.v_min, self.v_max, self.atoms).view(1, 1, self.atoms)
self.delta = (self.v_max - self.v_min) / (self.atoms - 1)
```

Sources: [agents/Categorical_DQN.py:12-16]()

### Distributional Bellman Update

The core innovation is the projection operation that maps the Bellman update back onto the fixed support:

```mermaid
graph TB
    NextDist["Next State Distribution<br/>p(s',a*)"]
    Reward["Reward r"]
    TZ["Tz = r + γ * support"]
    Clamp["Clamp(v_min, v_max)"]
    Project["Project onto Support"]
    TargetDist["Target Distribution m"]
    
    NextDist --> TZ
    Reward --> TZ
    TZ --> Clamp
    Clamp --> Project
    Project --> TargetDist
```

The projection distributes probability mass to neighboring atoms using linear interpolation:

Sources: [agents/Categorical_DQN.py:24-48]()

## Quantile Regression DQN

Quantile Regression DQN (QR-DQN) takes a different approach, learning fixed quantiles of the return distribution rather than fixed support points. This allows the support to adapt based on the data.

### Network Architecture

```mermaid
graph LR
    Input["State Input"]
    ConvLayers["Convolutional Layers<br/>(Same as C51)"]
    FC1["Linear(3136,512)"]
    FC2["Linear(512,num_actions×quantiles)"]
    Output["Raw Quantiles<br/>(Action×Quantiles)"]
    
    Input --> ConvLayers
    ConvLayers --> FC1
    FC1 --> FC2
    FC2 --> Output
```

Unlike Categorical DQN, no softmax is applied since outputs represent quantile values directly.

Sources: [09.QuantileRegression-DQN.ipynb:103-130]()

### Quantile Regression Loss

The key innovation is the quantile regression (Huber) loss that penalizes errors asymmetrically based on the quantile:

```python
diff = quantiles_next.t().unsqueeze(-1) - quantiles.unsqueeze(0)
loss = self.huber(diff) * torch.abs(self.cumulative_density.view(1, -1) - (diff < 0).to(torch.float))
```

The `cumulative_density` represents the fixed quantile fractions `(2*i+1)/(2*N)` for N quantiles.

Sources: [agents/QuantileRegression_DQN.py:48-50]()

## Rainbow Implementation

Rainbow combines distributional learning (C51) with several other DQN improvements:

- **Categorical DQN**: Distributional value learning
- **Dueling Networks**: Separate value and advantage streams  
- **Noisy Networks**: Parameter space noise for exploration
- **Priority Replay**: Importance sampling from replay buffer
- **Multi-step Returns**: N-step TD targets

### Network Architecture

```mermaid
graph TB
    Input["State Input"]
    ConvLayers["Convolutional Layers"]
    
    AdvStream["Advantage Stream<br/>NoisyLinear(512)"]
    ValStream["Value Stream<br/>NoisyLinear(512)"]
    
    AdvOut["NoisyLinear(512, actions×atoms)"]
    ValOut["NoisyLinear(512, atoms)"]
    
    Combine["val + adv - mean(adv)"]
    Softmax["Softmax(dim=2)"]
    
    Input --> ConvLayers
    ConvLayers --> AdvStream
    ConvLayers --> ValStream
    
    AdvStream --> AdvOut
    ValStream --> ValOut
    
    AdvOut --> Combine
    ValOut --> Combine
    Combine --> Softmax
```

Sources: [08.Rainbow.ipynb:113-154](), [agents/Rainbow.py:21-23]()

### Integration with Priority Replay

Rainbow uses `PrioritizedReplayMemory` and updates priorities based on distributional loss:

```python
loss = -(target_prob * current_dist.log()).sum(-1)
self.memory.update_priorities(indices, loss.detach().squeeze().abs().cpu().numpy().tolist())
loss = loss * weights
```

Sources: [agents/Rainbow.py:68-71]()

## Training Process Flow

The training process for distributional methods follows this general pattern:

```mermaid
graph TB
    Sample["Sample Batch from Memory"]
    Forward["Forward Pass<br/>Current Distribution"]
    Target["Compute Target Distribution<br/>(Projection/Next Quantiles)"]
    Loss["Compute Distributional Loss<br/>(Cross-entropy/Quantile)"]
    Update["Update Priorities<br/>(If Priority Replay)"]
    Backward["Backward Pass"]
    
    Sample --> Forward
    Forward --> Target
    Target --> Loss
    Loss --> Update
    Update --> Backward
    Backward --> Sample
```

### Action Selection

All distributional methods convert distributions back to scalar Q-values for action selection:

**Categorical DQN**: `(distribution * supports).sum(dim=2)`
**Quantile Regression**: `(quantiles * quantile_weight).sum(dim=2)`

Sources: [agents/Categorical_DQN.py:75-76](), [agents/QuantileRegression_DQN.py:64]()

## Configuration Parameters

Key hyperparameters for distributional methods:

| Parameter | Categorical | Quantile | Description |
|-----------|-------------|----------|-------------|
| `ATOMS` | 51 | - | Number of categorical atoms |
| `V_MIN` | -10 | - | Minimum value support |
| `V_MAX` | 10 | - | Maximum value support |
| `QUANTILES` | - | 51 | Number of quantiles |
| `N_STEPS` | 1 | 1 | Multi-step returns (3 for Rainbow) |

Sources: [07.Categorical-DQN.ipynb:87-90](), [09.QuantileRegression-DQN.ipynb:86-87](), [08.Rainbow.ipynb:88-94]()

---

# Page: Recurrent DQN (DRQN)

# Recurrent DQN (DRQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11.DRQN.ipynb](11.DRQN.ipynb)
- [agents/DRQN.py](agents/DRQN.py)

</details>



## Purpose and Scope

This document covers the Deep Recurrent Q-Network (DRQN) implementation, which extends the basic DQN algorithm to handle sequential observations and partial observability by incorporating recurrent neural network components. DRQN is designed for environments where the current observation alone may not provide sufficient information for optimal decision-making, requiring the agent to maintain memory of past observations.

For information about the basic DQN implementation, see [Basic DQN Implementation](#3.1). For other DQN variants that don't use recurrence, see [DQN Enhancements](#3.2).

## Architecture Overview

DRQN extends the standard DQN architecture by replacing the fully connected layers with a recurrent layer (GRU) that can maintain hidden state across time steps. This allows the agent to learn temporal patterns and handle partial observability in the environment.

```mermaid
graph TB
    subgraph "DRQN Agent Architecture"
        ENV["Environment"] --> OBS["Observation"]
        OBS --> SEQ["Sequence Buffer<br/>(self.seq)"]
        SEQ --> DRQN_NET["DRQN Network<br/>(GRU + FC layers)"]
        DRQN_NET --> QVALS["Q-Values"]
        QVALS --> ACTION["Action Selection"]
        ACTION --> ENV
        
        subgraph "Memory System"
            RECURRENT_MEM["RecurrentExperienceReplayMemory"]
            TRANSITIONS["Sequential Transitions"]
        end
        
        OBS --> RECURRENT_MEM
        ACTION --> RECURRENT_MEM
        RECURRENT_MEM --> TRANSITIONS
        TRANSITIONS --> BATCH["Sequence Batches"]
        BATCH --> LOSS["Loss Computation"]
        LOSS --> UPDATE["Network Update"]
        UPDATE --> DRQN_NET
    end
```

**Sources:** [agents/DRQN.py:1-94](), [11.DRQN.ipynb:1-424]()

## Key Components

### DRQN Agent

The `Model` class in `agents/DRQN.py` extends the base DQN agent with recurrent capabilities:

```mermaid
graph LR
    subgraph "Class Hierarchy"
        DQN_AGENT["DQN_Agent<br/>(base class)"] --> DRQN_MODEL["Model<br/>(DRQN implementation)"]
    end
    
    subgraph "Key Methods"
        DRQN_MODEL --> DECLARE_NET["declare_networks()"]
        DRQN_MODEL --> DECLARE_MEM["declare_memory()"]
        DRQN_MODEL --> PREP_BATCH["prep_minibatch()"]
        DRQN_MODEL --> COMPUTE_LOSS["compute_loss()"]
        DRQN_MODEL --> GET_ACTION["get_action()"]
        DRQN_MODEL --> RESET_HX["reset_hx()"]
    end
    
    subgraph "State Management"
        SEQUENCE_LENGTH["self.sequence_length"]
        SEQ_BUFFER["self.seq<br/>(observation sequence)"]
    end
```

**Sources:** [agents/DRQN.py:12-16](), [agents/DRQN.py:90-93]()

### Network Architecture

The DRQN network combines convolutional feature extraction with recurrent processing:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Body | Feature extraction from observations | `SimpleBody` or `AtariBody` |
| GRU Layer | Recurrent processing of feature sequences | `nn.GRU` with configurable hidden size |
| Output Layer | Q-value prediction | Fully connected layer |

**Sources:** [11.DRQN.ipynb:158-193](), [agents/DRQN.py:20-22]()

### Recurrent Experience Replay

The `RecurrentExperienceReplayMemory` handles sequence-based sampling:

```mermaid
graph TD
    subgraph "Recurrent Replay Memory"
        MEMORY_BUFFER["Memory Buffer<br/>(self.memory)"]
        SEQUENCE_SAMPLING["Sequence Sampling"]
        
        MEMORY_BUFFER --> RANDOM_ENDPOINTS["Random End Points"]
        RANDOM_ENDPOINTS --> SEQUENCE_EXTRACTION["Extract Sequences<br/>(seq_length steps back)"]
        SEQUENCE_EXTRACTION --> EPISODE_BOUNDARY["Handle Episode Boundaries"]
        EPISODE_BOUNDARY --> PADDING["Zero Padding<br/>(if needed)"]
        PADDING --> SEQUENCE_BATCH["Sequence Batch"]
    end
```

**Sources:** [11.DRQN.ipynb:107-143](), [agents/DRQN.py:24-26]()

## Training Process

### Sequence Management

The agent maintains a sequence buffer of fixed length for action selection:

- **Sequence Length**: Configurable parameter (`config.SEQUENCE_LENGTH`)
- **Buffer Update**: FIFO buffer that stores recent observations
- **Reset Handling**: Buffer is reset at episode boundaries

**Sources:** [agents/DRQN.py:14](), [agents/DRQN.py:90-93]()

### Mini-batch Preparation

The `prep_minibatch()` method handles sequence-based batch preparation:

1. **Sample Sequences**: Extract sequences from replay memory
2. **Reshape Tensors**: Format data as `[batch_size, sequence_length, features]`
3. **Handle Next States**: Extract next states for sequence endpoints only
4. **Boundary Handling**: Manage transitions across episode boundaries

**Sources:** [agents/DRQN.py:28-49]()

### Loss Computation

The loss computation process differs from standard DQN in several ways:

| Aspect | Standard DQN | DRQN |
|--------|--------------|------|
| Input Shape | `[batch_size, features]` | `[batch_size, seq_length, features]` |
| Q-value Extraction | Single time step | All time steps in sequence |
| Target Calculation | Per transition | Per sequence |
| Loss Masking | None | Optional masking of early sequence steps |

**Sources:** [agents/DRQN.py:51-70](), [11.DRQN.ipynb:247-274]()

## Implementation Details

### Action Selection

The `get_action()` method processes sequences for action selection:

```python
# Sequence buffer management
self.seq.pop(0)           # Remove oldest observation
self.seq.append(s)        # Add current observation
X = torch.tensor([self.seq], device=self.device, dtype=torch.float)
a, _ = self.model(X)      # Forward pass through network
a = a[:, -1, :]          # Select Q-values from last time step
```

**Sources:** [agents/DRQN.py:72-84]()

### Network Configuration

The DRQN network supports various configuration options:

- **GRU Size**: Hidden state dimension (default: 512)
- **Bidirectional**: Optional bidirectional processing
- **Body Type**: Feature extraction architecture (`SimpleBody`, `AtariBody`)

**Sources:** [11.DRQN.ipynb:158-193]()

### Hyperparameters

Key DRQN-specific hyperparameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `SEQUENCE_LENGTH` | 8 | Length of observation sequences |
| `GRU_SIZE` | 512 | Hidden state dimension |
| `BATCH_SIZE` | 32 | Number of sequences per batch |

**Sources:** [11.DRQN.ipynb:90-91]()

### Memory Efficiency

The recurrent replay memory implements several optimizations:

- **Episode Boundary Detection**: Prevents sampling across episode boundaries
- **Zero Padding**: Handles sequences shorter than required length
- **Efficient Sampling**: Reduces memory overhead compared to storing all possible sequences

**Sources:** [11.DRQN.ipynb:118-143]()

---

# Page: Actor-Critic Algorithm Family

# Actor-Critic Algorithm Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [12.A2C.ipynb](12.A2C.ipynb)
- [13.GAE.ipynb](13.GAE.ipynb)
- [14.PPO.ipynb](14.PPO.ipynb)
- [README.md](README.md)
- [a2c_devel.py](a2c_devel.py)
- [agents/PPO.py](agents/PPO.py)
- [results.png](results.png)
- [utils/RolloutStorage.py](utils/RolloutStorage.py)
- [utils/plot.py](utils/plot.py)

</details>



This page covers the actor-critic family of policy gradient algorithms implemented in the DeepRL-Tutorials repository, including Advantage Actor-Critic (A2C) and Proximal Policy Optimization (PPO). These algorithms combine value-based and policy-based methods by learning both a policy (actor) and a value function (critic) simultaneously.

For specific implementation details of A2C, see [Advantage Actor-Critic (A2C)](#4.1). For PPO implementation details, see [Proximal Policy Optimization (PPO)](#4.2). For value-based methods like DQN, see [Deep Q-Network (DQN) Algorithm Family](#3).

## Algorithm Overview

Actor-critic methods maintain two neural networks: an actor that outputs action probabilities and a critic that estimates state values. The critic is used to reduce the variance of policy gradient estimates, making training more stable than pure policy gradient methods like REINFORCE.

The implemented algorithms use on-policy learning, collecting experience through parallel environment interactions and updating the policy using the collected trajectories. Both A2C and PPO share the same core architecture but differ in their policy update mechanisms.

## Architecture Overview

```mermaid
graph TB
    subgraph "Training Loop"
        ENV["Environment"] --> COLLECT["Experience Collection"]
        COLLECT --> ROLLOUT["RolloutStorage"]
        ROLLOUT --> UPDATE["Policy Update"]
        UPDATE --> ENV
    end
    
    subgraph "Neural Networks"
        ACTOR["Actor (Policy)"] --> ACTORCRITIC["ActorCritic Network"]
        CRITIC["Critic (Value)"] --> ACTORCRITIC
    end
    
    subgraph "Algorithms"
        A2C["A2C Model"] --> BASEAGENT["BaseAgent"]
        PPO["PPO Model"] --> A2C
    end
    
    subgraph "Infrastructure"
        CONFIG["Config"] --> ROLLOUT
        CONFIG --> A2C
        CONFIG --> PPO
        PLOTTING["plot.py"] --> TRAINING["Training Monitoring"]
    end
    
    ACTORCRITIC --> A2C
    ACTORCRITIC --> PPO
    ROLLOUT --> UPDATE
```

Sources: [a2c_devel.py:1-159](), [12.A2C.ipynb:1-329](), [14.PPO.ipynb:1-256](), [agents/PPO.py:1-77]()

## Core Components

```mermaid
graph TB
    subgraph "RolloutStorage Class"
        OBSERVATIONS["observations"] --> ROLLOUT_STORAGE["RolloutStorage"]
        REWARDS["rewards"] --> ROLLOUT_STORAGE
        VALUES["value_preds"] --> ROLLOUT_STORAGE
        ACTIONS["actions"] --> ROLLOUT_STORAGE
        LOGPROBS["action_log_probs"] --> ROLLOUT_STORAGE
        MASKS["masks"] --> ROLLOUT_STORAGE
        RETURNS["returns"] --> ROLLOUT_STORAGE
    end
    
    subgraph "ActorCritic Network"
        CONV1["conv1"] --> FEATURES["Feature Extraction"]
        CONV2["conv2"] --> FEATURES
        CONV3["conv3"] --> FEATURES
        FC1["fc1"] --> FEATURES
        FEATURES --> ACTOR_LINEAR["actor_linear"]
        FEATURES --> CRITIC_LINEAR["critic_linear"]
    end
    
    subgraph "Training Methods"
        COMPUTE_RETURNS["compute_returns()"] --> GAE["GAE Computation"]
        EVALUATE_ACTIONS["evaluate_actions()"] --> POLICY_EVAL["Policy Evaluation"]
        GET_ACTION["get_action()"] --> ACTION_SAMPLING["Action Sampling"]
        UPDATE["update()"] --> LOSS_COMPUTATION["Loss Computation"]
    end
    
    subgraph "PPO Extensions"
        FEED_FORWARD_GEN["feed_forward_generator()"] --> MINIBATCH["Mini-batch Sampling"]
        CLIP_PARAM["clip_param"] --> CLIPPED_LOSS["Clipped Surrogate Loss"]
    end
    
    ROLLOUT_STORAGE --> COMPUTE_RETURNS
    ACTORCRITIC --> EVALUATE_ACTIONS
    GAE --> UPDATE
    MINIBATCH --> UPDATE
```

Sources: [utils/RolloutStorage.py:4-65](), [12.A2C.ipynb:150-195](), [agents/PPO.py:27-77]()

## Implementation Hierarchy

The actor-critic algorithms follow a clear inheritance structure:

| Class | File | Purpose |
|-------|------|---------|
| `BaseAgent` | `agents/BaseAgent.py` | Base functionality for all RL agents |
| `A2C.Model` | `agents/A2C.py`, `12.A2C.ipynb` | Advantage Actor-Critic implementation |
| `PPO.Model` | `agents/PPO.py`, `14.PPO.ipynb` | PPO extending A2C with clipped updates |

The `PPO.Model` class inherits from `A2C.Model`, reusing the core actor-critic functionality while overriding the `update()` and `compute_loss()` methods to implement the clipped surrogate objective.

## Experience Collection and Storage

Both algorithms use the `RolloutStorage` class to collect and manage experience data:

```mermaid
graph LR
    subgraph "Data Collection Flow"
        STEP1["observations[t]"] --> NETWORK["ActorCritic Network"]
        NETWORK --> ACTION["actions[t]"]
        NETWORK --> VALUE["value_preds[t]"]
        ACTION --> ENV["Environment"]
        ENV --> REWARD["rewards[t]"]
        ENV --> NEXT_OBS["observations[t+1]"]
        REWARD --> INSERT["insert()"]
        NEXT_OBS --> INSERT
        VALUE --> INSERT
        ACTION --> INSERT
    end
    
    subgraph "Return Computation"
        INSERT --> COMPUTE["compute_returns()"]
        COMPUTE --> GAE_CHECK{"USE_GAE?"}
        GAE_CHECK -->|"Yes"| GAE_CALC["GAE Calculation"]
        GAE_CHECK -->|"No"| SIMPLE_CALC["Simple TD Return"]
        GAE_CALC --> RETURNS["returns[t]"]
        SIMPLE_CALC --> RETURNS
    end
```

Sources: [utils/RolloutStorage.py:19-45](), [14.PPO.ipynb:110-151]()

## Key Differences Between A2C and PPO

| Aspect | A2C | PPO |
|--------|-----|-----|
| **Update Frequency** | Single update per rollout | Multiple epochs with mini-batches |
| **Objective Function** | Standard policy gradient | Clipped surrogate objective |
| **Optimizer** | RMSprop | Adam |
| **Advantage Estimation** | Simple or GAE | GAE with normalization |
| **Implementation** | [12.A2C.ipynb:210-329]() | [14.PPO.ipynb:187-256]() |

## Training Configuration

Both algorithms share common hyperparameters managed through the `Config` class:

| Parameter | A2C Default | PPO Default | Purpose |
|-----------|-------------|-------------|---------|
| `num_agents` | 16 | 8 | Parallel environments |
| `rollout` | 5 | 128 | Steps per rollout |
| `GAMMA` | 0.99 | 0.99 | Discount factor |
| `LR` | 7e-4 | 7e-4 | Learning rate |
| `entropy_loss_weight` | 0.01 | 0.01 | Entropy regularization |
| `ppo_epoch` | N/A | 3 | PPO update epochs |
| `num_mini_batch` | N/A | 32 | PPO mini-batch count |

Sources: [12.A2C.ipynb:60-88](), [14.PPO.ipynb:60-95](), [a2c_devel.py:39-60]()

---

# Page: Advantage Actor-Critic (A2C)

# Advantage Actor-Critic (A2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [12.A2C.ipynb](12.A2C.ipynb)
- [13.GAE.ipynb](13.GAE.ipynb)
- [README.md](README.md)
- [a2c_devel.py](a2c_devel.py)
- [results.png](results.png)
- [utils/RolloutStorage.py](utils/RolloutStorage.py)
- [utils/plot.py](utils/plot.py)

</details>



This document covers the Advantage Actor-Critic (A2C) algorithm implementation in the DeepRL-Tutorials repository. A2C is a policy gradient method that uses a value function baseline to reduce variance in policy updates. The implementation includes support for Generalized Advantage Estimation (GAE) and serves as the foundation for more advanced algorithms like PPO.

For information about Proximal Policy Optimization which extends A2C, see [4.2](#4.2). For core infrastructure components used by A2C, see [2](#2).

## Algorithm Overview

A2C combines policy gradient methods with value function approximation, using an actor network to output action probabilities and a critic network to estimate state values. The advantage estimates computed by the critic are used to reduce variance in policy gradient updates.

```mermaid
graph TB
    subgraph "A2C Algorithm Flow"
        Env["Environment"] --> Obs["Observations"]
        Obs --> Actor["Actor Network"]
        Actor --> Actions["Action Sampling"]
        Actions --> Env
        
        Obs --> Critic["Critic Network"] 
        Critic --> Values["Value Estimates"]
        
        subgraph "Advantage Computation"
            Rewards["Rewards"] --> Returns["Return Calculation"]
            Values --> Returns
            Returns --> Advantages["Advantage Estimates"]
        end
        
        Advantages --> PolicyLoss["Policy Loss"]
        Returns --> ValueLoss["Value Loss"] 
        PolicyLoss --> Update["Parameter Update"]
        ValueLoss --> Update
    end
```

Sources: [12.A2C.ipynb:290-322](), [a2c_devel.py:129-136]()

## Core Components

### RolloutStorage

The `RolloutStorage` class manages the collection and storage of experience during training. It maintains trajectories of observations, actions, rewards, and value predictions across multiple parallel environments.

```mermaid
graph LR
    subgraph "RolloutStorage Structure"
        Obs["observations<br/>[num_steps+1, num_processes, *obs_shape]"]
        Actions["actions<br/>[num_steps, num_processes, 1]"]
        Rewards["rewards<br/>[num_steps, num_processes, 1]"]
        Values["value_preds<br/>[num_steps+1, num_processes, 1]"]
        Returns["returns<br/>[num_steps+1, num_processes, 1]"]
        Masks["masks<br/>[num_steps+1, num_processes, 1]"]
        LogProbs["action_log_probs<br/>[num_steps, num_processes, 1]"]
    end
    
    Insert["insert()"] --> Obs
    Insert --> Actions
    Insert --> Rewards
    Insert --> Values
    
    ComputeReturns["compute_returns()"] --> Returns
    ComputeReturns --> GAE["GAE Computation"]
```

Sources: [utils/RolloutStorage.py:4-46](), [12.A2C.ipynb:103-135]()

### ActorCritic Network

The `ActorCritic` network combines both policy and value function approximation in a single architecture with shared convolutional features for Atari environments.

```mermaid
graph TB
    subgraph "ActorCritic Architecture"
        Input["Input Images<br/>[batch, 4, 84, 84]"] --> Conv1["conv1<br/>32 filters, 8x8, stride 4"]
        Conv1 --> Conv2["conv2<br/>64 filters, 4x4, stride 2"] 
        Conv2 --> Conv3["conv3<br/>32 filters, 3x3, stride 1"]
        Conv3 --> FC["fc1<br/>512 units"]
        
        FC --> Actor["actor_linear<br/>num_actions outputs"]
        FC --> Critic["critic_linear<br/>1 output"]
        
        Actor --> Logits["Action Logits"]
        Critic --> Value["State Value"]
    end
```

Sources: [12.A2C.ipynb:150-195]()

## Training Process

### Rollout Collection

The training process alternates between collecting rollouts from the environment and updating the model parameters. Each rollout consists of a fixed number of steps across multiple parallel environments.

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Model as "A2C Model"  
    participant Storage as "RolloutStorage"
    participant Optimizer as "Optimizer"
    
    loop "For each rollout step"
        Model->>Env: "get_action(obs)"
        Env-->>Model: "values, actions, log_probs"
        Model->>Env: "step(actions)"
        Env-->>Model: "obs, rewards, dones"
        Model->>Storage: "insert(obs, actions, rewards, values, masks)"
    end
    
    Model->>Storage: "compute_returns(next_value, gamma)"
    Storage-->>Model: "rollout data"
    Model->>Optimizer: "compute_loss() & backward()"
    Model->>Storage: "after_update()"
```

Sources: [a2c_devel.py:107-136](), [12.A2C.ipynb:290-322]()

### Loss Computation

A2C uses a combined loss function that includes policy loss, value loss, and entropy regularization:

| Loss Component | Formula | Purpose |
|----------------|---------|---------|
| Policy Loss | `-advantages.detach() * action_log_probs` | Maximize expected return |
| Value Loss | `(returns - values)^2` | Minimize value prediction error |
| Entropy Loss | `-dist.entropy()` | Encourage exploration |
| Total Loss | `policy_loss + value_weight * value_loss - entropy_weight * entropy_loss` | Combined objective |

Sources: [12.A2C.ipynb:290-309]()

## Key Classes and Relationships

```mermaid
classDiagram
    class BaseAgent {
        +config: Config
        +device: torch.device
        +save_w()
        +load_w()
    }
    
    class Model {
        +model: ActorCritic
        +rollouts: RolloutStorage
        +optimizer: RMSprop
        +get_action(obs)
        +evaluate_actions(obs, actions)
        +compute_loss(rollouts)
        +update(rollouts)
    }
    
    class ActorCritic {
        +conv1, conv2, conv3: Conv2d
        +fc1: Linear
        +actor_linear: Linear
        +critic_linear: Linear
        +forward(inputs)
    }
    
    class RolloutStorage {
        +observations: Tensor
        +actions: Tensor
        +rewards: Tensor
        +value_preds: Tensor
        +returns: Tensor
        +insert()
        +compute_returns()
        +after_update()
    }
    
    class Config {
        +num_agents: int
        +rollout: int
        +GAMMA: float
        +LR: float
        +entropy_loss_weight: float
        +value_loss_weight: float
    }
    
    BaseAgent <|-- Model
    Model *-- ActorCritic
    Model *-- RolloutStorage
    Model *-- Config
```

Sources: [12.A2C.ipynb:210-328](), [utils/RolloutStorage.py:4-65](), [a2c_devel.py:39-60]()

## Configuration and Hyperparameters

The A2C implementation uses several key hyperparameters that can be configured through the `Config` class:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_agents` | 8-16 | Number of parallel environments |
| `rollout` | 5-128 | Steps per rollout |
| `GAMMA` | 0.99 | Discount factor |
| `LR` | 7e-4 | Learning rate |
| `entropy_loss_weight` | 0.01 | Entropy regularization coefficient |
| `value_loss_weight` | 0.5-1.0 | Value loss coefficient |
| `USE_GAE` | True | Enable Generalized Advantage Estimation |
| `gae_tau` | 0.95 | GAE lambda parameter |

Sources: [a2c_devel.py:42-57](), [12.A2C.ipynb:76-87]()

## Generalized Advantage Estimation

The implementation supports GAE for more stable advantage estimation. When enabled, advantages are computed using exponentially weighted averages of temporal difference errors:

```
δ_t = r_t + γV(s_{t+1}) - V(s_t)
A_t = δ_t + γλδ_{t+1} + (γλ)²δ_{t+2} + ...
```

The GAE computation is handled in the `compute_returns` method of `RolloutStorage`.

Sources: [utils/RolloutStorage.py:34-40]()

## Development Scripts

Two main entry points are provided for A2C training:

- **Jupyter Notebook**: [12.A2C.ipynb]() - Interactive development and experimentation
- **Development Script**: [a2c_devel.py]() - Production training with visualization support

The development script includes Visdom plotting, environment wrappers, and model checkpointing functionality.

Sources: [a2c_devel.py:1-159](), [12.A2C.ipynb]()

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [13.GAE.ipynb](13.GAE.ipynb)
- [14.PPO.ipynb](14.PPO.ipynb)
- [README.md](README.md)
- [a2c_devel.py](a2c_devel.py)
- [agents/PPO.py](agents/PPO.py)
- [utils/RolloutStorage.py](utils/RolloutStorage.py)

</details>



## Purpose and Scope

This document covers the Proximal Policy Optimization (PPO) algorithm implementation in the DeepRL-Tutorials repository. PPO is a policy gradient method that uses a clipped surrogate objective to improve training stability while maintaining sample efficiency. The implementation builds upon the A2C foundation and adds mini-batch optimization with multiple epochs per rollout.

For information about the base Actor-Critic implementation, see [Advantage Actor-Critic (A2C)](#4.1). For neural network architectures used by PPO, see [Neural Network Architectures](#2.2).

## Algorithm Overview

PPO addresses the challenge of policy gradient methods where large policy updates can lead to performance collapse. It introduces a clipped surrogate objective that prevents excessively large policy updates while allowing multiple optimization steps per batch of collected experience.

### PPO Training Flow

```mermaid
flowchart TD
    env["Environment"] --> collect["Collect Rollout Data"]
    collect --> storage["RolloutStorage"]
    storage --> advantages["Compute Advantages"]
    advantages --> minibatch["Generate Mini-batches"]
    minibatch --> loss["Compute PPO Loss"]
    loss --> clip["Apply Clipping"]
    clip --> update["Update Policy"]
    update --> epochs{"More Epochs?"}
    epochs -->|Yes| minibatch
    epochs -->|No| collect
    
    subgraph "PPO Core Components"
        storage
        advantages
        minibatch
        loss
        clip
    end
```

Sources: [agents/PPO.py:43-77](), [14.PPO.ipynb:222-255](), [a2c_devel.py:107-136]()

## Key Components

### PPO Agent Class

The `Model` class in `agents/PPO.py` extends the A2C implementation with PPO-specific functionality:

```mermaid
classDiagram
    class A2C {
        +get_action()
        +evaluate_actions()
        +get_values()
        +save_w()
    }
    
    class PPO_Model {
        +ppo_epoch: int
        +num_mini_batch: int
        +clip_param: float
        +compute_loss()
        +update()
    }
    
    class RolloutStorage {
        +observations: Tensor
        +actions: Tensor
        +rewards: Tensor
        +value_preds: Tensor
        +returns: Tensor
        +action_log_probs: Tensor
        +masks: Tensor
        +insert()
        +compute_returns()
        +feed_forward_generator()
        +after_update()
    }
    
    A2C <|-- PPO_Model
    PPO_Model --> RolloutStorage : uses
    RolloutStorage --> PPO_Model : provides mini-batches
```

Sources: [agents/PPO.py:11-25](), [agents/A2C.py](), [utils/RolloutStorage.py:4-17]()

### Core PPO Implementation

The PPO agent inherits from A2C and adds specific PPO parameters and methods:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `ppo_epoch` | 3 | Number of optimization epochs per rollout |
| `num_mini_batch` | 32 | Number of mini-batches per epoch |
| `ppo_clip_param` | 0.1 | Clipping parameter for surrogate objective |

Sources: [agents/PPO.py:21-23](), [14.PPO.ipynb:76-79](), [a2c_devel.py:42-44]()

### Clipped Surrogate Objective

The core PPO loss function implements the clipped surrogate objective:

```mermaid
flowchart LR
    old_probs["Old Action Log Probs"] --> ratio["Probability Ratio"]
    new_probs["New Action Log Probs"] --> ratio
    ratio --> surr1["Unclipped Surrogate"]
    ratio --> clip["Clip Ratio"]
    clip --> surr2["Clipped Surrogate"]
    advantages["Advantages"] --> surr1
    advantages --> surr2
    surr1 --> min_obj["min(surr1, surr2)"]
    surr2 --> min_obj
    min_obj --> policy_loss["Policy Loss"]
    
    values["Value Predictions"] --> value_loss["Value Loss"]
    returns["Returns"] --> value_loss
    
    entropy["Entropy"] --> total_loss["Total Loss"]
    policy_loss --> total_loss
    value_loss --> total_loss
```

Sources: [agents/PPO.py:27-41](), [14.PPO.ipynb:206-220]()

## RolloutStorage System

The `RolloutStorage` class manages experience collection and provides mini-batch sampling for PPO updates:

### Storage Tensors

| Tensor | Shape | Purpose |
|--------|-------|---------|
| `observations` | `(num_steps+1, num_processes, *obs_shape)` | State observations |
| `actions` | `(num_steps, num_processes, 1)` | Selected actions |
| `action_log_probs` | `(num_steps, num_processes, 1)` | Log probabilities of actions |
| `value_preds` | `(num_steps+1, num_processes, 1)` | Value function predictions |
| `rewards` | `(num_steps, num_processes, 1)` | Environment rewards |
| `returns` | `(num_steps+1, num_processes, 1)` | Computed returns |
| `masks` | `(num_steps+1, num_processes, 1)` | Episode termination masks |

Sources: [utils/RolloutStorage.py:6-12](), [14.PPO.ipynb:110-118]()

### Mini-batch Generation

The `feed_forward_generator` method creates mini-batches for PPO training:

```mermaid
flowchart TD
    rollout["Rollout Data"] --> flatten["Flatten Tensors"]
    flatten --> sampler["BatchSampler"]
    advantages["Computed Advantages"] --> flatten
    
    sampler --> indices["Random Indices"]
    indices --> obs_batch["observations_batch"]
    indices --> act_batch["actions_batch"] 
    indices --> ret_batch["return_batch"]
    indices --> mask_batch["masks_batch"]
    indices --> old_log_batch["old_action_log_probs_batch"]
    indices --> adv_batch["adv_targ"]
    
    obs_batch --> yield["Yield Mini-batch"]
    act_batch --> yield
    ret_batch --> yield
    mask_batch --> yield
    old_log_batch --> yield
    adv_batch --> yield
```

Sources: [utils/RolloutStorage.py:47-65](), [14.PPO.ipynb:153-171]()

## Training Process

### Update Loop

The PPO update process performs multiple epochs of mini-batch optimization:

```mermaid
sequenceDiagram
    participant Agent as PPO Agent
    participant Storage as RolloutStorage
    participant Loss as Loss Function
    participant Optimizer as Adam Optimizer
    
    Agent->>Storage: Collect rollout data
    Agent->>Storage: Compute advantages
    
    loop For each epoch (ppo_epoch times)
        Agent->>Storage: Get mini-batch generator
        loop For each mini-batch
            Storage->>Agent: Yield mini-batch sample
            Agent->>Loss: Compute PPO loss
            Loss->>Agent: Return loss components
            Agent->>Optimizer: Backward pass
            Agent->>Optimizer: Gradient clipping 
            Agent->>Optimizer: Parameter update
        end
    end
    
    Agent->>Storage: after_update()
```

Sources: [agents/PPO.py:43-77](), [14.PPO.ipynb:222-255]()

### Loss Computation Details

The `compute_loss` method implements the complete PPO objective:

1. **Policy Loss**: Clipped surrogate objective
   - Compute probability ratio: `ratio = exp(new_log_probs - old_log_probs)`
   - Unclipped surrogate: `surr1 = ratio * advantages`
   - Clipped surrogate: `surr2 = clamp(ratio, 1-ε, 1+ε) * advantages`
   - Policy loss: `-min(surr1, surr2)`

2. **Value Loss**: Mean squared error between returns and value predictions

3. **Entropy Loss**: Negative entropy to encourage exploration

Sources: [agents/PPO.py:27-41]()

## Configuration and Hyperparameters

### PPO-Specific Configuration

The PPO implementation uses the following key hyperparameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ppo_epoch` | int | 3 | Optimization epochs per rollout |
| `num_mini_batch` | int | 32 | Mini-batches per epoch |
| `ppo_clip_param` | float | 0.1 | Clipping parameter ε |
| `value_loss_weight` | float | 1.0 | Value loss coefficient |
| `entropy_loss_weight` | float | 0.01 | Entropy loss coefficient |
| `grad_norm_max` | float | 0.5 | Gradient clipping threshold |

Sources: [14.PPO.ipynb:76-92](), [a2c_devel.py:42-57]()

### Shared A2C Configuration

PPO inherits configuration from A2C for rollout collection:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `num_agents` | 8 | Parallel environments |
| `rollout` | 128 | Steps per rollout |
| `USE_GAE` | True | Use Generalized Advantage Estimation |
| `gae_tau` | 0.95 | GAE lambda parameter |
| `GAMMA` | 0.99 | Discount factor |

Sources: [a2c_devel.py:47-50](), [14.PPO.ipynb:81-85]()

## Development and Training Scripts

### Development Script Usage

The `a2c_devel.py` script demonstrates PPO training on Atari environments:

```mermaid
flowchart TD
    config["Config Setup"] --> env_setup["Environment Setup"]
    env_setup --> model_init["PPO Model Init"]
    model_init --> rollout_init["Initialize Rollouts"]
    rollout_init --> training_loop["Training Loop"]
    
    subgraph "Training Loop"
        collect["Collect Experience"] --> update_model["Update PPO Model"]
        update_model --> log_stats["Log Statistics"]
        log_stats --> save_model["Save Model"]
        save_model --> collect
    end
    
    training_loop --> training_loop
```

Sources: [a2c_devel.py:62-159]()

The training script imports the PPO model and uses it identically to A2C, with the PPO-specific optimization happening transparently within the `update` method.

Sources: [a2c_devel.py:26](), [a2c_devel.py:83](), [a2c_devel.py:134]()

---

# Page: Development Tools and Utilities

# Development Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [12.A2C.ipynb](12.A2C.ipynb)
- [dqn_devel.py](dqn_devel.py)
- [networks/networks.py](networks/networks.py)
- [results.png](results.png)
- [saved_agents/__init__.py](saved_agents/__init__.py)
- [utils/plot.py](utils/plot.py)

</details>



This document covers the supporting tools and utilities that facilitate the development, training, and monitoring of deep reinforcement learning algorithms in this repository. For information about core training systems, see [Core Infrastructure](#2). For algorithm-specific implementations, see [DQN Algorithm Family](#3) and [Actor-Critic Algorithm Family](#4).

## Purpose and Scope

The development tools and utilities provide essential infrastructure for:
- Standalone training and experimentation workflows
- Real-time visualization and monitoring of training progress  
- Model persistence and checkpointing
- Development and debugging support through structured logging

## System Overview

The development tools form an integrated ecosystem that supports the complete machine learning lifecycle from experimentation to production training.

```mermaid
graph TB
    subgraph "Development Workflow"
        CONFIG["Config System<br/>hyperparameters.py"]
        DEVEL["Development Scripts<br/>dqn_devel.py"]
        PLOT["Visualization<br/>utils/plot.py"]
        SAVE["Model Persistence<br/>saved_agents/"]
        LOG["Data Logging<br/>CSV files in /tmp/gym/"]
    end
    
    subgraph "Core Training"
        AGENT["RL Agents<br/>agents/DQN.py"]
        ENV["Environment<br/>Gym/Atari"]
        NET["Networks<br/>networks/networks.py"]
    end
    
    CONFIG --> DEVEL
    DEVEL --> AGENT
    DEVEL --> ENV
    AGENT --> NET
    AGENT --> LOG
    AGENT --> SAVE
    LOG --> PLOT
    SAVE --> PLOT
```

Sources: [dqn_devel.py:1-117](), [utils/plot.py:1-409]()

## Visualization and Monitoring

The visualization system provides comprehensive monitoring capabilities for training progress through the `utils/plot.py` module, supporting real-time analysis of algorithm performance.

### Core Plotting Functions

The plotting system supports multiple visualization types with sophisticated data processing:

- **Reward tracking**: Episode rewards over time with configurable smoothing
- **Loss monitoring**: Temporal difference errors and training loss metrics  
- **Action analysis**: Action selection frequency distributions
- **Parameter monitoring**: Network parameter magnitudes for noisy networks

Key functions include `plot_all_data()` for comprehensive dashboards, `plot_reward()` for focused reward visualization, and specialized data loading utilities like `load_reward_data()` and `load_custom_data()`.

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Data Collection"
        TRAIN["Training Loop"]
        CSV["CSV Files<br/>monitor.csv<br/>td.csv<br/>action_log.csv"]
    end
    
    subgraph "Data Processing"
        LOAD["Data Loading<br/>load_reward_data()<br/>load_custom_data()"]
        SMOOTH["Smoothing<br/>smooth_reward_curve()<br/>medfilt()"]
        FIX["Interpolation<br/>fix_point()"]
    end
    
    subgraph "Visualization"
        MULTI["Multi-panel<br/>plot_all_data()"]
        SINGLE["Single Plot<br/>plot_reward()"]
        OUTPUT["results.png"]
    end
    
    TRAIN --> CSV
    CSV --> LOAD
    LOAD --> SMOOTH
    SMOOTH --> FIX
    FIX --> MULTI
    FIX --> SINGLE
    MULTI --> OUTPUT
    SINGLE --> OUTPUT
```

Sources: [utils/plot.py:46-79](), [utils/plot.py:82-141]()

### Multi-Panel Visualization

The `plot_all_data()` function creates comprehensive training dashboards with three main panels:

1. **Reward Panel**: Episode rewards with running statistics and trend analysis
2. **Loss Panel**: Training losses including temporal difference errors and parameter monitoring  
3. **Action Panel**: Action selection frequency as stacked area charts

The function supports both Jupyter notebook display (`ipynb=True`) and file output, with automatic timestamping and performance statistics display.

Sources: [utils/plot.py:204-311]()

## Development Scripts

Development scripts provide standalone training environments that integrate all system components for complete, reproducible training workflows.

### DQN Development Script Architecture

The `dqn_devel.py` script demonstrates a complete DQN training setup with integrated monitoring and checkpointing:

```mermaid
graph TB
    subgraph "dqn_devel.py Components"
        SETUP["Configuration Setup<br/>Lines 14-63"]
        ENV_INIT["Environment Creation<br/>Lines 78-83"]
        MODEL_INIT["Model Initialization<br/>Line 83"]
        LOOP["Training Loop<br/>Lines 88-117"]
        MONITOR["Progress Monitoring<br/>Lines 108-114"]
        CHECKPOINT["Model Checkpointing<br/>Lines 109-116"]
    end
    
    SETUP --> ENV_INIT
    ENV_INIT --> MODEL_INIT
    MODEL_INIT --> LOOP
    LOOP --> MONITOR
    LOOP --> CHECKPOINT
    MONITOR --> LOOP
    CHECKPOINT --> LOOP
```

The script integrates configuration management, environment setup, model initialization, training execution, progress monitoring, and automatic checkpointing in a cohesive workflow.

Sources: [dqn_devel.py:14-117]()

### Configuration Management

Development scripts utilize centralized configuration through the `Config` class with comprehensive hyperparameter control:

| Configuration Category | Key Parameters | Purpose |
|------------------------|----------------|---------|
| Algorithm Control | `USE_NOISY_NETS`, `USE_PRIORITY_REPLAY` | Feature toggles for DQN variants |
| Training Parameters | `GAMMA`, `LR`, `BATCH_SIZE` | Core learning hyperparameters |
| Memory Management | `EXP_REPLAY_SIZE`, `TARGET_NET_UPDATE_FREQ` | Experience replay configuration |
| Environment Settings | `MAX_FRAMES`, `LEARN_START` | Training schedule and environment |

Sources: [dqn_devel.py:16-48]()

### Training Loop Implementation

The development script implements a complete training loop with integrated monitoring:

```mermaid
graph LR
    subgraph "Training Loop Flow"
        OBS["get_observation()"]
        ACTION["get_action(epsilon)"]
        STEP["env.step(action)"]
        UPDATE["model.update()"]
        LOG["save_action/reward()"]
        PLOT["plot_all_data()"]
        SAVE["save_w()"]
    end
    
    OBS --> ACTION
    ACTION --> STEP
    STEP --> UPDATE
    UPDATE --> LOG
    LOG --> PLOT
    PLOT --> SAVE
    SAVE --> OBS
```

The loop includes epsilon-greedy exploration, model updates, data logging, periodic visualization, and checkpoint saving every 10,000 frames.

Sources: [dqn_devel.py:88-117]()

## Model Persistence and Checkpointing

The system provides robust model persistence through the `saved_agents/` directory structure and integrated saving mechanisms.

### Persistence Architecture

```mermaid
graph TB
    subgraph "Model State"
        WEIGHTS["Neural Network<br/>model.dump"]
        OPTIM["Optimizer State<br/>optim.dump"]
        CONFIG_STATE["Configuration<br/>Hyperparameters"]
    end
    
    subgraph "Persistence Layer"
        SAVE_W["save_w()<br/>Model Saving"]
        LOAD["Model Loading"]
        RESUME["Training Resume"]
    end
    
    subgraph "Storage"
        AGENTS_DIR["saved_agents/<br/>Directory"]
        MODEL_FILE["model.dump"]
        OPTIM_FILE["optim.dump"]
    end
    
    WEIGHTS --> SAVE_W
    OPTIM --> SAVE_W
    SAVE_W --> AGENTS_DIR
    AGENTS_DIR --> MODEL_FILE
    AGENTS_DIR --> OPTIM_FILE
    
    MODEL_FILE --> LOAD
    OPTIM_FILE --> LOAD
    LOAD --> RESUME
```

The persistence system enables complete training state recovery, supporting interrupted training resumption and model deployment.

Sources: [dqn_devel.py:109](), [saved_agents/__init__.py:1]()

## Data Logging and Analysis

The development infrastructure includes comprehensive data logging for detailed training analysis and debugging.

### Logging System Architecture

The logging system captures multiple data streams during training:

- **Episode Statistics**: Reward accumulation, episode length, completion status
- **Training Metrics**: Temporal difference errors, loss values, gradient norms
- **Behavioral Analytics**: Action selection frequencies and exploration patterns
- **Network Diagnostics**: Parameter magnitudes and update statistics

### File Organization and Formats

Data is systematically organized in CSV format for easy analysis:

| File Type | Content | Frequency |
|-----------|---------|-----------|
| `*.monitor.csv` | Episode rewards, lengths, timestamps | Per episode |
| `td.csv` | Temporal difference errors | Configurable intervals |
| `action_log.csv` | Action selection frequencies | Every 1000 frames |
| `sig_param_mag.csv` | Parameter magnitudes (noisy nets) | Training updates |

The system automatically manages log directory creation and cleanup, ensuring clean data collection across training runs.

Sources: [dqn_devel.py:67-77](), [utils/plot.py:113-141]()

## Integration with Jupyter Notebooks

The development tools seamlessly integrate with Jupyter notebook workflows, supporting interactive research and education.

### Notebook Development Environment

The A2C notebook demonstrates the integrated development approach:

- **Modular Implementation**: Self-contained class definitions with clear interfaces
- **Interactive Experimentation**: Real-time parameter adjustment and visualization
- **Educational Structure**: Step-by-step algorithm development with explanations
- **Production Integration**: Direct compatibility with standalone training scripts

The notebook environment supports both algorithm development and educational use cases through clear separation of conceptual explanation and implementation details.

Sources: [12.A2C.ipynb:1-375]()

This comprehensive development ecosystem provides robust infrastructure for deep reinforcement learning research, supporting workflows from initial algorithm development through large-scale training deployments.

---

# Page: Visualization and Monitoring

# Visualization and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [12.A2C.ipynb](12.A2C.ipynb)
- [results.png](results.png)
- [utils/plot.py](utils/plot.py)

</details>



This page covers the visualization and monitoring tools available in the DeepRL-Tutorials repository for tracking training progress, analyzing agent performance, and debugging reinforcement learning algorithms. The system provides utilities for plotting reward curves, loss metrics, action distributions, and other training statistics both offline and in real-time.

For algorithm-specific training details, see [Deep Q-Network (DQN) Algorithm Family](#3) and [Actor-Critic Algorithm Family](#4).

## Purpose and Scope

The visualization system enables researchers and practitioners to:
- Monitor training progress in real-time during algorithm execution
- Generate publication-quality plots for reward curves and training metrics
- Analyze action selection patterns and policy behavior
- Debug training issues through loss and entropy monitoring
- Compare performance across different algorithm configurations

## Core Plotting Architecture

The visualization system centers around the `utils/plot.py` module, which provides a comprehensive set of plotting functions for different data types and visualization needs.

```mermaid
graph TB
    subgraph "Data Sources"
        MonitorCSV["Monitor CSV Files<br/>*.monitor.csv"]
        TDData["TD Error Data<br/>td.csv"]
        SigmaData["Sigma Parameter Data<br/>sig_param_mag.csv"]
        ActionData["Action Log Data<br/>action_log.csv"]
    end
    
    subgraph "Data Loading Functions"
        LoadReward["load_reward_data()"]
        LoadCustom["load_custom_data()"]
        LoadAction["load_action_data()"]
    end
    
    subgraph "Processing Functions"
        SmoothCurve["smooth_reward_curve()"]
        FixPoint["fix_point()"]
    end
    
    subgraph "Visualization Functions"
        PlotBasic["plot()"]
        PlotAll["plot_all_data()"]
        PlotReward["plot_reward()"]
        VisdomPlot["visdom_plot()"]
    end
    
    MonitorCSV --> LoadReward
    TDData --> LoadCustom
    SigmaData --> LoadCustom
    ActionData --> LoadAction
    
    LoadReward --> SmoothCurve
    LoadCustom --> SmoothCurve
    LoadAction --> FixPoint
    
    SmoothCurve --> PlotBasic
    FixPoint --> PlotAll
    SmoothCurve --> PlotReward
    SmoothCurve --> VisdomPlot
```

Sources: [utils/plot.py:1-489]()

## Data Loading and Processing Pipeline

The system supports multiple data formats and provides preprocessing capabilities for smooth visualization.

### Monitor Data Processing

The primary data source is OpenAI Gym's monitor CSV format, which logs episode rewards, lengths, and timestamps.

```mermaid
graph LR
    subgraph "Monitor CSV Format"
        Episode["Episode Data<br/>(reward, length, time)"]
    end
    
    subgraph "Processing Steps"
        Parse["Parse CSV Lines<br/>load_reward_data()"]
        Sort["Sort by Timestamp"]
        Convert["Convert to Timesteps"]
        Smooth["Apply Smoothing<br/>smooth_reward_curve()"]
        Resample["Resample Points<br/>fix_point()"]
    end
    
    Episode --> Parse
    Parse --> Sort
    Sort --> Convert
    Convert --> Smooth
    Smooth --> Resample
```

The `load_reward_data()` function handles the complete pipeline from raw monitor files to processed visualization data:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant Monitor as "Monitor Files"
    participant Loader as "load_reward_data()"
    participant Smoother as "smooth_reward_curve()"
    participant Plotter as "Plotting Functions"
    
    Training->>Monitor: Write episode data
    Loader->>Monitor: Read *.monitor.csv files
    Loader->>Loader: Parse and sort by timestamp
    Loader->>Loader: Convert to cumulative timesteps
    Loader->>Smoother: Apply smoothing if requested
    Smoother->>Plotter: Return processed x,y data
```

Sources: [utils/plot.py:46-79](), [utils/plot.py:11-19](), [utils/plot.py:22-44]()

## Training Integration

The visualization system integrates seamlessly with training loops through periodic plotting calls and automatic data persistence.

### A2C Training Integration Example

```mermaid
graph TD
    subgraph "Training Loop Flow"
        Start["Training Start"]
        RolloutStep["Rollout Step"]
        Update["Model Update"]
        Check["frame_idx % 100 == 0?"]
        Plot["plot() Function Call"]
        Continue["Continue Training"]
        End["Training Complete"]
    end
    
    subgraph "Visualization Pipeline"
        LoadData["Load Monitor Data"]
        ProcessData["Process & Smooth"]
        GeneratePlot["Generate Plot"]
        Display["Display Results"]
    end
    
    Start --> RolloutStep
    RolloutStep --> Update
    Update --> Check
    Check -->|Yes| Plot
    Check -->|No| Continue
    Plot --> LoadData
    LoadData --> ProcessData
    ProcessData --> GeneratePlot
    GeneratePlot --> Display
    Display --> Continue
    Continue --> RolloutStep
    RolloutStep --> End
```

Sources: [12.A2C.ipynb:437-452](), [utils/plot.py:175-196]()

## Visualization Types and Functions

The system provides multiple visualization functions tailored for different monitoring needs.

### Core Plotting Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot()` | Basic reward plotting | Simple reward curves with timestep formatting |
| `plot_all_data()` | Comprehensive dashboard | Multi-subplot layout with rewards, losses, actions |
| `plot_reward()` | Focused reward analysis | Reward curves with performance metrics |
| `visdom_plot()` | Real-time visualization | Integration with Visdom server |

### Multi-Panel Dashboard

The `plot_all_data()` function creates comprehensive training dashboards with multiple metrics:

```mermaid
graph TB
    subgraph "plot_all_data() Output"
        Panel1["Reward Panel<br/>- Episode rewards over time<br/>- Moving averages<br/>- Performance metrics"]
        Panel2["Loss Panel<br/>- TD error tracking<br/>- Sigma parameter magnitude<br/>- Dual y-axis support"]
        Panel3["Action Panel<br/>- Action selection frequency<br/>- Stacked area chart<br/>- Percentage annotations"]
    end
    
    subgraph "Data Sources"
        RewardData["load_reward_data()"]
        TDData["load_custom_data('td.csv')"]
        SigmaData["load_custom_data('sig_param_mag.csv')"]
        ActionFreq["load_action_data()"]
    end
    
    RewardData --> Panel1
    TDData --> Panel2
    SigmaData --> Panel2
    ActionFreq --> Panel3
```

Sources: [utils/plot.py:204-310](), [utils/plot.py:244-256](), [utils/plot.py:258-278](), [utils/plot.py:280-299]()

## Smoothing and Data Processing

The visualization system includes sophisticated smoothing algorithms to handle noisy training data.

### Smoothing Methods

```mermaid
graph LR
    subgraph "Smoothing Options"
        NoSmooth["No Smoothing<br/>smooth=0"]
        ConvSmooth["Convolution Smoothing<br/>smooth=1"]
        MedianSmooth["Median Filter<br/>smooth=2"]
    end
    
    subgraph "Smoothing Parameters"
        Halfwidth["Halfwidth Calculation<br/>min(31, len(x)/30)"]
        KernelSize["Median Kernel Size<br/>kernel_size=9"]
    end
    
    ConvSmooth --> Halfwidth
    MedianSmooth --> KernelSize
```

The `smooth_reward_curve()` function implements adaptive convolution smoothing:

- **Adaptive window size**: Adjusts smoothing window based on data length
- **Downsampling**: Reduces data points for performance while preserving trends
- **Edge handling**: Proper treatment of data boundaries

Sources: [utils/plot.py:11-19](), [utils/plot.py:72-77]()

## Real-time Visualization Support

The system supports both offline plotting and real-time visualization through Visdom integration.

### Visdom Integration

```mermaid
sequenceDiagram
    participant Training as "Training Process"
    participant PlotFunc as "visdom_plot()"
    participant Matplotlib as "matplotlib"
    participant Visdom as "Visdom Server"
    
    Training->>PlotFunc: Call with data folder
    PlotFunc->>PlotFunc: Load and process data
    PlotFunc->>Matplotlib: Generate plot figure
    PlotFunc->>Matplotlib: Convert to RGB array
    PlotFunc->>Visdom: Send image data
    Visdom->>Training: Return window handle
```

The `visdom_plot()` function enables real-time monitoring by:
- Converting matplotlib figures to RGB arrays
- Transmitting plot data to Visdom server
- Supporting window management for persistent displays

Sources: [utils/plot.py:143-173]()

## File Output and Persistence

The visualization system supports both interactive display and file output for publication and documentation.

### Output Options

```mermaid
graph TD
    subgraph "Display Modes"
        Interactive["Interactive Display<br/>ipynb=True"]
        FileOutput["File Output<br/>ipynb=False"]
    end
    
    subgraph "File Formats"
        PNG["PNG Images<br/>save_filename parameter"]
        Jupyter["Jupyter Notebook<br/>plt.show()"]
    end
    
    Interactive --> Jupyter
    FileOutput --> PNG
```

The plotting functions support dual output modes through the `ipynb` parameter, enabling both interactive exploration in Jupyter notebooks and automated figure generation for reports.

Sources: [utils/plot.py:303-308](), [utils/plot.py:336-341]()

# Visualization and Monitoring

This page covers the visualization and monitoring tools available in the DeepRL-Tutorials repository for tracking training progress, analyzing agent performance, and debugging reinforcement learning algorithms. The system provides utilities for plotting reward curves, loss metrics, action distributions, and other training statistics both offline and in real-time.

For algorithm-specific training details, see [Deep Q-Network (DQN) Algorithm Family](#3) and [Actor-Critic Algorithm Family](#4).

## Purpose and Scope

The visualization system enables researchers and practitioners to:
- Monitor training progress in real-time during algorithm execution
- Generate publication-quality plots for reward curves and training metrics
- Analyze action selection patterns and policy behavior
- Debug training issues through loss and entropy monitoring
- Compare performance across different algorithm configurations

## Core Plotting Architecture

The visualization system centers around the `utils/plot.py` module, which provides a comprehensive set of plotting functions for different data types and visualization needs.

```mermaid
graph TB
    subgraph "Data Sources"
        MonitorCSV["Monitor CSV Files<br/>*.monitor.csv"]
        TDData["TD Error Data<br/>td.csv"]
        SigmaData["Sigma Parameter Data<br/>sig_param_mag.csv"]
        ActionData["Action Log Data<br/>action_log.csv"]
    end
    
    subgraph "Data Loading Functions"
        LoadReward["load_reward_data()"]
        LoadCustom["load_custom_data()"]
        LoadAction["load_action_data()"]
    end
    
    subgraph "Processing Functions"
        SmoothCurve["smooth_reward_curve()"]
        FixPoint["fix_point()"]
    end
    
    subgraph "Visualization Functions"
        PlotBasic["plot()"]
        PlotAll["plot_all_data()"]
        PlotReward["plot_reward()"]
        VisdomPlot["visdom_plot()"]
    end
    
    MonitorCSV --> LoadReward
    TDData --> LoadCustom
    SigmaData --> LoadCustom
    ActionData --> LoadAction
    
    LoadReward --> SmoothCurve
    LoadCustom --> SmoothCurve
    LoadAction --> FixPoint
    
    SmoothCurve --> PlotBasic
    FixPoint --> PlotAll
    SmoothCurve --> PlotReward
    SmoothCurve --> VisdomPlot
```

Sources: [utils/plot.py:1-489]()

## Data Loading and Processing Pipeline

The system supports multiple data formats and provides preprocessing capabilities for smooth visualization.

### Monitor Data Processing

The primary data source is OpenAI Gym's monitor CSV format, which logs episode rewards, lengths, and timestamps.

```mermaid
graph LR
    subgraph "Monitor CSV Format"
        Episode["Episode Data<br/>(reward, length, time)"]
    end
    
    subgraph "Processing Steps"
        Parse["Parse CSV Lines<br/>load_reward_data()"]
        Sort["Sort by Timestamp"]
        Convert["Convert to Timesteps"]
        Smooth["Apply Smoothing<br/>smooth_reward_curve()"]
        Resample["Resample Points<br/>fix_point()"]
    end
    
    Episode --> Parse
    Parse --> Sort
    Sort --> Convert
    Convert --> Smooth
    Smooth --> Resample
```

The `load_reward_data()` function handles the complete pipeline from raw monitor files to processed visualization data:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant Monitor as "Monitor Files"
    participant Loader as "load_reward_data()"
    participant Smoother as "smooth_reward_curve()"
    participant Plotter as "Plotting Functions"
    
    Training->>Monitor: Write episode data
    Loader->>Monitor: Read *.monitor.csv files
    Loader->>Loader: Parse and sort by timestamp
    Loader->>Loader: Convert to cumulative timesteps
    Loader->>Smoother: Apply smoothing if requested
    Smoother->>Plotter: Return processed x,y data
```

Sources: [utils/plot.py:46-79](), [utils/plot.py:11-19](), [utils/plot.py:22-44]()

## Training Integration

The visualization system integrates seamlessly with training loops through periodic plotting calls and automatic data persistence.

### A2C Training Integration Example

```mermaid
graph TD
    subgraph "Training Loop Flow"
        Start["Training Start"]
        RolloutStep["Rollout Step"]
        Update["Model Update"]
        Check["frame_idx % 100 == 0?"]
        Plot["plot() Function Call"]
        Continue["Continue Training"]
        End["Training Complete"]
    end
    
    subgraph "Visualization Pipeline"
        LoadData["Load Monitor Data"]
        ProcessData["Process & Smooth"]
        GeneratePlot["Generate Plot"]
        Display["Display Results"]
    end
    
    Start --> RolloutStep
    RolloutStep --> Update
    Update --> Check
    Check -->|Yes| Plot
    Check -->|No| Continue
    Plot --> LoadData
    LoadData --> ProcessData
    ProcessData --> GeneratePlot
    GeneratePlot --> Display
    Display --> Continue
    Continue --> RolloutStep
    RolloutStep --> End
```

Sources: [12.A2C.ipynb:437-452](), [utils/plot.py:175-196]()

## Visualization Types and Functions

The system provides multiple visualization functions tailored for different monitoring needs.

### Core Plotting Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot()` | Basic reward plotting | Simple reward curves with timestep formatting |
| `plot_all_data()` | Comprehensive dashboard | Multi-subplot layout with rewards, losses, actions |
| `plot_reward()` | Focused reward analysis | Reward curves with performance metrics |
| `visdom_plot()` | Real-time visualization | Integration with Visdom server |

### Multi-Panel Dashboard

The `plot_all_data()` function creates comprehensive training dashboards with multiple metrics:

```mermaid
graph TB
    subgraph "plot_all_data() Output"
        Panel1["Reward Panel<br/>- Episode rewards over time<br/>- Moving averages<br/>- Performance metrics"]
        Panel2["Loss Panel<br/>- TD error tracking<br/>- Sigma parameter magnitude<br/>- Dual y-axis support"]
        Panel3["Action Panel<br/>- Action selection frequency<br/>- Stacked area chart<br/>- Percentage annotations"]
    end
    
    subgraph "Data Sources"
        RewardData["load_reward_data()"]
        TDData["load_custom_data('td.csv')"]
        SigmaData["load_custom_data('sig_param_mag.csv')"]
        ActionFreq["load_action_data()"]
    end
    
    RewardData --> Panel1
    TDData --> Panel2
    SigmaData --> Panel2
    ActionFreq --> Panel3
```

Sources: [utils/plot.py:204-310](), [utils/plot.py:244-256](), [utils/plot.py:258-278](), [utils/plot.py:280-299]()

## Smoothing and Data Processing

The visualization system includes sophisticated smoothing algorithms to handle noisy training data.

### Smoothing Methods

```mermaid
graph LR
    subgraph "Smoothing Options"
        NoSmooth["No Smoothing<br/>smooth=0"]
        ConvSmooth["Convolution Smoothing<br/>smooth=1"]
        MedianSmooth["Median Filter<br/>smooth=2"]
    end
    
    subgraph "Smoothing Parameters"
        Halfwidth["Halfwidth Calculation<br/>min(31, len(x)/30)"]
        KernelSize["Median Kernel Size<br/>kernel_size=9"]
    end
    
    ConvSmooth --> Halfwidth
    MedianSmooth --> KernelSize
```

The `smooth_reward_curve()` function implements adaptive convolution smoothing:

- **Adaptive window size**: Adjusts smoothing window based on data length
- **Downsampling**: Reduces data points for performance while preserving trends
- **Edge handling**: Proper treatment of data boundaries

Sources: [utils/plot.py:11-19](), [utils/plot.py:72-77]()

## Real-time Visualization Support

The system supports both offline plotting and real-time visualization through Visdom integration.

### Visdom Integration

```mermaid
sequenceDiagram
    participant Training as "Training Process"
    participant PlotFunc as "visdom_plot()"
    participant Matplotlib as "matplotlib"
    participant Visdom as "Visdom Server"
    
    Training->>PlotFunc: Call with data folder
    PlotFunc->>PlotFunc: Load and process data
    PlotFunc->>Matplotlib: Generate plot figure
    PlotFunc->>Matplotlib: Convert to RGB array
    PlotFunc->>Visdom: Send image data
    Visdom->>Training: Return window handle
```

The `visdom_plot()` function enables real-time monitoring by:
- Converting matplotlib figures to RGB arrays
- Transmitting plot data to Visdom server
- Supporting window management for persistent displays

Sources: [utils/plot.py:143-173]()

## File Output and Persistence

The visualization system supports both interactive display and file output for publication and documentation.

### Output Options

```mermaid
graph TD
    subgraph "Display Modes"
        Interactive["Interactive Display<br/>ipynb=True"]
        FileOutput["File Output<br/>ipynb=False"]
    end
    
    subgraph "File Formats"
        PNG["PNG Images<br/>save_filename parameter"]
        Jupyter["Jupyter Notebook<br/>plt.show()"]
    end
    
    Interactive --> Jupyter
    FileOutput --> PNG
```

The plotting functions support dual output modes through the `ipynb` parameter, enabling both interactive exploration in Jupyter notebooks and automated figure generation for reports.

Sources: [utils/plot.py:303-308](), [utils/plot.py:336-341]()

---

# Page: Development Scripts

# Development Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [13.GAE.ipynb](13.GAE.ipynb)
- [README.md](README.md)
- [a2c_devel.py](a2c_devel.py)
- [dqn_devel.py](dqn_devel.py)
- [networks/networks.py](networks/networks.py)
- [saved_agents/__init__.py](saved_agents/__init__.py)
- [utils/RolloutStorage.py](utils/RolloutStorage.py)

</details>



## Purpose and Scope

Development scripts provide standalone training environments for experimenting with different deep reinforcement learning algorithms outside of the interactive Jupyter notebook environment. These scripts offer production-ready training pipelines with comprehensive logging, visualization, and model persistence capabilities.

For interactive experimentation and algorithm exploration, see the Jupyter notebooks covered in the algorithm-specific sections. For the underlying agent implementations used by these scripts, see [Core Infrastructure](#2).

## Script Architecture Overview

The development scripts follow a consistent pattern of configuration, environment setup, training loop execution, and result persistence. Each script is designed to be self-contained while leveraging the shared infrastructure components.

```mermaid
graph TB
    subgraph "Configuration Layer"
        config["Config()"]
        hyperparams["Hyperparameter Settings"]
    end
    
    subgraph "Environment Layer"
        env_setup["Environment Setup"]
        wrappers["Environment Wrappers"]
        vectorization["Vectorized Environments"]
    end
    
    subgraph "Training Layer"
        model_init["Model Initialization"]
        training_loop["Training Loop"]
        experience_collection["Experience Collection"]
    end
    
    subgraph "Monitoring Layer"
        logging["Data Logging"]
        plotting["Real-time Plotting"]
        model_saving["Model Persistence"]
    end
    
    config --> env_setup
    env_setup --> model_init
    model_init --> training_loop
    training_loop --> logging
    training_loop --> plotting
    training_loop --> model_saving
```

**Sources:** [dqn_devel.py:1-117](), [a2c_devel.py:1-159]()

## DQN Development Script

The DQN development script (`dqn_devel.py`) provides a comprehensive training environment for all DQN variants including basic DQN, Double DQN, Dueling DQN, Priority Replay, and Noisy Networks.

### Configuration System

The script uses a centralized configuration approach where algorithm features can be toggled via boolean flags:

```mermaid
graph LR
    dqn_config["dqn_devel.py Config"] --> algorithm_control["Algorithm Control Flags"]
    dqn_config --> environment_params["Environment Parameters"]
    dqn_config --> training_params["Training Parameters"]
    
    algorithm_control --> use_noisy["USE_NOISY_NETS"]
    algorithm_control --> use_priority["USE_PRIORITY_REPLAY"]
    algorithm_control --> n_steps["N_STEPS"]
    
    environment_params --> max_frames["MAX_FRAMES"]
    environment_params --> env_wrappers["Environment Wrappers"]
    
    training_params --> gamma["GAMMA"]
    training_params --> lr["LR"]
    training_params --> batch_size["BATCH_SIZE"]
```

**Sources:** [dqn_devel.py:14-63]()

### Training Pipeline

The DQN training pipeline implements epsilon-greedy exploration with automatic decay and comprehensive logging:

```mermaid
graph TB
    env_reset["env.reset()"] --> obs_loop["Observation Loop"]
    obs_loop --> epsilon_calc["epsilon_by_frame()"]
    epsilon_calc --> action_selection["model.get_action()"]
    action_selection --> env_step["env.step()"]
    env_step --> model_update["model.update()"]
    model_update --> reward_tracking["Episode Reward Tracking"]
    reward_tracking --> periodic_save["Periodic Model Save"]
    periodic_save --> plotting["plot_all_data()"]
    plotting --> obs_loop
    
    model_update --> nstep_handling["N-step Handling"]
    model_update --> drqn_reset["DRQN State Reset"]
```

**Sources:** [dqn_devel.py:87-117]()

## A2C/PPO Development Script

The A2C development script (`a2c_devel.py`) supports both A2C and PPO algorithms with vectorized environment training and advanced monitoring capabilities.

### Vectorized Environment Setup

The script supports both single-process and multi-process environment vectorization:

```mermaid
graph LR
    env_creation["make_env_a2c_atari()"] --> env_list["Environment List"]
    env_list --> vectorization_check{"num_agents > 1?"}
    vectorization_check -->|Yes| subproc["SubprocVecEnv"]
    vectorization_check -->|No| dummy["DummyVecEnv"]
    
    subproc --> observation_handling["Observation Handling"]
    dummy --> observation_handling
    observation_handling --> frame_stacking["Frame Stacking Logic"]
```

**Sources:** [a2c_devel.py:77-96]()

### Rollout Collection and Updates

The A2C script implements sophisticated rollout collection with GAE support:

```mermaid
graph TB
    rollout_start["Rollout Collection Start"] --> step_loop["Step Loop (config.rollout)"]
    step_loop --> action_generation["model.get_action()"]
    action_generation --> env_step["envs.step()"]
    env_step --> reward_processing["Reward/Mask Processing"]
    reward_processing --> rollout_insert["rollouts.insert()"]
    rollout_insert --> step_complete{"Step Complete?"}
    step_complete -->|No| step_loop
    step_complete -->|Yes| value_bootstrap["next_value calculation"]
    value_bootstrap --> returns_computation["rollouts.compute_returns()"]
    returns_computation --> model_update["model.update()"]
    model_update --> rollout_reset["rollouts.after_update()"]
```

**Sources:** [a2c_devel.py:107-137]()

## Generalized Advantage Estimation Script

The GAE notebook (`13.GAE.ipynb`) demonstrates how to extend the base A2C implementation with Generalized Advantage Estimation.

### GAE Implementation

The GAE-specific rollout storage extends the base implementation with advantage calculation:

```mermaid
graph LR
    base_rollout["Base RolloutStorage"] --> gae_extension["GAE Extension"]
    gae_extension --> gae_params["gae_tau Parameter"]
    gae_extension --> advantage_calc["Advantage Calculation"]
    
    advantage_calc --> delta_computation["Delta Computation"]
    delta_computation --> gae_accumulation["GAE Accumulation"]
    gae_accumulation --> returns_update["Returns Update"]
```

**Sources:** [13.GAE.ipynb:133-139]()

## Environment Integration

All development scripts use standardized environment wrappers and configuration patterns.

### Environment Wrapper Chain

```mermaid
graph TB
    base_env["gym.make()"] --> atari_wrapper["make_atari()"]
    atari_wrapper --> monitor["bench.Monitor()"]
    monitor --> deepmind_wrapper["wrap_deepmind()"]
    deepmind_wrapper --> pytorch_wrapper["WrapPyTorch()"]
    
    deepmind_wrapper --> episode_life["episode_life=True"]
    deepmind_wrapper --> clip_rewards["clip_rewards=True"]
    deepmind_wrapper --> frame_stack["frame_stack=False"]
    deepmind_wrapper --> scale["scale=True"]
```

**Sources:** [dqn_devel.py:78-82](), [a2c_devel.py:20-21]()

## Logging and Monitoring

The development scripts provide comprehensive logging and real-time monitoring capabilities.

### Data Collection Pipeline

```mermaid
graph LR
    training_loop["Training Loop"] --> action_logging["Action Selection Logging"]
    training_loop --> reward_logging["Reward Logging"]
    training_loop --> parameter_logging["Parameter Magnitude Logging"]
    
    action_logging --> csv_files["*.action_log.csv"]
    reward_logging --> monitor_files["*.monitor.csv"]
    parameter_logging --> param_files["*sig_param_mag.csv"]
    
    csv_files --> plot_generation["plot_all_data()"]
    monitor_files --> plot_generation
    param_files --> plot_generation
```

**Sources:** [dqn_devel.py:71-76](), [dqn_devel.py:112]()

### Visualization Systems

The scripts support multiple visualization backends:

- **Matplotlib Integration**: Static plots for DQN training progress
- **Visdom Integration**: Real-time interactive plots for A2C/PPO training
- **Performance Metrics**: FPS tracking, reward statistics, loss monitoring

**Sources:** [dqn_devel.py:112](), [a2c_devel.py:150-156]()

## Model Persistence

All development scripts implement automatic model saving with configurable intervals.

### Save/Load Architecture

```mermaid
graph TB
    training_progress["Training Progress"] --> save_trigger["Save Trigger (10k frames)"]
    save_trigger --> model_save["model.save_w()"]
    
    model_save --> weights_dump["saved_agents/model.dump"]
    model_save --> optimizer_dump["saved_agents/optim.dump"]
    
    weights_dump --> restoration["Model Restoration"]
    optimizer_dump --> restoration
```

**Sources:** [dqn_devel.py:109](), [dqn_devel.py:116](), [a2c_devel.py:158]()

## Configuration Parameters

The development scripts expose extensive configuration options for experimentation:

| Parameter Category | DQN Script | A2C Script | Purpose |
|-------------------|------------|------------|---------|
| Algorithm Control | `USE_NOISY_NETS`, `USE_PRIORITY_REPLAY` | `ppo_epoch`, `USE_GAE` | Feature toggles |
| Learning Parameters | `GAMMA`, `LR`, `BATCH_SIZE` | `GAMMA`, `LR`, `entropy_loss_weight` | Training hyperparameters |
| Environment | `MAX_FRAMES`, `env_id` | `MAX_FRAMES`, `num_agents` | Environment configuration |
| Memory Management | `EXP_REPLAY_SIZE`, `TARGET_NET_UPDATE_FREQ` | `rollout`, `num_mini_batch` | Experience handling |

**Sources:** [dqn_devel.py:16-63](), [a2c_devel.py:39-60]()