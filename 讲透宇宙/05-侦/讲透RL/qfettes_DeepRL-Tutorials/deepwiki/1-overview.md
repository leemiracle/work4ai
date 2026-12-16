<!-- source: DeepWiki mcp.deepwiki.com · repo qfettes/DeepRL-Tutorials · page 1 Overview · fetched 2026-11-13 -->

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

