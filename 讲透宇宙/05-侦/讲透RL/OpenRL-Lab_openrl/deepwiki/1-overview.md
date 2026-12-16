<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gallery.md](Gallery.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [openrl/__init__.py](openrl/__init__.py)

</details>



OpenRL is an open-source general reinforcement learning research framework built on PyTorch. It provides a unified platform for training various reinforcement learning tasks including single-agent, multi-agent, offline RL, self-play, and natural language processing. This document introduces the core architecture, main components, and basic usage patterns of OpenRL.

For detailed installation instructions, see [Installation and Setup](#1.1). For a quick tutorial on how to start using OpenRL, see [Quick Start Guide](#1.2).

## Purpose and Scope

OpenRL aims to provide a simple-to-use, flexible, efficient, and sustainable platform for reinforcement learning research and applications. The framework employs modular design and high-level abstraction, allowing users to train various agents through a unified interface while maintaining the ability to customize key components.

Unlike many specialized reinforcement learning frameworks that focus on specific domains or algorithms, OpenRL offers a comprehensive solution that supports:

- Single-agent and multi-agent reinforcement learning
- Natural language processing tasks with reinforcement learning
- Offline reinforcement learning with expert datasets
- Self-play training for competitive environments
- Integration with various environments and model architectures

Sources: [README.md:44-47](), [README.md:161-180]()

## Framework Architecture

### High-Level Architecture

```mermaid
graph TD
    User["User Code"] --> A["OpenRL Framework"]
    
    subgraph "Core Components"
        A --> B["Environments"]
        A --> C["Neural Networks"]
        A --> D["Agents"]
        A --> E["Algorithms"]
        A --> F["Training Infrastructure"]
    end
    
    B --> B1["Gymnasium"]
    B --> B2["PettingZoo"]
    B --> B3["MuJoCo"]
    B --> B4["MPE"]
    B --> B5["NLP"]
    B --> B6["Custom Environments"]
    
    C --> C1["PolicyNetworkGPT"]
    C --> C2["ValueNetworkGPT"]
    C --> C3["QNetwork"]
    C --> C4["VDNNetwork"]
    
    D --> D1["PPOAgent"]
    D --> D2["DQNAgent"]
    D --> D3["VDNAgent"]
    
    E --> E1["PPOAlgorithm"]
    E --> E2["DQNAlgorithm"]
    E --> E3["VDNAlgorithm"]
    
    F --> F1["Callbacks"]
    F --> F2["Drivers"]
    F --> F3["Replay Buffers"]
    F --> F4["Self-Play"]
    F --> F5["Vectorized Environments"]
```

OpenRL follows a modular architecture with five core components:

1. **Environments**: Interfaces with various simulation environments including Gymnasium, PettingZoo, MuJoCo, MPE, and custom NLP environments.
2. **Neural Networks**: Defines policy, value, and Q-networks that implement different architectures including transformers.
3. **Agents**: Implements training agents like PPO, DQN, and VDN that coordinate the training process.
4. **Algorithms**: Contains the reinforcement learning algorithms that determine how agents learn.
5. **Training Infrastructure**: Provides support systems like callbacks, drivers, replay buffers, and vectorized environments.

Sources: [README.md:48-92]()

### Environment Management System

```mermaid
flowchart TD
    make["make(id, env_num, asynchronous, ...)"] --> envType{"Environment Type?"}
    
    envType -->|"Gymnasium"| gym["make_gym_envs"]
    envType -->|"PettingZoo"| pz["make_PettingZoo_envs"]
    envType -->|"MPE"| mpe["make_mpe_envs"]
    envType -->|"NLP"| nlp["make_nlp_envs"]
    envType -->|"Other Custom"| other["Other env creators"]
    
    gym --> build["build_envs"]
    pz --> build
    mpe --> build
    nlp --> build
    other --> build
    
    build --> vecEnvType{"asynchronous?"}
    
    vecEnvType -->|"Yes"| async["AsyncVectorEnv"]
    vecEnvType -->|"No"| sync["SyncVectorEnv"]
    
    async --> baseEnv["BaseVecEnv"]
    sync --> baseEnv
    
    baseEnv --> wrappers["Environment Wrappers"]
    wrappers --> rewWrapper["RewardWrapper"]
    rewWrapper --> monitorWrapper["VecMonitorWrapper"]
```

The environment system uses a central factory method (`make`) to create and configure environments. Based on the environment ID, it selects the appropriate environment type and builds vectorized environments that can be either synchronous or asynchronous. The system also applies wrappers to customize behavior such as reward shaping and monitoring.

Sources: [README.md:77-86]()

### Training Pipeline

```mermaid
flowchart TD
    subgraph "User Code"
        A["Initialize Environment"]
        B["Create Neural Network"]
        C["Create Agent"]
        D["Train Agent"]
    end
    
    subgraph "Training System"
        E["Agent.train"]
        F{"Driver Type"}
        F -->|"On-Policy"| G["OnPolicyDriver"]
        F -->|"Off-Policy"| H["OffPolicyDriver"]
        
        G --> I["actor_rollout"]
        H --> J["actor_rollout"]
        
        I --> K["add2buffer"]
        J --> L["add2buffer"]
        
        K --> M["compute_returns"]
        M --> N["PPOAlgorithm.train"]
        
        L --> O["OffPolicyReplayData"]
        O --> P["DQN/VDNAlgorithm.train"]
        
        N --> Q["Update Policy/Value Networks"]
        P --> R["Update Q-Networks"]
    end
    
    subgraph "Callback System"
        S["Callbacks"]
        S --> T["on_training_start"]
        S --> U["on_step"]
        S --> V["on_training_end"]
    end
    
    A --> B --> C --> D
    D --> E
    E --> F
    S -.-> E
```

The training pipeline in OpenRL follows a four-step process:
1. **Initialize Environment**: Create the environment using the `make` function
2. **Create Neural Network**: Initialize the appropriate network architecture
3. **Create Agent**: Set up the agent with the network
4. **Train Agent**: Execute the training process

During training, agents use either on-policy or off-policy drivers to collect experiences from the environment. These experiences are added to buffers, processed (e.g., computing returns for PPO), and then used to update the neural networks. The callback system provides hooks for customizing and monitoring the training process.

Sources: [README.md:246-264](), [README.md:250-279]()

## Supported Algorithms and Environments

OpenRL supports a wide range of reinforcement learning algorithms and environments, making it versatile for different research and application needs.

### Supported Algorithms

| Algorithm | Description | Type |
|-----------|-------------|------|
| PPO | Proximal Policy Optimization | On-policy |
| Dual-clip PPO | PPO with dual clipping mechanism | On-policy |
| MAPPO | Multi-agent PPO | On-policy, Multi-agent |
| JRPO | Joint-ratio Policy Optimization | On-policy, Multi-agent |
| GAIL | Generative Adversarial Imitation Learning | Imitation Learning |
| BC | Behavior Cloning | Imitation Learning |
| A2C | Advantage Actor-Critic | On-policy |
| Self-Play | Training against generated opponents | Self-play |
| DQN | Deep Q-Network | Off-policy, Value-based |
| MAT | Multi-Agent Transformer | Multi-agent |
| VDN | Value-Decomposition Network | Off-policy, Multi-agent |
| SAC | Soft Actor-Critic | Off-policy, Continuous action |
| DDPG | Deep Deterministic Policy Gradient | Off-policy, Continuous action |

Sources: [README.md:95-109](), [Gallery.md:32-50]()

### Supported Environments

OpenRL integrates with numerous environments across different domains:

- Standard RL environments (Gymnasium, Atari, MuJoCo)
- Multi-agent environments (PettingZoo, MPE, StarCraft II, SMACv2)
- Natural language environments (Chat Bot)
- Physics simulation environments (Omniverse Isaac Gym, DeepMind Control)
- Game environments (Snake, Super Mario Bros, Gym Retro)
- Custom environments (GridWorld, Crafter)

Sources: [README.md:111-130](), [Gallery.md:54-77]()

## Basic Usage Pattern

Using OpenRL follows a simple four-step pattern:

```python
from openrl.envs.common import make               # 1. Import required modules
from openrl.modules.common import PPONet as Net
from openrl.runners.common import PPOAgent as Agent

env = make("CartPole-v1", env_num=9)              # 2. Create environment
net = Net(env)                                    # 3. Create neural network
agent = Agent(net)                                # 4. Initialize agent
agent.train(total_time_steps=20000)               # 5. Start training
```

The framework provides a consistent interface across different algorithms and environments, allowing users to easily switch between them by changing the imported modules and environment IDs.

For testing a trained agent:

```python
env = make("CartPole-v1", env_num=9, render_mode="group_human")  # Create test environment
agent.set_env(env)                                               # Set environment for agent
obs, info = env.reset()                                          # Initialize environment
while True:
    action, _ = agent.act(obs)                                   # Agent predicts action
    obs, r, done, info = env.step(action)                        # Environment steps
    if any(done): break
env.close()                                                      # Close environment
```

Sources: [README.md:250-286]()

## Unique Features

OpenRL distinguishes itself from other reinforcement learning frameworks through several unique features:

1. **Unified Interface**: A simple, consistent API for all tasks from single-agent to multi-agent to NLP
2. **NLP/RLHF Support**: Built-in capabilities for reinforcement learning from human feedback on language models
3. **DeepSpeed Integration**: Support for efficient large-scale model training
4. **Arena**: Tools for evaluating agents in competitive environments
5. **Cross-Framework Compatibility**: Can load models from other frameworks like Stable-baselines3
6. **Comprehensive Multi-agent Support**: Specialized tools and algorithms for multi-agent training

Sources: [README.md:161-180](), [README.md:51-92]()

## Conclusion

OpenRL provides a comprehensive, flexible, and easy-to-use framework for reinforcement learning research and applications. Its modular architecture, support for various algorithms and environments, and unique features make it a versatile tool for both beginners and experienced researchers. The framework continues to be actively maintained and developed by the OpenRL-Lab team, with ongoing contributions from the open-source community.

For information on installing OpenRL, see [Installation and Setup](#1.1). For a step-by-step guide to start using OpenRL, see [Quick Start Guide](#1.2).

Sources: [README.md:44-47](), [README.md:132-139]()

---

