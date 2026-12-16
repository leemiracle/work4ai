<!-- source: DeepWiki mcp.deepwiki.com · repo qfettes/DeepRL-Tutorials · page 2 Core Infrastructure · fetched 2026-11-13 -->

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

