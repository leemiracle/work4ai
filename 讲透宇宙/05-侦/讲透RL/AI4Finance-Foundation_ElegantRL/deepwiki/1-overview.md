<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/ElegantRL · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/about/cloud.rst](docs/source/about/cloud.rst)
- [docs/source/about/overview.rst](docs/source/about/overview.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorial/hterm.rst](docs/source/tutorial/hterm.rst)

</details>



ElegantRL ("小雅") is a massively parallel deep reinforcement learning (DRL) library implemented in PyTorch. The framework focuses on scalability, efficiency, and stability for training DRL agents on either a single GPU or distributed across hundreds of GPUs. This document provides a high-level overview of ElegantRL's architecture, key components, and features.

## Purpose and Scope

ElegantRL addresses three major challenges in DRL applications:
1. Simulation speed bottlenecks
2. Sensitivity to hyperparameters
3. Unstable generalization ability

The library accomplishes this through a cloud-native design, multi-level parallelism, and stability enhancements. For detailed implementation of specific algorithms, see [Algorithms](#3), and for training system specifics, see [Training System](#4).

Sources: [README.md:5-58](), [docs/source/about/overview.rst:1-26]()

## System Architecture

ElegantRL follows a modular design with clearly separated components that interact through well-defined interfaces. The diagram below illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "Core Library"
        Agents["Agent Implementations"] --- BaseAgent["Agent Base Classes"]
        BaseAgent --- Training["Training System"]
        Environments["Environment Wrappers"] --- Training
        Config["Configuration System"] --- Training
        Evaluator["Evaluator"] --- Training
        ReplayBuffer["Replay Buffer"] --- Training
    end
    
    subgraph "Algorithms"
        ValueBased["Value-Based Algorithms"] --- Agents
        PolicyGradient["Policy Gradient Algorithms"] --- Agents
        ActorCritic["Actor-Critic Algorithms"] --- Agents
        MultiAgent["Multi-Agent Algorithms"] --- Agents
    end
    
    subgraph "Extensions"
        Hterm["H-term Stability"] --- Agents
        IsaacGym["NVIDIA Isaac Gym Integration"] --- Environments
        Cloud["Cloud-Native Deployment"] --- Training
        Parallel["Parallel Training"] --- Training
    end
    
    subgraph "Applications"
        RLSolver["RLSolver"] --- Cloud
        HelloWorld["ElegantRL-HelloWorld"] --- Agents
        MCPG["Graph Problem Solving"] --- Agents
    end
    
    style Agents stroke-width:2px
    style Training stroke-width:2px
    style Environments stroke-width:2px
```

Sources: [README.md:101-114](), [docs/source/index.rst:13-33]()

## Key Features

ElegantRL sets itself apart from other DRL libraries with these distinctive features:

| Feature | Description |
|---------|-------------|
| Cloud-native | Microservice architecture and containerization for scalable deployment |
| Scalability | Exploits parallelism at multiple levels, scaling to thousands of GPUs |
| Elasticity | Dynamically allocates computing resources based on needs and availability |
| Lightweightness | Core implementation in <1,000 lines of code |
| Efficiency | Outperforms Ray RLlib in many testing scenarios |
| Stability | More stable than Stable Baselines 3 with Hamiltonian-term enhancements |
| Parallel Simulations | High sampling speed through massively parallel environments |

Sources: [README.md:34-50](), [docs/source/about/overview.rst:17-23]()

## Agent System

At the core of ElegantRL is its agent system, with all agents inheriting from a central `AgentBase` class that defines the common interface. The framework implements various algorithms in a hierarchical structure as shown below:

```mermaid
graph TD
    AgentBase["AgentBase <br/> Core Interface"]
    
    AgentBase --> AgentDQN["AgentDQN"]
    AgentBase --> AgentPPO["AgentPPO"]
    AgentBase --> AgentSAC["AgentSAC"]
    AgentBase --> AgentTD3["AgentTD3"]
    AgentBase --> AgentDDPG["AgentDDPG"]
    AgentBase --> AgentA2C["AgentA2C"]
    
    AgentDQN --> AgentDoubleDQN["AgentDoubleDQN"]
    AgentDoubleDQN --> AgentD3QN["AgentD3QN"]
    
    AgentBase --> AgentMARLBase["Multi-Agent Base"]
    AgentMARLBase --> AgentMADDPG["AgentMADDPG"]
    AgentMARLBase --> AgentMAPPO["AgentMAPPO"]
    AgentMARLBase --> AgentMATD3["AgentMATD3"]
    AgentMARLBase --> AgentQMix["AgentQMix"]
    AgentMARLBase --> AgentVDN["AgentVDN"]
    
    subgraph "H-term Variants"
        AgentSAC_H["AgentSAC+H"]
        AgentPPO_H["AgentPPO+H"]
        AgentDDPG_H["AgentDDPG+H"]
    end
    
    AgentSAC --> AgentSAC_H
    AgentPPO --> AgentPPO_H
    AgentDDPG --> AgentDDPG_H
    
    style AgentBase stroke-width:4px
```

The agent implementations are organized into several categories:

1. **Value-Based Algorithms**: DQN, Double DQN, D3QN for discrete action spaces
2. **Policy Gradient Algorithms**: PPO, A2C for both continuous and discrete action spaces
3. **Actor-Critic Algorithms**: DDPG, TD3, SAC, REDQ for continuous action spaces
4. **Multi-Agent Algorithms**: MADDPG, MAPPO, MATD3, QMIX, VDN for multi-agent environments

Additionally, ElegantRL introduces H-term variants (e.g., PPO+H, SAC+H) that incorporate Hamiltonian-term regularization for improved stability.

Sources: [README.md:52-57](), [docs/source/tutorial/hterm.rst:1-54]()

## Training Process

The training process in ElegantRL involves multiple components working together. The following diagram illustrates the data flow during training:

```mermaid
flowchart LR
    Config["Config/Arguments"] --> |"configures"| Training["train_agent function"]
    
    subgraph "Training Loop"
        Training --> |"initializes"| Agent["Agent"]
        Training --> |"initializes"| Environment["Environment"]
        Training --> |"initializes"| Evaluator["Evaluator"]
        Training --> |"initializes"| ReplayBuffer["Replay Buffer"]
        
        Agent --> |"explores"| Environment
        Environment --> |"states, rewards"| Agent
        Agent --> |"stores experiences"| ReplayBuffer
        ReplayBuffer --> |"provides samples"| Agent
        Agent --> |"updates"| Agent
        Evaluator --> |"evaluates"| Agent
        Evaluator --> |"saves results"| Model["Model Checkpoints"]
    end
    
    subgraph "Parallel Training"
        MP["train_agent_multiprocessing"]
        MultiGPU["train_agent_multiprocessing_multi_gpu"]
        
        Learner["Learner Process"]
        Workers["Worker Processes"]
        
        MP --> Learner
        MP --> Workers
        MultiGPU --> |"manages"| GPU["Multiple GPUs"]
    end
    
    Training --> MP
    Training --> MultiGPU
    
    style Training stroke-width:4px
    style Agent stroke-width:2px
    style Environment stroke-width:2px
```

The training process consists of these key components:

1. **Configuration System**: The `Config/Arguments` class configures training parameters
2. **Agent**: Implements the DRL algorithm and neural network updates
3. **Environment**: Provides the simulation for agent interaction
4. **Replay Buffer**: Stores experiences for off-policy algorithms
5. **Evaluator**: Monitors agent performance and saves checkpoints
6. **Parallel Training**: Supports multi-processing and multi-GPU training

Sources: [README.md:107-114](), [docs/source/index.rst:34-46]()

## Cloud-Native Architecture

ElegantRL follows a cloud-native paradigm with microservices, containerization, and orchestration to enable massive parallelism on cloud platforms.

```mermaid
graph TD
    subgraph "Cloud-Native Components"
        direction TB
        
        subgraph "Kubernetes Orchestration"
            direction LR
            Orchestrator["Orchestrator"]
            
            subgraph "Agent Pod"
                direction TB
                Worker["Worker<br/>(Environment Interaction)"]
                Learner["Learner<br/>(Network Updates)"]
                Evaluator["Evaluator<br/>(Performance Monitoring)"]
                
                Worker --> Learner
                Learner --> Evaluator
            end
            
            Orchestrator --> Worker
        end
        
        subgraph "Ensemble Training"
            direction TB
            Tournament["Tournament Selection"]
            Leaderboard["Performance Leaderboard"]
            
            Tournament --> Leaderboard
            Leaderboard --> Orchestrator
        end
        
        subgraph "Cloud Resources"
            GPUs["GPU Resources"]
            Storage["Storage Resources"]
            
            GPUs --> Worker
            GPUs --> Learner
            Storage --> Evaluator
        end
    end
    
    style Orchestrator stroke-width:3px
    style Evaluator stroke-width:3px
```

The cloud-native architecture offers:

1. **Microservices**: Each agent is organized as a collection of specialized microservices (worker, learner, evaluator) with clear APIs
2. **Containerization**: Agents are encapsulated into Kubernetes pods, with microservices mapped to containers
3. **Orchestration**: Kubernetes manages the deployment and resource allocation
4. **Evolution Mechanisms**:
   - Generational evolution for population-based training
   - Tournament-based evolution for continual improvement

The orchestrator schedules and manages agent pods, while the tournament system implements selection mechanisms to guide the evolution of agent populations based on performance metrics.

Sources: [docs/source/about/cloud.rst:1-37](), [README.md:36-38]()

## Supported Environments and Integrations

ElegantRL integrates with various simulation environments to support different application domains:

1. **Standard Environments**:
   - OpenAI Gym/Gymnasium for standard benchmarking
   - MuJoCo for physics-based robotics simulation
   - PyBullet as a free alternative to MuJoCo

2. **High-Performance Environments**:
   - NVIDIA Isaac Gym for GPU-accelerated parallel simulations

3. **Application-Specific Environments**:
   - FinRL for financial reinforcement learning
   - RLSolver for optimization problems (VRPTW, MaxCut)

The library's modular design allows for easy integration with new environments through standardized wrappers.

Sources: [README.md:60-63](), [README.md:48-50]()

## Stability Enhancements: H-term

One of ElegantRL's distinctive features is the Hamiltonian-term (H-term) enhancement that improves algorithm stability. The H-term is a generic add-on that can be applied to existing model-free DRL algorithms, essentially trading computing power for stability.

The implementation adds an additional update to the policy network that minimizes the H-term, emphasizing the importance of sequential information from trajectories rather than just single steps. This approach leads to significantly reduced variance and faster training compared to other libraries like Stable-Baselines3.

Performance tests show that PPO+H in ElegantRL achieves much smaller variance across multiple runs and completes training approximately 6 times faster than Stable-Baseline3 on benchmark problems like Hopper-v2.

Sources: [docs/source/tutorial/hterm.rst:1-54](), [README.md:45-46]()

## Example Usage

ElegantRL provides multiple entry points for users with different levels of expertise:

1. **ElegantRL-HelloWorld**: A lightweight tutorial version with <1,000 lines of code, ideal for beginners to understand the core concepts.

2. **Main Library**: The complete implementation with all features and algorithms for production use.

3. **Cloud-Native Deployment**: Templates for deploying agents on Kubernetes clusters.

The core workflow can be summarized as: an agent (`agent.py`) with Actor-Critic networks (`net.py`) is trained (`run.py`) by interacting with an environment (`env.py`).

Sources: [README.md:86-97](), [README.md:42-43]()

---

